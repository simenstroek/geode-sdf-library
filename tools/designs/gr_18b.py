"""Sheet 18 rows 3-4: shops and services. Front +z, metres, true size. Shop helpers copied from gr_18a."""
import pathlib, sys, math, contextlib
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *
from gr_03a import H, turned, quad, walls, window, gable, hip, chimney, steps
from gr_03a import door as hdoor
from gr_16a import sit, dhead, chead, cface, flap, done as beast
from beasts import A
from ev2_b36 import B, T, eye, pointed_ear
from ev_10 import saloon
OUT.clear()   # the imported pieces are not ours to build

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

def teacup(h, x, y, z, s, c, rim, saucer=True):
    """Empty cup of body radius s, on a saucer."""
    if saucer:
        h.put("Porcelain", "porcelain", lathe("saucer", [x, y, z], [P(.9*s, 0), P(1.0*s, .08*s), P(1.55*s, .22*s), P(1.62*s, .34*s)], c))
        y += .16*s
    h.put("Porcelain", "porcelain", shell("cup", [P(.55*s, 0), P(.6*s, .12*s), P(.85*s, .4*s), P(.98*s, .9*s), P(1.02*s, 1.55*s)], .14*s, c, at=(x, y, z), floor=.22*s),
          grp("ear", [torus("ring", [x+1.08*s, y+.9*s, z], .44*s, .12*s, c, axis="z"), bx("keep", x+.92*s, x+2*s, y, y+2*s, z-s, z+s, c, mode="intersect")]))
    h.put("Porcelain_rim", "porcelain", torus("rim", [x, y+1.53*s, z], .95*s, .075*s, rim))


def plinth_(h, w, d, c, hh=.55, layer="Brick_base", mat="brick", **k):
    return body(h, layer, mat, w+.16, d+.16, 0, hh, c, **k)


def shop(w, d, top, wall, base, cham=0, rnd=0, mat="plaster", base_mat="brick", base_h=.55):
    h = H(); layer = mat.capitalize()
    W = body(h, layer, mat, w, d, .4, top, wall, cham=cham, rnd=rnd)
    P_ = plinth_(h, w, d, base, cham=cham, rnd=rnd and rnd+.08, hh=base_h, layer=f"{base_mat.capitalize()}_base", mat=base_mat)
    return h, (W, P_), faces(w, d, cham)


def fascia(h, w, d, y, c, cope, roof, cham=0, rnd=0, ph=.75):
    """Flat roof with a tall painted parapet that carries the sign."""
    flat_roof(h, w, d, y, roof, c, cope, cham=cham, rnd=rnd, ph=ph)


def signs(h, d, y0, y1, c, rim, us=(-2.6, 2.6), w=2.7, dots=None):
    for u in us:
        z = d/2+.09
        h.put("Wood_sign", "lumber", bx("board", u-w/2, u+w/2, y0, y1, z-.08, z+.09, rim, round=.1), bx("field", u-w/2+.09, u+w/2-.09, y0+.08, y1-.08, z, z+.12, c, round=.1))
        if dots: h.put("Wood_dots", "lumber", *[cyl("dot", [u+k*.55, (y0+y1)/2, z+.12], .13, .08, dots, axis="z", round=.3) for k in (-1, 0, 1)])


def medal(h, x, y, z, r, c, rim):
    h.put("Wood_medal", "lumber", plate("disc", x, y, z, r, rim, .3))
    h.put("Wood_medal_face", "lumber", plate("face", x, y, z+.06, r*.82, c, .24))


def paw(h, layer, x, y, z, s, c, depth=.12):
    """Paw print in relief, facing +z, about s wide."""
    h.put(layer, "plastic", grp("pad", [ball("heel", [x, y-.18*s, z], [.52*s, .4*s, depth*1.6], c), ball("l", [x-.14*s, y-.1*s, z], [.3*s, .34*s, depth*1.6], c, blend=.1*s), ball("r", [x+.14*s, y-.1*s, z], [.3*s, .34*s, depth*1.6], c, blend=.1*s)]),
          *[ball("toe", [x+a*s, y+b*s, z], [.2*s, .26*s, depth*1.5], c) for a, b in ((-.34, .1), (-.13, .3), (.13, .3), (.34, .1))])


def tooth(h, layer, x, y, z, s, c):
    """A molar about s high, standing on its two root tips at y."""
    crown = grp("crown", [box("body", [0, .70*s, 0], [.78*s, .46*s, .52*s], c, round=.85),
                          *[ball("cusp", [a*s, .87*s, b*s], [.40*s, .27*s, .32*s], c, blend=.09*s) for a in (-.21, .21) for b in (-.09, .09)],
                          ball("dip", [0, 1.04*s, 0], [.2*s, .2*s, .9*s], c, mode="sub", blend=.07*s),
                          *[spl("root", [(a*.17*s, .60*s, 0, .19*s), (a*.24*s, .32*s, 0, .14*s), (a*.19*s, .045*s, 0, .05*s)], c, blend=.14*s) for a in (-1, 1)]], at=P(x, y, z))
    h.put(layer, "ceramic", crown)


def planter(h, x, z, w, c, leaf="#5f9a48"):
    h.put("Wood_planter", "lumber", grp("tub", [bx("box", x-w/2, x+w/2, 0, .5, z-.22, z+.22, c, round=.12), bx("soil", x-w/2+.08, x+w/2-.08, .4, .7, z-.14, z+.14, c, mode="sub")]))
    n = max(2, round(w/.42))
    h.put("Leaf", "leaf", grp("shrubs", [ball("bush", [x-w/2+w*(i+.5)/n, .57+.05*(i % 2), z], [.52, .46, .42], leaf, blend=.08) for i in range(n)]))


def bush(h, x, z, s, c="#5f8f45"):
    h.put("Leaf", "leaf", grp("shrub", [ball("a", [x, .42*s, z], [1.1*s, .95*s, .9*s], c), ball("b", [x+.35*s, .32*s, z+.1], [.8*s, .7*s, .7*s], c, blend=.15), ball("c", [x-.38*s, .3*s, z-.05], [.75*s, .66*s, .7*s], c, blend=.15)]))


# ---------------- shops ----------------

@piece("book_cafe")
def book_cafe():
    # corner cafe 9.6 x 8.4 m, parapet 4.6 m, open book 4.4 m on the roof to 7.4 m
    BR, BD, TR, CR, GR = "#b0784f", "#754a33", "#8a5a3c", "#f3e8cf", "#4f8a63"
    w, d, top = 9.6, 8.4, 3.9
    h, Ws, F = shop(w, d, top, BR, BD, mat="brick", base_mat="stone")
    flat_roof(h, w, d, top, "#9c775a", BD, "#a8704a", ph=.7)
    for x in (-w/2, w/2):
        for z in (-d/2, d/2): h.put("Wood_pilaster", "lumber", bx("post", x-.17, x+.17, 0, top, z-.17, z+.17, BD, round=.1))
    h.put("Wood_cornice", "lumber", bx("lintel", -w/2-.1, w/2+.1, 3.35, 3.6, d/2-.1, d/2+.2, BD, round=.1))
    door(h, Ws, F["f"], -.4, .12, 1.3, 2.5, TR, BD)
    pane(h, Ws, F["f"], -3.0, .85, 2.7, 2.2, TR, bars=3, head=.7)
    pane(h, Ws, F["f"], 2.5, .85, 2.9, 1.9, TR, bars=3)
    awning(h, F["f"], 2.5, 3.32, 3.5, GR, CR, out=1.05, drop=.5, n=8)
    sides(h, Ws, F, TR, d, y=.85, w=3.6, hh=2.1, bars=3, head=.7)
    back(h, Ws, F["b"], TR, BD)
    signs(h, d, 3.92, 4.48, "#c99a68", BD, us=(2.5,), w=3.2, dots=CR)
    h.put("Wood_sign", "lumber", bx("shelf", -1.0, .2, 3.56, 3.66, d/2, d/2+.62, BD, round=.2))
    teacup(h, -.55, 3.66, d/2+.32, .27, "#f6f0e4", "#c9a451")
    big = enlarged(h, 1.18, (0, top+.04, 0)); big.__enter__()
    # the open book, tipped towards the street
    book = []
    pages = []
    for s in (-1, 1):
        book.append(box("cover", [s*1.12, -.16, 0], [2.32, .16, 3.0], "#8c2f2a", rotate=[0, 0, s*9], round=.15))
        pages.append(grp("leafs", [box("block", [s*1.08, .08, 0], [2.14, .34, 2.76], CR, rotate=[0, 0, s*9], round=.25),
                                   box("groove", [s*1.08, .08, 0], [2.3, .05, 2.9], "#cdbb93", rotate=[0, 0, s*9], mode="seam", blend=.03)]))
        h.put("Paper_print", "paper", grp("lines", [box("line", [s*1.08-.04*s*(k % 3), .08+s*0, -1.0+.29*k], [1.62-.22*(k % 4 == 3), .42, .08], "#8d7a62", round=.2) for k in range(8)], rotate=[0, 0, s*9], at=[0, 0, 0]) if False else
              grp("lines", [bx("line", -.82, .82-.3*(k % 4 == 3), .24, .275, -1.06+.3*k, -.98+.3*k, "#8d7a62") for k in range(8)], at=P(s*1.08*cs(9), 1.08*sn(9), 0), rotate=[0, 0, s*9]))
    at = P(-1.55, top+1.12, -.35)
    h.put("Leather_book", "leather", grp("book", book, at=at, rotate=[38, 0, 0]))
    h.put("Paper", "paper", grp("book", pages+[rod("gutter", (0, .0, -1.36), (0, .0, 1.36), .17, "#e3d5b4")], at=at, rotate=[38, 0, 0]))
    for k, key in enumerate(("Paper_print",)):
        g = h.L[key][2]; h.L[key][2][:] = [grp("book", list(g), at=at, rotate=[38, 0, 0])]
    h.put("Wood_prop", "lumber", bx("prop", -2.5, -.6, top, top+1.55, -1.45, -1.05, BD, round=.15), bx("lip", -3.2, .1, top, top+.34, .55, 1.0, BD, round=.2))
    teacup(h, 2.45, top+.04, .5, .82, "#f6f0e4", "#c9a451")
    big.__exit__(None, None, None)
    # pavement: a-board, two tables and stools
    ax = -3.9
    h.put("Wood_aboard", "lumber", *[box("frame", [ax, .53, d/2+.36+s*.2], [.85, 1.12, .08], TR, rotate=[s*19, 0, 0], round=.2) for s in (-1, 1)])
    h.put("Stone_slate", "stone", box("slate", [ax, .56, d/2+.605], [.66, .82, .05], "#35403c", rotate=[19, 0, 0]))
    for tx in (1.9, 3.6):
        h.put("Wood_table", "lumber", cyl("top", [tx, .74, d/2+.48], .45, .08, "#d8b483", round=.3), rod("leg", (tx, 0, d/2+.48), (tx, .73, d/2+.48), .07, BD), cyl("foot", [tx, .04, d/2+.48], .28, .08, BD))
    for sx, sz in ((1.2, .29), (2.75, .29), (4.35, .29)):
        h.put("Wood_stool", "lumber", cyl("seat", [sx, .47, d/2+sz], .24, .09, TR, round=.3), *[rod("leg", (sx+a*.17, 0, d/2+sz+b*.17), (sx+a*.11, .45, d/2+sz+b*.11), .045, BD) for a in (-1, 1) for b in (-1, 1)])
    return h.done("Book cafe 9.6 m: brown brick corner shop with paned windows and a green striped awning, a great open book and coffee cup on the roof, pavement tables and a chalk board")


