"""Sheet 18 rows 7-8: opera house, planetarium, zoo entrance, orphanage, arcade, farm, silo, pens, stable, shed, hutch, kennel, gate, hay roll, corn. Front +z, metres, true size."""
import pathlib, sys, math
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *
from gr_03a import H, turned, walls, window, door, cut, hip, chimney, steps, rail, quad, attic, WHITE, GLASS
from gr_03b import slab, gable, arched
OUT.clear()   # only the pieces of this script, not those of the imported helpers


def mesh(u0, u1, v0, v1, step, to3d, r, c):
    """Diamond wire netting over a rectangle: to3d(u, v) gives the point."""
    out = []
    for sg in (1, -1):
        lo, hi = (u0+v0, u1+v1) if sg > 0 else (u0-v1, u1-v0)
        n = max(1, round((hi-lo)/step))
        for i in range(1, n):
            k = lo+(hi-lo)*i/n
            a, b = (max(u0, k-v1), min(u1, k-v0)) if sg > 0 else (max(u0, k+v0), min(u1, k+v1))
            if b-a > .03: out.append(rod("wire", to3d(a, sg*(k-a)), to3d(b, sg*(k-b)), r, c))
    return out


# ---------------- public buildings ----------------

@piece("opera_house")
def opera_house():
    # opera house 31 x 25 m, 22 m high: two storeys of arches round a bowed front, raised stage block with pediment
    CR, TR, RD, BL, BL2 = "#e3d3ae", "#f0e4c6", "#8e4a3c", "#7d98a6", "#90a9b5"
    h = H()
    plan = [(-7, 12), (7, 12), (14.5, 7), (14.5, -11), (-14.5, -11), (-14.5, 7)]
    bays = [3, 2, 4, 5, 4, 2]
    for i, (p, q) in enumerate(zip(plan, plan[1:]+plan[:1])):
        L = math.dist(p, q); ry = round(math.degrees(math.atan2(-(q[1]-p[1]), q[0]-p[0])), 3)
        mx, mz = (p[0]+q[0])/2, (p[1]+q[1])/2; n = bays[i]; w = (L-1.0)/n; A = min(w*.31, 1.2)
        wall, trim = [], []
        for k in range(n):
            u = -L/2+.5+w*(k+.5); l, r = (-L/2-.05 if k == 0 else u-w/2-.01), (L/2+.05 if k == n-1 else u+w/2+.01)
            cell = [bx("wall", l, r, 0, 12.6, -.9, 0, CR)]
            for y0, sp in ((1.2, 4.3), (7.4, 10.2)):
                cell += [bx("door", u-A, u+A, y0, sp, -.55, .4, RD, mode="sub"), cyl("head", [u, sp, -.07], A, .96, RD, axis="z", mode="sub")]
                trim.append(grp("hood", [cyl("o", [0, 0, 0], A+.3, .36, TR, axis="z"), cyl("i", [0, 0, 0], A, 1, TR, axis="z", mode="sub"), bx("low", -A-1, A+1, -A-1, -.05, -1, 1, TR, mode="sub")], at=P(u, sp, .02)))
                trim += [bx("key", u-.22, u+.22, sp+A-.05, sp+A+.6, -.05, .3, TR), bx("sill", u-A-.3, u+A+.3, y0-.25, y0+.04, -.3, .3, TR)]
            wall.append(grp("bay", cell))
        for k in range(n+1):
            u = -L/2+.5+w*k
            for y0, y1 in ((1.0, 6.0), (7.0, 11.8)):
                trim += [cyl("column", [u, (y0+y1)/2, .12], .3, y1-y0, TR), bx("cap", u-.45, u+.45, y1-.4, y1, -.1, .48, TR)]
        for y0, y1, out in ((0, 1.0, .35), (6.0, 7.0, .5), (11.8, 12.6, .6)):
            trim.append(bx("band", -L/2-.2, L/2+.2, y0, y1, -.3, out+.003*i, TR))
        trim.append(bx("parapet", -L/2-.05, L/2+.05, 12.6, 13.5+.004*i, -.6, .05, CR))
        h.put("Stone", "stone", turned("facet", wall, mx, 0, mz, ry))
        h.put("Stone_trim", "stone", turned("trim", trim, mx, 0, mz, ry))
    for x, z in plan:
        h.put("Stone_trim", "stone", cyl("pier", [x, 6.8, z], .55, 13.6, TR), ball("finial", [x, 14.0, z], 1.0, TR), lathe("tip", [x, 14.3, z], [[.25, 0], [.3, .25], [.04, .8]], TR))
    h.put("Steel_roof", "steel", quad("deck", [(x*.97, z*.97) for x, z in plan], -.2, .2, BL, rotate=[90, 0, 0], at=[0, 12.6, 0]))
    for x in (-11, 11):
        h.put("Steel_roof", "steel", grp("vault", [cyl("round", [0, 11.1, -2.2], 3.2, 16, BL, axis="z"), bx("keep", -4, 4, 12.7, 20, -12, 8, BL, mode="intersect")], at=[x, 0, 0]))
        h.put("Steel_roof", "steel", grp("ribs", [grp("rib", [cyl("o", [0, 11.1, 0], 3.32, .22, BL2, axis="z"), cyl("i", [0, 11.1, 0], 3.05, 1, BL2, axis="z", mode="sub")], at=[0, 0, -9.8], repeat=lin(1, 1, 9, 0, 0, 1.9)),
                                                  bx("keep", -4, 4, 12.7, 20, -12, 8, BL2, mode="intersect")], at=[x, 0, 0]))
    # stage block with a barrel roof and pediment
    h.put("Stone", "stone", grp("tower", [bx("block", -8, 8, 12.5, 17.2, -10.6, 4, CR), bx("inside", -7.4, 7.4, 12, 16.8, -10, 3.4, CR, mode="sub")]))
    for y in (14.0,):
        for x in (-5, -2.5, 2.5, 5): h.put("Stone_trim", "stone", bx("pilaster", x-.3, x+.3, 12.6, 17.0, 3.9, 4.25, TR))
    h.put("Stone_trim", "stone", bx("cornice", -8.5, 8.5, 16.9, 17.6, -10.9, 4.4, TR))
    R, cy = 12.0, 17.5+3.6-12.0
    h.put("Steel_roof", "steel", grp("barrel", [cyl("round", [0, cy, -3.4], R, 14.4, BL, axis="z"), bx("keep", -8.2, 8.2, 17.5, 25, -12, 8, BL, mode="intersect")]))
    h.put("Steel_roof", "steel", grp("seams", [grp("seam", [cyl("o", [0, cy, 0], R+.12, .24, BL2, axis="z"), cyl("i", [0, cy, 0], R-.2, 1, BL2, axis="z", mode="sub")], at=[0, 0, -10.2], repeat=lin(1, 1, 10, 0, 0, 1.45)),
                                             bx("keep", -8.3, 8.3, 17.5, 25, -12, 8, BL2, mode="intersect")]))
    for z, k in ((3.9, 1), (-10.6, -1)):
        h.put("Stone", "stone", quad("pediment", [(-8.4, 17.5), (8.4, 17.5), (0, 21.9)], z-.35, z+.35, CR))
        h.put("Stone_trim", "stone", *[rod("rake", (sd*8.5, 17.6, z+.2*k), (0, 22.0, z+.2*k), .3, TR, round_=.3) for sd in (1, -1)],
              torus("oculus", [0, 19.2, z+.4*k], .85, .22, TR, axis="z"), ball("top", [0, 22.3, z], .9, TR),
              *[bx("acroterion", sd*8.1-.45, sd*8.1+.45, 17.5, 18.5, z-.45, z+.45, TR) for sd in (1, -1)])
        h.put("Wood_door", "lumber", cyl("glass", [0, 19.2, z+.34*k], .8, .12, RD, axis="z"))
    steps(h, "Stone_base", "stone", 0, 12.3, 13, 1.2, 4, "#c9bb9b", run=.45)
    return h.done("Opera house 31 m: two storeys of arches with columns round a bowed front, barrel-roofed stage block with pediment", setting=["town"])


