"""REDO21: spaceship, cave, leash, crayon, pacifier, sponge, hamburger, pancakes, cupcake, lollipop, spaghetti, macaroni.
Usage: python tools/designs/redo21.py type ...   (writes candidates/c02.json)"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad

FUN = {}
def design(path):
    def f(fn): FUN[path.split("/")[-1]] = (path, fn); return fn
    return f
def r5(v): return round(float(v), 5)
def P(*v): return [r5(q) for q in v]
def sn(a): return math.sin(math.radians(a))
def cs(a): return math.cos(math.radians(a))
def L(n, shapes, rough=.8, metal=0, **k): return {"name": n, "roughness": rough, "metallic": metal, **k, "shapes": shapes}
def bx(n, x0, x1, y0, y1, z0, z1, c, **k): return box(n, P((x0+x1)/2, (y0+y1)/2, (z0+z1)/2), P(x1-x0, y1-y0, z1-z0), c, **k)
def oval(n, a, s, c, **k): return S("sphere", n, P(*a), P(*s), c, **k)
def rod(n, a, b, r, c, rd=1, **k): return {"name": n, "brush": "cylinder", "from": P(*a), "to": P(*b), "radius": r5(r), "color": c, "round": rd, "blend": k.pop("blend", 0), **k}
def chain(n, pts, r, c, **k): return grp(n, [rod(f"{n}{i}", a, b, r, c) for i, (a, b) in enumerate(zip(pts, pts[1:]))], **k)
def spl(n, pts, c, **k): return {"name": n, "points": [P(*p) for p in pts], "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": k.pop("blend", 0), **k}
def lp(n, at, prof, c, **k): return lathe(n, P(*at), [P(*p) for p in prof], c, **k)
def lab(n, prof, c, **k):
    """Lathe given by absolute (radius, height) pairs."""
    q = [list(prof[0])]
    for r, y in prof[1:]: q.append([r, max(y, q[-1][1]+.00015)])
    prof = q; m = (prof[0][1]+prof[-1][1])/2; return lp(n, (0, m, 0), [(r, y-m) for r, y in prof], c, **k)
def up(x, f):
    if isinstance(x, list): return [up(q, f) for q in x]
    y = dict(x); m = lambda v: [round(q*f, 5) for q in v]
    for k in ("at", "from", "to"):
        if k in y: y[k] = m(y[k])
    if isinstance(y.get("size"), list): y["size"] = m(y["size"])
    for k in ("radius", "blend"):
        if k in y: y[k] = round(y[k]*f, 5)
    for k in ("points", "profile"):
        if k in y and isinstance(y[k], list): y[k] = [m(p) for p in y[k]]
    if "repeat" in y:
        r = dict(y["repeat"])
        if "steps" in r: r["steps"] = m(r["steps"])
        if "radius" in r: r["radius"] = round(r["radius"]*f, 5)
        y["repeat"] = r
    if "children" in y: y["children"] = up(y["children"], f)
    return y
def fine(n, shapes, f=5, **k): return grp(n, up(shapes, f), size=r5(1/f), **k)
def catmull(pts, m=8):
    q = [pts[0], *pts, pts[-1]]; out = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        for i in range(m):
            t = i/m
            out.append(tuple(.5*(2*b[j]+(c[j]-a[j])*t+(2*a[j]-5*b[j]+4*c[j]-d[j])*t*t+(3*b[j]-a[j]-3*c[j]+d[j])*t**3) for j in range(len(b))))
    out.append(pts[-1]); return out
def norm(v):
    l = math.sqrt(sum(q*q for q in v)) or 1; return [q/l for q in v]
def cross(a, b): return [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]
def euler_y(n, spin=0):
    """Rotation that turns local +Y onto direction n, then spins about it."""
    y = norm(n); h = [1, 0, 0] if abs(y[0]) < .9 else [0, 0, 1]
    z = norm(cross(h, y)); x = cross(y, z)
    x, z = [cs(spin)*x[i]+sn(spin)*z[i] for i in range(3)], [-sn(spin)*x[i]+cs(spin)*z[i] for i in range(3)]
    M = [[x[i], y[i], z[i]] for i in range(3)]
    return P(math.degrees(math.atan2(M[2][1], M[2][2])), math.degrees(-math.asin(max(-1, min(1, M[2][0])))), math.degrees(math.atan2(M[1][0], M[0][0])))
def torus(n, at, R, t, c, rot=(0, 0, 0)):
    """Ring round its local Y."""
    prof = [P(R-t*.4, -t), P(R+t*.55, -t*.83), P(R+t, 0), P(R+t*.55, t*.83), P(R-t*.4, t)]
    return grp(n, [lathe("out", [0, 0, 0], prof, c), cyl("in", [0, 0, 0], r5(R-t*.75), r5(4*t), c, mode="sub", round=0)], at=P(*at), rotate=list(rot))


# ====================================================================== SPACESHIP
@design("vehicles/props/vehicles/spaceship")
def spaceship():
    W, W2, RD, RD2, DK, STL, DST, Y = "#e9edf2", "#b9c2cc", "#d8342c", "#a82620", "#343a43", "#9aa3ad", "#5b636d", "#f5c518"
    AY = 1.12
    def prof_body(n, pts, c, **k): return lp(n, (0, AY, 0), pts, c, rotate=[90, 0, 0], **k)   # heights run along +z
    body = [prof_body("hull", [(.36, -1.75), (.47, -1.5), (.55, -1.05), (.6, -.3), (.585, .4), (.5, 1.05), (.36, 1.65), (.2, 2.05), (.1, 2.22), (0, 2.3)], W)]
    # wings: swept stubby plates, filleted into the hull
    def wing():
        k = [bx("plate", .2, 1.75, -.065, .065, -1.45, .65, W, round=.9),
             box("lead", [1.3, 0, .75], [2.6, .6, .9], W, rotate=[0, 30, 0], mode="sub"),
             box("trail", [1.3, 0, -1.8], [2.6, .6, .8], W, rotate=[0, 8, 0], mode="sub"),
             box("thin_top", [1.3, .24, -.4], [2.4, .36, 3.2], W, rotate=[0, 0, -2.2], mode="sub"),
             box("flap", [1.05, 0, -1.2], [.8, .4, .34], W2, mode="seam", blend=.014, rotate=[0, 8, 0])]
        return grp("wing", k, at=[0, AY-.2, 0], rotate=[0, 0, 4], blend=.09)
    body.append(grp("wings", [wing()], mirror="x", blend=.09))
    body += [box("seam_nose", [0, AY, 2.2], [3, 1.6, .7], W2, mode="seam", blend=.016),
             box("seam_mid", [0, AY+.3, -.45], [1.5, 1.8, .9], W2, mode="seam", blend=.016),
             box("seam_aft", [0, AY, -1.45], [1.4, 1.6, .36], W2, mode="seam", blend=.016),
             box("spine_line", [0, AY+.55, -.7], [.3, .5, 1.45], W2, mode="seam", blend=.014),
             # hatch on the left and right flank
             box("hatch", [.62, AY+.02, -.3], [.5, .52, .46], DST, mode="seam", blend=.02, round=.25, mirror="x"),
             cyl("port_hole", [.55, AY+.05, .3], .15, .2, DK, axis="x", mode="sub", mirror="x"),
             # cockpit well
             oval("well", (0, AY+.55, .7), (.66, .72, 1.25), DK, mode="sub")]
    body += [torus("port_rim", (.57, AY+.05, .3), .16, .035, STL, rot=(0, 0, 90)), torus("port_rim2", (-.57, AY+.05, .3), .16, .035, STL, rot=(0, 0, 90)),
             bx("hatch_handle", .575, .635, AY-.02, AY+.04, -.44, -.3, DK, round=.4, mirror="x")]
    # nose cap and bands stand proud so their borders are real steps
    body.append(grp("nose_cap", [prof_body("cap", [(.213, 2.02), (.112, 2.23), (.05, 2.3), (0, 2.34)], RD), bx("clip", -.6, .6, .4, 1.9, 2.03, 2.6, RD, mode="intersect")]))
    for nm, z0, z1, c in (("band_front", 1.28, 1.4, RD), ("band_aft", -1.36, -1.14, RD)):
        body.append(grp(nm, [prof_body("o", [(.378, -1.73), (.486, -1.5), (.564, -1.05), (.613, -.3), (.598, .4), (.513, 1.05), (.373, 1.65), (.21, 2.05)], c),
                             bx("clip", -.8, .8, .3, 2.0, z0, z1, c, mode="intersect")]))
    # tail fin and wingtip pods
    fin = [bx("plate", -.06, .06, AY+.35, 2.55, -1.95, -.55, RD, round=.9),
           box("lead", [0, 2.35, -.45], [.5, 2.2, .8], RD, rotate=[-38, 0, 0], mode="sub"),
           box("trail", [0, 1.8, -2.25], [.5, 2.2, .5], RD, rotate=[-9, 0, 0], mode="sub"),
           box("rudder", [0, 2.0, -1.9], [.4, .8, .34], RD2, rotate=[-9, 0, 0], mode="seam", blend=.014)]
    body += [grp("fin", fin), rod("fin_cap", (0, 2.55, -1.86), (0, 2.55, -1.52), .055, W),
             grp("pods", [rod("pod", (1.72, AY-.09, -1.35), (1.72, AY-.09, -.5), .11, RD), rod("tip", (1.72, AY-.09, -.48), (1.72, AY-.09, -.22), .035, Y),
                          torus("ring", (1.72, AY-.09, -.6), .1, .025, W, rot=(90, 0, 0))], mirror="x"),
             bx("fuel_cap", -.1, .1, AY+.57, AY+.61, -.25, -.05, Y, round=.5),
             rod("antenna", (0, AY+.55, -.05), (0, AY+.82, -.22), .025, DK)]
    # engine bell with depth
    bell = [lp("bell", (0, AY, 0), [(.45, -2.34), (.4, -2.22), (.32, -2.02), (.27, -1.86), (.3, -1.7)], STL, rotate=[90, 0, 0]),
            lp("throat", (0, AY, 0), [(.39, -2.42), (.34, -2.22), (.25, -2.02), (.17, -1.86), (.1, -1.8)], DK, rotate=[90, 0, 0], mode="sub"),
            torus("lip", (0, AY, -2.33), .43, .035, DST, rot=(90, 0, 0)), torus("rib", (0, AY, -2.1), .35, .025, DST, rot=(90, 0, 0)),
            torus("collar", (0, AY, -1.77), .37, .06, DST, rot=(90, 0, 0)),
            rod("injector", (0, AY, -1.9), (0, AY, -1.72), .07, DST)]
    pipes = grp("pipes", [rod("pipe", (0, .34, -1.95), (0, .3, -1.7), .035, DST)], at=[0, AY, 0], repeat=rad(6, 0, "z"))
    # skids
    def leg(n, x, z, hy):
        return grp(n, [rod("strut", (x*.55, hy, z), (x, .12, z+.03), .055, STL), rod("brace", (x*.45, hy, z-.3), (x*.95, .24, z+.02), .032, DST),
                       rod("piston", (x*.83, .34, z+.02), (x, .1, z+.03), .08, DST),
                       bx("skid", x-.1, x+.1, 0, .09, z-.3, z+.36, DK, round=.45), cyl("ankle", P(x, .11, z+.03), .075, .2, STL, axis="x", round=.3)])
    steel = bell + [pipes, leg("leg_r", .72, -.85, .85), leg("leg_l", -.72, -.85, .85),
                    grp("front", [rod("strut", (0, .75, 1.15), (0, .12, 1.3), .055, STL), rod("brace", (0, .72, .85), (0, .3, 1.27), .032, DST),
                                  rod("piston", (0, .34, 1.25), (0, .1, 1.3), .08, DST), bx("skid", -.11, .11, 0, .09, 1.05, 1.65, DK, round=.45),
                                  cyl("ankle", [0, .11, 1.33], .075, .2, STL, axis="x", round=.3)]),
                    rod("stick", (0, AY+.22, .95), (0, AY+.52, .88), .028, STL), ball("knob", (0, AY+.55, .875), .1, RD),
                    bx("dash", -.24, .24, AY+.38, AY+.52, 1.08, 1.2, DK, round=.3)]
    seat = [bx("base", -.19, .19, AY+.18, AY+.34, .55, .91, "#7a4a2a", round=.35),
            box("back", [0, AY+.55, .51], [.36, .56, .13], "#7a4a2a", round=.4, rotate=[-12, 0, 0]),
            box("head", [0, AY+.73, .45], [.24, .13, .15], "#5e3820", round=.5, rotate=[-12, 0, 0]),
            grp("pleats", [box("p", [0, 0, 0], [.016, .4, .06], "#5e3820", mode="sub")], at=[0, AY+.53, .41], rotate=[-12, 0, 0], mode="sub", repeat=lin(3, 1, 1, .09, 0, 0))]
    seat = [seat[0], seat[1], seat[2]] + [box("stripe", [x, AY+.54, .575], [.035, .4, .03], "#5e3820", rotate=[-12, 0, 0]) for x in (-.09, 0, .09)]
    # canopy
    cy = AY+.5
    def cut_low(c): return bx("sill", -.6, .6, cy-.8, cy+.06, -.2, 1.7, c, mode="sub")
    glass = [oval("out", (0, cy, .7), (.72, .86, 1.34), "#8fd4f2"), oval("in", (0, cy, .7), (.66, .8, 1.28), "#8fd4f2", mode="sub"), cut_low("#8fd4f2")]
    frame = [grp("sill_ring", [oval("o", (0, cy, .7), (.82, .96, 1.46), W), oval("i", (0, cy, .7), (.62, .8, 1.22), W, mode="sub"),
                               bx("band", -.6, .6, cy-.24, cy+.1, -.3, 1.8, W, mode="intersect")]),
             grp("hoop", [oval("o", (0, cy, .7), (.75, .89, 1.37), W), oval("i", (0, cy, .7), (.64, .78, 1.2), W, mode="sub"),
                          bx("band", -.6, .6, cy+.04, cy+.7, .88, .95, W, mode="intersect")]),
             grp("rail", [oval("o", (0, cy, .7), (.75, .89, 1.37), W), oval("i", (0, cy, .7), (.64, .78, 1.2), W, mode="sub"),
                          bx("band", -.03, .03, cy+.04, cy+.7, -.2, .9, W, mode="intersect")])]
    layers = [L("Aluminium", body+frame, .35, .6), L("Steel", steel, .35, .8), L("Leather", seat, .7), L("Clear_glass", glass, .08, .1, transparency=.7)]
    tg = {"Aluminium": {"material": "aluminium", "finish": ["painted"], "hollow": True}, "Steel": {"material": "steel", "hollow": True},
          "Leather": {"material": "leather"}, "Clear_glass": {"material": "clear_glass"}}
    return "Retro rocket-plane: lathe hull with proud bands and panel seams, filleted swept wings with tip pods, swept tail fin, hollow engine bell, bubble cockpit over a seat and stick, three skids.", tg, layers, {}


# ====================================================================== CAVE
@design("everyday/props/nature/cave")
def cave():
    rnd = random.Random(7)
    TONES = ["#b5a997", "#a79d8f", "#bfb4a1", "#9a9185", "#ad9f8b"]
    DARK, DARKER = "#554d43", "#322d28"
    def rock(n, at, s, c=None, ry=None, cuts=5, deep=(.66, .88), **k):
        c = c or rnd.choice(TONES); sx, sy, sz = s; m = max(s)*2
        kids = [box("core", [0, 0, 0], P(sx*1.08, sy*1.08, sz*1.08), c, round=.1)]
        base = rnd.uniform(0, 360)
        for i in range(cuts):
            yy = 1-2*(i+.5)/cuts; rr = math.sqrt(1-yy*yy); a = base+i*137.5
            v = norm([rr*cs(a)+rnd.uniform(-.25, .25), yy+rnd.uniform(-.25, .25), rr*sn(a)+rnd.uniform(-.25, .25)])
            d = math.sqrt((v[0]*sx/2)**2+(v[1]*sy/2)**2+(v[2]*sz/2)**2)*rnd.uniform(*deep)*1.12
            kids.append(box(f"plane{i}", P(*[q*(d+m/2) for q in v]), P(m*1.6, m, m*1.6), c, rotate=euler_y(v, rnd.uniform(0, 90)), mode="sub"))
        return grp(n, kids, at=P(*at), rotate=P(0, ry if ry is not None else rnd.uniform(-25, 25), 0), **k)
    st = []
    # core mass behind and around the tunnel
    st += [rock("core_l", (-1.6, .9, -.5), (1.8, 2.4, 3.1), ry=4, deep=(.82, .98)), rock("core_r", (1.6, .85, -.45), (1.8, 2.3, 3.2), ry=-6, deep=(.82, .98)),
           rock("core_t", (0, 2.6, -.55), (3.0, 1.5, 3.0), ry=3, deep=(.82, .98)), rock("core_b", (0, 1.15, -1.8), (3.1, 2.7, 1.4), ry=-4, deep=(.82, .98))]
    # front arch: rocks leaning on each other round the mouth
    arch = [(-1.72, .52, .95, 1.15), (-1.7, 1.45, .9, .95), (-1.3, 2.3, .95, 1.12), (-.4, 2.78, 1.05, 1.05), (.6, 2.75, .95, 1.0), (1.42, 2.22, 1.0, 1.15), (1.72, 1.35, .9, .92), (1.72, .48, 1.0, 1.12)]
    for i, (x, y, z, s) in enumerate(arch):
        a = math.degrees(math.atan2(y-.8, x))-90
        st.append(grp(f"arch{i}", [rock("r", (0, 0, 0), (s*1.12, s*.95, s*1.15), ry=rnd.uniform(-20, 20))], at=P(x*1.12, y*1.04, z-.2), rotate=P(0, 0, a*.75+rnd.uniform(-10, 10))))
    for i, (x, y, z, s) in enumerate([(-2.05, 1.95, 1.0, .65), (1.95, 1.8, 1.1, .6), (-2.15, .95, 1.2, .7), (.12, 3.25, 1.05, .65), (2.18, .95, 1.15, .55), (-1.3, 2.85, 1.0, .6), (1.3, 2.85, 1.05, .6)]):
        st.append(rock(f"wedge{i}", (x, y, z), (s, s*1.15, s*.8), cuts=4))
    # outer shoulders, crown and back
    for i, (x, y, z, sx, sy, sz) in enumerate([(-2.18, .65, .05, 1.35, 1.6, 1.6), (2.22, .6, -.05, 1.3, 1.5, 1.6), (-2.05, 1.65, -.7, 1.5, 1.5, 1.7), (2.0, 1.75, -.65, 1.55, 1.55, 1.7),
                                                  (-.95, 3.05, -.15, 1.7, 1.15, 1.8), (.9, 2.95, -.8, 1.9, 1.3, 1.8), (-.1, 3.3, -.85, 1.5, 1.05, 1.5), (-1.25, .8, -1.98, 1.9, 1.9, 1.2),
                                                  (1.2, .75, -2.02, 2.0, 1.75, 1.2), (.05, 2.15, -2.0, 2.2, 1.6, 1.2), (-2.2, .4, -1.45, 1.1, 1.05, 1.25), (2.2, .45, -1.45, 1.15, 1.1, 1.3),
                                                  (1.35, 2.75, .25, 1.15, .95, 1.2), (-1.6, 2.65, .1, 1.1, 1.0, 1.2), (-2.25, 1.15, .75, .8, 1.0, .9), (2.28, 1.05, .7, .75, .95, .9)]):
        st.append(rock(f"mass{i}", (x, y, z), (sx, sy, sz)))
    st.append(rock("top_fill", (-1.0, 3.55, -.48), (.85, .7, .85), cuts=4, deep=(.8, .95)))
    # the tunnel: overlapping rough cutters, narrower and darker to the back
    for i, (z, w, h, x, c) in enumerate([(2.1, 2.95, 2.55, 0, "#7a7065"), (1.35, 2.8, 2.5, .05, "#6a6157"), (.65, 2.35, 2.3, -.08, DARK), (0, 1.8, 1.95, .1, "#443d35"), (-.6, 1.4, 1.65, -.05, DARKER), (-1.0, 1.0, 1.3, .05, "#24201d")]):
        st.append(rock(f"hole{i}", (x, h*.36, z), (w, h*1.34, 1.15), c, ry=rnd.uniform(-8, 8), cuts=6, deep=(.82, .98), mode="sub"))
    st.append(box("flat_base", [0, -1, 0], [12, 2, 12], DARK, mode="sub"))
    # ribs of rock standing out of the tunnel walls
    for i, (x, y, z, s) in enumerate([(-1.3, .35, .7, .55), (1.25, .5, .3, .55), (-.95, 1.25, .25, .45), (1.15, 1.4, .6, .45), (-.82, .3, -.35, .45), (.7, .25, -.6, .4), (-1.2, 1.55, .55, .4), (.55, 1.8, .2, .4)]):
        st.append(rock(f"rib{i}", (x, y, z), (s*.8, s, s), "#8b8174" if z > .5 else "#5c544a"))
    # stone teeth
    def tooth(n, at, r, ln, c, down=True):
        s = -1 if down else 1
        pts = [(0, s*ln), (r*.2, s*ln*.8), (r*.45, s*ln*.5), (r*.7, s*ln*.2), (r, 0), (r*.75, -s*.22)]
        pts = sorted(pts, key=lambda q: q[1])
        return lp(n, at, pts, c)
    # the mouth: a ring of rocks wedged against each other, the teeth hang from it
    for i, a in enumerate((0, 20, 42, 66, 90, 113, 137, 160, 180)):
        sz_ = .62+.09*((i*7) % 3)
        x, y = 1.7*cs(a), .72+1.94*sn(a)
        st.append(grp(f"lip{i}", [rock("r", (0, 0, 0), (sz_*1.05, sz_*.95, .9), "#aa9f8f" if i % 2 else "#9b9183", ry=rnd.uniform(-8, 8), deep=(.8, 1.0), cuts=5)], at=P(x, max(y, .4), 1.38+.07*(i % 2)), rotate=P(0, 0, a-90+rnd.uniform(-7, 7))))
    def ceil(x): return .72+1.6*math.sqrt(max(0, 1-(x/1.4)**2))
    for i, (x, z, r, ln) in enumerate([(-.78, 1.45, .15, .55), (-.38, 1.5, .13, .84), (.02, 1.44, .1, .34), (.4, 1.5, .14, .64), (.8, 1.42, .11, .44), (-.15, 1.3, .1, .45), (.62, 1.25, .08, .26)]):
        st.append(tooth(f"tooth{i}", (x, ceil(x)+.1, z), r, ln, "#c0b5a3"))
    for i, (x, y, z, r, ln) in enumerate([(-.45, 1.95, .35, .11, .42), (.38, 1.95, .1, .1, .55)]):
        st.append(rock(f"knob{i}", (x, y+.22, z), (.6, .5, .6), "#6a6157"))
        st.append(tooth(f"deep{i}", (x, y+.05, z), r, ln, "#8d8374"))
    for i, (x, z, r, ln) in enumerate([(-.82, 1.45, .17, .5), (.85, .95, .13, .34), (-.55, .4, .1, .26)]):
        st.append(tooth(f"stub{i}", (x, .08, z), r, ln, "#a0968a", down=False))
    # boulders outside
    for i, (x, y, z, s) in enumerate([(-2.05, .3, 1.45, .75), (-1.45, .2, 2.0, .48), (-2.55, .15, 1.0, .38), (2.1, .28, 1.4, .68), (1.5, .16, 1.95, .4), (2.6, .13, .9, .32), (-1.0, .09, 2.22, .22), (1.05, .07, 2.26, .18)]):
        st.append(rock(f"boulder{i}", (x, y, z), (s*1.15, s*.9, s), ry=rnd.uniform(0, 90), cuts=4))
    st.append(box("ground_clip", [0, -1, 0], [12, 2, 12], DARK, mode="sub"))
    SO, SO2 = "#8a7458", "#75614a"
    soil = [bx("slab", -1.25, 1.25, 0, .07, -1.25, 1.7, SO, round=.5), oval("apron", (-.25, .0, 1.8), (2.1, .15, 1.2), SO), oval("apron2", (.6, .0, 1.65), (1.6, .13, 1.5), SO, blend=.05), oval("apron3", (-.9, .0, 1.45), (1.2, .12, 1.0), SO, blend=.05), oval("apron4", (.1, .0, 2.3), (1.1, .1, .65), SO, blend=.05)]
    for i in range(7):
        z = rnd.uniform(-1.0, 2.2); x = rnd.uniform(-.9, .9)
        soil.append(oval(f"hump{i}", (x, .045, z), (rnd.uniform(.3, .7), rnd.uniform(.07, .13), rnd.uniform(.25, .6)), rnd.choice((SO, SO, SO2)), blend=.05))
    for i in range(6):
        z = rnd.uniform(-.6, 2.25); x = rnd.uniform(-.9, .9)
        soil.append(box(f"pebble{i}", P(x, .09, z), P(rnd.uniform(.07, .16), .07, rnd.uniform(.06, .14)), "#8f877b", round=.3, rotate=P(rnd.uniform(-15, 15), rnd.uniform(0, 90), rnd.uniform(-15, 15))))
    for k_ in (st, soil): k_.append(box("extent", [0, 2.3, .08], [6.3, 4.6, 6.0], DARK, mode="intersect"))
    soil.append(box("flat", [0, -1, 0], [12, 2, 12], SO, mode="sub"))
    layers = [L("Stone", st, .95), L("Soil", soil, .95)]
    tg = {"Stone": {"material": "granite", "hollow": True}, "Soil": {"material": "soil"}}
    return "Cave of leaning faceted boulders round a walk-in arched tunnel that narrows and darkens, stone teeth of unlike length, stubs, boulders and an uneven earth floor.", tg, layers, {}


# ====================================================================== LEASH
@design("everyday/props/household/leash")
def leash():
    RD, RD2, ST, CH, CHD = "#d22c33", "#a71f27", "#f2d9c8", "#cfd5dc", "#8d959e"
    WD, T = .021, .0052
    def strap(n, pts, c=RD, edge=True):
        """Flat webbing through (x, z, y) points: overlapping flat boxes with a raised weave line each side."""
        q = catmull(pts, 10); out = [q[0]]
        for p in q[1:]:
            if math.dist(p, out[-1]) > .0135 or p == q[-1]: out.append(p)
        kids = []
        for i, (a, b) in enumerate(zip(out, out[1:])):
            dx, dz, dy = b[0]-a[0], b[1]-a[1], b[2]-a[2]; h = math.hypot(dx, dz); ln = math.hypot(h, dy)
            if ln < 1e-5: continue
            rot = P(-math.degrees(math.atan2(dy, h)), math.degrees(math.atan2(dx, dz)), 0); mid = P((a[0]+b[0])/2, (a[2]+b[2])/2, (a[1]+b[1])/2)
            kids.append(box(f"s{i}", mid, P(WD, T, ln+.0035), c, rotate=rot))
            if edge:
                for sd in (-1, 1):
                    kids.append(rod(f"e{sd}{i}", (a[0]+sd*dz/h*WD*.43, a[2]+T*.36, a[1]-sd*dx/h*WD*.43), (b[0]+sd*dz/h*WD*.43, b[2]+T*.36, b[1]-sd*dx/h*WD*.43), .0016, RD2))
        return grp(n, kids)
    y0, y1, y2 = T/2, T*1.3, T*2.15
    def circ(cx, cz, R, a, y): return (cx+R*cs(a), cz+R*sn(a), y)
    pts = [(.172, .082, y0), (.14, .091, y0), (.085, .098, y0)]
    specs = [(.004, -.004, .098), (-.012, -.014, .09), (.014, -.008, .103)]
    n = 0
    for turn in range(2):
        for k in range(8):
            a = 90+45*k; f = (turn*8+k)/16
            c = [specs[turn][j]*(1-k/8)+specs[turn+1][j]*(k/8) for j in range(3)]
            y = y0+(y2-y0)*min(1, max(0, (f-.3)/.5))
            pts.append(circ(c[0], c[1], c[2], a, y))
    pts += [(.008, .095, y2), (-.045, .092, y1+.002), (-.085, .088, y0), (-.112, .092, y0)]
    st = [strap("webbing", pts)]
    # hand loop: a teardrop from the fold, towards the front left
    loop = [(-.108, .091, y0), (-.133, .112, y0), (-.168, .143, y0), (-.205, .15, y0), (-.232, .128, y0), (-.232, .092, y0), (-.208, .066, y0), (-.17, .064, y0), (-.135, .08, y0), (-.104, .093, y0+T*.85)]
    st.append(strap("hand_loop", loop))
    def stitched(n, a, b, y):
        dx, dz = b[0]-a[0], b[1]-a[1]; ln = math.hypot(dx, dz); ang = math.degrees(math.atan2(dx, dz))
        k = [box("patch", [0, 0, 0], [WD*1.06, T*1.25, ln], RD, round=.12)]
        for sx in (-.0068, .0068):
            k += [box(f"st{sx}{j}", P(sx, T*.66, -ln/2+.005+j*.0064), [.0014, .0012, .0038], ST) for j in range(int((ln-.006)/.0064)+1)]
        k += [box("x1", [0, T*.66, 0], [.0014, .0012, .019], ST, rotate=[0, 45, 0]), box("x2", [0, T*.66, 0], [.0014, .0012, .019], ST, rotate=[0, -45, 0])]
        return grp(n, k, at=P((a[0]+b[0])/2, y, (a[1]+b[1])/2), rotate=P(0, ang, 0))
    st.append(stitched("stitch_hand", (-.13, .089), (-.096, .091), T*.85))
    st.append(stitched("stitch_clip", (.158, .086), (.126, .093), T*.75))
    # clip: ring in the strap, swivel, snap hook with a spring gate
    cl = []
    d = norm([.965, 0, -.26]); nx = [-d[2], 0, d[0]]
    def at(u, v, y=.0045): return (.172+d[0]*u+nx[0]*v, y, .082+d[2]*u+nx[2]*v)
    ring = [at(-.002, -.014), at(.014, -.012), at(.02, 0), at(.014, .012), at(-.002, .014), at(-.002, -.014)]
    cl.append(chain("strap_ring", ring, .0029, CH))
    cl += [rod("eye", at(.018, 0), at(.029, 0), .0052, CH), rod("collar", at(.029, 0), at(.034, 0), .0072, CHD, rd=.2), rod("neck", at(.033, 0), at(.044, 0), .0045, CH),
           rod("shank", at(.043, 0), at(.07, 0), .0064, CH), rod("barrel", at(.05, 0), at(.064, 0), .0078, CH, rd=.35)]
    hook = [at(.068, -.002)]
    for k in range(0, 11):
        a = -90+k*27
        hook.append(at(.092+.0165*sn(a), .0045-.0165*cs(a)))
    cl.append(chain("hook", hook, .0042, CH))
    cl += [rod("tip", hook[-1], at(.08, .017), .0036, CH), rod("gate", at(.068, .004), at(.085, .0175), .0027, CHD),
           rod("thumb", at(.063, .006), at(.062, .016), .0028, CHD), ball("thumb_knob", P(*at(.062, .017)), .0085, CHD)]
    fx = lambda s: [grp("centre", s, at=[.0, 0, -.033])]
    layers = [L("Leather", fx(st), .65), L("Steel", fx(cl), .3, .8)]
    tg = {"Leather": {"material": "leather"}, "Steel": {"material": "steel"}}
    return "Flat red leash lying in two overlapping coils with edge lines, a stitched hand loop, and a ring, swivel and snap hook with its spring gate.", tg, layers, {}


# ====================================================================== CRAYON
@design("everyday/props/household/crayon")
def crayon():
    WX, WX2, PA, PA2, BD = "#d4202c", "#c11a26", "#ee4e52", "#e44247", "#46151a"
    wax = [cyl("foot", [0, .004, 0], .0086, .008, WX, round=.25),
           cyl("body", [0, .05, 0], .0088, .094, WX, round=.04),
           lab("shoulder", [(.0088, .096), (.0083, .0978), (.0068, .0988)], WX),
           lab("cone", [(.0064, .0985), (.0058, .1005), (.0028, .1105), (.0023, .1122), (.0012, .1134), (0, .1137)], WX),
           box("worn", [.0035, .1145, .001], [.008, .003, .008], WX2, rotate=[0, 0, -24], mode="sub")]
    def tube(n, r, y0, y1, c, ri=.0086, **k): return grp(n, [cyl("o", [0, (y0+y1)/2, 0], r, y1-y0, c, round=k.pop("round", 0)), cyl("i", [0, (y0+y1)/2, 0], ri, y1-y0+.01, c, mode="sub")], **k)
    paper = [tube("wrap", .00945, .011, .085, PA),
             grp("overlap", [cyl("o", [0, .048, 0], .0099, .074, PA2), cyl("i", [0, .048, 0], .0090, .09, PA2, mode="sub"),
                             box("sector", [0, .048, .012], [.0085, .09, .014], PA2, mode="intersect", rotate=[0, 0, 0])]),
             *[tube(f"band{i}", .0102, y, y+.0022, BD, round=.3) for i, y in enumerate((.0155, .0205, .0735, .0785))]]
    layers = [L("Wax", wax, .55), L("Paper", paper, .85)]
    tg = {"Wax": {"material": "wax"}, "Paper": {"material": "paper"}}
    return "Fat red wax crayon standing on its flat end: paper wrapper with an overlapping flap and two dark bands at each end, shoulder, blunt cone tip worn on one side.", tg, layers, {}


# ====================================================================== PACIFIER
@design("everyday/props/household/pacifier")
def pacifier():
    BL, BL2, LB, YE, AM, AM2 = "#46aee6", "#2f8fc8", "#8fd3f4", "#ffc928", "#e6a85a", "#d8944a"
    CY = .0405
    R = .055
    outline = grp("outline", [cyl("lobe", [.0185, CY, 0], .0168, .08, BL, axis="z", mirror="x"), bx("mid", -.019, .019, CY-.0135, CY+.0135, -.04, .04, BL),
                              cyl("top_notch", [0, CY+.0255, 0], .0125, .1, BL, axis="z", mode="sub", blend=.002),
                              cyl("low_notch", [0, CY-.0265, 0], .0125, .1, BL, axis="z", mode="sub", blend=.002)], mode="intersect")
    shield = [cyl("o", [0, CY, -R+.002], R, .07, BL), cyl("i", [0, CY, -R+.002], R-.0038, .09, BL, mode="sub"),
              bx("front", -.06, .06, 0, .1, -.022, .02, BL, mode="intersect"), outline,
              cyl("hole", [.0215, CY, 0], .0056, .06, BL2, axis="z", mode="sub", mirror="x")]
    pl = [grp("shield", shield),
          torus("hole_rim", (.0215, CY, -.0022), .0062, .0012, LB, rot=(90, 0, 0)), torus("hole_rim2", (-.0215, CY, -.0022), .0062, .0012, LB, rot=(90, 0, 0)),
          cyl("seat", [0, CY, .0045], .0132, .006, YE, axis="z", round=.35),
          cyl("button", [0, CY, .009], .0102, .0075, LB, axis="z", round=.55),
          cyl("dimple", [0, CY, .0142], .0042, .004, BL2, axis="z", mode="sub", round=.5),
          bx("lug", .0062, .0102, CY-.0125, CY-.006, .004, .0115, LB, round=.4, mirror="x")]
    rubber = [cyl("flange", [0, CY, -.0035], .0125, .005, AM2, axis="z", round=.6),
              lp("teat", (0, CY, 0), [(0, -.0365), (.0065, -.0355), (.0107, -.0305), (.0108, -.0255), (.008, -.0195), (.0056, -.0145), (.0058, -.0095), (.0085, -.005), (.011, -.002)], AM, rotate=[90, 0, 0])]
    # ring hanging from the two lugs
    RR, ty = .0172, CY-.0095
    ring = [grp("swing", [torus("ring", (0, -RR, 0), RR, .0031, YE, rot=(90, 0, 0)),
                          rod("axle", (-.0095, -.0008, 0), (.0095, -.0008, 0), .0027, YE)], at=[0, ty, .0085], rotate=[-9, 0, 0])]
    layers = [L("Plastic", pl, .3), L("Plastic_ring", ring, .3), L("Rubber", rubber, .5)]
    tg = {"Plastic": {"material": "plastic"}, "Plastic_ring": {"material": "plastic"}, "Rubber": {"material": "rubber", "hollow": True}}
    parts = {"parts": {"ring": {"layers": ["Plastic_ring"], "joint": "hinge", "pivot": [0, r5(ty), .0085], "axis": [1, 0, 0]}}}
    return "Pacifier: bowed butterfly shield with rimmed air holes, stepped button, hollow bulb teat behind, ring hanging on its axle between two lugs.", tg, layers, parts


# ====================================================================== SPONGE
@design("everyday/props/household/sponge")
def sponge():
    rnd = random.Random(11)
    YE, YD, GR, GR2, GR3 = "#ffd63e", "#d8a51c", "#2f8b4c", "#3b9d5a", "#236e3b"
    X, Z, H = .0625, .041, .033
    foam = [bx("block", -X, X, 0, H, -Z, Z, YE, round=.16),
            oval("waist_f", (0, H*.5, Z+.0235), (.11, .1, .05), YE, mode="sub", blend=.006),
            oval("waist_b", (0, H*.5, -Z-.0235), (.11, .1, .05), YE, mode="sub", blend=.006)]
    def pores(face, count):
        out = []
        placed = []
        tries = 0
        while len(placed) < count and tries < 6000:
            tries += 1
            r = rnd.choice((.0011, .0013, .0015, .0018, .0022, .0028, .0038 if rnd.random() < .5 else .0014))
            if face in ("f", "b"): u, v = rnd.uniform(-X+.006, X-.006), rnd.uniform(.004, H-.003); W = lambda d: (u, v, (Z-d)*(1 if face == "f" else -1))
            elif face in ("l", "r"): u, v = rnd.uniform(-Z+.006, Z-.006), rnd.uniform(.004, H-.003); W = lambda d: ((X-d)*(1 if face == "r" else -1), v, u)
            else: u, v = rnd.uniform(-X+.006, X-.006), rnd.uniform(-Z+.006, Z-.006); W = lambda d: (u, d, v)
            if any(math.hypot(u-a, v-b) < (r+rr)*.95 for a, b, rr in placed): continue
            placed.append((u, v, r))
            dent = 0.0
            if face in ("f", "b"):
                dent = max(0, .0015*(1-(u/.055)**2))
            p = W(dent + rnd.uniform(-.0004, .0006))
            s = [r*rnd.uniform(1.7, 2.6), r*rnd.uniform(1.4, 2.3), r*rnd.uniform(1.5, 2.5)]
            out.append(oval(f"p{face}{len(placed)}", p, s, YD, mode="sub", blend=.0006, rotate=P(rnd.uniform(-60, 60), rnd.uniform(-60, 60), rnd.uniform(-60, 60))))
            if r > .0017 and rnd.random() < .5:
                q = [p[i]+rnd.uniform(-r, r)*.9 for i in range(3)]
                out.append(oval(f"q{face}{len(placed)}", q, [r*1.3, r*1.1, r*1.4], YD, mode="sub", blend=.0008, rotate=P(rnd.uniform(-60, 60), 0, rnd.uniform(-60, 60))))
        return out
    for face, n in (("f", 36), ("b", 32), ("l", 18), ("r", 18), ("d", 10)): foam += pores(face, n)
    y0, y1 = H-.0004, H+.0115
    pad = [bx("pad", -X-.0006, X+.0006, y0+.0006, y1, -Z-.0006, Z+.0006, GR, round=.14)]
    def grain(n, x, y, z):
        return box(n, P(x, y, z), P(rnd.uniform(.0038, .0062), rnd.uniform(.0016, .0025), rnd.uniform(.0034, .0054)), rnd.choice((GR, GR, GR2)), round=1,
                   rotate=P(rnd.uniform(-22, 22), rnd.uniform(0, 180), rnd.uniform(-22, 22)), blend=.0005)
    nx, nz = 14, 9
    for i in range(nx):
        for j in range(nz):
            x = -X+.004+(2*X-.008)*i/(nx-1)+rnd.uniform(-.0022, .0022); z = -Z+.004+(2*Z-.008)*j/(nz-1)+rnd.uniform(-.0022, .0022)
            pad.append(grain(f"g{i}_{j}", x, y1-rnd.uniform(0, .0006), z))
    for i in range(17):
        x = -X+.006+(2*X-.012)*i/16
        pad += [grain(f"ef{i}", x+rnd.uniform(-.001, .001), rnd.uniform(H+.003, H+.009), Z), grain(f"eb{i}", x, rnd.uniform(H+.003, H+.009), -Z)]
    for i in range(10):
        z = -Z+.006+(2*Z-.012)*i/9
        pad += [grain(f"el{i}", -X, rnd.uniform(H+.003, H+.009), z), grain(f"er{i}", X, rnd.uniform(H+.003, H+.009), z)]
    layers = [L("Foam", foam, .9), L("Felt", pad, .95)]
    tg = {"Foam": {"material": "foam"}, "Felt": {"material": "felt"}}
    return "Kitchen sponge: soft yellow block with a gentle waist and irregular pores of unlike size and depth, a grainy green scouring pad glued on top.", tg, layers, {}


# ====================================================================== HAMBURGER
@design("food/props/food/hamburger")
def hamburger():
    rnd = random.Random(5)
    BU, BU2, CRUMB, SEED, MT, MT2, CH, LG, LG2, TM, TM2 = "#d68a2e", "#c87820", "#efc677", "#fbe9b4", "#6b3218", "#4e220e", "#ffbc1e", "#67b82e", "#85cf42", "#e0372b", "#f1705a"
    bread = [lab("heel", [(0, 0), (.035, .0006), (.049, .004), (.053, .011), (.052, .018), (.047, .022), (.03, .0232), (0, .0234)], BU),
             lab("heel_cut", [(.0475, .0175), (.0495, .021), (.042, .0238), (0, .0242)], CRUMB),
             lab("crown", [(0, .0555), (.045, .056), (.0545, .0595), (.0555, .065), (.052, .074), (.042, .0835), (.029, .0893), (.014, .0922), (0, .0928)], BU),
             lab("crown_cut", [(.046, .0545), (.049, .0562), (.044, .058)], CRUMB)]
    prof = [(.0555, .065), (.052, .074), (.042, .0835), (.029, .0893), (.014, .0922), (0, .0928)]
    path = catmull(prof, 8)
    nseed = 0; used = []
    while nseed < 52 and len(used) < 52:
        for _ in range(400):
            i = rnd.randrange(2, len(path)-1); a = rnd.uniform(0, 360); r, y = path[i]
            p = (r*cs(a), y, r*sn(a))
            if all(math.dist(p, q) > .0088 for q in used): break
        else: break
        r2, y2 = path[i+1]; r1, y1 = path[i-1]
        nr, ny = (y2-y1), -(r2-r1); l = math.hypot(nr, ny) or 1; nr, ny = nr/l, ny/l
        normal = (nr*cs(a), ny, nr*sn(a))
        used.append(p); nseed += 1
        bread.append(oval(f"seed{nseed}", [p[j]+normal[j]*.0002 for j in range(3)], (.0046, .0017, .0026), SEED, rotate=euler_y(normal, rnd.uniform(0, 180))))
    def lettuce(n, y, seed, waves, c1, c2, r_out):
        k = [cyl("leaf_core", [0, y, 0], .044, .0036, c1, round=.6)]
        N = 52
        for i in range(N):
            a = 360*i/N
            w = math.sin(math.radians(a*waves+seed*37)); w2 = math.sin(math.radians(a*(waves*2+3)+seed*91))
            ro = r_out+.0035*math.sin(math.radians(a*5+seed*50))+.0018*w2
            yo = y+.0038*w+.0008*w2
            mid = (.048*cs(a), y+.0018*w, .048*sn(a))
            k.append(rod(f"a{i}", (.037*cs(a), y, .037*sn(a)), mid, .0034, c1, blend=.005))
            k.append(rod(f"b{i}", mid, (ro*cs(a+w2), yo, ro*sn(a+w2)), .0029, c1 if i % 13 > 2 else c2, blend=.0045))
        return grp(n, k)
    let = [lettuce("leaf_low", .0262, 1, 11, LG, LG2, .0595), lettuce("leaf_high", .0535, 4, 9, LG2, LG, .0585)]
    meat = [cyl("patty", [0, .035, 0], .0522, .0148, MT, round=.6)]
    for i in range(36):
        a = 360*i/36+rnd.uniform(-2, 2); r = .0505+rnd.uniform(-.0015, .002)
        meat.append(ball(f"crust{i}", P(r*cs(a), .035+rnd.uniform(-.0045, .0045), r*sn(a)), r5(rnd.uniform(.0058, .0088)), rnd.choice((MT, MT, MT2)), blend=.0012))
    for i in range(20):
        a = rnd.uniform(0, 360); r = .0525+rnd.uniform(0, .003)
        meat.append(ball(f"pit{i}", P(r*cs(a), .035+rnd.uniform(-.006, .006), r*sn(a)), r5(rnd.uniform(.0032, .0048)), MT2, mode="sub", blend=.0008))
    def flap(i, a):
        droop = grp("droop", [box("sheet", [0, 0, 0], [.028, .0031, .028], CH, rotate=[0, 45, 0], round=.2),
                              box("half", [.02, 0, 0], [.04, .02, .06], CH, mode="intersect")], at=[.0505, .0434, 0], rotate=[0, 0, -52])
        return grp(f"flap{i}", [rod("fold", (.0505, .0434, -.0175), (.0505, .0434, .0175), .00165, CH), droop], rotate=P(0, -a, 0))
    cheese = [grp("slab", [box("sheet", [0, .0434, 0], [.0765, .0032, .0765], CH, rotate=[0, 45, 0], round=.2), cyl("trim", [0, .0434, 0], .0535, .02, CH, mode="intersect")])]
    cheese += [flap(i, a) for i, a in enumerate((0, 90, 180, 270))]
    cheese = [grp("turned", cheese, rotate=[0, 38, 0])]
    tom = []
    for i, a in enumerate((35, 155, 272)):
        x, z = .028*cs(a), .028*sn(a)
        tom += [cyl(f"slice{i}", [r5(x), r5(.0488+i*.0002), r5(z)], .0295, .0068, TM, round=.45),
                grp(f"flesh{i}", [cyl("well", [0, 0, 0], .0055, .002, TM2)], at=P(x*1.55, .052, z*1.55))]
    layers = [L("Bread", bread, .55), L("Meat", meat, .75), L("Cheese", cheese, .35), L("Vegetable_lettuce", let, .55), L("Vegetable_tomato", tom, .3)]
    tg = {"Bread": {"material": "bread"}, "Meat": {"material": "meat"}, "Cheese": {"material": "cheese"}, "Vegetable_lettuce": {"material": "vegetable"}, "Vegetable_tomato": {"material": "vegetable"}}
    return "Hamburger: seeded domed bun, two ruffled lettuce leaves, coarse patty, square cheese with its corners folded down, three tomato slices, lower bun.", tg, layers, {}


# ====================================================================== PANCAKES
@design("food/props/food/pancakes")
def pancakes():
    rnd = random.Random(3)
    GOLD, GOLD2, PALE, SY, SY2, BT, BT2, WH, BLUE = "#e8a640", "#dc9430", "#ffe4a4", "#b2580a", "#bd6712", "#ffe766", "#fff09a", "#eef2f7", "#4a8fd6"
    plate = [lab("plate", [(.062, 0), (.07, .001), (.075, .004), (.098, .0085), (.11, .013), (.1105, .0158)], WH),
             lab("well", [(.055, .0062), (.076, .0072), (.097, .0125), (.108, .018)], WH, mode="sub"),
             torus("rim", (0, .0148, 0), .108, .0022, BLUE)]
    bread = []; cakes = [(0.000, .000, .074, 0), (.006, -.003, .0705, 1), (-.005, .004, .0725, 2), (.003, .002, .0675, 3)]
    y = .0064; th = .0158; levels = []
    for i, (x, z, r, k) in enumerate(cakes):
        h = th*(1.0, .94, 1.04, .98)[i]
        def disc(n, grow, y0, y1, c, rr=r, hh=h):
            return lab(n, [(0, y0), (rr-.009+grow, y0), (rr-.002+grow, y0+hh*.14), (rr+grow, y0+hh*.42), (rr-.001+grow, y0+hh*.68), (rr-.006+grow, y1-hh*.08), (rr-.016+grow, y1), (0, y1)], c)
        body = [disc("cake", 0, 0, h, GOLD if i % 2 == 0 else GOLD2)]
        for j in range(3):
            a = rnd.uniform(0, 360)
            body.append(oval(f"bulge{j}", ((r-.02)*cs(a), h*.5, (r-.02)*sn(a)), (.043, h*.86, .043), GOLD if i % 2 == 0 else GOLD2, blend=.004))
        band = grp("side", [lab("o", [(r-.004, h*.2), (r+.0006, h*.32), (r+.0014, h*.5), (r+.0002, h*.66), (r-.004, h*.76)], PALE),
                            cyl("i", [0, h/2, 0], r-.006, h*2, PALE, mode="sub")])
        body.append(band)
        bread.append(grp(f"pancake{i}", body, at=P(x, y, z), rotate=P(rnd.uniform(-1.2, 1.2), rnd.uniform(0, 360), rnd.uniform(-1.2, 1.2))))
        levels.append((x, z, r, y, h)); y += h-.0006
    top = y+.0006
    x3, z3 = levels[-1][0], levels[-1][1]
    syr = [cyl("pool", [x3, top-.0004, z3], .036, .0036, SY, round=.8)]
    for j, (a, d, s) in enumerate([(10, .033, .04), (75, .038, .032), (130, .03, .046), (200, .036, .036), (255, .034, .042), (320, .031, .038)]):
        syr.append(oval(f"lobe{j}", (x3+d*cs(a), top-.0006, z3+d*sn(a)), (s, .0042, s*.82), SY, blend=.004))
    # tongues: out over the top, then down the sides, ending in a fat drop
    for j, (a, depth, w) in enumerate([(22, 3, .0068), (84, 1, .0058), (140, 2, .0064), (204, 4, .007), (316, 2, .0056)]):
        pts = [(x3+.036*cs(a), top, z3+.036*sn(a), w*.8), (x3+(levels[-1][2]-.015)*cs(a), top+.0002, z3+(levels[-1][2]-.015)*sn(a), w*.66)]
        for lv in range(3, 3-depth, -1):
            x, z, r, yy, h = levels[lv]; aa = a+rnd.uniform(-4, 4)
            if lv == 3: pts.append((x+(r-.004)*cs(aa), yy+h*.95, z+(r-.004)*sn(aa), w*.64))
            pts.append((x+(r+.0024)*cs(aa), yy+h*.5, z+(r+.0024)*sn(aa), w*.62))
            if lv > 4-depth: pts.append((x+(r-.0035)*cs(aa), yy+.0008, z+(r-.0035)*sn(aa), w*.55))
        ex, ey, ez, _ = pts[-1]
        pts.append((ex+.0006*cs(a), ey-.004, ez+.0006*sn(a), w*.95))
        syr.append(fine(f"tongue{j}", [spl("t", pts, SY, blend=.002)], 4))
    for j, (a, d, s) in enumerate([(196, .074, .034), (205, .083, .02), (18, .074, .028), (130, .072, .022)]):
        syr.append(oval(f"puddle{j}", (d*cs(a), .0072, d*sn(a)), (s, .0038, s*.75), SY2, blend=.003))
    butter = [grp("pat", [box("block", [0, .0072, 0], [.031, .012, .028], BT, round=.38), oval("melt", (.002, .0012, .001), (.043, .0042, .038), BT2, blend=.0032),
                          oval("run", (.019, .0006, .007), (.017, .003, .012), BT2, blend=.003)], at=P(x3+.004, top+.0004, z3-.003), rotate=[0, 24, 0])]
    layers = [L("Ceramic_plate", plate, .2), L("Bread", bread, .8), L("Sugar_syrup", syr, .12), L("Butter", butter, .35)]
    tg = {"Ceramic_plate": {"material": "ceramic"}, "Bread": {"material": "bread"}, "Sugar_syrup": {"material": "sugar"}, "Butter": {"material": "butter"}}
    return "Four unlike pancakes with pale sides on a rimmed plate, syrup pooled on top and running down in uneven tongues into small puddles, a soft butter pat.", tg, layers, {}


# ====================================================================== CUPCAKE
@design("food/props/food/cupcake")
def cupcake():
    rnd = random.Random(9)
    CASE, CASE2, CAKE, CAKE2, PK, PK2, CHR, CHR2, STEM = "#3fa9e4", "#2f8fc9", "#d99a46", "#c9842f", "#ff8fbf", "#ffa6cc", "#d11f33", "#f0606c", "#6d7a2c"
    H, rb, rt = .041, .0285, .0385
    case = [lab("core", [(0, 0), (rb-.0012, 0), ((rb+rt)/2-.0012, H/2), (rt-.0012, H)], CASE2),
            lab("cavity", [(rb-.006, .006), (rt-.0042, H+.004)], CASE2, mode="sub")]
    N = 34
    for i in range(N):
        a = 360*i/N
        case.append(rod(f"pleat{i}", (rb*cs(a), .0023, rb*sn(a)), (rt*cs(a), H, rt*sn(a)), .0024, CASE, rd=1, blend=.0008))
    case.append(box("flat", [0, -.01, 0], [.1, .02, .1], CASE, mode="sub"))
    cake = [lab("cake", [(0, .006), (rb-.0055, .0062), (rt-.0045, .038), (rt+.0012, .0435), (rt+.001, .048), (.031, .054), (.016, .0575), (0, .058)], CAKE)]
    for i in range(22):
        a = rnd.uniform(0, 360); r = rnd.uniform(.031, .037)
        cake.append(ball(f"crumb{i}", P(r*cs(a), .047+(.037-r)*.8, r*sn(a)), r5(rnd.uniform(.007, .012)), rnd.choice((CAKE, CAKE, CAKE2)), blend=.003))
    # one piped rope spiralling up to a tip
    TURNS, N = 3.15, 44
    main = []
    for i in range(N+1):
        t = i/N; a = 360*TURNS*t
        R = .0305*(1-t)**.85
        yy = .0555+.035*t**1.05
        w = .0112*(1-t*.62) if t < .9 else .0112*(1-.9*.62)*max(.14, (1-t)/.1)
        if i < 3: w *= .55+.15*i
        main.append((R*cs(a), yy, R*sn(a), w))
    main.append((-.0005, .0955, .0016, .0012))
    rope = [spl("rope", main, PK, blend=.0015)]
    for k in range(6):
        pts = []
        for i, (x, y, z, w) in enumerate(main):
            p0, p1 = main[max(0, i-1)], main[min(len(main)-1, i+1)]
            tg_ = norm([p1[j]-p0[j] for j in range(3)])
            out = norm(cross(tg_, [0, 1, 0])); upv = cross(out, tg_)
            ph = 60*k+i*11
            pts.append((x+w*.86*(cs(ph)*out[0]+sn(ph)*upv[0]), y+w*.86*(cs(ph)*out[1]+sn(ph)*upv[1]), z+w*.86*(cs(ph)*out[2]+sn(ph)*upv[2]), max(.0007, w*.3)))
        rope.append(spl(f"ridge{k}", pts, PK2 if k % 2 else PK, blend=.0014))
    icing = [fine("swirl", [cyl("bed", [0, .0555, 0], .031, .007, PK, round=.7)]+rope, 12)]
    used = []; COLS = ["#5ad0ff", "#7be04a", "#ffe23c", "#ffffff", "#a86cf0", "#ff5a4a"]
    n = 0
    for _ in range(900):
        if n >= 46: break
        i = rnd.randrange(3, N-7); x, y, z, w = main[i]
        out = norm([x, 0, z]); el = rnd.uniform(5, 85)
        d = [out[0]*cs(el), sn(el), out[2]*cs(el)]
        p = [c+d[j]*w*1.13 for j, c in enumerate((x, y, z))]
        if any(math.dist(p, q) < .0068 for q in used): continue
        if any(math.dist(p, m[:3]) < m[3]*1.05 for m in main): continue
        used.append(p); n += 1
        t1 = norm(cross(d, [rnd.uniform(-1, 1) for _ in range(3)]))
        icing.append(rod(f"sprinkle{n}", [p[j]-t1[j]*.0027 for j in range(3)], [p[j]+t1[j]*.0027 for j in range(3)], .0012, COLS[n % len(COLS)]))
    cherry = [ball("cherry", (0, .1035, .0005), .0205, CHR), ball("dimple", (.0015, .1145, .0005), .0075, CHR, mode="sub", blend=.0015),
              ball("shine", (-.0052, .1085, .0068), .0042, CHR2),
              chain("stalk", [(.0012, .1105, .0005), (.0022, .117, .0002), (.0046, .123, -.001), (.0088, .127, -.002), (.0135, .1285, -.0026)], .0012, STEM)]
    layers = [L("Paper_case", case, .55), L("Bread", cake, .85), L("Sugar_icing", icing, .4), L("Fruit_cherry", cherry, .15)]
    tg = {"Paper_case": {"material": "paper"}, "Bread": {"material": "bread"}, "Sugar_icing": {"material": "sugar"}, "Fruit_cherry": {"material": "fruit"}}
    return "Cupcake: pleated blue paper case, crumbly cake dome at its rim, one ridged rope of pink icing spiralling to a tip, sprinkles lying every way, a cherry with its stalk.", tg, layers, {}


# ====================================================================== LOLLIPOP
@design("food/props/food/lollipop")
def lollipop():
    RED, RED2, WH, WH2, ST = "#e0223a", "#c5172d", "#fff6f4", "#f2e2e2", "#f4f0e2"
    CY, R, TURNS = .142, .047, 2.6
    r_t = .0052
    sugar = [cyl("core", [0, CY, 0], R-.003, .0085, WH2, axis="z", round=.4)]
    TURNS = 1.2
    for arm, (c, a0) in enumerate(((RED, 0), (WH, 90), (RED2, 180), (WH, 270))):
        pts = []; N = 30
        for i in range(N+1):
            t = i/N; a = a0+360*TURNS*t; rr = .001+(R-.0072)*t
            w = r_t*(.42+.58*min(1, t*2.4))*(1 if t < .78 else 1-(t-.78)*3)
            zz = .0034+.0046*(1-(rr/R)**2)
            pts.append((rr*cs(a), rr*sn(a), zz, w))
        front = [(x, y+CY, z, w) for x, y, z, w in pts]
        back = [(x, y+CY, -z, w) for x, y, z, w in pts]
        sugar.append(fine(f"arm{arm}", [spl("front", front, c, blend=.0009), spl("back", back, c, blend=.0009)], 8))
    sugar.append(torus("rim", (0, CY, 0), R-.0048, .0048, RED, rot=(90, 0, 0)))
    for i in range(12):
        a = 30*i+8
        p = lambda ang, z: ((R-.0009)*cs(ang), CY+(R-.0009)*sn(ang), z)
        sugar.append(chain(f"stripe{i}", [p(a, .0034), ((R-.0001)*cs(a+7), CY+(R-.0001)*sn(a+7), 0), p(a+14, -.0034)], .00135, WH))
    sugar.append(lab("collar", [(.0062, CY-R-.0075), (.0078, CY-R-.0048), (.0074, CY-R-.0015), (.0048, CY-R+.004)], WH))
    stick = [cyl("stick", [0, (CY-.01)/2, 0], .0045, CY-.01, ST, round=.25), cyl("end_bore", [0, 0, 0], .0018, .012, "#d8d2c0", mode="sub")]
    layers = [L("Sugar", sugar, .15), L("Paper_stick", stick, .7)]
    tg = {"Sugar": {"material": "sugar"}, "Paper_stick": {"material": "paper"}}
    return "Lollipop: two ropes of red and white candy wound into a domed spiral on both faces, a twisted striped rim, a sugar collar round the rolled paper stick.", tg, layers, {}


# ====================================================================== SPAGHETTI
def bowl(c, inner, rim, R, H):
    return [lab("bowl", [(0, .006), (R*.42, .006), (R*.62, .013), (R*.83, .028), (R*.95, .047), (R, H)], c),
            lab("foot", [(R*.45, 0), (R*.48, .003), (R*.44, .011)], c),
            cyl("under", [0, -.001, 0], R*.36, .008, c, mode="sub"),
            lab("inside", [(0, .013), (R*.38, .0135), (R*.6, .021), (R*.78, .034), (R*.89, .051), (R*.945, H+.004)], inner, mode="sub"),
            torus("lip", (0, H, 0), R*.972, .0042, rim)]


@design("food/props/food/spaghetti")
def spaghetti():
    rnd = random.Random(21)
    BOWL, IN, PA, PA2, PA3, SA, SA2, MT, MT2, LF, LF2 = "#3f86d0", "#f2f6fb", "#f4cc62", "#e9b948", "#fadb85", "#c92512", "#a81a0c", "#96501f", "#743813", "#3f8f2c", "#5fae3c"
    R, H = .11, .064
    cer = bowl(BOWL, IN, IN, R, H)
    def hill(r): return .05+.04*max(0, 1-(r/.094)**2)
    pasta = [lab("bed", [(0, .009), (.046, .013), (.07, .034), (.076, .052), (.062, .064), (.038, .072), (0, .075)], "#cf9a30")]
    strands = []
    for s in range(72):
        ang = rnd.uniform(0, 360); d = .068*math.sqrt(rnd.random()); cx, cz = d*cs(ang), d*sn(ang)
        a = rnd.uniform(.016, .04); a0 = rnd.uniform(0, 360); sweep_ = rnd.uniform(160, 300)*rnd.choice((-1, 1)); sq = rnd.uniform(.55, 1); tilt = rnd.uniform(0, 180)
        pts = []; off = rnd.uniform(-.004, .006); ph = rnd.uniform(0, 360)
        for i in range(8):
            t = i/7; th = a0+sweep_*t; gx, gz = a*cs(th)*(1+.25*t), a*sq*sn(th)
            x = cx+gx*cs(tilt)-gz*sn(tilt); z = cz+gx*sn(tilt)+gz*cs(tilt)
            r = math.hypot(x, z)
            if r > .088: x, z = x*.088/r, z*.088/r; r = .088
            y = hill(r)+off+.0045*sn(ph+t*520)
            pts.append((x, y, z, .0029))
        strands.append(spl(f"strand{s}", pts, (PA, PA, PA3, PA2)[s % 4]))
    pasta.append(fine("strands", strands, 5))
    sauce = [oval("pool", (0, .089, 0), (.094, .017, .086), SA)]
    for i in range(26):
        ang = rnd.uniform(0, 360); d = rnd.uniform(.02, .056); x, z = d*cs(ang), d*sn(ang)
        sauce.append(oval(f"blob{i}", (x, hill(d)+.0035, z), (rnd.uniform(.02, .036), rnd.uniform(.0075, .011), rnd.uniform(.015, .028)), SA, blend=.004,
                          rotate=P(z*190, rnd.uniform(0, 180), -x*190)))
    for i in range(34):
        ang = rnd.uniform(0, 360); d = rnd.uniform(0, .045)
        sauce.append(ball(f"bit{i}", P(d*cs(ang), hill(d)+.0065, d*sn(ang)), r5(rnd.uniform(.004, .0065)), rnd.choice((SA2, "#de4020")), blend=.0012))
    meat = []
    for k, (x, y, z) in enumerate([(-.029, .105, .012), (.027, .106, .018), (.003, .108, -.03)]):
        kids = [ball("ball", (x, y, z), .041, MT)]
        for i in range(44):
            v = norm([rnd.gauss(0, 1) for _ in range(3)]); p = [c+v[j]*.0184 for j, c in enumerate((x, y, z))]
            if i % 2: kids.append(ball(f"lump{i}", p, r5(rnd.uniform(.0058, .0082)), rnd.choice((MT, MT, "#a45a26")), blend=.0015))
            else: kids.append(ball(f"pit{i}", [c+v[j]*.0222 for j, c in enumerate((x, y, z))], r5(rnd.uniform(.0042, .0064)), MT2, mode="sub", blend=.001))
        meat.append(grp(f"meatball{k}", kids))
    def leaf(n, at, rot, ln, c):
        k = [oval("blade", (0, 0, ln/2), (ln*.62, .0048, ln), c), box("tip_l", [ln*.36, 0, ln*.95], [ln*.4, .03, ln*.55], c, rotate=[0, -32, 0], mode="sub"),
             box("tip_r", [-ln*.36, 0, ln*.95], [ln*.4, .03, ln*.55], c, rotate=[0, 32, 0], mode="sub"),
             rod("midrib", (0, .0022, .002), (0, .0022, ln*.8), .0011, "#7cc450"),
             box("fold", [0, .006, ln/2], [.0016, .005, ln*.8], c, mode="sub")]
        return grp(n, k, at=P(*at), rotate=P(*rot))
    leaves = [leaf("leaf_a", (.002, .1288, -.026), (-8, 40, 8), .031, LF), leaf("leaf_b", (.002, .1288, -.026), (-12, 132, -8), .027, LF2)]
    layers = [L("Ceramic_bowl", cer, .2), L("Food_pasta", pasta, .45), L("Food_sauce", sauce, .22), L("Meat", meat, .7), L("Leaf", leaves, .6)]
    tg = {"Ceramic_bowl": {"material": "ceramic"}, "Food_pasta": {"material": "food"}, "Food_sauce": {"material": "food"}, "Meat": {"material": "meat"}, "Leaf": {"material": "leaf"}}
    return "Blue bowl with rim and foot, a heap of looping spaghetti strands, tomato sauce pooled over them, three rough meatballs and a sprig of basil.", tg, layers, {}


# ====================================================================== MACARONI
@design("food/props/food/macaroni")
def macaroni():
    rnd = random.Random(4)
    BOWL, IN, LIP, MA, MA2, MA3, CH, CH2 = "#d8392f", "#f6efe6", "#f6efe6", "#ffd347", "#ffe06a", "#ffc636", "#f09a12", "#ffad1e"
    R, H = .094, .066
    cer = bowl(BOWL, IN, LIP, R, H)
    def hill(r): return .05+.031*max(0, 1-(r/.082)**2)
    def elbow(n, at, rot, kind, c):
        Rm, sweep_, ro = ((.012, 130, .007), (.0142, 105, .0066), (.0105, 160, .0072))[kind]
        h = sweep_/2
        def arc(a, r): return (Rm*sn(a), 0, Rm*cs(a)-Rm*cs(h*.7), r)
        outer = spl("tube", [arc(-h-24+(sweep_+48)*i/8, ro) for i in range(9)], c)
        bore = spl("bore", [arc(-h-50+(sweep_+100)*i/10, ro*.56) for i in range(11)], "#d99215", mode="sub")
        cz = -Rm*cs(h*.7)
        ends = [grp(f"end{s}", [box("cut", [s*.02, 0, 0], [.04, .04, .06], c, mode="sub")], at=[0, 0, r5(cz)], rotate=[0, s*h, 0], mode="sub") for s in (-1, 1)]
        clip = []
        for s in (-1, 1):
            clip.append(box(f"trim{s}", P(s*(Rm*sn(h)+.02*cs(h)), 0, cz+Rm*cs(h)-.02*sn(h)), [.04, .03, .044], c, rotate=P(0, s*h, 0), mode="sub"))
        return grp(n, [fine("body", [outer, *clip, bore], 6)], at=P(*at), rotate=P(*rot))
    food = []
    spots = []
    golden = 137.508
    for i in range(34):
        r = .076*math.sqrt((i+.5)/34); a = i*golden
        x, z = r*cs(a)+rnd.uniform(-.004, .004), r*sn(a)+rnd.uniform(-.004, .004)
        d = math.hypot(x, z)
        tiltx = rnd.uniform(-32, 32)+z*230; tiltz = rnd.uniform(-32, 32)-x*230
        spots.append((x, hill(d)+rnd.uniform(-.001, .004), z, tiltx, rnd.uniform(0, 360), tiltz))
    for i in range(10):
        r = .048*math.sqrt((i+.5)/10); a = i*golden+60
        spots.append((r*cs(a), hill(r)+.0085+rnd.uniform(-.001, .002), r*sn(a), rnd.uniform(-30, 30), rnd.uniform(0, 360), rnd.uniform(-30, 30)))
    for i, (x, y, z, rx, ry, rz) in enumerate(spots):
        if rnd.random() < .18: rz += 75
        food.append(elbow(f"elbow{i}", (x, y, z), (rx, ry, rz), i % 3, (MA, MA2, MA3)[rnd.randrange(3)]))
    sauce = [lab("fill", [(0, .02), (.04, .022), (.068, .037), (.079, .05), (.062, .056), (.035, .066), (0, .07)], CH)]
    for i in range(34):
        ang = rnd.uniform(0, 360); d = .076*math.sqrt(rnd.random())
        sauce.append(ball(f"goo{i}", P(d*cs(ang), hill(d)-.0085, d*sn(ang)), r5(rnd.uniform(.014, .021)), rnd.choice((CH, CH2)), blend=.007))
    layers = [L("Ceramic", cer, .15), L("Food", food, .4), L("Cheese", sauce, .18)]
    tg = {"Ceramic": {"material": "ceramic"}, "Food": {"material": "food"}, "Cheese": {"material": "cheese"}}
    return "Red bowl with a cream inside, rim and foot, heaped with three shapes of hollow elbow macaroni lying every way in a glossy cheese sauce.", tg, layers, {}


def main(names):
    for name in names:
        path, fn = FUN[name]; d = ROOT/path
        old = json.loads((d/"meta.json").read_text(encoding="utf-8"))["tags"]
        about, ltags, layers, extra = fn()
        tg = {k: v for k, v in old.items() if k not in ("layers", "parts", "sockets", "scale")}
        tg["layers"] = ltags; tg.update(extra)
        (d/"candidates/c02.json").write_text(json.dumps({"about": about, "tags": tg, "layers": layers}), encoding="utf-8")
        def count(s): return sum(count(x["children"]) if "children" in x else 1 for x in s)
        print(name, sum(count(l["shapes"]) for l in layers))


if __name__ == "__main__": main(sys.argv[1:] or list(FUN))
