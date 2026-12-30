"""Sheet 18 rows 5-6: large city buildings. Front +z, metres, true size."""
import pathlib, sys, math
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *
from gr_03a import H, turned, quad, hip, gable
OUT.clear()

GLASS, BRASS, STEEL, DSTEEL = "#6c93ad", "#c9a451", "#9aa1a7", "#5d646b"


def done(h, about, **tags):
    out = [layer(n, m, sh, hollow=not n.startswith(("Glass", "Brass", "Concrete_deck")), **kw) for n, (m, kw, sh) in h.L.items()]
    if h.parts: tags["parts"] = h.parts
    return about, out, tags


def body(h, layer_, mat, x0, x1, z0, z1, y0, y1, c, cut_=None, t=.35, hollow=True, open_=False, rnd=None):
    """Block of walls. cut_: {"fr": 3, "fl": 0, ...} chamfers front corners; rnd: {"fr": r} rounds them."""
    def plan(n, x0, x1, z0, z1, a, b, shrink, **k):
        kids = [bx("box", x0, x1, a, b, z0, z1, c)]
        for key, cm in (cut_ or {}).items():
            cm = max(cm-.6*shrink, 0); sx = 1 if key == "fr" else -1; B = 30.0; q = B/2*.7071
            px = (x1 if sx > 0 else x0) - sx*cm/2; pz = z1-cm/2
            kids.append(box("chamfer", P(px+sx*q, (a+b)/2, pz+q), P(B*1.2, b-a+1, B), c, rotate=[0, sx*45, 0], mode="sub"))
        for key, r in (rnd or {}).items():
            r = max(r-shrink, .05); sx = 1 if key == "fr" else -1; px = (x1 if sx > 0 else x0) - sx*r; pz = z1-r
            kids.append(grp("corner", [bx("sq", min(px, px+sx*(r+1)), max(px, px+sx*(r+1)), a-.5, b+.5, pz, pz+r+1, c),
                                       cyl("keep", [px, (a+b)/2, pz], r, b-a+2, c, mode="sub", round=0)], mode="sub"))
        return grp(n, kids, **k)
    g = grp(layer_, [plan("outer", x0, x1, z0, z1, y0, y1, 0)])
    if hollow:
        a, b = (y0-.5, y1+.5) if open_ else (y0+.2, y1-.2)
        g["children"].append(plan("inner", x0+t, x1-t, z0+t, z1-t, a, b, t, mode="sub"))
    h.put(layer_, mat, g)
    return dict(g=g, c=c, x=0, z=0)


def on(n, F, kids, y=0, **k):
    return turned(n, kids, F[0], y, F[1], F[2], **k)


def arr(n, kids, nx=1, sx=0, ny=1, sy=0, **k):
    """Array along a wall (in its own frame), centred on the given x and starting at the given y."""
    if nx*ny == 1: return grp(n, kids, **k)
    return grp(n, kids, at=(0, (ny-1)*sy/2, 0), repeat=lin(nx, ny, 1, sx, sy, 0), **k)


def cut(Ws, F, u, y, w, hh, nx=1, sx=0, ny=1, sy=0, arch=False, deep=1.0):
    for W in Ws:
        kids = [bx("hole", u-w/2, u+w/2, y, y+(hh-w/2 if arch else hh), -deep, .5, W["c"])]
        if arch: kids.append(cyl("top", [u, y+hh-w/2, (.5-deep)/2], w/2, .5+deep, W["c"], axis="z", round=0))
        W["g"]["children"].append(on("cut", F, [arr("holes", kids, nx, sx, ny, sy)], mode="sub"))


def win(h, Ws, F, u, y, w, hh, tc, nx=1, sx=0, ny=1, sy=0, bars=2, rows=1, arch=False, f=.12, sill=True, trim="Stone_trim", tmat="stone", gl="Glass", gc=GLASS):
    """Recessed window(s): holes, frames with mullions, panes and sills, as one array."""
    cut(Ws, F, u, y, w, hh, nx, sx, ny, sy, arch)
    def shape(n, a, y0, y1, z0, z1, c, **k):
        if not arch: return bx(n, u-a, u+a, y0, y1, z0, z1, c, **k)
        return grp(n, [bx("b", u-a, u+a, y0, y1-a, z0, z1, c), cyl("t", [u, y1-a, (z0+z1)/2], a, z1-z0, c, axis="z", round=0)], **k)
    kids = [grp("frame", [shape("rim", w/2+.04, y-.04, y+hh+.04, -.3, .03, tc), shape("open", w/2-f, y+f, y+hh-f, -.8, .5, tc, mode="sub")])]
    kids += [bx("mullion", u-w/2+w*i/bars-f*.4, u-w/2+w*i/bars+f*.4, y+f*.5, y+hh-f*.5, -.24, -.08, tc) for i in range(1, bars)]
    kids += [bx("transom", u-w/2+f*.5, u+w/2-f*.5, y+hh*j/rows-f*.4, y+hh*j/rows+f*.4, -.245, -.075, tc) for j in range(1, rows)]
    if sill: kids.append(bx("sill", u-w/2-.16, u+w/2+.16, y-.2, y, -.2, .18, tc, round=.1))
    h.put(trim, tmat, on("windows", F, [arr("row", kids, nx, sx, ny, sy)]))
    h.put(gl, "clear_glass", on("glass", F, [arr("panes", [shape("pane", w/2-f*.5, y+f*.5, y+hh-f*.5, -.2, -.12, gc)], nx, sx, ny, sy)]))


def curtain(h, Ws, F, u, y, w, hh, nx, ny, tc, m=.18, trim="Aluminium_trim", tmat="aluminium", gl="Glass", gc=GLASS):
    """One glass wall: a hole, its frame, a grid of mullions and transoms, one pane."""
    cut(Ws, F, u, y, w, hh)
    kids = [grp("frame", [bx("rim", u-w/2-.06, u+w/2+.06, y-.06, y+hh+.06, -.3, .06, tc), bx("open", u-w/2+m, u+w/2-m, y+m, y+hh-m, -.8, .5, tc, mode="sub")])]
    if nx > 1: kids.append(arr("mullions", [bx("m", u-m/2, u+m/2, y+m*.5, y+hh-m*.5, -.24, -.04, tc)], nx-1, w/nx))
    if ny > 1: kids.append(grp("transoms", [arr("t", [bx("t", u-w/2+m*.5, u+w/2-m*.5, y+hh/ny-m/2, y+hh/ny+m/2, -.245, -.035, tc)], 1, 0, ny-1, hh/ny)]))
    h.put(trim, tmat, on("curtain", F, kids))
    h.put(gl, "clear_glass", on("glass", F, [bx("pane", u-w/2+m*.5, u+w/2-m*.5, y+m*.5, y+hh-m*.5, -.2, -.12, gc)]))


def door(h, Ws, F, u, y, w, hh, c, tc, name="door", hinge=-1, glazed=True, trim="Stone_trim", tmat="stone", frame=True, step=True):
    """One leaf with frame and handle, hinged at its left (-1) or right (1) edge."""
    cut(Ws, F, u, y, w, hh)
    a = w/2-.08; top = hh-.08
    if frame: h.put(trim, tmat, on("case", F, [grp("case", [bx("rim", u-w/2-.1, u+w/2+.1, y, y+hh+.12, -.35, .08, tc), bx("open", u-a, u+a, y-.3, y+top, -.8, .5, tc, mode="sub")])]))
    leaf = [bx("leaf", u-a-.01, u+a+.01, y+.02, y+top+.01, -.22, -.1, c)]
    if glazed: leaf.append(bx("light", u-a+.16, u+a-.16, y+top*.3, y+top-.18, -.6, .3, c, mode="sub"))
    h.put(f"Steel_{name}", "steel", on("leaf", F, [grp("leaf", leaf)]))
    if glazed: h.put(f"Glass_{name}", "clear_glass", on("light", F, [bx("light", u-a+.14, u+a-.14, y+top*.3-.02, y+top-.16, -.19, -.13, GLASS)]))
    hx = u - hinge*(a-.14)
    h.put(f"Brass_{name}", "brass", on("handle", F, [bx("bar", hx-.035, hx+.035, y+.9, y+1.35, -.06, .0, BRASS), bx("post", hx-.03, hx+.03, y+.95, y+1.3, -.12, -.04, BRASS)]))
    if step and y > .02: h.put("Stone_step", "stone", on("step", F, [bx("step", u-w/2-.3, u+w/2+.3, 0, y, -.15, .55, "#a9a49c", round=.1)]))
    lx, lz, ry = u + hinge*a, -.16, F[2]
    h.parts[name] = part([n for n in h.L if n.endswith("_"+name)], "hinge", [F[0]+lx*cs(ry)+lz*sn(ry), y, F[1]-lx*sn(ry)+lz*cs(ry)], [0, 1, 0])


def double(h, Ws, F, u, y, w, hh, c, tc, **k):
    door(h, Ws, F, u-w/2, y, w, hh, c, tc, name="door", hinge=-1, **k)
    door(h, Ws, F, u+w/2, y, w, hh, c, tc, name="door_right", hinge=1, **k)


def rect(x0, x1, z0, z1):
    return dict(f=((x0+x1)/2, z1, 0), b=((x0+x1)/2, z0, 180), r=(x1, (z0+z1)/2, 90), l=(x0, (z0+z1)/2, -90))


def chamface(x0, x1, z1, c, side="fr"):
    sx = 1 if side == "fr" else -1
    return ((x1 if sx > 0 else x0) - sx*c/2, z1-c/2, sx*45)


def flat(h, x0, x1, z0, z1, y, roof, par, cope, cut_=None, ph=.7, layer_="Stone", mat="stone", rnd=None):
    """Flat roof: slab, parapet and proud coping."""
    body(h, "Concrete_roof", "concrete", x0+.15, x1-.15, z0+.15, z1-.15, y-.25, y+.05, roof, cut_=cut_, rnd=rnd, hollow=False)
    body(h, f"{layer_}_parapet", mat, x0-.08, x1+.08, z0-.08, z1+.08, y-.2, y+ph, par, cut_=cut_, rnd=rnd, t=.45, open_=True)
    body(h, f"{layer_}_coping", mat, x0-.25, x1+.25, z0-.25, z1+.25, y+ph-.06, y+ph+.22, cope, cut_=cut_, rnd=rnd, t=.7, open_=True)


def belt(h, x0, x1, z0, z1, y0, y1, c, out=.15, cut_=None, rnd=None, layer_="Stone_belt", mat="stone", t=.3):
    body(h, layer_, mat, x0-out, x1+out, z0-out, z1+out, y0, y1, c, cut_=cut_, rnd=rnd, t=out+t, open_=True)


# ---------------------------------------------------------------- tv station

@piece("tv_station")
def tv_station():
    # broadcast house 20 x 14 m, roof 10.5 m, dish and camera to 17 m
    WH, GY, GL, MET, DK = "#dddcd6", "#a7a9a8", "#5b86a8", "#c8ccd0", "#4c5158"
    h = H()
    W = body(h, "Concrete", "concrete", -10, 10, -7, 7, 0, 10.4, WH); F = rect(-10, 10, -7, 7)
    flat(h, -10, 10, -7, 7, 10.4, GY, WH, "#ecebe6", layer_="Concrete", mat="concrete", ph=.5)
    belt(h, -10, 10, -7, 7, 0, .7, GY, layer_="Concrete_base", mat="concrete")
    for u in (-6.4, 6.4):
        curtain(h, (W,), F["f"], u, 6.0, 6.2, 3.5, 6, 3, WH)
        curtain(h, (W,), F["f"], u, 1.0 if u > 0 else 4.0, 6.2, 3.4 if u > 0 else 1.4, 6, 2 if u > 0 else 1, WH)
    for f in "lr":
        for y in (1.2, 6.0): curtain(h, (W,), F[f], 0, y, 11.6, 3.4, 9, 2, WH)
    curtain(h, (W,), F["b"], 0, 6.0, 17, 3.0, 11, 2, WH)
    win(h, (W,), F["b"], 2.5, 1.5, 1.8, 1.8, WH, nx=4, sx=2.6, trim="Aluminium_trim", tmat="aluminium")
    door(h, (W,), F["b"], -6.5, .1, 1.2, 2.3, DK, WH, name="backdoor", glazed=False, trim="Aluminium_trim", tmat="aluminium")
    # round glass stair tower at the front
    tz, r = 6.6, 2.8
    h.put("Glass_tower", "clear_glass", cyl("drum", [0, 5.6, tz], r-.1, 11.0, GL, round=0))
    for y, t in ((.35, .7), (3.9, .5), (7.4, .35), (11.2, .5)):
        h.put("Concrete_tower", "concrete", ring("band", y-t/2, y+t/2, r+.1, r-.35, WH, at=[0, 0, tz]))
    h.put("Concrete_tower", "concrete", lathe("cap", [0, 11.35, tz], [[r+.2, 0], [r+.2, .2], [r*.6, .55], [.05, .7]], WH))
    h.put("Aluminium_trim", "aluminium", grp("fins", [bx("fin", -.08, .08, .5, 11.2, r-.2, r+.02, MET)], at=[0, 0, tz], repeat=rad(16, 0)))
    double(h, (W,), F["f"], -5.6, .1, 1.1, 2.6, DK, MET, trim="Aluminium_trim", tmat="aluminium")
    h.put("Concrete_porch", "concrete", bx("hood", -8.0, -3.2, 2.9, 3.35, 6.9, 9.0, WH, round=.1), bx("post", -7.85, -7.55, 0, 3.0, 8.55, 8.85, WH), bx("post2", -3.65, -3.35, 0, 3.0, 8.55, 8.85, WH))
    # roof: big dish on a lattice mast
    y = 10.45
    h.put("Steel_mast", "steel", *[rod("leg", (-5+sx*1.3, y, -1+sz*1.3), (-5+sx*.35, y+2.9, -1+sz*.35), .16, DSTEEL) for sx in (-1, 1) for sz in (-1, 1)],
          *[rod("brace", (-5-sx*.85, y+1.3, -1+sz*.85), (-5+sx*.85, y+1.3, -1+sz*.85), .1, DSTEEL) for sx, sz in ((1, 1), (1, -1))],
          bx("head", -5.45, -4.55, y+2.7, y+3.3, -1.45, -.55, DSTEEL), rod("neck", (-5, y+3.0, -1), (-5, y+3.9, -.6), .3, DSTEEL))
    prof = [[.3, 0], [1.3, .22], [2.2, .7], [2.85, 1.35]]
    h.put("Aluminium_dish", "aluminium", grp("dish", [grp("bowl", [lathe("out", [0, 0, 0], prof, "#e3e5e6"), lathe("in", [0, .2, 0], [[.1, 0], [1.2, .2], [2.1, .7], [2.95, 1.6]], "#e3e5e6", mode="sub")]),
                                             *[rod("arm", (2.6*math.cos(a), 1.15, 2.6*math.sin(a)), (0, 2.3, 0), .09, MET) for a in (.5, 2.6, 4.7)], cyl("feed", [0, 2.3, 0], .24, .45, DK), rod("stem", (0, .1, 0), (0, 2.2, 0), .09, MET)],
                                             at=[-5, y+3.9, -.65], rotate=[42, -20, 0]))
    h.put("Aluminium_dish2", "aluminium", grp("dish", [grp("bowl", [lathe("out", [0, 0, 0], [[.15, 0], [.7, .14], [1.25, .55]], "#e3e5e6"), lathe("in", [0, .13, 0], [[.05, 0], [.65, .13], [1.3, .6]], "#e3e5e6", mode="sub")]),
                                              rod("stem", (0, .05, 0), (0, 1.0, 0), .08, MET), ball("feed", [0, 1.0, 0], .28, DK)], at=[-.3, y+1.5, 2.0], rotate=[50, 15, 0]))
    h.put("Steel_mast", "steel", rod("post2", (-.3, y, 2.0), (-.3, y+1.6, 2.0), .17, DSTEEL))
    # studio camera on a tripod
    cx, cz = 5.0, -.3
    h.put("Steel_tripod", "steel", *[rod("leg", (cx+1.5*math.sin(a), y+.1, cz+1.5*math.cos(a)), (cx, y+2.5, cz), .16, DK) for a in (0, 2.09, 4.19)],
          cyl("head", [cx, y+2.7, cz], .45, .5, DK), *[ball("foot", [cx+1.5*math.sin(a), y+.15, cz+1.5*math.cos(a)], .45, DK) for a in (0, 2.09, 4.19)])
    h.put("Plastic_camera", "plastic", turned("cam", [bx("body", -1.1, 1.1, 0, 1.9, -1.7, 1.4, DK, round=.2), bx("panel", -1.2, -1.0, .35, 1.5, -1.0, .7, "#6a717a", round=.2),
                                                      cyl("lens", [0, 1.0, 1.95], .62, 1.3, "#33373d", axis="z"), grp("hood", [bx("o", -1.0, 1.0, .1, 1.9, 2.4, 3.3, "#33373d", round=.1), bx("i", -.75, .75, .35, 1.65, 2.6, 4, "#33373d", mode="sub")]),
                                                      bx("finder", -1.75, -1.0, 1.3, 2.0, -1.9, -.6, "#6a717a", round=.2), bx("h1", -.14, .14, 1.8, 2.5, -1.2, -.9, DK), bx("h2", -.14, .14, 1.8, 2.5, .7, 1.0, DK),
                                                      bx("handle", -.17, .17, 2.3, 2.62, -1.3, 1.15, DK, round=.4), cyl("mic", [0, 2.75, 1.3], .26, 1.8, "#5a5f66", axis="z", round=.5)], cx, y+2.85, cz, 40))
    h.put("Glass_lens", "clear_glass", turned("lens", [cyl("l", [0, 1.0, 2.62], .55, .12, "#3f7fa8", axis="z")], cx, y+2.85, cz, 40))
    return done(h, "TV station 20 m: glass wings, round glazed stair tower, entrance porch; satellite dishes and a studio camera on the roof", setting=["city"])


