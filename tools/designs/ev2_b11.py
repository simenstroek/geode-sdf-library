"""ev2 batch b11: eighteen redone everyday things. Usage: python tools/designs/ev2_b11.py [name ...]"""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, lin, rad, lathe, L
from he01 import spl, R

AR, D, PR, GA, HH = ("everyday/architecture/buildings/", "everyday/props/decor/", "everyday/props/household/", "everyday/props/garden/", "everyday/props/")
M = dict(mirror="x")
def rod(n, a, b, r, c, **k): return {"name": n, "brush": "cylinder", "from": R(a), "to": R(b), "radius": round(r, 5), "color": c, "blend": k.pop("blend", 0), "round": k.pop("round", 0), **k}
def T(is_, aka, mats, mount, setting, **k):
    return {"schema": 1, "is": is_, "aka": aka, "mount": mount, "setting": setting, "layers": {n: ({"material": v} if isinstance(v, str) else v) for n, v in mats.items()}, **k}
def save(d, cand, about, tags, layers):
    p = ROOT / d / "candidates" / f"{cand}.json"
    json.dump({"about": about, "tags": tags, "layers": layers}, open(p, "w"), indent=1, default=float); print(d.split("/")[-1], cand)
def ring(n, at, ro, ri, h, c, axis="y", rnd=0, **k):
    q = {} if axis == "y" else {"axis": axis}
    return grp(n, [cyl("o", [0, 0, 0], ro, h, c, round=rnd, **q), cyl("i", [0, 0, 0], ri, h*3, c, mode="sub", **q)], at=list(at), **k)
OUT = {}
def piece(f): OUT[f.__name__] = f; return f


# ================================================================ bunker
@piece
def bunker():
    C, C2, C3, ST, ST2, DK, GR = "#bdb8ab", "#a9a498", "#cbc7bb", "#6d757a", "#4c5357", "#1c1e1f", "#6f8a46"
    W, Dp, H = 6.0, 5.0, 2.9
    body = [box("block", [0, H/2, 0], [W, H, Dp], C, round=.02)]
    body += [box("bev_x", [W/2, H, 0], [1.25, 1.25, Dp+1], C3, mode="sub", rotate=[0, 0, 45], **M),
             grp("bev_z", [box("cut", [0, 0, 0], [W+1, 1.25, 1.25], C3, mode="sub", rotate=[45, 0, 0])], at=[0, H, Dp/2], mode="sub"),
             grp("bev_zb", [box("cut", [0, 0, 0], [W+1, 1.25, 1.25], C3, mode="sub", rotate=[45, 0, 0])], at=[0, H, -Dp/2], mode="sub")]
    body[2] = grp("bev_front", [box("cut", [0, 0, 0], [W+1, 1.25, 1.25], C3, rotate=[45, 0, 0])], at=[0, H, Dp/2], mode="sub")
    body[3] = grp("bev_back", [box("cut", [0, 0, 0], [W+1, 1.25, 1.25], C3, rotate=[45, 0, 0])], at=[0, H, -Dp/2], mode="sub")
    # roof collar round the hatch
    body += [cyl("collar", [1.0, H+.07, -.6], .72, .20, C2, round=.1)]
    body += [cyl("hatch_seat", [1.0, H+.17, -.6], .52, .10, DK, mode="sub")]
    # front: deep stepped slit on the left, door on the right
    fz = Dp/2
    body += [box("slit_frame", [-1.15, 1.78, fz], [2.75, .72, .30], C2, mode="sub"),
             box("slit", [-1.15, 1.76, fz-.3], [2.35, .36, .70], DK, mode="sub"),
             box("lintel", [-1.15, 2.24, fz-.02], [3.0, .20, .20], C3, round=.1),
             box("sill", [-1.15, 1.37, fz-.02], [2.9, .12, .22], C3, round=.15),
             box("doorway", [1.55, 1.02, fz], [1.20, 2.04, .50], DK, mode="sub"),
             box("door_head", [1.55, 2.17, fz-.02], [1.56, .22, .20], C3, round=.08),
             box("jamb", [.88, 1.02, fz-.02], [.14, 2.04, .14], C2, round=.1), box("jamb_r", [2.22, 1.02, fz-.02], [.14, 2.04, .14], C2, round=.1),
             box("step", [1.55, .07, fz+.42], [1.55, .14, .80], C2, round=.08)]
    # other sides: narrow slits
    body += [box("side_frame", [W/2, 1.75, 0], [.30, .62, 2.3], C2, mode="sub", **M), box("side_slit", [W/2-.3, 1.75, 0], [.70, .26, 1.9], DK, mode="sub", **M),
             box("side_lintel", [W/2-.02, 2.16, 0], [.20, .18, 2.55], C3, round=.1, **M),
             box("back_frame", [0, 1.75, -fz], [2.3, .62, .30], C2, mode="sub"), box("back_slit", [0, 1.75, -fz+.3], [1.9, .26, .70], DK, mode="sub"),
             box("back_lintel", [0, 2.16, -fz+.02], [2.55, .18, .20], C3, round=.1)]
    # pour lines of the form boards
    body += [box("pour", [0, .92, 0], [W+.02, .022, Dp+.02], C2, mode="seam" if False else "sub"), box("pour_core", [0, .92, 0], [W-.05, .03, Dp-.05], C)]
    # sloping wedge buttresses at the four corners
    def butt(n, x, z, ry):
        return grp(n, [box("w", [0, .70, .34], [.72, 1.40, .78], C, round=.03),
                       grp("slope", [box("cut", [0, .5, 0], [1.2, 1.0, 2.0], C3, rotate=[0, 0, 0])], at=[0, 1.12, .60], rotate=[40, 0, 0], mode="sub")], at=[x, 0, z], rotate=[0, ry, 0])
    body += [butt("b_fl", -2.55, fz-.05, -22), butt("b_fr", 2.62, fz-.05, 22), butt("b_bl", -2.55, -fz+.05, -158), butt("b_br", 2.62, -fz+.05, 158)]
    # door leaf (hinge at its left edge)
    z = fz-.10
    door = [box("leaf", [1.55, 1.07, z], [1.14, 1.90, .10], ST, round=.08),
            box("panel", [1.55, 1.07, z+.06], [.90, 1.62, .03], "#737c81", round=.1),
            grp("hinges", [cyl("pin", [.99, .55, z+.08], .055, .26, ST2, round=.2), box("strap", [1.18, .55, z+.075], [.42, .09, .04], ST2, round=.2)]),
            grp("hinges2", [cyl("pin", [.99, 1.60, z+.08], .055, .26, ST2, round=.2), box("strap", [1.18, 1.60, z+.075], [.42, .09, .04], ST2, round=.2)]),
            box("handle", [1.95, 1.05, z+.13], [.07, .34, .07], ST2, round=.4), box("handle_base", [1.95, 1.05, z+.08], [.13, .46, .04], ST2, round=.2),
            box("peephole", [1.55, 1.62, z+.07], [.34, .09, .05], DK, mode="sub"),
            grp("rivets", [ball("rivet", [0, 0, 0], .06, ST2)], at=[1.55, 1.07, z+.075], repeat=lin(3, 2, 1, .40, 1.50, 0))]
    hy = H+.20
    hatch = [cyl("lid", [1.0, hy, -.6], .50, .16, ST2, round=.2), cyl("dome", [1.0, hy+.09, -.6], .38, .08, ST, round=.4),
             ring("wheel", [1.0, hy+.21, -.6], .22, .16, .06, "#8a9297", rnd=.4), box("spoke", [1.0, hy+.21, -.6], [.36, .045, .055], "#8a9297"),
             box("spoke2", [1.0, hy+.21, -.6], [.055, .045, .36], "#8a9297"), cyl("hub", [1.0, hy+.16, -.6], .06, .12, ST2),
             box("hinge", [1.0, hy, -1.13], [.34, .10, .14], ST, round=.2)]
    vent = [cyl("vent_pipe", [-1.5, H+.30, -.9], .15, .62, ST2, round=.05), cyl("vent_cap", [-1.5, H+.66, -.9], .27, .12, ST, round=.5)]
    grass = []
    for i, (x, z_, s) in enumerate([(-2.9, 2.75, 1.1), (-.4, 2.6, .7), (3.15, 1.2, .9), (-3.15, -.8, 1.0), (.9, -2.65, .8), (-1.9, -2.65, 1.0), (3.1, -2.0, .7)]):
        grass.append(grp(f"tuft{i}", [ball("base", [0, .06, 0], [.55, .24, .42], GR),
                                      rod("blade", (-.06, .05, 0), (-.20, .34, .02), .035, "#7f9c50", cone=.8), rod("blade2", (.03, .05, .02), (.06, .42, .05), .038, "#88a657", cone=.8),
                                      rod("blade3", (.08, .05, -.02), (.24, .30, -.04), .035, "#7f9c50", cone=.8)], at=[x, 0, z_], size=s))
    tags = T("bunker", ["shelter", "pillbox", "underground shelter"], {"Concrete": "concrete", "Steel_vent": "steel", "Steel_hatch": "steel", "Steel_door": "steel", "Grass": "grass"}, "ground", ["battlefield"],
             parts={"door": {"layers": ["Steel_door"], "joint": "hinge", "pivot": [.99, 1.07, z+.08], "axis": [0, 1, 0]},
                    "hatch": {"layers": ["Steel_hatch"], "joint": "hinge", "pivot": [1.0, hy, -1.16], "axis": [1, 0, 0]}})
    save(AR+"bunker", "c02", "Squat square concrete pillbox with chamfered roof edges, a deep stepped front slit with lintel and sill, slits on the other sides, corner buttresses, pour lines, a riveted steel door with hinges and handle, a wheel hatch in a collar on the roof, a capped vent pipe and grass tufts.",
         tags, [L("Concrete", body), L("Steel_vent", vent, .5, .5), L("Steel_hatch", hatch, .4, .6), L("Steel_door", door, .45, .5), L("Grass", grass)])