@piece("planetarium")
def planetarium():
    # planetarium 28 x 22 m, dome 15 m across, 15.5 m high
    WW, TR, BL, DB, GD = "#e8e3d8", "#c3c0b8", "#4d7fae", "#2f4f86", "#f2e2a4"
    h = H()
    h.put("Concrete", "concrete", grp("drum", [cyl("out", [0, 4.2, -1], 8.6, 8.4, WW), cyl("in", [0, 4.2, -1], 8.1, 8.0, WW, mode="sub")]))
    h.put("Concrete_trim", "concrete", ring("rim", 8.1, 9.0, 9.0, 7.3, TR, at=[0, 0, -1]))
    R, y0 = 7.5, 8.9
    h.put("Metal_dome", "steel", shell("dome", [[R*math.cos(math.radians(a)), y0+R*.93*math.sin(math.radians(a))] for a in (0, 15, 30, 45, 60, 73, 83)]+[[.05, y0+R*.93]], .3, DB, at=(0, 0, -1), floor=0), finish="painted")
    def on(az, el, k=1.0): return (R*k*cs(el)*sn(az), y0+R*.93*k*sn(el), -1+R*k*cs(el)*cs(az))
    figs = [[(-40, 20), (-22, 35), (-30, 55), (-5, 62)], [(10, 18), (28, 30), (48, 24), (55, 47), (30, 52)], [(75, 20), (92, 42), (115, 30), (135, 52)],
            [(160, 22), (185, 45), (210, 30), (200, 60)], [(235, 18), (255, 40), (282, 28), (295, 55)], [(-10, 40), (8, 46), (20, 68)]]
    for f in figs:
        for a, e in f: h.put("Brass_star", "brass", ball("star", on(a, e), .75 if (a+e) % 2 else .48, GD))
        for p, q in zip(f, f[1:]):
            m = ((p[0]+q[0])/2, (p[1]+q[1])/2)
            h.put("Brass_star", "brass", rod("link", on(*p), on(*m, 1.005), .06, "#a9c3e6"), rod("link", on(*m, 1.005), on(*q), .06, "#a9c3e6"))
    wings = []
    for x0, x1, z1 in ((-14, -6.8, 5.0), (6.8, 14, 6.5)):
        W = walls(h, "Concrete", "concrete", x0, x1, -7, z1, 0, 7.4, WW, t=.45)
        h.put("Concrete", "concrete", bx("roof", x0+.2, x1-.2, 7.0, 7.25, -6.8, z1-.2, TR))
        h.put("Concrete_trim", "concrete", grp("parapet", [bx("o", x0-.25, x1+.25, 7.2, 8.0, -7.25, z1+.25, TR), bx("i", x0+.4, x1-.4, 6, 9, -6.6, z1-.4, TR, mode="sub")]),
              grp("plinth", [bx("o", x0-.15, x1+.15, 0, .7, -7.15, z1+.15, TR), bx("i", x0+.4, x1-.4, -1, 2, -6.6, z1-.4, TR, mode="sub")]))
        wings.append(W)
    Lw, Rw = wings
    # tall glazed entrance in the right wing
    h.put("Concrete_trim", "concrete", grp("portal", [bx("o", 7.6, 13.2, 0, 8.6, 5.9, 7.3, WW), bx("i", 8.3, 12.5, .7, 7.6, 5.0, 8.0, WW, mode="sub")]))
    cut(Rw, "f", 10.4, .7, 4.2, 6.9, 1.0)
    h.put("Glass", "glass", bx("glass", 8.3, 12.5, .7, 7.6, 6.2, 6.35, BL))
    h.put("Metal_frame", "aluminium", *[bx("mullion", x-.09, x+.09, .7, 7.6, 6.3, 6.55, "#dfe4e8") for x in (8.4, 9.75, 11.05, 12.4)], *[bx("transom", 8.3, 12.5, y-.09, y+.09, 6.3, 6.52, "#dfe4e8") for y in (.8, 3.4, 5.6, 7.5)])
    steps(h, "Concrete_trim", "concrete", 10.4, 7.25, 5.6, .7, 3, TR, run=.45)
    # blue double doors on the left wing
    for W_, name, x in ((Lw, "door_1", -11.3), (Lw, "door_2", -9.5)):
        door(h, W_, "f", x, .1, 1.8, 3.8, "#3f6f9e", tc="#2f4f70", name=name, light=True)
    h.put("Concrete_trim", "concrete", bx("canopy", -12.6, -8.2, 4.2, 4.55, 4.9, 6.1, TR))
    for W_, f, us in ((Lw, "l", (-4, 0, 3)), (Rw, "r", (-4, 0, 3.5)), (Lw, "b", (-11.5, -9)), (Rw, "b", (9, 11.5))):
        for u in us: window(h, W_, f, u, 2.2, 1.6, 3.4, (1, 2), tc="#dfe4e8", t=.18)
    # curved glazed bay
    cz = 5.4
    def bay(n, y0, y1, r, c): return grp(n, [cyl("round", [0, (y0+y1)/2, cz], r, y1-y0, c), bx("keep", -9, 9, y0-1, y1+1, cz+.6, cz+9, c, mode="intersect")])
    h.put("Concrete", "concrete", bay("base", 0, 1.3, 5.2, WW), bay("head", 4.6, 5.6, 5.2, WW))
    h.put("Glass", "glass", bay("glass", 1.2, 4.7, 4.95, BL))
    h.put("Concrete_trim", "concrete", bay("canopy", 5.5, 6.0, 5.8, TR), bay("sill", 1.2, 1.45, 5.35, TR))
    for a in (-60, -40, -20, 0, 20, 40, 60):
        h.put("Metal_frame", "aluminium", rod("mullion", (5.0*sn(a), 1.3, cz+5.0*cs(a)), (5.0*sn(a), 4.7, cz+5.0*cs(a)), .11, "#dfe4e8"))
    for x in (-5.6, 5.6):
        h.put("Metal_frame", "aluminium", ball("sconce", [x, 4.0, -1+math.sqrt(8.6**2-x*x)+.15], [.45, 1.0, .45], "#dfe4e8"))
    return h.done("Planetarium 28 m: round drum with a starry blue dome, two flat-roofed wings, curved glazed front and tall glass entrance", setting=["town"])


def elephant(h, x, y, z):
    """Carved elephant 2.6 m long facing +x, standing on y."""
    C, D = "#a9a7a6", "#8f8c8c"
    body = [ball("belly", [-.25, 1.25, 0], [1.9, 1.35, 1.15], C), ball("rump", [-.75, 1.35, 0], [1.05, 1.15, 1.05], C, blend=.3), ball("shoulder", [.3, 1.4, 0], [1.1, 1.3, 1.05], C, blend=.3)]
    for lx, lz in ((-.9, .34), (-.85, -.34), (.38, .34), (.46, -.34)):
        body.append(spl("leg", [[lx, 1.15, lz, .29], [lx+.02, .55, lz, .2], [lx+.02, .13, lz, .23]], C, blend=.14))
    body += [ball("head", [1.0, 1.82, 0], [.9, 1.0, .8], C, blend=.25), ball("dome", [.95, 2.15, 0], [.6, .5, .66], C, blend=.2),
             spl("trunk", [[1.3, 1.75, 0, .25], [1.62, 1.35, 0, .16], [1.95, 1.65, 0, .12], [1.82, 2.45, 0, .1]], C, blend=.14),
             spl("tail", [[-1.2, 1.5, 0, .1], [-1.38, 1.05, 0, .07], [-1.36, .7, 0, .1]], C, blend=.08)]
    for s in (1, -1):
        body.append(ball("ear", [.62, 1.72, s*.52], [.72, 1.12, .2], C, rotate=[0, -s*28, 0], blend=.1))
    h.put("Stone_elephant", "stone", grp("elephant", body, at=P(x, y, z), rotate=[0, -24, 0]))
    h.put("Stone_ivory", "stone", grp("tusks", [spl("tusk", [[1.28, 1.5, .22, .09], [1.62, 1.22, .28, .07], [1.9, 1.38, .3, .04]], "#efe7d2", mirror="z")], at=P(x, y, z), rotate=[0, -24, 0]),
          grp("eyes", [ball("eye", [1.37, 1.95, .27], .14, "#2e2a28", mirror="z")], at=P(x, y, z), rotate=[0, -24, 0]))


def giraffe(h, x, y, z):
    """Carved giraffe 3.9 m high facing -x, standing on y."""
    C, B = "#dfa94e", "#8a5526"
    def form(g):
        out = [ball("body", [.15, 1.6, 0], [1.3, .85, .68], C), ball("chest", [-.25, 1.75, 0], [.7, .85, .62], C, blend=.2),
               spl("neck", [[-.3, 1.8, 0, .3+g], [-.62, 2.55, 0, .18+g], [-.86, 3.4, 0, .15+g]], C, blend=.2)]
        for lx, lz in ((-.3, .22), (-.25, -.22), (.6, .22), (.65, -.22)):
            out.append(spl("leg", [[lx, 1.55, lz, .19+g], [lx, .8, lz, .1+g], [lx, .08, lz, .11+g]], C, blend=.08))
        return out
    head = [ball("skull", [-.92, 3.52, 0], [.42, .38, .34], C), spl("muzzle", [[-.95, 3.52, 0, .17], [-1.4, 3.3, 0, .11]], C, blend=.1),
            spl("tail", [[.72, 1.75, 0, .08], [.95, 1.3, 0, .05], [.95, .9, 0, .09]], C, blend=.05)]
    for s in (1, -1):
        head += [ball("ear", [-.78, 3.68, s*.25], [.14, .14, .34], C, rotate=[s*-25, 0, 0], blend=.04), rod("horn", (-.9, 3.65, s*.09), (-.86, 3.98, s*.12), .055, C, round_=1)]
    h.put("Stone_giraffe", "stone", grp("giraffe", form(0)+[grp("head", head, blend=.08)], at=P(x, y, z), rotate=[0, 24, 0]))
    spots = [(.55, 1.8, .3), (.15, 1.95, .28), (.3, 1.45, .33), (-.15, 1.6, .33), (.65, 1.45, .26), (-.35, 2.0, .26), (-.45, 2.3, .2), (-.6, 2.62, .17), (-.68, 2.95, .15), (-.8, 3.2, .14), (-.25, 1.4, .25), (.45, 2.0, .12),
             (-.3, 1.05, .22), (.6, 1.05, .22)]
    balls = [ball("spot", [p, q, s*r], .27 if i < 12 else .2, B) for i, (p, q, r) in enumerate(spots) for s in (1, -1)]
    h.put("Stone_patch", "stone", grp("patches", form(.018)+[grp("cut", balls, mode="intersect")], at=P(x, y, z), rotate=[0, 24, 0]))
    h.put("Stone_patch", "stone", grp("tips", [ball("tip", [-.86, 3.99, .12], .15, B, mirror="z"), ball("eye", [-1.03, 3.6, .16], .09, "#2e2a28", mirror="z"), ball("tuft", [.95, .88, 0], [.18, .34, .18], B)], at=P(x, y, z), rotate=[0, 24, 0]))


def scaled(q, k, top=True):
    """The same shapes k times as large about their group's own place."""
    out = dict(q)
    for key in ("at", "size", "from", "to"):
        if key in out and not (top and key == "at"): out[key] = P(*[v*k for v in out[key]])
    for key in ("radius", "blend"):
        if isinstance(out.get(key), (int, float)): out[key] = out[key]*k
    if isinstance(out.get("points"), list): out["points"] = [P(*[v*k for v in pt]) for pt in out["points"]]
    if "profile" in out: out["profile"] = [P(*[v*k for v in pt]) for pt in out["profile"]]
    if "children" in out: out["children"] = [scaled(c, k, False) for c in out["children"]]
    return out