# ---------------------------------------------------------------- corner blocks

def arches(h, Ws, F, u, w, hh, n, sx, tc, y=.7, hood=None):
    win(h, Ws, F, u, y, w, hh, tc, nx=n, sx=sx, arch=True, bars=3, rows=1, f=.14)
    h.put("Stone_arch", "stone", on("arch", F, [arr("arches", [grp("a", [cyl("o", [u, y+hh-w/2, 0], w/2+.32, .28, tc, axis="z", round=0), cyl("i", [u, y+hh-w/2, 0], w/2+.02, 1, tc, axis="z", mode="sub", round=0),
                                                                          bx("low", u-w, u+w, y-2, y+hh-w/2, -1, 1, tc, mode="sub")])], n, sx)]))
    if hood: h.put("Canvas", "canvas", on("hood", F, [arr("hoods", [grp("h", [cyl("o", [u, y+hh-w/2-.1, .05], w/2+.12, .9, hood, axis="z", round=.05), bx("low", u-w, u+w, y-3, y+hh-w/2-.1, -1, 2, hood, mode="sub"),
                                                                              cyl("in", [u, y+hh-w/2-.35, .05], w/2+.05, 2, hood, axis="z", mode="sub", round=0), bx("back", u-w, u+w, y, y+hh+1, -1.5, 0, hood, mode="sub")])], n, sx)]))


def pilasters(h, F, us, y0, y1, c, w=.45, out=.16, layer_="Stone_pilaster"):
    for u in us: h.put(layer_, "stone", on("pil", F, [bx("p", u-w/2, u+w/2, y0, y1, -.1, out, c)]))


@piece("newspaper_office")
def newspaper_office():
    # corner press house 17 x 14 m, three storeys 13 m, paper and press roll to 18 m
    ST, ST2, TR, BASE, FR = "#d3b48c", "#e4cda6", "#ead9b8", "#bd9d77", "#6a4a34"
    h = H(); x0, x1, z0, z1, c = -8.5, 8.5, -7, 7, 4.6; cm = {"fr": c}
    W = body(h, "Stone", "stone", x0, x1, z0, z1, 0, 12.6, ST, cut_=cm); Ws = (W,)
    fr, bk, lf, rt, ch = (x0+(17-c)/2, z1, 0), (0, z0, 180), (x0, 0, -90), (x1, z0+(14-c)/2, 90), chamface(x0, x1, z1, c)
    belt(h, x0, x1, z0, z1, 0, .7, BASE, .18, cm, layer_="Stone_base")
    belt(h, x0, x1, z0, z1, 4.35, 4.85, TR, .28, cm); belt(h, x0, x1, z0, z1, 11.7, 12.2, TR, .2, cm)
    flat(h, x0, x1, z0, z1, 12.6, "#b5a894", ST2, TR, cut_=cm, ph=.8)
    for F, n, L in ((fr, 3, 12.4), (lf, 3, 14), (rt, 2, 9.4), (bk, 4, 17)):
        sx = L/n
        arches(h, Ws, F, 0, 2.6, 3.3, n, sx, TR)
        win(h, Ws, F, -.65, 5.6, 1.05, 2.2, FR, nx=n, sx=sx, ny=2, sy=3.1, bars=1, rows=2, f=.09, trim="Wood_frame", tmat="lumber")
        win(h, Ws, F, .65, 5.6, 1.05, 2.2, FR, nx=n, sx=sx, ny=2, sy=3.1, bars=1, rows=2, f=.09, trim="Wood_frame", tmat="lumber")
        pilasters(h, F, [-L/2+.3+i*(L-.6)/n for i in range(n+1)], .5, 11.8, ST2, .5)
    double(h, Ws, ch, 0, .15, 1.15, 2.9, FR, TR)
    h.put("Canvas", "canvas", on("hood", ch, [grp("h", [cyl("o", [0, 3.15, .1], 1.55, 1.1, "#8a6a50", axis="z"), bx("low", -3, 3, 0, 3.15, -1, 2, "#8a6a50", mode="sub"), cyl("in", [0, 2.9, .1], 1.45, 3, "#8a6a50", axis="z", mode="sub"), bx("bk", -3, 3, 2, 6, -2, 0, "#8a6a50", mode="sub")])]))
    for u in (-.65, .65): win(h, Ws, ch, u, 5.6, 1.05, 2.2, FR, ny=2, sy=3.1, bars=1, rows=2, f=.09, trim="Wood_frame", tmat="lumber")
    pilasters(h, ch, (-2.6, 2.6), .5, 11.8, ST2, .5)
    h.put("Stone_crest", "stone", on("crest", ch, [bx("base", -1.8, 1.8, 13.3, 14.1, -.5, .2, TR, round=.1), cyl("arc", [0, 14.05, -.15], .8, .6, TR, axis="z"), cyl("boss", [0, 13.8, .2], .4, .2, BASE, axis="z")]))
    # the folded newspaper: thick sheets leaning back, with plain blocks and bars
    PAP, INK = "#f0ede2", "#7c7a76"
    def sheet(n, z, dx, dy): return bx(n, -3.0+dx, 3.0+dx, 0+dy, 4.6+dy, z-.14, z+.14, PAP, round=.1)
    paper = [sheet("front", 0, 0, 0), sheet("mid", -.3, .25, .12), sheet("rear", -.6, .5, .24),
             bx("fold", -3.05, 3.55, 0, .3, -.72, .12, PAP, round=.6)]
    inks = [bx("head", -2.5, 2.5, 3.6, 4.15, .1, .2, INK), bx("pic", -2.5, -.2, 1.5, 3.25, .1, .19, "#9fa7ad")] + [bx("col", .2, 2.5, v, v+.22, .1, .18, INK) for v in (1.55, 2.0, 2.45, 2.95)] + [bx("low", -2.5, 2.5, v, v+.22, .1, .18, INK) for v in (.55, 1.0)]
    h.put("Paper", "paper", turned("news", paper, -3.6, 12.6, -.6, 25))
    h.put("Paper_ink", "paper", turned("ink", inks, -3.6, 12.6, -.6, 25))
    press = [bx("cheek", -2.05, -1.65, 0, 2.6, -1.0, 1.0, "#6d7176", round=.3), bx("cheek2", 1.65, 2.05, 0, 2.6, -1.0, 1.0, "#6d7176", round=.3),
             bx("bed", -2.0, 2.0, 0, .5, -1.1, 1.1, "#54585d"), cyl("low", [0, 1.0, .3], .55, 3.8, "#8c9298", axis="x"),
             cyl("hub", [2.15, 2.6, -.2], .75, .3, "#3f4247", axis="x"), cyl("hubcap", [2.34, 2.6, -.2], .3, .2, "#a9aeb4", axis="x")]
    h.put("Iron_press", "cast_iron", turned("press", press, 3.6, 12.6, -2.0, -30))
    h.put("Paper", "paper", turned("roll", [cyl("roll", [0, 2.6, -.2], 1.25, 3.3, PAP, axis="x"), cyl("core", [0, 2.6, -.2], .35, 3.7, "#b59a74", axis="x"),
                                            bx("web", -1.55, 1.55, .9, 2.7, .84, 1.04, PAP, round=.3), bx("web2", -1.55, 1.55, .8, 1.02, .9, 2.0, PAP, round=.3),
                                            bx("tail", -1.55, 1.55, 0, 1.0, 1.82, 2.02, PAP, round=.3)], 3.6, 12.6, -2.0, -30))
    return done(h, "Newspaper office 17 m: stone corner block with arched ground windows and a cut entrance corner, a folded newspaper and a press roll on the roof", setting=["city"])


@piece("department_store")
def department_store():
    # six storey store 24 x 18 m, parapet 23 m, roof houses to 25.5 m
    ST, ST2, TR, BASE, FR, AW = "#ddc7a0", "#e8d6b2", "#f0e2c3", "#c3a780", "#5d4a3a", "#8b6446"
    h = H(); x0, x1, z0, z1, c = -12, 12, -9, 9, 5.6; cm = {"fr": c}
    W = body(h, "Stone", "stone", x0, x1, z0, z1, 0, 22.4, ST, cut_=cm, t=.45); Ws = (W,)
    fr, bk, lf, rt, ch = (x0+(24-c)/2, z1, 0), (0, z0, 180), (x0, 0, -90), (x1, z0+(18-c)/2, 90), chamface(x0, x1, z1, c)
    belt(h, x0, x1, z0, z1, 0, .8, BASE, .2, cm, layer_="Stone_base")
    belt(h, x0, x1, z0, z1, 4.9, 5.7, TR, .35, cm); belt(h, x0, x1, z0, z1, 18.2, 18.7, TR, .3, cm); belt(h, x0, x1, z0, z1, 21.5, 22.2, TR, .5, cm)
    flat(h, x0, x1, z0, z1, 22.4, "#c2b59f", ST2, TR, cut_=cm, ph=.9)
    for F, n, L in ((fr, 4, 18.0), (lf, 4, 18.0), (rt, 3, 12.0), (bk, 5, 23.0)):
        sx = L/n
        arches(h, Ws, F, 0, 3.2, 3.7, n, sx, TR, y=.85, hood=AW if F != bk else None)
        for u in (-.72, .72):
            win(h, Ws, F, u, 6.5, 1.15, 2.3, FR, nx=n, sx=sx, ny=4, sy=3.0, bars=1, rows=2, f=.09, sill=False, trim="Wood_frame", tmat="lumber")
            win(h, Ws, F, u, 19.3, 1.15, 1.7, FR, nx=n, sx=sx, bars=1, f=.09, trim="Wood_frame", tmat="lumber")
        pilasters(h, F, [-L/2+.35+i*(L-.7)/n for i in range(n+1)], .5, 21.6, ST2, .65, .25)
        h.put("Stone_sill", "stone", on("sills", F, [arr("sills", [bx("s", -1.45, 1.45, 6.2, 6.5, -.1, .24, TR)], n, sx, 4, 3.0)]))
    double(h, Ws, ch, 0, .15, 1.3, 3.0, FR, TR)
    h.put("Canvas", "canvas", on("hood", ch, [bx("top", -2.4, 2.4, 3.35, 3.75, -.1, 1.7, AW, round=.15), bx("val", -2.4, 2.4, 2.95, 3.4, 1.5, 1.7, AW, round=.1)]))
    for u in (-.72, .72): win(h, Ws, ch, u, 6.5, 1.15, 2.3, FR, ny=4, sy=3.0, bars=1, rows=2, f=.09, trim="Wood_frame", tmat="lumber")
    win(h, Ws, ch, 0, 19.3, 2.3, 1.7, FR, bars=3, trim="Wood_frame", tmat="lumber")
    pilasters(h, ch, (-3.2, 3.2), .5, 21.6, ST2, .65, .25)
    h.put("Stone_crest", "stone", on("crest", ch, [bx("base", -2.5, 2.5, 23.2, 24.2, -.6, .25, TR, round=.1), cyl("arc", [0, 24.1, -.2], 1.1, .7, TR, axis="z"), cyl("boss", [0, 23.9, .25], .55, .25, BASE, axis="z"),
                                                   ball("k", [-2.2, 24.35, -.2], .6, TR), ball("k2", [2.2, 24.35, -.2], .6, TR)]))
    for x, z in ((-8, -4), (7, -4.5)):
        body(h, "Stone_penthouse", "stone", x-2, x+2, z-1.8, z+1.8, 22.3, 25.0, ST)
        belt(h, x-2, x+2, z-1.8, z+1.8, 24.9, 25.3, TR, .2)
        h.put("Concrete_roof", "concrete", bx("lid", x-1.9, x+1.9, 25.0, 25.2, z-1.7, z+1.7, "#c2b59f"))
    return done(h, "Department store 24 m: six storey stone block with arched shop windows under brown hoods, rows of tall windows, cut entrance corner with a crest", setting=["city"])


