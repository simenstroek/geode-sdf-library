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
def stone(n, p, s, c, seed, **k): return chunk(n, R(p), s, c, random.Random(seed), cuts=5, round_=.42, rot=seed*37 % 180)


# ================================================================ Part 1
@design(NAA+"hogan_log")
def hogan():
    W, W2, END, MUD, MUD2, GR, GR2, DK = "#83603f", "#6f4e33", "#b08a5e", "#8d6a48", "#7d5c3f", "#787043", "#857b48", "#3a2718"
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
    for i in range(80):
        a = i*2.39996+.7; t = (i+.5)/80; rr = 2.10-1.55*t**.8; y = float(np.interp(rr, [p[0] for p in prof][::-1], [p[1] for p in prof][::-1]))
        if abs(math.sin(a/2)) < .12 and rr > 1.7: continue
        p = polar(rr, a, y); d = (polar(rr+.1, a, float(np.interp(rr+.1, [p_[0] for p_ in prof][::-1], [p_[1] for p_ in prof][::-1])))-p); el = math.degrees(math.atan2(-d[1], .1))
        sz = rng.uniform(.45, .78)
        k = [ball("mat", [0, -.012, 0], [sz, .075, sz*.8], (GR, GR, GR2, "#7d6a42")[i % 4])]+[ball(f"tuft{j}", [rng.uniform(-.3, .3)*sz, .035, rng.uniform(-.3, .3)*sz], [.07, .12, .07], (GR2, GR)[j % 2], rotate=[rng.uniform(-30, 30), 0, rng.uniform(-30, 30)]) for j in range(3)]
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
    pz = 1.39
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
        if pts[0][1] == 0: k.append(box("ground", [0, -1, 0], [3, 2, 3], G, mode="sub"))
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
    def thin(sh): return [{**x, "points": [[*p[:3], round(p[3]*.68, 4)] for p in x["points"]]} if "points" in x else x for x in sh]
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
            [L("Twig", [fine("weed", thin(k), 2)], .9)])


# ================================================================ Part 2
def rough(n, at, size, c, seed, cuts=4, round_=.45, rot=0, **k): return grp(n, [chunk("s", [0, 0, 0], size, c, random.Random(seed), cuts=cuts, round_=round_)], at=R(at), rotate=[0, rot, 0], **k)


@design(NA+"kitchen/corn_grinding_bin")
def bins():
    SL, SL2, SL3, MT, MTW, CL, CL2 = "#a89a82", "#97896f", "#b3a58c", "#4f4b48", "#77726b", "#a9754f", "#94633f"
    rng = random.Random(13); slabs = []; metate = []
    clay = [box("bed", [0, .05, 0], [2.04, .10, .86], CL, round=.3), box("lip", [0, .09, .40], [2.04, .10, .12], CL2, round=.5)]
    def slab(n, at, size, c, seed, rot=(0, 0, 0)):
        w, h, d = size; k = [box("s", [0, 0, 0], size, c, round=.14)]; rg = random.Random(seed)
        if w > d: k += [box(f"c{sg}", [sg*(w/2+rg.uniform(0, .02)), h/2+.01, 0], [.14, .10, d*3], c, mode="sub", rotate=[0, 0, sg*rg.uniform(20, 45)]) for sg in (-1, 1)]
        else: k += [box(f"c{sg}", [0, h/2+.01, sg*(d/2+rg.uniform(0, .02))], [w*3, .10, .14], c, mode="sub", rotate=[-sg*rg.uniform(20, 45), 0, 0]) for sg in (-1, 1)]
        return grp(n, k, at=R(at), rotate=list(rot))
    slabs.append(slab("back", (0, .24, -.42), (2.10, .44, .085), SL, 1, (-6, 0, 0)))
    for i, x in enumerate((-1.02, -.34, .34, 1.02)):
        slabs.append(slab(f"side{i}", (x, .19+.01*(i % 2), -.01), (.085, .34+.02*(i % 2), .86), (SL2, SL3)[i % 2], 5+i, (0, rng.uniform(-2.5, 2.5), rng.uniform(-3, 3))))
    for i, x in enumerate((-.68, 0, .68)):
        slabs.append(slab(f"front{i}", (x, .085, .41), (.64, .13, .085), (SL3, SL, SL2)[i], 11+i, (5, 0, 0)))
        stone_ = [box("body", [0, 0, 0], [.46, .17, .64], MT if i != 1 else "#6a625a", round=.42),
                  ball("worn", [0, .14, 0], [.32, .17, .70], MTW, mode="sub", blend=.02),
                  *[box(f"nick{j}", [s*.24, .05, z], [.08, .1, .1], MT, mode="sub", blend=.015, rotate=[0, 45, 30]) for j, (s, z) in enumerate(((1, .2-i*.1), (-1, -.14+i*.08)))]]
        metate.append(grp(f"metate{i}", stone_, at=[x, .235, -.03], rotate=[20+i, rng.uniform(-3, 3), 0]))
        clay.append(box(f"prop{i}", [x, .17, -.19], [.36, .18, .24], CL2, round=.4))
        clay.append(ball(f"catch{i}", [x, .10, .27], [.42, .07, .20], CL2, mode="sub", blend=.02))
    return ("Corn grinding bins. Mass: a row of three bins of thin upright stone slabs set in a clay bed. Added: in each a fixed, tilted metate worn into a trough, propped at its high end, with a hollow catch place below. No manos, meal or baskets: they are assets of their own.",
            tags("grinding_bin", ["corn grinding bins", "metate bins", "grinding station", "mealing bins", "metate", "corn mill"], {"Stone": M("sandstone"), "Stone_metate": M("basalt"), "Clay": M("clay")}, setting=["home", "workshop"]),
            [L("Stone", slabs, .9), L("Stone_metate", metate, .7), L("Clay", clay, .95)])