@piece("zoo_entrance")
def zoo_entrance():
    # zoo gate 11.6 m wide, 8.2 m high: two arched stone piers with a carved elephant and giraffe, a green arch between
    ST, TR, GR, GO, WD = "#d3b887", "#e6d3a8", "#4f7f58", "#d9ae4e", "#8a5b34"
    h = H()
    for s in (1, -1):
        X = s*4.25
        g = grp("pier", [bx("body", -1.45, 1.45, 0, 3.8, -.7, .7, ST), grp("way", arched(.72, 0, 1.95, -.2, -1.2, 1.2, ST), mode="sub"),
                         bx("joint", -2, 2, .97, 1.03, .66, .9, ST, mode="sub", repeat=lin(1, 3, 1, 0, .8, 0), mirror="z")], at=[X, 0, 0])
        h.put("Stone", "stone", g)
        h.put("Stone_trim", "stone", bx("cap", X-1.65, X+1.65, 3.75, 4.15, -.9, .9, TR), bx("lip", X-1.55, X+1.55, 3.55, 3.77, -.8, .8, TR),
              *[bx("foot", X+d-.4, X+d+.4, 0, .4, -.82, .82, TR) for d in (-1.1, 1.1)],
              grp("surround", [*arched(.98, 0, 1.95, 1.95, -.8, .8, TR), *[dict(q, mode="sub") for q in arched(.72, 0, 1.95, .7, -1.2, 1.2, TR)]], at=[X, 0, 0]))
        h.put("Steel", "steel", rod("post", (s*2.72, 0, 0), (s*2.72, 4.6, 0), .13, "#3f6446"), ball("knob", [s*2.72, 4.65, 0], .34, "#3f6446"), finish="painted")
    cy = 3.0
    def arc(n, ro, ri, t, c): return grp(n, [cyl("o", [0, cy, 0], ro, t, c, axis="z"), cyl("i", [0, cy, 0], ri, t+1, c, axis="z", mode="sub"), bx("keep", -5, 5, 4.05, 9, -1, 1, c, mode="intersect")])
    h.put("Wood_sign", "lumber", arc("band", 3.85, 2.95, .44, GR), finish="painted")
    h.put("Wood_trim", "lumber", arc("outer", 3.98, 3.76, .58, GO), arc("inner", 3.04, 2.86, .58, GO), finish="painted")
    for a in (-50, -25, 0, 25, 50):
        px, py = 3.4*sn(a), cy+3.4*cs(a)
        paw = [cyl("pad", [0, -.07, .24], .19, .12, TR, axis="z")]+[cyl("toe", [d, e, .24], .08, .12, TR, axis="z") for d, e in ((-.22, .1), (-.08, .22), (.08, .22), (.22, .1))]
        h.put("Wood_paw", "lumber", grp("paw", paw, at=P(px, py, 0), rotate=[0, 0, -a], mirror=None), grp("paw_back", [dict(q, at=[q["at"][0], q["at"][1], -.24]) for q in paw], at=P(px, py, 0), rotate=[0, 0, -a]), finish="painted")
    crest = [ball("boss", [0, 7.1, 0], [.9, .8, .4], GO)]
    for s in (1, -1):
        for i, (dx, dy, a, l) in enumerate(((.5, 7.15, 20, .9), (.35, 7.45, 50, .8), (.95, 6.92, -5, .8))):
            crest.append(ball("frond", [s*dx, dy, 0], [l, .3, .26], GR, rotate=[0, 0, s*a]))
    crest.append(ball("frond", [0, 7.65, 0], [.28, .8, .26], GR))
    h.put("Wood_crest", "lumber", *crest, finish="painted")
    elephant(h, -4.45, 4.14, 0)
    giraffe(h, 4.6, 4.14, 0)
    for name, (m, kw, sh) in h.L.items():
        if name in ("Stone_elephant", "Stone_ivory"): sh[:] = [scaled(q, 1.3) for q in sh]
        if name in ("Stone_giraffe", "Stone_patch"): sh[:] = [scaled(q, 1.2) for q in sh]
    return h.done("Zoo entrance 11.6 m: two stone piers with arched side ways, green arch with paw reliefs, carved elephant and giraffe on top", setting=["town"])


@piece("orphanage_house")
def orphanage_house():
    # old brick orphanage 13 x 9 m, 11 m high: two storeys, front cross gable, dormer, porch
    B, ST, RF, TR = "#b76a4d", "#b7ab97", ("#8b5440", "#996049"), WHITE
    h = H()
    base = walls(h, "Stone_base", "stone", -6.57, 2.07, -4.07, 2.57, 0, .7, ST)
    base2 = walls(h, "Stone_base", "stone", 1.43, 6.57, -4.07, 4.07, 0, .7, ST)
    W = walls(h, "Brick", "brick", -6.5, 1.8, -4, 2.5, .65, 6.6, B)
    F = walls(h, "Brick", "brick", 1.5, 6.5, -4, 4, .65, 6.6, B)
    gable(h, -2.35, -.75, 8.3, 3.25, 6.6, 3.1, "x", RF, ("Brick", "brick", B), vo=.25, ov=.4)
    gable(h, 4.0, 0, 8.0, 2.5, 6.6, 3.1, "z", RF, ("Brick", "brick", B), vo=.35, ov=.4)
    V = walls(h, "Brick", "brick", -3.4, -1.6, .2, 1.9, 7.2, 8.85, B, t=.2, hollow=False)
    window(h, V, "f", -2.5, 7.55, .8, 1.1, deep=.3, r=.1)
    gable(h, -2.5, .75, 2.3, .9, 8.85, .85, "z", RF, ("Brick", "brick", B), vo=.15, ov=.3, n=2)
    chimney(h, -5.3, -.75, 8.6, 11.0, B, .7, .7)
    chimney(h, 4.0, -2.2, 8.6, 11.0, B, .7, .7)
    for y in (1.7, 4.4):
        for x in (-5.2, -3.4): window(h, W, "f", x, y, .95, 1.55, lintel="#d9cdb8")
        for x in (3.0, 5.1): window(h, F, "f", x, y, .95, 1.55, lintel="#d9cdb8")
        for z in (-2.2, .3, 2.3): window(h, F, "r", z, y, .9, 1.55, lintel="#d9cdb8")
        for z in (-2.2, .5): window(h, W, "l", z, y, .95, 1.55, lintel="#d9cdb8")
        for x in (-4.8, -2.3, .3): window(h, W, "b", x, y, .95, 1.55, lintel="#d9cdb8")
        for x in (3.0, 5.1): window(h, F, "b", x, y, .95, 1.55, lintel="#d9cdb8")
    window(h, W, "f", -.9, 4.4, .95, 1.55, lintel="#d9cdb8")
    attic(h, 4.0, 7.3, 4.0, 0, .8, 1.0, TR); attic(h, 4.0, 7.3, -4.0, 180, .8, 1.0, TR); attic(h, -6.5, 7.3, -.75, -90, .8, 1.0, TR)
    door(h, W, "f", .1, .7, 1.25, 2.45, "#6a3b2c", also=(base,), light=True)
    h.put("Wood_deck", "lumber", bx("deck", -2.0, 1.55, .5, .72, 2.45, 4.6, "#b9a688"))
    for x, z in ((-1.85, 4.45), (-.7, 4.45), (.9, 4.45), (1.4, 4.45), (-1.85, 2.65)):
        h.put("Wood_trim", "lumber", bx("post", x-.08, x+.08, .7, 3.25, z-.08, z+.08, TR))
    rail(h, (-1.85, 2.65), (-1.85, 4.45), .72, TR, every=.33, hh=.85, r=.045, layer="Wood_trim")
    rail(h, (-1.85, 4.45), (-.7, 4.45), .72, TR, every=.3, hh=.85, r=.045, layer="Wood_trim")
    h.put("Stone_base", "stone", bx("pier", -1.95, 1.5, 0, .52, 4.3, 4.55, ST))
    h.put("Stone_roof", "stone", turned("porch_roof", [quad("s", [(0, 3.85), (-2.5, 3.18), (-2.5, 3.36), (0, 4.03)], -2.25, 1.7, RF[0])], 0, 0, 2.45, 90))
    h.put("Wood_trim", "lumber", bx("beam", -2.0, 1.55, 3.12, 3.3, 4.35, 4.55, TR))
    steps(h, "Stone_base", "stone", .1, 4.6, 1.5, .7, 4, "#c4baa8", run=.3)
    return h.done("Orphanage 13 m: two storeys of brick with many windows, front gable, dormer, two chimneys and a porch", setting=["town"])