# ---------------------------------------------------------------- shopping mall

@piece("shopping_mall")
def shopping_mall():
    # mall 48 x 28 m, wings 13 m, glass vault 19 m
    WH, GL, MET, RD, GY = "#e6e2d8", "#7fb0cc", "#d5dade", "#c97f64", "#b9b6ae"
    h = H()
    for sg, side in ((-1, "l"), (1, "r")):
        x0, x1 = sorted((sg*5.0, sg*24.0)); z0, z1 = -13, 9
        W = body(h, "Concrete", "concrete", x0, x1, z0, z1, 0, 12.6, WH, t=.5); F = rect(x0, x1, z0, z1)
        for y, n in ((.6, 2), (5.2, 2), (9.2, 2)):
            hh = 3.3 if y < 1 else 2.8
            curtain(h, (W,), F["f"], -sg*0, y, 17.6, hh, 8, 1, MET, .24)
            curtain(h, (W,), F[side], 0, y, 20.6, hh, 9, 1, MET, .24)
            curtain(h, (W,), F["b"], 0, y, 17.6, hh, 8, 1, MET, .24)
        for y in (4.6, 8.55): belt(h, x0, x1, z0, z1, y-.15, y+.3, "#f2efe6", .35, layer_="Concrete_belt", mat="concrete")
        belt(h, x0, x1, z0, z1, 4.0, 4.35, RD, .42, layer_="Enamel_stripe", mat="enamel")
        flat(h, x0, x1, z0, z1, 12.6, GY, WH, "#f2efe6", layer_="Concrete", mat="concrete", ph=.6)
    body(h, "Concrete_hall", "concrete", -5.4, 5.4, -13.2, 9, 0, 12.4, WH, t=.5)
    H_ = h.L["Concrete_hall"][2][-1]
    W_ = dict(g=H_, c=WH)
    curtain(h, (W_,), (0, -13.2, 180), 0, .6, 8.6, 11, 5, 4, MET, .24)
    # glass barrel vault over the hall
    def half(n, r, y, z0, z1, c): return grp(n, [cyl("c", [0, y, (z0+z1)/2], r, z1-z0, c, axis="z", round=0), bx("low", -r-1, r+1, y-r-1, y, z0-1, z1+1, c, mode="sub")])
    h.put("Glass_vault", "clear_glass", half("vault", 5.9, 12.6, -13, 9.6, GL))
    for z in [-13+i*3.77 for i in range(7)]:
        h.put("Aluminium_vault", "aluminium", grp("rib", [half("o", 6.2, 12.6, z-.15, z+.15, MET), cyl("i", [0, 12.6, z], 5.75, 1, MET, axis="z", mode="sub", round=0)]))
    for a in (30, 60, 90, 120, 150):
        h.put("Aluminium_vault", "aluminium", rod("purlin", (5.95*cs(a), 12.6+5.95*sn(a), -13), (5.95*cs(a), 12.6+5.95*sn(a), 9.6), .15, MET))
    for x in (-5.9, 5.9): h.put("Aluminium_vault", "aluminium", bx("eave", x-.3, x+.3, 12.4, 12.9, -13, 9.7, MET))
    # round glass front
    z = 9.0; r = 5.9
    h.put("Glass_drum", "clear_glass", cyl("drum", [0, 6.3, z], r, 12.6, GL, round=0))
    h.put("Glass_drum", "clear_glass", grp("cap", [ball("dome", [0, 12.6, z+.4], [2*r, 2*r, 2.4], GL), bx("low", -8, 8, 4, 12.6, z-6, z+6, GL, mode="sub")]))
    for y in (8.55, 12.55): h.put("Concrete_belt", "concrete", ring("band", y-.2, y+.2, r+.2, r-.4, "#f2efe6", at=[0, 0, z]))
    h.put("Aluminium_drum", "aluminium", grp("mull", [bx("m", -.12, .12, 0, 12.6, r-.2, r+.1, MET)], at=[0, 0, z], repeat=rad(20, 0)))
    for a in (-60, -20, 20, 60):
        h.put("Aluminium_drum", "aluminium", bent("arc", [(math.sin(math.radians(a))*r*(1 if k < 1 else math.cos(k*.5)), 12.6+r*math.sin(k*.5), z+.4+1.2*math.cos(math.radians(a))*math.cos(k*.5)) for k in (0, 1, 2, 3)], .14, MET, f=1.2))
    h.put("Concrete_canopy", "concrete", cyl("canopy", [0, 4.2, z+1.6], 6.3, .8, "#f2efe6", round=.15), cyl("top", [0, 4.75, z+1.6], 5.6, .45, WH, round=.2), cyl("floor", [0, .15, z+2.0], 7.4, .3, GY, round=.2))
    h.put("Glass_lobby", "clear_glass", grp("lobby", [cyl("o", [0, 2.05, z+1.4], 5.2, 3.6, GL, round=0), cyl("i", [0, 2.05, z+1.4], 5.0, 5, GL, mode="sub", round=0), bx("gap", -1.6, 1.6, .3, 3.3, z+4, z+8, GL, mode="sub")]))
    h.put("Aluminium_lobby", "aluminium", grp("posts", [bx("p", -.1, .1, .25, 3.9, 5.05, 5.3, MET)], at=[0, 0, z+1.4], repeat=rad(18, 0)))
    for sg, nm in ((-1, "door"), (1, "door_right")):
        x = sg*.78; zz = z+6.5
        h.put(f"Glass_{nm}", "clear_glass", bx("leaf", x-.72, x+.72, .35, 3.2, zz-.05, zz+.05, "#9cc6dc"))
        h.put(f"Steel_{nm}", "steel", grp("frame", [bx("o", x-.77, x+.77, .3, 3.3, zz-.1, zz+.1, DSTEEL), bx("i", x-.65, x+.65, .45, 3.15, zz-1, zz+1, DSTEEL, mode="sub")]), bx("bar", x-sg*.55-.06, x-sg*.55+.06, 1.1, 1.9, zz, zz+.22, MET))
        h.parts[nm] = part([f"Glass_{nm}", f"Steel_{nm}"], "hinge", [sg*1.5, .3, zz], [0, 1, 0])
    h.put("Steel_frame", "steel", *[bx("jamb", x-.14, x+.14, .25, 4.0, z+6.3, z+6.65, MET) for x in (-1.68, 1.68)], bx("head", -1.8, 1.8, 3.3, 3.9, z+6.25, z+6.65, MET))
    h.put("Concrete_roofbox", "concrete", bx("plant", 14, 20, 12.5, 14.8, -9, -4, WH, round=.1), bx("plant2", 15, 18, 14.7, 15.6, -8, -5, GY, round=.1))
    return done(h, "Shopping mall 48 m: two glazed three storey wings, a glass barrel vault and round glass front over a curved entrance", setting=["city"])


# ---------------------------------------------------------------- convenience store

@piece("convenience_store")
def convenience_store():
    # corner shop 11 x 9 m, parapet 4.6 m, basket on the roof to 8.5 m
    WH, BASE, GR, YE, RD, FR = "#f1efe8", "#c4aa92", "#3f9d62", "#f2bd35", "#d9473d", "#4f7da0"
    h = H(); x0, x1, z0, z1, c = -5.5, 5.5, -4.5, 4.5, 3.4; cm = {"fr": c}
    W = body(h, "Plaster", "plaster", x0, x1, z0, z1, 0, 4.0, WH, cut_=cm, t=.25); Ws = (W,)
    fr, bk, lf, rt, ch = (x0+(11-c)/2, z1, 0), (0, z0, 180), (x0, 0, -90), (x1, z0+(9-c)/2, 90), chamface(x0, x1, z1, c)
    belt(h, x0, x1, z0, z1, 0, .55, BASE, .1, cm, layer_="Brick_base", mat="brick")
    for y, col, o in ((3.3, RD, .14), (3.52, YE, .17), (3.82, "#e98a2e", .14), (4.04, GR, .2)):
        belt(h, x0, x1, z0, z1, y, y+.24, col, o, cm, layer_="Enamel_stripes", mat="enamel")
    flat(h, x0, x1, z0, z1, 4.3, "#b9b2a6", WH, "#e9e6de", cut_=cm, ph=.3, layer_="Plaster", mat="plaster")
    win(h, Ws, fr, 0, .85, 5.2, 2.15, FR, bars=4, rows=3, f=.1, trim="Aluminium_frame", tmat="aluminium")
    win(h, Ws, rt, 0, .85, 4.2, 2.15, FR, bars=3, rows=3, f=.1, trim="Aluminium_frame", tmat="aluminium")
    win(h, Ws, lf, -.5, .85, 5.0, 2.15, FR, bars=4, rows=2, f=.1, trim="Aluminium_frame", tmat="aluminium")
    win(h, Ws, bk, 2.2, 1.4, 1.5, 1.2, FR, trim="Aluminium_frame", tmat="aluminium")
    door(h, Ws, bk, -1.8, .12, 1.1, 2.3, "#8b939a", WH, name="backdoor", glazed=False, trim="Aluminium_frame", tmat="aluminium")
    double(h, Ws, ch, 0, .1, 1.1, 2.65, "#dfe2e4", "#c9ced2", trim="Aluminium_frame", tmat="aluminium")
    h.put("Enamel_sign", "enamel", on("sign", ch, [cyl("rim", [0, 3.95, .28], .95, .3, RD, axis="z", round=.3), cyl("face", [0, 3.95, .42], .72, .14, WH, axis="z", round=.2),
                                               # a paper bag
                                               bx("bag", -.32, .32, 3.52, 4.15, .42, .55, YE, round=.15), grp("h", [torus("t", [0, 4.15, .5], .2, .055, "#e98a2e", axis="z")])]))
    for u, col in ((-2.45, "#3f79c0"), (-1.8, RD), (1.8, GR), (2.45, "#e98a2e")):
        h.put("Plastic_bins", "plastic", on("bin", ch, [cyl("can", [u, .55, .5], .3, 1.1, col, round=.15), cyl("lid", [u, 1.17, .5], .33, .18, col, round=.5), cyl("knob", [u, 1.3, .5], .12, .14, "#44484d", round=.3)]))
    h.put("Stone_apron", "stone", on("apron", ch, [bx("a", -2.9, 2.9, 0, .1, -.1, .9, "#a9a49c")]))
    # basket of shopping
    R, y = "#d6423a", 4.3
    basket = [grp("tub", [bx("o", -2.5, 2.5, 0, 2.1, -1.7, 1.7, R, round=.15, cone=0), bx("i", -2.2, 2.2, .3, 3, -1.4, 1.4, R, mode="sub"),
                          grp("slots", [bx("s", -.17, .17, .45, 1.55, -3, 3, R)], mode="sub", repeat=lin(6, 1, 1, .74, 0, 0)),
                          grp("slots2", [bx("s", -4, 4, .45, 1.55, -.17, .17, R)], mode="sub", repeat=lin(1, 1, 4, 0, 0, .7))]),
              grp("rim", [bx("o", -2.7, 2.7, 1.95, 2.3, -1.9, 1.9, R, round=.2), bx("i", -2.25, 2.25, 1, 3, -1.45, 1.45, R, mode="sub")])]
    h.put("Plastic_basket", "plastic", turned("basket", basket, -.5, y, -.4, 12))
    h.put("Plastic_handle", "plastic", turned("handle", [bent("h", [(-2.45, 2.1, 0), (-1.5, 3.7, -.6), (1.0, 3.7, -.6), (1.9, 2.1, 0)], .17, "#4a4f57", f=.7)], -.5, y, -.4, 12))
    goods = []
    h.put("Bread", "bread", turned("loaves", [spl("bag1", [[.6, .5, -.3, .3], [1.3, 2.3, -.2, .42], [2.0, 3.9, -.1, .3]], "#e2a04f"), spl("bag2", [[0, .5, .4, .3], [.5, 2.0, .6, .4], [1.0, 3.2, .9, .28]], "#d18c3f"),
                                             box("loaf", [-.3, 2.0, .5], [1.5, .9, 1.0], "#dda050", rotate=[0, 20, 25], round=.8)], -.5, y, -.4, 12))
    h.put("Vegetable", "vegetable", turned("veg", [box("bed", [0, .9, 0], [4.3, 1.3, 2.7], "#6ea843", round=.5),
                                                   *[spl("leaf", [[-1.4+a*.2, 1.5, -.2+b*.3, .35], [-1.6+a*.5, 2.4, -.2+b*.5, .4], [-1.8+a*.8, 3.1, -.2+b*.7, .12]], col, blend=.1) for a, b, col in ((-1, -1, "#5e9a3b"), (.2, .2, "#78b446"), (1, -.6, "#69a640"), (-.6, 1, "#8bbf52"))],
                                                   ball("onion", [-.9, 1.95, .8], .85, "#d9b06a"), ball("tom", [1.6, 1.85, .6], .9, "#d9523c"), ball("cab", [.3, 1.75, -.5], 1.1, "#8fbc58")], -.5, y, -.4, 12))
    return done(h, "Convenience store 11 m: white corner shop with rainbow fascia stripes, glazed double doors, bins, and a red shopping basket of bread and greens on the roof", setting=["city"])


# ---------------------------------------------------------------- warehouse