@piece("hair_salon")
def hair_salon():
    # chamfered salon 10 x 8.6 m, roof scissors and hair dryer to 8 m
    LL, PU, PD, PK, ST, PINK = "#e8b9d6", "#8d5cab", "#6d4489", "#c98fc0", "#b9c2cc", "#ea6fa9"
    w, d, m, top = 10.0, 8.6, 1.6, 3.7
    h, Ws, F = shop(w, d, top, LL, PK, cham=m, base_mat="stone")
    fascia(h, w, d, top, PU, "#a675c4", "#b9a3c6", cham=m, ph=.75)
    h.put("Stone_band", "stone", bx("strip", -w/2+m-.1, w/2-m+.1, 3.38, 3.56, d/2-.1, d/2+.14, PD))
    door(h, Ws, F["f"], 0, .12, 1.35, 2.55, "#9b62a8", PD)
    for u in (-2.35, 2.35): pane(h, Ws, F["f"], u, .75, 2.0, 2.3, PD, bars=2)
    for f in ("fl", "fr"): pane(h, Ws, F[f], 0, .75, 1.35, 2.3, PD, bars=1)
    sides(h, Ws, F, PD, d, y=.75, w=3.4, hh=2.3, bars=3)
    back(h, Ws, F["b"], "#9b62a8", PD)
    signs(h, d, 3.72, 4.32, "#b88bd0", PD, us=(-2.35, 2.35), w=2.3, dots="#f4e4f2")
    medal(h, 0, 3.78, d/2+.22, .72, "#eeaacb", PD)
    h.put("Steel_icon", "steel", *[torus("ring", [s*.2, 3.55, d/2+.47], .16, .055, PD, axis="z") for s in (-1, 1)], *[rod("blade", (s*.11, 3.68, d/2+.47), (-s*.24, 4.22, d/2+.47), .055, PD, round_=1) for s in (-1, 1)])
    big = enlarged(h, 1.25, (0, top+.04, 0)); big.__enter__()
    # scissors standing open on the roof, rings down left
    base = top+.04
    pv = (-1.7, base+1.95)
    for i, (ang, z) in enumerate(((22, .09), (48, -.09))):
        ux, uy = cs(ang), sn(ang)
        def q(l, o): return (pv[0]+ux*l-uy*o, pv[1]+uy*l+ux*o)
        h.put("Steel_scissors", "steel", grp("blade", [quad("flat", [q(-.25, -.24), q(2.55, -.05), q(2.75, .04), q(-.25, .26)], z-.09, z+.09, ST, soft=.04)]))
    for ang, z in ((22, .09), (48, -.09)):
        L = 1.55 if ang == 48 else 2.0
        c = (pv[0]-cs(ang)*L, max(pv[1]-sn(ang)*L, base+.52))
        h.put("Steel_scissors", "steel", rod("shank", (pv[0], pv[1], z), (c[0]+cs(ang)*.45, c[1]+sn(ang)*.45, z), .13, ST, round_=1))
        h.put("Steel_scissors", "steel", torus("finger", [c[0], c[1], z], .43, .13, ST, axis="z"))
    h.put("Brass_screw", "brass", cyl("screw", [pv[0], pv[1], 0], .14, .44, "#d8c07a", axis="z", round=.4))
    # pink hair dryer standing on its handle, nozzle to the left
    y = base+2.55
    h.put("Plastic_dryer", "plastic", grp("shell", [lathe("barrel", [0, 0, 0], [[.34, -1.3], [.46, -.55], [.74, .05], [.82, .5], [.78, .95], [.6, 1.18]], PINK, axis="x"),
                                                  rod("grip", (.62, -.35, 0), (.1, -2.43, 0), .28, PINK, round_=1, blend=.18)], at=P(2.45, y, -.2)))
    h.put("Plastic_nozzle", "plastic", grp("nozzle", [lathe("mouth", [0, 0, 0], [[.46, -.45], [.4, .02], [.38, .2]], "#3f3a44", axis="x"), lathe("bore", [0, 0, 0], [[.34, -.7], [.3, .0]], "#2a262e", axis="x", mode="sub")], at=P(.9, y, -.2)),
          cyl("vent", [3.66, y, -.2], .5, .18, "#4a434f", axis="x", round=.3), *[bx("slot", 3.73, 3.8, y+k*.2-.04, y+k*.2+.04, -.6, .2, "#8a8290") for k in (-1, 0, 1)],
          bx("switch", 2.5, 2.75, y-1.25, y-.85, -.05, .12, "#3f3a44", round=.4), cyl("boot", [2.54, base+.17, -.2], .25, .34, "#3f3a44", round=.3))
    big.__exit__(None, None, None)
    return h.done("Hair salon 10 m: lilac walls with chamfered corners and a purple parapet, open scissors and a pink hair dryer standing on the roof")


@piece("nail_salon")
def nail_salon():
    # rounded salon 9.4 x 8.4 m, nail polish bottle to 8.4 m
    WL, PINK, PD, PL = "#f6dcd4", "#e8779c", "#c25478", "#f2a9bd"
    w, d, r, top = 9.4, 8.4, 1.7, 3.6
    h, Ws, F = shop(w, d, top, WL, PL, rnd=r, base_mat="stone", base_h=.7)
    fascia(h, w, d, top, PINK, "#f09ab4", "#f4c2ce", rnd=r, ph=.7)
    door(h, Ws, F["f"], 0, .12, 1.3, 2.5, "#f4e6e0", PD)
    for u in (-2.0, 2.0): pane(h, Ws, F["f"], u, .85, 1.85, 2.15, PD, bars=1)
    sides(h, Ws, F, PD, d, y=.85, w=3.2, hh=2.15, bars=3)
    back(h, Ws, F["b"], "#e8a4b4", PD)
    awning(h, F["f"], 0, 3.35, 1.8, PINK, "#fbe9ea", out=.65, drop=.35, n=5)
    signs(h, d, 3.66, 4.22, "#f6b6c8", PD, us=(-1.95, 1.95), w=1.9, dots="#fdf0f0")
    medal(h, 0, 3.92, d/2+.24, .66, "#fbdde2", PD)
    h.put("Plastic_icon", "plastic", rod("brush", (-.32, 4.14, d/2+.5), (.12, 3.82, d/2+.5), .09, PD, round_=1), rod("tip", (.14, 3.8, d/2+.5), (.36, 3.66, d/2+.5), .13, "#f2a9bd", round_=1))
    base = top+.04
    big = enlarged(h, 1.3, (0, top+.04, -.2)); big.__enter__()
    h.put("Ceramic_stand", "ceramic", cyl("stand", [0, base+.12, -.2], 1.35, .24, "#f7d4da", round=.4))
    h.put("Glass_bottle", "clear_glass", lathe("bottle", [0, base+.22, -.2], [[.95, 0], [1.1, .18], [1.1, 1.7], [.98, 2.0], [.62, 2.2], [.52, 2.35]], "#ef6c98"))
    h.put("Plastic_collar", "plastic", cyl("neck", [0, base+2.62, -.2], .56, .22, "#d9dce0", round=.2))
    h.put("Plastic_cap", "plastic", lathe("cap", [0, base+2.68, -.2], [[.54, 0], [.52, .12], [.42, 1.65], [.36, 1.8], [.1, 1.84]], "#3c3842"))
    h.put("Plastic_shine", "plastic", bx("glint", -.66, -.48, base+.7, base+1.8, .78, .9, "#fbc9da", round=.9))
    big.__exit__(None, None, None)
    for x in (-3.4, 3.4): planter(h, x, d/2+.45, .9, "#c25478")
    return h.done("Nail salon 9.4 m: cream and pink shop with round corners, pink parapet, a giant bottle of pink nail polish on the roof")


@piece("tattoo_shop")
def tattoo_shop():
    # charcoal brick shop 9 x 8.8 m, machine and anchor on the roof to 8 m
    CH, BK, DK, WD, ST = "#55545a", "#38373d", "#2d2c31", "#a8744e", "#aab4c0"
    w, d, m, top = 9.2, 8.8, .9, 4.1
    h, Ws, F = shop(w, d, top, CH, BK, cham=m, mat="brick", base_mat="stone", base_h=.65)
    flat_roof(h, w, d, top, "#6a686e", BK, "#4a494f", cham=m, ph=.65)
    h.put("Wood_cornice", "lumber", bx("cornice", -w/2+m-.1, w/2-m+.1, 3.5, 3.72, d/2-.1, d/2+.22, DK, round=.1))
    door(h, Ws, F["f"], 0, .12, 1.3, 2.6, "#4a3430", DK)
    for u in (-2.4, 2.4):
        h.put("Wood_case", "lumber", on("case", F["f"], [grp("case", [bx("rim", u-1.15, u+1.15, .75, 3.15, -.05, .14, DK, round=.1), bx("open", u-.98, u+.98, .92, 2.98, .03, .5, DK, mode="sub")])]))
        h.put("Wood_panel", "lumber", bx("panel", u-1.0, u+1.0, .9, 3.0, d/2-.02, d/2+.06, WD))
    z = d/2+.08
    # rose relief on the left, a swallow-tail heart and dagger on the right
    h.put("Wood_relief", "lumber", torus("petals", [-2.4, 2.25, z], .48, .075, "#40282a", axis="z"), torus("inner", [-2.34, 2.3, z], .25, .07, "#40282a", axis="z"), ball("bud", [-2.36, 2.28, z], [.2, .2, .16], "#40282a"),
          rod("stem", (-2.4, 1.8, z), (-2.55, 1.15, z), .07, "#40282a", round_=1), *[ball("leaf", [-2.4+a, 1.45+b, z], [.55, .24, .12], "#40282a", rotate=[0, 0, rz]) for a, b, rz in ((-.42, .05, -30), (.2, -.12, 35))])
    h.put("Wood_relief", "lumber", grp("heart", [ball("a", [2.18, 2.25, z], [.6, .6, .18], "#40282a"), ball("b", [2.62, 2.25, z], [.6, .6, .18], "#40282a"), quad("v", [(1.91, 2.14), (2.4, 1.55), (2.89, 2.14), (2.4, 2.3)], z-.08, z+.08, "#40282a", soft=.04)]),
          rod("blade", (2.4, 1.15, z), (2.4, 2.9, z), .06, "#40282a", round_=1), rod("guard", (2.15, 2.68, z), (2.65, 2.68, z), .06, "#40282a", round_=1))
    for x in (-1.0, 1.0):
        h.put("Steel_bracket", "steel", bx("bracket", x-.08, x+.08, 2.0, 2.12, d/2, d/2+.22, DK))
        h.put("Lamp", "lamp", bx("lamp", x-.11, x+.11, 1.55, 2.15, d/2+.14, d/2+.34, "#c4474a", round=.4))
    for f in ("fl", "fr"): pane(h, Ws, F[f], 0, 1.0, .7, 2.0, DK, bars=1)
    sides(h, Ws, F, DK, d, y=.9, w=3.0, hh=2.0, bars=3, head=.7)
    back(h, Ws, F["b"], "#4a3430", DK)
    signs(h, d, 4.14, 4.64, "#4b4a50", "#b9b4a8", us=(-2.3, 2.3), w=2.6, dots="#d8d2c4")
    medal(h, 0, 4.1, d/2+.24, .68, "#57565c", "#8f8a80")
    h.put("Steel_icon", "steel", torus("eye", [0, 4.45, d/2+.5], .1, .05, "#e0dbcf", axis="z"), rod("shank", (0, 3.75, d/2+.5), (0, 4.35, d/2+.5), .055, "#e0dbcf", round_=1), rod("stock", (-.2, 4.22, d/2+.5), (.2, 4.22, d/2+.5), .05, "#e0dbcf", round_=1),
          bent("arms", [(-.36, 4.0, d/2+.5), (-.26, 3.77, d/2+.5), (0, 3.68, d/2+.5), (.26, 3.77, d/2+.5), (.36, 4.0, d/2+.5)], .055, "#e0dbcf", f=.12))
    base = top+.04
    big = enlarged(h, 1.25, (0, top+.04, 0)); big.__enter__()
    # tattoo machine, needle tip on the roof, leaning right
    mach = [rod("needle", (0, 0, 0), (0, .55, 0), .045, ST), lathe("tip", [0, .42, 0], [[.08, 0], [.19, .3], [.19, .42]], ST), cyl("grip", [0, 1.45, 0], .3, 1.25, ST, round=.15),
            *[torus("knurl", [0, 1.05+.2*k, 0], .3, .045, "#7d8794") for k in range(5)], cyl("collar", [0, 2.14, 0], .2, .3, "#7d8794"),
            bx("frame_foot", -.2, 1.45, 2.2, 2.46, -.24, .24, "#6b727d", round=.2), bx("frame_up", 1.2, 1.45, 2.2, 4.0, -.2, .2, "#6b727d", round=.2), bx("frame_arm", .8, 1.45, 3.82, 4.02, -.16, .16, "#6b727d", round=.2),
            bx("bar", -.1, 1.0, 3.62, 3.76, -.2, .2, ST, round=.3), rod("screw", (1.0, 3.95, 0), (.55, 4.3, 0), .09, ST, round_=1), cyl("knob", [.5, 4.34, 0], .17, .2, "#c9a451", round=.4)]
    coils = [cyl("coil", [x, 2.98, 0], .27, 1.0, "#c07d48", round=.2) for x in (.3, .88)] + [cyl("cap", [x, y, 0], .31, .12, "#2f2c2e", round=.3) for x in (.3, .88) for y in (2.52, 3.47)]
    at = P(-2.75, base-.02, .2)
    h.put("Steel_machine", "steel", grp("machine", mach, at=at, rotate=[0, 0, -20]))
    h.put("Copper_coil", "copper", grp("coils", coils, at=at, rotate=[0, 0, -20]))
    anchor = [rod("shank", (0, .15, 0), (0, 2.95, 0), .2, ST, round_=1), torus("eye", [0, 3.27, 0], .33, .12, ST, axis="z"), rod("stock", (-.95, 2.55, 0), (.95, 2.55, 0), .14, ST, round_=1),
              *[ball("end", [x, 2.55, 0], .42, ST) for x in (-.98, .98)],
              spl("arms", [(-1.35, 1.25, 0, .13), (-.9, .42, 0, .2), (0, .16, 0, .24)], ST, blend=.1), spl("arms_r", [(1.35, 1.25, 0, .13), (.9, .42, 0, .2), (0, .16, 0, .24)], ST, blend=.1),
              *[quad("fluke", [(s*1.0, 1.1), (s*1.66, .85), (s*1.45, 1.85)], -.12, .12, ST, soft=.04) for s in (-1, 1)]]
    h.put("Iron_anchor", "iron", grp("anchor", anchor, at=P(1.9, base+.05, -.3), rotate=[0, 0, -14]))
    big.__exit__(None, None, None)
    return h.done("Tattoo shop 9 m: charcoal brick front with carved wooden panels and red lamps, a giant tattoo machine and anchor on the roof")