@piece("amusement_arcade")
def amusement_arcade():
    # arcade hall 12 x 9 m, roof 4.8 m, giant joystick and game cabinet on top to 10 m
    PU, PD, PK, BL, YL, RD = "#7d55b0", "#5d3d8c", "#d9546c", "#5f9fd6", "#f0c23f", "#d8382f"
    h = H()
    plan = [(-2.2, 4.5), (2.2, 4.5), (6, 2.6), (6, -4.5), (-6, -4.5), (-6, 2.6)]
    for i, (p, q) in enumerate(zip(plan, plan[1:]+plan[:1])):
        L = math.dist(p, q); ry = round(math.degrees(math.atan2(-(q[1]-p[1]), q[0]-p[0])), 3); mx, mz = (p[0]+q[0])/2, (p[1]+q[1])/2
        wall = [bx("wall", -L/2-.03, L/2+.03, 0, 4.7, -.4, 0, PU)]
        trim = [bx("plinth", -L/2-.08, L/2+.08, 0, .45, -.2, .09+.002*i, PD)]
        band = [bx("band", -L/2-.12, L/2+.12, 3.3, 4.7, -.2, .24+.002*i, PK)]
        edge = [bx("lip", -L/2-.2, L/2+.2, y, y+.16, -.25, .34+.003*i, YL) for y in (3.2, 4.65)]
        if i in (1, 5): us = [(0, 2.8)]
        elif i in (2, 4): us = [(-1.9, 2.4), (1.6, 2.4)]
        elif i == 3: us = [(-3.6, 1.8), (3.6, 1.8)]
        else: us = []
        for u, w in us:
            wall.append(bx("hole", u-w/2, u+w/2, .9, 2.9, -.22, .3, BL, mode="sub"))
            h.put("Glass", "glass", turned("pane", [bx("pane", u-w/2, u+w/2, .9, 2.9, -.26, -.18, BL)], mx, 0, mz, ry))
            trim += [grp("frame", [bx("o", u-w/2-.14, u+w/2+.14, .76, 3.04, -.1, .1, PD), bx("i", u-w/2+.04, u+w/2-.04, .94, 2.86, -.5, .5, PD, mode="sub")])]
            poster = [bx("card", u-.5, u+.5, 1.25, 2.55, -.22, -.08, YL)]
            h.put("Wood_poster", "lumber", turned("poster", poster, mx, 0, mz, ry), finish="painted")
            h.put("Wood_heart", "lumber", turned("heart", [ball("l", [u-.16, 2.0, -.08], [.42, .42, .12], RD), ball("r", [u+.16, 2.0, -.08], [.42, .42, .12], RD), box("tip", [u, 1.83, -.08], [.4, .4, .08], RD, rotate=[0, 0, 45])], mx, 0, mz, ry), finish="painted")
        if i:
            n = max(2, int(L/1.0))
            for k in range(n):
                u = -L/2+L*(k+.5)/n
                edge.append(ball("dot", [u, 4.0, .25], [.46, .46, .2], YL) if k % 2 else box("diamond", [u, 4.0, .24], [.38, .38, .12], YL, rotate=[0, 0, 45]))
        h.put("Plaster", "plaster", turned("facet", [grp("facet", wall)], mx, 0, mz, ry))
        h.put("Wood_trim", "lumber", turned("trim", trim, mx, 0, mz, ry), finish="painted")
        h.put("Wood_band", "lumber", turned("band", band, mx, 0, mz, ry), finish="painted")
        h.put("Wood_edge", "lumber", turned("edge", edge, mx, 0, mz, ry), finish="painted")
    for x, z in plan: h.put("Wood_trim", "lumber", cyl("corner", [x, 2.4, z], .24, 4.8, PD), finish="painted")
    # entrance
    h.L["Plaster"][2][0]["children"][0]["children"].append(bx("way", -1.3, 1.3, -.1, 2.9, -.8, .5, PD, mode="sub"))
    for s, name in ((-1, "door_1"), (1, "door_2")):
        a, b = sorted((s*.02, s*1.25))
        h.put(f"Metal_{name}", "aluminium", grp("leaf", [bx("leaf", a, b, .02, 2.82, 4.22, 4.36, "#cfd6de"), bx("light", a+.18, b-.18, .5, 2.55, 4.0, 4.6, "#cfd6de", mode="sub")]),
              rod("handle", (s*.18, 1.0, 4.43), (s*.18, 1.6, 4.43), .05, "#cfd6de"), *[ball("boss", [s*.18, y, 4.38], .12, "#cfd6de") for y in (1.0, 1.6)])
        h.put(f"Glass_{name}", "glass", bx("glass", a+.16, b-.16, .48, 2.57, 4.26, 4.32, BL))
        h.parts[name] = part([f"Metal_{name}", f"Glass_{name}"], "hinge", [s*1.25, 0, 4.29], [0, 1, 0])
    h.put("Wood_trim", "lumber", grp("case", [bx("o", -1.45, 1.45, 0, 3.05, 4.15, 4.62, PD), bx("i", -1.26, 1.26, -.2, 2.86, 3.5, 5, PD, mode="sub")]), finish="painted")
    h.put("Wood_band", "lumber", cyl("crest", [0, 4.15, 4.62], 1.0, .3, BL, axis="z"), bx("crest_foot", -1.5, 1.5, 3.45, 4.15, 4.5, 4.8, BL), finish="painted")
    h.put("Wood_edge", "lumber", torus("crest_rim", [0, 4.15, 4.78], 1.0, .1, YL, axis="z"), bx("crest_bar", -1.55, 1.55, 3.38, 3.52, 4.45, 4.9, YL),
          box("star_a", [0, 4.2, 4.8], [.72, .72, .1], YL), box("star_b", [0, 4.2, 4.81], [.72, .72, .1], YL, rotate=[0, 0, 45]), finish="painted")
    h.put("Concrete", "concrete", quad("roof", [(x*.97, z*.97) for x, z in plan], -.12, .12, PD, rotate=[90, 0, 0], at=[0, 4.5, 0]))
    # joystick
    jx, jz = -2.8, -.6
    h.put("Metal_base", "steel", bx("base", jx-2.0, jx+2.0, 4.55, 5.85, jz-1.6, jz+1.6, "#3a3840", round=.12), cyl("collar", [jx, 5.95, jz], .75, .35, "#55535c", round=.3), finish="painted")
    h.put("Metal_stick", "stainless_steel", rod("shaft", (jx, 5.8, jz), (jx, 8.5, jz), .26, "#b9c0c8"), ring("washer", 6.05, 6.25, .5, .2, "#b9c0c8", at=[jx, 0, jz]))
    h.put("Plastic_ball", "plastic", ball("ball", [jx, 9.1, jz], 1.8, RD))
    for dx in (-1.35, 1.35):
        h.put("Plastic_button", "plastic", cyl("button", [jx+dx, 5.95, jz+.85], .42, .34, "#e8742c", round=.35))
    # game cabinet
    cx = 3.0
    side = [grp("cab", [bx("body", -1.35, 1.35, 4.55, 9.6, -1.1, .5, PU), bx("screen_bay", -1.1, 1.1, 7.0, 8.7, .2, 1.0, PU, mode="sub"),
                        bx("lower", -1.0, 1.0, 4.9, 6.0, .4, .9, PU, mode="sub")], at=[cx, 0, -.6])]
    h.put("Wood_cabinet", "lumber", *side, bx("shelf", cx-1.45, cx+1.45, 6.35, 6.75, -.3, .65, PD), bx("hood", cx-1.45, cx+1.45, 8.75, 9.0, -.3, .15, PD), finish="painted")
    h.put("Glass", "glass", bx("screen", cx-1.1, cx+1.1, 7.0, 8.7, -.45, -.3, "#8fd0dc"))
    h.put("Wood_edge", "lumber", bx("marquee", cx-1.15, cx+1.15, 9.05, 9.45, -.15, -.02, YL), bx("trim_l", cx-1.42, cx-1.3, 4.6, 9.55, -.15, -.02, YL), bx("trim_r", cx+1.3, cx+1.42, 4.6, 9.55, -.15, -.02, YL),
          *[bx("slot", cx+d-.09, cx+d+.09, 5.15, 5.7, -.22, -.12, YL) for d in (-.4, .4)], finish="painted")
    for k, (dx, c) in enumerate(((-.8, RD), (-.2, "#e8742c"), (.4, "#48a860"), (.9, BL))):
        h.put("Plastic_button", "plastic", cyl("key", [cx+dx, 6.8, .25+(k % 2)*.14], .2, .22, c, round=.3))
    for s in (-1, 1):
        for i, (y, z, c) in enumerate(((8.2, -.8, YL), (7.0, -1.2, RD), (5.8, -.7, BL))):
            h.put("Wood_art", "lumber", box("art", [cx+s*1.36, y, z], [.1, .7, .7], c, rotate=[45 if i != 1 else 20, 0, 0]), finish="painted")
    return h.done("Amusement arcade 12 m: purple hall with a sign band, poster windows, glass doors, giant joystick and game cabinet on the roof", setting=["town"])


# ---------------- farm ----------------

def gambrel(h, x, z, L, D, e, roof, wall, k1=(.66, 1.9), rise=1.0, ov=.45, vo=.4, rl="Wood_roof", mat="lumber", seams=0, barge=WHITE, tv=.18):
    """Barn roof, ridge along x: half depth D, eave e, knee at (k1[0]*D, k1[1]) above it, ridge k1[1]+rise."""
    kz, ky = D*k1[0], k1[1]; top = ky+rise
    pts = [(D+ov, -ov*ky/(D-kz)*.6), (D, 0), (kz, ky), (0, top)]
    kids = []
    for s in (1, -1):
        for i, (a, b) in enumerate(((pts[0], pts[2]), (pts[2], pts[3]))):
            kids.append(slab("slope", (s*a[0], a[1]), (s*b[0], b[1]), tv+.005*i, -L/2-vo, L/2+vo, roof[i]))
            for j in range(seams):
                xs = -L/2-vo+.1+j*(L+2*vo-.2)/(seams-1)
                l = math.dist(a, b); nu, nv = (b[1]-a[1])/l, -(b[0]-a[0])/l
                if nv < 0: nu, nv = -nu, -nv
                kids.append(rod("seam", (s*(a[0]+nu*tv), a[1]+nv*tv, xs), (s*(b[0]+nu*tv), b[1]+nv*tv, xs), .05, roof[1-i]))
    kids += [rod("ridge", (0, top+tv, -L/2-vo-.02), (0, top+tv, L/2+vo+.02), .14, roof[0]),
             *[rod("knee", (s*kz, ky+tv, -L/2-vo-.01), (s*kz, ky+tv, L/2+vo+.01), .09, roof[0]) for s in (1, -1)]]
    h.put(rl, mat, turned("roof", kids, x, e, z, 90))
    tri = [quad("low", [(-D, -.03), (D, -.03), (kz, ky+.03), (-kz, ky+.03)], -L/2, L/2, wall[2]), quad("up", [(-kz, ky), (kz, ky), (0, top+.03)], -L/2+.003, L/2-.003, wall[2])]
    g = grp("end", tri)
    h.put(wall[0], wall[1], turned("ends", [g, ] if True else [], x, e, z, 90))
    if barge:
        bars = []
        for s in (1, -1):
            for xx in (-L/2-vo, L/2+vo):
                bars += [slab("barge", (s*a[0], a[1]-.14), (s*b[0], b[1]-.14), .28, xx-.08, xx+.08, barge) for a, b in ((pts[0], pts[2]), (pts[2], pts[3]))]
        h.put("Wood_trim", "lumber", turned("barge", bars, x, e, z, 90))
    return g