@piece("warehouse")
def warehouse():
    # 30 x 18 m steel shed, eaves 7.5 m, ridge 11 m
    CL, RIB, ROOF, RR, TRIM, BLUE, CR1, CR2 = "#c9ccca", "#b3b8b8", "#8d99a3", "#76838f", "#4f6a86", "#5b7fa3", "#c7995f", "#b0834b"
    h = H(); x0, x1, z0, z1, e, ridge = -15, 15, -9, 9, 7.5, 11.0
    W = body(h, "Steel_wall", "steel", x0, x1, z0, z1, 0, e, CL, t=.35); Ws = (W,); F = rect(x0, x1, z0, z1)
    for side in (-1, 1):
        g = grp("end", [quad("tri", [(-9, e-.3), (9, e-.3), (0, ridge)], -.3, .3, CL)])
        h.put("Steel_wall", "steel", turned("gable", [g], side*14.7, 0, 0, 90))
    for k, (f, L, n) in enumerate((("f", 30, 27), ("b", 30, 27), ("l", 18, 16), ("r", 18, 16))):
        h.put("Steel_rib", "steel", on("ribs", F[f], [arr("ribs", [bx("rib", -.12, .12, .4, e, -.06, .12, RIB)], n, (L-.6)/(n-1))]))
    belt(h, x0, x1, z0, z1, 0, .6, "#8f8c85", .2, layer_="Concrete_base", mat="concrete")
    gable(h, 0, 0, 30, 9, e, ridge-e, "x", (ROOF, ROOF), ov=.6, vo=.5, tv=.3, n=1, rl="Steel_roof", mat="steel", barge=None)
    s = (ridge-e)/9; ang = math.degrees(math.atan(s))
    for sg in (1, -1):
        zc = sg*4.8; yc = e+(ridge-e)-4.8*s+.35
        h.put("Steel_seam", "steel", grp("seams", [box("seam", [0, yc, zc], [.18, .16, 10.9], RR, rotate=[round(sg*ang, 2), 0, 0])], repeat=lin(17, 1, 1, 1.85, 0, 0)))
    for x in (-7, 0, 7):
        h.put("Steel_skylight", "steel", box("frame", [x, ridge-4*s+.5, 4], [1.7, .28, 1.5], "#b49055", rotate=[round(ang, 2), 0, 0]))
        h.put("Glass_skylight", "clear_glass", box("pane", [x, ridge-4*s+.62, 4], [1.25, .18, 1.05], GLASS, rotate=[round(ang, 2), 0, 0]))
    for x, side in ((-14.6, 1),):
        pass
    for x, side in ((x0-.6, -1), (x1+.6, 1)):
        h.put("Steel_trim", "steel", *[rod("barge", (x-side*.1, e-.1, sg*9.6), (x-side*.1, ridge+.25, 0), .2, TRIM) for sg in (1, -1)])
    h.put("Steel_trim", "steel", rod("ridge", (-15.55, ridge+.35, 0), (15.55, ridge+.35, 0), .22, TRIM), *[bx("gutter", -15.5, 15.5, e-.45, e-.15, z-.18, z+.18, TRIM) for z in (-9.55, 9.55)])
    def roller(f, u, w, hh, nm, up=0.0):
        cut(Ws, F[f], u, .0, w, hh)
        h.put("Steel_frame", "steel", on("case", F[f], [grp("case", [bx("o", u-w/2-.25, u+w/2+.25, 0, hh+.45, -.3, .2, TRIM), bx("i", u-w/2, u+w/2, -.5, hh, -1, 1, TRIM, mode="sub")])]))
        h.put(f"Steel_{nm}", "steel", on("shutter", F[f], [bx("sheet", u-w/2-.03, u+w/2+.03, .05+up, hh+.02, -.22, -.08, "#9ea6ab"), arr("slats", [bx("slat", u-w/2, u+w/2, up+.2, up+.34, -.1, -.01, "#848d93")], 1, 0, int((hh-up)/.5), .5)]))
        h.parts[nm] = part([f"Steel_{nm}"], "slide", [u, 0, F[f][1]], [0, 1, 0])
    for i, (u, up) in enumerate(((-8.5, 0), (0, 2.4), (8.5, 1.2))): roller("f", u, 4.6, 4.6, f"shutter_{i+1}", up)
    roller("l", 1.5, 4.6, 4.6, "shutter_side")
    for f, u, n, sx in (("f", -8.5, 3, 8.5), ("b", 0, 4, 7), ("r", 0, 2, 7), ("l", 0, 2, 9)):
        win(h, Ws, F[f], 0 if f == "f" else u, 5.6, 2.4, .9, BLUE, nx=n, sx=sx, bars=3, trim="Steel_frame", tmat="steel", sill=False)
    door(h, Ws, F["b"], -10, .1, 1.3, 2.4, TRIM, TRIM, glazed=False, trim="Steel_frame", tmat="steel")
    def crate(x, y, z, s, c):
        h.put("Wood_crates", "lumber", bx("crate", x-s/2, x+s/2, y, y+s*.8, z-s/2, z+s/2, c, round=.04),
              grp("edge", [bx("band", x-s/2-.05, x+s/2+.05, y+.08, y+.24, z-s/2-.05, z+s/2+.05, "#8d6737"), bx("in", x-s/2+.1, x+s/2-.1, y-1, y+2, z-s/2+.1, z+s/2-.1, "#8d6737", mode="sub")]),
              bx("top", x-s/2-.05, x+s/2+.05, y+s*.8-.18, y+s*.8, z-s/2-.05, z+s/2+.05, "#8d6737", round=.1))
    for x, z in ((-13.3, 9.9), (-11.7, 10.0), (3.9, 9.9), (5.5, 10.1), (12.9, 9.9), (14.4, 10.0)): crate(x, 0, z, 1.5, CR1 if int(x*3) % 2 else CR2)
    for x in (-12.6, 4.6, 13.6): crate(x, 1.18, 9.95, 1.4, CR2)
    return done(h, "Warehouse 30 m: ribbed steel shed, low gable roof with seams and skylights, rolling loading doors, stacks of crates", setting=["city", "industrial"])


# ---------------------------------------------------------------- parking garage

@piece("parking_garage")
def parking_garage():
    # open multi storey car park 40 x 28 m, four decks over the ground, 3 m each, stair tower to 17 m
    CO, CO2, DK, LN, ASPH = "#cfcbc0", "#bdb9ae", "#9c998f", "#ecebe4", "#8b8d8c"
    h = H()
    xs = (-19.4, -11.6, -3.8, 3.8, 11.6, 19.4); zs = (-13.4, -4.5, 4.5, 13.4)
    h.put("Concrete_deck", "concrete", bx("ground", -20, 20, 0, .25, -14, 14, ASPH))
    for k in range(1, 5):
        y = 3.0*k
        deck = [bx("slab", -20, 20, y-.4, y, -14, 14, CO2)]
        # the ramp well in the middle
        deck.append(bx("well", -7.6, 7.6, y-1, y+1, -4.3, 4.3, CO2, mode="sub"))
        h.put("Concrete_deck", "concrete", grp("deck", deck))
        h.put("Concrete_rail", "concrete", grp("rail", [bx("o", -20.3, 20.3, y-.5, y+.95, -14.3, 14.3, CO, round=.06), bx("i", -19.95, 19.95, y-2, y+3, -13.95, 13.95, CO, mode="sub")]))
        h.put("Concrete_rail", "concrete", bx("guard", -7.8, 7.8, y-.1, y+.8, 4.3, 4.6, CO), bx("guard2", -7.8, 7.8, y-.1, y+.8, -4.6, -4.3, CO))
    ang = math.degrees(math.atan(3.0/15.2)); L = math.hypot(15.2, 3.0)
    for k in range(4):
        sg = 1 if k % 2 == 0 else -1
        h.put("Concrete_deck", "concrete", box("ramp", [0, 3.0*k+1.5-.15, sg*2.1], [L+.3, .35, 4.0], DK, rotate=[0, 0, round(sg*ang, 2)]))
    for x in xs:
        for z in zs:
            if x > 15 and z < -5: continue
            h.put("Concrete_column", "concrete", bx("col", x-.35-(.2 if abs(x) > 19 else 0), x+.35+(.2 if abs(x) > 19 else 0), 0, 13.3 if (abs(x) > 19 or abs(z) > 13) else 12, z-.35-(.2 if abs(z) > 13 else 0), z+.35+(.2 if abs(z) > 13 else 0), CO))
    for x in xs[:]:
        for z in (-14.05, 14.05):
            if x > 15 and z < 0: continue
            h.put("Concrete_column", "concrete", bx("fin", x-.4, x+.4, 0, 13.4, z-.45, z+.45, CO))
    for z in (-4.5, 4.5):
        for x in (-20.05, 20.05): h.put("Concrete_column", "concrete", bx("fin", x-.45, x+.45, 0, 13.4, z-.4, z+.4, CO))
    # stair and lift towers
    for nm, (a, b, c, d, top) in enumerate(((14.5, 21, -15, -8, 16.6), (-4, 2.5, -13.6, -8.5, 15.8))):
        y0 = 0 if nm == 0 else 11.9
        W = body(h, "Concrete_tower", "concrete", a, b, c, d, y0, top, CO, t=.35)
        belt(h, a, b, c, d, top-.15, top+.3, "#dedad0", .2, layer_="Concrete_tower", mat="concrete")
        h.put("Concrete_tower", "concrete", bx("lid", a+.1, b-.1, top-.3, top, c+.1, d-.1, CO2))
        if nm == 0:
            F = rect(a, b, c, d)
            win(h, (W,), F["r"], 0, 2.6, .9, 1.6, DSTEEL, ny=5, sy=3.0, trim="Steel_frame", tmat="steel", bars=1)
            door(h, (W,), F["f"], 0, .25, 1.3, 2.3, "#62758a", CO, trim="Steel_frame", tmat="steel", step=False)
        else:
            door(h, (W,), (-2.2, d, 0), 0, 12.0, 1.2, 2.3, "#62758a", CO, name="stairdoor", trim="Steel_frame", tmat="steel", step=False)
            door(h, (W,), (.8, d, 0), 0, 12.0, 1.2, 2.3, "#62758a", CO, name="liftdoor", glazed=False, trim="Steel_frame", tmat="steel", step=False)
    # bay lines on the top deck and on each deck edge
    for z in (-10.5, 10.5):
        h.put("Concrete_line", "concrete", grp("bays", [bx("line", -.13, .13, 11.9, 12.06, z-2.4, z+2.4, LN)], repeat=lin(11 if z > 0 else 3, 1, 1, 3.2, 0, 0), at=[0 if z > 0 else 9, 0, 0]))
    h.put("Concrete_line", "concrete", bx("lane", -17, 17, 11.9, 12.05, 6.4, 6.65, LN), bx("lane2", -17, 17, 11.9, 12.05, -6.65, -6.4, LN))
    h.put("Steel_barrier", "steel", bx("post", -12.3, -11.7, 0, 1.2, 14.2, 14.8, "#e0b13c"), bx("arm", -11.8, -5.2, .9, 1.15, 14.35, 14.6, "#d9534a"), bx("post2", -.3, .3, 0, 1.6, 14.2, 14.8, "#8d949a"))
    return done(h, "Parking garage 40 m: four open concrete decks on columns, parapet bands, a ramp up the middle, stair towers, bay lines on the roof deck", setting=["city"])


# ---------------------------------------------------------------- train station

@piece("train_station")
def train_station():
    # country town station 44 x 16 m: hall with clock tower 19 m, two wings, platform canopy, one track
    WA, TR, RF, RF2, CAN, BASE, FR, RAIL, SL = "#d6a66c", "#efdfbd", "#636e7a", "#6d7884", "#586f80", "#bdb9b0", "#5a4334", "#6e737a", "#86603f"
    h = H()
    h.put("Concrete_platform", "concrete", bx("plat", -22, 22, 0, .9, -8, 4.6, BASE, round=.05), bx("lip", -22.1, 22.1, .7, .95, 4.3, 4.75, "#d8d4ca"))
    h.put("Gravel_bed", "gravel", bx("bed", -23, 23, 0, .18, 4.5, 8.6, "#8a857c"))
    h.put("Wood_sleepers", "lumber", grp("sleepers", [bx("s", -.18, .18, .12, .34, 5.1, 8.1, SL)], repeat=lin(48, 1, 1, .96, 0, 0)))
    h.put("Steel_rails", "steel", *[bx("rail", -23, 23, .3, .55, z-.12, z+.12, RAIL) for z in (5.85, 7.35)])
    y0 = .85
    C = body(h, "Plaster", "plaster", -7, 7, -6.6, .4, y0, 9.0, WA)
    WL = body(h, "Plaster", "plaster", -19, -6.9, -5.6, -.4, y0, 5.2, WA)
    WR = body(h, "Plaster", "plaster", 6.9, 17, -5.6, -.4, y0, 5.2, WA)
    belt(h, -7, 7, -6.6, .4, 5.3, 5.7, TR, .18); belt(h, -7, 7, -6.6, .4, 8.6, 9.05, TR, .25)
    for a, b in ((-19, -7), (7, 17)): belt(h, a, b, -5.6, -.4, 4.85, 5.2, TR, .15)
    hip(h, 0, -3.1, 7, 3.5, 9.0, 3.2, (RF, RF2), n=4, mat="stone", rl="Stone_roof", ov=.6)
    for x, L in ((-13, 12), (12, 10)):
        gable(h, x, -3.0, L, 2.6, 5.2, 2.2, "x", (RF, RF2), ("Plaster", "plaster", WA), ov=.55, vo=.4, barge=TR, n=4)
    # front gable on the hall
    h.put("Plaster", "plaster", quad("ped", [(-2.8, 8.9), (2.8, 8.9), (0, 11.0)], -.6, .6, WA))
    h.put("Stone_trim", "stone", quad("pl", [(-3.2, 8.9), (0, 11.3), (0, 11.65), (-3.2, 9.25)], -1.0, .85, TR), quad("pr", [(3.2, 8.9), (0, 11.3), (0, 11.65), (3.2, 9.25)], -1.0, .85, TR))
    ff = rect(-7, 7, -6.6, .4)
    for f, Wl, a, b, n in (("f", WL, -19, -7, 4), ("f", WR, 7, 17, 3)):
        F = rect(a, b, -5.6, -.4)
        win(h, (Wl,), F["f"], 0, 1.7, 1.3, 2.3, TR, nx=n, sx=2.8, arch=True, bars=2)
        win(h, (Wl,), F["b"], 0, 1.9, 1.3, 2.2, TR, nx=n, sx=2.8, arch=True, bars=2)
    for Wl, F in ((WL, rect(-19, -7, -5.6, -.4)["l"]), (WR, rect(7, 17, -5.6, -.4)["r"])):
        win(h, (Wl,), F, 0, 1.9, 1.2, 2.3, TR, nx=2, sx=2.2, arch=True)
    for u in (-4.2, 4.2): win(h, (C,), ff["f"], u, 1.6, 1.6, 2.7, TR, arch=True, bars=2)
    win(h, (C,), ff["f"], 0, 6.2, 1.2, 2.0, TR, nx=5, sx=2.6, arch=True)
    win(h, (C,), ff["b"], 0, 6.2, 1.2, 2.0, TR, nx=5, sx=2.6, arch=True)
    win(h, (C,), ff["b"], 0, 1.9, 1.5, 2.6, TR, nx=4, sx=3.4, arch=True)
    double(h, (C,), ff["f"], 0, y0+.05, 1.2, 2.9, FR, TR, step=False)
    door(h, (C,), ff["b"], 0, y0, 1.6, 2.9, FR, TR, name="backdoor", glazed=False)
    # clock tower
    T = body(h, "Plaster_tower", "plaster", -2.2, 2.2, -5.3, -.9, 9.0, 15.2, WA, t=.3)
    belt(h, -2.2, 2.2, -5.3, -.9, 11.9, 12.3, TR, .2); belt(h, -2.2, 2.2, -5.3, -.9, 15.0, 15.5, TR, .35)
    for F in ((0, -.9, 0), (0, -5.3, 180), (2.2, -3.1, 90), (-2.2, -3.1, -90)):
        h.put("Stone_trim", "stone", on("rim", F, [cyl("r", [0, 13.65, .02], 1.35, .22, TR, axis="z", round=.3)]))
        h.put("Enamel_clock", "enamel", on("face", F, [cyl("f", [0, 13.65, .1], 1.1, .16, "#f6f3ea", axis="z", round=.1)]))
        h.put("Iron_hands", "cast_iron", on("hands", F, [bx("hr", -.08, .65, 13.57, 13.75, .15, .24, "#3b3a3a"), bx("mn", -.07, .07, 13.6, 14.6, .15, .25, "#3b3a3a"), grp("ticks", [bx("t", -.06, .06, .78, .98, .15, .22, "#3b3a3a")], at=[0, 13.65, 0], repeat=rad(12, 0, "z"))]))
    h.put("Stone_spire", "stone", grp("cap", [cyl("drum", [0, 15.9, -3.1], 2.0, .9, TR, round=.1), lathe("dome", [0, 16.3, -3.1], [[2.35, 0], [2.0, .6], [1.2, 1.5], [.45, 1.9], [.35, 2.6], [.02, 2.9]], RF)]))
    h.put("Iron_finial", "cast_iron", rod("pin", (0, 19.0, -3.1), (0, 20.9, -3.1), .22, "#4a4f57"), ball("orb", [0, 19.5, -3.1], .7, "#4a4f57"))
    # platform canopy
    h.put("Steel_canopy", "steel", box("roof", [0, 4.72, 1.9], [30, .25, 4.4], CAN, rotate=[10, 0, 0]), bx("fascia", -15, 15, 4.0, 4.4, 3.9, 4.15, "#7f97a8"))
    h.put("Steel_seam", "steel", grp("seams", [box("s", [0, 4.9, 1.9], [.2, .14, 4.4], "#6c8496", rotate=[10, 0, 0])], repeat=lin(20, 1, 1, 1.5, 0, 0)))
    h.put("Iron_post", "cast_iron", grp("posts", [cyl("p", [0, 2.6, 3.6], .2, 3.5, "#43525e"), cyl("foot", [0, 1.05, 3.6], .34, .35, "#43525e"), rod("knee", (0, 3.4, 3.6), (0, 4.4, 2.6), .12, "#43525e")], repeat=lin(7, 1, 1, 4.7, 0, 0)))
    for x in (-11, 11):
        h.put("Wood_bench", "lumber", bx("seat", x-1.2, x+1.2, 1.3, 1.45, .7, 1.4, "#96673f"), bx("rest", x-1.2, x+1.2, 1.6, 2.1, .55, .72, "#96673f"), *[bx("leg", x+s-.1, x+s+.1, .85, 1.65, .6, 1.3, "#4a4f57") for s in (-1, 1)])
    return done(h, "Train station 46 m: ochre hall with a domed clock tower, two gabled wings with arched windows, a platform canopy on iron posts beside one track", setting=["city", "town"])