def porthole(h, F, u, y, r, tc, Ws, name="porthole"):
    """Round window: hole, thick ring, glass."""
    for W in Ws:
        W["g"]["children"].append(on("cut", (F[0]-W["x"], F[1]-W["z"], F[2]), [cyl("hole", [u, y, -.2], r, 1.2, W["c"], axis="z")], mode="sub"))
    h.put("Steel_ring", "steel", on("ring", F, [torus("ring", [u, y, .02], r, .1, tc, axis="z")]))
    h.put("Glass", "clear_glass", on("glass", F, [cyl("pane", [u, y, -.1], r+.02, .05, GLASS, axis="z")]))


@piece("laundromat")
def laundromat():
    # wide tiled front 11 x 8 m, giant washing machine on the roof to 7.6 m
    WH, BL, BD, SIL = "#eef0f0", "#3f86c4", "#2c5f94", "#c3ccd4"
    w, d, m, top = 11.0, 8.0, 1.2, 3.55
    h, Ws, F = shop(w, d, top, WH, "#aab6c2", cham=m, mat="ceramic", base_mat="stone", base_h=.6)
    flat_roof(h, w, d, top, "#9fbdd4", BL, "#62a5da", cham=m, ph=.75)
    door(h, Ws, F["f"], 0, .12, 1.4, 2.55, "#8fbbe0", BD, glazed=False)
    h.put("Steel_ring", "steel", torus("ring", [0, 1.75, d/2-.06], .38, .08, SIL, axis="z")); h.put("Glass_door", "clear_glass", cyl("pane", [0, 1.75, d/2-.07], .37, .05, GLASS, axis="z"))
    h.parts["door"]["layers"].append("Glass_door")
    for u in (-2.9, -1.55, 1.55, 2.9):
        h.put("Steel_bay", "steel", grp("face", [bx("bay", u-.62, u+.62, .75, 2.9, d/2-.04, d/2+.1, SIL, round=.12), cyl("seat", [u, 1.7, d/2+.1], .47, .14, SIL, axis="z", mode="sub")]))
        porthole(h, F["f"], u, 1.7, .46, "#6f87a0", Ws)
        h.put("Plastic_panel", "plastic", bx("screen", u-.42, u+.1, 2.45, 2.68, d/2+.06, d/2+.13, "#3c5f7e", round=.2), cyl("knob", [u+.34, 2.56, d/2+.12], .12, .1, "#f3f5f6", axis="z", round=.4))
    for f in ("fl", "fr"): porthole(h, F[f], 0, 1.85, .55, SIL, Ws)
    sides(h, Ws, F, BD, d, y=.85, w=3.2, hh=1.95, bars=3, head=.7)
    back(h, Ws, F["b"], "#8fbbe0", BD)
    signs(h, d, 3.62, 4.22, "#70ade0", BD, us=(-2.75, 2.75), w=2.8, dots="#eef6fd")
    medal(h, 0, 3.65, d/2+.24, .72, "#e8eef4", BD)
    h.put("Steel_icon", "steel", torus("drum", [0, 3.55, d/2+.5], .3, .07, "#6f87a0", axis="z"), *[ball("dot", [x, 4.05, d/2+.48], .14, BD) for x in (-.2, .05, .28)])
    base = top+.04
    big = enlarged(h, 1.4, (0, top+.04, -.2)); big.__enter__()
    mw, mh, md = 3.0, 3.35, 2.5
    y = base+.14; fz = md/2-.3
    h.put("Steel_machine", "stainless_steel", grp("cab", [bx("cab", -mw/2, mw/2, y, y+mh, -md/2-.3, fz, "#f2f4f5", round=.1),
                                                          bx("line", -mw, mw, y+2.55, y+2.6, -md, md, "#c6ced6", mode="seam", blend=.05),
                                                          cyl("well", [0, y+1.35, fz], 1.05, .3, "#d5dbe0", axis="z", mode="sub"),
                                                          *[bx("rib", sx*1.5-.06, sx*1.5+.06, y+.45, y+2.2, z-.07, z+.07, "#cfd6dc", mode="sub") for sx in (-1, 1) for z in (-.9, -.3, .3)]]),
          *[cyl("foot", [sx*1.2, base+.08, z], .2, .2, "#8d969f") for sx in (-1, 1) for z in (-md/2, fz-.3)])
    h.put("Steel_drum_ring", "stainless_steel", torus("bezel", [0, y+1.35, fz-.06], .92, .18, SIL, axis="z"), bx("hinge", .95, 1.2, y+1.15, y+1.55, fz-.1, fz+.1, SIL, round=.3))
    h.put("Glass_drum", "clear_glass", lathe("bowl", [0, y+1.35, fz-.14], [[.8, 0], [.6, .2], [.3, .3], [.04, .33]], "#5d86a8", axis="z"))
    h.put("Plastic_controls", "plastic", bx("drawer", -1.3, -.3, y+2.75, y+3.15, fz-.06, fz+.07, "#dfe4e8", round=.2), bx("slot", -1.05, -.55, y+2.9, y+2.98, fz+.04, fz+.1, "#8d969f"),
          cyl("dial", [.25, y+2.95, fz+.06], .25, .16, "#7d8a96", axis="z", round=.3), bx("display", .7, 1.3, y+2.82, y+3.1, fz-.03, fz+.07, "#3c6f9a", round=.2))
    big.__exit__(None, None, None)
    return h.done("Laundromat 11 m: white tiled front with a row of round washer windows, blue parapet and a giant washing machine on the roof")


@piece("dry_cleaner")
def dry_cleaner():
    # taller stone shop 9.8 x 8.2 m, hanger and suit on the roof to 8.3 m
    ST, BL, BD, NAVY, WOOD = "#dfe0dc", "#315f9e", "#234674", "#2f4468", "#c78a4c"
    w, d, m, top = 9.8, 8.2, 1.4, 4.1
    h, Ws, F = shop(w, d, top, ST, "#9aa0a6", cham=m, mat="stone", base_mat="stone", base_h=.75)
    flat_roof(h, w, d, top, "#9db2c4", BL, "#4c7fbd", cham=m, ph=.8)
    for x in (-w/2+m+.05, -1.0, 1.0, w/2-m-.05): h.put("Stone_pilaster", "stone", bx("pilaster", x-.14, x+.14, 0, 3.55, d/2-.1, d/2+.16, "#f0f0ec", round=.1), bx("cap", x-.2, x+.2, 3.45, 3.68, d/2-.1, d/2+.22, "#c9ccca"))
    door(h, Ws, F["f"], 0, .12, 1.25, 2.55, "#5a86b8", BD, tmat="lumber")
    awning(h, F["f"], 0, 3.45, 1.85, BL, "#e8eef5", out=.7, drop=.38, n=5)
    for u in (-2.2, 2.2): pane(h, Ws, F["f"], u, .95, 1.75, 2.35, BD, bars=2, head=.74)
    for f in ("fl", "fr"): pane(h, Ws, F[f], 0, .95, 1.15, 2.35, BD, bars=1, head=.74)
    sides(h, Ws, F, BD, d, y=.95, w=3.0, hh=2.35, bars=2, head=.74)
    back(h, Ws, F["b"], "#5a86b8", BD)
    signs(h, d, 4.14, 4.76, "#4576b4", "#dfe8f2", us=(-2.45, 2.45), w=2.1, dots="#f2f6fb")
    medal(h, 0, 4.15, d/2+.26, .76, "#eef2f6", BD)
    z = d/2+.52
    h.put("Steel_icon", "steel", bent("hanger", [(-.42, 3.9, z), (0, 4.17, z), (.42, 3.9, z), (-.42, 3.9, z)], .05, BD, f=.08), bent("hook", [(0, 4.17, z), (0, 4.33, z), (.13, 4.43, z), (.05, 4.55, z), (-.1, 4.48, z)], .045, BD, f=.08))
    base = top+.04
    big = enlarged(h, 1.22, (0, top+.04, 0)); big.__enter__()
    # wooden hanger standing on its bar
    hx, hz = -1.9, -.3
    h.put("Wood_hanger", "lumber", spl("arm_l", [(hx-2.05, base+.24, hz, .15), (hx-1.0, base+1.05, hz, .2), (hx, base+1.65, hz, .23)], WOOD, blend=.12), spl("arm_r", [(hx+2.05, base+.24, hz, .15), (hx+1.0, base+1.05, hz, .2), (hx, base+1.65, hz, .23)], WOOD, blend=.12),
          rod("bar", (hx-2.05, base+.2, hz), (hx+2.05, base+.2, hz), .16, "#a96f38", round_=1))
    h.put("Steel_hook", "steel", bent("hook", [(hx, base+1.75, hz), (hx, base+2.4, hz), (hx+.5, base+2.8, hz), (hx+.42, base+3.35, hz), (hx-.1, base+3.5, hz), (hx-.48, base+3.15, hz)], .11, "#aab4c0", f=.35))
    # suit jacket on a stand
    jx, jz, jy = 2.0, -.1, base+.55
    h.put("Wood_stand", "lumber", cyl("foot", [jx, base+.1, jz], .75, .2, "#7a5134", round=.3), rod("post", (jx, base+.1, jz), (jx, jy+.4, jz), .15, "#7a5134"), rod("neck", (jx, jy+2.5, jz), (jx, jy+3.05, jz), .17, "#7a5134"), ball("knob", [jx, jy+3.15, jz], .34, "#7a5134"))
    coat = [quad("trunk", [(-.82, 0), (.82, 0), (.78, 1.0), (-.78, 1.0)], -.34, .34, NAVY, soft=.1),
            quad("chest", [(-.78, .9), (.78, .9), (1.02, 2.3), (-1.02, 2.3)], -.36, .36, NAVY, soft=.1, blend=.12),
            quad("shoulders", [(-1.02, 2.22), (1.02, 2.22), (.42, 2.72), (-.42, 2.72)], -.34, .34, NAVY, soft=.1, blend=.15),
            *[spl("sleeve", [(s*.92, 2.3, 0, .27), (s*1.17, 1.3, 0, .24), (s*1.25, .25, .06, .19)], NAVY, blend=.07) for s in (-1, 1)]]
    h.put("Cloth_coat", "wool", grp("coat", coat, at=P(jx, jy, jz)))
    h.put("Cotton_shirt", "cotton", grp("shirt", [quad("v", [(0, 1.45), (.36, 2.74), (-.36, 2.74)], .3, .42, "#f4f4f0")], at=P(jx, jy, jz)))
    h.put("Silk_tie", "silk", grp("tie", [quad("blade", [(-.1, 2.45), (0, 1.55), (.1, 2.45)], .4, .48, "#8a7560"), ball("knot", [0, 2.54, .44], [.22, .2, .14], "#75614e")], at=P(jx, jy, jz)))
    h.put("Wool_lapel", "wool", grp("lapels", [quad("lapel", [(s*.04, 1.35), (s*.56, 2.28), (s*.3, 2.76), (s*.34, 2.45)], .33, .46, "#3d557e", soft=.02) for s in (-1, 1)]
          + [ball("button", [0, y, .37], .13, "#1f2c45") for y in (1.15, .72)] + [bx("pocket", s*.62-.2, s*.62+.2, .55, .63, .31, .39, "#243756") for s in (-1, 1)], at=P(jx, jy, jz)))
    big.__exit__(None, None, None)
    return h.done("Dry cleaner 9.8 m: pale stone front with pilasters, tall blue parapet, a wooden coat hanger and a suit jacket on a stand on the roof")


