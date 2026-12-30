"""Grow sheet 16, rows 3-4: young animals, an ox and a merino ram. python tools/designs/gr_16b.py [id ...]
Design units: 100 px of the reference picture (at 800 px) = 1 unit; K = metres per unit gives life size."""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"tools"), str(ROOT/"tools/designs")]
import numpy as np
from animal_kit import *
from ev2_b36 import B, T, M, eye, paw, pointed_ear, surface, body_rays
from ev2_b36 import front as fray, side as sray
from grow_kit import piece, run, layer, poly

def done(about, core, coat, head, K, skin=(), eyes=(), horn=(), extra=(), coat_mat="fur", coat_name="Fur", thick=.2, meat="meat", setting=("forest",), hsize=None, more=None):
    core_in = inflate([x for x in core if "size" not in x or min(x["size"]) > 2*thick+.2], -thick, "#a8443c")
    ls = [(meat.capitalize(), meat, core_in, .6), (coat_name, coat_mat, [grp("coat", list(coat))], .85),
          ("Skin", "skin", list(skin), .45), ("Horn", "horn", list(horn), .4), ("Eyes", "obsidian", list(eyes), .12), *extra]
    if coat_name == "Skin": ls = [ls[0], (coat_name, coat_mat, [grp("coat", list(coat)), *skin], .7), *ls[3:]]
    ls = [l for l in ls if l[2]]
    solid = lambda sh: [({**x, "children": solid(x["children"])} if "children" in x else x) for x in sh if x["name"] != "spots"]
    lo, hi = zip(*[bounds(solid(l[2])) for l in ls]); lo, hi = np.min(lo, 0), np.max(hi, 0)
    off = A([-(lo[0]+hi[0])/2, -lo[1], -(lo[2]+hi[2])/2])
    out = [layer(n, m, [grp(n, [grp("m", s, at=R(off))], size=K)], r, hollow=(n == coat_name)) for n, m, s, r in ls]
    tg = {"setting": list(setting), "sockets": {"head": {"takes": "head", "at": R((A(head)+off)*K), "size": round(hsize*K, 4)}}, **(more or {})}
    return about, out, tg

def fline(n, sh, pts, r, c, mir=True, lift=.3):
    "line lying on the front of the shapes through (x, y) points"
    q, nn = Hide(sh).hits([fray(x, y) for x, y in pts])
    return T(n, [(*(a+b*r*lift), r) for a, b in zip(q, nn)], c, mirror="x" if mir else None)
def claws(n, x, z, w, c, y=0):
    return [T(f"{n}_c{i}", [(x+dx*w, y+.25*w, z+.62*w-abs(dx)*.2*w, .085*w), (x+dx*w*1.12, y+.07*w, z+.84*w-abs(dx)*.22*w, .025*w)], c) for i, dx in enumerate((-.31, 0, .31))]
def M2(n, at, d, c, rot, blend=0, **k): return ball(n, R(at), R(d), c, blend=blend, rotate=list(rot), **k)
def both(f): return f(1, "r")+f(-1, "l")

# ------------------------------------------------------------------ bunny
@piece("bunny")
def bunny():   # baby rabbit crouching, 22 cm to the ear tips
    fur, back, cr, pk = "#b39270", "#a57c58", "#eadfc8", "#dba598"
    core = [B("body_hip", (0, 1.75, -1.15), (2.75, 2.85, 2.9), fur), B("body_chest", (0, 1.95, .35), (2.1, 2.45, 2.15), fur, .6),
            T("body_neck", [(0, 2.4, .55, .90), (0, 3.4, 1.15, .72)], fur, .4)]
    hc = A([0, 3.75, 1.3])
    head = [B("head_skull", hc, (2.15, 2.05, 2.05), fur, .3), B("head_cheek", (.48, 3.35, 1.65), (1.25, 1.15, 1.3), fur, .35, mirror="x"),
            T("head_muzzle", [(0, 3.55, 1.9, .66), (0, 3.28, 2.45, .42)], fur, .35), B("head_lip", (.21, 3.13, 2.52), (.52, .44, .48), cr, .08, mirror="x"), B("head_chin", (0, 2.88, 2.2), (.60, .36, .6), cr, .12)]
    legs_ = []; paws = []
    for sx, n in ((1, "r"), (-1, "l")):
        legs_ += [T(f"leg_f{n}", [(sx*.62, 2.0, .75, .55), (sx*.58, .95, 1.25, .33), (sx*.60, .32, 1.55, .30)], fur, .25),
                  M(f"leg_th{n}", (sx*.90, 2.1, -1.45), (sx*1.22, .85, -.55), 1.15, 1.85, fur, .3, long=1.3),
                  T(f"leg_h{n}", [(sx*1.10, .80, -1.55, .50), (sx*1.28, .36, -.6, .36), (sx*1.32, .30, .35, .32)], fur, .15)]
        paws += paw(f"paw_f{n}", sx*.60, 1.72, .72, cr) + paw(f"paw_h{n}", sx*1.34, .55, .80, cr)
    ears = [grp("head_ear", [T("shell", [(0, -.2, 0, .30), (0, .55, 0, .48), (0, 1.35, -.02, .40), (0, 2.05, -.06, .14)], fur),
                             M2("cup", (0, .98, .42), (.55, 1.75, .42), pk, (0, 0, 0), .02, mode="sub")], at=[.55, 4.6, 1.0], rotate=[-10, 12, -17], blend=.14, mirror="x")]
    tail = [B("tail", (0, 1.55, -2.65), (.90, .95, .80), "#f4f0e6", .1)]
    bk = patches("back", core+head, [B("b", (0, 3.55, -1.3), (3.4, 2.0, 2.9), back), B("cap", (0, 5.0, 1.0), (1.4, 1.2, 1.5), back)], back, .012, blend=.25, only=["body_", "head_sk"])
    cream = patches("cream", core+legs_, [B("bib", (0, 1.7, 1.6), (1.7, 1.9, 1.5), cr), B("under", (0, .55, -.3), (2.6, 1.3, 3.2), cr)], cr, .026, blend=.3, only=["body_", "leg_th"])
    hH = Hide(head)
    eyes = eye(head, hc, 47, 7, .30, "#22140c", pupil="#060403", rim=None, sink=.5)
    q, n = hH.hits([look(hc, 47, 7)(0, 0)])
    ring_ = patches("eyering", head, [B("e", q[0], .98, cr, mirror="x")], cr, .02, blend=0, only=["head_sk", "head_ch"])
    nose = [fline("nose", head, ((-.0, 3.36), (.11, 3.42), (.2, 3.50)), .075, "#c4807a"), fline("split", head, ((0, 3.36), (0, 3.14)), .035, "#6a4438", False),
            fline("mouth", head, ((0, 3.14), (.14, 3.05), (.3, 3.09)), .035, "#6a4438")]
    return done("Baby rabbit crouching: big head with long upright pink-lined ears, large dark eyes in cream rings, cream muzzle, chest and paws, white puff tail.",
                core+head, [*core, *legs_, *head, *ears, bk, cream, ring_, *tail, *paws], (0, 4.75, 1.2), .034, skin=nose, eyes=eyes, hsize=2.0, setting=("forest", "home"), thick=.15)

# ------------------------------------------------------------------ bear cub
@piece("bear_cub")
def bear_cub():   # brown bear cub sitting, 50 cm
    br, dk, tan, pad, cl = "#7c553a", "#62412c", "#bd9a72", "#3c2a22", "#b09a80"
    core = [B("body_hip", (0, 1.55, -.65), (3.3, 3.0, 3.1), br), T("body_torso", [(0, 1.8, -.4, 1.35), (0, 2.8, -.05, 1.17), (0, 3.6, .2, .95)], br, .7), B("body_chest", (0, 3.0, .15), (2.45, 2.2, 1.95), br, .4)]
    hc = A([0, 4.75, .45])
    head = [B("head_skull", hc, (2.9, 2.6, 2.5), br, .35), B("head_cheek", (.66, 4.35, .8), (1.55, 1.4, 1.5), br, .4, mirror="x"),
            T("head_muzzle", [(0, 4.2, 1.3, .72), (0, 3.95, 2.05, .48)], tan, .14), B("head_jaw", (0, 3.6, 1.65), (.80, .45, .8), tan, .15)]
    limbs = []; paws = []; horn = []; pads = []
    for sx, n in ((1, "r"), (-1, "l")):
        limbs += [T(f"leg_f{n}", [(sx*.95, 3.35, .25, .74), (sx*1.06, 1.9, .95, .60), (sx*.86, .52, 1.53, .54)], br, .3),
                  T(f"leg_h{n}", [(sx*1.0, 1.25, -.55, .92), (sx*1.85, .85, .2, .62), (sx*2.1, .80, .95, .46)], br, .3)]
        paws += paw(f"paw_f{n}", sx*.86, 1.78, 1.05, dk); horn += claws(f"f{n}", sx*.86, 1.78, 1.05, cl)
        sole = [M2("sole", (0, 0, 0), (1.15, 1.45, .62), br, (0, 0, 0))]
        sole += [B(f"toe{i}", (x, y, .05), (.40, .42, .50), br, .05) for i, (x, y) in enumerate(((-.45, .55), (-.16, .73), (.16, .74), (.45, .57)))]
        paws.append(grp(f"paw_h{n}", sole, at=[sx*2.15, .86, 1.18], rotate=[-14, sx*16, -sx*16], blend=.1))
        pl = [M2("pad", (0, -.12, .27), (.66, .72, .20), pad, (0, 0, 0))]+[B(f"p{i}", (x, y, .30), (.24, .27, .17), pad) for i, (x, y) in enumerate(((-.45, .55), (-.16, .73), (.16, .74), (.45, .57)))]
        pads.append(grp(f"pads{n}", pl, at=[sx*2.15, .86, 1.18], rotate=[-14, sx*16, -sx*16]))
    ears = [grp("head_ear", [M2("shell", (0, 0, 0), (1.0, 1.0, .56), br, (0, 0, 0)), M2("cup", (0, -.06, .28), (.56, .58, .30), "#3e2a1e", (0, 0, 0), .03, mode="sub")], at=[1.18, 5.92, .25], rotate=[0, 12, -20], blend=.18, mirror="x")]
    face = patches("face", head, [B("f", (0, 4.6, 1.8), (1.35, 1.6, 1.3), "#9a7050")], "#9a7050", .014, blend=0, only=["head_sk", "head_ch"])
    eyes = eye(head, hc, 24, 5, .19, "#2a170c", rim="#3a2416", sink=.5)
    nose = [B("nose", (0, 4.13, 2.53), (.54, .36, .32), "#2a1c18", .03), fline("philtrum", head, ((0, 4.02), (0, 3.78)), .04, "#3c241a", False),
            fline("mouth", head, ((0, 3.78), (.18, 3.69), (.38, 3.73)), .04, "#3c241a")]
    return done("Brown bear cub sitting with its hind soles forward: big round head, small round ears, tan muzzle, thick front legs with claws.",
                core+head, [*core, *limbs, *head, face, *ears, *paws], (0, 5.45, .45), .078, skin=[*nose, *pads], eyes=eyes, horn=horn, hsize=2.8, thick=.22)

