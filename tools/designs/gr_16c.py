"""Grow sheet 16, rows 5 and 6: farm animals, pets and two garden birds, all life size.
Hoofed animals: beasts.py body and head (metres). Small ones: the helpers of ev2_b36 (design units, scaled)."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1]), str(pathlib.Path(__file__).resolve().parent)]
from grow_kit import *
from animal_kit import (A, R, ball as ab, body, patch, patches, Head, L, bounds, inflate, unit, frame, Hide)
import ev2_b36 as e
B, T, M = e.B, e.T, e.M
MX = dict(mirror="x")


def lift(x, g):
    """Coat colours read dark in the game's light: lift the middle tones, leave blacks and whites."""
    if isinstance(x, list): return [lift(v, g) for v in x]
    if not isinstance(x, dict): return x
    y = {k: (lift(v, g) if k == "children" else v) for k, v in x.items()}
    c = y.get("color")
    if c:
        v = [int(c[i:i+2], 16) for i in (1, 3, 5)]
        if 0x44 < max(v) < 0xee: y["color"] = "#"+"".join(f"{round(255*(q/255)**g):02x}" for q in v)
    return y
def prune(x):
    """Drop the sinews of the legs and thin the eyelid splines of the big heads."""
    out = []
    for s in x:
        if s["name"].endswith(("_sinew", "_tendon")): continue
        if "children" in s: s = {**s, "children": prune(s["children"])}
        if s["name"] in ("upper", "lower", "fold") and len(s.get("points", [])) == 5: s = {**s, "points": s["points"][::2]}
        out.append(s)
    return out
def recolour(shapes, ends, c):
    for s in shapes:
        if s["name"].endswith(ends) and s["name"].startswith(("fl_", "fr_", "hl_", "hr_", "topline")): s["color"] = c

def done(about, core, coat, at, size, k=1.0, meat="meat", eyes=(), horn=(), skin=(), extra=(), mat="fur", name="Fur",
         thick=None, setting=("farm",), aka=(), bone=(), g=.78):
    """Layers of an animal built with its feet on y = 0: flesh inside a hollow coat. at, size: the head spot, design units; k: metres per unit."""
    th = thick if thick is not None else .06
    flesh = inflate([x for x in core if "size" not in x or min(x["size"]) > 2*th+th], -th, "#a8443c")
    ls = [(meat.capitalize(), meat, flesh, .6), (name, mat, [grp("coat", list(coat))], .85), ("Skin", "skin", list(skin), .5),
          ("Horn", "horn", list(horn), .42), ("Eyes", "obsidian", list(eyes), .12), ("Bone", "bone", list(bone), .4), *extra]
    ls = [(n, m, sh if m in ("obsidian", "plastic") else lift(prune(sh), g), ro) for n, m, sh, ro in ls if sh]
    lo, hi = zip(*[bounds(l[2]) for l in ls]); lo, hi = np.min(lo, 0), np.max(hi, 0)
    off = A([-(lo[0]+hi[0])/2, 0, -(lo[2]+hi[2])/2])
    out = []
    for n, m, sh, ro in ls:
        inner = grp(n+"_m", sh, at=R(off))
        d = {"name": n, "roughness": ro, "metallic": 0, "shapes": [grp(n, [inner], size=round(k, 5))], "_tag": {"material": m}}
        if n == name: d["_tag"]["hollow"] = True
        out.append(d)
    tg = {"setting": list(setting), "sockets": {"head": {"takes": "head", "at": R((A(at)+off)*k), "size": round(size*k, 4)}}}
    if aka: tg["aka"] = list(aka)
    return about, out, tg


import numpy as np

TRUNK = ("barrel", "topline", "belly")
LEGS = ("fl_", "fr_", "hl_", "hr_")
def names(*parts): return tuple(f"{l}{p}" for l in LEGS for p in parts)
LOW = names("joint", "cannon", "sinew", "pastern")


# ====================================================================== cattle
@piece("dairy_cow_holstein")
def holstein():
    # 1.48 m at the hips, 2.3 m nose to rump: tall, angular milk cow, level back, big udder
    W, K, P, PD, H = "#f3efe4", "#262322", "#e8a9a0", "#cc8279", "#6a5a48"
    b = body(H=1.42, L=1.74, belly=.50, r=.30, t=.084, c=W, hoof=dict(r=.070, h=.085, horn=H, cloven=True), step=.14, sag=.02, chest=.94)
    neck = [spl("neck", [(0, 1.14, .56, .21), (0, 1.28, .86, .140), (0, 1.40, 1.04, .120)], W, .07), spl("dewlap", [(0, .88, .68, .09), (0, 1.02, .88, .060), (0, 1.24, 1.04, .055)], W, .06)]
    hips = [ab("hip_bone", [.20, 1.33, -.48], [.13, .11, .19], W, blend=.05, **MX), ab("pin_bone", [.10, 1.28, -.80], [.11, .12, .12], W, blend=.05, **MX),
            ab("withers", [0, 1.38, .30], [.14, .13, .50], W, blend=.09)]
    h = Head(K)
    h.mass(spl("topline", [(0, .06, .04, .16), (0, .07, .30, .158), (0, .02, .60, .115), (0, -.02, .84, .115)], K),
           spl("middle", [(0, -.07, .12, .15), (0, -.09, .42, .128), (0, -.10, .74, .112), (0, -.10, .88, .118)], K, .06), ab("jowl", [.075, -.11, .22], [.16, .31, .38], K, blend=.05, **MX),
           spl("orbit", [(.14, .10, .22, .048), (.155, .10, .32, .048), (.12, .06, .42, .038)], K, .04, **MX), ab("poll", [0, .17, .08], [.25, .15, .18], K, blend=.05),
           ab("muzzle", [0, -.08, .90], [.31, .25, .23], P, blend=.045), ab("chin", [0, -.19, .85], [.18, .09, .19], P, blend=.03))
    h.mass(patches("blaze", h.coat, [patch("tuft", (0, .24, .12), (.20, .24, .30)), patch("star", (0, .18, .40), (.17, .34, .42)), patch("stripe", (0, .08, .66), (.19, .34, .56)), patch("lip", (0, -.02, .84), (.30, .24, .24))], W, .010, blend=.05))
    h.nostril((.078, -.035, .99), 36, (.050, .040), 22, c="#6b322f"); h.line("mouth", [(1.00, -.155), (.93, -.165), (.83, -.160), (.73, -.135)], .014, "#7a403a", deep=.012)
    h.eye((.15, .10, .31), 64, .064, .050, -8, sink=.12, iris="#24160f", el=6, brow=.7); h.ear((.16, .10, .09), (0, 14, -92), .42, .24, inner=P)
    h.horn.append(spl("horn", [(.08, .20, .06, .040), (.14, .26, .07, .030), (.17, .30, .10, .016)], "#d9cba8", **MX))
    hd = h.place((0, 1.42, 1.02), (30, 0, 0), .58)
    under = [*b.coat, *neck, *hips]
    black = patches("black", under, [patch("neck_b", (0, 1.30, .84), (.80, .72, .50)), patch("shoulder_l", (.30, 1.20, .46), (.50, .66, .50)), patch("shoulder_l2", (.30, .94, .34), (.44, .34, .30)),
                    patch("shoulder_r", (-.30, 1.10, .46), (.50, .60, .50)), patch("saddle_l", (.30, 1.26, -.04), (.55, .40, .52)), patch("saddle_l2", (.30, 1.06, -.22), (.46, .40, .26)), patch("saddle_l3", (.28, 1.00, .10), (.40, .22, .28)),
                    patch("saddle_r", (-.28, 1.30, -.02), (.62, .48, .66)), patch("rump_l", (.28, 1.24, -.64), (.55, .46, .40)), patch("rump_l2", (.28, 1.02, -.56), (.44, .34, .22)), patch("rump_r", (-.30, .98, -.66), (.55, .62, .46))],
                    K, only=("barrel", "topline", "belly", "neck", "dewlap", "hip_bone", *names("blade", "thigh", "ham")))
    udder = [ab("udder", [0, .66, -.38], [.34, .30, .42], P), *[spl(f"teat{i}", [(.085, .57, z, .026), (.090, .47, z, .019)], PD, .012, **MX) for i, z in enumerate((-.28, -.48))]]
    tail = [spl("tail", [(0, 1.33, -.82, .033), (0, 1.22, -.92, .026), (.01, .90, -.94, .020), (.02, .60, -.92, .019)], W, .02), spl("switch", [(.02, .64, -.92, .022), (.02, .52, -.92, .048), (.02, .34, -.92, .014)], K, .008)]
    return done("Holstein dairy cow standing: tall angular milk cow with level back, sharp hip bones, big pink udder, black head with a broad white blaze, black and white patched coat, short horns.",
                b.core[:1], [*under, *hd["coat"], *tail, black], (0, 1.52, 1.19), .24, meat="beef", eyes=hd["eyes"], horn=[*b.horn, *hd["horn"]], extra=[("Udder", "skin", udder, .5)], aka=["milk cow", "friesian", "holstein cow"])