@piece("car_dealership")
def car_dealership():
    # glass showroom 15 x 10.5 m, roof at 4.6 m, silver saloon on top
    CO, LT, FR, SIL = "#c8c9c6", "#e2e3e1", "#7d8792", "#c9ced4"
    h = H(); w, d = 14.0, 9.6
    h.put("Concrete_base", "concrete", bx("apron", -7.6, 7.6, 0, .2, -5.4, 5.4, "#b4b5b2", round=.15), bx("floor", -7.05, 7.05, .15, .45, -4.85, 4.85, CO))
    fr = []
    for z in (-d/2, d/2):
        fr += [bx("post", x-.07, x+.07, .4, 4.0, z-.09, z+.09, FR) for x in [-w/2+w*i/8 for i in range(9)]]
        fr += [bx("rail", -w/2, w/2, y-.06, y+.06, z-.07, z+.07, FR) for y in (.5, 2.95)]
    for x in (-w/2, w/2):
        fr += [bx("post", x-.09, x+.09, .4, 4.0, z-.07, z+.07, FR) for z in [-d/2+d*i/5 for i in range(1, 5)]]
        fr += [bx("rail", x-.07, x+.07, y-.06, y+.06, -d/2, d/2, FR) for y in (.5, 2.95)]
    h.put("Steel_frame", "steel", *fr)
    dx0, dx1 = -w/2+w*3/8, -w/2+w*5/8
    h.put("Glass", "clear_glass", bx("front_l", -w/2, dx0, .45, 4.0, d/2-.04, d/2, GLASS), bx("front_r", dx1, w/2, .45, 4.0, d/2-.04, d/2, GLASS), bx("over", dx0, dx1, 2.95, 4.0, d/2-.04, d/2, GLASS),
          bx("back", -w/2, w/2, .45, 4.0, -d/2, -d/2+.04, GLASS), *[bx("side", x-.02, x+.02, .45, 4.0, -d/2, d/2, GLASS) for x in (-w/2, w/2)])
    for i, (a, b) in enumerate(((dx0+.07, -.03), (.03, dx1-.07))):
        s = 1 if i == 0 else -1; n = f"door_{'lr'[i]}"
        h.put(f"Steel_{n}", "steel", grp("leaf", [bx("leaf", a, b, .47, 2.9, d/2-.06, d/2+.02, "#5f6873"), bx("light", a+.12, b-.12, .65, 2.75, d/2-.3, d/2+.3, "#5f6873", mode="sub")]),
              rod("handle", ((b if i == 0 else a)-s*.22, 1.2, d/2+.08), ((b if i == 0 else a)-s*.22, 1.9, d/2+.08), .045, "#e6e9ec", round_=1), *[rod("pin", ((b if i == 0 else a)-s*.22, y, d/2), ((b if i == 0 else a)-s*.22, y, d/2+.08), .035, "#e6e9ec") for y in (1.3, 1.8)])
        h.put(f"Glass_{n}", "clear_glass", bx("light", a+.1, b-.1, .63, 2.77, d/2-.04, d/2, GLASS))
        h.parts[n] = part([f"Steel_{n}", f"Glass_{n}"], "hinge", [a if i == 0 else b, .47, d/2], [0, 1, 0])
    h.put("Concrete_slab", "concrete", bx("slab", -w/2-.45, w/2+.45, 3.95, 4.6, -d/2-.45, d/2+.45, LT, round=.06),
          grp("kerb", [bx("o", -w/2-.55, w/2+.55, 4.5, 4.95, -d/2-.55, d/2+.55, "#eef0ee", round=.08), bx("i", -w/2-.15, w/2+.15, 4.4, 5.2, -d/2-.15, d/2+.15, "#eef0ee", mode="sub")]))
    h.put("Concrete_plant", "concrete", *[bx("unit", x-.5, x+.5, 4.55, 5.0, -4.2, -3.3, "#a9adb1", round=.2) for x in (-4.8, 4.8)])
    h.put("Steel_vent", "steel", *[bx("louvre", x-.4, x+.4, y, y+.06, -3.34, -3.24, "#6c7175") for x in (-4.8, 4.8) for y in (4.68, 4.8, 4.92)])
    big = enlarged(h, 1.7, (.2, 4.6, .2)); big.__enter__()
    lay, _ = saloon(SIL)
    for n, sh in lay.items():
        mat = next(m for m in ("Clear_glass", "Rubber", "Steel", "Plastic") if n.startswith(m)).lower()
        h.put(f"{n}_car" if not n.startswith("Clear") else "Clear_glass_car", mat, grp("car", [grp("part", sh)], at=[.2, 4.6, .2], rotate=[0, -62, 0]))
    big.__exit__(None, None, None)
    return h.done("Car dealership 14 m: glass showroom with a steel grid, glass double doors, a thick flat roof and a silver saloon on top")


@piece("auto_repair_shop")
def auto_repair():
    # garage 13.5 x 9 m, parapet 4.7 m, wrench and trolley jack on the roof
    WH, RED, RD, GY, ST, SH = "#e9e6de", "#cc4038", "#9d2f2a", "#8f9297", "#b7c0ca", "#aeb6bd"
    w, d, top = 13.5, 9.0, 4.0
    h, Ws, F = shop(w, d, top, WH, GY, mat="concrete", base_mat="concrete", base_h=.45)
    flat_roof(h, w, d, top, "#aaa9a6", RED, "#e6e4de", ph=.65)
    bays = ((-1.25, 1.15), (1.95, 1.8), (5.15, .7))
    for i, (u, low) in enumerate(bays):
        cut(Ws, F["f"], u, 0, 2.6, 3.15)
        h.put("Steel_track", "steel", on("track", F["f"], [grp("case", [bx("rim", u-1.42, u+1.42, 0, 3.32, -.24, .1, "#73787d"), bx("open", u-1.28, u+1.28, -.2, 3.16, -.6, .4, "#73787d", mode="sub")]), bx("drum", u-1.34, u+1.34, 2.92, 3.3, -.22, .14, "#8d9296", round=.3)]))
        n = max(1, round((2.95-low)/.22))
        h.put(f"Steel_shutter_{i+1}", "steel", on("shutter", F["f"], [bx("curtain", u-1.3, u+1.3, low, 3.0, -.14, -.08, SH), *[rod("slat", (u-1.28, low+.22*k+.08, -.09), (u+1.28, low+.22*k+.08, -.09), .07, SH, round_=.3) for k in range(n)], bx("bottom", u-1.3, u+1.3, low-.05, low+.09, -.17, 0, "#6c737b")]))
        h.parts[f"shutter_{i+1}"] = part([f"Steel_shutter_{i+1}"], "slide", [u, low, d/2-.1], [0, 1, 0])
    door(h, Ws, F["f"], -5.3, .12, 1.15, 2.4, "#c2524a", "#6c737b", leaf_mat="steel", trim="Steel_case", tmat="steel")
    pane(h, Ws, F["f"], -3.6, 1.2, 1.3, 1.4, "#6c737b", bars=2, trim="Steel_window", tmat="steel")
    for u in (-5.0, -3.2): pane(h, Ws, F["f"], u, 3.0, 1.4, .6, "#6c737b", bars=2, trim="Steel_window", tmat="steel")
    for f in "lr":
        for u in (-1.9, 1.9): pane(h, Ws, F[f], u, 2.4, 2.2, .8, "#6c737b", bars=3, trim="Steel_window", tmat="steel")
    back(h, Ws, F["b"], "#c2524a", "#6c737b")
    for x, c, lid in ((-6.3, "#3d76b0", "#2f5d8c"), (-4.3, "#c2433c", "#97322d")):
        s = 1.0 if x < -5 else .85
        h.put("Plastic_bin", "plastic", bx("bin", x-.4*s, x+.4*s, 0, 1.1*s, d/2+.45, d/2+1.15, c, round=.15), bx("lid", x-.45*s, x+.45*s, 1.06*s, 1.22*s, d/2+.4, d/2+1.2, lid, round=.4), bx("grip", x-.25*s, x+.25*s, .82*s, .92*s, d/2+1.12, d/2+1.22, lid, round=.4))
    base = top+.04
    big = enlarged(h, 1.25, (0, top+.04, 0)); big.__enter__()
    # open-end wrench leaning from a low left jaw to a high right jaw
    ang = 42; L = 4.6; c0 = (-4.4, base+.85); c1 = (c0[0]+L*cs(ang), c0[1]+L*sn(ang))
    def jaw(cx, cy, turn, r):
        return grp("jaw", [cyl("head", [0, 0, 0], r, .46, ST, axis="z", round=.2), bx("slot", -.05, r+.3, -r*.42, r*.42, -.5, .5, ST, mode="sub"), cyl("seat", [0, 0, 0], r*.42, 1.0, ST, axis="z", mode="sub")], at=P(cx, cy, -.9), rotate=[0, 0, turn])
    h.put("Steel_wrench", "steel", jaw(*c0, ang+180+18, .82), jaw(*c1, ang-12, .9),
          rod("shaft", (c0[0]+.62*cs(ang), c0[1]+.62*sn(ang), -.9), (c1[0]-.68*cs(ang), c1[1]-.68*sn(ang), -.9), .27, ST, round_=1))
    # red trolley jack
    jx, jz = 2.9, .9
    y = base
    for s in (-1, 1):
        h.put("Steel_jack", "steel", grp("cheek", [quad("plate", [(-1.55, .25), (1.6, .25), (1.6, .62), (.2, 1.0), (-1.55, .62)], -.09, .09, "#c93a30", soft=.04)], at=P(jx, y, jz+s*.62)))
        for x, r in ((-1.35, .24), (1.3, .36)):
            h.put("Rubber_roller", "rubber", cyl("wheel", [jx+x, y+r, jz+s*.8], r, .26, "#33353a", axis="z", round=.35))
    h.put("Steel_jack", "steel", bx("cross", jx-1.4, jx+1.5, y+.28, y+.48, jz-.6, jz+.6, "#a92f28", round=.2), rod("arm", (jx+.6, y+.6, jz), (jx-.9, y+1.5, jz), .19, "#c93a30", round_=.6),
          bx("piston", jx-.1, jx+.55, y+.4, y+.85, jz-.25, jz+.25, "#a92f28", round=.4), cyl("saddle_stem", [jx-.95, y+1.58, jz], .14, .24, "#7a828c"), cyl("saddle", [jx-.95, y+1.75, jz], .38, .18, "#4a4e55", round=.3),
          *[rod("axle", (jx+x, y+r, jz-.85), (jx+x, y+r, jz+.85), .08, "#7a828c") for x, r in ((-1.35, .24), (1.3, .36))])
    h.put("Steel_handle", "steel", rod("handle", (jx+1.25, y+.6, jz), (jx+2.7, y+2.5, jz), .1, "#7a828c", round_=1), rod("grip", (jx+2.45, y+2.17, jz), (jx+2.85, y+2.7, jz), .15, "#2f3136", round_=1))
    big.__exit__(None, None, None)
    return h.done("Auto repair shop 13.5 m: white garage with three roller shutters, red parapet, wheelie bins, a giant wrench and red trolley jack on the roof")


