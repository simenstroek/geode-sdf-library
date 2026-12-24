"""Shared parts of the Roman and Greek sets: mouldings, columns and their capitals, bricks, blocks, tiles, arches. Use with sdfkit.
y is up, fronts face +z, metres. Every function returns ONE group (a dict) unless its docstring says "list".

Moulding profile, the same for `run`, `square` and `turned`: a list of members from the bottom up, (kind, height, p) or (kind, height, p0, p1):
  "f" fillet, a flat band standing out by p      "r" roll, a half round standing out by p
  "o" ovolo, bulging from p0 to p1               "h" hollow, a concave quarter from p0 to p1      (p0 at its foot, p1 at its top)
An S curve is a hollow and an ovolo on top of each other. p counts from the wall face (run), the half width (square) or the axis (turned: a radius).

Proportions. r is the shaft's radius under the capital. Kit column: shaft r0 .235 to r1 .22, 2.8 m; base .33 and capital .47 with their stubs: 3.6 m.
Greek Doric: shaft(..., flutes=20, sharp=True, r1=.76*r0), no base, doric_capital(..., greek=True)."""
import math
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L

TRAV, TRAV_L, TRAV_D = "#c8b896", "#d3c5a6", "#9c8d6d"            # travertine, lighter blocks, joints
MARBLE, MARBLE_L, MARBLE_D = "#dcd8cf", "#e6e3dc", "#a9a498"      # marble, lighter, joints and deep cuts
BRICK, BRICK_L, BRICK_D = "#a4553a", "#b26647", "#74402f"         # brick, single lighter bricks, joints
TERRA, TERRA_L, TERRA_D = "#b5603c", "#c06d47", "#84442b"         # roof tiles, cover tiles, joints
DARK = {TRAV: TRAV_D, MARBLE: MARBLE_D, BRICK: BRICK_D, TERRA: TERRA_D}
WALL, BAY, COLUMN = (3.0, 3.0, .5), 3.0, (3.6, .45)               # wall w, h, t; axis to axis; column height and thickness
R0, R1 = .235, .22                                                # shaft radius at the foot and under the capital


def dark(c):
    """The joint tone of a kit colour (any other colour comes back unchanged)."""
    return DARK.get(c, c)
def deep(c):
    """A tone between a colour and its joint tone: sunk grounds behind carving."""
    f = lambda x: [int(x[i:i+2], 16) for i in (1, 3, 5)]; return "#"+"".join(f"{round(.55*a+.45*b):02x}" for a, b in zip(f(c), f(dark(c))))
def spl(n, pts, c, **k):
    """Spline through (x, y, z, radius) points, unblended."""
    return {"name": n, "points": [[round(float(v), 5) for v in p] for p in pts], "color": c, "blend": k.pop("blend", 0), "curvature": 1, **k}
def height(prof):
    """Total height of a moulding profile."""
    return sum(m[1] for m in prof)
def reach(prof):
    """How far the profile stands out at most."""
    return max(max(m[2:]) for m in prof)


# ---- mouldings
def _member(i, m, y, W, d, c):
    """One member of a straight run as shapes along x, its back at z = -.01 or running through (d is the face)."""
    k, h, p0, p1 = m[0], m[1], m[2], m[-1]; lo, hi = min(p0, p1), max(p0, p1); e = .0006
    flat = lambda p, nm="body": box(nm, [0, y+h/2, (d+p)/2], [W, h+e, d+p], c)
    if k == "f": return [flat(p0, f"fillet{i}")]
    if k == "r": return [flat(max(p0-h/2, 0), f"core{i}"), S("cylinder", f"roll{i}", [0, y+h/2, d+p0-h/2], [h, W, h], c, axis="x")]
    up = p1 > p0
    if k == "o":
        yc = y+h if up else y
        return [flat(lo, f"core{i}"), grp(f"ovolo{i}", [S("cylinder", "q", [0, yc, d+lo], [2*h, W, 2*(hi-lo)], c, axis="x"), box("half", [0, y+h/2, d], [W+1, h+e, 4*(d+hi)], c, mode="intersect")])]
    yc = y if up else y+h
    return [grp(f"hollow{i}", [flat(hi), S("cylinder", "q", [0, yc, d+hi], [2*h, W+1, 2*(hi-lo)], c, axis="x", mode="sub")])]
def run(n, W, prof, c, d=.1, at=(0, 0, 0), **k):
    """Straight moulding, W along x, flat square ends, facing +z: members stand out from the plane z = d, the body fills z 0..d. mirror="z": both faces."""
    y, kids = 0, []
    for i, m in enumerate(prof): kids += _member(i, m, y, W, d, c); y += m[1]
    return grp(n, kids, at=at, **k)
def square(n, a, prof, c, b=None, at=(0, 0, 0), **k):
    """Moulding round all four sides of a block of half width a (x) and b (z, default a), corners mitred: caps, plinths, abaci."""
    b = b or a; w = 2*(max(a, b)+reach(prof))+.02
    x = run("x_run", w, prof, c, b, mirror="z"); z = run("z_run", w, prof, c, a, mirror="z")
    return grp(n, [x, grp("mitre", [z], rotate=[0, 90, 0], mode="intersect")], at=at, **k)
def turned(n, prof, c, at=(0, 0, 0), **k):
    """The same profile turned round the y axis (p is a radius): bases, neckings, echini. Flat at both ends."""
    y, kids = 0, []
    for i, m in enumerate(prof):
        kd, h, p0, p1 = m[0], m[1], m[2], m[-1]; e = .0006
        if kd in "fr": kids.append(cyl(f"{'band' if kd == 'f' else 'roll'}{i}", [0, y+h/2, 0], p0, h+e, c, round=1 if kd == "r" else 0))
        else:
            pts = []
            for j in range(9):
                t = math.radians(90*j/8); s, q = math.sin(t), 1-math.cos(t)
                if (kd == "o") == (p1 > p0): u, v = q, s           # steep first where the curve starts flat on the lower member
                else: u, v = s, q
                pts.append([round(p0+(p1-p0)*v, 5), round((u-.5)*(h+e), 5)])
            kids.append(lathe(f"{'ovolo' if kd == 'o' else 'hollow'}{i}", [0, y+h/2, 0], pts, c))
        y += h
    return grp(n, kids, at=at, **k)