# ================================================================ chimera
@piece
def chimera():
    import animal_kit as K
    import beasts as B
    C, C2, W, HA, HA2, RB = "#e2c494", "#d4b07c", "#f1e2c4", "#8a4a25", "#a35c2f", "#c2413d"
    H = .66
    b = K.body(H=H, L=.66, belly=.47, r=.180, t=.060, c=C, paw=dict(w=.115, l=.135, h=.058, claw=.008, horn="#5a4636"), step=.07, blend=.035, wide=.60)
    neck = [spl("neck", [(0, .56, .19, .140), (0, .68, .26, .118), (0, .79, .30, .100)], C, .05)]
    # the head, in head lengths
    h = B.Head(C)
    h.mass(ball("cranium", [0, .10, .24], [.64, .58, .62], C), ball("cheek", [.15, -.06, .32], [.32, .34, .40], C, blend=.07, **M),
           ball("muzzle", [0, -.09, .68], [.40, .32, .48], W, blend=.09), ball("flew", [.10, -.13, .74], [.24, .24, .30], W, blend=.04, **M),
           ball("jaw", [0, -.25, .56], [.30, .15, .44], W, blend=.03))
    for i, (x, y, z, sx, sy, sz, rz) in enumerate([(.19, .205, .475, .18, .060, .09, -28), (.24, -.20, .52, .15, .28, .16, 25), (.07, -.175, .86, .18, .11, .12, -20), (.15, -.20, .76, .12, .24, .14, 14)]):
        h.coat.append(ball(f"brow{i}", [x, y, z], [sx, sy, sz], W if i else C, blend=.025, rotate=[0, 0, rz], **M))
    h.coat.append(ball("chin_tuft", [0, -.36, .66], [.20, .26, .20], W, blend=.05))
    # open smiling mouth with a tongue
    h.coat.append(ball("mouth", [0, -.225, .80], [.24, .12, .34], "#5a2a28", mode="sub", blend=.01))
    ey = []
    ex, eyy, ez = .155, .085, .515
    h.coat.append(ball("socket", [ex, eyy, ez+.035], [.15, .14, .12], C2, mode="sub", blend=.02, **M))
    ey.append(grp("eyes", [ball("eyeball", [ex, eyy, ez-.025], .125, "#4a2a16"), ball("pupil", [ex-.004, eyy, ez+.033], [.072, .076, .022], "#140d0a"),
                           ball("glint", [ex+.018, eyy+.022, ez+.043], [.028, .028, .016], "#f4f6f8")], mirror="x"))
    tongue = [ball("tongue", [0, -.265, .85], [.13, .07, .22], "#e07a80", rotate=[28, 0, 0]),
              ball("nose", [0, -.005, .925], [.19, .14, .14], "#231b19"), ball("nostril", [.047, -.01, .99], [.05, .045, .05], "#0c0908", mode="sub", **M)]
    # soft hanging ears with a long tuft
    for sg in (1, -1):
        h.coat.append(grp(f"ear{sg}", [ball("root", [sg*.33, .25, .17], [.34, .23, .26], C2, rotate=[0, 0, -sg*14]),
                                       ball("flap", [sg*.485, -.01, .19], [.18, .58, .40], C2, blend=.05, rotate=[0, 0, sg*12]),
                                       ball("tuft", [sg*.54, -.27, .21], [.13, .30, .23], C2, blend=.03, rotate=[0, 0, sg*22]),
                                       ball("tuft2", [sg*.50, -.27, .10], [.10, .24, .14], C, blend=.02, rotate=[10, 0, sg*5]),
                                       ball("tuft3", [sg*.50, -.25, .30], [.10, .22, .14], C, blend=.02, rotate=[-10, 0, sg*9])], blend=.015))
    for i, (x, y, z, rz, rx, s) in enumerate([(0, .42, .36, 0, 35, 1.1), (.09, .41, .30, -30, 15, 1.0), (-.09, .41, .30, 30, 15, 1.0), (.05, .39, .42, -20, 55, .8)]):
        h.coat.append(ball(f"crown{i}", [x, y, z], [.13*s, .20*s, .12*s], C if i else W, blend=.035, rotate=[rx, 0, rz]))
    at, ro, ln = (0, .838, .325), [6, 0, 0], .325
    hd = h.place(at, ro, ln, .035)
    hd["eyes"] = [grp("Head", ey, at=R(at), rotate=ro, size=ln)]
    face = grp("Face", tongue, at=R(at), rotate=ro, size=ln)
    # the tail, plumed
    tl = [spl("tail", [(0, .60, -.31, .050), (0, .66, -.43, .044), (0, .77, -.485, .034), (0, .86, -.465, .018)], C, .025)]
    def tuft(n, at, d, c=C, rot=(0, 0, 0), bl=.012): return ball(n, list(at), list(d), c, rotate=list(rot), blend=bl)
    tl += [tuft(f"plume{i}", p, d, W if i % 2 else C, r) for i, (p, d, r) in enumerate([((0, .60, -.445), (.052, .16, .07), (35, 0, 0)), ((0, .68, -.525), (.052, .17, .068), (55, 0, 0)), ((0, .775, -.545), (.048, .16, .06), (85, 0, 0)), ((0, .85, -.52), (.038, .13, .048), (-55, 0, 0))])]
    chest = [ball("ruff", [0, .53, .33], [.24, .24, .16], W, blend=.05)]
    for i, (x, y, z, rz, s) in enumerate([(0, .405, .365, 0, 1.15), (.062, .435, .358, 16, 1.0), (-.062, .435, .358, -16, 1.0), (.11, .495, .325, 32, .85), (-.11, .495, .325, -32, .85)]):
        chest.append(tuft(f"chest{i}", (x, y, z), (.07*s, .17*s, .075*s), W, (-10, 0, rz), .018))
    for q in ("fl", "fr", "hl", "hr"):
        J = b.J[q]; sg = 1 if J["foot"][0] > 0 else -1; front = q[0] == "f"
        a = np.asarray(J["wri" if front else "hock"], float); f = np.asarray(J["foot"], float)
        up = np.asarray(J["elb" if front else "sti"], float)
        chest.append(tuft("feather_"+q, ((a[0]+up[0])/2, (a[1]+up[1])/2-.01, (a[2]+up[2])/2-.040), (.050, .17, .07), C, (18 if front else -15, 0, 0), .025))
        chest.append(tuft("cuff_"+q, (f[0], .085, f[2]+.002), (.108, .10, .112), W, (0, 0, 0), .025))
    bib = K.patches("bib", b.core+neck, [K.patch("breast", (0, .55, .30), (.24, .34, .24))], W, .004, blend=.03)
    coat = [*b.coat, *neck, *hd["coat"], *tl, *chest, bib]
    # braids from under the ears, down over the chest
    hair, rib = [], []
    for sg in (1, -1):
        pts = [(sg*.105, .875, .415), (sg*.112, .80, .455), (sg*.098, .70, .462), (sg*.090, .575, .448)]
        hair.extend(B.plait(f"braid{sg}", pts, [.022, .031, .028, .022], 10, HA, HA2))
        hair.append(ball(f"root{sg}", [sg*.078, .945, .398], [.052, .125, .055], HA, rotate=[0, 0, sg*38]))
        hair.append(grp(f"end{sg}", [ball("t0", [0, -.030, 0], [.042, .100, .040], HA), ball("t1", [sg*.015, -.026, 0], [.022, .082, .024], HA2, rotate=[0, 0, sg*16]), ball("t2", [-sg*.012, -.026, .004], [.022, .078, .024], HA2, rotate=[0, 0, -sg*14])], at=[sg*.089, .540, .450]))
        rib.append(grp(f"tie{sg}", [cyl("band", [0, 0, 0], .0220, .030, RB, round=.4), ball("loop", [.026, .002, .012], [.040, .024, .018], RB, rotate=[0, 0, 24], mirror="x")], at=[sg*.090, .566, .449]))
    hair.append(ball("forelock", [0, .985, .402], [.10, .040, .075], HA, rotate=[20, 0, 0]))
    for i, (x, y, z, dy, rx) in enumerate([(.115, .365, .12, .11, 20), (.11, .355, .02, .13, 5), (.11, .37, -.08, .11, -15), (.10, .56, -.33, .15, 30), (.06, .51, -.35, .17, 18)]):
        chest.append(ball(f"shag{i}", [x, y, z], [.065, dy, .10], C, rotate=[rx, 0, -8], blend=.022, mirror="x"))
    meat = K.inflate(b.core, -.022, "#a8443c")
    Ls = [("Meat", meat, .6), ("Fur", [grp("coat", coat)], .85), ("Skin", [face], .45), ("Horn", b.horn, .45), ("Eyes", hd["eyes"], .12), ("Hair", hair, .6), ("Ribbon", rib, .7)]
    lay = K.finish([L(n, s, r) for n, s, r in Ls])
    off = lay[0]["shapes"][0]["at"]
    tags = T("chimera", ["dog girl", "alchemy beast", "hybrid"], {"Meat": "meat", "Fur": {"material": "fur", "hollow": True}, "Skin": "skin", "Horn": "horn", "Eyes": "obsidian", "Hair": "hair", "Ribbon": "cloth"}, "ground", ["laboratory"],
             sockets={"head": {"takes": "head", "at": [round(off[0], 4), round(.92+off[1], 4), round(.39+off[2], 4)], "size": .21}})
    save(HH+"animals/chimera", "c02", "Big gentle shaggy dog, standing: smooth pale golden coat with cream muzzle, brows, beard, chest ruff, leg feathering, paw cuffs and plumed tail in a few large tufts; hanging ears, warm eyes, open smiling mouth with tongue, black nose; two real plaited chestnut braids tied with red ribbons.", tags, lay)