@piece("highland_cow")
def highland():
    # 1.15 m at the shoulder, horns 1.3 m from tip to tip: short legs, deep shaggy barrel, long forelock over the eyes
    C, D, LT, MZ, H = "#b5662e", "#a0582a", "#c4783a", "#d9a582", "#463528"
    b = body(H=1.16, L=1.52, belly=.38, r=.37, t=.115, c=C, hoof=dict(r=.082, h=.085, horn=H, cloven=True), step=.14, chest=1.02)
    neck = [spl("neck", [(0, .94, .46, .29), (0, 1.05, .72, .22), (0, 1.10, .90, .17)], C, .08), spl("dewlap", [(0, .62, .62, .14), (0, .76, .80, .11), (0, .98, .92, .09)], C, .08),
            spl("hump", [(0, 1.08, .50, .15), (0, 1.14, .24, .13), (0, 1.06, -.05, .09)], C, .1)]
    locks = []
    for i, (z, y1, x) in enumerate(((.46, .34, .32), (.14, .33, .34), (-.18, .32, .34), (-.50, .38, .30))):
        locks.append(spl(f"skirt{i}", [(x*.86, .90, z, .16), (x*1.02, .62, z-.02, .12), (x*1.02, y1-.04, z-.05, .020)], C if i % 2 else D, .06, **MX))
    for i, (x, z, y0, y1) in enumerate(((.13, .66, .84, .34), (.17, -.72, .98, .50))):
        locks.append(spl(f"front_lock{i}", [(x, y0, z, .15), (x*1.05, (y0+y1)/2, z+.02, .11), (x*1.05, y1, z+.01, .02)], C, .10, **MX))
    for n, j in b.J.items():
        f = j["foot"]
        locks.append(spl(f"{n}_tuft", [(f[0], .30, f[2]-.04, .085), (f[0], .11, f[2]-.02, .082)], C, .04))
    h = Head(C)
    h.mass(spl("topline", [(0, .03, .08, .22), (0, .04, .34, .21), (0, -.01, .62, .165), (0, -.05, .80, .155)], C), ab("jowl", [.09, -.13, .26], [.20, .38, .42], C, blend=.06, **MX),
           ab("poll", [0, .14, .14], [.44, .24, .30], C, blend=.07), ab("muzzle", [0, -.12, .88], [.40, .30, .27], MZ, blend=.05), ab("chin", [0, -.24, .80], [.24, .12, .24], MZ, blend=.04))
    h.nostril((.098, -.085, .98), 34, (.066, .050), 22, c="#4a2620"); h.line("mouth", [(1.00, -.19), (.92, -.21), (.80, -.205), (.70, -.17)], .016, "#6b3a30", deep=.014)
    h.eye((.17, .02, .42), 56, .062, .048, -6, sink=.10, iris="#1c100a", el=4)
    h.ear((.22, .06, .06), (10, 20, -100), .36, .23, c=D, inner="#c9916c")
    for i, (x, x1, y1, z1) in enumerate(((.0, .01, -.02, .86), (.09, .13, .03, .82), (.17, .25, -.03, .66), (.23, .33, -.14, .48))):
        h.coat.append(spl(f"fringe{i}", [(x*.5, .25, .12, .085), ((x+x1)/2, .25, .42, .078), (x1*.9, .17, .68, .050), (x1, y1, z1, .014)], LT if i % 2 else C, .035, **(MX if x else {})))
    h.horn.append(spl("horn", [(.17, .17, .12, .085), (.52, .16, .10, .070), (.86, .28, .14, .052), (1.00, .54, .18, .034), (1.05, .80, .18, .014)], "#d8c49c", **MX))
    h.horn.append(spl("tip", [(1.01, .60, .18, .035), (1.05, .81, .18, .016)], "#6a5540", **MX))
    hd = h.place((0, 1.16, .84), (30, 0, 0), .56)
    tail = [spl("tail", [(0, 1.06, -.72, .05), (0, .92, -.83, .034), (0, .60, -.84, .030)], C, .02), spl("switch", [(0, .66, -.84, .04), (0, .46, -.83, .085), (0, .22, -.82, .018)], D, .015)]
    return done("Highland cow standing: short-legged shaggy ginger cattle with long wide horns curving up, a thick forelock over the eyes, broad pale muzzle and a long soft fringe under the belly.",
                b.core[:1], [*b.coat, *neck, *locks, *hd["coat"], *tail], (0, 1.27, 1.00), .30, meat="beef", eyes=hd["eyes"], horn=[*b.horn, *hd["horn"]], thick=.07, g=.66, aka=["highland cattle", "hairy cow", "scottish cow"])


# ====================================================================== horses
def horse_head(c, mz, nostril, wide=1.0, short=0.0, blaze=None, lip="#4a2f26", ear=(.34, .16), inner="#6a4a3c", iris="#1c100a", ring=None, eye=(.058, .044)):
    w = wide; s = short
    h = Head(c)
    h.mass(spl("topline", [(0, .08, .10, .145*w), (0, .06, .34, .130*w), (0, -.01, .64-s*.4, .088*w), (0, -.045, .87-s, .092*w)], c),
           ab("jowl", [.055*w, -.11, .24], [.15*w, .36, .40], c, blend=.07, **MX), spl("under", [(0, -.14, .28, .105*w), (0, -.12, .55-s*.5, .070*w), (0, -.11, .84-s, .072*w)], c, .07),
           ab("brow", [.095*w, .10, .32], [.09, .10, .17], c, blend=.04, **MX), ab("muzzle", [0, -.065, .90-s], [.23*w, .21, .22], mz, blend=.055))
    if blaze:
        h.mass(patches("blaze", h.coat, [patch("star", (0, .20, .32), (.10*w, .24, .26)), patch("stripe", (0, .10, .60-s*.5), (.125*w, .34, .60)), patch("snip", (0, -.01, .93-s), (.19*w, .20, .26))], blaze, .009, blend=.05))
    if ring:
        h.mass(patches("rings", h.coat[:5], [patch("ring", (.12*w, .09, .36), (.15, .17, .20), mirror="x")], ring, .008, blend=0))
    h.nostril((.062*w, -.035, .98-s), 34, (.050, .060), 24, c=nostril, rim=1)
    h.line("mouth", [(.99-s, -.130), (.91-s, -.142), (.80-s, -.135)], .012, lip, deep=.011)
    h.eye((.11*w, .085, .34), 66, eye[0], eye[1], -12, sink=.10, iris=iris, el=4, brow=.6)
    h.ear((.085*w, .18, .10), (-4, 14, -16), ear[0], ear[1], inner=inner)
    return h


@piece("draft_horse")
def draft_horse():
    # Clydesdale 1.75 m at the withers: massive chest, arched neck, white blaze, black mane, white feathered feet
    C, D, W, K = "#a4582c", "#6a3419", "#f4efe2", "#2a201c"
    b = body(H=1.66, L=1.90, belly=.46, r=.40, t=.125, c=C, hoof=dict(r=.115, h=.11, horn="#8a7460", cloven=False), step=.16, chest=1.04, rump=1.08)
    neck = [spl("neck", [(0, 1.36, .66, .30), (0, 1.70, .94, .205), (0, 2.02, 1.10, .135)], C, .09), spl("crest", [(0, 1.66, .44, .14), (0, 2.00, .78, .11), (0, 2.14, 1.08, .09)], C, .08),
            ab("chest_m", [.17, 1.12, .76], [.34, .50, .30], C, blend=.09, **MX), ab("buttock", [.19, 1.30, -.76], [.40, .55, .46], C, blend=.09, **MX)]
    h = horse_head(C, "#e2a99c", "#3a1f1c", wide=1.08, blaze=W, ear=(.30, .15))
    hd = h.place((0, 2.14, 1.13), (50, 0, 0), .76)
    under = [*b.coat, *neck]
    recolour(b.coat, ("_joint",), K); recolour(b.coat, ("_cannon",), K); recolour(b.coat, ("_pastern",), W)
    feather = []
    for n, j in b.J.items():
        x, z = j["foot"][0], j["foot"][2]
        feather.append(spl(f"{n}_feather", [(x, .32, z-.05, .074), (x, .21, z-.05, .118), (x, .12, z-.02, .140)], W, .03))
        for i, (dx, dz) in enumerate(((.10, .05), (-.10, .05), (0, -.14))):
            feather.append(spl(f"{n}_lock{i}", [(x+dx*.4, .23, z+dz*.4-.03, .070), (x+dx*1.2, .08, z+dz*1.2, .020)], W, .04))
    mane = [spl(f"mane{i}", [(0, y+.02, z, .075), (-.13, y-.12, z-.06, .065), (-.19, y-.36, z-.14, .016)], K, .03) for i, (y, z) in enumerate(((2.19, 1.08), (2.11, .94), (2.01, .80), (1.90, .66), (1.79, .52)))]
    mane += [spl("mane_ridge", [(0, 2.25, 1.15, .045), (0, 2.14, .92, .060), (0, 1.88, .60, .055), (0, 1.70, .40, .03)], K, .03),
             spl("forelock", [(0, 2.29, 1.17, .055), (.01, 2.26, 1.32, .052), (.03, 2.10, 1.40, .014)], K, .02)]
    tail = [spl("tail", [(0, 1.50, -.90, .09), (0, 1.38, -1.08, .12), (0, .98, -1.13, .14), (0, .55, -1.11, .03)], K, .03), spl("tail2", [(.03, 1.34, -1.04, .08), (.10, 1.02, -1.08, .08), (.08, .66, -1.04, .014)], K, .03, **MX)]
    return done("Draught horse, Clydesdale: massive bay with a deep chest and arched neck, white blaze, black mane and tail, black knees and white feathered legs over big hooves.",
                b.core[:1], [*under, *hd["coat"], *feather, *mane, *tail], (0, 2.23, 1.28), .34, eyes=hd["eyes"], horn=b.horn, thick=.08, g=.66, aka=["clydesdale", "shire horse", "plough horse", "heavy horse"])