# ---- enrichment
def dentils(n, W, count, h, out, c, at=(0, 0, 0), gap=.36, **k):
    """Row of `count` blocks along x with half a gap at each end; `at` is the middle of the row's foot on the wall face. gap: share of the pitch."""
    p = W/count
    return grp(n, [box("dentil", [0, h/2, out/2-.005], [p*(1-gap), h, out+.01], c, repeat=lin(count, sx=p))], at=at, **k)
def egg_dart(n, W, count, h, out, c, at=(0, 0, 0), **k):
    """Egg-and-dart band along x, `at` the middle of its foot on the wall face: sockets cut in a bulging band, an egg in each, a dart between.
    Ends on half a dart, so copies continue. out: how far it stands out at the top."""
    p = W/count; z = out*.42
    band = grp("band", [S("cylinder", "ovolo", [0, h, 0], [2*h, W, 2*out], c, axis="x"), box("half", [0, h/2, out/2], [W, h, out*1.2], c, mode="intersect"),
                        ball("socket", [0, h*.60, z], [p*.86, h*1.02, out*1.5], dark(c), mode="sub", repeat=lin(count, sx=p)), box("fill", [0, h/2, out*.09], [W, h, out*.18], dark(c))])
    return grp(n, [band, ball("egg", [0, h*.60, z*.9], [p*.60, h*.80, out*1.25], c, repeat=lin(count, sx=p)),
                   grp("darts", [box("dart", [0, h*.46, z*.95], [p*.10, h*.84, out*.72], c, round=.3, repeat=lin(count+1, sx=p)), box("ends", [0, h/2, 0], [W, 2*h, 1], c, mode="intersect")])], at=at, **k)
def egg_ring(n, r0, r1, h, count, c, at=(0, 0, 0), **k):
    """Egg-and-dart echinus round the y axis: a bowl from radius r0 (foot) to r1 (top), `at` its foot."""
    p = 2*math.pi*r1/count; rm = r0+(r1-r0)*.52; o = r1-r0
    bowl = turned("bowl", [("o", h, r0, r1)], c)
    return grp(n, [bowl, ball("socket", [0, h*.62, 0], [p*.84, h*1.06, o*1.15], dark(c), mode="sub", repeat=rad(count, r1-o*.22)),
                   cyl("fill", [0, h/2, 0], rm, h, dark(c)), ball("egg", [0, h*.62, 0], [p*.58, h*.86, o*.95], c, repeat=rad(count, r1-o*.36)),
                   grp("darts", [box("dart", [0, h*.50, 0], [p*.10, h*.86, o*.62], c, round=.3, repeat=rad(count, r1-o*.40))], rotate=[0, 180/count, 0])], at=at, **k)
def rosette(n, R, d, c, at=(0, 0, 0), petals=8, **k):
    """Flower facing +z of radius R and depth d, its back on z = 0: dished petals, a smaller ring of petals turned between them, a button."""
    w = 2*math.pi*R*.64/petals
    ring_ = lambda nm, r, s, z, t: [ball(nm, [0, 0, z], [w*s, R*.72*s, t], c, repeat=rad(petals, r, "z")), ball(nm+"_dish", [0, 0, z+t*.62], [w*s*.62, R*.56*s, t*.8], c, mode="sub", repeat=rad(petals, r, "z"))]
    return grp(n, [grp("outer", ring_("petal", R*.64, 1, d*.30, d*.62)+[box("back", [0, 0, d], [3*R, 3*R, 2*d], c, mode="intersect")]),
                   grp("inner", ring_("leaf", R*.36, .62, d*.52, d*.56), rotate=[0, 0, 180/petals]), ball("button", [0, 0, d*.68], [R*.34, R*.34, d*.62], c)], at=at, **k)
def palmette(n, w, h, d, c, at=(0, 0, 0), pairs=3, scrolls=True, **k):
    """Standing palmette (antefix, akroterion) facing +z, foot on `at`, back flat on z = 0: fanned lobes with a groove each, two scrolls (scrolls=False: none, for small ones in rows), a foot."""
    kids = []; y0 = h*.26
    for i in range(pairs+1):
        a = math.radians(i*78/pairs); l = (h-y0)*(1-.36*(i/pairs)**1.3); wd = w*1.02/(pairs+1)*(1-.07*i)
        q = dict(rotate=[0, 0, -math.degrees(a)], **({"mirror": "x"} if i else {})); m = l*.76
        kids.append(grp(f"lobe{i}", [ball("lobe", [0, l-m*.62, d*.30], [wd, 1.24*m, d*(1.15-.08*i)], c), ball("dish", [0, l-m*.62, d*.92], [wd*.55, 1.0*m, d*.62], c, mode="sub")], at=[0, y0, 0], **q))
    if pairs: kids = [kids[0]]+[grp("sides", [x], mirror=x.pop("mirror")) for x in kids[1:]]
    kids += [cyl("ground", [0, y0, d*.18], h*.16, d*.36, c, axis="z"), ball("heart", [0, y0, d*.50], [w*.26, h*.20, d], c), cyl("stem", [0, y0*.5, d*.3], w*.09, y0, c),
             *([scroll("scroll", w*.17, d*.8, c, at=[w*.25, h*.15, d*.4], turns=1.6, back=False, mirror="x")] if scrolls else []),
             box("foot", [0, h*.035, d*.45], [w*.86, h*.07, d*.9], c, round=.15)]
    return grp(n, [grp("body", kids), box("back", [0, h/2, 2*d], [3*w, 3*h, 4*d], c, mode="intersect")], at=at, **k)


# ---- scrolls
def spiral(R, r_end, turns, start=90, step=36):
    """Points (x, y) of a true spiral shrinking evenly from radius R to r_end; it starts at the top and runs outward (+x), down and in. A list."""
    m = max(8, round(turns*360/step)); q = (r_end/R)**(1/m)
    return [(R*q**i*math.cos(math.radians(start-i*turns*360/m)), R*q**i*math.sin(math.radians(start-i*turns*360/m))) for i in range(m+1)]
