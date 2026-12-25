"""Quality redo: uniform, nightgown, snowsuit, blouse, leech, tick, willow_tree, maple_tree.
Usage: python tools/designs/ga_08.py [id ...] [a|b]     a writes candidate c02, b writes c03 (two constructions).
Clothes are drawn in decimetres, the leech in centimetres, the tick in millimetres, inside a group of their real size."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from ga_06 import *
import numpy as np

# ---------------------------------------------------------------- clothes: helpers
WO, ST = "#c08a52", "#b4b8bd"
def hanger(dy, w=1., up=1.):
    """Wooden bar with flat faces and a steel hook, in the shoulders of a shirt whose neck is at y 7 + dy."""
    bar = [spl("arms", [(x*w, y+dy, -.12, r) for x, y, r in ((-1.80, 6.44, .26), (-1.05, 6.88, .27), (-.35, 7.18, .25), (0, 7.26, .25), (.35, 7.18, .25), (1.05, 6.88, .27), (1.80, 6.44, .26))], WO), *[box(f"flat{q}", [0, 6.8+dy, -.12+q*.60], [9, 4, .8], WO, mode="sub", blend=.03) for q in (1, -1)]]
    pts = [(0, 7.35), (0, 7.80), (.10, 8.02), (.30, 8.24), (.24, 8.55), (-.04, 8.68), (-.32, 8.52), (-.37, 8.30)]
    hook = [spl("hook", [(x, 7.35+(y-7.35)*up+dy, -.12, .062) for x, y in pts], ST), ball("tip", [-.37, 7.35+.93*up+dy, -.12], [.17]*3, ST), cyl("collar", [0, 7.55+dy, -.12], .13, .10, ST, round=.3)]
    return [grp("hanger", bar)], hook
def shoulders(dy, c, w=1., r=1.):
    return [spl("shoulder", [(.40, 6.98+dy, -.12, .47*r), (1.05*w, 6.74+dy, -.12, .47*r), (1.78*w, 6.32+dy, -.10, .50*r)], c, .28, **M), spl("nape", [(-.42, 6.88+dy, -.45, .44*r), (0, 6.90+dy, -.55, .46*r), (.42, 6.88+dy, -.45, .44*r)], c, .25)]
def folds(F, rows, c):
    """rows: (view, points, width). Soft raised folds that fade at both ends."""
    return [F.line(f"fold{i}", v, q, w, c, -w*.50, w, 3, fade=True) for i, (v, q, w) in enumerate(rows)]
def open_(n, T_, c, o=0., r=1.6): e, d = T_.at(1)[:3], T_.dir(1); return rod(n, e+d*o, e+d*1.6, r, c, mode="sub", blend=.02)
def along(T_, n, u0, u1, az, r, c, lift=-.5, m=4, both=False, **k):
    """A fold that runs down a sleeve. r: start and end radius."""
    m += 2; us = np.linspace(u0, u1, m); rs = np.linspace(r[0], r[1], m); f = [0, .6, *[1]*(m-2)] if not both else [0, .6, *[1]*(m-4), .6, 0]
    return spl(n, [[*T_.on(u, az, q*(lift*e-1.3*(1-e)))[0], max(q*(.5+.5*e), .012)] for u, q, e in zip(us, rs, f)], c, k.pop("blend", max(r)*.9), **k)
def slab(n, T_, u0, u1, r, c, **k): return rod(n, T_.at(u0)[:3], T_.at(u1)[:3], r, c, **k)

# ---------------------------------------------------------------- uniform: work jacket and cargo trousers on one hanger
def uniform(kind):
    a = kind == "a"; N, ND, NL, IN, GY, GY2 = "#3a4a7c", "#232e52", "#43548a", "#27335a", "#b9bdc0", "#8f9497"; BR = "#6d6a5c"; t = .10; dy = 6.3; Y0 = 6.62
    rows = [(6.0, 2.00, 1.04, 0), (7.3, 2.06, 1.07, 0), (8.6, 2.12, 1.09, .02), (10.2, 2.16, 1.11, .04), (11.3, 2.16, 1.08, .04), (12.1, 1.98, .96, 0), (12.6, 1.62, .78, -.05)]
    if not a: rows = [(6.0, 1.86, 1.00, 0), (7.1, 1.94, 1.05, 0), (7.9, 2.16, 1.18, .02), (10.2, 2.20, 1.16, .04), (11.3, 2.18, 1.10, .04), (12.1, 1.98, .96, 0), (12.6, 1.62, .78, -.05)]
    torso = [*ovals("body", rows, N), *shoulders(dy, N), ball("chest", [.95, 11.2, .52], [1.7, 1.9, .90], N, blend=.35, **M)]
    C0 = Cloth(torso); fr, bk = C0.fr, C0.bk
    fl = folds(C0, [(fr, [(1.95, 10.9), (1.70, 10.0), (1.55, 9.0)], .12), (fr, [(-1.95, 10.8), (-1.72, 9.8), (-1.66, 8.8)], .12), (fr, [(1.25, 9.7), (1.18, 8.5), (1.25, 7.4)], .13), (fr, [(-1.05, 9.6), (-1.12, 8.4), (-1.05, 7.4)], .13), (fr, [(.65, 9.4), (.60, 8.3), (.66, 7.4)], .10), (fr, [(-.55, 9.3), (-.62, 8.3), (-.58, 7.4)], .10),
                    (bk, [(1.7, 11.0), (1.2, 10.2), (1.1, 8.9)], .13), (bk, [(-1.7, 11.0), (-1.25, 10.1), (-1.15, 8.8)], .13), (bk, [(.55, 9.6), (.48, 8.5), (.55, 7.4)], .13), (bk, [(-.5, 9.4), (-.58, 8.4), (-.5, 7.4)], .12)], N)
    base = [*torso, *fl]; C = Cloth(base)
    TU = {q: Tube([(s*1.74, 12.42, -.10, .66), (s*2.26, 11.35, -.06, .68), (s*2.66, 10.0, .02+z, .62), (s*2.98, 8.6, .16+z, .55), (s*3.24, 7.30, .34+z, .47)] if a else [(s*1.74, 12.42, -.10, .66), (s*2.30, 11.30, -.06, .69), (s*2.62, 9.9, .04+z, .63), (s*2.72, 8.5, .26+z, .56), (s*2.76, 7.05, .52+z, .47)]) for q, s, z in (("L", 1, .03), ("R", -1, -.03))}
    sl, trims, seams, btn = [], [], [], []
    for q, s in (("L", 1), ("R", -1)):
        T_ = TU[q]; k = [T_.shape("sleeve", N)]
        for i, (u, r_, a0, a1, sn) in enumerate(((.20, .10, 40, 230, .06), (.36, .10, 180, 340, -.05), (.46, .12, 60, 250, .04), (.53, .12, 80, 270, -.03), (.60, .11, 100, 280, .04), (.76, .10, 30, 200, -.03), (.84, .10, 190, 350, .03))): k.append(T_.ring(f"crease{i}", u, r_, N, a0 if s > 0 else -a0, a1 if s > 0 else -a1, lift=-r_*.55, slant=sn, m=6, fade=True, blend=r_))
        sl.append(grp("Sleeve"+q, [*k, open_("end", T_, N)], blend=.08)); e, d = T_.at(1), T_.dir(1)
        cu = grp("Cuff"+q, [rod("band", T_.at(.915)[:3], e[:3]+d*.02, e[3]+.085, NL, round=.12), rod("bore", e[:3]-d*1.2, e[:3]+d*.5, e[3]-.07, IN, mode="sub")]); trims.append(cu)
        seams += [T_.ring("armhole"+q, .07, .028, ND, 0, 360, lift=0, m=14, mode="sub", blend=.015)]
        trims.append({**T_.ring("cuff_seam"+q, .972, .020, ND, 0, 360, lift=.075-.0, m=14, mode="sub", blend=.012)}); p, n = T_.on(.955, 200 if s > 0 else 160, .085); btn.append(grp("cuff_snap"+q, [cyl("disc", [0, 0, 0], .095, .07, BR, axis="z", round=.4)], at=R(p), rotate=euler(basis((0, 1, 0), n))))
    allb = [*base, *sl]
    # what is laid on: placket, pockets, flaps, bands, each the jacket's own surface a step proud
    band = over_("Hem_band", base, [box("b", [0, Y0+.27, 0], [9, .56, 6], N)], .055, NL, .04, [box("tab_line", [sg*1.55, Y0+.27, 0], [.04, 1, 6], ND, mode="sub") for sg in (1, -1)])
    plk = over_("Placket", base, [box("b", [.03, 9.4, 2], [.50, 7, 4], N)], .075, NL, .04, [box("stitch", [-.13, 9.4, 2], [.022, 7, 4], ND, mode="seam", blend=.016)])
    bag = lambda sg: over_(f"Pocket{sg}", base, [box("b", [sg*1.07, 10.42, 2], [1.24, 1.42, 4], N, round=.04)], .065, N, .04, [box("pleat", [sg*1.07, 10.3, 2], [.05, 1.2, 4], ND, mode="sub")] if not a else [box("stitch", [sg*1.07, 10.44, 2], [1.12, 1.32, 4], ND, mode="seam", blend=.014)])
    flap = lambda sg: over_(f"Flap{sg}", base, [box("b", [sg*1.07, 11.03, 2], [1.32, .46, 4], N, round=.10)] if a else [poly("b", [(sg*.40, 11.26), (sg*1.74, 11.26), (sg*1.74, 10.92), (sg*1.07, 10.70), (sg*.40, 10.92)], .0, 4, N)], .125, NL, .04)
    refl = [over_(f"Reflector{sg}", base, [box("b", [sg*1.10, 11.52, 2], [1.50, .40, 4], GY)], .075, GY, .02, [box("rim", [sg*1.10, 11.52, 2], [1.40, .30, 4], GY2, mode="seam", blend=.014)]) for sg in (1, -1)]
    refl.append(over_("Reflector_back", base, [box("b", [0, 11.40, -2], [3.40, .40, 4], GY)], .075, GY, .02, [box("rim", [0, 11.40, -2], [3.30, .30, 4], GY2, mode="seam", blend=.014)]))
    for i, y in enumerate((11.55, 10.60, 9.62, 8.64, 7.72, 6.90)): o, e = C.frame(fr, (.06, y), .085+(.0 if i < 5 else .01)); btn.append(grp(f"snap{i}", [cyl("disc", [0, 0, 0], .125, .09, BR, axis="z", round=.4), cyl("dish", [0, 0, .06], .07, .07, "#4f4d43", axis="z", mode="sub", round=.2)], at=o, rotate=e))
    for sg in (1, -1): o, e = C.frame(fr, (sg*1.07, 10.93), .13); btn.append(grp(f"flap_snap{sg}", [cyl("disc", [0, 0, 0], .095, .08, BR, axis="z", round=.4)], at=o, rotate=e))
    seams += [C.line("yoke_back", bk, [(-1.75, 11.75), (-.9, 11.70), (0, 11.72), (.9, 11.70), (1.75, 11.75)], .026, ND, .004, .02, 4, mode="sub"), *[C.line(f"side_seam{sg}", C.rt if sg > 0 else C.lt, [(0, 10.9), (0, 9.7), (0, 8.4), (0, 7.2)], .026, ND, .004, .02, 4, mode="sub") for sg in (1, -1)],
              *[C.line(f"back_pleat{sg}", bk, [(sg*1.25, 11.1), (sg*1.20, 10.0), (sg*1.15, 8.8), (sg*1.10, 7.25)], .045, ND, .004, .03, 4, mode="sub") for sg in (1, -1)]]
    # shoulder patch: a shield in an oval, no lettering
    T_ = TU["L"]; p, n = T_.on(.23, -55, 0); up_ = unit(-T_.dir(.23)); Mx = basis(up_, n); E = lambda nm, rx, ry, c, g: grp(nm, [grp("where", [S("cylinder", "o", [0, 0, 0], [2*rx, 2, 2*ry], c, axis="z")], at=R(p), rotate=euler(Mx)), {**grp("skin", bigger([T_.shape("s", c)], g, c)), "mode": "intersect", "blend": .015}])
    sh = grp("shield", [grp("where", [poly("body", [(-.17, .20), (.17, .20), (.19, -.02), (0, -.25), (-.19, -.02)], -1, 1, "#8c2f33")], at=R(p), rotate=euler(Mx)), {**grp("skin", bigger([T_.shape("s", "#8c2f33")], .115, "#8c2f33")), "mode": "intersect", "blend": .01}])
    patch_ = [E("patch_edge", .36, .42, "#7a5a2c", .06), E("patch_field", .29, .35, "#d8c48f", .09), sh]
    # neck, and a shirt collar folded down over it
    vee = grp("neck_cut", [poly("v", [(0, 12.02), (.80, 13.35), (.80, 14.4), (-.80, 14.4), (-.80, 13.35)], .0, 4, IN), S("cylinder", "neck_hole", [0, 13.95, -.14], [1.62, 2.0, 1.30], IN)], mode="sub", blend=.02)
    leaf = [(1.00, 11.78), (1.30, 12.65)] if a else [(.90, 11.80), (1.34, 12.60)]
    skin = lambda g, c=NL: {**grp("skin", bigger(torso, g, c)), "mode": "intersect", "blend": .05}
    collar = grp("Collar", [grp("front", [poly("leaf1", [(.03, 12.06), *leaf, (1.24, 13.2), (1.15, 14), (.03, 14)], .0, 4, NL)], **M), grp("rear", [box("fall", [0, 13.45, -1.6], [2.62, 1.72, 3.2], NL, round=.0), S("cylinder", "corner", [0, 14.05, -1.6], [3.1, 6, 3.1], NL, axis="z", mode="intersect", blend=.1)], blend=.02), skin(.155)])
    cw = grp("collar_neck", [poly("v", [(0, 12.10), (.76, 13.25), (.76, 14.4), (-.76, 14.4), (-.76, 13.25)], .0, 4, NL), S("cylinder", "neck_hole", [0, 13.95, -.14], [1.50, 2.2, 1.18], NL)], mode="sub", blend=.04)
    Nk = Cloth(torso); P, _ = Nk.at(Nk.dn if False else (lambda x, z: ((x, 20, z), (0, -1, 0))), [(.80*math.sin(q), -.14+.68*math.cos(q)) for q in np.radians(np.linspace(62, 298, 11))], .13)
    roll = [spl("collar_roll", [(*p_, .10) for p_ in P], NL, .06)]
    Cs = Cloth([*torso]); cst = [Cs.line(f"collar_stitch{sg}", fr, [(sg*.14, 12.13), (sg*.92, 11.90), (sg*1.18, 12.62), (sg*1.14, 13.05)], .014, ND, .158, .01, 1, mode="sub") for sg in (1, -1)]
    hollow = {**grp("hollow", [*bigger(torso, -t, IN), *[grp("arm", [bigger([TU[q].shape("arm", IN)], -t, IN)[0]]) for q in "LR"]]), "mode": "sub"}
    cut = box("hem_cut", [0, Y0-5, 0], [20, 10, 20], ND, mode="sub", blend=.03)
    jacket = grp("Jacket", [*base, *sl, *seams, plk, bag(1), bag(-1), flap(1), flap(-1), *refl, band, *patch_, hollow, vee, cut])
    # trousers
    hip = ovals("hip", [(9.6, 1.66, .84, 0), (8.3, 1.80, .92, 0), (7.0, 1.90, .96, 0), (5.9, 1.92, .96, 0)], N, .4)
    lx = (1.00, 1.02, 1.03, 1.04, 1.05) if a else (.98, 1.02, 1.04, 1.06, 1.08)
    legs = {s: spl("leg"+q, [(s*x, y, z*s*.5, r) for x, y, z, r in zip(lx, (6.2, 4.7, 3.0, 1.2, -.6), (0, .02, .06, .05, .04), (.90, .87, .79, .74, .72))], N, .16) for q, s in (("L", 1), ("R", -1))}
    pb = [*hip, *legs.values()]; P0 = Cloth(pb); pf = folds(P0, [(fr, [(.25, 5.75), (.70, 5.45), (1.3, 5.35)], .10), (fr, [(-.25, 5.70), (-.75, 5.35), (-1.35, 5.30)], .10), (fr, [(.55, 3.35), (1.0, 3.05), (1.55, 3.15)], .10), (fr, [(-.55, 3.25), (-1.05, 2.95), (-1.6, 3.10)], .10), (fr, [(.65, 2.85), (1.1, 2.62), (1.6, 2.72)], .09), (fr, [(.60, .85), (1.1, .60), (1.7, .75)], .09), (fr, [(-.60, .95), (-1.1, .68), (-1.7, .80)], .09),
        (bk, [(.4, 5.5), (.9, 5.15), (1.5, 5.3)], .11), (bk, [(-.4, 5.6), (-.9, 5.2), (-1.5, 5.3)], .11), (bk, [(.5, 3.1), (1.0, 2.9), (1.6, 3.1)], .10), (bk, [(-.5, 3.2), (-1.0, 2.95), (-1.6, 3.1)], .10)], N)
    pb2 = [*pb, *pf]; Pc = Cloth(pb2); ps = []; pk = []
    for s in (1, -1):
        ps += [Pc.line(f"crease{s}", fr, [(s*lx[1], 5.6), (s*lx[2], 3.6), (s*lx[2], 2.0), (s*lx[3], .1)], .026, N, -.012, .03, 4), Pc.line(f"crease_back{s}", bk, [(s*lx[1], 5.6), (s*lx[2], 3.6), (s*lx[2], 2.0), (s*lx[3], .1)], .026, N, -.012, .03, 4),
               Pc.line(f"out_seam{s}", C.rt if s > 0 else C.lt, [(0, 6.4), (0, 4.4), (0, 2.4), (0, .05)], .026, ND, .004, .02, 4, mode="sub")]
        lb = [legs[s]]; X = s*2.15
        pk += [over_(f"Cargo{s}", lb, [box("b", [X, 4.55, .12], [2.0, 1.72, 1.36], N, round=.05)], .125, N, .05, [box("pleat", [X, 4.4, .12], [2, 1.5, .10], ND, mode="sub", blend=.03)]), over_(f"Cargo_flap{s}", lb, [box("b", [X, 5.33, .12], [2.1, .56, 1.48], N, round=.08)], .195, NL, .04)]
        for z in (.52, -.28): o, e = Cloth(bigger(lb, .195)).frame(C.rt if s > 0 else C.lt, (z, 5.22), .01); btn.append(grp(f"cargo_snap{s}{z}", [cyl("disc", [0, 0, 0], .09, .08, BR, axis="z", round=.4)], at=o, rotate=e))
    ps += [Pc.line("fly", fr, [(0, 7.2), (0, 6.4), (0, 5.62)], .030, ND, .004, .02, 3, mode="sub"), Pc.line("seat", bk, [(0, 7.2), (0, 6.4), (0, 5.62)], .030, ND, .004, .02, 3, mode="sub")]
    hems = over_("Trouser_hems", list(legs.values()), [box("h", [0, .17, 0], [9, .36, 9], N)], .035, N, .03)
    pants = grp("Trousers", [*pb2, *ps, *pk, hems, {**grp("hollow", [bigger([l], -t, IN)[0] for l in legs.values()]+bigger(hip, -t, IN)), "mode": "sub"}, box("floor", [0, -5, 0], [20, 10, 20], ND, mode="sub", blend=.02), box("waist", [0, 9.4+5, 0], [20, 10, 20], N, mode="sub")])
    bar, hook = hanger(dy)
    about = "Navy work uniform on a wooden hanger: a jacket and cargo trousers hanging below it, both empty but softly filled out. Mass: a torso of rounded-oval section with sloping shoulders and two bent sleeves; hips and two legs. Cut: hollow with the inside showing, V at the neck, seams, back pleats, stitching lines. Laid on, each the cloth's own surface a step proud: placket, breast pockets with flaps, grey reflective strips, hem band, shirt collar, cargo pockets with flaps, trouser hems and pressed creases. Added: folds at armpits, elbows and knees, cuffs, snaps, a shoulder patch with a plain shield, the hanger."
    return out_("uniform", ["work uniform", "uniform jacket", "guard uniform", "work clothes"], about, {"Wool": {"material": "wool", "hollow": True}, "Brass": "brass", "Wood": "wood", "Steel": "steel"},
                {"Wool": ([pants, jacket, *trims, grp("Collar_set", [collar, *roll, *cst, cw, {**hollow, "name": "hollow2"}])], .85), "Brass": (btn, .4, 1), "Wood": (bar, .55), "Steel": (hook, .3, 1)}, ["home", "shop"], .1, "wall")

# ---------------------------------------------------------------- nightgown
def nightgown(kind):
    a = kind == "a"; P, PD, PL, IN, RB = "#f0b6c1", "#c98593", "#f6c9d1", "#d594a2", "#e58fa5"; t = .09; dy = 2.35; YS = 7.72
    top = [*ovals("body", [(7.66, 1.76, .96, .03), (7.9, 1.77, .96, .03), (8.3, 1.72, .92, .0), (8.75, 1.45, .74, -.05)], P), *shoulders(dy, P, .95, .92)]
    g = np.random.default_rng(3); ax = lambda y: (float(np.interp(y, [-.6, 2, 4.5, 6.5, YS+.1], [2.46, 2.28, 2.06, 1.92, 1.80])), float(np.interp(y, [-.6, 2, 4.5, 6.5, YS+.1], [1.36, 1.27, 1.14, 1.05, .98])))
    ys = [YS+.02, 7.25, 6.2, 4.6, 2.8, 1.2, -.5]; body = []
    if a:       # the gathered skirt: cords side by side round an oval, each its own depth, melted together
        n = 34; ph = g.uniform(-.25, .25, n); am = g.uniform(0, 1, n); core = ovals("inner", [(y, ax(y)[0]-.16, ax(y)[1]-.16, .03) for y in ys], P, .4); body = core
        for i in range(n):
            pts = []
            for y in ys:
                f = 1-max(0, y)/YS; th = 2*math.pi*(i+ph[i]*f)/n; w, d = ax(y); r = .10+.135*f*(.65+.7*am[i]); o_ = (.04+.17*f)*(am[i]-.5); w2, d2 = w-r+o_, d-r+o_; cx = w2-d2; px, pz = math.sin(th), math.cos(th)
                s_ = np.linspace(0, 2*math.pi, 200); X = np.sign(np.sin(s_))*cx*(abs(np.sin(s_))**.55)*.98+d2*np.sin(s_); Z = d2*np.cos(s_); l = np.r_[0, np.cumsum(np.hypot(np.diff(X), np.diff(Z)))]; u = (th/(2*math.pi) % 1)*l[-1]
                pts.append((float(np.interp(u, l, X)), y, float(np.interp(u, l, Z))+.03, r))
            body.append(spl(f"gather{i}", pts, P, .075))
    else:
        body = ovals("skirt", [(y, *ax(y), .03) for y in ys], P); F0 = Cloth(body); s = []
        for v, sg in ((F0.fr, 1), (F0.bk, -1)):
            for i, x in enumerate(np.linspace(-1.55, 1.55, 13)):
                e = g.uniform(1.0, 5.2); w = g.uniform(.09, .14); s.append(F0.line(f"gather{sg}{i}", v, [(x, YS-.10), (x*1.05, (YS+e)/2+.6), (x*1.16, e-1.0 if e > 1.3 else .1)], w, P, -w*.35, w, 3, fade=True))
            for i, x in enumerate((-1.75, -1.05, -.35, .4, 1.15, 1.8)): x += g.uniform(-.1, .1); s.append(F0.line(f"fall{sg}{i}", v, [(x*.9, 5.2), (x, 2.8), (x*1.08, .02)], .19, P, -.07, .22, 3))
        body = [*body, *s]
    # flutter sleeves: short cones with folds that open towards the hem
    TU = {q: Tube([(s*1.55, 8.76, -.10, .52), (s*2.02, 8.36, -.08, .66), (s*2.36, 7.94, -.03, .73), (s*2.60, 7.52, .02, .79)]) for q, s in (("L", 1), ("R", -1))}; sl, trims = [], []
    for q, s in (("L", 1), ("R", -1)):
        T_ = TU[q]; k = [T_.shape("sleeve", P), *[along(T_, f"flute{i}", .18, 1.0, az+g.uniform(-5, 5), (.05, .15), P, -.35, 4, blend=.14) for i, az in enumerate(range(0, 360, 30))]]
        sl.append(grp("Sleeve"+q, [*k, open_("end", T_, PD, -.02)], blend=.07)); trims += [T_.ring("armhole"+q, .10, .022, PD, 0, 360, lift=.0, m=14, mode="sub", blend=.015)]
        wav = lambda n, u, r_, c, amp: spl(n, [(*T_.on(u, az, amp*(1 if i_ % 2 else -1)+amp*1.3)[0], r_) for i_, az in enumerate(np.arange(0, 361, 12))], c)
        trims += [wav("frill"+q, .985, .062, PL, .032), wav("frill_line"+q, .90, .026, PL, .0)]
    C = Cloth(top); fr, bk, az = C.fr, C.bk, C.az((0, 0)); hollow = {**grp("hollow", [*ovals("in", [(y, ax(y)[0]-.30 if a else ax(y)[0]-.10, ax(y)[1]-.30 if a else ax(y)[1]-.10, .03) for y in ys], IN), *bigger(top, -t, IN), *[bigger([TU[q].shape("arm", IN)], -t, IN)[0] for q in "LR"]]), "mode": "sub"}
    # round neck, low in front, with a rolled binding
    ring = []
    for q in np.radians(np.arange(0, 361, 15)): f = (.5+.5*math.cos(q)); ring.append((1.22*math.sin(q), 8.98-.72*f**1.6 if f < 1 else 8.26, -.14+.66*math.cos(q)))
    neck = [grp("neck_cut", [S("cylinder", "bowl", [0, 9.36, .9], [2.44, 6, 2.16], IN, axis="z"), S("cylinder", "hole", [0, 9.7, -.14], [2.40, 2.0, 1.34], IN)], mode="sub", blend=.02), box("top_cut", [0, 10.30, 0], [2.42, 2, 5], P, mode="sub", blend=.03)]
    neck[0]["children"][0] = grp("front", [S("cylinder", "bowl", [0, 9.36, 0], [2.44, 6, 2.16], IN, axis="z"), box("fronthalf", [0, 9, 3-.14], [6, 6, 6], IN, mode="intersect")])
    F = SDF(top); half = [(0, 8.28, 1.0), (.42, 8.36, .95), (.82, 8.62, .72), (1.10, 8.93, .40), (1.22, 9.12, .05), (1.20, 9.22, -.25), (.95, 9.25, -.62), (.5, 9.24, -.80), (0, 9.24, -.84)]
    H = snap(F, half, .02); pth = [*[(-p[0], p[1], p[2], .072) for p in H[::-1][:-1]], *[(*p, .072) for p in H]]; bind = [spl("binding", pth, PL)]
    seam = [spl("yoke_piping", [(*p, .050) for p in C.at(az, [(v, YS) for v in range(0, 361, 18)], .02)[0]], PL)]
    yk = [C.line(f"tuck{x}", fr, [(x, 7.80), (x, 8.02), (x*1.0, 8.22)], .020, PD, .003, .012, 2, mode="sub") for x in (-.45, -.3, -.15, .15, .3, .45)]
    side_ = [Cloth(body).line(f"side{sg}", C.rt if sg > 0 else C.lt, [(0, 6.6), (0, 4.2), (0, 2.0), (0, .1)], .024, PD, .004, .02, 4, mode="sub") for sg in (1, -1)] if not a else []
    o, e = C.frame(fr, (0, 7.80), .06); bow = [grp("Bow", [lens_("loop", 1), lens_("loop", -1), ball("knot", [0, 0, .05], [.15, .17, .14], RB), spl("tail1", [(.02, -.03, .02, .045), (.12, -.20, .03, .045), (.17, -.36, .01, .035)], RB), spl("tail2", [(-.02, -.03, .02, .045), (-.10, -.22, .03, .045), (-.19, -.34, .01, .035)], RB)], at=o, rotate=e)]
    hem = {**cyl("hem_curve", [0, 30, 0], 30, 20, PD, axis="z"), "mode": "intersect", "blend": .02}; hl = box("hem_stitch", [0, .30, 0], [9, .03, 9], PD, mode="seam", blend=.024)
    cloth = grp("Nightgown", [grp("upper", top), grp("gown", body, blend=.05), *sl, *trims[0::3], *yk, *side_, hl, hollow, *neck, hem], blend=.0)
    bar, hook = hanger(dy-.12, .92)
    about = "Pink cotton nightgown, empty but softly filled out, on a wooden hanger. Mass: a smooth yoke of rounded-oval section with sloping shoulders; below its seam a full skirt " + ("made of cords side by side round an oval, each with its own depth, so that the gathers open towards the hem" if a else "with gathers of different length laid on it and broad falls to the hem") + ". Cut: hollow with the inside showing, low round neck, curved hem with a stitch line, tucks. Added: flutter sleeves with a waved, rolled edge, rolled neck binding, piping on the yoke seam, a small bow."
    return out_("nightgown", ["nightie", "night dress", "sleeping gown"], about, {"Cotton": {"material": "cotton", "hollow": True}, "Wood": "wood", "Steel": "steel"}, {"Cotton": ([cloth, *trims[1::3], *trims[2::3], *bind, *seam, *bow], .85), "Wood": (bar, .55), "Steel": (hook, .3, 1)}, ["home", "bedroom"], .1, "wall")
def lens_(n, s, c="#e58fa5"):
    return grp(f"{n}{s}", [spl("rim", [(s*.03, 0, .03, .05), (s*.20, .12, .05, .055), (s*.33, .10, .02, .05), (s*.33, -.07, .02, .05), (s*.20, -.08, .05, .055), (s*.03, 0, .03, .05)], c), ball("fill", [s*.21, .015, .02], [.26, .16, .06], "#c96f87")])

# ---------------------------------------------------------------- snowsuit, a child's, standing by its own padding
def snowsuit(kind):
    a = kind == "a"; RD, RDD, NV, NVD, WH, BK = "#d2262f", "#98161f", "#26305a", "#171e3c", "#e6e8ec", "#1d2030"
    lev = [(3.05, 3.52, RD), (3.52, 3.98, RD), (3.98, 4.44, RD), (4.44, 4.90, RD), (4.90, 5.36, RD), (5.36, 6.34, RD), (6.34, 6.88, WH), (6.88, 7.55, NV)]
    hw = lambda y: float(np.interp(y, [3, 3.6, 4.6, 5.6, 6.6, 7.2, 7.8], [1.86, 1.92, 1.84, 1.80, 1.78, 1.70, 1.25])); hd = lambda y: float(np.interp(y, [3, 3.6, 4.6, 5.6, 6.6, 7.2, 7.8], [1.14, 1.22, 1.22, 1.22, 1.16, 1.04, .86]))
    LT = {s: Tube([(s*.86, 3.6, 0, .92), (s*.93, 2.6, .02, .90), (s*.98, 1.6, .05, .85), (s*1.02, .30, .06, .78)]) for s in (1, -1)}
    AT = {s: Tube([(s*1.55, 7.02, -.05, .66), (s*2.05, 6.30, -.02, .72), (s*2.45, 5.35, .10, .70), (s*2.72, 4.35, .26, .62)]) for s in (1, -1)}
    llev = [(0, .22, RD), (.22, .40, RD), (.40, .585, NV), (.585, .765, NV), (.765, 1.0, RD)]; alev = [(0, .16, RD), (.16, .34, RD), (.34, .50, RD), (.50, .66, RD), (.66, .82, RD), (.82, 1.0, RD)]; llev[2:4] = [(.36, .56, NV), (.56, .74, NV)]; llev[1] = (.18, .36, RD); llev[0] = (0, .18, RD); llev[4] = (.74, .88, RD); llev.append((.88, 1.0, RD))
    suit = []
    if a:       # one padded roll for every quilted row
        for i, (y0, y1, c) in enumerate(lev): y = (y0+y1)/2; h = y1-y0+.05; suit.append(S("cylinder", f"row{i}", [0, y, 0], [2*hw(y), h, 2*hd(y)], c, round=.80 if h < .8 else .5, blend=.03 if i else 0))
        suit += [spl("shoulder", [(0, 7.45, -.12, .44), (.45, 7.50, -.12, .44), (.95, 7.46, -.08, .48), (1.42, 7.18, -.05, .56)], NV, .10, **M)]
        for T, lv, nm in ((LT, llev, "leg"), (AT, alev, "arm")):
            for s in (1, -1):
                for i, (u0, u1, c) in enumerate(lv):
                    if nm == "arm" and i == 0: c = NV
                    d = T[s].dir((u0+u1)/2); suit.append(rod(f"{nm}{s}_{i}", T[s].at(u0)[:3]-d*.03, T[s].at(u1)[:3]+d*.03, T[s].at((u0+u1)/2)[3]+(-.03 if c == NV and nm == "arm" else .02), c, round=.95 if c == NV and nm == "arm" else .62, blend=.12 if c == NV and nm == "arm" else .03))
    else:       # one smooth padded body, coloured by zones that part in a groove; quilting cut in as rings
        mass = [*ovals("trunk", [(y, hw(y), hd(y), 0) for y in (3.2, 4.2, 5.2, 6.4, 7.1, 7.6)], RD), spl("shoulder", [(0, 7.45, -.12, .44), (.45, 7.50, -.12, .44), (.95, 7.46, -.08, .48), (1.42, 7.18, -.05, .56)], RD, .2, **M)]; limbs = [*[LT[s].shape(f"leg{s}", RD) for s in (1, -1)], *[AT[s].shape(f"arm{s}", RD) for s in (1, -1)]]
        z = lambda n, sh, y0, y1, c: grp(n, [*bigger(sh, 0, c), box("zone", [0, (y0+y1)/2, 0], [12, y1-y0+.03, 6], c, mode="intersect", blend=.14)], blend=.02)
        suit = [z(f"z{i}", mass, y0, y1, c) for i, (y0, y1, c) in enumerate(lev[:-1]+[(6.88, 9, NV)])]
        for T, lv, nm in ((LT, llev, "leg"), (AT, alev, "arm")):
            for s in (1, -1):
                for i, (u0, u1, c) in enumerate(lv):
                    c = NV if nm == "arm" and i == 0 else c; d = T[s].dir((u0+u1)/2); suit.append(grp(f"{nm}{s}_{i}", [T[s].shape("m", c), rod("zone", T[s].at(u0)[:3]-d*.03, T[s].at(u1)[:3]+d*.03, 1.6, c, mode="intersect", blend=.14)], blend=.02))
    smooth = [*ovals("trunk", [(y, hw(y)-.02, hd(y)-.02, 0) for y in (2.6, 3.2, 4.2, 5.2, 6.4, 7.1, 7.6)], RD)]; C = Cloth(smooth); fr, bk = C.fr, C.bk; Cw = Cloth(suit); g = np.random.default_rng(6); puck = []
    # small puckers that start at the quilting lines
    for v, sg in ((fr, 1), (bk, -1)):
        for y0, y1, c in lev[:7]:
            for x in np.linspace(-1.42, 1.42, 8):
                x += g.uniform(-.12, .12)
                if sg > 0 and abs(x) < .42: continue
                if c == WH: continue
                w = .060; h = (y1-y0)*g.uniform(.35, .6); yy = y0+.05 if g.random() < .5 else y1-.05-h; puck.append(Cw.line(f"pucker{len(puck)}", v, [(x, yy), (x+g.uniform(-.05, .05), yy+h/2), (x, yy+h)], w, c, -w*.45, .09, 2, fade=True))
    for T, lv, nm in ((AT, alev, "arm"), (LT, llev, "leg")):
        for s in (1, -1):
            for i, (u0, u1, c) in enumerate(lv):
                if nm == "arm" and i == 0: continue
                for q in range(7): az = q*51+g.uniform(-18, 18); top_ = g.random() < .5; um = u0+(u1-u0)*(.72 if top_ else .28); du = (u1-u0)*g.uniform(.14, .24); puck.append(along(T[s], f"{nm}pucker{s}{i}{q}", um-du, um+du, az, (.045, .045), c, -.45, 4, True, blend=.09))
    # storm flap over the zip, pockets, cuffs
    lay = [over_("Storm_flap", bigger(smooth, .06), [box("b", [.04, 5.60, 2.66], [.58, 4.8, 4], RD)], .03, RD, .07, [*[box(f"row{i}", [0, y0, 2], [2, .035, 4], RDD, mode="seam", blend=.035) for i, (y0, _, _) in enumerate(lev[1:])], *[box(f"st{x}", [x, 5.55, 2], [.02, 5.2, 4], RDD, mode="seam", blend=.018) for x in (-.15, .23)]])]
    Cs = Cloth(bigger(smooth, .06)); zipm = []
    for sg in (1, -1):
        pa = [(sg*1.12, 4.98), (sg*1.24, 4.40), (sg*1.38, 3.72)]; lay += [Cs.line(f"welt{sg}{k}", fr, [(x+k*.075, y) for x, y in pa], .075, NV, .0, .02, 3) for k in (1, -1)]; lay.append(Cs.line(f"zip_line{sg}", fr, pa, .030, NVD, .07, .01, 3, mode="sub")); P_, _ = Cs.at(fr, [pa[0]], .10); p = P_[0]; zipm += [ball(f"slider{sg}", R(p), [.11, .15, .09], "#9aa0a8"), spl(f"tab{sg}", [(p[0], p[1]-.04, p[2]+.02, .032), (p[0]+sg*.03, p[1]-.20, p[2]+.03, .040), (p[0]+sg*.04, p[1]-.30, p[2]+.02, .032)], "#9aa0a8")]
    P_, _ = Cloth(bigger(smooth, .12)).at(fr, [(.04, 7.62)], .05)
    cuffs = []
    for s in (1, -1):
        for nm, T_, r, l in (("wrist", AT[s], .41, .36), ("ankle", LT[s], .60, .34)):
            e, d = T_.at(1)[:3], T_.dir(1); 
            if nm == "ankle": d = V(0, -1, 0)
            cuffs.append(grp(f"{nm}{s}", [rod("knit", e-d*.3, e+d*l, r, NV, round=.10), rod("bore", e, e+d*1, r-.12, NVD, mode="sub"), put("ribs", basis(d, (0, 0, 1)), e, [box("rib", [0, l/2+.2, 0], [.045, l, .07], NVD, mode="add", repeat=rad(22, r-.012))], mode="sub")]))
    # hood: a padded shell, ruched edge, quilted navy lining
    hc, hs = V(0, 8.78, -.10), (2.56, 2.76, 2.42); A_, B_ = .99, 1.09; yo = 8.72
    shell = [ball("hood", R(hc), hs, RD), S("cylinder", "neck", [0, 7.72, -.06], [2.05, .62, 1.72], RD, round=.6, blend=.12)]
    opening = lambda n, g_, c, z0=.2: S("cylinder", n, [0, yo, z0+2], [2*(A_+g_), 4, 2*(B_+g_)], c, axis="z", mode="sub", blend=.05)
    cav = lambda g_, c: {**ball("cavity", R(hc+V(0, 0, .05)), [v-.44+2*g_ for v in hs], c), "mode": "sub"}
    Hc = Cloth(shell); hseams = []
    for x in (.52, -.52): hseams.append(spl(f"crown{x}", [(*p, .040) for p in Hc.at(Hc.el(hc, 0, 0) if False else (lambda t, xx: ((xx*2.2*.0+x*1.0, hc[1]+5*math.sin(t), hc[2]+5*math.cos(t)), (0, -math.sin(t), -math.cos(t)))), [(math.radians(v), 0) for v in range(62, 196, 15)], .012)[0]], RDD, .03, mode="sub"))
    for v in ((lambda t, y_: ((5*math.sin(t), y_, hc[2]+5*math.cos(t)), (-math.sin(t), 0, -math.cos(t)))),): hseams += [spl(f"round{y_}", [(*p, .036) for p in Hc.at(v, [(math.radians(q), y_) for q in range(75, 290, 18)], .012)[0]], RDD, .03, mode="sub") for y_ in (8.25, 8.95, 9.5)]
    hood = grp("Hood", [*shell, *hseams, opening("face", .04, RD), cav(0, NVD)], blend=.03)
    Hq = SDF(shell); ed = []; m = 30
    for i in range(m):
        q = 2*math.pi*i/m; x, y = A_*math.sin(q), yo+B_*math.cos(q); zz = hc[2]+hs[2]/2*math.sqrt(max(.02, 1-(x/(hs[0]/2))**2-((y-hc[1])/(hs[1]/2))**2)); ed.append((x, y, max(zz, .55)))
    ruch = []
    for i in range(m):
        p, n0, p1 = V(ed[i]), V(ed[i-1]), V(ed[(i+1) % m]); r = .135+.015*(i % 2); tg = unit(p1-n0); ruch.append(rod(f"ruche{i}", p-tg*.13, p+tg*.13, r, RD, round=.75, blend=.02 if i else 0))
    lin_ = grp("Lining", [ball("liner", R(hc+V(0, 0, .05)), [v-.40 for v in hs], NV), {**ball("cavity", R(hc+V(0, 0, .05)), [v-.60 for v in hs], NVD), "mode": "sub"}, opening("face", .03, NV, .25), *[box(f"q{i}", [0, y_, 0], [6, .03, 6], NVD, mode="seam", blend=.03) for i, y_ in enumerate((8.0, 8.4, 8.8, 9.2, 9.6))], *[box(f"v{i}", [x, 9, 0], [.40, 6, 6], NVD, mode="seam", blend=.03) for i, x in enumerate((0, .8, -.8))]])
    chin = [grp("chin_tab", [box("tab", [.04, 7.55, 1.02], [.62, .62, .34], RD, round=.3)], rotate=[0, 0, 0])]
    loop = [spl("hanging_loop", [(-.20, 7.80, -1.02, .035), (-.12, 8.0, -1.20, .035), (.12, 8.0, -1.20, .035), (.20, 7.80, -1.02, .035)], NV)]
    about = "Child's padded snowsuit, empty and standing by its own padding. Mass: " + ("one rounded roll for every quilted row, stacked for trunk, legs and arms, so that colours change in the stitching between two rows" if a else "a smooth padded body cut in zones whose rounded edges make the quilting; colours change in those grooves") + ". Navy yoke and knees, white chest stripe. Cut: hood opened in front and hollow, its navy lining quilted by seams; crown seams, ribs in the knit cuffs. Added: ruched hood edge of small padded pieces, storm flap over the zip, slanted pockets with welts and sliders, puckers along the stitching."
    return out_("snowsuit", ["snow suit", "ski suit", "winter suit"], about, {"Synthetic": {"material": "synthetic", "hollow": True}, "Steel": "steel"}, {"Synthetic": ([grp("Suit", [*suit, *puck]), *lay, *cuffs, hood, lin_, grp("Ruche", ruch), *loop], .6), "Steel": (zipm, .35, 1)}, ["home", "mountain"], .1, up=.32)

# ---------------------------------------------------------------- blouse
def blouse(kind):
    a = kind == "a"; C1, CD, CL_, IN, PR = "#eee0c4", "#b9a582", "#f5ead3", "#d6c5a4", "#f3ede0"; t = .09; g = np.random.default_rng(8)
    rows = [(-.7, 2.24, 1.22, 0), (.8, 2.16, 1.16, 0), (2.4, 2.02, 1.08, .02), (4.0, 1.94, 1.04, .04), (5.0, 1.92, 1.02, .04), (5.8, 1.84, .92, 0), (6.3, 1.56, .76, -.05)]
    if not a: rows = [(y, w*(1.0 if y > 4 else .93+.02*abs(y-2.4)), d, z) for y, w, d, z in rows]
    torso = [*ovals("body", rows, C1), *shoulders(0, C1, .97, .96), ball("chest", [.88, 4.75, .55], [1.6, 1.8, .86], C1, blend=.35, **M)]
    C0 = Cloth(torso); fr, bk = C0.fr, C0.bk; fl = []
    for v, sg in ((fr, 1), (bk, -1)):       # soft gathers hanging from the shoulder yoke, long falls to the hem
        for i, x in enumerate((.72, .92, 1.12, 1.32, 1.52)):
            for s in (1, -1): x_ = s*(x+g.uniform(-.04, .04)); y1 = g.uniform(3.2, 4.6); w = g.uniform(.07, .10); fl.append((v, [(x_, 5.72 if sg > 0 else 5.75), (x_*.99, (5.7+y1)/2), (x_*1.0, y1)], w))
        for x in (-1.72, -1.28, -.78, -.40, .46, .85, 1.35, 1.74): x += g.uniform(-.07, .07); fl.append((v, [(x*.96, g.uniform(3.0, 4.2)), (x, 1.9), (x*1.06, .30)], g.uniform(.11, .16)))
    fl += [(fr, [(1.78, 4.9), (1.35, 4.35), (1.15, 3.6)], .10), (fr, [(-1.78, 4.8), (-1.38, 4.2), (-1.2, 3.4)], .10)]
    base = [*torso, *folds(C0, fl, C1)]; C = Cloth(base)
    TU = {q: Tube([(s*1.68, 6.10, -.10, .60), (s*2.14, 5.0, -.03, .67), (s*2.42, 3.5, .06+z, .68), (s*2.62, 2.2, .16+z, .72), (s*2.76, 1.45, .24+z, .66), (s*2.84, 1.02, .28+z, .42)] if a else [(s*1.68, 6.10, -.10, .62), (s*2.10, 4.95, .0, .70), (s*2.28, 3.4, .14+z, .74), (s*2.36, 2.1, .32+z, .80), (s*2.40, 1.35, .42+z, .74), (s*2.42, .92, .48+z, .42)]) for q, s, z in (("L", 1, .03), ("R", -1, -.03))}
    sl, trims, btn, thr = [], [], [], []
    for q, s in (("L", 1), ("R", -1)):
        T_ = TU[q]; k = [T_.shape("sleeve", C1)]
        k += [along(T_, f"gather{i}", g.uniform(.62, .74), .995, i*24+g.uniform(-5, 5), (.05, .095), C1, -.30, 5, blend=.08) for i in range(15)]
        k += [along(T_, f"fall{i}", g.uniform(.10, .25), g.uniform(.5, .72), az+g.uniform(-15, 15), (.09, .11), C1, -.5, 4, True, blend=.12) for i, az in enumerate((-10, 60, 125, 200, 290))]
        k += [T_.ring(f"crease{i}", u, r_, C1, a0*s, a1*s, lift=-r_*.55, slant=sn, m=6, fade=True, blend=r_) for i, (u, r_, a0, a1, sn) in enumerate(((.40, .09, 60, 240, .05), (.50, .09, 90, 260, -.04)))]
        sl.append(grp("Sleeve"+q, k, blend=.08)); e, d = T_.at(1)[:3], T_.dir(1)
        trims.append(grp("Cuff"+q, [rod("band", e-d*.06, e+d*.62, .455, CL_, round=.10), rod("bore", e-d*.03, e+d*1.5, .375, IN, mode="sub"), rod("stitch", e+d*.02, e+d*.54, 1, CD, mode="seam", blend=.014)]))
        M_ = basis(d, (0, 0, 1)); n = unit(M_@V(-s*.95 if False else s*.45, 0, -.9)); 
        b, h = button4(f"cuff_button{q}", R(e+d*.28+n*.475), euler(basis((0, 1, 0), n)), .075, PR, CD); btn.append(b); thr.append(h)
        trims.append(T_.ring("armhole"+q, .07, .022, CD, 0, 360, lift=0, m=14, mode="sub", blend=.014))
    VY = 4.28
    plk = over_("Placket", base, [box("b", [.02, 2.2, 2], [.40, 6.0, 4], C1)], .055, CL_, .03, [box("stitch", [.02, 2.2, 2], [.31, 6, 4], CD, mode="seam", blend=.012)])
    for i, y in enumerate((4.02, 3.12, 2.22, 1.32, .55)): o, e = C.frame(fr, (.02, y), .085); b, h = button4(f"button{i}", o, e, .10, PR, CD); btn.append(b); thr.append(h)
    seams = [C.line(f"yoke_front{sg}", fr, [(sg*.62, 5.98), (sg*1.1, 5.86), (sg*1.72, 5.76)], .026, CD, .004, .02, 3, mode="sub") for sg in (1, -1)]+[C.line("yoke_back", bk, [(-1.75, 5.80), (-.9, 5.86), (0, 5.88), (.9, 5.86), (1.75, 5.80)], .026, CD, .004, .02, 3, mode="sub")]+[C.line(f"side_seam{sg}", C.rt if sg > 0 else C.lt, [(0, 4.6), (0, 3.2), (0, 1.9), (0, .45)], .022, CD, .004, .02, 4, mode="sub") for sg in (1, -1)]
    vee = grp("neck_cut", [poly("v", [(0, VY), (.80, 6.75), (.80, 7.9), (-.80, 7.9), (-.80, 6.75)], .0, 4, IN), S("cylinder", "neck_hole", [0, 7.6, -.12], [1.62, 2.0, 1.22], IN)], mode="sub", blend=.02)
    half = [(0, VY-.02, 1.2), (.19, 4.86, 1.15), (.38, 5.45, 1.05), (.57, 6.04, .85), (.74, 6.60, .50), (.81, 7.05, .10), (.78, 7.25, -.25), (.52, 7.28, -.62), (0, 7.28, -.76)]
    F = SDF(torso); coll = []
    for j, (o, lift, r_) in enumerate(((.0, .075, .070), (.075, .05, .070), (.155, .02, .066))):
        pts = [V(q)+unit((.88, -.35, 0) if 0 < i < 5 else (0, -1, 0) if i == 0 else (q[0], -.6, q[2]+.12))*o*(1.5 if i == 0 else 1) for i, q in enumerate(half)]; H = snap(F, pts, lift+(.06 if j == 0 else 0))
        coll += [spl(f"band{j}l", [(-p[0], p[1], p[2], r_) for p in H[::-1]], CL_, .035 if j else 0), spl(f"band{j}r", [(*p, r_) for p in H], CL_, .035)]
    label = [over_("Label", bigger(torso, -t), [box("b", [0, 6.55, -2], [.62, .34, 4], PR)], .02, PR, .01, [{**grp("inside", bigger(torso, -t-.03, PR)), "mode": "sub"}])]
    hollow = {**grp("hollow", [*bigger(torso, -t, IN), *[bigger([TU[q].shape("arm", IN)], -t, IN)[0] for q in "LR"]]), "mode": "sub"}
    hem = lambda n, c, g_=0: grp(n, [cyl("curve", [0, 5.6 if a else 4.9, 0], (5.6 if a else 4.9)-g_, 20, c, axis="z")], rotate=[5, 0, 0], mode="intersect", blend=.02)
    hs_ = {**grp("hem_stitch", [cyl("curve", [0, 5.6 if a else 4.9, 0], (5.6 if a else 4.9)-.17, 20, CD, axis="z")], rotate=[5, 0, 0]), "mode": "seam", "blend": .022}
    cloth = grp("Blouse", [*base, *sl, *trims[1::2], *seams, plk, hollow, vee, hs_, hem("hem", CD)]); bar, hook = hanger(0, .95)
    about = "Cream blouse, empty but softly filled out, on a wooden hanger. Mass: a loose torso of rounded-oval section that widens to the hem, sloping shoulders, two long full sleeves. Cut: hollow with the inside showing, deep V neck, shirt-tail hem that is lower behind, yoke and side seams, stitch lines. Laid on: button placket, a narrow collar band that follows the V. Added: gathers that hang from the shoulder yoke, long falls to the hem, sleeves gathered into buttoned cuffs, pearl buttons with holes and thread, a blank label in the neck."
    return out_("blouse", ["ladies shirt", "womens shirt", "top"], about, {"Cotton": {"material": "cotton", "hollow": True}, "Plastic_buttons": "plastic", "Wood": "wood", "Steel": "steel"}, {"Cotton": ([cloth, *trims[0::2], grp("Collar", coll), *label, *thr], .85), "Plastic_buttons": (btn, .3), "Wood": (bar, .55), "Steel": (hook, .3, 1)}, ["home", "bedroom"], .092, "wall")

# ---------------------------------------------------------------- leech (centimetres), about 10 cm, head lifted
def leech(kind):
    a = kind == "a"; OL, OL2, OL3, TN, TN2, RS = "#5a573c", "#4a482f", "#747049", "#a87a48", "#855c35", "#b8703a"
    way = [(-1.35, .40, -4.7, .60, .38), (-1.0, .62, -3.7, .88, .60), (-.2, .78, -2.1, 1.05, .76), (.55, .74, -.4, 1.00, .72), (.60, .62, 1.1, .84, .60), (.15, .72, 2.4, .68, .52), (-.25, 1.30, 3.5, .56, .45), (-.35, 1.85, 4.35, .48, .39), (-.30, 2.02, 5.1, .36, .29), (-.27, 2.00, 5.45, .24, .19)]
    f = np.linspace(0, len(way)-1, len(way)); from_ = np.linspace(0, len(way)-1, 500); A_ = np.array(way); q = curve([tuple(r[:4]) for r in way], 60); hh = curve([(*r[:3], r[4]) for r in way], 60)[:, 3]
    l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q[:, :3], axis=0), axis=1))]; at = lambda d: (V([np.interp(d, l, q[:, j]) for j in range(3)]), float(np.interp(d, l, q[:, 3])), float(np.interp(d, l, hh)))
    def frame(d): p, w, h = at(d); t = unit(at(min(l[-1], d+.12))[0]-at(max(0, d-.12))[0]); return p, w, h, basis(t, (0, 1, 0))
    def cords(n, k, c, dy=0, end=0):       # three cords side by side: a flat, wide section
        out = []
        for i, sx in enumerate((0, 1, -1)):
            pts = []
            for d in np.linspace(end*.4, l[-1]-end, 15): p, w, h, B = frame(d); r = max(.03, h*k); pts.append((*(p+B[:, 0]*sx*max(0, w*k-r)+B[:, 2]*dy*h), r))
            out.append(spl(f"{n}{i}", pts, c, (.35 if k == 1 else .12) if i else 0))
        return out
    n = 62 if not a else 0; body = []; st = l[-1]/62
    if not a:       # ring by ring: every annulus a rounded oval disc, five to a segment, the middle one paler and spotted
        for i in range(n):
            d = (i+.5)*st; p, w, h, B = frame(d); g_ = 1+.018*(i % 5 == 2); body.append(put(f"ring{i}", B, p, [S("cylinder", "disc", [0, 0, 0], [2*w*g_, st*1.55, 2*h*g_], OL3 if i % 5 == 2 else OL if i % 2 else OL2, round=.75)], blend=.015))
    else:
        body = [grp("mass", cords("cord", 1, OL)), *[grp(f"annulus{i}", [put("slab", frame((i+.5)*l[-1]/30)[3], frame((i+.5)*l[-1]/30)[0], [box("s", [0, 0, 0], [4, l[-1]/60, 3], OL2)])], mode="seam", blend=.045) for i in range(30)]]
    # tan underside, its edge in the groove along the flank; two rows of rusty spots
    belly = [grp("belly", [*cords("sole", .78, TN, -.27, .75)])]
    edge = [spl(f"flank{s}", [(*(p+B[:, 0]*s*w*.86-B[:, 2]*h*.46), max(.05, .13*h)) for p, w, h, B in (frame(d) for d in np.linspace(.5, l[-1]-1.0, 16))], TN2) for s in (1, -1)]
    spots = []
    for i in range(7, 58, 5):
        p, w, h, B = frame((i+.5)*st)
        for s in (1, -1): e = V(math.sin(.62)*w*s, 0, math.cos(.62)*h); spots.append(put(f"spot{i}{s}", B, p+B@(e*.985), [ball("s", [0, 0, 0], [.22, .17, .09], RS, rotate=[0, s*30, 0])]))
    # suckers: a flat foot behind, an oval lip under the head
    p0, w0, h0, B0 = frame(.05); foot = [grp("tail_sucker", [lathe("disc", [0, 0, 0], [[.52, 0], [.74, .06], [.78, .15], [.62, .27], [.50, .42], [.38, .68]], OL2), lathe("dish", [0, -.02, 0], [[.50, -.1], [.46, .04], [.2, .10], [.0, .11]], TN2, mode="sub")], at=[p0[0]-.02, 0, p0[2]-.05])]
    pe, we, he, Be = frame(l[-1]-.30); mouth = [put("mouth", Be, pe-Be[:, 2]*he*.80+Be[:, 1]*.05, [S("cylinder", "lip", [0, 0, 0], [.68, .26, .78], TN, round=.8, axis="z"), S("sphere", "gape", [0, .02, -.12], [.38, .48, .26], "#3a201a", mode="sub")])]
    eyes = []
    for i, (back_, an) in enumerate(((.22, .30), (.36, .55), (.55, .72), (.80, .82), (1.10, .90))):
        p, w, h, B = frame(l[-1]-back_-.12)
        for s in (1, -1): eyes.append(ball(f"eye{i}{s}", R(p+B@V(math.sin(an)*w*s, 0, math.cos(an)*h)), .10, "#0b0b0d"))
    p, w, h, B = frame(l[-1]-1.05)
    about = "Leech creeping, front end lifted: a soft flat worm in an S curve, thick behind the middle and narrow at the head. " + ("Mass: three cords side by side make the wide oval section; the annuli are seams cut across it, square to its path." if a else "Mass: 62 rounded oval discs threaded on the path, one for every annulus, the middle ring of each segment paler.") + " Added: tan underside with a darker flank line, two rows of rusty spots, a round sucker behind with a hollow sole, an oval lip with the mouth under the head, five pairs of tiny eyes."
    return pack("leech", ["leeches", "bloodsucker"], about, [("Meat", "meat", cords("flesh", .62, "#8e3b34", 0, .5), .6, False), ("Skin", "skin", [*belly, *edge, grp("body", body), *spots, *foot, *mouth], .3, True), ("Eyes", "obsidian", eyes, .1, False)], .01, "forest", (V(p)+B[:, 2]*h*.55, np.eye(3), 2*w*.88))

# ---------------------------------------------------------------- tick (millimetres), body about 4 mm long
def prismy(c): return box("ear_points", [0, -.02, -.02], [.80, .30, .80], c, round=.4, rotate=[0, 45, 0])
def tick(kind):
    a = kind == "a"; RB, RB2, RB3, DK, DK2, LG, LG2, PA = "#8a3f28", "#6d2c1c", "#a35637", "#43190f", "#2f110a", "#6e2a1a", "#8a4029", "#b98767"; g = np.random.default_rng(5); Y = 1.02
    BL, BW, BH = (4.5, 3.25, 1.25) if a else (4.8, 3.5, 1.6)
    mass = [ball("abdomen", [0, Y, -.55], [BW, BH, BL*.90], RB), ball("front", [0, Y-.02, .75], [2.15, BH*.78, 2.3], RB, blend=.45)]
    rim = [ball("margin", [0, Y-.06, -.58], [BW+.22, .56, BL*.90+.24], RB2, blend=.10)]
    F = Cloth(mass); Fr = Cloth([*mass, *rim]); dn = F.dn; wr = []
    sc = lambda g_: S("cylinder", "plan", [0, Y+1, .80], [2.00+2*g_, 3, 2.36+2*g_], DK); zs = lambda x: .72-1.11*math.sqrt(max(0, 1-(x/.93)**2))
    # leathery back: folds that run lengthwise and bend with the outline
    for i, u in enumerate(np.linspace(-.94, .94, 23)):
        w_ = lambda z: BW/2*math.sqrt(max(.02, 1-((z+.55)/(BL*.45))**2)); z0 = .62 if abs(u) > .60 else -.50+.55*abs(u); z1 = -2.42+.75*abs(u)
        cutz = g.uniform(.35, .65); parts = [(z0+g.uniform(-.1, .1), z1)] if i % 3 else [(z0, z0+(z1-z0)*cutz), (z0+(z1-z0)*(cutz-.06), z1)]
        for j, (a0, a1) in enumerate(parts): wr.append(F.line(f"wrinkle{i}{j}", dn, [(u*w_(z)*.90+.035*math.sin(z*4+i*1.7)+g.uniform(-.02, .02), z) for z in np.linspace(a0, a1, 6)], g.uniform(.055, .072) if a else g.uniform(.045, .065), (RB3 if i % 2 else RB) if a else RB2, -.022 if a else .012, .025, 2, fade=True, **({} if a else dict(mode="sub"))))
    if a: wr += [F.line(f"groove{s}", dn, [(s*.62, -.75), (s*.66, -1.4), (s*.52, -2.0)], .07, RB2, .02, .05, 3, fade=True, mode="sub") for s in (1, -1)]
    fest = []       # festoons: notches in the hind edge
    for k in range(-5, 6):
        t = math.radians(180+(k+.5)*11.5) if k < 5 else None
        if t is None: continue
        x, z = math.sin(t), math.cos(t); fest.append(rod(f"notch{k}", (x*(BW/2-.28), Y+.06, -.58+z*(BL*.45-.30)), (x*(BW/2+.5), Y+.0, -.58+z*(BL*.45+.5)), .040, DK, mode="sub", blend=.02))
    body = grp("back", [*mass, *rim, *wr, *fest]); shield = [grp("scutum", [sc(0), {**grp("skin", bigger(mass, .055, DK)), "mode": "intersect", "blend": .05}, *[ball(f"pit{i}", R(p), [.09, .07, .09], DK2, mode="sub", blend=.02) for i, p in enumerate(Cloth(bigger(mass, .07)).at(dn, [(x, z) for x, z in g.uniform(-1, 1, (90, 2))*[.80, .95]+[0, .72] if (x/.80)**2+((z-.72)/.98)**2 < 1], 0)[0])],
              *[Cloth(bigger(mass, .055)).line(f"cervical{s}", dn, [(s*.34, 1.62), (s*.42, 1.15), (s*.52, .55)], .055, DK2, .01, .03, 3, fade=True, mode="sub") for s in (1, -1)]])]
    # mouthparts
    hd = grp("Capitulum", [box("base", [0, 0, 0], [.96, .40, .56], DK, round=.55), prismy(DK), ball("neck", [0, -.02, -.25], [.70, .36, .5], DK), *[spl(f"palp{s}_{i}", [(s*.27, .02, z0, r0), (s*.25, .02, (z0+z1)/2, r1), (s*.21, .0, z1, r0*.85)], c) for s in (1, -1) for i, (z0, z1, r0, r1, c) in enumerate(((.22, .46, .11, .14, LG2), (.50, .82, .115, .13, LG)))], spl("hypostome", [(0, -.05, .2, .10), (0, -.06, .6, .085), (0, -.07, .88, .04)], DK2), *[box(f"tooth{i}", [0, -.0, .42+.12*i], [.2, .3, .025], DK2, mode="seam", blend=.012) for i in range(0)]], at=[0, Y-.10, 2.08], rotate=[10, 0, 0])
    legs, eyes = [], []
    base = [(1.02, 1.30), (1.16, .72), (1.18, .12), (1.10, -.50)]; azs = [(28, -34), (66, -24), (104, 22), (142, 30)]
    for s in (1, -1):
        for i, ((x, z), (az, bend)) in enumerate(zip(base, azs)):
            az = az+g.uniform(-7, 7); bend = bend*g.uniform(.6, 1.3); L_ = (3.9, 3.5, 3.5, 4.1)[i]*(1 if a else .92); share = (.10, .10, .27, .16, .20, .17); p = V(s*x*.80, Y-.36, z); el = (0, 25, 26, -22, -42, -34); rr = (.215, .18, .17, .15, .125, .095); at_ = [p]; 
            for k, sh in enumerate(share): th = math.radians(az+bend*(k/5)**1.3*1.6); e = math.radians(el[k]); p = p+V(s*math.sin(th)*math.cos(e), math.sin(e), math.cos(th)*math.cos(e))*L_*sh; at_.append(p)
            # the foot stands on the ground: bend the last three segments down to it
            drop = at_[-1][1]-.07; at_ = [q-V(0, drop*max(0, (k-2)/4)**1.0, 0) for k, q in enumerate(at_)]; k_ = []
            for k in range(6):
                p0, p1 = at_[k], at_[k+1]; d = p1-p0; r = rr[k]; k_.append(spl(f"seg{k}", [(*(p0+d*.06), r*.62), (*(p0+d*.40), r*.92), (*(p0+d*.78), r*1.05), (*(p0+d*.97), r*.72)], LG if k % 2 else LG2)); 
                if k: k_.append(ball(f"joint{k}", R(p0), r*1.6, PA))
            d = unit(at_[-1]-at_[-2]); sd = unit(np.cross(d, (0, 1, 0))); k_ += [spl(f"claw{q}", [(*(p1), .05), (*(p1+d*.13+sd*q*.07+V(0, .02, 0)), .040), (*(p1+d*.22+sd*q*.12-V(0, .03, 0)), .044)], DK2) for q in (1, -1)]
            legs.append(grp(f"Leg{s}_{i}", k_)); legs.append(ball(f"coxa{s}_{i}", R([s*x*.62, Y-.40, z]), [.80, .38, .50], RB2, rotate=[0, -s*(90-az)*.5, 0]))
    under = [Cloth([*mass]).line(f"under{s}", lambda x, z: ((x, -5, z), (0, 1, 0)), [(s*.42, .2), (s*.60, -.8), (s*.82, -1.7)], .06, RB2, .01, .04, 3, fade=True, mode="sub") for s in (1, -1)]+[ball("vent", [0, Y-BH/2+.02, -1.35], [.30, .14, .34], DK)]
    body["children"] += under[:2]; P_, _ = Cloth(bigger(mass, .055)).at(dn, [(.92, 1.0), (-.92, 1.0)], 0); eyes = [ball(f"eye{i}", R(p), [.17, .14, .20], "#0c0a0a") for i, p in enumerate(P_)]
    about = "Hard tick, seen as it walks: a flat leathery oval on eight jointed legs. Mass: two ellipsoids that melt together, with a flat margin round them. Laid on: the dark front shield, the body's own surface a step proud, pitted. Cut: notches along the hind edge, grooves; the back is " + ("ribbed lengthwise with raised folds" if a else "scored lengthwise") + ". Added: mouthparts with two jointed palps, legs of six swelling segments with pale joints and two claws, hip plates beneath."
    return pack("tick", ["ticks", "bug"], about, [("Meat", "meat", bigger(mass, -.22, "#7c2a22"), .6, False), ("Shell", "shell", [body, *shield, hd, *legs, under[2]], .4, True), ("Eyes", "obsidian", eyes, .1, False)], .001, "forest", (V(0, Y+.02, 2.02), np.eye(3), .86))

# ---------------------------------------------------------------- trees (metres)
def tree_out(is_, aka, about, wood, leaf, mat):
    return about, T(is_, aka, {"Wood": mat, "Leaf": {"material": "leaf", "hollow": True}}, setting=["garden", "forest"]), [L("Wood", wood, .9), L("Leaf", leaf, .7)]
def bark(F, n, y0, y1, c, seed, w=.035, c0=(0, 0)):
    """Furrows up a trunk: grooves that wander."""
    g = np.random.default_rng(seed); out = []; az = lambda a, y: ((float(np.interp(y, *c0[0]))+3*math.sin(a), y, float(np.interp(y, *c0[1]))+3*math.cos(a)), (-math.sin(a), 0, -math.cos(a)))
    for i in range(n):
        for j in range(2):
            a = 2*math.pi*(i+.5*j+g.uniform(-.2, .2))/n; b = y0+(y1-y0)*(.52*j+g.uniform(0, .10)); t = b+(y1-y0)*g.uniform(.28, .46); out.append(F.line(f"furrow{i}{j}", az, [(a, b), (a+g.uniform(-.12, .12), (b+t)/2), (a+g.uniform(-.12, .12), t)], w, c, .004, w*.6, 2, fade=True, mode="sub"))
    return out
def leafy(n, path, c, roll, step=.215, out=.18, down=.27, r=.055):
    """A twig with alternate slender leaves, drawn as one line: along the twig, out to a leaf tip and back."""
    q = curve([(*p, 0) for p in path], 8)[:, :3]; q = q[np.r_[True, np.linalg.norm(np.diff(q, axis=0), axis=1) > 1e-6]]; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; at = lambda d: V([np.interp(d, l, q[:, j]) for j in range(3)]); pts = []
    m = max(3, int(l[-1]/step))
    for i in range(m):
        d = i*step; p = at(d); t = unit(at(min(l[-1], d+.1))-at(max(0, d-.1))); a = math.radians(roll+i*17); u = unit(np.cross(t, (math.cos(a), .01, math.sin(a)) if abs(t[1]) > .5 else (0, math.cos(a), 0) if False else (.02, 1, .01))); f = min(1, .55+.25*i, .45+.2*(m-i)); s = 1 if i % 2 else -1
        pts += [(*p, .058), (*(p+u*s*out*.55*f+t*down*.5*f), r*1.35), (*(p+u*s*out*f+t*down*f-V(0, .03, 0)), .044)]
    pts.append((*at(l[-1]), .058)); return spl(n, pts, c, curvature=0)
def willow_tree(kind):
    a = kind == "a"; g = np.random.default_rng(12 if a else 21); BR, BR2, BR3 = "#6b4a33", "#4a3222", "#7b5940"; GR = ["#5d8a35", "#6f9d3f", "#83b04b", "#4b7730", "#97c05c"]
    tr = [(.05, -.2, 0, .46), (.02, .35, 0, .40), (-.06, 1.1, .02, .33), (.02, 1.9, .02, .31), (.12, 2.5, 0, .32)]
    wood = [spl("trunk", tr, BR), *[spl(f"root{i}", [(.02+.18*math.sin(q), .55, .18*math.cos(q), .20), (.02+.48*math.sin(q), .16, .48*math.cos(q), .15), (.02+l*math.sin(q+.2), .0, l*math.cos(q+.2), .08)], BR, .16) for i, (q, l) in enumerate(((.3, .95), (1.5, .85), (2.5, .9), (3.7, 1.0), (4.6, .85), (5.5, .9)))]]
    limb = {"l": [(.05, 2.35, 0, .27), (-.45, 3.2, .05, .21), (-1.0, 4.4, .15, .16), (-1.2, 5.7, .10, .11), (-1.0, 6.8, 0, .07)], "r": [(.15, 2.35, 0, .25), (.65, 3.1, -.10, .20), (1.15, 4.2, -.15, .15), (1.45, 5.6, -.10, .10), (1.2, 6.7, -.1, .06)],
            "f": [(-.6, 3.45, .06, .15), (-.35, 4.3, .75, .12), (-.1, 5.2, 1.35, .08)], "b": [(.75, 3.3, -.12, .15), (.5, 4.4, -.85, .12), (.1, 5.5, -1.3, .08)], "m": [(-.9, 4.2, .12, .13), (-.3, 5.6, .0, .10), (.05, 7.2, .0, .06)]}
    wood += [spl("limb_"+k, v, BR, .10) for k, v in limb.items()]
    hub = np.array([q[:3] for v in limb.values() for q in curve(v, 8)])
    # plumes: an arched bough and the strands that hang from it
    tiers = [(1, 0, 7.55, 0, 1.7), (6, 1.35, 7.15, .2, 2.2), (9, 2.35, 6.2, .0, 2.8), (12, 3.15, 5.0, .15, 2.9), (13, 3.75, 3.85, .1, 2.6), (6, 1.9, 4.6, .4, 2.6)]
    leaf, core = [], []; idx = 0
    def strand(n, p, d, ln, c):
        """One hanging strand: leaves in whorls, each whorl wide above and narrow below."""
        st = .24; m = max(4, int(ln/st)); pts = [(*p, .035)]; sw = V(d[0], 0, d[1])*.10
        if a:
            for i in range(m):
                y = p[1]-i*st; q = p+sw*min(1, i*st)*1.0; r = .125*math.sin(math.pi*min(1, (i+1.6)/(m+1.4)))**.6; pts += [(q[0], y-.05, q[2], r), (q[0], y-.20, q[2], max(.03, r*.38))]
            return [spl(n, pts, c, curvature=0)]
        path = [p+V(0, .06, 0), p, p+sw*.6-V(0, ln*.4, 0), p+sw-V(0, ln, 0)]; return [leafy(n, path, c, g.uniform(0, 180))]
    for k, (n, rad_, y, ph, ln) in enumerate(tiers):
        for i in range(n):
            q = 2*math.pi*(i+ph+g.uniform(-.18, .18))/n; r = rad_*g.uniform(.90, 1.10); y_ = y+g.uniform(-.28, .28); d = (math.sin(q), math.cos(q)); tip = V(r*d[0], y_, r*d[1]); h = hub[np.argmin(((hub-tip*[.55, 1, .55]+V(0, .5, 0))**2).sum(1))]; o = V(d[0], 0, d[1])
            if n == 1: o = V(.4, 0, .2)
            mid = (h+tip)/2+V(0, .25, 0); end = tip+o*.42-V(0, .42, 0); bough = [(*h, .07), (*mid, .055), (*tip, .045), (*end, .035)]; wood.append(spl(f"bough{idx}", bough, BR3)); c = curve(bough, 10)[:, :3]; sd = V(o[2], 0, -o[0])
            m = (9 if a else 7) if k else 12
            for j in range(m):
                f = .40+.60*j/(m-1); u = c[int(f*(len(c)-1))]; off = sd*g.uniform(-.34, .34)*(1 if k else 1.6)+o*g.uniform(-.06, .06); s0 = u+off*.25; top_ = u+off+V(0, .02, 0); l = ln*g.uniform(.62, 1.12)*(1.05-.25*abs(f-.8)); l = min(l, top_[1]-.45-g.uniform(0, .9)); col = GR[int(g.integers(0, 3))+(2 if g.random() < .12 else 0)] if k < 5 else GR[3]
                leaf += strand(f"strand{idx}_{j}", top_, d, max(.8, l), col); leaf.append(rod(f"twig{idx}_{j}", u, top_, .07, col, round=1))
            # a soft leafy mass over the arch, so that no bare bough shows on top
            leaf.append(spl(f"arch{idx}", [(*(mid+V(0, .0, 0)), .06), (*(tip+V(0, .02, 0)), .10), (*end, .05)], GR[0]))
            for j, (dx, u0) in enumerate(((.11, .15), (-.11, .05), (0, .30))): leaf.append(leafy(f"spray{idx}_{j}", [h*(1-u0)*.35+mid*(1-.35*(1-u0))+sd*dx+V(0, .07, 0), tip+sd*dx*1.4+V(0, .09, 0), end+o*.10*(j+1)-V(0, .1+.35*j, 0)], GR[1+j % 2], 0, .15, .19, .20))
            idx += 1
    P0 = Cloth(wood[:7]); ty = [p[1] for p in tr]; wood_ = [grp("Trunk", [*wood, *bark(P0, 11, .45, 2.25, BR2, 3, .034, ((ty, [p[0] for p in tr]), (ty, [p[2] for p in tr]))), box("ground", [0, -1, 0], [9, 2, 9], BR2, mode="sub")])]
    about = "Weeping willow. Wood: a short leaning trunk with furrowed bark and flared roots, forked into limbs that carry arched boughs. Leaves: from every bough strands hang down, " + ("each one a chain of leaf whorls, wide above and narrow below" if a else "each a twig with alternate slender leaves") + "; five tiers from the crown to the outer curtain, which ends unevenly above the ground."
    return tree_out("willow_tree", ["willow", "weeping willow"], about, wood_, leaf, "willow")

def maple_tree(kind):
    a = kind == "a"; g = np.random.default_rng(7 if a else 9); BR, BR2 = "#7a5d45", "#523c2c"; GI, G1, G2, Y1, Y2, O1, O2 = "#2d4c1a", "#537f28", "#6f962f", "#a3a733", "#c9ab38", "#d98a35", "#cf6428"
    tr = [(.0, -.2, 0, .34), (.0, .4, 0, .28), (.04, 1.3, .02, .235), (.0, 2.3, 0, .22), (.02, 3.6, 0, .20), (-.04, 5.4, .02, .13), (0, 7.4, 0, .06)]
    wood = [spl("trunk", tr, BR), *[spl(f"root{i}", [(.12*math.sin(q), .50, .12*math.cos(q), .15), (.36*math.sin(q), .14, .36*math.cos(q), .11), (l*math.sin(q), .0, l*math.cos(q), .06)], BR, .12) for i, (q, l) in enumerate(((.5, .70), (1.7, .62), (2.9, .72), (4.1, .64), (5.3, .70)))]]
    env = lambda y: float(np.interp(y, [1.75, 2.3, 3.2, 4.4, 5.6, 6.8, 7.8, 8.5], [1.6, 2.9, 3.55, 3.35, 2.75, 2.0, 1.15, .3]))
    # crown: clumps of foliage on the ends of the boughs
    cl = []
    for y, n, r in ((2.45, 9, .72), (3.45, 11, .86), (4.6, 10, .88), (5.75, 8, .85), (6.8, 5, .80), (7.75, 3, .62)):
        for i in range(n): q = 2*math.pi*(i+g.uniform(-.2, .2)+y)/n; e = env(y)-r*.55; e *= g.uniform(.88, 1.10); cl.append((e*math.sin(q), y+g.uniform(-.42, .42), e*math.cos(q), r*g.uniform(.85, 1.15)))
    cl.append((0, 8.15, 0, .55)); balls = [ball(f"clump{i}", R(c[:3]), [2.1*c[3], 1.45*c[3], 2.1*c[3]], GI, blend=.18 if i else 0) for i, c in enumerate(cl)]
    inner = [ball("inner", [0, 4.7, 0], [4.6, 4.8, 4.6], GI), ball("inner_top", [0, 6.6, 0], [2.6, 2.8, 2.6], GI, blend=.3)]
    for i, c in enumerate(cl):
        if c[1] > 4: continue      # hidden in the crown
        y0 = max(1.75, c[1]*.62+.35); t = V(np.interp(y0, [p[1] for p in tr], [p[0] for p in tr]), y0, 0); e = V(*c[:3]); wood.append(spl(f"bough{i}", [(*t, .10 if c[1] < 5 else .06), (*(t*.55+e*.45-V(0, .12, 0)), .075 if c[1] < 5 else .05), (*(e-V(0, .1, 0)), .04)], BR, .06))
    F = SDF([*inner, *balls]); lo, hi = V(-4.6, 1.2, -4.6), V(4.6, 9.2, 4.6); P = g.uniform(lo, hi, (60000, 3)); P = P[abs(F(P)) < .35]
    gr = lambda P: (lambda q: q/np.linalg.norm(q, axis=1)[:, None])(np.stack([F(P+v)-F(P-v) for v in np.eye(3)*.01], 1))
    for _ in range(7): P = P-gr(P)*(F(P)*.8)[:, None]
    P = P[abs(F(P)) < .02]; keep = []; gap = .50 if a else .51
    for i, p in enumerate(P):
        if not keep or ((P[keep]-p)**2).sum(1).min() > gap*gap: keep.append(i)
    P = P[keep]; N = gr(P); leaf = []; hot = [V(*c[:3])+unit((c[0], 1.0, c[2]))*c[3] for c in cl if g.random() < .42]
    for i, (p, n) in enumerate(zip(P, N)):
        up_ = n[1]; near_ = min(np.linalg.norm(p-h) for h in hot); t = .32*up_+.10*(p[1]-4.5)/3+g.uniform(-.16, .16)+.62*max(0, 1-near_/.85); c = [G1, G2, Y1, Y2, O1, O2][int(np.clip((t+.12)/.17, 0, 5))]
        # a spray lies like a roof tile: its middle on the clump, its tip hanging outward
        out = unit((n[0], 0, n[2])) if math.hypot(n[0], n[2]) > .05 else V(0, 0, 1); ax = unit(n*.75+V(0, .55, 0)*(1 if up_ > -.3 else 0)+g.normal(0, .14, 3)); z = unit(out-ax*(out@ax)); z = unit(z+unit(np.cross(ax, z))*g.uniform(-.5, .5)); B = basis(ax, z); s = g.uniform(.86, 1.18)
        if a:
            leaf.append(S("polygon", f"spray{i}", R(p+ax*.07+z*.08), [1.06*s, .24, 1.22*s], c, points=7, star=.52, cone=.78, rotate=euler(B)))
        else:
            lob = [spl(f"lobe{j}", [(0, .02, -.10, .10), (l*.55*math.sin(q), .07, l*.55*math.cos(q), .115*k), (l*math.sin(q), -.07, l*math.cos(q), .045)], c) for j, (q, l, k) in enumerate(((0, .66*s, 1.05), (.85, .56*s, 1), (-.85, .56*s, 1), (1.75, .40*s, .85), (-1.75, .40*s, .85)))]; leaf.append(put(f"spray{i}", B, p+ax*.06, lob))
    P0 = Cloth(wood[:6]); ty = [p[1] for p in tr]; wood_ = [grp("Trunk", [*wood, *bark(P0, 9, .40, 1.95, BR2, 4, .026, ((ty, [p[0] for p in tr]), (ty, [p[2] for p in tr]))), box("ground", [0, -1, 0], [9, 2, 9], BR2, mode="sub")])]
    about = "Maple in early autumn. Wood: a straight trunk with furrowed bark and flared roots, boughs that fan out into the crown. Leaves: clumps on the ends of the boughs in six tiers, broadest low down; over them lie about " + str(len(P)) + " pointed sprays, " + ("each a seven-pointed star that thins to its edge" if a else "each a leaf of five tapering lobes") + ", overlapping like tiles, green in the shade and yellow to orange at the tips."
    print("sprays", len(P)); return tree_out("maple_tree", ["maple", "autumn tree", "fall tree"], about, wood_, [grp("Clumps", [*inner, *balls]), *leaf], "wood")

TYPES = {"uniform": ("clothing", uniform), "nightgown": ("clothing", nightgown), "snowsuit": ("clothing", snowsuit), "blouse": ("clothing", blouse), "leech": ("animals", leech), "tick": ("animals", tick), "willow_tree": ("nature", willow_tree), "maple_tree": ("nature", maple_tree)}
if __name__ == "__main__":
    a = sys.argv[1:]; ks = [x for x in a if x in ("a", "b")] or ["a", "b"]
    for t in [x for x in a if x not in ("a", "b")] or TYPES:
        for k in ks:
            about, tg, layers = TYPES[t][1](k); d = ROOT/"everyday/props"/TYPES[t][0]/t/"candidates"; d.mkdir(exist_ok=True); c = {"a": "c02", "b": "c03"}[k]
            json.dump(clean({"about": about, "tags": tg, "layers": layers}), open(d/f"{c}.json", "w"), indent=1, default=float); print(t, c)
