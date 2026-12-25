"""REDO 32: saxophone, tuba, trombone, tambourine, harmonica, bongo; aquarium, kite, checkers, puzzle, crutch, thumbtack.
Usage: python tools/designs/redo32.py name ...   (writes the candidate; no name: all)
Designed in cm inside one group of size .01 per layer."""
import json, math, pathlib, random, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, grp, lathe, ball, rad, lin
from he01 import R, euler
from people import basis, V, unit, spl
from redo15 import el, sub, lay, lathe_y
from redo26 import halfspace

P = "everyday/props/"
DIRS = {n: P+d+"/"+n for d, ns in (("instruments", "saxophone tuba trombone tambourine harmonica bongo"), ("decor", "aquarium"),
        ("toys", "kite checkers puzzle"), ("household", "crutch thumbtack")) for n in ns.split()}
CAND = {n: "c02" for n in DIRS}
OUT = {}
def piece(f): OUT[f.__name__] = f; return f


def tags(n, layers, parts=None, hollow=(), **extra):
    m = json.loads((ROOT/DIRS[n]/"meta.json").read_text(encoding="utf-8"))["tags"]
    t = {k: m[k] for k in ("schema", "is", "aka", "setting", "mount") if k in m}
    t["layers"] = {}
    for k, v in layers.items():
        d = {"material": v} if isinstance(v, str) else dict(v)
        if k in hollow: d["hollow"] = True
        t["layers"][k] = d
    if parts: t["parts"] = parts
    t.update(extra)
    return t


def rod(n, a, b, r, c, rnd=0, **k):
    return {"name": n, "brush": "cylinder", "from": R(a), "to": R(b), "radius": round(r, 4), "color": c, "blend": 0, "round": rnd, **k}


def fillet(verts, br):
    """A polyline with every corner turned into a true circular bend of radius br. Returns ('line'|'arc', points)."""
    v = [V(p) for p in verts]; segs = []; start = v[0]
    for a, b, c in zip(v, v[1:], v[2:]):
        u, w = unit(a-b), unit(c-b)
        th = math.acos(max(-1, min(1, float(u @ w))))
        if th > math.pi-.02: continue
        d = br/math.tan(th/2)
        t0, t1 = b+u*d, b+w*d
        O = b+unit(u+w)*br/math.sin(th/2)
        e0, e1 = unit(t0-O), unit(t1-O)
        om = math.acos(max(-1, min(1, float(e0 @ e1))))
        m = max(3, int(math.ceil(om/math.radians(22))))
        arc = [O+br*(math.sin((1-i/m)*om)*e0+math.sin(i/m*om)*e1)/math.sin(om) for i in range(m+1)]
        if np.linalg.norm(t0-start) > .05: segs.append(("line", [start, t0]))
        segs.append(("arc", arc)); start = t1
    if np.linalg.norm(v[-1]-start) > .05: segs.append(("line", [start, v[-1]]))
    return segs


def pipe(n, verts, br, r, c, **k):
    """Tube along the filleted polyline; r is a number or a function of the fraction of the length."""
    segs = fillet(verts, br)
    lens = [sum(np.linalg.norm(b-a) for a, b in zip(s, s[1:])) for _, s in segs]
    total, done, out = sum(lens), 0, []
    fr = r if callable(r) else None
    for i, ((kind, s), ln) in enumerate(zip(segs, lens)):
        if kind == "line" and not fr:
            out.append(rod(f"{n}{i}", s[0], s[1], r, c))
        else:
            if kind == "line": s = [s[0]+(s[1]-s[0])*j/4 for j in range(5)]
            at, pts = done, []
            for j, p in enumerate(s):
                if j: at += np.linalg.norm(p-s[j-1])
                pts.append((*p, fr(at/total) if fr else r))
            out.append(spl(f"{n}{i}", pts, c))
        done += ln
    return grp(n, out, **k)


def torus(n, at, r, t, c, axis=(0, 1, 0), m=24):
    """A round ring of tube radius t, its axis along `axis`."""
    a = unit(V(axis)); u = unit(np.cross(a, V(0, 0, 1) if abs(a[2]) < .9 else V(1, 0, 0))); w = np.cross(a, u); O = V(at)
    pts = [O+r*(u*math.cos(2*math.pi*i/m)+w*math.sin(2*math.pi*i/m)) for i in range(m+1)]
    q = m//3
    return grp(n, [spl(f"arc{j}", [(*p, t) for p in pts[j*q:(j+1)*q+1]], c) for j in range(3)])


def turned(n, at, axis, prof, c, **k):
    """A lathe whose own +Y points along `axis`; prof is [(r, h)] from `at`."""
    y = unit(V(axis)); z = V(0, 0, 1) if abs(y[2]) < .9 else V(0, 1, 0)
    return grp(n, [lathe_y("turn", prof, c)], at=R(at), rotate=euler(basis(y, z)), **k)