def scroll(n, R, t, c, at=(0, 0, 0), turns=2.4, eye=.17, rim=.092, lead=(), back=True, hand=1, **k):
    """Volute of outer radius R, thickness t (axis z): a sunk disc, a flat-faced rim winding in as one spiral to a round eye, on both faces (back=False: front only).
    lead: extra (x, y) points before the spiral's top, to run the rim on into a band. It opens to -x; hand=-1 turns that round."""
    pts = spiral(R*(1-rim), R*(eye+.07), turns); w = lambda i: R*rim*(1-.5*i/len(pts)); f = t/2
    a, b = pts[0], pts[round(len(pts)/turns/2)]; e, g = pts[round(len(pts)/turns/4)], pts[round(len(pts)/turns*.75)]
    cx, cy, r = (e[0]+g[0])/2, (a[1]+b[1])/2, ((e[0]-g[0])+(a[1]-b[1]))/4
    line = [(x, y, f-R*rim*.6, R*rim) for x, y in lead]+[(x, y, f-w(i)*.4-R*rim*.2, w(i)+R*rim*.12) for i, (x, y) in enumerate(pts)]
    line = [(hand*x, *q) for x, *q in line]
    return grp(n, [cyl("disc", [hand*cx, cy, 0], r, t-2*R*.12, deep(c), axis="z"),
                   grp("rim", [spl("spiral", line, c, **({"mirror": "z"} if back else {})), box("faces", [0, 0, 0], [40*R, 40*R, t], c, mode="intersect")]),
                   ball("eye", [0, 0, f-R*.12], [2*R*eye, 2*R*eye, R*.34], c, **({"mirror": "z"} if back else {}))], at=at, **k)


# ---- shafts and bases
def swell(r0, r1, t):
    """Shaft radius at t (0 foot, 1 top): nearly upright below, drawn in more and more above."""
    return r0-(r0-r1)*t**1.8
def shaft(n, H, r0, r1, c, flutes=0, sharp=False, plain=(.05, .05), joints=0, at=(0, 0, 0), **k):
    """Column shaft from y 0 to H, radius r0 to r1 with a slight swelling. flutes=24: round-ended flutes with flats between; flutes=20, sharp=True: shallow
    Greek ones meeting in edges. plain: length left uncut at foot and top, a negative number runs the flutes out through that end. joints: drum joints."""
    m = 9; R = lambda y: swell(r0, r1, min(1, max(0, y/H)))
    kids = [lathe("shaft", [0, H/2, 0], [[round(R(H*i/m), 5), round(H*i/m-H/2, 5)] for i in range(m+1)], c)]
    if flutes:
        s = math.sin(math.pi/flutes); y0, y1 = plain[0], H-plain[1]; q = 6 if r0 != r1 else 2; pts = []
        for i in range(q):
            y = y0+(y1-y0)*i/(q-1); g = R(y); w = g*s
            pts.append((0, y, g*math.cos(math.pi/flutes)+w*.98, w*1.40) if sharp else (0, y, g*1.012, w*.76))
        if not sharp:                          # centre the round ends inside y0..y1
            for i, sg in ((0, 1), (-1, -1)):
                x = pts[i]; pts[i] = (0, x[1]+sg*x[3], x[2], x[3])
        kids.append(grp("flutes", [spl("flute", pts, c)], repeat=rad(flutes, 0), mode="sub"))
    if joints: kids.append(cyl("drum_joint", [0, H/2, 0], 2*r0, .012, dark(c), mode="seam", blend=.010, repeat=lin(ny=joints, sy=H/(joints+1))))
    return grp(n, kids, at=at, **k)
def attic_base(n, r, c, a=None, h=None, square_plinth=True, at=(0, 0, 0), **k):
    """Attic base for a shaft of foot radius r: plinth (half width a, or a round one), big roll, hollow between fillets, small roll, fillet. Height h, default .9 r."""
    a = a or 1.42*r; h = h or .9*r; u = h/9; q = a-r
    prof = [("r", 2.4*u, a*.985), ("f", .4*u, r+q*.62), ("h", 1.5*u, r+q*.55, r+q*.30), ("f", .35*u, r+q*.42), ("r", 1.6*u, r+q*.60), ("f", .45*u, r+q*.22)]
    p = 2.3*u
    foot = box("plinth", [0, p/2, 0], [2*a, p, 2*a], c, round=.04) if square_plinth else cyl("plinth", [0, p/2, 0], a, p, c, round=.06)
    return grp(n, [foot, turned("rolls", prof, c, at=[0, p, 0])], at=at, **k)
def tuscan_base(n, r, c, a=None, h=None, at=(0, 0, 0), **k):
    """Plain base for a shaft of foot radius r: square plinth, one fat roll, a fillet, a hollow running into the shaft. Height h, default .9 r."""
    a = a or 1.42*r; h = h or .9*r; p = h*.44; q = a-r
    return grp(n, [box("plinth", [0, p/2, 0], [2*a, p, 2*a], c, round=.04), turned("roll", [("r", h*.34, a*.97), ("f", h*.08, r+q*.42), ("h", h*.14, r+q*.36, r)], c, at=[0, p, 0])], at=at, **k)


# ---- capitals: all stand with their foot (top of the shaft, radius r) on `at`; put a stub of shaft under them yourself
def doric_capital(n, r, c, h=None, a=None, eggs=0, rosettes=0, greek=False, at=(0, 0, 0), **k):
    """Tuscan and Doric capital: necking between rolls, round echinus, square abacus of half width a (default 1.6 r), height h (default 1.5 r).
    eggs: number of eggs on the echinus. rosettes: number round the necking. greek=True: spreading cushion echinus over three rings, plain thick abacus."""
    if greek:
        a = a or 1.75*r; h = h or 1.25*r; ha = h*.45; he = h-ha; e = a*.97
        pts = [[r, 0], [r*1.03, he*.10], [r+(e-r)*.36, he*.36], [r+(e-r)*.68, he*.60], [r+(e-r)*.90, he*.78], [e, he*.90], [r+(e-r)*.96, he]]
        return grp(n, [lathe("echinus", [0, he/2, 0], [[round(x, 5), round(y-he/2, 5)] for x, y in pts], c),
                       cyl("ring", [0, he*.13, 0], r*1.075, he*.05, c, repeat=lin(ny=3, sy=he*.095)), box("abacus", [0, he+ha/2, 0], [2*a, ha, 2*a], c, round=.03)], at=at, **k)
    a = a or 1.6*r; h = h or 1.5*r; u = h/12; b = a*.90
    neck = [("r", 1.1*u, r*1.16), ("f", .4*u, r*1.05), ("f", 3.0*u, r), ("f", .45*u, r*1.08), ("f", .45*u, r*1.15)]; y = height(neck); he = 2.5*u
    kids = [turned("necking", neck, c), egg_ring("echinus", r*1.13, b*.98, he, eggs, c, at=[0, y, 0]) if eggs else turned("echinus", [("o", he, r*1.13, b*.98)], c, at=[0, y, 0]),
            square("abacus", b, [("f", 2.0*u, 0), ("h", 1.0*u, .012, (a-b)*.8), ("f", h-y-he-3.0*u, a-b)], c, at=[0, y+he, 0])]
    if rosettes: kids.append(grp("rosettes", [grp("turn", [rosette("rosette", 1.25*u, .11*r, c, petals=6)], repeat=rad(rosettes, r-.01))], at=[0, 3.0*u, 0]))
    return grp(n, kids, at=at, **k)
