"""Sheet 3 rows 3-4: castles, towers, places of worship, an army tent. Front +z, metres, true size (the doll palace is a toy)."""
import pathlib, sys, math
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1]), str(pathlib.Path(__file__).resolve().parent)]
import grow_kit
_run, grow_kit.run = grow_kit.run, lambda *a, **k: None   # gr_03a ends in run(); only its helpers are wanted
from gr_03a import H, turned, walls, face, quad, gable, hip, rail, steps, WHITE, GLASS
grow_kit.run = _run; grow_kit.OUT.clear()
from grow_kit import *

GOLD, IRON, OAK = "#d3ad4e", "#4a4a4e", "#7a5232"


def near(shapes, cell, **k):
    """The same shapes in groups by where they are, so the renderer can pass over the far ones."""
    cells = {}
    for q in shapes: cells.setdefault(tuple(math.floor(v/cell) for v in q.get("at") or q.get("from")), []).append(q)
    return [v[0] if len(v) == 1 and not k else grp("near", v, **k) for v in cells.values()]


def _done(s, about, dz=0, **tags):
    def cuts(g):
        kids = g.get("children", [])
        i = next((i for i in range(len(kids), 0, -1) if kids[i-1].get("mode") != "sub"), 0)
        if len(kids)-i > 6: g["children"] = kids[:i]+near([{x: y for x, y in q.items() if x != "mode"} for q in kids[i:]], 4, mode="sub")
        for q in kids[:i]: cuts(q)
    for name, (m, kw, sh) in s.L.items():
        for q in sh: cuts(q)
        if dz:
            for q in sh:
                for key in ("at", "from", "to"):
                    if key in q or (key == "at" and "from" not in q): v = q.get(key, [0, 0, 0]); q[key] = P(v[0], v[1], v[2]+dz)
        if len(sh) > 8 and not any(q.get("mode") for q in sh): sh[:] = near(sh, 4)
    for q in s.parts.values():
        if dz and "pivot" in q: q["pivot"] = P(q["pivot"][0], q["pivot"][1], q["pivot"][2]+dz)
    return _plain(s, about, **tags)


_plain, H.done = H.done, _done


def world(x, z, ry, lx, ly, lz):
    return [x+lx*cs(ry)+lz*sn(ry), ly, z-lx*sn(ry)+lz*cs(ry)]


def arched(a, w, sp, bottom, z0, z1, c, pointed=False):
    """Children filling an arched outline of half width a, springing at sp. Pointed: a square on its corner, tangent to the round."""
    out = [bx("low", -a, a, bottom, sp, z0, z1, c), cyl("round", [0, sp, (z0+z1)/2], a, z1-z0, c, axis="z")]
    if pointed: out.append(box("point", P(0, sp+a*.7071, (z0+z1)/2), P(a, a, z1-z0-.004), c, rotate=[0, 0, 45]))
    return out


def slab(n, a, b, t, l0, l1, c, **k):
    """Thin plate from point a to b in (x, y), t thick on its upper side, l0 to l1 along z: one box, no cutters."""
    du, dv = b[0]-a[0], b[1]-a[1]; l = math.hypot(du, dv)
    nu, nv = -dv/l, du/l
    if nv < 0: nu, nv = -nu, -nv
    ang = math.degrees(math.atan2(dv, du))
    return box(n, P((a[0]+b[0])/2+nu*t/2, (a[1]+b[1])/2+nv*t/2, (l0+l1)/2), P(l, t, l1-l0), c, rotate=[0, 0, round((ang+90) % 180-90, 3)], **k)


def tri(n, hw, y0, y1, z0, z1, c, x=0, **k):
    """Gable triangle: the prism brush, no cutters."""
    return S("prism", n, P(x, (y0+y1)/2, (z0+z1)/2), P(2*hw, y1-y0, z1-z0), c, **k)


def gable(h, x, z, L, D, e, Hh, axis, roof, wall=None, ov=.45, vo=.35, tv=.16, n=5, mat="stone", rl="Stone_roof", barge=WHITE):
    """gr_03a's gable roof with box courses, which build far faster."""
    ry = 90 if axis == "x" else 0; s = Hh/D; U = D+ov
    line = lambda u: Hh-u*s
    kids = [slab("course", (sd*(U*k/n-.02), line(U*k/n-.02)), (sd*U*(k+1)/n, line(U*(k+1)/n)+.05), tv, -L/2-vo-.004*k, L/2+vo+.004*k, roof[k % 2]) for sd in (1, -1) for k in range(n)]
    kids.append(rod("ridge", (0, Hh+tv, -L/2-vo-.03), (0, Hh+tv, L/2+vo+.03), max(.12, tv*.7), roof[1]))
    h.put(rl, mat, turned("roof", kids, x, e, z, ry))
    if barge:
        h.put("Wood_trim", "lumber", turned("barge", [slab("board", (0, Hh-.08), (sd*U, line(U)-.08), tv+.08, w-.07, w+.07, barge) for sd in (1, -1) for w in (-L/2-vo, L/2+vo)], x, e, z, ry))
    if wall:
        g = grp("gable", [tri("tri", D, -.03, Hh+.02, -L/2, L/2, wall[2])])
        h.put(wall[0], wall[1], turned("gable", [g], x, e, z, ry))


def arch(h, into, x, z, ry, y, w, hh, rc=("#c9bfae", "#b5ab9b"), pane=GLASS, pointed=False, b=.25, n=7, deep=.8, r=.3, t=.09,
         fc=WHITE, sill=True, proud=.08, trim="Stone_trim", tm="stone", frame="Wood_frame", fm="lumber", glass=("Glass", "glass"), bars=True, rim=True):
    """Arched opening: hole in every (group, colour) of `into`, ring of voussoirs, jambs, sill, set-back frame and pane."""
    sp = hh-(.7071*w if pointed else w/2)
    for g, c in into:
        g["children"].append(turned("cut", [grp("hole", arched(w/2, w, sp, 0, -deep, .5, c, pointed))], x, y, z, ry, mode="sub"))
    st = []
    if pointed:
        R_ = w/2+b/2-.02; q = R_*cs(45), sp+R_*sn(45); top = sp+R_*1.4142
        for side in (1, -1):
            for k in range(2):
                a = 45*(k+.5)/2
                st.append(box("stone", P(side*R_*cs(a), sp+R_*sn(a), proud/2-.1+.008*k), P(b, R_*math.pi/8*1.05, .2+proud), rc[k % 2], rotate=[0, 0, round(side*a, 2)]))
            st.append(box("stone", P(side*q[0]/2, (q[1]+top)/2, proud/2-.09+.004*side), P(math.hypot(q[0], top-q[1])+b*.3, b, .2+proud), rc[side > 0], rotate=[0, 0, -45*side]))
    else:
        R_ = w/2+b/2-.02
        for k in range(n):
            a = 180*(k+.5)/n
            st.append(box("stone", P(R_*cs(a), sp+R_*sn(a), proud/2-.1+.008*(k % 2)), P(b, R_*math.pi/n*1.02, .2+proud), rc[k % 2], rotate=[0, 0, round(a, 2)]))
    st += [bx("jamb", s*w/2-(b if s < 0 else .02), s*w/2+(b if s > 0 else .02), 0, sp+.02, -.2, proud-.01, rc[0]) for s in (1, -1)]
    if sill: st.append(bx("sill", -w/2-b-.06, w/2+b+.06, -b*.7, .02, -.2, proud+.1, rc[1], round=.1))
    h.put(trim, tm, turned("surround", st, x, y, z, ry))
    if pane:
        h.put(*glass, turned("pane", [grp("pane", arched(w/2+.02, w, sp, 0, -r-.08, -r, pane, pointed))], x, y, z, ry))
        fr = [grp("rim", [grp("o", arched(w/2+.03, w, sp, -.02, -r-.03, -r+.07, fc, pointed)), grp("i", arched(w/2-t, w, sp, t, -r-.5, -r+.5, fc, pointed), mode="sub")])] if rim else []
        if bars: fr += [bx("mullion", -t*.4, t*.4, t*.5, hh-t*.6, -r-.02, -r+.05, fc), bx("transom", -w/2+t*.5, w/2-t*.5, sp-t*.4, sp+t*.4, -r-.02, -r+.045, fc)]
        if fr: h.put(frame, fm, turned("frame", fr, x, y, z, ry))


def rect(h, into, x, z, ry, y, w, hh, rc, pane="#3f4c57", deep=.8):
    """Plain recessed window: hole, set-back pane, stone lintel and sill."""
    for g, c in into: g["children"].append(turned("cut", [bx("hole", -w/2, w/2, 0, hh, -deep, .5, c)], x, y, z, ry, mode="sub"))
    h.put("Glass", "glass", turned("pane", [bx("pane", -w/2-.02, w/2+.02, -.02, hh+.02, -.36, -.3, pane)], x, y, z, ry))
    h.put("Stone_trim", "stone", turned("trim", [bx("lintel", -w/2-.16, w/2+.16, hh-.01, hh+.24, -.15, .09, rc[0]), bx("sill", -w/2-.14, w/2+.14, -.17, .01, -.15, .14, rc[1])], x, y, z, ry))


def door(h, into, x, z, ry, y, w, hh, name="door", c=OAK, pointed=False, r=.25, mat="lumber", **k):
    """Arched plank door in a stone arch, hinged at its left, with iron straps and a ring."""
    arch(h, into, x, z, ry, y, w, hh, pane=None, pointed=pointed, sill=False, **k)
    sp = hh-(.7071*w if pointed else w/2); a = w/2-.01; t = max(.05, w*.05)
    leaf = [grp("boards", arched(a, w, sp, .02, -r-.09, -r, c, pointed))]
    leaf += [bx("groove", i*w/5-t*.2, i*w/5+t*.2, -.1, hh+.1, -r-.02, -r+.2, c, mode="sub") for i in (-1.5, -.5, .5, 1.5)]
    h.put(f"Wood_{name}", mat, turned("leaf", [grp("leaf", leaf)], x, y, z, ry))
    iron = [bx("strap", -a+t, a*.55, q-t/2, q+t/2, -r-.01, -r+t*.6, IRON) for q in (sp*.2, sp*.82)]
    iron.append(torus("pull", [a*.62, min(sp*.5, 1.1), -r+t*.5], t*2, t*.6, IRON, axis="z"))
    h.put(f"Iron_{name}", "iron", turned("iron", iron, x, y, z, ry))
    h.parts[name] = part([f"Wood_{name}", f"Iron_{name}"], "hinge", world(x, z, ry, -w/2, y, -r), [0, 1, 0])


def pyramid(n, x, z, A, y0, y1, c, top=.05, B=None, **k):
    """Square frustum as one tapered box."""
    B = A if B is None else B
    return box(n, P(x, (y0+y1)/2, z), P(2*A, y1-y0, 2*B), c, cone=round(1-max(top, .02)/A, 4), **k)


def pyroof(h, x, z, A, y0, y1, cols, layer="Stone_roof", mat="stone", courses=5, lip=.1):
    """Square pyramid roof in visible courses: each course stands a little proud at its foot."""
    hh = (y1-y0)/courses
    for k in range(courses):
        a0, a1 = A*(1-k/courses), A*(1-(k+1)/courses)
        h.put(layer, mat, pyramid("course", x, z, a0+lip, y0+hh*k, y0+hh*(k+1)+.03, cols[k % 2], top=max(a1, .04)))


def parapet(h, x0, x1, z0, z1, y, c, layer="Stone", mat="stone", t=.5, wall=.9, mw=.9, mh=.8, gap=.8, floor=True):
    """Low wall round a rectangle with merlons."""
    h.put(layer, mat, grp("parapet", [bx("o", x0, x1, y, y+wall, z0, z1, c), bx("i", x0+t, x1-t, y-.2 if not floor else y+.15, y+wall+.2, z0+t, z1-t, c, mode="sub")]))
    for a0, a1, fixed, along in ((x0, x1, z1-t/2, "x"), (x0, x1, z0+t/2, "x"), (z0, z1, x0+t/2, "z"), (z0, z1, x1-t/2, "z")):
        n = max(2, int((a1-a0+gap)/(mw+gap))); step = (a1-a0-mw)/(n-1)
        for i in range(n):
            if along == "z" and i in (0, n-1): continue
            u = a0+mw/2+step*i
            h.put(layer, mat, box("merlon", P(u if along == "x" else fixed, y+wall+mh/2-.03, fixed if along == "x" else u), P(mw if along == "x" else t+.04, mh, t+.04 if along == "x" else mw), c))


def finial(h, x, y, z, s, kind="ball", layer="Brass", mat="brass", c=GOLD):
    sh = [rod("pole", (x, y-s*.2, z), (x, y+s*1.4, z), s*.09, c), ball("knob", [x, y+s*.35, z], s*.55, c), ball("knob2", [x, y+s*.85, z], s*.32, c)]
    if kind == "cross": sh += [bx("up", x-s*.11, x+s*.11, y+s*1.3, y+s*2.6, z-s*.11, z+s*.11, c), bx("arm", x-s*.5, x+s*.5, y+s*1.95, y+s*2.17, z-s*.1, z+s*.1, c)]
    if kind == "crescent": sh.append(grp("moon", [cyl("disc", [0, 0, 0], s*.55, s*.18, c, axis="z"), cyl("bite", [0, s*.25, 0], s*.46, s, c, axis="z", mode="sub")], at=P(x, y+s*1.9, z)))
    h.put(layer, mat, *sh)