# ================================================================ saxophone
@piece
def saxophone():
    BR, BR2, BR3, PEARL, BLK = "#f2c452", "#d3a23a", "#ffdc80", "#f4efe2", "#242326"
    XB, YB = -7.0, 9.9                       # body axis, bow centre height
    br = lambda y: 3.75 - (y-YB)/(56-YB)*2.15    # body cone radius at height y
    body = [spl("body", [(XB, y, 0, br(y)) for y in (YB, 17, 25, 33, 41, 49, 56)], BR)]
    # bow: a true half circle, still widening
    cx, rb = -1.25, 5.75
    body.append(spl("bow", [(cx+rb*math.cos(a), YB+rb*math.sin(a), 0, 3.75+.75*i/8) for i, a in
                            enumerate(np.linspace(math.pi, 2*math.pi, 9))], BR))
    # bell, leaning out and a little forward
    bax = unit(V(.2, 1, .12)); B0 = V(4.5, YB, 0)
    bell_prof = [(4.5, 0), (4.6, 6), (4.95, 11), (5.6, 14.5), (6.7, 17.5), (8.0, 19.6), (9.2, 20.8)]
    body.append(turned("bell", B0, bax, bell_prof, BR))
    body.append(turned("bore", B0, bax, [(2.6, 5), (3.8, 11), (4.6, 14.5), (5.8, 17.5), (7.2, 19.6), (9.0, 21.4)], BR2, mode="sub"))
    body.append(torus("rim", B0+bax*20.8, 9.1, .55, BR3, bax))
    bp = lambda h: B0+bax*h
    for i, h in enumerate((1.2, 9.5)):
        body.append(torus(f"bell_band{i}", bp(h), 4.55 if i == 0 else 4.85, .34, BR2, bax))
    body += [torus("body_band", (XB, YB+1.2, 0), br(YB+1)+.05, .34, BR2),
             torus("body_band2", (XB, 44, 0), br(44)+.03, .3, BR2),
             cyl("receiver", [XB, 56.2, 0], 2.05, 2.2, BR2, round=.2),
             box("receiver_screw", [XB+2.1, 56.2, 0], [1.3, .8, 1.3], BR3, round=.4)]
    neck = [(XB, 56, 0, 1.5), (XB, 59.5, 0, 1.36), (XB-.6, 62, 0, 1.27), (XB-2.4, 64.2, 0, 1.18), (XB-5, 65.3, 0, 1.08), (XB-8, 65.2, 0, 1.0)]
    body.append(spl("neck", neck, BR))
    body += [rod("octave_rod", (XB-.2, 56.8, 1.9), (XB-3.6, 65.9, .4), .3, BR3), el("octave_pad", (XB-3.8, 65.9, .3), (1.7, .7, 1.7), BR3),
             rod("neck_brace", (XB, 57.5, 0), (XB-3.5, 63.2, 0), .34, BR2)]
    plastic = [turned("mouthpiece", (XB-7.4, 65.25, 0), (-1, -.08, 0), [(1.05, 0), (1.45, .6), (1.4, 3), (1.0, 5.2), (.55, 6.4)], BLK),
               box("beak", [XB-13.2, 63.3, 0], [3.4, 1.6, 3.4], BLK, rotate=[0, 0, -16], mode="sub")]
    body += [torus("ligature", (XB-9.4, 65.1, 0), 1.45, .26, BR3, (1, .08, 0)), torus("ligature2", (XB-10.6, 65.0, 0), 1.42, .26, BR3, (1, .08, 0))]
    # key work on the front
    def key(n, x, y, r, pearl=False):
        z = br(y); k = [cyl("chimney", [x, y, z-.1], r*.78, 1.0, BR2, axis="z"),
                        cyl("cup", [x, y, z+.9], r, .75, BR3, axis="z", round=.4),
                        cyl("crown", [x, y, z+1.3], r*.55, .35, BR, axis="z", round=.5)]
        if pearl: plastic.append(cyl(n+"_pearl", [x, y, z+1.5], r*.5, .45, PEARL, axis="z", round=.5))
        return grp(n, k)
    for i, (x, y, r, p) in enumerate([(XB, 51.5, 1.05, False), (XB+.2, 48, 1.25, True), (XB, 44.4, 1.35, True), (XB-.2, 40.6, 1.45, True),
                                     (XB+.5, 35.6, 1.55, False), (XB, 31.4, 1.7, True), (XB, 27, 1.85, True), (XB-.2, 22.3, 2.05, True),
                                     (XB+.4, 17.4, 2.25, False), (XB-.3, 12.6, 2.35, False)]):
        body.append(key(f"key{i}", x, y, r, p))
    # long rods on posts, left and right of the cups, with arms to the cups
    for n, dx, ya, yb, arms in (("rod_l", -1, 20, 53, (51.5, 44.4, 35.6, 22.3)), ("rod_r", 1, 11, 38, (31.4, 27, 17.4, 12.6)), ("rod_up", 1, 40, 52, (48, 40.6))):
        xr = lambda y, d=dx: XB+d*(br(y)+.45)
        zr = lambda y: br(y)*.55+.7
        a, b = V(xr(ya), ya, zr(ya)), V(xr(yb), yb, zr(yb))
        k = [rod("bar", a, b, .34, BR3, .3)]
        for j, y in enumerate((ya, (ya+yb)/2, yb)):
            k += [rod(f"post{j}", (XB+dx*br(y)*.6, y, br(y)*.4), (xr(y), y, zr(y)), .42, BR2), ball(f"knob{j}", R((xr(y), y, zr(y))), [1.15]*3, BR2)]
        k += [rod(f"arm{j}", (xr(y), y+.3, zr(y)), (XB, y, br(y)+.85), .3, BR3) for j, y in enumerate(arms)]
        body.append(grp(n, k))
    body.append(grp("rod_back", [rod("bar", (XB-br(18)-.3, 18, -.8), (XB-br(46)-.3, 46, -.8), .3, BR3, .3)] +
                    [rod(f"post{j}", (XB-br(y)*.7, y, -.5), (XB-br(y)-.3, y, -.8), .4, BR2) for j, y in enumerate((18, 32, 46))]))
    # side keys and the little-finger table
    for i, (y, ln) in enumerate(((46.5, 3.2), (42.5, 3.0), (38.8, 2.8))):
        x = XB-br(y)-.55
        body.append(grp(f"palm{i}", [el("leaf", (x, y, .9), (1.15, ln, 1.9), BR3), rod("stem", (XB-br(y)*.7, y-.6, .6), (x, y, .9), .32, BR2)]))
    x = XB-br(20)-.9
    body += [grp("table", [box("t0", [x, 22.4, 2.0], [2.4, 1.5, 1.0], BR3, round=.45), box("t1", [x+.1, 20.6, 2.1], [2.6, 1.5, 1.0], BR3, round=.45),
                           box("t2", [x+.2, 18.6, 2.0], [2.2, 2.0, 1.0], BR3, round=.45),
                           rod("s0", (x+.8, 22.4, 1.8), (XB-1, 24, br(24)+.2), .32, BR2), rod("s1", (x+.8, 20.4, 1.9), (XB-1, 17.4, br(17)+.6), .32, BR2),
                           rod("s2", (x+.8, 18.6, 1.8), (XB-1.4, 14, br(14)), .32, BR2)])]
    # two big low keys on the bell, with their guards and long rods
    for i, (h, r) in enumerate(((3.6, 2.2), (9.4, 2.35))):
        nrm = unit(V(.15, 0, 1)); nrm = unit(nrm-bax*(nrm @ bax))
        c = bp(h)+nrm*4.6
        M = basis(nrm, bax)
        body.append(grp(f"low{i}", [cyl("chimney", [0, .1, 0], r*.8, 1.0, BR2), cyl("cup", [0, 1.0, 0], r, .8, BR3, round=.4),
                                    cyl("crown", [0, 1.45, 0], r*.55, .4, BR, round=.5)], at=R(c), rotate=euler(M)))
        body.append(rod(f"low_rod{i}", c+nrm*1.3, (XB+br(19)-.4, 19+i*5, br(19+i*5)*.6+.7), .3, BR3, .3))
    body += [rod("brace", (XB+br(22)-.4, 22.5, -.6), bp(12.6)+V(-4.5, 0, -.6), .65, BR2),
             cyl("brace_foot", [XB+br(22), 22.6, -.6], 1.2, .5, BR3, axis="x", round=.3),
             cyl("strap_plate", [XB, 37, -br(37)], 1.1, .8, BR2, axis="z", round=.3), torus("strap_ring", (XB, 37, -br(37)-1.0), .9, .28, BR3, (1, 0, 0)),
             pipe("hook", [(XB, 30.5, -br(30)+.3), (XB, 30.5, -br(30)-1.9), (XB, 33, -br(30)-1.9)], .9, .55, BR3),
             cyl("thumb_button", [XB, 45, -br(45)-.35], 1.3, .8, BR3, axis="z", round=.4)]
    return ("Alto saxophone: one conical body widening through a true half-round bow into a flared, rolled bell, curved neck with black mouthpiece and ligature, "
            "ten key cups on tone holes with pearl touches, long key rods on posts, palm keys, little-finger table, bell brace, strap ring and thumb hook."), \
        tags("saxophone", {"Brass": "brass", "Plastic": "plastic"}, hollow=("Brass",)), \
        [lay("Brass", body, .28, .5), lay("Plastic", plastic, .35)]


