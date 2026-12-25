"""REDO 08: camera, electric guitar, flagpole, heart, banana, candy, rose, cloud, sandwich, hospital, hotel, jet.
Usage: python tools/designs/redo08.py [name ...]   (writes the candidate; no name: all)
Small things are designed in cm (or mm) inside one group with `size` per layer."""
import json, math, pathlib, sys, random
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, lin, rad, lathe, L
from people import rod, basis, spl, unit, V, save, T, put
from he01 import euler, R, curve

OUT = {}
def piece(f): OUT[f.__name__] = f; return f
def lay(n, shapes, rough=.8, metal=0, s=1.0, at=(0, 0, 0)):
    """A layer; s: metres per design unit."""
    return L(n, shapes if s == 1 else [grp(n+"_g", shapes, at=at, size=s)], rough, metal)
def bx(n, at, size, c, r=0, **k): return box(n, R(at), R(size), c, round=r, **k)
def cz(n, at, r, h, c, rnd=0, **k): return cyl(n, R(at), r, h, c, axis="z", round=rnd, **k)
def cx(n, at, r, h, c, rnd=0, **k): return cyl(n, R(at), r, h, c, axis="x", round=rnd, **k)
def cy(n, at, r, h, c, rnd=0, **k): return cyl(n, R(at), r, h, c, round=rnd, **k)
def el(n, at, d, c, **k): return ball(n, R(at), R(d), c, **k)
def sub(x, **k): return {**x, "mode": "sub", **k}
def cut(x, **k): return {**x, "mode": "intersect", **k}
def tube(n, pts, c, blend=0, **k):
    """Spline through (x, y, z, radius) points."""
    return spl(n, pts, c, blend, **k)
def aimed(n, a, b, nrm, w, t, c, over=0, **k):
    """A flat strip from a to b, w wide, t thick, its flat face looking along nrm."""
    a, b = V(a), V(b); d = b-a; l = np.linalg.norm(d)
    return box(n, R((a+b)/2), R([w, l+over, t]), c, rotate=euler(basis(d, nrm)), **k)
def ribbon(n, pts, nrms, w, t, c, m=6):
    """A strap: short flat boxes along a smooth path, the face turning from normal to normal."""
    p = curve(pts, m); q = curve(nrms, m); keep = [p[0]]; kn = [q[0]]
    for a, b in zip(p[1:], q[1:]):
        if np.linalg.norm(a-keep[-1]) > t*.6: keep.append(a); kn.append(b)
    return grp(n, [aimed(f"{n}{i}", keep[i], keep[i+1], (kn[i]+kn[i+1])/2, w, t, c, over=t*.9, round=.45) for i in range(len(keep)-1)])
def radial(n, kids, at, count, axis="z", r=0, **k): return grp(n, kids, at=R(at), repeat=rad(count, r, axis), **k)


# ================================================================ camera (units cm)
@piece
def camera():
    B, B2, G, RING, SIL, DK, SCR = "#4a5059", "#2b2e34", "#373b42", "#737b87", "#cdd3d9", "#16181c", "#2f5880"
    W, Ht = 13.0, 6.6; lx, ly = .9, 3.75
    # body: a rounded slab, the top plate parted by a groove
    k = [bx("body", [0, 3.3, -.3], [W, Ht, 3.6], B, .28)]
    k += [bx("top_line", [0, 5.35, -.3], [15, .09, 5], DK, mode="seam", blend=.11)]
    k += [bx("base_line", [0, .8, -.3], [15, .07, 5], DK, mode="seam", blend=.09)]
    # grip on the hand side, a forward swell with a finger hollow
    grip = [bx("grip", [-5.0, 2.9, 1.25], [2.75, 5.7, 2.9], G, .75), sub(cy("finger", [-3.0, 3.4, 3.3], .95, 4.4, G, .9), blend=.5),
            bx("g_line", [-5.0, 2.9, 1.25], [2.2, 5.1, 6], DK, .4, mode="seam", blend=.07)]
    k += [grp("Grip", grip), bx("thumb", [-5.2, 3.9, -2.15], [1.6, 3.0, .7], G, .7, blend=.2)]
    # leatherette panel right of the lens
    k += [bx("skin", [4.55, 3.0, 1.52], [3.6, 4.3, .16], G, .12), bx("skin_b", [0, 2.95, -2.11], [.01, .01, .01], G)]
    # finder hump: a trapezoid with a sloping front
    hump = [bx("h_block", [lx, 7.45, -.35], [4.6, 2.5, 3.5], B, .08),
            sub(bx("h_side", [lx+3.15, 8.1, -.35], [2, 4, 6], B, rotate=[0, 0, 28])), sub(bx("h_side2", [lx-3.15, 8.1, -.35], [2, 4, 6], B, rotate=[0, 0, -28])),
            sub(bx("h_front", [lx, 8.85, 2.15], [7, 1.6, 2.6], B, rotate=[40, 0, 0])),
            bx("h_edge", [lx, 8.25, -.35], [8, .07, 6], DK, mode="seam", blend=.08)]
    k += [grp("Hump", hump)]
    k += [bx("shoe_base", [lx, 8.72, -.55], [1.9, .22, 1.8], SIL, .15), bx("shoe_rail", [lx+.72, 8.98, -.55], [.36, .34, 1.8], SIL, .1),
          bx("shoe_rail2", [lx-.72, 8.98, -.55], [.36, .34, 1.8], SIL, .1), bx("contact", [lx, 8.86, -.55], [.35, .1, .5], DK)]
    # dials: knurled wheels
    def dial(n, x, z, r, h, y=6.6):
        return grp(n, [cy("base", [0, .09, 0], r+.14, .22, RING, .1), cy("wheel", [0, .22+h/2, 0], r, h, G, .12),
                       grp("knurl", [bx("nick", [0, 0, 0], [.14, h*.7, .22], DK, mode="sub")], at=[0, .22+h/2, 0], repeat=rad(int(r*17), r+.03)),
                       cy("cap", [0, .24+h, 0], r*.72, .12, RING, .3), bx("mark", [0, .31+h, r*.45], [.14, .08, .45], SIL)], at=[x, y, z])
    k += [dial("mode_dial", 5.0, -.45, 1.12, .85), dial("iso_dial", -2.55, -.7, .72, .6)]
    k += [cy("collar", [-5.1, 6.72, .7], .82, .34, SIL, .2), cy("button", [-5.1, 7.02, .7], .52, .36, "#d8dde2", .45),
          cy("wheel_f", [-5.05, 6.42, 2.2], .62, .5, RING, .2), bx("lever", [-4.0, 6.75, .9], [.9, .24, .4], RING, .5, rotate=[0, -35, 0]),
          cy("rec", [-3.9, 6.68, -.9], .35, .3, "#d8453a", .4)]
    # front: release button, lamp
    k += [cz("release", [lx-3.55, 2.6, 1.6], .42, .35, RING, .3), cz("lamp", [lx-3.3, 5.0, 1.55], .3, .24, "#e9d9a0", .5),
          cz("lamp_ring", [lx-3.3, 5.0, 1.45], .45, .2, RING, .2)]
    # lens: mount, rear barrel, focus ring, zoom ring, hood lip, all on one axis
    def disc(n, z0, z1, r, c, rnd=0): return cz(n, [lx, ly, (z0+z1)/2], r, z1-z0, c, rnd)
    lens = [disc("mount", 1.3, 1.85, 3.15, SIL, .1), disc("throat", 1.8, 2.25, 2.8, DK), disc("barrel1", 2.2, 3.0, 3.0, B, .12),
            disc("focus", 3.0, 4.45, 3.18, G, .08), disc("gap", 4.4, 4.75, 2.82, RING), disc("zoom", 4.7, 5.3, 3.05, B, .12), disc("lip", 5.3, 5.95, 3.22, G, .2)]
    lens += [radial("ribs", [bx("rib", [3.17, 0, 0], [.2, .22, 1.2], "#34373d", .3)], [lx, ly, 3.72], 56),
             radial("ribs2", [bx("rib2", [3.04, 0, 0], [.1, .12, .36], RING, .3)], [lx, ly, 5.0], 40),
             cz("index", [lx, ly+3.02, 2.62], .13, .14, "#e9ecef", .4),
             sub(disc("bore1", 5.45, 6.4, 2.72, DK)), sub(disc("bore2", 4.9, 6.0, 2.32, DK)), sub(disc("bore3", 4.35, 6.0, 1.92, "#17191d"))]
    lens += [cz("baffle", [lx, ly, 5.44], 2.55, .12, RING), sub(cz("baffle_in", [lx, ly, 5.44], 2.42, .6, RING))]
    k += [grp("Lens", lens)]
    # back: screen in a frame, eyepiece, pad and buttons
    k += [bx("scr_frame", [.9, 2.95, -2.16], [7.3, 4.7, .3], RING, .12), sub(bx("scr_well", [.9, 2.95, -2.32], [6.6, 4.05, .24], DK, .05)),
          bx("screen", [.9, 2.95, -2.2], [6.4, 3.85, .1], SCR, .04), bx("glint", [-.6, 3.5, -2.265], [.5, 2.2, .04], "#5c87ad", rotate=[0, 0, -38])]
    k += [bx("eye_box", [lx, 7.1, -2.35], [2.5, 1.7, .9], B, .25), grp("eye_cup", [bx("cup", [0, 0, 0], [2.7, 1.9, .55], B2, .6), sub(bx("hole", [0, 0, -.3], [1.75, 1.05, .4], DK, .4)), bx("eyeglass", [0, 0, -.06], [1.7, 1.0, .1], "#33597a")], at=[lx, 7.1, -2.9])]
    k += [cz("pad", [-4.6, 2.3, -2.2], 1.05, .34, RING, .2), sub(cz("pad_gap", [-4.6, 2.3, -2.4], .66, .2, DK)), cz("ok", [-4.6, 2.3, -2.3], .5, .3, G, .3),
          cz("b1", [-4.25, 4.5, -2.15], .38, .3, RING, .4), cz("b2", [-5.3, 4.5, -2.15], .38, .3, RING, .4), cz("b3", [-4.25, .8, -2.15], .34, .3, RING, .4), cz("b4", [-5.35, .8, -2.15], .34, .3, RING, .4),
          cz("b5", [5.45, 4.4, -2.15], .36, .3, RING, .4), cz("b6", [5.45, 3.2, -2.15], .36, .3, RING, .4)]
    # tripod socket, battery door, strap lugs
    k += [bx("door", [-4.4, 0, 0], [2.8, .5, 2.2], DK, .15, mode="seam", blend=.07), cy("socket", [lx, .1, -.2], .5, .28, SIL, .1), sub(cy("thread", [lx, 0, -.2], .28, .3, DK))]
    k += [grp("lugs", [bx("foot", [6.45, 5.2, -.4], [.5, .9, .7], SIL, .3), grp("ring", [cz("o", [0, 0, 0], .55, .3, SIL, .3), sub(cz("i", [0, 0, 0], .27, 1, SIL))], at=[6.8, 5.2, -.4])], mirror="x")]
    glass = [grp("front_glass", [el("dome", [lx, ly, 3.93], [4.9, 4.9, 1.5], "#1f4a55"), cut(cz("trim", [lx, ly, 4.6], 1.99, 1.1, "#1f4a55"))]),
             el("glint", [lx-.75, ly+.75, 4.55], [.75, .42, .2], "#cfeee6", rotate=[0, -20, 40]), el("glint2", [lx+.65, ly-.6, 4.62], [.3, .3, .14], "#7a6fb0", rotate=[0, 17, 0])]
    # strap: from the lugs out, down to the table and round behind
    LT, ST = "#a4622f", "#e2b27a"
    half = [(6.95, 5.25, -.4), (7.2, 4.4, -1.0), (7.15, 1.9, -2.0), (6.6, .5, -3.4), (4.9, .22, -5.0), (2.4, .22, -5.6), (0, .22, -5.7)]
    nr = [(1, .3, 0), (1, .3, 0), (.9, .5, -.2), (.5, 1, -.2), (0, 1, 0), (0, 1, 0), (0, 1, 0)]
    tip = [bx("tab", [6.98, 5.02, -.45], [.45, .95, .75], LT, .3, rotate=[0, 0, 38]), bx("buckle", [7.18, 4.45, -.95], [.55, .7, 1.6], "#7c4520", .25, rotate=[0, 0, 38])]
    def band(o, rr, c, n):
        out = []
        for (x, y, z), (nx, ny, nz) in zip(half, nr):
            out.append((x, y, z))
        q = curve(out, 5); d = np.gradient(q, axis=0); m = curve(nr, 5); w = np.cross(d, m); w /= np.linalg.norm(w, axis=1)[:, None]; w *= np.sign(w[:, 2]+w[:, 1]*.01+1e-9)[:, None] if False else 1
        return tube(n, [(*(p+v*o), rr) for p, v in zip(q[::2], w[::2])], c, .12)
    strap = [grp("side", [grp("weave", [band(-.46, .26, LT, "a"), band(0, .24, "#b9763c", "b"), band(.46, .26, LT, "c")]), *tip], mirror="x"), bx("pad", [0, .3, -5.7], [4.6, .5, 1.8], "#7c4520", .45),
             bx("stitch", [0, .3, -5.7], [3.9, .7, 1.25], ST, .3, mode="seam", blend=.09)]
    tg = T("camera", ["photo camera"], {"Plastic": "plastic", "Clear_glass_lens": "clear_glass", "Leather_strap": "leather"}, mount="held", setting=["home"])
    return "everyday/props/tech/camera", "Black system camera: grip with finger hollow, stepped lens barrel with ribbed rings and glass set deep, finder hump with hot shoe, knurled dials, screen and buttons at the back, lugs and a tan leather strap.", tg, [
        lay("Plastic", k, .42, .1, .01), lay("Clear_glass_lens", glass, .06, .1, .01), lay("Leather_strap", strap, .65, 0, .01)]