# ---------------------------------------------------------------- bus station

@piece("bus_station")
def bus_station():
    # waiting hall 20 x 8 m, two storeys 7.8 m, curved platform canopy 30 m, forecourt 34 x 20 m
    WA, TR, TEAL, TEAL2, PAV, FR, PO = "#d9bd8e", "#ecd9b2", "#5f96a6", "#4d8090", "#bdbab2", "#4c6477", "#4e6a7d"
    h = H()
    h.put("Concrete_pavement", "concrete", bx("pad", -17, 17, 0, .2, -10, 10, PAV, round=.05))
    W = body(h, "Plaster", "plaster", -13, 8, -8.5, -1.0, .15, 7.4, WA); F = rect(-13, 8, -8.5, -1.0)
    belt(h, -13, 8, -8.5, -1.0, .15, .8, "#a89374", .12, layer_="Stone_base")
    belt(h, -13, 8, -8.5, -1.0, 3.9, 4.3, TR, .2)
    flat(h, -13, 8, -8.5, -1.0, 7.4, "#b9b0a0", WA, TR, ph=.55, layer_="Stone", mat="stone")
    for x in (-7, 2):
        h.put("Steel_vent", "steel", cyl("base", [x, 7.6, -4.8], 1.1, .5, "#c6c9ca", round=.1), ball("dome", [x, 7.8, -4.8], [1.7, .8, 1.7], "#aeb3b6"))
    k = dict(trim="Wood_frame", tmat="lumber", bars=2)
    win(h, (W,), F["f"], 0, 4.8, 1.3, 1.7, FR, nx=8, sx=2.45, **k)
    win(h, (W,), F["b"], 0, 4.8, 1.3, 1.7, FR, nx=8, sx=2.45, **k)
    win(h, (W,), F["b"], 0, 1.3, 1.3, 1.8, FR, nx=8, sx=2.45, **k)
    for f in "lr":
        win(h, (W,), F[f], 0, 4.8, 1.3, 1.7, FR, nx=3, sx=2.2, **k)
        win(h, (W,), F[f], 1.6, 1.2, 1.2, 1.9, FR, **k)
    for u in (-6.8, 0.0, 6.8): win(h, (W,), F["f"], u, 1.0, 3.6, 2.3, FR, trim="Wood_frame", tmat="lumber", bars=4)
    door(h, (W,), F["f"], -3.4, .2, 1.5, 2.7, FR, TR, step=False)
    door(h, (W,), F["f"], 3.4, .2, 1.5, 2.7, FR, TR, name="door_right", hinge=1, step=False)
    door(h, (W,), F["l"], -1.4, .2, 1.5, 2.7, FR, TR, name="sidedoor", step=False)
    def vault(n, x0, x1, zc, yc, w, rise, c, layer_, mat):
        R = (w*w/4+rise*rise)/(2*rise); cy = yc+rise-R
        h.put(layer_, mat, grp(n, [cyl("o", [(x0+x1)/2, cy, zc], R, x1-x0, c, axis="x", round=0), cyl("i", [(x0+x1)/2, cy, zc], R-.28, x1-x0+1, c, axis="x", mode="sub", round=0),
                                   bx("low", x0-1, x1+1, cy-R-1, yc, zc-R-1, zc+R+1, c, mode="sub"), bx("side", x0-1, x1+1, cy-R, cy+R+1, zc+w/2, zc+w/2+R+1, c, mode="sub"), bx("side2", x0-1, x1+1, cy-R, cy+R+1, zc-w/2-R-1, zc-w/2, c, mode="sub")]))
    vault("canopy", -7, 16.5, 2.6, 4.2, 7.0, 1.4, TEAL, "Steel_canopy", "steel")
    h.put("Steel_rib", "steel", grp("ribs", [grp("r", [cyl("o", [0, 5.6-5.075, 2.6], 5.2, .25, TEAL2, axis="x", round=0), cyl("i", [0, 5.6-5.075, 2.6], 4.9, 1, TEAL2, axis="x", mode="sub", round=0), bx("low", -1, 1, -6, 4.2, -5, 10, TEAL2, mode="sub")])], at=[4.75, 0, 0], repeat=lin(13, 1, 1, 1.95, 0, 0)))
    h.put("Steel_eave", "steel", *[bx("eave", -7.1, 16.6, 4.02, 4.34, z-.17, z+.17, TEAL2) for z in (-.9, 6.1)])
    h.put("Iron_post", "cast_iron", grp("posts", [cyl("p", [0, 2.15, 5.9], .2, 4.0, PO), cyl("foot", [0, .4, 5.9], .34, .45, PO), cyl("cap", [0, 4.0, 5.9], .3, .25, PO)], at=[4.75, 0, 0], repeat=lin(5, 1, 1, 5.6, 0, 0)))
    h.put("Iron_post", "cast_iron", *[cyl("p", [x, 2.15, -.3], .2, 4.0, PO) for x in (10, 15.6)], *[rod("tie", (x, 4.15, -.9), (x, 4.15, 6.1), .14, PO) for x in (-6.8, 10, 15.6)])
    # porch hood on the left end
    h.put("Steel_porch", "steel", box("hood", [-14.3, 3.75, -3.3], [3.0, .25, 5.0], TEAL, rotate=[0, 0, 12]), *[cyl("p", [-15.5, 1.8, z], .14, 3.4, PO) for z in (-5.5, -1.1)])
    for x in (0, 6.5, 12.5):
        h.put("Wood_bench", "lumber", bx("seat", x-1.3, x+1.3, .65, .8, 2.4, 3.1, "#96673f"), bx("rest", x-1.3, x+1.3, .95, 1.5, 2.3, 2.48, "#96673f"), *[bx("leg", x+s-.1, x+s+.1, .15, 1.0, 2.35, 3.0, "#4a4f57") for s in (-1.1, 1.1)])
    h.put("Iron_bin", "cast_iron", *[cyl("bin", [x, .7, 4.4], .34, 1.05, "#5b6066", round=.2) for x in (3.2, 15.2)])
    return done(h, "Bus station 34 m: two storey waiting hall with rows of windows, a long curved teal canopy on posts over benches, a porch at the end", setting=["city"])


# ---------------------------------------------------------------- ferry terminal

@piece("ferry_terminal")
def ferry_terminal():
    # quay 34 x 16 m, open hall with teal gable roof 9 m, covered gangway running forward
    ST, ST2, TEAL, TEAL2, PO, TR, WH = "#c3bcad", "#aaa394", "#5b98a3", "#4a808b", "#6e8591", "#ead9b4", "#eeece4"
    h = H()
    h.put("Stone_quay", "stone", bx("quay", -17, 17, 0, 1.6, -9, 5, ST, round=.05), bx("lip", -17.25, 17.25, 1.3, 1.75, -9.25, 5.25, ST2, round=.08))
    h.put("Iron_column", "cast_iron", grp("columns", [cyl("p", [0, 4.0, 0], .3, 4.8, PO), cyl("foot", [0, 1.95, 0], .48, .5, PO), cyl("cap", [0, 6.25, 0], .45, .35, PO),
                                                  rod("knee", (0, 5.2, 0), (1.3, 6.3, 0), .14, PO), rod("knee2", (0, 5.2, 0), (-1.3, 6.3, 0), .14, PO)], at=[0, 0, 0], repeat=lin(6, 1, 2, 6.2, 0, 10.4)))
    h.put("Iron_beam", "cast_iron", *[bx("beam", -16.4, 16.4, 6.2, 6.65, z-.25, z+.25, PO) for z in (-5.2, 5.2)], *[bx("tie", x-.2, x+.2, 6.2, 6.6, -5.2, 5.2, PO) for x in (-15.5, -9.3, -3.1, 3.1, 9.3, 15.5)])
    h.L["Iron_column"][2][-1]["at"] = [0, 0, -2.0]
    for lay in ("Iron_beam",):
        for s in h.L[lay][2]: s["at"] = P(s["at"][0], s["at"][1], s["at"][2]-2.0)
    gable(h, 0, -2, 33, 5.6, 6.6, 2.4, "x", (TEAL, TEAL), ("Wood", "lumber", TR), ov=.7, vo=.4, tv=.25, n=1, rl="Copper_roof", mat="copper", barge=None)
    s = 2.4/5.6; ang = math.degrees(math.atan(s))
    for sg in (1, -1):
        h.put("Copper_seam", "copper", grp("seams", [box("s", [0, 9.0-3.15*s+.32, -2+sg*3.15], [.22, .18, 7.0], TEAL2, rotate=[round(sg*ang, 2), 0, 0])], repeat=lin(20, 1, 1, 1.7, 0, 0)))
    for x in (-16.85, 16.85):
        h.put("Wood_barge", "lumber", *[rod("b", (x, 6.45, -2+sg*6.3), (x, 9.25, -2), .24, WH) for sg in (1, -1)])
    h.put("Copper_seam", "copper", rod("ridge", (-16.9, 9.3, -2), (16.9, 9.3, -2), .24, TEAL2))
    # ticket office inside
    W = body(h, "Wood_office", "lumber", -13.5, -5, -6.2, -.5, 1.6, 5.2, TR, t=.25); F = rect(-13.5, -5, -6.2, -.5)
    belt(h, -13.5, -5, -6.2, -.5, 5.0, 5.35, TEAL2, .2, layer_="Wood_cornice", mat="lumber")
    h.put("Wood_cornice", "lumber", bx("lid", -13.4, -5.1, 4.95, 5.2, -6.1, -.6, ST2))
    win(h, (W,), F["f"], -1.5, 2.6, 1.4, 1.5, PO, nx=2, sx=2.0, trim="Wood_frame", tmat="lumber")
    win(h, (W,), F["l"], 0, 2.6, 1.4, 1.5, PO, nx=2, sx=2.4, trim="Wood_frame", tmat="lumber")
    win(h, (W,), F["b"], 0, 2.6, 1.4, 1.5, PO, nx=3, sx=2.4, trim="Wood_frame", tmat="lumber")
    door(h, (W,), F["f"], 2.6, 1.6, 1.3, 2.4, "#4d6b7a", PO, trim="Wood_frame", tmat="lumber", step=False)
    for x in (2, 8):
        h.put("Wood_bench", "lumber", bx("seat", x-1.5, x+1.5, 2.05, 2.2, -3.0, -2.3, "#96673f"), bx("rest", x-1.5, x+1.5, 2.35, 2.95, -3.2, -3.0, "#96673f"), *[bx("leg", x+q-.1, x+q+.1, 1.6, 2.4, -3.1, -2.4, "#4a4f57") for q in (-1.3, 1.3)])
    # sign with a ship in relief, on the front slope
    h.put("Enamel_sign", "enamel", bx("board", -3.6, 3.6, 6.1, 9.0, 3.9, 4.4, WH, round=.1), bx("edge", -3.8, 3.8, 8.85, 9.2, 3.85, 4.5, TEAL2, round=.2))
    h.put("Enamel_ship", "enamel", quad("hull", [(-2.6, 7.4), (-1.8, 6.6), (1.7, 6.6), (2.8, 7.4)], 4.35, 4.55, "#3f6689"), bx("deck", -1.8, 1.7, 7.38, 7.95, 4.35, 4.53, "#8fb3c4"), bx("bridge", -.9, .8, 7.92, 8.4, 4.35, 4.51, "#8fb3c4"), bx("funnel", .0, .55, 8.35, 8.75, 4.35, 4.55, "#c84f43"), bx("wave", -2.9, 3.0, 6.3, 6.5, 4.35, 4.5, TEAL))
    # covered gangway, sloping down to a landing float
    gx, z0_, z1_ = 9.0, 5.0, 16.0; y0_, y1_ = 1.6, .6
    a = math.degrees(math.atan2(y0_-y1_, z1_-z0_)); L = math.hypot(z1_-z0_, y0_-y1_)
    def slope(n, x, y, sx, sy, c): return box(n, P(x, (y0_+y1_)/2+y, (z0_+z1_)/2), P(sx, sy, L), c, rotate=[round(a, 2), 0, 0])
    h.put("Wood_gangway", "lumber", slope("deck", gx, -.15, 3.4, .35, "#a9845c"))
    h.put("Steel_gangway", "steel", *[slope("rail", gx+q, 1.15, .18, .18, WH) for q in (-1.6, 1.6)], *[slope("foot", gx+q, .1, .22, .3, PO) for q in (-1.6, 1.6)])
    at = lambda z: y0_+(y1_-y0_)*(z-z0_)/(z1_-z0_)
    for i in range(9):
        z = z0_+.3+i*1.3
        h.put("Steel_gangway", "steel", *[rod("bal", (gx+q, at(z), z), (gx+q, at(z)+1.15, z), .09, WH) for q in (-1.6, 1.6)])
    for z in (5.4, 8.8, 12.2, 15.6):
        h.put("Steel_gangway", "steel", *[rod("post", (gx+q, at(z), z), (gx+q, at(z)+3.3, z), .15, PO) for q in (-1.6, 1.6)], rod("tie", (gx-1.6, at(z)+3.2, z), (gx+1.6, at(z)+3.2, z), .13, PO))
    for q, r in ((-1, 14), (1, -14)):
        h.put("Copper_cover", "copper", box("half", P(gx+q*.95, (y0_+y1_)/2+3.6, (z0_+z1_)/2), P(2.1, .22, L+.6), TEAL, rotate=[round(a, 2), 0, -q*14]))
    h.put("Copper_cover", "copper", box("ridge", P(gx, (y0_+y1_)/2+3.88, (z0_+z1_)/2), P(.35, .25, L+.7), TEAL2, rotate=[round(a, 2), 0, 0]))
    h.put("Wood_float", "lumber", bx("float", gx-2.8, gx+2.8, 0, .7, 14.8, 18.0, "#9a7a55", round=.1))
    h.put("Iron_bollard", "cast_iron", grp("b", [cyl("p", [0, 2.0, 4.6], .28, .65, "#3f4348"), cyl("h", [0, 2.35, 4.6], .4, .22, "#3f4348")], at=[-4, 0, 0], repeat=lin(4, 1, 1, 6.2, 0, 0)))
    return done(h, "Ferry terminal 34 m: open iron hall on a stone quay under a teal metal roof, ticket office, ship sign, covered gangway down to a float", setting=["coast", "city"])