def statue(h, about_layers, tag, at, turn=0):
    """Painted statue of one of the sitting animals: coat, nose and eyes of a beast() result."""
    for l in about_layers[1]:
        n = l["name"]
        if n.startswith(("Meat", "Horn")): continue
        h.put(f"Plastic_{tag}_{n.lower()}", "plastic", grp(tag, l["shapes"], at=P(*at), rotate=[0, turn, 0]))


def lab_statue():
    c, ec = "#cf9450", "#a96f34"
    core, limbs, paws = sit(c, w=1.04, hipw=1.0, fr=1.05, neck=(4.7, .65, .95), pwid=1.05, fx=.76)
    hc = (0, 6.0, 1.15)
    head, face, eyes, P_ = dhead(c, hc, s=1.22, m=.80, mr=(.66, .46), cheek=1.05, er=.16, iris="#3c2010")
    ears = flap("head_ear", P_(.72, .48, -.2), P_(1.20, -.78, .20), 1.10, .30, ec, mid=P_(1.18, .18, .05), out=(1, 0, .5))
    tail = [T("tail", [(.3, .9, -2.3, .5), (1.8, .4, -2.0, .42), (2.6, .4, -.7, .22)], c, .25)]
    bib = [B("bib", (0, 3.6, 1.05), (1.5, 2.2, .9), "#f3dcae", .15)]
    return beast("", .5, core+head, [*core, *limbs, *head, ears, *tail, *bib, *paws], P_(0, .66, 0), 2.0, skin=face, eyes=eyes)


def cat_statue():
    g, dk, wh = "#8b8e96", "#5c5f68", "#f1efea"
    core, limbs, paws = sit(g, w=.95, hipw=1.0, fr=.9, pc=wh, neck=(4.7, .5, .8), fx=.62)
    hc = A((0, 5.9, .9))
    head, P_ = chead(g, hc, 1.08)
    ears = pointed_ear(P_(.82, .78, -.15), [-3, 14, -24], 1.45, 1.25, g, "#d8a8a0", blend=.12)
    tail = [T("tail", [(.2, .8, -2.3, .40), (1.9, .5, -2.2, .38), (2.9, 1.5, -1.4, .32), (2.7, 3.0, -1.2, .20)], dk, .15)]
    bib = [B("bib", (0, 3.55, .95), (1.45, 2.3, .85), wh, .2), B("muzzle", P_(0, -.66, 1.05), (1.35, .72, .6), wh, .12),
           *[T(f"stripe{i}", [(*P_(x, 1.28, .35-abs(x)*.2), .11), (*P_(x*1.3, .75, 1.05), .09)], dk, .03) for i, x in enumerate((-.45, 0, .45))]]
    eyes = eye(head, hc, 25, 3, .33, "#8cb84a", rim="#1c1712", pr=.55, sink=.62, rs=.9)
    face = cface(head, hc, 1.08, 1.2, -.60)
    return beast("", .5, core+head, [*core, *limbs, *head, ears, *tail, *bib, *paws], P_(0, .7, 0), 2.3, skin=face, eyes=eyes)


@piece("pet_shop")
def pet_shop():
    # orange corner shop 10 x 8.4 m, dog and cat statues 2.7 m on the roof
    CR, OR, OD, WD = "#f4e6c8", "#e0913c", "#b96d26", "#a9642c"
    w, d, m, top = 10.0, 8.4, 1.1, 3.7
    h, Ws, F = shop(w, d, top, CR, "#e8b25e", cham=m, base_mat="stone", base_h=.6)
    flat_roof(h, w, d, top, "#e6cfa0", OR, "#f0ae5a", cham=m, ph=.65)
    door(h, Ws, F["f"], 0, .12, 1.35, 2.5, "#c98440", OD)
    for u in (-2.45, 2.45):
        pane(h, Ws, F["f"], u, .8, 2.2, 2.1, WD, bars=3, head=.7)
    awning(h, F["f"], 0, 3.2, 1.8, OR, CR, out=.65, drop=.35, n=5)
    for f in ("fl", "fr"): pane(h, Ws, F[f], 0, .9, .85, 1.9, WD, bars=1)
    sides(h, Ws, F, WD, d, y=.8, w=3.4, hh=2.1, bars=3, head=.7)
    back(h, Ws, F["b"], "#c98440", OD)
    signs(h, d, 3.72, 4.28, "#eda14a", OD, us=(-2.65, 2.65), w=2.6, dots="#fbeed5")
    medal(h, 0, 3.75, d/2+.24, .74, "#f8e3bc", OD)
    paw(h, "Plastic_paw", 0, 3.74, d/2+.52, 1.0, "#a8452c")
    base = top+.02
    statue(h, lab_statue(), "dog", (-2.0, base, -.1), 14)
    statue(h, cat_statue(), "cat", (2.2, base, .1), -16)
    for x in (-3.9, 3.9): planter(h, x, d/2+.4, .85, "#b96d26")
    return h.done("Pet shop 10 m: cream and orange corner shop with a paw sign, a seated golden dog and grey cat statue on the roof", depicts="dog")


@piece("veterinary_clinic")
def vet():
    # white clinic 10.4 x 8.6 m, green cross with a paw to 7.6 m
    WH, GR, GD, GY = "#eceae2", "#57a862", "#3b8049", "#b9bcb8"
    w, d, m, top = 10.4, 8.6, 1.2, 3.75
    h, Ws, F = shop(w, d, top, WH, GY, cham=m, base_mat="stone", base_h=.7)
    flat_roof(h, w, d, top, "#b7beba", GR, "#74bd7c", cham=m, ph=.6)
    door(h, Ws, F["f"], -.7, .12, 1.35, 2.55, "#d9e2e0", "#77858c", trim="Steel_case", tmat="steel")
    for u in (-3.0,):
        pane(h, Ws, F["f"], u, 1.25, 1.35, 1.55, "#77858c", bars=2)
    pane(h, Ws, F["f"], 2.1, 1.0, 3.3, 1.9, "#77858c", bars=4, head=.68)
    awning(h, F["f"], -3.0, 3.2, 1.75, GR, "#f2f5ef", out=.55, drop=.3, n=5)
    awning(h, F["f"], 2.1, 3.3, 3.7, GR, "#f2f5ef", out=.55, drop=.3, n=9)
    for f in ("fl", "fr"): pane(h, Ws, F[f], 0, 1.2, .85, 1.6, "#77858c", bars=1)
    for f in "lr":
        for u in (-1.8, 1.8): pane(h, Ws, F[f], u, 1.2, 1.5, 1.6, "#77858c", bars=2)
    back(h, Ws, F["b"], "#d9e2e0", "#77858c")
    medal(h, -.7, 3.72, d/2+.24, .72, "#6cb576", GD)
    paw(h, "Plastic_paw", -.7, 3.71, d/2+.52, 1.0, "#f6f6f0")
    signs(h, d, 3.66, 4.2, "#8acb90", GD, us=(2.1,), w=3.4, dots="#f4faf2")
    planter(h, 2.1, d/2+.45, 2.6, "#a7683c")
    base = top+.02
    big = enlarged(h, 1.3, (0, top+.02, -.2)); big.__enter__()
    h.put("Concrete_stand", "concrete", bx("stand", -.95, .95, base, base+.3, -.75, .35, "#c9ccc8", round=.2))
    cy = base+2.0
    h.put("Plastic_cross", "plastic", grp("cross", [bx("up", -.66, .66, cy-1.85, cy+1.85, -.55, .15, GR, round=.08), bx("across", -1.85, 1.85, cy-.66, cy+.66, -.55, .15, GR, round=.08)]))
    paw(h, "Plastic_paw", 0, cy, .16, 2.0, "#f6f6f0")
    paw(h, "Plastic_paw", 0, cy, -.56, 2.0, "#f6f6f0")
    big.__exit__(None, None, None)
    return h.done("Veterinary clinic 10 m: white single storey with green parapet and awnings, a paw sign and a great green cross with a white paw on the roof")


@piece("dentist_office")
def dentist():
    # pale clinic 9.6 x 9 m, parapet 4.6 m, tooth 3.3 m on the roof
    WH, BL, BD, GY = "#e8ebec", "#4a9cc8", "#2f739c", "#a9b4bd"
    w, d, m, top = 9.6, 9.0, 1.3, 3.9
    h, Ws, F = shop(w, d, top, WH, GY, cham=m, base_mat="stone", base_h=.75)
    flat_roof(h, w, d, top, "#a8c4d4", BL, "#7cbcdc", cham=m, ph=.7)
    door(h, Ws, F["f"], 0, .12, 1.35, 2.6, "#cfe0ea", BD, trim="Steel_case", tmat="steel")
    h.put("Concrete_canopy", "concrete", bx("canopy", -1.15, 1.15, 2.95, 3.12, d/2-.1, d/2+.75, BL, round=.2))
    for u in (-3.0, -1.75, 1.75, 3.0): pane(h, Ws, F["f"], u, 1.05, .95, 2.15, "#5d8ca8", bars=1, head=.68)
    for f in ("fl", "fr"): pane(h, Ws, F[f], 0, 1.05, .9, 2.15, "#5d8ca8", bars=1, head=.68)
    for f in "lr":
        for u in (-2.2, 0, 2.2): pane(h, Ws, F[f], u, 1.05, 1.2, 2.15, "#5d8ca8", bars=1, head=.68)
    back(h, Ws, F["b"], "#cfe0ea", BD)
    signs(h, d, 3.94, 4.52, "#6db2d6", BD, us=(-2.45, 2.45), w=2.3, dots="#eef8fd")
    medal(h, 0, 3.98, d/2+.24, .76, "#8ccbe8", BD)
    tooth(h, "Ceramic_icon", 0, 3.44, d/2+.55, 1.05, "#fbfcfc")
    base = top+.02
    big = enlarged(h, 1.25, (0, top+.02, -.2)); big.__enter__()
    h.put("Ceramic_stand", "ceramic", cyl("stand", [0, base+.1, -.2], 1.35, .2, "#c3dcea", round=.4))
    tooth(h, "Ceramic_tooth", 0, base+.14, -.2, 3.4, "#f7f8f6")
    big.__exit__(None, None, None)
    planter(h, 3.2, d/2+.45, 1.3, "#8d98a2"); planter(h, -3.2, d/2+.45, 1.3, "#8d98a2")
    return h.done("Dentist office 9.6 m: white walls with tall narrow windows, light blue parapet and a giant white tooth on the roof")


