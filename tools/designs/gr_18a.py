"""Sheet 18 rows 1-2: shops and restaurants. Front +z, metres, true size (shops 9 to 14 m wide). Shared shop helpers on top."""
import pathlib, sys, math, contextlib
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *
from gr_03a import H, turned, quad
OUT.clear()   # gr_03a's houses are not ours to build
if __name__ != "__main__":
    def piece(i): return lambda f: f   # imported for the helpers: register no pieces

GLASS, DARK, BRASS = "#5f7f95", "#3c3a3a", "#c9a451"


def body(h, layer, mat, w, d, y0, y1, c, cham=0, rnd=0, t=.25, hollow=True, open_=False, x=0, z=0):
    """Building block w x d from y0 to y1, front corners chamfered (cham) or all corners rounded (rnd), hollow; returns what cut() needs."""
    def plan(n, w, d, a, b, r, cm, **k):
        if r > 0:
            kids = [bx("x", -w/2, w/2, a, b, -d/2+r, d/2-r, c), bx("z", -w/2+r, w/2-r, a, b, -d/2, d/2, c)]
            kids += [cyl("corner", [sx*(w/2-r), (a+b)/2, sz*(d/2-r)], r, b-a, c, round=0) for sx in (-1, 1) for sz in (-1, 1)]
        else:
            kids = [bx("box", -w/2, w/2, a, b, -d/2, d/2, c)]
            if cm > 0:
                B = 3.0; q = (B/2-cm*.7071)*.7071
                kids += [box("chamfer", P(sx*(w/2+q), (a+b)/2, d/2+q), P(B, b-a+1, B), c, rotate=[0, 45, 0], mode="sub") for sx in (-1, 1)]
        return grp(n, kids, **k)
    g = grp(layer, [plan("outer", w, d, y0, y1, rnd, cham)], at=[0, 0, 0])
    if hollow:
        a, b = (y0-.5, y1+.5) if open_ else (y0+.15, y1-.12)
        g["children"].append(plan("inner", w-2*t, d-2*t, a, b, max(rnd-t, 0), max(cham-.6*t, 0), mode="sub"))
    if x or z: g["at"] = P(x, 0, z)
    h.put(layer, mat, g)
    return dict(g=g, c=c, x=x, z=z)


def faces(w, d, cham=0, x=0, z=0):
    """Wall faces of a body as (x, z, turn): f, b, l, r and the chamfers fl, fr."""
    F = dict(f=(x, z+d/2, 0), b=(x, z-d/2, 180), r=(x+w/2, z, 90), l=(x-w/2, z, -90))
    if cham: F.update(fr=(x+w/2-cham/2, z+d/2-cham/2, 45), fl=(x-w/2+cham/2, z+d/2-cham/2, -45))
    return F


def on(n, F, kids, y=0, **k):
    """Shapes written in a wall's own frame (x along it, z out of it) set onto that face."""
    return turned(n, kids, F[0], y, F[1], F[2], **k)


def cut(Ws, F, u, y, w, hh, deep=.6):
    """Hole through the walls Ws on face F."""
    for W in Ws:
        g = on("cut", (F[0]-W["x"], F[1]-W["z"], F[2]), [bx("hole", u-w/2, u+w/2, y, y+hh, -deep, .4, W["c"])], mode="sub")
        W["g"]["children"].append(g)


def pane(h, Ws, F, u, y, w, hh, tc, bars=2, head=None, sill=True, trim="Wood_trim", tmat="lumber"):
    """Big recessed shop window: hole, thick frame, mullions, glass, sill and an optional transom bar."""
    cut(Ws, F, u, y, w, hh)
    kids = [grp("frame", [bx("rim", u-w/2-.05, u+w/2+.05, -.05, hh+.05, -.2, .04, tc), bx("open", u-w/2+.11, u+w/2-.11, .11, hh-.11, -.6, .4, tc, mode="sub")])]
    kids += [bx("mullion", u-w/2+w*i/bars-.045, u-w/2+w*i/bars+.045, .06, hh-.06, -.17, -.03, tc) for i in range(1, bars)]
    if head: kids.append(bx("transom", u-w/2+.06, u+w/2-.06, hh*head-.05, hh*head+.05, -.175, -.025, tc))
    if sill: kids.append(bx("sill", u-w/2-.14, u+w/2+.14, -.14, 0, -.14, .16, tc, round=.15))
    h.put(trim, tmat, on("window", F, kids, y))
    h.put("Glass", "clear_glass", on("glass", F, [bx("pane", u-w/2+.06, u+w/2-.06, .06, hh-.06, -.14, -.09, GLASS)], y))


def door(h, Ws, F, u, y, w, hh, c, tc, name="door", glazed=True, trim="Wood_trim", tmat="lumber", leaf_mat="lumber", step="#a9a49c"):
    """Shop door with its frame and step, leaf (glazed or panelled) and handle as a hinged part."""
    cut(Ws, F, u, y, w, hh)
    a = w/2-.09; top = hh-.09
    h.put(trim, tmat, on("case", F, [grp("case", [bx("rim", u-w/2-.06, u+w/2+.06, 0, hh+.07, -.22, .06, tc), bx("open", u-a, u+a, -.2, top, -.6, .4, tc, mode="sub")])], y))
    leaf = [bx("leaf", u-a-.01, u+a+.01, .02, top+.01, -.16, -.08, c)]
    if glazed: leaf.append(bx("light", u-a+.14, u+a-.14, top*.36, top-.16, -.4, .2, c, mode="sub"))
    else: leaf += [bx("panel", u-a+.14, u+a-.14, p, q, -.1, .1, c, mode="sub") for p, q in ((.18, top*.42), (top*.5, top-.16))]
    leaf.append(bx("kick", u-a+.14, u+a-.14, .12, top*.26, -.1, -.065, c))
    h.put(f"Wood_{name}" if leaf_mat == "lumber" else f"Steel_{name}", leaf_mat, on("leaf", F, [grp("leaf", leaf)], y))
    if glazed: h.put(f"Glass_{name}", "clear_glass", on("light", F, [bx("light", u-a+.12, u+a-.12, top*.36-.02, top-.14, -.14, -.1, GLASS)], y))
    h.put(f"Brass_{name}", "brass", on("handle", F, [rod("bar", (u+a-.14, top*.38, -.03), (u+a-.14, top*.55, -.03), .035, BRASS),
                                                   rod("p", (u+a-.14, top*.40, -.1), (u+a-.14, top*.40, -.03), .03, BRASS), rod("q", (u+a-.14, top*.53, -.1), (u+a-.14, top*.53, -.03), .03, BRASS)], y))
    if y > .02: h.put("Stone_step", "stone", on("step", F, [bx("step", u-w/2-.3, u+w/2+.3, -y, 0, -.1, .45, step, round=.1)], y))
    lx, lz, ry = u-a, -.12, F[2]
    h.parts[name] = part([n for n in h.L if n.endswith("_"+name)], "hinge", [F[0]+lx*cs(ry)+lz*sn(ry), y, F[1]-lx*sn(ry)+lz*cs(ry)], [0, 1, 0])


def awning(h, F, u, y, w, c1, c2, out=.95, drop=.55, n=7, layer="Canvas", mat="canvas"):
    """Sloping awning in broad stripes with a scalloped valance; y is where it meets the wall."""
    l = math.hypot(out, drop); ang = math.degrees(math.atan2(drop, out)); s = w/n; kids = []
    for i in range(n):
        x = u-w/2+s*(i+.5); c = (c1, c2)[i % 2]; lift = .006*(i % 2)
        kids += [box("stripe", P(x, y-drop/2+lift, out/2-.03), P(s+.004, .1, l+.06), c, rotate=[round(ang, 2), 0, 0]),
                 bx("valance", x-s/2-.002, x+s/2+.002, y-drop-.2, y-drop+.03+lift, out-.07, out+.03+lift, c),
                 cyl("scallop", [x, y-drop-.19, out-.02+lift/2], s*.46, .1+lift, c, axis="z", round=.3)]
    h.put(layer, mat, on("awning", F, kids))


def flat_roof(h, w, d, y, roof, par, cope, cham=0, rnd=0, ph=.45, layer="Plaster", mat="plaster", vents=True):
    """Flat roof slab, parapet with a proud coping, and two vents at the back."""
    body(h, "Concrete_roof", "concrete", w-.2, d-.2, y-.16, y+.04, roof, cham=max(cham-.08, 0), rnd=max(rnd-.1, 0), hollow=False)
    body(h, f"{layer}_parapet", mat, w+.14, d+.14, y-.14, y+ph, par, cham=cham, rnd=rnd and rnd+.07, t=.3, open_=True)
    body(h, f"{layer}_coping", mat, w+.34, d+.34, y+ph-.04, y+ph+.14, cope, cham=cham, rnd=rnd and rnd+.17, t=.48, open_=True)
    if vents:
        for x, s in ((-w*.33, .7), (w*.34, .5)):
            h.put("Steel_vent", "steel", bx("vent", x-s/2, x+s/2, y, y+.38, -d*.36, -d*.36+s, "#9ba0a4", round=.15), bx("cap", x-s/2-.06, x+s/2+.06, y+.36, y+.44, -d*.36-.06, -d*.36+s+.06, "#73787d", round=.3))


def back(h, Ws, F, c, tc, y=.12, trim="Wood_trim", tmat="lumber"):
    """The rear wall: a service door, two small windows and a vent grille."""
    door(h, Ws, F, -1.6, y, 1.15, 2.2, c, tc, name="backdoor", glazed=False, trim=trim, tmat=tmat)
    for u in (.6, 2.5): pane(h, Ws, F, u, 1.35, 1.15, 1.05, tc, bars=2, trim=trim, tmat=tmat)
    h.put("Steel_vent", "steel", on("grille", F, [bx("frame", -3.6, -2.9, 2.35, 2.85, -.05, .07, "#8d9296", round=.1)] + [bx("slat", -3.55, -2.95, v, v+.06, .05, .11, "#6c7175") for v in (2.43, 2.56, 2.69)]))


def sides(h, Ws, F, tc, d, y=.8, w=2.6, hh=1.9, aw=None, trim="Wood_trim", tmat="lumber", **k):
    """A shop window on each side wall, with awnings (colours aw) if given."""
    for f in "lr":
        u = (-1 if f == "l" else 1)*-d*.12
        pane(h, Ws, F[f], u, y, w, hh, tc, trim=trim, tmat=tmat, **k)
        if aw: awning(h, F[f], u, y+hh+.55, w+.5, *aw)


def band(h, F, y0, y1, w, c, layer="Wood_sign", mat="lumber", u=0, out=.12):
    """Plain sign board or trim strip on a wall face."""
    h.put(layer, mat, on("band", F, [bx("band", u-w/2, u+w/2, y0, y1, -.08, out, c, round=.08)]))


def plate(n, x, y, z, r, c, t=.18):
    """Round sign plate facing +z."""
    return cyl(n, [x, y, z], r, t, c, axis="z", round=.3)


