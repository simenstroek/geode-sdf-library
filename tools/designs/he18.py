"""HE18: whole buildings. Tipi, pueblo house; Maori meeting house, storehouse, gateway.  python tools/designs/he18.py [type ...]"""
import json, math, pathlib, random, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from he02 import W, WD, WM, spl, rod, scaled
from he05 import WL, C1, C2, C3, TAG_EYE, coil, ridge, boss
from ma02 import S2, head, disc
TYPES = {"tipi": "native_american/architecture/buildings", "pueblo_house": "native_american/architecture/buildings", "house_meeting": "maori/architecture/buildings",
         "storehouse_pataka": "maori/architecture/buildings", "gateway_carved": "maori/architecture/gates"}
def tags(is_, aka, mount, layers, **k): return {"schema": 1, "is": is_, "aka": aka, "mount": mount, "layers": layers, **k}
def oval(n, x, y, a, b, c, d=.9, rot=0, **k):
    """Elliptical plate, full axes a, b, facing +z."""
    s = S("cylinder", n, [0, 0, 0], [a, d, b], c, axis="z")
    return grp(n, [s], at=[x, y, 0], rotate=[0, 0, rot], **k) if rot else {**s, "at": [x, y, 0], **k}
def bar(n, x, y, w, h, c, rot=0, d=.9, **k): return box(n, [x, y, 0], [w, h, d], c, rotate=[0, 0, rot], **k)
def rx(a):
    s, c = math.sin(math.radians(a)), math.cos(math.radians(a)); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def ry(a):
    s, c = math.sin(math.radians(a)), math.cos(math.radians(a)); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


# ---------------------------------------------------------------- tipi
HIDE, HIDE2, HIDED, PRED, PDARK, PCREAM, PBLUE = "#d6bd8e", "#c4a672", "#8b6b42", "#a33d2a", "#33261f", "#efe5c9", "#3b7f8c"
POLE, POLE2 = "#8a5a36", "#a5764a"
def tipi():
    H, R0, N = 5.10, 2.30, 14; al = math.degrees(math.atan2(R0, H)); half = 180/N; YT = 4.62; TW = .15
    rad_at = lambda y: R0*(1-y/H)-.07*math.sin(math.pi*min(1, max(0, y/YT)))
    ys = [-.35+(YT+.35)*i/11 for i in range(12)]
    def body(d, c, n="cover", **k):
        """The cover grown by d: a slightly sunk cone, and the ridges the poles push up in it."""
        q = lambda y: R0*(1-y/H)
        return grp(n, [lathe("cone", [0, 0, 0], [[round(rad_at(y)+d, 4), round(y, 4)] for y in ys], c),
                       grp("ridges", [grp("ridge", [rod("pole_ridge", [0, -.35, q(-.35)-q(0)], [TW*(YT-.04)/H, YT-.04, q(YT-.04)-q(0)], .058+d, c)], repeat=rad(N, R0-.030))], rotate=[0, half, 0], blend=.11)], **k)
    face = lambda yaw, kids, n="face", **k: grp(n, [grp("lean", kids, at=[0, 0, R0], rotate=[-al, 0, 0])], rotate=[0, yaw, 0], **k)
    # ---- cover
    inner = lathe("inside", [0, 0, 0], [[round(rad_at(y)-.075, 4), round(y, 4)] for y in ys[:-1]]+[[.17, YT+.1]], HIDED, mode="sub")
    dy, dw, dh = 1.02, .84, 1.44
    seams = [box("seam_low", [0, 1.62+5, 0], [20, 10, 20], HIDED, mode="seam", blend=.028, rotate=[2.5, 0, 1.5]), box("seam_high", [0, 2.95+5, 0], [20, 10, 20], HIDED, mode="seam", blend=.028, rotate=[-2, 0, -2])]
    for i, (a, y, h) in enumerate([(38, .85, 1.5), (96, 2.28, 1.3), (150, .85, 1.5), (214, 2.28, 1.3), (268, .85, 1.5), (322, 2.28, 1.3)]):
        seams.append(face(a, [box("s", [2, y*1.09, 0], [4, h*1.12, 1.6], HIDED)], f"seam{i}", mode="seam", blend=.026))
    folds = [face(a, [rod("f", [x, y0, .05], [x*.6, y1, .02], .05, HIDE)], f"fold{i}", mode="sub", blend=.09) for i, (a, x, y0, y1) in enumerate([(27, .10, .2, 1.5), (78, -.08, .1, 2.3), (130, .06, .2, 1.7), (205, .05, .1, 2.2), (283, -.07, .2, 1.8), (334, -.10, .2, 1.6)])]
    vent = face(0, [box("gap", [0, 4.55, 0], [.52, 2.0, 1.0], HIDED), box("vside", [.26+.5, 4.0, 0], [1, 3, 1.4], HIDED, rotate=[0, 0, -15], mode="sub", mirror="x")], "vent", mode="sub")
    door_cut = face(0, [S("cylinder", "door_hole", [0, dy, 0], [dw, .9, dh], HIDED, axis="z")], "door", mode="sub")
    cover = grp("Cover", [body(0, HIDE), *folds, inner, vent, *seams, door_cut])
    # hem round the door, overlap strip, flap thrown aside
    hem = face(0, [grp("hem", [S("cylinder", "o", [0, dy, .0], [dw+.16, .13, dh+.16], HIDE2, axis="z", round=.4), S("cylinder", "i", [0, dy, .0], [dw-.02, .5, dh-.02], HIDED, axis="z", mode="sub")]),
                   box("overlap", [.05, 2.68, .0], [.27, 1.86, .10], HIDE2, round=.3)], "Front")
    flap = face(21.5, [grp("flap", [S("cylinder", "leaf", [0, .98, .035], [.62, .10, 1.50], HIDE2, axis="z", round=.6), S("cylinder", "dish", [.02, .98, .115], [.44, .10, 1.22], HIDE2, axis="z", mode="sub", blend=.04)], rotate=[0, 0, 5])], "Door_flap")
    # smoke flaps
    fa, fy, fz = 30, 3.55, .02
    fl = grp("smoke_flap", [grp("leaf", [box("cut", [.43, .72, 0], [.86, 1.62, 1.2], HIDE, round=.10), box("slant", [1.02, .06, 0], [1.0, 3, 2], HIDE, rotate=[0, 0, -33], mode="sub", blend=.12),
                            grp("curve", [cyl("o", [.40, .7, -.92], 1.0, 3, HIDE), cyl("i", [.40, .7, -.92], .915, 3.2, HIDE2, mode="sub")], mode="intersect")]),
                            rod("fold", [.10, .0, .12], [.44, 1.7, .16], .06, HIDE2, mode="sub", blend=.07), rod("hem", [.10, 1.46, .02], [.72, 1.46, .02], .055, HIDE2, blend=.03)], at=[.05, fy, fz], rotate=[0, -fa, -9])
    flaps = grp("Smoke_flaps", [face(0, [fl])], mirror="x")
    p = np.array([.74, 1.40, -.02]); Rz = lambda a: rx(0) if not a else np.array([[math.cos(math.radians(a)), -math.sin(math.radians(a)), 0], [math.sin(math.radians(a)), math.cos(math.radians(a)), 0], [0, 0, 1]])
    corner = np.array([0, 0, R0])+rx(-al)@(np.array([.05, fy, fz])+Rz(-9)@ry(-fa)@p)
    # ---- paint
    rnd = lambda n, kids, y: grp(n, kids, at=[0, y, 0])
    band = lambda n, y0, y1, c: box(n, [0, (y0+y1)/2, 0], [9, y1-y0, 9], c)
    def beast(c):
        return [oval("hump", .10, .10, .62, .60, c), oval("rump", -.30, .0, .56, .42, c), oval("belly", -.05, -.06, .80, .34, c), oval("head", .47, -.10, .28, .36, c, rot=22), oval("beard", .46, -.30, .10, .18, c),
                oval("horn", .56, .08, .06, .20, c, rot=-25), *[bar(f"leg{i}", x, -.36, .085, .32, c, r) for i, (x, r) in enumerate([(-.44, -8), (-.30, 7), (.12, -7), (.26, 8)])], bar("tail", -.60, .10, .05, .32, c, 40)]
    def horse(c):
        return [oval("barrel", 0, 0, .72, .30, c), oval("rump", -.26, .03, .32, .34, c), oval("chest", .24, .03, .28, .32, c), bar("neck", .40, .24, .16, .44, c, -32), oval("head", .60, .38, .34, .15, c, rot=-32), bar("ear", .50, .50, .05, .12, c, -10),
                *[bar(f"leg{i}", x, -.32, .07, .46, c, r) for i, (x, r) in enumerate([(-.40, -22), (-.25, 14), (.20, -18), (.40, 26)])], bar("tail", -.52, .02, .08, .42, c, -28)]
    skin = lambda n, d, c, kids: grp(n, [*kids, body(d, c, "clip", mode="intersect")])
    around = lambda n, y, kids, m=N, off=0: grp(n, [grp("one", [grp("lean", kids, rotate=[-al, 0, 0])], at=[0, y, 0], repeat=rad(m, rad_at(y)))], rotate=[0, off, 0])
    red = skin("Paint_red", .013, PRED, [band("low", -.4, .50, PRED), around("peaks", .50, [bar("peak", 0, 0, .46, .46, PRED, 45, .5)]), band("line", 3.36, 3.46, PRED),
                                         grp("horses", [face(124, [grp("horse", horse(PRED), at=[0, 2.02, 0])])], mirror="x"), face(180, [oval("sun", 0, 2.55, .80, .80, PRED)])])
    dark = skin("Paint_dark", .015, PDARK, [band("top", 3.60, 5, PDARK), grp("herd", [face(57, [grp("buffalo", beast(PDARK), at=[0, 1.98, 0])])], mirror="x")])
    cream = skin("Paint_cream", .024, PCREAM, [around("stars_low", .24, [oval("star", 0, 0, .20, .20, PCREAM, .4)], 28, half/2), around("stars_top", 3.92, [oval("star", 0, 0, .13, .13, PCREAM, .3)], N, 0), face(180, [oval("sun_mid", 0, 2.55, .46, .46, PCREAM)])])
    cuts = [vent, door_cut, inner]
    paint = grp("Paint", [red, dark, cream, *cuts])
    tilt = lambda n, kids: grp(n, [grp("Lean", kids, rotate=[-4, 0, 0]), box("ground", [0, -2, 0], [12, 4, 12], HIDED, mode="sub")])
    peg_tabs = grp("tabs", [grp("tab", [box("tab", [0, .10, .02], [.10, .24, .08], HIDE2, round=.8, rotate=[-20, 0, 0])], repeat=rad(N, R0+.0))])
    leather = tilt("Hide", [cover, paint, hem, flap, flaps, peg_tabs])
    # ---- wood
    rn = random.Random(4); poles = []
    for i in range(N):
        a = math.radians(half+360/N*i); b = np.array([math.sin(a), 0, math.cos(a)]); t = np.array([math.cos(a), 0, -math.sin(a)])
        lo = b*(R0-.075+.135)-t*TW*.3/H-np.array([0, .30, 0]); mid = t*TW-b*.055+np.array([0, H, 0]); k = (6.25+rn.uniform(-.28, .22)-mid[1])/(mid[1]-lo[1])
        poles.append(rod(f"pole{i}", lo, mid+(mid-lo)*k, .046, POLE if i % 3 else POLE2, round=.4))
    c1 = np.array(corner); foot = np.array([2.25, -.3, -1.75]); e = c1+(c1-foot)/np.linalg.norm(c1-foot)*.32
    ear = rod("flap_pole", foot, e, .042, POLE2, round=.4, mirror="x")
    pins = face(0, [box("pin", [.05, 2.68, .075], [.46, .062, .062], POLE2, round=.6, repeat=lin(1, 8, 1, 0, .215, 0))], "Pins")
    stick = face(21.5, [grp("stick", [rod("cross_stick", [-.36, 1.02, .10], [.36, 1.08, .10], .032, POLE, round=.6)], rotate=[0, 0, 5])], "Stick")
    pegs = grp("Pegs", [grp("peg", [rod("peg", [0, -.25, -.03], [0, .27, .12], .034, POLE, round=.4)], repeat=rad(N, R0+.03))])
    wood = tilt("Poles", [*poles, ear, pins, stick, pegs])
    rope = tilt("Ties", [grp("lash", [cyl(f"turn{i}", [0, H-.16+.085*i, 0], .215-.012*abs(i-1.5), .10, "#b0905c", round=.7) for i in range(4)])])
    about = ("Mass: a tall cone of hide leaning back a little, faceted by the ridges the poles push up in it. Cut: hollow inside, oval doorway, V-shaped smoke opening, stitched panel seams, soft folds between the poles. Repeats: pole ridges, pegs, stars, peaks round the cone. "
             "Added: 14 real poles crossing over the top, two curved smoke flaps with their own outside poles, overlap strip with lacing pins, door flap thrown aside on its stick. Paint: one group per colour clipped by a grown copy of the cover. Mirror x for herd, horses, smoke flaps; the door flap is one-sided.")
    top = rx(-4)@np.array([0, H-.1, 0])
    tg = tags("tipi", ["teepee", "tent", "hide tent", "plains lodge", "painted tent"], "ground", {"Leather": {"material": "leather", "finish": ["painted"]}, "Wood": {"material": "pine"}, "Rope": {"material": "rope"}},
              setting=["camp"], sockets={"smoke": {"for": "smoke", "at": [0, round(float(top[1])-.25, 3), round(float(top[2])+.12, 3)], "size": .3}})
    return about, tg, [L("Leather", [leather], .85), L("Wood", [wood], .75), L("Rope", [rope], .9)]