# ------------------------------------------------------------------ lion and tiger cubs
def cat_cub(tiger):
    if tiger: og, cr, dk, inner, iris = "#dc8a34", "#f4efe4", "#2c1c12", "#efe6da", "#a4ac92"
    else:     og, cr, dk, inner, iris = "#d3a25e", "#f0dfba", "#8a5a2c", "#7a5236", "#a87a30"
    core = [B("body_hip", (0, 1.55, -1.25), (2.7, 2.7, 2.8), og), T("body_torso", [(0, 1.8, -1.0, 1.22), (0, 2.65, -.2, 1.05), (0, 3.4, .25, .88)], og, .7), B("body_chest", (0, 2.85, .2), (2.1, 2.3, 1.9), og, .4)]
    hc = A([0, 4.75, .6])
    hw = 2.95 if tiger else 2.75
    head = [B("head_skull", hc, (hw, 2.5, 2.4), og, .3), B("head_cheek", (.70 if tiger else .60, 4.35, 1.0), (1.55 if tiger else 1.4, 1.35, 1.5), og, .4, mirror="x"),
            T("head_muzzle", [(0, 4.55, 1.35, .58), (0, 4.20, 2.05, .46)], og, .25), B("head_lip", (.27, 4.02, 2.18), (.68, .54, .62), cr, .08, mirror="x"), B("head_chin", (0, 3.72, 1.76), (.70, .42, .70), cr, .14)]
    limbs = []; paws = []; horn = []
    for sx, n in ((1, "r"), (-1, "l")):
        limbs += [T(f"leg_f{n}", [(sx*.82, 3.1, .3, .66), (sx*.80, 1.65, 1.0, .49), (sx*.84, .45, 1.45, .46)], og, .28),
                  M(f"leg_th{n}", (sx*.95, 2.1, -1.55), (sx*1.35, .90, -.35), 1.15, 1.95, og, .3, long=1.3),
                  T(f"leg_h{n}", [(sx*1.15, .90, -1.5, .55), (sx*1.55, .45, -.6, .40), (sx*1.68, .38, .15, .38)], og, .2)]
        paws += paw(f"paw_f{n}", sx*.86, 1.66, 1.08, "#e8c48a" if not tiger else "#eeb062") + paw(f"paw_h{n}", sx*1.72, .42, .95, cr if tiger else "#e8c48a")
        horn += [T(f"gap{n}{i}", [(sx*.86+dx, .42, 2.29, .035), (sx*.86+dx, .14, 2.34, .035)], "#4a3220") for i, dx in enumerate((-.17, .17))]
    ears = [grp("head_ear", [M2("shell", (0, 0, 0), (1.05, 1.08, .56), og, (0, 0, 0)), M2("cup", (0, -.06, .28), (.64, .68, .34), inner, (0, 0, 0), .03, mode="sub")], at=[1.18, 5.9, .35], rotate=[-4, 14, -24], blend=.18, mirror="x")]
    if tiger: tailp = [(0, 1.2, -2.4, .42), (.9, .40, -3.0, .34), (2.2, .34, -2.5, .32), (2.9, .40, -1.6, .31), (2.75, 1.0, -1.2, .27)]
    else: tailp = [(0, 1.2, -2.4, .40), (.8, .34, -3.1, .30), (2.1, .30, -3.0, .25), (3.4, .28, -2.55, .23), (4.0, .28, -2.2, .20)]
    tail = [T("tail", tailp, og, .2)]
    belly = patches("cream", core+limbs, [B("bib", (0, 2.6, 1.5), (1.55, 2.7, 1.7), cr), B("under", (0, .8, -.2), (1.9, 1.5, 2.6), cr)], cr, .024, blend=.3, only=["body_"])
    jaw = patches("facecream", head, [B("m", (.4, 3.95, 2.1), (1.0, .7, 1.0), cr, mirror="x"), B("c", (0, 3.6, 1.8), (1.3, .7, 1.4), cr),
                  *([B("brow", (.66, 5.33, 1.7), (.8, .44, 1.0), cr, mirror="x", rotate=[0, 0, 18]), B("chk", (1.25, 3.95, 1.45), (1.2, .85, 1.3), cr, mirror="x")] if tiger else [])], cr, .03, blend=.08, only=["head_"])
    eyes = eye(head, hc, 24, 5, .27, iris, rim="#2e1c10", pr=.55, sink=.62, rs=.92)
    nose = [B("nose", (0, 4.36, 2.50), (.56, .28, .26), "#b06a60", .02), B("nose_b", (0, 4.22, 2.52), (.20, .24, .18), "#8a4c44", .05),
            fline("philtrum", head, ((0, 4.16), (0, 3.94)), .045, "#3a2216", False), fline("mouth", head, ((0, 3.94), (.22, 3.82), (.48, 3.90)), .045, "#3a2216")]
    marks = []
    if tiger:
        Hf = Hide(head)
        st = []
        def at(az, el):
            e, z = np.radians(el), np.radians(az); d = A([np.sin(z)*np.cos(e), np.sin(e), np.cos(z)*np.cos(e)]); return (hc+d*4, -d)
        for i, (a0, e0, a1, e1, w) in enumerate(((0, 72, 0, 36, .11), (13, 66, 8, 40, .09), (27, 62, 19, 40, .09), (44, 52, 30, 38, .085), (50, 66, 46, 58, .10),
                                                 (72, 24, 46, 16, .09), (76, 4, 48, -2, .09), (72, -16, 50, -18, .08), (130, 40, 80, 40, .11))):
            q, nn = Hf.hits([at(a0, e0), at((a0+a1)/2, (e0+e1)/2), at(a1, e1)])
            st.append(T(f"hs{i}", [(*q[0], w), (*q[1], w*.85), (*q[2], w*.25)], dk, mirror="x" if a0 else None))
        marks.append(patches("headstripes", head, st, dk, .045, blend=0, only=["head_sk", "head_ch"]))
        bs = [B(f"b{i}", (s*1.35, y, z), (1.9, .25, 2.1), dk, rotate=[r, 0, s*t]) for i, (s, y, z, r, t) in enumerate(
              [(s, y, z, r, t) for s in (1, -1) for y, z, r, t in ((3.0, -.55, 50, -22), (2.55, -1.35, 55, -12), (1.9, -2.0, 65, -5), (1.15, -2.3, 78, 0))])]
        marks.append(patches("bodystripes", core+[x for x in limbs if x["name"].startswith("leg_th")], bs, dk, .03, blend=0))
        marks.append(patches("legstripes", [x for x in limbs if x["name"].startswith("leg_f")], [B(f"l{i}", (1.25, y, z), (1.0, .22, 1.6), dk, mirror="x", rotate=[0, 0, 25]) for i, (y, z) in enumerate(((2.5, .7), (1.8, 1.0), (1.15, 1.2)))], dk, .025, blend=0))
        marks.append(patches("chestmarks", core, [B("c0", (.55, 3.3, 1.2), (1.0, .2, 1.0), dk, mirror="x", rotate=[0, 0, 28]), B("c1", (.70, 2.55, 1.2), (.9, .18, 1.2), dk, mirror="x", rotate=[0, 0, 30])], dk, .04, blend=0, only=["body_c", "body_t"]))
        pt = curve(tailp, 20)
        rings = []
        for i, u in enumerate((.30, .48, .66, .83, 1.0)):
            j = min(int(u*(len(pt)-1)), len(pt)-2); d = unit(pt[j+1][:3]-pt[j][:3]); rings.append(B(f"r{i}", pt[j][:3], (1.2, 1.2, .30 if i < 4 else .7), dk, rotate=R(frame(d, (0, 1, 0)))))
        marks.append(patches("tailrings", tail, rings, dk, .025, blend=0))
    else:
        Hf = Hide(head+core+limbs)
        dots = []
        for i, (x, y) in enumerate(((0, 5.8), (.34, 5.68), (.2, 5.4), (.6, 5.55))):
            q, _ = Hf.hits([fray(x, y)]); dots.append(B(f"d{i}", q[0], (.12, .20, .3), "#b4864a", mirror="x" if x else None))
        marks.append(patches("dots", head, dots, "#a8763e", .03, blend=0, only=["head_sk"]))
        marks.append(patches("tailtip", tail, [B("t", tailp[-1][:3], 1.1, "#6e4a2a")], "#6e4a2a", .02, blend=0))
        marks.append(patches("legmarks", [x for x in limbs if x["name"].startswith("leg_f")], [B(f"l{i}", (1.25, y, z), (.8, .17, 1.5), "#bc8844", mirror="x", rotate=[0, 0, 22]) for i, (y, z) in enumerate(((2.0, .9), (1.45, 1.1)))], "#bc8844", .02, blend=0))
    about = ("Tiger cub sitting: orange with black stripes, white face, chest and muzzle, big paws and a ringed tail curled beside it." if tiger else
             "Lion cub sitting: tawny with a cream chest and muzzle, round ears, faint spots on the forehead, big paws and a long tail with a dark tip.")
    return done(about, core+head, [*core, *limbs, *head, *ears, *tail, belly, jaw, *marks, *paws], (0, 5.45, .6), .070 if not tiger else .072, skin=nose, eyes=eyes, horn=horn, hsize=2.7, thick=.2)