# ---------------- roof models ----------------

@contextlib.contextmanager
def enlarged(h, f, p):
    """Whatever is put into h inside this block is made f times as large about the point p (roof models)."""
    n = {k: len(v[2]) for k, v in h.L.items()}
    yield
    def size(q, top):
        o = dict(q); at = lambda v: P(*[(p[i]+f*(v[i]-p[i]) if top else f*v[i]) for i in range(3)])
        for k in ("at", "from", "to"):
            if k in o: o[k] = at(o[k])
        if "points" in o: o["points"] = [at(v)+[round(v[3]*f, 4)] for v in o["points"]]
        if "size" in o: o["size"] = P(*[v*f for v in o["size"]])
        if "profile" in o: o["profile"] = [P(a*f, b*f) for a, b in o["profile"]]
        for k in ("radius", "blend"):
            if o.get(k): o[k] = round(o[k]*f, 4)
        if "children" in o: o["children"] = [size(c, False) for c in o["children"]]
        return o
    for k, v in h.L.items(): v[2][n.get(k, 0):] = [size(q, True) for q in v[2][n.get(k, 0):]]

def burger(h, x, y, z, s, tag=""):
    """Hamburger of radius s standing on y."""
    BUN, BUN2, MEAT, CHEESE, LEAF = "#e0a04e", "#d28f3f", "#7a432a", "#f4c33c", "#77ad45"
    S_ = lambda prof: [P(r*s, v*s) for r, v in prof]
    h.put("Bread"+tag, "bread", lathe("heel", [x, y, z], S_([(.75, 0), (.94, .1), (.96, .26), (.8, .34)]), BUN2),
          lathe("top", [x, y, z], S_([(.9, .7), (1.0, .8), (.93, 1.05), (.68, 1.3), (.3, 1.44), (.02, 1.47)]), BUN))
    h.put("Beef"+tag, "beef", lathe("patty", [x, y, z], S_([(.86, .3), (1.02, .38), (1.02, .48), (.9, .54)]), MEAT))
    h.put("Cheese"+tag, "cheese", box("slice", P(x, y+.55*s, z), P(1.55*s, .07*s, 1.55*s), CHEESE, rotate=[0, 45, 0], round=.3),
          *[box("drip", P(x+a*1.0*s, y+.44*s, z+b*1.0*s), P(.2*s, .26*s, .2*s), CHEESE, round=1) for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1))])
    h.put("Vegetable"+tag, "vegetable", lathe("lettuce", [x, y, z], S_([(.9, .57), (1.06, .62), (.92, .72)]), LEAF),
          *[ball("frill", P(x+1.0*s*math.cos(a), y+.63*s, z+1.0*s*math.sin(a)), P(.34*s, .16*s, .34*s), LEAF) for a in (i*math.pi/6 for i in range(12))])
    seeds = [(0, 1.47, 0)] + [(.45*math.cos(a), 1.37, .45*math.sin(a)) for a in (.3, 1.6, 2.9, 4.2, 5.4)] + [(.77*math.cos(a), 1.18, .77*math.sin(a)) for a in (.9, 2.2, 3.6, 4.9, 6.1)]
    h.put("Bread_seed"+tag, "bread", *[ball("seed", P(x+a*s, y+b*s, z+c*s), P(.13*s, .07*s, .09*s), "#f8e3b0") for a, b, c in seeds])


def teacup(h, x, y, z, s, c, rim, saucer=True):
    """Empty cup of body radius s, on a saucer."""
    if saucer:
        h.put("Porcelain", "porcelain", lathe("saucer", [x, y, z], [P(.9*s, 0), P(1.0*s, .08*s), P(1.55*s, .22*s), P(1.62*s, .34*s)], c))
        y += .16*s
    h.put("Porcelain", "porcelain", shell("cup", [P(.55*s, 0), P(.6*s, .12*s), P(.85*s, .4*s), P(.98*s, .9*s), P(1.02*s, 1.55*s)], .14*s, c, at=(x, y, z), floor=.22*s),
          grp("ear", [torus("ring", [x+1.08*s, y+.9*s, z], .44*s, .12*s, c, axis="z"), bx("keep", x+.92*s, x+2*s, y, y+2*s, z-s, z+s, c, mode="intersect")]))
    h.put("Porcelain_rim", "porcelain", torus("rim", [x, y+1.53*s, z], .95*s, .075*s, rim))


# ---------------- shops ----------------

def plinth_(h, w, d, c, hh=.55, layer="Brick_base", mat="brick", **k):
    """Base course a little proud of the walls, from the ground up to hh; put it in the cut list of doors."""
    return body(h, layer, mat, w+.16, d+.16, 0, hh, c, **k)


@piece("coffee_shop")
def coffee_shop():
    # corner cafe 9.6 x 8.6 m, parapet 4.4 m, cup on the roof to 7.2 m
    CR, BR, BD, WH, TRIM = "#efdfbd", "#8a5538", "#6e422c", "#f6efe0", "#9a6440"
    h = H(); w, d, m = 9.6, 8.6, 1.3
    W = body(h, "Plaster", "plaster", w, d, .4, 3.9, CR, cham=m); P_ = plinth_(h, w, d, BR, cham=m); Ws = (W, P_); F = faces(w, d, m)
    flat_roof(h, w, d, 3.9, "#c9b492", CR, "#d9c39a", cham=m)
    door(h, Ws, F["f"], 0, .12, 1.4, 2.5, TRIM, BD)
    awning(h, F["f"], 0, 3.45, 1.9, BD, WH, out=.7, drop=.4, n=5)
    for u in (-2.35, 2.35):
        pane(h, Ws, F["f"], u, .75, 2.0, 1.9, BD, head=.72)
        awning(h, F["f"], u, 3.3, 2.4, BD, WH, n=7)
    for f in ("fl", "fr"): pane(h, Ws, F[f], 0, .9, .9, 1.75, BD, bars=1)
    sides(h, Ws, F, BD, d, y=.75, w=3.6, aw=(BD, WH), bars=3, head=.72)
    back(h, Ws, F["b"], TRIM, BD)
    teacup(h, -.15, 3.93, .2, 2.05, WH, "#d8c8a8")
    for x in (-1.3, 1.3): h.put("Brick_base", "brick", bx("planter", x-.3, x+.3, 0, .5, 4.3, 4.8, BR, round=.15)); h.put("Leaf", "leaf", ball("bush", [x, .68, 4.55], [.58, .5, .48], "#6d9a48"))
    return h.done("Coffee shop 9.6 m: cream walls on a brick plinth, chamfered corners, brown striped awnings, a great cup and saucer on the flat roof")


@piece("pizzeria")
def pizzeria():
    # pizzeria 10.4 x 8 m, parapet 4.5 m, slice on the roof to 8 m
    CR, BR, RED, GR, WH, CRUST, CH = "#f1e2bc", "#b9593f", "#c8402f", "#3f7d4a", "#f7f1e3", "#d98f3e", "#f6cb4b"
    h = H(); w, d = 10.4, 8.0
    W = body(h, "Plaster", "plaster", w, d, .5, 4.0, CR); P_ = plinth_(h, w, d, BR, .7); Ws = (W, P_); F = faces(w, d)
    flat_roof(h, w, d, 4.0, "#cdb98f", CR, "#e6d2a4")
    for x in (-5.15, -1.05, 1.05, 5.15): h.put("Brick_pier", "brick", bx("pier", x-.22, x+.22, 0, 3.95, 3.85, 4.12, BR))
    door(h, Ws, F["f"], 0, .12, 1.35, 2.45, RED, "#8e3126")
    awning(h, F["f"], 0, 3.2, 1.8, GR, GR, out=.75, drop=.35, n=3)
    for u in (-3.1, 3.1):
        pane(h, Ws, F["f"], u, .85, 3.2, 1.85, RED, bars=2)
        awning(h, F["f"], u, 3.45, 3.7, RED, WH, n=9)
    sides(h, Ws, F, RED, d, y=.9, w=3.4, hh=1.8, aw=(RED, WH))
    back(h, Ws, F["b"], GR, "#8e3126")
    # round sign: a whole pizza on the parapet front
    h.put("Bread_sign", "bread", plate("crust", 0, 4.15, 4.28, .95, CRUST, .26))
    h.put("Cheese_sign", "cheese", plate("cheese", 0, 4.15, 4.42, .76, CH, .12))
    h.put("Pork_sign", "pork", *[plate("pep", a, 4.15+b, 4.49, .15, RED, .08) for a, b in ((0, 0), (-.45, .2), (.42, .28), (-.3, -.4), (.35, -.35), (.05, .5))])
    # the slice stands tip down, leaning back
    def tilted(n, kids): return grp(n, kids, at=[0, 4.05, .5], rotate=[-16, 0, 0])
    big = enlarged(h, 1.25, (0, 4.05, .5)); big.__enter__()
    h.put("Cheese", "cheese", tilted("slice", [quad("wedge", [(0, 0), (1.75, 3.1), (-1.75, 3.1)], -.2, .2, CH),
                                               *[rod("drip", (a, b, .06), (a, b-l, .06), .17, CH, round_=1) for a, b, l in ((-.55, 1.15, .5), (.85, 1.6, .65), (-1.2, 2.3, .45))]]))
    h.put("Bread", "bread", tilted("edge", [spl("crust", [[-1.82, 3.05, 0, .3], [-.9, 3.38, 0, .38], [.9, 3.38, 0, .38], [1.82, 3.05, 0, .3]], CRUST, blend=.05)]))
    h.put("Pork", "pork", tilted("top", [plate("pep", a, b, .23, r, "#c9392c", .1) for a, b, r in ((-.6, 2.55, .36), (.65, 2.35, .4), (-.05, 1.55, .34), (.02, .7, .22), (.5, 2.95, .2))]))
    h.put("Herb", "herb", tilted("basil", [ball("leaf", [a, b, .22], [.4, .24, .12], "#4d8a3c") for a, b in ((.05, 2.55), (.55, 1.65), (-.55, 1.8), (-1.0, 2.9))]))
    h.put("Steel_vent", "steel", rod("prop", (0, 4.0, -.9), (0, 5.8, -.2), .09, "#8a8f94"))
    big.__exit__(None, None, None)
    return h.done("Pizzeria 10 m: brick base and piers, red and white awnings, green door hood, round pizza sign and a giant slice on the roof")