# ---------------------------------------------------------------- control tower

@piece("airport_control_tower")
def airport_control_tower():
    # 36 m tower
    CR, CR2, GL, MET, DK, FR = "#e3ddcd", "#c9c3b4", "#5b86a8", "#aeb5bb", "#5b636b", "#46525e"
    h = H()
    h.put("Concrete", "concrete", lathe("plinth", [0, 0, 0], [[5.2, 0], [5.2, .9], [4.6, 1.2]], CR2),
          grp("shaft", [lathe("o", [0, 0, 0], [[3.5, 1.0], [3.1, 8], [2.75, 22], [2.7, 23.2]], CR), cyl("i", [0, 11, 0], 2.1, 24, CR, mode="sub"),
                        grp("slits", [bx("s", -.3, .3, -.75, .75, 1.5, 5, CR)], at=[0, 13, 0], repeat=lin(1, 3, 1, 0, 6, 0), mode="sub")]),
          ring("belt", 7.9, 8.4, 3.3, 2.8, CR2))
    h.put("Glass_slit", "clear_glass", *[bx("g", -.33, .33, y-.8, y+.8, z-.35, z-.22, GL) for y, z in ((7, 3.17), (13, 2.93), (19, 2.82))])
    def deck(y, r0, r1, hh, lay="Concrete"):
        h.put(lay, "concrete", lathe("under", [0, y, 0], [[r0, 0], [r1+.35, 1.3], [r1+.35, 1.9]], CR))
        h.put("Glass_cab", "clear_glass", lathe("glass", [0, y+1.9, 0], [[r1-.45, 0], [r1+.15, hh]], GL))
        h.put("Steel_mullion", "steel", grp("m", [rod("m", (0, y+1.85, r1-.43), (0, y+1.95+hh, r1+.19), .12, FR)], repeat=rad(18, 0)))
        h.put("Concrete_cap", "concrete", lathe("cap", [0, y+1.9+hh, 0], [[r1+.55, 0], [r1+.6, .45], [r1+.1, .85]], CR))
        return y+1.9+hh+.8
    top = deck(22.6, 2.75, 4.9, 2.4)
    h.put("Concrete", "concrete", cyl("neck", [0, top+.35, 0], 3.0, .8, CR, round=0))
    top2 = deck(top+.3, 2.9, 4.0, 2.4, "Concrete_upper")
    h.put("Steel_rail", "steel", torus("rail", [0, top2+1.0, 0], 3.85, .1, DK), grp("p", [rod("p", (0, top2-.2, 3.85), (0, top2+1.0, 3.85), .1, DK)], repeat=rad(16, 0)))
    h.put("Concrete_cap", "concrete", cyl("lid", [0, top2+.05, 0], 3.7, .3, CR2))
    h.put("Steel_radar", "steel", cyl("stem", [0, top2+1.1, .3], .45, 2.0, MET), cyl("yoke", [0, top2+2.0, .3], .8, .35, DK))
    h.put("Plastic_radome", "plastic", ball("dome", [0, top2+2.55, .3], [3.6, 1.3, 3.6], "#eceae2"))
    h.put("Steel_antenna", "steel", *[rod("a", (x, top2, z), (x, top2+L, z), .2, DK) for x, z, L in ((-2.9, -1.2, 5.6), (2.9, -1.0, 5.8), (-1.6, -2.8, 3.0), (2.2, 2.3, 2.2))],
          *[ball("tip", [x, top2+L, z], .55, "#c6574c") for x, z, L in ((-2.9, -1.2, 5.6), (2.9, -1.0, 5.8))])
    W = body(h, "Concrete_annex", "concrete", 1.0, 6.2, .5, 5.0, 0, 3.8, CR, t=.3); F = rect(1.0, 6.2, .5, 5.0)
    belt(h, 1.0, 6.2, .5, 5.0, 3.6, 4.1, CR2, .2, layer_="Concrete_annex", mat="concrete")
    h.put("Concrete_annex", "concrete", bx("lid", 1.1, 6.1, 3.7, 3.95, .6, 4.9, CR2))
    door(h, (W,), F["f"], .4, .15, 1.3, 2.4, DK, MET, trim="Steel_frame", tmat="steel")
    win(h, (W,), F["r"], 0, 1.3, 1.6, 1.3, FR, trim="Steel_frame", tmat="steel")
    return done(h, "Airport control tower 39 m: tapered concrete shaft with slit windows, two glazed decks with leaning windows, radar dome and antennas", setting=["airport"])


# ---------------------------------------------------------------- heliport

@piece("heliport")
def heliport():
    # rescue base 26 x 18 m, 5 m high, round pad 17 m across on struts above the roof
    WH, BL, GY, PAD, YE, DK, MET = "#e5e3db", "#3f6fa3", "#a9aaa6", "#6f747a", "#f0c43a", "#565d64", "#b4bbc0"
    h = H()
    W1 = body(h, "Concrete", "concrete", -13, 4, -10, 8, 0, 5.0, WH)
    W2 = body(h, "Concrete", "concrete", 3.8, 13, -10, 4, 0, 5.0, WH)
    for a, b, c, d in ((-13, 4, -10, 8), (3.8, 13, -10, 4)):
        belt(h, a, b, c, d, 3.6, 4.4, BL, .12, layer_="Enamel_band", mat="enamel")
        flat(h, a, b, c, d, 5.0, GY, WH, "#eeece5", ph=.45, layer_="Concrete", mat="concrete")
    F1, F2 = rect(-13, 4, -10, 8), rect(3.8, 13, -10, 4)
    def garage(Wl, F, u, nm, w=4.2):
        cut((Wl,), F, u, 0, w, 3.1)
        h.put("Steel_frame", "steel", on("case", F, [grp("c", [bx("o", u-w/2-.2, u+w/2+.2, 0, 3.35, -.35, .1, DK), bx("i", u-w/2, u+w/2, -.5, 3.1, -1, 1, DK, mode="sub")])]))
        h.put(f"Steel_{nm}", "steel", on("shutter", F, [bx("s", u-w/2-.03, u+w/2+.03, .03, 3.12, -.24, -.1, "#959da4"), arr("slats", [bx("slat", u-w/2, u+w/2, .3, .45, -.12, -.03, "#7b848c")], 1, 0, 6, .46)]))
        h.parts[nm] = part([f"Steel_{nm}"], "slide", [F[0], 0, F[1]], [0, 1, 0])
    garage(W1, F1["f"], 3.6, "garage", 5.0)
    garage(W2, F2["f"], 1.6, "garage_2", 4.2)
    k = dict(trim="Steel_frame", tmat="steel", bars=2)
    door(h, (W1,), F1["f"], -5.6, .12, 1.4, 2.5, "#7c93a8", DK, trim="Steel_frame", tmat="steel")
    win(h, (W1,), F1["f"], -2.6, 1.3, 2.2, 1.5, DK, **k)
    win(h, (W1,), F1["l"], 0, 1.3, 2.2, 1.5, DK, nx=4, sx=4.0, **k)
    win(h, (W2,), F2["r"], 0, 1.3, 2.2, 1.5, DK, nx=3, sx=4.0, **k)
    win(h, (W1, W2), (0, -10, 180), 0, 1.3, 2.2, 1.5, DK, nx=5, sx=4.6, **k)
    door(h, (W2,), F2["f"], -2.9, .12, 1.3, 2.4, "#7c93a8", DK, name="sidedoor", trim="Steel_frame", tmat="steel")
    # the pad
    cx, cz, R, y = 1.0, -1.5, 8.8, 7.6
    h.put("Steel_strut", "steel", *[rod("s", (cx+6.2*cs(a), 5.0, cz+6.2*sn(a)), (cx+6.8*cs(a), y, cz+6.8*sn(a)), .28, DK) for a in range(20, 360, 45)],
          *[rod("d", (cx+6.2*cs(a), 5.0, cz+6.2*sn(a)), (cx+6.8*cs(a+45), y, cz+6.8*sn(a+45)), .16, DK) for a in range(20, 360, 45)], cyl("core", [cx, 6.2, cz], 2.2, 2.6, DK))
    h.put("Concrete_pad", "concrete", lathe("pad", [cx, y-.25, cz], [[R-.8, 0], [R, .45], [R, .9]], PAD))
    top = y+.65
    h.put("Steel_edge", "steel", ring("edge", top-.55, top+.12, R+.35, R-.15, MET, at=[cx, 0, cz]))
    h.put("Enamel_mark", "enamel", ring("circle", top-.05, top+.1, 6.0, 5.35, YE, at=[cx, 0, cz]), ring("inner", top-.05, top+.09, R-.6, R-.95, "#e9e7df", at=[cx, 0, cz]),
          grp("arrow", [grp("t", [quad("o", [(-3, -2.2), (3, -2.2), (0, 3.2)], -.04, .04, "#e9e7df"), quad("i", [(-1.9, -1.55), (1.9, -1.55), (0, 1.9)], -1, 1, "#e9e7df", mode="sub")])], at=[cx, top+.04, cz], rotate=[-90, 0, 0]))
    h.put("Plastic_lamp", "plastic", grp("lamps", [cyl("l", [0, top+.25, R-.1], .28, .4, YE, round=.5)], at=[cx, 0, cz], repeat=rad(16, 0)))
    h.put("Steel_rail", "steel", grp("p", [rod("p", (0, top-.3, R+.3), (0, top+.45, R+1.4), .12, MET)], at=[cx, 0, cz], repeat=rad(28, 0)), torus("net", [cx, top+.45, cz], R+1.4, .14, MET))
    # windsock mast on the roof corner
    h.put("Steel_mast", "steel", rod("mast", (-11.5, 5.0, 6.5), (-11.5, 10.5, 6.5), .2, MET), torus("hoop", [-11.3, 10.3, 6.5], .6, .12, MET, axis="x"))
    for i in range(4):
        r0, r1 = .62-i*.1, .52-i*.1
        h.put("Cloth_windsock", "canvas", grp("seg", [lathe("s", [0, 0, 0], [[r0, 0], [r1, .8]], ("#e2632f", "#f2efe6")[i % 2])], at=[-11.3+i*.78, 10.3-i*.06, 6.5], rotate=[0, 0, -94]))
    return done(h, "Heliport 26 m: white rescue base with blue band and garage doors, a raised round landing pad with yellow circle, edge lamps and safety net, windsock", setting=["city", "airport"])


# ---------------------------------------------------------------- casino