@piece("lion_cub")
def lion_cub(): return cat_cub(False)   # 43 cm sitting
@piece("tiger_cub")
def tiger_cub(): return cat_cub(True)   # 45 cm sitting

# ------------------------------------------------------------------ wolf pup
@piece("wolf_pup")
def wolf_pup():   # standing, 45 cm to the ear tips
    gr, dk, cr, tan = "#aa9b88", "#837260", "#e8dac0", "#cfac82"
    core = [B("body_chest", (0, 3.05, .85), (2.1, 2.25, 2.1), gr), T("body_barrel", [(0, 3.1, .8, 1.02), (0, 3.1, -.6, 1.04), (0, 3.2, -1.75, 1.04)], gr, .5), B("body_hip", (0, 3.2, -1.9), (1.95, 2.0, 1.9), gr, .3),
            T("body_neck", [(0, 3.4, 1.15, .95), (0, 4.5, 1.9, .72)], gr, .45), B("body_ruff", (0, 3.35, 1.45), (1.85, 1.9, 1.5), gr, .45)]
    hc = A([0, 4.8, 2.1])
    head = [B("head_skull", hc, (2.2, 1.95, 1.95), gr, .3), B("head_cheek", (.66, 4.42, 2.35), (1.25, 1.1, 1.3), gr, .3, mirror="x"),
            T("head_muzzle", [(0, 4.52, 2.7, .66), (0, 4.22, 3.42, .42)], gr, .25), T("head_jaw", [(0, 4.05, 2.65, .42), (0, 3.9, 3.3, .28)], cr, .12)]
    limbs = []; paws = []
    for sx, n in ((1, "r"), (-1, "l")):
        dz = .35*sx
        limbs += [T(f"leg_f{n}", [(sx*.72, 3.1, .95, .68), (sx*.70, 1.7, 1.0+dz*.4, .48), (sx*.70, .45, 1.15+dz, .43)], gr, .25),
                  M(f"leg_th{n}", (sx*.66, 3.35, -1.75), (sx*.82, 2.05, -1.35-dz*.3), .90, 1.45, gr, .3, long=1.3),
                  T(f"leg_h{n}", [(sx*.82, 2.15, -1.4-dz*.3, .60), (sx*.80, 1.15, -2.15-dz*.8, .41), (sx*.80, .45, -1.9-dz, .40)], gr, .2)]
        paws += paw(f"paw_f{n}", sx*.70, 1.36+dz, 1.08, cr) + paw(f"paw_h{n}", sx*.80, -1.70-dz, 1.0, cr)
    tailp = [(0, 3.45, -2.55, .42), (0, 2.6, -3.2, .48), (0, 1.55, -3.3, .34), (0, 1.0, -3.4, .12)]
    tail = [T("tail", tailp, gr, .25)]
    ears = [pointed_ear((.74, 5.45, 1.95), [-6, 14, -24], 1.18, 1.18, "#8a745c", "#e0d0bc", blend=.14)]
    cream = patches("cream", core+limbs+head, [B("chest", (0, 2.55, 2.0), (1.9, 2.1, 1.6), cr), B("belly", (0, 2.15, -.3), (1.6, .8, 3.0), cr), B("socks", (0, .5, -.3), (4, 2.6, 6.5), cr),
                    B("chk", (.85, 4.2, 2.6), (1.05, .9, 1.5), cr, mirror="x"), B("lip", (0, 3.95, 3.5), (1.1, .6, 1.3), cr), B("brow", (.40, 5.2, 3.0), (.36, .34, .6), cr, mirror="x", rotate=[0, 0, 30])],
                    cr, .022, blend=.12, only=["body_c", "body_b", "body_ruff", "leg", "head_"])
    back = patches("back", core+head+tail, [B("saddle", (0, 4.4, -.9), (2.6, 1.7, 3.6), dk), B("cap", (0, 5.85, 1.9), (1.5, .9, 1.7), dk), B("tt", tailp[-1][:3], 1.2, "#5a4a3c")], dk, .012, blend=.15, only=["body_b", "body_h", "head_sk", "tail"])
    bridge = patches("bridge", head, [T("br", [(0, 5.0, 2.85, .30), (0, 4.6, 3.7, .24)], tan)], tan, .03, blend=0, only=["head_sk", "head_muzzle"])
    eyes = eye(head, hc, 25, 8, .17, "#b8801c", rim="#2c1c10", pr=.5, sink=.55)
    nose = [B("nose", (0, 4.30, 4.02), (.54, .40, .34), "#1d1715", .03), fline("mouth", head, ((0, 3.98), (.16, 3.92), (.34, 3.98)), .035, "#2c1c14")]
    return done("Wolf pup standing: grey-brown fluffy puppy with big pointed ears, cream face, chest and legs, dark back and a hanging tail with a dark tip.",
                core+head, [*core, *limbs, *head, *ears, *tail, back, cream, bridge, *paws], (0, 5.5, 2.1), .068, skin=nose, eyes=eyes, hsize=2.2)

# ------------------------------------------------------------------ baby elephant
@piece("baby_elephant")
def baby_elephant():   # calf standing, 1.2 m to the top of the head
    g, ear, inn, nail = "#b0a79f", "#a89e96", "#bba9a0", "#d8ccba"
    core = [B("body_chest", (0, 3.45, .5), (2.75, 2.9, 2.6), g), T("body_barrel", [(0, 3.5, .4, 1.35), (0, 3.45, -.8, 1.42), (0, 3.65, -1.7, 1.25)], g, .5), B("body_hip", (0, 3.8, -1.75), (2.45, 2.75, 2.2), g, .4),
            T("body_neck", [(0, 4.0, 1.0, 1.15), (0, 4.5, 1.8, .95)], g, .4)]
    hc = A([0, 4.75, 2.15])
    head = [B("head_skull", hc, (2.25, 2.3, 2.05), g, .35), B("head_dome", (.45, 5.55, 1.95), (1.3, 1.1, 1.35), g, .4, mirror="x"), B("head_cheek", (.55, 4.1, 2.45), (1.1, 1.3, 1.1), g, .35, mirror="x")]
    trunk_ = [T("head_trunk", [(0, 4.55, 2.85, .66), (0, 3.55, 3.45, .46), (0, 2.6, 3.85, .34), (0, 2.25, 4.65, .25), (0, 2.85, 5.05, .23)], g, .35)]
    hole = [B("head_nostril", (0, 3.02, 5.12), (.26, .3, .22), "#5a4640", .03, mode="sub")]
    ears = [grp("head_ear", [M2("flap", (.95, -.05, 0), (2.0, 2.65, .34), ear, (0, 0, -8)), M2("lobe", (.85, -1.05, .02), (1.0, 1.2, .28), ear, (0, 0, 25), .3),
                             M2("hollow", (1.02, -.1, .25), (1.45, 2.05, .26), inn, (0, 0, -8), .08, mode="sub")], at=[.78, 5.05, 1.75], rotate=[-4, 16, 0], blend=.16, mirror="x")]
    limbs = []; nails = []
    for sx, n in ((1, "r"), (-1, "l")):
        dz = .35*sx
        limbs += [T(f"leg_f{n}", [(sx*.90, 3.2, .75, .78), (sx*.90, 1.7, .9+dz*.5, .52), (sx*.92, .48, .95+dz, .53)], g, .3),
                  T(f"leg_h{n}", [(sx*.82, 3.4, -1.7, .92), (sx*.92, 1.8, -1.55-dz*.5, .55), (sx*.92, .48, -1.8-dz, .52)], g, .35),
                  B(f"leg_ft{n}", (sx*.92, .32, .99+dz), (1.18, .66, 1.22), g, .12), B(f"leg_bt{n}", (sx*.92, .32, -1.76-dz), (1.16, .66, 1.2), g, .12)]
        for m, z in (("f", 1.0+dz), ("h", -1.75-dz)):
            nails += [B(f"nail{m}{n}{i}", (sx*.92+dx, .24, z+.55-abs(dx)*.28), (.30, .36, .22), nail, .02) for i, dx in enumerate((-.33, 0, .33))]
    tail = [T("tail", [(0, 4.1, -2.65, .20), (0, 3.0, -3.0, .11), (0, 2.1, -3.0, .09)], g, .15), T("tuft", [(0, 2.3, -3.0, .10), (0, 1.85, -3.0, .17), (0, 1.55, -2.98, .04)], "#5e5249", .05)]
    F = Hide(trunk_)
    creases = [T(f"wr{i}", [(-r, y, z, .05), (0, y+dy, z+dz_, .05), (r, y, z, .05)], "#837a73") for i, (y, z, r, dy, dz_) in enumerate(())]
    q, nn = F.hits([(A([0, y, 9]), A([0, 0, -1.])) for y in (3.85, 3.45, 3.05)])
    creases = [T(f"wr{i}", [(-.30, p[1], p[2]-.20, .045), (0, p[1], p[2]-.0, .045), (.30, p[1], p[2]-.20, .045)], "#857b73") for i, p in enumerate(q)]
    eyes = eye(head, hc, 40, -2, .22, "#2a1a10", rim="#776c65", sink=.55)
    mouth = [B("head_lip", (0, 3.6, 2.6), (.75, .5, .95), g, .15)]
    return done("Elephant calf standing: domed head with large fan ears, trunk held forward with the tip curled up, sturdy column legs with toenails and a thin tufted tail.",
                core+head, [*core, *limbs, *head, *mouth, *trunk_, *hole, *ears, *tail, *creases], (0, 5.75, 2.1), .20, eyes=eyes, horn=nails, hsize=2.3,
                coat_mat="skin", coat_name="Skin", thick=.3, setting=("desert", "forest"))

