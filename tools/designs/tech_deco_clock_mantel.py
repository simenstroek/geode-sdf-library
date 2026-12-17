"""Art deco tech: mantel clock, elevator dial, gramophone console. python tools/designs/tech_deco_clock_mantel.py [clock dial gram]"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from render import ROOT
CREAM, CREAM2, BRASS, JADE, RED, CHROME = "#ece0bf", "#d6c391", "#d4a43a", "#2f9a73", "#b8281e", "#cfd6dc"
WAL, WAL2, SLATE, GLASS, SLATE2, BRASS2 = "#a56d3a", "#8a5a2e", "#4d6078", "#a9d2e2", "#6a7f98", "#b88a2c"
R = lambda v: round(v, 4)


def c(n, at, size, col, rot=None, **k):
    o = {"name": n, "brush": "cube", "at": [R(v) for v in at], "size": [R(v) for v in size], "color": col, "blend": 0, "round": k.pop("round", 0.004), **k}
    if rot:
        o["rotate"] = rot
    return o


def zc(n, at, d, depth, col, **k):  # cylinder facing +Z
    return {"name": n, "brush": "cylinder", "at": [R(v) for v in at], "axis": "z", "size": [d, depth, d], "color": col, "blend": 0, "round": k.pop("round", 0.004), **k}


def L(name, shapes, rough, met=0):
    return {"name": name, "roughness": rough, "metallic": met, "shapes": shapes}


def fan(n, cx, cy, z, n_rays, span, r0, ln, w, d, col, plane="z", sgn=1):
    out = []
    for i in range(n_rays):
        a = -span + 2 * span * i / (n_rays - 1)
        r = math.radians(a)
        px, py = -math.sin(r) * (r0 + ln / 2), math.cos(r) * (r0 + ln / 2)
        if plane == "z":
            out.append(c(f"{n}{i}", [cx + px, cy + py, z], [w, ln, d], col, rot=[0, 0, a]))
        else:
            out.append(c(f"{n}{i}", [z, cy + py, cx + sgn * px], [d, ln, w], col, rot=[a * sgn, 0, 0]))
    return out


def clock():
    MB, MT, GL = [], [], []
    MB += [c("plinth", [0, .015, 0], [.5, .03, .2], SLATE), c("step1", [0, .05, 0], [.46, .04, .19], CREAM2),
           c("body", [0, .182, 0], [.38, .2, .16], CREAM),
           c("cap1", [0, .302, 0], [.30, .04, .13], CREAM2), c("cap2", [0, .342, 0], [.22, .04, .10], CREAM),
           c("cap3", [0, .377, 0], [.12, .03, .07], JADE)]
    MT += [c("band", [0, .076, 0], [.47, .012, .195], BRASS), c("pstrip", [0, .015, .104], [.3, .012, .012], BRASS),
           c("fin", [0, .397, 0], [.1, .01, .06], BRASS), c("capb", [0, .322, 0], [.31, .008, .135], BRASS)]
    MB.append(c("sgroove", [0, .05, .095], [.3, .012, .02], JADE, mode="sub", round=0))
    for s in (-1, 1):
        MB.append(c(f"pil{s}", [s * .2, .202, 0], [.05, .24, .15], JADE))
        for y in (.15, .2, .25):
            MB.append(c(f"pg{s}{y}", [s * .225, y, 0], [.02, .02, .09], CREAM2, mode="sub", round=0))
        for y in (.13, .19, .25):  # brass chevrons on the pilaster fronts
            for t in (-1, 1):
                MT.append(c(f"chv{s}{y}{t}", [s * .2 + t * .011, y, .078], [.026, .014, .012], BRASS, rot=[0, 0, t * 35]))
        for y in (.15, .185, .22):  # speed bars between dial and pilaster
            MT.append(c(f"sb{s}{y}", [s * .132, y, .086], [.06, .016, .012], BRASS if y != .185 else RED))
        MT += fan(f"fx{s}", 0, .325, s * .116, 5, 60, 0, .03, .015, .012, BRASS, plane="x", sgn=s)
    MT += fan("ff", 0, .325, .056, 5, 60, 0, .03, .015, .012, BRASS)
    MT += fan("fb", 0, .325, -.056, 5, 60, 0, .03, .015, .012, BRASS)
    # dial
    cy = .185
    MT.append(zc("bez", [0, cy, .093], .17, .03, BRASS))
    MT.append(zc("bezin", [0, cy, .093], .14, .06, BRASS, mode="sub", round=0))
    GL.append(zc("face", [0, cy, .092], .14, .02, "#f3ead2"))
    for k in range(12):
        a = math.radians(30 * k)
        big = k % 3 == 0
        MT.append(c(f"tk{k}", [math.sin(a) * .05, cy + math.cos(a) * .05, .106], [.02 if big else .014, .03 if big else .02, .012], RED if k == 0 else SLATE, rot=[0, 0, -30 * k], round=0.002))
    for nm, th, ln, w, col in (("hh", -60, .04, .018, JADE), ("mh", 60, .056, .014, SLATE)):
        a = math.radians(th)
        MT.append(c(nm, [math.sin(a) * ln / 2, cy + math.cos(a) * ln / 2, .113], [w, ln, .012], col, rot=[0, 0, -th], round=0.002))
    MT.append(zc("hub", [0, cy, .113], .03, .016, BRASS))
    # back: recessed panel, winding boss
    MB.append(c("bpan", [0, .2, -.08], [.24, .12, .02], JADE, mode="sub", round=0))
    MT += [zc("key", [0, .2, -.092], .05, .03, BRASS), zc("keyc", [0, .2, -.108], .03, .012, JADE)]
    MT += [c("bst1", [-.1, .1, -.084], [.05, .014, .012], BRASS), c("bst2", [.1, .1, -.084], [.05, .014, .012], BRASS)]
    return {"layers": [L("Marble", MB, .3), L("Metal", MT, .25, 1), L("Glass", GL, .05)]}


def dial():
    MT, GL = [], []
    cy = .1
    MT += [zc("back", [0, cy, -.09], 1.2, .12, BRASS2), zc("mid", [0, cy, .02], 1.12, .10, BRASS),
           zc("inner", [0, cy, .08], 1.0, .06, CHROME),
           zc("core", [0, cy, .085], .92, .23, SLATE, mode="sub", round=0)]
    for k in range(11):
        th = -80 + 16 * k
        a = math.radians(th)
        MT.append(c(f"nt{k}", [math.sin(a) * .535, cy + math.cos(a) * .535, .05], [.035, .06, .05], SLATE, rot=[0, 0, -th], mode="sub", round=0))
    MT.append(c("half", [0, .5, 0], [3, .8, 3], SLATE, mode="intersect", round=0))
    GL += [zc("face", [0, cy, -.005], .92, .05, "#f3ead2"), c("halfg", [0, .5, 0], [3, .8, 3], SLATE, mode="intersect", round=0)]
    # base
    MT += [c("b1", [0, .025, 0], [1.24, .05, .3], BRASS), c("b2", [0, .078, 0], [1.16, .056, .26], CREAM),
           c("plq", [0, .078, .135], [.3, .035, .02], JADE)]
    for s in (-1, 1):
        MT.append(c(f"bg{s}", [s * .38, .025, .15], [.35, .016, .03], SLATE, mode="sub", round=0))
        for y in (.02, .04, .078):
            MT.append(c(f"be{s}{y}", [s * .62, y, 0], [.03, .012, .2], SLATE, mode="sub", round=0))
    # indicator blocks and pointer
    for k in range(7):
        th = -72 + 24 * k
        a = math.radians(th)
        MT.append(c(f"blk{k}", [math.sin(a) * .36, cy + math.cos(a) * .36, .045], [.1, .09, .06], [RED, JADE, SLATE][k % 3], rot=[0, 0, -th]))
    th = 26
    a = math.radians(th)
    MT.append(c("ptr", [math.sin(a) * .19, cy + math.cos(a) * .19, .09], [.055, .3, .03], RED, rot=[0, 0, -th]))
    MT += [zc("hub", [0, cy, .08], .15, .06, BRASS), zc("boss", [0, cy, .115], .07, .03, JADE)]
    # crown
    MT += [c("cr1", [0, .70, -.02], [.30, .08, .22], BRASS), c("cr2", [0, .76, -.02], [.18, .04, .18], CREAM), c("cr3", [0, .795, -.02], [.08, .03, .14], JADE)]
    MT += fan("cf", 0, .70, .093, 5, 50, 0, .035, .02, .012, SLATE)
    MT += fan("rf", 0, cy, -.16, 9, 80, .08, .35, .05, .02, BRASS)
    return {"layers": [L("Metal", MT, .25, 1), L("Glass", GL, .05)]}


def gram():
    WD, MT, PL = [], [], []
    WD += [c("p1", [0, .02, 0], [.74, .04, .46], WAL2), c("p2", [0, .06, 0], [.70, .04, .43], WAL),
           c("body", [0, .435, 0], [.66, .73, .40], WAL), c("top", [0, .815, 0], [.68, .03, .42], WAL2)]
    for s in (-1, 1):
        WD.append(c(f"cs{s}", [s * .29, .435, .205], [.05, .66, .012], CREAM))
        for y in (.3, .4, .5):
            WD.append(c(f"sl{s}{y}", [s * .33, y, 0], [.02, .024, .26], CREAM2, mode="sub", round=0))
        MT.append(c(f"sbelt{s}", [s * .337, .355, 0], [.014, .03, .40], BRASS))
        WD.append(c(f"door{s}", [s * .155, .215, .21], [.29, .23, .02], WAL2))
        for k in range(5):
            WD.append(c(f"fl{s}{k}", [s * .155 + (k - 2) * .05, .215, .215], [.02, .19, .02], CREAM2, mode="sub", round=0))
        MT.append(c(f"pull{s}", [s * .03, .215, .235], [.03, .1, .03], BRASS))
        MT.append(c(f"stud{s}", [s * .325, .83, .195], [.05, .034, .05], BRASS))
        MT.append(c(f"stud2{s}", [s * .325, .83, -.195], [.05, .034, .05], BRASS))
    MT.append(c("belt", [0, .355, .207], [.67, .03, .014], BRASS))
    WD.append(c("topg", [0, .785, .2], [.5, .012, .02], CREAM2, mode="sub", round=0))
    # controls
    PL.append(c("cplate", [0, .425, .21], [.5, .08, .02], SLATE))
    for x, col in ((-.15, JADE), (0, RED), (.15, JADE)):
        MT.append(zc(f"kr{x}", [x, .425, .225], .07, .02, BRASS))
        PL.append({"name": f"kn{x}", "brush": "cylinder", "at": [x, .425, .235], "axis": "z", "size": [.05, .04, .05], "color": col, "blend": 0, "round": .004})
    # grille: brass ring, cream backing, thick brass bars
    MT.append(zc("gring", [0, .63, .213], .31, .03, BRASS))
    PL.append(zc("gback", [0, .63, .225], .25, .03, CREAM))
    for i in range(6):
        x = -.1 + .04 * i
        ln = 2 * math.sqrt(.115 ** 2 - x * x)
        MT.append(c(f"gb{i}", [x, .63, .245], [.025, ln, .02], BRASS))
    MT.append(c("gbh", [0, .63, .245], [.2, .025, .02], BRASS))
    # back: recessed panel, sunburst
    WD.append(c("bpan", [0, .6, -.2], [.5, .3, .02], JADE, mode="sub", round=0))
    MT += fan("bf", 0, .1, -.205, 9, 70, 0, .22, .04, .02, BRASS)
    # turntable
    cx, cz = -.07, .03
    WD.append({"name": "tgroove", "brush": "cylinder", "at": [cx, .83, cz], "size": [.34, .02, .34], "color": SLATE, "blend": 0, "mode": "sub", "round": 0})
    cyl = lambda n, y, h, d, col, x=cx, z=cz: {"name": n, "brush": "cylinder", "at": [x, R(y), z], "size": [d, h, d], "color": col, "blend": 0, "round": .004}
    MT += [cyl("plat", .84, .02, .29, CHROME), cyl("spin", .875, .05, .03, BRASS), cyl("post", .87, .08, .06, BRASS, .22, -.1)]
    PL += [cyl("rec", .8575, .015, .26, SLATE), cyl("lab", .8685, .008, .08, JADE)]
    px, pz = .22, -.1
    ex, ez = cx + .02, cz - .02
    ln = math.hypot(px - ex, pz - ez)
    ang = math.degrees(math.atan2(-(ez - pz), ex - px))
    MT.append(c("arm", [(px + ex) / 2, .878, (pz + ez) / 2], [ln, .03, .035], BRASS, rot=[0, ang, 0]))
    MT.append(c("head", [ex, .878, ez], [.06, .04, .06], RED))
    # open lid, hinged at the back
    a = -14.0
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    P = lambda lx, ly, lz: [lx, .83 + ly * ca - lz * sa, -.17 + ly * sa + lz * ca]
    WD.append(c("lid", P(0, .15, 0), [.64, .30, .045], WAL, rot=[a, 0, 0]))
    WD.append(c("lidi", P(0, .15, .02), [.5, .2, .012], CREAM2, rot=[a, 0, 0], mode="sub", round=0))
    WD.append(c("lido", P(0, .15, -.02), [.5, .2, .012], WAL2, rot=[a, 0, 0], mode="sub", round=0))
    for k, ly in enumerate((.08, .15, .22)):
        MT.append(c(f"lb{k}", P(0, ly, .024), [.4, .02, .012], BRASS if k != 1 else RED, rot=[a, 0, 0]))
        MT.append(c(f"lo{k}", P(0, ly, -.024), [.012, .1, .012], BRASS, rot=[a, 0, 0]) if False else c(f"lo{k}", P((k - 1) * .12, .15, -.0225), [.03, .2, .012], BRASS, rot=[a, 0, 0]))
    for s in (-1, 1):
        MT.append(c(f"le{s}", P(s * .332, .15, 0), [.025, .30, .05], BRASS, rot=[a, 0, 0]))
    MT.append(c("lcap", P(0, .31, 0), [.69, .024, .055], BRASS, rot=[a, 0, 0]))
    MT.append({"name": "hinge", "brush": "cylinder", "from": [-.3, .83, -.17], "to": [.3, .83, -.17], "radius": .022, "color": BRASS, "blend": 0, "round": .004})
    return {"layers": [L("Wood", WD, .45), L("Metal", MT, .22, 1), L("Plastic", PL, .3)]}


T = {"clock": ("tech_deco_clock_mantel", clock), "dial": ("tech_elevator_dial", dial), "gram": ("tech_gramophone_console", gram)}
BASE = ROOT / "art_deco" / "props" / "tech"
if __name__ == "__main__":
    for k in (sys.argv[1:] or T):
        name, fn = T[k]
        d = BASE / name / "candidates"
        d.mkdir(exist_ok=True)
        nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1)
        json.dump(fn(), open(d / nxt, "w"))
        print(name, nxt)
