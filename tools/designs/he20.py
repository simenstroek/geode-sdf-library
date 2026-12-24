"""HE20 heroes: stepped pyramid, mission bell gable, Celtic roundhouse, broch, dolmen.
Usage: python tools/designs/he20.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, random, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from he01 import R, spl, curl, frame
from he04 import inflate
from he12 import tags, clean
from he17 import resize
from he13 import tri
from he18 import thatch, THA, THD
from kr03 import cr
TYPES = {"pyramid_step": "latin_american/architecture/buildings", "bell_gable": "latin_american/architecture/buildings",
         "roundhouse": "celtic/architecture/buildings", "broch": "celtic/architecture/buildings", "dolmen": "celtic/architecture/monuments"}
sind, cosd = (lambda a: math.sin(math.radians(a))), (lambda a: math.cos(math.radians(a)))
def rod(n, a, b, r, c, **k): return {"name": n, "brush": "cylinder", "from": R(a), "to": R(b), "radius": r, "color": c, "blend": 0, "round": k.pop("round", 0), **k}
def scaled_all(f, tg, layers):
    """The whole asset at f times the size: shapes, sockets and pivots."""
    for s in tg.get("sockets", {}).values(): s["at"] = R([v*f for v in s["at"]]); s["size"] = round(s["size"]*f, 3)
    for q in tg.get("parts", {}).values(): q["pivot"] = R([v*f for v in q["pivot"]])
    return tg, [{**l, "shapes": [resize(x, f) for x in l["shapes"]]} for l in layers]
def turn(n, kids, a, at=(0, 0, 0), **k): return grp(n, kids, at=at, rotate=[0, a, 0], **k)
def cut(n, p, nn, c, big=8, soft=.02):
    """Break away everything beyond the plane through p with normal nn, the arris a little worn."""
    nn = np.array(nn, float); nn /= np.linalg.norm(nn); up = (0, 1, 0) if abs(nn[1]) < .9 else (0, 0, 1)
    return box(n, R(np.array(p)+nn*big/2), [big, big, big], c, rotate=frame(nn, up), mode="sub", blend=soft)
def rock(n, size, c, seed, m=9, planes=(), keep=None, tight=.80, soft=.02):
    """A stone: a block cut by tilted planes on all sides. planes: extra (point, normal); keep: a direction no random plane may face."""
    rn = random.Random(seed); h = np.array(size)/2; k = [box("block", [0, 0, 0], size, c, round=.08)]; ga = math.pi*(3-math.sqrt(5)); o = rn.random()*6
    for i in range(m):
        y = 1-2*(i+.5)/m; r = math.sqrt(1-y*y); a = ga*i+o; d = np.array([r*math.cos(a), y, r*math.sin(a)])+np.array([rn.uniform(-.2, .2) for _ in range(3)]); d /= np.linalg.norm(d)
        if keep is not None and d@np.array(keep) > .60: continue
        nn = d/h; nn /= np.linalg.norm(nn); s = float(np.abs(nn)@h)                      # how far the block reaches this way
        k.append(cut(f"cut{i}", nn*s*(tight+rn.uniform(-.06, .06)), nn, c, soft=soft))
    return k+[cut(f"face{i}", p, q, c, soft=soft) for i, (p, q) in enumerate(planes)]


# ---------------------------------------------------------------- stepped pyramid
def pyramid_step():
    C, C2, J, DK, RED, CR = "#aea48b", "#c0b69c", "#665f50", "#7d745f", "#9c4430", "#d8cba6"
    N, H, SB, W0, INS = 9, .46, .355, 4.62, .62; Y = N*H; top = W0-(N-1)*SB
    body = []
    for i in range(N):
        w, y = W0-i*SB, i*H; ins = INS-.03*i; q = w-ins; wd, hh = C if i % 2 else "#a79d84", H-.09
        body += [box(f"t{i}_a", [0, y+hh/2, 0], [2*w-.05, hh+.02, 2*q-.05], wd, cone=.02), box(f"t{i}_b", [0, y+hh/2, 0], [2*q-.05, hh+.02, 2*w-.05], wd, cone=.02),
                 box(f"t{i}_edge_a", [0, y+H-.05, 0], [2*w+.05, .11, 2*q+.05], C2, round=.12), box(f"t{i}_edge_b", [0, y+H-.05, 0], [2*q+.05, .11, 2*w+.05], C2, round=.12)]
        m = max(3, round(2*q/.74)); p = 2*q/m
        body += [box(f"t{i}_panels", [0, y+.19, w], [p*.62, .20, .17], DK, mode="sub", mirror="z", repeat=lin(m, 1, 1, p)), box(f"t{i}_panels_side", [w, y+.19, 0], [.17, .20, p*.62], DK, mode="sub", mirror="x", repeat=lin(1, 1, m, 0, 0, p))]
    body += [grp("paving", [box("p", [.17, 0, 0], [.61, 30, 30], J, repeat=lin(9, 1, 1, 1.22))], mode="seam", blend=.014), grp("paving_z", [box("p", [0, 0, .11], [30, 30, .67], J, repeat=lin(1, 1, 9, 0, 0, 1.34))], mode="seam", blend=.014)]
    for i, (p, r, s) in enumerate((((4.5, .42, 3.9), (10, 35, 15), (.7, .4, .5)), ((-4.0, .92, 4.2), (20, -20, 10), (.8, .35, .45)), ((3.75, 1.86, -3.1), (15, 40, 0), (.6, .4, .6)), ((-3.1, 2.3, 3.1), (12, 50, 20), (.55, .35, .55)), ((3.0, 2.74, 2.55), (25, 30, 12), (.6, .3, .45)), ((1.95, 4.14, 1.7), (10, 40, 20), (.5, .24, .5)), ((-4.6, .9, -2.6), (10, 60, 20), (.7, .4, .5)))):
        body.append(box(f"broken{i}", p, s, C, rotate=r, mode="sub"))
    # stair: one step repeated down the slope between two serpent balustrades
    n = 20; rise = Y/n; run = .168; z0 = top-.02; L_ = n*run; a = math.degrees(math.atan2(Y, L_)); zf = z0+L_; sl = math.hypot(Y, L_)
    mid = [0, Y/2, z0+L_/2]; hw = 1.02
    stair = [grp("core", [box("ramp", [0, 0, -.5], [2*hw+.3, sl, 1.0], J)], at=[0, Y/2-.12, z0+L_/2-.06], rotate=[-(90-a), 0, 0]),
             grp("flight", [grp("row", [box("step", [0, 0, 0], [2*hw+.1, rise+.05, run+.30], C2, rotate=[-a, 0, 0], round=.05)], repeat=lin(1, 1, n, 0, 0, sl/n))], at=[0, Y/2+rise/2-.03, z0+L_/2-run/2-.06], rotate=[a, 0, 0])]
    rail = grp("balustrade", [grp("slope", [box("wall", [0, .02, -.55], [.56, sl+.5, 1.42], C2, round=.03), cyl("serpent_back", [0, 0, .16], .235, sl+.3, C, round=.1),
                                          grp("scales", [grp("v", [box("l", [.085, 0, .30], [.30, .05, .40], J, rotate=[0, 0, 38], mirror=None), box("r", [-.085, 0, .30], [.30, .05, .40], J, rotate=[0, 0, -38])], repeat=lin(1, 13, 1, 0, .38, 0))], mode="sub")], at=[0, Y/2, z0+L_/2], rotate=[-(90-a), 0, 0]),
                              box("under", [0, -1, 3], [2, 2, 9], C, mode="sub"), box("above", [0, Y+.32+2, 3], [2, 4, 9], C, mode="sub"),
                              box("post", [0, Y+.04, z0+.03], [.60, .80, .62], C2, round=.05), box("post_cap", [0, Y+.47, z0+.03], [.72, .14, .74], C2, round=.15), box("post_field", [0, Y+.06, z0+.36], [.32, .44, .10], DK, mode="sub")], at=[hw+.30, 0, 0], mirror="x")
    E = "#e0d8c0"
    head = [ball("skull", [0, .10, .02], [.86, .74, .80], C2), box("snout", [0, .16, .50], [.60, .30, .74], C2, round=.6, blend=.08), ball("nose", [0, .32, .82], [.50, .30, .30], C2, blend=.06), box("jaw", [0, -.26, .38], [.56, .17, .86], C2, round=.6, blend=.05, rotate=[7, 0, 0]),
            grp("maw", [box("gape", [0, -.075, .60], [2, .21, .80], RED, rotate=[-2, 0, 0], round=.2)], mode="sub"),
            spl("lip", [(.30, .03, .16, .045), (.315, .045, .42, .050), (.29, .06, .68, .050), (.16, .08, .90, .050), (0, .09, .93, .050)], C, .01, mirror="x"),
            spl("brow", [(.20, .36, .50, .05), (.33, .42, .32, .075), (.42, .36, .12, .07), (.46, .20, -.02, .05)], C, .02, mirror="x"),
            ball("eye_ring", [.355, .215, .26], [.20, .25, .27], J, mirror="x"), ball("eye", [.385, .215, .275], [.17, .18, .19], E, mirror="x"), ball("pupil", [.455, .215, .295], [.06, .09, .09], "#2f2b26", mirror="x"),
            ball("nostril", [.14, .36, .95], [.11, .10, .12], J, mode="sub", mirror="x"), curl("nose_scroll", [.25, .30, .80], [0, 90, 0], .13, .10, C, J, turns=1.1, w=.022, mirror="x"),
            spl("fang", [(.20, .06, .80, .055), (.21, -.08, .83, .042), (.20, -.20, .79, .016)], E, 0, mirror="x"), grp("teeth", [box("t", [.25, .01, .42], [.07, .13, .085], E, round=.3, repeat=lin(1, 1, 4, 0, 0, .125))], mirror="x"), grp("teeth_low", [box("t", [.225, -.185, .46], [.06, .10, .08], E, round=.3, repeat=lin(1, 1, 4, 0, 0, .13))], mirror="x"),
            spl("tongue", [(0, -.16, .30, .10), (0, -.13, .74, .09), (0, -.19, .92, .08), (0, -.34, .99, .065)], RED, 0), spl("fork", [(0, -.30, .985, .06), (.07, -.40, 1.0, .05), (.12, -.47, 1.05, .035)], RED, .01, mirror="x")]
    ruff = [grp("feathers", [grp("tilt", [ball("vane", [0, 0, 0], [.21, .46, .13], C2), box("quill", [0, -.02, .06], [.03, .34, .05], J, mode="sub")], rotate=[16, 0, 0])], at=[0, .08, -.10], repeat=rad(14, .43, "z")),
            grp("feathers2", [grp("tilt", [ball("vane", [0, 0, 0], [.17, .34, .11], C)], rotate=[24, 0, 0])], at=[0, .08, .04], repeat=rad(11, .37, "z"))]
    serpents = grp("serpents", [grp("one", [grp("head", ruff+head, at=[0, .56, .10]), box("foot", [0, .10, .16], [.84, .22, .96], C2, round=.08), box("below", [0, -1, 0], [4, 2, 6], C, mode="sub")], at=[hw+.30, 0, zf-.06])], mirror="x")
    # temple
    zc, tw, td = -.28, 1.42, 1.10; y1 = Y+.16; y2 = y1+2.12; F = zc+td; K = "#3f3a30"
    masonry = lambda y0, h, r: [grp("beds", [box("b", [0, 0, 0], [30, h, 30], J, repeat=lin(1, r, 1, 0, 2*h, 0))], at=[0, y0+h/2, 0], mode="seam", blend=.014), grp("heads", [box("b", [0, 0, 0], [.47, h, 30], J, repeat=lin(5, r, 1, .94, 2*h, 0))], at=[0, y0+h/2, 0], mode="seam", blend=.014), grp("heads2", [box("b", [.2, h, 0], [.47, h, 30], J, repeat=lin(5, r, 1, .94, 2*h, 0))], at=[0, y0+h/2, 0], mode="seam", blend=.014), grp("side", [box("b", [0, 0, .2], [30, h, .5], J, repeat=lin(1, r, 3, 0, 2*h, 1.0))], at=[0, y0+h/2, zc], mode="seam", blend=.014)]
    door = lambda c=K: grp("doors", [box("mid", [0, y1+1.0, F], [1.0, 2.0, 1.2], c)], mode="sub")
    temple = [box("plinth", [0, Y+.08, zc], [2*tw+.34, .18, 2*td+.34], C2, round=.08),
              grp("walls", [box("w", [0, (y1+y2)/2, zc], [2*tw, y2-y1+.04, 2*td], C, cone=.02), *masonry(y1, .33, 5), door(), box("niche", [tw, y1+1.05, zc], [.24, .95, .80], DK, mode="sub", mirror="x"), box("niche_back", [0, y1+1.05, zc-td], [1.1, .95, .24], DK, mode="sub")]),
              grp("jamb", [box("pier", [.66, y1+1.0, F+.06], [.30, 2.04, .30], C2, round=.06), box("pier_foot", [.66, y1+.10, F+.08], [.40, .20, .36], C2, round=.1), box("sunk", [.66, y1+1.05, F+.22], [.14, 1.44, .08], DK, mode="sub")], mirror="x"), box("lintel", [0, y1+2.12, F+.06], [1.86, .26, .34], C2, round=.06),
              box("cornice", [0, y2+.12, zc], [2*tw+.36, .20, 2*td+.36], C2, round=.14)]
    y3 = y2+.22; hf = .74
    temple += [box("cornice_top", [0, y3+hf+.08, zc], [2*tw+.22, .18, 2*td+.22], C2, round=.14), box("roof", [0, y3+hf+.22, zc], [2*tw-.35, .16, 2*td-.35], C, round=.1)]
    frieze = [box("field", [0, y3+hf/2, zc], [2*tw+.12, hf+.04, 2*td+.12], RED, cone=.06)]
    key = lambda s=1: [box("a", [-.15, 0, 0], [.08, .44, .14], CR), box("b", [0, .18, 0], [.36, .08, .14], CR), box("c", [.14, .06, 0], [.08, .28, .14], CR), box("d", [.05, -.05, 0], [.24, .08, .14], CR), box("e", [0, -.20, 0], [.38, .06, .14], CR)]
    fr = [grp("fret_front", key(), at=[1.07, y3+hf/2, F+.03], mirror="x"), grp("fret_side", [turn("t", [grp("rep", key(), repeat=lin(3, 1, 1, .62))], 90, at=[tw+.03, y3+hf/2, zc])], mirror="x"), turn("fret_back", [grp("rep", key(), repeat=lin(4, 1, 1, .62))], 180, at=[0, y3+hf/2, zc-td-.03])]
    ym = y3+hf*.50; zm = F+.10
    mask = [box("brow", [0, ym+.36, zm+.02], [1.20, .16, .30], C2, round=.2), grp("eyes", [box("socket", [.34, ym+.10, zm], [.40, .36, .26], C2, round=.15), box("sunk", [.34, ym+.10, zm+.13], [.27, .23, .12], DK, mode="sub"), ball("ball", [.34, ym+.08, zm+.07], [.18, .18, .18], E)], mirror="x"),
            spl("nose", [(0, ym+.20, zm+.05, .10), (0, ym+.10, zm+.24, .10), (0, ym-.10, zm+.36, .085), (0, ym-.22, zm+.30, .06)], C2), box("mouth", [0, ym-.25, zm], [.86, .16, .26], C2, round=.2), grp("fangs", [box("f", [.11, ym-.36, zm+.08], [.10, .16, .10], E, round=.2, cone=0, mirror="x"), box("f2", [.32, ym-.36, zm+.08], [.10, .13, .10], E, round=.2, mirror="x")]),
            grp("ear", [cyl("spool", [.72, ym+.02, zm-.02], .14, .22, C2, axis="z", round=.1), cyl("hole", [.72, ym+.02, zm+.10], .07, .10, DK, axis="z", mode="sub")], mirror="x")]
    yc = y3+hf+.28; zr = zc-.18
    comb = grp("comb", [box("low", [0, yc+.42, zr], [2.10, .90, .50], C2, cone=.05), box("shelf", [0, yc+.86, zr], [2.16, .12, .62], C2, round=.1), box("high", [0, yc+1.18, zr], [1.62, .60, .42], C2, cone=.05), box("shelf2", [0, yc+1.48, zr], [1.66, .12, .54], C2, round=.1), box("crown", [0, yc+1.62, zr], [.34, .24, .34], C2, round=.05, repeat=lin(3, 1, 1, .58)),
                        grp("win", [box("w", [0, yc+.43, zr], [.24, .44, 3], RED)], repeat=lin(5, 1, 1, .39), mode="sub"), grp("win2", [box("w", [0, yc+1.17, zr], [.22, .30, 3], RED)], repeat=lin(4, 1, 1, .37), mode="sub"),
                        box("lost", [1.05, yc+1.62, zr], [.62, .52, 1], C, rotate=[0, 0, 24], mode="sub")])
    stair.append(box("ground", [0, -5, 4], [12, 10, 12], C, mode="sub"))
    st = [grp("Terraces", body), grp("Stair", stair), rail, serpents, *temple, *fr, *mask, comb]
    fire = [grp("brazier", [lathe("bowl", [0, .22, 0], cr([(.13, -.22), (.10, -.10), (.20, .08), (.25, .24)], 12), "#a95f3c"), lathe("hollow", [0, .40, 0], [[0, -.16], [.14, -.10], [.19, .10]], "#6b3320", mode="sub")], at=[.92, Y, F+.44], mirror="x")]
    fire = [grp("braziers", [grp("b", fire[0]["children"], at=fire[0]["at"])], mirror="x")]
    out = ("Mass: nine battered terraces, each a cross of two blocks so that the corners step in, a temple block and a pierced roof comb. Cut: panels sunk in every terrace, doorway, niches, comb windows, broken corners. Repeats: panels, one stair step down the slope, serpent scales, frets. "
            "Joints: masonry and paving seams. Added: balustrades as serpent bodies ending in feathered heads, rain-god mask over the door, two clay braziers. Mirror x.",
            tags("pyramid", ["stepped pyramid", "maya pyramid", "aztec pyramid", "temple", "serpent temple", "ziggurat"], "ground", {"Stone": {"material": "limestone", "finish": ["carved"], "condition": ["weathered", "chipped"]}, "Plaster": {"material": "plaster", "finish": ["painted"]}, "Terracotta": {"material": "terracotta"}}, setting=["ruins", "shrine"],
                 sockets={f"fire_{i}": {"for": "fire", "at": R([s*.92, Y+.34, F+.44]), "size": .28} for i, s in ((1, 1), (2, -1))}), [L("Stone", st, .88), L("Plaster", frieze, .85), L("Terracotta", fire, .75)])
    return out[0], *scaled_all(.93, out[1], out[2])


# ---------------------------------------------------------------- mission bell gable
def bell_gable():
    P, PD, ST, ST2, SD, BR, BRD, TE, TED = "#ddd2b8", "#a99d84", "#b98a6c", "#c89b7c", "#73513d", "#a4583c", "#7c4a38", "#b0623c", "#8a4a2e"
    WO, WL, WD, BZ, BZD, IR = "#6e4429", "#8a5836", "#3f281a", "#8a6d3a", "#4c3b20", "#4b4e52"; T = .80; h = T/2
    y1, y2, y3 = 2.80, 5.16, 6.16                                    # tops of the two storeys, springing of the pediment
    A2, A3 = (.98, 3.28, 1.06, 1.64), (0, 5.54, .92, 1.30)               # arches: x, sill, width, height to the crown
    def arch(n, x, y0, w, hh, c, g=0, d=3, z=0, **k): r = w/2+g; return grp(n, [box("leg", [x, y0+(hh-w/2)/2-(.1 if g else 0), z], [2*r, hh-w/2+.02+(.2 if g else 0), d], c), cyl("top", [x, y0+hh-w/2, z], r, d, c, axis="z")], **k)
    def shoulder(n, x, y, a, b, c, g=0, d=T, **k): return grp(n, [box("block", [x+a/2-.1, y+b/2-.05, 0], [a+.2, b+.1, d], c), S("cylinder", "sweep", [x+a+.12, y+b+.10, 0], [2*(a+.02-g), 4, 2*(b-.12-g)], c, axis="z", mode="sub")], mirror="x", **k)
    holes = [arch("bell_arches", *A2, PD, mode="sub", mirror="x"), arch("top_arch", *A3, PD, mode="sub"), arch("doorway", 0, -.1, 1.16, 2.42, PD, mode="sub")]
    holes = [grp("bell_arches", [arch("a", *A2, PD)], mode="sub", mirror="x"), *holes[1:]]
    pats = [((-2.05, .55, h), (.95, .75, .22), 20), ((-1.72, .30, h), (.7, .55, .22), -15), ((2.32, 2.05, h), (.55, .8, .22), 30), ((1.98, 1.95, h), (.45, .42, .2), 0), ((1.6, .35, -h), (1.1, .7, .22), 10), ((-1.2, 5.0, h), (.0, .0, 0), 0)][:5]
    plaster = grp("Gable", [box("storey1", [0, y1/2+.05, 0], [5.30, y1, T], P, round=.02), box("storey2", [0, (y1+y2)/2, 0], [3.96, y2-y1+.2, T], P), box("storey3", [0, (y2+y3)/2+.1, 0], [2.0, y3-y2+.3, T], P), cyl("pediment", [0, y3+.08, 0], 1.0, T, P, axis="z"),
                            shoulder("sweep2", 1.98, y1+.2, .72, 1.45, P), shoulder("sweep3", 1.0, y2+.2, .68, .82, P), *holes, *[ball(f"fallen{i}", p, s, PD, rotate=[0, 0, r], mode="sub") for i, (p, s, r) in enumerate(pats)]])
    brick = [grp("core", [box("wall", [0, y1/2, 0], [5.16, y1-.1, T-.13], BR), grp("beds", [box("b", [0, 0, 0], [30, .105, 30], BRD, repeat=lin(1, 12, 1, 0, .21, 0))], at=[0, 1.3, 0], mode="seam", blend=.016), grp("heads", [box("b", [0, 0, 0], [.26, .105, 30], BRD, repeat=lin(11, 12, 1, .52, .21, 0))], at=[0, 1.3, 0], mode="seam", blend=.016), grp("heads2", [box("b", [.13, .105, 0], [.26, .105, 30], BRD, repeat=lin(11, 12, 1, .52, .21, 0))], at=[0, 1.3, 0], mode="seam", blend=.016), arch("doorway", 0, -.1, 1.2, 2.44, BR, mode="sub")])]
    # stone trim
    slab = lambda n, x, y, hh, o, c=ST: [box(n, [0, y, 0], [2*x, hh, T+2*o], c, round=.06), box(n+"_bed", [0, y-hh/2-.05, 0], [2*x-.14, .12, T+2*o-.14], ST2, round=.3)]
    def surround(n, x, y0, w, hh, g, o, m, key=.16, **k):
        """Moulded arch of stones round an opening, front and back: ring, joints, keystone, imposts."""
        ys = y0+hh-w/2
        return grp(n, [grp("ring", [arch("o", x, y0, w, hh, ST, g, T+2*o), arch("i", x, y0-.3, w, hh+.3, SD, 0, 4, mode="sub"), arch("groove", x, y0-.3, w, hh+.3, SD, g*.55, 4, mode="seam", blend=.018), box("sole", [x, y0-1, 0], [4, 2, 4], ST, mode="sub"), grp("joints", [box("j", [0, 0, 0], [.016, 2*g+w, 4], SD)], at=[x, ys, 0], repeat=rad(m, .3, "z"), mode="seam", blend=.016)]),
                       box("impost", [x+w/2+g/2, ys, 0], [g+.10, .13, T+2*o+.10], ST2, round=.1), box("impost_l", [x-w/2-g/2, ys, 0], [g+.10, .13, T+2*o+.10], ST2, round=.1), box("key", [x, y0+hh+g/2, 0], [key, g+.12, T+2*o+.10], ST2, round=.08)], **k)
    stone = [*slab("cornice1", 2.80, y1+.06, .16, .17), *slab("cornice2", 2.14, y2+.06, .16, .16), box("base", [0, .17, 0], [5.46, .36, T+.20], ST, round=.05), box("base_cap", [0, .38, 0], [5.40, .08, T+.13], ST2, round=.3),
             surround("arch_low", *A2, .15, .06, 14, mirror=None), surround("arch_low2", -A2[0], *A2[1:], .15, .06, 14), surround("arch_top", *A3, .15, .06, 14), surround("door_case", 0, 0, 1.16, 2.32, .22, .10, 16, .24)]
    stone[4:4] = []
    stone += [box("sill", [0, A2[1]-.06, 0], [3.5, .13, T+.26], ST2, round=.15), box("sill_top", [0, A3[1]-.06, 0], [1.5, .13, T+.26], ST2, round=.15)]
    stone += [grp("door_gap", [arch("d", 0, -.1, 1.16, 2.42, SD)], mode="sub")] if 0 else []
    def coping(n, x, y, a, b): return grp(n, [shoulder("band", x, y, a, b, ST, 0, T+.14), shoulder("in", x, y, a, b, ST, 0, T+.14)][:1], mirror=None)
    def band(n, x, y, a, b, w=.13):
        e = lambda nm, g, c, **k: S("cylinder", nm, [x+a+.12, y+b+.10, 0], [2*(a+.02+g), T+.15 if not k else 4, 2*(b-.12+g)], c, axis="z", **k)
        return grp(n, [e("o", w, ST), e("i", -.03, ST, mode="sub"), box("clip", [x+a/2+.02, y+b/2, 0], [a+.04, b, 4], ST, mode="intersect")], mirror="x")
    stone += [band("coping2", 1.98, y1+.12, .72, 1.53), band("coping3", 1.0, y2+.12, .68, .90), curl("scroll2", [2.55, y1+.40, 0], [0, 0, 0], .27, T+.20, ST2, SD, turns=1.3, w=.030, start=150, mirror="x"), curl("scroll3", [1.57, y2+.32, 0], [0, 0, 0], .19, T+.20, ST2, SD, turns=1.2, w=.026, start=150, mirror="x")]
    for g in (stone[-2], stone[-1]): sp = g["children"][-1]; g["children"].append({**sp, "name": "spiral_back", "points": [[x, y, -z, r] for x, y, z, r in sp["points"]]})
    stone += [grp("pediment_coping", [cyl("o", [0, y3+.08, 0], 1.09, T+.16, ST, axis="z"), cyl("i", [0, y3+.08, 0], .95, 3, ST, axis="z", mode="sub"), box("half", [0, y3+2.08, 0], [4, 4, 4], ST, mode="intersect"), grp("j", [box("j", [0, 0, 0], [.016, .5, 4], SD)], at=[0, y3+.08, 0], repeat=rad(18, 1.0, "z"), mode="seam", blend=.016)]),
              box("pediment_foot", [1.02, y3+.03, 0], [.24, .15, T+.24], ST2, round=.1, mirror="x"), box("cross_foot", [0, y3+1.20, 0], [.42, .22, .42], ST2, round=.08), box("cross_foot2", [0, y3+1.33, 0], [.28, .12, .28], ST, round=.1)]
    urn = cr([(.13, 0), (.15, .05), (.08, .12), (.09, .17), (.19, .30), (.20, .40), (.13, .50), (.06, .56), (.09, .63), (.07, .70), (.0, .78)], 20)
    stone += [grp("urn", [box("foot", [0, .05, 0], [.40, .16, .40], ST2, round=.08), lathe("vase", [0, .12, 0], [[max(r, 0), y] for r, y in urn], ST)], at=[1.98, y2+.13, 0], mirror="x")]
    stone += [grp("urns", [grp("u", stone[-1]["children"], at=stone[-1]["at"])], mirror="x")]; stone.pop(-2)
    # quatrefoil reliefs beside the door
    quat = lambda nm, r, d, c, **k: grp(nm, [cyl("lobe", [0, 0, 0], r, d, c, axis="z", repeat=rad(4, r*.95, "y")), cyl("mid", [0, 0, 0], r*.8, d, c, axis="z")], **k)
    stone += [grp("quatrefoils", [grp("q", [quat("o", .215, T+.12, ST), quat("hole", .150, 4, SD, mode="sub"), quat("back", .16, T-.16, PD), box("cross", [0, 0, 0], [.07, .62, T+.02], ST2), box("cross2", [0, 0, 0], [.62, .07, T+.02], ST2)], at=[1.62, 1.52, 0])], mirror="x")]
    plaster["children"].append(grp("quat_cut", [quat("q", .16, 4, PD, at=[1.62, 1.52, 0])], mode="sub", mirror="x")); brick[0]["children"].append(grp("quat_cut", [quat("q", .17, 4, BR, at=[1.62, 1.52, 0])], mode="sub", mirror="x"))
    # buttresses with tiled tops
    plaster["children"] += [box("buttress", [2.82, .90, 0], [.62, 1.72, T+.24], P, mirror="x", round=.03, cone=.04)]
    stone += [box("buttress_foot", [2.84, .17, 0], [.80, .36, T+.42], ST, mirror="x", round=.05)]
    tile = [grp("tiles_b", [grp("t", [box("bed", [0, 0, 0], [.74, .06, T+.42], TED), box("low", [0, .0, 0], [.76, .05, T+.42], TED), S("cylinder", "roll", [0, .03, 0], [.19, .84, .19], TE, axis="x", repeat=lin(1, 1, 6, 0, 0, .215)), S("cylinder", "roll2", [.24, .055, 0], [.20, .40, .20], TE, axis="x", repeat=lin(1, 1, 6, 0, 0, .215))], at=[2.90, 1.80, 0], rotate=[0, 0, -28])], mirror="x"),
            cyl("tiles1", [0, y1+.17, 0], .095, T+.46, TE, axis="z", repeat=lin(27, 1, 1, .212)), cyl("tiles2", [0, y2+.17, 0], .095, T+.42, TE, axis="z", repeat=lin(21, 1, 1, .207)), cyl("tiles1_in", [0, y1+.17, 0], .055, T+.60, TED, axis="z", repeat=lin(27, 1, 1, .212), mode="sub"), cyl("tiles2_in", [0, y2+.17, 0], .055, T+.60, TED, axis="z", repeat=lin(21, 1, 1, .207), mode="sub"),
            box("tile_bed1", [0, y1+.14, 0], [5.6, .05, T+.38], TED), box("tile_bed2", [0, y2+.14, 0], [4.28, .05, T+.34], TED)]
    # bells
    def bell(x, yb, s, w):
        prof = [(r*s, y*s) for r, y in cr([(.500, 0), (.485, .05), (.430, .16), (.365, .34), (.325, .56), (.305, .76), (.270, .88), (.17, .955), (0, .98)], 21)]
        at = lambda y: float(np.interp(y*s, [p[1] for p in prof], [p[0] for p in prof])); y0 = yb
        m = [grp("bell", [lathe("body", [x, y0, 0], [list(p) for p in prof], BZ), *[cyl(f"ring{i}", [x, y0+y*s, 0], at(y)+.014, .035, BZ, round=.6) for i, y in enumerate((.10, .15, .62, .80))], lathe("inside", [x, y0-.02, 0], [[max(0, r-.055), y-.03] for r, y in prof if y < .93*s], BZD, mode="sub")]),
             box("crown", [x, y0+1.0*s, 0], [.22*s, .16*s, .13*s], BZ, round=.3), cyl("crown2", [x, y0+1.0*s, 0], .06*s, .30*s, BZ, axis="z", round=.3), rod("clapper", (x, y0+.9*s, 0), (x, y0+.06*s, 0), .026, BZD), ball("ball", [x, y0+.04*s, 0], .17*s, BZD)]
        yk = y0+1.14*s
        wd = [box("yoke", [x, yk, 0], [w+.12, .15, .17], WL, bevel=.15), grp("yoke_top", [box("b", [x, yk+.11, 0], [.52*s, .15, .15], WL, bevel=.15)]), *[box(f"strap{i}", [x+d*s, yk+.04, 0], [.05, .32, .20], IR) for i, d in enumerate((-.17, .17))]]
        return m+[{**q, "color": BZD} for q in wd[2:]], wd[:2], 0, [x, round(yk, 3), 0]
    ly, tg, parts = [], {}, {}
    for i, (x, yb, s, w) in enumerate(((-A2[0], 3.54, .84, A2[2]), (A2[0], 3.54, .84, A2[2]), (0, 5.72, .68, A3[2])), 1):
        m, wd, straps, pv = bell(x, yb, s, w); ly += [L(f"Metal_bell_{i}", m, .4, 1), L(f"Wood_bell_{i}", wd, .75)]; tg[f"Metal_bell_{i}"] = {"material": "bronze", "condition": ["tarnished"]}; tg[f"Wood_bell_{i}"] = {"material": "oak"}
        parts[f"bell_{i}"] = {"layers": [f"Metal_bell_{i}", f"Wood_bell_{i}"], "joint": "hinge", "pivot": pv, "axis": [1, 0, 0]}
    door = [grp("leaf", [arch("o", 0, .03, 1.17, 2.285, WO, 0, .12), box("planks", [0, 1, 0], [.008, 5, 5], WD, mode="seam", blend=.016, repeat=lin(5, 1, 1, .22))]), box("rail", [0, 1.08, 0], [1.08, .14, .18], WL, round=.1, repeat=lin(1, 3, 1, 0, .78, 0))]
    iron = [ball("stud", [0, 1.08, 0], [.065, .065, .23], IR, repeat=lin(5, 3, 1, .22, .78, 0)), cyl("ring", [.40, 1.22, 0], .085, .20, IR, axis="z"), cyl("ring_in", [.40, 1.22, 0], .05, 1, IR, axis="z", mode="sub"), box("plate", [.40, 1.32, 0], [.09, .10, .19], IR)]
    cross = [box("upright", [0, y3+1.58, 0], [.075, .54, .075], IR, bevel=.2), box("arm", [0, y3+1.66, 0], [.42, .075, .075], IR, bevel=.2), ball("tip", [.22, y3+1.66, 0], .11, IR, mirror="x"), ball("tip_top", [0, y3+1.86, 0], .11, IR)]
    out = ("Mass: one thick wall in three narrowing storeys. Cut: three bell arches and the doorway go right through; quatrefoils, joints, fallen plaster over a brick core. Curves: shoulders are blocks swept by an elliptical cylinder, coping bands follow the same ellipse and end in scrolls, round pediment. "
            "Repeats: tiles on cornices and buttresses, voussoir joints. Added: turned bells on headstocks, urns, plank door, iron cross. Front and back alike.",
            tags("bell_gable", ["bell tower", "mission", "church", "belfry", "campanario", "bells"], "ground", {"Plaster": {"material": "plaster", "finish": ["whitewashed"], "condition": ["chipped"]}, "Brick": {"material": "brick"}, "Stone": {"material": "sandstone", "finish": ["carved"]}, "Tile": {"material": "roof_tile"}, "Metal": {"material": "wrought_iron"}, "Wood_door": {"material": "oak"}, "Metal_door": {"material": "iron"}, **tg}, style=["baroque"], setting=["church", "town"],
                 parts={**parts, "door": {"layers": ["Wood_door", "Metal_door"], "joint": "hinge", "pivot": [-.58, 0, 0], "axis": [0, 1, 0]}}),
            [L("Plaster", [plaster], .9), L("Brick", brick, .9), L("Stone", stone, .85), L("Tile", tile, .8), L("Metal", cross, .5, 1), L("Wood_door", door, .75), L("Metal_door", iron, .5, 1), *ly])
    return out[0], *scaled_all(.86, out[1], out[2])


# ---------------------------------------------------------------- roundhouse
def roundhouse():
    W, WL, WD, G, WI, WI2, DA, ST, SD, RO = "#7a4f30", "#a87848", "#573824", "#33231a", "#a98350", "#8b6a40", "#c2ab84", "#8f8d84", "#75736b", "#b0905c"
    rn = random.Random(5); RE, YE, YA = 3.62, 1.72, 5.55; k_ = RE/(YA-YE); r_ = lambda y: (YA-y)*k_; an = math.degrees(math.atan2(YA-YE, RE))
    m = 7; ys = np.linspace(YE-.12, YA-.30, m+1); th = []
    for i in range(m):
        a, b = ys[i], ys[i+1]+.10; o = .15
        if i == 0: th.append(lathe("eave", [0, a-.24, 0], [[r_(a)+.02, 0], [r_(a)+.10, .05], [r_(a)+.15, .27]], "#c4a05e"))
        th.append(lathe(f"course{i}", [0, a, 0], [R([r_(a)+o-.05, 0]), R([r_(a)+o, .05]), R([r_((a+b)/2)+.07, (b-a)/2]), R([r_(b)-.02, b-a])], THA if i % 2 else "#c4a05e"))
    for i in range(9):
        az, y = 40*i+rn.uniform(-12, 12), rn.uniform(2.1, 4.1); r = r_(y)-.52; th.append(ball(f"swell{i}", R([r*sind(az), y, r*cosd(az)]), [1.3, .8, 1.3], THA, blend=.16, rotate=[0, 0, 0]))
    line = lambda n, y0, y1, o=.10, q=.012: rod(n, (0, y0, r_(y0)+o), (0, y1, r_(y1)+o), q, THD)
    slot = lambda n, count, w, d, y0, y1, ph: turn(n, [grp("rep", [grp("lay", [box("s", [0, 0, 0], [w, math.hypot(y1-y0, r_(y0)-r_(y1)), d], THD)], at=[0, 0, 0], rotate=[-(90-an), 0, 0])], at=[0, (y0+y1)/2, 0], repeat=rad(count, r_((y0+y1)/2)+.10))], ph, mode="seam", blend=.030, chamfer=True)
    th += [slot("comb", 44, .030, .5, YE-.4, 3.5, 2), slot("comb2", 22, .030, .5, 3.3, 5.1, 6)]
    for i, (c, w, d, ph) in enumerate(((17, .16, .16, 3), (11, .24, .12, 11), (7, .12, .22, 25))): th.append(turn(f"ragged{i}", [box("bite", [0, YE-.26, 0], [w, .44, .3], THD, repeat=rad(c, RE+.15+.15-d), bevel=.3)], ph, mode="sub"))
    th.append(lathe("underside", [0, 0, 0], [R([r_(1.0)-.40, 1.0]), R([r_(3)-.40, 3.0]), [0, YA-.5]], THD, mode="sub"))
    # porch
    PA, PX, ZP, AP = 2.86, .86, 4.02, 44
    porch, ptop = thatch("PorchThatch", PA, AP, 1.72, 2.0, ZP+.18, .30, 4, .17)
    th = [grp("Cone", th+[grp("porch_gap", [box("g", [0, 1.0, 3.6], [2.0, 2.0, 1.6], THD), tri("t", 1.02, .98, 1.6, THD, z=3.6, y=1.96)], mode="sub")]), *porch,
          lathe("cap", [0, YA-.52, 0], cr([(.66, 0), (.50, .20), (.35, .40), (.23, .58), (.19, .70), (.25, .88), (.24, .98), (.06, 1.05)], 18), THA), box("cap_cuts", [0, YA+.40, 0], [.04, .34, .09], THD, mode="sub", repeat=rad(9, .235))]
    # ropes with stones, hazel hoops
    rope, wood, stone = [], [], []
    hoop = lambda y, o=.115, r=.045: cyl(f"hoop{y:.1f}", [0, y, 0], r_(y)+o+r*.6, 2*r, RO, round=.9)
    y_ = [2.55, 3.55, 4.55]; rope += [grp(f"ring{i}", [hoop(y), cyl("in", [0, y, 0], r_(y)-.1, 1, RO, mode="sub")]) for i, y in enumerate(y_)]
    ends = (0, YE-.02, r_(YE)+.17); rope += [turn("nets", [grp("net", [rod("rope", (0, YA-.38, r_(YA-.38)+.13), ends, .042, RO), rod("fall", ends, (0, YE-.36, ends[2]+.01), .042, RO, round=.5)], repeat=rad(12, 0))], 15)]
    rope += [cyl("tie", [0, YA+.17, 0], .225, .10, RO, round=.5), cyl("tie2", [0, YA-.11, 0], .375, .07, RO, round=.6), grp("porch_gap", [box("g", [0, 1.4, 3.9], [2.7, 1.9, 2.4], RO), tri("t", 1.42, 1.38, 2.4, RO, z=3.9, y=2.1)], mode="sub")]
    stone_hang = [turn("weights", [grp("w", [box("stone", [0, YE-.46, ends[2]+.01], [.30, .25, .22], SD, round=.5, rotate=[8, 12, 10])], repeat=rad(12, 0))], 15), box("w_gap", [0, 1.2, 4], [2.9, 2, 2], SD, mode="sub")]
    # wattle wall
    RW = 2.88; q = 9; YT = 2.0; p = .112
    def row(n, s):
        pts = []
        for j in range(4*q+1):
            u = j/(4*q); w = math.cos(math.pi*u*q)*s; r = RW+.052*math.copysign(abs(w)**.6, w); pts.append((r*sind(90*u), 0, r*cosd(90*u), .056))
        return grp(n, [grp("quarter", [spl("strand", pts, WI if s > 0 else WI2)], mirror="xz")], repeat=lin(1, 9, 1, 0, 2*p, 0))
    a_, b_ = row("rows_a", 1), row("rows_b", -1); a_["at"], b_["at"] = [0, 1.08-p/2, 0], [0, 1.08+p/2, 0]
    gap = lambda c, x=.80: box("door_gap", [0, 1, 3.0], [2*x, 2.6, 2], c, mode="sub")
    wattle = [grp("Wall", [cyl("core", [0, 1.15, 0], RW-.03, 2.2, "#5d452b"), a_, b_, cyl("stake", [0, 1.15, 0], .050, 2.2, W, repeat=rad(4*q, RW)), gap(WI2)])]
    holes = [(38, .9, 1.3, 1.1), (62, 1.35, 1.5, .9), (112, .6, 1.2, 1.0), (150, 1.2, 1.7, 1.0), (200, .75, 1.4, 1.2), (245, 1.3, 1.6, .9), (300, .85, 1.5, 1.2), (330, 1.4, 1.0, .8)]
    daub = [grp("Daub", [cyl("drum", [0, 1.02, 0], RW+.125, 2.0, DA), cyl("bore", [0, 1, 0], RW-.02, 4, DA, mode="sub"),
                         *[ball(f"bulge{i}", R([(RW-.26)*sind(z), y, (RW-.26)*cosd(z)]), [1.1, .9, .9], DA, blend=.10) for i, (z, y) in enumerate(((20, .5), (88, .9), (180, .7), (270, .5), (315, 1.6)))],
                         *[turn(f"fallen{i}", [ball("a", [0, y, RW], [w, h, 1.0], DA, rotate=[0, 0, 12*(-1)**i]), ball("b", [w*.36, y-h*.30, RW], [w*.6, h*.55, 1.0], DA)], z, mode="sub") for i, (z, y, w, h) in enumerate(holes)], cyl("bore2", [0, 1, 0], RW-.10, 4, DA, mode="sub"), gap(DA)])]
    # footing stones, threshold
    rs = lambda n, c, r, s, y, ph, col: turn(n, [grp("ring", [box("s", [0, 0, 0], s, col, round=.45, rotate=[6, 9, -7])], at=[0, y, 0], repeat=rad(c, r))], ph)
    stone = [grp("Footing", [rs("a", 23, 3.10, [.62, .34, .42], .08, 0, ST), rs("b", 17, 3.13, [.46, .42, .40], .10, 7, SD), box("gap", [0, 0, 3.4], [1.5, 2, 2], ST, mode="sub")]), box("threshold", [0, .05, 3.66], [1.86, .16, 1.22], ST, round=.12, rotate=[0, 2, 0]), box("step", [.06, .02, 4.52], [1.40, .14, .62], SD, round=.2, rotate=[0, -5, 0]), *stone_hang,
             box("pad", [PX+.02, .10, ZP-.12], [.46, .26, .46], SD, round=.35, mirror="x", rotate=[0, 14, 0]), box("ground", [0, -1, 0], [20, 2, 20], ST, mode="sub")]
    # porch frame: posts with carved heads, a tie beam with a spiral board, crossed barge poles
    zq = ZP-.12; ye = PA-PX*math.tan(math.radians(AP))
    wood = [cyl("post", [PX, 1.02, zq], .125, 1.90, W, mirror="x", round=.15), cyl("post_ring", [PX, 1.62, zq], .145, .07, WL, mirror="x", round=.4), cyl("post_ring2", [PX, 1.46, zq], .145, .07, WL, mirror="x", round=.4), cyl("post_ring3", [PX, .42, zq], .145, .07, WL, mirror="x", round=.4),
            box("tie_beam", [0, 2.02, zq], [2.36, .22, .24], WL, bevel=.12), cyl("plate", [PX, 2.00, 3.0], .10, 2.3, W, axis="z", mirror="x"), grp("gable", [tri("boards", .84, .78, .10, W, z=zq, y=2.08), box("lines", [0, 2.4, zq], [.008, 2, 2], G, mode="seam", blend=.016, repeat=lin(9, 1, 1, .19))]),
            grp("barge", [grp("t", [cyl("pole", [.82, .02, ZP+.20], .068, 2.50, WL, axis="x", round=.4)], at=[0, PA+.02, 0], rotate=[0, 0, -AP])], mirror=None), grp("barge2", [grp("t", [cyl("pole", [-.82, .02, ZP+.14], .068, 2.50, W, axis="x", round=.4)], at=[0, PA+.02, 0], rotate=[0, 0, AP])]),
            cyl("rafter", [0, 0, 0], .05, .9, W, axis="z")][:-1]
    wood += [grp("rafters", [turn("ph", [grp("r", [rod("pole", (0, YE-.20, RE-.02), (0, 2.6, r_(2.6)-.44), .062, W, round=.2)], repeat=rad(24, 0))], 7.5), box("gap", [0, 1.6, 3.6], [2.0, 2, 2], W, mode="sub")]), cyl("finial", [0, YA+.30, 0], .055, .70, W, round=.4)]
    from he15 import double
    from he01 import curve
    sp = double(0, 0, .215, 1.5, 90, 1, .034); zz = zq+.05
    wood += [spl("spiral", [(x*1.0, 2.37+y, zz, r) for x, y, r in sp], WL)]
    wood += [grp("porch_walls", [grp("w", [cyl("strand", [0, 0, 0], .060, 1.0, WI, axis="z", repeat=lin(1, 17, 1, 0, .108, 0)), box("core", [0, 0, 0], [.05, 1.85, 1.0], WI2), cyl("stake", [0, 0, 0], .085, 1.88, W, repeat=lin(1, 1, 2, 0, 0, .46))], at=[PX, 1.0, 3.32])], mirror="x")]
    zd = 3.20; yd = 1.92
    wood += [box("jamb", [.60, 1.02, zd], [.18, 1.92, .24], WL, mirror="x", bevel=.12), box("lintel", [0, 1.99, zd+.02], [1.50, .16, .30], WL, bevel=.12)]
    dw = [grp("leaf", [box("board", [0, .13+.90, zd-.01], [1.04, 1.80, .09], W), box("lines", [0, 1, zd], [.008, 4, 1], G, mode="seam", blend=.014, repeat=lin(5, 1, 1, .21))]), box("ledge", [0, 1.03, zd+.055], [.96, .13, .06], WL, repeat=lin(1, 2, 1, 0, 1.15, 0)), box("brace", [0, 1.03, zd+.05], [.12, 1.32, .05], WL, rotate=[0, 0, -34])]
    di = [ball("nail", [0, 1.03, zd+.088], [.06, .06, .05], "#565a5f", repeat=lin(4, 2, 1, .26, 1.15, 0)), grp("ring", [cyl("o", [.36, 1.08, zd+.095], .085, .035, "#565a5f", axis="z"), cyl("i", [.36, 1.08, zd+.095], .055, 1, "#565a5f", axis="z", mode="sub")]), ball("staple", [.36, 1.165, zd+.08], [.06, .06, .10], "#565a5f")]
    # split logs stacked under the eave
    logs = turn("woodpile", [grp("pile", [cyl("log", [0, .15, 0], .13, .62, W, axis="z", repeat=lin(5, 1, 1, .265)), cyl("log2", [0, .38, .03], .13, .60, WL, axis="z", repeat=lin(4, 1, 1, .265)), cyl("log3", [0, .61, -.01], .13, .62, W, axis="z", repeat=lin(3, 1, 1, .265)), cyl("log4", [.02, .84, .02], .12, .58, WL, axis="z", repeat=lin(2, 1, 1, .265))], at=[0, 0, RW+.42])], 62)
    wood.append(logs)
    return ("Mass: a thatched cone of seven overlapping turned courses, hollow below so the eave shows its thickness, on a drum wall. Cut: combed lines as radial seams, three uneven rings of bites in the eave, fallen patches in the daub that show the wattle. Repeats: woven strands in two alternating rows, stakes, rafters, footing stones, ropes with hanging stones. "
            "Added: porch with its own thatch, carved posts, gable board with a double spiral, crossed poles, plank door, woodpile, bound straw cap.",
            tags("roundhouse", ["celtic house", "iron age house", "thatched hut", "round hut", "cottage", "hut"], "ground", {"Thatch": {"material": "thatch", "hollow": True}, "Wattle": {"material": "wicker", "hollow": True}, "Mud": {"material": "mud", "hollow": True, "condition": ["chipped"]}, "Rope": {"material": "rope"}, "Wood": {"material": "log", "finish": ["carved"]}, "Stone": {"material": "stone"}, "Wood_door": {"material": "oak"}, "Metal_door": {"material": "iron"}}, style=["rustic"], setting=["home", "farm", "town"],
                 parts={"door": {"layers": ["Wood_door", "Metal_door"], "joint": "hinge", "pivot": [-.52, 0, zd], "axis": [0, 1, 0]}}),
            [L("Thatch", th, .95), L("Wattle", wattle, .85), L("Mud", daub, .95), L("Rope", rope, .9), L("Wood", wood, .8), L("Stone", stone, .9), L("Wood_door", dw, .8), L("Metal_door", di, .5, 1)])


# ---------------------------------------------------------------- broch
def broch():
    SC = ["#908c80", "#858177", "#9a9587", "#7d7a71"]; J = "#4c4a44"; CD = "#6d6a62"; WL, WD, W = "#a87848", "#573824", "#7a4f30"; rn = random.Random(11)
    RO = lambda y: 3.02+.76*math.exp(-y/2.6)
    y = 0; out = []; tops = []; i = 0
    while y < 8.0:
        h = rn.uniform(.30, .47) if i else .52; r = RO(y+h/2)+(rn.uniform(-.035, .035) if i else .07); n = rn.choice((19, 21, 23, 26)) if i else 17; sg = (RO(y)-RO(y+h))/2; ph = rn.uniform(0, 19); pit = 2*math.pi*r/n; f = rn.uniform(.40, .62)
        out.append(turn(f"course{i}", [lathe("ring", [0, y, 0], [R([r+sg-.045, 0]), R([r+sg, .045]), R([r-sg, h-.045]), R([r-sg-.045, h+.012])], SC[i*3 % 4]), box("heads", [0, y+h/2, 0], [pit*f, h+.3, 1.3], J, mode="seam", blend=.026, repeat=rad(n, r))], round(ph, 1)))
        if i % 2 == 0 and i:           # a few stones stand proud, tilted
            c = rn.choice((3, 4, 5)); out.append(turn(f"proud{i}", [grp("s", [box("s", [0, 0, 0], [pit*rn.uniform(.65, .95), h*.92, .5], SC[(i+1) % 4], round=.12, rotate=[rn.uniform(-6, 6), rn.uniform(-9, 9), rn.uniform(-3, 3)])], at=[0, y+h/2, 0], repeat=rad(c, r-.18))], round(rn.uniform(0, 90), 1)))
        y += h; tops.append(y); i += 1
    near = lambda v: min(tops, key=lambda t: abs(t-v))
    lathe_y = lambda ri, a, b: [[ri, a], [ri, b]]
    court = [cyl("court", [0, 5.3, 0], 1.72, 10, CD, mode="sub"), grp("gallery", [cyl("o", [0, 6.2, 0], 2.62, 7.4, J), cyl("i", [0, 6.2, 0], 2.20, 9, J, mode="sub")], mode="sub")]
    # the fallen side, stepping down course by course
    st = []
    for j, (w, yv, a, d) in enumerate(((5.0, 7.3, 0, 0), (4.3, 6.75, 5, .5), (3.7, 6.2, -5, .7), (3.1, 5.65, 4, .9), (2.5, 5.0, -4, 1.1), (1.6, 4.4, 3, 1.2))): b = near(yv); st.append(box(f"step{j}", [.12*(-1)**j, b+5, 5+d*.3], [w, 10, 10], CD, rotate=[0, a, 0]))
    fall = turn("fallen_side", st, 52, mode="sub")
    top = [t for t in tops if t > 6.0][:-1]; rim = []
    for j, t in enumerate(reversed(top)): rim.append(turn(f"rim{j}", [box("gone", [0, t+3, 5-2.1+3.9*j/(len(top)-1)], [14, 6, 10], CD)], 52+(26, -20, 12, -28, 18, -8)[j % 6], mode="sub"))
    rim.append(turn("bite", [box("bite", [0, near(7.6)+2, 3], [.8, 4, 2.2], CD, rotate=[0, 12, 0])], 216, mode="sub"))
    # stacked openings in the court wall, opposite the gap
    voids = turn("voids", [box("v", [0, 4.7, -1.9], [.55, .56, .7], J, repeat=lin(1, 4, 1, 0, .92, 0))], 52, mode="sub")
    inner = [grp("inner_beds", [box("b", [0, 0, 0], [3.9, .36, 3.9], J, repeat=lin(1, 11, 1, 0, .72, 0))], at=[0, 4.2, 0], mode="seam", blend=.02)]
    dw, dh = .98, 1.72; zf = RO(1)
    doorway = box("passage", [0, dh/2-.1, 3.0], [dw, dh+.2, 3.2], J, mode="sub", cone=.05)
    core = [grp("Tower", [*out, *court, *inner, fall, *rim, voids, doorway])]
    slabs = [grp("gallery_floors", [cyl("slab", [0, 0, 0], 2.72, .15, SC[2], repeat=lin(1, 3, 1, 0, 1.45, 0)), cyl("bore", [0, 0, 0], 2.1, 9, SC[2], mode="sub"), grp("j", [box("j", [0, 0, 0], [.012, 9, 1.2], J)], repeat=rad(18, 2.4), mode="seam", blend=.022)], at=[0, 4.0, 0])]
    slabs[0]["children"].append(turn("open", [box("o", [0, 0, 5], [1.9, 9, 10], J)], 52, mode="sub")); slabs[0]["children"][-1]["children"] = [box("o", [0, 5.55, 5], [3.6, 9, 10], J), box("o2", [0, 4.45, 5], [1.7, 7, 10], J)]
    ledge = grp("ledge", [cyl("o", [0, 2.72, 0], 1.80, .22, SC[2]), cyl("i", [0, 2.72, 0], 1.50, 1, SC[2], mode="sub")])
    stair = turn("gallery_stair", [box(f"tread{j}", [.0, 4.0+.27*j, 2.41], [.36, .28, .46], SC[j % 4], rotate=None) for j in range(0)], 0)
    front = [box("jamb", [dw/2+.17, .74, zf-.10], [.38, 1.62, .62], SC[2], round=.10, rotate=[-7, -4, 2]), box("jamb_l", [-dw/2-.18, .80, zf-.10], [.40, 1.68, .62], SC[0], round=.10, rotate=[-7, 5, -1]),
             grp("lintel", [tri("stone", .98, .80, .60, SC[2]), *[cut("tip", (.0, .70, 0), (.15, 1, .1), SC[2], 3), cut("ear", (.84, 0, .2), (1, .2, .25), SC[2], 3), cut("ear2", (-.88, 0, .2), (-1, .1, .2), SC[2], 3)]], at=[0, dh-.10, zf-.20], rotate=[-10, 0, 0]), box("sill", [0, .06, zf+.10], [1.30, .15, .80], SC[1], round=.15, rotate=[0, 3, 0])]
    front[2]["children"][0]["children"] = front[2]["children"][0]["children"]
    rub = []
    for j, (a, r, s) in enumerate(((36, 4.05, .62), (47, 4.25, .80), (57, 3.95, .95), (66, 4.25, .55), (74, 4.02, .70), (-38, 4.02, .50), (-150, 4.0, .6), (118, 3.98, .55), (28, 3.98, .40))):
        rub.append(box(f"rubble{j}", R([r*sind(a), s*.18, r*cosd(a)]), [s, s*.48, s*.66], SC[j % 4], round=.14, cone=.12, rotate=[rn.uniform(-22, 22), 37*j, rn.uniform(-16, 16)]))
    rub += [box("rubble_on", R([4.15*sind(57), .55, 4.15*cosd(57)]), [.62, .30, .42], SC[2], round=.14, rotate=[14, 20, -12]), box("ground", [0, -1, 0], [30, 2, 30], SC[0], mode="sub")]
    loose = [turn(f"loose{j}", [box("s", [x, near(v)+.10, z], s, SC[j], round=.14, rotate=[4, r, 3])], 52) for j, (x, v, z, s, r) in enumerate(((1.95, 6.2, 1.95, [.6, .28, .42], 20), (-1.95, 6.2, 1.9, [.55, .26, .4], -30), (.55, 4.4, 2.78, [.5, .24, .36], 35)))]
    stone = [*core, *slabs, ledge, *front, *rub, *loose]
    # timber floor on the ledge
    wood = [grp("floor", [cyl("deck", [0, 2.90, 0], 1.76, .13, W), box("boards", [0, 2.9, 0], [.01, 2, 9], WD, mode="seam", blend=.022, repeat=lin(13, 1, 1, .28)), box("hatch", [-.5, 2.9, -.3], [.75, 2, .75], WD, mode="sub")]), grp("ladder", [cyl("rail", [.24, 0, 0], .055, 1.7, WL, mirror="x", round=.3), cyl("rung", [0, 0, 0], .04, .5, WL, axis="x", repeat=lin(1, 5, 1, 0, .32, 0))], at=[-.5, 3.1, -.45], rotate=[-14, 0, 0])]
    zd = zf-.62; door = [grp("leaf", [box("b", [0, .87, zd], [dw+.10, 1.72, .10], W), box("l", [0, .87, zd], [.01, 4, 1], WD, mode="seam", blend=.016, repeat=lin(5, 1, 1, .20))]), box("ledge", [0, .87, zd+.06], [dw-.04, .13, .07], WL, repeat=lin(1, 2, 1, 0, 1.0, 0)), box("bar", [.30, .90, zd+.09], [.12, .16, .08], WL)]
    return ("Mass: some twenty stone courses of uneven height, each a turned ring a little in or out of a curve that swells at the foot. Cut: court, the gallery between the two walls, the fallen side in steps along the courses, bites in the rim, stacked openings, low doorway. Joints: head joints as radial seams, count and phase different in each course. "
            "Added: tilted stones standing proud, jamb slabs and a great triangular lintel, gallery floor slabs, timber floor and ladder inside, rubble below the gap. Asymmetric on purpose.",
            tags("broch", ["stone tower", "round tower", "ruined tower", "celtic tower", "pictish tower", "fort"], "ground", {"Stone": {"material": "sandstone", "condition": ["weathered", "broken"]}, "Wood": {"material": "lumber"}, "Wood_door": {"material": "oak"}}, style=["rustic"], setting=["ruins", "mountain"],
                 parts={"door": {"layers": ["Wood_door"], "joint": "hinge", "pivot": [-.54, 0, round(zd, 3)], "axis": [0, 1, 0]}}), [L("Stone", stone, .92), L("Wood", wood, .8), L("Wood_door", door, .8)])


# ---------------------------------------------------------------- dolmen
def dolmen():
    A, B, C, D, G = "#8d8b82", "#96938a", "#7f7d75", "#87857a", "#4d4c46"; M, M2 = "#66763a", "#7a8a45"
    from he15 import double, spiral
    # capstone, in its own tilted frame; its front face is z = zf + .16 y
    zf, sl = 1.16, .16; nn = np.array([0, -sl, 1.]); m = lambda x, y: (x, y, zf+sl*y)
    cap = rock("cap", [3.72, 1.02, 2.62], B, 3, 11, [((0, 0, zf), nn), ((1.62, 0, .9), (1, -.15, .75)), ((-1.60, 0, .85), (-1, .2, .7)), ((0, .47, .9), (.05, 1, .45)), ((0, -.42, .8), (0, -1, .35)), ((-1.0, .40, 0), (-.38, 1, .05)), ((1.1, .43, -.3), (.22, 1, -.25))], keep=(0, 0, 1), tight=.84, soft=.035)
    cap += [box("ledge", [1.72, .36, -.55], [.8, .22, 1.3], C, rotate=[4, 12, -14], mode="sub", blend=.02), box("ledge2", [.95, .50, 1.12], [.8, .16, .34], C, rotate=[24, 8, -12], mode="sub", blend=.02), box("chip", [-1.75, -.32, .95], [.6, .3, .5], C, rotate=[10, 38, 20], mode="sub", blend=.02)]
    r = .036; put = lambda n, pts: spl(n, [(*m(x, y), q) for x, y, q in pts], G, .006, mode="sub")
    sp = lambda cx, cy, r0, t, a0, h: [(x, y, r) for x, y in spiral(cx, cy, r0, .03, t, a0, h, 10)]
    carv = [put("spiral_mid", sp(0, .0, .32, 2.7, 200, 1)), put("spiral_l", sp(-.74, .02, .27, 2.3, -20, -1)), put("spiral_r", sp(.76, -.02, .28, 2.3, 200, 1))]
    capg = lambda extra=(), kids=None, **k: grp("Capstone", [*(kids or cap), *extra], at=[0, 2.08, 0], rotate=[4, -3, -6], **k)
    # uprights
    def up(n, x, z, yaw, lean, size, seed, c, planes=(), keep=None, extra=()): return grp(n, [*rock(n, size, c, seed, 8, planes, keep, .84, .03), *extra], at=[x, size[1]/2-.12, z], rotate=[lean[0], yaw, lean[1]])
    fz = .30; um = lambda x, y: (x, y, fz)
    tri_ = []
    for i, a in enumerate((90, 210, 330)):
        cx, cy = .165*cosd(a), .30+.165*sind(a); tri_.append(spl(f"arm{i}", [(x, y, fz, .027) for x, y in spiral(cx, cy, .140, .02, 1.75, a+180, 1, 9)], G, .005, mode="sub"))
    ch = [spl(f"chevron{i}", [(-.26, y-.06, fz, .027), (-.13, y+.05, fz, .027), (0, y-.06, fz, .027), (.13, y+.05, fz, .027), (.26, y-.06, fz, .027)], G, .004, mode="sub") for i, y in enumerate((-.20, -.36))]
    for x in ch: x["curvature"] = 0
    ups = [up("Upright_l", -1.02, .52, 6, (3, 3), [.86, 1.96, .78], 8, A, [((0, 0, fz), (0, 0, 1))], (0, 0, 1), tri_+ch), up("Upright_r", 1.08, .42, -14, (2, -4), [.80, 1.80, .82], 21, D), up("Upright_back", .06, -.78, 4, (-5, 1), [1.10, 1.90, .72], 33, C)]
    small = []
    for i, (x, z, s, yaw) in enumerate(((-1.62, .72, .46, 20), (-1.36, -.02, .55, 70), (1.62, .10, .52, 10), (1.50, .82, .34, 50), (.85, -1.02, .50, 30), (-.45, .86, .30, 15))):
        small.append(grp(f"stone{i}", rock("s", [s, s*.66, s*.80], (A, C, D, B)[i % 4], 40+i, 5, tight=.82, soft=.012), at=[x, s*.22, z], rotate=[8*(-1)**i, yaw, 6]))
    stone = [capg(carv), *ups, *small, box("ground", [0, -1, 0], [20, 2, 20], A, mode="sub")]
    # moss: swollen copies of the stones, only where pads of moss lie
    def pads(seed, spots, c):
        """Ragged cushions: big flat pads broken up by smaller ones round their edge, a few lumps standing up, bites out of the outline."""
        rn = random.Random(seed); big, lump, bite = [], [], []
        for i, (p, s) in enumerate(spots):
            big.append(ball(f"pad{i}", p, s, c, blend=.03))
            for j in range(4):
                a = 90*j+rn.uniform(-25, 25); q = (.5*s[0]*cosd(a), .5*s[2]*sind(a)); w = rn.uniform(.16, .34)
                (bite if j % 5 == 1 else big).append(ball(f"edge{i}_{j}", R([p[0]+q[0], p[1], p[2]+q[1]]), R([w*rn.uniform(.8, 1.5), s[1], w]), c, blend=.03, **({"mode": "sub"} if j % 5 == 1 else {})))
        return big+bite
    def lumps(F, seed, spots, c):
        rn = random.Random(seed); out = []
        for i in range(len(spots)*2):
            p, s = spots[i % len(spots)]; x, z = p[0]+rn.uniform(-.3, .3)*s[0], p[2]+rn.uniform(-.3, .3)*s[2]
            h, _ = F.hit(np.array([x, 1.5, z]), np.array([0, -1., 0])); w = rn.uniform(.16, .30); out.append(ball(f"cushion{i}", R(h+[0, .0, 0]), R([w, w*.42, w*.9]), c, blend=.05))
        return out
    from he01 import Field
    spots = [((-.95, .42, -.2), (1.3, .8, 1.3)), ((-.25, .50, -.55), (1.4, .7, .9)), ((-1.35, .30, .55), (.6, .62, .8)), ((.75, .50, -.75), (1.1, .6, .7)), ((-.35, .42, .70), (.55, .60, .62)), ((-1.75, 0, -.3), (.36, .8, .7))]
    moss = [capg(kids=[*pads(2, spots, M), grp("skin", inflate(cap, .035, M), mode="intersect", blend=.02), *lumps(Field(cap), 5, spots[:5], M)])]
    for j, (u, ps) in enumerate(((ups[0], (((-.30, -.85, .2), (.45, .7, .7)), ((.35, -.95, .0), (.4, .6, .8)))), (ups[1], (((.2, -.82, .2), (.6, .5, .8)), ((-.38, -.6, .25), (.3, .9, .5)))), (ups[2], (((.0, -.8, -.2), (1.0, .6, .7)), ((.5, -.5, -.2), (.4, .9, .6)))))):
        body = [x for x in u["children"] if x["name"][:3] not in ("arm", "che")]; moss.append(grp(f"moss{j}", [*pads(20+j, ps, M2), grp("skin", inflate(body, .030, M2), mode="intersect", blend=.02)], at=u["at"], rotate=u["rotate"]))
    moss.append(box("ground", [0, -1, 0], [20, 2, 20], M, mode="sub"))
    return ("Mass: one huge capstone and three uprights, each a block cut by ten or more tilted planes on all sides, leaning against each other. Cut: three pecked spirals along the capstone's front, a triple spiral and chevrons on the left upright. Added: packing stones at the feet. "
            "Moss: pads clipped by swollen copies of the stones, on top and at the damp feet. Asymmetric on purpose.",
            tags("dolmen", ["stone tomb", "megalith", "portal tomb", "burial chamber", "standing stones", "stone table"], "ground", {"Stone": {"material": "granite", "finish": ["carved"], "condition": ["weathered", "mossy"]}, "Moss": {"material": "moss"}}, setting=["ruins", "graveyard", "forest"]),
            [L("Stone", stone, .92), L("Moss", moss, 1)])


if __name__ == "__main__":
    TMP = ROOT / "_scratch/he20"; memo = TMP / "numbers.json"; TMP.mkdir(parents=True, exist_ok=True)
    nums = json.load(open(memo)) if memo.exists() else {}
    for t in sys.argv[1:] or TYPES:
        d = ROOT / TYPES[t] / t / "candidates"; d.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        about, tg, layers = globals()[t]()
        json.dump(clean({"about": about, "tags": tg, "layers": layers}), open(d / f"{nums[t]}.json", "w"), indent=1)
        print(t, nums[t])
    json.dump(nums, open(memo, "w"))