def ionic_capital(n, r, c, w=None, h=None, eggs=22, at=(0, 0, 0), **k):
    """Ionic capital: scrolls of true spirals front and back joined by a sagging band, bolsters with a belt at the sides, egg-and-dart ring, moulded abacus.
    w: half width over the scrolls (default 1.85 r), h: from the astragal's foot to the top (default 1.45 r). The scrolls hang below the ring."""
    w = w or 1.85*r; h = h or 1.45*r; V = w*.38; zf = r*1.20; t = r*.40; ab = h*.23; top = h-ab; X = w-V*.94; Y = top-V
    rm = .092; pts = spiral(V*(1-rm), V*.24, 2.4); inner = pts[round(len(pts)/2.4*.75)]            # the rim's inner side after 3/4 turn
    band = grp("band", [box("web", [0, top-V*.42, 0], [2*X, V*.84, 2*zf-2*V*.12], deep(c)), S("cylinder", "sag", [0, top-V*2.02, 0], [3.0*X, 4*zf, 2*V*1.36], c, axis="z", mode="sub")])
    lines = grp("band_rims", [spl("low_rim", [(0, top-V*.76, zf-.004, V*.062), (X*.38, top-V*.80, zf-.004, V*.064), (X+inner[0]*1.02, Y+inner[1]+V*.18, zf-.004, V*.066), (X+inner[0], Y+inner[1], zf-.004, V*.07)], c, mirror="xz"),
                              box("faces", [0, 0, 0], [9, 9, 2*zf], c, mode="intersect")])
    vol = grp("scrolls", [grp("front", [scroll("scroll", V, t, c, lead=[(-X-.01, V*(1-rm)), (-X*.5, V*(1-rm))], back=False)], at=[X, Y, zf-t/2])], mirror="xz")
    b = V*.86; L_ = zf-t*.5
    bol = grp("bolsters", [lathe("bolster", [X+V*.02, Y, 0], [[round(b*(.70+.30*abs(s)**1.8), 5), round(s*L_, 5)] for s in [i/6-1 for i in range(13)]], c, axis="z"),
                           cyl("belt", [X+V*.02, Y, 0], b*.80, r*.34, c, axis="z", round=.25), cyl("belt_roll", [X+V*.02, Y, 0], b*.86, r*.10, c, axis="z", round=1),
                           grp("ribs", [cyl("rib", [X+V*.02, Y, r*.52], b*.86, r*.09, c, axis="z", round=1, mirror="z")])], mirror="x")
    ye = top-V*.80-r*.30
    ech = [turned("astragal", [("r", r*.15, r*1.13), ("f", ye-r*.15+.01, r*1.04)], c), egg_ring("echinus", r*1.05, r*1.30, r*.36, eggs, c, at=[0, ye, 0]), cyl("core", [0, (ye+top)/2, 0], r*1.0, top-ye, c)]
    return grp(n, [*ech, band, lines, bol, vol, square("abacus", X*1.0, [("f", ab*.20, 0), ("o", ab*.45, .006, V*.17), ("f", ab*.35, V*.24)], c, b=zf*.95, at=[0, top, 0])], at=at, **k)
def horned(n, a, prof, c, dip=.19, chop=.22, at=(0, 0, 0), **k):
    """Four-horned abacus of half width a over its horns, sides curved in by dip*a, horns chopped by chop*a. prof: plain members (height, how far it is set back)."""
    y, kids = 0, []; s = a*dip; q = a*.92; R = (q*q+s*s)/(2*s)
    for i, (h, back) in enumerate(prof):
        kids.append(grp(f"slab{i}", [box("slab", [0, h/2, 0], [2*(a-back), h, 2*(a-back)], c), cyl("side", [0, h/2, 0], R, h+1, c, mode="sub", repeat=rad(4, R+a-s-back)),
                                     box("chop", [0, h/2, 0], [2*a*(2**.5)*(1-chop/2)-2*back]*1+[h+1]+[2*a*(2**.5)*(1-chop/2)-2*back], c, mode="intersect", rotate=[0, 45, 0])], at=[0, y, 0])); y += h
    return grp(n, kids, at=at, **k)