# ------------------------------------------------------------------ baby seal
@piece("baby_seal")
def baby_seal():   # harp seal pup lying, 90 cm long, chest raised
    wh, shade_, muz = "#fdfbf5", "#ece6d8", "#dcd5c8"
    core = [T("body_trunk", [(0, 2.0, .9, 1.30), (0, 1.45, -.3, 1.40), (0, 1.05, -1.6, 1.02), (0, .68, -2.8, .66), (0, .45, -3.55, .40)], wh, 0), B("body_chest", (0, 1.9, .9), (2.8, 2.9, 2.5), wh, .5),
            T("body_neck", [(0, 2.2, 1.1, 1.18), (0, 3.0, 1.55, 1.02)], wh, .5)]
    hc = A([0, 3.3, 1.7])
    head = [B("head_skull", hc, (2.55, 2.35, 2.3), wh, .45), B("head_muzzle", (.33, 2.82, 2.72), (.90, .72, .72), wh, .22, mirror="x"), B("head_bridge", (0, 3.05, 2.6), (.75, .7, .75), wh, .25),
            B("head_chin", (0, 2.44, 2.5), (.70, .40, .60), wh, .15)]
    limbs = []; horn = []
    for sx, n in ((1, "r"), (-1, "l")):
        limbs += [T(f"leg_arm{n}", [(sx*1.0, 1.65, .85, .55), (sx*1.65, .60, 1.25, .34)], wh, .35),
                  M(f"leg_flip{n}", (sx*1.55, .42, 1.15), (sx*2.75, .20, 2.05), .34, 1.0, wh, .18, long=1.3, nrm=(0, 1, 0)),
                  M(f"tail_{n}", (sx*.15, .42, -3.4), (sx*.95, .26, -4.55), .36, .80, wh, .16, long=1.25, nrm=(0, 1, 0))]
        for i, d in enumerate((-.28, 0, .28)):
            p = A([sx*2.72, .24, 2.02]); a = unit(A([sx*1.2, 0, .9])); b = A([-a[2], 0, a[0]])
            horn.append(T(f"claw{n}{i}", [(*(p+b*d), .075), (*(p+b*d*1.25+a*.42+A([0, -.09, 0])), .03)], "#6a645c"))
    patch_ = patches("muzzle", head, [B("m", (.33, 2.78, 3.0), (.92, .70, .8), muz, mirror="x")], muz, .018, blend=0, only=["head_muzzle"])
    under = patches("cream", core, [B("u", (0, .2, -.2), (3.4, 1.6, 5.5), shade_)], shade_, .012, blend=0)
    eyes = eye(head, hc, 27, 3, .30, "#0e0b0a", pupil="#050403", rim="#4a423c", sink=.5, rs=.88)
    mouth = [B("nose", (0, 3.02, 3.02), (.52, .34, .32), "#2e2a2a", .04), fline("philtrum", head, ((0, 2.9), (0, 2.66)), .04, "#3e3634", False),
             fline("mouth", head, ((0, 2.66), (.2, 2.55), (.42, 2.62)), .04, "#3e3634")]
    dots = [fline(f"dot{i}", head, ((x, y), (x+.03, y-.01)), .045, "#8a827a") for i, (x, y) in enumerate(((.28, 2.84), (.50, 2.87), (.43, 2.70), (.62, 2.72)))]
    brows = [fline(f"brow{i}", head, pts, .035, "#8a8076") for i, pts in enumerate((((.42, 3.86), (.52, 3.94)), ((.56, 3.83), (.68, 3.86))))]
    return done("White seal pup lying on its belly with the head raised: huge black eyes, dark nose, whisker dots, two front flippers with claws and tail flippers spread.",
                core+head, [*core, *limbs, *head, under, patch_], (0, 4.0, 1.7), .12, skin=[*mouth, *dots, *brows], eyes=eyes, horn=horn, hsize=2.5, setting=("harbour",), thick=.25)

# ------------------------------------------------------------------ baby penguin
@piece("baby_penguin")
def baby_penguin():   # emperor penguin chick standing, 45 cm
    g, wh, blk, ft = "#cfccc6", "#fdfcf8", "#2a2425", "#57504c"
    core = [B("body_low", (0, 2.05, 0), (3.45, 3.3, 3.0), g), T("body_torso", [(0, 2.2, 0, 1.62), (0, 3.4, .05, 1.28), (0, 4.4, .1, .88)], g, .6)]
    hc = A([0, 5.25, .2])
    head = [B("head_skull", hc, (2.25, 2.15, 2.05), blk, .12)]
    face = patches("face", head, [B("e", (.62, 5.12, 1.05), (1.18, 1.52, 1.3), wh, mirror="x", rotate=[0, 0, -18]), B("t", (0, 4.42, 1.0), (1.9, .95, 1.6), wh)], wh, .025, blend=.04)
    flips = [grp("leg_flip", [M2("f", (0, 0, 0), (.42, 2.95, 1.15), "#8f8c88", (0, 0, 0))], at=[1.68, 2.72, -.05], rotate=[0, 0, 15], blend=.14, mirror="x"),
             T("leg_shoulder", [(1.0, 4.0, 0, .36), (1.45, 3.55, -.05, .28)], "#8f8c88", .35, mirror="x")]
    feet = []; horn = []
    for sx, n in ((1, "r"), (-1, "l")):
        feet.append(T(f"ankle{n}", [(sx*.78, .85, .35, .40), (sx*.92, .30, .65, .30)], ft, .1))
        for i, a in enumerate((-.5, .06, .55)):
            tip = (sx*(.92+a*.9), .14, .65+1.0-abs(a)*.25)
            feet.append(T(f"toe{n}{i}", [(sx*.92, .30, .65, .26), (sx*(.92+a*.55), .20, 1.20, .19), (*tip, .14)], ft, .06))
            horn.append(T(f"claw{n}{i}", [(*tip, .085), (tip[0]+sx*a*.18, .05, tip[2]+.26, .025)], "#3a3432"))
    beak = [T("beak", [(0, 4.90, 1.02, .34), (0, 4.82, 1.38, .19), (0, 4.70, 1.66, .05)], "#3a3234", .02), T("beak_low", [(0, 4.68, 1.0, .24), (0, 4.62, 1.45, .06)], "#5a4640", .02)]
    q, n = Hide(head).hits([look(hc, 30, 3)(0, 0)])
    eyes = eye(head, hc, 30, 3, .15, "#140e0c", rim=None, sink=.4)
    return done("Emperor penguin chick standing: fluffy grey egg-shaped body, black head with white face patches, small dark beak, short flippers and clawed feet.",
                core+head, [*core, *head, face, *flips], (0, 5.9, .2), .072, skin=[*beak, *feet], eyes=eyes, horn=horn, hsize=2.2, coat_mat="feather", coat_name="Feathers", setting=("harbour",), thick=.22)

# ------------------------------------------------------------------ baby giraffe
@piece("baby_giraffe")
def baby_giraffe():   # calf standing, 1.9 m
    cr, br, hoof, mane = "#f2e0ba", "#b06c34", "#8a7256", "#8a5228"
    core = [B("body_chest", (0, 3.25, .45), (1.35, 1.7, 1.35), cr), T("body_barrel", [(0, 3.3, .35, .68), (0, 3.2, -.5, .62), (0, 3.1, -1.2, .58)], cr, .35), B("body_hip", (0, 3.1, -1.2), (1.2, 1.35, 1.2), cr, .25),
            T("body_neck", [(0, 3.5, .55, .60), (0, 4.6, 1.15, .33), (0, 5.75, 1.55, .25)], cr, .3)]
    hc = A([0, 5.95, 1.68])
    head = [B("head_skull", hc, (.80, .76, .82), cr, .14), T("head_muzzle", [(0, 5.9, 1.85, .31), (0, 5.55, 2.5, .20)], cr, .16)]
    limbs = []; hoofs = []
    for sx, n in ((1, "r"), (-1, "l")):
        dz = .18*sx
        limbs += [T(f"leg_f{n}", [(sx*.46, 3.0, .55, .34), (sx*.48, 1.6, .60+dz*.5, .15), (sx*.48, 1.0, .62+dz*.7, .11), (sx*.48, .30, .66+dz, .13)], cr, .15),
                  T(f"leg_h{n}", [(sx*.40, 3.1, -1.15, .46), (sx*.46, 2.15, -1.0-dz*.3, .23), (sx*.47, 1.3, -1.55-dz*.7, .13), (sx*.47, .30, -1.40-dz, .12)], cr, .18)]
        for m, z in (("f", .70+dz), ("h", -1.36-dz)):
            hoofs.append(T(f"hoof{m}{n}", [(sx*.475, .30, z-.02, .12), (sx*.475, .10, z+.07, .17)], hoof, .02))
    ears = [grp("head_ear", [M2("s", (.36, 0, 0), (.78, .36, .20), cr, (0, 0, 0)), M2("cup", (.38, -.02, .11), (.55, .22, .14), "#c8a08a", (0, 0, 0), .02, mode="sub")], at=[.28, 6.18, 1.55], rotate=[0, 18, 24], blend=.08, mirror="x")]
    oss = [T("head_oss", [(.17, 6.22, 1.62, .11), (.22, 6.66, 1.55, .085)], br, .06, mirror="x")]
    tips = [B("head_tip", (.225, 6.70, 1.545), (.22, .18, .22), "#3c2818", .03, mirror="x")]
    tail = [T("tail", [(0, 3.45, -1.68, .12), (0, 2.6, -2.0, .08), (0, 2.0, -2.02, .07)], cr, .1), T("tuft", [(0, 2.15, -2.02, .08), (0, 1.7, -2.03, .16), (0, 1.35, -2.0, .03)], "#33241a", .05)]
    ridge = [T("mane", [(0, 4.05, .55, .10), (0, 5.0, .98, .09), (0, 6.05, 1.30, .08)], mane, .04)]
    skin = core+[x for x in limbs]
    rng = np.random.default_rng(4); taken = []
    rays = body_rays(core, (-1.8, 1.9), (2.6, 5.7), .6, 26, 30)
    spots = []
    def tile(n, p, nn, d):
        spots.append(box(n, R(p), [d*rng.uniform(.92, 1.02), d*rng.uniform(.92, 1.02), d], br, round=.5, rotate=R(frame(nn, (0, 1, 0)))))
    for i, (p, n) in enumerate(surface(core, rays, lambda p: .33 if p[1] > 4.0 else .47, taken, lambda p: p[1] > 2.75 and np.linalg.norm(p-hc) > .55, rng)): tile(f"s{i}", p, n, .34 if p[1] > 4.0 else .49)
    lr = []
    for y in np.linspace(1.3, 2.9, 14):
        for z in np.linspace(-1.8, 1.0, 22): lr += [sray(1)(z, y), sray(-1)(z, y)]
        for x in np.linspace(-.7, .7, 9): lr.append(fray(x, y))
    for i, (p, n) in enumerate(surface(limbs, lr, lambda p: .28 if p[1] > 2.0 else .22, taken, lambda p: p[1] > 1.5, rng)): tile(f"l{i}", p, n, .28 if p[1] > 2.0 else .21)
    dots = patches("spots", core+limbs, spots, br, .022, blend=0)
    face = patches("face", head, [B("f", (0, 6.2, 2.0), (.62, .8, .9), "#b8743c"), B("c", (.40, 5.8, 1.7), (.4, .45, .5), "#b8743c", mirror="x")], "#b8743c", .012, blend=.05)
    eyes = eye(head, hc, 52, 8, .11, "#22140c", rim="#f2e6cc", sink=.45)
    nose = [B("nostril", (.11, 5.60, 2.64), (.09, .07, .09), "#4a3022", .02, mirror="x"), fline("mouth", head, ((0, 5.44), (.14, 5.46)), .025, "#5a3a28")]
    return done("Giraffe calf standing: long neck and thin legs, brown patches on cream, small head with two furry horns and big ears, dark mane ridge and tail tuft.",
                core+head, [*core, *limbs, *head, *ears, *oss, *tips, *tail, *ridge, dots, face], (0, 6.3, 1.68), .28, skin=nose, eyes=eyes, horn=hoofs, hsize=.8, setting=("desert",), thick=.1)