@piece("burger_restaurant")
def burger_restaurant():
    # 11 x 9 m burger bar, parapet 4.5 m, burger on the roof to 7.6 m
    CR, RED, YE, OR, TRIM = "#f3e1b8", "#c23d32", "#f4c13f", "#e07b2c", "#a8362c"
    h = H(); w, d, m = 11.0, 9.0, .9
    W = body(h, "Ceramic", "ceramic", w, d, .6, 4.0, CR, cham=m); P_ = plinth_(h, w, d, RED, .8, "Ceramic_base", "ceramic", cham=m); Ws = (W, P_); F = faces(w, d, m)
    flat_roof(h, w, d, 4.0, "#b9b2a6", CR, RED, cham=m, layer="Enamel", mat="enamel")
    body(h, "Enamel_band", "enamel", w+.1, d+.1, 3.5, 3.8, RED, cham=m, t=.2, open_=True)
    door(h, Ws, F["f"], 0, .12, 1.5, 2.55, RED, TRIM)
    for u in (-2.9, 2.9):
        pane(h, Ws, F["f"], u, .95, 3.0, 1.75, TRIM, bars=3)
        awning(h, F["f"], u, 3.5, 3.4, YE, OR, n=9, out=1.05)
    for f in ("fl", "fr"): band(h, F[f], .8, 3.5, .3, RED, "Enamel_pilaster", "enamel")
    sides(h, Ws, F, TRIM, d, y=.95, w=4.2, hh=1.75, aw=(YE, OR, 1.0, .55, 9), bars=3)
    back(h, Ws, F["b"], RED, TRIM)
    burger(h, 0, 4.02, .1, 2.55)
    h.put("Steel_vent", "steel", rod("post", (0, 3.0, 4.6), (0, 3.35, 4.75), .09, "#8a8f94"))
    burger(h, 0, 3.05, 4.95, .62, "_sign")
    return h.done("Burger restaurant 11 m: cream and red tiles, yellow and orange awnings, a giant hamburger on the roof and a small one over the door")


@piece("diner")
def diner():
    # streamlined steel diner 14 x 7.5 m with a vestibule; roof signs to 8 m
    ST, ST2, RED, GY, WH = "#cfd4d8", "#aeb5bb", "#c8443e", "#8f979e", "#f5f0e6"
    h = H(); w, d, r = 14.0, 7.4, 1.7
    W = body(h, "Stainless", "stainless_steel", w, d, .45, 3.7, ST, rnd=r)
    B_ = plinth_(h, w, d, GY, .5, "Steel_base", "steel", rnd=r); Ws = (W, B_); F = faces(w, d)
    for y0, y1, c, n in ((.75, 1.05, RED, "low"), (2.78, 2.95, RED, "mid"), (3.32, 3.48, RED, "top")):
        body(h, f"Enamel_{n}", "enamel", w+.09, d+.09, y0, y1, c, rnd=r+.045, t=.15, open_=True)
    for u in (-4.6, -2.95, -1.55, 1.55, 2.95, 4.6):
        pane(h, Ws, F["f"], u, 1.3, 1.22, 1.3, ST2, bars=1, sill=False, trim="Aluminium_trim", tmat="aluminium")
    for f in "lr":
        for u in (-1.15, 0, 1.15): pane(h, Ws, F[f], u, 1.3, .95, 1.3, ST2, bars=1, sill=False, trim="Aluminium_trim", tmat="aluminium")
    door(h, Ws, F["b"], -2.5, .45, 1.15, 2.2, ST2, GY, name="backdoor", glazed=False, trim="Aluminium_trim", tmat="aluminium", leaf_mat="steel")
    for u in (.8, 3.0): pane(h, Ws, F["b"], u, 1.4, 1.3, 1.1, ST2, trim="Aluminium_trim", tmat="aluminium")
    flat_roof(h, w, d, 3.7, "#b4bac0", ST, ST2, rnd=r, ph=.3, layer="Stainless", mat="stainless_steel", vents=False)
    V = body(h, "Stainless_porch", "stainless_steel", 2.2, 1.5, .45, 3.05, ST, z=d/2+.6)
    Vb = body(h, "Steel_porch", "steel", 2.3, 1.6, 0, .48, GY, z=d/2+.6, hollow=False)
    door(h, (W, V), faces(2.2, 1.5, z=d/2+.6)["f"], 0, .45, 1.35, 2.3, RED, ST2, trim="Aluminium_trim", tmat="aluminium", leaf_mat="steel", step="#9aa1a8")
    for f in "lr": pane(h, (V,), faces(2.2, 1.5, z=d/2+.6)[f], .2, 1.3, .8, 1.3, ST2, bars=1, sill=False, trim="Aluminium_trim", tmat="aluminium")
    h.put("Enamel_hood", "enamel", bx("hood", -1.35, 1.35, 3.02, 3.26, 3.6, 5.3, RED, round=.25))
    h.put("Stone_step", "stone", bx("low", -1.1, 1.1, 0, .15, 5.0, 5.75, "#a9a49c"))
    # sign board, plain, over the porch
    h.put("Enamel_sign", "enamel", bx("board", .9, 3.7, 3.75, 4.55, 3.45, 3.75, RED, round=.5), bx("face", 1.1, 3.5, 3.93, 4.37, 3.7, 3.8, WH, round=.4))
    # fries, burger, milkshake
    y = 3.72
    big = enlarged(h, 1.6, (0, y, 0)); big.__enter__()
    h.put("Cardboard", "cardboard", grp("carton", [bx("box", -.75, .75, 0, 1.6, -.45, .45, RED, cone=-.0),
                                                   bx("mouth", -.65, .65, .25, 2, -.35, .35, RED, mode="sub"),
                                                   cyl("dip", [0, 1.75, 0], .5, 2, RED, axis="z", mode="sub")], at=[-3.3, y, -.2]))
    h.put("Vegetable_fries", "vegetable", *[box("fry", P(-3.3+a, y+1.55+q/2-.5, -.2+b), P(.19, 1.35+q, .19), ("#f3c64d", "#eab53a")[i % 2], rotate=[b*25, 0, -a*28], round=.2)
                                             for i, (a, b, q) in enumerate(((-.48, -.15, 0), (-.25, .18, .35), (0, -.18, .55), (.22, .15, .25), (.46, -.1, -.05), (-.1, .05, .2), (.3, -.22, .4), (-.38, .12, .15), (.1, .22, -.1)))])
    burger(h, -.5, y, .2, 1.1)
    h.put("Clear_glass_shake", "ceramic", lathe("shake", [2.6, y, -.4], [[.45, 0], [.48, .08], [.16, .2], [.2, .45], [.55, .8], [.75, 2.3]], "#f0a9b4"), torus("lip", [2.6, y+2.3, -.4], .73, .07, "#f7c9d0"))
    h.put("Foam", "foam", lathe("swirl", [2.6, y, -.4], [[.72, 2.28], [.76, 2.45], [.5, 2.62], [.58, 2.75], [.28, 2.92], [.32, 3.02], [.03, 3.3]], WH))
    h.put("Plastic_straw", "plastic", bent("straw", [(2.75, y+2.3, -.4), (3.2, y+3.6, -.4), (3.6, y+3.7, -.4)], .085, RED, f=.2))
    big.__exit__(None, None, None)
    return h.done("Diner 14 m: rounded stainless car with red stripes, ribbon windows, entrance porch, fries, burger and milkshake on the roof")


@piece("sushi_restaurant")
def sushi_restaurant():
    # japanese sushi house 9.6 x 7.6 m, tiled skirt roof with a wooden deck on top at 4.7 m, sushi to 6.6 m
    PL, WD, WD2, TILE, TILE2, GR, RED, WH = "#efe4cc", "#6b4229", "#99663c", "#4b515c", "#5a616d", "#3e6650", "#c4463a", "#f4efe3"
    h = H(); w, d = 9.6, 7.6
    W = body(h, "Plaster", "plaster", w, d, .2, 3.45, PL); B_ = plinth_(h, w, d, "#8e8a82", .25, "Stone_base", "stone"); Ws = (W, B_); F = faces(w, d)
    for f, L in (("f", w), ("b", w), ("l", d), ("r", d)):
        posts = [-L/2+.09, -L/6, L/6, L/2-.09] if f in "fb" else [-L/2+.09, 0, L/2-.09]
        h.put("Wood_frame", "lumber", on("frame", F[f], [bx("post", u-.11, u+.11, .2, 3.4, -.06, .09, WD) for u in posts] + [bx("beam", -L/2, L/2, 3.05, 3.3, -.06, .11, WD)]))
    def koshi(f, u, ww):
        h.put("Wood_dado", "lumber", on("dado", F[f], [bx("board", u-ww/2, u+ww/2, .25, 1.25, -.05, .05, WD2), bx("rail", u-ww/2, u+ww/2, 1.2, 1.34, -.05, .1, WD)] + [bx("batten", u-ww/2+i*ww/6-.04, u-ww/2+i*ww/6+.04, .25, 1.22, .02, .09, WD) for i in range(1, 6)]))
    def lattice(f, u, ww):
        pane(h, Ws, F[f], u, 1.5, ww, 1.3, WD, bars=4, head=.5, trim="Wood_frame")
    for u in (-3.15, 3.15): koshi("f", u, 2.9); lattice("f", u, 1.7)
    for f in "lr":
        for u in (-1.9, 1.9): koshi(f, u, 3.4)
        lattice(f, -1.9, 1.9); lattice(f, 1.9, 1.9)
    door(h, Ws, F["f"], 0, .2, 1.6, 2.35, GR, WD, step="#9a968d")
    awning(h, F["f"], 0, 3.05, 2.7, RED, WH, out=.7, drop=.4, n=9)
    back(h, Ws, F["b"], WD2, WD, y=.2)
    # skirt roof of tile, its ribs, and the deck
    hw, hd, y0, y1 = 5.7, 4.7, 3.4, 4.35
    h.put("Terracotta_roof", "terracotta", grp("roof", [turned("x", [quad("s", [(-hd, y0), (hd, y0), (3.2, y1), (-3.2, y1)], -hw, hw, TILE)], ry=90),
                                                  grp("z", [quad("s", [(-hw, y0), (hw, y0), (4.2, y1), (-4.2, y1)], -hd, hd, TILE)], mode="intersect")]))
    ang = math.degrees(math.atan2(y1-y0, 1.5)); l = math.hypot(1.5, y1-y0)
    for sg in (1, -1):
        h.put("Terracotta_rib", "terracotta", *[box("rib", P(x, (y0+y1)/2+.03, sg*3.95), P(.17, .12, l), TILE2, rotate=[round(sg*ang, 2), 0, 0], round=.6) for x in [i*.55-4.4 for i in range(17)]])
        h.put("Terracotta_rib", "terracotta", *[box("rib", P(sg*4.95, (y0+y1)/2+.03, z), P(l, .12, .17), TILE2, rotate=[0, 0, round(-sg*ang, 2)], round=.6) for z in [i*.55-3.3 for i in range(13)]])
    for sx in (-1, 1):
        for sz in (-1, 1): h.put("Terracotta_hip", "terracotta", rod("hip", (sx*hw, y0+.05, sz*hd), (sx*4.2, y1+.05, sz*3.2), .14, TILE2, round_=1))
    h.put("Wood_deck", "lumber", bx("deck", -4.2, 4.2, 4.28, 4.55, -3.2, 3.2, "#a87443"), grp("lip", [bx("o", -4.35, 4.35, 4.45, 4.72, -3.35, 3.35, WD), bx("i", -4.1, 4.1, 4, 5, -3.1, 3.1, WD, mode="sub")]))
    # nigiri and two rolls
    def nigiri(x, z, ry):
        h.put("Rice", "rice", turned("rice", [box("rice", [0, .48, 0], [2.6, .95, 1.35], WH, round=.9)], x, 4.53, z, ry))
        h.put("Fish", "fish", turned("salmon", [spl("s", [[-1.55, .72, 0, .26], [-.7, 1.08, 0, .34], [.7, 1.08, 0, .34], [1.55, .72, 0, .26]], "#ee7b45", blend=.1),
                                                 box("flesh", [0, .98, 0], [2.7, .45, 1.3], "#ee7b45", round=.9)], x, 4.53, z, ry))
        h.put("Fish_stripe", "fish", turned("stripes", [rod("s", (a-.2, 1.34, -.4), (a+.2, 1.34, .4), .065, "#f8c9a8", round_=1) for a in (-.85, -.4, .65, 1.05)], x, 4.53, z, ry))
        h.put("Herb", "herb", turned("nori", [grp("band", [box("o", [.1, .8, 0], [.6, 1.45, 1.48], "#263f2e", round=.3), box("i", [.1, .6, 0], [1, 1.25, 1.2], "#263f2e", mode="sub")])], x, 4.53, z, ry))
    big = enlarged(h, 1.22, (0, 4.53, 0)); big.__enter__()
    nigiri(-1.7, -.9, 18)
    for x, z, r, hh in ((2.0, -1.1, 1.05, 1.5), (.7, 1.5, .9, 1.0)):
        h.put("Herb", "herb", grp("maki", [cyl("o", [x, 4.53+hh/2, z], r, hh, "#2b4a35", round=.1), cyl("i", [x, 4.53+hh, z], r*.84, .3, "#2b4a35", mode="sub")]))
        h.put("Rice", "rice", cyl("rice", [x, 4.53+hh-.14, z], r*.85, .24, WH, round=.2))
        h.put("Fish", "fish", cyl("fill", [x, 4.53+hh, z], r*.4, .14, "#ee7b45", round=.3))
        h.put("Vegetable", "vegetable", ball("c", [x-r*.12, 4.53+hh+.07, z], [r*.3, .16, r*.3], "#8db54a"))
    big.__exit__(None, None, None)
    return h.done("Sushi restaurant 10 m: timber frame and plaster, lattice windows, striped hood, tiled roof with a wooden deck bearing nigiri and rolls")