@piece("shetland_pony")
def shetland():
    # 1.00 m at the withers: short thick legs, deep round belly, thick neck, very full mane, forelock and tail; pinto
    C, W, D, K = "#74482f", "#f3eee0", "#4c3022", "#2c1c14"
    b = body(H=.98, L=1.22, belly=.42, r=.30, t=.092, c=C, hoof=dict(r=.072, h=.075, horn="#6e5c4a", cloven=False), step=.11, sag=.04, chest=1.02, rump=1.08)
    neck = [spl("neck", [(0, .80, .40, .23), (0, 1.00, .58, .165), (0, 1.14, .68, .11)], C, .08), spl("crest", [(0, .98, .24, .11), (0, 1.18, .46, .095), (0, 1.24, .68, .07)], C, .06),
            ab("buttock", [.13, .76, -.47], [.30, .40, .32], C, blend=.08, **MX)]
    h = horse_head(C, "#b98457", "#2a1712", wide=1.16, short=.08, ear=(.27, .16), inner="#4a3024", eye=(.064, .048))
    h.mass(patches("tan", h.coat[:6], [patch("nose", (0, -.05, .74), (.36, .34, .34))], "#a9754a", .009, blend=.05))
    h.nostril((.07, -.025, .90), 34, (.052, .062), 24, c="#2a1712")
    hd = h.place((0, 1.19, .70), (48, 0, 0), .50)
    under = [*b.coat, *neck]
    recolour(b.coat, ("_cannon", "_pastern"), W)
    white = patches("white", under, [patch("shoulder", (0, 1.02, .24), (1.0, .50, .22), rotate=[38, 0, 0]), patch("flank_l", (.30, .72, -.02), (.40, .52, .34)), patch("flank_l2", (.30, .54, -.16), (.40, .30, .36)), patch("flank_l3", (.30, .90, .08), (.40, .30, .26)),
                    patch("flank_r", (-.30, .80, .0), (.40, .42, .46)), patch("back", (.04, 1.00, -.14), (.40, .22, .26)), patch("rump", (-.20, .90, -.55), (.34, .36, .30))],
                    W, .010, blend=.04, only=(*TRUNK, "neck", "buttock", *names("thigh")))
    feather = [spl(f"{n}_fet", [(j["foot"][0], .20, j["foot"][2]-.03, .048), (j["foot"][0], .11, j["foot"][2]-.035, .078), (j["foot"][0], .065, j["foot"][2]-.02, .072)], W, .025) for n, j in b.J.items()]
    mane = [spl("mane_ridge", [(0, 1.34, .72, .055), (0, 1.27, .52, .085), (0, 1.10, .28, .075), (0, .98, .12, .03)], W, .03)]
    for i, (y, z, col, sx) in enumerate(((1.32, .70, D, -1), (1.29, .58, W, -1), (1.21, .45, W, -1), (1.12, .34, W, -1), (1.29, .62, D, 1), (1.19, .44, D, 1))):
        mane.append(spl(f"mane{i}", [(0, y, z, .07), (sx*.16, y-.10, z-.04, .078), (sx*.20, y-.36, z-.06, .016)], col, .03))
    mane += [spl(f"forelock{i}", [(x*.4, 1.36, .71, .065), (x, 1.33, .84, .056), (x*1.6, y, z, .014)], D, .025) for i, (x, y, z) in enumerate(((0, 1.16, .97), (.055, 1.19, .93), (-.055, 1.14, .94)))]
    tail = [spl("tail", [(0, .92, -.58, .08), (0, .84, -.72, .12), (0, .50, -.76, .13), (0, .12, -.74, .025)], D, .03), spl("tail2", [(.03, .80, -.68, .07), (.09, .52, -.71, .07), (.07, .22, -.67, .014)], D, .03, **MX)]
    return done("Shetland pony: small stocky brown and white pinto with short thick legs, round belly, very full two-coloured mane, a long forelock and a tail down to the ground.",
                b.core[:1], [*under, *hd["coat"], white, *feather, *mane, *tail], (0, 1.29, .80), .24, eyes=hd["eyes"], horn=b.horn, thick=.06, g=.7, aka=["pony", "miniature horse"])


@piece("donkey_foal")
def donkey_foal():
    # 0.85 m at the withers: long thin legs, short body, big head, very long ears, short upright mane
    C, W, D = "#a39c94", "#efe9de", "#54473e"
    b = body(H=.84, L=.74, belly=.54, r=.165, t=.050, c=C, hoof=dict(r=.040, h=.048, horn="#3e342c", cloven=False), step=.08, chest=1.02, blend=.04, wide=.56)
    neck = [spl("neck", [(0, .68, .22, .125), (0, .86, .34, .082), (0, 1.00, .41, .066)], C, .05)]
    h = horse_head(C, W, "#3a2a28", wide=1.18, short=.07, ear=(.60, .21), inner="#e2d6cc", ring="#e6ded0", lip="#8a706a", eye=(.072, .056))
    h.mass(patches("tuft", h.coat[:6], [patch("poll", (0, .24, .12), (.14, .12, .20))], "#6e5a4c", .012, blend=.05))
    h.coat.append(spl("earedge", [(.10, .24, .09, .030), (.15, .50, .07, .026), (.20, .74, .05, .014)], "#5a4e46", **MX))
    hd = h.place((0, 1.01, .43), (38, 0, 0), .37)
    belly = patches("pale", b.core, [patch("under", (0, .42, -.02), (.6, .22, .70))], "#ddd6ca", .007, blend=.05)
    mane = [spl("mane", [(0, 1.19, .49, .016), (0, 1.13, .39, .030), (0, .99, .30, .032), (0, .86, .20, .016)], D, .015)]
    tail = [spl("tail", [(0, .75, -.36, .030), (0, .66, -.43, .020), (0, .48, -.44, .018)], C, .015), spl("switch", [(0, .50, -.44, .022), (0, .40, -.44, .038), (0, .27, -.43, .012)], D, .01)]
    return done("Donkey foal: grey long-legged young donkey with a short body, big head, very long upright ears, white muzzle and eye rings, pale belly, short upright mane and a tufted tail.",
                b.core[:1], [*b.coat, *neck, *hd["coat"], belly, *mane, *tail], (0, 1.09, .50), .17, eyes=hd["eyes"], horn=b.horn, thick=.035, aka=["baby donkey", "donkey", "burro"])


# ====================================================================== wild boar piglet
@piece("boar_piglet_striped")
def piglet():
    # 30 cm at the back, 45 cm long (built three times as large): round barrel, short legs, long snout with a disc, big ears, pale stripes along the body
    C, D, LT, P = "#a5743f", "#644024", "#e6c588", "#c08878"
    b = body(H=.82, L=1.10, belly=.40, r=.27, t=.068, c=C, hoof=dict(r=.050, h=.065, horn="#3a2a20", cloven=True), step=.12, chest=.98)
    neck = [spl("neck", [(0, .60, .34, .24), (0, .70, .52, .20), (0, .76, .64, .17)], C, .08)]
    h = Head(C)
    h.mass(spl("topline", [(0, .04, .10, .27), (0, .02, .38, .215), (0, -.06, .70, .125), (0, -.09, .94, .105)], C), ab("jowl", [.10, -.11, .26], [.28, .38, .46], C, blend=.08, **MX),
           spl("jaw", [(0, -.18, .34, .13), (0, -.17, .62, .085), (0, -.16, .84, .060)], C, .07))
    disc = [grp("disc", [ab("end", [0, -.09, .99], [.25, .23, .17], P), box("flat", [0, -.09, 1.17], [.5, .5, .24], P, mode="sub", blend=.02)], blend=.02)]
    h.coat += disc
    h.coat.append(ab("nostril", [.052, -.085, 1.052], [.050, .075, .06], "#4a241e", mode="sub", blend=.012, **MX))
    h.line("mouth", [(.90, -.19), (.76, -.20), (.60, -.19), (.50, -.16)], .014, "#4a2a20", deep=.012)
    h.eye((.14, .08, .38), 58, .068, .056, -6, sink=.10, iris="#150c08", el=6, brow=.5)
    h.ear((.17, .19, .14), (-6, 24, -32), .44, .37, inner="#b98877")
    h.mass(patches("face", h.coat[:4], [patch("cheek", (.20, -.10, .46), (.22, .20, .46), mirror="x"), patch("chin", (0, -.20, .70), (.22, .14, .42))], LT, .008, blend=.03))
    hd = h.place((0, .76, .60), (20, 0, 0), .46)
    pale = []
    for i, (y, z, l, r) in enumerate(((.775, -.20, .50, 4), (.77, .22, .34, -3), (.655, -.08, 1.05, 3), (.53, -.24, .46, -2), (.52, .24, .42, 5), (.41, -.30, .34, 0))):
        pale.append(patch(f"p{i}", (0, y, z), (.9, .082, l*1.15), rotate=[r, 0, 0]))
    under = [*b.coat, *neck]
    s2 = patches("stripes_pale", under, pale, LT, .009, blend=.02, only=("barrel", "topline", "belly", "neck", *names("thigh")))
    recolour(b.coat, ("topline",), D); recolour(b.coat, ("_cannon", "_pastern", "_joint"), "#74502e")
    tail = [spl("tail", [(0, .70, -.53, .035), (0, .62, -.62, .022), (0, .46, -.63, .018)], C, .02), spl("tip", [(0, .48, -.63, .022), (0, .40, -.63, .030), (0, .33, -.62, .012)], D, .01)]
    return done("Striped wild boar piglet: round little body on short legs with cloven hooves, long snout ending in a pink disc, big pointed ears, brown coat with pale and dark stripes along the back and flanks.",
                b.core[:1], [*under, *hd["coat"], s2, *tail], (0, .90, .78), .30, k=1/3, g=.7, meat="pork", eyes=hd["eyes"], horn=b.horn, thick=.05, setting=("forest",), aka=["wild boar piglet", "boarlet", "marcassin", "baby boar"])