def pennant(h, x, y, z, s, c):
    h.put("Iron", "iron", rod("mast", (x, y-.2, z), (x, y+s*2, z), s*.09, IRON), ball("tip", [x, y+s*2, z], s*.3, GOLD))
    h.put("Cloth_flag", "cloth", grp("flag", [quad("f", [(0, -s*.35), (s*1.5, 0), (0, s*.35)], -s*.09, s*.09, c)], at=P(x, y+s*1.55, z)))


def spire_cone(h, mat, x, y, z, r, hh, cols):
    """Overhanging eaves disc and a straight cone (lathe profiles come out bulging)."""
    h.put(*mat, cyl("eaves", [x, y+.1, z], r, .3, cols[1]), lathe("cone", [x, y+.2, z], [[r*.93, 0], [max(.12, r*.06), hh]], cols[0]))


def tower(h, x, z, r, y0, y1, c, roof, hc, wins=(), levels=(), mat=("Stone", "stone"), base=True, rmat=("Stone_roof", "stone"),
          rc=("#cfc3ad", "#bdb09a"), flag=None, ww=.8, wh=1.8, pointed=False, pane=GLASS, band=True, glass=("Glass", "glass"), cap=True):
    """Round turret: battered foot or corbelled bartizan, windows by angle, corbelled head, bell-cast cone roof."""
    top = [[r, y1-r*.55], [r*1.16, y1-r*.2], [r*1.16, y1+.3]]
    if base: prof = [[r*1.13, y0], [r*1.13, y0+r*.35], [r, y0+r*.65], *top]
    else: prof = [[r*.15, y0], [r*.55, y0+r*.55], [r*.6, y0+r*.75], [r, y0+r*1.25], *top]
    g = grp("tower", [lathe("shaft", [x, 0, z], prof, c)])
    h.put(*mat, g)
    for ly in levels:
        for a in wins:
            rr = r-(ww/2+.15)**2/(2*r)*.7
            arch(h, [(g, c)], x+rr*sn(a), z+rr*cs(a), a, ly, ww, wh, rc=rc, b=.22, n=5, deep=.6, r=.22, t=.1, pointed=pointed, pane=pane, bars=False, glass=glass)
    if band: h.put("Stone_trim", "stone", ring("band", y1-r*.75, y1-r*.55, r*1.1, r*.8, rc[0], at=[x, 0, z]))
    if not cap: return g
    y = y1+.3
    spire_cone(h, rmat, x, y, z, r*1.34, hc, roof)
    for f in (.3, .6): h.put(*rmat, cyl("course", [x, y+.2+hc*f, z], r*1.246*(1-.94*f)+.08, .2, roof[1]))
    if flag: pennant(h, x, y+hc-.1, z, max(.7, r*.4), flag)
    else: finial(h, x, y+hc-.1, z, r*.3)
    return g


# ---------------- castles ----------------

@piece("fairy_tale_castle")
def fairy_tale_castle():
    # storybook castle 30 x 27 m, main tower 40 m
    C, C2, ROOF = "#d8ccb8", "#e6d9c6", ("#56748f", "#6d8ba3")
    ST = ("#c2b6a2", "#ab9f8d")
    h = H()
    for x, z, hh, cone, a, fl in ((-13, 10, 11, 6, (0, -90), "#c2473c"), (13, 10, 11, 6, (0, 90), "#d9a93a"), (-13, -10, 14, 7, (180, -90), None), (13, -10, 14, 7, (180, 90), "#3f8ea0")):
        tower(h, x, z, 2.7, 0, hh, C, ROOF, cone, wins=a, levels=(4, 8), rc=ST, flag=fl)
    for x0, x1, z0, z1 in ((-12, -3.8, 9.4, 10.6), (3.8, 12, 9.4, 10.6), (-12, 12, -10.6, -9.4), (-13.6, -12.4, -9, 9), (12.4, 13.6, -9, 9)):
        h.put("Stone", "stone", bx("curtain", x0, x1, 0, 6.6, z0, z1, C), bx("plinth", x0-.25, x1+.25, 0, .9, z0-.25, z1+.25, ST[1]), bx("walk", x0-.15, x1+.15, 6.4, 6.9, z0-.15, z1+.15, ST[0]))
        along = x1-x0 > z1-z0; n = int(((x1-x0) if along else (z1-z0))/1.9)
        for i in range(n):
            u = (x0 if along else z0)+((x1-x0) if along else (z1-z0))*(i+.5)/n
            h.put("Stone", "stone", box("merlon", P(u if along else (x0+x1)/2, 7.3, (z0+z1)/2 if along else u), P(1.0 if along else .7, .9, .7 if along else 1.0), C))
    h.put("Stone_court", "stone", bx("court", -12.6, 12.6, 0, .35, -9.8, 9.8, "#a89e8c"))
    # gatehouse with two slim turrets
    G = walls(h, "Stone", "stone", -4, 4, 8, 12, 0, 9.5, C2, t=.8)
    door(h, [(G["g"], C2)], 0, 12, 0, 0, 3.4, 5.0, name="gate", b=.55, n=9, deep=1.2, r=.45, rc=ST, proud=.2)
    for x in (-2.2, 2.2): arch(h, [(G["g"], C2)], x, 12, 0, 6.3, .9, 1.9, rc=ST, deep=1.2)
    for f, u in (("l", 10), ("r", 10), ("b", -2), ("b", 2)): arch(h, [(G["g"], C2)], *face(G, f, u), 6.3, .9, 1.9, rc=ST, deep=1.2)
    parapet(h, -4.25, 4.25, 7.75, 12.25, 9.3, C2, wall=.8, mw=1.0, mh=.9)
    for x in (-4, 4): tower(h, x, 12, 1.3, 7.2, 12.5, C2, ROOF, 4.6, wins=(0,), levels=(10.2,), base=False, rc=ST, ww=.55, wh=1.3)
    h.put("Wood_bridge", "oak", quad("ramp", [(12.0, 0), (16.0, 0), (16.0, .12), (12.0, .5)], -1.9, 1.9, OAK, rotate=[0, -90, 0]))
    # great hall
    K = walls(h, "Stone", "stone", -9, 2, -7.5, 0, 0, 14, C2, t=.8)
    for y in (8.4, 11.2):
        for x in (-7.3, -5.0, -2.0, .3): arch(h, [(K["g"], C2)], x, 0, 0, y, 1.0, 2.0, rc=ST, deep=1.2)
        for x in (-6.5, -3.5, -.5): arch(h, [(K["g"], C2)], x, -7.5, 180, y, 1.0, 2.0, rc=ST, deep=1.2)
        for z in (-5.3, -2.2): arch(h, [(K["g"], C2)], -9, z, -90, y, 1.0, 2.0, rc=ST, deep=1.2)
    h.put("Stone_trim", "stone", bx("string", -9.2, 2.2, 7.6, 8.0, -7.7, .2, ST[0]))
    gable(h, -3.5, -3.75, 11, 3.75, 14, 5.6, "x", ROOF, ("Stone", "stone", C2), tv=.4, ov=.6, vo=.35, n=4, barge=None)
    for x in (-6.2, -1.0):
        D = walls(h, "Stone", "stone", x-.9, x+.9, -1.9, -.2, 14.5, 16.9, C2, t=.35)
        arch(h, [(D["g"], C2)], x, -.2, 0, 14.9, .8, 1.6, rc=ST, b=.18, n=5, sill=False)
        h.put("Stone_roof", "stone", pyramid("dormer_roof", x, -1.05, 1.15, 16.85, 19.4, ROOF[0]))
        finial(h, x, 19.3, -1.05, .5)
    for x in (-9, 2): tower(h, x, 0, 1.35, 11, 18.5, C, ROOF, 5.5, wins=(0,), levels=(15.5,), base=False, rc=ST, ww=.6, wh=1.4)
    # great tower, gallery, upper turret
    tower(h, 6.2, -4.5, 3.2, 0, 24, C2, ROOF, 0, wins=(0, 90, 180), levels=(9, 14.5, 19.5), rc=ST, ww=.9, wh=2.0, cap=False)
    h.put("Stone", "stone", lathe("deck", [6.2, 0, -4.5], [[3.7, 24.2], [3.9, 24.6], [3.9, 24.9]], ST[0]))
    for i in range(16):
        a = i*22.5
        h.put("Stone", "stone", box("merlon", P(6.2+3.6*sn(a), 25.35, -4.5+3.6*cs(a)), P(.85, 1.0, .55), C2, rotate=[0, a, 0]))
    g = grp("upper", [lathe("shaft", [6.2, 0, -4.5], [[2.2, 24.8], [2.2, 30.4], [2.6, 31.2], [2.6, 31.8]], C2)])
    h.put("Stone", "stone", g)
    for a in (0, 90, 180, 270): arch(h, [(g, C2)], 6.2+2.12*sn(a), -4.5+2.12*cs(a), a, 27, .7, 1.8, rc=ST, b=.22, n=5, bars=False)
    spire_cone(h, ("Stone_roof", "stone"), 6.2, 31.7, -4.5, 3.0, 8.0, ROOF)
    pennant(h, 6.2, 39.7, -4.5, 1.1, "#c2473c")
    tower(h, 8.9, -2.8, .95, 21.5, 28.5, C, ROOF, 4.5, wins=(45,), levels=(25.8,), base=False, rc=ST, ww=.45, wh=1.1)
    return h.done("Storybook castle 32 m: four corner towers, battlemented walls, gatehouse with arched gate, great hall and a tall turreted tower", dz=-1.6)


@piece("doll_palace")
def doll_palace():
    # toy palace 0.86 m wide, 1.0 m tall; built 35 times large, then shrunk
    PK, CR, ROOF, GD = "#eec3c2", "#f7eedf", ("#8fb0cf", "#a6c3dc"), GOLD
    RC = (CR, "#e9dcc6")
    h = H()
    for k in range(3): h.put("Plastic_base", "plastic", bx("step", -3.6+k*.4, 3.6-k*.4, 0, 1.05-.35*k, 3.5, 5.0+(2-k)*.0+k*.7, CR, round=.05))
    h.put("Plastic_base", "plastic", bx("base", -13.5, 13.5, 0, 1.05, -4.6, 4.2, CR, round=.08))
    M = walls(h, "Plastic", "plastic", -6, 6, -3.5, 3.5, 1.0, 13, PK, t=.6)
    into = [(M["g"], PK)]
    kw = dict(rc=RC, trim="Plastic_trim", tm="plastic", frame="Plastic_frame", fm="plastic", glass=("Plastic_glass", "plastic"), fc=CR, t=.18, b=.38, rim=False, n=3)
    door(h, into, 0, 3.5, 0, 1.0, 3.0, 4.6, name="door", c="#b9786a", mat="plastic", b=.55, n=9, rc=(GD, "#e3c46c"), trim="Plastic_gold", tm="plastic", proud=.2)
    for x in (-4.2, 4.2): arch(h, into, x, 3.5, 0, 2.0, 1.7, 3.0, pane="#7b93b0", **kw)
    for x in (-4.2, -1.45, 1.45, 4.2): arch(h, into, x, 3.5, 0, 6.6, 1.7, 2.8, pane="#7b93b0", **kw)
    for x in (-3.2, 0, 3.2): arch(h, into, x, 3.5, 0, 10.2, 1.3, 2.2, pane="#7b93b0", **kw)
    for y, hh in ((2.0, 3.0), (6.6, 2.8), (10.2, 2.2)):
        for x in (-3.6, 0, 3.6): arch(h, into, x, -3.5, 180, y, 1.6, hh, pane="#7b93b0", **{**kw, "bars": False, "sill": False})
    for y in (6.0, 9.7, 13.0): h.put("Plastic_trim", "plastic", bx("cornice", -6.35, 6.35, y-.28, y+.18, -3.85, 3.85, CR, round=.15))
    h.put("Plastic_trim", "plastic", bx("balcony", -2.6, 2.6, 5.75, 6.15, 3.4, 4.7, CR, round=.15), bx("rail", -2.6, 2.6, 7.15, 7.45, 4.35, 4.65, CR, round=.3))
    for i in range(9): h.put("Plastic_trim", "plastic", cyl("baluster", [-2.35+i*.587, 6.65, 4.5], .17, 1.1, CR))
    hip(h, 0, 0, 6, 3.5, 13.1, 4.4, ROOF, n=4, mat="plastic", rl="Plastic_roof", ov=.5)
    g = grp("gablet", [tri("front", 2.6, 13.0, 16.4, 2.4, 3.55, PK)])
    h.put("Plastic", "plastic", g)
    for s in (1, -1): h.put("Plastic_roof", "plastic", slab("verge", (s*3.0, 12.9), (0, 16.8), .42, 2.3, 3.95+.004*s, ROOF[0]))
    h.put("Plastic_gold", "plastic", torus("rose", [0, 14.4, 3.56], .72, .18, GD, axis="z"), ball("gem", [0, 14.4, 3.55], [.9, .9, .35], "#e48aa0"))
    finial(h, 0, 17.1, 3.1, .9, layer="Plastic_gold", mat="plastic")
    for s in (1, -1):
        W = walls(h, "Plastic", "plastic", min(s*6, s*11.5)-.1, max(s*6, s*11.5)+.1, -2.6, 2.6, 1.0, 9, CR, t=.6)
        for y in (2.0, 5.8):
            for u in (7.6, 10.0):
                arch(h, [(W["g"], CR)], s*u, 2.6, 0, y, 1.3, 2.4, pane="#7b93b0", **{**kw, "rc": (PK, "#e3b0b0")})
                arch(h, [(W["g"], CR)], s*u, -2.6, 180, y, 1.3, 2.4, pane="#7b93b0", **{**kw, "rc": (PK, "#e3b0b0"), "bars": False, "sill": False})
        h.put("Plastic_trim", "plastic", bx("cornice", min(s*6, s*11.8), max(s*6, s*11.8), 5.0, 5.4, -2.9, 2.9, PK, round=.15))
        gable(h, s*8.75, 0, 5.5, 2.6, 9, 2.9, "x", ROOF, ("Plastic", "plastic", CR), tv=.4, ov=.5, vo=.1, n=3, mat="plastic", rl="Plastic_roof", barge=None)
        opt = dict(mat=("Plastic", "plastic"), rmat=("Plastic_roof", "plastic"), rc=RC, glass=("Plastic_glass", "plastic"), pane="#7b93b0")
        tower(h, s*12.3, 0, 2.0, 1.0, 13, CR, ROOF, 7.0, wins=(0, s*90), levels=(3.0, 8.0), flag="#e06f8b", ww=.9, wh=2.0, **opt)
        tower(h, s*6, 3.5, 1.25, 7.5, 16.5, PK, ROOF, 5.6, wins=(0,), levels=(13.4,), base=False, ww=.6, wh=1.5, **opt)
        tower(h, s*4.0, -2.2, 1.15, 13, 21, CR, ROOF, 5.0, wins=(0,), levels=(18.3,), base=False, ww=.6, wh=1.4, **opt)
    opt = dict(mat=("Plastic", "plastic"), rmat=("Plastic_roof", "plastic"), rc=RC, glass=("Plastic_glass", "plastic"), pane="#7b93b0")
    tower(h, 0, -1.0, 2.5, 13, 23.5, PK, ROOF, 0, wins=(0, 180), levels=(18.5,), base=False, ww=.9, wh=2.2, cap=False, **opt)
    h.put("Plastic_trim", "plastic", lathe("deck", [0, 0, -1], [[2.9, 23.6], [3.15, 24.0], [3.15, 24.3]], CR))
    for i in range(12): h.put("Plastic_trim", "plastic", box("merlon", P(2.8*sn(i*30), 24.65, -1+2.8*cs(i*30)), P(.8, .9, .5), CR, rotate=[0, i*30, 0], round=.2))
    h.put("Plastic", "plastic", lathe("top", [0, 0, -1], [[1.8, 24.2], [1.8, 27.2], [2.15, 27.8], [2.15, 28.2]], PK))
    spire_cone(h, ("Plastic_gold", "plastic"), 0, 28.05, -1, 2.45, 6.3, (GD, "#e3c46c"))
    pennant(h, 0, 34.5, -1, 1.0, "#e06f8b")
    k = 1/35
    a, b, c = h.done("Toy palace 0.86 m wide: pink plastic palace with arched windows, balcony, door that opens, blue roofed turrets and a gold spire", depicts="castle")
    for l in b: l["shapes"] = up(l["shapes"], k); l["_tag"]["finish"] = ["painted"]
    for p in h.parts.values(): p["pivot"] = P(*[v*k for v in p["pivot"]])
    return a, b, c