# ---------------- larger buildings ----------------

@piece("nursing_home")
def nursing_home():
    # brick home 24 x 11 m, ridge 10 m, cupola to 13 m
    BR, TR, SL, ST = "#b4664a", "#efe9dc", ("#8f5344", "#9c5e4c"), "#c4bcae"
    h = H()
    W = walls(h, "Brick", "brick", -12, 12, -4.5, 4.5, .5, 6.6, BR)
    P_ = walls(h, "Stone_base", "stone", -12.08, 12.08, -4.58, 4.58, 0, .55, ST)
    V = walls(h, "Brick_bay", "brick", -3.3, 3.3, 3.9, 5.7, .5, 6.6, BR, t=.3)
    Vp = walls(h, "Stone_base", "stone", -3.38, 3.38, 4.4, 5.78, 0, .55, ST)
    gable(h, 0, 0, 24, 4.5, 6.6, 3.0, "x", SL, ("Brick", "brick", BR), vo=.3)
    gable(h, 0, 3.0, 5.4, 3.3, 6.6, 2.6, "z", SL, ("Brick_bay", "brick", BR), vo=.3, ov=.4)
    for y in (1.35, 4.15):
        for x in (-10.4, -8.3, -6.2, -4.5, 4.5, 6.2, 8.3, 10.4): window(h, W, "f", x, y, 1.0, 1.55, (2, 2), lintel="#e3dccd")
        for x in (-10, -7.2, -4.4, -1.4, 1.4, 4.4, 7.2, 10): window(h, W, "b", x, y, 1.0, 1.55, (2, 2))
        for z in (-2.2, 2.2):
            for f in "lr": window(h, W, f, z, y, 1.0, 1.55, (2, 2), lintel="#e3dccd")
    for x in (-2.1, 0, 2.1): window(h, V, "f", x, 4.15, 1.0, 1.55, (2, 2), lintel="#e3dccd")
    for x in (-2.3, 2.3): window(h, V, "f", x, 1.35, 1.0, 1.55, (2, 2))
    # oval window in the front gable
    h.put("Wood_trim", "lumber", torus("oculus", [0, 7.7, 5.7], .5, .11, TR, axis="z"), bx("bar", -.04, .04, 7.25, 8.15, 5.66, 5.74, TR), bx("bar2", -.45, .45, 7.66, 7.74, 5.66, 5.74, TR))
    h.put("Glass", "glass", cyl("pane", [0, 7.7, 5.69], .5, .05, GLASS, axis="z"))
    hdoor(h, V, "f", 0, .55, 1.6, 2.45, "#6b4432", also=(Vp,), light=True)
    for x in (-1.7, 1.7):
        for z in (6.0, 7.2):
            h.put("Wood_column", "lumber", cyl("column", [x, 1.95, z], .15, 2.8, TR), bx("base", x-.22, x+.22, .5, .72, z-.22, z+.22, TR), bx("cap", x-.21, x+.21, 3.2, 3.38, z-.21, z+.21, TR))
    h.put("Wood_entablature", "lumber", bx("beam", -2.05, 2.05, 3.3, 3.65, 5.6, 7.45, TR), quad("pediment", [(-2.15, 3.62), (2.15, 3.62), (0, 4.55)], 5.6, 7.45, TR))
    h.put("Stone_roof", "stone", *[quad("slope", [(s*2.35, 3.6), (0, 4.62), (0, 4.82), (s*2.35, 3.8)], 5.6, 7.6, SL[0]) for s in (-1, 1)])
    h.put("Stone_base", "stone", bx("porch", -2.2, 2.2, 0, .54, 5.7, 7.45, ST))
    steps(h, "Stone_step", "stone", 0, 7.45, 3.4, .5, 3, ST)
    # dormers
    for x in (-7.3, 7.3):
        h.put("Brick_dormer", "brick", bx("cheek", x-.8, x+.8, 7.0, 8.45, 2.0, 3.55, BR), quad("tri", [(x-.8, 8.43), (x+.8, 8.43), (x, 9.15)], 3.3, 3.55, BR))
        h.put("Stone_roof", "stone", *[quad("slope", [(x+s*1.05, 8.28), (x, 9.2), (x, 9.38), (x+s*1.05, 8.46)], 1.3, 3.75, SL[1]) for s in (-1, 1)])
        h.put("Wood_trim", "lumber", grp("frame", [bx("o", x-.48, x+.48, 7.4, 8.4, 3.5, 3.62, TR), bx("i", x-.37, x+.37, 7.5, 8.3, 3.3, 3.8, TR, mode="sub")]), bx("bar", x-.04, x+.04, 7.45, 8.35, 3.55, 3.61, TR))
        h.put("Glass", "glass", bx("pane", x-.4, x+.4, 7.47, 8.33, 3.53, 3.57, GLASS))
    for x in (-10.6, -3.9, 10.6): chimney(h, x, -1.2, 8.0, 10.6, BR, .8, .8)
    # cupola
    h.put("Wood_cupola", "lumber", bx("foot", -.95, .95, 9.1, 10.2, -.95, .95, TR), bx("ledge", -1.1, 1.1, 10.15, 10.35, -1.1, 1.1, TR),
          grp("lantern", [bx("box", -.72, .72, 10.3, 11.7, -.72, .72, TR), bx("a", -.4, .4, 10.55, 11.45, -1, 1, TR, mode="sub"), bx("b", -1, 1, 10.55, 11.45, -.4, .4, TR, mode="sub")]), bx("cornice", -.9, .9, 11.66, 11.86, -.9, .9, TR))
    h.put("Stone_cupola_roof", "stone", lathe("dome", [0, 11.82, 0], [[.95, 0], [.6, .45], [.22, .85], [.08, 1.2]], SL[0]))
    h.put("Brass_finial", "brass", rod("spire", (0, 12.9, 0), (0, 13.7, 0), .06, BRASS), ball("orb", [0, 13.35, 0], .26, BRASS))
    for x in (-11.2, -9.3, -7.4, -5.5, 5.5, 7.4, 9.3, 11.2): bush(h, x, 5.0, .95)
    return h.done("Nursing home 24 m: two storey brick house with a gabled middle bay, columned porch, dormers, chimneys, a white cupola and shrubs along the front")


def block(h, x, y, z, s, c, edge, mark, ry=0):
    """Toy building block of side s with a sunk face and a shape on each of four sides."""
    cube = [bx("cube", -s/2, s/2, 0, s, -s/2, s/2, c, round=.12)]
    cube += [bx("sink_z", -s*.34, s*.34, s*.16, s*.84, k*s/2-.07, k*s/2+.07, edge, mode="sub") for k in (-1, 1)]
    cube += [bx("sink_x", k*s/2-.07, k*s/2+.07, s*.16, s*.84, -s*.34, s*.34, edge, mode="sub") for k in (-1, 1)]
    marks = []
    for turn in (0, 90, 180, 270):
        if mark == "star":
            m = [quad("t", [(-s*.26, s*.42), (s*.26, s*.42), (0, s*.78)], s/2-.1, s/2, "#f6efe0"), quad("u", [(s*.26, s*.62), (-s*.26, s*.62), (0, s*.24)], s/2-.1, s/2-.003, "#f6efe0")]
        elif mark == "ring": m = [torus("o", [0, s*.5, s/2-.05], s*.19, s*.055, "#f6efe0", axis="z")]
        else: m = [quad("t", [(-s*.25, s*.3), (s*.25, s*.3), (0, s*.74)], s/2-.1, s/2, "#f6efe0")]
        marks.append(grp("face", m, rotate=[0, turn, 0]))
    h.put("Wood_block", "lumber", grp("block", cube, at=P(x, y, z), rotate=[0, ry, 0]))
    h.put("Wood_mark", "lumber", grp("marks", marks, at=P(x, y, z), rotate=[0, ry, 0]))


@piece("kindergarten")
def kindergarten():
    # two storeys 20 x 9 m, roof 7 m, blocks to 12 m
    YE, RED, RL, GR, WH, TE, BL = "#f6d77c", "#d94f3d", "#e8684a", "#5aa862", "#f8f4e8", "#3fa89a", "#3f86c8"
    h = H()
    W = walls(h, "Plaster", "plaster", -10, 10, -4.5, 4.5, .5, 6.6, YE)
    P_ = walls(h, "Stone_base", "stone", -10.1, 10.1, -4.6, 4.6, 0, .65, GR)
    V = walls(h, "Plaster_bay", "plaster", -3.0, 3.0, 3.9, 5.2, .5, 7.0, YE, t=.3)
    Vp = walls(h, "Stone_base", "stone", -3.1, 3.1, 4.4, 5.3, 0, .65, GR)
    h.put("Concrete_roof", "concrete", bx("deck", -9.9, 9.9, 6.45, 6.7, -4.4, 4.4, "#d8b48a"))
    h.put("Wood_parapet", "lumber", grp("rim", [bx("o", -10.3, 10.3, 6.5, 7.15, -4.8, 4.8, RED, round=.06), bx("i", -9.75, 9.75, 6.3, 7.5, -4.25, 4.25, RED, mode="sub")]))
    gable(h, 0, 3.1, 5.0, 3.0, 7.0, 2.0, "z", (RED, RL), ("Plaster_bay", "plaster", YE), vo=.3, ov=.45, barge=RL)
    for y in (1.3, 4.1):
        for x in (-8.4, -6.3, -4.2, 4.2, 6.3, 8.4): window(h, W, "f", x, y, 1.45, 1.6, (2, 2), tc="#3f7fb0")
        for x in (-8, -5, -2, 2, 5, 8): window(h, W, "b", x, y, 1.45, 1.6, (2, 2), tc="#3f7fb0")
        for z in (-2.2, 2.0):
            for f in "lr": window(h, W, f, z, y, 1.45, 1.6, (2, 2), tc="#3f7fb0")
    for x in (-1.9, -.65, .65, 1.9): window(h, V, "f", x, 4.3, .9, 1.4, (1, 2), tc="#3f7fb0")
    for x in (-2.15, 2.15): window(h, V, "f", x, 1.3, .9, 1.6, (1, 2), tc="#3f7fb0")
    h.put("Wood_trim", "lumber", torus("oculus", [0, 7.85, 5.6], .48, .12, WH, axis="z"))
    h.put("Glass", "glass", cyl("pane", [0, 7.85, 5.59], .46, .05, GLASS, axis="z"))
    hdoor(h, V, "f", 0, .65, 1.9, 2.4, TE, also=(Vp,), light=True)
    # porch with a red pitched roof
    for x in (-1.85, 1.85): h.put("Wood_post", "lumber", cyl("post", [x, 1.95, 6.75], .14, 2.65, "#e8903a"), bx("base", x-.22, x+.22, .6, .85, 6.53, 6.97, WH))
    h.put("Wood_beam", "lumber", bx("beam", -2.1, 2.1, 3.2, 3.45, 6.6, 6.9, WH), *[bx("side", x-.12, x+.12, 3.2, 3.45, 5.1, 6.9, WH) for x in (-1.9, 1.9)], quad("front", [(-2.2, 3.42), (2.2, 3.42), (0, 4.25)], 6.55, 6.85, "#e8903a"))
    h.put("Stone_roof", "stone", *[quad("slope", [(s*2.5, 3.32), (0, 4.3), (0, 4.56), (s*2.5, 3.58)], 5.1, 7.2, RED if s < 0 else RL) for s in (-1, 1)])
    h.put("Stone_base", "stone", bx("porch", -2.3, 2.3, 0, .64, 5.2, 7.05, "#d8cbb0"))
    steps(h, "Stone_step", "stone", 0, 7.05, 3.4, .6, 3, "#d8cbb0")
    base = 6.68
    block(h, -6.6, base, .6, 2.6, "#efb432", "#d89c20", "star", 8)
    for x in (-3.9, -1.3):
        pass
    h.put("Wood_arch", "lumber", grp("arch", [bx("b", -3.9, -.3, base, base+2.0, -2.6, -.8, TE, round=.12), cyl("tunnel", [-2.1, base, -1.7], .95, 2.6, TE, axis="z", mode="sub")]),
          grp("arch2", [bx("b", -3.25, -.95, base+1.96, base+3.8, -2.55, -.85, "#efb432", round=.1), cyl("hole", [-2.1, base+1.96, -1.7], .66, 2.6, "#efb432", axis="z", mode="sub")]))
    h.put("Wood_prism", "lumber", quad("prism", [(-3.45, base+3.76), (-.75, base+3.76), (-2.1, base+5.25)], -2.65, -.75, RED, soft=.08))
    block(h, 5.6, base, -1.0, 2.6, BL, "#2f6ca8", "ring", -10)
    return h.done("Kindergarten 20 m: yellow two storey school with green base and red roof edge, gabled entrance bay, red porch and giant toy blocks on the roof")