@piece("farm")
def farm():
    # red farmhouse 9 m with wrap porch and dormer, ridge 9 m, and a small red barn beside it
    RD, RD2, ST, RF, TR = "#b24a3c", "#9c3d33", "#9d8c76", ("#787d84", "#868b92"), WHITE
    h = H()
    base = walls(h, "Stone_base", "stone", -4.57, 4.57, -3.07, 2.57, 0, .65, ST)
    W = walls(h, "Wood_siding", "lumber", -4.5, 4.5, -3, 2.5, .6, 5.9, RD)
    gable(h, 0, -.25, 9, 2.75, 5.9, 2.9, "x", RF, ("Wood_siding", "lumber", RD), vo=.35, ov=.45)
    V = walls(h, "Wood_siding", "lumber", .5, 3.1, .6, 2.62, 5.8, 7.4, RD, t=.2, hollow=False)
    gable(h, 1.8, 1.35, 2.7, 1.3, 7.4, 1.25, "z", RF, ("Wood_siding", "lumber", RD), vo=.2, ov=.3, n=3)
    window(h, V, "f", 1.8, 6.25, .9, 1.2, deep=.3, r=.1)
    chimney(h, -2.6, -.25, 7.9, 9.9, "#a2533f", .7, .7)
    for x in (-3.2, -1.4, .9, 3.1): window(h, W, "f", x, 3.95, .9, 1.3)
    for x in (-3.2, -1.4, 3.1): window(h, W, "f", x, 1.35, 1.0, 1.4)
    for y in (1.35, 3.95):
        for z in (-1.6, .9): window(h, W, "l", z, y, .9, 1.35); window(h, W, "r", z, y, .9, 1.35)
        for x in (-3.0, 0, 3.0): window(h, W, "b", x, y, .9, 1.35)
    attic(h, -4.5, 6.35, -.25, -90, .75, .9, TR); attic(h, 4.5, 6.35, -.25, 90, .75, .9, TR)
    door(h, W, "f", .9, .65, 1.15, 2.35, "#7b2f28", also=(base,), light=True)
    DK = "#b5a288"
    for a in ((-6.2, 6.2, 2.4, 4.4), (-6.2, -4.4, -1.6, 2.4), (4.4, 6.2, -1.6, 2.4)):
        h.put("Wood_deck", "lumber", bx("deck", a[0], a[1], .48, .68, a[2], a[3], DK))
        h.put("Stone_base", "stone", bx("under", a[0]+.2, a[1]-.2, 0, .5, a[2]+.15, a[3]-.2, ST))
    posts = [(-6.05, -1.45), (-6.05, 1.4), (-6.05, 4.25), (-3.7, 4.25), (-1.4, 4.25), (.1, 4.25), (1.8, 4.25), (3.9, 4.25), (6.05, 4.25), (6.05, 1.4), (6.05, -1.45)]
    for x, z in posts: h.put("Wood_trim", "lumber", bx("post", x-.08, x+.08, .66, 3.1, z-.08, z+.08, TR))
    for p, q in zip(posts, posts[1:]):
        if p[0] != .1: rail(h, p, q, .68, TR, every=.33, hh=.85, r=.045, layer="Wood_trim")
    # porch roof: three slopes, mitred by the overlap
    h.put("Stone_roof", "stone", turned("front", [quad("s", [(0, 3.75), (-2.1, 3.02), (-2.1, 3.17), (0, 3.9)], -6.35, 6.35, RF[0])], 0, 0, 2.45, 90),
          quad("left", [(-4.45, 3.73), (-6.36, 3.01), (-6.36, 3.16), (-4.45, 3.88)], -1.75, 2.9, RF[1]),
          quad("right", [(4.45, 3.73), (6.36, 3.01), (6.36, 3.16), (4.45, 3.88)], -1.75, 2.9, RF[1]))
    steps(h, "Wood_deck", "lumber", .95, 4.4, 1.5, .68, 4, DK, run=.3)
    # barn behind, to the right
    bx0, bz = 11.2, -3.0
    g = walls(h, "Wood_barn", "lumber", bx0-3, bx0+3, bz-2.6, bz+2.6, 0, 3.4, RD2)
    end = gambrel(h, bx0, bz, 6, 2.6, 3.4, ("#6f747b", "#7d828a"), ("Wood_barn", "lumber", RD2), k1=(.64, 1.6), rise=.8, rl="Stone_roof", mat="stone", ov=.35, vo=.3)
    for s, name in ((-1, "barn_door_1"), (1, "barn_door_2")):
        a, b = sorted((bx0+s*.02, bx0+s*1.35))
        h.put(f"Wood_{name}", "lumber", bx("leaf", a, b, .03, 2.75, bz+2.56, bz+2.68, "#8c352d"))
        h.put(f"Wood_{name}", "lumber", bx("top", a, b, 2.55, 2.75, bz+2.64, bz+2.74, TR), bx("foot", a, b, .03, .23, bz+2.64, bz+2.74, TR),
              bx("l", a, a+.16, .03, 2.75, bz+2.645, bz+2.735, TR), bx("r", b-.16, b, .03, 2.75, bz+2.645, bz+2.735, TR),
              rod("x1", (a+.1, .15, bz+2.69), (b-.1, 2.65, bz+2.69), .06, TR), rod("x2", (b-.1, .15, bz+2.695), (a+.1, 2.65, bz+2.695), .06, TR))
        h.parts[name] = part([f"Wood_{name}"], "hinge", [bx0+s*1.35, 0, bz+2.66], [0, 1, 0])
    cut(g, "f", bx0, 0, 2.7, 2.78, .3)
    window(h, g, "f", bx0, 3.6, .9, .9, (2, 2))
    for f in "lr":
        x = bx0-3 if f == "l" else bx0+3
        window(h, g, f, bz, 1.3, 1.0, 1.0, (2, 2))
    for x in (bx0-3, bx0+3):
        for z in (bz-2.6, bz+2.6): h.put("Wood_trim", "lumber", bx("corner", x-.09, x+.09, 0, 3.4, z-.09, z+.09, TR))
    h.put("Soil", "soil", bx("yard", 4.4, 8.4, 0, .08, -2.2, -.6, "#8f7a5c"))
    return h.done("Farm: red farmhouse with wrap porch, dormer and brick chimney, and a red barn with a barn roof beside it", setting=["farm"])


@piece("silo")
def silo():
    # farm silo 6 m across, 18 m high: concrete staves with steel hoops, ribbed metal dome, ladder, chute
    C, C2, M, M2, DK, WD = "#d6cfc0", "#aaa396", "#c3c8cc", "#9aa1a8", "#66696e", "#8a6440"
    h = H()
    h.put("Concrete", "concrete", shell("body", [[3.0, 0], [3.0, 14.4]], .3, C, floor=.2))
    h.put("Concrete_base", "concrete", ring("foot", 0, .45, 3.16, 2.8, C2))
    for i in range(1, 9):
        h.put("Steel_hoop", "steel", torus("hoop", [0, i*1.6+.25, 0], 3.0, .09, DK))
    h.put("Steel_eave", "steel", torus("eave", [0, 14.4, 0], 3.05, .2, M2))
    R = 3.02
    prof = [[R*math.cos(math.radians(a)), 14.4+R*.95*math.sin(math.radians(a))] for a in (0, 15, 30, 45, 60, 73, 83)]+[[.04, 14.4+R*.95]]
    h.put("Metal_dome", "stainless_steel", shell("dome", prof, .16, M, floor=0))
    for i in range(16):
        a = i*22.5
        pts = [((R+.03)*math.cos(math.radians(e))*sn(a), 14.4+(R+.03)*.95*math.sin(math.radians(e)), (R+.03)*math.cos(math.radians(e))*cs(a)) for e in (2, 25, 48, 68, 86)]
        h.put("Steel_eave", "steel", bent("rib", pts, .055, M2, f=.4, seg=3))
    h.put("Steel_eave", "steel", cyl("cap", [0, 17.33, 0], .35, .25, M2, round=.3), ball("knob", [0, 17.55, 0], .3, M2))
    # ladder on the right front
    a = 40
    def at(r, y, d=0): return (r*sn(a)+d*cs(a), y, r*cs(a)-d*sn(a))
    for d in (-.3, .3):
        h.put("Steel_ladder", "steel", bent("rail", [at(3.3, .4, d), at(3.3, 14.5, d), at(2.85, 15.9, d), at(2.2, 16.7, d)], .07, DK, f=.5))
        for y in (2, 5.2, 8.4, 11.6, 14.2): h.put("Steel_ladder", "steel", rod("stay", at(2.95, y, d), at(3.3, y, d), .06, DK))
    for i in range(34): h.put("Steel_ladder", "steel", rod("rung", at(3.3, .8+i*.41, -.3), at(3.3, .8+i*.41, .3), .045, DK))
    # feed chute at the left front
    h.put("Wood_chute", "lumber", grp("chute", [bx("trough", -.55, .55, -.28, .28, -.9, .9, WD), bx("hollow", -.4, .4, -.14, .6, -1.2, 1.2, WD, mode="sub")],
                                       at=P(-3.6*sn(55), .95, 3.6*cs(55)), rotate=[24, -55, 0]))
    h.put("Wood_chute", "lumber", box("leg", P(-4.0*sn(55), .34, 4.0*cs(55)), [.7, .7, .3], WD, rotate=[0, -55, 0]))
    door(h, dict(g=h.L["Concrete"][2][0], x0=-3, x1=3, z0=-3, z1=2.99, c=C), "f", 0, .25, 1.2, 2.2, "#8b8f92", tc=C2, r=.1)
    return h.done("Silo 18 m: tall concrete tower with steel hoops, ribbed metal dome, ladder and feed chute", setting=["farm"])


def fence(h, p, q, c, hh=1.0, n=None, rails=(.3, .6, .9), r=.07, layer="Wood_fence", post=True):
    l = math.dist(p, q); n = n or max(1, round(l/1.4))
    at = lambda t, y: (p[0]+(q[0]-p[0])*t, y, p[1]+(q[1]-p[1])*t)
    if post:
        for i in range(n+1):
            x, _, z = at(i/n, 0)
            h.put(layer, "lumber", bx("post", x-r*1.2, x+r*1.2, 0, hh+.12, z-r*1.2, z+r*1.2, c, round=.12))
    for y in rails:
        h.put(layer, "lumber", rod("rail", at(0, y*hh), at(1, y*hh), r*.75, c))


def boards(h, layer, x0, x1, y0, y1, z0, z1, c, every=.28, faces="z"):
    """A plank wall: one board block with seams every so often."""
    kids = [bx("wall", x0, x1, y0, y1, z0, z1, c)]
    if faces == "z":
        n = max(1, int((x1-x0)/every))
        kids.append(grp("cuts", [bx("seam", -.012, .012, y0-1, y1+1, z1-.02, z1+.1, c), bx("seam_b", -.012, .012, y0-1, y1+1, z0-.1, z0+.02, c)], at=[x0+(x1-x0)/n, 0, 0], repeat=lin(max(1, n-1), 1, 1, (x1-x0)/n, 0, 0), mode="sub"))
    else:
        n = max(1, int((z1-z0)/every))
        kids.append(grp("cuts", [bx("seam", x1-.02, x1+.1, y0-1, y1+1, -.012, .012, c), bx("seam_b", x0-.1, x0+.02, y0-1, y1+1, -.012, .012, c)], at=[0, 0, z0+(z1-z0)/n], repeat=lin(1, 1, max(1, n-1), 0, 0, (z1-z0)/n), mode="sub"))
    h.put(layer, "lumber", grp("boards", kids))