@piece("ice_castle")
def ice_castle():
    # palace of ice 26 m wide, 34 m tall, pointed arches and needle spires
    I, I2, I3, ROOF, SN = "#aaddfa", "#c9ebfd", "#80c2ee", ("#62b2ea", "#92ccf4"), "#f4fafd"
    RC = ("#e2f4fd", "#c9e9f9")
    h = H()
    for r, y0, y1 in ((13.2, 0, .5), (12.2, .45, 1.0)):
        h.put("Snow", "snow", cyl("drift", [0, (y0+y1)/2, 0], r, y1-y0, SN, round=.3))
    for i in range(12): h.put("Snow", "snow", ball("mound", [12.3*sn(i*30+15), .45, 12.3*cs(i*30+15)], [4.2, 1.3, 4.2], SN, blend=.4))
    opt = dict(mat=("Ice", "ice"), rmat=("Ice_roof", "ice"), rc=RC, pane="#4d8ec4", glass=("Ice_window", "ice"), pointed=True)
    kw = dict(rc=RC, pointed=True, pane="#4d8ec4", trim="Ice_trim", tm="ice", frame="Ice_frame", fm="ice", glass=("Ice_window", "ice"), fc="#d5eefb", t=.22, b=.45)

    def spire(x, y, z, r, hh, c=ROOF[0]):
        spire_cone(h, ("Ice_roof", "ice"), x, y-.15, z, r*1.25, hh, (c, ROOF[1]))
        h.put("Ice_trim", "ice", ball("bead", [x, y+hh-.1, z], .55, SN))

    def block(x0, x1, z0, z1, y0, y1, c, rise):
        W = walls(h, "Ice", "ice", x0, x1, z0, z1, y0, y1, c, t=.7)
        h.put("Ice_trim", "ice", bx("cornice", x0-.35, x1+.35, y1-.25, y1+.3, z0-.35, z1+.35, I2))
        for x in (x0, x1):
            for z in (z0, z1):
                h.put("Ice", "ice", cyl("pier", [x, (y0+y1)/2+.4, z], .55, y1-y0+.8, I3))
                spire(x, y1+.75, z, .6, 3.6)
        return W

    A = block(-6.5, 6.5, -5.5, 5.5, .9, 11, I, 0)
    door(h, [(A["g"], I)], 0, 5.5, 0, .95, 3.4, 6.4, name="door", c="#5f9dcc", pointed=True, mat="ice", b=.7, n=10, rc=RC, proud=.3, trim="Ice_trim", tm="ice")
    for i, (u, f) in enumerate(((-4.3, "f"), (4.3, "f"), (-3.6, "b"), (3.6, "b"), (-1.9, "l"), (1.9, "l"), (-1.9, "r"), (1.9, "r"))):
        arch(h, [(A["g"], I)], *face(A, f, u), 3.0, 1.4, 5.0, deep=1.2, **kw)
    for f, us in (("f", (-4.3, 4.3)), ("b", (-3.6, 3.6)), ("l", (0,)), ("r", (0,))):
        for u in us:
            x, z, ry = face(A, f, u)
            h.put("Ice", "ice", turned("gablet", [tri("g", 1.5, 10.9, 14.4, -.55, .25, I2)], x, 0, z, ry))
    B = block(-4.3, 4.3, -3.8, 3.8, 10.8, 17.5, I2, 0)
    for f, u in (("f", -2), ("f", 2), ("b", -2), ("b", 2), ("l", 0), ("r", 0)):
        arch(h, [(B["g"], I2)], *face(B, f, u), 12.4, 1.1, 3.8, deep=1.2, **kw)
    h.put("Ice_roof", "ice", pyramid("roof", 0, 0, 4.4, 17.7, 23.5, ROOF[1], B=3.9))
    tower(h, 0, 0, 2.1, 17.5, 25, I, ROOF, 0, wins=(0, 90, 180, 270), levels=(20.8,), base=False, ww=.8, wh=2.4, cap=False, band=False, **opt)
    h.put("Ice_trim", "ice", ring("collar", 24.7, 25.6, 2.75, 1.4, I2))
    for i in range(8): spire(2.5*sn(i*45+22.5), 25.4, 2.5*cs(i*45+22.5), .36, 2.6)
    spire(0, 25.3, 0, 1.9, 10.5)
    for x, z, r, top, hc, fr in ((-10, 5.5, 1.5, 9.5, 6, 0), (10, 5.5, 1.5, 9.5, 6, 0), (-10, -5.5, 1.5, 11, 6.5, 180), (10, -5.5, 1.5, 11, 6.5, 180),
                                 (-6.8, 8.6, 1.25, 7.0, 4.8, 0), (6.8, 8.6, 1.25, 7.0, 4.8, 0), (-6.8, 0, 1.6, 17, 7.5, -90), (6.8, 0, 1.6, 17, 7.5, 90), (0, -6.6, 1.7, 19, 8, 180)):
        tower(h, x, z, r, .8, top, I, ROOF, 0, wins=(fr,), levels=(top-r*.55-3.4,), ww=.75, wh=2.2, cap=False, **opt)
        spire(x, top+.25, z, r*1.05, hc)
    for x, z in ((-8.4, 5.5), (8.4, 5.5), (-8.4, -5.5), (8.4, -5.5), (-6.8, 4.2), (6.8, 4.2), (-6.8, -3), (6.8, -3)):
        h.put("Ice", "ice", bx("link", x-1.5, x+1.5, .9, 6, z-.55, z+.55, I3), pyramid("cap", x, z, 1.5, 6, 8.4, ROOF[1], B=.6))
    for k in range(3): h.put("Ice_trim", "ice", bx("step", -3+k*.4, 3-k*.4, .4, 1.05-.02*k-.25*k+.0, 5.4, 9.0+k*1.0, "#d9effb", round=.1))
    return h.done("Ice castle 34 m: tiers of blue ice with pointed windows, many round towers with needle spires, on snow drifts")


@piece("dungeon_cell")
def dungeon_cell():
    # stone cell 4.4 x 4.4 x 3 m, open top
    MO, ST, IR = "#4c4b49", ("#77756f", "#6b6a66", "#84817a"), "#38383b"
    h = H()
    W = walls(h, "Stone", "stone", -2.15, 2.15, -2.15, 2.15, 0, 3.0, MO, t=.4, hollow=False)
    g = W["g"]["children"]
    g.append(bx("room", -1.75, 1.75, .12, 4, -1.75, 1.75, MO, mode="sub"))
    g.append(bx("core_top", -2.3, 2.3, 2.96, 4, -2.3, 2.3, MO, mode="sub"))
    for row in range(7):
        y0 = row*.43; y1 = y0+.405
        for side in range(4):
            n = 4; L = 4.4-.4
            cuts_ = [-2.2+L*i/n+((row+side) % 2)*.5 for i in range(1, n)]
            edges = [-2.2, *cuts_, 2.2-.4]
            for i, (a, b) in enumerate(zip(edges, edges[1:])):
                c = ST[(row*2+i+side) % 3]
                d = .012*((i+row) % 2)
                box_ = bx("block", a+.012, b-.012, y0, y1, 1.78-d, 2.2+d, c, round=.12)
                g.insert(1, turned("b", [box_], 0, 0, 0, side*90))
    into = [(W["g"], MO)]
    rc = ("#96938b", "#86837c")
    arch(h, into, 0, 2.21, 0, .06, 1.3, 2.3, rc=rc, pane=None, sill=False, b=.28, n=7, deep=.9, proud=.07)
    bars = [bx("stile", x-.04, x+.04, .08, hh, -.06, .02, IR) for x, hh in ((-.6, 1.72), (.6, 1.72))]
    bars += [rod("bar", (x, .1, -.02), (x, 1.65+math.sqrt(max(.01, .64**2-x*x)), -.02), .025, IR) for x in (-.43, -.26, -.09, .09, .26, .43)]
    bars += [bx("cross", -.62, .62, y-.045, y+.045, -.055, .025, IR) for y in (.16, .9, 1.65)]
    bars.append(box("lock", [.45, .98, .03], [.2, .26, .1], IR, round=.15))
    h.put("Iron_door", "iron", turned("door", bars, 0, .02, 2.05))
    h.parts["door"] = part(["Iron_door"], "hinge", [-.62, 0, 2.03], [0, 1, 0])
    for x, z, ry in ((2.21, 0, 90), (0, -2.21, 180)):
        arch(h, into, x, z, ry, 1.45, 1.0, 1.1, rc=rc, pane=None, b=.22, n=5, deep=.9, proud=.06)
        h.put("Iron", "iron", turned("grate", [*[rod("bar", (u, 0, -.2), (u, 1.05, -.2), .028, IR) for u in (-.3, -.1, .1, .3)], rod("cross", (-.52, .45, -.2), (.52, .45, -.2), .028, IR)], x, 1.45, z, ry))
    for i in range(4):
        for j in range(4): h.put("Stone_floor", "stone", bx("flag", -1.75+i*.875+.012, -1.75+(i+1)*.875-.012, .08, .15+.008*((i+j) % 2), -1.75+j*.875+.012, -1.75+(j+1)*.875-.012, ST[(i+2*j) % 3], round=.05))
    for x in (-2.13, 2.13):
        for z in (-2.13, 2.13): h.put("Stone", "stone", bx("corner", x-.14, x+.14, 0, 3.08, z-.14, z+.14, rc[1], round=.15))
    h.put("Iron", "iron", torus("staple", [-2.24, 1.6, .4], .09, .028, IR, axis="x"), torus("ring", [-2.25, 1.45, .4], .11, .028, IR, axis="x"),
          rod("arm", (-1.35, 1.75, 2.19), (-1.35, 1.75, 2.38), .035, IR), torus("cup", [-1.35, 1.75, 2.42], .08, .03, IR),
          bx("plate", -1.43, -1.27, 1.6, 1.9, 2.19, 2.23, IR))
    h.put("Wood_torch", "lumber", rod("stick", (-1.35, 1.45, 2.4), (-1.35, 2.0, 2.44), .045, "#6b4a2e"))
    h.put("Cloth_wrap", "cloth", cyl("wrap", [-1.35, 2.06, 2.445], .08, .2, "#b59a6c", round=.4))
    return h.done("Dungeon cell 4.4 m: thick block walls with no roof, arched iron barred door that opens, barred windows, flagstone floor, unlit torch",
                  sockets={"flame": {"for": "fire", "at": [-1.35, 2.16, 2.445], "size": .14}})