# ---------------------------------------------------------------- pueblo
AD, AD2, ADR, ADD = "#c0946a", "#b3875c", "#a87e57", "#38281d"
LOG, LOGD, LOGL = "#7d5636", "#553722", "#96704a"
def pueblo_house():
    rn = random.Random(7)
    def storey(n, x, z, w, d, y0, y1, bulges=(), dips=(), knobs=(1, 1, 1, 1), lip=.27, depth=.26, **k):
        """A battered adobe block with a sunk roof inside its parapet; corners thickened, walls bulging, parapet worn in dips."""
        h = y1-y0; b = [box("walls", [x, (y0+y1)/2, z], [w, h, d], AD, round=.20, cone=.05)]
        for i, (sx, sz) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1))):
            if knobs[i]: b.append(ball(f"corner{i}", [x+sx*(w/2-.27), y1-.17+rn.uniform(-.03, .05), z+sz*(d/2-.27)], [.66, .48+.10*rn.random(), .66], AD, blend=.20))
        for i, (bx, by, bz, sx, sy, sz) in enumerate(bulges): b.append(ball(f"bulge{i}", [bx, by, bz], [sx, sy, sz], AD, blend=.22))
        b.append(box("roof", [x, y1-depth+1, z], [w-2*lip-.1, 2, d-2*lip-.1], ADR, round=.10, mode="sub", blend=.07))
        for i, (dx, dz, dw) in enumerate(dips): b.append(ball(f"dip{i}", [dx, y1+.10, dz], [dw, .42, dw], AD, mode="sub", blend=.10))
        return grp(n, b, **k)
    Y1, Y2, Y3 = 2.50, 4.62, 6.45
    s1 = storey("Storey1", 0, 0, 6.8, 5.2, -.4, Y1, [(-2.0, .5, 2.42, 2.6, 1.5, .7), (3.22, .8, .9, .7, 2.0, 2.6), (3.25, .3, -1.7, .7, 1.4, 1.6), (.2, .1, 2.45, 2.2, .9, .75), (-3.2, .7, -.4, .75, 1.9, 3.0), (.4, .6, -2.42, 4.2, 1.7, .7)],
                 [(-.9, 2.45, 1.5), (3.3, -.6, 1.6), (-3.3, .8, 1.7)])
    wing = storey("Wing", 2.15, 2.75, 2.5, 1.5, -.4, 1.98, [(2.3, .4, 3.36, 1.9, 1.3, .55)], [(1.9, 3.4, 1.0)], (1, 1, 0, 0), .24, .20, blend=.10)
    s2 = storey("Storey2", -.75, -.72, 5.0, 3.5, 2.0, Y2, [(-1.9, 2.9, .88, 2.2, 1.6, .6), (1.60, 3.2, -.9, .6, 1.8, 2.0), (-3.1, 3.1, -.8, .6, 1.9, 2.0)], [(.6, .95, 1.2), (1.7, -1.3, 1.2)], blend=.12)
    s2b = storey("Room2", 2.25, -1.35, 1.7, 2.2, 2.0, 3.72, [(3.0, 2.8, -1.3, .4, 1.3, 1.2)], [(3.0, -.9, .8)], (1, 0, 1, 0), .24, .20, blend=.10)
    s3 = storey("Storey3", -1.45, -1.20, 2.9, 2.3, 4.2, Y3, [(-1.7, 5.0, -.12, 1.7, 1.4, .45), (-.08, 5.2, -1.1, .45, 1.5, 1.4)], [(-1.2, -.06, 1.0)], blend=.12)
    chim = grp("Chimney", [box("stack", [2.45, 3.95, -2.0], [.56, 1.5, .56], AD, round=.35, cone=.15), box("flue", [2.45, 4.6, -2.0], [.26, 1.0, .26], ADD, round=.3, mode="sub")], blend=.10)
    banco = box("bench", [-2.55, .10, 2.80], [1.5, .74, .62], AD2, round=.45, blend=.08)
    step = box("door_step", [.05, .02, 2.78], [1.35, .28, .62], AD2, round=.4, blend=.05)
    # openings: sunk, their edges soft
    holes, wood = [], []
    def window(n, x, y, face, w=.52, h=.62, axis="z", s=1):
        """face: the wall's coordinate; the hole is .42 deep."""
        at = (lambda u, v, o: [x+u, y+v, face+s*o]) if axis == "z" else (lambda u, v, o: [face+s*o, y+v, x+u])
        sz = (lambda a, b, d: [a, b, d]) if axis == "z" else (lambda a, b, d: [d, b, a])
        holes.append(box(n, at(0, h/2, 0), sz(w, h, .84), ADD, round=.12, mode="sub", blend=.03))
        wood.extend([box(n+"_lintel", at(.02, h+.06, -.20), sz(w+.42, .15, .42), LOG, round=.25), box(n+"_sill", at(0, .0, -.20), sz(w+.12, .09, .38), LOGL, round=.25),
                     box(n+"_bar", at(0, h/2, -.29), sz(.075, h+.06, .075), LOGL, round=.4), box(n+"_rail", at(0, h/2, -.29), sz(w+.06, .07, .06), LOGL, round=.3)])
    window("win_a", -2.55, 1.02, 2.66); window("win_wing", 2.2, .82, 3.56, .56, .58); window("win_b", -2.45, 3.10, 1.10); window("win_c", -1.95, 5.12, .06, .46, .56)
    window("win_side1", .55, 1.05, 3.45, axis="x"); window("win_side2", -1.35, 2.72, 3.20, .46, .5, axis="x"); window("win_side3", -1.15, 5.15, .11, .44, .52, axis="x")
    window("win_back1", 1.5, 1.1, -2.65, s=-1); window("win_back2", -1.6, 3.05, -2.50, s=-1); window("win_left", .5, 1.1, -3.45, axis="x", s=-1)
    dz = 2.68
    holes += [grp("door1", [box("hole", [.05, .98, dz], [.98, 1.84, 1.1], ADD, round=.10)], mode="sub", blend=.03),
              grp("door2", [box("stem", [-.40, 2.95, 1.05], [.60, 1.3, .9], ADD, round=.10), box("bar", [-.40, 3.62, 1.05], [1.02, .72, .9], ADD, round=.10)], mode="sub", blend=.03)]
    wood += [box("door1_lintel", [.07, 1.98, dz-.18], [1.62, .20, .50], LOG, round=.25), box("door1_jamb", [.53, .98, dz-.36], [.13, 1.86, .16], LOGL, round=.2), box("door1_jamb2", [-.43, .98, dz-.36], [.13, 1.86, .16], LOGL, round=.2),
             box("door2_lintel", [-.38, 4.03, .90], [1.42, .16, .44], LOG, round=.25)]
    base = box("ground", [0, -2, 0], [20, 4, 20], AD, mode="sub")
    adobe = [grp("House", [s1, wing, s2, s2b, s3, chim, banco, step, *holes, base])]
    # vigas: two rows interleaved, so that the ends are uneven
    def vigas(n, x, y, z, count, pitch, r=.092, out=.36, axis="z", s=1):
        c = [LOG, LOGL]
        for j, (o, m) in enumerate([((count+1)//2, 0), (count//2, 1)]):
            off = (-(count-1)/2+m+(o-1))*pitch; ln = 1.0+(out-.11*j)*2
            p = [x+off, y-.035*j, z] if axis == "z" else [x, y-.035*j, z+off]
            wood.append(S("cylinder", f"{n}{j}", p, [2*r-.02*j, ln, 2*r-.02*j], c[j], axis=axis, round=.12, repeat=lin(o, 1, 1, 2*pitch, 0, 0) if axis == "z" else lin(1, 1, o, 0, 0, 2*pitch)))
    vigas("viga1_", -1.15, 2.02, 2.14, 6, .82); vigas("viga_wing", 2.15, 1.58, 3.0, 4, .52, .075, .33); vigas("viga2_", -.75, 4.16, .52, 7, .66); vigas("viga3_", -1.45, 6.02, -.54, 5, .52, .08, .32)
    vigas("viga1b", -.0, 2.02, -2.14, 8, .80); vigas("viga2b", -.75, 4.16, -1.96, 7, .66); vigas("viga_r2", 2.55, 3.30, -1.35, 3, .58, .075, .38, axis="x")
    wood += [grp("spout", [cyl("log", [0, 0, 0], .11, 1.0, LOGL, axis="z", round=.1), box("trough", [0, .09, 0], [.12, .16, 1.2], LOGD, mode="sub")], at=[-2.95, 2.30, 2.62], rotate=[6, 0, 0]),
             grp("spout_side", [cyl("log", [0, 0, 0], .11, 1.0, LOGL, axis="x", round=.1), box("trough", [0, .09, 0], [1.2, .16, .12], LOGD, mode="sub")], at=[3.36, 2.30, 1.7], rotate=[0, 0, -6])]
    def ladder(n, x, y0, z0, y1, z1, over, w=.56, c=LOGL, lean=0):
        """Rails from (y0, z0) to the parapet at (y1, z1) and `over` past it; rungs lashed on the front."""
        ln = math.hypot(y1-y0, z0-z1); a = math.degrees(math.atan2(z0-z1, y1-y0)); m = int((ln+.2)/.33)
        rails = [rod("rail", [w/2+.03, -.05, 0], [w/2-.03, ln+over, 0], .060, c, round=.5), rod("rail2", [-w/2-.03, -.05, 0], [-w/2+.05, ln+over*.72, 0], .060, c, round=.5)]
        rung = S("cylinder", "rung", [0, .32+(m-1)*.165, .045], [.075, w+.26, .075], LOG, axis="x", round=.4, repeat=lin(1, m, 1, 0, .33, 0))
        return grp(n, [*rails, rung], at=[x, y0, z0], rotate=[-a, 0, lean])
    wood += [ladder("Ladder1", -1.42, .06, 3.62, 2.56, 2.72, 1.15), ladder("Ladder2", .95, 2.22, 1.92, 4.66, 1.10, 1.0, lean=-2), ladder("Ladder3", -.52, 4.34, .60, 6.48, .02, .85, .50, lean=2)]
    wood += [grp("Hatch", [box("frame", [0, 0, 0], [1.0, .16, .9], LOG, round=.2), box("hole", [0, .06, 0], [.66, .2, .56], ADD, mode="sub")], at=[2.35, 2.30, 1.05])]
    # blanket over the parapet, jars
    def drop(n, w, c, d=0, x=0): return grp(n, [box("top", [x, 0, 0], [w, .07+d, .46], c, round=.5), box("fall", [x, -.42, .205], [w, .92, .07+d], c, round=.3, rotate=[3, 0, 0])])
    cloth = [grp("Blanket", [drop("wool", .98, "#a63a2b")]+[grp(f"stripe{i}", [drop("s", w, c, .028, x)]) for i, (x, w, c) in enumerate([(-.36, .09, "#2b2b2b"), (.36, .09, "#2b2b2b"), (-.24, .07, "#e2d6b8"), (.24, .07, "#e2d6b8"), (0, .22, "#2f7f86")])], at=[-1.95, 4.64, .86], rotate=[0, 0, -1])]
    jar = lambda n, x, y, z, f, c, b: grp(n, scaled([lathe("pot", [0, .25, 0], [[.10, -.25], [.17, -.20], [.255, -.07], [.27, .03], [.22, .13], [.13, .19], [.12, .23], [.16, .27]], c), cyl("mouth", [0, .50, 0], .105, .16, ADD, mode="sub"),
                                                       grp("band", [box("b", [0, .27, 0], [1, .055, 1], b), lathe("clip", [0, .25, 0], [[.115, -.25], [.185, -.20], [.268, -.07], [.283, .03], [.233, .13], [.143, .19]], b, mode="intersect")])], f), at=[x, y, z])
    pots = [jar("Jar1", .55, 2.22, 2.02, 1.15, "#a95f3c", "#2e2f31"), jar("Jar2", -.22, 2.22, 2.10, .85, "#d8c7a0", "#8a3a28"), jar("Jar3", 1.0, 4.34, -.1, 1.0, "#a95f3c", "#e2d6b8"), jar("Jar4", 1.0, 0, 3.05, 1.2, "#a95f3c", "#2e2f31")]
    pots.append(grp("Chimney_pot", [cyl("pot", [2.45, 4.72, -2.0], .20, .42, "#a95f3c", round=.2), cyl("bore", [2.45, 4.8, -2.0], .12, .8, ADD, mode="sub")]))
    about = ("Mass: battered adobe blocks set back three storeys high, with a front wing and a side room, each a rounded box with thickened corners and bulging walls blended in. Cut: roofs sunk behind worn parapets, soft-edged windows, a door, a T-shaped upper door, flue. "
             "Repeats: rows of viga ends (two interleaved per row, uneven), rungs. Added: log lintels, sills and bars, three ladders, spouts, hatch, bench, blanket, jars. Not symmetric: rooms were added as needed.")
    tg = tags("house", ["pueblo", "adobe house", "stepped adobe building", "mud brick house", "cliff dwelling"], "ground", {"Adobe": {"material": "adobe", "hollow": True, "condition": ["weathered"]}, "Wood": {"material": "log"}, "Wool": {"material": "wool"}, "Terracotta": {"material": "terracotta", "finish": ["painted"], "hollow": True}},
              setting=["town"], sockets={"smoke": {"for": "smoke", "at": [2.45, 4.93, -2.0], "size": .24}})
    return about, tg, [L("Adobe", adobe, .95), L("Wood", wood, .8), L("Wool", cloth, .95), L("Terracotta", pots, .7)]


# ---------------------------------------------------------------- Maori building parts
THA, THD, REED, REEDD, KRED, KCREAM, KBLACK = "#cba968", "#8f7240", "#b8965a", "#7d6136", "#9c3526", "#eadfc2", "#2a2220"
CARVED = {"material": "lumber", "finish": ["carved"]}
def small_face(n, f, at):
    """A carved face for frames and posts, unit height, unit about .85 wide, flat back at z 0: brow, sunk eyes, nose, open mouth with tongue. (wood, shell)"""
    w = [ball("dome", [0, .50, 0], [.88, 1.10, .50], W), ball("socket", [.20, .56, .25], [.28, .20, .22], WD, mode="sub", mirror="x"), ball("mouth", [0, .24, .24], [.60, .22, .26], WD, mode="sub"),
         spl("brow", [(0, .58, .27, .055), (.13, .70, .25, .065), (.29, .74, .18, .06), (.42, .62, .08, .045)], WL, mirror="x"), spl("lip", [(0, .345, .25, .04), (.15, .37, .23, .04), (.31, .27, .15, .04), (.25, .13, .16, .035)], WL, mirror="x"),
         ball("nose", [0, .46, .25], [.24, .27, .22], WL), ball("tongue", [0, .08, .22], [.21, .46, .15], WL), box("back", [0, .4, .5], [2, 3, 1], W, mode="intersect")]
    e = [cyl("ring", [.20, .55, .165], .088, .10, C2, axis="z", round=.3, mirror="x"), cyl("pupil", [.20, .55, .185], .042, .11, "#16262c", axis="z", round=.3, mirror="x")]
    return grp(n, scaled(w, f), at=at), grp(n+"_eyes", scaled(e, f), at=at)
def post_v(n, x, y0, y1, w, d, z, tiers=1, top=0, line=True, bold=.085, **k):
    """Carved upright: a sunk field with S strands of double spirals, `tiers` of them, `top` left plain for a head."""
    r = w*.33; t = w*bold; h = y1-y0; f0, f1 = y0+.06, y1-.06-top; zf = d/2-.035; th = (f1-f0)/tiers; rel = []
    for i in range(tiers):
        a, b = f0+th*(i+.5)+th*.5-r-.05, f0+th*i+r+.05; q = 1 if (i % 2) else -1; ym = (a+b)/2; zz = zf+.006
        if a-b < 1.5*r: rel += ridge(f"s{i}", coil(0, ym, r*1.05, r*.1, 1.8, 90, -1, t, t*.6, zz), zz); continue
        rel += S2(f"s{i}", 0, a, 0, b, r, t, zz, hand=q, a0=180 if q < 0 else 0, notch=a-b > 2.6*r, line=line, mid=[(q*r*.8, a-(a-b)*.30, zz, t*1.1), (0, ym, zz, t*1.2), (-q*r*.8, b+(a-b)*.30, zz, t*1.1)] if a-b > 2.6*r else None)
        if a-b > 2.6*r: rel += [boss(f"k{i}", -q*w*.26, ym+w*.13, zf, w*.085, .07), boss(f"l{i}", q*w*.26, ym-w*.13, zf, w*.085, .07)]
    return grp(n, [box("post", [0, (y0+y1)/2, 0], [w, h, d], W, round=.04), box("field", [0, (f0+f1)/2, d/2], [w-.09, f1-f0, .07], WM, mode="sub"), *rel], at=[x, 0, z], **k)
def beam_h(n, y, half, h, d, z, xs, mid=0, x=0, c=W, line=True):
    """Carved beam, mirror x: S strands lying along it, one per pair in xs, `mid` half width left plain for a face."""
    r = h*.31; t = h*.085; zf = d/2-.03; rel = []
    for i, (a, b) in enumerate(xs):
        rel += S2(f"s{i}", a, y, b, y, r, t, zf+.006, hand=1, a0=90, notch=b-a > 2.3*r, line=line)
    return grp(n, [box("beam", [0, y, 0], [2*half, h, d], c, round=.04), box("field", [(mid+half-.05)/2, y, d/2], [half-.05-mid, h-.08, .06], WM, mode="sub", mirror="x"),
                   grp("relief", rel, mirror="x")], at=[x, 0, z])
def maihi(n, apex, z, A, Ln, BW, D, pairs, fingers=.62):
    """Bargeboards from the apex down; their ends cut into fingers (raparapa). pairs: spiral centres along the board."""
    ym = -BW/2; r = BW*.33; t = BW*.088; zf = D/2-.035; rel = []; x1 = Ln-fingers
    for i, (a, b) in enumerate(pairs): rel += S2(f"s{i}", a, ym, b, ym, r, t, zf+.006, hand=1, a0=90, notch=i == 1)
    rel += [boss(f"k{i}", (pairs[i][1]+pairs[i+1][0])/2, ym+q*BW*.27, zf, BW*.085, .07) for i in range(len(pairs)-1) for q in (1, -1)]
    slots = [box("slot", [x1+.10+.5, ym, 0], [1.0, BW*.075, 2], WD, mode="sub", repeat=lin(1, 4, 1, 0, BW*.205, 0)), box("knuckle", [x1+.04, ym, D/2], [.035, 2, .05], WD, mode="sub"), box("knuckle2", [x1+fingers*.55, ym, D/2], [.03, 2, .05], WD, mode="sub"),
             box("ends", [Ln+.42, ym, 0], [.8, 3, 2], W, mode="sub", rotate=[0, 0, 14])]
    slots[0] = grp("slots", [{k: v for k, v in slots[0].items() if k != "mode"}], mode="sub")
    b = grp("board", [box("plank", [(Ln-.3)/2, ym, 0], [Ln+.3, BW, D], W, round=.03), box("field", [x1/2, ym, D/2], [x1-.02, BW-.10, .07], WM, mode="sub"), *slots, *rel], rotate=[0, 0, -A])
    return grp(n, [b, box("half", [5, 0, 0], [10, 20, 4], W, mode="intersect")], at=[0, apex, z], mirror="x")
def under(A, apex, c): return grp("under_roof", [box("half", [0, -5, 0], [20, 10, 30], c)], at=[0, apex, 0], rotate=[0, 0, -A], mode="intersect")
def thatch(n, apex, A, run, z0, z1, th, m, ridge=.20):
    """Two slopes of layered thatch: each course lifts at its lower edge; combed lines, ragged eave; rolled ridge."""
    zc, lz = (z0+z1)/2, z1-z0; st = run/m; rn = random.Random(3)
    k = [box("bed", [run/2, th*.32, zc], [run-.06, th*.64, lz-.05], THD)]
    k += [box(f"course{i}", [st*(i+.5)+.04, th*.52+rn.uniform(-.012, .012), zc], [st+.16, th*.86, lz-rn.uniform(0, .05)], THA if i % 2 else "#c4a05e", rotate=[0, 0, 5.5], round=.22) for i in range(m)]
    k += [grp("comb", [box("line", [run/2, th*1.5, 0], [run*1.3, th*2, .155], THD, repeat=lin(1, 1, int(lz/.31)+1, 0, 0, .31))], at=[0, 0, zc], mode="seam", blend=.026, chamfer=True),
          grp("comb2", [box("line", [run/2, th*1.5, 0], [run*1.3, th*2, .235], THD, repeat=lin(1, 1, int(lz/.47)+1, 0, 0, .47))], at=[0, 0, zc+.06], rotate=[0, 1.6, 0], mode="seam", blend=.022, chamfer=True),
          grp("ragged2", [box("bite", [run+.10, th*.4, 0], [.17, 1, .12], THD, rotate=[0, 24, 0])], at=[0, 0, zc+.2], repeat=lin(1, 1, 8, 0, 0, lz/8.3), mode="sub"),
          grp("ragged", [box("bite", [run+.11, th*.5, 0], [.16, 1, .20], THD, rotate=[0, -20, 0])], at=[0, 0, zc-.1], repeat=lin(1, 1, 5, 0, 0, lz/5), mode="sub")]
    slope = grp("Slope", [grp("turned", k, rotate=[0, 0, -A])], at=[0, apex, 0], mirror="x")
    top = apex+th*.9
    roll = [cyl("ridge", [0, top+.02, zc], ridge, lz, THA, axis="z", round=.2)]
    return [grp(n, [slope, *roll])], top+.02
def lashes(n, top, A, run, z0, z1, th, rows, ridge=.20, count=7):
    """Poles that hold the thatch down, and crossed ties over the ridge. (wood, rope)"""
    zc, lz = (z0+z1)/2, z1-z0
    poles = grp(n, [grp("turned", [cyl(f"pole{i}", [x, th*1.06, zc], .042, lz-.16, "#6e4a2c", axis="z", round=.3) for i, x in enumerate(rows)], rotate=[0, 0, -A])], at=[0, top-.02-th*.9, 0], mirror="x")
    ties = grp(n+"_ties", [cyl("tie", [0, 0, 0], ridge+.035, .085, "#a8884c", axis="z", round=.6)], at=[0, top, zc], repeat=lin(1, 1, count, 0, 0, (lz-.35)/(count-1)))
    return poles, ties
def reeds(n, u0, u1, y0, y1, at, axis, r=.075, extra=(), **k):
    """A wall of upright reed bundles, centred on z (axis x) or x (axis z)."""
    m = max(2, round((u1-u0)/(1.86*r))); st = (u1-u0)/m; a = axis == "x"; uc = (u0+u1)/2; h = y1-y0; yc = (y0+y1)/2
    p = [uc, yc, 0] if a else [0, yc, uc]
    return grp(n, [box("core", p, [u1-u0, h, r*1.1] if a else [r*1.1, h, u1-u0], REEDD), cyl("bundle", p, r, h, REED, repeat=lin(m, 1, 1, st, 0, 0) if a else lin(1, 1, m, 0, 0, st)), *extra], at=at, **k)
def tekoteko(f, apex, z, foot=.35, low=True):
    """The figure over the gable, after ma02's: head, folded arms with three-fingered hands, on a post. (wood, shell)"""
    top, te = head("Top", .62, .015, [0, .40, .03], pitch=.055, tongue=(.22, .34))
    w = [box("post", [0, .30, 0], [.40, 1.10, .16], W, round=.12), ball("shoulders", [0, .30, .0], [.62, .30, .24], W, blend=.03), top]
    a = ridge("arm", [(.23, .42, .05, .055), (.285, .27, .09, .060), (.18, .18, .12, .050), (.04, .21, .14, .036)], .12)
    a += [spl(f"finger{i}", [(.09, .21+dy*.8, .14, .022), (.02, .21+dy*1.3, .16, .019)], WL) for i, dy in enumerate((.048, .012, -.024))]
    a += [cyl("cap", [.07, .985, 0], .07, .16, WL, axis="z", round=.3)]
    w.append(grp("figure", a, mirror="x"))
    return grp("Tekoteko", scaled(w, f), at=[0, apex, z]), grp("Tekoteko_eyes", scaled([te], f), at=[0, apex, z])
def frame(n, w, h, jw, lh, d, at, over=.14, sill=0):
    """Carved surround of an opening w x h: jambs with spirals, a wider lintel with a face over the middle. (wood, shell)"""
    H = w/2+jw; f = lh*1.35; fw, fe = small_face("Pare", f, [0, h-.03*f, d/2-.01]); L_ = H+over
    k = [grp("jambs", [post_v("jamb", w/2+jw/2, sill, h+.02, jw, d, 0, 1, line=False)], mirror="x"), beam_h("Lintel", h+lh/2, L_, lh, d+.06, 0, [(f*.5+lh*.34, L_-lh*.45)], mid=f*.40, line=False), fw]
    return grp(n, k, at=at), grp(n+"_eyes", [fe], at=at)
def rafter_paint(n, apex, z, A, Ln, w=.24, d=.06):
    """A painted rafter pair on a gable wall: red board, cream koru curls and black dots."""
    m = int(Ln/.52); st = Ln/(m+.3)
    curl = [ridge("koru", coil(0, -w*.46, w*.29, w*.03, 1.25, 200, -1, .024, .020, d/2+.0, lead=[(-st*.52, -w*.80, .016), (-st*.36, -w*.86, .022)], per=8), d/2, c=KCREAM)[0], disc("dot", st*.42, -w*.36, .030, KBLACK, d+.03)]
    return grp(n, [grp("turned", [box("board", [Ln/2, -w/2, 0], [Ln+.4, w, d], KRED), grp("motif", curl, at=[Ln/2, 0, 0], repeat=lin(m, 1, 1, st, 0, 0))], rotate=[0, 0, -A]), box("half", [5, 0, 0], [10, 20, 4], KRED, mode="intersect")], at=[0, apex, z], mirror="x")


# ---------------------------------------------------------------- meeting house
def house_meeting():
    A = 32.0; tn = math.tan(math.radians(A)); cs = math.cos(math.radians(A)); wx, wy = 2.50, 1.72; yr = wy+wx*tn; zb, zf = -3.25, 3.20; zi = 1.72; th = .34; fl = .16
    run = (wx+.42)/cs
    roof, top = thatch("Thatch", yr, A, run, zb, zf, th, 5)
    poles, ties = lashes("Roof_poles", top, A, run, zb, zf, th, [run*.30, run*.60, run*.90])
    apex = yr+th/cs+.10
    wood, shell = [], []
    # base, floor
    wood += [box("floor", [0, fl/2, 0], [2*wx+.30, fl, 6.46], WM, round=.06), grp("floor_lines", [box("l", [0, 0, 0], [.42, 1, 2.0], WD, repeat=lin(7, 1, 1, .84, 0, 0))], at=[0, 0, 2.6], mode="seam", blend=.012)]
    # walls: reed, posts, battens
    reed = [grp("Side_walls", [reeds("side", zb+.18, zf-.12, fl, wy+.10, [wx, 0, 0], "z")], mirror="x"), reeds("Back_wall", -wx, wx, fl, yr, [0, 0, zb+.20], "x", extra=[under(A, yr+.02, REED), under(-A, yr+.02, REED)]),
            reeds("Front_wall", -wx, wx, fl, yr, [0, 0, zi], "x", extra=[under(A, yr+.02, REED), under(-A, yr+.02, REED)])]
    wood += [grp("Side_frame", [box("post", [wx+.02, (fl+wy)/2, -.02], [.17, wy-fl+.12, .20], W, round=.06, repeat=lin(1, 1, 6, 0, 0, 1.24)), box("rail_low", [wx+.075, .60, -.02], [.06, .09, 6.2], WL, round=.2), box("rail_mid", [wx+.075, 1.18, -.02], [.06, .09, 6.2], WL, round=.2),
                                box("plate", [wx+.03, wy+.0, -.02], [.20, .16, 6.36], W, round=.06)], mirror="x"),
             box("back_posts", [0, 1.45, zb+.12], [.18, 2.7, .12], W, round=.06), box("back_post", [1.25, 1.18, zb+.12], [.16, 2.1, .12], W, round=.06, mirror="x"), box("back_rail", [0, 1.70, zb+.11], [2*wx, .12, .09], WL, round=.1), box("back_rail2", [0, .80, zb+.11], [2*wx, .10, .09], WL, round=.1),
             cyl("ridge_beam", [0, yr-.14, .0], .14, zf-zb-.10, W, axis="z", round=.1),
             grp("Porch_rafters", [grp("turned", [box("rafter", [run*.46, -.055, 0], [run*.92, .13, .17], KRED, repeat=lin(1, 1, 3, 0, 0, .50))], at=[0, yr, 2.42], rotate=[0, 0, -A])], mirror="x")]
    # gable front
    pairs = [(.86, 1.34), (1.86, 2.36), (2.72, 3.12)]
    wood.append(maihi("Maihi", apex, zf+.10, A, 4.12, .56, .15, pairs, .66))
    wood.append(box("maihi_block", [0, apex-.42, zf+.10], [.52, .70, .19], W, round=.08))
    hd, he = small_face("Koruru", .66, [0, apex-.80, zf+.19]); wood.append(hd); shell.append(he)
    tk, te = tekoteko(1.10, apex+.05, zf+.08); wood.append(tk); shell.append(te)
    ah = apex-2.62*tn-.56/cs+.06
    af, ae = small_face("Amo_face", .52, [2.60, ah-.60, zf+.19])
    wood.append(grp("Amo", [post_v("amo", 2.60, 0, ah, .56, .20, zf+.09, 1, top=.62), af], mirror="x")); shell.append(grp("Amo_eyes", [ae], mirror="x"))
    wood.append(beam_h("Paepae", .26, 2.33, .40, .20, zf+.02, [(.34, .78), (1.36, 1.80)], mid=.06)); wood.append(box("paepae_step", [0, .07, zf+.20], [2.4, .14, .46], WM, round=.1))
    # front wall under the porch
    d = .16; z0 = zi+.10
    dw, dh = .98, 1.74
    dr, de = frame("Door_frame", dw, dh, .29, .40, d, [-.92, fl, z0]); wn, we = frame("Window_frame", .86, .74, .24, .34, d, [1.10, fl+.72, z0], over=.10); wood += [dr, wn]; shell += [de, we]
    wood += [box("window_sill", [1.10, fl+.68, z0+.03], [1.50, .11, .26], W, round=.12), grp("End_posts", [post_v("poupou", 2.24, fl, wy+.05, .40, .13, z0, 2, line=False)], mirror="x"), box("wall_beam", [0, wy+.70, z0-.02], [2*wx-1.9, .13, .12], WL, round=.1),
             rafter_paint("Wall_rafters", yr-.26, z0+.01, A, 2.56, w=.30), box("king_post", [0, wy+1.05, z0-.02], [.20, .85, .12], W, round=.08)]
    leaf = [box("leaf", [-.92, fl+dh/2, z0-.03], [dw+.10, dh+.04, .08], "#7a4527", round=.03), grp("planks", [box("p", [0, 0, 0], [.33, 4, 1], WD)], at=[-.92, 1, z0], mode="seam", blend=.012), box("batten", [-.92, fl+dh/2, z0+.012], [dw-.04, .11, .06], WL, round=.15, repeat=lin(1, 2, 1, 0, 1.0, 0)),
            box("pull", [-.60, fl+.90, z0+.03], [.07, .26, .10], WL, round=.4)]
    shut = [box("shutter", [1.10, fl+.72+.39, z0-.03], [.98, .84, .08], "#7a4527", round=.03), grp("planks", [box("p", [0, 0, 0], [.30, 4, 1], WD)], at=[1.10, 1, z0], mode="seam", blend=.012), box("pull", [1.38, fl+1.12, z0+.03], [.06, .22, .10], WL, round=.4)]
    # thatch over the wood: rope ties
    about = ("Mass: a long low house, two thatched slopes at 32 degrees on reed walls, open porch under the front of the roof. Cut: sunk carving fields, finger slots in the ends of the bargeboards (raparapa), combed lines and a ragged eave in the thatch. Repeats: reed bundles, wall posts, porch rafters, painted koru, ridge ties. "
             "Added: maihi with raised double spirals, koruru and tekoteko over the gable, amo with faces, carved threshold, door and window with carved surrounds, painted rafters. Mirror x but for the door and window, which stand side by side as in the real thing.")
    tg = tags("house", ["whare", "wharenui", "meeting house", "maori house", "carved house", "marae"], "ground",
              {"Wood": CARVED, "Thatch": {"material": "thatch"}, "Reed": {"material": "reed"}, "Rope": {"material": "rope"}, "Shell": TAG_EYE, "Wood_door": {"material": "lumber"}, "Wood_shutter": {"material": "lumber"}}, setting=["town"],
              parts={"door": {"layers": ["Wood_door"], "joint": "slide", "pivot": [-.92, fl, z0], "axis": [1, 0, 0]}, "shutter": {"layers": ["Wood_shutter"], "joint": "slide", "pivot": [1.10, fl+.72, z0], "axis": [1, 0, 0]}})
    return about, tg, [L("Wood", wood+[poles], .65), L("Thatch", roof, .95), L("Reed", reed, .9), L("Rope", [ties], .9), L("Shell", shell, .25), L("Wood_door", leaf, .65), L("Wood_shutter", shut, .65)]


# ---------------------------------------------------------------- storehouse
def storehouse_pataka():
    A = 36.0; tn = math.tan(math.radians(A)); cs = math.cos(math.radians(A)); fl = 1.30; wx = .92; wy = fl+.72; yr = wy+wx*tn; zb, zf = -1.45, 1.45; zi = .98; run = (wx+.34)/cs; th = .17
    wood, shell = [], []
    # legs: waisted posts with a wide cap no rat can pass
    leg = lathe("leg", [0, .45, 0], [[.17, -.50], [.165, -.36], [.125, -.12], [.105, .10], [.13, .26], [.23, .36], [.31, .43], [.32, .50], [.27, .56], [.20, .60]], W)
    wood.append(grp("Legs", [grp("leg", [leg, cyl("ring", [0, .50, 0], .150, .06, WL, round=.4), cyl("ring2", [0, .18, 0], .19, .07, WL, round=.4)], at=[.66, 0, .98])], mirror="xz"))
    wood += [box("bearer", [.66, fl-.215, 0], [.20, .17, 2.80], WM, round=.1, mirror="x"), box("ground", [0, -1, 0], [9, 2, 9], W, mode="sub"), box("floor", [0, fl-.08, .02], [2*wx+.16, .14, 2.94], W, round=.08)]
    # carved sills all round, wall planks and battens
    wood.append(grp("Side_sill", [grp("turned", [beam_h("sill", 0, 1.38, .30, .13, 0, [(.24, .58), (.86, 1.18)], mid=.06)], at=[wx+.02, fl+.13, 0], rotate=[0, 90, 0])], mirror="x"))
    wood += [grp("Side_wall", [box("planks", [wx-.03, (fl+wy)/2, -.05], [.09, wy-fl+.10, 2.62], "#7a4527"), grp("lines", [box("l", [0, 0, 0], [1, 3, .29], WD, repeat=lin(1, 1, 5, 0, 0, .58))], at=[wx, 1, 0], mode="seam", blend=.012), box("batten", [wx+.025, (fl+wy)/2+.14, -.05], [.06, .46, .10], WL, round=.15, repeat=lin(1, 1, 5, 0, 0, .58)),
                                box("plate", [wx, wy+.02, 0], [.14, .13, 2.86], W, round=.08)], mirror="x")]
    gable = lambda n, z, c: grp(n, [box("wall", [0, (fl+yr)/2, z], [2*wx, yr-fl, .09], c), under(A, yr, c), under(-A, yr, c), grp("lines", [box("l", [0, 0, 0], [.23, 9, 1], WD, repeat=lin(5, 1, 1, .46, 0, 0))], at=[0, 0, z], mode="seam", blend=.012)])
    wood += [gable("Back", zb+.16, "#7a4527"), gable("Front", zi, "#7a4527")]
    wood += [box("back_beam", [0, fl+.14, zb+.09], [2*wx+.1, .28, .13], W, round=.06), box("back_mid", [0, wy, zb+.09], [2*wx-.1, .11, .10], WL, round=.1), box("back_post", [0, fl+.60, zb+.09], [.14, 1.0, .09], WL, round=.1)]
    # carved front: low door, side slabs, threshold
    fr, fe = frame("Door_frame", .50, .62, .19, .25, .12, [0, fl+.10, zi+.07], over=.06); wood.append(fr); shell.append(fe)
    wood += [grp("Epa", [post_v("epa", .70, fl, wy+.10, .34, .12, zi+.06, 1, line=False)], mirror="x"), beam_h("Paepae", fl+.05, 1.05, .36, .18, zf+.05, [(.40, .82)], mid=.23)]
    pf, pe = small_face("Paepae_face", .42, [0, fl-.13, zf+.12]); wood.append(pf); shell.append(pe)
    leaf = [box("leaf", [0, fl+.41, zi+.045], [.56, .66, .06], "#6a3b20", round=.05), box("rib", [0, fl+.41, zi+.08], [.44, .07, .05], WL, round=.2, repeat=lin(1, 2, 1, 0, .34, 0)), box("pull", [.13, fl+.42, zi+.09], [.055, .16, .08], WL, round=.4)]
    # roof: overlapping boards in courses, held by poles
    m = 4; st = run/m; BK, BK2 = "#a07a55", "#8a6846"
    crs = [box("bed", [run/2, .05, 0], [run-.05, .10, 2.94], BK2)]+[box(f"course{i}", [st*(i+.5)+.03, .11, .015*(-1)**i], [st+.12, .075, 2.98], BK if i % 2 else BK2, rotate=[0, 0, 6.5], round=.12) for i in range(m)]
    for j in (0, 1): crs.append(grp(f"laps{j}", [box("l", [0, 0, 0], [st*.98, 1, .27], WD, repeat=lin(1, 1, 6, 0, 0, .54))], at=[st*(.5+j)+.05, 0, .135*j], mode="seam", blend=.024))
    for j in (2, 3): crs.append(grp(f"laps{j}", [box("l", [0, 0, 0], [st*.98, 1, .27], WD, repeat=lin(1, 1, 6, 0, 0, .54))], at=[st*(.5+j)+.05, 0, .135*(j % 2)], mode="seam", blend=.024))
    roof = [grp("Roof", [grp("turned", crs, rotate=[0, 0, -A])], at=[0, yr, 0], mirror="x"), grp("Ridge", [grp("cap", [box("cap", [.15, .0, 0], [.36, .07, 3.02], BK, round=.1)], at=[0, yr+.215, 0], rotate=[0, 0, -A])], mirror="x")]
    apex = yr+th/cs+.12
    wood.append(cyl("ridge_beam", [0, yr-.07, 0], .10, 2.86, W, axis="z"))
    wood.append(maihi("Maihi", apex, zf+.09, A, 1.86, .36, .12, [(.52, .86), (1.06, 1.36)], .34))
    kf, ke = small_face("Koruru", .46, [0, apex-.54, zf+.15]); wood += [box("maihi_block", [0, apex-.26, zf+.09], [.34, .46, .15], W, round=.08), kf]; shell.append(ke)
    tk, te = tekoteko(.62, apex+.02, zf+.07); wood.append(tk); shell.append(te)
    ah = apex-.98*tn-.36/cs+.05
    af, ae = small_face("Amo_face", .30, [.98, ah-.36, zf+.155]); wood.append(grp("Amo", [post_v("amo", .98, fl-.13, ah, .30, .14, zf+.09, 1, top=.36), af], mirror="x")); shell.append(grp("Amo_eyes", [ae], mirror="x"))
    # notched log ladder
    x = .45; p, q = np.array([x, -.12, zf+.86]), np.array([x, fl-.02, zf+.26]); ln = float(np.linalg.norm(q-p)); an = math.degrees(math.atan2(p[2]-q[2], q[1]-p[1]))
    lad = grp("Ladder", [cyl("log", [0, ln/2+.08, 0], .135, ln+.30, "#8a5a36", round=.25), grp("notches", [grp("notch", [box("tread", [0, .09, .17], [.5, .20, .24], WM, rotate=[an-32, 0, 0])], repeat=lin(1, 5, 1, 0, .25, 0))], at=[0, ln/2, 0], mode="sub")], at=list(map(float, p)), rotate=[-an, 0, 0])
    wood += [grp("Ladder_set", [lad, box("ground", [0, -1, 0], [9, 2, 9], W, mode="sub")])]
    about = ("Mass: a small gabled house of planks standing on four waisted posts whose wide caps stop rats. Cut: sunk carving fields, plank lines, notches in the ladder log, finger ends of the bargeboards. Repeats: roof courses with staggered laps, battens, notches; legs mirrored xz. "
             "Added: carved sills, threshold with a face, low door with a carved surround, amo, maihi, koruru and a tekoteko on the gable. Mirror x but for the ladder.")
    tg = tags("storehouse", ["pataka", "raised storehouse", "food store", "maori storehouse", "granary", "house on stilts"], "ground", {"Wood": CARVED, "Bark": {"material": "bark"}, "Shell": TAG_EYE, "Wood_door": {"material": "lumber"}}, setting=["town"],
              parts={"door": {"layers": ["Wood_door"], "joint": "slide", "pivot": [0, round(.95*(fl+.1), 3), round(.95*(zi+.045), 3)], "axis": [1, 0, 0]}})
    fit = lambda n, k: [grp(n+"_all", k, size=.95)]
    return about, tg, [L("Wood", fit("Wood", wood), .62), L("Bark", fit("Bark", roof), .9), L("Shell", fit("Shell", shell), .25), L("Wood_door", fit("Door", leaf), .65)]


# ---------------------------------------------------------------- gateway
def gateway_carved():
    from he05 import Skin, view
    from he02 import spiral
    d = .52; ow, oh = 1.04, 1.80; bw = 1.02; hh = 2.62
    # front half only, mirrored in z
    jamb_f, jamb_e = small_face("Jamb_face", .46, [.77, 1.50, d/2-.02])
    slab = [box("slab", [0, hh/2, 0], [2*bw, hh, d], W, round=.03), grp("opening", [box("hole", [0, oh/2-.30, 0], [ow, oh-.2+.6, 3], WD), S("cylinder", "head", [0, oh-.12, 0], [ow, 3, .42], WD, axis="z")], mode="sub")]
    lint = beam_h("Lintel", 2.32, 1.12, .52, d+.10, 0, [(.52, .90)], mid=.34)
    lf, le = small_face("Lintel_face", .66, [0, 1.98, d/2+.04])
    fr = [grp("Jamb", [post_v("jamb", .775, 0, 2.05, .47, .10, d/2-.02, 1, top=.62, bold=.115), {**jamb_f, "at": [.775, 1.46, d/2+.02]}], mirror="x"), lint, lf]
    # figure on the lintel
    y0 = 2.58
    B = [ball("torso", [0, .66, 0], [.80, 1.00, .52], W), ball("belly", [0, .47, .08], [.74, .62, .56], W, blend=.05), ball("chest", [.20, .84, .04], [.46, .40, .50], W, blend=.05, mirror="x"),
         spl("arm", [(.36, .96, .0, .14), (.62, .84, .02, .135), (.74, .60, .06, .115), (.62, .42, .16, .10), (.40, .44, .27, .09), (.26, .52, .325, .075)], W, .02, mirror="x"),
         spl("leg", [(.20, .28, .04, .18), (.48, .40, .12, .175), (.68, .34, .16, .15), (.70, .16, .14, .125), (.60, .03, .14, .115)], W, .02, mirror="x"), ball("foot", [.56, .02, .22], [.32, .20, .40], W, blend=.03, mirror="x")]
    fing = [spl(f"finger{i}", [(.27, .55-.055*i, .33, .040), (.17, .56-.065*i, .36, .038), (.09, .53-.055*i, .355, .030)], WL, mirror="x") for i in range(3)]
    toes = [box("toe", [.56, .02, .36], [.035, .22, .16], WD, mode="sub", mirror="x")]
    k = Skin(B, view([0, 0, 0])); ks = Skin(B, view([.50, .84, 0], 30, 8)); kk = Skin(B, view([.62, .32, .14], 24, 4))
    cuts = [ks.cut("shoulder_scroll", spiral(0, 0, .115, .016, 2.1, 200, -1), .017), kk.cut("knee_scroll", spiral(0, 0, .125, .016, 2.1, 160, 1), .017), k.cut("rib", [(0, .84), (.12, .86), (.24, .94)], .017), k.cut("rib2", [(0, .76), (.12, .775), (.26, .85)], .017)]

    maro = [box("apron", [0, .13, .25], [.30, .40, .16], WL, round=.15), grp("apron_lines", [box("l", [.055, 0, 0], [.02, .17, .05], WD, rotate=[0, 0, -55], mirror="x")], at=[0, .14, .33], repeat=lin(1, 3, 1, 0, .10, 0), mode="sub")]
    H, He = head("Head", 1.02, .021, [0, .98, .06], pitch=.075, tongue=(.25, .36), wide=1.3)
    crown = [box("neck", [0, 1.30, 0], [.62, .80, .30], W, round=.2), grp("Crown", [S("cylinder", "band", [0, 1.94, 0], [.80, .10, .44], WL, round=.4), ball("knot", [0, 2.10, 0], [.36, .34, .30], W), cyl("knot_tie", [0, 2.03, 0], .15, .06, WL, round=.4)])]
    fig = grp("Figure", [grp("Body", B+cuts+toes), *fing, *maro, *crown, H], at=[0, y0, 0])
    # flanking posts and the wall stubs that meet the kit's walls
    pf, pe = small_face("Post_face", .40, [1.22, 2.62, .15])
    post = [cyl("post", [1.22, 1.55, 0], .19, 3.10, W, round=.05), cyl("neck_cut", [1.22, 2.54, 0], .3, .05, WD, mode="seam", blend=.02), ball("knob", [1.22, 3.16, 0], [.42, .34, .42], W), cyl("collar", [1.22, 3.0, 0], .215, .08, WL, round=.4), cyl("collar2", [1.22, 2.34, 0], .215, .07, WL, round=.4), pf]
    stub = [box("panel", [1.25, 1.15, 0], [.50, 2.30, .30], "#7a4527"), box("rail", [1.25, 2.20, 0], [.50, .20, .30], W), box("rail_low", [1.25, .13, 0], [.50, .26, .30], W), box("sunk", [1.38, 1.17, .16], [.72, 1.72, .08], WM, mode="sub"), grp("lines", [box("l", [1.0, 0, 0], [.90, 9, 3], WD)], mode="seam", blend=.012)]
    wood = [grp("Gateway", [grp("Slab", slab), *fr, grp("Stub", stub, mirror="x"), grp("Posts", post, mirror="x"), fig], mirror="z")]
    shell = grp("Eyes", [grp("jamb_eyes", [{**jamb_e, "at": [.775, 1.46, d/2+.02]}], mirror="x"), le, grp("post_eyes", [pe], mirror="x"), grp("figure_eyes", [He], at=[0, y0, 0])], mirror="z")
    about = ("Mass: a thick slab with a low round-headed opening, a big ancestor figure squatting on its lintel, two round posts, and flat wall stubs at both ends. Cut: the opening, sunk carving fields, eye sockets, mouths, spirals on shoulder and knee. "
             "Added: raised double spirals on jambs and lintel, faces on jambs, lintel and posts, arms folded to three-fingered hands, apron, tongue, topknot. Mirror x, and z so that both sides of the wall are carved.")
    tg = tags("gateway", ["waharoa", "carved gate", "village gate", "maori gate", "gate", "pa entrance"], "ground", {"Wood": CARVED, "Shell": TAG_EYE}, setting=["town"], depicts="ancestor",
              sockets={"left": {"joins": "wall", "at": [-1.5, 0, 0], "dir": [-1, 0, 0]}, "right": {"joins": "wall", "at": [1.5, 0, 0], "dir": [1, 0, 0]}})
    return about, tg, [L("Wood", wood, .6), L("Shell", [shell], .25)]


if __name__ == "__main__":
    TMP = ROOT / "_scratch/he18"; memo = TMP / "numbers.json"; TMP.mkdir(parents=True, exist_ok=True)
    nums = json.load(open(memo)) if memo.exists() else {}
    for t in sys.argv[1:] or TYPES:
        d = ROOT / TYPES[t] / t / "candidates"; d.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        about, tg, layers = globals()[t]()
        json.dump({"about": about, "tags": tg, "layers": layers}, open(d / f"{nums[t]}.json", "w"), indent=1)
        print(t, nums[t])
    json.dump(nums, open(memo, "w"))