@piece("bar")
def bar():
    # old west saloon 10 x 8 m: two storeys, porch and gallery, false front 7.6 m, hat to 9.6 m
    W1, W2, W3, DK, ROOF = "#c08a52", "#9e6c3d", "#d3a268", "#6b472c", "#ab7a4a"
    h = H(); w, d = 10.0, 7.6
    W = body(h, "Wood", "lumber", w, d, .5, 6.3, W1); B_ = body(h, "Wood_base", "lumber", w+.14, d+.14, 0, .55, DK); Ws = (W, B_); F = faces(w, d)
    for f, L in (("f", w), ("b", w), ("l", d), ("r", d)):
        h.put("Wood_batten", "lumber", on("boards", F[f], [bx("lap", -L/2, L/2, y, y+.07, -.04, .035, W2) for y in (1.05, 1.6, 2.15, 2.7, 4.3, 4.85, 5.4, 5.95)] + [bx("corner", s*L/2-.14, s*L/2+.14, .5, 6.3, -.14, .09, DK) for s in (-1, 1)]))
    # false front with a raised middle and cornice caps
    h.put("Wood", "lumber", bx("false", -5.1, 5.1, 6.2, 7.0, 3.5, 3.86, W1), bx("crest", -2.2, 2.2, 6.95, 7.75, 3.5, 3.86, W1))
    h.put("Wood_cornice", "lumber", *[bx("cap", a, b, y, y+.2, 3.4, 4.05, DK) for a, b, y in ((-5.3, -2.1, 6.98), (2.1, 5.3, 6.98), (-2.4, 2.4, 7.73))],
          *[bx("post", x-.2, x+.2, 6.2, 7.45, 3.45, 3.95, W2) for x in (-5.05, 5.05)])
    # flat roof behind it
    h.put("Wood_roof", "lumber", bx("roof", -5.15, 5.15, 6.25, 6.45, -3.95, 3.55, ROOF), *[bx("rim", a, b, 6.4, 6.65, c, e, DK) for a, b, c, e in ((-5.2, 5.2, -4.0, -3.75), (-5.2, -4.95, -3.9, 3.55), (4.95, 5.2, -3.9, 3.55))])
    h.put("Steel_vent", "steel", cyl("pipe", [-3.4, 6.9, -2.4], .22, 1.0, "#6d6f72"), cyl("hat", [-3.4, 7.45, -2.4], .36, .12, "#55575a"))
    # batwing doors in a dark doorway
    cut(Ws, F["f"], 0, .5, 1.9, 2.5, .8)
    h.put("Wood_trim", "lumber", on("case", F["f"], [grp("case", [bx("rim", -1.1, 1.1, .5, 3.14, -.22, .08, DK), bx("o", -.95, .95, .3, 3.0, -.6, .4, DK, mode="sub")])]))
    h.put("Wood_inside", "lumber", on("shade", F["f"], [bx("back", -1.0, 1.0, .5, 3.05, -.75, -.62, "#3b2a1d")]))
    for s, n in ((-1, "door_left"), (1, "door_right")):
        a, b = sorted((s*.05, s*.95))
        h.put(f"Wood_{n}", "lumber", on("wing", F["f"], [grp("wing", [bx("leaf", a, b, 1.05, 2.15, -.12, -.04, W3), cyl("arch", [(a+b)/2+s*.2, 2.1, -.08], .34, .08, W3, axis="z"),
                                                               *[bx("slat", a+.12, b-.12, y, y+.1, -.06, .02, W3, mode="sub") for y in (1.3, 1.55, 1.8)]])]))
        h.parts[n] = part([f"Wood_{n}"], "hinge", [s*.95, .5, 3.72], [0, 1, 0])
    for u in (-3.2, 3.2): pane(h, Ws, F["f"], u, 1.3, 1.5, 1.5, DK, head=.5)
    for u in (-3.6, -2.0, 2.0, 3.6): pane(h, Ws, F["f"], u, 4.25, .95, 1.4, DK, head=.5)
    for f in "lr":
        for u in (-1.9, 1.9):
            pane(h, Ws, F[f], u, 1.3, 1.1, 1.5, DK, head=.5); pane(h, Ws, F[f], u, 4.25, .95, 1.4, DK, head=.5)
    door(h, Ws, F["b"], -1.6, .5, 1.15, 2.25, W2, DK, name="backdoor", glazed=False)
    for u, y in ((1.2, 1.3), (-2.2, 4.25), (2.2, 4.25)): pane(h, Ws, F["b"], u, y, 1.0, 1.3, DK, head=.5)
    steps_ = [bx("s", -1.5, 1.5, 0, .5-.17*k, 5.9+.32*k-.02, 5.9+.32*(k+1), W2) for k in range(3)]
    h.put("Wood_base", "lumber", bx("porch", -5.6, 5.6, 0, .5, 3.8, 5.9, W2), *steps_)
    # porch roof, posts, rails
    h.put("Wood_porch_roof", "lumber", box("slope", [0, 3.55, 4.95], [11.6, .16, 2.45], ROOF, rotate=[14, 0, 0]), *[box("seam", P(x, 3.64, 4.95), P(.1, .1, 2.45), DK, rotate=[14, 0, 0]) for x in (-4.8, -3.6, -2.4, -1.2, 0, 1.2, 2.4, 3.6, 4.8)])
    xs = (-5.45, -3.3, -1.25, 1.25, 3.3, 5.45)
    h.put("Wood_post", "lumber", *[bx("post", x-.11, x+.11, .45, 3.3, 5.6, 5.82, DK) for x in xs], bx("beam", -5.65, 5.65, 3.08, 3.28, 5.58, 5.86, DK))
    for a, b in zip(xs, xs[1:]):
        if (a, b) == (-1.25, 1.25): continue
        h.put("Wood_rail", "lumber", rod("hand", (a, 1.4, 5.71), (b, 1.4, 5.71), .09, W3), *[rod("bal", (a+(b-a)*i/5, .5, 5.71), (a+(b-a)*i/5, 1.4, 5.71), .055, W3) for i in range(1, 5)])
    # lantern sign board, plain, with a horseshoe
    band(h, F["f"], 3.95, 6.0, 2.0, W2)
    h.put("Iron", "iron", on("shoe", F["f"], [grp("shoe", [plate("o", 0, 5.0, .2, .55, "#4a4a4c", .14), plate("i", 0, 5.0, .2, .32, "#4a4a4c", .5) | {"mode": "sub"}, bx("gap", -.25, .25, 4.3, 4.85, 0, .5, "#4a4a4c", mode="sub")])]))
    # the hat on the roof
    def tip(n, kids): return grp(n, kids, at=[0, 7.93, 2.3], rotate=[9, 0, 6])
    big = enlarged(h, 1.2, (0, 7.93, 2.3)); big.__enter__()
    h.put("Wood", "lumber", bx("stand", -.6, .6, 6.4, 8.0, 1.7, 2.9, W2))
    h.put("Leather", "leather", tip("hat", [lathe("brim", [0, 0, 0], [[1.6, 0], [2.15, .14], [2.3, .42], [2.18, .46], [1.6, .47]], "#8a5a33"),
                                           grp("top", [lathe("crown", [0, 0, 0], [[1.2, .05], [1.12, .7], [1.0, 1.35], [.7, 1.65], [.1, 1.72]], "#8a5a33"),
                                                       spl("dent", [[0, 1.9, -1.2, .28], [0, 1.72, 0, .36], [0, 1.9, 1.2, .28]], "#7a4e2c") | {"mode": "sub", "blend": .25}]),
                                           lathe("inner", [0, 0, 0], [[1.6, 0], [1.62, .3]], "#8a5a33")]))
    h.put("Leather_band", "leather", tip("band", [ring("band", .28, .56, 1.21, 1.0, "#4a2f1e"), plate("buckle", 0, .42, 1.2, .14, "#4a2f1e", .12)]))
    big.__exit__(None, None, None)
    return h.done("Old west saloon 11 m: two storeys of boards, false front, porch with posts and rails, batwing doors, a great cowboy hat on the roof")