# ====================================================================== dogs
@piece("poodle_toy")
def poodle():
    # 40 cm to the top of the head (design dm): square little body on straight legs, soft rounded trim, topknot, long full ears, pompom tail held up
    C, LT, D = "#d9a468", "#e6ba82", "#bd8650"
    core = [B("body_chest", (0, 2.10, .50), (1.45, 1.58, 1.42), C), T("body_barrel", [(0, 2.12, .45, .69), (0, 2.12, -.30, .63), (0, 2.18, -.95, .66)], C, .35), B("body_neck", (0, 2.75, .85), (.95, 1.25, .95), C, .3)]
    hc = A([0, 3.45, 1.05])
    head = [B("head_skull", hc, (1.30, 1.22, 1.20), C, .15), B("head_muzzle", (0, 3.18, 1.68), (.70, .52, .66), LT, .14), B("head_moust", (.19, 3.09, 1.80), (.46, .40, .42), LT, .09, mirror="x"),
            B("head_chin", (0, 2.90, 1.60), (.42, .28, .46), LT, .1)]
    topknot = [B("head_top", (0, 4.02, .98), (1.00, .78, .95), LT, .16), B("head_top2", (.28, 3.93, 1.14), (.55, .50, .55), LT, .12, mirror="x")]
    ears = [grp("head_ear", [T("flap", [(.56, 3.80, 1.02, .24), (.78, 3.45, 1.00, .30), (.84, 2.95, 1.02, .33)], D), B("curl", (.86, 2.78, 1.05), (.62, .60, .60), D, .16)], mirror="x", blend=.04)]
    limbs, feet = [], []
    for sx in (1, -1):
        n = "r" if sx > 0 else "l"; fz = .78+sx*.10; hz = -1.12-sx*.13
        limbs += [T(f"leg_f{n}", [(sx*.45, 2.0, .60, .36), (sx*.47, 1.15, fz-.05, .235), (sx*.48, .32, fz, .25)], C, .16), B(f"leg_puff{n}", (sx*.48, .55, fz), (.52, .66, .52), C, .14),
                  M(f"leg_th{n}", (sx*.38, 2.35, -.88), (sx*.50, 1.30, -.70), .62, .98, C, .18), T(f"leg_h{n}", [(sx*.50, 1.45, -.72, .29), (sx*.50, .85, hz-.20, .20), (sx*.50, .30, hz, .23)], C, .14),
                  B(f"leg_hpuff{n}", (sx*.50, .50, hz), (.48, .58, .50), C, .12)]
        feet += e.paw(f"paw_f{n}", sx*.48, fz+.10, .50, LT)+e.paw(f"paw_h{n}", sx*.50, hz+.10, .48, LT)
    tail = [T("tail", [(0, 2.45, -1.35, .20), (0, 3.00, -1.72, .15), (0, 3.45, -1.75, .15)], C, .12), B("pom", (0, 3.68, -1.72), (.76, .72, .72), LT, .1)]
    bib = [B("body_bib", (0, 2.10, .98), (.85, 1.10, .62), LT, .25)]
    eyes = e.eye(head, hc, 23, 7, .135, "#241208", sink=.45, rim="#4a2a18")
    nose = [B("nose", (0, 3.30, 2.02), (.36, .27, .24), "#1a1412", .03)]
    mouth = [T("mouth", [(0, 3.18, 2.03, .028), (0, 3.02, 2.01, .028)], "#5a3020"), T("mouth2", [(0, 3.02, 2.01, .028), (.14, 2.97, 1.97, .028), (.27, 3.00, 1.88, .022)], "#5a3020", mirror="x")]
    tongue = [B("tongue", (0, 2.95, 1.94), (.20, .14, .14), "#d9727a", .02)]
    return done("Toy poodle standing: small apricot dog with a soft rounded topknot, long full ears, short muzzle with black nose, straight legs with round paws and a pompom tail held up.",
                core+head, [*core, *bib, *head, *topknot, *ears, *limbs, *feet, *tail], hc+[0, .62, 0], 1.30, k=.092, eyes=eyes, skin=[*nose, *mouth, *tongue], thick=.16, setting=("home",), aka=["toy poodle", "poodle", "puppy dog"])


@piece("bulldog_french")
def frenchie():
    # 31 cm at the back, 46 cm to the ear tips (design dm): deep wide chest, short bowed legs, big square head, flat wrinkled face, huge upright bat ears, screw tail; brindle with white
    C, W, D, K = "#66503f", "#f3eee4", "#46352a", "#2a2220"
    core = [B("body_chest", (0, 1.82, .40), (1.80, 1.65, 1.60), C), T("body_barrel", [(0, 1.88, .35, .78), (0, 1.92, -.40, .60), (0, 2.00, -1.00, .66)], C, .35), B("body_hip", (0, 2.02, -1.02), (1.35, 1.32, 1.20), C, .25),
            T("body_neck", [(0, 2.25, .70, .68), (0, 2.90, 1.05, .56)], C, .3)]
    hc = A([0, 3.12, 1.20])
    head = [B("head_skull", hc, (1.72, 1.40, 1.35), C, .2), B("head_cheek", (.50, 2.88, 1.55), (.85, .82, .80), C, .2, mirror="x"),
            B("head_flew", (.31, 2.70, 1.88), (.72, .66, .56), "#3a302c", .09, mirror="x"), B("head_bridge", (0, 3.00, 1.86), (.54, .44, .40), C, .10), B("head_chin", (0, 2.42, 1.80), (.72, .36, .52), W, .10)]
    ears = [e.pointed_ear((.54, 3.56, 1.02), [-4, 16, -22], .94, .96, C, "#c9908a", blend=.14)]
    limbs, feet = [], []
    for sx in (1, -1):
        n = "r" if sx > 0 else "l"; fz = .75+sx*.08; hz = -1.20-sx*.12
        limbs += [T(f"leg_f{n}", [(sx*.64, 1.75, .55, .46), (sx*.80, .95, fz-.08, .29), (sx*.72, .25, fz, .24)], C, .2),
                  M(f"leg_th{n}", (sx*.45, 2.20, -.95), (sx*.66, 1.05, -.78), .62, 1.00, C, .2), T(f"leg_h{n}", [(sx*.64, 1.20, -.80, .31), (sx*.62, .72, hz-.20, .21), (sx*.64, .22, hz, .20)], C, .13)]
        feet += e.paw(f"paw_f{n}", sx*.73, fz+.14, .60, W)+e.paw(f"paw_h{n}", sx*.65, hz+.14, .52, W)
    tail = [B("tail", (0, 2.45, -1.58), (.42, .40, .46), C, .14)]
    everything = core+head
    brindle = patches("brindle", core+limbs, [B(f"b{i}", (0, y, z), (3, .13, .66), D, rotate=[r, 0, 0]) for i, (y, z, r) in enumerate(((2.50, -.05, 55), (2.30, -.55, 62), (2.15, -1.05, 50), (1.55, -.15, 48), (1.75, -1.45, 25)))], D, .012, blend=0, only=("body_", "leg_th"))
    white = patches("white", core+head+limbs, [B("bib", (0, 1.65, 1.20), (1.50, 1.85, 1.05), W), B("belly", (0, .98, .25), (.9, .55, 1.3), W),
                    T("blaze", [(0, 3.20, 1.95, .17), (0, 3.55, 1.82, .11), (0, 3.92, 1.35, .07)], W)] + [B(f"sock{sx}{i}", (sx*.72, .25, z), (.8, .90 if z > 0 else .55, .9), W) for sx in (1, -1) for i, z in enumerate((.85, -1.20))],
                    W, .018, blend=.05, only=("body_", "leg_f", "leg_h", "head_skull", "head_bridge"))
    face = patches("mask", head, [B("m", (0, 2.90, 2.05), (1.25, .60, .55), K)], "#3a302c", .010, blend=0, only=("head_cheek", "head_bridge"))
    wrinkle = [T("head_fold", [(.50, 2.93, 2.02, .060), (.27, 3.11, 2.09, .085), (0, 3.17, 2.10, .09)], C, .03, mirror="x")]
    eyes = e.eye(head, hc, 33, 5, .185, "#2c1a10", sink=.5, rim="#1c1512")
    nose = [B("nose", (0, 2.96, 2.13), (.48, .30, .24), "#171212", .03), B("nostril", (.13, 2.93, 2.25), (.11, .09, .09), "#060404", 0, mirror="x")]
    mouth = [T("mouth", [(0, 2.84, 2.14, .032), (0, 2.66, 2.17, .032)], K), T("mouth2", [(0, 2.66, 2.17, .032), (.24, 2.48, 2.12, .032), (.48, 2.52, 1.96, .025)], "#171212", mirror="x")]
    tongue = [B("tongue", (0, 2.52, 2.02), (.34, .14, .24), "#d9727a", .02)]
    return done("French bulldog standing: compact brindle dog with a wide white chest, short sturdy legs, big square head with a flat wrinkled face, large upright bat ears and a stub tail.",
                everything, [*core, *head, *wrinkle, *ears, *limbs, *feet, *tail, brindle, white, face], hc+[0, .55, 0], 1.72, k=.097, eyes=eyes, skin=[*nose, *mouth, *tongue], thick=.18, setting=("home",), aka=["french bulldog", "frenchie", "bulldog"])


# ====================================================================== a cat and her kittens
def kitten_(n, col, pale, at, yaw, k=1.0, marks=None, asleep=False):
    """Small lying kitten, its own frame: about 2.2 long, head to +z."""
    core = [B("body", (0, .48, -.35), (1.02, .92, 1.45), col), B("body_front", (0, .55, .22), (.82, .90, .80), col, .2)]
    hc = A([0, 1.10 if not asleep else .80, .55])
    head = [B("head_skull", hc, (1.05, .90, .88), col, .12), B("head_muzzle", hc+A([0, -.20, .40]), (.46, .30, .30), pale, .08)]
    ears = [e.pointed_ear(tuple(hc+A([.32, .32, -.04])), [-4, 14, -30], .48, .42, col, "#e3a49c", blend=.05)]
    limbs = [T("leg_f", [(.26, .50, .35, .21), (.27, .18, .80, .17), (.28, .14, 1.00, .15)], col, .08, mirror="x"), B("paw", (.28, .13, 1.05), (.34, .26, .38), pale, .04, mirror="x"),
             B("leg_h", (.40, .34, -.62), (.50, .62, .80), col, .12, mirror="x"), T("tail", [(0, .45, -.98, .17), (.55, .17, -.95, .14), (.75, .14, -.25, .09)], col, .1)]
    bib = [B("body_bib", (0, .50, .50), (.52, .62, .42), pale, .1)]
    if asleep: eyes = []; lids = [T("lid", [(*(hc+A([.12, .02, .44])), .03), (*(hc+A([.23, -.02, .43])), .03), (*(hc+A([.33, .02, .37])), .025)], "#3a2418", mirror="x")]
    else: eyes = e.eye(head, hc, 25, 3, .115, "#4a6a78", sink=.45, rim=None); lids = []
    nose = [B("nose", hc+A([0, -.15, .55]), (.13, .09, .08), "#d97a7a", .01)]
    extra = [patches("mk", core+head, marks, marks[0]["color"], .018, blend=.03)] if marks else []
    place = lambda sh, nm: grp(f"{n}_{nm}", sh, at=R(at), rotate=[0, yaw, 0], size=k)
    return (place([*core, *head, *ears, *limbs, *bib, *extra], "coat"), place(eyes, "eyes") if eyes else None, place(nose+lids, "skin"))