# ================================================================ electric guitar (units cm)
@piece
def electric_guitar():
    RED, RED2, MAPLE, ROSE, CHR, CRM, BLK = "#e02b30", "#a81820", "#e8b269", "#5e3420", "#c9d1d8", "#fffaee", "#1c1d21"
    def disc(n, x, y, rx, ry, c=RED, **k): return S("cylinder", n, [x, y, 0], [2*rx, 30, 2*ry], c, axis="z", **k)
    def outline(g=0, c=RED, depth=4.6, z=0, edge=1.3):
        """The body's shape, g cm larger or smaller than the edge."""
        hi = [(-7.0, 29, 0, 6.8+g), (-9.8, 36, 0, 5.0+g), (-10.9, 41.5, 0, 3.6+g), (-10.2, 44.8, 0, 2.8+g)]
        lo = [(7.0, 29, 0, 6.2+g), (9.6, 34, 0, 4.6+g), (11.2, 37.6, 0, 3.2+g), (10.9, 40.2, 0, 2.6+g)]
        return [disc("lower", 0, 12.3, 16.3+g, 12.8+g, c), disc("middle", 0, 23.5, 11.4+g, 11+g, c, blend=2.5),
                tube("horn_bass", hi, c, 2.0), tube("horn_treble", lo, c, 2.0),
                sub(disc("waist_bass", -20.4, 25.6, 8.8-g, 9.4-g, c), blend=3.0), sub(disc("waist_treble", 20.0, 23.8, 8.4-g, 8.4-g, c), blend=3.0), sub(disc("crotch", 0, 49.5, 6.4, 13.5, c), blend=2.5),
                cut(box("slab", [0, 25, z], [60, 70, depth], c, round=0), blend=edge)]
    body = [grp("Body", outline()), ]
    # front forearm and back belly contours
    body[0]["children"] += [sub(el("arm", [-15.5, 12, 6.2], [13, 22, 7], RED, rotate=[0, 0, -20]), blend=1.0), sub(el("belly", [-7, 24, -6.0], [20, 17, 7], RED2), blend=1.2),
                            bx("side_line", [0, 24, 0], [70, 70, .3], RED2, mode="seam", blend=.25)]
    # neck with its heel, headstock
    NUT, Y0 = 80.0, 29.0
    neck = [aimed("neck", (0, Y0, 1.45), (0, NUT+.6, 1.45), (0, 0, 1), 5.0, 2.3, MAPLE, round=.55),
            bx("heel", [0, 34, .6], [5.8, 10, 3.4], MAPLE, .35)]
    head = [tube("blade", [(.3, 80, 0, 2.6), (-.9, 85, 0, 3.9), (-.5, 90.5, 0, 3.4), (1.2, 95.5, 0, 3.0), (2.4, 98.3, 0, 3.3)], MAPLE),
            tube("back_curve", [(.4, 82, 0, 2.4), (1.2, 87, 0, 2.3), (2.0, 93, 0, 2.3)], MAPLE, 2.2),
            sub(disc("scoop", 7.3, 91.5, 3.9, 6.0, MAPLE), blend=1.0), cut(box("head_slab", [0, 90, 1.6], [30, 30, 1.7], MAPLE), blend=.35)]
    body += [grp("Neck", [*neck, grp("Head", head)])]
    # fretboard with frets and inlays
    fret = lambda n: NUT-65*(1-2**(-n/12))
    FB0 = fret(21)-1.6
    board = [bx("board", [0, (FB0+NUT)/2, 2.9], [4.9, NUT-FB0, .75], ROSE, .1),
             bx("nut", [0, NUT+.35, 3.35], [5.0, .75, .8], CRM, .25),
             cy("plug", [0, 93.6, 2.5], .1, .1, ROSE)][:2]
    frets = [aimed(f"fret{i}", (-2.45, fret(i), 3.32), (2.45, fret(i), 3.32), (0, 0, 1), .28, .28, CHR, round=.8) for i in range(1, 22)]
    inlay = [cz(f"dot{i}", [0, (fret(i)+fret(i-1))/2, 3.27], .52, .14, CRM) for i in (3, 5, 7, 9, 15, 17, 19, 21)]
    inlay += [cz(f"dot12{s}", [x, (fret(12)+fret(11))/2, 3.27], .5, .14, CRM) for s, x in (("a", -1.2), ("b", 1.2))]
    # pickguard: its own outline, on the top
    guard = [grp("Plate", [disc("g_low", 1.5, 15.5, 10.4, 7.6, CRM), disc("g_mid", -1.2, 24, 8.6, 9, CRM, blend=2.4), tube("g_horn", [(-6, 28, 0, 3.6), (-9.2, 36, 0, 2.6), (-10.6, 41, 0, 1.1)], CRM, 2.2),
                           disc("g_tr", 4.2, 28, 5.2, 7.0, CRM, blend=2), sub(disc("g_waist", -14.5, 23.5, 5.6, 7, CRM), blend=1.6), sub(bx("neck_slot", [0, 40, 0], [5.3, 22, 40], CRM, .02)),
                           cut(box("flat", [0, 25, 2.45], [60, 60, .42], CRM), blend=.1)])]
    pick = []
    for i, (y, tilt) in enumerate(((27.0, 0), (21.6, 0), (16.6, -12))):
        pick += [grp(f"pickup{i}", [bx("cover", [0, 0, 0], [8.4, 2.1, 1.3], CRM, .9), bx("ring", [0, 0, -.4], [9.6, 2.3, .4], "#d9d0b8", .3)], at=[0, y, 3.0], rotate=[0, 0, tilt])]
    poles = [grp(f"poles{i}", [cz("pole", [0, 0, 0], .34, .5, CHR, .3, repeat=None)], at=[0, y, 3.62], rotate=[0, 0, t]) for i, (y, t) in enumerate(())]
    steel = []
    for i, (y, tilt) in enumerate(((27.0, 0), (21.6, 0), (16.6, -12))):
        a = math.radians(tilt)
        steel += [cz(f"pole{i}_{j}", [(j-2.5)*1.22*math.cos(a), y+(j-2.5)*1.22*math.sin(a), 3.6], .34, .34, CHR, .4) for j in range(6)]
    # knobs, switch, jack
    knob = lambda n, x, y: grp(n, [cz("skirt", [0, 0, 2.95], 1.55, .6, CRM, .25), cz("cap", [0, 0, 3.75], 1.1, 1.3, CRM, .35),
                                    radial("flutes", [bx("flute", [1.13, 0, 0], [.22, .2, 1.2], "#bfb59c", mode="sub")], [0, 0, 3.8], 14), cz("top", [0, 0, 4.45], .6, .16, CHR, .2)], at=[x, y, 0])
    pick += [knob("vol", 8.0, 14.0), knob("tone1", 10.4, 9.9), knob("tone2", 12.6, 6.2), grp("switch", [bx("slot", [0, 0, 2.75], [.5, 3.4, .2], BLK, .3), rod("lever", (0, .4, 2.6), (.4, 1.7, 4.7), .3, CRM, round=1), el("tip", [.45, 1.8, 4.8], [.95, .95, .95], CRM)], at=[8.6, 20.2, 0], rotate=[0, 0, 28])]
    steel += [grp("jack", [el("cup", [0, 0, 2.3], [5.0, 2.7, .7], CHR), sub(cz("hole", [.6, 0, 2.8], .55, 1.2, BLK)), cz("sleeve", [.6, 0, 2.5], .8, .5, CHR, .2), sub(cz("hole2", [.6, 0, 2.8], .5, 1.6, BLK))], at=[10.3, 3.0+.5, 0], rotate=[0, 0, 35])]
    # bridge, saddles, tremolo arm, strap pins
    steel += [bx("plate", [0, 10.6, 2.65], [8.8, 4.6, .75], CHR, .15), bx("ridge", [0, 9.0, 3.2], [8.4, .9, .7], CHR, .3)]
    steel += [bx(f"saddle{j}", [(j-2.5)*1.15, 11.2+(.35 if j % 2 else 0), 3.35], [.95, 1.7, 1.05], "#aab3bb", .35) for j in range(6)]
    steel += [grp("arm", [cy("boss", [0, 0, 0], .55, .9, CHR, .2, axis=None) if False else cz("boss", [4.0, 9.3, 3.35], .55, .9, CHR, .2), tube("bar", [(4.0, 9.3, 3.9, .34), (5.0, 9.2, 4.9, .34), (6.5, 12.5, 5.0, .34), (7.0, 17, 4.8, .34)], CHR), el("arm_tip", [7.05, 17.6, 4.8], [.95, 2.0, .95], CRM)])]
    steel += [cz("pin_low", [0, -.3, 0], .1, .1, CHR), cy("pin_bottom", [0, -.55, 0], .65, 1.1, CHR, .35), cy("pin_horn", [-12.2, 47.1, 0], .62, 1.1, CHR, .35, rotate=None)]
    steel = [x for x in steel if x["name"] not in ("pin_low",)]
    steel[-1].pop("rotate", None)
    # strings: bridge to nut to tuner posts
    tun = [(83.6+2.75*j, -2.15+.62*j) for j in range(6)]
    for j in range(6):
        xa, xb = (j-2.5)*1.15, (j-2.5)*.78; y, x = tun[j]; r = .15-.01*j
        steel += [rod(f"str_a{j}", (xa, 9.2, 3.75), (xa, 11.6, 4.02), r, CHR, round=1), rod(f"string{j}", (xa, 11.6, 4.02), (xb, NUT+.45, 3.9), r, CHR, round=1),
                  rod(f"str_h{j}", (xb, NUT+.45, 3.9), (x, y, 3.3), r, CHR, round=1),
                  cz(f"post{j}", [x, y, 3.0], .42, 1.5, CHR, .2), cz(f"washer{j}", [x, y, 2.5], .72, .3, CHR, .2)]
    for j, (y, x) in enumerate(tun):
        edge = -4.55+(.35*j if j > 2 else 0)+(.55*(j-3) if j > 3 else 0)
        steel += [rod(f"shaft{j}", (x, y, 1.4), (edge-.9, y, 1.4), .34, CHR), bx(f"gear{j}", [edge+.75, y, .55], [1.5, 1.7, .9], CHR, .45),
                  el(f"button{j}", [edge-1.45, y, 1.4], [1.5, 2.2, .85], CRM if False else CHR)]
    tree = [cz("tree", [-.2, 87.6, 2.75], .5, .9, CHR, .2)]
    steel += tree
    # lean back into an A stand
    TILT, LIFT = -12, 9.0
    def G(n, kids): return grp(n, kids, at=[0, LIFT, 0], rotate=[TILT, 0, 0])
    a = math.radians(TILT); P = lambda x, y, z: (x, LIFT+y*math.cos(a)-z*math.sin(a), y*math.sin(a)+z*math.cos(a))
    TU, PAD = "#2a2c31", "#4a4e56"
    bar = lambda n, p, q, r=.95, c=TU: rod(n, p, q, r, c, round=1)
    yoke = P(0, -2.0, -3.6); top = P(0, 33, -3.9)
    stand = [grp("side", [bar("front_leg", (15.5, 1.1, 10.5), yoke), cz("foot_f", [15.5, 1.1, 10.5], 1.1, 2.6, PAD, .5), bar("rear_leg", (14.0, 1.1, -17), P(0, 14, -3.9)),
                          el("foot_r", [14.0, 1.1, -17], [2.6, 2.2, 3.0], PAD), bar("arm", P(1, -1.9, -3.6), P(9.0, -.9, -3.4)), bar("arm_f", P(9.0, -.9, -3.4), P(9.6, .4, 3.6)),
                          bar("lip", P(9.6, .4, 3.6), P(9.8, 3.0, 4.3)), bar("sleeve", P(9.1, -.8, -3), P(9.55, .3, 3.0), 1.45, PAD)], mirror="x"),
             bar("spine", yoke, top, 1.1), bar("brace", (9.5, 4.0, 5.6), (-9.5, 4.0, 5.6), .7), cz("hub", [yoke[0], yoke[1], yoke[2]], 2.0, 2.6, TU, .25),
             bar("neck_rest", P(-3.0, 33, -3.6), P(3.0, 33, -3.6), 1.5, PAD)]
    tg = T("electric_guitar", ["guitar"], {"Wood": "wood", "Plastic_guard": "plastic", "Ebony": "ebony", "Steel": "steel", "Rubber_stand": "rubber"}, setting=["home"])
    return "everyday/props/instruments/electric_guitar", "Red double-cut electric guitar with soft-edged, contoured body, cream pickguard, three pickups, bridge with arm, three knobs, fretted neck with dot inlays, six-in-line headstock with tuners, leaning in an A stand.", tg, [
        lay("Wood", [G("guitar", body)], .25, 0, .01), lay("Plastic_guard", [G("guitar", [*guard, *pick, *inlay, board[1]])], .3, 0, .01),
        lay("Ebony", [G("guitar", [board[0]])], .6, 0, .01), lay("Steel", [G("guitar", [*steel, *frets])], .28, .75, .01), lay("Rubber_stand", stand, .75, 0, .01)]