@piece("tea_house_modern")
def tea_house_modern():
    # modern tea house 9.4 x 7.4 m, green roof with flat top at 4.5 m, kettle to 7.6 m
    PL, WD, WD2, GR, GR2, BR = "#efe8d5", "#6e4a30", "#b58552", "#57745a", "#6c8a6d", "#a9603c"
    h = H(); w, d = 9.4, 7.4
    W = body(h, "Plaster", "plaster", w, d, .3, 3.4, PL); B_ = plinth_(h, w+.5, d+.5, "#9a9890", .32, "Stone_base", "stone", hollow=False); Ws = (W,); F = faces(w, d)
    for f, L in (("f", w), ("b", w), ("l", d), ("r", d)):
        h.put("Wood_frame", "lumber", on("frame", F[f], [bx("post", u-.1, u+.1, .3, 3.35, -.06, .1, WD) for u in (-L/2+.09, L/2-.09)] + [bx("beam", -L/2, L/2, 3.0, 3.25, -.06, .12, WD), bx("sole", -L/2, L/2, .3, .5, -.06, .11, WD)]))
    pane(h, Ws, F["f"], -2.45, .55, 3.4, 2.25, WD, bars=4, head=.72, sill=False, trim="Wood_frame")
    pane(h, Ws, F["f"], 3.3, 1.2, 1.5, 1.6, WD, bars=3, head=.5, trim="Wood_frame")
    door(h, Ws, F["f"], .95, .32, 2.0, 2.45, WD2, WD, glazed=False, step="#aaa79e")
    h.put("Wood_door", "lumber", on("slats", F["f"], [bx("slat", .95+i*.36-.05, .95+i*.36+.05, 1.5, 2.4, -.1, -.04, WD) for i in (-2, -1, 0, 1, 2)], .32))
    for f in "lr":
        for u in (-2.2, 0, 2.2): pane(h, Ws, F[f], u, 1.0, 1.7, 1.75, WD, bars=2, head=.66, sill=False, trim="Wood_frame")
        h.put("Wood_dado", "lumber", on("dado", F[f], [bx("board", -3.6, 3.6, .48, .88, -.05, .05, WD2)]))
    back(h, Ws, F["b"], WD2, WD, y=.32)
    hw, hd, y0 = 5.5, 4.5, 3.3
    for hw_, hd_, a, b, c, n in ((5.5, 4.5, 3.3, 3.55, GR, "eave"), (5.25, 4.25, 3.53, 3.85, GR2, "mid"), (4.8, 3.8, 3.83, 4.15, GR, "up")):
        h.put("Wood_roof", "lumber", grp(n, [bx("tier", -hw_, hw_, a, b, -hd_, hd_, c, round=.08)]))
    h.put("Wood_roof_top", "lumber", bx("deck", -4.4, 4.4, 4.13, 4.35, -3.4, 3.4, "#4d654f"), grp("lip", [bx("o", -4.55, 4.55, 4.2, 4.55, -3.55, 3.55, GR2), bx("i", -4.25, 4.25, 4, 5, -3.25, 3.25, GR2, mode="sub")]))
    # kettle
    k, y = 1.9, 4.34
    big = enlarged(h, 1.22, (0, y, 0)); big.__enter__()
    h.put("Copper", "copper", lathe("kettle", [k, y, -.3], [[1.0, 0], [1.35, .2], [1.55, .75], [1.45, 1.35], [1.05, 1.8], [.6, 1.98]], BR),
          lathe("lid", [k, y, -.3], [[.66, 1.93], [.62, 2.08], [.2, 2.25]], "#96502f"), ball("knob", [k, y+2.35, -.3], .34, "#6e4a30"),
          spl("spout", [[k-1.2, y+.7, -.3, .34], [k-1.9, y+1.0, -.3, .24], [k-2.25, y+1.75, -.3, .15]], BR, blend=.15))
    h.put("Iron", "iron", bent("handle", [(k-1.05, y+1.6, -.3), (k-1.0, y+3.0, -.3), (k+1.0, y+3.0, -.3), (k+1.05, y+1.6, -.3)], .11, "#4c3628", f=.7, seg=5))
    teacup(h, -2.3, 4.33, .8, .9, "#f1eee4", "#8aa878", saucer=False)
    big.__exit__(None, None, None)
    # potted plant and a bench
    h.put("Terracotta", "terracotta", lathe("pot", [4.45, .3, 4.15], [[.3, 0], [.46, .6], [.52, .62], [.52, .72]], "#b4643e"))
    h.put("Wood_plant", "lumber", spl("trunk", [[4.45, .9, 4.15, .1], [4.3, 1.4, 4.15, .08], [4.55, 1.95, 4.15, .06]], WD, blend=0))
    h.put("Leaf", "leaf", *[ball("pad", [x, y_, 4.15], [a, .34, a*.85], "#5f8f45") for x, y_, a in ((4.55, 2.05, .9), (4.05, 1.55, .7), (4.8, 1.35, .6))])
    return h.done("Tea house 11 m: timber and plaster with sliding door, stepped green roof carrying a copper kettle and a cup, a potted pine")


@piece("clothing_store")
def clothing_store():
    # boutique 9 x 8 m with rounded corners, parapet 4.5 m, dress and hanger to 7.9 m
    CR, PINK, PINK2, BEI, WD, WH = "#f3e4d4", "#e89ab4", "#d96f95", "#d9b797", "#a9713f", "#fbf3ee"
    h = H(); w, d, r = 9.2, 8.0, .9
    W = body(h, "Plaster", "plaster", w, d, .35, 3.9, CR, rnd=r); P_ = plinth_(h, w, d, BEI, .45, "Stone_base", "stone", rnd=r); Ws = (W, P_); F = faces(w, d)
    flat_roof(h, w, d, 3.9, "#eadfd2", PINK, "#f2b3c8", rnd=r, ph=.55)
    body(h, "Plaster_fascia", "plaster", w+.2, d+.2, 3.3, 3.8, PINK, rnd=r+.1, t=.25, open_=True)
    door(h, Ws, F["f"], 0, .1, 1.35, 2.55, "#8fa9c9", WH)
    for u in (-2.5, 2.5):
        pane(h, Ws, F["f"], u, .6, 2.6, 2.45, "#9db0cf", bars=3)
    sides(h, Ws, F, "#9db0cf", d, y=.6, w=4.2, hh=2.45, bars=4)
    back(h, Ws, F["b"], PINK2, WH, y=.1)
    # small hanger over the door
    h.put("Plastic_sign", "plastic", on("sign", F["f"], [bent("tri", [(-.9, 3.4, .3), (0, 3.95, .3), (.9, 3.4, .3), (-.9, 3.4, .3)], .1, "#9a7cc0", f=.12),
                                                     bent("hook", [(0, 3.9, .3), (0, 4.15, .3), (.2, 4.3, .3), (.05, 4.48, .3), (-.17, 4.36, .3)], .065, "#9a7cc0", f=.12)]))
    # big wooden hanger leaning on a foot, and the dress on its own hanger
    big = enlarged(h, 1.18, (0, 3.92, 0)); big.__enter__()
    h.put("Wood_hanger", "lumber", spl("arm", [[-3.9, 4.45, .2, .2], [-2.9, 5.2, .2, .27], [-2.1, 5.75, .2, .28], [-1.3, 5.2, .2, .27], [-.3, 4.45, .2, .2]], WD),
          rod("bar", (-3.85, 4.45, .2), (-.35, 4.45, .2), .14, WD, round_=1), rod("foot", (-2.1, 3.9, .2), (-2.1, 4.5, .2), .14, WD))
    h.put("Steel_hook", "steel", bent("hook", [(-2.1, 5.9, .2), (-2.1, 6.5, .2), (-1.7, 6.75, .2), (-1.9, 7.2, .2), (-2.4, 7.0, .2)], .12, "#8d9196", f=.3))
    x = 2.1
    h.put("Cloth", "cloth", lathe("skirt", [x, 3.92, -.2], [[1.35, 0], [1.3, .15], [.85, 1.0], [.45, 1.8]], "#e9769b"),
          lathe("bodice", [x, 3.92, -.2], [[.45, 1.75], [.5, 2.1], [.64, 2.6], [.6, 2.9], [.3, 3.0]], "#e9769b"),
          *[rod("fold", (x+1.22*math.cos(a), 4.0, -.2+1.22*math.sin(a)), (x+.45*math.cos(a), 5.65, -.2+.45*math.sin(a)), .11, "#f08cae", round_=1) for a in (i*math.pi/4+.3 for i in range(8))],
          ring("belt", 5.62, 5.85, .52, .2, PINK2) | {"at": [x, 0, -.2]},
          *[ball("sleeve", [x+s*.66, 6.65, -.2], [.55, .45, .55], "#e9769b") for s in (-1, 1)])
    h.put("Steel_hook", "steel", bent("top", [(x-.4, 6.9, -.2), (x, 7.2, -.2), (x+.4, 6.9, -.2)], .085, "#8d9196", f=.1), bent("hook2", [(x, 7.2, -.2), (x, 7.55, -.2), (x+.25, 7.75, -.2), (x+.05, 7.95, -.2), (x-.2, 7.8, -.2)], .08, "#8d9196", f=.15))
    big.__exit__(None, None, None)
    return h.done("Clothing store 9 m: cream walls with rounded corners, tall display windows, pink parapet, a great hanger and a pink dress on the roof")


@piece("shoe_store")
def shoe_store():
    # shoe shop 9.6 x 8 m, entrance on the cut front right corner, sneakers on the roof to 6.6 m
    OW, ST, BR, NAVY, WH, RED = "#eee7da", "#c3b6a2", "#7b4b3a", "#59607a", "#f7f4ec", "#b9513c"
    h = H(); w, d = 9.6, 8.0
    W = body(h, "Stone", "stone", w, d, .4, 3.8, OW); P_ = plinth_(h, w, d, ST, .55, "Stone_base", "stone"); Ws = (W, P_); F = faces(w, d)
    flat_roof(h, w, d, 3.8, "#d8d0c0", OW, "#f8f3e8", ph=.5, layer="Stone", mat="stone")
    for x in (-4.75, -.95, .95, 4.75): h.put("Stone_pier", "stone", bx("pier", x-.2, x+.2, 0, 3.75, 3.9, 4.12, ST), bx("cap", x-.27, x+.27, 3.55, 3.75, 3.85, 4.2, "#f8f3e8"))
    door(h, Ws, F["f"], 0, .1, 1.25, 2.5, "#8a4f45", "#6c3d35")
    for u in (-2.85, 2.85):
        pane(h, Ws, F["f"], u, .7, 2.9, 1.95, BR, bars=1, head=.76)
        band(h, F["f"], 2.95, 3.55, 3.2, "#b9a88c", u=u)
    sides(h, Ws, F, BR, d, y=.7, w=4.4, hh=2.1, bars=2, head=.76)
    back(h, Ws, F["b"], "#8a4f45", BR, y=.1)
    def shoe(x, z, ry, c, lift=0):
        def t(n, kids): return grp(n, kids, at=P(x, 4.25+lift, z), rotate=[0, ry, 0])
        # side outline along x: heel at -x, toe at +x
        h.put("Rubber", "rubber", t("sole", [bx("sole", -2.0, 1.35, 0, .42, -.72, .72, WH, round=.35), cyl("toe", [1.3, .21, 0], .72, .42, WH, round=.3), ball("cap", [1.62, .52, 0], [.95, .6, 1.3], WH)]))
        h.put("Canvas" if c == RED else "Leather", "canvas" if c == RED else "leather", t("upper", [grp("up", [quad("side", [(-1.95, .35), (1.45, .35), (.9, .95), (-.35, 1.7), (-1.9, 1.75)], -.65, .65, c, soft=.3),
                                                                        ball("vamp", [1.0, .5, 0], [1.9, 1.05, 1.36], c),
                                                                        ball("mouth", [-1.2, 1.9, 0], [1.25, .75, .95], c) | {"mode": "sub"}], )]))
        h.put("Cotton", "cotton", t("laces", [rod("lace", (a, b, -.42), (a+.14, b+.04, .42), .085, WH, round_=1) for a, b in ((-.3, 1.62), (.08, 1.4), (.46, 1.17), (.82, .98))] +
                                             [torus("collar", [-1.2, 1.7, 0], .5, .11, WH)] + [rod("stripe", (-1.7, .65, s*.66), (.6, .75, s*.66), .09, WH, round_=1) for s in (-1, 1)]))
    big = enlarged(h, 1.3, (0, 3.8, 0)); big.__enter__()
    shoe(-.7, 1.1, -14, RED); shoe(.7, -1.5, 16, NAVY, .7)
    h.put("Stone_stand", "stone", bx("block", -.4, 1.6, 3.8, 4.8, -2.1, -.9, ST))
    for x in (-1.6, .0): h.put("Stone_stand", "stone", bx("foot", x-.4, x+.4, 3.8, 4.3, .6, 1.5, ST))
    big.__exit__(None, None, None)
    # shoe badge over the door
    h.put("Wood_sign", "lumber", plate("badge", 0, 3.85, 4.3, .72, "#59607a", .3))
    h.put("Plastic_sign", "plastic", bx("sole", -.52, .52, 3.56, 3.72, 4.4, 4.55, WH, round=.5), quad("up", [(-.48, 3.7), (.5, 3.7), (.15, 3.95), (-.12, 4.18), (-.48, 4.16)], 4.4, 4.52, "#e8dfd0"))
    return h.done("Shoe store 10 m: pale stone with piers and wide windows, two giant sneakers on the roof and a shoe badge over the door")