@piece("university")
def university():
    # 34 x 14 m, portico, clock tower to 25 m
    BR, TR, ST, SL, CP = "#ab5a42", "#eee9dc", "#c8c1b2", ("#62676f", "#6c727a"), "#6f8580"
    h = H()
    W = walls(h, "Brick", "brick", -16, 16, -5, 5, .9, 9.0, BR, t=.35)
    P_ = walls(h, "Stone_base", "stone", -16.12, 16.12, -5.12, 5.12, 0, 1.0, ST, t=.45)
    V = walls(h, "Brick_centre", "brick", -5, 5, 4.4, 6.0, .9, 9.6, BR, t=.35)
    Vp = walls(h, "Stone_base", "stone", -5.12, 5.12, 5.0, 6.12, 0, 1.0, ST, t=.45)
    h.put("Stone_cornice", "stone", grp("band", [bx("o", -16.3, 16.3, 8.75, 9.15, -5.3, 5.3, TR), bx("i", -15.8, 15.8, 8.5, 9.4, -4.8, 4.8, TR, mode="sub")]))
    for x in (-10.4, 10.4): hip(h, x, 0, 5.9, 5.05, 9.1, 3.3, SL, n=5, ov=.45)
    h.put("Stone_roof", "stone", bx("link", -5.6, 5.6, 9.0, 9.6, -4.9, 5.2, SL[1]), bx("link_top", -4.8, 4.8, 9.55, 10.6, -4.0, 4.0, SL[0]))
    for y in (2.0, 5.6):
        for x in (-14.3, -11.9, -9.5, -7.1, 7.1, 9.5, 11.9, 14.3):
            window(h, W, "f", x, y, 1.15, 2.1, (2, 3), lintel=TR)
            window(h, W, "b", x, y, 1.15, 2.1, (2, 2))
        for x in (-3.4, 0, 3.4): window(h, W, "b", x, y, 1.15, 2.1, (2, 2))
        for z in (-2.6, 0, 2.6):
            for f in "lr": window(h, W, f, z, y, 1.1, 2.1, (2, 2), lintel=TR)
    for x in (-3.2, 3.2): window(h, V, "f", x, 2.0, 1.1, 2.1, (2, 3), lintel=TR)
    for x in (-3.2, 0, 3.2): window(h, V, "f", x, 5.6, 1.1, 2.1, (2, 3), lintel=TR)
    hdoor(h, V, "f", 0, 1.0, 2.0, 3.2, "#5a3a2a", also=(Vp,), light=True)
    # portico
    h.put("Marble_porch", "marble", bx("floor", -5.2, 5.2, 0, 1.02, 6.0, 8.4, ST))
    steps(h, "Stone_step", "stone", 0, 8.4, 8.6, .95, 5, ST, run=.35)
    for x in (-4.4, -1.65, 1.65, 4.4):
        h.put("Marble_column", "marble", lathe("shaft", [x, 1.0, 7.75], [[.46, 0], [.45, 2.4], [.38, 6.9]], TR), bx("base", x-.58, x+.58, .98, 1.3, 7.17, 8.33, TR), bx("cap", x-.55, x+.55, 7.85, 8.2, 7.2, 8.3, TR))
    h.put("Marble_entablature", "marble", bx("frieze", -5.2, 5.2, 8.15, 9.15, 5.9, 8.4, TR), bx("crown", -5.45, 5.45, 9.1, 9.35, 5.85, 8.65, TR),
          quad("pediment", [(-5.2, 9.32), (5.2, 9.32), (0, 11.5)], 6.0, 8.25, TR))
    h.put("Marble_tympanum", "marble", torus("oculus", [0, 10.15, 8.25], .48, .1, "#b9b2a2", axis="z"))
    h.put("Stone_roof", "stone", *[quad("slope", [(s*5.6, 9.3), (0, 11.62), (0, 11.92), (s*5.6, 9.6)], 2.0, 8.6, SL[0]) for s in (-1, 1)])
    # clock tower
    h.put("Brick_tower", "brick", bx("tower", -2.2, 2.2, 10.0, 15.2, -1.2, 3.2, BR))
    h.put("Stone_cornice", "stone", bx("ledge", -2.45, 2.45, 15.1, 15.5, -1.45, 3.45, TR))
    for turn in (0, 90, 180, 270):
        h.put("Wood_clock", "lumber", turned("clock", [cyl("rim", [0, 0, 2.2], 1.15, .16, TR, axis="z"), cyl("face", [0, 0, 2.27], .95, .1, "#f8f5ea", axis="z")], 0, 13.5, 1.0, turn))
        h.put("Iron_hands", "iron", turned("hands", [bx("hour", -.06, .06, -.06, .55, 2.29, 2.37, "#2e3036"), bx("minute", -.06, .75, -.055, .055, 2.29, 2.375, "#2e3036")], 0, 13.5, 1.0, turn))
    h.put("Wood_belfry", "lumber", grp("lantern", [bx("box", -1.65, 1.65, 15.45, 18.8, -.65, 2.65, TR), *[cyl("arch", [x, 17.7, 1.0], .46, 5, TR, axis="z", mode="sub") for x in (-.7, .7)], *[bx("open", x-.46, x+.46, 15.9, 17.7, -2, 4, TR, mode="sub") for x in (-.7, .7)],
                                   *[cyl("arch_s", [0, 17.7, z], .46, 5, TR, axis="x", mode="sub") for z in (.3, 1.7)], *[bx("open_s", -3, 3, 15.9, 17.7, z-.46, z+.46, TR, mode="sub") for z in (.3, 1.7)]]),
          bx("cornice", -1.95, 1.95, 18.75, 19.1, -.95, 2.95, TR), cyl("drum", [0, 19.6, 1.0], 1.55, 1.1, TR, round=.05))
    h.put("Copper_dome", "copper", lathe("dome", [0, 20.1, 1.0], [[1.75, 0], [1.72, .5], [1.45, 1.35], [.9, 2.05], [.35, 2.4], [.28, 3.1], [.1, 3.35]], CP))
    h.put("Brass_finial", "brass", rod("spire", (0, 23.3, 1.0), (0, 25.0, 1.0), .12, BRASS), ball("orb", [0, 24.1, 1.0], .5, BRASS))
    for x in (-10.4, 10.4): chimney(h, x, -.0, 11.6, 13.4, BR, .9, .9)
    for x in (-14.6, -12.5, -10.4, -8.3, -6.4, 6.4, 8.3, 10.4, 12.5, 14.6): bush(h, x, 5.55, .9)
    return h.done("University 32 m: brick wings with hipped slate roofs, a marble portico with four columns and pediment, and a clock tower with belfry and copper dome")