# ================================================================ flagpole (metres)
@piece
def flagpole():
    CON, CON2, AL, DKS, GOLD, FL, FL2, ROPE = "#a7aaa8", "#8b8e8d", "#cfd6dc", "#59626b", "#f2b62c", "#f5821f", "#d9660f", "#ece2c4"
    con = [lathe("plinth", [0, .055, 0], [[.29, -.055], [.29, .035], [.27, .055]], CON), lathe("step", [0, .145, 0], [[.20, -.045], [.195, .025], [.17, .05]], CON2),
           bx("joint", [0, .06, 0], [.008, .2, .8], "#6e7170", mode="seam", blend=.008), bx("joint2", [0, .06, 0], [.8, .2, .008], "#6e7170", mode="seam", blend=.008)]
    st = [cy("flange", [0, .205, 0], .125, .03, DKS, .15), radial("bolts", [cy("washer", [.095, .01, 0], .022, .012, AL), cy("nut", [.095, .025, 0], .014, .028, DKS, .2)], [0, .215, 0], 6, "y"),
          lathe("boot", [0, .29, 0], [[.078, -.075], [.075, -.03], [.052, .02], [.047, .075]], AL),
          lathe("pole", [0, 1.60, 0], [[.046, -1.30], [.038, 0], [.028, 1.30]], AL), cy("joint_ring", [0, 1.55, 0], .046, .045, DKS, .3),
          cy("truck", [0, 2.905, 0], .042, .05, DKS, .2), cy("neck", [0, 2.945, 0], .018, .05, GOLD), lathe("saucer", [0, 2.965, 0], [[.02, -.012], [.04, -.002], [.02, .012]], GOLD),
          el("knob", [0, 3.035, 0], [.135, .135, .135], GOLD),
          grp("pulley", [bx("arm", [.045, 0, 0], [.07, .022, .034], DKS, .2), cz("wheel", [.078, -.005, 0], .032, .02, AL, .3)], at=[0, 2.885, 0])]
    # cleat
    st += [bx("cleat_foot", [.046, 1.10, 0], [.024, .085, .036], DKS, .2), tube("cleat_horns", [(.065, 1.005, 0, .012), (.07, 1.05, 0, .016), (.07, 1.15, 0, .016), (.065, 1.195, 0, .012)], DKS)]
    # halyard: two falls and the turns on the cleat
    cl = [rod("fall_front", (.108, 2.88, .004), (.072, 1.16, .022), .012, ROPE, round=1), rod("fall_back", (.108, 2.88, -.008), (.072, 1.06, -.022), .012, ROPE, round=1),
          tube("wrap1", [(.07, 1.17, .02, .012), (.085, 1.12, .012, .012), (.078, 1.06, -.022, .012), (.06, 1.03, -.006, .012), (.076, 1.05, .022, .012), (.09, 1.11, 0, .012), (.074, 1.17, -.022, .012), (.06, 1.19, 0, .012)], ROPE),
          tube("tail", [(.078, 1.05, .022, .011), (.09, .93, .03, .011), (.075, .82, .02, .011), (.082, .75, .035, .011)], ROPE), el("tail_knot", [.082, .745, .035], [.04, .05, .04], ROPE)]
    # flag: tangent arcs make the wave, growing toward the fly
    th = math.radians(36); x = .072; side = 1; segs = []
    for i, ch in enumerate((.20, .27, .33, .34)):
        Rr = ch/(2*math.sin(th)); zc = -side*Rr*math.cos(th); xm = x+ch/2; t = .024 if i else .034
        segs.append(grp(f"wave{i}", [cy("o", [xm, 2.5, zc], Rr+t/2, 1.2, FL if side > 0 else FL2), sub(cy("i", [xm, 2.5, zc], Rr-t/2, 1.4, FL if side > 0 else FL2)),
                                     cut(box("clip", R([xm, 2.5, side*.25]), R([ch+.006, 1.2, .5]), FL if side > 0 else FL2))]))
        x += ch; side = -side
    flag = [grp("cloth", segs),
            cut(cz("top_edge", [.20, -1.35, 0], 4.20, 1, FL)),            # sags toward the fly
            sub(cz("bot_edge", [.95, -.99, 0], 3.12+.02, 1, FL))]
    flag = [grp("Flag", flag)]
    cl += flag
    cl += [rod("sleeve", (.085, 2.16, 0), (.085, 2.845, 0), .024, FL2, round=.3), el("toggle_top", [.098, 2.835, 0], [.045, .045, .045], ROPE), el("toggle_bot", [.098, 2.175, 0], [.045, .045, .045], ROPE),
           tube("lace", [(.10, 2.85, 0, .012), (.108, 2.885, 0, .012)], ROPE)]
    tg = T("flagpole", ["flag", "flag pole"], {"Concrete": "concrete", "Steel": "steel", "Cloth": "cloth"}, setting=["school", "town"])
    return "everyday/props/garden/flagpole", "Tapered pole on a bolted flange and stepped concrete foot, golden knob, pulley, halyard tied off on a cleat, orange flag waving.", tg, [
        lay("Concrete", con, .85), lay("Steel", st, .35, .6), lay("Cloth", cl, .8)]


# ================================================================ heart (cm)
@piece
def heart():
    RED = "#d81f33"
    ang = math.atan2(7.2, 18.5); axis = V(math.sin(ang), math.cos(ang), 0)
    r0, h0 = 7.55, 19.8
    prof = [(0, 0), (.7, .95), (2.5, 2.4), (5.5, 4.0), (10, 5.85), (15, 7.15)]+[(h0+r0*math.sin(math.radians(t)), r0*math.cos(math.radians(t))) for t in (0, 15, 30, 45, 60, 72, 82, 90)]
    prof = [(round(h, 3), round(max(0, r), 3)) for h, r in prof]
    mid = prof[-1][0]/2; at = V(0, .55, 0)+axis*mid
    k = [lathe("lobe_r", R(at), [[r, round(h-mid, 3)] for h, r in prof], RED, rotate=R([0, 0, -math.degrees(ang)]))]
    k.append(lathe("lobe_l", R(at*V(-1, 1, 1)), k[0]["profile"], RED, rotate=R([0, 0, math.degrees(ang)]), blend=1.5))
    k += [lathe("fill", [0, 9.4, 0], [[0, -7.6], [3.0, -5], [5.6, -.5], [6.6, 3.5], [5.4, 6.6], [0, 8.6]], RED, blend=2.2),
          cut(el("pillow", [0, 14.0, 0], [46, 50, 13.4], RED), blend=3.5),
          bx("parting", [0, 14, 0], [60, 60, .22], "#a9131f", mode="seam", blend=.16)]
    tg = T("heart", ["love heart", "valentine"], {"Enamel": "enamel"}, setting=["home"])
    return "everyday/props/decor/heart", "Puffy enamelled heart with a clear cleft and point, cushioned faces that round off into a soft edge with a fine parting line.", tg, [lay("Enamel", k, .16, .05, .01)]


# ================================================================ banana (cm)
@piece
def banana():
    Y, Y2, GR, BR, DK = "#f7cf2a", "#e9b81d", "#a9ad35", "#6b4a1d", "#2e1d0d"
    Rb = 12.6
    # along the arc: angle (deg; + toward the stem at -z), radius
    prof = [(-44, .62), (-38, 1.12), (-28, 1.66), (-15, 1.98), (0, 2.07), (14, 1.99), (27, 1.70), (36, 1.25), (43, .92)]
    def P(a, lift=0, side=0, r0=2.06):
        t = math.radians(a); c = V(0, Rb+r0-Rb*math.cos(t), -Rb*math.sin(t)); n = V(0, math.cos(t), math.sin(t))  # n: toward the bend's centre
        return c+n*lift+V(side, 0, 0)
    k = [tube("core", [(*P(a), r*.90) for a, r in prof], Y)]
    # five edges: two on the outer curve, two on the flanks, one along the inner curve
    for i, ang in enumerate((90, 162, 234, 306, 18)):
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        k.append(tube(f"edge{i}", [(*P(a, .70*r*sa, .70*r*ca), r*.34) for a, r in prof], Y, .85))
    neck = [tube("neck", [(*P(36), 1.22), (*P(43, .05), .92), (*P(49, .1), .72), (*P(54, .15), .66)], GR, .55)]
    k += neck
    k += [tube("tip_neck", [(*P(-40), .92), (*P(-45.5), .55), (*P(-48), .42)], GR, .35), el("tip", P(-48.3), [.78, .66, .72], DK, blend=.2)]
    stem = [tube("stalk", [(*P(53, .15), .70), (*P(58, .22), .62), (*P(62.5, .2), .72)], BR),
            sub(box("end_cut", R(P(65.4, .2)), [3, 3, 1.1], BR, rotate=[64, 0, 0])),
            cy("scar", R(P(62.55, .2)), .66, .5, "#8a6a3a", .3, rotate=[-28, 0, 0])]
    tg = T("banana", ["plantain", "fruit"], {"Fruit": "fruit", "Wood_stem": "wood"}, setting=["kitchen"])
    return "food/props/food/banana", "Banana lying on its curve: five soft facets with fine ridges, neck tapering to a cut stalk, small dark blossom tip.", tg, [
        lay("Fruit", k, .45, 0, .01), lay("Wood_stem", stem, .75, 0, .01)]


# ================================================================ candy (cm)
@piece
def candy():
    COL = ["#ef3d4b", "#fff3da", "#ffb31f", "#fff3da", "#35b3a6", "#fff3da", "#ec5aa0", "#fff3da", "#7b62c9", "#fff3da", "#69b83c", "#fff3da"]
    yc = 2.0; n = len(COL); D = [5.0, 4.0, 4.0]
    wr = []
    for i, c in enumerate(COL):
        a = 2*math.pi*i/n; da = 2*math.pi/n; g = 1.0 if i % 2 == 0 else .965
        def half(nm, ang, sgn):    # half space beyond the radial plane at `ang` (about x)
            nr = V(0, -math.sin(ang), math.cos(ang))*sgn
            return box(nm, R(nr*5+V(0, yc, 0)), [12, 10, 10], c, rotate=euler(basis(nr, (1, 0, 0))), mode="intersect")
        wr.append(grp(f"stripe{i}", [el("skin", [0, yc, 0], [D[0]*(1 if g == 1 else .99), D[1]*g, D[2]*g], c), half("from", a-.015, 1), half("to", a+da+.015, -1)]))
    PAPER, PAP2 = "#ef3d4b", "#ff7680"
    ends = []
    # neck: pinched paper with twisted ridges
    ends += [lathe("neck", [2.85, yc, 0], [[.95, -.62], [.50, -.2], [.42, 0], [.56, .28], [.66, .5]], PAPER, rotate=[0, 0, -90])]
    for j in range(5):
        a0 = 2*math.pi*j/5
        pts = [(x, yc+math.cos(a0+t)*r, math.sin(a0+t)*r, w) for x, r, t, w in ((2.2, .74, 0, .06), (2.5, .55, .7, .11), (2.85, .43, 1.6, .12), (3.3, .55, 2.4, .08))]
        ends.append(tube(f"twist{j}", pts, PAP2 if j % 2 else "#fff3da", .05))
    # fan: accordion pleats opening from the neck, the fan's plane leaning toward the viewer
    tilt = math.radians(38); u = V(1, 0, 0); v = V(0, math.sin(tilt), -math.cos(tilt)); w = np.cross(u, v)
    apex = V(3.0, yc, 0); m = 9; spread = math.radians(84)
    FANC = ["#ef3d4b", "#fff3da", "#ffb31f", "#ff7680", "#35b3a6", "#fff3da", "#ec5aa0", "#ffb31f", "#ef3d4b"]
    def rim(i):
        f = i/m-.5; a = f*spread; ln = 2.35-.35*abs(f)+(.12 if i % 2 else -.06); lift = (.36 if i % 2 else -.36)
        return apex+u*(math.cos(a)*ln)+v*(math.sin(a)*ln*1.08)+w*lift
    for i in range(m):
        a, b = rim(i), rim(i+1); e = (a+b)/2; d = e-apex
        nr = np.cross(a-apex, b-apex); l = np.linalg.norm(d); width = np.linalg.norm(b-a)+.14
        ends.append(box(f"pleat{i}", R((apex+e)/2), R([width, l+.1, .17]), FANC[i], cone=.78, rotate=euler(basis(-d, nr)), round=.2))
    ends += [tube(f"hem{i}", [(*rim(i), .075), (*rim(i+1), .075)], FANC[i]) for i in range(m)]
    for j in range(8):
        a = 2*math.pi*(j+.35)/8; pts = []
        for t, rr in ((.0, .16), (.5, .09), (1.0, .02)):
            x = 2.45-(.55+.2*(j % 3))*t; rq = max(.55, 2.0*math.sqrt(max(0, 1-(x/2.5)**2))+.02)
            pts.append((x, yc+math.cos(a)*rq, math.sin(a)*rq, rr))
        wr.append(tube(f"crease{j}", pts, "#d9d0bc", .1, mode="sub", mirror="x"))
    wr.append(grp("ends", ends, mirror="x"))
    sugar = [el("sweet", [0, yc, 0], [4.3, 3.3, 3.3], "#ffb347")]
    tg = T("candy", ["sweet", "sweets", "bonbon"], {"Sugar": "sugar", "Paper_wrapper": {"material": "paper", "hollow": True}}, setting=["kitchen"])
    return "food/props/food/candy", "Wrapped sweet: a plump body in stripes of many colours, the paper creased into two twisted necks that open into pleated fans.", tg, [
        lay("Sugar", sugar, .2, 0, .01), lay("Paper_wrapper", wr, .28, .08, .01)]