def corner_scrolls(n, D, V, t, c, top, stem=None, turns=2.1, at=(0, 0, 0), **k):
    """Four scrolls of radius V, t thick, standing on the diagonals, a true spiral on both faces, outer edge at distance D from the axis, top at y = top.
    stem=(distance, y): a flat ribbon rises from there into each scroll (Corinthian); without it the rims run in level from the middle (Ionic).
    One corner is drawn, mirror "xz" folds it to four: cheap."""
    X, Y, q, rm = D-V, top-V, 2**-.5, V*.105; e = V-rm; f = t/2-rm*.45; p3 = lambda u, y, v, r: (q*(u+v), y, q*(u-v), r)   # u along the diagonal, v across
    lead = [(stem[0], stem[1]), (stem[0]+(X-stem[0])*.14, stem[1]+(Y+e-stem[1])*.58), (stem[0]+(X-stem[0])*.52, stem[1]+(Y+e-stem[1])*.93)] if stem else [(X*.30, Y+e), (X*.65, Y+e)]
    pts = spiral(e, V*.25, turns, step=40); m = len(pts); a, b, g = pts[round(m/turns/2)], pts[round(m/turns/4)], pts[round(m/turns*.75)]
    rim = lambda nm, s: spl(nm, [p3(u, y, s*f, rm) for u, y in lead]+[p3(X+x, Y+y, s*f, rm*(1-.45*i/m)) for i, (x, y) in enumerate(pts)], c, mirror="xz")
    kids = [cyl("disc", [q*(X+(b[0]+g[0])/2), Y+(e+a[1])/2, q*(X+(b[0]+g[0])/2)], (b[0]-g[0]+e-a[1])/4, t-2.2*rm, deep(c)), rim("rim_front", 1), rim("rim_back", -1), ball("eye", [q*X, Y, q*X], [V*.36, V*.36, t*1.1], c, rotate=[0, -45, 0], mirror="xz")]
    d = kids[0]; kids[0] = grp("discs", [{**d, "at": [X+(b[0]+g[0])/2, d["at"][1], 0], "axis": "z", "mirror": "x"}, {**d, "name": "disc2", "at": [0, d["at"][1], X+(b[0]+g[0])/2], "axis": "x", "mirror": "z"}], rotate=[0, 45, 0])
    if stem: kids.append(spl("ribbon", [p3(u, y-rm*1.2, 0, t*.42) for u, y in lead]+[p3(X, Y+e-V*.30, 0, t*.40)], c, mirror="xz"))
    return grp(n, kids, at=at, **k)
def inner_scrolls(n, D, V, t, c, top, foot, at=(0, 0, 0), **k):
    """The pairs of small scrolls (helices) that meet in the middle of each side of a Corinthian capital, their stems rising from y = foot. D: how far from the axis."""
    rm = V*.14; e = V-rm; X, Y = V*1.06, top-V; pts = [(X-x, Y+y) for x, y in spiral(e, V*.30, 1.7, step=45)]; m = len(pts)
    line = [(X+V*1.25, foot, D*.80), (X+V*1.10, foot+(Y-foot)*.75, D*.93), (X+V*.55, Y+e*.86, D+t*.3)]+[(x, y, D+t*.5) for x, y in pts]
    side = lambda nm, f: [cyl(nm+"_disc", f(X, Y, D), V*.80, t, c, axis="xz"[nm == "front"], mirror="xz"), ball(nm+"_eye", f(X, Y, D+t*.5), [V*.42]*3, c, mirror="xz"),
                          spl(nm+"_rim", [(*f(x, y, z), rm*(1.25 if i < 2 else 1-.4*i/(m+3))) for i, (x, y, z) in enumerate(line)], c, mirror="xz")]
    return grp(n, side("front", lambda x, y, z: [x, y, z])+side("side", lambda x, y, z: [z, y, x]), at=at, **k)
def ionic_capital_diagonal(n, r, c, w=None, h=None, eggs=22, at=(0, 0, 0), **k):
    """Four-sided Ionic capital: scrolls on the diagonals, curved-in faces with egg-and-dart, horned abacus of half width w (default 1.62 r), height h (default 1.45 r)."""
    w = w or 1.62*r; h = h or 1.45*r; ab = h*.22; top = h-ab; V = h*.42
    ye = top-r*.52
    return grp(n, [turned("astragal", [("r", r*.15, r*1.13), ("f", ye-r*.15+.01, r*1.04)], c), egg_ring("echinus", r*1.05, r*1.40, r*.36, eggs, c, at=[0, ye, 0]),
                   horned("web", w*.93, [(r*.20, .0)], c, dip=.22, chop=.24, at=[0, top-r*.17, 0]), cyl("core", [0, (ye+top)/2, 0], r, top-ye, c),
                   corner_scrolls("scrolls", w*1.44, V, r*.36, c, top), horned("abacus", w, [(ab*.30, w*.10), (ab*.25, w*.06), (ab*.45, 0)], c, at=[0, top, 0])], at=at, **k)


# ---- acanthus
def _euler(M):
    d = math.degrees; return [round(d(math.atan2(M[2][1], M[2][2])), 3), round(d(-math.asin(max(-1, min(1, M[2][0])))), 3), round(d(math.atan2(M[1][0], M[0][0])), 3)]
def acanthus(n, w, h, c, curl=.34, lean=.12, lobes=4, at=(0, 0, 0), **k):
    """Acanthus leaf w wide and h high growing up from `at`, its back to -z: hollowed lobes in pairs along both sides, a raised midrib, five lobes rolling over
    forward as its tip. curl: how far the tip hangs out (share of h), lean: how far the leaf leans out below it, lobes: pairs of lobes."""
    ho, q, T = h*.84, curl*h*.5, w*.15; g = math.atan(2*lean*h/ho); rx = lambda a: math.radians(a)
    def path(t):                                    # the midrib, t 0..1 up the stem, 1..2 round the curl: y, z, angle from upright
        if t <= 1: return ho*t, lean*h*t*t, math.atan(2*lean*h*t/ho)
        b = (t-1)*rx(150); return ho+(h-ho)*math.sin(b), lean*h+q*(1-math.cos(b)), b+g*(2-t)
    def lobe(nm, t, x, l, wd, turn, tip, th=T):     # solid and dish, its foot on the midrib at t, `turn` degrees out to the side, bent forward by `tip`
        y, z, a = path(t); a += rx(tip); sa, ca, sb, cb = math.sin(a), math.cos(a), math.sin(rx(turn)), math.cos(rx(turn))
        X, Y, Z = (cb, -sb*ca, -sb*sa), (sb, cb*ca, cb*sa), (0, -sa, ca); rot = _euler([[X[i], Y[i], Z[i]] for i in range(3)]); m = {"mirror": "x"} if turn else {}
        put = lambda u, v: [round(p+Y[i]*u+Z[i]*v, 5) for i, p in enumerate((x, y, z))]
        return [ball(nm, put(l/2, 0), [wd, l, th], c, rotate=rot, **m), cyl(nm+"_groove", put(l*.54, th*.62), wd*.29, l*.86, c, rotate=rot, round=1, mode="sub", **m)]
    kids = [ball("web", [0, ho*.46, lean*h*.25], [w*.72, ho*1.1, T*1.1], c, rotate=[round(math.degrees(math.atan(lean*h/ho)), 2), 0, 0])]
    for i in reversed(range(lobes)):                # from the top down: each pair lies over the one above it
        t = .70*i/max(1, lobes-1); kids += lobe(f"lobe{i}", t+.02, w*.09, h*(.42-.02*i), w*.30, 46-5*i, 15)
    kids += lobe("tip_a", 1.02, w*.05, h*.28, w*.30, 62, 44, T*1.1)+lobe("tip_b", 1.15, w*.05, h*.32, w*.28, 28, 62, T*1.1)+lobe("tip", 1.25, 0, h*.32, w*.25, 0, 66, T*1.1)[:1]
    rib = [(0, path(t)[0], path(t)[1]+w*u, w*r) for t, u, r in ((0, .05, .078), (.45, .07, .075), (.85, .09, .070), (1.2, .06, .055))]
    return grp(n, [*kids, spl("midrib", rib, c)], at=at, **k)