# ------------------------------------------------------------------ joey
@piece("joey")
def joey():   # young kangaroo sitting up on its long feet, 65 cm
    tan, cr, dk, ear = "#c7a47e", "#eee3ce", "#6e5340", "#8a7266"
    core = [B("body_hip", (0, 2.05, -.65), (2.05, 2.35, 2.3), tan), T("body_torso", [(0, 2.2, -.55, 1.05), (0, 3.2, -.05, .72), (0, 3.95, .2, .52)], tan, .55),
            T("body_neck", [(0, 3.8, .15, .52), (0, 4.8, .55, .36)], tan, .3)]
    hc = A([0, 5.1, .7])
    head = [B("head_skull", hc, (1.45, 1.35, 1.4), tan, .25), T("head_muzzle", [(0, 4.95, 1.05, .50), (0, 4.50, 1.80, .29)], tan, .28)]
    limbs = []; horn = []; hands = []
    for sx, n in ((1, "r"), (-1, "l")):
        limbs += [T(f"leg_arm{n}", [(sx*.55, 3.55, .15, .30), (sx*.76, 2.8, .45, .20), (sx*.45, 2.35, 1.05, .15)], tan, .2),
                  M(f"leg_th{n}", (sx*.72, 2.6, -.95), (sx*1.02, 1.05, .0), .90, 1.55, tan, .25, long=1.35),
                  T(f"leg_shin{n}", [(sx*1.0, 1.35, .15, .46), (sx*1.02, .80, -.60, .24), (sx*1.0, .34, -.78, .22)], tan, .15),
                  T(f"leg_foot{n}", [(sx*1.0, .32, -.78, .24), (sx*1.06, .20, .45, .18), (sx*1.12, .20, 1.35, .19)], tan, .1)]
        for i, dx in enumerate((-.16, .08)):
            hands.append(T(f"paw_toe{n}{i}", [(sx*(1.12+dx*.4), .22, 1.25, .17), (sx*(1.12+dx*1.6), .13, 1.95-abs(dx+.08)*1.2, .11)], dk, .06))
            horn.append(T(f"nail{n}{i}", [(sx*(1.12+dx*1.6), .13, 1.95-abs(dx+.08)*1.2, .07), (sx*(1.12+dx*1.9), .05, 2.18-abs(dx+.08)*1.2, .02)], "#3c2c22"))
        hands += [B(f"paw_hand{n}", (sx*.44, 2.28, 1.1), (.28, .36, .32), dk, .08)]
        hands += [T(f"paw_f{n}{i}", [(sx*(.44+dx), 2.22, 1.15, .08), (sx*(.42+dx*1.3), 1.95, 1.22, .055)], dk, .03) for i, dx in enumerate((-.1, .03, .15))]
    tailp = [(0, 1.5, -1.55, .46), (.35, .42, -2.35, .34), (1.5, .24, -2.75, .23), (3.0, .22, -2.5, .17), (4.1, .34, -2.1, .10)]
    tail = [T("tail", tailp, tan, .25)]
    ears = [grp("head_ear", [T("shell", [(0, -.15, 0, .20), (0, .5, 0, .44), (0, 1.15, 0, .32), (0, 1.55, 0, .09)], tan),
                             M2("cup", (0, .66, .29), (.54, 1.05, .34), ear, (0, 0, 0), .02)], at=[.45, 5.55, .5], rotate=[-4, 14, -27], blend=.1, mirror="x")]
    bib = patches("cream", core+limbs, [B("b", (0, 3.0, .85), (1.15, 2.6, 1.3), cr), B("belly", (0, 1.5, .5), (1.3, 1.5, 1.3), cr)], cr, .016, blend=.15, only=["body_"])
    muz = patches("muzzle", head, [B("m", (0, 4.4, 1.55), (1.0, .65, 1.2), cr), B("e", (.45, 5.2, 1.2), (.55, .55, .7), cr, mirror="x")], cr, .012, blend=0)
    shins = patches("shins", limbs+tail, [B("s", (0, .2, .6), (4, .9, 3.2), dk), B("tt", tailp[-1][:3], 1.5, dk)], "#8a6c52", .014, blend=0, only=["leg_foot", "tail"])
    eyes = eye(head, hc, 34, 8, .20, "#22140c", rim="#4a3022", sink=.45)
    nose = [B("nose", (0, 4.58, 2.07), (.38, .28, .24), "#2e201a", .03), fline("mouth", head, ((0, 4.34), (.13, 4.3)), .03, "#4a3024")]
    return done("Young kangaroo sitting up: small head with very large ears, short arms held at the chest, big haunches, long hind feet and a long tail on the ground.",
                core+head, [*core, *limbs, *head, *ears, *tail, bib, muz, shins, *hands], (0, 5.7, .7), .095, skin=nose, eyes=eyes, horn=horn, hsize=1.45, setting=("desert",), thick=.15)

# ------------------------------------------------------------------ fawn
@piece("fawn")
def fawn():   # spotted deer calf standing, 75 cm
    tan, dk, wh, hoof = "#c9874a", "#a86a34", "#f1e8d8", "#2c221c"
    core = [B("body_chest", (0, 3.15, .55), (1.45, 1.75, 1.6), tan), T("body_barrel", [(0, 3.15, .5, .73), (0, 3.25, -.55, .66), (0, 3.3, -1.45, .68)], tan, .4), B("body_hip", (0, 3.3, -1.5), (1.4, 1.55, 1.45), tan, .3),
            T("body_neck", [(0, 3.45, .85, .62), (0, 4.45, 1.45, .34), (0, 4.95, 1.62, .32)], tan, .35)]
    hc = A([0, 5.15, 1.75])
    head = [B("head_skull", hc, (1.28, 1.15, 1.20), tan, .2), T("head_muzzle", [(0, 5.0, 2.05, .42), (0, 4.62, 2.80, .22)], tan, .22)]
    limbs = []; hoofs = []
    for sx, n in ((1, "r"), (-1, "l")):
        dz = .28*sx
        limbs += [T(f"leg_f{n}", [(sx*.46, 3.0, .65, .34), (sx*.48, 1.75, .70+dz*.5, .15), (sx*.48, 1.05, .72+dz*.7, .11), (sx*.48, .28, .80+dz, .11)], tan, .15),
                  T(f"leg_h{n}", [(sx*.45, 3.3, -1.45, .52), (sx*.52, 2.2, -1.20-dz*.3, .26), (sx*.52, 1.45, -1.92-dz*.7, .14), (sx*.52, .28, -1.65-dz, .11)], tan, .2)]
        for m, z in (("f", .82+dz), ("h", -1.63-dz)):
            hoofs.append(T(f"hoof{m}{n}", [(sx*.49, .30, z, .11), (sx*.49, .10, z+.10, .16)], hoof, .02))
    ears = [grp("head_ear", [T("shell", [(0, -.15, 0, .18), (0, .45, 0, .46), (0, .95, 0, .36), (0, 1.38, 0, .08)], tan),
                             M2("cup", (0, .56, .30), (.58, .92, .34), "#dfb4a4", (0, 0, 0), .02)], at=[.42, 5.55, 1.6], rotate=[-4, 14, -46], blend=.1, mirror="x")]
    tail = [T("tail", [(0, 3.7, -2.05, .24), (0, 3.45, -2.42, .22), (0, 3.05, -2.55, .06)], wh, .12)]
    rng = np.random.default_rng(7); spots = []; k = 0
    Hb = Hide(core)
    for row, (ang, zs) in enumerate(((14, np.linspace(-1.75, .55, 7)), (34, np.linspace(-1.95, .75, 8)), (56, np.linspace(-1.7, .45, 6)), (80, np.linspace(-1.8, .2, 5)))):
        for z in zs:
            a = np.radians(ang+rng.uniform(-5, 5)); z += rng.uniform(-.08, .08); o = A([4*np.sin(a), 3.25+4*np.cos(a), z]); q, _ = Hb.hits([(o, unit(A([0, 3.25, z])-o))])
            spots.append(B(f"s{k}", q[0], rng.uniform(.17, .25), wh, mirror="x")); k += 1
    dots = patches("spots", core, spots, wh, .02, blend=0, only=["body_b", "body_h", "body_c"])
    pale = patches("pale", core+limbs+head, [B("throat", (0, 3.9, 1.95), (.8, 1.6, 1.0), wh), B("belly", (0, 2.45, -.4), (1.3, .75, 2.8), wh), B("muz", (0, 4.68, 2.5), (.85, .62, .62), wh), B("chin", (0, 4.4, 2.2), (.6, .5, 1.0), wh),
                    B("eye", (.45, 5.2, 2.2), (.50, .48, .6), "#f1e8d8", mirror="x"), B("inleg", (0, 2.0, .9), (.62, 1.4, .5), wh)], wh, .018, blend=.06, only=["body_n", "body_b", "body_c", "leg_f", "head_"])
    spine = patches("spine", core, [B("s", (0, 4.15, -.6), (.55, .8, 3.2), dk)], dk, .012, blend=0, only=["body_b", "body_h", "body_c"])
    eyes = eye(head, hc, 40, 7, .19, "#1c100a", pupil="#060403", rim="#2e1c10", sink=.45)
    nose = [B("nose", (0, 4.66, 3.0), (.42, .34, .28), "#1e1614", .03), fline("mouth", head, ((0, 4.44), (.14, 4.45)), .028, "#3a2418")]
    return done("Fawn standing on long thin legs: reddish coat with rows of white spots, big open ears, white muzzle and throat, black nose and hooves, short white tail.",
                core+head, [*core, *limbs, *head, *ears, *tail, spine, dots, pale], (0, 5.7, 1.75), .116, skin=nose, eyes=eyes, horn=hoofs, hsize=1.3, thick=.12)