@piece("watchtower")
def watchtower():
    # square stone watchtower 8 x 8 m, 18.5 m tall
    C, Q, ST = "#aaa398", ("#c4bdb0", "#938c81"), ("#bfb7a9", "#a59d90")
    h = H()
    W = walls(h, "Stone", "stone", -3.4, 3.4, -3.4, 3.4, 0, 15.2, C, t=.8)
    into = [(W["g"], C)]
    door(h, into, 0, 3.4+.0, 0, .55, 1.9, 3.1, b=.42, n=9, deep=1.2, rc=ST, proud=.2)
    for y, fs in ((5.4, "frbl"), (8.8, "fb"), (8.8, "rl"), (11.8, "frbl")):
        for f in fs:
            u = -1.2 if (y == 8.8 and f in "rl") else (1.2 if y == 8.8 else 0)
            arch(h, into, *face(W, f, u), y, .7, 1.6, rc=ST, b=.24, n=5, deep=1.2, bars=False)
    for x in (-3.4, 3.4):
        for z in (-3.4, 3.4): h.put("Stone", "stone", pyramid("buttress", x, z, 1.05, 0, 2.7, ST[1], top=.6))
    for x in (-3.4, 3.4):
        for z in (-3.4, 3.4):
            for i in range(22):
                a, b = (1.0, .6) if i % 2 else (.6, 1.0)
                h.put("Stone_quoin", "stone", bx("quoin", min(x-math.copysign(a, x), x+math.copysign(.06, x)), max(x-math.copysign(a, x), x+math.copysign(.06, x)), .02+i*.68, .66+i*.68,
                                                 min(z-math.copysign(b, z), z+math.copysign(.06, z)), max(z-math.copysign(b, z), z+math.copysign(.06, z)), Q[i % 2], round=.08))
    for f in "frbl":
        for i in range(6):
            x, z, ry = face(W, f, -3.05+i*1.22)
            h.put("Stone_trim", "stone", turned("corbel", [bx("top", -.24, .24, 14.6, 15.25, -.1, .75, ST[0], round=.1), bx("mid", -.22, .22, 14.05, 14.65, -.1, .42, ST[1], round=.15)], x, 0, z, ry))
    h.put("Stone", "stone", bx("floor", -4.15, 4.15, 15.15, 15.6, -4.15, 4.15, C))
    parapet(h, -4.15, 4.15, -4.15, 4.15, 15.55, C, wall=1.4, mw=1.15, mh=1.1, gap=.8, t=.6, floor=False)
    for k in range(3): h.put("Stone_step", "stone", bx("step", -1.6+k*.2, 1.6-k*.2, 0, .55-.18*k, 3.3, 4.2+k*.45, ST[1]))
    return h.done("Watchtower 18 m: square stone tower with battered foot, quoins, slit windows, arched door, corbelled battlements")


# ---------------- towers ----------------

@piece("clock_tower")
def clock_tower():
    # gothic clock tower 9 x 9 m, 42 m tall
    C, C2, C3, RF, FACE, DK = "#c8a870", "#d8bd87", "#a98b58", ("#646f7c", "#737e8b"), "#f3efe2", "#2e2c2a"
    h = H()
    W = walls(h, "Stone", "stone", -3.6, 3.6, -3.6, 3.6, 0, 24, C, t=.7)
    h.put("Stone_trim", "stone", *[bx("plinth", -4.3+k*.25, 4.3-k*.25, k*.6, (k+1)*.6, -4.3+k*.25, 4.3-k*.25, C3) for k in range(2)])
    for y in (8.2, 16.2, 23.6): h.put("Stone_trim", "stone", bx("string", -3.95, 3.95, y, y+.55, -3.95, 3.95, C2))
    for f in "frbl":
        x, z, ry = face(W, f, 0)
        for y0, y1 in ((8.7, 16.2), (16.7, 23.6)):
            h.put("Stone_trim", "stone", turned("ribs", [bx("rib", u-.22, u+.22, y0-.05, y1+.05, -.1, .28, C2) for u in (-2.25, -.75, .75, 2.25)] +
                                                 [bx("head", -3.3, 3.3, y1-.7, y1+.05, -.1, .22, C2)], x, 0, z, ry))
        for y in (11, 18.6):
            for u in (-1.5, 0, 1.5):
                arch(h, [(W["g"], C)], *face(W, f, u), y, .75, 2.8, rc=(C2, C3), pointed=True, b=.2, n=4, deep=1.1, bars=False, pane="#3d4a55")
        for u in (-2.0, 2.0): arch(h, [(W["g"], C)], *face(W, f, u), 3.0, 1.2, 4.0, rc=(C2, C3), pointed=True, b=.3, n=6, deep=1.1, pane="#3d4a55")
    door(h, [(W["g"], C)], 0, 3.6, 0, 1.2, 2.4, 4.6, pointed=True, b=.45, n=8, deep=1.1, rc=(C2, C3), proud=.3)
    for k in range(2): h.put("Stone_trim", "stone", bx("step", -1.8+k*.25, 1.8-k*.25, 0, 1.2-.45*k, 3.5, 4.6+k*.6, C3))
    for x in (-3.6, 3.6):
        for z in (-3.6, 3.6): h.put("Stone_trim", "stone", bx("buttress", x-.55, x+.55, 1.1, 23.7, z-.55, z+.55, C3))
    T = walls(h, "Stone", "stone", -4.0, 4.0, -4.0, 4.0, 24.1, 31.8, C2, t=.8)
    h.put("Stone_trim", "stone", bx("sill_band", -4.35, 4.35, 24.1, 24.7, -4.35, 4.35, C3), bx("top_band", -4.45, 4.45, 31.5, 32.2, -4.45, 4.45, C3))
    for x in (-4.0, 4.0):
        for z in (-4.0, 4.0):
            h.put("Stone_trim", "stone", bx("corner", x-.45, x+.45, 24.6, 32.8, z-.45, z+.45, C), pyramid("pinnacle", x, z, .55, 32.75, 35.2, RF[0]))
            finial(h, x, 35.0, z, .45)
    for f in "frbl":
        x, z, ry = face(T, f, 0)
        face_ = [cyl("face", [0, 28.1, .02], 2.6, .3, FACE, axis="z"), ]
        h.put("Enamel_face", "enamel", turned("face", face_, x, 0, z, ry))
        h.put("Brass", "brass", turned("bezel", [torus("rim", [0, 28.1, .22], 2.78, .26, GOLD, axis="z"), torus("inner", [0, 28.1, .17], 1.75, .07, GOLD, axis="z"),
                                                  *[bx("spandrel", s*2.75-.4, s*2.75+.4, 28.1+t*2.75-.4, 28.1+t*2.75+.4, -.1, .1, GOLD, round=.3) for s in (1, -1) for t in (1, -1)]], x, 0, z, ry))
        marks = [box("mark", P(2.18*sn(a), 28.1+2.18*cs(a), .2), P(.2 if a % 90 else .34, .48 if a % 90 else .7, .12), DK, rotate=[0, 0, -a]) for a in range(0, 360, 30)]
        marks += [rod("hour", (0, 28.1, .3), (-1.15, 28.75, .3), .15, DK), rod("minute", (0, 28.1, .4), (1.0, 29.8, .4), .11, DK), cyl("hub", [0, 28.1, .34], .3, .3, DK, axis="z")]
        h.put("Iron_hands", "iron", turned("hands", marks, x, 0, z, ry))
    B = walls(h, "Stone", "stone", -3.4, 3.4, -3.4, 3.4, 32.1, 35.4, C, t=.6)
    for f in "frbl":
        for u in (-2.0, 0, 2.0):
            arch(h, [(B["g"], C)], *face(B, f, u), 32.5, 1.2, 2.5, rc=(C2, C3), pointed=True, b=.2, n=4, deep=1.0, pane=None, sill=False)
    h.put("Stone_trim", "stone", bx("eave", -3.85, 3.85, 35.3, 35.75, -3.85, 3.85, C2), cyl("bellblock", [0, 32.6, 0], 2.0, 1.0, "#3a332c"))
    h.put("Bronze", "bronze", lathe("bell", [0, 0, 0], [[1.35, 33.0], [1.0, 33.5], [.75, 34.5], [.2, 35.0]], "#8a6a3a"))
    h.put("Stone_roof", "stone", pyramid("roof", 0, 0, 3.75, 35.7, 39.6, RF[0], top=1.6))
    for k in range(3): h.put("Stone_roof", "stone", pyramid("band", 0, 0, 3.85-k*.72, 35.7+k*1.3, 35.95+k*1.3, RF[1], top=3.7-k*.72))
    L_ = walls(h, "Stone", "stone", -1.55, 1.55, -1.55, 1.55, 39.5, 41.6, C, t=.45)
    for f in "frbl": arch(h, [(L_["g"], C)], *face(L_, f, 0), 39.7, 1.1, 1.7, rc=(C2, C3), pointed=True, b=.18, n=4, deep=.8, pane=None, sill=False)
    h.put("Stone_trim", "stone", bx("cap", -1.85, 1.85, 41.5, 41.9, -1.85, 1.85, C2))
    pyroof(h, 0, 0, 1.75, 41.85, 46.8, RF, courses=4)
    finial(h, 0, 46.7, 0, 1.1)
    return h.done("Clock tower 49 m: gothic stone tower with a clock on each side, open belfry with bell, steep slate roof and gilt spire")


def lattice(h, lo, hi, top, tiers, c, r, layer, mat):
    """Four battered legs from half width lo at the ground to hi at height top, braced in tiers."""
    w = lambda y: lo+(hi-lo)*y/top
    P3 = lambda sx, sz, y: (sx*w(y), y, sz*w(y))
    for sx in (-1, 1):
        for sz in (-1, 1):
            h.put(layer, mat, rod("leg", P3(sx, sz, .2), P3(sx, sz, top), r*1.45, c))
            h.put("Concrete", "concrete", bx("foot", sx*lo-.45, sx*lo+.45, 0, .5, sz*lo-.45, sz*lo+.45, "#a9a59c", round=.15))
    corners = ((-1, 1), (1, 1), (1, -1), (-1, -1))
    for t in range(tiers):
        y0, y1 = top*t/tiers+.35, top*(t+1)/tiers
        for i in range(4):
            a, b = corners[i], corners[(i+1) % 4]
            h.put(layer, mat, rod("girt", P3(*a, y1-.05), P3(*b, y1-.05), r, c), rod("x1", P3(*a, y0), P3(*b, y1-.1), r*.72, c), rod("x2", P3(*b, y0), P3(*a, y1-.1), r*.72, c))


@piece("water_tower")
def water_tower():
    # timber tank on a steel trestle, 19 m tall
    STL, STV, STV2, RF, HOOP = "#5f646a", "#9aa0a0", "#8b9193", ("#9a7d68", "#8b6f5c"), "#8a5a3c"
    h = H()
    lattice(h, 4.2, 2.6, 11, 3, STL, .14, "Steel", "steel")
    h.put("Steel", "steel", *[bx("girder", -3.0, 3.0, 10.85, 11.25, z-.15, z+.15, STL) for z in (-2.6, -1.3, 0, 1.3, 2.6)],
          cyl("riser", [0, 5.6, 0], .42, 11.2, "#73787d"), cyl("flange", [0, .25, 0], .65, .5, STL))
    h.put("Wood_deck", "lumber", ring("walk", 11.2, 11.45, 4.15, 2.8, "#8f7a60"))
    for x in (-.65, .65): h.put("Steel_rail", "steel", rod("post", (x, 11.4, 3.95), (x, 12.6, 3.95), .1, STL))
    for i in range(1, 20):
        a = i*18
        h.put("Steel_rail", "steel", rod("post", (4.0*sn(a), 11.4, 4.0*cs(a)), (4.0*sn(a), 12.6, 4.0*cs(a)), .1, STL))
    for q in (torus("hand", [0, 12.6, 0], 4.0, .11, STL), torus("mid", [0, 12.0, 0], 4.0, .09, STL)):
        q["children"].append(bx("gap", -.65, .65, -.5, .5, 3.4, 4.6, STL, mode="sub"))
        h.put("Steel_rail", "steel", q)
    tank = [cyl("tank", [0, 13.95, 0], 3.25, 5.3, STV)]
    h.put("Wood", "lumber", grp("tank", tank), *[box("stave", P(3.24*sn(i*15), 13.95, 3.24*cs(i*15)), [.5, 5.3, .12], STV2, rotate=[0, i*15, 0]) for i in range(0, 24, 2)])
    for y in (11.7, 12.5, 13.5, 14.7, 16.2): h.put("Iron", "iron", ring("hoop", y-.11, y+.11, 3.42, 3.1, HOOP))
    h.put("Wood", "lumber", ring("chime", 16.5, 16.75, 3.4, 2.9, STV2))
    h.put("Steel_roof", "steel", cyl("eaves", [0, 16.72, 0], 3.88, .16, RF[1]), lathe("roof", [0, 16.75, 0], [[3.82, 0], [.25, 2.1]], RF[0]))
    for i in range(12):
        a = i*30
        h.put("Steel_roof", "steel", rod("seam", (3.8*sn(a), 16.8, 3.8*cs(a)), (.2*sn(a), 18.82, .2*cs(a)), .1, RF[1]))
    h.put("Steel_roof", "steel", cyl("vent", [0, 18.95, 0], .34, .5, RF[1]), ball("knob", [0, 19.3, 0], .42, RF[0]))
    # ladder up the front, along the slope of the legs to the walk, then up the tank
    zl = lambda y: 4.2-(4.2-2.6)*y/11+.25
    for x in (-.35, .35):
        h.put("Steel_ladder", "steel", rod("side", (x, .1, 4.55), (x, 11.3, 4.25), .09, STL), rod("up", (x, 11.3, 4.25), (x, 12.7, 4.2), .09, STL))
    for i in range(24):
        y = .45+i*.45
        h.put("Steel_ladder", "steel", rod("rung", (-.35, y, 4.55-.3*y/11.2), (.35, y, 4.55-.3*y/11.2), .07, STL))
    for y in (3.67, 7.33, 11.0): h.put("Steel_ladder", "steel", rod("stay", (0, y-.05, zl(y)-.3), (0, y-.05, 4.55-.3*y/11.2), .08, STL), rod("cross", (-.4, y-.05, 4.55-.3*y/11.2), (.4, y-.05, 4.55-.3*y/11.2), .08, STL))
    return h.done("Water tower 19 m: hooped wooden tank with cone roof and railed walk on a braced steel trestle, ladder")