# ================================================================ barrette (claw clip, modelled twice life size; tags scale 2)
@piece
def barrette():
    A, A2, A3, ST = "#8a3f14", "#3a1a0c", "#c57a2a", "#b9c0c8"
    U = .5   # group size: splines are at least .01 thick, so draw at twice the size
    def q(*p): return [(x/U, y/U, z/U, r/U) for x, y, z, r in p]
    X = [-.070, -.042, -.014, .014, .042, .070]
    jaws = []
    for sg in (1, -1):                       # sg: front (+z) and back jaw; the teeth of one sit between those of the other
        kids = [spl("spine", q((-.076, .046, sg*.024, .0062), (-.040, .062, sg*.024, .0068), (.040, .062, sg*.024, .0068), (.076, .046, sg*.024, .0062)), A, .006)]
        for i, x in enumerate(X):
            x = x+sg*.0065; top = .0605 if abs(x) < .05 else .050
            kids.append(spl(f"tooth{i}", q((x, top, sg*.023, .0056), (x, .036, sg*.040, .0054), (x, .012, sg*.026, .0052), (x, .0062, -sg*.014, .0052)), A if i % 2 else A3, .004))
        kids.append(spl("lever", q((-.026, .062, sg*.020, .0068), (-.031, .085, sg*.003, .0062), (-.034, .100, -sg*.020, .0060)), A, .004))
        kids.append(spl("lever2", q((.026, .062, sg*.020, .0068), (.031, .085, sg*.003, .0062), (.034, .100, -sg*.020, .0060)), A, .004))
        kids.append(ball("paddle", [0, .100/U, -sg*.021/U], [.090/U, .013/U, .030/U], A, blend=.008/U, rotate=[sg*32, 0, 0]))
        jaws += kids
    spots = []
    for i, (x, y, z, s) in enumerate([(-.052, .060, .030, 1.0), (.008, .068, .026, 1.2), (.052, .056, .029, .9), (-.020, .066, -.029, 1.1), (.040, .062, -.027, 1.0), (-.064, .052, -.028, .8), (.016, .100, .022, 1.0), (-.018, .101, -.022, 1.1)]):
        spots.append(ball(f"spot{i}", [x/U, y/U, z/U], [.020*s/U, .013*s/U, .013*s/U], A2 if i % 3 else A3))
    skin = [dict(x) for x in jaws]
    mott = grp("mottle", [grp("spots", spots), grp("skin", [{**x, "color": A2, "blend": 0, **({"points": [[*p[:3], p[3]+.0005/U] for p in x["points"]]} if "points" in x else {"size": [v+.001/U for v in x["size"]]})} for x in skin], mode="intersect")])
    coil = [cyl("pin", [0, .066/U, 0], .0050/U, .082/U, ST, axis="x", round=.3)]
    coil += [grp("coil", [ring("turn", [0, 0, 0], .0125/U, .0068/U, .0055/U, "#c9d0d6", axis="x", rnd=.4)], at=[0, .066/U, 0], repeat=lin(5, 1, 1, .0072/U, 0, 0))]
    coil += [rod("arm", (-.018/U, .066/U, 0), (-.022/U, .056/U, .026/U), .0032/U, ST), rod("arm2", (.018/U, .066/U, 0), (.022/U, .056/U, -.026/U), .0032/U, ST)]
    coil += [ball("cap", [.042/U, .066/U, 0], [.010/U, .016/U, .016/U], ST, **M)]
    tags = T("barrette", ["hair clip", "hair slide", "hairclip"], {"Plastic": "plastic", "Steel": "steel"}, "surface", ["home", "bedroom"], scale=2)
    save(HH+"clothing/barrette", "c02", "Tortoiseshell claw clip for hair: two arched jaws whose curved teeth interlock, two flared finger paddles on top, dark and honey mottling, a steel coil spring on a pin. Built twice life size.",
         tags, [L("Plastic", [grp("clip", [*jaws, mott], size=U)], .2), L("Steel", [grp("spring", coil, size=U)], .3, .8)])


# ================================================================ moustache
@piece
def moustache():
    H1, H2, H3, P1, P2 = "#4a2a18", "#6a4026", "#2f190d", "#ecd9b8", "#d9bf94"
    U = .2
    def q(pts, dz=0, f=1): return [(x/U, y/U, (z+dz)/U, r*f/U) for x, y, z, r in pts]
    base = [(.0035, .040, .012, .0100), (.020, .044, .012, .0125), (.036, .037, .012, .0095), (.049, .032, .012, .0058), (.060, .037, .012, .0034), (.062, .049, .012, .0026), (.055, .054, .012, .0024), (.050, .049, .012, .0024)]
    half = [spl("body", q(base[:5]), H1), spl("curl", q(base[4:]), H1, .003/U)]
    strands = []
    for i, (dy, r) in enumerate([(.0062, .0032), (-.0006, .0030), (-.0072, .0028)]):
        strands.append(spl(f"strand{i}", [((.006)/U, (.041+dy)/U, .0205/U, r/U), (.022/U, (.0445+dy*1.1)/U, .0225/U, r*1.05/U), (.040/U, (.035+dy*.6)/U, .0195/U, r*.7/U), (.055/U, (.0335+dy*.2)/U, .0140/U, .0018/U)], H2 if i != 1 else H3, .0012/U))
    hair = [grp("half", [*half, *strands], mirror="x"), ball("middle", [0, .040/U, .0125/U], [.012/U, .017/U, .015/U], H1, blend=.004/U),
            box("parting", [0, .046/U, .022/U], [.0016/U, .022/U, .008/U], H3, mode="sub")]
    W, Hh = .142, .070
    card = [box("plate", [0, Hh/2, .001], [W, Hh, .006], P1, round=.03),
            box("corner", [W/2, Hh, .001], [.020, .020, .03], P2, mode="sub", rotate=[0, 0, 45], **M),
            box("corner_low", [W/2, 0, .001], [.008, .008, .03], P2, mode="sub", rotate=[0, 0, 45], **M),
            grp("border", [box("o", [0, Hh/2, .004], [W-.012, Hh-.012, .0024], P2), box("i", [0, Hh/2, .004], [W-.018, Hh-.018, .02], P2, mode="sub")]),
            box("foot", [0, .004, -.006], [.090, .008, .030], P2, round=.1),
            grp("strut", [box("s", [0, 0, 0], [.028, .050, .004], P2)], at=[0, .024, -.011], rotate=[20, 0, 0])]
    tags = T("moustache", ["mustache", "fake moustache", "false moustache", "whiskers"], {"Paper": "paper", "Hair": "hair"}, "surface", ["home", "bedroom"])
    save(HH+"clothing/moustache", "c02", "Brown handlebar false moustache with curled tips and combed strands, mounted on a small cream display card with clipped corners, an inner border and a stand.",
         tags, [L("Paper", card), L("Hair", [grp("tache", hair, size=U)], .7)])