@piece("music_store")
def music_store():
    # music shop 10 x 8.4 m in charcoal brick, chamfered corners, guitar on the roof to 9 m
    CH, CH2, CH3, GOLD, WOOD, NECK = "#4b4c55", "#3a3b43", "#63656f", "#e3a53b", "#dca45a", "#6b4128"
    h = H(); w, d, m = 10.0, 8.4, 1.1
    W = body(h, "Brick", "brick", w, d, .4, 4.1, CH, cham=m); P_ = plinth_(h, w, d, CH2, .55, "Stone_base", "stone", cham=m); Ws = (W, P_); F = faces(w, d, m)
    flat_roof(h, w, d, 4.1, "#77787f", CH, CH3, cham=m, ph=.55, layer="Brick", mat="brick")
    door(h, Ws, F["f"], 0, .1, 1.35, 2.55, CH3, CH2)
    for u in (-2.45, 2.45):
        pane(h, Ws, F["f"], u, .65, 2.4, 2.25, CH2, bars=2, head=.75)
        band(h, F["f"], 3.15, 3.8, 2.8, CH2, u=u)
    for x in (-1.0, 1.0): h.put("Stone_lamp", "stone", bx("pilaster", x-.14, x+.14, 0, 4.05, 4.1, 4.33, CH3))
    for f in ("fl", "fr"): pane(h, Ws, F[f], 0, .9, .8, 2.0, CH2, bars=1)
    sides(h, Ws, F, CH2, d, y=.65, w=4.2, hh=2.25, bars=3, head=.75)
    back(h, Ws, F["b"], CH3, CH2, y=.1)
    h.put("Brass_sign", "brass", plate("disc", 0, 3.85, 4.43, .85, GOLD, .25))
    h.put("Iron", "iron", ball("head", [-.22, 3.55, 4.6], [.42, .32, .18], CH2), ball("head2", [.34, 3.7, 4.6], [.42, .32, .18], CH2),
          rod("stem", (-.05, 3.55, 4.6), (-.05, 4.3, 4.6), .065, CH2), rod("stem2", (.5, 3.7, 4.6), (.5, 4.45, 4.6), .065, CH2), rod("beam", (-.08, 4.28, 4.6), (.53, 4.45, 4.6), .1, CH2))
    # acoustic guitar leaning to the right
    big = enlarged(h, 1.18, (-.8, 4.1, .2)); big.__enter__()
    def g(n, kids): return grp(n, kids, at=[-1.5, 5.85, .2], rotate=[0, 0, -52])
    h.put("Wood_guitar", "lumber", g("body", [grp("b", [plate("lower", 0, 0, 0, 1.65, WOOD, .7), plate("upper", 0, 1.9, 0, 1.2, WOOD, .7) | {"blend": .2}, plate("waist", 0, 1.15, 0, 1.05, WOOD, .7) | {"blend": .2},
                                                     plate("hole", 0, 1.1, .5, .5, WOOD, .6) | {"mode": "sub"},
        *[plate("pinch", a*1.68, 1.3, 0, .66, WOOD, 1.2) | {"mode": "sub", "blend": .3} for a in (-1, 1)]])]))
    h.put("Wood_neck", "lumber", g("neck", [bx("neck", -.2, .2, 2.7, 5.6, 0, .42, NECK), bx("head", -.34, .34, 5.5, 6.6, 0, .34, NECK, round=.3), bx("board", -.17, .17, 1.65, 2.9, .3, .46, NECK),
                                            plate("rose", 0, 1.1, .22, .52, "#3b2417", .14), bx("bridge", -.6, .6, -.62, -.34, .3, .5, NECK, round=.3)]))
    h.put("Steel_string", "steel", g("strings", [rod("s", (x, -.48, .52), (x*.75, 5.9, .48), .03, "#e8e6df") for x in (-.12, 0, .12)] +
                                                 [cyl("peg", [s*.45, y, .17], .1, .3, "#c9ccd0", axis="x") for s in (-1, 1) for y in (5.75, 6.05, 6.35)]))
    h.put("Stone_lamp", "stone", bx("cradle", -2.6, -.4, 4.1, 4.65, -.4, .7, CH3, round=.2))
    big.__exit__(None, None, None)
    return h.done("Music store 10 m: charcoal brick with tall windows, gold note badge over the door, an acoustic guitar leaning on the roof")


@piece("video_game_store")
def video_game_store():
    # game shop 10 x 8.4 m, purple, stepped front, arcade cabinet and gamepad on the roof to 8 m
    PU, PU2, PU3, LB, WH, SCR = "#7b56b8", "#5c3d94", "#9b7ad0", "#7fb4e8", "#f2f1f4", "#63d3e6"
    h = H(); w, d = 10.0, 8.4
    W = body(h, "Plaster", "plaster", w, d, .4, 4.0, PU); P_ = plinth_(h, w, d, PU2, .6, "Stone_base", "stone"); Ws = (W, P_); F = faces(w, d)
    flat_roof(h, w, d, 4.0, "#8a86a0", PU, PU3, ph=.55)
    V = body(h, "Plaster_porch", "plaster", 2.5, .9, .0, 4.75, PU3, z=d/2+.2, hollow=False)
    door(h, (W, V), faces(2.5, .9, z=d/2+.2)["f"], 0, .1, 1.4, 2.55, "#6f8fd0", PU2)
    h.put("Stone_base", "stone", bx("cap", -1.4, 1.4, 4.7, 4.95, 3.9, 4.95, PU2, round=.2))
    for u in (-3.15, 3.15):
        pane(h, Ws, F["f"], u, .7, 2.8, 2.15, PU2, bars=2, head=.3)
        band(h, F["f"], 3.15, 3.8, 3.1, PU2, u=u)
    sides(h, Ws, F, PU2, d, y=.7, w=4.4, hh=2.15, bars=3, head=.3)
    back(h, Ws, F["b"], PU3, PU2, y=.1)
    # gamepad badge over the door
    def pad(n_, x, y, z, s, tag, rz=0):
        def g(n, kids): return grp(n, kids, at=P(x, y, z), rotate=[0, 0, rz])
        h.put("Plastic"+tag, "plastic", g("pad", [grp("shell", [box("mid", [0, .08*s, 0], P(1.9*s, .95*s, .5*s), WH if not tag else LB, round=.8),
            *[ball("grip", P(a*.95*s, -.05*s, 0), P(1.05*s, 1.15*s, .56*s), WH if not tag else LB) | {"blend": .25*s} for a in (-1, 1)],
            *[spl("horn", [P(a*.95*s, -.1*s, 0)+[.42*s], P(a*1.25*s, -.75*s, 0)+[.27*s]], WH if not tag else LB, blend=.2*s) for a in (-1, 1)]])]))
        h.put("Plastic_keys"+tag, "plastic", g("keys", [box("dpad_h", P(-.85*s, .15*s, .32*s), P(.6*s, .2*s, .14*s), "#3d3b4a", round=.2), box("dpad_v", P(-.85*s, .15*s, .321*s), P(.2*s, .6*s, .14*s), "#3d3b4a", round=.2),
            *[cyl("stick", P(a*.32*s, -.18*s, .3*s), .17*s, .2*s, "#3d3b4a", axis="z", round=.3) for a in (-1, 1)]]))
        h.put("Enamel_buttons"+tag, "enamel", g("btns", [cyl("b", P((.9+a)*s, (.15+b)*s, .28*s), .12*s, .14*s, c, axis="z", round=.3) for a, b, c in ((0, .26, "#e4b93f"), (.26, 0, "#d5504a"), (0, -.26, "#4f9fd8"), (-.26, 0, "#63b063"))]))
    pad("sign", 0, 3.85, 4.95, .52, "_sign")
    big = enlarged(h, 1.18, (0, 4.0, 0)); big.__enter__()
    pad("roof", 2.35, 5.45, .5, 1.3, "", -12)
    h.put("Steel_stand", "steel", rod("post", (2.35, 4.0, .35), (2.35, 5.3, .35), .14, "#8d9196"))
    # arcade cabinet
    ax = -2.3
    h.put("Wood_cabinet", "lumber", grp("cab", [turned("side", [quad("low", [(-1.0, 0), (.9, 0), (.9, 1.55), (-1.0, 1.55)], -1.05, 1.05, PU2),
                                                       quad("deck", [(-1.0, 1.5), (1.15, 1.5), (1.15, 1.75), (.35, 2.0), (-1.0, 2.0)], -1.05, 1.05, PU2),
                                                       quad("up", [(-1.0, 1.95), (.45, 1.95), (.1, 3.3), (-1.0, 3.3)], -1.05, 1.05, PU2),
                                                       quad("head", [(-1.0, 3.25), (.55, 3.25), (.6, 3.9), (-1.0, 3.9)], -1.05, 1.05, PU2)], ry=-90),
                                            bx("coin", -.45, .45, .35, 1.15, .84, .96, "#3f3356", round=.1)], at=[ax, 4.02, 0]))
    h.put("Glass_screen", "clear_glass", box("screen", [ax, 6.62, .3], [1.6, 1.25, .1], SCR, rotate=[-15, 0, 0]))
    h.put("Plastic", "plastic", box("marquee", [ax, 7.6, .62], [1.75, .4, .1], "#f4d35e", round=.3), *[box("flank", P(ax+s*1.07, 5.6, -.2), P(.08, 1.3, .7), "#e079b0", rotate=[18, 0, 0]) for s in (-1, 1)])
    h.put("Plastic_keys", "plastic", rod("stick", (ax-.5, 5.8, .8), (ax-.5, 6.2, .8), .07, "#3d3b4a"), ball("knob", [ax-.5, 6.24, .8], .28, "#d5504a"),
          *[cyl("btn", [ax+a, 5.87, b], .13, .16, c, round=.4) for a, b, c in ((.15, .8, "#d5504a"), (.45, .7, "#e4b93f"), (.75, .8, "#4f9fd8"))])
    big.__exit__(None, None, None)
    return h.done("Video game store 10 m: purple front with a raised entrance bay, an arcade cabinet and a great gamepad on the roof")