@piece("casino")
def casino():
    # gilded gaming house 22 x 15 m, two storeys 11 m, central gable 13.5 m, die, cards and wheel to 17 m
    GO, GO2, CR, RD, BL, PK, FR, WH = "#e0ae4c", "#c8923a", "#f3dfa8", "#c8493f", "#5870ae", "#c06a98", "#4c5f9a", "#f4f1e8"
    h = H()
    W = body(h, "Plaster", "plaster", -11, 11, -7.5, 7.5, 0, 10.6, GO); F = rect(-11, 11, -7.5, 7.5)
    belt(h, -11, 11, -7.5, 7.5, 0, .7, GO2, .2, layer_="Stone_base")
    belt(h, -11, 11, -7.5, 7.5, 5.0, 5.55, CR, .3); belt(h, -11, 11, -7.5, 7.5, 10.1, 10.7, CR, .45)
    flat(h, -11, 11, -7.5, 7.5, 10.7, "#c9a45e", GO, CR, ph=.55, layer_="Plaster", mat="plaster")
    k = dict(arch=True, trim="Wood_frame", tmat="lumber")
    for u in (-6.9, 6.9):
        win(h, (W,), F["f"], u, 6.1, 1.5, 3.2, FR, nx=3, sx=2.5, bars=2, rows=3, gc="#c77fa8", **k)
        win(h, (W,), F["f"], u, 1.1, 1.5, 3.2, FR, nx=3, sx=2.5, bars=2, rows=2, **k)
    for f, n, sx in (("l", 4, 3.3), ("r", 4, 3.3), ("b", 7, 2.9)):
        win(h, (W,), F[f], 0, 6.1, 1.5, 3.2, FR, nx=n, sx=sx, bars=2, rows=3, gc="#c77fa8", **k)
        win(h, (W,), F[f], 0, 1.1, 1.5, 3.2, FR, nx=n, sx=sx, bars=2, rows=2, **k)
        h.put("Wood_column", "lumber", on("cols", F[f], [arr("c", [cyl("c", [0, 5.4, .1], .28, 9.6, CR)], n+1, sx)]))
    h.put("Wood_column", "lumber", on("cols", F["f"], [grp("l", [arr("c", [cyl("c", [-6.9, 5.4, .1], .28, 9.6, CR)], 4, 2.5)]), grp("r", [arr("c", [cyl("c", [6.9, 5.4, .1], .28, 9.6, CR)], 4, 2.5)])]))
    # entrance bay
    E = body(h, "Plaster_bay", "plaster", -3.0, 3.0, 6.8, 8.6, 0, 11.6, GO, t=.3)
    h.put("Plaster_bay", "plaster", grp("crown", [cyl("o", [0, 11.3, 7.9], 3.0, 1.4, GO, axis="z", round=0), bx("low", -4, 4, 6, 11.3, 6, 10, GO, mode="sub")]))
    h.put("Stone_crown", "stone", grp("arc", [cyl("o", [0, 11.3, 8.0], 3.4, 1.5, CR, axis="z", round=.1), cyl("i", [0, 11.3, 8.0], 2.8, 3, CR, axis="z", mode="sub"), bx("low", -4, 4, 6, 11.3, 6, 10, CR, mode="sub")]),
          grp("fan", [bx("ray", -.14, .14, .4, 2.9, -.1, .1, CR)], at=[0, 11.3, 8.55], repeat=rad(12, 0, "z"), ), cyl("boss", [0, 11.6, 8.65], .7, .35, RD, axis="z"),
          ball("knob", [0, 14.75, 7.95], .7, CR))
    for x in (-2.85, 2.85):
        h.put("Wood_column", "lumber", cyl("col", [x, 5.8, 8.65], .36, 11.6, CR), ball("top", [x, 12.1, 8.65], .75, GO2))
    win(h, (E,), (0, 8.6, 0), 0, 5.9, 3.4, 4.8, FR, bars=3, rows=3, gc="#c77fa8", **k)
    double(h, (E, W), (0, 8.6, 0), 0, .15, 1.3, 3.1, FR, CR, trim="Wood_frame", tmat="lumber")
    canopy = [grp("half", [lathe("dome", [0, 0, 0], [[3.6, 0], [3.0, .8], [1.8, 1.4], [.1, 1.7]], CR), bx("back", -5, 5, -1, 3, -5, 0, CR, mode="sub")], at=[0, 3.8, 8.6])]
    h.put("Canvas", "canvas", *canopy)
    for a in (-72, -36, 0, 36, 72):
        h.put("Canvas_stripe", "canvas", bent("stripe", [(r*sn(a), 3.8+y, 8.6+r*cs(a)) for r, y in ((3.55, .05), (3.0, .86), (1.8, 1.46), (.2, 1.72))], .22, RD, f=.5))
    h.put("Canvas_stripe", "canvas", grp("rim", [torus("t", [0, 0, 0], 3.55, .2, RD), bx("back", -5, 5, -1, 1, -5, 0, RD, mode="sub")], at=[0, 3.82, 8.6]))
    h.put("Wood_column", "lumber", *[cyl("post", [x, 1.95, 11.2], .18, 3.9, GO2) for x in (-2.4, 2.4)])
    # roof: die, two cards, wheel
    y = 10.75
    pips = []
    for face_, pts in (("f", ((-1, 1), (0, 0), (1, -1))), ("t", ((-1, -1), (1, -1), (-1, 1), (1, 1), (0, 0))), ("r", ((-1, 1), (1, -1))), ("l", ((-1, -1), (1, 1), (-1, 1), (1, -1))), ("b", ((0, 0),))):
        for a, b in pts:
            q = dict(f=(a*.85, 1.6+b*.85, 1.62), t=(a*.85, 3.22, b*.85), r=(1.62, 1.6+b*.85, a*.85), l=(-1.62, 1.6+b*.85, a*.85), b=(a, 1.6+b, -1.62))[face_]
            pips.append(ball("pip", list(q), .62 if face_ != "b" else .9, "#3c3a3a"))
    h.put("Plastic_die", "plastic", turned("die", [box("cube", [0, 1.6, 0], [3.3, 3.3, 3.3], WH, round=.25)], -7.2, y, 0, 20))
    h.put("Plastic_pips", "plastic", turned("pips", pips, -7.2, y, 0, 20))
    for nm, x, z, ry, tilt in (("card1", -2.7, -2.6, 18, 8), ("card2", .2, -2.0, -8, -9)):
        h.put("Cardboard_cards", "cardboard", grp(nm, [bx("card", -1.6, 1.6, 0, 4.6, -.14, .14, WH, round=.12)], at=[x, y-.05, z], rotate=[0, ry, tilt]))
        dia = lambda n, u, v, s: box(n, [u, v, .15], [s, s, .12], RD, rotate=[0, 0, 45])
        h.put("Enamel_suit", "enamel", grp(nm, [dia("big", 0, 2.2, 1.1) if nm == "card2" else grp("heart", [ball("a", [-.35, 2.45, .12], [.85, .85, .18], RD), ball("b", [.35, 2.45, .12], [.85, .85, .18], RD), dia("c", 0, 2.1, .9)]),
                                               dia("s1", -1.05, 3.9, .45), dia("s2", 1.05, .7, .45)], at=[x, y-.05, z], rotate=[0, ry, tilt]))
    wx, wz = 6.3, 0.5
    h.put("Wood_wheel", "lumber", lathe("tub", [wx, y, wz], [[3.4, 0], [3.9, .5], [3.9, 1.2], [3.6, 1.4]], "#8a4f30"), )
    h.L["Wood_wheel"][2][-1] = grp("tub", [lathe("o", [0, 0, 0], [[3.4, 0], [3.9, .5], [3.9, 1.2], [3.6, 1.4]], "#8a4f30"), cyl("i", [0, 1.45, 0], 3.3, 1.1, "#8a4f30", mode="sub")], at=[wx, y, wz])
    h.put("Wood_disc", "lumber", cyl("floor", [wx, y+.95, wz], 3.35, .25, "#b5793f"), lathe("cone", [wx, y+1.0, wz], [[2.0, 0], [1.6, .3], [.4, .55]], "#c99550"))
    h.put("Enamel_red", "enamel", grp("seg", [bx("s", -.3, .3, -.1, .12, 2.15, 3.15, RD)], at=[wx, y+1.1, wz], repeat=rad(12, 0)))
    h.put("Enamel_black", "enamel", grp("turn", [grp("seg", [bx("s", -.3, .3, -.1, .11, 2.15, 3.15, "#37363c")], repeat=rad(12, 0))], at=[wx, y+1.1, wz], rotate=[0, 15, 0]))
    h.put("Brass_spindle", "brass", lathe("pin", [wx, y+1.45, wz], [[.5, 0], [.2, .3], [.16, 1.1], [.32, 1.35], [.05, 1.7]], BRASS), rod("h1", (wx-1.1, y+2.45, wz), (wx+1.1, y+2.45, wz), .14, BRASS), rod("h2", (wx, y+2.45, wz-1.1), (wx, y+2.45, wz+1.1), .14, BRASS))
    return done(h, "Casino 22 m: gilded two storey house with arched coloured windows and columns, fan gable and striped canopy; a die, two cards and a roulette wheel on the roof", setting=["city"])


# ---------------------------------------------------------------- nightclub

@piece("nightclub")
def nightclub():
    # club 16 x 12 m, parapet 6.6 m, cocktail glass on the roof to 13 m
    WA, WA2, PU, PK, BL, DK, VI = "#4a4262", "#38324c", "#9b55c6", "#e066b4", "#4fb4dc", "#2e2a3d", "#7d3f9e"
    h = H(); x0, x1, z0, z1, c = -8, 8, -6, 6, 3.2; cm = {"fr": c, "fl": c}
    W = body(h, "Plaster", "plaster", x0, x1, z0, z1, 0, 5.8, WA, cut_=cm, t=.3); F = rect(x0, x1, z0, z1)
    belt(h, x0, x1, z0, z1, 0, .5, DK, .14, cm, layer_="Stone_base")
    flat(h, x0, x1, z0, z1, 5.8, WA2, WA, DK, cut_=cm, ph=.7, layer_="Plaster", mat="plaster")
    belt(h, x0, x1, z0, z1, 4.75, 5.0, PK, .26, cm, layer_="Plastic_neon_pink", mat="plastic")
    belt(h, x0, x1, z0, z1, 5.25, 5.5, PU, .22, cm, layer_="Plastic_neon", mat="plastic")
    fl, fr = chamface(x0, x1, z1, c, "fl"), chamface(x0, x1, z1, c, "fr")
    def poster(Fc, u, w, hh, col, col2):
        h.put("Plastic_frame", "plastic", on("p", Fc, [grp("f", [bx("o", u-w/2, u+w/2, 1.2, 1.2+hh, -.1, .2, col, round=.15), bx("i", u-w/2+.18, u+w/2-.18, 1.38, 1.02+hh, .06, 1, col, mode="sub")])]))
        h.put("Enamel_panel", "enamel", on("s", Fc, [bx("back", u-w/2+.1, u+w/2-.1, 1.3, 1.1+hh, -.05, .09, VI), rod("a", (u-w*.28, 1.55, .12), (u+w*.22, .85+hh, .12), .11, col2), rod("b", (u-w*.25, .9+hh*.8, .12), (u+w*.2, 1.7, .12), .08, col2)]))
    poster(fl, 0, 3.0, 2.6, PU, PK); poster(fr, 0, 3.0, 2.6, PK, BL)
    for f in "lr": poster(F[f], -1.0, 3.6, 2.6, PU if f == "l" else BL, PK)
    for u in (-3.4, 3.4): poster(F["f"], u, 1.9, 3.0, BL, PK)
    double(h, (W,), F["f"], 0, .12, 1.25, 3.0, PU, PK, trim="Plastic_frame", tmat="plastic")
    door(h, (W,), F["b"], -4, .12, 1.3, 2.4, DK, WA2, name="backdoor", glazed=False, trim="Plastic_frame", tmat="plastic")
    win(h, (W,), F["b"], 2.5, 2.8, 2.0, 1.0, DK, nx=2, sx=3.4, trim="Plastic_frame", tmat="plastic", sill=False, gc="#8a63b0")
    # fins beside the door, sign board over it
    for x in (-2.15, 2.15):
        h.put("Plastic_fin", "plastic", quad("fin", [(x-.22, 0), (x+.22, 0), (x+.5*(1 if x > 0 else -1)+.34, 6.9), (x+.5*(1 if x > 0 else -1)-.34, 6.9)], 5.9, 6.7, BL, soft=.1), bx("cap", x+(.5 if x > 0 else -.5)-.45, x+(.5 if x > 0 else -.5)+.45, 6.8, 7.15, 5.85, 6.75, PK, round=.3))
    h.put("Plastic_sign", "plastic", bx("board", -2.0, 2.0, 3.55, 4.75, 5.85, 6.35, DK, round=.2), grp("rim", [bx("o", -2.15, 2.15, 3.45, 4.85, 6.05, 6.3, PK, round=.3), bx("i", -1.95, 1.95, 3.62, 4.68, 5, 8, PK, mode="sub")]))
    h.put("Plastic_stars", "plastic", *[box("star", [x, 4.15, 6.38], [s, s, .14], col, rotate=[0, 0, a]) for x, s, col in ((-1.1, .42, BL), (0, .62, "#f0c34a"), (1.1, .42, PK)) for a in (0, 45)])
    h.put("Stone_step", "stone", bx("mat", -1.8, 1.8, 0, .12, 6.0, 7.3, "#7a5c9c"))
    h.put("Iron_bin", "cast_iron", cyl("bin", [3.3, .55, 6.55], .35, 1.1, VI, round=.2), cyl("lid", [3.3, 1.18, 6.55], .42, .2, DK, round=.4), bx("tie", 2.95, 3.65, .3, .5, 5.9, 6.4, DK))
    # the cocktail glass with two straws
    y = 5.85
    h.put("Clear_glass_cocktail", "clear_glass", grp("glass", [lathe("o", [0, 0, 0], [[1.5, 0], [1.45, .14], [.24, .4], [.2, 3.3], [.45, 3.6], [2.5, 5.9]], "#c4e4ee"), lathe("in", [0, 0, 0], [[.1, 3.8], [2.4, 6.1]], "#c4e4ee", mode="sub")], at=[0, y, .6]))
    h.put("Plastic_straw_blue", "plastic", bent("s", [(.1, y+3.95, .6), (-1.7, y+7.0, .4), (-2.5, y+7.1, .4)], .14, BL, f=.3))
    h.put("Plastic_straw_yellow", "plastic", bent("s", [(-.1, y+3.95, .8), (1.7, y+7.2, .6), (2.5, y+7.4, .6)], .14, "#f0c34a", f=.3))
    def note(x, z, col, two, lay):
        kids = [ball("head", [0, .65, 0], [1.6, 1.25, .9], col), rod("stem", (.65, .7, 0), (.65, 4.2, 0), .2, col, round_=1)]
        if two: kids += [ball("head2", [2.3, 1.05, 0], [1.6, 1.25, .9], col), rod("stem2", (2.95, 1.1, 0), (2.95, 4.6, 0), .2, col, round_=1), rod("beam", (.65, 4.1, 0), (2.95, 4.5, 0), .34, col, round_=.5)]
        else: kids += [spl("flag", [[.65, 4.2, 0, .24], [1.55, 3.45, 0, .3], [1.6, 2.45, 0, .14]], col)]
        h.put(lay, "plastic", turned("note", [grp("n", kids)], x, y, z, 0))
    note(-5.0, .3, BL, False, "Plastic_note_blue"); note(3.3, .3, PK, True, "Plastic_note_pink")
    return done(h, "Nightclub 16 m: dark purple box with neon bands, double doors between two blue fins, picture panels; a cocktail glass with straws and music notes on the roof", setting=["city"], contents=None) if False else done(h, "Nightclub 16 m: dark purple box with neon bands, double doors between two blue fins, picture panels; a cocktail glass with straws and music notes on the roof", setting=["city"])