# ================================================================ rose (cm), lying on its stem, head to +x
@piece
def rose():
    REDS = ["#8f0719", "#b00b22", "#c80f27", "#d8152e", "#c10d25", "#e01d36"]
    G, G2, GL, GD, TH = "#3f7d2b", "#5a9436", "#2f7a2c", "#245c24", "#8a5a34"
    head = [lathe("heart_of", [0, 2.6, 0], [[.3, -2.2], [1.0, -.8], [1.0, 1.2], [.72, 2.0], [.35, 2.35], [0, 2.45]], REDS[0])]
    # spiral furled centre
    for j, (r0, a0, y0) in enumerate(((.25, 0, 5.15), (.55, 150, 4.95))):
        pts = [(r*math.sin(a), y0-.25*t, r*math.cos(a), .17) for t in np.linspace(0, 1, 7) for a, r in [(math.radians(a0+320*t), r0+.55*t)]]
        head.append(tube(f"furl{j}", pts, REDS[5-j]))
    N = 17
    def petal(i, Rs, Ry, W, vc, H, az, tilt, col):
        t = .24 if i < 11 else .28
        shell = [el("o", [0, Ry, 0], [2*Rs, 2*Ry, 2*Rs], col), sub(el("i", [0, Ry, 0], [2*(Rs-t), 2*(Ry-t), 2*(Rs-t)], col)),
                 cut(S("cylinder", "win", [0, vc, 5], [2*W, 10, 2*H], col, axis="z")), ]
        rim = []
        for a in np.linspace(8, 172, 9):
            u = W*math.cos(math.radians(a))*.98; v = vc+H*math.sin(math.radians(a))*.99; q = 1-(u/(Rs-t/2))**2-((v-Ry)/(Ry-t/2))**2
            if q < 0: continue
            n_ = math.sqrt(q)*(Rs-t/2); flare = .30*math.sin(math.radians(a))**6*(1 if i > 7 else .3)
            rim.append((u, v-flare*.25, n_+flare, .11 if i < 11 else .14))
        k = [grp("cup", shell)]
        if len(rim) > 2: k.append(tube("roll", rim, "#de1f38" if i > 4 else col, .2))
        return grp(f"petal{i}", k, rotate=R([tilt, az, 0]))
    for i in range(N):
        f = i/(N-1); az = (i*137.5+20) % 360; e = f**1.1
        Rs = 1.3+2.9*e; Ry = 3.3-.3*f; top = 5.55-1.25*f**1.6+(.18 if i % 3 == 0 else -.05)
        vc = 1.9+.3*f; H = top-vc; W = min(Rs*.93, 3.6); tilt = 2+34*max(0, f-.35)**1.2/(.65**1.2)
        head.append(petal(i, Rs, Ry, W, vc, H, az, tilt, REDS[1+(i % 4)]))
    head.append(el("base", [0, 1.0, 0], [3.0, 2.2, 3.0], REDS[1]))
    # sepals and hip, green, in the same frame
    cup = [el("hip", [0, -.1, 0], [2.3, 2.6, 2.3], G), lathe("neck", [0, -1.7, 0], [[.45, -1.0], [.55, .1], [1.0, 1.0]], G)]
    for j in range(5):
        a = math.radians(72*j+10); d = V(math.sin(a), 0, math.cos(a)); L_ = 6.0+(j % 3)*.5
        pts = [(*(d*.8+V(0, .2, 0)), .55), (*(d*2.6+V(0, .6, 0)), .50), (*(d*4.2+V(0, 1.1+.3*(j % 2), 0)), .28), (*(d*(L_*.86)+V(0, .7+.9*(j % 2), 0)), .06)]
        cup.append(tube(f"sepal{j}", pts, G2 if j % 2 else G, .15))
    ax = unit(V(.72, .66, .22)); M = basis(ax, (0, 0, 1)); base = V(9.0, 4.3, .3)
    flower = [put("head", M, base, head)]; green = [put("calyx", M, base, cup)]
    # stem: down from the head and along the table, thorns
    stem = [(9.0-ax[0]*1.8, 4.3-ax[1]*1.8, .3-ax[2]*1.8, .52), (6.2, 1.5, -.15, .48), (3, .62, -.35, .47), (-3, .52, .15, .48), (-9, .55, .55, .50), (-15, .50, .35, .47), (-19, .50, -.1, .46)]
    green.append(tube("stem", stem, G))
    green.append(el("cut_end", [-19.0, .5, -.1], [.45, .92, .92], "#b7c27a"))
    for j, (x, z, ang, lean) in enumerate(((3.6, -.33, 40, 1), (.4, -.15, -60, -1), (-4.6, .25, 70, 1), (-8.3, .52, -35, -1), (-12.6, .48, 20, 1), (-16.2, .25, -75, -1))):
        a = math.radians(ang); d = V(0, math.cos(a), math.sin(a)); p0 = V(x, .55, z)+d*.3
        green.append(tube(f"thorn{j}", [(*p0, .30), (*(p0+d*.5+V(-.15, 0, 0)), .16), (*(p0+d*.85+V(-.45, 0, 0)), .03)], TH if j % 2 else "#9a6a3a", .08))
    # leaves: stalk, blade folded on its midrib, saw teeth, veins
    leaves = []
    def leaf(n, at, yaw, L_, W, fold, pitch):
        half = []
        def blade(side):
            a, b = L_/2, W; Rr = (a*a+b*b)/(2*b)
            k = [S("cylinder", "arc", [a, 0, side*(b-Rr)], [2*Rr, .34, 2*Rr], GL), cut(box("half", [a, 0, side*5], [L_+1, 2, 10], GL))]
            for m in range(1, 9):
                x = L_*m/9.2+.25; zz = math.sqrt(max(0, Rr*Rr-(x-a)**2))+b-Rr
                if zz > .25: k.append(sub(cy(f"tooth{m}", [x+.2, 0, side*(zz+.19)], .36, 2, GL)))
            for m in range(4):
                x = 1.0+m*L_*.17; zz = math.sqrt(max(0, Rr*Rr-(x+1.3-a)**2))+b-Rr
                k.append(sub(tube(f"vein{m}", [(x, .25, side*.12, .09), (x+.8, .24, side*zz*.5, .08), (x+1.5, .2, side*zz*.82, .04)], GD, .05)))
            return grp(f"side{side}", k, rotate=R([-side*fold, 0, 0]))
        k = [blade(1), blade(-1), tube("midrib", [(-.4, .06, 0, .22), (L_*.5, .12, 0, .16), (L_*.93, .06, 0, .07)], "#7fae4a", .05)]
        return grp(n, k, at=R(at), rotate=R([0, yaw, pitch]))
    for n, x, z, yaw, L_, W, pitch in (("leaf_a", -2.6, .05, -58, 9.8, 3.5, 3), ("leaf_b", -8.6, .55, 55, 8.8, 3.1, 3)):
        a = math.radians(yaw); d = V(math.cos(a), 0, -math.sin(a)); s0 = V(x, .55, z); s1 = s0+d*2.6+V(.0, .25, 0)
        green.append(tube(n+"_stalk", [(*s0, .30), (*(s0+d*1.3+V(0, .2, 0)), .24), (*s1, .2)], G, .1))
        leaves.append(leaf(n, s1-d*.1+V(0, .05, 0), yaw, L_, W, 13, pitch))
        green.append(tube(n+"_petiole", [(*s1, .2), (*(s1+d*.6), .17)], G))
    tg = T("rose", ["red rose", "flower"], {"Flower": "flower", "Plant_stem": "plant", "Leaf": "leaf"}, setting=["home"])
    return "everyday/props/nature/rose", "Red rose lying on its stem: furled centre, spiral of cupped petals with rolled rims opening outward, hip and five sepals, thorny stem, two toothed leaves with mid rib and veins.", tg, [
        lay("Flower", flower, .55, 0, .01), lay("Plant_stem", green, .6, 0, .01), lay("Leaf", leaves, .6, 0, .01)]


# ================================================================ cloud (cm)
@piece
def cloud():
    W0, W1 = "#f7f9fc", "#d9e3f0"
    rng = random.Random(11)
    big_ = [(-44, 16, 0, 19), (-22, 24, 2, 25), (3, 31, -2, 29), (27, 22, 3, 24), (47, 14, -1, 17), (-6, 16, 10, 22), (16, 15, -12, 20), (-30, 14, -10, 18), (34, 12, 12, 15), (-58, 10, 2, 11), (61, 9, 1, 10)]
    balls = list(big_)
    def outside(p, r, skip):
        return all(np.linalg.norm(p-V(q[:3])) > q[3]-r*.25 for i, q in enumerate(balls) if i != skip)
    def grow(parents, n, lo, hi, out):
        made = 0; tries = 0
        while made < n and tries < 4000:
            tries += 1; i = rng.choice(parents); q = balls[i]; r = rng.uniform(lo, hi)*q[3]
            d = unit(V(rng.gauss(0, 1), rng.gauss(.35, .9), rng.gauss(0, 1)))
            p = V(q[:3])+d*(q[3]-r*out)
            if p[1] < 7 or not outside(p, r, i): continue
            balls.append((*p, r)); made += 1
        return list(range(len(balls)-made, len(balls)))
    mid = grow(list(range(9)), 34, .42, .66, .70)
    grow(mid+list(range(5)), 36, .34, .52, .66)
    k = [el(f"puff{i}", q[:3], [2*q[3]*(1.06 if i < 11 else 1), 2*q[3]*(.93 if i % 3 else 1.0), 2*q[3]], W0, blend=4.0 if i < 11 else (2.4 if q[3] > 8 else 1.3)) for i, q in enumerate(balls)]
    k += [cut(bx("floor", [0, 42, 0], [200, 72, 120], W1), blend=5.0)]
    k = [grp("Puffs", k, at=[0, -6, 0])]
    tg = T("cloud", ["clouds", "fluffy cloud"], {"Cloth": "cloth"}, setting=["garden"])
    return "everyday/props/nature/cloud", "Cumulus cloud of many puffs in three sizes piled into a tall off-centre crown with low shoulders and a soft flat underside.", tg, [lay("Cloth", k, .95, 0, .01)]