# ================================================================ tuba
@piece
def tuba():
    BR, BR2, BR3, SV, SV2 = "#efc04f", "#cf9e37", "#fcd87c", "#d7dade", "#a9aeb5"
    XR, XL, YC = 9.0, -20.0, 22.0
    body = []
    # the great tube: down from the bell, round the bottom bow, up the far side, over the top bow into the valves
    body.append(pipe("main", [(XR, 47, 0), (XR, YC-14.5, 0), (XL, YC-14.5, 0), (XL, 68, 0), (-7, 68, 0), (-7, 57, 7.5)], 14.4,
                     lambda f: float(np.interp(f, [0, .22, .48, .68, .82, 1], [7.6, 6.9, 5.4, 3.9, 2.6, 2.1])), BR)) if False else None
    body = []
    rm = lambda f: float(np.interp(f, [0, .3, .55, .8, 1], [7.6, 7.0, 5.6, 4.0, 3.2]))
    cx, rb = (XR+XL)/2, (XR-XL)/2
    bow = [(XR, y, 0) for y in (48, 39, 30, YC)] + [(cx+rb*math.cos(a), YC+rb*math.sin(a), 0) for a in np.linspace(0, -math.pi, 13)[1:]] + [(XL, y, 0) for y in (33, 45, 57, 66)]
    ln = [0]
    for a, b in zip(bow, bow[1:]): ln.append(ln[-1]+math.dist(a, b))
    pts = [(*p, rm(l/ln[-1])) for p, l in zip(bow, ln)]
    for j, (a, b) in enumerate(((0, 4), (3, 10), (9, 16), (15, 20))): body.append(spl(f"great{j}", pts[a:b], BR))
    body.append(pipe("top", [(XL, 63, 0), (XL, 75, 0), (-7.5, 75, 0), (-7.5, 60, 7.6), (-8.5, 56, 9)], 5.6, 3.1, BR))
    # bell
    ax = unit(V(.13, 1, .05)); B0 = V(XR, 46, 0)
    body.append(turned("bell", B0, ax, [(7.55, 0), (8.0, 12), (8.9, 22), (10.4, 31), (12.6, 38), (15.6, 44), (19.4, 49), (22.6, 51.5)], BR))
    body.append(turned("bore", B0, ax, [(3.5, 14), (6.4, 22), (8.8, 31), (11.2, 38), (14.4, 44), (18.4, 49), (22.4, 52.6)], BR2, mode="sub"))
    body.append(torus("rim", B0+ax*51.6, 22.4, 1.05, BR3, ax, 36))
    body += [torus("bell_band", B0+ax*1, 7.7, .75, BR2, ax), torus("bell_band2", B0+ax*5.5, 7.75, .45, BR3, ax)]
    for j, k in enumerate((5, 14)):
        a, b = V(bow[k-1]), V(bow[k+1]); body.append(torus(f"ferrule{j}", bow[k], pts[k][3], .65, BR2, b-a))
    Z = 9.6
    # three valves
    for i, x in enumerate((-11.0, -5.8, -.6)):
        body.append(grp(f"valve{i}", [cyl("case", [0, 52, 0], 2.25, 17, BR, round=.08), cyl("cap_low", [0, 43, 0], 2.55, 1.8, BR3, round=.3),
                                      cyl("cap_top", [0, 61, 0], 2.55, 1.8, BR3, round=.3), cyl("stem", [0, 64.5, 0], .75, 6, BR2),
                                      cyl("guide", [0, 62.6, 0], 1.3, 1.6, BR2, round=.3),
                                      cyl("waist", [0, 52, 0], 2.45, .8, BR2, round=.4)], at=[x, 0, Z]))
    silver = [grp("buttons", [grp(f"b{i}", [cyl("cup", [x, 67.9, Z], 1.75, 1.3, SV, round=.35), cyl("pearl", [x, 68.65, Z], 1.2, .45, "#f6f2e8", round=.5)])
                              for i, x in enumerate((-11.0, -5.8, -.6))])]
    body.append(grp("knuckles", [rod("k0", (-11, 57, Z), (-.6, 57, Z), 1.15, BR2), rod("k1", (-11, 46.5, Z), (-.6, 46.5, Z), 1.15, BR2)]))
    # valve slides, all leaving a valve and returning to one (or to the great tube)
    body += [pipe("slide_long", [(-11, 44, Z), (-11, 13, Z), (2.5, 13, Z), (2.5, 41, Z), (8, 44, 6)], 5.4, 1.65, BR3),
             pipe("slide_mid", [(-5.8, 44, Z), (-5.8, 22, Z), (-1.6, 22, Z), (-.6, 44, Z)], 2.05, 1.5, BR),
             pipe("slide_side", [(-11, 55, Z), (-16.5, 55, Z), (-16.5, 28, Z), (-14, 28, Z), (-14, 49, 9), (-11, 49, Z)], 1.25, 1.35, BR),
             pipe("slide_back", [(-.6, 50, Z), (3.8, 50, Z), (3.8, 71, 6), (-.6, 73, 3), (-7.5, 73, .5)], 2.2, 1.5, BR)]
    # leadpipe and mouthpiece out to the right, in front of the bell
    body.append(pipe("lead", [(-.6, 57.5, Z), (5, 58, 14), (19, 60, 14), (23, 65, 14)], 4, lambda f: 1.55-.55*f, BR3))
    silver.append(turned("mouthpiece", (22.6, 64.5, 14), (.62, .78, 0), [(1.05, 0), (.95, 2.2), (1.5, 3.4), (2.45, 4.6), (2.6, 5.5)], SV))
    silver.append(turned("cup", (22.6, 64.5, 14), (.62, .78, 0), [(.5, 3.4), (1.9, 5.0), (2.0, 6.2)], SV2, mode="sub"))
    # braces between the tubes, each with round feet
    def brace(n, a, b, r=.75):
        d = unit(V(b)-V(a))
        return grp(n, [rod("stay", a, b, r, BR2), turned("f0", a, d, [(1.7, -.3), (1.5, .4), (.8, 1.1)], BR3), turned("f1", b, -d, [(1.7, -.3), (1.5, .4), (.8, 1.1)], BR3)])
    body += [brace("b0", (XL+3.6, 40, 1.5), (-16.5, 40, 8.6)), brace("b1", (XL+4.5, 24, 1.5), (-11.6, 24, 9.2)),
             brace("b2", (1.8, 30, 8.8), (5.4, 30, 3), .7), brace("b3", (-9, 10.5, 2), (-9, 12.6, 9)),
             brace("b4", (-13.8, 33, 9.6), (-11.2, 33, 9.6), .5), brace("b5", (-5.8, 30, 9.6), (-1.4, 30, 9.6), .5),
             brace("b6", (XL+2.5, 64, 0), (-9.5, 62, 0), .8), brace("b7", (13, 59, 13), (13, 62, 6)),
             brace("b8", (-3.5, 75, 0), (XR-6, 76, 0), .9) if False else brace("b8", (-7.5, 69, 2), (2.2, 69, 0), .9)]
    return ("Tuba: a great tapering tube round a true half-round bottom bow up into a huge rolled bell, a top bow into three piston valves with their caps, "
            "stems and buttons, valve slides that all return to the valves, a leadpipe with a silver cup mouthpiece, braces with round feet and ferrule bands."), \
        tags("tuba", {"Brass": "brass", "Steel": "steel"}, hollow=("Brass",)), \
        [lay("Brass", body, .28, .5), lay("Steel", silver, .3, .6)]


# ================================================================ trombone
@piece
def trombone():
    BR, BR2, BR3, SV, SV2 = "#efc04f", "#cf9e37", "#fcd87c", "#d9dce0", "#a9aeb5"
    ZS, YU, YL, ZB, YT, YM = 8.5, 11.0, 1.35, -5.0, 19.0, 9.0
    # bell section: flare, long bell tube, tuning bow, crook over to the lower slide tube
    bell = [pipe("bell_tube", [(2, YT, ZB), (-55, YT, ZB), (-55, YM, ZB), (-35, YM, ZB), (-35, YL, ZS), (-18, YL, ZS)], 4.9, 1.25, BR),
            turned("flare", (0, YT, ZB), (1, 0, 0), [(1.25, 0), (1.7, 7), (2.5, 13), (3.7, 17), (5.6, 20.5), (8.3, 22.8), (11.4, 24)], BR),
            turned("bore", (0, YT, ZB), (1, 0, 0), [(.7, 8), (1.8, 13), (3.0, 17), (4.9, 20.5), (7.6, 22.8), (11.2, 25)], BR2, mode="sub"),
            torus("rim", (24, YT, ZB), 11.2, .6, BR3, (1, 0, 0), 30),
            rod("inner_up", (-32, YU, ZS), (-10, YU, ZS), .85, BR2),
            torus("f0", (-1, YT, ZB), 1.45, .42, BR3, (1, 0, 0)), torus("f1", (-44, YT, ZB), 1.45, .42, BR3, (1, 0, 0)), torus("f2", (-44, YM, ZB), 1.45, .42, BR3, (1, 0, 0)),
            rod("tune_brace", (-43, YM, ZB), (-43, YT, ZB), .65, BR3),
            rod("bell_brace", (-30, YM, ZB), (-30, YT, ZB), .65, BR3)]
    silver = [turned("mouthpiece", (-31.6, YU, ZS), (-1, 0, 0), [(.95, 0), (.9, 3), (1.25, 4.4), (2.0, 5.4), (2.2, 6.4), (2.05, 6.9)], SV),
              turned("cup", (-31.6, YU, ZS), (-1, 0, 0), [(.4, 4.6), (1.5, 6.3), (1.6, 7.6)], SV2, mode="sub"),
              cyl("receiver", [-30, YU, ZS], 1.4, 4.4, SV, axis="x", round=.2),
              rod("grip_in", (-24, YL, ZS), (-24, YU, ZS), .75, SV), torus("g0", (-24, YU, ZS), 1.15, .35, SV2, (1, 0, 0)), torus("g1", (-24, YL, ZS), 1.15, .35, SV2, (1, 0, 0)),
              rod("stay", (-27.5, YM, ZB), (-27.5, YU, ZS), .6, SV), rod("stay_low", (-24, YL, ZS), (-30, YM, ZB), .55, SV)]
    XE = 56.0
    slide = [pipe("outer", [(-18, YU, ZS), (XE+4.8, YU, ZS), (XE+4.8, YL, ZS), (-18, YL, ZS)], 4.8, 1.15, BR3),
             grp("lock", [cyl("sleeve", [-16.5, y, ZS], 1.6, 3.4, BR2, axis="x", round=.3) for y in (YU, YL)]),
             rod("hand_brace", (-11, YL, ZS), (-11, YU, ZS), .85, BR), rod("end_brace", (XE-4, YL, ZS), (XE-4, YU, ZS), .6, BR),
             cyl("button", [XE+5.6, (YU+YL)/2, ZS], 1.3, 2.0, BR2, axis="x", round=.4),
             torus("e0", (XE-.5, YU, ZS), 1.3, .36, BR2, (1, 0, 0)), torus("e1", (XE-.5, YL, ZS), 1.3, .36, BR2, (1, 0, 0))]
    parts = {"slide": {"layers": ["Brass_slide"], "joint": "slide", "pivot": [-.17, round(YU*.01, 3), round(ZS*.01, 3)], "axis": [1, 0, 0]}}
    return ("Tenor trombone lying in playing line: two slim parallel slide tubes with round end bow, hand braces and locks (the slide moves), "
            "silver mouthpiece and cross braces, the bell section with its round tuning bow, stays and a wide flared rolled bell."), \
        tags("trombone", {"Brass": "brass", "Brass_slide": "brass", "Steel": "steel"}, parts=parts, hollow=("Brass", "Brass_slide")), \
        [lay("Brass", bell, .28, .5), lay("Brass_slide", slide, .28, .5), lay("Steel", silver, .3, .6)]