# ================================================================ curtain
@piece
def curtain():
    C1, C2, C3, BR, BR2 = "#b7282e", "#9d1f27", "#c5363a", "#c9a04a", "#a88334"
    TOP = 2.10
    half = []
    n = 8
    for i in range(n):
        u = i/(n-1)                     # 0 at the outer edge, 1 inner
        x0 = .99-.80*u; xp = .985-.19*u; xb = 1.00-.40*u
        z = .026 if i % 2 else -.020
        col = (C1, C2, C3, C2)[i % 4]
        half.append(spl(f"fold{i}", [(x0, TOP-.02, z*.8, .056), (x0*.60+xp*.40, 1.45, z*1.5, .064), (xp, .83, z*.6, .036), (xb+.004, .42, z*1.3, .056), (xb, .02, z*1.6, .068)], col, .030))
    half.append(box("floor", [.6, -1, 0], [2, 2, 2], C2, mode="sub"))
    cloth = [grp("left", half, mirror="x")]
    ties = []
    ties.append(grp("band", [grp("o", [ball("loop", [0, 0, 0], [.33, .105, .17], C3)]), box("flat", [0, 0, 0], [.5, .072, .5], C3, mode="intersect", rotate=[0, 0, 10])], at=[.885, .84, .005], mirror="x"))
    ties.append(grp("knot", [ball("knot", [0, 0, 0], [.07, .09, .06], C1), rod("tail", (0, -.01, 0), (-.03, -.16, .01), .022, C1, cone=-.5, round=.4)], at=[.74, .82, .09], mirror="x"))
    head = [grp("tops", [ball("pleat", [0, 0, 0], [.085, .11, .10], C1)], at=[.59, TOP-.005, .004], repeat=lin(8, 1, 1, .114, 0, 0), mirror="x")]
    ry = TOP+.085
    brass = [cyl("rod", [0, ry, 0], .022, 2.24, BR, axis="x"),
             grp("finial", [ball("knob", [1.165, ry, 0], .085, BR), cyl("collar", [1.12, ry, 0], .034, .03, BR2, axis="x", round=.3), ball("tip", [1.215, ry, 0], .036, BR2)], mirror="x"),
             grp("rings", [ring("r", [0, 0, 0], .043, .025, .020, BR2, axis="x", rnd=.3)], at=[.59, ry-.016, 0], repeat=lin(8, 1, 1, .114, 0, 0), mirror="x"),
             grp("brackets", [box("arm", [1.07, ry-.005, -.075], [.035, .035, .14], BR2), cyl("plate", [1.07, ry-.005, -.14], .055, .022, BR2, axis="z", round=.3)], mirror="x"),
             grp("holdback", [rod("post", (1.04, .86, -.12), (1.04, .86, .02), .016, BR2), ball("button", [1.05, .86, .03], .06, BR)], mirror="x")]
    tags = T("curtain", ["curtains", "drapes"], {"Cloth": "cloth", "Brass": "brass"}, "wall", ["home"])
    save(D+"curtain", "c02", "Pair of red curtains in deep smooth folds, gathered by tiebacks with knots and brass holdbacks, pleated headings hung by rings from a brass rod with finials and brackets.",
         tags, [L("Cloth", [*cloth, *ties, *head], .8), L("Brass", brass, .3, .8)])


# ================================================================ lampshade
@piece
def lampshade():
    C1, C2, TR, BR, BR2 = "#f1e3c2", "#e6d3a8", "#d9c08c", "#b8923f", "#96762f"
    rb, rt, H, t = .205, .115, .285, .010
    def cone(n, d, col, **k): return lathe(n, [0, H/2, 0], [[rb+d, -H/2], [rt+d, H/2]], col, **k)
    shell = [cone("shade", 0, C1), lathe("hollow", [0, H/2, 0], [[rb-t+.0037, -H/2-.02], [rt-t-.0025, H/2+.02]], C2, mode="sub")]
    ang = math.degrees(math.atan2(rb-rt, H)); sl = math.hypot(H, rb-rt); m = 44
    pleats = grp("pleats", [rod("pleat", (0, .006, rb-.002), (0, H-.006, rt-.002), .0062, C2)], repeat=rad(m, 0))
    pleats2 = grp("pleats_lit", [rod("pleat", (0, .006, rb-.0015), (0, H-.006, rt-.0015), .0052, "#fbf0d4")], rotate=[0, 180/m, 0], repeat=rad(m, 0))
    def band(n, y, r, h, col):
        return grp(n, [lathe("o", [0, y, 0], [[r+(h/2)*(rb-rt)/H+.0085, -h/2], [r-(h/2)*(rb-rt)/H+.0085, h/2]], col), lathe("i", [0, y, 0], [[r+h/2*(rb-rt)/H-t, -h/2-.01], [r-h/2*(rb-rt)/H-t, h/2+.01]], col, mode="sub")])
    bands = [band("low", .011, rb-.011*(rb-rt)/H, .022, TR), band("top", H-.010, rt+.010*(rb-rt)/H, .020, TR)]
    y = H-.055
    brass = [ring("wire_top", [0, H-.012, 0], rt-t+.003, rt-t-.008, .009, BR2), ring("wire_low", [0, .012, 0], rb-t+.003, rb-t-.008, .009, BR2),
             grp("spokes", [rod("spoke", (0, y, .010), (0, H-.012, rt-t-.004), .0048, BR)], repeat=rad(3, 0)),
             ring("socket_ring", [0, y, 0], .030, .019, .014, BR, rnd=.2), ring("collar", [0, y+.010, 0], .022, .015, .008, BR2)]
    tags = T("lampshade", ["lamp shade", "shade"], {"Cloth": "cloth", "Brass": "brass"}, "surface", ["home"])
    save(D+"lampshade", "c02", "Pleated cream empire lampshade: many fine pleats all round a hollow cone, bound at top and bottom with tape, with brass wire rings, three spokes and a fitter inside.",
         tags, [L("Cloth", [*shell, pleats, pleats2, *bands], .8), L("Brass", brass, .3, .8)])


# ================================================================ paperweight
@piece
def paperweight():
    U = .1
    def q(pts): return [(x/U, y/U, z/U, r/U) for x, y, z, r in pts]
    R0, H = .0380, .0560
    prof = [(.0300, .0040), (.0362, .0095), (.0380, .0190), (.0368, .0300), (.0322, .0420), (.0225, .0515), (.0115, .0550), (0, .0560)]
    dome = lathe("dome", [0, .030/U, 0], [[r/U, (y-.030)/U] for r, y in prof], "#d8edf2")
    cols = ["#2f7fc4", "#e0672e", "#3f9b57", "#f2c230", "#c8324f", "#7a4fb0"]
    fl = []
    for i in range(18):
        a = 2*math.pi*i/18; c, s = math.sin(a), math.cos(a); tier = i % 3
        h, rr = ((.046, .019), (.036, .027), (.024, .029))[tier]
        sw = a+.45; c2, s2 = math.sin(sw), math.cos(sw)
        pts = [(c*.0015, .012, s*.0015, .0012), (c*.005, h*.80, s*.005, .0022), (c2*rr*.70, h+.002, s2*rr*.70, .0024), (c2*rr, h-.011, s2*rr, .0011)]
        fl.append(spl(f"plume{i}", q(pts), cols[i % 6], .0006/U))
    for i in range(6):
        a = 2*math.pi*(i+.5)/6; fl.append(ball(f"petal{i}", [math.sin(a)*.0125/U, .0125/U, math.cos(a)*.0125/U], [.0095/U, .0050/U, .018/U], "#e8558a", rotate=[0, round(math.degrees(a), 1), 0]))
    fl += [ball("heart", [0, .0135/U, 0], [.015/U, .010/U, .015/U], "#f2c230"), rod("stem", (0, .0045/U, 0), (0, .016/U, 0), .0022/U, "#2f7a44"),
           ball("bud", [0, .046/U, 0], [.0075/U, .011/U, .0075/U], "#e8558a"), rod("stalk", (0, .014/U, 0), (0, .043/U, 0), .0016/U, "#3f9b57")]
    felt = [cyl("felt", [0, .0022/U, 0], .0310/U, .0048/U, "#2f5a44", round=.15)]
    hollow = lathe("hollow", [0, .030/U, 0], [[max(r-.0028, 0)/U, (y-.030)/U] for r, y in [(.0300, .0062), (.0362, .0105), (.0380, .0190), (.0368, .0300), (.0322, .0410), (.0225, .0495), (.0115, .0530), (0, .0540)]], "#c4dde4", mode="sub")
    window = ball("window", [.010/U, .034/U, .040/U], [.052/U, .052/U, .050/U], "#eef8fa", mode="sub")
    glass = L("Clear_glass", [grp("g", [dome, hollow, window], size=U)], .05, .1); glass["transparency"] = .72
    tags = T("paperweight", ["paper weight", "glass weight"], {"Clear_glass": "clear_glass", "Flower": "flower", "Felt": "felt"}, "surface", ["office"])
    save(D+"paperweight", "c02", "Clear glass dome paperweight with a fountain flower inside: coloured glass-like plumes springing from a ring of pink petals round a yellow heart, a bud on top; green felt disc underneath.",
         tags, [glass, L("Flower", [grp("f", fl, size=U)], .5), L("Felt", [grp("f", felt, size=U)])])