@piece("pigsty")
def pigsty():
    # pig pen 6 x 5 m with a plank shelter 2.6 m high at the back left
    W1, W2, W3, RF, MUD = "#9a6d45", "#87603d", "#ab7e52", ("#a87650", "#976844"), "#8d6c49"
    h = H()
    h.put("Soil", "soil", bx("floor", -3, 3, 0, .09, -2.5, 2.5, MUD, round=.2))
    boards(h, "Wood_wall", -3, .4, 0, 1.9, -2.5, -2.36, W1)
    boards(h, "Wood_wall", -3, -2.86, 0, 1.9, -2.4, -.3, W1, faces="x")
    for x in (-2.93, -1.25, .33):
        h.put("Wood_post", "lumber", bx("front", x-.09, x+.09, 0, 2.42, -.42, -.24, W2), bx("rear", x-.09, x+.09, 0, 2.02, -2.46, -2.28, W2))
        h.put("Wood_post", "lumber", rod("brace", (x, 1.7, -.33), (x, 2.2, -.8), .06, W2))
    h.put("Wood_post", "lumber", rod("beam", (-3.05, 2.36, -.33), (.45, 2.36, -.33), .09, W2), rod("beam_b", (-3.05, 1.96, -2.37), (.45, 1.96, -2.37), .09, W2))
    # roof: two planked slopes, ridge along x
    h.put("Wood_roof", "lumber", turned("roof", [slab("back", (-.05, 2.82), (1.5, 1.9), .12, -3.35, .75, RF[1]), slab("front", (.05, 2.82), (-1.7, 2.22), .12, -3.351, .751, RF[0]),
                                           *[rod("batten", (.02, 2.95, x), (-1.68, 2.36, x), .045, "#8a5c3c") for x in (-3.3, -2.7, -2.1, -1.5, -.9, -.3, .3, .7)],
                                           *[rod("batten_b", (-.02, 2.95, x), (1.48, 2.05, x), .045, "#8a5c3c") for x in (-3.3, -2.1, -.9, .3, .7)],
                                           rod("ridge", (0, 2.95, -3.4), (0, 2.95, .8), .09, RF[1])], 0, 0, -1.25, 90))
    for x in (-2.93, .33):
        h.put("Wood_wall", "lumber", quad("gable", [(x-.001, 0), (x+.001, 0), (x, .001)], 0, .001, W1) if False else turned("gable", [quad("t", [(-1.0, 1.88), (1.0, 2.3), (.05, 2.84)], -.05, .05, W1)], x, 0, -1.35, 90))
    for x, z, s in ((-2.3, -1.9, .6), (-1.6, -2.0, .45)):
        h.put("Wood_crate", "lumber", grp("crate", [bx("box", -s/2, s/2, 0, s, -s/2, s/2, W3, round=.04), bx("groove", -s, s, s*.47, s*.53, s/2-.02, s, W3, mode="sub")], at=[x, .06, z]))
    h.put("Wood_trough", "lumber", grp("trough", [bx("box", -.8, .8, .05, .42, -.24, .24, W2, round=.08), bx("in", -.72, .72, .18, .6, -.16, .16, W2, mode="sub")], at=[1.5, 0, -1.9]))
    for x in (-.6, -.1): h.put("Wood_trough", "lumber", bx("plank", x, x+.34, .07, .13, .1, 1.9, W3))
    for p, q in (((-2.93, 2.43), (2.93, 2.43)), ((2.93, 2.43), (2.93, -2.43)), ((2.93, -2.43), (.4, -2.43)), ((-2.93, -.33), (-2.93, 2.43))):
        fence(h, p, q, W3, hh=.95, rails=(.27, .58, .89))
    return h.done("Pigsty 6 x 5 m: rail pen with muddy floor, plank shelter with pitched roof, crates and trough", setting=["farm"])


@piece("horse_stable")
def horse_stable():
    # timber stable 12 x 8 m with a barn roof 6.4 m and a cupola to 8.6 m
    W1, W2, W3, RF, TR, HY, IN = "#a9754a", "#8d5d39", "#c09061", ("#9a5a42", "#a96750"), "#c99c6c", "#d9b458", "#5d4330"
    h = H()
    W = walls(h, "Wood_wall", "lumber", -6, 6, -4, 4, 0, 3.2, W1, t=.22)
    W["g"]["children"].append(grp("planks", [bx("seam", -.02, .02, -1, 4, -5, -3.97, W1, mirror=None), bx("seam_f", -.02, .02, -1, 4, 3.97, 5, W1)], at=[-5.6, 0, 0], repeat=lin(29, 1, 1, .4, 0, 0), mode="sub"))
    end = gambrel(h, 0, 0, 12, 4, 3.2, RF, ("Wood_wall", "lumber", W1), k1=(.66, 2.0), rise=1.1, seams=22, barge=TR)
    # front: four stalls with half doors and two small windows
    for i, x in enumerate((-4.3, -1.5, 1.6, 4.4)):
        cut(W, "f", x, .1, 1.5, 2.35, .6)
        name = f"door_{i+1}"
        h.put(f"Wood_{name}", "lumber", bx("half", x-.74, x+.74, .13, 1.35, 3.84, 3.94, W2), bx("cap", x-.74, x+.74, 1.25, 1.4, 3.86, 4.02, TR), bx("foot", x-.74, x+.74, .16, .34, 3.9, 3.99, TR),
              rod("z", (x-.65, .3, 3.95), (x+.65, 1.25, 3.95), .055, TR))
        h.parts[name] = part([f"Wood_{name}"], "hinge", [x-.74, 0, 3.9], [0, 1, 0])
        h.put("Wood_trim", "lumber", grp("case", [bx("o", x-.9, x+.9, 0, 2.6, 3.9, 4.08, TR), bx("i", x-.75, x+.75, -.2, 2.45, 3, 5, TR, mode="sub")]))
    for x in (-4, 0, 4): window(h, W, "b", x, 1.3, 1.1, 1.0, (2, 2), tc=TR)
    for z in (-2.2, 2.2): window(h, W, "r", z, 1.3, 1.1, 1.0, (2, 2), tc=TR)
    window(h, W, "r", 0, 1.3, 1.1, 1.0, (2, 2), tc=TR)
    # left end: double doors and the hay loft window
    cut(W, "l", 0, 0, 2.8, 2.8, .5)
    for s, name in ((-1, "gate_1"), (1, "gate_2")):
        a, b = sorted((s*.02, s*1.38))
        h.put(f"Wood_{name}", "lumber", bx("leaf", -5.98, -5.88, .03, 2.77, a, b, W2), bx("top", -6.06, -5.96, 2.57, 2.77, a, b, TR), bx("foot", -6.06, -5.96, .03, .23, a, b, TR), bx("mid", -6.065, -5.96, 1.3, 1.48, a, b, TR),
              bx("l", -6.055, -5.96, .03, 2.77, a, a+.16, TR), bx("r", -6.055, -5.96, .03, 2.77, b-.16, b, TR),
              *[rod("x", (-6.02, p, a+.1), (-6.02, q, b-.1), .06, TR) for p, q in ((.15, 1.35), (1.35, .15), (1.45, 2.65), (2.65, 1.45))])
        h.parts[name] = part([f"Wood_{name}"], "hinge", [-5.93, 0, s*1.38], [0, 1, 0])
    h.put("Wood_trim", "lumber", grp("case", [bx("o", -6.1, -5.9, 0, 2.98, -1.58, 1.58, TR), bx("i", -7, -5, -.2, 2.8, -1.4, 1.4, TR, mode="sub")]),
          grp("loft", [bx("o", -6.12, -5.95, 3.55, 4.75, -.65, .65, TR), bx("i", -7, -5, 3.7, 4.6, -.5, .5, TR, mode="sub")]))
    h.put("Wood_hole", "lumber", bx("dark", -6.04, -5.97, 3.68, 4.62, -.52, .52, IN))
    attic(h, 6.0, 3.7, 0, 90, .9, .9, TR)
    for x in (-6, 6):
        for z in (-4, 4): h.put("Wood_trim", "lumber", bx("corner", x-.12, x+.12, 0, 3.2, z-.12, z+.12, TR))
    # cupola
    h.put("Wood_cupola", "lumber", grp("cupola", [bx("o", -.7, .7, 6.0, 7.35, -.7, .7, W3), bx("v", -.45, .45, 6.6, 7.15, -1, 1, IN, mode="sub"), bx("w", -1, 1, 6.6, 7.15, -.45, .45, IN, mode="sub")]),
          bx("core", -.55, .55, 6.4, 7.2, -.55, .55, IN), bx("sill", -.82, .82, 6.45, 6.6, -.82, .82, TR))
    hip(h, 0, 0, .7, .7, 7.35, .75, RF, n=3, mat="lumber", rl="Wood_roof", ov=.25)
    h.put("Iron", "iron", rod("spike", (0, 8.0, 0), (0, 8.7, 0), .07, "#4a4a4e"), ball("orb", [0, 8.45, 0], .24, "#4a4a4e"))
    for x, z, a in ((-4.6, 4.7, 8), (2.9, 4.6, -12), (5.3, 4.55, 4)):
        h.put("Straw", "straw", grp("bale", [bx("bale", -.55, .55, 0, .55, -.33, .33, HY, round=.18), bx("twine", -.33, -.29, -.1, .7, -.6, .6, HY, mode="sub"), bx("twine2", .29, .33, -.1, .7, -.6, .6, HY, mode="sub")], at=[x, 0, z], rotate=[0, a, 0]))
    return h.done("Horse stable 12 m: timber boards, four stall half doors, big end doors, barn roof with cupola, hay bales; stalls empty", setting=["farm"])