@design(NA+"food/fry_bread_plate")
def frybread():
    PL, PLD, PR, BK, G1, G2, G3, BL, JAM, BER, BER2 = "#e2d6b8", "#c9bb98", "#a5472e", "#2b231f", "#d9a04a", "#c4842f", "#e8bc68", "#9a5a22", "#6e1f3d", "#3b2a5c", "#8c2440"
    rng = random.Random(3)
    plate = [grp("dish", [lathe("o", [0, 0, 0], [[0, 0], [.085, .001], [.095, .006], [.135, .018], [.150, .030], [.147, .036]], PL),
                          lathe("i", [0, 0, 0], [[0, .013], [.090, .014], [.115, .020], [.138, .033], [.148, .06]], PL, mode="sub")]),
             grp("rim_paint", [box("t", [0, 0, 0], [.012, .006, .012], PR, rotate=[0, 45, 0])], at=[0, .0342, 0], repeat=rad(22, .140)),
             grp("ring", [cyl("o", [0, .028, 0], .129, .010, BK), cyl("i", [0, .028, 0], .124, .05, BK, mode="sub")])]
    def bread(n, at, w, d, h, tilt, yaw, seed):
        rg = random.Random(seed)
        k = [ball("puff", [0, 0, 0], [w, h, d], G1), ball("edge", [0, -h*.12, 0], [w*1.08, h*.52, d*1.08], G2, blend=.008)]
        for i in range(9):
            a = i*2.39996; t = math.sqrt((i+.5)/9)*.40; x, z = math.cos(a)*w*t, math.sin(a)*d*t; y = h/2*math.sqrt(max(0, 1-(2*x/w)**2-(2*z/d)**2))
            s = rg.uniform(.028, .050); k.append(ball(f"blister{i}", [x, y-s*.14, z], [s, s*.52, s*.9], (G3, G1, BL, G3)[i % 4], blend=.004))
        for i in range(8):
            a = i*math.pi/4+rg.uniform(-.3, .3); k.append(ball(f"crimp{i}", [math.cos(a)*w*.545, -h*.12, math.sin(a)*d*.545], [.028, .04, .028], G2, mode="sub", blend=.006))
        return grp(n, k, at=R(at), rotate=[tilt, yaw, 0])
    breads = [bread("b1", (-.045, .034, -.035), .155, .140, .044, 0, 15, 1), bread("b2", (.052, .036, .000), .140, .150, .042, -4, 70, 2), bread("b3", (-.006, .066, .014), .150, .132, .046, 9, -20, 3)]
    jam = [grp("spread", [ball("j", [.005, .086, .020], [.078, .030, .066], JAM), ball("j2", [.038, .080, .036], [.044, .026, .038], JAM, blend=.012), ball("j3", [-.026, .084, .002], [.040, .026, .040], JAM, blend=.012),
                          sp("drip", [(.030, .082, .046, .010), (.038, .068, .066, .011)], JAM, .008), ball("swirl", [.004, .103, .020], [.044, .012, .030], "#8c2440", blend=.008)])]
    for i, (x, y, z) in enumerate(((.000, .104, .014), (.022, .098, .030), (-.018, .099, .026), (.010, .096, .000), (.030, .092, .016), (-.006, .097, .042), (.060, .022, .085), (.078, .021, .070), (-.090, .022, .062), (-.072, .021, .080), (-.085, .023, .082))):
        jam.append(ball(f"berry{i}", [x, y, z], .020+.002*(i % 3), (BER, BER2)[i % 2]))
    return ("Fry bread and berries on a plate: one dish. Mass: painted shallow clay plate. Added: three puffed, blistered golden breads with crimped edges, a thick spread of berry preserve on the top one and loose berries.",
            tags("fry_bread", ["frybread", "fried bread", "bannock", "indian taco bread", "bread plate", "berry bread"], {"Clay": M("terracotta", finish=["glazed"]), "Bread": M("bread"), "Berry": M("fruit")}, setting=["home", "kitchen"]),
            [L("Clay", plate, .35), L("Bread", breads, .6), L("Berry", jam, .25)])