def leaf_rows(n, r, H, c, bell, count=8, at=(0, 0, 0), low=.50, high=.80, **k):
    """Two rings of `count` acanthus leaves round a bell: the lower ones low*H high, the upper ones up to high*H, standing between them. bell(y) gives its radius."""
    w = 2*math.pi*r/count*1.22; y = .16*H
    return grp(n, [grp("upper", [grp("ring", [acanthus("leaf", w, high*H-y, c, lean=.20, curl=.30, lobes=3)], repeat=rad(count, bell(y)))], at=[0, y, 0], rotate=[0, 180/count, 0]),
                   grp("lower", [acanthus("leaf", w, low*H, c, lean=.15)], repeat=rad(count, r))], at=at, **k)
def corinthian_capital(n, r, c, a=None, h=None, at=(0, 0, 0), composite=False, **k):
    """Corinthian capital (composite=True: Composite): bell, two rings of eight acanthus leaves, corner scrolls on ribbons, small inner scrolls,
    horned abacus of half width a (default 1.85 r) with a flower on each side. Height h, default 2.5 r."""
    a = a or 1.85*r; h = h or 2.5*r; ar = r*.17; ab = h*.13; top = h-ab; B = top-ar
    bell = lambda y: r*(1.0+.34*(max(0, y)/B)**2.6)
    kids = [cyl("astragal", [0, ar/2, 0], r*1.14, ar, c, round=1), lathe("bell", [0, ar+B/2, 0], [[round(bell(B*i/8), 5), round(B*i/8-B/2, 5)] for i in range(9)], c),
            leaf_rows("leaves", r*1.0, B, c, bell, at=[0, ar, 0], **(dict(low=.45, high=.72) if composite else {}))]
    flower = lambda s, d: grp("flowers", [grp("f", [rosette("flower", s, r*.22, c, petals=8)], repeat=rad(4, d))], at=[0, top+ab*.30, 0])
    if composite:
        V = h*.185; ye = top-r*.50
        kids += [egg_ring("echinus", r*1.12, r*1.46, r*.34, 22, c, at=[0, ye, 0]), cyl("echinus_roll", [0, ye-r*.02, 0], r*1.20, r*.11, c, round=1), horned("web", a*.93, [(r*.20, 0)], c, dip=.22, chop=.24, at=[0, top-r*.17, 0]),
                 corner_scrolls("scrolls", a*1.29, V, r*.34, c, top)]
    else:
        V = h*.150
        kids += [corner_scrolls("scrolls", a*1.27, V, r*.30, c, top, stem=(r*1.05, ar+B*.50)), inner_scrolls("inner_scrolls", r*1.34, V*.74, r*.20, c, top-V*.08, ar+B*.55)]
    kids += [horned("abacus", a, [(ab*.42, a*.10), (ab*.16, a*.06), (ab*.42, 0)], c, at=[0, top, 0]), flower(ab*.68, a*.795)]
    return grp(n, kids, at=at, **k)


# ---- whole columns
def column(n, order, H, c, r0=R0, r1=R1, flutes=0, base=True, joints=0, eggs=0, detail=True, at=(0, 0, 0), **k):
    """Complete column of height H on `at`. order: "tuscan", "doric", "greek_doric", "ionic", "corinthian", "composite". A Corinthian capital costs a lot of render time:
    detail=False gives a plain bell with corner scrolls, for columns far off or in long rows."""
    cap = {"tuscan": lambda: doric_capital("capital", r1, c), "doric": lambda: doric_capital("capital", r1, c, eggs=eggs or 24, rosettes=8), "greek_doric": lambda: doric_capital("capital", r1, c, greek=True),
           "ionic": lambda: ionic_capital("capital", r1, c), "corinthian": lambda: corinthian_capital("capital", r1, c), "composite": lambda: corinthian_capital("capital", r1, c, composite=True)}[order]
    hc = {"tuscan": 1.5, "doric": 1.5, "greek_doric": 1.25, "ionic": 1.45, "corinthian": 2.5, "composite": 2.5}[order]*r1
    if not detail and order in ("corinthian", "composite"):
        cap = lambda: grp("capital", [cyl("astragal", [0, r1*.08, 0], r1*1.13, r1*.16, c, round=1), lathe("bell", [0, hc*.45, 0], [[r1*1.02, -hc*.45], [r1*1.12, -hc*.1], [r1*1.42, hc*.42]], c),
                                      corner_scrolls("scrolls", r1*2.35, hc*.16, r1*.32, c, hc*.87, stem=(r1*1.1, hc*.45)), horned("abacus", r1*1.85, [(hc*.06, r1*.16), (hc*.07, 0)], c, at=[0, hc*.87, 0])])
    b = 0 if not base or order == "greek_doric" else .9*r0; kids = [] if not b else [tuscan_base("base", r0, c)] if order == "tuscan" else [attic_base("base", r0, c)]
    sh = shaft("shaft", H-b-hc, r0, r1, c, flutes=flutes or (20 if order == "greek_doric" else 0), sharp=order == "greek_doric", plain=(-.1, -.1) if order == "greek_doric" else (.05, .05), joints=joints, at=[0, b, 0])
    x = cap(); x["at"] = [0, H-hc, 0]
    return grp(n, kids+[sh, x], at=at, **k)