# ================================================================ tambourine
@piece
def tambourine():
    W, W2, W3, SKIN, SKIN2, SV, SV2, BRS = "#c57e38", "#a4622a", "#7e4a1f", "#efe2bf", "#ddcb9f", "#d5d9de", "#a7adb5", "#d8b364"
    RO, RI, H = 12.4, 11.3, 5.4
    ANG = [90+60*i for i in range(6)]
    def at(a, r, y): return R((r*math.cos(math.radians(a)), y, r*math.sin(math.radians(a))))
    wood = [lathe_y("hoop", [(RO-.3, 0), (RO, .35), (RO, H-.35), (RO-.3, H)], W), cyl("bore", [0, H/2, 0], RI, H+2, W2, mode="sub"),
            torus("bead_low", (0, .42, 0), RO-.06, .42, W2, m=36)]
    steel = []
    for i, a in enumerate(ANG):
        wood.append(box(f"slot{i}", at(a, 11.9, 2.65), [3.2, 2.7, 6.0], W3, mode="sub", rotate=[0, 90-a, 0], round=.4))
        c = at(a, 12.15, 0)
        for j, (y, up) in enumerate(((2.05, -1), (3.25, 1))):
            # a dished jingle: a shallow dome, hollow on the side facing its twin
            prof = [(2.6, -.16*up), (2.55, 0), (1.5, .1*up), (1.0, .42*up), (.3, .46*up)]
            prof = sorted([(r, h) for r, h in [(r, h) for r, h in prof]], key=lambda q: q[1])
            steel.append(grp(f"jingle{i}_{j}", [lathe("dish", [0, 0, 0], [[2.55, -.24], [2.65, -.04], [1.6, .06], [1.15, .26], [.4, .32]] if up > 0 else
                                                   [[.4, -.32], [1.15, -.26], [1.6, -.06], [2.65, .04], [2.55, .24]], SV)], at=[c[0], y, c[2]]))
        steel += [rod(f"pin{i}", (c[0], .9, c[2]), (c[0], 4.4, c[2]), .28, SV2), cyl(f"head{i}", [c[0], 2.65, c[2]], .55, .9, SV2, round=.3)]
    # skin over the top, turned down over the edge in a roll
    skin = [lathe_y("head", [(RO+.22, H-1.25), (RO+.3, H-.2), (RO-.2, H+.4), (RO-.9, H+.46), (0, H+.5)], SKIN),
            cyl("under", [0, H-2, 0], RO-.06, 4.0, SKIN2, mode="sub"),
            torus("roll", (0, H-1.2, 0), RO+.14, .28, SKIN2, m=36)]
    tacks = [cyl("tack", at(a, RO+.34, H-.62), .42, .45, BRS, round=.6, rotate=euler(basis(V(math.cos(math.radians(a)), 0, math.sin(math.radians(a))), V(0, 1, 0))))
             for a in (ANG[i]+d for i in range(6) for d in (-20, 0, 20, 30))]
    steel += tacks
    return ("Tambourine: a turned wooden hoop with six real slots, in each a pair of dished steel jingles standing apart on a pin, "
            "a cream rawhide head turned down over the edge with a rolled hem, and brass tacks round it."), \
        tags("tambourine", {"Wood": "wood", "Rawhide": "rawhide", "Steel": "steel"}), \
        [lay("Wood", wood, .55), lay("Rawhide", skin, .85), lay("Steel", steel, .3, .55)]


# ================================================================ harmonica
@piece
def harmonica():
    RED, RED2, SV, SV2, SV3, DK = "#c23a32", "#8c241f", "#d6dade", "#aab0b8", "#8e949d", "#33262a"
    comb = [box("comb", [0, 1.25, 0], [11.2, .96, 2.8], RED, round=.05)]
    for i in range(10):
        comb.append(box(f"hole{i}", [-4.5+i*1.0, 1.25, 1.2], [.66, .66, 1.3], DK, mode="sub"))
    steel = [box("plate_top", [0, 1.8, -.04], [11.6, .18, 2.86], SV3), box("plate_low", [0, .7, -.04], [11.6, .18, 2.86], SV3)]
    def cover(n, up):
        y0 = 1.25+up*.62
        W = 9.9
        k = [S("cylinder", "dome", [0, y0, -.12], [1.9, W, 2.5], SV, axis="x") if False else
             grp("dome", [S("cylinder", "o", [0, 0, 0], [2*.86, W, 2*1.2], SV, rotate=[0, 0, 90]),
                          S("cylinder", "i", [0, 0, 0], [2*.68, W-.45, 2*1.02], SV3, rotate=[0, 0, 90], mode="sub"),
                          box("half", [0, up*.9, 0], [W+1, 1.8, 4], SV, mode="intersect")], at=[0, y0, -.1]),
             # flat lips at both ends where the screws hold it down
             grp("tab", [box("leaf", [5.45, y0+up*.06, -.15], [1.4, .2, 2.3], SV, round=.3),
                         cyl("screw", [5.6, y0+up*.24, -.15], .36, .24, SV2, round=.5),
                         box("slot", [5.6, y0+up*.38, -.15], [.56, .14, .13], DK, rotate=[0, 30, 0])], mirror="x"),
             rod("lip_front", (-W/2, y0+up*.08, 1.08), (W/2, y0+up*.08, 1.08), .13, SV, .5),
             rod("lip_back", (-W/2, y0+up*.08, -1.28), (W/2, y0+up*.08, -1.28), .13, SV, .5),
             box("vent", [0, y0+up*.34, -1.1], [8.6, .36, 1.0], DK, mode="sub"),
             box("line", [0, y0+up*.86, .26], [8.6, .16, .13], SV3, mode="sub"),
             box("line2", [0, y0+up*.86, -.46], [8.6, .16, .13], SV3, mode="sub")]
        return grp(n, k)
    steel += [cover("cover_top", 1), cover("cover_low", -1)]
    return ("Ten-hole harmonica, real size: a red comb with square blow holes between two reed plates, two bent steel cover plates with rolled edges, "
            "pressed lines, open back and flat end lips held by slotted screws."), \
        tags("harmonica", {"Plastic": "plastic", "Steel": "steel"}), \
        [lay("Plastic", comb, .35, y=-.39), lay("Steel", steel, .28, .6, y=-.39)]


# ================================================================ bongo
@piece
def bongo():
    W, W2, W3, SKIN, SKIN2, BK, SV, SV2 = "#d79a54", "#b87a38", "#8c5a28", "#efe1be", "#d9c496", "#2d2e33", "#d5d9de", "#a3a9b2"
    wood, skin, steel = [], [], []
    H = 18.5
    for tag, cx, rt, turn in (("small", -12.3, 9.2, 0), ("big", 12.0, 11.2, 0)):
        prof = [(rt*.82, .4), (rt*.93, 4), (rt*1.01, 9), (rt*1.0, 13.5), (rt*.955, H)]
        k = [lathe_y("shell", prof, W), lathe_y("bore", [(rt*.68, -1), (rt*.82, 9), (rt*.8, H-1.5), (rt*.8, H+2)], W3, mode="sub")]
        k += [box(f"stave{i}", [0, 9, 0], [3*rt, 24, .06], W3, rotate=[0, 15+i*30+turn, 0], mode="seam", blend=.3) for i in range(6)]
        wood.append(grp(tag+"_shell", k, at=[cx, 0, 0]))
        top = rt*.955
        skin.append(grp(tag+"_skin", [lathe_y("head", [(top+.42, H-2.4), (top+.45, H-.1), (top+.1, H+.4), (top-.8, H+.5), (0, H+.55)], SKIN),
                                      lathe_y("under", [(top-.1, H-4), (top-.1, H-.25), (top-1, H-.2)], SKIN2, mode="sub")], at=[cx, 0, 0]))
        def hoop(n, r, y0, y1, c):
            return grp(n, [lathe_y("o", [(r, y0), (r+.25, y0+.3), (r+.25, y1-.3), (r, y1)], c), cyl("i", [0, (y0+y1)/2, 0], r-.85, y1-y0+1, c, mode="sub")])
        k = [hoop("rim", top+.9, H-2.6, H-.7, BK), hoop("foot_ring", rt*.83+.55, 0, 1.9, BK)]
        for i in range(5):
            a = math.radians(90+i*72)
            u = V(math.cos(a), 0, math.sin(a))
            p = lambda r, y: u*r+V(0, y, 0)
            k.append(grp(f"lug{i}", [rod("ear", p(top+.6, H-1.6), p(top+2.1, H-1.6), .75, BK),
                                     rod("bolt", p(top+1.8, H-.8), p(top+1.45, 4.6), .42, SV, .3),
                                     ball("cap", R(p(top+1.82, H-.75)), [1.2]*3, SV),
                                     rod("shoe", p(rt*.86, 7), p(top+1.7, 7), .9, BK, .3),
                                     rod("nut", p(top+1.5, 5.6), p(top+1.45, 4.5), .85, SV2, .15),
                                     rod("tail", p(top+1.45, 4.8), p(top+1.42, 3.4), .3, SV)]))
        steel.append(grp(tag+"_metal", k, at=[cx, 0, 0]))
    wood += [box("joint_block", [-1.5, 10, 0], [7.4, 6.2, 5.4], W2, round=.18),
             box("joint_seam", [-1.5, 10, 0], [8, 7, .06], W3, mode="seam", blend=.25)]
    steel += [grp("bolts", [cyl("b", [-1.6, y, 2.75], .75, .55, SV2, axis="z", round=.35) for y in (8.6, 11.4)])]
    return ("Bongos: two barrel shells of seamed staves, open below, one bigger, joined by a bolted wooden block, cream heads drawn down in a collar, "
            "black hoops top and foot and five chrome tension hooks a drum with shoes and nuts."), \
        tags("bongo", {"Wood": "wood", "Rawhide": "rawhide", "Steel": "steel"}), \
        [lay("Wood", wood, .5), lay("Rawhide", skin, .85), lay("Steel", steel, .32, .55)]