@piece("electronics_store")
def electronics_store():
    # electronics shop 12 x 8.4 m, white panels, deep blue fascia, big television on the roof to 8 m
    WH, GY, BL, BL2, BK, SCR = "#e8ebee", "#b9c0c7", "#3f79bd", "#6ea4dd", "#33363d", "#56606d"
    h = H(); w, d = 12.0, 8.4
    W = body(h, "Aluminium", "aluminium", w, d, .4, 3.7, WH); P_ = plinth_(h, w, d, GY, .5, "Concrete_base", "concrete"); Ws = (W, P_); F = faces(w, d)
    body(h, "Enamel_fascia", "enamel", w+.6, d+.6, 3.5, 4.5, BL, t=.6, open_=True)
    body(h, "Enamel_coping", "enamel", w+.8, d+.8, 4.45, 4.62, BL2, t=.75, open_=True)
    h.put("Concrete_roof", "concrete", bx("roof", -w/2, w/2, 4.0, 4.2, -d/2, d/2, "#8fa3bd"))
    h.put("Steel_vent", "steel", *[bx("vent", x-.35, x+.35, 4.15, 4.6, -3.3, -2.6, "#9ba0a4", round=.15) for x in (-4, 4.2)])
    door(h, Ws, F["f"], 0, .1, 1.5, 2.6, "#4d86c8", "#2f5e96")
    for u in (-3.6, 3.6): pane(h, Ws, F["f"], u, .6, 3.9, 2.6, GY, bars=3, trim="Aluminium_trim", tmat="aluminium")
    sides(h, Ws, F, GY, d, y=.6, w=5.0, hh=2.6, bars=4, trim="Aluminium_trim", tmat="aluminium")
    back(h, Ws, F["b"], BL2, GY, y=.1)
    h.put("Plastic_sign", "plastic", bx("set", -1.2, 1.2, 3.15, 4.65, 4.4, 4.75, BK, round=.3))
    h.put("Glass_screen", "clear_glass", bx("screen", -.95, .95, 3.38, 4.42, 4.72, 4.8, "#79c2ee"))
    big = enlarged(h, 1.15, (0, 4.2, 0)); big.__enter__()
    h.put("Plastic", "plastic", grp("tv", [bx("case", -2.7, 2.7, 0, 3.15, -.18, .18, BK, round=.12), bx("face", -2.52, 2.52, .2, 2.97, .1, .4, BK, mode="sub")], at=[-1.6, 4.85, -.6]),
          bx("neck", -1.85, -1.35, 4.2, 5.0, -.75, -.5, BK), bx("foot", -2.7, -.5, 4.18, 4.4, -1.2, .1, BK, round=.3))
    h.put("Glass_screen", "clear_glass", bx("tvscreen", -4.14, .94, 5.03, 7.84, -.58, -.47, SCR), quad("glint", [(-3.8, 5.3), (-3.2, 5.3), (-1.4, 7.6), (-2.0, 7.6)], -.5, -.455, "#8792a0"))
    # mains plug and its cable
    x = 3.6
    h.put("Plastic_plug", "plastic", lathe("plug", [x, 5.0, 0], [[.25, 0], [.4, .25], [.85, .55], [.85, 1.55], [.75, 1.7]], BK), lathe("grip", [x, 5.0, 0], [[.3, -.35], [.3, .15]], "#4a4e57"),
          spl("cable", [[x, 4.75, 0, .2], [x+.2, 4.35, .7, .17], [x-.9, 4.36, 1.5, .17], [x-2.4, 4.36, .9, .17], [x-4.2, 4.35, -.4, .17]], BK))
    h.put("Steel_pin", "steel", *[bx("prong", x+s*.36-.14, x+s*.36+.14, 6.65, 7.6, -.14, .14, "#c6cbd1", round=.3) for s in (-1, 1)])
    big.__exit__(None, None, None)
    return h.done("Electronics store 13 m: white metal panels, wide windows, deep blue fascia, a huge television and a mains plug on the roof")


@piece("hardware_store")
def hardware_store():
    # hardware shop 11 x 8.4 m, cream boards, blue-grey dado, red parapet with a raised front, tools on the roof to 8 m
    CR, RED, BLG, BL, ST, ST2, WD = "#eee0c0", "#c0493a", "#66788f", "#46607e", "#b9bfc6", "#8e959e", "#c58a48"
    h = H(); w, d = 11.0, 8.4
    W = body(h, "Wood", "lumber", w, d, .4, 3.9, CR); P_ = plinth_(h, w, d, BLG, .9, "Brick_base", "brick"); Ws = (W, P_); F = faces(w, d)
    flat_roof(h, w, d, 3.9, "#b9bcc0", RED, "#d96a55", ph=.6, layer="Enamel", mat="enamel")
    h.put("Enamel_parapet", "enamel", bx("front", -3.0, 3.0, 4.4, 5.0, 3.98, 4.28, RED), bx("topcap", -3.2, 3.2, 4.95, 5.15, 3.88, 4.38, "#d96a55"))
    door(h, Ws, F["f"], 0, .1, 1.4, 2.55, "#6e93bd", BL)
    for x in (-5.4, -1.1, 1.1, 5.4): h.put("Wood_pier", "lumber", bx("pier", x-.18, x+.18, 0, 3.85, 4.1, 4.36, CR))
    for u in (-3.25, 3.25):
        pane(h, Ws, F["f"], u, 1.0, 3.5, 2.0, BL, bars=4, head=.74)
        band(h, F["f"], 3.2, 3.75, 3.7, "#d9c79c", u=u)
    sides(h, Ws, F, BL, d, y=1.0, w=4.4, hh=2.0, bars=4, head=.74)
    back(h, Ws, F["b"], "#6e93bd", BL, y=.1)
    h.put("Wood_sign", "lumber", plate("badge", 0, 4.2, 4.45, .9, "#d96a3c", .3), plate("inner", 0, 4.2, 4.62, .68, "#efe0bd", .1))
    h.put("Iron", "iron", rod("saw_grip", (-.35, 3.95, 4.68), (.3, 4.45, 4.68), .1, "#5a4030", round_=1), box("saw_head", [.3, 4.45, 4.7], [.5, .24, .14], "#55595e", rotate=[0, 0, -52], round=.2))
    # crossed hammer and wrench, upright in an X
    big = enlarged(h, 1.3, (0, 3.9, -.3)); big.__enter__()
    h.put("Concrete_roof", "concrete", bx("block", -2.2, 2.2, 3.9, 4.6, -1.0, .2, "#a8abb0", round=.1))
    def lean(n, deg, z, kids): return grp(n, kids, at=[0, 6.1, z], rotate=[0, 0, deg])
    h.put("Wood_handle", "lumber", lean("grip", 40, .05, [spl("handle", [[0, -2.3, 0, .36], [0, -1.0, 0, .25], [0, .5, 0, .23], [0, 2.0, 0, .27]], WD)]))
    h.put("Steel_head", "steel", lean("head", 40, .05, [bx("eye", -.45, .45, 1.65, 2.6, -.38, .38, ST2, round=.2), cyl("face", [.85, 2.12, 0], .46, .9, ST2, axis="x", round=.3), cyl("neck", [.45, 2.12, 0], .34, .5, ST2, axis="x"),
                                                        spl("claw", [[-.35, 2.15, 0, .38], [-1.0, 2.1, 0, .26], [-1.5, 1.6, 0, .12]], ST2)]))
    h.put("Steel_wrench", "steel", lean("wrench", -40, -.6, [bx("shaft", -.27, .27, -1.9, 1.9, -.18, .18, ST, round=.5),
        grp("jaw", [plate("o", 0, 2.25, 0, .85, ST, .42), bx("slot", -.32, .32, 2.2, 3.4, -.5, .5, ST, mode="sub")]),
        grp("eye", [plate("o", 0, -2.1, 0, .65, ST, .42), plate("i", 0, -2.1, 0, .3, ST, .8) | {"mode": "sub"}])]))
    big.__exit__(None, None, None)
    return h.done("Hardware store 11 m: cream boards on a blue brick dado, red parapet with raised front, giant crossed hammer and wrench on the roof")


