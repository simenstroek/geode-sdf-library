"""Art deco: radio tower base, floor torchiere, fan wall sconce. python tools/designs/tech_radio_tower_base.py [tower torch sconce]"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from render import ROOT
CREAM, CREAM2, BRASS, JADE, RED, CHROME = "#ece0bf", "#d6c391", "#d4a43a", "#2f9a73", "#b8281e", "#cfd6dc"
SLATE, SLATE2, BRASS2, AMBER, FROST = "#4d6078", "#6a7f98", "#b88a2c", "#ffd98a", "#e9efe6"
R = lambda v: round(v, 4)


def c(n, at, size, col, rot=None, **k):
    o = {"name": n, "brush": "cube", "at": [R(v) for v in at], "size": [R(v) for v in size], "color": col, "blend": 0, "round": k.pop("round", 0.004), **k}
    if rot:
        o["rotate"] = rot
    return o


def cyl(n, at, d, h, col, axis="y", **k):
    sz = {"y": [d, h, d], "z": [d, h, d], "x": [h, d, d]}[axis]
    o = {"name": n, "brush": "cylinder", "at": [R(v) for v in at], "size": sz, "color": col, "blend": 0, "round": k.pop("round", 0.004), **k}
    if axis != "y":
        o["axis"] = axis
    return o


def lathe(n, at, prof, col, **k):
    return {"name": n, "brush": "lathe", "at": list(at), "profile": prof, "color": col, "blend": 0, "round": 0.004, **k}


def grp(n, kids, at=(0, 0, 0), **k):
    return {"name": n, "at": list(at), "children": kids, **k}


def L(name, shapes, rough, met=0, **k):
    return {"name": name, "roughness": rough, "metallic": met, "shapes": shapes, **k}


def sunburst(n, cx, cy, z, rays, span, r0, ln, w, d, col):
    out = []
    for i in range(rays):
        a = -span + 2 * span * i / (rays - 1)
        r = math.radians(a)
        out.append(c(f"{n}{i}", [cx - math.sin(r) * (r0 + ln / 2), cy + math.cos(r) * (r0 + ln / 2), z], [w, ln, d], col, rot=[0, 0, a]))
    return out


def tower():
    ST, MT = [], []
    # stepped plinth
    ST += [c("s1", [0, .1, 0], [1.8, .2, 1.8], SLATE), c("s2", [0, .3, 0], [1.6, .2, 1.6], CREAM2), c("body", [0, .95, 0], [1.1, 1.1, 1.1], CREAM),
           c("t1", [0, 1.6, 0], [.98, .2, .98], CREAM2), c("t2", [0, 1.8, 0], [.76, .2, .76], CREAM), c("t3", [0, 1.95, 0], [.5, .1, .5], JADE)]
    MT += [c("bandA", [0, .21, 0], [1.64, .03, 1.64], BRASS), c("bandB", [0, 1.505, 0], [1.02, .03, 1.02], BRASS), c("bandC", [0, 1.71, 0], [.8, .03, .8], BRASS)]
    # four corner piers with flutes, caps
    for sx in (-1, 1):
        for sz in (-1, 1):
            p = f"p{sx}{sz}"
            ST.append(c(p, [sx * .56, .98, sz * .56], [.34, 1.16, .34], CREAM2))
            ST.append(c(p + "c", [sx * .56, 1.6, sz * .56], [.4, .06, .4], JADE))
            MT.append(c(p + "b", [sx * .56, .42, sz * .56], [.4, .04, .4], BRASS))
            for o in (-.08, 0, .08):
                ST.append(c(f"{p}fx{o}", [sx * .72, .98, sz * .56 + o], [.05, .98, .05], CREAM, mode="sub", round=0))
                ST.append(c(f"{p}fz{o}", [sx * .56 + o, .98, sz * .72], [.05, .98, .05], CREAM, mode="sub", round=0))
    # faces: each side gets a recessed jade panel with brass sunburst, speed-line bars, plinth bands
    for i, a in enumerate((0, 90, 180, 270)):
        ks, km = [], []
        ks += [c("pan", [0, .98, .55], [.5, .86, .06], JADE, mode="sub", round=0),
               c("g1", [0, .46, .56], [.9, .02, .04], SLATE, mode="sub", round=0),
               c("g2", [0, .17, .91], [1.4, .02, .04], SLATE, mode="sub", round=0),
               c("g3", [0, .37, .81], [1.2, .02, .04], SLATE, mode="sub", round=0),
               c("g4", [0, 1.72, .39], [.5, .02, .04], SLATE, mode="sub", round=0)]
        km += sunburst("ray", 0, .66, .575, 7, 70, .05, .32, .07, .05, BRASS)
        km += [cyl("hub", [0, .66, .585], .16, .06, RED, axis="z"), cyl("hubb", [0, .66, .62], .09, .04, BRASS, axis="z")]
        km += [c("sb1", [0, .55, .55], [.1, .02, .04], BRASS), c("sb2", [0, 1.3, .565], [.4, .03, .02], BRASS)]
        for t in (-1, 1):
            km += [c(f"bar{t}{y}", [t * .82, y, .83], [.3, .04, .05], BRASS if y != .3 else RED) for y in (.1, .3)] if False else []
            km += [c(f"chv{t}{k}", [t * .17, 1.4 + 0.0, .565], [.2, .035, .02], BRASS, rot=[0, 0, -t * 30]) for k in (0,)]
            km += [c(f"spd{t}{k}", [t * .28, 1.38 - k * .06, .565], [.2, .025, .02], RED if k == 1 else BRASS) for k in (0, 1, 2)] if False else []
        ST.append(grp(f"fs{i}", ks, rotate=[0, a, 0]))
        MT.append(grp(f"fm{i}", km, rotate=[0, a, 0]))
    # mast stub, fins, collar
    MT += [cyl("mast", [0, 2.35, 0], .24, .72, BRASS), cyl("collar", [0, 2.12, 0], .34, .1, CHROME), cyl("collar2", [0, 2.02, 0], .42, .06, BRASS2),
           cyl("cap", [0, 2.7, 0], .3, .08, CHROME), cyl("tip", [0, 2.78, 0], .14, .08, RED)]
    for i, a in enumerate((0, 90, 180, 270)):
        MT.append(grp(f"fin{i}", [c("fin", [.22, 2.22, 0], [.07, .46, .22], BRASS, rot=[0, 0, -18]), c("fb", [.3, 2.03, 0], [.2, .06, .28], BRASS2)], rotate=[0, a, 0]))
    return {"layers": [L("Stone", ST, .45), L("Metal", MT, .25, 1)]}


def torch():
    MB, MT, GL, GW = [], [], [], []
    MB += [c("b1", [0, .03, 0], [.5, .06, .5], SLATE), c("b2", [0, .09, 0], [.42, .06, .42], CREAM2), c("b3", [0, .16, 0], [.32, .08, .32], CREAM),
           c("b4", [0, .22, 0], [.24, .04, .24], JADE)]
    MT += [c("trim1", [0, .065, 0], [.46, .02, .46], BRASS), c("trim2", [0, .125, 0], [.36, .02, .36], BRASS)]
    for i, a in enumerate((0, 90, 180, 270)):
        ks = [c("cv1", [-.08, .03, .252], [.2, .03, .02], BRASS, rot=[0, 0, 28]), c("cv2", [.08, .03, .252], [.2, .03, .02], BRASS, rot=[0, 0, -28])]
        kr = [c("red", [0, .09, .212], [.22, .03, .02], RED), c("grv", [0, .16, .162], [.2, .016, .03], JADE, mode="sub", round=0)]
        MB.append(grp(f"br{i}", kr, rotate=[0, a, 0]))
        MB.append(c(f"foot{i}", [math.cos(math.radians(a + 45)) * .24, .008, math.sin(math.radians(a + 45)) * .24], [.06, .016, .06], SLATE))
    # fluted shaft
    MB.append(lathe("shaft", [0, .7, 0], [[.1, -.46], [.095, -.2], [.115, .0], [.095, .2], [.1, .46]], CREAM))
    for k in range(8):
        a = math.radians(45 * k)
        MB.append(cyl(f"fl{k}", [math.cos(a) * .117, .7, math.sin(a) * .117], .036, .76, JADE, mode="sub", round=0))
    MT += [lathe("neck", [0, .27, 0], [[.1, -.03], [.14, -.01], [.13, .03], [.09, .035]], BRASS), lathe("ring1", [0, .95, 0], [[.09, -.03], [.15, -.015], [.15, .02], [.09, .03]], BRASS),
           lathe("ring2", [0, 1.1, 0], [[.09, -.025], [.13, -.015], [.13, .02], [.09, .025]], CHROME)]
    # cup, glass dome, glow
    MT += [lathe("cup", [0, 1.32, 0], [[.07, -.2], [.12, -.16], [.22, -.08], [.3, .0], [.31, .06], [.31, .1]], BRASS)]
    MT += [lathe("lip", [0, 1.44, 0], [[.3, -.03], [.34, -.02], [.34, .03], [.3, .04]], BRASS2)]
    GL += [lathe("dome", [0, 1.46, 0], [[.3, 0], [.31, .06], [.27, .15], [.19, .22], [.08, .26], [.0, .27]], FROST)]
    GW += [lathe("band", [0, 1.55, 0], [[.3, -.02], [.32, -.01], [.32, .02], [.3, .03]], AMBER), lathe("tip", [0, 1.73, 0], [[.0, 0], [.06, .006], [.07, .03], [.0, .06]], AMBER)]
    MT += [cyl("fin", [0, 1.79, 0], .07, .04, BRASS)]
    for k in range(8):
        a = 45 * k + 22.5
        MT.append(c(f"rib{k}", [math.cos(math.radians(a)) * .34, 1.46, math.sin(math.radians(a)) * .34], [.05, .07, .05], RED))
    return {"layers": [L("Marble", MB, .3), L("Metal", MT, .25, 1), L("Glass", GL, .1), L("Glow", GW, .2)]}


def sconce():
    MT, GL, GW = [], [], []
    # half-fan backplate: ellipse cut at the floor of the plate; wall side at z 0
    plate = grp("plate", [cyl("pe", [0, .3, .05], .62, .1, BRASS, axis="z", size=[.62, .1, 1.0]), c("pcut", [0, .5, .05], [1, 1, .3], BRASS, mode="intersect", round=0)])
    MT.append(plate)
    MT.append(cyl("rim", [0, .3, .1], .5, .04, BRASS2, axis="z", size=[.5, .04, .86]) if False else c("trim", [0, .015, .1], [.64, .03, .06], BRASS2))
    # wall side: radial grooves, ring groove and a grid of pockets (cut into the plate back)
    for k in range(7):
        a = -60 + 20 * k
        r = math.radians(a)
        MT.append(c(f"wg{k}", [-math.sin(r) * .25, .3 + math.cos(r) * .25, .02], [.06, .5, .08], BRASS, rot=[0, 0, a], mode="sub", round=0))
    MT.append(c("wbar", [0, .06, .01], [.46, .06, .05], BRASS, mode="sub", round=0))
    # front: raised sunburst ribs, jade ring panel, red bars
    MT += sunburst("rib", 0, .26, .115, 9, 80, .26, .24, .05, .03, BRASS)
    MT += [c(f"bar{y}", [0, y, .115], [.46 - (y - .08) * .3, .035, .03], RED if y == .14 else BRASS) for y in (.08, .14)] if False else []
    MT += [c("barA", [0, .075, .125], [.5, .04, .05], RED), c("barB", [0, .035, .125], [.54, .035, .05], BRASS)]
    # shell: glass half-dome lying on the plate, opening upward (axis z)
    shell = grp("shell", [lathe("sd", [0, 0, 0], [[.26, 0], [.27, .04], [.24, .12], [.16, .19], [.07, .23], [0, .24]], FROST, rotate=[90, 0, 0]), c("cut", [0, .5, .1], [1, 1, .6], FROST, mode="intersect", round=0)], at=(0, .26, .13))
    GL.append(shell)
    GW.append(lathe("glow", [0, .26, .13], [[.0, .18], [.06, .19], [.08, .26], [.0, .29]], AMBER, rotate=[90, 0, 0]) if False else grp("gw", [lathe("g", [0, 0, 0], [[0, .22], [.07, .23], [.1, .27], [.0, .3]], AMBER, rotate=[90, 0, 0]), c("cut", [0, .5, .1], [1, 1, .6], AMBER, mode="intersect", round=0)], at=(0, .26, .13)))
    MT += [grp("rimb", [lathe("r", [0, 0, 0], [[.265, -.02], [.3, -.01], [.3, .04], [.265, .05]], BRASS, rotate=[90, 0, 0]), c("cut", [0, .5, .1], [1, 1, .6], BRASS, mode="intersect", round=0)], at=(0, .26, .13)),
           c("seat", [0, .22, .13], [.62, .07, .26], BRASS, round=.008), c("seatb", [0, .18, .12], [.5, .04, .22], RED)]
    return {"layers": [L("Metal", MT, .25, 1), L("Glass", GL, .1), L("Glow", GW, .2)]}


T = {"tower": ("props/tech/tech_radio_tower_base", tower), "torch": ("props/lighting/light_floor_torchiere", torch), "sconce": ("props/lighting/light_wall_sconce_fan", sconce)}
if __name__ == "__main__":
    for k in (sys.argv[1:] or T):
        sub, fn = T[k]
        d = ROOT / "art_deco" / sub / "candidates"
        d.mkdir(exist_ok=True)
        nxt = "c01.json"  # overwrite the one design
        json.dump(fn(), open(d / nxt, "w"))
        print(sub, nxt)