# ================================================================ aquarium
def ext2(n, pts, z, t, c, **k):
    """A flat convex plate facing +Z: polygon pts (x, y) counter-clockwise, thickness t."""
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    kids = [box("slab", [(min(xs)+max(xs))/2, (min(ys)+max(ys))/2, z], [max(xs)-min(xs)+.5, max(ys)-min(ys)+.5, t], c)]
    for i, (a, b) in enumerate(zip(pts, pts[1:]+pts[:1])):
        kids.append(halfspace(f"e{i}", (a[0], a[1], z), (b[1]-a[1], a[0]-b[0], 0), c, 200))
    return grp(n, kids, **k)


@piece
def aquarium():
    FR, FR2, WAT, WAT2, LINE, SAND = "#2a2d35", "#3d424d", "#4fa9d6", "#3f93c2", "#d8f4ff", ["#d9b879", "#c79c5d", "#ecd29b", "#a8835a"]
    W, D = 66.0, 31.0
    frame = [box("base", [0, 2.2, 0], [W, 4.4, D+2], FR, round=.12), box("base_step", [0, 5.0, 0], [W-1.6, 1.6, D+.6], FR2, round=.2),
             grp("top", [box("band", [0, 42.6, 0], [W, 3.4, D+2], FR, round=.15), box("lip", [0, 44.5, 0], [W-1.4, 1, D+.8], FR2, round=.3),
                         box("mouth", [0, 43, 0], [W-6.4, 9, D-4], FR, mode="sub", round=.05)]),
             grp("post", [box("p", [W/2-1.2, 23.5, D/2-.2], [2.2, 36, 2.2], FR, round=.15)], mirror="xz")]
    WT = 37.0
    water = [box("water", [0, (5.5+WT)/2, 0], [W-3.0, WT-5.5, D-2.4], WAT),
             box("line", [0, WT, 0], [W-2.6, .9, D-2.0], LINE),
             box("surface", [0, WT+.3, 0], [W-6, .7, D-5.4], "#a5dcf2"),
]
    rng = random.Random(7)
    ZF, ZG = D/2-1.2, D/2-.55
    gravel = [box("bed", [0, 7.6, 0], [W-2.6, 4.2, D-2.0], "#b8935a")]
    for face, along, half in ((1, "x", W/2-2), (-1, "x", W/2-2), (1, "z", D/2-2), (-1, "z", D/2-2)):
        k = []
        for row, y in enumerate((7.0, 9.1)):
            x = -half+rng.uniform(0, .8)
            while x < half:
                r = rng.uniform(1.05, 1.5)
                q = [x, y+rng.uniform(-.3, .3), face*(ZF+.2)] if along == "x" else [face*(W/2-1.4), y+rng.uniform(-.3, .3), x]
                k.append(el(f"p{len(k)}", q, (r*2, r*1.6, r*1.3) if along == "x" else (r*1.3, r*1.6, r*2), SAND[rng.randrange(4)]))
                x += r*1.75
        gravel.append(grp(f"side{face}{along}", k))
    GR1, GR2, GR3 = "#2f9a45", "#56bf52", "#1f7a3a"
    def weed(n, at, strands, face=(0, 0)):
        k = []
        for i, (dx, h, ph, c) in enumerate(strands):
            pts = [(dx*(.4+.6*j/6)+math.sin(ph+j*1.45)*1.25*(j/6)**.5, 9+h*j/6, .15*(i % 2), 1.05-.55*j/6) for j in range(7)]
            k.append(spl(f"s{i}", pts, c))
            for j in (2, 3, 4, 5):
                x, y, z, _ = pts[j]; sd = 1 if (i+j) % 2 else -1
                k.append(el(f"leaf{i}_{j}", (x+sd*1.35, y+.7, z), (3.3, 1.35, .9), c, rotate=[0, 0, sd*38]))
        return grp(n, k, at=R(at), rotate=[0, face[0], 0])
    weeds = [weed("left", (-24, 0, ZG), [(-4, 17, 0, GR3), (-1, 25, 1.6, GR1), (2.5, 20, 3, GR2), (5, 11, 4.4, GR1)]),
             weed("right", (25, 0, ZG), [(-4, 12, 2, GR2), (-.5, 21, .4, GR1), (3.5, 15, 3.6, GR3)]),
             weed("back", (15, 0, -ZG), [(-4, 16, 1, GR1), (0, 24, 2.6, GR3), (4, 13, 4, GR2)], (180, 0)),
             weed("end_r", (W/2-1.0, 0, -2), [(-4, 18, 0, GR1), (0, 24, 2, GR2), (4, 14, 4, GR3)], (90, 0)),
             weed("end_l", (-W/2+1.0, 0, 3), [(-3.5, 15, 1, GR2), (1, 22, 3, GR1), (4.5, 12, 5, GR3)], (-90, 0))]
    def fish(n, at, L, H, c, fin, stripe=None, flip=False, turn=0):
        T = 2.6
        k = [el("body", (0, 0, 0), (L, H, T), c),
             ext2("tail", [(-L*.42, 0), (-L*.8, -H*.52), (-L*.7, 0)], 0, 1.3, fin), ext2("tail2", [(-L*.42, 0), (-L*.7, 0), (-L*.8, H*.52)], 0, 1.3, fin),
             ext2("dorsal", [(-L*.18, H*.38), (L*.14, H*.42), (-L*.2, H*.82)], 0, 1.2, fin),
             ext2("anal", [(-L*.2, -H*.72), (L*.02, -H*.4), (-L*.24, -H*.34)], 0, 1.2, fin),
             el("pect", (L*.02, -H*.12, T*.45), (L*.24, H*.2, .9), fin, rotate=[0, 0, -28]),
             cyl("white", [L*.27, H*.1, T*.34], H*.17, 1.2, "#ffffff", axis="z", round=.4),
             cyl("pupil", [L*.29, H*.1, T*.34+.55], H*.09, .8, "#17181c", axis="z", round=.4),
             el("mouth", (L*.47, -H*.08, 0), (1.1, .8, 1.6), fin)]
        if stripe:
            for i, x in enumerate((-.18, .06)):
                k.append(grp(f"stripe{i}", [el("skin", (0, 0, 0), (L+.45, H+.45, T+.45), stripe),
                                            box("cut", [L*x, 0, 0], [L*.09, H*1.4, T*2], stripe, mode="intersect")]))
        return grp(n, k, at=R(at), rotate=[0, turn+(180 if flip else 0), 0])
    fishes = [fish("gold", (-9, 27.5, ZG), 15, 9.6, "#ff8a1c", "#ffb53a"),
              fish("yellow", (15, 29, ZG), 11.5, 7.6, "#ffd523", "#2f6fd0", "#2f6fd0", flip=True),
              fish("red", (13.5, 18.2, ZG), 9.6, 5.8, "#e53b4e", "#ff8f8f"),
              fish("back_gold", (-10, 24, -ZG), 12, 7.6, "#ff8a1c", "#ffb53a", turn=180),
              fish("end_blue", (W/2-1.2, 29, 5), 8, 5, "#ffd523", "#2f6fd0", "#2f6fd0", turn=90)]
    stones = ["#9b9890", "#848178"]
    arch = [grp("arch", [cyl("outer", [0, 0, 0], 8.2, 3.0, stones[0], axis="z", round=.12), cyl("inner", [0, 0, 0], 4.2, 6, "#4d4b47", axis="z", mode="sub"),
                         box("half", [0, 5, 0], [20, 10, 6], stones[0], mode="intersect")]+[], at=[1.5, 13.6, ZG]),
            grp("piers", [box("pier", [6.2, 11.6, 0], [4.0, 4.2, 3.0], stones[1], round=.18), box("foot", [6.4, 9.4, 0], [5.0, 1.8, 3.4], stones[0], round=.35)], mirror="x", at=[1.5, 0, ZG]),
            grp("joints", [box(f"j{i}", [6.2*math.cos(a), 6.2*math.sin(a), 0], [5.2, .2, 5], "#5c5a55", rotate=[0, 0, math.degrees(a)], mode="seam", blend=.4)
                           for i, a in enumerate(np.radians([36, 72, 108, 144]))], at=[1.5, 13.6, ZG]) if False else None]
    arch = arch[:2]
    for i, a in enumerate((36, 72, 108, 144)):
        arch[0]["children"].append(box(f"joint{i}", [6.2*math.cos(math.radians(a)), 6.2*math.sin(math.radians(a)), 1.5], [4.8, .35, .9], "#55534e", rotate=[0, 0, a], mode="sub"))
    arch += [el("rock", (-12.5, 10.2, ZG), (8, 4.6, 3), stones[1]), el("rock2", (-8.8, 9.6, ZG+.2), (4.6, 3, 2.6), stones[0])]
    y = -0.0
    return ("Aquarium on a black stand frame: moulded base and open top rim with four corner posts, a filled tank with a bright water line, a pebbled gravel bed, "
            "wavy leafy weed, a stone arch of joined blocks and rocks, and bright fish with tails, fins and eyes standing in relief through the glass."), \
        tags("aquarium", {"Plastic": "plastic", "Clear_glass": "clear_glass", "Gravel": "gravel", "Seaweed": "seaweed", "Fish": "fish", "Stone": "stone"}, hollow=("Plastic", "Clear_glass")), \
        [lay("Plastic", frame, .35), lay("Clear_glass", water, .1, .1), lay("Gravel", gravel, .8), lay("Seaweed", weeds, .75), lay("Fish", fishes, .55), lay("Stone", arch, .85)]