# ------------------------------------------------------------------ baby monkey
@piece("baby_monkey")
def baby_monkey():   # macaque infant sitting, 30 cm
    br, cap, cr, face, pink = "#9a7e62", "#806248", "#cbb89c", "#e2ab9c", "#d99890"
    core = [B("body_hip", (0, 1.45, -.8), (1.95, 2.0, 2.1), br), T("body_torso", [(0, 1.7, -.65, .95), (0, 2.7, -.05, .78), (0, 3.4, .25, .62)], br, .55), T("body_neck", [(0, 3.3, .2, .65), (0, 4.3, .4, .60)], br, .4)]
    hc = A([0, 4.95, .5])
    head = [B("head_skull", hc, (2.55, 2.35, 2.2), br, .25)]
    fc = [B("head_face", (.36, 5.02, 1.34), (.98, 1.0, .62), face, .22, mirror="x"), B("head_cheekf", (0, 4.6, 1.35), (1.35, .9, .72), face, .25),
          B("head_muzzle", (0, 4.28, 1.48), (1.02, .78, .82), face, .25)]
    limbs = []; hands = []; horn = []
    for sx, n in ((1, "r"), (-1, "l")):
        limbs += [T(f"leg_f{n}", [(sx*.70, 3.15, .2, .46), (sx*.98, 1.75, .70, .29), (sx*.95, .40, 1.45, .22)], br, .22),
                  M(f"leg_th{n}", (sx*.75, 1.3, -.85), (sx*1.45, 2.1, .05), .80, 1.15, br, .25, long=1.3),
                  T(f"leg_h{n}", [(sx*1.45, 2.15, .0, .40), (sx*1.45, 1.1, -.55, .27), (sx*1.48, .35, .15, .22)], br, .15)]
        for m, x, y, z in (("f", .95, .25, 1.55), ("h", 1.5, .25, .25)):
            hands.append(B(f"{m}{n}_palm", (sx*x, y, z+.12), (.52, .34, .58), pink, .08))
            for i, a in enumerate((-.34, -.10, .14, .38)):
                hands.append(T(f"{m}{n}_finger{i}", [(sx*(x+a*.4), .24, z+.3, .12), (sx*(x+a*.95), .26, z+.66-abs(a)*.2, .09), (sx*(x+a*1.15), .08, z+.95-abs(a)*.3, .07)], pink, .03))
    tailp = [(0, 1.0, -1.65, .26), (.6, .26, -2.3, .22), (2.0, .24, -1.9, .21), (2.95, .24, -.9, .20), (2.5, .24, -.25, .19)]
    tail = [T("tail", tailp, br, .15)]
    ears = [grp("head_ear", [B("shell", (0, 0, 0), (.92, 1.05, .40), pink), B("cup", (.03, 0, .22), (.56, .68, .32), "#c07870", .03, mode="sub")], at=[1.40, 4.95, .45], rotate=[0, 14, 0], blend=.12, mirror="x")]
    capc = patches("cap", head, [B("c", (0, 6.0, .7), (2.3, 1.2, 2.2), cap), T("peak", [(0, 5.9, 1.5, .34), (0, 5.55, 1.65, .10)], cap)], cap, .015, blend=.15, only=["head_sk"])
    bib = patches("bib", core, [B("b", (0, 2.6, .9), (1.3, 2.2, 1.4), cr)], cr, .016, blend=0, only=["body_t", "body_n"])
    rim_ = patches("facerim", head, [B("r", (.40, 5.0, 1.4), (1.35, 1.4, 1.3), cr, mirror="x"), B("r2", (0, 4.3, 1.4), (1.6, 1.2, 1.2), cr)], cr, .02, blend=.1, only=["head_sk"])
    eyes = eye(fc, (0, 4.9, .7), 24, 6, .30, "#4a2a12", rim="#b47466", sink=.5, rs=.9)
    mouth = [fline("mouth", fc, ((0, 4.12), (.2, 4.11), (.38, 4.16)), .04, "#9a564e"), fline("nostril", fc, ((.07, 4.52), (.15, 4.55)), .055, "#8a4c44"),
             fline("lid", fc, ((.16, 5.42), (.4, 5.52), (.66, 5.42)), .045, "#c08478")]
    return done("Baby macaque sitting: big head with a brown cap, pink face with large eyes, big pink ears, pale chest, pink hands and feet and a curled tail.",
                core+head+fc, [*core, *limbs, *head, *tail, capc, bib, rim_], (0, 5.6, .5), .047, skin=[*fc, *ears, *hands, *mouth], eyes=eyes, hsize=2.5, thick=.18)

# ------------------------------------------------------------------ baby turtle
@piece("baby_turtle")
def baby_turtle():   # young tortoise walking, 12 cm long
    sk, skd, shl, pl, pl2, belly = "#9a8c58", "#776844", "#70542e", "#a88448", "#d0aa62", "#d8b468"
    sc = A([0, 1.75, -.55])
    dome = [B("dome", sc, (4.0, 3.5, 4.5), shl)]
    cutter = box("cut", [0, .1, -.55], [6, 2.5, 6], shl, mode="sub", round=0)
    shell_ = [grp("domeg", [*dome, cutter]), B("rim", (0, 1.42, -.55), (4.3, .50, 4.8), "#8a6a3a", .12)]
    under = [B("plastron", (0, 1.25, -.5), (3.3, .95, 3.9), belly, .1)]
    D = Hide(dome)
    def on(az, el):
        q, n = D.hits([look(sc, az, el)(0, 0)]); return q[0], n[0]
    plates = []; centres = []
    def plate(i, az, el, w, h):
        p, n = on(az, el); T_ = R(frame(n, (0, 0, -1) if el > 70 else (0, 1, 0)))
        plates.append(box(f"p{i}", R(p), [w, h, 1.0], pl, round=.35, rotate=T_))
        centres.append(box(f"c{i}", R(p), [w*.52, h*.52, 1.0], pl2, round=.6, rotate=T_))
    for i, z in enumerate((1.25, .12, -1.05, -2.15)):
        q, n = D.hits([over(0, z)]); T_ = R(frame(n[0], (0, 0, -1)))
        plates.append(box(f"v{i}", R(q[0]), [1.25, 1.05, 1.0], pl, round=.35, rotate=T_)); centres.append(box(f"vc{i}", R(q[0]), [.66, .56, 1.0], pl2, round=.6, rotate=T_))
    k = 0
    for sg in (1, -1):
        for az, el, w, h in ((38, 30, 1.05, 1.15), (78, 33, 1.12, 1.25), (120, 33, 1.12, 1.25), (150, 28, .95, 1.0)): plate(k, sg*az, el, w, h); k += 1
    rimp = []
    for i, az in enumerate(range(12, 360, 24)):
        a = np.radians(az); p = (2.08*np.sin(a), 1.52, -.55+2.33*np.cos(a))
        rimp.append(box(f"m{i}", R((p[0]*.97, p[1], -.55+(p[2]+.55)*.97)), [.95, .46, .44], "#8e6c3c", round=.7, rotate=[0, az, 0]))
    relief = [patches("plates", dome, plates, pl, .09, blend=0), patches("centres", dome, centres, pl2, .15, blend=0)]
    hc = A([0, 2.7, 3.05])
    head = [T("head_neck", [(0, 1.7, 1.0, .72), (0, 2.25, 2.0, .52), (0, 2.65, 2.75, .50)], sk, .25), B("head_skull", hc, (1.62, 1.42, 1.72), sk, .25), T("head_muzzle", [(0, 2.62, 3.3, .50), (0, 2.5, 3.85, .29)], sk, .2)]
    limbs = []; horn = []
    for sx, n in ((1, "r"), (-1, "l")):
        limbs += [T(f"leg_f{n}", [(sx*1.05, 1.45, .75, .56), (sx*2.25, 1.15, 1.35+.2*sx, .46), (sx*2.35, .34, 2.0+.3*sx, .42)], sk, .15),
                  T(f"leg_h{n}", [(sx*1.15, 1.3, -1.7, .56), (sx*2.05, .95, -2.2+.2*sx, .42), (sx*2.2, .32, -2.35+.25*sx, .38)], sk, .15)]
        for m, x, z in (("f", 2.35, 2.0+.3*sx), ("h", 2.2, -2.35+.25*sx)):
            for i, dx in enumerate((-.28, 0, .28)):
                zz = z+.34-abs(dx)*.25
                horn.append(T(f"claw{m}{n}{i}", [(sx*(x+dx), .22, zz, .10), (sx*(x+dx*1.2), .06, zz+.3, .025)], "#b8a47a"))
    scales = patches("scales", limbs+head, [B(f"sc{i}", p, d, skd, mirror="x") for i, (p, d) in enumerate((((2.25, 1.5, 1.7), .55), ((2.55, 1.0, 2.0), .5), ((2.3, .7, 2.35), .42), ((2.6, 1.0, 1.35), .45), ((2.25, 1.15, -2.2), .5),
                    ((.55, 3.25, 2.75), .42), ((.2, 3.35, 3.2), .36), ((.65, 2.8, 2.45), .35)))], skd, .02, blend=0)
    eyes = eye(head, hc, 52, 8, .25, "#140d08", pupil="#050302", rim="#4a3c24", sink=.5)
    face = [fline("mouth", head, ((0, 2.34), (.14, 2.34), (.27, 2.40)), .035, "#3c3020"), fline("nostril", head, ((.08, 2.66), (.11, 2.68)), .05, "#3c3020")]
    return done("Young tortoise walking with its head raised: domed brown shell with raised yellow-centred plates and a scalloped rim, scaly legs with little claws.",
                head, [*head, *limbs, scales, *face], (0, 3.3, 3.05), .0172, eyes=eyes, horn=horn, extra=[("Shell", "shell", [*shell_, *under, *relief, grp("marg", rimp)], .4)],
                hsize=1.4, coat_mat="skin", coat_name="Skin", thick=.15, setting=("forest", "home"))