@piece("furniture_store")
def furniture_store():
    # furniture shop 13 x 8.4 m, tan boards, deep cornice, centre entrance with canopy, armchair and sofa on the roof to 7 m
    TAN, TAN2, WD, CR, OR, OR2 = "#cf9f60", "#a9783f", "#7d5330", "#f0dfbd", "#bf6433", "#d67c47"
    h = H(); w, d = 13.0, 8.4
    W = body(h, "Wood", "lumber", w, d, .4, 3.9, CR); P_ = plinth_(h, w, d, TAN2, .55, "Stone_base", "stone"); Ws = (W, P_); F = faces(w, d)
    body(h, "Wood_cornice", "lumber", w+.4, d+.4, 3.3, 4.25, TAN, t=.45, open_=True)
    body(h, "Wood_crown", "lumber", w+.7, d+.7, 4.2, 4.42, TAN2, t=.65, open_=True)
    h.put("Wood_deck", "lumber", bx("roof", -w/2, w/2, 3.95, 4.15, -d/2, d/2, "#e0bd86"))
    h.put("Steel_vent", "steel", *[bx("vent", x-.35, x+.35, 4.1, 4.55, -3.5, -2.8, "#9ba0a4", round=.15) for x in (-5, 5)])
    door(h, Ws, F["f"], 0, .1, 1.45, 2.5, "#8a5c36", WD)
    for x in (-6.4, -1.25, 1.25, 6.4): h.put("Wood_pier", "lumber", bx("pier", x-.22, x+.22, 0, 3.4, 4.1, 4.42, TAN), bx("foot", x-.3, x+.3, 0, .55, 4.1, 4.5, TAN2))
    for u in (-3.8, 3.8): pane(h, Ws, F["f"], u, .65, 4.4, 2.35, WD, bars=3)
    sides(h, Ws, F, WD, d, y=.65, w=5.0, hh=2.35, bars=3)
    back(h, Ws, F["b"], TAN2, WD, y=.1)
    h.put("Wood_canopy", "lumber", bx("canopy", -1.35, 1.35, 2.85, 3.15, 4.0, 5.0, "#e3b262", round=.2), bx("sign", -1.0, 1.0, 3.2, 4.1, 4.2, 4.5, "#e3b262", round=.3), bx("sunk", -.7, .7, 3.45, 3.85, 4.45, 4.56, WD, round=.3))
    def seat(x, z, sw, n, ry):
        def t(nm, kids): return grp(nm, kids, at=P(x, 4.15, z), rotate=[0, ry, 0])
        hw = sw/2
        h.put("Leather", "leather", t("frame", [grp("body", [bx("base", -hw, hw, .35, 1.0, -.9, .9, OR, round=.35), bx("back", -hw+.2, hw-.2, .6, 2.55, -1.0, -.35, OR, round=.55) | {"blend": .12},
            *[bx("arm", s*hw-.32, s*hw+.32, .4, 1.5, -.95, 1.0, OR, round=.35) | {"blend": .08} for s in (-1, 1)],
            *[rod("roll", (s*hw, 1.5, -.85), (s*hw, 1.5, .9), .4, OR, round_=1) | {"blend": .08} for s in (-1, 1)]])]))
        cw = (sw-.64)/n
        h.put("Leather_cushion", "leather", t("cushions", [bx("c", -hw+.32+cw*i+.02, -hw+.32+cw*(i+1)-.02, .95, 1.38, -.5, 1.0, OR2, round=.6) for i in range(n)] +
                                                          [bx("b", -hw+.32+cw*i+.03, -hw+.32+cw*(i+1)-.03, 1.33, 2.4, -.55, -.12, OR2, round=.7) for i in range(n)]))
        h.put("Wood_leg", "lumber", t("legs", [lathe("leg", [sx*(hw-.1), 0, sz*.7], [[.1, 0], [.2, .4]], WD) for sx in (-1, 1) for sz in (-1, 1)]))
    with enlarged(h, 1.2, (0, 4.15, 0)): seat(-3.4, .4, 2.6, 1, 14); seat(1.7, -.3, 5.0, 3, -6)
    return h.done("Furniture store 13 m: tan boards with a deep cornice, broad windows, canopied entrance, a leather armchair and sofa on the roof")


@piece("gift_shop")
def gift_shop():
    # gift shop 9 x 8 m, pink, chamfered corners, awnings, a wrapped present on the roof to 8.3 m
    PK, PK2, WH, RED, YE, YE2, VI = "#ee9ab2", "#d95f84", "#fbf1ee", "#d23f49", "#f5c443", "#ffd566", "#8d63a8"
    h = H(); w, d, m = 9.2, 8.2, 1.5
    W = body(h, "Plaster", "plaster", w, d, .4, 3.95, PK, cham=m); P_ = plinth_(h, w, d, VI, .55, "Stone_base", "stone", cham=m); Ws = (W, P_); F = faces(w, d, m)
    flat_roof(h, w, d, 3.95, "#e8d8da", PK, "#f8c3d0", cham=m, ph=.55)
    body(h, "Plaster_band", "plaster", w+.1, d+.1, 3.5, 3.75, WH, cham=m, t=.2, open_=True)
    door(h, Ws, F["f"], 0, .1, 1.35, 2.5, "#7fa4cc", WH)
    for u in (-2.3, 2.3):
        pane(h, Ws, F["f"], u, .75, 1.8, 2.0, WH, bars=2, head=.5)
    for f in ("fl", "fr"):
        pane(h, Ws, F[f], 0, .75, 1.4, 2.0, WH, bars=1, head=.5); awning(h, F[f], 0, 3.45, 1.85, RED, WH, out=.8, drop=.45, n=5)
    for u in (-2.3, 2.3): awning(h, F["f"], u, 3.45, 1.9, RED, WH, out=.8, drop=.45, n=5)
    sides(h, Ws, F, WH, d, y=.75, w=3.6, hh=2.0, aw=(RED, WH, .9, .5, 9), bars=4, head=.5)
    back(h, Ws, F["b"], PK2, WH, y=.1)
    def present(x, y, z, s, ry, tag):
        def t(n, kids): return grp(n, kids, at=P(x, y, z), rotate=[0, ry, 0])
        h.put("Cardboard"+tag, "cardboard", t("box", [bx("box", -1.3*s, 1.3*s, 0, 2.2*s, -1.3*s, 1.3*s, YE if not tag else WH, round=.04), bx("lid", -1.42*s, 1.42*s, 2.0*s, 2.55*s, -1.42*s, 1.42*s, YE2 if not tag else WH, round=.08)]))
        h.put("Cloth_ribbon"+tag, "silk", t("ribbon", [bx("a", -.25*s, .25*s, 0, 2.62*s, -1.47*s, 1.47*s, RED), bx("b", -1.475*s, 1.475*s, 0, 2.625*s, -.25*s, .25*s, RED)] +
            [grp("loop", [torus("ring", [0, 0, 0], .5*s, .17*s, RED, axis="z")], at=P(a*.55*s, 2.98*s, 0), rotate=[0, 0, a*22]) for a in (-1, 1)] +
            [ball("knot", [0, 2.72*s, 0], P(.55*s, .42*s, .55*s), RED)]))
    present(0, 3.98, -.1, 1.4, 12, "")
    present(0, 3.3, 4.45, .34, 0, "_sign")
    return h.done("Gift shop 9 m: pink walls with cut corners, red and white awnings, a huge wrapped present with a bow on the roof and a small one over the door")


@piece("antique_shop")
def antique_shop():
    # antique shop 9.6 x 7.8 m, dark carved wood, bay windows, clock and lamp on the roof to 8 m
    WD, WD2, WD3, GOLD, CR, SH = "#7a4c2e", "#5a3622", "#9a673c", "#d3ab55", "#efe2c4", "#f0dcb0"
    h = H(); w, d = 9.6, 7.8
    W = body(h, "Wood", "lumber", w, d, .4, 3.9, WD); P_ = plinth_(h, w, d, WD2, .6, "Stone_base", "stone"); Ws = (W, P_); F = faces(w, d)
    flat_roof(h, w, d, 3.9, "#8a6a4e", WD, WD3, ph=.45, layer="Wood", mat="lumber")
    h.put("Wood_dentil", "lumber", *[on("row", F[f], [bx("tooth", i*.5-.12, i*.5+.12, 3.5, 3.78, -.05, .2, WD3) for i in range(-n, n+1)]) for f, n in (("f", 9), ("b", 9), ("l", 7), ("r", 7))])
    door(h, Ws, F["f"], 0, .12, 1.25, 2.5, WD3, WD2)
    # bay windows: hollow projecting boxes with their own little roofs
    for u in (-2.9, 2.9):
        V = body(h, "Wood_bay", "lumber", 2.6, .9, .5, 3.0, WD2, z=d/2+.3, x=u, t=.18)
        Fv = faces(2.6, .9, x=u, z=d/2+.3)
        pane(h, (V, W), Fv["f"], 0, .95, 2.15, 1.7, WD3, bars=3, head=.74)
        for f in "lr": pane(h, (V,), Fv[f], .18 if f == "r" else -.18, .95, .35, 1.7, WD3, bars=1, sill=False)
        h.put("Wood_cap", "lumber", quad("lid", [(u-1.5, 2.95), (u+1.5, 2.95), (u+1.2, 3.3), (u-1.2, 3.3)], 3.9, 4.8, WD3), bx("skirt", u-1.25, u+1.25, .1, .55, 3.9, 4.55, WD3, round=.1))
    sides(h, Ws, F, WD3, d, y=.8, w=3.8, hh=2.0, bars=4, head=.74)
    back(h, Ws, F["b"], WD3, WD2, y=.12)
    h.put("Wood_sign", "lumber", plate("rim", 0, 3.6, 4.07, .7, WD3, .34))
    h.put("Brass_clock", "brass", plate("gold", 0, 3.6, 4.22, .52, GOLD, .12), ball("boss", [0, 3.6, 4.3], [.3, .3, .2], "#b98d3a"), *[ball("dot", [.38*math.cos(i*math.pi/4), 3.6+.38*math.sin(i*math.pi/4), 4.3], .14, "#8a6730") for i in range(8)])
    # longcase clock
    big = enlarged(h, 1.2, (0, 3.94, 0)); big.__enter__()
    x, y = -1.8, 3.94
    h.put("Wood_clock", "lumber", bx("foot", x-.85, x+.85, y, y+.7, -.6, .5, WD2, round=.08), bx("trunk", x-.6, x+.6, y+.6, y+2.6, -.45, .35, WD3), bx("waist", x-.34, x+.34, y+.95, y+2.3, .3, .7, WD3, mode="sub"),
          bx("hood", x-.82, x+.82, y+2.55, y+3.9, -.55, .45, WD3, round=.06), cyl("crown", [x, y+3.85, -.05], .55, .9, WD2, axis="z"), bx("ledge", x-.9, x+.9, y+2.5, y+2.68, -.62, .55, WD2), ball("finial", [x, y+4.55, -.05], .3, WD2))
    h.put("Porcelain_dial", "porcelain", plate("dial", x, y+3.2, .48, .55, CR, .1))
    h.put("Brass_clock", "brass", rod("hour", (x, y+3.2, .56), (x+.22, y+3.38, .56), .05, "#4a3020"), rod("minute", (x, y+3.2, .56), (x-.04, y+3.66, .56), .04, "#4a3020"),
          rod("pendulum", (x, y+2.45, .36), (x, y+1.4, .36), .045, GOLD), plate("bob", x, y+1.35, .38, .22, GOLD, .12))
    # table lamp
    x = 2.2
    h.put("Brass_lamp", "brass", lathe("base", [x, y, .2], [[.75, 0], [.78, .15], [.3, .35], [.18, .6], [.52, 1.05], [.45, 1.5], [.14, 1.85], [.11, 2.6]], "#a5743c"), ball("top", [x, y+3.95, .2], .26, GOLD), rod("pin", (x, y+2.5, .2), (x, y+3.9, .2), .07, GOLD))
    h.put("Cloth_shade", "linen", shell("shade", [[1.35, 0], [1.05, .75], [.65, 1.55]], .1, SH, at=(x, y+2.25, .2), floor=-1), torus("hem", [x, y+2.29, .2], 1.34, .07, "#c49a5c"), torus("lip", [x, y+3.77, .2], .66, .07, "#c49a5c"))
    h.put("Wood_clock", "lumber", *[rod("spoke", (x-.66, y+3.75, .2), (x+.66, y+3.75, .2), .05, WD2)])
    big.__exit__(None, None, None)
    return h.done("Antique shop 10 m: dark wood with two bay windows and dentil cornice, a longcase clock and a brass lamp on the roof")


run(__file__)