# ================================================================ sandwich (cm): triangle half, cut face to +z
@piece
def sandwich():
    CRUMB, PORE, CRUST, CRUST2 = "#f6deaa", "#dcb676", "#b8722e", "#9d5c22"
    rng = random.Random(5)
    Z = 3.3; H = 6.6                                   # front (cut) face, half width of the long side
    def tri(n, g, y0, y1, c, rnd=.25, blend=.25, zf=None, dx=0):
        """Right triangle: long side at z = Z, its point at z = Z - H; grown by g."""
        side = (H+g)*math.sqrt(2)
        return grp(n, [bx("dia", [dx, (y0+y1)/2, Z], [side, y1-y0, side], c, rnd, rotate=[0, 45, 0]), cut(bx("front", [dx, (y0+y1)/2, (Z if zf is None else zf)-6], [30, y1-y0+2, 12], c), blend=blend)])
    def slice_(n, y0, y1, dome=0):
        ym = (y0+y1)/2
        k = [tri("crumb", -.28, y0, y1, CRUMB, .28)]
        if dome: k.append(grp("dome", [el("d", [0, y1-.15, .55], [11.0, 1.5, 6.6], CRUMB), cut(tri("lim", -.55, y1-1, y1+2, CRUMB, .1))], blend=.6))
        cr = [tri("o", .02, y0-.04, y1+.04, CRUST, .42, .2, zf=Z-.12), sub(tri("i", -.42, y0-1, y1+1, CRUMB, .2))]
        k.append(grp("Crust", cr))
        pores = []
        for i in range(26):                              # holes in the cut face and the top
            if i < 14:
                pores.append(sub(el(f"p{i}", [rng.uniform(-5.2, 5.2), rng.uniform(y0+.3, y1-.3), Z+.03], [rng.uniform(.25, .6), rng.uniform(.16, .3), .34], PORE)))
            elif dome or i < 18:
                x = rng.uniform(-4, 4); z = rng.uniform(Z-5.0, Z-.5)
                if abs(x) > (z-(Z-H))*.75: x *= .4
                q = 1-(x/5.5)**2-((z-.55)/3.3)**2; yt = y1-.15+.75*math.sqrt(max(0, q)) if dome else y1
                pores.append(sub(el(f"p{i}", [x, max(y1, yt)+.02, z], [rng.uniform(.2, .5), .24, rng.uniform(.2, .45)], PORE)))
        return grp(n, [grp("loaf", k), *pores])
    bread = [slice_("bottom", 0, 1.45), slice_("top", 4.55, 6.05, dome=1)]
    # ruffled lettuce: crinkled leaves all round, standing out differently
    def frill(n, y, over, count, cols, seed):
        r = random.Random(seed); k = [tri("core", -.3, y-.22, y+.22, cols[0], .4)]
        path = []                                        # the outline: front, right side, left side
        for t in np.linspace(.04, .96, count): path.append((V(-H+2*H*t, y, Z), V(0, 0, 1)))
        for t in np.linspace(.12, .85, count//2):
            path.append((V(H*(1-t), y, Z-H*t), unit(V(1, 0, -1)))); path.append((V(-H*(1-t), y, Z-H*t), unit(V(-1, 0, -1))))
        for i, (p, nr) in enumerate(path):
            o = over*r.uniform(.35, 1.0); c = p+nr*(o-.75)+V(0, r.uniform(-.18, .18), 0); yaw = math.degrees(math.atan2(nr[0], nr[2]))
            k.append(el(f"leaf{i}", c, [r.uniform(1.5, 2.4), r.uniform(.30, .45), 1.6], cols[i % len(cols)], rotate=R([r.uniform(-4, 26), yaw+r.uniform(-18, 18), r.uniform(-24, 24)]), blend=.10))
            e = p+nr*(o+.02); tang = np.cross(nr, (0, 1, 0))
            pts = [(*(e+tang*(q*.95)+V(0, r.uniform(.12, .38)*(-1)**(j+i)-.12, 0)-nr*(.22*abs(q))), .13) for j, q in enumerate((-1, -.5, 0, .5, 1))]
            k.append(tube(f"edge{i}", pts, "#a5df55", .22))
        return grp(n, k)
    green = [frill("lettuce_low", 1.75, .75, 9, ["#5fae2b", "#76c236", "#4f9a24"], 2), frill("lettuce_high", 4.35, .55, 8, ["#76c236", "#5fae2b", "#86cc3f"], 8)]
    # ham: thin folded sheets doubled over at the front
    PINK, PINK2 = "#ee9391", "#f7b2aa"
    ham = [tri("ham_core", -.35, 2.0, 2.62, PINK, .5)]
    for i, (x, w, y, out, tilt, yaw) in enumerate(((-3.9, 3.2, 2.30, .12, 5, -6), (-.8, 3.5, 2.20, .28, -4, 4), (2.4, 3.0, 2.34, .08, 6, -5), (4.6, 2.0, 2.25, .04, -7, 9))):
        c = PINK2 if i % 2 else PINK
        ham.append(grp(f"fold{i}", [cx("roll", [0, 0, 0], .42, w, c, .45), sub(cx("in", [0, 0, -.14], .21, w+1, "#d87476", .2)), bx("flap_top", [0, .30, -1.0], [w, .22, 2.0], c, .5), bx("flap_low", [.15, -.30, -1.0], [w*.96, .22, 2.0], c, .5)],
                       at=[x, y, Z+out-.35], rotate=[0, yaw, tilt]))
    ham.append(grp("side_folds", [rod("side", (4.9, 2.3, 1.45), (1.0, 2.3, -2.6), .34, PINK2, round=1)], mirror="x"))
    # cheese: a slice with a corner hanging out over the front and one at the side
    CH = "#ffc52e"
    cheese = [tri("sheet", -.15, 2.68, 3.08, CH, .2),
              grp("corner", [bx("flat", [0, 0, 0], [2.9, .46, 2.9], CH, .4, rotate=[0, 45, 0]), cut(bx("half", [0, 0, 1.6], [8, 2, 3.2], CH), blend=.2)], at=[-2.1, 2.88, Z+.02], rotate=[38, -5, 4]),
              grp("corner_r", [bx("flat", [0, 0, 0], [2.3, .46, 2.3], CH, .4, rotate=[0, 45, 0]), cut(bx("half", [0, 0, 1.4], [8, 2, 2.8], CH), blend=.2)], at=[3.5, 2.88, Z-.12], rotate=[36, 16, -6])]
    # tomato slices, flat rounds lying in the filling and showing their faces at the edges
    TOM, TOM2, SEED = "#e0342a", "#f4705a", "#f7d28a"
    tom = [tri("tom_core", -1.7, 3.0, 4.2, "#b9261f", .25)]
    for i, (x, z, rr, y, tx, tz) in enumerate(((-3.1, 1.75, 1.95, 3.58, 6, -4), (.55, 2.2, 2.05, 3.74, 9, 3), (3.5, 1.3, 1.8, 3.55, 4, 7), (-.4, -.6, 1.6, 3.55, -3, -2))):
        k = [cy("skin", [0, 0, 0], rr, .66, TOM, .45), sub(cy("face", [0, .42, 0], rr-.28, .30, TOM2, .2)), cy("flesh", [0, .2, 0], rr-.33, .14, TOM2, .3), cy("core", [0, .24, 0], rr*.2, .14, "#f8a58a", .5),
             radial("pockets", [el("pocket", [rr*.5, 0, 0], [rr*.42, .2, rr*.58], "#c92a22"), el("seed", [rr*.55, .08, .12], [.22, .14, .16], SEED), el("seed2", [rr*.45, .08, -.2], [.2, .13, .15], SEED)], [0, .27, 0], 5, "y")]
        tom.append(grp(f"slice{i}", k, at=[x, y, z], rotate=[tx, 0, tz]))
    tg = T("sandwich", ["sarnie", "sub", "club sandwich"], {"Bread": "bread", "Vegetable_lettuce": "vegetable", "Meat_ham": "meat", "Cheese": "cheese", "Vegetable_tomato": "vegetable"}, setting=["kitchen"])
    return "food/props/food/sandwich", "Triangle half sandwich: two slices of bread with crust and crumb, the top domed, ruffled lettuce, folded ham, cheese with hanging corners and tomato slices, each reaching out differently.", tg, [
        lay("Bread", bread, .85, 0, .01), lay("Vegetable_lettuce", green, .65, 0, .01), lay("Meat_ham", ham, .55, 0, .01), lay("Cheese", cheese, .45, 0, .01), lay("Vegetable_tomato", tom, .35, 0, .01)]


# ================================================================ buildings: helpers (metres)
def heart_relief(n, at, a, d, c, yaw=0):
    """A heart standing d proud: a turned square with two discs on its upper edges. a: side of the square."""
    k = a/math.sqrt(2)/2
    return grp(n, [bx("square", [0, 0, 0], [a, a, d], c, rotate=[0, 0, 45]), cz("lobe_r", [k, k, 0], a/2, d, c), cz("lobe_l", [-k, k, 0], a/2, d, c)], at=R(at), rotate=[0, yaw, 0])
def facing(n, kids, at, yaw, **k): return grp(n, kids, at=R(at), rotate=[0, yaw, 0], **k)

# ================================================================ hospital
@piece
def hospital():
    WH, WH2, TRIM, DARK, ROOF, PAVE, PAVE2, RED, FR, GL, MET, MET2 = "#f1f3f4", "#e2e6e9", "#c3cbd1", "#44505a", "#9aa2a8", "#b7b6b0", "#9d9c96", "#d8313f", "#dfe6ea", "#4c86b4", "#aab2b8", "#6d767e"
    con, frm, gls = [], [], []
    B = .18                                                                  # paving top
    con += [bx("ground", [0, B/2, .4], [19.0, B, 11.6], PAVE, .02), bx("ground_joints", [0, B, .4], [1.3, .06, 14], PAVE2, mode="seam", blend=.025, repeat=lin(14, 1, 1, 1.37, 0, 0))]
    # masses: the middle block, two wings coming forward, the head house
    CF, WF, BK = 1.6, 3.6, -4.2                                              # front of centre, of wings, back
    HC, HW = 9.3, 8.5
    con += [bx("centre", [0, B+HC/2, (CF+BK)/2], [8.0, HC, CF-BK], WH), bx("wing", [6.3, B+HW/2, (WF+BK)/2], [4.8, HW, WF-BK], WH, mirror="x"),
            bx("head", [0, B+HC+1.0, -.4], [4.2, 2.0, 3.4], WH)]
    openings = []
    def window_band(name, at, width, height, yaw, bays):
        """A ribbon window: recess in the wall, glass set back, sill, head and mullions. Local +z out of the wall."""
        openings.append(facing(name+"_cut", [bx("hole", [0, 0, 0], [width, height, .5], DARK)], at, yaw, mode="sub"))
        frm.append(facing(name+"_frame", [bx("sill", [0, -height/2-.05, .02], [width+.24, .12, .20], TRIM), bx("lintel", [0, height/2+.04, -.01], [width+.16, .09, .12], FR),
                                          bx("jamb", [width/2-.02, 0, -.08], [.09, height, .20], FR, mirror="x"),
                                          bx("mullion", [0, 0, -.14], [.08, height, .10], FR, repeat=lin(bays-1, 1, 1, width/bays, 0, 0)),
                                          bx("transom", [0, height*.18, -.16], [width, .06, .08], FR)], at, yaw))
        gls.append(facing(name+"_glass", [bx("pane", [0, 0, -.21], [width+.02, height+.02, .05], GL)], at, yaw))
    FL = [B+1.55, B+4.25, B+6.95]                                            # window middles per floor
    for i, y in enumerate(FL):
        for sg in (1, -1):
            window_band(f"wf{i}{sg}", (sg*6.45, y, WF), 3.3, 1.35, 0, 4)
            window_band(f"ws{i}{sg}", (sg*8.7, y, -.4), 6.4, 1.35, sg*90, 7)
            if i: window_band(f"wi{i}{sg}", (sg*3.9, y, 2.6), 1.3, 1.35, -sg*90, 2)
        if i: window_band(f"cf{i}", (0, y, CF), 6.6, 1.35, 0, 8)
        window_band(f"back{i}", (0, y, BK), 6.8, 1.35, 180, 8)
        for sg in (1, -1): window_band(f"wb{i}{sg}", (sg*6.3, y, BK), 3.6, 1.35, 180, 4)
    # stair windows: tall glazed slots near the outer corners of the wings
    for sg in (1, -1):
        window_band(f"slot{sg}", (sg*8.7, B+4.35, 3.0), .7, 6.9, sg*90, 2)
    window_band("head_back", (0, B+HC+1.0, -2.1), 2.6, .8, 180, 4)
    # entrance opening and hall
    openings.append(grp("door_cut", [bx("hole", [0, B+1.25, CF], [3.2, 2.5, 1.0], "#2c353d")], mode="sub"))
    frm.append(grp("door_frame", [bx("jamb", [1.64, B+1.25, CF+.02], [.14, 2.5, .2], MET2, mirror="x"), bx("head", [0, B+2.55, CF+.02], [3.42, .14, .22], MET2), bx("track", [0, B+2.42, CF+.06], [3.2, .12, .14], MET)]))
    # floor ledges, parapets, plinth: rings round each mass
    def ring_(n, x, z, w, d, y, h, out, c, inner=None):
        return grp(n, [bx("o", [0, 0, 0], [w+2*out, h, d+2*out], c), sub(bx("i", [0, 0, 0], [w-2*(inner if inner is not None else .0), h+1, d-2*(inner or 0)], c))], at=[x, y, z])
    for sg in (1, -1):
        frm += [ring_(f"wing_par{sg}", sg*6.3, (WF+BK)/2, 4.8, WF-BK, B+HW+.17, .38, .08, TRIM, .2), ring_(f"wing_plinth{sg}", sg*6.3, (WF+BK)/2, 4.8, WF-BK, B+.2, .4, .06, TRIM, .1)]
    frm += [ring_("centre_par", 0, (CF+BK)/2, 8.0, CF-BK, B+HC+.17, .38, .08, TRIM, .2), ring_("head_par", 0, -.4, 4.2, 3.4, B+HC+2.1, .3, .09, TRIM, .2)]
    con += [bx("floor_line", [0, B+2.8, 0], [30, .035, 30], "#b9c1c7", mode="seam", blend=.04), bx("floor_line2", [0, B+5.6, 0], [30, .035, 30], "#b9c1c7", mode="seam", blend=.04)]
    con += openings
    for x in (-6.3, 6.3):
        con += [bx(f"roof{x}", [x, B+HW+.02, (WF+BK)/2], [4.4, .06, WF-BK-.4], ROOF)]
    con += [bx("roof_c", [0, B+HC+.02, (CF+BK)/2], [7.6, .06, CF-BK-.4], ROOF), bx("roof_h", [0, B+HC+2.02, -.4], [3.8, .06, 3.0], ROOF)]
    # hearts in relief on the head house
    con += [heart_relief("heart_front", (0, B+HC+1.0, 1.3), .72, .16, RED), heart_relief("heart_r", (2.1, B+HC+1.0, -.4), .72, .16, RED, 90), heart_relief("heart_l", (-2.1, B+HC+1.0, -.4), .72, .16, RED, -90)]
    frm += [bx("plaque", [0, B+HC+.95, 1.31], [1.7, 1.55, .05], FR, .02), sub(bx("plaque_in", [0, B+HC+.95, 1.34], [1.5, 1.35, .05], FR))]
    # canopy: a half round roof on columns, with fascia
    half_ = lambda n, r, y0, h, c: grp(n, [cy("disc", [0, y0+h/2, CF], r, h, c), cut(bx("front", [0, y0+h/2, CF+5], [20, h+.1, 10], c))])
    frm += [half_("canopy", 3.25, B+2.85, .5, WH2), half_("canopy_lip", 3.36, B+3.3, .12, TRIM), half_("canopy_band", 3.3, B+2.98, .1, "#3f7fb5")]
    frm += [grp("canopy_cols", [cy("col", [2.45, B+1.45, CF+1.6], .14, 2.9, WH), cy("base", [2.45, B+.08, CF+1.6], .22, .18, MET2, .2), cy("cap", [2.45, B+2.8, CF+1.6], .22, .12, MET2, .2)], mirror="x"),
            cy("col_mid", [1.05, B+1.45, CF+2.85], .12, 2.9, WH, mirror="x"), heart_relief("heart_canopy", (0, B+3.1, CF+3.3), .26, .12, RED),
            half_("lights", .9, B+2.79, .08, "#fbf3c9")]
    con += [half_("step", 3.3, B, .09, PAVE2)]
    for sg in (1, -1):                                                       # planters with shrubs, bollards, benches
        frm += [bx(f"planter{sg}", [sg*3.55, B+.22, CF+2.75], [.85, .5, 1.3], TRIM, .08), cy(f"bollard{sg}", [sg*1.7, B+.38, 5.4], .11, .8, MET2, .5), cy(f"bollard2{sg}", [sg*2.7, B+.38, 5.4], .11, .8, MET2, .5)]
        frm += [el(f"shrub{sg}{j}", [sg*3.55+dx, B+.6+dy, CF+2.75+dz], [s_, s_*.85, s_], "#5f9a54", blend=.08) for j, (dx, dy, dz, s_) in enumerate(((0, .04, -.34, .66), (.05, .12, .08, .76), (-.04, 0, .42, .52)))]
    # roof plant: air units with fans, ducts, vents, a lift box
    def unit_(n, x, y, z, w, d, h, fans):
        k = [bx("case", [0, h/2+.12, 0], [w, h, d], MET, .06), bx("feet", [w/2-.15, .07, 0], [.14, .16, d*.9], MET2, mirror="x"),
             bx("louvre", [0, h*.45+.12, d/2], [w*.8, .045, .12], DARK, mode="sub", repeat=lin(1, 4, 1, 0, h*.14, 0))]
        for j in range(fans):
            fx = (j-(fans-1)/2)*w/fans
            k += [cy("shroud", [fx, h+.16, 0], min(w/fans, d)*.38, .1, MET2, .2), sub(cy("well", [fx, h+.24, 0], min(w/fans, d)*.30, .2, DARK)), cy("hub", [fx, h+.14, 0], .09, .1, MET)]
        return grp(n, k, at=[x, y, z])
    frm += [unit_("ac1", -6.6, B+HW, .9, 2.0, 1.2, .7, 2), unit_("ac2", -5.8, B+HW, -1.6, 1.1, 1.1, .6, 1), unit_("ac3", 6.5, B+HW, -.6, 2.2, 1.3, .75, 2), unit_("ac4", 2.9, B+HC, -2.8, 1.2, 1.0, .6, 1)]
    frm += [rod("duct", (-6.6, B+HW+.4, .2), (-6.6, B+HW+.4, -1.6), .22, MET, round=1), rod("pipe", (-6.6, B+HW+.4, -1.6), (-6.0, B+HW+.4, -1.6), .22, MET, round=1),
            grp("vents", [cy("stem", [0, .3, 0], .13, .6, MET2), lathe("hat", [0, .66, 0], [[.26, -.07], [.2, .03], [0, .1]], MET)], at=[6.0, B+HW, -3.0], repeat=lin(3, 1, 1, .8, 0, 0)),
            bx("lift", [-2.6, B+HC+.55, -2.9], [1.3, 1.1, 1.3], WH2, .03), bx("lift_cap", [-2.6, B+HC+1.14, -2.9], [1.45, .1, 1.45], TRIM)]
    # sliding doors
    def door(sg):
        x = sg*.79; k = [bx("pane", [x, B+1.19, CF-.12], [1.5, 2.28, .07], GL), bx("stile", [x+.72, B+1.19, CF-.12], [.08, 2.3, .11], MET), bx("stile2", [x-.72, B+1.19, CF-.12], [.08, 2.3, .11], MET),
                         bx("rail", [x, B+2.29, CF-.12], [1.5, .10, .11], MET), bx("rail2", [x, B+.11, CF-.12], [1.5, .16, .11], MET), bx("grip", [sg*.14, B+1.15, CF-.05], [.05, .55, .09], "#e8edf0", .4)]
        return grp("leaf", k)
    tg = T("hospital", ["clinic", "doctor's office"], {"Concrete": {"material": "concrete", "hollow": True}, "Concrete_frames": "concrete", "Clear_glass_windows": "clear_glass",
                                                      "Clear_glass_door_left": "clear_glass", "Clear_glass_door_right": "clear_glass"}, setting=["town"],
           parts={"door_left": {"layers": ["Clear_glass_door_left"], "joint": "slide", "pivot": [-.79, .3, CF-.12], "axis": [-1, 0, 0]},
                  "door_right": {"layers": ["Clear_glass_door_right"], "joint": "slide", "pivot": [.79, .3, CF-.12], "axis": [1, 0, 0]}})
    return "everyday/architecture/buildings/hospital", "White hospital: middle block with head house and two wings, framed ribbon windows set into the walls, tall stair windows, half-round canopy over sliding doors, roof air units and vents, hearts in relief.", tg, [
        lay("Concrete", con, .8), lay("Concrete_frames", frm, .65), lay("Clear_glass_windows", gls, .08, .2), lay("Clear_glass_door_left", [door(-1)], .08, .2), lay("Clear_glass_door_right", [door(1)], .08, .2)]


# ================================================================ hotel
@piece
def hotel():
    CR, CR2, ST, ST2, SL, SL2, DK, FR, GL, WOOD, BR, CLO, CLO2, WHT = "#ead7ae", "#dfc696", "#f4ead6", "#cbb995", "#5d6f85", "#4a5a6e", "#3b3a3c", "#fbf6ea", "#4f7f9e", "#7a4a2b", "#d9a83a", "#2f7d6d", "#c0282f", "#f2f2ee"
    pl, con, lum, gls, brs, clo, stl = [], [], [], [], [], [], []
    W, D, B = 9.0, 7.0, .2
    G, FH, N = 3.0, 2.2, 4                                                    # ground floor, storey, storeys above
    TOP = B+G+FH*N
    con += [bx("pavement", [0, B/2, .5], [10.4, B, 9.2], ST2, .03), bx("kerb_lines", [0, B, .5], [1.3, .05, 12], "#a8997c", mode="seam", blend=.025, repeat=lin(8, 1, 1, 1.28, 0, 0))]
    pl += [bx("body", [0, (B+TOP)/2, 0], [W, TOP-B, D], CR)]
    holes = []
    sides = [("f", 0, (0, 0, D/2), [-3.4, -1.7, 0, 1.7, 3.4]), ("b", 180, (0, 0, -D/2), [-3.4, -1.7, 0, 1.7, 3.4]), ("r", 90, (W/2, 0, 0), [-2.3, -.77, .77, 2.3]), ("l", -90, (-W/2, 0, 0), [-2.3, -.77, .77, 2.3])]
    for q, yaw, o, xs in sides:
        cuts, frames, panes, rails, bars = [], [], [], [], []
        n = len(xs); step = xs[1]-xs[0]
        # upper windows: one opening and one frame, repeated over bays and storeys
        ym = B+G+FH*N/2-FH/2+1.12
        rep = lin(n, N, 1, step, FH, 0)
        cuts.append(grp("up", [bx("hole", [0, 0, 0], [.92, 1.55, .44], DK)], at=[0, ym, 0], repeat=rep))
        frames.append(grp("trim", [grp("surround", [bx("o", [0, 0, .02], [1.14, 1.75, .12], FR), sub(bx("i", [0, 0, 0], [.9, 1.53, 1], FR))]), bx("sill", [0, -.9, .09], [1.28, .12, .22], ST),
                                   bx("hood", [0, .98, .08], [1.28, .13, .2], ST), bx("key", [0, .98, .13], [.18, .24, .16], ST2),
                                   bx("mullion", [0, 0, -.11], [.07, 1.55, .08], FR), bx("transom", [0, .3, -.11], [.92, .07, .08], FR)], at=[0, ym, 0], repeat=rep))
        panes.append(grp("glass", [bx("pane", [0, 0, -.17], [.96, 1.6, .05], GL)], at=[0, ym, 0], repeat=rep))
        # ground floor: arched windows (the middle of the front is the door)
        for j, x in enumerate(xs):
            if q == "f" and j == 2: continue
            cuts.append(grp(f"arch{j}", [bx("hole", [0, -.2, 0], [1.12, 1.55, .5], DK), cz("round", [0, .575, 0], .56, .5, DK)], at=[x, B+1.45, 0]))
            frames.append(grp(f"archtrim{j}", [grp("ring", [bx("o", [0, -.2, .02], [1.38, 1.55, .12], ST), cz("oc", [0, .575, .02], .69, .12, ST), sub(bx("i", [0, -.22, 0], [1.1, 1.57, 1], ST)), sub(cz("ic", [0, .575, 0], .55, 1, ST))]),
                                               bx("sill", [0, -1.03, .08], [1.46, .14, .22], ST), bx("mull", [0, .0, -.12], [.07, 1.95, .08], FR), bx("tran", [0, .575, -.12], [1.14, .07, .08], FR), bx("key", [0, 1.27, .12], [.22, .3, .16], ST2)], at=[x, B+1.45, 0]))
            panes.append(grp(f"archglass{j}", [bx("pane", [0, -.2, -.19], [1.15, 1.6, .05], GL), cz("top", [0, .575, -.19], .575, .05, GL)], at=[x, B+1.45, 0]))
        # balconies: a slab on brackets with a railing, under chosen bays
        bays = {"f": [(2, 0, 5.1), (2, 2, 5.1), (0, 1, 1.45), (4, 1, 1.45), (0, 3, 1.45), (4, 3, 1.45), (2, 3, 1.45)], "r": [(1, 1, 2.9), (1, 3, 2.9)], "l": [(1, 1, 2.9), (1, 3, 2.9)], "b": []}[q]
        for bi, (j, fl, wdt) in enumerate(bays):
            x = xs[j] if q == "f" else (xs[1]+xs[2])/2
            y = B+G+FH*fl+.2; m = int(round(wdt/.19))
            rails.append(grp(f"balc{bi}", [bx("slab", [0, 0, .28], [wdt, .13, .6], ST), bx("lip", [0, -.09, .28], [wdt-.14, .07, .52], ST2),
                                          grp("brackets", [bx("br", [0, -.24, .13], [.14, .26, .26], ST2), sub(cx("bite", [0, -.39, .28], .19, .5, ST2))], repeat=lin(2, 1, 1, wdt-.55, 0, 0))], at=[x, y, 0]))
            bars.append(grp(f"rail{bi}", [bx("baluster", [0, .38, .54], [.045, .64, .045], DK, repeat=lin(m, 1, 1, (wdt-.1)/(m-1), 0, 0)), bx("top", [0, .72, .54], [wdt, .07, .08], DK),
                                         bx("side", [wdt/2-.03, .72, .28], [.07, .07, .58], DK, mirror="x"), bx("post", [wdt/2-.03, .38, .54], [.07, .7, .07], DK, mirror="x"),
                                         bx("side_bar", [wdt/2-.03, .38, .3], [.045, .64, .045], DK, mirror="x")], at=[x, y, 0]))
        holes.append(facing(f"{q}_cuts", cuts, o, yaw, mode="sub"))
        con += [facing(f"{q}_trim", frames+rails, o, yaw)]
        gls.append(facing(f"{q}_panes", panes, o, yaw))
        if bars: stl.append(facing(f"{q}_rails", bars, o, yaw))
    holes.append(grp("door_cut", [bx("hole", [0, B+1.2, D/2], [1.6, 2.4, .7], DK)], mode="sub"))
    pl += [bx("band", [0, B+G+.0, 0], [20, .02, 20], CR2, mode="seam", blend=.02),
           bx("courses", [0, B+1.45, 0], [20, .025, 20], CR2, mode="seam", blend=.045, repeat=lin(1, 6, 1, 0, .46, 0)), *holes]
    # cornices, plinth, quoins
    def ringo(n, y, h, out, c, rnd=0): return grp(n, [bx("o", [0, 0, 0], [W+2*out, h, D+2*out], c, rnd), sub(bx("i", [0, 0, 0], [W-.1, h+1, D-.1], c))], at=[0, y, 0])
    con += [ringo("plinth", B+.22, .44, .08, ST2), ringo("string", B+G+.02, .18, .14, ST), ringo("string2", B+G+.18, .14, .08, ST2),
            ringo("frieze", TOP-.18, .2, .07, ST2), ringo("cornice", TOP+.02, .2, .22, ST), ringo("cornice_top", TOP+.17, .12, .32, ST),
            grp("dentils", [bx("d", [0, 0, D/2+.1], [.14, .14, .18], ST, repeat=lin(29, 1, 1, .31, 0, 0), mirror="z")], at=[0, TOP-.03, 0]),
            grp("dentils_s", [bx("d", [W/2+.1, 0, 0], [.18, .14, .14], ST, repeat=lin(1, 1, 22, 0, 0, .31), mirror="x")], at=[0, TOP-.03, 0])]
    con += [grp("quoins", [bx("q", [W/2-.14, 0, D/2-.14], [.42, .3, .42], ST, .06, mirror="xz")], at=[0, B+G+FH*N/2, 0], repeat=lin(1, int(FH*N/.42), 1, 0, .42, 0))]
    # mansard roof with dormers
    MH = 1.75; y0 = TOP+.2
    def mansard(n, c):
        t = 26
        return grp(n, [bx("block", [0, y0+MH/2, 0], [W+.1, MH, D+.1], c),
                       sub(bx("sf", [0, y0+MH/2, D/2+.17], [20, 3.2, 1.1], c, rotate=[-t, 0, 0])), sub(bx("sb", [0, y0+MH/2, -D/2-.17], [20, 3.2, 1.1], c, rotate=[t, 0, 0])),
                       sub(bx("sr", [W/2+.17, y0+MH/2, 0], [1.1, 3.2, 20], c, rotate=[0, 0, t])), sub(bx("sl", [-W/2-.17, y0+MH/2, 0], [1.1, 3.2, 20], c, rotate=[0, 0, -t]))])
    con += [mansard("roof", SL), bx("slates", [0, y0+MH/2, 0], [20, .025, 20], SL2, mode="seam", blend=.05, repeat=lin(1, 6, 1, 0, .26, 0))]
    con += [grp("roof_edge", [bx("o", [0, 0, 0], [W-1.45, .18, D-1.45], ST, .15), sub(bx("i", [0, .14, 0], [W-1.9, .18, D-1.9], SL2))], at=[0, y0+MH+.02, 0])]
    for q, yaw, o, xs in sides:
        dk = [bx("cheek", [0, .66, -.36], [.82, .92, .62], FR), cz("arch_top", [0, 1.12, -.36], .41, .62, FR), cz("hood", [0, 1.12, -.33], .52, .66, ST), sub(cz("hood_in", [0, 1.12, -.33], .41, 1, ST)),
              cut(bx("above", [0, 1.62, -.4], [1.4, 1.02, 1.2], ST)) ] if False else [
              bx("cheek", [0, .66, -.36], [.82, .92, .62], FR), grp("cap", [cz("arch_top", [0, 1.12, -.34], .5, .68, ST), cut(bx("up", [0, 1.45, -.34], [1.2, .66, 1], ST))]),
              sub(bx("hole", [0, .72, -.02], [.54, .82, .3], DK)), bx("sill", [0, .24, -.04], [.94, .11, .22], ST), bx("bar", [0, .72, -.13], [.06, .82, .05], FR)]
        con += [facing(f"{q}_dormers", [grp("d", dk, repeat=lin(len(xs), 1, 1, xs[1]-xs[0], 0, 0))], (o[0], y0, o[2]), yaw)]
        gls += [facing(f"{q}_dglass", [bx("pane", [0, .72, -.14], [.56, .84, .05], GL, repeat=lin(len(xs), 1, 1, xs[1]-xs[0], 0, 0))], (o[0], y0, o[2]), yaw)]
    # entrance: doors of wood and glass, steps, canopy on brass posts, carpet, lamps, shrubs
    F = D/2
    for sg in (1, -1):
        lum += [bx(f"leaf{sg}", [sg*.39, B+1.02, F-.2], [.76, 2.02, .09], WOOD, .03), sub(bx(f"light{sg}", [sg*.39, B+1.32, F-.2], [.5, 1.2, .3], WOOD, .05))]
        gls.append(bx(f"door_glass{sg}", [sg*.39, B+1.32, F-.2], [.54, 1.24, .04], GL))
        brs += [bx(f"handle{sg}", [sg*.1, B+1.0, F-.13], [.05, .45, .07], BR, .5), cy(f"post{sg}", [sg*1.2, B+1.3, F+1.45], .055, 2.6, BR), cy(f"foot{sg}", [sg*1.2, B+.05, F+1.45], .13, .1, BR, .3),
                el(f"knob{sg}", [sg*1.2, B+2.66, F+1.45], [.16, .16, .16], BR), rod(f"stay{sg}", (sg*1.2, B+2.55, F+1.45), (sg*1.2, B+2.6, F-.05), .03, BR),
                grp(f"lamp{sg}", [bx("arm", [0, 0, .08], [.05, .05, .2], BR), bx("cage", [0, .02, .2], [.2, .34, .18], BR, .15), bx("light", [0, .02, .26], [.12, .24, .1], "#ffefb8", .2), lathe("cap", [0, .24, .2], [[.14, -.05], [0, .09]], BR)], at=[sg*1.08, B+1.85, F])]
        con += [bx(f"urn{sg}", [sg*1.75, B+.3, F+.5], [.55, .6, .55], ST2, .15), el(f"bush{sg}", [sg*1.75, B+.86, F+.5], [.7, .75, .7], "#5c8f4a"), el(f"bush_top{sg}", [sg*1.75, B+1.22, F+.5], [.44, .5, .44], "#6aa055", blend=.08)]
    lum += [bx("transom_bar", [0, B+2.11, F-.2], [1.6, .12, .12], WOOD), bx("mid", [0, B+1.05, F-.2], [.06, 2.1, .12], WOOD)]
    gls.append(bx("fan", [0, B+2.28, F-.2], [1.58, .26, .04], GL))
    con += [grp("door_surround", [bx("o", [0, B+1.32, F+.04], [1.95, 2.64, .16], ST), sub(bx("i", [0, B+1.2, F], [1.58, 2.4, 1], ST))]), bx("step", [0, B+.07, F+.38], [2.3, .14, .8], ST, .04)]
    canopy = [grp("top", [cz("barrel", [0, B+1.95, F+.8], 1.55, 1.6, CLO), sub(cz("under", [0, B+1.83, F+.8], 1.55, 2.0, "#245f54")), cut(bx("upper", [0, B+3.3, F+.8], [2.6, 1.3, 2], CLO))])]
    canopy += [grp("valance", [bx("v", [0, B+2.62, F+1.56], [2.62, .24, .07], CLO), sub(cz("scallop", [0, B+2.48, F+1.56], .14, .3, CLO, repeat=lin(9, 1, 1, .3, 0, 0)))]),
               bx("valance_side", [1.28, B+2.62, F+.8], [.07, .24, 1.55], CLO, mirror="x")]
    clo += canopy + [bx("carpet_in", [0, B+.16, F+.55], [1.3, .05, .5], CLO2), bx("carpet_step", [0, B+.09, F+.8], [1.3, .13, .05], CLO2), bx("carpet", [0, B+.025, F+1.55], [1.3, .05, 1.5], CLO2),
                     bx("carpet_edge", [.55, B+.06, F+1.55], [.07, .03, 1.45], "#e8b84a", mirror="x")]
    # the roof sign: a big bed on legs
    ry = y0+MH+.1
    stl += [grp("bed", [grp("legs", [bx("leg", [1.45, .28, .55], [.16, .6, .16], "#2c4f86", mirror="xz")]),
                        bx("frame", [0, .66, 0], [3.3, .22, 1.35], "#2c4f86", .15),
                        bx("head_board", [-1.68, 1.12, 0], [.22, 1.4, 1.35], "#2c4f86", .5), bx("foot_board", [1.68, .86, 0], [.2, .85, 1.35], "#2c4f86", .5),
                        bx("mattress", [0, .9, 0], [3.14, .3, 1.24], WHT, .5), bx("pillow", [-1.14, 1.13, 0], [.68, .26, .95], "#fbfbf6", .85, rotate=[0, 0, 10]),
                        bx("blanket", [.42, .96, 0], [2.3, .3, 1.32], "#e8a92c", .35), bx("fold", [-.68, 1.1, 0], [.3, .13, 1.32], WHT, .7)], at=[0, ry, .4])]
    for x, z, w, d, h in ((-2.6, -1.6, 1.1, .9, .55), (-1.0, -2.0, .7, .7, .4), (2.5, -1.5, 1.3, 1.0, .6)):
        con += [grp(f"plant{x}", [bx("case", [0, h/2, 0], [w, h, d], ST2, .08), bx("slot", [0, h*.55, d/2], [w*.75, .04, .1], DK, mode="sub", repeat=lin(1, 3, 1, 0, h*.2, 0)), cy("fan", [0, h+.02, 0], min(w, d)*.3, .07, "#8d8f91", .2)], at=[x, ry-.1, z])]
    con += [bx("chimney", [3.0, ry+.25, 1.6], [.6, .7, .6], CR2, .03), bx("chimney_cap", [3.0, ry+.65, 1.6], [.76, .12, .76], ST)]
    tg = T("hotel", ["inn", "motel"], {"Plaster": {"material": "plaster", "hollow": True}, "Concrete": "concrete", "Lumber": "lumber", "Clear_glass": "clear_glass", "Brass": "brass", "Cloth": "cloth", "Steel_sign": "steel"}, setting=["town"])
    return "everyday/architecture/buildings/hotel", "Tall cream hotel: arched ground floor, four storeys of framed windows, balconies with iron railings, cornice with dentils, slate mansard with dormers, green canopy and red carpet, a big bed sign on the roof.", tg, [
        lay("Plaster", pl, .85), lay("Concrete", con, .75), lay("Lumber", lum, .6), lay("Clear_glass", gls, .08, .2), lay("Brass", brs, .3, .8), lay("Cloth", clo, .9), lay("Steel_sign", stl, .45, .5)]


# ================================================================ passenger jet (metres), nose to +z
def planes(n, p, nr, c, blend=0, **k):
    """Half space behind the plane through p with outward normal nr."""
    nr = unit(nr); M = basis(nr, (0, 0, 1) if abs(nr[2]) < .9 else (0, 1, 0)); return box(n, R(V(p)-nr*4), [8, 8, 8], c, rotate=euler(M), mode="intersect", blend=blend, **k)
def wing(n, rf, rb, tf, tb, th_r, th_t, c, lead=None):
    """A flying surface in the x-z plane (span +x): root leading/trailing and tip leading/trailing points (x, y, z). Airfoil: round nose, fullest a third back, sharp tail."""
    rf, rb, tf, tb = map(V, (rf, rb, tf, tb))
    mr = rf+(rb-rf)*.33; mt = tf+(tb-tf)*.33
    def pl(nm, a, b, d, up):
        nr = unit(np.cross(b-a, d-a)); nr = nr if nr[1]*up > 0 else -nr; return planes(nm, a, nr, c, .012)
    y = np.array([0, 1, 0.])
    lo_x, hi_x = min(rf[0], rb[0]), max(tf[0], tb[0])
    zs = [rf[2], rb[2], tf[2], tb[2]]; ys = [rf[1], tf[1]]
    slab = bx("slab", [(lo_x+hi_x)/2, (min(ys)+max(ys))/2, (max(zs)+min(zs))/2], [hi_x-lo_x, abs(ys[1]-ys[0])+th_r*2, max(zs)-min(zs)+.02], c)
    nle = V(tf[2]-rf[2], 0, rf[0]-tf[0]); nle = nle if nle[2] > 0 else -nle
    nte = V(tb[2]-rb[2], 0, rb[0]-tb[0]); nte = nte if nte[2] < 0 else -nte
    k = [slab, planes("le", rf, nle, c, .03), planes("te", rb, nte, c), planes("tip", tf, (1, 0, 0), c, .02),
         pl("up_front", rf+y*th_r*.22, mr+y*th_r*.62, tf+y*th_t*.22, 1), pl("up_back", mr+y*th_r*.62, rb+y*.006, mt+y*th_t*.62, 1),
         pl("dn_front", rf-y*th_r*.18, mr-y*th_r*.38, tf-y*th_t*.18, -1), pl("dn_back", mr-y*th_r*.38, rb-y*.006, mt-y*th_t*.38, -1)]
    return grp(n, k)

@piece
def jet():
    WH, BL, BL2, GR, GR2, DKG, MET, GL, TYRE, RIM = "#eef1f4", "#2668b8", "#1b4c8c", "#c4ccd4", "#9aa4ae", "#23272d", "#b4bcc4", "#3c5f7c", "#2b2d31", "#d3d9de"
    Y = 1.12
    FUS = [(-2.45, .24), (-2.0, .36), (-1.35, .47), (-.5, .53), (.6, .54), (1.4, .53), (2.0, .485), (2.45, .39), (2.8, .27), (3.02, .16), (3.14, .07), (3.18, 0)]
    def fus(n, off, c):
        mid = (FUS[0][0]+FUS[-1][0])/2
        return lathe(n, [0, Y, mid], [[round(max(0, r+off) if r > 0 else 0, 4), round(z-mid+(max(off, -.03) if z == FUS[-1][0] else 0), 4)] for z, r in FUS], c, rotate=[90, 0, 0])
    body = [fus("fuselage", 0, WH)]
    # tail cone sweeping up
    body += [tube("tailcone", [(0, Y, -1.9, .36), (0, Y+.10, -2.45, .26), (0, Y+.22, -2.95, .13), (0, Y+.27, -3.12, .06)], WH, .1)]
    body += [el("apu", [0, Y+.27, -3.14], [.09, .09, .1], DKG)]
    body = [grp("hull", body)]
    # windows: recess, frame ring proud, glass within
    WZ = [1.45-.29*i for i in range(9)]; wy = Y+.13; xs = math.sqrt(.54**2-.13**2)
    def oval(n, x, r_y, r_z, th, c, **k): return S("cylinder", n, [x, wy, 0], [2*r_y, th, 2*r_z], c, axis="x", **k)
    frames = []; glass = []
    for i, z in enumerate(WZ):
        body.append(grp(f"win_cut{i}", [bx("hole", [xs, wy, z], [.18, .2, .145], DKG, .9)], mode="sub", mirror="x"))
        frames.append(grp(f"win_frame{i}", [bx("o", [0, 0, 0], [.075, .255, .2], MET, .95), sub(bx("i", [0, 0, 0], [.4, .19, .135], DKG, .95))], at=[xs-.012, wy, z], rotate=[0, 0, 13]))
        glass.append(bx(f"win{i}", [xs-.035, wy, z], [.05, .21, .15], GL, .9, rotate=[0, 0, 13]))
    body.append(grp("frames", frames, mirror="x"))
    # door outline, cheat line, panel joints
    body += [bx("door", [.54, Y-.01, 1.9], [.5, .68, .34], "#8d979f", .5, mode="seam", blend=.016), bx("door_handle", [.515, Y-.02, 1.79], [.05, .04, .1], MET, .4)]
    for z in (-1.55, 2.3): body.append(cz(f"joint{z}", [0, Y, z], 1.0, .012, "#a9b2bb", mode="seam", blend=.012))
    stripe = grp("stripe", [fus("shell", .006, BL), sub(fus("inner", -.05, BL)), cut(bx("band", [0, Y-.095, .1], [2, .085, 4.6], BL, rotate=[0, 0, 0]))])
    belly = grp("stripe2", [fus("shell2", .005, BL2), sub(fus("inner2", -.05, BL2)), cut(bx("band2", [0, Y-.165, -.15], [2, .03, 4.3], BL2))])
    body += [stripe, belly]
    # belly fairing where the wing goes through
    body += [el("fairing", [0, Y-.38, -.05], [.86, .42, 2.1], WH, blend=.06)]
    # cockpit: glass panes wrapping the nose
    def pane_zone(c): return [grp("zone", [bx("band", [0, Y+.30, 2.45], [2, .27, .62], c, .05, rotate=[24, 0, 0]),
                                           sub(bx("centre", [0, Y+.3, 2.5], [.05, 1, 1.2], c)), sub(bx("post", [.27, Y+.3, 2.42], [.045, 1, 1.0], c, rotate=[0, -8, 0], mirror="x"))], mode="intersect")]
    body += [grp("cockpit_cut", [grp("s", [fus("o", .1, DKG), sub(fus("i", -.035, DKG)), *pane_zone(DKG)])], mode="sub")]
    glass_front = grp("cockpit", [fus("o", .004, "#2d4a66"), sub(fus("i", -.04, "#2d4a66")), *pane_zone("#2d4a66")])
    # fin (built flat, stood up) and the T tailplane
    fin = grp("fin", [wing("fin_w", (0, 0, .62), (0, 0, -.42), (1.45, 0, -.55), (1.45, 0, -1.05), .15, .10, BL)], at=[0, Y+.30, -2.12], rotate=[0, 0, 90])
    ty = Y+1.74
    tail = [grp("tailplane", [wing("tp", (0, ty, -2.62), (0, ty, -3.14), (1.2, ty+.02, -3.12), (1.2, ty+.02, -3.4), .09, .05, BL)], mirror="x"),
            el("bullet", [0, ty, -2.93], [.2, .17, .9], WH), tube("fin_root", [(0, Y+.40, -1.25, .05), (0, Y+.52, -1.72, .07)], BL, .08)]
    body += [fin, *tail]
    # engines: hollow nacelles on pylons at the back
    ex, ey, ez = .90, Y+.24, -1.62
    def lz(n, prof, c, z=0, **k):
        mid = (prof[0][1]+prof[-1][1])/2; return lathe(n, [0, 0, z+mid], [[r, round(h-mid, 4)] for r, h in prof], c, rotate=[90, 0, 0], **k)
    nac = [lz("shell", [(.17, -.60), (.245, -.42), (.30, -.05), (.315, .22), (.31, .42), (.285, .52)], WH),
           sub(lz("intake", [(.14, -.02), (.20, .12), (.225, .42), (.262, .60)], "#3b434c")),
           sub(lz("nozzle", [(.14, -.75), (.12, -.4)], "#3b434c"))]
    ring_ = [grp("lip", [cz("o", [0, 0, .50], .298, .07, MET, .5), sub(cz("i", [0, 0, .50], .248, .2, MET))]), grp("aft", [cz("o", [0, 0, -.60], .182, .1, "#6e767e", .2), sub(cz("i", [0, 0, -.60], .135, .3, DKG))])]
    fan = [cz("disc", [0, 0, .05], .21, .06, "#4a525b"), radial("blades", [bx("blade", [.12, 0, 0], [.17, .045, .05], "#9aa3ad", .3, rotate=[28, 0, 0])], [0, 0, .11], 14),
           lz("spinner", [(.08, .08), (.06, .18), (0, .28)], "#e8ecef"), cz("core", [0, 0, -.45], .09, .25, "#565e66")]
    band_ = grp("band", [cz("o", [0, 0, .28], .322, .12, BL), sub(cz("i", [0, 0, .28], .29, .3, BL))])
    engines = grp("engines", [grp("engine", [grp("can", nac), *ring_, *fan, band_], at=[ex, ey, ez]), aimed("pylon", (.40, Y+.14, ez-.06), (ex-.22, ey, ez-.06), (0, 0, 1), .10, .62, WH, round=.4)], mirror="x")
    body += [engines]
    # wings: swept, with dihedral, tip fences, flap joints
    wy0 = Y-.34
    wr = [wing("main", (.2, wy0, .80), (.2, wy0, -.56), (2.98, wy0+.24, -.78), (2.98, wy0+.24, -1.20), .19, .065, GR)]
    wr += [bx("flap_line", [1.35, wy0+.12, -.66], [2.1, .9, .014], GR2, mode="seam", blend=.014, rotate=[0, 10.5, 0]), bx("flap_end", [1.55, wy0+.12, -.75], [.014, .9, .45], GR2, mode="seam", blend=.012),
           bx("aileron_end", [2.75, wy0+.2, -1.02], [.014, .9, .35], GR2, mode="seam", blend=.012)]
    wr += [grp("winglet", [wing("wl", (0, 0, .22), (0, 0, -.20), (.42, 0, -.16), (.42, 0, -.34), .05, .03, BL)], at=[2.93, wy0+.235, -.98], rotate=[0, 0, 74]),
           el("tipfair", [2.97, wy0+.24, -.98], [.09, .06, .46], MET)]
    wr += [tube(f"flaptrack{i}", [(x, wy0-.04+x*.085, -.22-x*.16, .045), (x, wy0-.07+x*.085, -.50-x*.17, .055), (x, wy0-.02+x*.085, -.76-x*.19, .02)], WH, .02) for i, x in enumerate((.95, 1.75))]
    wings = [grp("wings", wr, mirror="x")]
    # landing gear (fixed struts and doors in the airframe), wheels apart
    gear = [rod("nose_leg", (0, Y-.40, 1.72), (0, .42, 1.70), .045, MET, round=.3), rod("nose_piston", (0, .5, 1.70), (0, .30, 1.70), .03, "#e3e8ec"),
            bx("nose_yoke", [0, .40, 1.70], [.20, .07, .09], MET, .3), bx("nose_fork", [.085, .31, 1.70], [.035, .22, .08], MET, .3, mirror="x"), rod("nose_axle", (-.11, .25, 1.70), (.11, .25, 1.70), .028, DKG),
            bx("nose_door", [.17, .56, 1.86], [.03, .34, .34], WH, .1, rotate=[0, 0, 8], mirror="x"), rod("drag", (0, .68, 1.70), (0, Y-.42, 2.0), .025, MET),
            grp("main_leg", [rod("leg", (.44, Y-.32, -.40), (.47, .26, -.40), .05, MET, round=.3), rod("axle", (.45, .25, -.40), (.62, .25, -.40), .032, DKG), rod("brace", (.46, .52, -.40), (.22, Y-.40, -.40), .028, MET),
                             bx("door", [.40, .66, -.40], [.035, .46, .42], WH, .12, rotate=[0, 0, -10]), bx("link", [.45, .39, -.51], [.04, .16, .12], MET, .3)], mirror="x")]
    body = [grp("airframe", body), *gear]
    def wheel(i, x, y, z, rr, w, side):
        tyre = grp("tyre", [cx("o", [0, 0, 0], rr, w, TYRE, .65), sub(cx("bore", [0, 0, 0], rr*.6, 1, "#1d1f22")), cx("tread", [0, 0, 0], rr*1.2, .016, "#17181a", mode="seam", blend=.012)], at=[x, y, z])
        hub = [cx("barrel", [0, 0, 0], rr*.62, w*.74, RIM, .1), sub(cx("dish", [side*w*.42, 0, 0], rr*.46, w*.3, "#aab2b9")), cx("boss", [side*w*.28, 0, 0], rr*.2, w*.34, RIM, .4)]
        hub += [radial("nuts", [cy("nut", [0, 0, 0], .012, .02, DKG)], [side*w*.27, 0, 0], 6, "x", rr*.31)] if False else [grp("nuts", [el("nut", [0, 0, 0], [.035, .035, .035], "#6d757d")], at=[side*w*.29, 0, 0], repeat=rad(5, rr*.32, "x"))]
        return lay(f"Rubber_wheel_{i}", [tyre], .85), lay(f"Steel_wheel_{i}", [grp("hub", hub, at=[x, y, z])], .35, .7)
    wl = []; 
    for i, (x, z, side) in enumerate(((0, 1.70, 1), (.6, -.40, 1), (-.6, -.40, -1)), 1): wl += wheel(i, x, .25, z, .25, .15, side)
    mats = {"Aluminium": {"material": "aluminium", "finish": ["painted"]}, "Aluminium_wings": {"material": "aluminium", "finish": ["painted"]}, "Clear_glass": "clear_glass"}
    parts = {}
    for i, (x, z) in enumerate(((0, 1.7), (.6, -.4), (-.6, -.4)), 1):
        mats[f"Rubber_wheel_{i}"] = "rubber"; mats[f"Steel_wheel_{i}"] = "steel"; parts[f"wheel_{i}"] = {"layers": [f"Rubber_wheel_{i}", f"Steel_wheel_{i}"], "joint": "spin", "pivot": [x, .25, z], "axis": [1, 0, 0]}
    tg = T("jet", ["airplane", "jet plane", "aeroplane", "passenger jet"], mats, setting=["street"], parts=parts)
    return "vehicles/props/vehicles/jet", "Small passenger jet: one flowing fuselage with an upswept tail, swept airfoil wings with winglets, two hollow rear engines with fans, T tail, framed cabin windows, wrap-round cockpit glass, legs with doors and three wheels.", tg, [
        lay("Aluminium", body, .32, .35), lay("Aluminium_wings", wings, .35, .4), lay("Clear_glass", [grp("cabin_glass", glass, mirror="x"), glass_front], .06, .25), *wl]


# ---------------------------------------------------------------- write
def main(names):
    nums = json.loads((ROOT/"_scratch/redo08/nums.json").read_text()) if (ROOT/"_scratch/redo08/nums.json").exists() else {}
    for n in names or list(OUT):
        d, about, tags, layers = OUT[n]()
        if n not in nums:
            have = [int(p.stem[1:]) for p in (ROOT/d/"candidates").glob("c*.json")]; nums[n] = f"c{max(have)+1:02d}"
        save(d, nums[n], about, tags, layers)
    (ROOT/"_scratch/redo08/nums.json").write_text(json.dumps(nums))
if __name__ == "__main__": main(sys.argv[1:])