# ================================================================ kite
def tri(n, a, b, c, t, col):
    a, b, c = V(a), V(b), V(c)
    N = unit(np.cross(b-a, c-a)); N = N if N[2] > 0 else -N
    mid = (a+b+c)/3
    ln = max(np.linalg.norm(p-mid) for p in (a, b, c))*2+2
    M = basis(N, unit(b-a))
    kids = [box("sheet", R(mid), [ln, t, ln], col, rotate=euler(M))]
    for i, (p, q, o) in enumerate(((a, b, c), (b, c, a), (c, a, b))):
        e = unit(q-p); out = np.cross(e, N); out = out if out @ (o-p) < 0 else -out
        kids.append(halfspace(f"e{i}", p, out, col, 500))
    return grp(n, kids)


@piece
def kite():
    RED, YEL, BLU, GRN, PUR, LIM, WD, WD2, STR = "#e8403a", "#ffc629", "#2f82d8", "#3fb257", "#8d55c8", "#a5d63a", "#b9813f", "#8d5e2b", "#f4f1e8"
    C, T, Rt, B, Lf = V(0, 92, 4.5), V(0, 124, 0), V(40, 92, 0), V(0, 34, 0), V(-40, 92, 0)
    lerp = lambda a, b, f: a+(b-a)*f
    mr, ml = lerp(Rt, B, .5), lerp(Lf, B, .5)
    TK = 2.1
    cloth = [tri("tl", C, Lf, T, TK, PUR), tri("tr", C, T, Rt, TK, RED), tri("r_low", C, Rt, mr, TK, YEL),
             tri("b_right", C, mr, B, TK, LIM), tri("b_left", C, B, ml, TK, GRN), tri("l_low", C, ml, Lf, TK, BLU)]
    pts = [T, Rt, B, Lf, T]
    cols = [RED, YEL, BLU, PUR]
    hems = [(T, Rt, "#b92a27"), (Rt, mr, "#d99f12"), (mr, B, "#7fae22"), (B, ml, "#2a8a41"), (ml, Lf, "#1f62a8"), (Lf, T, "#69399c")]
    cloth += [rod(f"hem{i}", a, b, 1.35, c, .3) for i, (a, b, c) in enumerate(hems)]
    cloth += [ball(f"corner{i}", R(p), [3.0]*3, "#5a5d66") for i, p in enumerate((T, Rt, B, Lf))]
    F = V(0, 0, 1.6)
    wood = [rod("spine_up", T+F, C+F, 1.3, WD, .2), rod("spine_low", C+F, B+F, 1.3, WD, .2), rod("cross_l", Lf+F, C+F, 1.3, WD, .2), rod("cross_r", C+F, Rt+F, 1.3, WD, .2)]
    wood += [ball(f"tip{i}", R(p+F*.5), [4.0]*3, WD2) for i, p in enumerate((T, Rt, B, Lf))]
    cloth += [grp("lashing", [torus("t0", (0, 92, 6.1), 2.2, 1.15, STR, (0, 0, 1)), rod("x0", (-2.4, 89.6, 7.2), (2.4, 94.4, 7.2), 1.1, STR, .5), rod("x1", (-2.4, 94.4, 7.2), (2.4, 89.6, 7.2), 1.1, STR, .5)])]
    # stand behind: round wooden base, a leaning mast to the crossing
    wood += [cyl("base", [0, 2.2, -17], 17, 4.4, WD2, round=.25), cyl("base_top", [0, 4.8, -17], 13, 1.6, WD, round=.3),
             rod("mast", (0, 4, -17), (0, 90, 1), 2.1, WD, .2), cyl("socket", [0, 7, -16.4], 3.6, 5.4, WD2, round=.25),
             box("clip", [0, 90, 1.8], [6, 7, 4.4], WD2, round=.35)]
    # tail: a ribbon from the foot, down to the table and out, with bows
    tail = [(0, 34, .8), (-3, 25, 2.5), (2, 17, 5), (10, 11, 6), (15, 5, 9), (23, 1.6, 11), (33, 1.6, 8), (43, 1.6, 12), (52, 1.6, 10)]
    cloth.append(spl("tail", [(*p, 1.3) for p in tail], "#e8403a"))
    for i, (j, c) in enumerate(((1, YEL), (3, BLU), (6, GRN), (8, PUR))):
        p = V(tail[j]); d = unit(V(tail[min(j+1, 8)])-V(tail[j-1]))
        flat = j >= 5
        side = unit(np.cross(d, V(0, 1, 0) if flat else V(0, 0, 1)))
        p = p+(V(0, .6, 0) if flat else V(0, 0, .3))
        wings = []
        for k, s in enumerate((1, -1)):
            e = p+side*s*7.2
            a, b = e+d*3.6, e-d*3.6
            wings.append(tri(f"w{k}", p, a, b, 2.1, c))
        cloth.append(grp(f"bow{i}", wings+[ball("knot", R(p), [3.6, 3.0, 3.6], c)]))
    # string on a reel beside the stand
    cloth.append(cyl("wound", [-25, 7.0, 7], 5.0, 11, STR, axis="x", round=.25))
    cloth.append(box("turns", [-25, 7, 7], [.3, 12, 12], "#d4cfc0", mode="seam", blend=.35, repeat=lin(5, 1, 1, 2.0, 0, 0)) if False else
                 grp("turns", [torus(f"t{i}", (-29+i*2, 7, 7), 4.75, .45, "#dcd7c8", (1, 0, 0)) for i in range(5)]))
    cloth.append(spl("string", [(x, y, z, 1.05) for x, y, z in ((-23, 11.6, 7), (-20, 19, 9), (-18, 40, 10), (-12, 68, 10), (-4, 85, 9), (0, 91, 7.4))], STR))
    wood += [grp("reel", [box("cheek", [6.6, 7, 0], [2.2, 14, 6], WD, round=.6), cyl("grip", [9.4, 7, 0], 2.0, 4.4, WD2, axis="x", round=.4)], mirror="x", at=[-25, 0, 7]),
             cyl("axle", [-25, 7, 7], 1.8, 14, WD2, axis="x")]
    return ("Diamond kite: two crossed spars with capped tips and a lashed centre, six coloured cloth panels with a slight belly and hems, a ribbon tail with pinched bows "
            "lying out on the table, a string down to a wooden reel, held by a mast on a small round stand."), \
        tags("kite", {"Cloth": "cloth", "Wood": "wood"}), [lay("Cloth", cloth, .8), lay("Wood", wood, .55)]