@piece("cow_shed")
def cow_shed():
    # open cow shed 9 x 6 m, roof of corrugated sheet, ridge 4.4 m
    W1, W2, W3, M1, M2, RU, HY = "#96683f", "#7f5634", "#ac7d50", "#a4abb0", "#8f969c", "#a58a78", "#d3b262"
    h = H()
    h.put("Straw", "straw", bx("floor", -4.7, 4.7, 0, .1, -3.2, 3.2, HY, round=.25))
    for x in (-4.3, -1.45, 1.45, 4.3):
        for z in (-2.7, 2.7):
            h.put("Wood_post", "lumber", bx("post", x-.12, x+.12, 0, 2.95, z-.12, z+.12, W1))
            h.put("Wood_post", "lumber", *[rod("brace", (x, 2.2, z), (x+s*.7, 2.88, z), .07, W2) for s in (1, -1) if abs(x+s*.7) < 4.4])
        h.put("Wood_post", "lumber", rod("tie", (x, 2.9, -2.75), (x, 2.9, 2.75), .1, W2), bx("king", x-.08, x+.08, 2.9, 4.25, -.08, .08, W2),
              *[rod("strut", (x, 2.95, s*1.5), (x, 3.7, 0), .065, W2) for s in (1, -1)])
    for z in (-2.7, 2.7): h.put("Wood_post", "lumber", rod("plate", (-4.7, 2.93, z), (4.7, 2.93, z), .11, W2))
    kids = []
    for s in (1, -1):
        kids.append(slab("sheet", (0, 4.4), (s*3.35, 2.85), .1, -4.9, 4.9, M1))
        for i in range(29):
            x = -4.8+i*.343
            kids.append(rod("rib", (0, 4.52, x), (s*3.35, 2.97, x), .055, (M2, M1, M2, RU, M2, M1, M2)[i % 7]))
    kids.append(rod("ridge", (0, 4.52, -4.95), (0, 4.52, 4.95), .13, M2))
    h.put("Metal_roof", "steel", turned("roof", kids, 0, 0, 0, 90))
    h.put("Wood_post", "lumber", rod("ridge_beam", (-4.6, 4.28, 0), (4.6, 4.28, 0), .1, W2))
    fence(h, (-4.3, -2.7), (4.3, -2.7), W3, hh=1.15, n=6, rails=(.45, .95))
    for x in (-4.3, 4.3): fence(h, (x, -2.7), (x, 2.7), W3, hh=1.15, n=3, rails=(.45, .95))
    fence(h, (-1.45, -2.7), (-1.45, .9), W3, hh=1.15, n=2, rails=(.45, .95))
    fence(h, (-4.3, 2.7), (-1.45, 2.7), W3, hh=1.15, n=2, rails=(.45, .95))
    for x in (.0, 2.9):
        h.put("Metal_trough", "steel", grp("trough", [rod("tub", (-1.15, .5, 0), (1.15, .5, 0), .32, M1), bx("top", -1.3, 1.3, .55, 1.2, -.5, .5, M1, mode="sub"),
                                               rod("in", (-1.05, .55, 0), (1.05, .55, 0), .24, M2, mode="sub")], at=[x, 0, 3.1]))
        h.put("Metal_trough", "steel", *[rod("rim", (x-1.15, .55, 3.1+d), (x+1.15, .55, 3.1+d), .05, M2) for d in (-.29, .29)])
        h.put("Wood_post", "lumber", *[bx("stand", x+d-.09, x+d+.09, 0, .3, 2.75, 3.4, W2) for d in (-.85, .85)])
        h.put("Wood_fence", "lumber", rod("feed_rail", (x-1.45, 1.05, 2.7), (x+1.45, 1.05, 2.7), .07, W3))
    return h.done("Cow shed 9 x 6 m: open timber frame with braces, corrugated metal roof, rail pens and feed troughs on straw", setting=["farm"])


@piece("rabbit_hutch")
def rabbit_hutch():
    # rabbit hutch 1.3 m wide, 1.05 m high, with ramp
    W1, W2, W3, WR, HY, IN = "#b98150", "#9c693e", "#c79461", "#8f9498", "#dcc27a", "#8a6040"
    h = H()
    for x in (-.6, .6):
        for z in (-.26, .26): h.put("Wood_leg", "lumber", bx("leg", x-.033, x+.033, 0, .92 if z > 0 else .9, z-.033, z+.033, W2))
        h.put("Wood_leg", "lumber", bx("stretch", x-.022, x+.022, .14, .19, -.26, .26, W2))
    h.put("Wood", "lumber", grp("cabinet", [bx("box", -.62, .62, .34, .9, -.28, .27, W1), bx("in", -.59, .59, .385, .87, -.25, .4, IN, mode="sub"),
                                          grp("cuts", [bx("seam", .612, .66, 0, 2, -.005, .005, W1), bx("seam_l", -.66, -.612, 0, 2, -.005, .005, W1)], at=[0, 0, -.17], repeat=lin(1, 1, 4, 0, 0, .11), mode="sub"),
                                          grp("back", [bx("seam", -.005, .005, 0, 2, -.33, -.272, W1)], at=[-.5, 0, 0], repeat=lin(9, 1, 1, .125, 0, 0), mode="sub")]))
    h.put("Wood", "lumber", bx("mid", -.03, .03, .36, .89, .2, .28, W2), bx("lip", -.63, .63, .34, .39, .25, .29, W2), bx("head", -.63, .63, .855, .9, .25, .288, W2))
    h.put("Wood_roof", "lumber", box("roof", [0, .945, .01], [1.44, .05, .72], W3, rotate=[4, 0, 0]), *[box("lath", [x, .975, .01], [.022, .02, .725], W2, rotate=[4, 0, 0]) for x in (-.48, -.24, 0, .24, .48)])
    h.put("Straw", "straw", bx("bed_l", -.59, -.03, .38, .43, -.24, .2, HY, round=.6), bx("bed_r", .03, .59, .38, .42, -.24, .2, HY, round=.6))
    for s, name in ((-1, "door_1"), (1, "door_2")):
        a, b = sorted((s*.035, s*.585))
        h.put(f"Wood_{name}", "lumber", grp("frame", [bx("o", a, b, .395, .85, .262, .3, W3), bx("i", a+.055, b-.055, .45, .795, .2, .4, W3, mode="sub")]))
        h.put(f"Steel_{name}", "steel", *mesh(a+.045, b-.045, .44, .805, .1, lambda u, v: (u, v, .28), .0075, WR), ball("latch", [s*.07, .62, .305], .03, "#c9ccd0"))
        h.parts[name] = part([f"Wood_{name}", f"Steel_{name}"], "hinge", [s*.585, .6, .28], [0, 1, 0])
    p, q = (.34, .37, .3), (.34, .02, .82)
    ang = math.degrees(math.atan2(p[1]-q[1], q[2]-p[2])); l = math.dist(p, q)
    h.put("Wood_ramp", "lumber", box("board", [.34, .2, .56], [.27, .032, l], W3, rotate=[round(ang, 2), 0, 0]))
    for i in range(1, 6):
        t = i/6
        h.put("Wood_ramp", "lumber", box("cleat", [.34, p[1]+(q[1]-p[1])*t+.026, p[2]+(q[2]-p[2])*t+.012], [.29, .024, .03], W2, rotate=[round(ang, 2), 0, 0]))
    return h.done("Rabbit hutch 1.4 m: boarded cabinet on legs, two netted doors, sloped roof and a cleated ramp, straw bed", setting=["farm"])


@piece("dog_kennel")
def dog_kennel():
    # kennel 1.2 m wide, 1.35 m high, with a netted run; 2.5 x 2 m in all
    W1, W2, RF, M, HY, IN = "#c38a50", "#a56f3e", ("#96603c", "#a56d45"), "#aab0b5", "#d8ba70", "#6e4a2e"
    h = H()
    X = -.6
    g = grp("house", [bx("box", X-.55, X+.55, 0, .85, -.95, .15, W1), bx("in", X-.49, X+.49, .07, .82, -.89, .09, IN, mode="sub"),
                      grp("way", arched(.23, 0, .5, .09, -.2, .4, IN), at=[X, 0, 0], mode="sub"),
                      *[bx("seam", X-1, X+1, y-.008, y+.008, .135, .3, W1, mode="sub") for y in (.2, .4, .6, .8)],
                      *[bx("seam_s", X+s*.535-.015, X+s*.535+.015, y-.008, y+.008, -1.2, .4, W1, mode="sub") for y in (.2, .4, .6) for s in (1, -1)]])
    h.put("Wood", "lumber", g)
    h.put("Wood", "lumber", quad("gable_f", [(X-.55, .84), (X+.55, .84), (X, 1.26)], .085, .15, W1), quad("gable_b", [(X-.55, .84), (X+.55, .84), (X, 1.26)], -.95, -.885, W1))
    h.put("Wood_trim", "lumber", grp("surround", [*arched(.29, 0, .5, .07, .13, .18, W2), *[dict(q, mode="sub") for q in arched(.23, 0, .5, -.2, 0, .4, W2)]], at=[X, 0, 0]),
          *[bx("corner", X+s*.55-.035, X+s*.55+.035, 0, .85, z-.035, z+.035, W2) for s in (1, -1) for z in (-.945, .145)])
    for s in (1, -1):
        for k in range(4):
            a, b = .73*k/4, .73*(k+1)/4
            line = lambda u: 1.34-u*.76
            h.put("Wood_roof", "lumber", slab("plank", (X+s*a, line(a)), (X+s*(b+.02), line(b+.02)+.008), .045, -1.04-.002*k, .27+.002*k, RF[k % 2]))
    h.put("Wood_roof", "lumber", rod("ridge", (X, 1.375, -1.05), (X, 1.375, .28), .04, W2))
    h.put("Wood_floor", "lumber", bx("base", -1.18, 1.25, 0, .06, .12, 1.05, W2), bx("base_r", -.08, 1.25, 0, .055, -.95, .15, W2))
    h.put("Straw", "straw", bx("straw", -1.05, 1.15, .045, .1, .25, .95, HY, round=.7), bx("straw_r", .02, 1.15, .045, .095, -.85, .3, HY, round=.7))
    def panel(layer, p, q, gate=False):
        l = math.dist(p, q); at = lambda u, v: (p[0]+(q[0]-p[0])*u/l, v, p[1]+(q[1]-p[1])*u/l)
        e = .06 if gate else 0
        h.put(layer, "steel", *[rod("upright", at(u, .03 if gate else 0), at(u, .73), .025, M, round_=.3) for u in (e, l-e)],
              rod("top", at(e, .71), at(l-e, .71), .022, M), rod("bottom", at(e, .1), at(l-e, .1), .02, M), *mesh(e, l-e, .1, .71, .25, at, .016, M))
    panel("Steel_fence", (-1.15, 1.02), (.0, 1.02)); panel("Steel_fence", (-1.15, 1.02), (-1.15, .15))
    panel("Steel_gate", (.0, 1.02), (1.22, 1.02), gate=True)
    panel("Steel_fence", (1.22, 1.02), (1.22, .05)); panel("Steel_fence", (1.22, .05), (1.22, -.92)); panel("Steel_fence", (1.22, -.92), (-.05, -.92))
    for x, z in ((-1.15, 1.02), (.0, 1.02), (1.22, 1.02), (1.22, .05), (1.22, -.92), (-.05, -.92), (-1.15, .15)):
        h.put("Steel_fence", "steel", cyl("post", [x, .39, z], .034, .78, M), ball("cap", [x, .79, z], .085, M))
    h.parts["gate"] = part(["Steel_gate"], "hinge", [.035, .4, 1.02], [0, 1, 0])
    return h.done("Dog kennel with run 2.5 m: plank house with arched door and pitched roof, netted steel fence with a gate, straw floor; empty", setting=["farm"])