# ---- walls: lists of shapes, so that openings can be cut after them
def _bond(nm, W, H, y0, course, length, z, joint, depth, c, mirror, off=0):
    """Joint cutters of a running bond on the faces z = +-z: beds, then the upright joints of the even and the odd courses."""
    m = round(H/course); h = H/m; nx = round(W/length); s = W/nx; e, o = (m+1)//2, m//2; k = []
    if m > 1: k.append(box(nm+"_beds", [0, y0+H/2, z], [W+.2, joint, 2*depth], c, repeat=lin(1, m-1, 1, 0, h, 0), mirror=mirror))
    k.append(box(nm+"_heads", [0, y0+h/2+(e-1)*h, z], [joint, h, 2*depth], c, repeat=lin(nx+1, e, 1, s, 2*h, 0), mirror=mirror))
    if o: k.append(box(nm+"_heads_odd", [0, y0+h*1.5+(o-1)*h, z], [joint, h, 2*depth], c, repeat=lin(nx, o, 1, s, 2*h, 0), mirror=mirror))
    return k, h, s
def brickwork(W, H, t, c=BRICK, y=0, course=.107, length=.5, joint=.018, depth=.022, sides=False, proud=10, seed=1):
    """LIST. Wall or pier body W x H x t of long flat Roman bricks from height y up, joints cut on both faces, ends flush so copies continue the bond.
    sides=True: joints on the x faces too (piers). proud: single bricks a little forward and lighter."""
    import random
    r = random.Random(seed); f, h, s = _bond("face", W, H, y, course, length, t/2, joint, depth, dark(c), "z"); out = [box("bricks", [0, y+H/2, 0], [W, H, t], c)]
    if sides:
        g, _, _ = _bond("side", t, H, y, course, length, W/2, joint, depth, dark(c), "z"); f = [*f, grp("side_joints", g, rotate=[0, 90, 0])]
    out.append(grp("joints", f, mode="sub")); m, nx = round(H/h), round(W/s); cells = [(i, j) for i in range(m) for j in range(nx-(i % 2)) if i % 2 or nx > 1]
    for q, (i, j) in enumerate(r.sample(cells, min(proud, len(cells)))):
        out.append(box(f"brick{q}", [-W/2+s*(j+.5+(.5 if i % 2 else 0)), y+h*(i+.5), r.choice([-1, 1])*(t/2-.03)], [s-joint, h-joint, .06+.016], BRICK_L if c == BRICK else c, round=.1))
    return out
def blockwork(W, H, t, c=TRAV, y=0, rows=5, per=3, margin=.045, proud=.028, joint=.014, sides=False):
    """LIST. Wall or pier of big squared blocks W x H x t: fine joints, a flat drafted margin round each block and a raised field. t is over the raised fields.
    Ends are flush and cut through the half blocks, so copies continue the bond. sides=True: worked on the x faces too."""
    b = t-2*proud; w = W-(2*proud if sides else 0); d = .02
    def face(nm, W_, z):
        f, h, s = _bond(nm, W_, H, y, H/rows, W_/per, z, joint, d, dark(c), "z"); e, o = (rows+1)//2, rows//2; q = lambda n_, nx, k, y0: box(nm+n_, [0, y0, z], [s-2*margin, h-2*margin, 2*proud], c, round=.35, mirror="z", repeat=lin(nx, k, 1, s, 2*h, 0))
        return f, [q("_field", per, e, y+h/2+(e-1)*h)]+([q("_field_odd", per+1, o, y+h*1.5+(o-1)*h)] if o else [])
    f, k = face("face", w, b/2); parts = [box("blocks", [0, y+H/2, 0], [w, H, b], c), grp("joints", f, mode="sub"), grp("fields", [*k, box("ends", [0, y+H/2, 0], [w, H, t], c, mode="intersect")])]
    if sides:
        f, k = face("side", b, w/2); parts += [grp("side_joints", f, rotate=[0, 90, 0], mode="sub"), grp("side_fields", [*k, box("ends", [0, y+H/2, 0], [b, H, W], c, mode="intersect")], rotate=[0, 90, 0])]
    return parts


# ---- arches
def arch_ring(n, ri, ro, depth, c, stones=11, key=1.0, steps=2, at=(0, 0, 0), **k):
    """Half ring of wedge stones round `at` (the middle of its flat foot), inner radius ri, outer ro, both faces +-z alike. stones: an odd number.
    steps: flat bands stepping forward outward, under a roll and an outer lip (0: plain). key: size of the keystone, 0 for none. The band next to the opening is `depth` thick,
    the outer lip depth + .2*(ro-ri)."""
    w = ro-ri; g = w*.07; kids = []; lip = w*.20 if steps else 0
    tube = lambda nm, r, t, cc=c, **q: cyl(nm, [0, 0, 0], r, t, cc, axis="z", **q)
    if steps:
        for i in range(steps): kids.append(tube(f"band{i}", ro, depth) if i == 0 else grp(f"step{i}", [tube("o", ro, depth+2*g*i*.5), tube("i", ri+w*.72*i/steps, 9, mode="sub")]))
        roll = w*.12; zr = depth/2+g*.5*(steps-1)
        kids += [grp("roll", [{"name": "ring", "preset": "torus", "at": [0, 0, zr], "major": ri+w*.76, "minor": roll/2, "axis": "z", "color": c, "mirror": "z"}]), grp("lip", [tube("o", ro, depth+lip), tube("i", ro-w*.18, 9, mode="sub")])]
    else: kids.append(tube("ring", ro, depth))
    kids += [tube("opening", ri, 9, mode="sub"), grp("joints", [box("joint", [0, 0, 0], [.012, w*3, 9], dark(c), repeat=rad(2*stones, (ri+ro)/2, "z"))], rotate=[0, 0, 90/stones], mode="seam", blend=.012),
             box("upper_half", [0, 2*ro, 0], [5*ro, 4*ro, 9], c, mode="intersect")]
    if key:
        a = math.pi/stones; hk = w*(1.16+.10*key); y = ri-w*.05+hk/2; wt = 2*(ri+w*1.1)*math.tan(a/2)*1.12; wb = 2*(ri-w*.05)*math.tan(a/2)*1.12
        cut = [grp(f"cheek{i}", [box("half", [sg*2, 0, 0], [4, 9, 9], c)], at=[sg*(wt+wb)/4, 0, 0], rotate=[0, 0, -sg*math.degrees(math.atan((wt-wb)/2/hk))], mode="sub") for i, sg in enumerate((1, -1))]
        kids.append(grp("keystone", [box("stone", [0, 0, 0], [wt*1.5, hk, depth+lip+w*.22], c), *cut, box("sunk", [0, 0, depth/2+lip/2+w*.11], [wb*.5, hk*.72, w*.10], dark(c), mode="seam", blend=.008, mirror="z")], at=[0, y, 0]))
    return grp(n, kids, at=at, **k)