# ================================================================ checkers
@piece
def checkers():
    WD, WD2, WD3, LIGHT, DARK, RED, RED2, WHT, WHT2 = "#b7793d", "#8f5a29", "#6d431f", "#ecd4a2", "#4a2e1d", "#d6322e", "#a51f1f", "#f2efe6", "#c9c4b6"
    P_ = 4.6
    xs = lambda i: (i-3.5)*P_
    frame = [grp("rim", [box("frame", [0, 1.55, 0], [42, 2.5, 42], WD, round=.06), box("well", [0, 3, 0], [37.4, 4, 37.4], WD2, mode="sub")]),
             box("floor", [0, .9, 0], [38, 1.2, 38], WD2),
             grp("miter", [box("m", [0, 2.9, 0], [62, .7, .16], WD3, rotate=[0, a, 0], mode="sub") for a in (45, -45)]) if False else None,
             grp("feet", [cyl("f", [18, .3, 18], 1.6, .6, WD3, round=.2)], mirror="xz")]
    frame = [f for f in frame if f]
    frame[0]["children"] += [box(f"miter{i}", [sx*19.9, 2.8, sz*19.9], [6, .5, .18], WD3, rotate=[0, 45 if sx*sz < 0 else -45, 0], mode="sub")
                             for i, (sx, sz) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1)))]
    # dark fields: two interleaved 4x4 grids (a1 dark, front left)
    for k, (i0, j0) in enumerate(((0, 1), (1, 0))):
        frame.append(box(f"dark{k}", [xs(i0+3), 2.0, xs(j0+3)], [P_, .5, P_], DARK, repeat=lin(4, 1, 4, 2*P_, 0, 2*P_)))
    ply = [box("field", [0, 1.72, 0], [37.5, 1.0, 37.5], LIGHT)]
    Y = 2.25
    def man(c, c2):
        return [cyl("disc", [0, .65, 0], 1.82, 1.3, c, round=.18),
                box("notch", [0, .65, 0], [.26, 1.6, .5], c2, mode="sub", repeat=rad(22, 1.86)),
                grp("groove", [cyl("o", [0, 1.35, 0], 1.35, .5, c2), cyl("i", [0, 1.35, 0], 1.0, 1, c2, mode="sub")], mode="sub"),
                cyl("boss", [0, 1.2, 0], .55, .3, c, round=.5)]
    plastic = []
    for side, c, c2, rows in (("red", RED, RED2, (7, 6, 5)), ("white", WHT, WHT2, (0, 1, 2))):
        for j in rows:
            i0 = (j+1) % 2       # dark squares: i+j odd
            back = j == rows[0]
            xs_ = [i for i in range(i0, 8, 2)]
            king = None
            if back: king = xs_[1] if side == "red" else xs_[2]
            for i in xs_:
                lv = 2 if i == king else 1
                for l in range(lv):
                    plastic.append(grp(f"{side}{j}{i}_{l}", man(c, c2), at=[round(xs(i), 3), Y+l*1.3, round(xs(j), 3)]))
    return ("Checkers: a mitred wooden frame on four feet round a field of 64 inlaid squares, twelve red and twelve white turned pieces with ridged rims "
            "set out on the dark squares for the start, one of each crowned as a stack of two."), \
        tags("checkers", {"Wood": "wood", "Plywood": "plywood", "Plastic": "plastic"}), \
        [lay("Wood", frame, .5), lay("Plywood", ply, .6), lay("Plastic", plastic, .35)]


# ================================================================ puzzle
@piece
def puzzle():
    SKY, GRASS, SUN, CLOUD, HILL, WALL, ROOF, WIN, DOOR, TRUNK, LEAF = ("#6fc3ee", "#63bd55", "#ffd031", "#ffffff", "#3f9c4c", "#e8503f", "#8c4fae", "#fff1a8", "#7a4a2a", "#8a5a33", "#2f8a45")
    U, G, H0, H1, H2 = 17.0, .11, 1.0, 1.9, 2.14
    NR, NK = 2.55, 2.7          # knob radius, neck width
    # pieces: (ix, iz): 0 back (top of the picture), 1 front. edges: +knob / -socket
    edges = {(0, 0): {"E": 1, "S": -1}, (1, 0): {"W": -1, "S": 1}, (0, 1): {"N": 1, "E": -1}, (1, 1): {"N": -1, "W": 1}}
    DIR = {"E": (1, 0), "W": (-1, 0), "S": (0, 1), "N": (0, -1)}
    def centre(ix, iz): return ((ix-.5)*U, (iz-.5)*U)
    def outline(key, d, y0, y1, c):
        """The piece's outline shrunk by d, as a solid from y0 to y1."""
        cx, cz = centre(*key); ym, h = (y0+y1)/2, y1-y0
        k = [box("sq", [cx, ym, cz], [U-2*d, h, U-2*d], c, round=.03)]
        for e, s in edges[key].items():
            dx, dz = DIR[e]
            if s > 0:
                bx, bz = cx+dx*(U/2+1.0-d), cz+dz*(U/2+1.0-d)
                k += [box("neck"+e, [bx, ym, bz], [3.0 if dx else NK-2*d, h, 3.0 if dz else NK-2*d], c),
                      cyl("knob"+e, [cx+dx*(U/2+3.6), ym, cz+dz*(U/2+3.6)], NR-d, h, c, round=.05)]
        for e, s in edges[key].items():
            dx, dz = DIR[e]
            if s < 0:
                bx, bz = cx+dx*(U/2-1.2), cz+dz*(U/2-1.2)
                k += [box("slot"+e, [bx, ym, bz], [3.0 if dx else NK+2*d, h+2, 3.0 if dz else NK+2*d], c, mode="sub"),
                      cyl("hole"+e, [cx+dx*(U/2-3.6), ym, cz+dz*(U/2-3.6)], NR+d, h+2, c, mode="sub")]
        return k
    def disc(x, z, r, c, h=H2): return cyl("d", [x, (H1-.2+h)/2, z], r, h-H1+.2, c)
    def slab(x, z, w, l, c, h=H2, **k): return box("b", [x, (H1-.2+h)/2, z], [w, h-H1+.2, l], c, **k)
    # the picture, seen from above (-z is its top)
    pic = []
    pic += [grp("sun", [disc(-9.5, -9.5, 3.3, SUN)]+[box(f"ray{i}", [-9.5+5.0*math.cos(a), 2.05, -9.5+5.0*math.sin(a)], [1.9, .5, .7], SUN, rotate=[0, -math.degrees(a), 0], round=.3)
                                                     for i, a in enumerate(np.arange(8)*math.pi/4)])]
    pic += [grp("cloud", [disc(8.2, -11, 2.0, CLOUD), disc(10.8, -12, 2.6, CLOUD), disc(13.3, -10.8, 1.9, CLOUD), slab(10.8, -10.3, 5.6, 2.4, CLOUD)])]
    pic += [grp("cloud2", [disc(9.6, -5.2, 1.3, CLOUD), disc(11.4, -5.7, 1.7, CLOUD), disc(13.2, -5.0, 1.2, CLOUD)])]
    pic += [grp("hills", [disc(-11, 5, 9.5, HILL, H2-.12), disc(10, 6, 11, "#4cac52", H2-.2), box("keep", [0, 2, -2.5], [34, 3, 9], HILL, mode="intersect")])]
    house = [slab(-6, 6.2, 9.4, 7.6, WALL),
             ext_top("roof", [(-12, 2.8), (0, 2.8), (-6, -3.2)], H1-.2, H2+.12, ROOF),
             slab(-6, 7.8, 2.6, 4.4, DOOR, H2+.15), slab(-9.1, 5.0, 2.2, 2.2, WIN, H2+.15), slab(-2.9, 5.0, 2.2, 2.2, WIN, H2+.15),
             slab(-3.6, -.4, 1.6, 3.0, ROOF)]
    pic += [grp("house", house, at=[-4.4, 0, 0])]
    pic += [grp("tree", [slab(12.3, 11, 1.8, 5, TRUNK), disc(12.3, 6.6, 3.1, LEAF, H2+.08), disc(10.3, 8.2, 2.1, LEAF, H2+.08), disc(14.3, 8.2, 2.1, LEAF, H2+.08),
                         disc(11.6, 5.8, .75, "#e8403a", H2+.2), disc(14.0, 7.6, .75, "#e8403a", H2+.2), disc(10.2, 8.6, .75, "#e8403a", H2+.2)])]
    pic += [grp(f"flower{i}", [disc(x+1.0*math.cos(a), z+1.0*math.sin(a), .75, c, H2) for a in np.arange(5)*2*math.pi/5]+[disc(x, z, .7, SUN, H2+.15)])
            for i, (x, z, c) in enumerate(((-4, 13.6, "#ff7fb0"), (3.2, 12.6, "#ffffff"), (8, 14, "#ff7fb0"), (4.5, 6.5, "#ffffff")))]
    pic += [grp("path", [box("p0", [-10.4, 2.0, 11.5], [2.6, .5, 3.6], "#e8cf96"), box("p1", [-9.2, 2.0, 14.4], [2.8, .5, 3.8], "#e8cf96", rotate=[0, 35, 0])])]
    pieces = []
    for key in edges:
        base = SKY if key[1] == 0 else GRASS
        nm = f"piece{key[0]}{key[1]}"
        low = grp("low", outline(key, G, H0, 1.65, base))
        top = grp("top", outline(key, G+.14, 1.5, H1, base))
        art = grp("art", [grp("all", pic), grp("clip", outline(key, G+.19, H0, H2+1, base), mode="intersect")])
        pieces.append(grp(nm, [low, top, art]))
    board = [box("board", [0, .5, 0], [40, 1.0, 40], "#c79a62", round=.12),
             grp("edge", [box("frame", [0, 1.35, 0], [40, 1.1, 40], "#a87a45", round=.15), box("in", [0, 2, 0], [36.4, 4, 36.4], "#a87a45", mode="sub")]) if False else
             box("shadow_line", [0, 1.0, 0], [37, .5, 37], "#8a6238", mode="seam", blend=.35)]
    return ("Jigsaw puzzle: four bevelled pieces with true necked knobs and matching sockets and open seams between them, on a board, "
            "with one raised picture running across all four: sun, clouds, hills, a house with a path, an apple tree and flowers."), \
        tags("puzzle", {"Cardboard": "cardboard", "Plywood": "plywood"}), \
        [lay("Cardboard", board, .75), lay("Plywood", pieces, .55)]