@piece("cat_with_kittens")
def cat_family():
    # mother cat lying 62 cm long (design dm), head up and facing us, body to the right with the tail swept to the front; three kittens in front of her
    C, D, W, P = "#97826a", "#4d4034", "#e8dcc4", "#d98a86"
    core = [B("body_chest", (-1.05, 1.22, -.25), (2.25, 2.25, 2.0), C), T("body_barrel", [(-1.0, 1.25, -.35, 1.05), (.45, 1.05, -.75, 1.05), (1.75, 1.0, -.55, .98)], C, .5), B("body_hip", (1.80, 1.02, -.40), (2.30, 2.04, 2.05), C, .4),
            T("body_neck", [(-1.20, 1.85, .02, .78), (-1.45, 2.70, .35, .62)], C, .35)]
    hc = A([-1.55, 3.22, .60])
    s = lambda x, y, z: tuple(hc+A([x, y, z]))
    head = [B("head_skull", hc, (1.95, 1.62, 1.55), C, .18), B("head_cheek", s(.46, -.34, .30), (1.00, .80, .85), C, .2, mirror=None), B("head_cheek2", s(-.46, -.34, .30), (1.00, .80, .85), C, .2),
            B("head_muzzle", s(.17, -.42, .72), (.44, .34, .36), W, .08), B("head_muzzle2", s(-.17, -.42, .72), (.44, .34, .36), W, .08), B("head_chin", s(0, -.64, .60), (.44, .26, .38), W, .08)]
    ear = lambda n, sx: grp(n, [T("shell", [(0, -.12, 0, .38), (0, .28, 0, .30), (0, .62, 0, .14), (0, .86, 0, .045)], C), T("cup", [(0, .05, .36, .20), (0, .32, .30, .20), (0, .68, .15, .05)], P, .02, mode="sub")], at=R(s(.60*sx, .58, -.08)), rotate=[-6, 14*sx, -26*sx], blend=.1)
    ears = [ear("head_earr", 1), ear("head_earl", -1)]
    limbs = [T("leg_fr", [(-.55, 1.15, .10, .55), (-.85, .42, .80, .36), (-1.00, .30, 1.75, .30)], C, .2), T("leg_fl", [(-1.75, 1.15, .0, .55), (-2.30, .45, .60, .36), (-2.55, .30, 1.45, .30)], C, .2),
             B("leg_th", (2.05, .90, .28), (1.55, 1.55, 1.80), C, .35), T("leg_hind", [(2.10, .45, .50, .42), (1.55, .28, 1.15, .28), (.95, .25, 1.30, .24)], C, .2)]
    paws = e.paw("paw_fr", -1.00, 1.92, .74, W)+e.paw("paw_fl", -2.56, 1.62, .74, W)
    tailp = [(2.70, .72, -.75, .46), (3.45, .35, .15, .36), (3.05, .30, 1.25, .30), (2.05, .26, 1.90, .24)]
    tail = [T("tail", tailp, C, .2)]
    bib = patches("cream", core, [B("bib", (-1.25, 1.55, .75), (1.20, 1.90, .90), W)], W, .018, blend=.1, only=("body_", "leg_f"))
    # tabby: bands round the back, haunch, legs and tail, lines on the forehead and cheeks
    bands = [B(f"b{i}", (x, 1.55, -.7), (.30, 2.6, 3.4), D, rotate=[0, 0, r]) for i, (x, r) in enumerate(((-.30, 8), (.40, 0), (1.10, -6), (1.80, -14), (2.50, -26)))]
    stripes = patches("bodystripes", core+[limbs[2]], bands, D, .018, blend=0, only=("body_barrel", "body_hip", "leg_th"))
    fore = []
    for i, (x, x1, y1) in enumerate(((0, 0, .26), (.26, .22, .32), (-.26, -.22, .32), (.54, .44, .30), (-.54, -.44, .30))):
        fore.append(M(f"h{i}", s(x, .88, .25), s(x1, y1, .86), .20, .5, D, long=1.0))
    for i, sx in enumerate((1, -1)):
        fore += [M(f"c{i}a", s(.66*sx, -.24, .72), s(1.10*sx, -.26, .22), .12, .45, D, long=1.05), M(f"c{i}b", s(.66*sx, -.48, .72), s(1.04*sx, -.54, .20), .11, .45, D, long=1.05)]
    hstripes = patches("headstripes", head, fore, D, .016, blend=0, only=("head_skull", "head_cheek"))
    pt = e.curve(tailp, 20)
    rings = []
    for i, u in enumerate((.25, .48, .70, .99)):
        j = min(int(u*(len(pt)-1)), len(pt)-2); d = unit(pt[j+1][:3]-pt[j][:3]); rings.append(B(f"r{i}", pt[j][:3], (1.1, 1.1, .34 if i < 3 else .9), D, rotate=R(frame(d, (0, 1, 0)))))
    trings = patches("tailrings", tail, rings, D, .022, blend=0)
    mid = [{**q, "at": [round(q["at"][0]-hc[0], 4), *q["at"][1:]]} if "at" in q else {**q, "points": [[round(v[0]-hc[0], 4), *v[1:]] for v in q["points"]]} for q in head]
    eyes = [grp("eyepair", e.eye(mid, A([0, hc[1], hc[2]]), 24, 5, .215, "#d8a82c", rim="#3a2a1e", pr=.52, sink=.45, rs=.9), at=R([hc[0], 0, 0]))]
    nose = [B("nose", s(0, -.27, .90), (.27, .18, .18), P, .02)]
    mouth = [T("mouth", [(*s(0, -.34, .93), .028), (*s(0, -.50, .90), .028)], "#5a3a2e"), T("mouthr", [(*s(0, -.50, .90), .028), (*s(.14, -.57, .86), .026), (*s(.27, -.52, .82), .018)], "#5a3a2e"), T("mouthl", [(*s(0, -.50, .90), .028), (*s(-.14, -.57, .86), .026), (*s(-.27, -.52, .82), .018)], "#5a3a2e")]
    og, gr, wh = "#dc9550", "#6e6862", "#f2ede2"
    k1 = kitten_("k1", og, "#f6e2c0", (-.25, 0, 1.70), 16, .94)
    k2 = kitten_("k2", gr, wh, (.92, 0, 1.82), -28, .80, marks=[B("m", (0, 1.0, 1.0), (.34, .95, .7), wh)], asleep=True)
    k3 = kitten_("k3", wh, wh, (1.95, 0, 1.05), 4, .92, marks=[B("m", (.40, 1.45, .5), (.6, .65, .9), gr), B("m2", (-.35, .85, -.6), (.8, .7, .8), gr)])
    kc = [k[0] for k in (k1, k2, k3)]; ke = [k[1] for k in (k1, k2, k3) if k[1]]; ks = [k[2] for k in (k1, k2, k3)]
    return done("Mother cat lying with her head up and three small kittens in front of her: grey-brown tabby with cream muzzle and paws; a ginger kitten, a sleeping grey one and a white one with grey patches.",
                core+head, [*core, *limbs, *head, *ears, *paws, *tail, bib, stripes, hstripes, trings, *kc], hc+[0, .68, 0], 1.95, k=.093, eyes=[*eyes, *ke], skin=[*nose, *mouth, *ks], thick=.2, setting=("home",), aka=["mother cat", "cat family", "kittens"])