# ================================================================ picture frame
@piece
def picture_frame():
    G, G2, G3, MAT = "#d3a53c", "#a87c22", "#ecc565", "#f1e6cb"
    W, H = .515, .655
    cy = H/2
    def rect(n, inset, w, z, d, col, rnd=0):
        return grp(n, [box("o", [0, cy, z], [W-2*inset, H-2*inset, d], col, round=rnd), box("i", [0, cy, z], [W-2*(inset+w), H-2*(inset+w), .5], col, mode="sub")])
    wood = [rect("back", .010, .070, .010, .020, G2), rect("outer_bead", .006, .016, .031, .026, G, .25), rect("cove", .020, .030, .024, .016, G2), rect("main", .030, .022, .033, .024, G3, .2),
            rect("inner_bead", .058, .010, .030, .020, G), rect("lip", .072, .008, .020, .016, G3, .2),
            grp("beads", [ball("bead", [0, 0, 0], .0105, G3)], at=[0, cy, .033], repeat=lin(20, 2, 1, .0192, H-2*.064, 0)),
            grp("beads_v", [ball("bead", [0, 0, 0], .0105, G3)], at=[0, cy, .033], repeat=lin(2, 27, 1, W-2*.064, .0188, 0))]
    def leaf(n, x, y, a, l, w, col=G3, z=.044): return ball(n, [x, y, z], [w, l, .016], col, rotate=[0, 0, a])
    for sx in (1, -1):
        for sy in (1, -1):
            x, y = sx*(W/2-.036), cy+sy*(H/2-.036); base = math.degrees(math.atan2(-sx, sy))
            kids = [leaf("fan0", 0, 0, base, .090, .032)]
            kids += [leaf(f"fan{k}", -sx*.030*(k > 0)+sx*.006, -sy*.000, base+k*38, .068, .024, G) for k in (-1, 1)]
            kids += [leaf("run_x", -sx*.058, sy*.004, 90+sx*sy*14, .070, .022, G), leaf("run_y", sx*.004, -sy*.058, -sx*sy*14, .070, .022, G), ball("boss", [0, 0, .052], [.028, .028, .018], G3)]
            wood.append(grp(f"corner{sx}{sy}", kids, at=[x, y, 0]))
    for n, x, y, a in (("top", 0, H-.030, 90), ("bot", 0, .030, 90), ("left", -W/2+.030, cy, 0), ("right", W/2-.030, cy, 0)):
        d = math.radians(a); ux, uy = math.sin(d), math.cos(d) if a == 0 else 0
        kids = [ball("shell", [0, 0, .048], [.030, .030, .018], G3)]
        for k in (1, -1):
            kids.append(ball(f"leaf{k}", [k*.036 if a == 90 else 0, 0 if a == 90 else k*.036, .043], [.060, .022, .015] if a == 90 else [.022, .060, .015], G))
        wood.append(grp(n, kids, at=[x, y, 0]))
    wood.append(box("backboard", [0, cy, .000], [W-.07, H-.07, .008], "#7a5a3a"))
    iw, ih = W-.150, H-.150
    mat = [box("sheet", [0, cy, .010], [iw+.02, ih+.02, .012], MAT)]
    pw, ph = .290, .405
    y0 = cy-ph/2
    clip = lambda: box("clip", [0, cy, .018], [pw, ph, .03], MAT, mode="intersect")
    def peak(n, x, base, w, h, col, z, snow=None):
        k = [S("prism", "m", [x, base+h/2, z], [w, .006, h], col, points=3, rotate=[-90, 0, 0])]
        return k
    canvas = [box("sky", [0, cy, .017], [pw, ph, .006], "#8fc4e4"),
              ball("sun", [.082, y0+.350, .0198], [.056, .056, .004], "#f7d148"),
              grp("clouds", [ball("c0", [-.072, y0+.362, .0198], [.070, .028, .004], "#f7fbff"), ball("c1", [-.045, y0+.374, .0198], [.046, .030, .004], "#f7fbff"), ball("c2", [-.100, y0+.372, .0198], [.036, .022, .004], "#f7fbff")]),
              grp("far", [box("m", [.070, y0+.165, .0200], [.140, .140, .004], "#8a93b4", rotate=[0, 0, 45]), clip()]),
              grp("near", [box("m", [-.040, y0+.150, .0212], [.190, .190, .004], "#62709a", rotate=[0, 0, 45]), clip()]),
              grp("snow", [box("m", [-.040, y0+.150, .0222], [.190, .190, .004], "#f4f6fa", rotate=[0, 0, 45]), box("above", [-.040, y0+.355, .022], [.2, .17, .02], "#f4f6fa", mode="intersect")]),
              grp("hill", [ball("h", [.085, y0+.030, .0222], [.42, .28, .006], "#8ab64e"), clip()]),
              grp("field", [ball("h", [-.090, y0-.020, .0238], [.44, .26, .006], "#5c9a42"), clip()]),
              grp("wheat", [ball("h", [.120, y0-.040, .0250], [.34, .22, .006], "#e0bd55"), clip()]),
              rod("trunk", (-.088, y0+.070, .0265), (-.088, y0+.165, .0265), .0075, "#6e4a2a"),
              grp("crown", [ball("a", [-.090, y0+.190, .027], [.080, .085, .014], "#2f7a3c"), ball("b", [-.118, y0+.165, .027], [.050, .052, .012], "#3b8a45"), ball("c", [-.060, y0+.168, .027], [.052, .056, .012], "#3b8a45")])]
    mat += [grp("painting", canvas)]
    tags = T("picture_frame", ["painting", "photo frame", "picture"], {"Wood": {"material": "wood", "finish": ["gilded"]}, "Canvas": "canvas"}, "wall", ["home"])
    save(D+"picture_frame", "c02", "Gilded moulded picture frame with beaded edges, carved leaf corners and centre shells, round a cream mount and a landscape painting: snow peak, far mountain, hills, a field, a tree, clouds and the sun.",
         tags, [L("Wood", wood, .4, .35), L("Canvas", mat, .8)])


# ================================================================ wallpaper roll
@piece
def wallpaper_roll():
    BG, IN, LN, FL, FL2, LF, CORE = "#f2e8d2", "#d9cdb2", "#c9ab7a", "#d98d6c", "#b96a4c", "#a9a678", "#9a7a50"
    rr, W, Zr = .062, .42, -.20
    Z1 = .30
    cy = rr
    def flower(n, x, z, y=0, f=1.0):
        return grp(n, [grp("petals", [ball("petal", [0, 0, .0135], [.017, .0036, .023], FL)], repeat=rad(6, 0)), cyl("eye", [0, .001, 0], .0085, .0036, FL2, round=.3)], at=[x, y, z], size=f)
    roll = [cyl("roll", [0, cy, Zr], rr, W, BG, axis="x", round=.04), cyl("bore", [0, cy, Zr], .022, W+.1, IN, axis="x", mode="sub"),
            ring("turn1", [W/2, cy, Zr], .050, .0465, .006, IN, axis="x", mode="sub"), ring("turn2", [W/2, cy, Zr], .037, .0340, .006, IN, axis="x", mode="sub"),
            ring("turn1b", [-W/2, cy, Zr], .050, .0465, .006, IN, axis="x", mode="sub"), ring("turn2b", [-W/2, cy, Zr], .037, .0340, .006, IN, axis="x", mode="sub")]
    core = [ring("core", [0, cy, Zr], .023, .016, W+.012, CORE, axis="x")]
    L_ = Z1-Zr
    sheet = [box("sheet", [0, .0030, (Zr+Z1)/2], [W-.006, .006, L_], BG),
             spl("lip", [(-W/2+.008, .010, Z1+.004, .010), (W/2-.008, .010, Z1+.004, .010)], BG)]
    sheet.pop()
    sheet += [cyl("curl", [0, .0075, Z1], .0075, W-.006, BG, axis="x")]
    pat = []
    z0, z1 = Zr+.075, Z1-.010
    hx, r2 = W/2-.008, math.sqrt(.5)
    for sg in (1, -1):
        for k in range(-5, 6):
            c = k*.130                       # the line z = sg*x + c, about the middle of the printed part
            zm, hz = (z0+z1)/2, (z1-z0)/2
            lo, hi = max(-hx, (-hz-c)*sg if sg > 0 else (c-hz)), min(hx, (hz-c)*sg if sg > 0 else (c+hz))
            if hi-lo < .03: continue
            x = (lo+hi)/2
            pat.append(box(f"trellis{sg}{k}", [x, .0062, zm+sg*x+c], [(hi-lo)/r2, .0018, .0042], LN, rotate=[0, -45*sg, 0]))
    i = 0
    for j, z in enumerate((-.085, .015, .115, .215)):
        for x in ((-.10, .10) if j % 2 == 0 else (-.20+.04, 0, .20-.04)):
            pat.append(flower(f"f{i}", x, z+.0, .0066)); i += 1
    # flowers and line rings on the roll
    for j, (x, a) in enumerate([(-.15, 20), (-.05, 75), (.05, 15), (.15, 70), (-.10, 125), (.11, 118), (-.16, 250), (.13, 245), (-.09, 300), (.06, 295), (.0, -35)]):
        bloom = [ball("bloom", [0, rr-.0012, 0], [.026, .0060, .026], FL), ball("eye", [0, rr+.0008, 0], [.011, .0046, .011], FL2),
                 ball("leaf", [.015, rr-.0018, .007], [.016, .0046, .008], LF, rotate=[0, -30, 0]), ball("leaf2", [-.015, rr-.0018, -.007], [.016, .0046, .008], LF, rotate=[0, -30, 0])]
        pat.append(grp(f"rf{j}", bloom, at=[x, cy, Zr], rotate=[a, 0, 0]))
    tags = T("wallpaper_roll", ["wallpaper", "roll of wallpaper"], {"Paper": "paper", "Cardboard": "cardboard"}, "surface", ["home"])
    save(D+"wallpaper_roll", "c02", "Roll of cream wallpaper partly unrolled on the floor, printed with a gold trellis and peach flowers, its end curled; the rolled turns and cardboard core show at both ends.",
         tags, [L("Paper", [*roll, *sheet, *pat], .8), L("Cardboard", core, .9)])