@design(FN+"statues/statue_orca_carved")
def orca():
    BK, WH, RD, TQ, CD, CD2, CDD = "#242220", "#e2d6b8", "#a63a2b", "#3fa7a0", "#8a5230", "#a5663c", "#4a2a18"
    body = [sp("trunk", [(-.30, .66, 0, .060), (-.25, .82, 0, .105), (-.08, 1.02, 0, .185), (.20, 1.17, 0, .215), (.46, 1.18, 0, .170), (.63, 1.11, 0, .085)], BK, 0),
            ball("melon", [.38, 1.215, 0], [.36, .29, .33], BK, blend=.06), ball("jaw", [.46, 1.075, 0], [.30, .13, .22], BK, blend=.025)]
    flat = box("flat", [0, 1.0, 0], [3, 2, .34], BK, mode="intersect", blend=.11)
    skin = body+[flat]
    hull = [grp("body", skin)]
    fin = grp("fin", [grp("blade", [prism("p", [(-.14, 1.22), (.19, 1.28), (-.02, 1.60), (-.22, 1.76), (-.14, 1.55)], .075, BK)]),
                      ball("pierce", [-.065, 1.47, 0], [.085, .13, .4], BK, mode="sub")])
    fin_paint = [grp("fin_ring", [grp("o", [ovoid("a", [-.065, 1.47, 0], .14, .19, RD, .092)]), ovoid("i", [-.065, 1.47, 0], .10, .15, RD, .3, mode="sub")])]
    flukes = grp("tail", [prism("lobe_a", [(-.33, .70), (-.27, .66), (-.40, .49), (-.58, .47), (-.48, .60)], .085, BK), prism("lobe_b", [(-.30, .70), (-.23, .68), (-.06, .57), (.04, .42), (-.20, .52)], .085, BK)])
    pect = grp("flipper", [sp("f", [(.14, 1.02, .12, .062), (.11, .88, .23, .070), (.02, .74, .30, .040)], BK, 0)], mirror="z")
    flip_paint = grp("flip_dot", [ball("r", [.115, .875, .285], [.085, .115, .05], RD), ball("t", [.115, .875, .307], [.040, .056, .034], WH)], mirror="z")
    P = lambda n, outline, c, rise: paint(n, skin, outline, c, rise)
    A_ = lambda n, x, y, w, h, c, a=0, d=.6: ovoid(n, [x, y, 0], w, h, c, d, (0, 0, a))
    paints = [P("belly", [prism("b", [(-.24, .66), (-.05, .78), (.30, .94), (.60, 1.04), (.72, 1.03), (.55, .84), (.10, .72)], .6, WH)], WH, .004),
              P("mouth", [sp("m", [(.36, 1.06, .0, .02), (.50, 1.075, 0, .02), (.70, 1.11, 0, .02)], RD)] if False else [box("m", [.55, 1.085, 0], [.30, .045, .6], RD, rotate=[0, 0, 9], round=.6)], RD, .007),
              P("teeth", [box(f"t{i}", [.47+i*.05, 1.075+i*.008, 0], [.022, .026, .6], WH, rotate=[0, 0, 45]) for i in range(4)], WH, .010),
              P("eye_white", [A_("w", .38, 1.19, .17, .11, WH, 8)], WH, .008), P("eye_line", [A_("l", .385, 1.185, .105, .072, BK, 8)], BK, .011),
              P("eye_field", [A_("f", .385, 1.182, .078, .048, TQ, 8)], TQ, .014), P("iris", [cyl("i", [.385, 1.18, 0], .020, .6, BK, axis="z")], BK, .017),
              P("brow", [box("b", [.37, 1.27, 0], [.18, .035, .6], RD, rotate=[0, 0, 4], round=.7)], RD, .008),
              P("ovoid_ring", [A_("r", .08, 1.09, .23, .18, RD, 28)], RD, .006), P("ovoid_white", [A_("w", .08, 1.09, .165, .12, WH, 28)], WH, .009),
              P("ovoid_core", [A_("c", .085, 1.085, .095, .068, BK, 28)], BK, .012), P("ovoid_dot", [A_("d", .09, 1.08, .045, .033, TQ, 28)], TQ, .015),
              P("u_back", [grp("u", [A_("o", -.13, .93, .16, .19, RD, 142), box("s", [-.11, .955, 0], [.065, .16, 1], RD, mode="sub", rotate=[0, 0, -38], round=.9)])], RD, .007),
              P("u_tail", [grp("u", [A_("o", -.23, .79, .09, .12, WH, 150), box("s", [-.215, .81, 0], [.035, .09, 1], WH, mode="sub", rotate=[0, 0, -30], round=.9)])], WH, .007)]
    tail_paint = [grp("tp", [ovoid("a", [-.45, .54, 0], .10, .065, RD, .10, (0, 0, 25)), ovoid("b", [-.09, .56, 0], .10, .065, RD, .10, (0, 0, -38))])]
    # post
    post = [lathe("shaft", [0, 0, 0], [[.20, .10], [.165, .16], [.14, .30], [.125, .62], [.145, .66], [.13, .76]], CD),
            cyl("base", [0, .055, 0], .29, .11, CDD, round=.25), cyl("collar", [0, .60, 0], .155, .05, RD, round=.3), cyl("collar2", [0, .17, 0], .178, .045, BK, round=.3)]
    post += [grp(f"gouge{j}", [ball("g", [0, 0, 0], [.035, .085, .03], CD2, mode="sub")], at=[0, .25+j*.12, 0], rotate=[0, j*25, 0], mode="sub", repeat=None) for j in range(0)]
    post += [ball(f"gouge{i}", R(polar(.150-.02*(i % 3)*.5, i*2.39996, .23+(i % 7)*.05)), [.04, .085, .04], CD2, mode="sub", blend=.004) for i in range(20)]
    post += [grp("face", [ovoid("eo", [.050, .47, .120], .078, .058, BK, .05), ovoid("ew", [.050, .47, .132], .052, .036, WH, .04), ball("ir", [.050, .47, .150], .024, BK)], mirror="x"),
             ovoid("mo", [0, .34, .128], .16, .07, RD, .06), box("mp", [0, .34, .16], [.12, .012, .03], BK)]
    wood = [grp("post", post), grp("whale", [*hull, fin, *fin_paint, flukes, *tail_paint, pect, flip_paint, *paints]), sp("support", [(0, .66, 0, .085), (-.02, .80, 0, .075), (-.04, .96, 0, .070)], CD)]
    return ("Carved cedar orca leaping from a post. Mass: one arched whale body flattened from the side. Cut: the pierced dorsal fin, gouge scoops round the post. Added: flukes, side flippers. Paint: crest forms (ovoid joint, eye, U forms, toothed mouth, white belly) in black, red, white and blue-green. A small face on the post.",
            tags("statue", ["orca carving", "killer whale", "whale statue", "carved orca", "crest carving"], {"Wood": M("cedar", finish=["carved", "painted"])}, depicts="orca"),
            [L("Wood", wood, .55)])