# ---------------------------------------------------------------- bowling alley

@piece("bowling_alley")
def bowling_alley():
    # lanes hall 24 x 17 m, parapet 6.3 m, pins on the roof to 13 m
    CR, RD, BL, WH, FR, NV = "#eee0c0", "#cf4a3d", "#4c6f9c", "#f3f0e8", "#5a7f9e", "#2f4f80"
    h = H(); x0, x1, z0, z1, r = -12, 12, -8.5, 8.5, 4.6; rn = {"fl": r}
    W = body(h, "Plaster", "plaster", x0, x1, z0, z1, 0, 5.6, CR, rnd=rn, t=.35); F = rect(x0, x1, z0, z1)
    belt(h, x0, x1, z0, z1, 0, 1.1, BL, .1, rnd=rn, layer_="Ceramic_base", mat="ceramic")
    flat(h, x0, x1, z0, z1, 5.6, "#b9b2a6", CR, WH, rnd=rn, ph=.6, layer_="Plaster", mat="plaster")
    belt(h, x0, x1, z0, z1, 5.7, 6.15, RD, .34, rnd=rn, layer_="Enamel_trim", mat="enamel")
    belt(h, x0, x1, z0, z1, 3.55, 3.75, RD, .14, rnd=rn, layer_="Enamel_line", mat="enamel")
    # glazed round corner
    cx, cz = x0+r, z1-r
    W["g"]["children"].append(grp("cornercut", [cyl("o", [cx, 1.9, cz], r+1, 3.2, CR, round=0), cyl("i", [cx, 1.9, cz], r-.8, 5, CR, mode="sub", round=0), bx("px", cx, cx+10, 0, 5, cz-10, cz+10, CR, mode="sub"), bx("nz", cx-10, cx+10, 0, 5, cz-10, cz, CR, mode="sub")], mode="sub"))
    quarter = lambda n, kids: grp(n, kids+[bx("px", cx, cx+10, -1, 8, cz-10, cz+10, FR, mode="sub"), bx("nz", cx-10, cx+10, -1, 8, cz-10, cz, FR, mode="sub")])
    h.put("Glass_corner", "clear_glass", quarter("g", [cyl("o", [cx, 1.9, cz], r-.2, 3.1, GLASS, round=0), cyl("i", [cx, 1.9, cz], r-.35, 5, GLASS, mode="sub", round=0)]))
    for y in (.45, 3.4): h.put("Aluminium_corner", "aluminium", quarter("rail", [cyl("o", [cx, y, cz], r-.1, .22, WH, round=0), cyl("i", [cx, y, cz], r-.45, 1, WH, mode="sub", round=0)]))
    h.put("Aluminium_corner", "aluminium", *[rod("m", (cx-(r-.22)*sn(a), .4, cz+(r-.22)*cs(a)), (cx-(r-.22)*sn(a), 3.45, cz+(r-.22)*cs(a)), .12, WH) for a in (0, 18, 36, 54, 72, 90)])
    # canopy
    h.put("Enamel_canopy", "enamel", grp("round", [cyl("o", [cx, 3.95, cz], r+1.1, .6, RD, round=.1), cyl("i", [cx, 3.95, cz], r-.5, 2, RD, mode="sub"), bx("px", cx, cx+10, 3, 5, cz-10, cz+10, RD, mode="sub"), bx("nz", cx-10, cx+10, 3, 5, cz-10, cz, RD, mode="sub")]),
          bx("straight", cx-.05, 3.0, 3.65, 4.25, z1-.2, z1+1.1, RD, round=.1), bx("entry", 2.8, 10.0, 3.85, 4.55, z1-.2, z1+1.9, RD, round=.15), bx("edge", 2.75, 10.05, 4.0, 4.25, z1+1.75, z1+2.0, WH))
    curtain(h, (W,), F["f"], -2.3, .45, 8.6, 2.9, 6, 1, WH, .14)
    curtain(h, (W,), F["f"], 9.6, .45, 3.4, 2.9, 2, 1, WH, .14)
    double(h, (W,), F["f"], 5.6, .12, 1.3, 3.0, FR, WH, trim="Aluminium_trim", tmat="aluminium")
    curtain(h, (W,), F["r"], 2.0, 1.4, 8.0, 1.8, 5, 1, WH, .14)
    curtain(h, (W,), F["l"], -3.0, 1.4, 6.0, 1.8, 4, 1, WH, .14)
    door(h, (W,), F["b"], -7, .12, 1.3, 2.4, BL, WH, name="backdoor", glazed=False, trim="Aluminium_trim", tmat="aluminium")
    win(h, (W,), F["b"], 3, 1.8, 2.0, 1.2, FR, nx=3, sx=4.0, trim="Aluminium_trim", tmat="aluminium")
    y = 5.65
    pin = [[.85, 0], [1.25, .7], [1.55, 1.8], [1.45, 2.8], [.9, 3.9], [.6, 4.6], [.6, 5.1], [.85, 5.8], [.8, 6.3], [.5, 6.75], [.05, 6.9]]
    def put_pin(x, z, s, tilt):
        g = [lathe("pin", [0, 0, 0], P2(pin, s), WH)]
        h.put("Plastic_pin", "plastic", grp("pin", g, at=[x, y, z], rotate=[0, 0, tilt]))
        h.put("Enamel_pinstripe", "enamel", grp("bands", [ring("a", 4.55*s, 4.8*s, .68*s, .45*s, RD), ring("b", 5.0*s, 5.25*s, .72*s, .45*s, RD)], at=[x, y, z], rotate=[0, 0, tilt]))
    P2 = lambda pr, s: [P(a*s, b*s) for a, b in pr]
    put_pin(-5.2, -1.2, 1.05, 7); put_pin(3.4, -2.0, 1.1, -8); put_pin(7.6, 3.0, .6, -14)
    h.put("Plastic_ball", "plastic", grp("ball", [ball("b", [0, 0, 0], 4.3, NV), ball("h1", [-.35, .95, 1.93], .55, NV, mode="sub"), ball("h2", [.45, 1.05, 1.85], .55, NV, mode="sub"), ball("h3", [.1, .15, 2.15], .6, NV, mode="sub")], at=[-.8, y+2.0, 1.2]))
    return done(h, "Bowling alley 24 m: cream hall with a glazed round corner under a red canopy, red roof trim; two great pins, a small one and a bowling ball on the roof", setting=["city"])


# ---------------------------------------------------------------- old movie theater

@piece("movie_theater_old")
def movie_theater_old():
    # 1930s picture house 14 x 12 m, parapet 10.6 m, marquee, upright sign and film reel to 16 m
    BR, BR2, CR, RD, OR, FR, WH, MET = "#ad5a45", "#8f4636", "#ecd39c", "#c04434", "#d9772f", "#5c3a2c", "#f4efe0", "#a9aeb2"
    h = H(); x0, x1, z0, z1 = -7, 7, -6, 6
    W = body(h, "Brick", "brick", x0, x1, z0, z1, 0, 10.0, BR); F = rect(x0, x1, z0, z1)
    belt(h, x0, x1, z0, z1, 0, .7, BR2, .16, layer_="Stone_base")
    belt(h, x0, x1, z0, z1, 4.3, 4.65, CR, .14); belt(h, x0, x1, z0, z1, 9.2, 9.6, CR, .2)
    flat(h, x0, x1, z0, z1, 10.0, "#8f8a82", BR, CR, ph=.6, layer_="Brick", mat="brick")
    # centre front: cream fluted panel rising above the parapet
    h.put("Plaster_front", "plaster", bx("panel", -3.9, 3.9, 4.5, 10.9, 5.8, 6.25, CR, round=.05), bx("mid", -2.6, 2.6, 10.8, 11.6, 5.8, 6.2, CR, round=.05),
          grp("flutes", [bx("f", -.16, .16, 4.7, 11.0, 6.15, 6.45, "#f4e2b4", round=.3)], repeat=lin(10, 1, 1, .8, 0, 0)), bx("cap", -4.1, 4.1, 10.85, 11.1, 5.75, 6.5, "#dcbc80"))
    for x in (-4.5, 4.5):
        h.put("Brick_pier", "brick", bx("pier", x-.65, x+.65, 0, 11.4, 5.6, 6.35, BR))
        h.put("Stone_trim", "stone", bx("cap", x-.8, x+.8, 11.3, 11.75, 5.45, 6.5, CR, round=.1))
    k = dict(arch=True, trim="Wood_frame", tmat="lumber", bars=2, rows=3)
    for u in (-5.95, 5.95):
        win(h, (W,), F["f"], u, 5.5, 1.0, 3.0, FR, **k)
        win(h, (W,), F["f"], u, 1.4, 1.1, 2.0, FR, trim="Wood_frame", tmat="lumber", bars=2)
    for f in "lr": win(h, (W,), F[f], 0, 5.5, 1.1, 3.0, FR, nx=3, sx=3.4, **k)
    win(h, (W,), F["r"], 2.6, 1.4, 1.3, 2.0, FR, trim="Wood_frame", tmat="lumber")
    win(h, (W,), F["b"], 0, 5.8, 1.0, 1.6, FR, nx=3, sx=3.6, trim="Wood_frame", tmat="lumber")
    door(h, (W,), F["b"], -4, .12, 1.3, 2.4, FR, CR, name="backdoor", glazed=False, trim="Wood_frame", tmat="lumber")
    # entrance: two pairs of doors and a ticket booth between them
    for u, nm, hg in ((-3.15, "door", -1), (-1.85, "door_2", 1), (1.85, "door_3", -1), (3.15, "door_right", 1)):
        door(h, (W,), F["f"], u, .12, 1.3, 2.9, FR, CR, name=nm, hinge=hg, trim="Wood_frame", tmat="lumber", step=False)
    h.put("Wood_booth", "lumber", grp("booth", [cyl("base", [0, .7, 6.15], 1.0, 1.4, RD, round=.06), cyl("sill", [0, 1.45, 6.15], 1.1, .16, CR), cyl("roof", [0, 2.95, 6.15], 1.1, .3, RD, round=.2)]), *[rod("post", (.92*sn(a), 1.45, 6.15+.92*cs(a)), (.92*sn(a), 2.85, 6.15+.92*cs(a)), .09, CR) for a in (-80, -28, 28, 80)])
    h.put("Glass_booth", "clear_glass", cyl("g", [0, 2.15, 6.15], .86, 1.35, GLASS, round=0))
    h.put("Stone_step", "stone", bx("step", -4.0, 4.0, 0, .12, 6.0, 7.6, "#a9a49c"))
    # marquee: a pointed canopy with plain letter boards and bulbs
    h.put("Steel_marquee", "steel", bx("core", -4.2, 4.2, 3.5, 5.3, 6.0, 8.2, RD, round=.08), bx("top", -4.45, 4.45, 5.25, 5.55, 5.9, 8.45, OR, round=.15), bx("bottom", -4.45, 4.45, 3.25, 3.55, 5.9, 8.45, OR, round=.15))
    h.put("Enamel_board", "enamel", bx("front", -3.8, 3.8, 3.75, 5.05, 8.1, 8.32, WH), *[bx("side", x-.13, x+.13, 3.75, 5.05, 6.35, 7.95, WH) for x in (-4.22, 4.22)])
    bulbs = [grp("row", [ball("b", [0, y, 8.45], .24, "#f7e3a0")], repeat=lin(17, 1, 1, .52, 0, 0)) for y in (3.4, 5.4)]
    bulbs += [grp("row", [ball("b", [x, y, 7.2], .24, "#f7e3a0")], repeat=lin(1, 1, 5, 0, 0, .48)) for x in (-4.45, 4.45) for y in (3.4, 5.4)]
    h.put("Plastic_bulbs", "plastic", *bulbs)
    h.put("Steel_marquee", "steel", grp("crest", [cyl("c", [0, 5.5, 8.1], 1.1, .3, OR, axis="z"), bx("low", -2, 2, 3, 5.45, 7, 9, OR, mode="sub")]))
    # upright blade sign
    h.put("Enamel_blade", "enamel", bx("blade", -.65, .65, 5.4, 13.2, 6.3, 7.35, RD, round=.15), cyl("top", [0, 13.2, 6.85], .65, 1.05, RD, axis="z", round=.15), bx("strip", -.36, .36, 6.0, 12.9, 7.3, 7.46, OR, round=.3), ball("fin", [0, 14.05, 6.85], .5, OR))
    h.put("Plastic_bulbs", "plastic", grp("col", [ball("b", [0, 9.45, 7.5], .34, "#f7e3a0")], repeat=lin(1, 9, 1, 0, .76, 0)), *[grp("col", [ball("b", [x, 9.45, 7.36], .2, "#f7e3a0")], repeat=lin(1, 15, 1, 0, .5, 0)) for x in (-.52, .52)])
    # film reel standing on the roof
    ry_, rz, R = 13.2, 3.2, 3.1
    holes = [grp("h", [cyl("h", [0, 1.85, 0], .72, 3, MET, axis="z", round=0)], repeat=rad(5, 0, "z"), mode="sub")]
    for zz, nm in ((rz-.5, "back"), (rz+.5, "front")):
        h.put("Steel_reel", "steel", grp(nm, [cyl("disc", [0, 0, 0], R, .26, MET, axis="z", round=.2), *holes], at=[0, ry_, zz]))
        h.put("Steel_reel", "steel", grp("rim", [torus("t", [0, 0, 0], R-.05, .17, "#c3c7ca", axis="z")], at=[0, ry_, zz]))
    h.put("Steel_reel", "steel", cyl("hub", [0, ry_, rz], .8, 1.5, "#80868b", axis="z"), cyl("pin", [0, ry_, rz+.8], .32, .4, "#c3c7ca", axis="z"), *[bx("stand", x-.2, x+.2, 10.0, 11.0, rz-.4, rz+.4, "#55595e") for x in (-1.3, 1.3)])
    h.put("Plastic_film", "plastic", cyl("film", [0, ry_, rz], 1.6, .8, "#45434a", axis="z"))
    return done(h, "Old movie theater 14 m: brick picture house with a fluted cream front, marquee with plain boards and bulbs, upright sign, ticket booth between the doors, a great film reel on the roof",
                setting=["city", "town"], aka=["old cinema", "picture house"])


run(__file__)