# ====================================================================== dog in its kennel
@piece("dog_in_doghouse")
def dog_house():
    # kennel 90 cm wide, 1.0 m high (design dm); yellow labrador lies in the arched door, head and front paws out
    WD, WD2, RF, DK, IN = "#b5834f", "#a57443", "#96653a", "#6e4828", "#54381f"
    C, LT, EC = "#dba65c", "#f1dcb0", "#c68a42"
    W, Z0, Z1, EAVE, TOP = 3.7, -4.6, 2.6, 6.2, 9.2
    gable = lambda n, w, y0, ye, yt, z0, z1, c, **k: poly(n, [(-w, y0), (w, y0), (w, ye), (0, yt), (-w, ye)], z0, z1, c, **k)
    door = lambda n, hw, spring, z0, z1, c, **k: [box(n+"_a", [0, spring/2+.3, (z0+z1)/2], [2*hw, spring-.6, z1-z0], c, **k), cyl(n+"_b", [0, spring, (z0+z1)/2], hw, z1-z0, c, axis="z", round=0, **k)]
    walls = [gable("shell", W, 0, EAVE, TOP, Z0, Z1, WD), gable("room", W-.35, .45, EAVE-.2, TOP-.45, Z0+.35, Z1-.35, IN, mode="sub"), *door("door", 2.0, 4.4, 1.0, 4.0, IN, mode="sub")]
    for i, y in enumerate((1.35, 2.55, 3.75, 4.95, 6.05)):
        for sx in (1, -1):
            walls.append(box(f"groove_s{i}{sx}", [sx*W, y, (Z0+Z1)/2], [.14, .09, Z1-Z0+.4], DK, mode="sub"))
            walls.append(box(f"groove_f{i}{sx}", [sx*(2.0+W)/2+sx*.3, y, Z1], [W-2.0, .09, .14], DK, mode="sub"))
        walls.append(box(f"groove_b{i}", [0, y, Z0], [2*W+.4, .09, .14], DK, mode="sub"))
    trim = [box("post", [W-.08, EAVE/2, Z1-.08], [.34, EAVE, .34], WD2, mirror="x"), box("post_b", [W-.08, EAVE/2, Z0+.08], [.34, EAVE, .34], WD2, mirror="x"),
            box("jamb", [2.14, 2.45, Z1+.02], [.36, 4.3, .22], WD2, mirror="x"),
            grp("arch", [cyl("o", [0, 4.4, Z1+.02], 2.32, .22, WD2, axis="z", round=0), cyl("i", [0, 4.4, Z1], 1.98, 1, WD2, axis="z", round=0, mode="sub"), box("half", [0, 1.9, Z1], [6, 5, 1], WD2, mode="sub")]),
            box("sill", [0, .28, Z1-.05], [4.3, .56, .5], WD2)]
    slope = math.degrees(math.atan2(TOP-EAVE, W)); roof = []
    ux, uy = -cs(slope), sn(slope)   # up the slope on the right side
    length = math.hypot(W, TOP-EAVE)+.75
    for i in range(4):
        d = -.55+(i+.5)*(length+.0)/4
        x, y = W+ux*d, EAVE+uy*d
        lift = .26-.012*i
        roof.append(box(f"board{i}", [x+uy*lift, y+cs(slope)*lift, -1.0], [length/4+.16, .32, 8.4], RF if i % 2 else "#a06f42", rotate=[0, 0, -slope+4], mirror="x", round=.15))
    roof.append(box("ridge", [0, TOP+.45, -1.0], [.62, .62, 8.5], DK, rotate=[0, 0, 45], round=.15))
    # the dog
    core = [B("body_chest", (0, 1.55, 1.90), (2.65, 2.35, 2.4), C), T("body_barrel", [(0, 1.50, 1.8, 1.15), (0, 1.35, .2, 1.05), (0, 1.35, -1.6, 1.10)], C, .5), T("body_neck", [(0, 2.20, 2.40, .98), (0, 3.45, 3.05, .76)], C, .4)]
    hc = A([0, 4.05, 3.40])
    s = lambda x, y, z: tuple(hc+A([x, y, z]))
    head = [B("head_skull", hc, (2.05, 1.80, 1.75), C, .2), T("head_muzzle", [(*s(0, -.30, .55), .58), (*s(0, -.40, 1.20), .45)], LT, .22),
            B("head_flew", s(.24, -.58, 1.10), (.55, .50, .72), LT, .1, mirror="x"), B("head_brow", s(.38, .34, .60), (.58, .36, .46), C, .2, mirror="x"),
            B("head_jaw", s(0, -1.02, .82), (.72, .34, .96), LT, .08)]
    ears = [grp("head_ear", [M("e1", (0, .05, 0), (.34, -.55, .04), .30, .90, EC, long=1.3), B("e2", (.40, -.78, .08), (.40, .92, .86), EC, .25)], at=R(s(.90, .50, -.15)), mirror="x", blend=.05)]
    limbs = [T("leg_f", [(.95, 1.60, 2.20, .62), (1.15, .60, 3.10, .42), (1.18, .36, 4.60, .36)], C, .22, mirror="x"), B("leg_th", (1.20, 1.00, -1.20), (1.2, 1.9, 2.2), C, .3, mirror="x")]
    paws = []
    for sx in (1, -1): paws += e.paw(f"paw_f{sx}", sx*1.18, 4.80, .86, LT)
    bib = patches("cream", core, [B("bib", (0, 1.70, 3.05), (1.6, 2.3, 1.2), LT)], LT, .02, blend=.1, only=("body_", "leg_f"))
    eyes = e.eye(head, hc, 27, 9, .19, "#3a200e", sink=.55, rim="#4a2a18")
    nose = [B("nose", s(0, -.22, 1.62), (.54, .38, .34), "#1d1715", .04), B("lip", s(0, -.60, 1.36), (.10, .42, .14), "#3a2018", 0)]
    mouth = [B("maw", s(0, -.80, .96), (.66, .32, .82), "#5a2024"), M("tongue", s(0, -.84, .90), s(0, -1.02, 1.50), .48, .20, "#e07a82", long=1.2)]
    return done("Wooden dog kennel with a pitched boarded roof and arched door, a yellow labrador lying in the doorway with its head and front paws out and tongue showing.",
                core+head, [*core, *head, *ears, *limbs, *paws, bib], hc+[0, .85, 0], 2.05, k=.097, eyes=eyes, skin=[*nose, *mouth], thick=.2, setting=("home",),
                extra=[("Wood", "lumber", [grp("walls", walls), *trim], .7), ("Wood_roof", "lumber", roof, .72)], aka=["dog house", "kennel", "dog house dog"])


# ====================================================================== hamster in its ball
@piece("hamster_in_ball")
def hamster_ball():
    # exercise ball 18 cm across (design: 8 units = 18 cm), open to the front; a golden hamster sits up in it
    C, W, P, EAR = "#e3a457", "#f8f0e0", "#e79c94", "#d98f80"
    PL, PL2 = "#eef3f6", "#c4d2dc"
    cy = 4.0
    shell_ = [B("out", (0, cy, 0), (8.0, 8.0, 8.0), PL), B("in", (0, cy, 0), (7.62, 7.62, 7.62), PL, mode="sub"),
              cyl("window", [0, cy, 4.0], 3.25, 4.4, PL, axis="z", round=0, mode="sub")]
    for i, a in enumerate((-55, 0, 55)):
        for sx in (1, -1):
            shell_.append(box(f"slot{i}{sx}", [sx*3.9*cs(a*.5), cy+3.9*sn(a*.5), -.5], [1.2, .26, 2.4], PL, rotate=[0, 0, sx*a*.5], mode="sub", round=.9))
    zr = math.sqrt(3.90**2-3.25**2)
    band = [torus("rim", [0, cy, zr], 3.25, .16, PL2, axis="z"),
            grp("equator", [B("o", (0, 0, 0), (8.14, 8.14, 8.14), PL2), B("i", (0, 0, 0), (7.86, 7.86, 7.86), PL2, mode="sub"), box("slab", [0, 0, 0], [9, .28, 9], PL2, mode="intersect"),
                             box("open", [0, 0, 4.0], [6.3, 2, 2.6], PL2, mode="sub")], at=[0, cy, 0])]
    f = 1.15    # floor under the hamster
    core = [B("body_hip", (0, f+1.55, -.15), (3.9, 3.1, 3.5), C), T("body_torso", [(0, f+1.7, -.1, 1.65), (0, f+2.7, .25, 1.25)], C, .6)]
    hc = A([0, f+3.55, .55])
    s = lambda x, y, z: tuple(hc+A([x, y, z]))
    head = [B("head_skull", hc, (2.75, 2.25, 2.2), C, .35), B("head_cheek", s(.62, -.42, .30), (1.55, 1.25, 1.35), C, .3, mirror="x"),
            B("head_muzzle", s(.22, -.42, 1.00), (.66, .50, .52), W, .15, mirror="x"), B("head_chin", s(0, -.76, .86), (.56, .36, .48), W, .1)]
    ears = [grp("head_ear", [B("shell", (0, .42, 0), (.92, 1.05, .46), C), B("cup", (0, .42, .22), (.64, .76, .36), EAR, .02, mode="sub")], at=R(s(.80, .78, -.10)), rotate=[-8, 12, -26], blend=.14, mirror="x")]
    arms = [T("leg_arm", [(1.10, f+2.45, .55, .46), (.80, f+1.90, 1.55, .30), (.48, f+2.02, 1.85, .22)], C, .12, mirror="x")]
    hands = [B("leg_hand", (.44, f+2.03, 1.93), (.46, .30, .34), P, .04, mirror="x")]+[B(f"finger{i}", (.30+.15*i, f+1.92, 2.06), (.14, .36, .18), P, .02, mirror="x") for i in range(3)]
    haunch = [B("leg_haunch", (1.45, f+.95, .10), (1.40, 1.70, 2.10), C, .3, mirror="x"), B("leg_foot", (1.00, f+.02, 1.35), (.82, .42, 1.15), P, .08, mirror="x")]+[B(f"toe{i}", (.75+.25*i, f-.02, 1.86), (.24, .28, .42), P, .03, mirror="x") for i in range(3)]
    belly = patches("belly", core, [B("b", (0, f+1.6, 1.75), (2.5, 3.3, 1.9), W)], W, .02, blend=.2)
    face = patches("facew", head, [B("m", (.55, hc[1]-.62, 1.45), (1.45, 1.00, 1.4), W, mirror="x"), T("blaze", [(*s(0, -.10, 1.10), .22), (*s(0, .55, 1.0), .10)], W)], W, .018, blend=.1, only=("head_skull", "head_cheek"))
    eyes = e.eye(head, hc, 30, 7, .25, "#1a0e0a", pupil="#0a0604", rim="#8a5a30", sink=.5, rs=.9)
    nose = [B("nose", s(0, -.26, 1.28), (.28, .20, .18), "#d9726e", .02)]
    mouth = [T("mouth", [(*s(0, -.38, 1.30), .04), (*s(0, -.56, 1.26), .04)], "#8a4a40"), T("mouth2", [(*s(0, -.56, 1.26), .04), (*s(.20, -.64, 1.20), .03)], "#8a4a40", mirror="x")]
    return done("Golden hamster sitting up inside a clear plastic exercise ball with an open front: round body, cream belly and muzzle, big dark eyes, round ears, pink paws.",
                core+head, [*core, *head, *ears, *arms, *haunch[:1], belly, face], hc+[0, .75, 0], 2.75, k=.0225, eyes=eyes, skin=[*nose, *mouth, *hands, *haunch[1:]], thick=.25, setting=("home",),
                extra=[("Plastic", "plastic", [grp("ball", shell_), *band], .12)], aka=["hamster ball", "hamster"])


# ====================================================================== birds
def bird_feet(x, zs, top, c, r, toe, spread=.55, back=.55):
    """Two legs from height `top` down to three toes forward and one back. zs: foot z right, left."""
    out = []
    for sg, z in zip((1, -1), zs):
        n = "r" if sg > 0 else "l"; X = sg*x
        out.append(T(f"leg{n}", [(X*.95, top, z-.12, r*1.7), (X, top*.45, z-.08, r), (X, r*1.3, z, r)], c, r*.4))
        for j, (dx, fz) in enumerate(((-spread, .85), (0, 1.0), (spread, .85), (-.1*sg, -back))):
            out.append(T(f"toe{n}{j}", [(X, r*1.25, z, r*.9), (X+dx*toe*.6, r*1.05, z+fz*toe*.6, r*.8), (X+dx*toe, r*.55, z+fz*toe, r*.55)], c, r*.4))
    return out
def W_(n, a, b, w, th, c, sg, ny=.25, blend=0, long=1.12):
    return M(n, (sg*a[0], a[1], a[2]), (sg*b[0], b[1], b[2]), th, w, c, blend, long=long, nrm=(sg, ny, 0))