# ---- roofs
def tile_roof(n, W, D, H, c=TERRA, c2=TERRA_L, pitch=.5, row=.44, t=.045, antefix=True, at=(0, 0, 0), **k):
    """One straight slope of flat tiles (tegulae) with half round cover tiles (imbrices) over their joints, facing +z: W along x, its ridge line at y = H, z = 0,
    its eave at y = 0, z = D (tiles lie on that plane). Copies continue sideways at W, a multiple of `pitch`. antefix: a palmette closes each cover tile at the eave.
    mirror="z" gives the other slope. Put boards and rafters under it and a ridge on it yourself (ridge_tiles)."""
    l = math.hypot(D, H); a = math.degrees(math.atan2(H, D)); nx = round(W/pitch); p = W/nx; m = round(l/row); s = l/m; r = p*.175   # frame: y up the slope, z out of the roof
    tile = grp("tile_row", [box("pans", [0, 0, t/2], [W, s*1.10, t], c), box("flanges", [0, 0, t*1.05], [r*3.1, s*1.10, t*1.3], c, repeat=lin(nx, sx=p)),
                            cyl("covers", [0, 0, t*.9], r, s*1.12, c2, repeat=lin(nx, sx=p)), cyl("collars", [0, -s*.49, t*.9], r*1.13, s*.14, c2, repeat=lin(nx, sx=p))], rotate=[-math.degrees(math.atan(t*.85/s)), 0, 0])
    kids = [grp("rows", [tile], at=[0, l/2, 0], repeat=lin(1, m, 1, 0, s, 0)), box("under", [0, l/2, -.5], [W+1, 2*l, 1.0], c, mode="sub"), box("ends", [0, l/2, 0], [W, l, 2], c, mode="intersect")]
    slope_ = grp("slope", kids, at=[0, 0, D], rotate=[a-90, 0, 0])
    out = [slope_]
    if antefix: out.append(grp("antefixes", [palmette("antefix", p*.56, p*.66, .08, c2, pairs=2, scrolls=False)], at=[0, 0, D-.012], repeat=lin(nx, sx=p)))
    return grp(n, out, at=at, **k)
def ridge_tiles(n, W, r, c=TERRA_L, pitch=.5, at=(0, 0, 0), **k):
    """Row of half round ridge tiles along x with overlapping collars, `at` the middle of the ridge line."""
    m = round(W/pitch); p = W/m
    return grp(n, [cyl("ridge", [0, 0, 0], r, W, c, axis="x"), grp("collars", [cyl("collar", [0, 0, 0], r*1.13, p*.2, c, axis="x")], repeat=lin(m, sx=p)), box("ends", [0, 0, 0], [W, 9, 9], c, mode="intersect")], at=at, **k)


# ---- small parts
def baluster(n, h, r, c, at=(0, 0, 0), **k):
    """Turned baluster h high, belly radius r, with a square block at foot and head."""
    b = h*.10; H = h-2*b; pts = [(.62, 0), (.95, .05), (.60, .12), (.72, .17), (1, .30), (.92, .42), (.60, .62), (.42, .80), (.44, .86), (.78, .92), (.60, 1)]
    return grp(n, [lathe("body", [0, h/2, 0], [[round(r*x, 5), round(H*(y-.5), 5)] for x, y in pts], c), box("foot", [0, b/2, 0], [2*r, b, 2*r], c, round=.06), box("head", [0, h-b/2, 0], [2*r, b, 2*r], c, round=.06)], at=at, **k)
def coffer(n, a, d, c, steps=((.80, .45), (.52, .85)), eggs=11, flower=True, at=(0, 0, 0), **k):
    """Square coffer of side a facing +z, its front frame at z = d, its back flat on z = 0: stepped square recesses (side as a share of a, depth as a share of d),
    egg-and-dart round the first step, a rosette in the middle. Turn it with rotate=[90, 0, 0] to face down from a ceiling (then its frame is at y = -d)."""
    kids = [box("slab", [0, 0, d/2], [a, a, d], c)]; z = d
    for i, (s, q) in enumerate(steps):
        z = d*(1-q); kids.append(box(f"recess{i}", [0, 0, z+d/2], [a*s, a*s, d], c, mode="sub"))
        kids.append(box(f"bead{i}", [0, 0, (d*(1-steps[i-1][1]) if i else d)], [a*(s+.05), a*(s+.05), 1], dark(c), mode="seam", blend=a*.006))
    s, q = steps[0]; h = a*.075
    if eggs:                                        # four mitred runs, each band's top against the frame
        w = a*s; kids.append(grp("eggs", [grp("side", [egg_dart("run", w, eggs, h, d*q*.55, c, at=[0, w/2-h, 0]), box("mitre", [0, w*.7071, 0], [w, w, 9], c, mode="intersect", rotate=[0, 0, 45])], rotate=[0, 0, 0])], at=[0, 0, d*(1-q)-.004], repeat=rad(4, 0, "z")))
        kids.append(box("corner", [w/2-h*.6, w/2-h*.6, d*(1-q)+d*q*.30], [h*1.2, h*1.2, d*q*.62], c, round=.1, mirror="xy")); kids.append(ball("corner_boss", [w/2-h*.6, w/2-h*.6, d*(1-q)+d*q*.62], [h*.7, h*.7, d*q*.3], c, mirror="xy"))
    if flower: kids.append(rosette("rosette", a*steps[-1][0]*.38, d*.42, c, at=[0, 0, d*(1-steps[-1][1])-.004], petals=8))
    return grp(n, kids, at=at, **k)