@piece("fire_lookout_tower")
def fire_lookout_tower():
    # timber lookout, deck at 11 m, ridge 16 m
    T, T2, D, RF = "#9a6c45", "#83592f", "#b28357", ("#8d5f3f", "#a0704c")
    h = H()
    lattice(h, 3.3, 1.9, 11, 3, T, .14, "Wood", "lumber")
    h.put("Wood_deck", "lumber", bx("deck", -3.1, 3.1, 10.95, 11.25, -3.1, 3.1, D), bx("joist", -2.6, 2.6, 10.6, 11.0, -1.9, -1.6, T2), bx("joist2", -2.6, 2.6, 10.6, 11.0, 1.6, 1.9, T2))
    for p, q in (((-2.95, 2.95), (-.6, 2.95)), ((.6, 2.95), (2.95, 2.95)), ((2.95, 2.95), (2.95, -2.95)), ((2.95, -2.95), (-2.95, -2.95)), ((-2.95, -2.95), (-2.95, 2.95))):
        rail(h, p, q, 11.2, D, every=.74, hh=1.0, r=.085)
    W = walls(h, "Wood_cabin", "lumber", -2.05, 2.05, -2.05, 2.05, 11.2, 13.85, D, t=.2)
    for f in "frbl":
        for u in (-1.2, 0, 1.2):
            if f == "f" and u == 0: continue
            x, z, ry = face(W, f, u)
            W["g"]["children"].append(turned("cut", [bx("hole", -.46, .46, 12.2, 13.45, -.6, .3, D)], x, 0, z, ry, mode="sub"))
            h.put("Wood_frame", "lumber", turned("win", [grp("rim", [bx("o", -.54, .54, 12.12, 13.53, -.12, .07, T2), bx("i", -.4, .4, 12.26, 13.39, -.6, .4, T2, mode="sub")]),
                                                          bx("m", -.05, .05, 12.2, 13.45, -.09, .02, T2), bx("sill", -.6, .6, 12.02, 12.14, -.1, .18, T2)], x, 0, z, ry))
            h.put("Glass", "glass", turned("pane", [bx("p", -.45, .45, 12.22, 13.43, -.09, -.04, GLASS)], x, 0, z, ry))
    W["g"]["children"].append(bx("way", -.48, .48, 11.3, 13.35, 1.6, 2.4, D, mode="sub"))
    h.put("Wood_frame", "lumber", grp("case", [bx("o", -.6, .6, 11.22, 13.47, 1.98, 2.12, T2), bx("i", -.47, .47, 11.0, 13.34, 1.8, 2.4, T2, mode="sub")]))
    h.put("Wood_door", "lumber", grp("leaf", [bx("leaf", -.48, .48, 11.27, 13.35, 1.96, 2.04, T), bx("sunk", -.32, .32, 11.5, 12.2, 2.0, 2.2, T, mode="sub"), bx("sunk2", -.32, .32, 12.4, 13.15, 2.0, 2.2, T, mode="sub")]))
    h.put("Brass_door", "brass", ball("knob", [.33, 12.3, 2.09], .14, GOLD))
    h.parts["door"] = part(["Wood_door", "Brass_door"], "hinge", [-.48, 0, 2.0], [0, 1, 0])
    for x in (-2.05, 2.05):
        for z in (-2.05, 2.05): h.put("Wood_frame", "lumber", bx("post", x-.13, x+.13, 11.2, 13.9, z-.13, z+.13, T2))
    h.put("Wood_frame", "lumber", bx("plate", -2.2, 2.2, 13.75, 13.98, -2.2, 2.2, T2))
    pyroof(h, 0, 0, 3.0, 13.95, 15.9, RF, layer="Wood_roof", mat="lumber", courses=5, lip=.14)
    finial(h, 0, 15.8, 0, .45, layer="Iron", mat="iron", c=IRON)
    for x in (-.4, .4): h.put("Wood_ladder", "lumber", rod("side", (x, .05, 3.75), (x, 12.2, 3.1), .09, T2))
    for i in range(25):
        y = .42+i*.44; z = 3.75-.65*y/12.15
        h.put("Wood_ladder", "lumber", rod("rung", (-.4, y, z), (.4, y, z), .075, D))
    for y in (3.67, 7.33): h.put("Wood_ladder", "lumber", rod("stay", (0, y-.05, 3.3-1.4*y/11-.1), (0, y-.05, 3.75-.65*y/12.15), .1, T2), rod("tie", (-.4, y-.05, 3.75-.65*y/12.15), (.4, y-.05, 3.75-.65*y/12.15), .1, T2))
    return h.done("Fire lookout tower 17 m: braced timber legs, railed deck, glazed cabin with a door, hipped shingle roof, ladder")


@piece("bell_tower")
def bell_tower():
    # italian style stone campanile 5.4 x 5.4 m, 23 m
    C, C2, C3, RF = "#d6c4a3", "#e6d8bb", "#b39f7f", ("#8b6f5c", "#9c7f69")
    ST = (C2, C3)
    h = H()
    W = walls(h, "Stone", "stone", -2.5, 2.5, -2.5, 2.5, 0, 13.2, C, t=.55)
    h.put("Stone_trim", "stone", bx("plinth", -2.8, 2.8, 0, .7, -2.8, 2.8, C3))
    for y in (5.8, 12.8): h.put("Stone_trim", "stone", bx("cornice", -2.85, 2.85, y, y+.3, -2.85, 2.85, C3), bx("crown", -2.95, 2.95, y+.28, y+.55, -2.95, 2.95, C2))
    door(h, [(W["g"], C)], 0, 2.5, 0, .7, 1.6, 2.9, b=.35, n=9, rc=ST, proud=.16)
    h.put("Stone_step", "stone", bx("step", -1.4, 1.4, 0, .35, 2.7, 3.35, C3), bx("step2", -1.15, 1.15, 0, .7, 2.5, 3.0, C3))
    for f in "rlb": arch(h, [(W["g"], C)], *face(W, f, 0), 2.0, .8, 2.0, rc=ST, bars=False)
    for f in "frbl":
        x, z, ry = face(W, f, 0)
        W["g"]["children"].append(turned("cut", [cyl("hole", [0, 9.4, 0], .62, 1.2, C, axis="z")], x, 0, z, ry, mode="sub"))
        h.put("Stone_trim", "stone", turned("oculus", [torus("ring", [0, 9.4, .04], .76, .17, C2, axis="z"), *[box("key", P(.93*sn(a), 9.4+.93*cs(a), 0), [.3, .26, .22], C3, rotate=[0, 0, -a]) for a in (0, 90, 180, 270)]], x, 0, z, ry))
        h.put("Glass", "glass", turned("pane", [cyl("pane", [0, 9.4, -.3], .66, .08, GLASS, axis="z")], x, 0, z, ry))
        h.put("Wood_frame", "lumber", turned("cross", [bx("v", -.05, .05, 8.77, 10.03, -.28, -.2, WHITE), bx("h", -.63, .63, 9.35, 9.45, -.275, -.205, WHITE)], x, 0, z, ry))
    B = walls(h, "Stone", "stone", -2.3, 2.3, -2.3, 2.3, 13.3, 18.6, C, t=.5)
    for f in "frbl": arch(h, [(B["g"], C)], *face(B, f, 0), 14.0, 2.2, 3.7, rc=ST, pane=None, b=.34, n=9, deep=.9, proud=.14)
    for x in (-2.3, 2.3):
        for z in (-2.3, 2.3): h.put("Stone_trim", "stone", bx("pilaster", x-.3, x+.3, 13.3, 18.5, z-.3, z+.3, C2))
    for x in (-2.5, 2.5):
        for z in (-2.5, 2.5):
            for i in range(15): h.put("Stone_trim", "stone", bx("quoin", x-(.55 if i % 2 else .35), x+(.55 if i % 2 else .35), .72+i*.8, 1.44+i*.8, z-(.35 if i % 2 else .55), z+(.35 if i % 2 else .55), C2 if i % 2 else C3, round=.06)) if not (5.5 < .72+i*.8+.3 < 6.4) else None
    h.put("Stone_trim", "stone", bx("top", -2.7, 2.7, 18.5, 18.85, -2.7, 2.7, C3), bx("top2", -2.85, 2.85, 18.83, 19.15, -2.85, 2.85, C2))
    h.put("Wood_beam", "oak", bx("beam", -1.9, 1.9, 16.55, 16.9, -.18, .18, "#5e4330"), bx("kingpost", -.16, .16, 16.8, 18.6, -.16, .16, "#5e4330"))
    h.put("Bronze_bell", "bronze", grp("bell", [lathe("body", [0, 0, 0], [[.82, 14.9], [.72, 15.0], [.55, 15.35], [.46, 16.0], [.3, 16.2], [.14, 16.3]], "#93713f"), cyl("hollow", [0, 15.1, 0], .36, .9, "#93713f", mode="sub")]),
          cyl("hanger", [0, 16.4, 0], .17, .5, "#93713f"), rod("clapper", (0, 16.3, 0), (0, 14.95, 0), .055, IRON), ball("tongue", [0, 14.95, 0], .24, IRON))
    h.parts["bell"] = part(["Bronze_bell"], "hinge", [0, 16.6, 0], [1, 0, 0])
    pyroof(h, 0, 0, 2.55, 19.1, 22.4, RF, courses=5, lip=.14)
    for x in (-2.5, 2.5):
        for z in (-2.5, 2.5): h.put("Stone_trim", "stone", bx("urn_base", x-.25, x+.25, 19.1, 19.55, z-.25, z+.25, C2), ball("urn", [x, 19.85, z], .55, C2), ball("tip", [x, 20.2, z], .25, C3))
    finial(h, 0, 22.2, 0, 1.15, kind="cross", layer="Iron", mat="iron", c=IRON)
    return h.done("Bell tower 24 m: stone campanile with arched door, round windows, open arched belfry with a swinging bronze bell, domed cap and cross")


# ---------------- places of worship ----------------

@piece("chapel")
def chapel():
    # country chapel 7.5 x 13 m, ridge 8 m, steeple 15.5 m
    WH, ST, RF, RD = "#ece6d8", ("#bdb3a0", "#a39985"), ("#7d756d", "#8c847b"), "#b5433a"
    h = H()
    base = walls(h, "Stone_base", "stone", -3.6, 3.6, -6.6, 5.1, 0, .8, ST[1])
    W = walls(h, "Plaster", "plaster", -3.5, 3.5, -6.5, 5.0, .75, 4.6, WH, t=.35)
    into = [(W["g"], WH), (base["g"], ST[1])]
    for f in "lr":
        for z in (-4.5, -1.6, 1.3, 3.6): arch(h, into[:1], *face(W, f, z), 1.45, .9, 2.6, rc=ST, pointed=True, b=.2, n=6, pane=RD, t=.1)
    arch(h, into[:1], 0, -6.5, 180, 1.45, 1.4, 3.0, rc=ST, pointed=True, b=.24, n=8, pane=RD, t=.11)
    g = gable(h, 0, -.75, 11.5, 3.5, 4.6, 3.6, "z", RF, ("Plaster", "plaster", WH), ov=.5, vo=.35, tv=.2, n=6, barge="#5a3d28")
    for z, ry in ((-6.5, 180),):
        h.put("Stone_trim", "stone", turned("oculus", [torus("ring", [0, 6.3, .03], .5, .11, ST[0], axis="z")], 0, 0, z, ry))
        h.put("Glass", "glass", turned("pane", [cyl("pane", [0, 6.3, 0], .46, .09, RD, axis="z")], 0, 0, z, ry))
    # porch
    V = walls(h, "Plaster", "plaster", -1.5, 1.5, 4.8, 6.4, .6, 3.4, WH, t=.3)
    door(h, [(V["g"], WH)], 0, 6.4, 0, .6, 1.5, 2.6, pointed=True, b=.26, n=8, rc=ST, proud=.14)
    h.put("Stone_base", "stone", bx("porch_base", -1.58, 1.58, 0, .62, 5.0, 6.48, ST[1]))
    gable(h, 0, 5.6, 1.6, 1.5, 3.4, 1.6, "z", RF, ("Plaster", "plaster", WH), ov=.35, vo=.3, tv=.16, n=3, barge="#5a3d28")
    for k in range(3): h.put("Stone_base", "stone", bx("step", -1.2+k*.12, 1.2-k*.12, 0, .6-.2*k, 6.4, 6.75+k*.35, ST[0]))
    for f, u in (("l", 5.6), ("r", 5.6)): arch(h, [(V["g"], WH)], *face(V, f, u), 1.6, .5, 1.3, rc=ST, pointed=True, b=.14, n=4, pane=RD, bars=False)
    # steeple astride the front of the roof
    T = walls(h, "Plaster", "plaster", -1.25, 1.25, 2.95, 5.45, 4.4, 10.0, WH, t=.3)
    arch(h, [(T["g"], WH)], 0, 5.45, 0, 6.2, .8, 1.8, rc=ST, pointed=True, b=.17, n=6, pane=RD)
    h.put("Wood_trim", "lumber", bx("band", -1.4, 1.4, 8.45, 8.65, 2.8, 5.6, "#cfc6b2"), bx("cornice", -1.5, 1.5, 9.9, 10.2, 2.7, 5.7, "#cfc6b2"))
    B = walls(h, "Wood_belfry", "lumber", -1.0, 1.0, 3.2, 5.2, 10.15, 12.4, WH, t=.22)
    for f in "frbl":
        u = 4.2 if f in "rl" else 0
        arch(h, [(B["g"], WH)], *face(B, f, u), 10.4, .85, 1.65, rc=(WH, "#d5cdbb"), pane=None, b=.15, n=5, trim="Wood_trim", tm="lumber")
    h.put("Bronze_bell", "bronze", shell("bell", [[.36, 10.8], [.3, 10.9], [.22, 11.35], [.08, 11.55]], .06, "#93713f", floor=-1, at=(0, 0, 4.2)), rod("hanger", (0, 11.5, 4.2), (0, 12.3, 4.2), .06, IRON))
    h.put("Wood_trim", "lumber", bx("eave", -1.22, 1.22, 12.3, 12.55, 2.98, 5.42, "#cfc6b2"))
    pyroof(h, 0, 4.2, 1.3, 12.5, 16.0, RF, courses=5, lip=.1)
    finial(h, 0, 15.9, 4.2, .85, kind="cross", layer="Iron", mat="iron", c=IRON)
    return h.done("Country chapel 13 m: white walls with red pointed windows, slate gable roof, porch, belfry with bell and a slate spire with cross", dz=-.3)


