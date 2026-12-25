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
    B, B2, G, RING, SIL, DK, SCR = "#32363d", "#1b1d21", "#24262b", "#565c66", "#bcc3ca", "#0d0e11", "#24415e"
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
    strap = [grp("side", [ribbon("band", half, nr, 1.35, .34, LT), *tip], mirror="x"), bx("pad", [0, .3, -5.7], [4.6, .5, 1.8], "#7c4520", .45),
             bx("stitch", [0, .3, -5.7], [3.9, .7, 1.25], ST, .3, mode="seam", blend=.09)]
    tg = T("camera", ["photo camera"], {"Plastic": "plastic", "Clear_glass_lens": "clear_glass", "Leather_strap": "leather"}, mount="held", setting=["home"])
    return "everyday/props/tech/camera", "Black system camera: grip with finger hollow, stepped lens barrel with ribbed rings and glass set deep, finder hump with hot shoe, knurled dials, screen and buttons at the back, lugs and a tan leather strap.", tg, [
        lay("Plastic", k, .42, .1, .01), lay("Clear_glass_lens", glass, .06, .1, .01), lay("Leather_strap", strap, .65, 0, .01)]


# ================================================================ electric guitar (units cm)
@piece
def electric_guitar():
    RED, RED2, MAPLE, ROSE, CHR, CRM, BLK = "#c4222c", "#8d141d", "#d99f58", "#4b2a1b", "#c9d1d8", "#f1ead6", "#1c1d21"
    def disc(n, x, y, rx, ry, c=RED, **k): return S("cylinder", n, [x, y, 0], [2*rx, 30, 2*ry], c, axis="z", **k)
    def outline(g=0, c=RED, depth=4.6, z=0, edge=1.3):
        """The body's shape, g cm larger or smaller than the edge."""
        hi = [(-7.0, 29, 0, 6.6+g), (-9.3, 36.5, 0, 4.6+g), (-11.2, 42.5, 0, 2.7+g), (-12.0, 45.6, 0, 1.5+g)]
        lo = [(7.0, 29, 0, 6.2+g), (9.4, 35, 0, 4.3+g), (11.4, 39.2, 0, 2.5+g), (12.4, 41.4, 0, 1.45+g)]
        return [disc("lower", 0, 12.3, 16.3+g, 12.8+g, c), disc("middle", 0, 23.5, 11.4+g, 11+g, c, blend=2.5),
                tube("horn_bass", hi, c, 2.0), tube("horn_treble", lo, c, 2.0),
                sub(disc("waist_bass", -19.8, 24.6, 8.6-g, 8.0-g, c), blend=2.2), sub(disc("waist_treble", 19.4, 23.6, 8.2-g, 7.4-g, c), blend=2.2),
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
    frets = [aimed(f"fret{i}", (-2.45, fret(i), 3.32), (2.45, fret(i), 3.32), (0, 0, 1), .34, .34, CHR, round=.8) for i in range(1, 22)]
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
        xa, xb = (j-2.5)*1.15, (j-2.5)*.78; y, x = tun[j]; r = .2-.012*j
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
    side = [(.0, 1.0, 0, 1.0), (3.3, 5.2, 0, 2.9), (7.0, 10.2, 0, 5.2), (8.1, 16.0, 0, 7.0), (7.1, 19.6, 0, 7.3)]
    tube_r = tube("lobe_r", side, RED, 0); tube_l = tube("lobe_l", [(-x, y, z, r) for x, y, z, r in side], RED, 1.3)
    mid = tube("core", [(0, 3.5, 0, 1.8), (0, 9, 0, 5.4), (0, 14.5, 0, 5.8)], RED, 3.5)
    k = [tube_r, tube_l, mid,
         cut(el("pillow", [0, 14.0, 0], [52, 50, 13.6], RED), blend=4.0),
         bx("parting", [0, 14, 0], [60, 60, .22], "#a9131f", mode="seam", blend=.18)]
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
        k.append(tube(f"edge{i}", [(*P(a, .70*r*sa, .70*r*ca), r*.34) for a, r in prof], Y, .55))
        k.append(tube(f"ridge{i}", [(*P(a, 1.055*r*sa, 1.055*r*ca), .09 if abs(a) < 30 else .06) for a, r in prof[1:-1]], Y2, .25))
    neck = [tube("neck", [(*P(36), 1.22), (*P(43, .05), .92), (*P(49, .1), .72), (*P(54, .15), .66)], GR, .55)]
    k += neck
    k += [tube("tip_neck", [(*P(-40), .92), (*P(-45.5), .55), (*P(-48), .42)], GR, .35), el("tip", P(-49), [.92, .92, .92], DK, blend=.12)]
    stem = [tube("stalk", [(*P(53, .15), .70), (*P(58, .22), .62), (*P(62.5, .2), .72)], BR),
            sub(box("end_cut", R(P(65.4, .2)), [3, 3, 1.1], BR, rotate=[64, 0, 0])),
            cy("scar", R(P(62.3, .2)), .45, .35, DK, .3, rotate=[-28, 0, 0])]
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
        pts = [(x, yc+math.cos(a0+t)*r, math.sin(a0+t)*r, w) for x, r, t, w in ((2.0, .92, 0, .10), (2.45, .60, .7, .17), (2.85, .45, 1.6, .17), (3.3, .58, 2.4, .13))]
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
    ends += [tube(f"hem{i}", [(*rim(i), .10), (*rim(i+1), .10)], "#fff3da") for i in range(m)]
    # creases running from the neck over the body
    for j in range(7):
        a = 2*math.pi*(j+.3)/7
        pts = []
        for t, rr in ((.0, .07), (.5, .10), (1.0, .03)):
            x = 2.42-(.5+.22*(j % 3))*t; r = max(.55, 2.0*math.sqrt(max(0, 1-(x/2.5)**2))+.02)
            pts.append((x, yc+math.cos(a)*r, math.sin(a)*r, rr))
        ends.append(tube(f"crease{j}", pts, "#fff3da", .04))
    wr.append(grp("ends", ends, mirror="x"))
    sugar = [el("sweet", [0, yc, 0], [4.3, 3.3, 3.3], "#ffb347")]
    tg = T("candy", ["sweet", "sweets", "bonbon"], {"Sugar": "sugar", "Paper_wrapper": {"material": "paper", "hollow": True}}, setting=["kitchen"])
    return "food/props/food/candy", "Wrapped sweet: a plump body in stripes of many colours, the paper creased into two twisted necks that open into pleated fans.", tg, [
        lay("Sugar", sugar, .2, 0, .01), lay("Paper_wrapper", wr, .28, .08, .01)]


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