@piece("goat_pen")
def goat_pen():
    # goat pen 4 x 3.6 m with a lean-to roof 2.3 m high over the back left
    W1, W2, W3, RF, HY = "#98683f", "#805534", "#ac7b4d", ("#a5744a", "#946540"), "#d6b766"
    h = H()
    h.put("Straw", "straw", bx("floor", -2.05, 2.05, 0, .08, -1.85, 1.85, HY, round=.4))
    for x, z, t in ((-1.95, -1.75, 2.3), (.2, -1.75, 2.3), (-1.95, .2, 1.98), (.2, .2, 1.98)):
        h.put("Wood_post", "lumber", bx("post", x-.08, x+.08, 0, t, z-.08, z+.08, W1))
        h.put("Wood_post", "lumber", rod("brace", (x, t-.5, z), (x+(.45 if x < 0 else -.45), t-.05, z), .045, W2))
    h.put("Wood_post", "lumber", rod("beam_b", (-2.1, 2.26, -1.75), (.35, 2.26, -1.75), .075, W2), rod("beam_f", (-2.1, 1.94, .2), (.35, 1.94, .2), .075, W2))
    ang = math.degrees(math.atan2(.32, 1.95))
    for i in range(9):
        x = -2.13+i*.3175
        h.put("Wood_roof", "lumber", box("plank", [x, 2.19, -.76], [.32, .07+.004*(i % 2), 2.5], RF[i % 2], rotate=[round(ang, 2), 0, 0]))
    for z, y in ((-1.7, 2.39), (-.0, 2.11)):
        h.put("Wood_roof", "lumber", box("batten", [-.86, y, z], [2.9, .05, .12], W2, rotate=[round(ang, 2), 0, 0]))
    for y in (.2, .46, .72, .98):
        h.put("Wood_fence", "lumber", bx("back", -1.95, .2, y, y+.17, -1.79, -1.73, W3), bx("side", -1.99, -1.93, y, y+.17, -1.75, .2, W3))
    for p, q in (((.2, -1.75), (1.95, -1.75)), ((1.95, -1.75), (1.95, 1.75)), ((1.95, 1.75), (-1.95, 1.75)), ((-1.95, 1.75), (-1.95, .2))):
        fence(h, p, q, W3, hh=.95, rails=(.27, .58, .89), r=.065)
    return h.done("Goat pen 4 m: rail and plank fence on straw with a lean-to plank roof on posts; empty", setting=["farm"])


@piece("farm_gate")
def farm_gate():
    # timber field gate 3.4 m between two posts, rail fence stubs, 1.45 m high
    W1, W2, W3, IR = "#b98a5c", "#a0744c", "#c69a6a", "#55545a"
    h = H()
    for s in (1, -1):
        h.put("Wood_post", "lumber", bx("post", s*1.83-.1, s*1.83+.1, 0, 1.45, -.1, .1, W2, round=.08), box("cap", [s*1.83, 1.47, 0], [.23, .08, .23], W2, round=.3),
              bx("end", s*2.65-.07, s*2.65+.07, 0, 1.18, -.07, .07, W2, round=.1))
        for y in (.3, .6, .9, 1.12):
            h.put("Wood_fence", "lumber", bx("rail", *sorted((s*1.9, s*2.84)), y-.05, y+.05, -.035, .035, W1, round=.1))
    g = [bx("rail", -1.68, 1.68, y-.055, y+.055, -.03, .03, W3, round=.12) for y in (.24, .5, .76, 1.02, 1.2)]
    g += [bx("stile_l", -1.7, -1.56, .15, 1.3, -.05, .05, W1, round=.1), bx("stile_r", 1.56, 1.7, .15, 1.27, -.05, .05, W1, round=.1), bx("mid", -.065, .065, .17, 1.36, -.055, .055, W1, round=.1)]
    g += [rod("brace_l", (-1.6, .24, .052), (-.03, 1.2, .052), .045, W1), rod("brace_r", (.03, 1.2, .052), (1.6, .24, .052), .045, W1)]
    h.put("Wood_gate", "lumber", *g)
    h.put("Iron_gate", "iron", *[bx("strap", -1.76, -1.3, y-.022, y+.022, .025, .06, IR) for y in (.3, 1.14)], rod("latch", (1.45, .95, .055), (1.77, .95, .055), .02, IR, round_=1),
          *[ball("bolt", [x, y, .062], .045, IR) for x, y in ((-1.63, .24), (-1.63, 1.2), (0, .76), (1.63, .24), (1.63, 1.2))])
    h.put("Iron", "iron", *[cyl("pin", [-1.73, y, .03], .03, .1, IR) for y in (.3, 1.14)], *[bx("plate", -1.76, -1.72, y-.04, y+.04, 0, .05, IR) for y in (.3, 1.14)])
    h.parts["gate"] = part(["Wood_gate", "Iron_gate"], "hinge", [-1.72, .7, .03], [0, 1, 0])
    return h.done("Farm gate 5.7 m: braced timber field gate on iron hinges between stout posts, rail fence at both sides", setting=["farm"])


@piece("hay_roll")
def hay_roll():
    # round bale 1.5 m across, 1.25 m long, lying on its side: spiral on both ends, three net bands
    C, C2, N = "#dcb75a", "#b8913c", "#efe4c0"
    R, Y = .75, .735
    kids = [cyl("roll", [0, Y, 0], R, 1.25, C, axis="x", round=.14), bx("ground", -1, 1, -1, 0, -1, 1, C, mode="sub")]
    for s in (1, -1):
        pts = []
        for i in range(61):
            a = math.radians(i*18*s); r = .05+.6*i/60
            pts.append((s*.625, Y+r*math.sin(a), r*math.cos(a)))
        kids.append(grp("spiral", [rod("turn", p, q, .024, C2, round_=1) for p, q in zip(pts, pts[1:])], mode="sub"))
    bands = [grp("band", [cyl("o", [x, Y, 0], R+.012, .09, N, axis="x"), cyl("i", [x, Y, 0], R-.04, .3, N, axis="x", mode="sub")]) for x in (-.33, 0, .33)]
    return "Hay roll 1.5 m: smooth round bale with a spiral on each end and three net bands", [layer("Straw", "straw", [grp("bale", kids)]), layer("Rope", "rope", bands)], {"setting": ["farm"]}


@piece("corn_stalk")
def corn_stalk():
    # maize plant 2.3 m: jointed stalk, long arching blades, two cobs in husks, tassel
    G, G2, GL, Y, TS, SO = "#7da23c", "#5f8a30", "#93b548", "#f0bd3a", "#d9bd6c", "#7b5a3c"
    stem = [spl("stem", [[0, .02, 0, .04], [.012, .9, 0, .032], [0, 1.95, 0, .02]], G)]
    stem += [ball("node", [.012*(1-abs(y-.9)), y, 0], [.088-.014*i, .05, .088-.014*i], G2) for i, y in enumerate((.3, .62, .94, 1.3, 1.62))]
    stem += [spl("root", [[0, .12, 0, .022], [.11*cs(a), .02, .11*sn(a), .016]], G2) for a in range(20, 360, 72)]
    leaves = []
    def leaf(y, az, l, up_, w, c):
        p = [(.0, y), (.20*l, y+.24*up_), (.45*l, y+.30*up_), (.68*l, y+.17*up_), (.86*l, y-.07*up_)]
        kids = []
        for i, (a, b) in enumerate(zip(p, p[1:])):
            ang = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])); d = math.dist(a, b)
            if i < 3: kids.append(box("blade", P((a[0]+b[0])/2, (a[1]+b[1])/2, 0), P(d+.035, .024, w*(.9, 1.45, 1.25)[i]), c, rotate=[0, 0, round(ang, 2)], round=.5))
            else: kids.append(grp("tip", [S("prism", "tip", [0, d*.42-.012, 0], P(w*1.2, d*.85+.02, .034), c, rotate=[0, 90, 0])], at=P(a[0], a[1], 0), rotate=[0, 0, round(ang-90, 2)]))
        kids.append(rod("midrib", (0, p[0][1], 0), (p[1][0], p[1][1]+.008, 0), .016, c, round_=1))
        leaves.append(grp("leaf", kids, rotate=[0, az, 0]))
    for y, az, l, u, w, c in ((.28, 10, .78, .8, .13, G2), (.42, 190, .82, .9, .14, G), (.66, 100, .85, 1.0, .14, GL), (.82, 285, .8, 1.0, .13, G), (1.05, 35, .82, 1.1, .14, G2),
                              (1.22, 215, .76, 1.05, .13, GL), (1.45, 130, .66, 1.0, .11, G), (1.62, 320, .58, .95, .1, GL), (1.8, 60, .45, .9, .08, G)):
        leaf(y, az, l, u, w, c)
    cobs, husks = [], []
    for y, az in ((.94, 155), (1.34, -10)):
        u, v = cs(az), -sn(az)
        def q(r, h_, r_=None): return [r*u, h_, r*v] + ([r_] if r_ is not None else [])
        cobs.append(spl("cob", [q(.075, y+.05, .045), q(.13, y+.2, .058), q(.17, y+.38, .022)], Y))
        husks.append(spl("husk", [q(.01, y-.02, .03), q(.075, y+.06, .055), q(.11, y+.15, .036)], GL, blend=.02))
        for d in (-1, 1):
            px, pz = -v*d*.05, u*d*.05
            husks.append(spl("wrap", [[.07*u+px*.4, y+.04, .07*v+pz*.4, .028], [.135*u+px, y+.19, .135*v+pz, .022], [.19*u+px*1.3, y+.34, .19*v+pz*1.3, .012]], G))
    tassel = [spl("spike", [[0, 1.9, 0, .018], [.01, 2.12, 0, .017], [0, 2.32, 0, .013]], TS)]
    tassel += [spl("branch", [[0, 1.95+.02*(a % 3), 0, .014], [.08*cs(a), 2.14, .08*sn(a), .013], [.17*cs(a), 2.22, .17*sn(a), .012]], TS) for a in range(0, 360, 60)]
    soil = [lathe("mound", [0, 0, 0], [[.19, 0], [.15, .035], [.06, .06]], SO)]
    return "Corn stalk 2.3 m: jointed stem, long arching leaves, two cobs in husks and a tassel", [
        layer("Leaf", "leaf", leaves+stem+husks), layer("Vegetable", "vegetable", cobs), layer("Straw_tassel", "straw", tassel), layer("Soil", "soil", soil)], {"setting": ["farm"]}


run(__file__)