def dome(h, x, z, y, r, c, rib, ribs=16, k=1.0, layer="Lead_dome", mat="lead", fin="ball", fs=None):
    prof = [(r*cs(a), y+r*k*sn(a)) for a in (0, 15, 30, 45, 60, 75, 85)]
    h.put(layer, mat, lathe("dome", [x, 0, z], [P(*p) for p in prof]+[[r*.03, round(y+r*k*1.015, 4)]], c))
    for i in range(ribs):
        a = i*360/ribs
        pts = [(x+p*sn(a), q, z+p*cs(a)) for p, q in prof]
        h.put(layer, mat, *[rod("rib", p, q, max(.07, r*.022), rib, round_=1) for p, q in zip(pts, pts[1:])])
    finial(h, x, y+r*k*.99, z, fs or r*.28, kind=fin)


def drum(h, x, z, y0, y1, r, c, rc, n, ww, t=.5, pane=GLASS, lay=("Stone", "stone")):
    g = grp("drum", [cyl("wall", [x, (y0+y1)/2, z], r, y1-y0, c), cyl("room", [x, (y0+y1)/2, z], r-t, y1-y0-.3, c, mode="sub")])
    h.put(*lay, g)
    for i in range(n):
        a = i*360/n
        rr = r-(ww/2+.1)**2/(2*r)*.7
        arch(h, [(g, c)], x+rr*sn(a), z+rr*cs(a), a, y0+(y1-y0)*.2, ww, (y1-y0)*.62, rc=rc, b=.18, n=5, deep=t+.4, r=.2, t=.1, pane=pane, bars=False)
    h.put("Stone_trim", "stone", ring("cornice", y1-.15, y1+.25, r+.35, r-.4, rc[0], at=[x, 0, z]))


@piece("mosque")
def mosque():
    # domed mosque 16 x 15 m, dome top 16 m, one minaret 31 m
    C, C2, C3, LD, LD2 = "#dccfb2", "#ebe0c6", "#bfae8d", "#8d9aa6", "#a4b0ba"
    ST = (C2, C3)
    OX = -1.2
    h = H()
    W = walls(h, "Stone", "stone", OX-7, OX+7, -7, 6, 0, 8, C, t=.6)
    into = [(W["g"], C)]
    h.put("Stone_trim", "stone", bx("plinth", OX-7.3, OX+7.3, 0, .7, -7.3, 6.3, C3), bx("string", OX-7.2, OX+7.2, 4.2, 4.5, -7.2, 6.2, C3), bx("cornice", OX-7.4, OX+7.4, 7.7, 8.25, -7.4, 6.4, C2))
    for f, us in (("f", (-5.6, -3.9, 3.9, 5.6)), ("b", (-4.6, 0, 4.6)), ("l", (-4.4, -1.2, 2.0)), ("r", (-4.4, -1.2, 2.0))):
        for u in us:
            uu = OX+u if f in "fb" else u-.0
            rect(h, into, *face(W, f, uu), 1.5, .85, 1.8, ST)
            arch(h, into, *face(W, f, uu), 5.0, .85, 1.9, rc=ST, pointed=True, b=.2, bars=False, rim=False, sill=False)
    # portal
    G = walls(h, "Stone", "stone", OX-2.8, OX+2.8, 5.6, 7.4, 0, 9.2, C2, t=.6)
    into2 = [(G["g"], C2), (W["g"], C)]
    arch(h, [(G["g"], C2)], OX, 7.4, 0, .7, 3.6, 6.6, rc=(C3, "#a9987a"), pointed=True, pane=None, sill=False, b=.55, n=12, deep=1.0, proud=.2)
    door(h, into2, OX, 6.45, 0, .7, 2.2, 3.6, pointed=True, b=.3, n=8, rc=ST, proud=.12)
    h.put("Stone_trim", "stone", bx("frame_top", OX-3.0, OX+3.0, 8.9, 9.45, 5.4, 7.6, C3))
    for i in range(7): h.put("Stone_trim", "stone", bx("crest", OX-2.75+i*.85, OX-2.35+i*.85, 9.4, 9.9, 7.1, 7.5, C2, round=.3))
    for k in range(3): h.put("Stone_step", "stone", bx("step", OX-3.2+k*.3, OX+3.2-k*.3, 0, .7-.23*k, 7.2, 7.8+k*.55, C3))
    Z = -.8
    h.put("Stone", "stone", bx("podium", OX-5.2, OX+5.2, 7.9, 9.3, Z-5.2, Z+5.2, C))
    h.put("Stone_trim", "stone", bx("podium_top", OX-5.4, OX+5.4, 9.2, 9.5, Z-5.4, Z+5.4, C3))
    drum(h, OX, Z, 9.4, 12.2, 4.6, C2, ST, 10, .8)
    dome(h, OX, Z, 12.4, 4.5, LD, LD2, ribs=12, k=1.02, fin="crescent", fs=1.0)
    for x in (-5.4, 5.4):
        for z in (-5.4, 4.4):
            drum(h, OX+x, z, 8.15, 9.3, 1.45, C2, ST, 4, .4, t=.35)
            dome(h, OX+x, z, 9.45, 1.5, LD, LD2, ribs=6, fin="ball")
    # minaret
    mx, mz = OX+9.0, 2.5
    h.put("Stone", "stone", bx("base", mx-1.6, mx+1.6, 0, 8.4, mz-1.6, mz+1.6, C))
    h.put("Stone_trim", "stone", bx("base_plinth", mx-1.85, mx+1.85, 0, .7, mz-1.85, mz+1.85, C3), bx("base_cap", mx-1.85, mx+1.85, 8.2, 8.75, mz-1.85, mz+1.85, C2))
    g = grp("shaft", [lathe("shaft", [mx, 0, mz], [[1.45, 8.6], [1.2, 10], [1.05, 21], [1.15, 21.3], [1.8, 22.3], [1.8, 22.6]], C2)])
    h.put("Stone", "stone", g)
    for y, a in ((11.5, 0), (14.5, 90), (17.5, 0), (11.5, 180), (17.5, 180)): arch(h, [(g, C2)], mx+1.06*sn(a), mz+1.06*cs(a), a, y, .45, 1.3, rc=ST, b=.13, n=4, deep=.5, bars=False)
    for y in (10.0, 15.6, 20.6): h.put("Stone_trim", "stone", ring("band", y, y+.35, 1.34, .8, C3, at=[mx, 0, mz]))
    for i in range(12): h.put("Stone_trim", "stone", box("post", P(mx+1.65*sn(i*30), 23.05, mz+1.65*cs(i*30)), [.33, 1.0, .33], C3, rotate=[0, i*30, 0]))
    h.put("Stone_trim", "stone", ring("hand", 23.45, 23.75, 1.85, 1.48, C2, at=[mx, 0, mz]))
    g2 = grp("upper", [lathe("upper", [mx, 0, mz], [[.85, 22.5], [.8, 26.8], [1.05, 27.2], [1.05, 27.5]], C2)])
    h.put("Stone", "stone", g2)
    for a in (0, 90, 180, 270): arch(h, [(g2, C2)], mx+.8*sn(a), mz+.8*cs(a), a, 24.0, .42, 1.3, rc=ST, b=.1, n=4, deep=.4, pane="#3d4a55", bars=False, proud=.05)
    h.put("Lead_dome", "lead", lathe("cap", [mx, 0, mz], [[1.2, 27.4], [1.22, 27.65], [.7, 29.0], [.15, 31.2]], LD))
    finial(h, mx, 31.1, mz, .6, kind="crescent")
    return h.done("Mosque with a minaret: domed prayer hall with four small domes, pointed portal with door, arched windows, one balconied minaret 33 m", dz=-.75)


@piece("temple")
def temple():
    # doric temple 14 x 22 m, 12 m
    M, M2, M3, TL = "#d9c9a8", "#e8dbbd", "#bda982", ("#c6a57e", "#d2b48c")
    h = H()
    for k in range(3):
        a, b = 8.0-k*.5, 12.0-k*.5
        h.put("Marble", "marble", bx("step", -a, a, k*.42, (k+1)*.42, -b, b, M if k % 2 else M3))
    y0, hc = 1.24, 6.6
    cols = [(x, z) for x in (-6.25+i*2.5 for i in range(6)) for z in (-10.2, 10.2)]+[(x, z) for x in (-6.25, 6.25) for z in (-10.2+i*(20.4/8) for i in range(1, 8))]
    for x, z in cols:
        h.put("Marble", "marble", grp("column", [lathe("shaft", [0, 0, 0], [[.64, y0], [.62, y0+2.4], [.48, y0+hc-.5]], M2),
                                                  *[cyl("flute", [.64*sn(i*45), y0+hc/2-.2, .64*cs(i*45)], .1, hc-.4, M, mode="sub") for i in range(8)],
                                                  lathe("echinus", [0, 0, 0], [[.47, y0+hc-.55], [.74, y0+hc-.25], [.75, y0+hc-.18]], M2),
                                                  bx("abacus", -.8, .8, y0+hc-.2, y0+hc+.1, -.8, .8, M)], at=P(x, 0, z)))
    e = y0+hc+.08
    hole = lambda lo, hi, c, hx, hz: [bx("o", -hx, hx, lo, hi, -hz, hz, c), bx("i", -5.55, 5.55, lo-.2, hi+.2, -9.5, 9.5, c, mode="sub")]
    h.put("Marble", "marble", grp("architrave", hole(e, e+.8, M2, 6.95, 10.9)), grp("taenia", hole(e+.76, e+.95, M3, 7.05, 11.0)), grp("frieze", hole(e+.92, e+1.8, M, 6.9, 10.85)),
          grp("cornice", hole(e+1.76, e+2.15, M2, 7.45, 11.4)))
    for i in range(11):
        x = -6.6+i*1.32
        for z, s in ((10.85, 1), (-10.85, -1)):
            h.put("Marble_trim", "marble", grp("triglyph", [bx("t", x-.27, x+.27, e+.93, e+1.78, z-.12, z+.12, M3), *[bx("g", x+d-.05, x+d+.05, e+.9, e+1.65, z+s*.06, z+s*.3, M3, mode="sub") for d in (-.09, .09)]]))
    for i in range(17):
        z = -10.55+i*(21.1/16)
        for x, s in ((6.9, 1), (-6.9, -1)):
            h.put("Marble_trim", "marble", grp("triglyph", [bx("t", x-.12, x+.12, e+.93, e+1.78, z-.27, z+.27, M3), *[bx("g", x+s*.06, x+s*.3, e+.9, e+1.65, z+d-.05, z+d+.05, M3, mode="sub") for d in (-.09, .09)]]))
    top = e+2.1
    for z in (-10.75, 10.75):
        h.put("Marble", "marble", grp("pediment", [tri("tri", 6.9, top, top+2.45, z-.25, z+.25, M)]))
        s = math.copysign(1, z)
        h.put("Marble_trim", "marble", *[slab("raking", (sd*7.45, top-.02), (0, top+2.62), .36, min(z-s*.3, z+s*.65)-.004*sd, max(z-s*.3, z+s*.65)+.004*sd, M2) for sd in (1, -1)],
              bx("acroterion", -.35, .35, top+2.85, top+3.5, z+s*.0-.3, z+s*.0+.3, M3, round=.3), ball("palm", [0, top+3.75, z], [.9, .8, .4], M3))
        for x in (-7.2, 7.2): h.put("Marble_trim", "marble", bx("corner", x-.3, x+.3, top, top+.6, z-.3, z+.3, M3, round=.2), ball("knob", [x, top+.8, z], .5, M3))
        h.put("Marble_trim", "marble", torus("shield", [0, top+.85, z+s*.27], .5, .13, M3, axis="z"), ball("boss", [0, top+.85, z+s*.25], [.5, .5, .3], M3))
    for sd in (1, -1):
        for k in range(5):
            u0, u1 = 7.6*k/5, 7.6*(k+1)/5
            yy = lambda u: top+.3+2.55*(1-u/7.45)
            h.put("Terracotta_roof", "terracotta", slab("course", (sd*(u0-.03), yy(u0)-.14), (sd*u1, yy(u1)-.08), .22, -10.5-.004*k, 10.5+.004*k, TL[k % 2]))
        for i in range(15):
            z = -9.8+i*1.4
            h.put("Terracotta_roof", "terracotta", rod("imbrex", (sd*.1, top+2.95, z), (sd*7.4, top+.47, z), .11, TL[1]))
    h.put("Terracotta_roof", "terracotta", rod("ridge", (0, top+2.98, -10.4), (0, top+2.98, 10.4), .25, TL[1]))
    # cella
    W = walls(h, "Marble", "marble", -3.7, 3.7, -7.0, 7.0, y0, e+.1, M, t=.5)
    W["g"]["children"].append(bx("way", -1.3, 1.3, y0+.0, y0+4.6, 6.0, 7.6, M, mode="sub"))
    h.put("Marble_trim", "marble", grp("case", [bx("o", -1.65, 1.65, y0, y0+4.95, 6.9, 7.16, M2), bx("i", -1.3, 1.3, y0-.5, y0+4.6, 6.0, 8, M2, mode="sub")]), bx("lintel", -1.95, 1.95, y0+4.9, y0+5.25, 6.9, 7.35, M3))
    for name, sd in (("door_left", -1), ("door_right", 1)):
        x = sd*.655
        leaf = [bx("leaf", x-.645, x+.645, y0+.02, y0+4.6, 6.7, 6.86, "#7d5a38"), *[bx("panel", x-.45, x+.45, y0+a, y0+b, 6.81, 7, "#7d5a38", mode="sub") for a, b in ((.4, 2.1), (2.5, 4.2))]]
        h.put(f"Bronze_{name}", "bronze", grp("leaf", leaf), ball("pull", [sd*.22, y0+2.3, 6.9], .18, "#caa45a"))
        h.parts[name] = part([f"Bronze_{name}"], "hinge", [sd*1.3, 0, 6.8], [0, 1, 0])
    return h.done("Temple 16 x 24 m: Doric colonnade on three steps, triglyph frieze, pediments, tiled roof, inner chamber with a bronze door")