def ext_top(n, pts, y0, y1, c):
    """A convex plate lying flat: pts (x, z), from y0 to y1."""
    xs, zs = [p[0] for p in pts], [p[1] for p in pts]
    mx, mz = sum(xs)/len(xs), sum(zs)/len(zs)
    kids = [box("slab", [(min(xs)+max(xs))/2, (y0+y1)/2, (min(zs)+max(zs))/2], [max(xs)-min(xs)+.4, y1-y0, max(zs)-min(zs)+.4], c)]
    for i, (a, b) in enumerate(zip(pts, pts[1:]+pts[:1])):
        nr = V(b[1]-a[1], 0, a[0]-b[0])
        if nr @ (V(mx, 0, mz)-V(a[0], 0, a[1])) > 0: nr = -nr
        kids.append(halfspace(f"e{i}", (a[0], (y0+y1)/2, a[1]), nr, c, 200))
    return grp(n, kids)


# ================================================================ crutch
@piece
def crutch():
    AL, AL2, AL3, BLU, BLU2, RUB, RUB2, HOLE = "#cfd5db", "#a9b1ba", "#8e969f", "#2f78c8", "#245f9f", "#3a3d44", "#2a2c31", "#3c4046"
    al, rub = [], []
    side = [(1.35, 34), (2.2, 40), (5.4, 58), (7.0, 72), (7.7, 90), (9.4, 126), (9.6, 129)]
    al.append(grp("shafts", [spl("tube", [(x, y, 0, 1.15) for x, y in side], AL),
                             cyl("socket", [9.55, 128.6, 0], 1.55, 3.6, AL2, round=.3)], mirror="x"))
    al += [cyl("leg", [0, 24, 0], 1.3, 36, AL2), cyl("leg_top", [0, 37, 0], 1.55, 10, AL)]
    # the clamp where the two meet
    al.append(grp("clamp", [box("block", [0, 34.5, 0], [6.4, 7.6, 3.6], AL2, round=.35),
                            box("split", [0, 34.5, 1.9], [.35, 8, .8], HOLE, mode="sub")]))
    def wingnut(n, x, y, z):
        return grp(n, [cyl("washer", [x, y, z], 1.25, .5, AL3, axis="z", round=.3), cyl("hub", [x, y, z+.7], .72, 1.3, AL, axis="z", round=.3),
                       grp("wing", [el("w", (1.45, .45, 0), (2.2, 1.5, .75), AL, rotate=[0, 0, 28])], at=[x, y, z+.9], mirror="x") if False else
                       el("w_r", (x+1.4, y+.45, z+.9), (2.3, 1.5, .8), AL, rotate=[0, 0, 28]), el("w_l", (x-1.4, y+.45, z+.9), (2.3, 1.5, .8), AL, rotate=[0, 0, -28])])
    al += [wingnut("wing_low", 0, 36, 2.1), wingnut("wing_low2", 0, 32.6, 2.1),
           cyl("bolt_back", [0, 36, -2.2], .8, 1.0, AL3, axis="z", round=.4), cyl("bolt_back2", [0, 32.6, -2.2], .8, 1.0, AL3, axis="z", round=.4)]
    # push-button holes and the sprung button
    for i, y in enumerate((11, 15, 19, 23, 27)):
        al.append(cyl(f"hole{i}", [0, y, 1.3], .55, .9, HOLE, axis="z", mode="sub"))
    al += [el("button", (0, 19, 1.25), (1.0, 1.0, 1.1), AL), cyl("ferrule", [0, 7.4, 0], 1.65, 2.2, AL3, round=.3)]
    # grip bar with bolts, wing nut outside
    al += [rod("grip_axle", (-9.2, 88, 0), (9.2, 88, 0), .65, AL3),
           cyl("grip_bolt", [-9.1, 88, 0], 1.0, 1.1, AL3, axis="x", round=.4),
           grp("grip_nut", [wingnut("n", 0, 0, 0)], at=[9.0, 88, 0], rotate=[0, 90, 0])]
    al.append(grp("top_bolts", [cyl("b", [9.55, 128.6, 1.6], .7, .6, AL3, axis="z", round=.4)], mirror="x"))
    rub += [cyl("grip", [0, 88, 0], 2.15, 13.4, BLU, axis="x", round=.15)]
    rub += [grp("ridges", [cyl("r", [0, 88, 0], 2.4, .9, BLU2, axis="x", round=.45)], repeat=lin(5, 1, 1, 2.5, 0, 0)),
            grp("ends", [cyl("e", [6.8, 88, 0], 2.6, 1.3, BLU2, axis="x", round=.4)], mirror="x")]
    # the padded underarm rest, dipped in the middle
    pad = [(-12, 134.4), (-9, 133.6), (-5, 132.3), (0, 131.8), (5, 132.3), (9, 133.6), (12, 134.4)]
    rub += [spl("pad", [(x, y, 0, r) for (x, y), r in zip(pad, (2.3, 2.9, 3.0, 2.9, 3.0, 2.9, 2.3))], BLU),
            spl("seam_front", [(x, y-.3, 2.55, .5) for x, y in pad[1:-1]], BLU2),
            grp("cups", [cyl("c", [9.5, 130.6, 0], 2.0, 2.6, BLU2, round=.35)], mirror="x")]
    # ribbed foot
    rub += [lathe_y("foot", [(2.9, 0), (3.2, .5), (2.7, 2.2), (2.0, 4.6), (1.8, 7.2), (1.55, 7.8)], RUB),
            grp("ribs", [torus("t0", (0, 1.0, 0), 2.95, .32, RUB2), torus("t1", (0, 2.6, 0), 2.45, .3, RUB2), torus("t2", (0, 4.2, 0), 2.05, .3, RUB2), torus("t3", (0, 5.8, 0), 1.85, .28, RUB2)])]
    return ("Underarm crutch: two aluminium shafts with true bends meeting in a bolted clamp with wing nuts over one lower tube with push-button holes and sprung pin, "
            "a dipped blue padded arm rest on sockets, a ridged blue hand grip on a through bolt with wing nut, and a ribbed flared rubber foot."), \
        tags("crutch", {"Aluminium": "aluminium", "Rubber": "rubber"}, hollow=("Aluminium",)), \
        [lay("Aluminium", al, .35, .45), lay("Rubber", rub, .75)]


# ================================================================ thumbtack
@piece
def thumbtack():
    RED, RED2, SV, SV2 = "#e0352f", "#b8231f", "#d6dade", "#a5abb3"
    plastic = [lathe_y("body", [(.30, 1.0), (.50, 1.04), (.52, 1.14), (.47, 1.26), (.34, 1.37), (.27, 1.48), (.255, 1.66), (.30, 1.90), (.36, 2.0)], RED),
               lathe_y("cap", [(.36, 1.98), (.46, 2.03), (.47, 2.12), (.46, 2.23), (.40, 2.29), (0, 2.31)], RED),
               torus("foot_line", (0, 1.07, 0), .50, .045, RED2)]
    steel = [lathe_y("point", [(0, 0), (.035, .14), (.062, .30), (.065, 1.1)], SV),
             lathe_y("ferrule", [(.09, .93), (.13, .97), (.13, 1.04)], SV2)]
    return ("Pushpin at true size: a sharp steel point with a small collar under a red plastic grip, flared foot, pinched waist and flat cap."), \
        tags("thumbtack", {"Plastic": "plastic", "Steel": "steel"}), \
        [lay("Plastic", plastic, .25), lay("Steel", steel, .25, .7)]


def write(n):
    about, t, layers = OUT[n]()
    d = ROOT/DIRS[n]/"candidates"
    c = CAND[n]
    (d/f"{c}.json").write_text(json.dumps({"about": about, "tags": t, "layers": layers}, indent=1), encoding="utf-8")
    txt = json.dumps(layers)
    print(n, c, txt.count('"brush"')+txt.count('"points"'))

if __name__ == "__main__":
    for n in sys.argv[1:] or OUT: write(n)