# ================================================================ tablecloth
@piece
def tablecloth():
    W0, RD, DR, WD, WD2 = "#f4efe6", "#e0646a", "#b3252f", "#8a5a33", "#6d4526"
    TY, rt = .760, .435
    m = 8
    def cloth_shapes(col, g=0.0):
        k = [lathe("skirt", [0, .50, 0], [[.555+g, -.30], [.505+g, -.10], [.462+g, .12], [.448+g, .225], [.428+g, .262+g], [.0, .266+g]], col)]
        for i in range(4*m//2):
            a = math.radians(i*360/(2*m)+11.25); diag = abs(math.sin(2*a))
            r1 = .540+.085*diag+.010*((i*5) % 3); rr = .030+.024*diag+.004*(i % 3)
            s, c = math.sin(a), math.cos(a)
            k.append(spl(f"fold{i}", [(s*.385, TY-.030, c*.385, .024+g), (s*(.455+.015*diag), .57, c*(.455+.015*diag), rr*.82+g), (s*(r1-.015), .24, c*(r1-.015), rr+g)], col, .040))
        # the hem: a square cloth hangs lowest at its corners
        for n_, ax, at in (("hem_f", "z", [0, -.035, .50]), ("hem_b", "z", [0, -.035, -.50]), ("hem_r", "x", [.50, -.035, 0]), ("hem_l", "x", [-.50, -.035, 0])):
            k.append(cyl(n_, at, .462-g, .34, col, axis=ax, mode="sub"))
        for sx in (-1, 1):
            for sz in (-1, 1): k.append(ball(f"trim{sx}{sz}", [sx*.397, .205, sz*.400], .11, col, mode="sub"))
        k.append(box("hem_low", [0, -.82, 0], [3, 2.0, 3], col, mode="sub"))
        k.append(lathe("hollow", [0, .50, 0], [[.530-g, -.36], [.480-g, -.10], [.432-g, .12], [.405-g, .225-g], [.0, .232-g]], col, mode="sub"))
        return k
    base = grp("cloth", cloth_shapes(W0))
    def stripes(n, col, rise, sx, sz):
        kids = []
        cells = [box("x", [0, .55, 0], [.092, 1.2, 1.6], col)] if sx else [box("z", [0, .55, 0], [1.6, 1.2, .092], col)]
        if sx and sz:
            cells = [box("x", [0, .55, 0], [.092, 1.2, .092], col)]
            rep = lin(7, 1, 7, .184, 0, .184)
        else:
            rep = lin(7, 1, 1, .184, 0, 0) if sx else lin(1, 1, 7, 0, 0, .184)
        return grp(n, [grp("bars", cells, repeat=rep), grp("skin", cloth_shapes(col, rise), mode="intersect")])
    checks = [stripes("warp", RD, .0016, True, False), stripes("weft", RD, .0024, False, True), stripes("cross", DR, .0032, True, True)]
    checks.append(grp("bands", [grp("bars", [box("y", [0, .545, 0], [1.6, .064, 1.6], RD)], repeat=lin(1, 2, 1, 0, .184, 0)), grp("skin", cloth_shapes(RD, .0020), mode="intersect")]))
    wood = [cyl("top", [0, TY-.052, 0], .395, .045, WD, round=.2), lathe("leg", [0, .38, 0], [[.085, -.36], [.052, -.28], [.040, -.18], [.070, -.02], [.042, .14], [.036, .25], [.070, .32]], WD),
            grp("feet", [spl("foot", [(0, .135, .045, .034), (0, .070, .17, .030), (0, .028, .29, .028)], WD2), ball("pad", [0, .022, .31], [.075, .044, .09], WD2)], repeat=rad(4, 0), rotate=[0, 45, 0])]
    tags = T("tablecloth", ["table cloth", "picnic cloth"], {"Cotton": "cotton", "Wood": "wood"}, "ground", ["home"])
    save(HH+"furniture/tablecloth", "c02", "Red and white gingham tablecloth draped over a small round pedestal table: it falls in smooth folds, hanging longest at the four corners; turned leg with four splayed feet.",
         tags, [L("Cotton", [base, *checks], .9), L("Wood", wood, .5)])


# ================================================================ road pieces
ASPH, ASPH2, WHITE, YEL, KERB, PAVE, PAVE2, BED = "#4b4e52", "#424549", "#e8e6de", "#e6b52e", "#a7a49d", "#c6c2b8", "#b9b5aa", "#8a6a52"
def slab(n, x, w, ytop, h, col, zl, **k): return box(n, [x, ytop-h/2, 0], [w, h, zl], col, **k)
@piece
def road():
    W, Ln = 6.4, 8.0
    asph = [box("bed", [0, .055, 0], [W, .11, Ln], ASPH, round=.01), box("camber", [0, -5.0+.130, 0], [1, 1, 1], ASPH)]
    asph.pop()
    asph += [box("chamfer", [W/2, .11, 0], [.09, .09, Ln+1], ASPH2, mode="sub", rotate=[0, 0, 45], mirror="x"),
             box("track", [1.05, .111, 0], [.52, .006, Ln], ASPH2, mirror="x"), box("track2", [2.15, .111, 0], [.52, .006, Ln], ASPH2, mirror="x")]
    paint = [box("edge", [W/2-.34, .116, 0], [.15, .016, Ln], WHITE, mirror="x"),
             box("dash", [0, .117, 0], [.15, .018, 1.20], YEL, repeat=lin(1, 1, 4, 0, 0, 2.0))]
    under = [box("base", [0, -.04, 0], [W-.10, .09, Ln], BED)]
    for i in (asph, paint, under):
        for s in i: s["at"][1] = round(s["at"][1]+.085, 4)
    under += [box("joint", [0, .045, 0], [W+.1, .09, .025], "#5f4636", mode="sub", repeat=lin(1, 1, 11, 0, 0, .70)), box("core", [0, .045, 0], [W-.20, .09, Ln-.06], BED)]
    tags = T("road", ["highway", "street", "driveway", "road piece"], {"Asphalt": "asphalt", "Plaster": "plaster", "Stone": "stone"}, "ground", ["street", "road"])
    save(GA+"road", "c02", "Straight piece of two lane road: dark asphalt with slightly worn wheel tracks and chamfered sides, solid white edge lines, a dashed yellow centre line and a course of bedding stones under it. Runs along Z and repeats end to end.",
         tags, [L("Asphalt", asph, .9), L("Plaster", paint, .7), L("Stone", under, .9)])

def paving(n, x0, x1, top, h, Ln, nx, nz, col, groove):
    w = x1-x0; k = [box("slab", [(x0+x1)/2, top-h/2, 0], [w, h, Ln], col, round=.012)]
    if nx > 1: k.append(box("jx", [(x0+x1)/2, top, 0], [.028, .06, Ln+.1], groove, mode="sub", repeat=lin(nx-1, 1, 1, w/nx, 0, 0)))
    if nz > 1: k.append(box("jz", [(x0+x1)/2, top, 0], [w+.02, .06, .028], groove, mode="sub", repeat=lin(1, 1, nz-1, 0, 0, Ln/nz)))
    return grp(n, k)
def kerbs(n, x, w, top, h, Ln, m, col, joint):
    return grp(n, [box("stone", [x, top-h/2, 0], [w, h, Ln], col, round=.04), box("joint", [x, top-h/2, 0], [w+.1, h+.1, .022], joint, mode="sub", repeat=lin(1, 1, m-1, 0, 0, Ln/m))])

@piece
def sidewalk():
    Ln = 4.2
    conc = [paving("flags", -1.25, .77, .200, .110, Ln, 2, 4, PAVE, "#8f8b81"), box("speck", [-.6, .200, .55], [.9, .006, .92], PAVE2)]
    conc[1] = box("tone", [-.755, .1985, .525], [.965, .006, 1.02], PAVE2)
    conc += [box("tone2", [.265, .1985, -1.575], [.965, .006, 1.02], PAVE2)]
    stone = [kerbs("kerb", .91, .26, .205, .205, Ln, 4, KERB, "#77746d"), box("gutter", [1.18, .035, 0], [.30, .070, Ln], "#8f8d88", round=.05),
             box("gutter_joint", [1.18, .07, 0], [.32, .03, .02], "#6d6b66", mode="sub", repeat=lin(1, 1, 6, 0, 0, .60)),
             box("bed", [-.25, .046, 0], [1.98, .092, Ln-.02], BED), box("bed_joint", [-1.24, .046, 0], [.06, .1, .022], "#5f4636", mode="sub", repeat=lin(1, 1, 8, 0, 0, .50))]
    tags = T("sidewalk", ["pavement", "footpath", "walkway"], {"Concrete": "concrete", "Stone": "stone"}, "ground", ["street"])
    save(GA+"sidewalk", "c02", "Straight piece of pavement: two rows of large concrete flags with grooved joints on a bed course, a kerb of separate stones along one side and a low gutter below it. Runs along Z and repeats end to end.",
         tags, [L("Concrete", conc, .85), L("Stone", stone, .9)])

@piece
def crosswalk():
    Ln = 4.6
    asph = [box("road", [0, .050, 0], [3.0, .100, Ln], ASPH), box("track", [.62, .100, 0], [.40, .006, Ln], ASPH2, mirror="x")]
    paint = [box("stripe", [0, .104, 0], [.27, .012, 2.55], WHITE, round=.02, repeat=lin(6, 1, 1, .50, 0, 0)),
             box("edge", [1.38, .103, 0], [.09, .012, Ln], WHITE, mirror="x"),
             box("stop", [0, .103, 1.78], [2.62, .012, .20], WHITE, mirror="z")]
    stone = [grp("kerb_r", [kerbs("kerb", 1.62, .24, .215, .215, Ln, 5, KERB, "#77746d")]), grp("kerb_l", [kerbs("kerb", -1.62, .24, .215, .215, Ln, 5, KERB, "#77746d")])]
    conc = [paving("flags_r", 1.73, 2.42, .210, .210, Ln, 1, 6, PAVE, "#8f8b81"), paving("flags_l", -2.42, -1.73, .210, .210, Ln, 1, 6, PAVE, "#8f8b81")]
    tags = T("crosswalk", ["zebra crossing", "pedestrian crossing", "crossing"], {"Asphalt": "asphalt", "Plaster": "plaster", "Stone": "stone", "Concrete": "concrete"}, "ground", ["street", "road"])
    save(GA+"crosswalk", "c02", "Square piece of street with a zebra crossing: white stripes along the way of the traffic, stop lines and edge lines on dark asphalt, a kerb of separate stones and a flagged pavement on both sides.",
         tags, [L(n, [grp("small", sh, size=.92)], r) for n, sh, r in (("Asphalt", asph, .9), ("Plaster", paint, .7), ("Stone", stone, .9), ("Concrete", conc, .85))])


# ================================================================ maze
@piece
def maze():
    G1, G2, G3, SA, SA2, WD, RD = "#3f7d35", "#4d8f3e", "#356c2e", "#d3bd8c", "#c0a874", "#8a5a33", "#d8342f"
    S0, H, t = 8.6, 1.25, .46
    def wall(n, x0, z0, x1, z1, col=G1):
        w, d = abs(x1-x0)+t, abs(z1-z0)+t
        return box(n, [(x0+x1)/2, H/2+.02, (z0+z1)/2], [w, H, d], col, round=.06)
    hedges = []
    # concentric square rings (half size h), each with openings; spokes close the corridors so there is one real way
    def square(n, h, gaps, col):
        g = .50          # half width of an opening (between wall ends, before the thickness)
        for side in "fbrl":
            pos = gaps.get(side)
            segs = [(-h, h)] if pos is None else [(-h, pos-g-t/2), (pos+g+t/2, h)]
            for i, (a, b) in enumerate(segs):
                if b-a < .05: continue
                if side in "fb":
                    z = h if side == "f" else -h; hedges.append(wall(f"{n}{side}{i}", a, z, b, z, col))
                else:
                    x = h if side == "r" else -h; hedges.append(wall(f"{n}{side}{i}", x, a, x, b, col))
    square("o", 4.07, {"f": 0.0}, G1)
    square("a", 3.07, {"r": -1.4, "l": 1.4}, G2)
    square("b", 2.07, {"b": .55, "f": -1.0}, G1)
    square("c", 1.07, {"f": .25}, G2)
    for i, (x0, z0, x1, z1) in enumerate([(1.55, 3.07, 1.55, 4.07), (-3.07, -.3, -4.07, -.3), (.0, -3.07, .0, -4.07), (2.07, .6, 3.07, .6), (-.9, -2.07, -.9, -3.07), (-1.07, -.0, -2.07, -.0)]):
        hedges.append(wall(f"spoke{i}", x0, z0, x1, z1, G3))
    # clipped leaf tone: a few broad patches in the tops
    tops = []
    for i, (x, z, w, d) in enumerate([(-2.6, 4.07, 1.1, .34), (2.9, 4.07, .8, .34), (4.07, 1.5, .34, 1.4), (-4.07, -2.2, .34, 1.2), (1.6, -4.07, 1.3, .34), (-3.07, 2.3, .34, .8), (.9, 3.07, 1.2, .34), (3.07, .4, .34, 1.1),
                                      (-1.0, -3.07, 1.0, .34), (2.07, -1.0, .34, .9), (-2.07, 1.0, .34, .8), (1.0, 2.07, .9, .34), (-.6, -1.07, .7, .34), (1.07, .2, .34, .7)]):
        tops.append(ball(f"clip{i}", [x, H+.012, z], [w, .075, d], "#64a44c"))
    gravel = [box("ground", [0, .030, 0], [S0+.05, .060, S0+.05], SA, round=.01), box("path", [0, .061, 4.45], [1.1, .006, .35], SA2)]
    for i, (x, z, r) in enumerate([(0, 3.55, .30), (-3.55, 1.0, .35), (2.55, -1.6, .28), (-1.55, -1.3, .25), (.0, .0, .55), (3.55, -3.0, .3)]):
        gravel.append(cyl(f"tone{i}", [x, .0605, z], r, .005, SA2))
    wood = [cyl("post", [0, 1.25, 0], .055, 2.40, WD), ball("knob", [0, 2.50, 0], .16, "#e8b830"), cyl("base", [0, .14, 0], .20, .18, "#6d4526", round=.2),
            grp("flag", [box("cloth", [.40, 2.17, 0], [.72, .48, .07], RD), box("cut_top", [.45, 2.45, 0], [1.1, .24, .2], RD, mode="sub", rotate=[0, 0, -18]), box("cut_low", [.45, 1.89, 0], [1.1, .24, .2], RD, mode="sub", rotate=[0, 0, 18])])]
    tags = T("maze", ["hedge maze", "labyrinth"], {"Gravel": "gravel", "Leaf": "leaf", "Wood": "wood"}, "ground", ["garden"])
    save(GA+"maze", "c02", "Square hedge maze on a sandy floor: four rings of clipped hedges with staggered openings and cross walls, one way in at the front, and a red flag on a post in the middle.",
         tags, [L(n, [grp("small", sh, size=.84)], r) for n, sh, r in (("Gravel", gravel, .95), ("Leaf", [*hedges, *tops], .9), ("Wood", wood, .6))])


# ================================================================ bandage
@piece
def bandage():
    W0, W1, W2, TP, TN, TN2, PAD = "#f2eee2", "#ddd6c4", "#e9e4d6", "#dfe3e6", "#d9a574", "#bd8a5c", "#ecd0ae"
    rr, w = .030, .075
    cz = -.030; cx = -.015
    roll = [cyl("roll", [cx, rr, cz], rr, w, W0, axis="x", round=.10), cyl("bore", [cx, rr, cz], .0055, w+.1, W1, axis="x", mode="sub")]
    for sg in (1, -1):
        for i, r in enumerate((.0245, .0185, .0125)):
            roll.append(ring(f"turn{sg}{i}", [cx+sg*w/2, rr, cz], r, r-.0018, .0036, W1, axis="x", mode="sub"))
    # the loose end: off the foot of the roll and along the floor
    tail = [box("run", [cx, .0016, cz+.056], [w-.003, .0032, .112], W2),
            box("fray", [cx-.033, .0016, cz+.112], [.0105, .004, .0105], W1, mode="sub", rotate=[0, 45, 0], repeat=lin(5, 1, 1, .0165, 0, 0)),
            box("weave", [cx, .0032, cz+.070], [w-.012, .0008, .0016], W1, mode="sub", repeat=lin(1, 1, 6, 0, 0, .012))]
    tape = [grp("tape", [ring("over", [cx+.012, rr, cz], rr+.0017, rr-.001, .016, TP, axis="x"), box("half", [cx+.012, rr+.02, cz+.03], [.04, .06, .06], TP, mode="intersect")])]
    px, pz = .027, .040
    plaster = [grp("plaster", [box("strip", [0, .0030, 0], [.024, .0036, .070], TN), cyl("end", [0, .0030, .035], .012, .0036, TN), cyl("end2", [0, .0030, -.035], .012, .0036, TN),
                              box("pad", [0, .0052, 0], [.020, .0018, .026], PAD, round=.2),
                              grp("holes", [cyl("hole", [0, 0, 0], .0014, .004, TN2, mode="sub")], at=[0, .0048, .027], repeat=lin(3, 1, 3, .0064, 0, .0070), mode="sub"),
                              grp("holes2", [cyl("hole", [0, 0, 0], .0014, .004, TN2, mode="sub")], at=[0, .0048, -.027], repeat=lin(3, 1, 3, .0064, 0, .0070), mode="sub")], at=[px, 0, pz], rotate=[0, -20, 0])]
    tags = T("bandage", ["plaster", "band aid", "sticking plaster", "gauze"], {"Cotton": "cotton", "Plastic_tape": "plastic", "Plastic": "plastic"}, "surface", ["hospital", "home"])
    save(PR+"bandage", "c02", "Rolled white gauze bandage lying on its side, the wound turns cut into both ends, its frayed end unwound along the floor, a strip of tape over it, and a tan sticking plaster with a pad and air holes beside it.",
         tags, [L("Cotton", [*roll, *tail], .95), L("Plastic_tape", tape, .5), L("Plastic", plaster, .5)])


# ================================================================ chain
@piece
def chain():
    A, B_ = "#c3cad1", "#aab2ba"
    U = .2
    wire, hl, hw = .0122, .047, .0256          # wire radius, half straight length + bend, half width of the centre line
    def link(n, col):
        a = hl-hw
        pts = [(-a, 0, hw)]
        for x0, sg in ((a, 1), (-a, -1)):
            for k in range(0, 5):
                t = math.pi*k/4
                pts.append((x0+sg*hw*math.sin(t), 0, sg*hw*math.cos(t)))
        pts.append((-a, 0, hw))
        pts = [(x/U, y/U, z/U, wire/U) for x, y, z in pts]
        return grp(n, [spl("wire", pts, col)])
    pitch = 2*(hl-wire)-.004
    xs, zs, heads = [], [], []
    p = np.array([0.0, 0.0])
    angs = [-22, -12, 4, 18, 20, 6, -14]
    pos = []
    for i, a in enumerate(angs):
        d = np.array([math.cos(math.radians(a)), math.sin(math.radians(a))])
        prev = np.array([math.cos(math.radians(angs[i-1])), math.sin(math.radians(angs[i-1]))]) if i else d
        if i: p = p+(prev+d)/2*pitch
        pos.append((p.copy(), a))
    mid = (np.min([q for q, _ in pos], 0)+np.max([q for q, _ in pos], 0))/2
    links = []
    low = wire+hw*math.sin(math.radians(78))
    for i, (q, a) in enumerate(pos):
        x, z = q-mid
        tilt = 78 if i % 2 == 0 else 8
        y = low if i % 2 == 0 else .0285
        links.append(grp(f"l{i}", [grp("t", [link("k", A if i % 2 == 0 else B_)], rotate=[tilt, 0, 0])], at=[x/U, y/U, z/U], rotate=[0, -a, 0]))
    tags = T("chain", ["chains", "steel chain"], {"Iron": "iron"}, "ground", ["workshop"])
    save(PR+"chain", "c02", "Seven thick steel links of round wire, truly threaded through one another, lying in a gentle curve: every other link stands on its edge, the ones between lie nearly flat.",
         tags, [L("Iron", [grp("chain", links, size=U)], .25, .9)])


# ================================================================ clothespin (five times life size; tags scale 5)
@piece
def clothespin():
    WD, WD2, WD3, ST, ST2 = "#e8c28c", "#dfb47c", "#b88c58", "#aeb6bd", "#8b939a"
    H, piv = .360, .215
    def leg(n, sg, col):
        # profile in x,y: jaws meet at x=0 at the top; the finger ends spread at the foot
        lean = 7.6
        kids = [box("slat", [sg*.0245, H/2, 0], [.047, H, .066], col, round=.06)]
        def turned(y): return sg*math.tan(math.radians(lean))*(piv-y)
        upper = [box("jaw", [sg*.0245, (piv+H)/2, 0], [.047, H-piv, .066], col, round=.08),
                 box("lip_bev", [sg*.052, H, 0], [.034, .070, .09], WD3, mode="sub", rotate=[0, 0, sg*28]),
                 cyl("grip", [0, H-.050, 0], .019, .2, WD3, axis="z", mode="sub"),
                 box("tooth", [0, H-.092, 0], [.006, .010, .1], WD3, mode="sub", repeat=lin(1, 3, 1, 0, .016, 0))]
        lower = [grp("lower", [box("tail", [sg*.0235, -piv/2+.004, 0], [.045, piv+.012, .066], col, round=.08),
                              box("taper", [sg*.058, -piv+.02, 0], [.040, .15, .09], WD3, mode="sub", rotate=[0, 0, sg*8]),
                              cyl("notch", [sg*.049, -.042, 0], .0085, .2, WD3, axis="z", mode="sub")], at=[0, piv, 0], rotate=[0, 0, sg*lean])]
        return grp(n, [grp("up", upper), *lower, cyl("spring_seat", [0, piv, 0], .0190, .2, WD3, axis="z", mode="sub"),
                       box("floor", [0, -.5, 0], [1, 1, 1], WD3, mode="sub")])
    def steel():
        z = .040
        k = []
        for i, zz in enumerate((-.024, -.012, 0, .012, .024)):
            k.append(ring(f"turn{i}", [0, piv, zz], .0205, .0105, .0095, ST if i % 2 == 0 else ST2, axis="z", rnd=.4))
        for zz, sg in ((z, 1), (-z, -1)):
            x = math.tan(math.radians(7.6))*.075+.040
            k += [ring(f"end{sg}", [0, piv, zz-sg*.004], .0205, .0105, .010, ST, axis="z", rnd=.4),
                  rod(f"arm{sg}", (sg*.006, piv+.015, zz), (sg*.052, piv-.050, zz), .0062, ST, round=.3),
                  rod(f"hook{sg}", (sg*.052, piv-.050, zz+sg*.002), (sg*.050, piv-.050, zz-sg*.016), .0062, ST2, round=.3)]
        k.append(cyl("axle", [0, piv, 0], .0062, .086, ST2, axis="z"))
        return k
    tags = T("clothespin", ["clothes pin", "clothes peg", "peg"], {"Wood": "wood", "Wood_leg": "wood", "Steel": "steel"}, "surface", ["home"], scale=5,
             parts={"leg": {"layers": ["Wood_leg"], "joint": "hinge", "pivot": [0.0, piv, 0.0], "axis": [0, 0, 1]}})
    save(PR+"clothespin", "c02", "Wooden clothes peg standing on its finger ends, jaws closed at the top: each leg with a round grip hole, ribbed jaw, bevelled lips, tapered tail and a notch; a steel coil spring with arms hooked round both legs. Built five times life size.",
         tags, [L("Wood", [leg("left", -1, WD)], .6), L("Wood_leg", [leg("right", 1, WD2)], .6), L("Steel", steel(), .3, .8)])


# ================================================================ feather duster
@piece
def feather_duster():
    W1, W2, BR = "#a4572a", "#8a4420", "#c29a45"
    F = ["#6b5443", "#806650", "#97806a", "#5a4436", "#a8927a"]
    U = .2
    wood = [lathe("handle", [0, .100, 0], [[.0, -.100], [.015, -.096], [.020, -.078], [.0215, -.050], [.0165, -.010], [.0125, .030], [.0125, .060], [.0165, .074], [.012, .082], [.0125, .100]], W1),
            cyl("bead", [0, .178, 0], .0175, .010, W2, round=.5), cyl("bead2", [0, .033, 0], .0175, .007, W2, round=.5),
            cyl("hole", [0, .020, 0], .0075, .08, W2, axis="z", mode="sub")]
    brass = [lathe("ferrule", [0, .220, 0], [[.0135, -.022], [.017, -.016], [.0165, .012], [.022, .022]], BR), cyl("rim", [0, .236, 0], .023, .006, BR, round=.3)]
    g = np.random.default_rng(4)
    plumes = [ball("heart", [0, .300/U, 0], [.075/U, .125/U, .075/U], F[0])]
    rows = ((.245, 13, .150, .262, .0), (.262, 13, .158, .335, .5), (.285, 12, .132, .400, .2), (.308, 10, .090, .440, .7), (.325, 6, .045, .458, .1))
    k = 0
    for j, (y0, n, rr, y1, off) in enumerate(rows):
        for i in range(n):
            a = 2*math.pi*(i+off)/n+g.uniform(-.15, .15); s, c = math.sin(a), math.cos(a); q = rr*g.uniform(.84, 1.12); yy = y1+g.uniform(-.022, .022)
            tw = g.uniform(-.25, .25); s2, c2 = math.sin(a+tw), math.cos(a+tw)
            droop = .028 if j < 2 else .006
            pts = [(s*.012, y0-.012, c*.012, .0032), (s*q*.72, (y0+yy)/2+.030, c*q*.72, .0105), (s2*q*1.14, yy-droop, c2*q*1.14, .0036)]
            col = F[int(g.integers(3))] if j < 3 else F[int(g.integers(1, 5))]
            plumes.append(spl(f"plume{k}", [(x/U, y/U, z/U, r/U) for x, y, z, r in pts], col, .003/U))
            for m, (u, side_) in enumerate(((.62, 1), (.80, -1))):
                wa = a+side_*.40+g.uniform(-.15, .15); el = g.uniform(-.25, .55) if j > 1 else g.uniform(-.45, .15)
                d = np.array([math.sin(wa)*math.cos(el), math.sin(el), math.cos(wa)*math.cos(el)])
                root = np.array(pts[1][:3]) if side_ > 0 else (np.array(pts[1][:3])*.55+np.array(pts[2][:3])*.45+np.array([0, .006, 0]))
                e = root+d*.017
                yaw, pit = math.degrees(math.atan2(d[0], d[2])), -math.degrees(math.asin(d[1]))
                plumes.append(ball(f"barb{k}_{m}", list(e/U), [.016/U, .014/U, .064/U], F[int(g.integers(1, 5))], rotate=[round(pit, 1), round(yaw, 1), 0]))
            k += 1
    tags = T("feather_duster", ["duster", "dusting brush"], {"Wood": "wood", "Brass": "brass", "Feather": "feather"}, "surface", ["home"])
    save(PR+"feather_duster", "c02", "Feather duster standing on its turned wooden handle with a hanging hole: a brass ferrule and a full head of curved, drooping ostrich plumes in browns.",
         tags, [L("Wood", wood, .45), L("Brass", brass, .3, .9), L("Feather", [grp("head", plumes, size=U)], .9)])


if __name__ == "__main__":
    for t in (sys.argv[1:] or list(OUT)): OUT[t]()