@piece("synagogue")
def synagogue():
    # domed synagogue 17 x 15 m, 19 m to the finial
    C, C2, C3, LD, LD2 = "#d5c4a2", "#e6d8ba", "#b5a07c", "#6f7880", "#868f97"
    ST = (C2, C3)
    h = H()
    W = walls(h, "Stone", "stone", -7.6, 7.6, -6.5, 6, 0, 9, C, t=.6)
    into = [(W["g"], C)]
    h.put("Stone_trim", "stone", bx("plinth", -7.9, 7.9, 0, .8, -6.8, 6.3, C3), bx("string", -7.8, 7.8, 4.6, 4.9, -6.7, 6.2, C3), bx("cornice", -8.0, 8.0, 8.7, 9.25, -6.9, 6.4, C2))
    for x in (-5.3, 5.3):
        for dx in (-.85, .85): rect(h, into, x+dx, 6, 0, 1.6, .95, 2.1, ST)
        for dx in (-1.0, 0, 1.0): arch(h, into, x+dx, 6, 0, 5.4, .7, 2.3+(dx == 0)*.45, rc=ST, b=.16, n=3, bars=False, rim=False, sill=False)
    for f, us in (("l", (-3.6, 2.4)), ("r", (-3.6, 2.4)), ("b", (-4.4, 0, 4.4))):
        for u in us:
            rect(h, into, *face(W, f, u), 1.6, .95, 2.1, ST)
            arch(h, into, *face(W, f, u), 5.4, 1.1, 2.7, rc=ST, b=.22, n=3, bars=False, rim=False)
    # central bay with gable, three-arched porch and doors
    G = walls(h, "Stone", "stone", -3.3, 3.3, 5.4, 7.0, 0, 10.3, C2, t=.6)
    for x, w, hh in ((-2.15, 1.5, 3.2), (2.15, 1.5, 3.2)):
        door(h, [(G["g"], C2), (W["g"], C)], x, 7.0, 0, .8, w, hh, name="door_left" if x < 0 else "door_right", b=.25, n=7, rc=ST, proud=.14, deep=1.0)
    door(h, [(G["g"], C2), (W["g"], C)], 0, 7.0, 0, .8, 2.0, 3.7, name="door", b=.27, n=9, rc=ST, proud=.18, deep=1.0)
    h.put("Stone_trim", "stone", *[cyl("column", [x, 2.0, 7.45], .2, 2.5, C3) for x in (-3.0, -1.25, 1.25, 3.0)], *[bx("capital", x-.32, x+.32, 3.2, 3.55, 6.9, 7.75, C2) for x in (-3.0, -1.25, 1.25, 3.0)],
          *[bx("foot", x-.3, x+.3, .75, 1.0, 7.15, 7.75, C2) for x in (-3.0, -1.25, 1.25, 3.0)], bx("hood", -3.45, 3.45, 4.75, 5.1, 6.8, 7.8, C3))
    for k in range(3): h.put("Stone_step", "stone", bx("step", -3.8+k*.3, 3.8-k*.3, 0, .8-.26*k, 6.9, 7.9+k*.5, C3))
    for dx in (-1.3, 0, 1.3): arch(h, [(G["g"], C2)], dx, 7.0, 0, 6.0, .95, 2.7+(dx == 0)*.7, rc=ST, b=.2, n=6, deep=1.0)
    h.put("Stone", "stone", tri("gable", 3.3, 10.2, 12.1, 6.2, 7.0, C2))
    h.put("Stone_trim", "stone", *[slab("raking", (s*3.65, 10.1), (0, 12.2), .32, 6.0, 7.3+.004*s, C3) for s in (1, -1)], bx("base_cornice", -3.55, 3.55, 9.95, 10.3, 5.4, 7.25, C3))
    # star of David and the two tablets
    for a in (0, 180):
        pts = [(0+.62*sn(a+i*120), 10.95+.62*cs(a+i*120), 7.05) for i in range(3)]
        h.put("Brass", "brass", *[rod("star", p, q, .09, GOLD, round_=1) for p, q in zip(pts, pts[1:]+pts[:1])])
    h.put("Stone_trim", "stone", bx("plinth_t", -.8, .8, 12.3, 12.65, 6.4, 7.1, C3))
    for x in (-.33, .33):
        h.put("Stone_trim", "stone", bx("tablet", x-.31, x+.31, 12.6, 13.45, 6.6, 6.9, C2), cyl("top", [x, 13.45, 6.75], .31, .3, C2, axis="z"))
    for s in (1, -1):
        h.put("Lead_roof", "lead", slab("slope", (s*3.5, 10.2), (0, 12.2), .24, 1.8, 6.25+.004*s, LD))
    h.put("Lead_roof", "lead", bx("flat", -7.9, 7.9, 9.15, 9.45, -6.8, 6.3, LD2))
    Z = -.5
    h.put("Stone", "stone", bx("podium", -4.6, 4.6, 9.2, 10.9, Z-4.6, Z+4.6, C))
    h.put("Stone_trim", "stone", bx("podium_top", -4.8, 4.8, 10.75, 11.05, Z-4.8, Z+4.8, C3))
    drum(h, 0, Z, 10.95, 13.8, 3.9, C2, ST, 8, .95)
    dome(h, 0, Z, 14.0, 3.85, LD, LD2, ribs=12, k=1.05, fin="ball", fs=1.0)
    for x in (-6.3, 6.3):
        for z in (-5.2, 4.7):
            T = walls(h, "Stone", "stone", x-1.3, x+1.3, z-1.3, z+1.3, 9.2, 12.2, C, t=.35)
            for f in (("f", "r") if z > 0 and x > 0 else ("f", "l") if z > 0 else ("b", "r") if x > 0 else ("b", "l")): arch(h, [(T["g"], C)], *face(T, f, x if f in "fb" else z), 9.8, .9, 1.9, rc=ST, b=.17, n=3, pane=GLASS, bars=False, rim=False, sill=False)
            h.put("Stone_trim", "stone", bx("turret_cap", x-1.5, x+1.5, 12.1, 12.45, z-1.5, z+1.5, C3))
            dome(h, x, z, 12.4, 1.3, LD, LD2, ribs=6, k=1.1, fin="ball", fs=.5)
    return h.done("Synagogue 16 m wide: arched windows, three doors under a gable with a Star of David and the two tablets, ribbed central dome, four turrets")


@piece("monastery")
def monastery():
    # cloister 30 x 29 m, tower 19 m
    C, C2, C3, TL = "#cfc0a3", "#ddd0b5", "#ad9d80", ("#b96f4c", "#c9815c")
    ST = (C2, C3)
    h = H()

    def rng(x0, x1, z0, z1, hh, rise, axis, c=C):
        W = walls(h, "Stone", "stone", x0, x1, z0, z1, 0, hh, c, t=.55)
        h.put("Stone_base", "stone", grp("plinth", [bx("o", x0-.2, x1+.2, 0, .7, z0-.2, z1+.2, C3), bx("i", x0+.3, x1-.3, -.2, 1, z0+.3, z1-.3, C3, mode="sub")]))
        L, D = (x1-x0, (z1-z0)/2) if axis == "x" else (z1-z0, (x1-x0)/2)
        gable(h, (x0+x1)/2, (z0+z1)/2, L, D, hh, rise, axis, TL, ("Stone", "stone", c), ov=.55, vo=.3, tv=.32, n=2, mat="terracotta", rl="Terracotta_roof", barge=None)
        return W

    def win(W, f, u, y, w=.8, hh=1.5):
        rect(h, [(W["g"], C)], *face(W, f, u), y, w, hh, ST)

    B = rng(-14.5, 14.5, -14, -7, 9, 3.2, "x")
    for x in (-12, -8.5, -5, 5, 8.5, 12):
        win(B, "f", x, 6.2); win(B, "b", x, 6.0); win(B, "b", x, 2.2)
    for x in (-1.7, 1.7): arch(h, [(B["g"], C)], x, -14, 180, 3.0, 1.1, 3.4, rc=ST, b=.2, n=5, bars=False, rim=False)
    for f in "lr":
        for z in (-12.2, -8.8): win(B, f, z, 6.0); win(B, f, z, 2.2)
    for s, f, inner in ((1, "r", "l"), (-1, "l", "r")):
        R_ = rng(min(s*8.8, s*14), max(s*8.8, s*14), -7.2, 9.8, 6.2, 2.4, "z")
        for z in (-4.4, 0, 4.4, 8.0): win(R_, f, z, 3.8)
        for z in (-2.2, 2.8, 7.0): win(R_, inner, z, 4.2, .7, 1.2)
        for z in (-2.2, 4.4): win(R_, f, z, 1.4, .7, 1.2)
    Fr = rng(-14, 14, 9.2, 13.6, 4.2, 1.8, "x")
    for x in (-11, -7.5, 4, 7.5, 11): win(Fr, "f", x, 1.6, .75, 1.4)
    for x in (-10, -5, 5, 10): win(Fr, "b", x, 1.6, .75, 1.4)
    door(h, [(Fr["g"], C)], -2.5, 13.6, 0, .1, 2.2, 3.4, b=.38, n=9, rc=ST, proud=.2)
    # cloister walks: arcades on all four sides of the court, under lean-to tiles
    for L, cx, cz, ry, back in ((17.8, 0, -4.6, 0, 2.4), (17.8, 0, 6.8, 180, 2.4), (11.6, 6.4, 1.1, -90, 2.4), (11.6, -6.4, 1.1, 90, 2.4)):
        n = int(L/2.3); step = (L-.4)/n
        wall = grp("arcade", [bx("wall", -L/2, L/2, 0, 3.3, -.3, .3, C2)])
        for i in range(n):
            u = -L/2+.2+step*(i+.5); w = step-.55
            wall["children"].append(grp("hole", [bx("low", u-w/2, u+w/2, .9, 2.9-w/2, -.6, .6, C2), cyl("top", [u, 2.9-w/2, 0], w/2, 1.2, C2, axis="z")], mode="sub"))
            h.put("Stone_trim", "stone", turned("capital", [bx("cap", u-step/2-.3, u-step/2+.3, 2.9-w/2-.25, 2.9-w/2+.02, -.4, .4, C3)], cx, 0, cz, ry))
        h.put("Stone", "stone", turned("walk", [wall], cx, 0, cz, ry))
        h.put("Terracotta_roof", "terracotta", turned("lean", [grp("s", [slab("slope", (.8, 3.15), (-back, 4.45), .2, -L/2-.1, L/2+.1, TL[0])], rotate=[0, -90, 0])], cx, 0, cz, ry))
    h.put("Stone_base", "stone", bx("court", -9, 9, 0, .12, -7.2, 9.4, "#b9ad97"))
    h.put("Grass", "grass", *[bx("lawn", x-2.3, x+2.3, .08, .24, z-2.1, z+2.1, "#76914f", round=.1) for x in (-2.9, 2.9) for z in (-1.5, 3.7)])
    h.put("Stone_trim", "stone", ring("well", 0, 1.0, 1.0, .7, C3, at=[0, 0, 1.1]))
    # church tower rising through the back range
    T = walls(h, "Stone", "stone", -3, 3, -13.2, -7.2, 8.5, 18, C2, t=.55)
    for f in "frbl":
        for u in (-1.0, 1.0):
            uu = u if f in "fb" else -10.2+u
            arch(h, [(T["g"], C2)], *face(T, f, uu), 14.4, 1.1, 2.5, rc=ST, b=.2, n=5, pane=None, sill=False, proud=.14)
    h.put("Stone_trim", "stone", bx("belt", -3.25, 3.25, 13.6, 14.0, -13.45, -6.95, C3), bx("eave", -3.3, 3.3, 17.7, 18.15, -13.5, -6.9, C3))
    pyroof(h, 0, -10.2, 3.6, 18.1, 22.6, TL, layer="Terracotta_roof", mat="terracotta", courses=5, lip=.14)
    finial(h, 0, 22.5, -10.2, .8, kind="cross", layer="Iron", mat="iron", c=IRON)
    return h.done("Monastery 29 m: stone ranges with tile roofs round a cloister court with arcaded walks, lawns and well, square church tower")