# ------------------------------------------------------------------ baby dragon
@piece("baby_dragon")
def baby_dragon():   # small friendly dragon sitting, 45 cm
    g, gd, belly, horn_c, memb, spike = "#83984f", "#66793d", "#d2ab74", "#a58672", "#cc8c62", "#b08860"
    core = [B("body_hip", (0, 1.35, -1.1), (2.2, 2.1, 2.4), g), T("body_torso", [(0, 1.55, -.9, 1.02), (0, 2.1, .0, .86), (0, 2.65, .35, .70)], g, .55), T("body_neck", [(0, 2.45, .3, .70), (0, 3.55, .65, .55)], g, .3)]
    hc = A([0, 4.15, .75])
    head = [B("head_skull", hc, (2.35, 2.1, 2.1), g, .25), B("head_cheek", (.55, 3.75, 1.2), (1.2, 1.0, 1.2), g, .3, mirror="x"),
            T("head_muzzle", [(0, 3.85, 1.45, .66), (0, 3.62, 2.35, .50)], g, .28), B("head_brow", (.62, 4.75, 1.45), (.95, .6, .85), g, .25, mirror="x")]
    limbs = []; horn = []
    for sx, n in ((1, "r"), (-1, "l")):
        limbs += [T(f"leg_f{n}", [(sx*.70, 2.3, .35, .46), (sx*1.12, 1.35, .60, .31), (sx*1.15, .34, 1.2, .29)], g, .2),
                  M(f"leg_th{n}", (sx*.90, 1.8, -1.35), (sx*1.30, .85, -.45), .85, 1.45, g, .2, long=1.3),
                  T(f"leg_h{n}", [(sx*1.25, .85, -.5, .42), (sx*1.45, .40, -1.05, .27), (sx*1.55, .26, -.25, .25)], g, .15)]
        for m, x, z in (("f", 1.15, 1.2), ("h", 1.55, -.22)):
            for i, a in enumerate((-.42, 0, .42)):
                tip = (sx*(x+a*.9), .14, z+.62-abs(a)*.3)
                limbs.append(T(f"leg_toe{m}{n}{i}", [(sx*x, .28, z, .24), (sx*(x+a*.5), .2, z+.35-abs(a)*.15, .17), (*tip, .12)], g, .06))
                horn.append(T(f"claw{m}{n}{i}", [(*tip, .085), (tip[0]+sx*a*.15, .045, tip[2]+.25, .02)], spike))
    tailp = [(0, 1.15, -2.0, .60), (.35, .55, -2.95, .44), (1.55, .35, -3.25, .33), (2.75, .25, -2.6, .22), (2.9, .2, -1.55, .10)]
    tail = [T("tail", tailp, g, .3)]
    bands = [B(f"b{i}", (0, y, z), (w, .40, 1.6), belly, rotate=[r, 0, 0]) for i, (y, z, w, r) in enumerate(((3.35, 1.15, 1.0, -28), (2.90, 1.15, 1.2, -18), (2.45, 1.05, 1.35, -5), (2.0, .95, 1.45, 8), (1.55, .80, 1.5, 22), (1.1, .50, 1.5, 40)))]
    under = patches("plates", core, [B("u", (0, 2.2, 1.2), (1.25, 2.9, 1.5), "#b8925e")], "#b8925e", .012, blend=0, only=["body_t", "body_n"])
    plates = patches("belly", core, bands, belly, .035, blend=0)
    lip = patches("jaw", head, [B("j", (0, 3.15, 2.1), (1.9, .75, 2.0), belly)], belly, .015, blend=0, only=["head_muzzle", "head_ch"])
    horns = [T("horn", [(.55, 4.95, .65, .32), (.85, 5.65, .25, .22), (.95, 6.05, -.35, .04)], horn_c, .02, mirror="x"),
             T("horn_s", [(.18, 5.1, 1.1, .14), (.2, 5.45, .85, .03)], horn_c, .02, mirror="x")]
    spikes = []
    for i, (y, z, s) in enumerate(((5.25, .45, .24), (5.0, -.15, .22), (3.55, -.05, .22), (2.68, -.55, .25), (2.4, -1.2, .28), (2.2, -1.85, .28))):
        spikes.append(T(f"sp{i}", [(0, y-.15, z+.08, s*.75), (0, y+s*1.5, z-.18, .035)], spike, .02))
    pt = curve(tailp, 20)
    for i, u in enumerate((.18, .32, .46, .60, .73)):
        p = pt[int(u*(len(pt)-1))]; r = p[3]; spikes.append(T(f"tsp{i}", [(p[0], p[1]+r*.75, p[2], r*.36), (p[0], p[1]+r+.28, p[2]-.08, .03)], spike, .02))
    frill = [grp("head_frill", [poly("a", [(0, -.1), (.8, .3), (.2, .45)], -.06, .06, memb), poly("b", [(0, -.2), (.68, -.28), (.8, .3)], -.06, .06, memb), poly("c", [(0, -.4), (.68, -.28), (0, -.1)], -.06, .06, memb),
                                T("r1", [(0, .1, 0, .13), (.8, .3, 0, .05)], g), T("r2", [(0, -.2, 0, .13), (.68, -.28, 0, .05)], g)], at=[.98, 4.1, .35], rotate=[0, 60, 8], mirror="x")]
    # wing in its own plane: u outwards, v up; wrist at (.9, 1.5)
    W = (.85, 1.45); tips = [(2.85, 1.35), (2.3, .25), (1.35, -.25)]; root = [(0, 0), (.45, -.35)]
    tri = [[W, tips[1], tips[0]], [W, tips[2], tips[1]], [W, root[1], tips[2]], [W, root[0], root[1]]]
    def ccw(t):
        a, b, c = t; return t if (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]) > 0 else [a, c, b]
    web = [poly(f"w{i}", ccw(t), -.055, .055, memb) for i, t in enumerate(tri)]
    for i, (a, b) in enumerate(((tips[0], tips[1]), (tips[1], tips[2]))):
        m = ((a[0]+b[0])/2, (a[1]+b[1])/2); du, dv = b[0]-a[0], b[1]-a[1]; l = (du*du+dv*dv)**.5; nu, nv = dv/l, -du/l
        if nu*(m[0]-W[0])+nv*(m[1]-W[1]) < 0: nu, nv = -nu, -nv
        web.append(B(f"sc{i}", (m[0]+nu*l*.30, m[1]+nv*l*.30, 0), (l*.80, l*.80, .6), memb, mode="sub"))
    bones = [T("arm", [(0, 0, 0, .25), (.30, .95, 0, .18), (*W, 0, .17)], g, .05), *[T(f"fg{i}", [(*W, 0, .12), (W[0]*.45+t[0]*.55, W[1]*.45+t[1]*.55+(.28 if i == 0 else .15), 0, .09), (*t, 0, .085)], g, .03) for i, t in enumerate(tips)],
             T("thumb", [(*W, 0, .11), (W[0]-.1, W[1]+.45, 0, .025)], horn_c, .02)]
    wings = [grp("wing", [grp("w", [*web, *bones], at=[.4, 2.3, -1.05], rotate=[0, 68, 6])], mirror="x")]
    eyes = eye(head, hc, 33, 9, .42, "#e0961c", rim="#3c4a24", pr=.64, sink=.62, rs=.9)
    face = [B("nostril", (.23, 3.82, 2.82), (.17, .13, .14), "#3a4422", .02, mirror="x"), fline("mouth", head, ((0, 3.33), (.30, 3.35), (.55, 3.52)), .045, "#465228")]
    return done("Small friendly dragon sitting: big head with large amber eyes, two curved horns and ear frills, ridged back spikes, banded tan belly, little bat wings and a curled tail.",
                core+head, [*core, *limbs, *head, *tail, *frill, *wings, under, plates, lip, *face], (0, 5.1, .75), .072, eyes=eyes, horn=[*horns, *spikes, *horn], hsize=2.3,
                coat_mat="skin", coat_name="Skin", thick=.18, setting=("mountain",))