@piece("science_lab")
def science_lab():
    # white lab 15 x 10 m, two storeys, glazed bay, microscope and atom on the roof
    WH, LT, GY, FR, BL = "#e9ecee", "#f4f6f7", "#a9b2ba", "#557f9e", "#3f7fc4"
    h = H()
    W = walls(h, "Concrete", "concrete", -7.5, 7.5, -5, 4.0, .3, 7.0, WH)
    P_ = walls(h, "Stone_base", "stone", -7.6, 7.6, -5.1, 4.1, 0, .5, GY)
    V = walls(h, "Concrete_wing", "concrete", -7.5, -3.3, 3.4, 5.4, .3, 7.0, LT)
    Vp = walls(h, "Stone_base", "stone", -7.6, -3.2, 3.9, 5.5, 0, .5, GY)
    G = walls(h, "Concrete_bay", "concrete", 2.4, 6.6, 3.4, 5.2, .3, 7.7, WH)
    Gp = walls(h, "Stone_base", "stone", 2.3, 6.7, 3.9, 5.3, 0, .5, GY)
    h.put("Concrete_roof", "concrete", bx("deck", -7.4, 7.4, 6.85, 7.1, -4.9, 3.9, "#c3c9ce"), bx("deck_w", -7.4, -3.4, 6.85, 7.1, 3.8, 5.3, "#c3c9ce"))
    h.put("Concrete_cap", "concrete", grp("rim", [bx("o", -7.65, 7.65, 6.9, 7.45, -5.15, 4.15, LT, round=.06), bx("i", -7.2, 7.2, 6.7, 7.8, -4.7, 3.7, LT, mode="sub")]),
          grp("rim_w", [bx("o", -7.65, -3.15, 6.9, 7.45, 3.9, 5.55, LT, round=.06), bx("i", -7.2, -3.6, 6.7, 7.8, 3.5, 5.1, LT, mode="sub")]),
          bx("bay_cap", 2.2, 6.8, 7.62, 7.95, 3.3, 5.4, LT, round=.08), bx("belt", 2.25, 6.75, 3.6, 3.85, 5.1, 5.35, LT))
    h.put("Stone_pier", "stone", bx("pier", -5.75, -5.05, 0, 7.75, 5.3, 5.65, GY, round=.08))
    for y in (1.3, 4.4):
        for x in (-6.6, -4.2): window(h, V, "f", x, y, 1.0, 1.7, (1, 2), tc=FR, sill=False)
        for x in (-2.0, -.1, 1.8): window(h, W, "f", x, y, 1.45, 1.55, (2, 1), tc=FR)
        for x in (-5.6, -3.2, -.8, 1.6, 4.0, 5.9): window(h, W, "b", x, y, 1.4, 1.55, (2, 1), tc=FR)
        for z in (-2.9, -.6, 1.7):
            for f in "lr": window(h, W, f, z, y, 1.4, 1.55, (2, 1), tc=FR)
    window(h, G, "f", 4.5, 4.1, 3.4, 3.1, (4, 3), tc=FR)
    window(h, G, "f", 5.75, 1.1, 1.0, 1.9, (1, 2), tc=FR)
    for y in (1.3, 4.4): window(h, W, "f", 7.05, y, .55, 1.55, (1, 2), tc=FR)
    hdoor(h, G, "f", 4.0, .5, 1.8, 2.4, "#6f8ea8", tc=FR, also=(Gp,), light=True)
    h.put("Concrete_canopy", "concrete", bx("canopy", 2.3, 5.9, 3.05, 3.3, 5.1, 6.4, LT, round=.15))
    for x in (2.5, 5.7): h.put("Steel_post", "steel", rod("post", (x, 0, 6.2), (x, 3.1, 6.2), .07, "#8d969f"))
    h.put("Stone_base", "stone", bx("landing", 2.2, 5.9, 0, .49, 5.2, 6.4, "#c5cbd0"))
    steps(h, "Stone_step", "stone", 4.0, 6.4, 2.8, .48, 3, "#c5cbd0")
    h.put("Steel_vent", "steel", *[bx("duct", x-.45, x+.45, 7.05, 7.7, -4.2, -3.3, "#9ba3ab", round=.2) for x in (-1.0, 4.8)])
    base = 7.08
    big = enlarged(h, 1.22, (-3.6, base, .2)); big.__enter__()
    mx, mz = -3.6, .2
    WM, DK = "#e3e6e9", "#3a3e46"
    h.put("Steel_scope", "steel", bx("foot", mx-1.6, mx+1.5, base, base+.45, mz-1.15, mz+1.15, WM, round=.4), bx("foot_up", mx-1.45, mx-.4, base+.4, base+.75, mz-.6, mz+.6, WM, round=.4),
          spl("arm", [(mx-1.0, base+.55, mz, .38), (mx-1.75, base+2.1, mz, .42), (mx-1.05, base+3.35, mz, .34), (mx-.05, base+3.45, mz, .32)], WM, blend=.15),
          rod("tube", (mx-.25, base+3.05, mz), (mx+.42, base+2.55, mz), .42, WM, round_=.3), rod("head", (mx+.2, base+3.0, mz), (mx-.55, base+4.35, mz), .36, WM, round_=.3),
          bx("stage_arm", mx-1.5, mx-.2, base+1.35, base+1.6, mz-.3, mz+.3, WM, round=.3))
    h.put("Iron_scope", "iron", rod("eyepiece", (mx-.5, base+4.26, mz), (mx-.95, base+5.07, mz), .29, DK, round_=.2), rod("collar", (mx-.9, base+4.98, mz), (mx-1.02, base+5.2, mz), .37, DK, round_=.2),
          bx("stage", mx-.45, mx+1.3, base+1.5, base+1.72, mz-.9, mz+.9, DK, round=.2), *[rod("objective", (mx+.35, base+2.65, mz+z), (mx+.55, base+2.0, mz+z*2.2), .15, DK, round_=.2) for z in (-.12, .12)],
          *[cyl("focus", [mx-1.45, base+1.45, mz+s*.48], .42, .22, DK, axis="z", round=.3) for s in (-1, 1)], cyl("lamp", [mx+.5, base+.55, mz], .45, .22, DK, round=.3))
    big.__exit__(None, None, None)
    big = enlarged(h, 1.22, (3.4, base, -.4)); big.__enter__()
    ax, ay, az = 3.4, base+2.9, -.4
    h.put("Steel_atom_post", "steel", cyl("foot", [ax, base+.14, az], .65, .28, "#9ba3ab", round=.3), rod("post", (ax, base+.1, az), (ax, ay-1.93, az), .12, "#9ba3ab"))
    orbits, balls_ = [], []
    for k, rz in enumerate((0, 60, 120)):
        pts = [(2.05*math.cos(t), .78*math.sin(t), 0) for t in (i*math.pi/12 for i in range(25))]
        orbits.append(grp("orbit", [rod("seg", a, b, .085, BL, round_=1) for a, b in zip(pts, pts[1:])], at=P(ax, ay, az), rotate=[0, 0, rz+90]))
        t = .35+k*.2
        ex, ey = 2.05*math.cos(t), .78*math.sin(t); a = rz+90
        balls_.append(ball("electron", [ax+ex*cs(a)-ey*sn(a), ay+ex*sn(a)+ey*cs(a), az], .46, "#efc53a"))
    h.put("Steel_orbit", "steel", *orbits)
    h.put("Plastic_electron", "plastic", *balls_)
    h.put("Plastic_nucleus", "plastic", ball("core", [ax, ay, az], 1.0, "#d8503c"))
    h.put("Steel_hub", "steel", rod("spoke", (ax, ay-2.05, az), (ax, ay, az), .08, "#9ba3ab"))
    big.__exit__(None, None, None)
    return h.done("Science lab 15 m: white two storey laboratory with strip windows and a glazed entrance bay, a giant microscope and atom model on the roof")


@piece("radio_station")
def radio_station():
    # brick station 12.5 x 9.5 m, roof 6.8 m, mast to 13.5 m
    BR, TR, ST, SIL, DK = "#b06a4c", "#e9e6de", "#a8a49c", "#b4bcc4", "#50565e"
    h = H()
    W = walls(h, "Brick", "brick", -6.25, 6.25, -4.75, 4.75, .5, 6.6, BR)
    P_ = walls(h, "Stone_base", "stone", -6.33, 6.33, -4.83, 4.83, 0, .55, ST)
    h.put("Concrete_roof", "concrete", bx("deck", -6.15, 6.15, 6.45, 6.72, -4.65, 4.65, "#b6b3ab"))
    h.put("Concrete_parapet", "concrete", grp("rim", [bx("o", -6.55, 6.55, 6.45, 7.1, -5.05, 5.05, TR, round=.06), bx("i", -6.0, 6.0, 6.2, 7.4, -4.5, 4.5, TR, mode="sub")]), bx("belt", -6.3, 6.3, 3.45, 3.65, 4.6, 4.83, TR))
    for x in (-4.9, -2.9, -.9, 1.1, 3.1, 5.0): window(h, W, "f", x, 4.2, 1.05, 1.7, (2, 2), tc=TR, lintel=TR)
    for x in (-4.9, -.9, 1.1, 5.0): window(h, W, "f", x, 1.3, 1.05, 1.6, (2, 2), tc=TR)
    for y in (1.3, 4.2):
        for x in (-4.4, -1.5, 1.5, 4.4): window(h, W, "b", x, y, 1.05, 1.65, (2, 2), tc=TR)
        for z in (-2.3, 2.3):
            for f in "lr": window(h, W, f, z, y, 1.05, 1.65, (2, 2), tc=TR)
    for i, x in enumerate((-2.9, 3.1)):
        hdoor(h, W, "f", x, .5, 1.4, 2.35, "#5c6f86", tc=TR, name=f"door_{'lr'[i]}", also=(P_,), light=True)
        h.put("Concrete_canopy", "concrete", bx("canopy", x-1.15, x+1.15, 3.0, 3.2, 4.6, 5.9, TR, round=.2))
        for s in (-1, 1): h.put("Steel_brace", "steel", rod("brace", (x+s*.95, 2.55, 4.72), (x+s*.95, 3.05, 5.6), .06, DK))
        h.put("Stone_step", "stone", bx("landing", x-1.0, x+1.0, 0, .49, 4.75, 5.55, "#cfcabf"))
        steps(h, "Stone_step", "stone", x, 5.55, 1.8, .48, 2, "#cfcabf")
    base = 6.7
    # lattice mast
    tx, tz, H_ = -3.6, -1.0, 5.4
    half = lambda y: 1.15+(.22-1.15)*(y/H_)
    def corner(y, sx, sz): return (tx+sx*half(y), base+y, tz+sz*half(y))
    mast = [rod("leg", corner(0, sx, sz), corner(H_, sx, sz), .085, SIL, round_=1) for sx in (-1, 1) for sz in (-1, 1)]
    lv = (0, 1.5, 2.85, 4.1, H_)
    ring_ = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    for i, (a, b) in enumerate(zip(lv, lv[1:])):
        for k in range(4):
            p, q = ring_[k], ring_[(k+1) % 4]
            mast += [rod("girt", corner(b, *p), corner(b, *q), .055, SIL), rod("brace", corner(a, *(p if i % 2 == 0 else q)), corner(b, *(q if i % 2 == 0 else p)), .055, SIL)]
    mast += [rod("whip", (tx, base+H_-.1, tz), (tx, base+H_+1.6, tz), .08, DK), bx("head", tx-.3, tx+.3, base+H_-.1, base+H_+.15, tz-.3, tz+.3, DK, round=.3),
             *[rod("dipole", (tx+s*.55, base+H_+.35, tz), (tx+s*.55, base+H_+1.15, tz), .07, SIL, round_=1) for s in (-1, 1)], rod("yoke", (tx-.55, base+H_+.75, tz), (tx+.55, base+H_+.75, tz), .05, DK)]
    h.put("Steel_mast", "steel", *mast)
    # dish
    dx, dz = -.2, .9
    h.put("Steel_dish_post", "steel", cyl("foot", [dx, base+.12, dz], .55, .24, DK, round=.3), rod("post", (dx, base+.1, dz), (dx, base+1.5, dz-.1), .14, DK), rod("neck", (dx, base+1.45, dz-.1), (dx+.05, base+1.7, dz+.05), .14, DK, round_=1))
    R_ = 1.1
    bowl = grp("bowl", [ball("back", [0, .3, 0], [2.3, 1.1, 2.3], "#e6e8ea"), bx("trim", -2, 2, .36, 2, -2, 2, "#e6e8ea", mode="sub"),
                        ball("in", [0, .52, 0], [1.9, .8, 1.9], "#d3d8dc", mode="sub"),
                        rod("feed", (0, -.05, 0), (0, .85, 0), .1, DK, round_=1), ball("horn", [0, .88, 0], .34, DK)], at=P(dx+.1, base+1.95, dz+.2), rotate=[55, 0, -22])
    h.put("Steel_dish", "steel", bowl)
    big = enlarged(h, 1.28, (3.4, 6.7, -.4)); big.__enter__()
    # studio microphone on a heavy round foot
    mx, mz = 3.4, -.4
    CR = "#c3c9cf"
    h.put("Steel_mic_foot", "stainless_steel", lathe("foot", [mx, base, mz], [[1.25, 0], [1.22, .22], [.8, .45], [.3, .55]], "#8f979f"), rod("stem", (mx, base+.4, mz), (mx, base+1.7, mz), .2, "#8f979f"),
          bent("yoke", [(mx-1.22, base+3.25, mz), (mx-1.16, base+2.1, mz), (mx-.55, base+1.62, mz), (mx+.55, base+1.62, mz), (mx+1.16, base+2.1, mz), (mx+1.22, base+3.25, mz)], .15, "#8f979f", f=.5),
          rod("pin", (mx-1.32, base+3.15, mz), (mx+1.32, base+3.15, mz), .11, DK))
    head_ = [box("capsule", [0, 0, 0], [1.8, 2.5, 1.3], CR, round=.95)]
    head_ += [bx("groove", -2, 2, y-.045, y+.045, -2, 2, DK, mode="seam", blend=.09) for y in (-.72, -.42, -.12, .42, .72)]
    head_ += [bx("spine", -.06, .06, -2, 2, -2, 2, DK, mode="seam", blend=.08)]
    h.put("Steel_mic", "stainless_steel", grp("capsule", head_, at=P(mx, base+3.3, mz)), grp("belt", [box("belt", [0, 0, 0], [1.92, .26, 1.42], "#8f979f", round=.6)], at=P(mx, base+3.4, mz)))
    big.__exit__(None, None, None)
    return h.done("Radio station 12 m: two storey brick house with white flat roof and door canopies, a lattice mast, a dish and a giant studio microphone on the roof")


run(__file__)