@piece("hen")
def hen():
    # brown laying hen 43 cm to the comb (design dm): deep round body, upright fan tail, small red comb and wattles, yellow legs
    C, D, LT, NK, RED, YL, TL = "#b85c24", "#8a401a", "#cf7a34", "#c66a20", "#d8302a", "#eeb234", "#4c2a1e"
    core = [B("body", (0, 1.95, -.15), (1.95, 1.85, 2.60), C, rotate=[-12, 0, 0]), B("chest", (0, 2.02, .55), (1.62, 1.78, 1.55), C, .35),
            T("neck", [(0, 2.35, .75, .62), (0, 3.05, 1.18, .37), (0, 3.45, 1.32, .30)], NK, .3), T("rump", [(0, 2.20, -.90, .66), (0, 2.75, -1.55, .35)], C, .35), B("belly", (0, 1.50, -.45), (1.55, 1.30, 1.80), LT, .3)]
    hc = A([0, 3.62, 1.38])
    head = [B("head", hc, (.66, .66, .76), NK, .1)]
    hackle = [W_(f"hackle{i}", a, b, .30, .12, NK if i % 2 else LT, sg, .5) for sg in (1, -1) for i, (a, b) in enumerate((((.28, 3.10, 1.20), (.62, 2.25, 1.00)), ((.26, 3.05, .98), (.60, 2.35, .40))))]
    wings = []
    for sg in (1, -1):
        wings += [W_(f"wing{sg}", (.90, 2.45, .50), (.93, 1.90, -.95), 1.05, .34, LT, sg, .2), W_(f"wing2{sg}", (.95, 2.12, -.10), (.70, 1.98, -1.55), .55, .24, C, sg, .3), W_(f"wingtip{sg}", (.78, 2.02, -.75), (.34, 2.20, -1.85), .34, .18, D, sg, .4)]
    tail = [F for F in (M("tail_a", (0, 2.20, -1.15), (0, 3.55, -2.05), .40, .85, D, long=1.15), M("tail_b", (.18, 2.15, -1.30), (.34, 3.15, -2.40), .22, .62, TL, mirror="x", long=1.15),
                        M("tail_c", (.22, 2.00, -1.35), (.46, 2.60, -2.42), .24, .55, D, mirror="x", long=1.15), M("tail_d", (0, 2.45, -1.20), (0, 3.80, -1.70), .22, .48, TL, long=1.1))]
    face = patches("redface", head, [B("f", (.34, 3.62, 1.62), (.40, .48, .52), RED, mirror="x")], RED, .014, blend=0)
    comb = [B(f"comb{i}", (0, y, z), (.17, h, .25), RED, .04) for i, (y, z, h) in enumerate(((3.98, 1.63, .34), (4.08, 1.44, .46), (4.05, 1.23, .42), (3.91, 1.05, .30)))]
    wattle = [B("wattle", (.11, 3.14, 1.66), (.20, .54, .30), RED, .04, mirror="x"), B("lobe", (.30, 3.45, 1.40), (.12, .24, .20), RED, .02, mirror="x")]
    beak = [T("beak", [(0, 3.57, 1.70, .150), (0, 3.53, 1.95, .075), (0, 3.43, 2.08, .020)], YL, .02), T("lower", [(0, 3.43, 1.70, .085), (0, 3.41, 1.92, .025)], "#c9871e", .01)]
    feet = bird_feet(.45, (.20, -.15), 1.35, YL, .105, .62)
    eyes = e.eye(head, hc, 62, 10, .095, "#d9820e", sink=.4, rim="#7a2a16", pr=.6)
    thigh = [B("thigh", (.45, 1.25, -.05), (.62, .85, .72), LT, .2, mirror="x")]
    return done("Brown hen standing: deep round russet body with folded wings, raised fan of dark tail feathers, small red comb and wattles, yellow beak and legs.",
                core+head, [*core, *head, *thigh, *hackle, *wings, *tail, face], hc+[0, .30, 0], .66, k=.099, meat="poultry", mat="feather", name="Feather", eyes=eyes,
                horn=[*beak, grp("feet", feet)], extra=[("Comb", "skin", [*comb, *wattle], .5)], thick=.14, g=.66, aka=["chicken", "laying hen", "brown hen"])


@piece("wild_turkey")
def turkey():
    # wild turkey hen 90 cm high (design: 1 unit = 20 cm): long neck, small bare blue head, big dark round body, barred wing, fan tail held down and back, long legs
    BD, BZ, GN, BK, BAR, TIP, SK, BL, LEG = "#544038", "#8a5a36", "#3e665c", "#342824", "#d8c6aa", "#e0c696", "#d4787a", "#a2b4d4", "#c4807a"
    core = [B("body", (0, 2.10, -.25), (1.80, 1.80, 2.50), BD, rotate=[-18, 0, 0]), B("chest", (0, 2.22, .50), (1.60, 1.78, 1.45), BD, .3), T("rump", [(0, 2.05, -1.10, .60), (0, 1.70, -1.80, .30)], BD, .3),
            T("neck", [(0, 2.70, .85, .55), (0, 3.20, 1.08, .28), (0, 3.60, .98, .20)], BD, .25)]
    bare = [T("nk", [(0, 3.20, 1.08, .26), (0, 3.62, .96, .175), (0, 4.08, 1.12, .155), (0, 4.30, 1.26, .16)], SK)]
    hc = A([0, 4.34, 1.32])
    head = [B("head", hc, (.52, .52, .68), BL, .08)]
    lumps = [B("caruncle", (0, 3.33, 1.30), (.36, .62, .24), "#c62f2c", .08), B("caruncle2", (.12, 3.58, 1.18), (.22, .32, .22), "#c62f2c", .05, mirror="x"),
             T("snood", [(0, 4.55, 1.55, .075), (0, 4.50, 1.76, .055), (0, 4.24, 1.90, .035)], "#c6585a", .02)]
    breast = patches("bronze", core, [B("b", (0, 2.62, .80), (2.4, .34, 1.8), BZ, rotate=[20, 0, 0]), B("b2", (0, 1.98, .95), (2.4, .28, 1.8), BZ, rotate=[20, 0, 0]), B("b3", (0, 2.70, -.45), (2.4, .26, 1.4), BZ, rotate=[-10, 0, 0])], BZ, .014, blend=0)
    sheen = patches("sheen", core, [B("g", (0, 2.30, .75), (2.4, .30, 1.8), GN, rotate=[20, 0, 0]), B("g2", (0, 1.66, .7), (2.4, .24, 1.8), GN, rotate=[14, 0, 0])], GN, .012, blend=0)
    wings, bars = [], []
    for sg in (1, -1):
        wings += [W_(f"wing{sg}", (.80, 2.62, .45), (.88, 2.00, -1.00), 1.05, .34, "#66462f", sg, .2), W_(f"wing2{sg}", (.90, 2.10, -.45), (.56, 1.68, -1.80), .55, .22, BK, sg, .3)]
        for i, (y, z) in enumerate(((2.28, -.40), (2.12, -.68), (1.96, -.96), (1.80, -1.24))):
            bars.append(W_(f"bar{sg}{i}", (1.035-.06*i, y+.22, z+.04), (.99-.06*i, y-.24, z-.16), .11, .08, BAR, sg, .25, long=1.0))
    collar = [W_(f"cape{sg}{i}", (.42-.02*i, y, z), (.72, y-.62, z-.45), .30, .14, BZ if i % 2 else GN, sg, .55) for sg in (1, -1) for i, (y, z) in enumerate(((2.98, .95), (2.95, .50)))]
    fan = []
    for i, (x, y1, z1, col) in enumerate(((0, 1.05, -2.90, BK), (.22, 1.08, -2.84, BZ), (.43, 1.14, -2.70, BK), (.60, 1.24, -2.52, BZ))):
        for sg in ((1, -1) if x else (1,)):
            fan.append(M(f"tail{i}{sg}", (sg*x*.45, 2.10, -1.35), (sg*x, y1, z1), .21+.01*i, .50, col, long=1.04, nrm=(sg*.15, .85, -.4)))
    tips = patches("tailtip", fan, [B("t", (0, .95, -2.95), (2.4, 1.2, .80), TIP)], TIP, .014, blend=0)
    beard = [T("beard", [(0, 2.45, 1.22, .10), (0, 1.95, 1.35, .070), (0, 1.55, 1.34, .030)], BK, .02)]
    beak = [T("beak", [(0, 4.34, 1.58, .105), (0, 4.28, 1.80, .060), (0, 4.19, 1.90, .022)], "#c9b08a", .02)]
    thigh = [B("thigh", (.42, 1.35, -.10), (.55, .90, .68), BD, .2, mirror="x")]
    feet = bird_feet(.44, (.30, -.28), 1.25, LEG, .085, .60, .65, .45)
    eyes = e.eye(head, hc, 64, 8, .075, "#2a1408", sink=.4, rim="#4a5a7a")
    return done("Wild turkey hen standing: dark bronze round body with banded sheen, barred wing, tail feathers held back with pale tips, long bare pink neck, small blue head, red throat and a snood.",
                core+head, [*core, *thigh, *collar, *wings, *bars, *fan, tips, breast, sheen, *beard], hc+[0, .20, 0], .46, k=.20, meat="poultry", mat="feather", name="Feather", eyes=eyes,
                horn=[*beak, grp("feet", feet)], extra=[("Skin_head", "skin", [*bare, *head, *lumps], .55)], thick=.12, setting=("forest", "farm"), aka=["turkey", "turkey hen"])