@piece("hindu_temple_small")
def hindu_temple_small():
    # small north indian temple 8 x 13 m, spire 13 m; sanctum at the back, open porch in front
    S1, S2, S3, DK = "#c99a70", "#dcb189", "#b08056", "#6d4a33"
    h = H()

    def sq(y0, y1, a, c, z, layer="Stone", name="tier", r=.08):
        h.put(layer, "stone", bx(name, -a, a, y0, y1, z-a, z+a, c, round=r))

    def cross(y0, y1, a, c, z, out=.22):
        sq(y0, y1, a, c, z)
        h.put("Stone", "stone", bx("ratha_x", -a-out, a+out, y0+.02, y1-.02, z-a*.45, z+a*.45, c), bx("ratha_z", -a*.45, a*.45, y0+.02, y1-.02, z-a-out, z+a+out, c))

    # platform: moulded plinth and front stairs
    for y0, y1, g, c in ((0, .45, .5, S3), (.42, .8, .25, S1), (.78, 1.0, .4, S2), (.97, 1.3, .15, S1)):
        h.put("Stone", "stone", bx("plinth", -2.9-g, 2.9+g, y0, y1, -6.0-g, 3.9+g, c, round=.1))
    steps(h, "Stone", "stone", 0, 3.95, 2.2, 1.3, 5, S2, run=.38)
    for x in (-1.35, 1.35): h.put("Stone", "stone", grp("cheek", [quad("c", [(-6.1, 0), (-4.0, 0), (-4.0, 1.55), (-6.1, .35)], -.22, .22, S3)], at=[x, 0, 0], rotate=[0, 90, 0]))
    zc = -3.2
    W = walls(h, "Stone", "stone", -2.3, 2.3, zc-2.3, zc+2.3, 1.25, 5.4, S1, t=.55)
    for y0, y1, a, c in ((1.3, 1.7, 2.55, S3), (1.68, 1.95, 2.42, S2), (4.55, 4.85, 2.45, S2), (5.3, 5.65, 2.65, S3), (5.62, 5.95, 2.8, S2)): sq(y0, y1, a, c, zc)
    W["g"]["children"].append(bx("way", -.75, .75, 1.25, 4.0, zc+1.0, zc+3, S1, mode="sub"))
    h.put("Stone", "stone", grp("case", [bx("o", -1.15, 1.15, 1.3, 4.35, zc+2.2, zc+2.5, S2), bx("i", -.75, .75, 1.0, 4.0, zc+1, zc+3, S2, mode="sub")]))
    for f in "rlb":
        u = zc if f in "rl" else 0
        x, z, ry = face(W, f, u)
        h.put("Stone", "stone", turned("niche", [grp("n", [bx("o", -.8, .8, 2.0, 4.0, -.1, .32, S2), bx("i", -.45, .45, 2.3, 3.6, .08, .8, S2, mode="sub")]), bx("sill", -.95, .95, 1.95, 2.2, -.1, .48, S3),
                                                 bx("chajja", -1.0, 1.0, 3.95, 4.2, -.1, .55, S3), pyramid("crest", 0, .1, .7, 4.18, 4.6, S2, B=.2),
                                                 lathe("idol", [0, 0, .2], [[.22, 2.3], [.16, 2.8], [.2, 3.0], [.1, 3.4]], S3)], x, 0, z, ry))
        for du in (-1.55, 1.55): h.put("Stone", "stone", turned("pilaster", [bx("p", du-.22, du+.22, 1.9, 4.6, -.1, .2, S2), bx("pc", du-.3, du+.3, 4.3, 4.55, -.1, .28, S3)], x, 0, z, ry))
    # shikhara: curving tiers with a projecting spine on every side
    y = 5.92; spine = []
    for k in range(13):
        t = k/13; a = 2.35*(1-t**1.6)+.82*t**1.6
        hh = .44-.006*k
        cross(y, y+hh*.72, a, S1 if k % 2 else S2, zc)
        sq(y+hh*.68, y+hh+.02, a*.97, S3, zc)
        if k % 2 == 0 and k < 12:
            for dx, dz in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                h.put("Stone", "stone", ball("corner", [dx*(a-.12), y+hh*.85, zc+dz*(a-.12)], [.42, .3, .42], S2))
        spine.append((a+.2, y+hh*.4))
        y += hh
    spine = [(spine[0][0], 5.95), *spine[2::3], (spine[-1][0]*.95, y)]
    for i in range(4):
        pts = [(r*sn(i*90), q, zc+r*cs(i*90)) for r, q in spine]
        h.put("Stone", "stone", *[rod("spine", a_, b_, .2, S2, round_=1) for a_, b_ in zip(pts, pts[1:])])
    h.put("Stone", "stone", grp("amalaka", [lathe("disc", [0, 0, zc], [[.7, y+.25], [1.2, y+.4], [1.28, y+.55], [1.2, y+.7], [.7, y+.85]], S2),
                                             *[cyl("flute", [1.36*sn(i*22.5), y+.55, zc+1.36*cs(i*22.5)], .17, 1, S3, mode="sub") for i in range(16)]]),
          cyl("neck", [0, y+.14, zc], .72, .34, S3), lathe("kalasha", [0, 0, zc], [[.5, y+.82], [.62, y+1.05], [.3, y+1.25], [.18, y+1.33], [.36, y+1.55], [.3, y+1.68], [.07, y+1.95]], S3))
    finial(h, 0, y+1.8, zc, .35, layer="Brass", c=GOLD)
    # mandapa (hall) and porch on pillars
    def pillar(x, z):
        h.put("Stone", "stone", bx("base", x-.3, x+.3, 1.28, 1.75, z-.3, z+.3, S3), lathe("shaft", [x, 0, z], [[.22, 1.72], [.2, 2.6], [.25, 2.7], [.2, 2.8], [.17, 3.75]], S2),
              bx("cap", x-.3, x+.3, 3.72, 3.95, z-.3, z+.3, S1), bx("bracket", x-.48, x+.48, 3.92, 4.15, z-.2, z+.2, S3), bx("bracket2", x-.2, x+.2, 3.92, 4.15, z-.48, z+.48, S3))

    def phamsana(z, a, y0, n, step, c0):
        h.put("Stone", "stone", bx("beam", -a-.05, a+.05, y0, y0+.45, z-a-.05, z+a+.05, S1))
        h.put("Stone", "stone", pyramid("eave", 0, z, a+.55, y0+.4, y0+.72, S3, top=a))
        y = y0+.7
        for k in range(n):
            b = a*(1-k/(n+.6))
            sq(y, y+step*.55, b, S2 if k % 2 else S1, z)
            sq(y+step*.5, y+step+.02, b*.82, S3, z)
            y += step
        h.put("Stone", "stone", lathe("crown", [0, 0, z], [[a*.3, y-.02], [a*.42, y+.18], [a*.28, y+.35], [.1, y+.42], [.2, y+.62], [.04, y+.9]], S2))

    for x in (-1.9, 1.9):
        for z in (-.55, 1.0): pillar(x, z)
    for x in (-1.25, 1.25): pillar(x, 3.35)
    for x in (-2.0, 2.0): h.put("Stone", "stone", bx("dwarf", x-.12, x+.12, 1.28, 2.2, -.95, 1.0, S1), bx("seat", x-.22, x+.22, 2.15, 2.35, -.95, 1.05, S2))
    phamsana(.15, 2.2, 4.12, 6, .42, S1)
    phamsana(2.85, 1.45, 4.12, 4, .36, S1)
    h.put("Stone", "stone", bx("link", -1.1, 1.1, 4.12, 5.4, zc+2.2, -1.6, S1))
    for name, sd in (("door_left", -1), ("door_right", 1)):
        x = sd*.38
        h.put(f"Wood_{name}", "lumber", grp("leaf", [bx("leaf", x-.37, x+.37, 1.3, 4.0, zc+1.95, zc+2.07, DK), *[bx("panel", x-.24, x+.24, a, b, zc+2.03, zc+2.2, DK, mode="sub") for a, b in ((1.6, 2.5), (2.75, 3.65))]]))
        h.parts[name] = part([f"Wood_{name}"], "hinge", [sd*.75, 0, zc+2.0], [0, 1, 0])
    return h.done("Small Hindu temple 14 m: sandstone platform with stairs, sanctum with niches under a curving ribbed spire, pillared hall and porch with stepped roofs")


@piece("army_base_tent")
def army_base_tent():
    # army frame tent: 5 m wide, 8 m long, eave 1.6, ridge 3.3 m, guy ropes to pegs
    C, C2, C3, RP, WD = "#7d7f58", "#72744f", "#8b8d66", "#b9a67a", "#9a7a4e"
    h = H()
    hw, hl, e, rg = 2.5, 4.0, 1.6, 3.3
    T = "Canvas"
    for s in (1, -1):
        h.put(T, "canvas", slab("roof_low", (s*(hw+.13), e-.02), (s*hw*.52, 2.3), .1, -hl-.12, hl+.12, C),
              slab("roof_high", (s*hw*.54, 2.288), (0, rg-.06), .1, -hl-.125, hl+.125, C),
              slab("wall", (s*(hw+.1), .02), (s*hw, e+.05), .1, -hl, hl, C2),
              slab("flap_edge", (s*(hw+.14), e-.22), (s*(hw+.13), e+.06), .08, -hl-.1, hl+.1, C3))
        for z in (-2.7, -1.35, 0, 1.35, 2.7):
            h.put(T, "canvas", rod("fold", (s*(hw+.1), .05, z), (s*(hw+.08), e-.1, z+.1*s), .055, C, round_=1))
        for z in (-hl, -1.33, 1.33, hl):
            h.put(T, "canvas", rod("seam", (s*(hw+.13), e+.08, z), (s*hw*.52, 2.4, z), .06, C3, round_=1), rod("seam2", (s*hw*.52, 2.4, z), (0, rg+.05, z), .06, C3, round_=1))
    h.put(T, "canvas", rod("ridge", (0, rg+.02, -hl-.12), (0, rg+.02, hl+.12), .1, C3, round_=1))
    pts = [(-hw-.08, .02), (hw+.08, .02), (hw+.03, e), (hw*.52, 2.34), (0, rg), (-hw*.52, 2.34), (-hw-.03, e)]
    for z, door_ in ((hl-.02, True), (-hl+.02, False)):
        g = grp("end", [quad("lower", [pts[0], pts[1], pts[2], pts[6]], z-.055, z+.055, C2), quad("upper", [(-hw-.03, e-.02), (hw+.03, e-.02), (hw*.52, 2.34), (-hw*.52, 2.34)], z-.055, z+.055, C2),
                        quad("peak", [(-hw*.52, 2.32), (hw*.52, 2.32), (0, rg)], z-.055, z+.055, C2)])
        if door_:
            g["children"].append(tri("doorway", .95, -.2, 2.6, z-.4, z+.4, C2, mode="sub"))
        else:
            g["children"].append(bx("vent", -.3, .3, 2.45, 2.75, z-.4, z+.4, C2, mode="sub"))
            h.put(T, "canvas", bx("vent_flap", -.42, .42, 2.66, 2.86, z-.14, z-.03, C3), bx("window_flap", -1.0, 1.0, .75, 1.5, z-.11, z-.02, C3, round=.1))
        h.put(T, "canvas", g)
    for s in (1, -1):
        h.put(T, "canvas", quad("flap", [(s*.9, .03), (s*1.55, .15), (s*.14, 2.4), (s*.02, 2.55)], hl+.0, hl+.13, C3),
              rod("roll", (s*.95, .06, hl+.1), (s*.05, 2.5, hl+.1), .075, C, round_=1))
        h.put("Rope", "rope", rod("tie", (s*1.0, .95, hl+.15), (s*1.55, 1.0, hl+.05), .055, RP))
    for z in (-hl+.2, 0, hl-.6): h.put("Wood", "lumber", rod("pole", (0, 0, z), (0, rg+.22, z), .07, WD))
    for x in (-hw, hw):
        for z in (-hl+.05, -1.33, 1.33, hl-.05): h.put("Wood", "lumber", rod("side_pole", (x*.98, 0, z), (x*.98, e, z), .055, WD))
    for s in (1, -1):
        for z in (-hl, -1.9, 0, 1.9, hl):
            a = (s*(hw+.14), e+.02, z); b = (s*(hw+1.45), .18, z+(.35 if z == hl else -.35 if z == -hl else 0))
            h.put("Rope", "rope", rod("guy", a, b, .075, RP))
            h.put("Wood_peg", "lumber", rod("peg", (b[0]-s*.08, .34, b[2]), (b[0]+s*.12, 0, b[2]), .09, WD))
    for z, d in ((hl, 1), (-hl, -1)):
        for x in (-2.1, 2.1):
            h.put("Rope", "rope", rod("main_guy", (0, rg+.18, z-d*.2), (x, .18, z+d*1.6), .07, RP))
            h.put("Wood_peg", "lumber", rod("peg", (x, .34, z+d*1.52), (x, 0, z+d*1.72), .09, WD))
    DK = "#2b2c20"
    h.put("Canvas_floor", "canvas", bx("groundsheet", -hw+.05, hw-.05, 0, .06, -hl+.05, hl-.08, DK),
          tri("lining", hw-.1, 0, rg-.2, -hl+.03, -hl+.1, DK))
    about, layers, tags = h.done("Army tent 8 m long: olive canvas on poles, open front with tied back flaps, side walls, guy ropes and pegs")
    for l in layers: l["_tag"].pop("hollow", None)
    return about, layers, tags


run(__file__)