# ------------------------------------------------------------------ ox
@piece("ox")
def ox():   # draught ox standing, 1.45 m at the shoulder, 1.8 m to the horn tips
    br, dk, muz, hoof, horn_c = "#8a5034", "#5a3222", "#9a786c", "#4a3a30", "#d8ccb4"
    core = [B("body_chest", (0, 3.6, .85), (2.4, 2.75, 2.4), br), T("body_barrel", [(0, 3.65, .7, 1.22), (0, 3.55, -.7, 1.28), (0, 3.75, -2.0, 1.15)], br, .45), B("body_hip", (0, 3.85, -2.05), (2.3, 2.35, 2.0), br, .35),
            B("body_withers", (0, 4.5, .55), (1.7, 1.45, 2.0), br, .5), T("body_neck", [(0, 3.95, 1.3, 1.02), (0, 4.45, 2.35, .72)], br, .4), T("body_dewlap", [(0, 3.75, 2.15, .42), (0, 2.85, 1.75, .30), (0, 2.45, 1.0, .22)], br, .35)]
    hc = A([0, 4.65, 2.75])
    head = [B("head_skull", hc, (1.55, 1.35, 1.25), br, .25), B("head_jawb", (.38, 4.25, 2.8), (.8, 1.1, .95), br, .3, mirror="x"),
            T("head_face", [(0, 4.65, 3.0, .60), (0, 3.70, 3.55, .42)], br, .25), B("head_muzzle", (0, 3.55, 3.62), (1.08, .78, .82), muz, .14)]
    limbs = []; hoofs = []
    for sx, n in ((1, "r"), (-1, "l")):
        dz = .3*sx
        limbs += [T(f"leg_f{n}", [(sx*.80, 3.5, .95, .66), (sx*.82, 1.9, 1.05+dz*.4, .36), (sx*.82, 1.2, 1.05+dz*.6, .25), (sx*.82, .38, 1.15+dz, .25)], br, .25),
                  T(f"leg_h{n}", [(sx*.72, 3.8, -2.0, .80), (sx*.86, 2.45, -1.75-dz*.3, .46), (sx*.84, 1.55, -2.5-dz*.7, .29), (sx*.84, .38, -2.25-dz, .24)], br, .3)]
        for m, z in (("f", 1.18+dz), ("h", -2.22-dz)):
            hoofs += [T(f"hoof{m}{n}{i}", [(sx*(.82+d), .40, z, .19), (sx*(.82+d*1.25), .15, z+.17, .22)], hoof, .02) for i, d in enumerate((-.14, .14))]
    horns = [T("horn", [(.50, 5.15, 2.65, .25), (1.20, 5.20, 2.62, .20), (1.70, 5.55, 2.66, .14), (1.82, 6.30, 2.74, .045)], horn_c, .03, mirror="x")]
    htips = []
    ears = [grp("head_ear", [M2("s", (.45, 0, 0), (1.05, .62, .28), br, (0, 0, 0)), M2("cup", (.50, -.02, .16), (.70, .38, .20), "#a8705c", (0, 0, 0), .03, mode="sub")], at=[.65, 4.9, 2.55], rotate=[0, 8, -14], blend=.12, mirror="x")]
    forelock = [B("head_lock", (0, 5.22, 2.9), (1.0, .55, .75), "#94492a", .2)]
    tail = [T("tail", [(0, 4.55, -2.9, .22), (0, 3.6, -3.25, .13), (0, 1.9, -3.2, .10)], br, .2), T("tuft", [(0, 2.1, -3.2, .11), (0, 1.55, -3.2, .25), (0, .95, -3.18, .04)], dk, .06)]
    shade_ = patches("dark", core+limbs+head, [B("knees", (0, .9, 0), (4, 2.4, 7), dk), B("neck", (0, 3.0, 2.0), (1.6, 2.2, 1.6), dk), B("nosedark", (0, 4.0, 3.55), (1.0, .8, .9), dk)], dk, .012, blend=.25, only=["leg", "body_dewlap", "head_face"])
    ringm = patches("lip", head, [B("l", (0, 3.55, 4.0), (1.3, .9, .7), "#a88878")], "#a88878", .014, blend=0, only=["head_muzzle"])
    eyes = eye(head, hc, 45, 5, .14, "#20120a", rim="#3a1e12", sink=.5)
    nose = [B("nostril", (.27, 3.62, 4.04), (.24, .19, .16), "#2a1a16", .03, mirror="x", rotate=[0, 0, 25]), fline("mouth", head, ((0, 3.27), (.2, 3.28), (.42, 3.36)), .035, "#3a2620")]
    return done("Ox standing: heavy reddish-brown draught animal with long upcurved pale horns, broad muzzle, dewlap, cloven hooves and a tufted tail.",
                core+head, [*core, *limbs, *head, *ears, *forelock, *tail, shade_, ringm], (0, 5.3, 2.75), .28, skin=nose, eyes=eyes, horn=[*horns, *hoofs], hsize=1.55, setting=("farm",), thick=.25)

# ------------------------------------------------------------------ merino ram
@piece("merino_ram")
def merino_ram():   # standing, 1.05 m to the top of the horns
    wool, face, hoof, horn_c = "#e6d7b6", "#f6f2e8", "#8a745c", "#b8936e"
    core = [B("body_chest", (0, 3.5, .65), (2.85, 2.85, 2.5), wool), T("body_barrel", [(0, 3.6, .5, 1.45), (0, 3.65, -.8, 1.52), (0, 3.7, -1.7, 1.35)], wool, .4), B("body_hip", (0, 3.75, -1.75), (2.7, 2.7, 2.3), wool, .35),
            T("body_neck", [(0, 3.9, 1.2, 1.15), (0, 4.8, 2.0, .80)], wool, .35), B("body_brisket", (0, 2.95, 1.35), (2.1, 1.85, 1.6), wool, .4)]
    hc = A([0, 5.15, 2.4])
    capw = [B("head_wool", (0, 5.55, 2.3), (1.35, .95, 1.25), wool, .12), B("head_nape", (0, 5.1, 2.0), (1.55, 1.4, 1.2), wool, .3)]
    head = [B("head_skull", hc, (1.12, 1.10, 1.05), face, .1), T("head_muzzle", [(0, 5.05, 2.65, .50), (0, 4.28, 3.18, .32)], face, .22), B("head_nosepad", (0, 4.24, 3.22), (.66, .50, .52), face, .14)]
    folds = [T(f"body_fold{i}", [(-x, y+.28, z-.25, r*.7), (0, y, z, r), (x, y+.28, z-.25, r*.7)], wool, .14) for i, (x, y, z, r) in enumerate(((.80, 3.85, 2.0, .24), (.95, 3.20, 2.05, .25)))]
    limbs = []; hoofs = []
    for sx, n in ((1, "r"), (-1, "l")):
        dz = .25*sx
        limbs += [T(f"leg_f{n}", [(sx*.80, 2.7, .85, .40), (sx*.80, 1.35, .95+dz*.6, .21), (sx*.80, .32, 1.0+dz, .18)], face, .08),
                  T(f"leg_h{n}", [(sx*.85, 2.8, -1.8, .42), (sx*.85, 1.45, -2.25-dz*.6, .22), (sx*.85, .32, -2.0-dz, .18)], face, .08)]
        for m, z in (("f", 1.02+dz), ("h", -1.98-dz)):
            hoofs += [T(f"hoof{m}{n}{i}", [(sx*(.80+d), .33, z, .14), (sx*(.80+d*1.3), .12, z+.12, .17)], hoof, .02) for i, d in enumerate((-.10, .10))]
    cuffs = [B(f"body_cuff{i}", (.80, 2.45, z), (.95, 1.0, .95), wool, .3, mirror="x") for i, z in enumerate((.9, -1.85))]
    hp = [(.42, 5.72, 2.45, .34), (1.05, 6.0, 2.15, .33), (1.55, 5.45, 1.95, .30), (1.50, 4.65, 2.25, .26), (1.08, 4.60, 2.80, .21), (1.28, 5.05, 3.0, .15), (1.95, 4.98, 2.85, .045)]
    horns = [T("horn", hp, horn_c, .02, mirror="x")]
    pt = curve(hp, 30); ridges = []
    for i, u in enumerate((.10, .18, .26, .34, .42, .50, .58)):
        j = int(u*(len(pt)-1)); d = unit(pt[j+1][:3]-pt[j][:3]); r = pt[j][3]
        ridges.append(B(f"ridge{i}", pt[j][:3], (2.2*r, 2.2*r, .16), "#a07c5a", rotate=R(frame(d, (0, 0, 1) if abs(d[1]) > .8 else (0, 1, 0))), mirror="x"))
    ears = [grp("head_ear", [M2("s", (.35, 0, 0), (.80, .40, .22), face, (0, 0, 0)), M2("cup", (.38, -.02, .12), (.55, .24, .16), "#dcab9a", (0, 0, 0), .02, mode="sub")], at=[.50, 5.20, 2.55], rotate=[0, 6, -20], blend=.1, mirror="x")]
    tail = [T("body_tail", [(0, 4.0, -2.75, .45), (0, 3.1, -3.05, .32)], wool, .2), B("body_ham", (.72, 3.55, -1.95), (1.55, 2.0, 1.7), wool, .2, mirror="x"), B("body_shoulder", (.78, 3.7, .75), (1.45, 2.1, 1.6), wool, .2, mirror="x")]
    eyes = eye(head, hc, 37, 4, .15, "#6a4418", rim="#6a4a38", sink=.5)
    nose = [fline("nose", head, ((0, 4.28), (.12, 4.36), (.22, 4.45)), .06, "#c4968a"), fline("split", head, ((0, 4.28), (0, 4.08)), .03, "#8a6a5e", False),
            fline("mouth", head, ((0, 4.06), (.14, 4.01), (.27, 4.06)), .03, "#8a6a5e")]
    return done("Merino ram standing: thick cream fleece with neck folds, white face and thin legs, big ridged horns curled round beside the head.",
                core+capw+head, [*core, *folds, *cuffs, *capw, *tail], (0, 5.95, 2.4), .166, skin=nose, eyes=eyes, horn=[*horns, *ridges, *hoofs], hsize=1.3,
                extra=[("Fur", "fur", [grp("facefur", [*head, *ears, *limbs])], .8)], coat_mat="wool", coat_name="Wool", setting=("farm",), thick=.25)

run(__file__)