@design(FN+"statues/statue_watchmen")
def watchmen():
    CD, CD2, CDD, BK, RD, WH, TQ = "#9a5f36", "#ad7246", "#5a331d", "#27211d", "#a63a2b", "#e2d6b8", "#3f9a92"
    beam = [cyl("log", [0, .24, 0], .14, 1.30, CD, axis="x", round=.08), cyl("ring", [.65, .24, 0], .085, .04, CDD, axis="x", mode="seam", blend=.012, mirror="x"),
            box("seat_flat", [0, .43, 0], [1.6, .14, .5], CD, mode="sub"),
            grp("block", [box("b", [.45, .07, 0], [.18, .15, .32], CDD, round=.12)], mirror="x")]
    beam += [ball(f"adze{i}", [-.58+i*.105, .24+.075*((i % 3)-1), .138-.022*abs((i % 3)-1)], [.11, .030, .022], CD2, mode="sub", blend=.006) for i in range(12)]
    def man(n, x, yaw, mid):
        c = CD2 if mid else CD
        body = [ball("hips", [0, .395, -.03], [.23, .14, .20], c), sp("torso", [(0, .41, -.035, .095), (0, .52, -.03, .10), (0, .59, -.025, .085)], c, .02),
                sp("thigh", [(.060, .40, -.02, .058), (.082, .53, .115, .044)], c, .012, mirror="x"),
                sp("shin", [(.082, .53, .118, .042), (.074, .40, .135, .030), (.072, .31, .145, .028)], c, .008, mirror="x"),
                ball("foot", [.072, .295, .165], [.060, .046, .095], c, mirror="x"),
                sp("arm", [(.095, .60, -.025, .040), (.145, .50, .040, .034), (.088, .545, .130, .026)], c, .008, mirror="x"),
                ball("hand", [.084, .548, .146], [.052, .046, .048], c, mirror="x")]
        cuts = [box(f"finger{i}", [.070+i*.014, .548, .17], [.004, .05, .03], CDD, mode="sub", mirror="x") for i in range(3)]
        cuts += [box("toes", [.072, .295, .212], [.004, .05, .02], CDD, mode="sub", mirror="x")]
        cuff = [grp("cuff", [cyl("c", [0, 0, 0], .034, .028, RD, round=.3)], at=[.104, .535, .108], rotate=[68, -32, 0], mirror="x")]
        ov = lambda n, x, y, z, w, h, col, d=.03, a=0: ovoid(n, [x, y, z], w, h, col, d, (0, 0, a), **({"mirror": "x"} if x else {}))
        head = [ball("skull", [0, .715, -.01], [.185, .20, .17], c), box("face_block", [0, .69, .040], [.165, .155, .09], c, round=.45, blend=.02),
                sp("brow", [(.006, .740, .090, .015), (.040, .752, .088, .017), (.074, .736, .066, .012)], BK, 0, mirror="x"),
                ov("eye_line", .038, .714, .075, .056, .036, BK), ov("eye_white", .038, .714, .083, .044, .026, WH), ball("iris", [.036, .714, .097], [.018, .018, .014], BK, mirror="x"),
                sp("nose", [(0, .725, .086, .010), (0, .680, .110, .018)], c, .006), ball("wing", [.017, .678, .095], [.022, .020, .022], c, blend=.004, mirror="x"),
                ov("cheek_u", .064, .668, .068, .030, .036, TQ if mid else RD),
                ov("lips", 0, .645, .078, .082, .040, RD, .035), box("part", [0, .645, .096], [.060, .008, .02], BK),
                ball("ear", [.092, .705, -.005], [.028, .062, .045], c, mirror="x"), ball("ear_in", [.107, .705, -.005], [.012, .028, .022], RD, mirror="x")]
        hat = [cyl("brim", [0, .795, -.01], .115, .030, BK, round=.3), cyl("crown", [0, .835, -.01], .072, .07, c)]
        for i in range(4):
            y = .875+i*.055; rr = .060-i*.004
            hat += [cyl(f"ring{i}", [0, y, -.01], rr, .040, (RD, c, BK, c)[i] if mid else (c, c, c, c)[i], round=.35), cyl(f"neck{i}", [0, y+.027, -.01], rr*.66, .03, CDD)]
        hat.append(cyl("top", [0, 1.095, -.01], .040, .025, BK, round=.4))
        return grp(n, [grp("body", body+cuts), *cuff, grp("head", head+hat, at=[0, -.004, 0])], at=[x, 0, 0], rotate=[0, yaw, 0])
    men = [man("left", -.41, -24, False), man("mid", 0, 0, True), man("right", .41, 24, False)]
    return ("Three watchmen carved in cedar. Mass: three crouching men side by side on an adzed beam, knees up, hands on knees, heads turned outward. Cut: fingers, adze scoops, the flat seat. Added: tall hats of stacked rings. Paint: black brows and eyes, red lips and cuffs.",
            tags("statue", ["watchmen", "watchman figures", "three watchmen", "totem figures", "carved men", "guardian statues"], {"Wood": M("cedar", finish=["carved", "painted"])}, depicts="watchman"),
            [L("Wood", [grp("beam", beam), *men], .6)])