@piece("silkie_chicken")
def silkie():
    # silkie bantam 36 cm high (design dm): round fluffy white body as broad soft masses, pompom crest, dark face, puff tail, feathered feet
    W, SH, DK, BL = "#f4f1ea", "#e8e3d8", "#555a68", "#3c3e48"
    core = [B("body", (0, 1.60, -.15), (2.05, 1.90, 2.35), W), B("chest", (0, 1.70, .50), (1.60, 1.75, 1.45), W, .35), T("neck", [(0, 2.10, .70, .66), (0, 2.90, .95, .42)], W, .35),
            B("rump", (0, 2.02, -.95), (1.50, 1.45, 1.40), W, .35)]
    hc = A([0, 3.02, 1.02])
    head = [B("head", hc, (.82, .76, .82), W, .15)]
    crest = [B("crest", (0, 3.56, .92), (1.05, .76, 1.02), W, .1), B("crest2", (.32, 3.46, 1.06), (.56, .52, .60), W, .08, mirror="x"), B("crest3", (0, 3.70, 1.12), (.62, .46, .62), W, .1),
             B("muff", (.30, 2.78, 1.20), (.46, .50, .48), W, .1, mirror="x")]
    face = patches("darkface", head, [B("f", (0, 3.02, 1.50), (1.00, .48, .56), DK)], DK, .016, blend=0)
    fluff = []
    for i, (a, b, w, th) in enumerate((((.85, 2.20, .40), (1.00, 1.45, -.55), .95, .45), ((.82, 2.15, -.40), (.80, 1.55, -1.45), .80, .40), ((.62, 1.45, .50), (.72, .80, -.15), .62, .38),
                                       ((.55, 1.35, -.50), (.55, .80, -1.10), .62, .36), ((.40, 2.55, .85), (.66, 1.75, 1.00), .55, .30))):
        for sg in (1, -1):
            fluff.append(W_(f"lock{i}{sg}", a, b, w, th, SH if i % 2 == 0 else W, sg, .1, blend=.1))
    tail = [T(f"plume{i}", [(x, 2.20, -1.15, .46), (x*1.4, y, z, .32), (x*1.7, y1, z1, .08)], W if i % 2 else SH, .18, **(MX if x else {})) for i, (x, y, z, y1, z1) in
            enumerate(((0, 3.00, -1.60, 3.20, -1.90), (.22, 2.75, -1.84, 2.78, -2.22), (.34, 2.30, -1.90, 2.08, -2.18)))]
    legs_ = [T("leg_top", [(.45, 1.00, .10, .34), (.46, .50, .25, .22)], W, .15, mirror="x"), B("shank", (.46, .46, .26), (.52, .66, .52), W, .12, mirror="x")]
    for i, (dx, dz) in enumerate(((.30, .45), (.42, .08), (.30, -.28))):
        legs_.append(T(f"footfluff{i}", [(.48, .40, .26, .22), (.48+dx*.65, .22, .26+dz*.7, .16), (.48+dx*1.2, .085, .26+dz*1.15, .05)], W, .08, mirror="x"))
    toes = []
    for sg in (1, -1):
        for j, (dx, fz) in enumerate(((-.22, .72), (.02, .85), (.28, .66))):
            toes.append(T(f"toe{sg}{j}", [(sg*.46, .30, .28, .13), (sg*(.46+dx*.6), .12, .28+fz*.6, .10), (sg*(.46+dx), .08, .28+fz, .07)], DK, .04))
    beak = [T("beak", [(0, 2.96, 1.40, .150), (0, 2.91, 1.62, .075), (0, 2.82, 1.72, .022)], BL, .02)]
    eyes = e.eye(head, hc, 50, 6, .100, "#120a08", sink=.3, rim="#2c2c34")
    comb = [B("comb", (0, 3.27, 1.40), (.30, .18, .22), "#5a4458", .04)]
    return done("White silkie chicken: a round soft cloud of fluffy white plumage with a pompom crest, dark blue-grey face and beak, puffy tail and feathered feet.",
                core+head, [*core, *head, *crest, *fluff, *tail, *legs_, face], hc+[0, .32, 0], .95, k=.092, meat="poultry", mat="feather", name="Feather", eyes=eyes,
                horn=[*beak, *toes], extra=[("Skin_comb", "skin", comb, .55)], thick=.2, aka=["silkie", "fluffy chicken"])


@piece("robin")
def robin():
    # European robin 14 cm long, 11.5 cm high (design: 1 unit = 4 cm): round, big-headed, thin pointed beak, thin long legs
    OL, DK, OR, GR, WH, LEG = "#947850", "#665034", "#ee761c", "#a4b0b8", "#f3eee4", "#9a6a56"
    core = [B("body", (0, 1.45, -.05), (1.22, 1.20, 1.75), OL, rotate=[-22, 0, 0]), B("chest", (0, 1.55, .32), (1.12, 1.16, 1.08), OL, .22), T("rear", [(0, 1.30, -.55, .38), (0, 1.12, -1.02, .16)], OL, .2)]
    hc = A([0, 2.14, .52])
    head = [B("head", hc, (.90, .86, .94), OL, .24)]
    belly = patches("belly", core, [B("u", (0, .86, .02), (1.6, .80, 1.6), WH, rotate=[-18, 0, 0])], WH, .016, blend=0)
    grey = patches("grey", core+head, [B("g", (0, 1.74, .72), (1.55, 1.62, 1.02), GR, rotate=[-24, 0, 0])], GR, .020, blend=0)
    orange = patches("orange", core+head, [B("o", (0, 1.76, .84), (1.34, 1.40, .96), OR, rotate=[-24, 0, 0]), B("o2", (0, 2.24, .98), (.80, .46, .50), OR)], OR, .030, blend=.05)
    wings = []
    for sg in (1, -1):
        wings += [W_(f"wing{sg}", (.53, 1.82, .12), (.49, 1.28, -.76), .66, .20, "#72603e", sg, .25), W_(f"wing2{sg}", (.48, 1.50, -.30), (.22, 1.18, -1.38), .30, .14, DK, sg, .4),
                  W_(f"feather{sg}", (.60, 1.62, -.20), (.45, 1.28, -.90), .11, .09, "#a68a5c", sg, .2)]
    tail = [M("tail", (0, 1.30, -.80), (0, .98, -1.90), .14, .40, DK, nrm=(0, 1, -.3), long=1.1)]
    beak = [T("beak", [(0, 2.12, .93, .125), (0, 2.09, 1.26, .062), (0, 2.05, 1.52, .020)], "#2e2420", .02)]
    feet = bird_feet(.27, (.34, -.06), 1.02, LEG, .055, .40, .60, .65)
    eyes = e.eye(head, hc, 48, 8, .105, "#150c08", sink=.35, rim="#3a2414", pr=.5)
    return done("European robin standing: round brown bird with an orange face and breast edged in blue-grey, pale belly, thin pointed beak, slim legs and a straight tail.",
                core+head, [*core, *head, belly, grey, orange, *wings, *tail], hc+[0, .38, 0], .90, k=.042, meat="poultry", mat="feather", name="Feather", eyes=eyes,
                horn=[*beak, grp("feet", feet)], thick=.09, setting=("forest", "home"), aka=["redbreast", "robin redbreast"])


@piece("sparrow")
def sparrow():
    # house sparrow cock 15 cm long (design: 1 unit = 4.2 cm): flatter head, thick conical beak, black bib, chestnut and grey head, streaked brown back, notched tail, short legs
    BR, CH, DK, GR, WH, BUFF, BK, LEG = "#a27244", "#a44a22", "#4a3426", "#99908a", "#f2ede2", "#d6c4aa", "#221a18", "#bc806a"
    core = [B("body", (0, 1.28, -.10), (1.18, 1.10, 1.92), BUFF, rotate=[-18, 0, 0]), B("chest", (0, 1.36, .34), (1.08, 1.06, 1.06), BUFF, .22), T("rear", [(0, 1.20, -.70, .36), (0, 1.04, -1.15, .16)], BR, .2)]
    hc = A([0, 1.95, .66])
    head = [B("head", hc, (.86, .78, .96), WH, .22)]
    back = patches("back", core, [B("u", (0, 1.92, -.48), (1.6, 1.05, 2.0), BR, rotate=[-20, 0, 0])], BR, .016, blend=0)
    streak = []
    for sg in (1, -1):
        for i, x in enumerate((.14, .34)):
            streak.append(T(f"str{sg}{i}", [(sg*x, 1.86-.2*x, .10, .050), (sg*(x+.04), 1.68-.2*x, -.45, .060), (sg*x*.8, 1.38, -.98, .030)], DK))
    cap = patches("chestnut", head, [B("c", (0, 2.16, .42), (1.3, .52, .90), CH)], CH, .016, blend=0)
    crown = patches("crown", head, [B("c", (0, 2.34, .76), (.56, .34, .80), GR)], GR, .024, blend=0)
    mask = patches("mask", head, [T("eyeline", [(.34, 2.00, 1.12, .12), (.45, 1.99, .80, .11), (.45, 1.96, .56, .06)], BK, mirror="x"), B("lore", (0, 1.95, 1.14), (.60, .22, .34), BK)], BK, .032, blend=0)
    bib = patches("bib", core+head, [B("b", (0, 1.56, 1.02), (.52, .70, .56), BK)], BK, .030, blend=0)
    wings = []
    for sg in (1, -1):
        wings += [W_(f"wing{sg}", (.52, 1.66, .14), (.48, 1.20, -.80), .68, .20, BR, sg, .25), W_(f"wing2{sg}", (.46, 1.36, -.36), (.18, 1.04, -1.42), .30, .14, DK, sg, .4),
                  W_(f"shoulder{sg}", (.60, 1.66, .06), (.60, 1.48, -.34), .28, .12, CH, sg, .25), W_(f"bar{sg}", (.66, 1.55, -.14), (.60, 1.28, -.30), .10, .09, WH, sg, .2, long=1.05),
                  W_(f"stripe{sg}", (.60, 1.42, -.34), (.46, 1.20, -.95), .09, .09, DK, sg, .2)]
    tail = [M("tail", (.10, 1.20, -.90), (.17, .94, -2.10), .12, .28, DK, nrm=(0, 1, -.25), long=1.08, mirror="x"), M("tail_mid", (0, 1.20, -.90), (0, .98, -1.80), .13, .34, BR, nrm=(0, 1, -.25))]
    beak = [T("beak", [(0, 1.93, 1.07, .175), (0, 1.89, 1.28, .095), (0, 1.83, 1.45, .022)], "#4a4440", .02), T("lower", [(0, 1.78, 1.08, .100), (0, 1.79, 1.30, .030)], "#8a7a6a", .01)]
    feet = bird_feet(.28, (.30, -.08), .88, LEG, .058, .38, .60, .65)
    eyes = e.eye(head, hc, 54, 7, .095, "#1e0e06", sink=.3, rim="#6a4a30", pr=.55)
    return done("House sparrow standing: stocky little bird with a grey crown and chestnut sides, white cheeks, black bib, thick conical beak, streaked brown back with a white wing bar and a notched tail.",
                core+head, [*core, *head, back, *streak, cap, crown, mask, bib, *wings, *tail], hc+[0, .34, 0], .86, k=.040, meat="poultry", mat="feather", name="Feather", eyes=eyes,
                horn=[*beak, grp("feet", feet)], thick=.09, setting=("home", "farm"), aka=["house sparrow", "small bird"])


run(__file__)