@design(FN+"fishing/weir_fish")
def weir():
    ST, ST2, WI, WI2, TIP, TIE, LOG = "#7a5434", "#65452b", "#a88452", "#8f6e42", "#c9a876", "#d8c29a", "#8a6540"
    rng = random.Random(17); stakes, weave, ties = [], [], []
    apex_x, apex_z = .34, -.95
    def stake(n, x, z, h, r, lean=(0, 0)):
        stakes.append(sp(n, [(x, 0, z, r*1.05), (x+lean[0]*.5, h*.55, z+lean[1]*.5, r), (x+lean[0], h, z+lean[1], r*.82)], (ST, ST2)[len(stakes) % 2]))
        stakes.append(ball(n+"t", [x+lean[0], h+.02, z+lean[1]], [r*1.7, r*2.6, r*1.7], TIP))
    for sg in (-1, 1):
        a = V(sg*1.75, 0, 1.55); b = V(sg*apex_x, 0, apex_z); d = b-a; Ln = np.linalg.norm(d); d /= Ln; nn = V(d[2], 0, -d[0]); m = 10
        for i in range(m):
            p = a+d*Ln*i/(m-1); stake(f"s{sg}_{i}", float(p[0]), float(p[2]), 1.05+rng.uniform(-.08, .17), .05, (rng.uniform(-.03, .03), rng.uniform(-.03, .03)))
            if i % 3 == 1: ties.append(rod(f"tie{sg}_{i}", (p[0], .815, p[2]), (p[0], .885, p[2]), .082, TIE, round=.3))
        for row in range(7):
            pts = []
            for i in range(2*m-1):
                p = a+d*Ln*i/(2*m-2); off = 0 if i % 2 else .058*(1 if (i//2+row) % 2 else -1)
                q = p+nn*off; pts.append((float(q[0]), .11+row*.125+rng.uniform(-.012, .012), float(q[2]), .036))
            weave.append(sp(f"w{sg}_{row}", pts, (WI, WI2)[row % 2]))
    # trap box at the point
    cz = -1.50; W_, D_, H = .84, 1.02, .78; trap = []
    for x in (-W_/2, W_/2):
        for j, z in enumerate((cz-D_/2, cz, cz+D_/2)): stake(f"box{x}{j}", x, z, H+.14, .052)
        for y in (.12, .31, .50, .69): trap.append(rod(f"side{x}{y}", (x*1.04, y, cz-D_/2-.06), (x*1.04, y, cz+D_/2+.06), .040, WI if y in (.12, .50) else WI2))
    for y in (.12, .31, .50, .69): trap.append(rod(f"back{y}", (-W_/2-.06, y, cz-D_/2-.03), (W_/2+.06, y, cz-D_/2-.03), .040, WI2 if y in (.12, .50) else WI))
    for i in range(6): trap.append(rod(f"floor{i}", (-W_/2+.07+i*.14, .09, cz-D_/2), (-W_/2+.07+i*.14, .09, cz+D_/2), .038, LOG))
    for x in (.29, .37):
        trap.append(rod(f"throat{x}", (x, .10, cz+D_/2), (x*.5, .10, cz+.20), .030, ST, mirror="x") if False else rod(f"throat{x}", (x, .42+(x-.29)*3, cz+D_/2+.04), (.12, .42+(x-.29)*3, cz+.12), .028, TIP))
    trap += [rod("throat_l", (-.36, .50, cz+D_/2+.04), (-.12, .50, cz+.12), .028, TIP), rod("throat_l2", (-.29, .42, cz+D_/2+.04), (-.12, .42, cz+.12), .028, TIP)]
    lid = [rod(f"lid_{i}", (-W_/2+.02+i*.133, H+.035, cz-D_/2+.02), (-W_/2+.02+i*.133, H+.035, cz+D_/2-.02), .048, (LOG, WI)[i % 2]) for i in range(7)]
    lid += [rod(f"lid_bar{z}", (-W_/2-.01, H+.09, cz+z), (W_/2+.01, H+.09, cz+z), .034, ST2) for z in (-.3, .3)]
    return ("Fish weir. Mass: two fences of driven stakes making a V that opens to the front, closing on a slatted trap box. Repeats: stakes with pointed tops, withies woven alternately round them, lashings. Added: throat sticks inside the trap and a loose slatted lid.",
            tags("weir", ["fish weir", "fish trap", "salmon weir", "fish fence", "stake trap"], {"Wood": M("cedar"), "Wicker": M("wicker"), "Rope": M("spruce_root"), "Wood_lid": M("cedar")},
                 parts={"lid": {"layers": ["Wood_lid"], "joint": "loose"}}, setting=["harbour"]),
            [L(n_, [grp("turn", [grp("all", sh+([box("ground", [0, -1, 0], [9, 2, 9], ST, mode="sub")] if n_ == "Wood" else []))], rotate=[0, 40, 0])], r_) for n_, sh, r_ in (("Wood", stakes, .9), ("Wicker", weave+trap, .9), ("Rope", ties, .95), ("Wood_lid", lid, .9))])


@design(FN+"fishing/rake_eulachon")
def rake():
    CD, CD2, CDD, BONE, BONE2, BK, RD = "#a26a3e", "#8a5530", "#4a2a18", "#e6dcc0", "#cdbf9c", "#27211d", "#a63a2b"
    shaft = [sp("shaft", [(0, .05, 0, .027), (0, .45, 0, .024), (0, .60, 0, .029)], CD), ball("knob", [0, .052, 0], [.095, .10, .075], CD2), box("knob_floor", [0, -.5, 0], [1, 1.004, 1], CD, mode="sub")]
    blade = grp("blade", [prism("p", [(-.030, .56), (.030, .56), (.062, .76), (.062, 1.74), (.026, 1.84), (-.026, 1.84), (-.074, 1.68), (-.074, .82)], .056, CD),
                          box("ridge_l", [-.018, 1.22, .036], [.008, 1.06, .03], CDD, mode="sub"), box("ridge_b", [-.018, 1.22, -.036], [.008, 1.06, .03], CDD, mode="sub"),
                          box("bevel", [-.102, 1.25, .045], [.07, 1.4, .05], CD2, mode="sub", rotate=[0, -35, 0], mirror="z")])
    carve = []
    for s in (1, -1):
        carve += [ovoid(f"o{s}", [-.004, .80, s*.022], .072, .098, BK, .016), ovoid(f"w{s}", [-.004, .80, s*.028], .050, .068, RD, .014), ovoid(f"c{s}", [-.004, .805, s*.033], .028, .038, BK, .012),
                  box(f"band{s}", [0, .68, s*.024], [.072, .022, .014], RD), box(f"band2{s}", [0, .645, s*.022], [.062, .014, .014], BK)]
    wraps = [cyl(f"grip{i}", [0, .28+i*.036, 0], .033, .022, CDD, round=.4) for i in range(5)]
    teeth = []
    for i in range(20):
        y = .95+i*.043
        teeth.append(sp(f"tooth{i}", [(.040, y, 0, .0180), (.115, y+.004, 0, .0150), (.175, y+.028, 0, .0075)], (BONE, BONE2)[i % 2]))
    return ("Herring rake. Mass: a long flat paddle-like blade on a round grip with a knob, standing on end. Repeats: a close row of pointed bone teeth up one edge. Cut: a groove along the blade and bevelled edges. Added: painted crest eye and bands, carved grip rings.",
            tags("fish_rake", ["herring rake", "eulachon rake", "fishing rake", "rake", "fishing tool", "paddle"], {"Wood": M("cedar", finish=["carved", "painted"]), "Bone": M("bone")}, mount="held", setting=["harbour"]),
            [L("Wood", [*shaft, blade, *carve, *wraps], .6), L("Bone", [fine("teeth", teeth, 3)], .4)])


@design(FNA+"house_pit_interior")
def pithouse():
    SO, SO2, SO3, LG, LG2, END, ST, ST2, DK, GR, GR2 = "#6e5138", "#5f4530", "#7d5f42", "#8a6040", "#75502f", "#bd9466", "#8f8d84", "#76736b", "#231a12", "#6f7a3c", "#86904a"
    rng = random.Random(23)
    prof = [[3.00, 0], [2.82, .22], [2.30, .80], [1.62, 1.38], [1.00, 1.78], [.62, 1.94], [.45, 1.97]]
    rr_ = [p[0] for p in prof][::-1]; yy_ = [p[1] for p in prof][::-1]
    front = lambda c: grp("porch_cut", [box("door", [0, .66, 2.6], [.96, 1.32, 2.4], DK), box("face", [0, 1.5, 3.47], [4.4, 4, 2.4], c)], mode="sub")
    soil = [lathe("mound", [0, 0, 0], prof, SO)]
    for i in range(34):
        a = i*2.39996; t = (i+.5)/34; r = 2.7-2.0*t; y = float(np.interp(r, rr_, yy_)); s = rng.uniform(.55, .95)
        soil.append(ball(f"clod{i}", R(polar(r-.16, a, y-.10)), [s, s*.34, s], (SO, SO2, SO3)[i % 3], blend=.14))
    soil += [front(SO2), cyl("hole", [0, 2.0, 0], .42, 1.4, DK, mode="sub", blend=.03), box("floor", [0, -1, 0], [9, 2, 9], SO, mode="sub")]
    wood = []
    for s in (-1, 1):
        wood += [rod(f"post{s}", (s*.58, 0, 2.38), (s*.57, 1.52, 2.38), .115, LG2, round=.1), rod(f"post_cap{s}", (s*.57, 1.51, 2.38), (s*.57, 1.54, 2.38), .08, END),
                 rod(f"slant{s}", (s*1.95, .08, 2.34), (s*.66, 1.42, 2.34), .10, LG)]
        for i in range(5):
            y = .14+i*.24; x1 = .66+1.28*(1-(y-.08)/1.34)
            wood += [rod(f"crib{s}{i}", (s*.52, y, 2.27), (s*(x1+.06), y+rng.uniform(-.015, .015), 2.26), .11*rng.uniform(.92, 1.06), (LG, LG2)[i % 2], round=.1),
                     rod(f"cribend{s}{i}", (s*(x1+.05), y, 2.26), (s*(x1+.085), y, 2.26), .072, END)]
    wood += [rod("lintel", (-.86, 1.45, 2.40), (.86, 1.47, 2.40), .12, LG), rod("lintel_end", (.85, 1.47, 2.40), (.89, 1.47, 2.40), .08, END, mirror="x"),
             *[rod(f"roof{i}", (x, 1.56, 2.50), (x, 1.62, 1.5), .09, (LG2, LG)[i % 2]) for i, x in enumerate((-.45, -.27, -.09, .09, .27, .45))]]
    for i in range(10):
        a = i*math.pi/5; p, q = polar(.56, a-.42, 1.98+.05*(i % 2)), polar(.56, a+.42, 1.98+.05*(i % 2))
        wood.append(rod(f"collar{i}", p, q, .075, (LG, LG2)[i % 2], round=.2))
    stones = []
    for s in (-1, 1):
        for i in range(7):
            t = i/6; x = s*(2.12-1.30*t); y = .12+1.34*t; z = 2.34-.02*t
            stones.append(rough(f"stone{s}{i}", (x+s*.01, y, z-.02), [.36, .28, .36], (ST, ST2)[i % 2], 40+i+(s > 0)*9, rot=rng.uniform(0, 90)))
        stones.append(rough(f"foot{s}", (s*2.30, .12, 2.12), [.42, .30, .40], ST2, 61+(s > 0), rot=30))
        stones.append(rough(f"foot_in{s}", (s*1.55, .09, 2.46), [.30, .22, .28], ST, 71+(s > 0), rot=70))
    grass = []
    for i in range(34):
        a = i*2.39996+.5; t = (i+.5)/34; r = 2.98-1.0*t; y = float(np.interp(r, rr_, yy_))
        if math.cos(a) > .55: continue
        p = polar(r-.04, a, y+.01)
        grass.append(grp(f"tuft{i}", [ball(f"b{j}", [rng.uniform(-.12, .12), .045, rng.uniform(-.14, .14)], [.085, .20, .085], (GR, GR2)[j % 2], rotate=[rng.uniform(-35, 35), 0, rng.uniform(-35, 35)]) for j in range(4)]+[ball("mat", [0, -.01, 0], [.46, .13, .46], GR)], at=R(p)))
    ladder = [grp("notched", [cyl("log", [0, 1.45, 0], .115, 2.9, LG, round=.15), *[box(f"notch{i}", [0, .42+i*.34, .15], [.4, .13, .13], END, mode="sub", rotate=[45, 0, 0]) for i in range(8)],
                              box("fork", [0, 2.92, 0], [.07, .34, .4], LG2, mode="sub", rotate=[0, 0, 0])], at=[0, .03, .30], rotate=[-10, 0, 0])]
    return ("Pit house (reference first_nations_large 2.5, with the brief's notched log ladder). Mass: low earth-covered cone over a pit, hollow. Cut: entrance face and doorway, smoke hole. Added: log-cribbed front between posts and slanting beams edged with field stones, lintel and roof poles, a log collar at the smoke hole, grass tufts; the notched ladder log stands up through the hole.",
            tags("pit_house", ["pit house", "pithouse", "quiggly", "earth lodge", "earth covered house", "underground house"], {"Soil": M("soil", hollow=True), "Wood": M("log"), "Stone": M("stone"), "Grass": M("grass"), "Wood_ladder": M("log")},
                 sockets={"smoke": {"for": "smoke", "at": [0, 2.1, -.15], "size": .6}}, parts={"ladder": {"layers": ["Wood_ladder"], "joint": "loose"}}, setting=["home", "camp"]),
            [L("Soil", soil, .98), L("Wood", wood, .9), L("Stone", stones, .9), L("Grass", grass, .97), L("Wood_ladder", ladder, .85)])


@design(FN+"monuments/inukshuk_stone")
def inukshuk():
    C = ("#8f8d84", "#7c7a72", "#9b968a", "#6f6e68"); k = []
    def st(n, at, size, seed, ci, rz=0, ry=0): k.append(grp(n, [chunk("s", [0, 0, 0], size, C[ci], random.Random(seed), cuts=9, round_=.22)], at=list(at), rotate=[0, ry, rz]))
    st("leg_l1", (-.31, .17, 0), [.40, .36, .46], 2, 0, 0, 8); st("leg_l2", (-.30, .46, .0), [.34, .28, .40], 3, 2, 3, -10); st("leg_l3", (-.28, .68, 0), [.36, .22, .42], 4, 1, -2, 6)
    st("leg_r1", (.31, .14, .01), [.44, .30, .48], 5, 1, 0, -14); st("leg_r2", (.29, .39, 0), [.34, .26, .42], 6, 3, -4, 12); st("leg_r3", (.28, .64, 0), [.33, .30, .40], 7, 0, 3, -5)
    st("hip", (0, .86, 0), [1.08, .22, .50], 8, 2, 1.5, 3)
    st("waist", (.02, 1.06, 0), [.52, .24, .42], 9, 0, -3, -8); st("chest", (-.01, 1.29, 0), [.62, .28, .44], 10, 1, 2, 10)
    st("arms", (0, 1.50, 0), [1.52, .19, .42], 12, 3, -2.5, -3)
    st("neck", (.01, 1.66, 0), [.36, .18, .34], 13, 0, 3, 15); st("head", (0, 1.86, .0), [.46, .28, .40], 14, 2, -4, -12)
    k.append(box("floor", [0, -1, 0], [4, 2, 4], C[0], mode="sub"))
    return ("Inukshuk. Mass: flat field stones stacked without mortar into a person: two legs of three, a long hip slab, two body stones, one long arm slab, neck and head. Each stone cut by tilted planes, none square to the next.",
            tags("inukshuk", ["stone marker", "cairn", "stone man", "inuksuk", "trail marker", "stacked stones"], {"Stone": M("granite")}, setting=["road"]),
            [L("Stone", k, .92)])


@design(FNA+"igloo_snow")
def igloo():
    SN, SN2, SN3, GAP, DK, ICE, ICE2 = "#e4ebf0", "#d6e0e9", "#eef2f4", "#b4c3d2", "#3d4d60", "#8fc4d8", "#aad6e4"
    rng = random.Random(31); A, H = 1.55, 1.70
    def E(az, el, r=1.0): return V(math.sin(az)*math.cos(el)*A*r, math.sin(el)*H*r, math.cos(az)*math.cos(el)*A*r)
    tun = lambda c: box("tun_in", [0, .30, 1.6], [.70, .64, 1.5], c)
    core = [ball("in_o", [0, 0, 0], [2*A-.10, 2*H-.10, 2*A-.10], GAP), ball("hollow", [0, 0, 0], [2*A-.46, 2*H-.46, 2*A-.46], DK, mode="sub"),
            grp("door", [tun(DK), cyl("top", [0, .60, 1.6], .35, 1.5, DK, axis="z")], mode="sub"), box("floor", [0, -2, 0], [8, 4, 8], GAP, mode="sub")]
    blocks = []
    az, el, i = .5, .11, 0
    while el < 1.36:
        h = .40-.07*el; rad_ = math.cos(el)*A; w = min(.72, max(.36, rad_*.62))*rng.uniform(.85, 1.15); step = w/max(.2, rad_)
        a = az+step/2; e = el
        n = E(a, e)/V(A*A, H*H, A*A); n /= np.linalg.norm(n); p = E(a, e)*.99
        front_gap = abs((a+math.pi) % (2*math.pi)-math.pi)*rad_ < .46+w/2-.12 and math.sin(e)*H-h/2 < .80
        if not front_gap:
            blocks.append(box(f"block{i}", R(p), [w-.035, h*1.02, .22], (SN, SN2, SN3)[i % 3], round=.22, rotate=frame(n, (0, 1, 0), 0)))
        az += step; el += (h/H)*1.02*step/(2*math.pi)/math.sqrt(max(.25, 1-.4*math.sin(el)**2)); i += 1
    cap = [ball("cap", [0, H-.055, 0], [.74, .22, .74], SN3), ball("vent", [.13, H+.05, -.08], .13, DK, mode="sub")]
    for i in range(14):
        a = i*2*math.pi/14; p = E(a, .015)
        if abs((a+math.pi) % (2*math.pi)-math.pi) > .5: blocks.append(box(f"foot{i}", R(V(p[0], .10, p[2])*V(1.0, 1, 1.0)), [.66, .24, .26], (SN2, SN)[i % 2], round=.3, rotate=[0, round(math.degrees(a), 1), 0]))
    body = [grp("shell", core), grp("blocks", blocks+[ball("inside", [0, 0, 0], [2*A-.46, 2*H-.46, 2*A-.46], DK, mode="sub"), grp("door2", [tun(DK), cyl("top", [0, .60, 1.6], .35, 1.5, DK, axis="z")], mode="sub"), box("floor", [0, -2, 0], [8, 4, 8], GAP, mode="sub")]), grp("cap", cap)]
    tunnel = []
    for j, (z, rr) in enumerate(((1.55, .55), (1.93, .53), (2.31, .52))):
        for i in range(7):
            a = -math.pi/2+i*math.pi/6
            x, y = math.sin(a)*(rr-.04), .50+math.cos(a)*(rr-.04)
            if i in (0, 6):
                tunnel.append(box(f"jamb{j}_{i}", [math.copysign(rr-.04, a), .26, z], [.21, .52, .36], (SN, SN2)[j % 2], round=.22))
                if i == 0: continue
                continue
            tunnel.append(box(f"arch{j}_{i}", [x, y, z+rng.uniform(-.012, .012)], [.285, .21, .36], (SN, SN3, SN2)[(i+j) % 3], round=.22, rotate=[0, 0, round(-math.degrees(a), 1)]))
    tunnel.append(box("tfloor", [0, -1, 0], [8, 2.002, 8], GAP, mode="sub"))
    body.append(grp("tunnel", tunnel))
    wa, we = 0.0, .72; wn = E(wa, we)/V(A*A, H*H, A*A); wn /= np.linalg.norm(wn); wp = E(wa, we)+wn*.085
    body.append(grp("win_recess", [box("r", [0, 0, 0], [.52, .42, .16], GAP, round=.2)], at=R(wp+wn*.05), rotate=frame(wn, (0, 1, 0), 0), mode="sub"))
    ice = [grp("window", [box("pane", [0, 0, 0], [.55, .45, .09], ICE, round=.2), box("facet", [0, 0, .05], [.40, .30, .02], ICE2, round=.2)], at=R(wp-wn*.045), rotate=frame(wn, (0, 1, 0), 0))]
    return ("Snow house. Mass: a hollow dome of snow. Repeats: uneven blocks laid in one rising spiral up to the key block, a ring of foot blocks, three arch rings of blocks for the entrance tunnel. Cut: doorway, vent hole, window recess. Added: a clear ice window over the tunnel.",
            tags("igloo", ["snow house", "igloo", "iglu", "snow hut", "arctic house", "ice house"], {"Snow": M("snow", hollow=True), "Ice": M("ice")}, setting=["home", "camp"]),
            [L("Snow", body, .85), L("Ice", ice, .15)])


@design(FN+"vehicles/sled_dog_loaded")
def sled():
    W, W2, W3, IR, HI, HI2 = "#b08252", "#96683c", "#7a5230", "#5c6064", "#d8c29a", "#8a5a34"
    wood, shoe, lash = [], [], []
    X = .30
    runner = [(X, .075, -1.40, .034), (X, .058, -1.1, .040), (X, .058, .55, .040), (X, .085, .90, .040), (X, .19, 1.16, .036), (X, .37, 1.27, .032), (X, .50, 1.20, .028)]
    wood.append(sp("runner", runner, W3, mirror="x"))
    shoe.append(sp("shoe", [(x, y-.030, z+(.012 if z > 1 else 0), r*.62) for x, y, z, r in runner[:-1]], IR, mirror="x"))
    for i, z in enumerate((-.78, -.30, .18, .66)):
        wood += [rod(f"stan{i}", (X, .07, z), (X*.93, .33, z), .032, W2, mirror="x"), rod(f"cross{i}", (-X-.02, .31, z), (X+.02, .31, z), .032, W2)]
        lash += [rod(f"wrap{i}a", (X*.93, .285, z), (X*.93, .345, z), .048, HI, round=.3, mirror="x"), rod(f"wrap{i}b", (X, .075, z-.035), (X, .075, z+.035), .050, HI, round=.3, mirror="x")]
    wood.append(sp("bed_rail", [(X*.93, .335, -.95, .030), (X*.93, .335, .66, .030), (X*.9, .36, .95, .028), (X*.86, .44, 1.22, .026)], W, mirror="x"))
    for i, x in enumerate((-.19, -.095, 0, .095, .19)):
        wood.append(box(f"slat{i}", [x, .357, -.08], [.080, .028, 1.82], (W, W2)[i % 2], round=.3))
    wood += [sp("handle_post", [(X, .07, -.82, .034), (X*.98, .55, -.95, .030), (X*.95, .98, -1.08, .028)], W, mirror="x"),
             sp("handle_brace", [(X*.93, .33, -.40, .026), (X*.96, .70, -.99, .024)], W2, mirror="x"),
             sp("handlebar", [(-X*.95, .96, -1.08, .028), (-X*.62, 1.085, -1.11, .030), (0, 1.12, -1.12, .030), (X*.62, 1.085, -1.11, .030), (X*.95, .96, -1.08, .028)], W),
             rod("handle_cross", (-X, .66, -.98), (X, .66, -.98), .028, W2),
             sp("brush_bow", [(-X*.86, .44, 1.22, .026), (-X*.55, .34, 1.38, .028), (0, .30, 1.43, .028), (X*.55, .34, 1.38, .028), (X*.86, .44, 1.22, .026)], W),
             rod("front_cross", (-X, .46, 1.215), (X, .46, 1.215), .028, W2)]
    lash += [sp("grip_wrap", [(-X*.45, 1.102, -1.115, .040), (0, 1.12, -1.12, .040), (X*.45, 1.102, -1.115, .040)], HI2),
             sp("bridle", [(-X, .14, 1.12, .016), (-.14, .13, 1.45, .016), (0, .13, 1.58, .016), (.14, .13, 1.45, .016), (X, .14, 1.12, .016)], HI2),
             grp("eye_ring", [cyl("o", [0, .13, 1.585], .045, .022, IR), cyl("i", [0, .13, 1.585], .020, .1, IR, mode="sub")])]
    return ("Dog sled, empty. Mass: two long runners turned up at the front, shod with iron. Repeats: four stanchions with cross pieces, bed slats, rawhide lashings. Added: handlebar on raked posts with braces and a wrapped grip, brush bow, tow bridle. No load or dogs: they are assets of their own.",
            tags("sled", ["dog sled", "dogsled", "sledge", "sleigh", "musher sled", "komatik"], {"Wood": M("lumber"), "Metal": M("iron"), "Hide": M("rawhide")}, setting=["camp", "road"]),
            [L("Wood", wood, .7), L("Metal", shoe+[lash.pop()], .4, .9), L("Hide", lash, .8)])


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
