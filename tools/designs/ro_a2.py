"""Second Roman batch: redone keystone, flat arch, rubble and ruined walls, antefix; roofs, floors, town pieces, pedestal, steps.
python tools/designs/ro_a2.py [name ...]   Writes candidates/cNN.json (keeps the number it used before, in _scratch/ro_a2/nums.json)."""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from classical_kit import *
from sdfkit import almond
NUMS = ROOT / "_scratch/ro_a2/nums.json"
D, DESIGNS = "roman/architecture/", {}
ENDS = {"left": {"joins": "wall", "at": [-1.5, 0, 0], "dir": [-1, 0, 0]}, "right": {"joins": "wall", "at": [1.5, 0, 0], "dir": [1, 0, 0]}}
BAS, BAS_L, BAS_D, MORT, BRONZE = "#74767c", "#83858c", "#55575d", "#a89a7e", "#8a6d3a"


def save(path, about, is_, aka, layers, mats, mount="ground", **extra):
    d = ROOT / D / path; nums = json.loads(NUMS.read_text()) if NUMS.exists() else {}
    if path not in nums:
        nums[path] = "c%02d" % (max([0]+[int(p.stem[1:]) for p in (d / "candidates").glob("c*.json")])+1); NUMS.parent.mkdir(exist_ok=True); NUMS.write_text(json.dumps(nums, indent=1))
    tags = {"schema": 1, "is": is_, "aka": aka, "style": ["classical"], "setting": ["town"], "mount": mount,
            "layers": {k: v if isinstance(v, dict) else {"material": v} for k, v in mats.items()}, **extra}
    (d / "candidates").mkdir(exist_ok=True)
    (d / "candidates" / f"{nums[path]}.json").write_text(json.dumps({"about": about, "tags": tags, "layers": layers}, indent=1), encoding="utf-8"); print(D+path+":"+nums[path])
def design(path):
    def f(fn): DESIGNS[path.split("/")[-1]] = lambda: save(path, **fn()); return fn
    return f
def one(about, is_, aka, shapes, m, **k):
    n = m.capitalize(); return dict(about=about, is_=is_, aka=aka, layers=[L(n, shapes, .8 if m == "travertine" else .45)], mats={n: m if m == "travertine" else {"material": m, "finish": ["carved"]}}, **k)
def bound(n, shapes, lo, hi, c):
    """Clip to the real box, so that cutters do not count into the size."""
    return grp(n, [*shapes, box("clip", [(a+b)/2 for a, b in zip(lo, hi)], [b-a for a, b in zip(lo, hi)], c, mode="intersect")])


def volute(n, cx, cy, z, R, c, turns=1.55, t=.0105, lead=(), hand=1, **k):
    """A spiral of round tube standing free on the ground behind it, so the turns read. hand=1 winds clockwise from the top (right side)."""
    pts = [(cx+hand*x, cy+y) for x, y in spiral(R, R*.30, turns, step=36)]
    line = [(x, y, z, t) for x, y in lead]+[(x, y, z, t) for x, y in pts]
    return grp(n, [spl("turns", line, c), ball("eye", [pts[-1][0], pts[-1][1], z], [t*2.6]*3, c)], **k)


# ---- convex fitted stones
def voronoi(pts, i, lo, hi):
    """Cell of pts[i] inside the rectangle lo..hi: a polygon (list of points, anticlockwise)."""
    poly = [(lo[0], lo[1]), (hi[0], lo[1]), (hi[0], hi[1]), (lo[0], hi[1])]; p = pts[i]
    for j, q in enumerate(pts):
        if j == i or math.dist(p, q) > 1.8: continue
        n = (q[0]-p[0], q[1]-p[1]); m = ((p[0]+q[0])/2, (p[1]+q[1])/2); f = lambda a: (a[0]-m[0])*n[0]+(a[1]-m[1])*n[1]; out = []
        for a, b in zip(poly, poly[1:]+poly[:1]):
            fa, fb = f(a), f(b)
            if fa <= 0: out.append(a)
            if fa*fb < 0: t = fa/(fa-fb); out.append((a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t))
        poly = out
        if not poly: break
    return poly
def stone(nm, poly, z0, z1, gap, c, rnd=0, bev=0):
    """Prism of a convex polygon in x, y from z0 to z1, shrunk by gap/2 all round."""
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    kids = [box("block", [(min(xs)+max(xs))/2, (min(ys)+max(ys))/2, (z0+z1)/2], [max(xs)-min(xs)-gap, max(ys)-min(ys)-gap, z1-z0], c, round=rnd)]
    for j, (a, b) in enumerate(zip(poly, poly[1:]+poly[:1])):
        ex, ey = b[0]-a[0], b[1]-a[1]; l = math.hypot(ex, ey)
        if l < .02: continue
        nx, ny = ey/l, -ex/l; out = .2-gap/2
        kids.append(box(f"e{j}", [(a[0]+b[0])/2+nx*out, (a[1]+b[1])/2+ny*out, (z0+z1)/2], [l+.4, .4, z1-z0+.1], c, rotate=[0, 0, round(math.degrees(math.atan2(-nx, ny)), 2)], mode="sub", **(dict(blend=bev, chamfer=True) if bev else {})))
    return grp(nm, kids)
def spread(r, n, lo, hi, dmin, seeds=()):
    """n points in the rectangle, no two nearer than a random distance from dmin (mixed sizes)."""
    pts = list(seeds)
    for _ in range(20000):
        if len(pts) >= n: break
        p = (r.uniform(lo[0], hi[0]), r.uniform(lo[1], hi[1])); d = r.uniform(*dmin)
        if all(math.dist(p, q) > d for q in pts): pts.append(p)
    return pts
def flat(n, kids, **k):
    """Shapes drawn in x, y with height along z, laid on the ground: x stays, y goes to -z, z goes up."""
    return grp(n, kids, rotate=[-90, 0, 0], **k)


@design("arches/keystone_carved")
def _():
    c = TRAV; H = .68; wb, wt = .19, .27; d = .22
    ang = math.degrees(math.atan((wt-wb)/H))
    def trap(nm, inset, z0, z1, col, **k):
        side = lambda i, sg: grp(f"cheek{i}", [box("half", [sg*.2, 0, 0], [.4, 1.2, .9], col)], at=[sg*((wt+wb)/2-inset), H/2, 0], rotate=[0, 0, -sg*ang], mode="sub")
        return grp(nm, [box("slab", [0, H/2, (z0+z1)/2], [2*wt+.04, H-2*inset, z1-z0], col), side(0, 1), side(1, -1)], **k)
    stone_ = grp("Stone", [trap("block", 0, 0, d, c), trap("panel", .052, d-.035, d+.06, deep(c), mode="sub"), box("cap", [0, H-.025, d/2+.006], [2*wt+.012, .05, d+.012], c, round=.1)])
    z = d-.030
    def lobe(nm, pts, **k):
        """A leaf lobe: (x, y, radius) from the stem to the tip, flattened in front, one groove along it."""
        return grp(nm, [spl("blade", [(x, y, z, r) for x, y, r in pts], c),
                        box("flat", [0, .35, z-.02], [.5, .7, .065], c, mode="intersect"),
                        spl("vein", [(x, y, z+.018, .010) for x, y, _ in pts[:-1]], c, mode="sub")], **k)
    leaf_ = [lobe(f"lobe{i}", [(.006, y, .016), (.05, y+.045, .029), (x, y+rise, .030), (x+.026, y+rise-.028, .012)], mirror="x")
             for i, (y, x, rise) in enumerate(((.215, .100, .062), (.30, .105, .078), (.385, .090, .085), (.455, .062, .085)))]
    leaf_ += [lobe("top", [(0, .47, .016), (0, .525, .040), (0, .565, .028), (0, .592, .010)]),
              spl("stem", [(0, .14, z+.004, .020), (0, .30, z+.008, .016), (0, .48, z+.006, .011)], c),
              box("band", [0, .195, z+.016], [.085, .032, .036], c, round=.3)]
    scr = [volute("scroll", .062, .125, z+.006, .056, c, lead=[(.008, .185), (.035, .186)], mirror="x"), ball("foot_bud", [0, .112, z], [.04, .075, .04], c)]
    return one("Mass: a wedge block .54 wide at the top, .38 at the foot and .68 high, back flat on z = 0, with a sunk panel. In it one acanthus leaf of four pairs of pointed lobes fanning from a stem, their tips turned down, each with its vein cut, over a band and two true spiral scrolls.",
        "keystone", ["carved keystone", "arch stone", "voussoir", "acanthus keystone"], [bound("Keystone", [stone_, grp("Relief", leaf_+scr)], (-.285, 0, 0), (.285, .682, .27), c)], "travertine", mount="wall")


RI, RO, TH = 1.375, 1.875, 28.7
def sector(nm, a0, a1, ri, ro, depth, c, **k):
    cut = lambda i, a, sg: grp(f"end{i}", [box("half", [sg*1.1, 0, 0], [2.2, 4.4, 1.4], c)], rotate=[0, 0, a], mode="sub")
    return grp(nm, [cyl("o", [0, 0, 0], ro, depth, c, axis="z", **k), cyl("i", [0, 0, 0], ri, depth+1, c, axis="z", mode="sub"), cut(0, a1, -1), cut(1, a0, 1)])

@design("arches/arch_segment_stone")
def _():
    c = TRAV; Y = -RI*math.cos(math.radians(TH)); w = 2*TH/3; blocks = []; r = random.Random(9)
    polar = lambda a, rr, z: [-rr*math.sin(math.radians(a)), rr*math.cos(math.radians(a)), z]
    for i, col in enumerate((TRAV, TRAV_L, TRAV)):
        a0 = -TH+w*i; a1 = a0+w
        kids = [sector("body", a0+.2, a1-.2, RI, RO+(.014 if i == 1 else 0), .50+.008*i, col)]
        # broken corners and nicks along the edges: tilted cubes biting off the arris
        spots = [(a0, RO), (a1, RI), (r.uniform(a0, a1), RO), (a0 if i else a1, r.uniform(RI+.1, RO-.1)), (r.uniform(a0+3, a1-3), RI)]
        for j, (a, rr) in enumerate(spots):
            for face in ((1,) if j > 1 else (1, -1)):
                s = r.uniform(.045, .08) if j < 2 else r.uniform(.03, .055)
                kids.append(box(f"chip{j}{face}", polar(a, rr, face*(.26+s*.18)), [s*1.5, s, s], col, rotate=[r.randint(25, 60), r.randint(25, 60), r.randint(0, 80)], mode="sub"))
        blocks.append(grp(f"Block{i}", kids))
    core = sector("core", -TH+2, TH-2, RI+.05, RO-.05, .42, dark(c))
    body = grp("Blocks", [core, grp("stones", blocks)])
    return one("Mass: a low segmental ring, intrados radius 1.375 over 57 degrees: three plain wedge stones with radial ends and tight joints, the middle one a shade lighter and a little proud, corners and edges chipped. Span 1.32 at the springing, .5 deep. Stands on its two springing corners; goes over a door or window.",
        "arch", ["flat arch", "lintel", "segmental arch", "voussoirs", "stone lintel"], [bound("Arch", [grp("ring", [body], at=[0, Y, 0])], (-.93, -.01, -.29), (.93, .75, .29), c)], "travertine", mount="surface")


@design("walls/wall_rubble")
def _():
    r = random.Random(5); cols = ["#a99c86", "#968c7c", "#b8a98c", "#a8957a", "#c0b49c", "#8e877a"]
    lo, hi = (-1.5, 0), (1.5, 3.0); stones = []
    pts = spread(r, 70, lo, hi, (.24, .46))
    for i, p in enumerate(pts):
        poly = voronoi(pts, i, lo, hi)
        if len(poly) < 3: continue
        stones.append(stone(f"s{i}", poly, .13, .235+r.uniform(0, .022), .022, r.choice(cols), rnd=.45, bev=.045))
    st = grp("Stones", [grp("face", stones, mirror="z")])
    core = box("core", [0, 1.497, 0], [2.996, 2.99, .40], "#77705f")
    return dict(about="Mass: a mortar core .4 thick faced on both sides with irregular field stones of mixed sizes fitted to one another, no courses, sandy greys, each with its own face depth and bevelled edges. 3 x 3 x .5 m; stones at the ends and top are cut off flush, so it repeats in a row.",
        is_="wall", aka=["rubble wall", "stone wall", "field stone wall", "cobble wall"], layers=[L("Limestone", [bound("Faces", [st], (-1.5, 0, -.265), (1.5, 3.0, .265), cols[0])], .95), L("Mortar", [core], .98)], mats={"Limestone": "limestone", "Mortar": "mortar"}, sockets=ENDS)


def shard(n, x, y, s, a, c, z):
    """A three-cornered prism: unions of them give jagged, straight-edged breaks."""
    return grp(n, [S("polygon", "tri", [0, 0, 0], [2*s, 2*s, .15], c, points=3, axis="z")] if False else [S("polygon", "tri", [0, 0, 0], [2*s, .15, 2*s], c, points=3, axis="z")], at=[x, y, z], rotate=[0, 0, a])

@design("walls/wall_ruined")
def _():
    r = random.Random(8); PL = "#d6cab0"
    top = [(-1.6, 2.90), (-1.27, 2.93), (-1.10, 2.62), (-.86, 2.70), (-.70, 2.34), (-.55, 2.42), (-.28, 2.04), (-.05, 2.22), (.12, 1.98), (.35, 2.08), (.46, 2.44), (.70, 2.36), (.84, 2.68), (1.02, 2.55), (1.22, 2.88), (1.60, 2.80)]
    def breaks(col, dy):
        kids = []
        for i, ((x0, y0), (x1, y1)) in enumerate(zip(top, top[1:])):
            a = math.atan2(y1-y0, x1-x0); l = math.hypot(x1-x0, y1-y0)
            kids.append(box(f"over{i}", [(x0+x1)/2-math.sin(a)*.7, (y0+y1)/2+math.cos(a)*.7+dy, 0], [l+.03, 1.4, .8], col, rotate=[0, 0, round(math.degrees(a), 2)]))
        kids += [box(f"peak{i}", [x, y+.6+dy, 0], [.22, 1.2, .8], col) for i, ((_, ya), (x, y), (_, yb)) in enumerate(zip(top, top[1:], top[2:])) if y >= ya and y >= yb]
        kids.append(box("cap", [0, 3.3+dy*0, 0], [3.4, .8, .8], col))
        kids.append(box("sliver", [-.92, 2.80+dy, 0], [.24, .26, .8], col, rotate=[0, 0, 12]))
        return grp("Break", kids, mode="sub")
    brick = grp("Body", [grp("courses", brickwork(3, 3, .46, proud=8, seed=4, course=.10, length=.42)), breaks(BRICK_D, 0)])
    def patch(nm, x, y, R, face):
        kids = [shard("a", x, y, R*.75, r.randint(0, 119), PL, face*.3), shard("b", x+R*.3, y+R*.1, R*.65, r.randint(0, 119), PL, face*.3)]
        for i in range(7):
            a = i*.9+r.uniform(-.3, .3)
            kids.append(shard(f"t{i}", x+R*.62*math.cos(a), y+R*.5*math.sin(a), R*r.uniform(.22, .48), r.randint(0, 119), PL, face*.3))
        return grp(nm, kids)
    holes = [patch(f"p{i}", *h) for i, h in enumerate(((-1.35, .30, .62, 1), (1.20, .95, .55, 1), (1.42, .45, .40, 1), (-.15, 1.75, .30, 1), (.45, .12, .30, 1), (-1.40, 2.05, .32, 1),
                                                       (1.30, .35, .55, -1), (-.80, 1.35, .48, -1), (.40, 1.95, .34, -1), (-1.35, .2, .30, -1)))]
    skin = grp("Plaster", [box("coat", [0, 1.5, 0], [3, 3, .50], PL), box("hollow", [0, 1.5, 0], [3.2, 3.2, .455], PL, mode="sub"), grp("Fallen", holes, mode="sub"), breaks(PL, -.07)])
    fit = lambda n, s, z, col: bound(n, [s], (-1.5, 0, -z), (1.5, 3.0, z), col)
    return dict(about="Mass: a brick wall .46 thick with its joints, plastered on both faces. The top is broken along an irregular jagged line, lowest near the middle; the plaster has broken away along straight, angular edges and shows the courses. 3 x 3 x .5 m, ends flush and square for wall sockets.",
        is_="wall", aka=["broken wall", "ruined wall", "ruin", "crumbling wall", "plaster wall"], layers=[L("Brick", [fit("Brickwork", brick, .24, BRICK)], .9), L("Plaster", [fit("Coat", skin, .25, PL)], .85)],
        mats={"Brick": "brick", "Plaster": {"material": "plaster", "condition": ["broken"]}}, sockets=ENDS)


def antefix_slab(c, d):
    a, sp, top = .165, .19, .43; rise = top-sp; off = (rise*rise-a*a)/(2*a); R = off+a
    def arch_(nm, z0, z1, grow, col, **k):
        t = z1-z0; z = (z0+z1)/2
        cap = grp("cap", [cyl("l", [off, sp, z], R+grow, t, col, axis="z"), cyl("r", [-off, sp, z], R+grow, t, col, axis="z", mode="intersect"), box("up", [0, sp+.3, z], [1, .6, t+.01], col, mode="intersect")])
        return grp(nm, [cap, box("low", [0, (sp+.03)/2, z], [2*(a+grow), sp-.02, t], col)], **k)
    return [grp("Slab", [arch_("ground", 0, d, 0, c), arch_("sink", d-.014, d+.2, -.018, "#8e4830", mode="sub")]), box("foot", [0, .022, d*.75], [.385, .044, d*1.5+.012], c, round=.08)]

@design("roofs/antefix_palmette")
def _():
    c, hi, d = TERRA, TERRA_L, .045; y0 = .14; petals = []
    for i, (ang, ln, wd) in enumerate(((0, .262, .055), (20, .212, .048), (41, .172, .045), (63, .155, .042), (86, .14, .036))):
        p = [ball("loop", [0, ln-ln*.36, d-.008], [wd, ln*.74, .040], hi), ball("dish", [0, ln-ln*.35, d+.015], [wd*.46, ln*.56, .026], c, mode="sub"), spl("stem", [(0, .02, d-.008, .008), (0, ln*.35, d-.006, .010)], hi)]
        g = grp(f"petal{i}", p, at=[0, y0, 0], rotate=[0, 0, -ang]); petals.append(g if not ang else grp(f"pair{i}", [g], mirror="x"))
    fan = [ball("heart", [0, y0-.01, d-.004], [.062, .09, .045], hi), ball("bud", [0, .07, d-.008], [.034, .07, .034], hi)]
    scr = [volute("scroll", .088, .100, d-.002, .058, hi, turns=1.6, t=.0105, lead=[(.008, .085), (.03, .145)], mirror="x"), box("tie", [0, .108, d], [.05, .024, .024], hi, round=.3)]
    return dict(about="Mass: a terracotta slab with a pointed round head, sunk inside a raised rim, on a foot strip. In raised relief a fan of nine looped petals from a heart leaf over two true spiral scrolls, their tubes standing free of the ground so every turn shows. Back flat on z = 0: it closes a cover tile at the eave.",
        is_="antefix", aka=["palmette antefix", "roof ornament", "tile end", "acroterion"], layers=[L("Terracotta", [*antefix_slab(c, d), grp("Relief", petals+fan+scr)], .85)], mats={"Terracotta": "terracotta"}, mount="roof")

@design("roofs/antefix_rosette")
def _():
    c, hi, d = TERRA, TERRA_L, .045
    fl = [rosette("flower", .128, .055, hi, at=[0, .225, d-.018], petals=16), grp("eye", [{"name": "ring", "preset": "torus", "major": .028, "minor": .008, "axis": "z", "color": hi}], at=[0, .225, d+.026]), ball("seed", [0, .225, d+.022], [.034, .034, .028], c)]
    sprig = [spl(f"leaf{i}", [(.095, .082, d-.012, .010), ((.095+x)/2, (.082+y)/2, d-.010, .015), (x, y, d-.012, .010)], hi, mirror="x") for i, (x, y) in enumerate(((.142, .110), (.140, .066), (.062, .060)))]
    return dict(about="Mass: a terracotta slab with a pointed arch outline, sunk inside a raised rim, on a foot strip. A rosette of two rings of sixteen dished petals round a ringed boss, a three-leaved sprig in each lower corner. Back flat on z = 0: it closes a cover tile at the eave.",
        is_="antefix", aka=["rosette antefix", "roof ornament", "tile end", "flower tile"], layers=[L("Terracotta", [*antefix_slab(c, d), grp("Relief", fl+sprig)], .85)], mats={"Terracotta": "terracotta"}, mount="roof")


@design("roofs/acroterion_corner")
def _():
    c = MARBLE; ang = 20; t = math.tan(math.radians(ang)); ya = .43; X = .55; d = .12
    prof = [("f", .045, 0), ("o", .035, 0, .025), ("f", .055, .045), ("h", .03, .045, .065), ("f", .022, .065)]; h = height(prof); ln = X/math.cos(math.radians(ang))+.12
    rake = grp("right", [grp("turn", [run("rake", ln+.1, prof, c, d, at=[ln/2-.05, -h, 0], mirror="z")], at=[0, ya, 0], rotate=[0, 0, -ang]), box("half", [X/2, .3, 0], [X, .6, .5], c, mode="intersect")], mirror="x")
    tymp = grp("tympanum", [box("wall", [0, .2, 0], [2*X-.06, .4, 2*d-.05], c), grp("above", [grp("turn", [box("cut", [.4, .4-h*.6, 0], [1.2, .8, .6], c)], at=[0, ya, 0], rotate=[0, 0, -ang])], mirror="x", mode="sub")])
    base = box("base", [0, .022, 0], [2*X, .044, 2*d+.10], c, round=.04)
    block = box("block", [0, ya-.005, 0], [.34, .07, .17], c, round=.08)
    pal = grp("Palmette", [grp("two", [palmette("p", .46, .55, .065, c, pairs=4, scrolls=False)], mirror="z")], at=[0, ya+.02, 0])
    scr = grp("Scrolls", [volute("scroll", .205, ya+.055, 0, .085, c, turns=1.5, t=.022, lead=[(.04, ya+.05), (.10, ya+.145)], mirror="x")])
    return one("Mass: the head of a gable: two raking cornices meeting in a mitre over a small triangular wall on a flat bed, a block at the apex, on it a standing palmette worked on both faces between two true spiral scrolls that rest on the cornice.",
        "acroterion", ["gable ornament", "palmette", "roof ornament", "temple roof finial"], [bound("Acroterion", [base, tymp, rake, block, scr, pal], (-X, 0, -.19), (X, 1.05, .19), c)], "marble", mount="roof")


@design("roofs/tile_tegula")
def _():
    c = TERRA; W, l = .50, .55
    pan = box("pan", [0, .0225, 0], [W, .045, l], c, round=.04)
    fl = box("flange", [W/2-.028, .045, 0], [.056, .08, l], c, round=.12, mirror="x")
    body = grp("Tile", [pan, fl, box("head", [0, .05, -l/2+.022], [W-.10, .03, .044], c, round=.15),
                        box("hollow", [0, .058, .02], [W-.13, .04, l-.10], c, mode="sub", blend=.006),
                        cyl("nails", [.09, .03, -l/2+.085], .011, .2, TERRA_D, mode="sub", mirror="x"),
                        box("notch", [W/2, 0, l/2], [.07, .07, .14], TERRA_D, mode="sub", mirror="x"),
                        box("step", [W/2-.02, .10, -l/2], [.08, .07, .13], c, mode="sub", mirror="x")])
    return dict(about="Mass: a flat pan .5 x .55 with a raised flange down each side, the kit roof's tile: a head ledge and two nail holes at the upper end, the lower corners notched underneath and the flanges stepped at the head so tiles lap. Lies flat, foot to +z.",
        is_="tile", aka=["roof tile", "tegula", "flat tile", "terracotta tile"], layers=[L("Terracotta", [bound("Tegula", [body], (-.25, 0, -.275), (.25, .09, .275), c)], .85)], mats={"Terracotta": "roof_tile"}, mount="surface")

@design("roofs/tile_imbrex")
def _():
    c = TERRA_L; l = .55
    half = grp("Tile", [lathe("outer", [0, 0, 0], [[.0925, -l/2], [.074, l/2]], c, axis="z"), lathe("inner", [0, 0, 0], [[.072, -l/2-.02], [.054, l/2+.02]], TERRA, axis="z", mode="sub"),
                        box("lower", [0, -.15, 0], [.3, .3, .7], c, mode="sub")])
    return dict(about="Mass: a tapering half round cover tile .55 long, radius .09 at one end to .074 at the other, 2 cm thick, lying on its two edges. It covers the joint between two tegulae and laps over the next.",
        is_="tile", aka=["roof tile", "imbrex", "half round tile", "cover tile"], layers=[L("Terracotta", [bound("Imbrex", [half], (-.095, 0, -l/2), (.095, .095, l/2), c)], .85)], mats={"Terracotta": "roof_tile"}, mount="surface")


HEX_UP = 0      # set by the preview run to look at the underside from above
@design("ceilings/coffer_hexagonal")
def _():
    c = MARBLE; R, d = .75, .24
    hexa = lambda n, r, z0, z1, col, **k: grp(n, [S("polygon", "hex", [0, 0, 0], [2*r, z1-z0, 2*r], col, points=6, axis="z")], at=[0, 0, (z0+z1)/2], rotate=[0, 0, HEX_ROT], **k)
    kids = [hexa("slab", R, 0, d, c), hexa("recess0", .60, d*.45, d*1.5, c, mode="sub"), hexa("recess1", .38, d*.14, d*1.5, c, mode="sub")]
    def ring_(nm, r, z, h, out, n):
        ap = r*math.cos(math.pi/6)
        def half(j, sg):
            a = 60*sg
            return grp(f"mitre{j}", [box("h", [-.5*sg*0, -.5, 0], [2, 1, 1], c)], rotate=[0, 0, a], mode="intersect")
        wedge = [grp(f"mitre{j}", [box("h", [0, .5, 0], [2, 1, 1], c)], rotate=[0, 0, sg*60], mode="intersect") for j, sg in enumerate((1, -1))]
        side = grp("side", [egg_dart("run", 2*(ap-h*.5)*math.tan(math.pi/6), n, h, out, c, at=[0, ap-h, 0]), *wedge])
        return grp(nm, [side], at=[0, 0, z], repeat=rad(6, 0, "z"))
    kids += [ring_("eggs_outer", .60, d*.45-.004, .10, .06, 7), ring_("eggs_inner", .38, d*.14-.004, .07, .045, 5),
             rosette("flower", .12, .075, c, at=[0, 0, d*.14-.006], petals=12)]
    g = grp("Coffer", kids, at=[0, d, 0], rotate=[90, 0, 0]) if not HEX_UP else grp("Coffer", kids, rotate=[-90, 0, 0])
    return one("Mass: one hexagonal slab, 1.5 m across its corners. Cut: two stepped hexagonal recesses, egg-and-dart round each in six mitred runs, a rosette in the middle. Faces down, its frame on y = 0, its back flat for the ceiling; hexagons tile edge to edge.",
        "coffer", ["hexagonal coffer", "ceiling panel", "ceiling tile", "honeycomb ceiling"], [g], "marble", mount="ceiling")


@design("floors/floor_travertine")
def _():
    r = random.Random(3); slabs = []
    for i, ws in enumerate(((1.25, .95, .80), (.80, 1.05, 1.15), (1.05, 1.20, .75))):
        x = -1.5
        for j, w in enumerate(ws):
            col = r.choice([TRAV, TRAV_L, "#c3b08c"]); z = -1.0+i; h = .12-r.uniform(0, .006)
            kids = [box("slab", [x+w/2, h/2, z], [w-.024, h, .976], col, round=.045)]
            for k in range(2):
                sx, sz = r.choice([-1, 1]), r.choice([-1, 1]); s = r.uniform(.035, .06)
                kids.append(box(f"chip{k}", [x+w/2+sx*(w/2-.01), h+.008, z+sz*.49], [s, s*.7, s*1.3], col, rotate=[r.randint(20, 45), r.randint(20, 70), r.randint(20, 45)], mode="sub"))
            slabs.append(grp(f"slab{i}{j}", kids)); x += w
    return dict(about="Mass: nine travertine slabs of unequal length in three rows of 1 m, 12 cm thick, on a mortar bed seen in the open joints, corners chipped. 3 x 3 m with straight edges and half a joint all round: tiles in both directions.",
        is_="floor", aka=["stone floor", "travertine floor", "paving", "flagstones"], layers=[L("Travertine", [bound("Slabs", slabs, (-1.5, 0, -1.5), (1.5, .122, 1.5), TRAV)], .75), L("Mortar", [box("bed", [0, .04, 0], [3, .08, 3], MORT)], .95)], mats={"Travertine": "travertine", "Mortar": "mortar"})

@design("floors/floor_mosaic")
def _():
    W, K = "#e4e0d5", "#33353a"; H = .07
    z = lambda: dict(at=[0, 0, 0])
    slab = lambda n, c, a: box(n, [0, 0, H], [a, a, .016], c)
    frame = lambda n, a, b: grp(n, [slab("o", K, a), box("i", [0, 0, H], [b, b, .1], K, mode="sub")])
    wave = grp("wave", [spl("curl", [(x, y, H, rr) for x, y, rr in ((.0, .0, .030), (.085, .045, .046), (.14, .115, .040), (.20, .14, .030), (.235, .105, .019), (.205, .075, .012))], K),
                        box("thick", [.12, .1, H], [.6, .4, .016], K, mode="intersect")])
    side = grp("side", [grp("waves", [wave], at=[-1.21, -1.32, 0], repeat=lin(10, sx=.24)), box("sill", [0, -1.325, H], [2.46, .06, .016], K)])
    waves = grp("Border", [side], repeat=rad(4, 0, "z"))
    corners = grp("Corners", [box("sq", [1.25, 1.25, H], [.15, .15, .016], K, rotate=[0, 0, 45], mirror="xy")])
    star = grp("Star", [almond("petal", [0, .43, H], .115, .37, .016, K, repeat=rad(8, .43, "z"))] if False else [])
    petals = grp("Petals", [grp("p", [almond("petal", [0, .42, 0], .12, .36, .016, K)], rotate=[0, 0, 45*i]) for i in range(8)], at=[0, 0, H])
    slits = grp("Slits", [grp("p", [almond("slit", [0, .45, 0], .034, .22, .05, W)], rotate=[0, 0, 45*i]) for i in range(8)], at=[0, 0, H], mode="sub")
    small = grp("Points", [grp("p", [almond("point", [0, .56, 0], .06, .17, .016, K)], rotate=[0, 0, 45*i+22.5]) for i in range(8)], at=[0, 0, H])
    ring_ = lambda n, ro, ri: grp(n, [cyl("o", [0, 0, H], ro, .016, K, axis="z"), cyl("i", [0, 0, H], ri, .1, K, axis="z", mode="sub")])
    black = [frame("Outer", 2.92, 2.84), frame("Inner", 2.02, 1.92), frame("Fine", 1.84, 1.80), waves, corners,
             grp("StarCut", [petals, slits]), small, ring_("ring_out", .88, .83), ring_("hub", .14, .08), cyl("dot", [0, 0, H], .04, .016, K, axis="z")]
    return dict(about="Mass: a white marble mosaic bed 7 cm thick. Laid on it in black stone, raised 8 mm: an outer fillet, a running wave on all four sides with diamonds in the corners, two inner frames, a ring and an eight-petal star with a light slit in each petal and eight points between. 3 x 3 m, straight edges: tiles.",
        is_="floor", aka=["mosaic floor", "mosaic", "roman floor", "star mosaic"], layers=[L("Marble", [box("bed", [0, H/2, 0], [3, H, 3], W)], .4), L("Basalt", [bound("Black", [flat("Pattern", black)], (-1.47, H-.004, -1.47), (1.47, H+.008, 1.47), K)], .45)], mats={"Marble": "marble", "Basalt": "basalt"})

@design("floors/tile_bipedalis")
def _():
    c = "#b4694a"; a, h = .59, .075; r = random.Random(2)
    kids = [box("brick", [0, h/2, 0], [a, h, a], c, round=.12)]
    for i in range(14):
        side = i % 4; t = r.uniform(-.27, .27) if i >= 4 else .295*(1 if i % 2 else -1); s = r.uniform(.016, .032) if i >= 4 else .045
        x, z = ((t, a/2), (a/2, t), (t, -a/2), (-a/2, t))[side]
        kids.append(box(f"chip{i}", [x, h if i % 3 else 0, z], [s*1.6, s, s], TERRA_D, rotate=[r.randint(25, 60), r.randint(20, 70), r.randint(25, 60)], mode="sub"))
    for i in range(3):
        kids.append(ball(f"dent{i}", [r.uniform(-.2, .2), h+.035, r.uniform(-.2, .2)], [r.uniform(.12, .2), .075, r.uniform(.1, .18)], c, mode="sub"))
    return dict(about="Mass: one large square fired brick, .59 m and 7.5 cm thick, edges rounded and nicked, its top worn into shallow hollows.",
        is_="brick", aka=["floor tile", "bipedalis", "floor brick", "terracotta tile"], layers=[L("Brick", [bound("Tile", kids, (-.3, 0, -.3), (.3, h+.002, .3), c)], .9)], mats={"Brick": "brick"}, mount="surface")


def paving(r, n, lo, hi, wrap, z0, z1, gap, dmin, names="s", jit=.02):
    """Fitted basalt stones filling lo..hi (x, y of the ground plane), the pattern periodic along the axes in wrap=(x, y)."""
    size = (hi[0]-lo[0], hi[1]-lo[1]); shift = [(i*size[0], j*size[1]) for i in ((-1, 0, 1) if wrap[0] else (0,)) for j in ((-1, 0, 1) if wrap[1] else (0,))]
    base = []
    for _ in range(20000):
        if len(base) >= n: break
        p = (r.uniform(lo[0], hi[0]), r.uniform(lo[1], hi[1])); m = r.uniform(*dmin)
        if all(math.dist(p, (q[0]+s[0], q[1]+s[1])) > m for q in base for s in shift): base.append(p)
    pts = [(q[0]+s[0], q[1]+s[1]) for q in base for s in shift]; out = []
    big = (lo[0]-(1 if wrap[0] else 0), lo[1]-(1 if wrap[1] else 0)), (hi[0]+(1 if wrap[0] else 0), hi[1]+(1 if wrap[1] else 0))
    tone, top = [r.choice([BAS, BAS, BAS_L, "#6b6d73"]) for _ in base], [z1-r.uniform(0, jit) for _ in base]
    for i, p in enumerate(pts):
        poly = voronoi(pts, i, *big)
        if len(poly) < 3: continue
        xs, ys = [q[0] for q in poly], [q[1] for q in poly]
        if max(xs) < lo[0]+.03 or min(xs) > hi[0]-.03 or max(ys) < lo[1]+.03 or min(ys) > hi[1]-.03: continue
        k = i//len(shift); out.append(stone(f"{names}{i}", poly, z0, top[k], gap, tone[k], rnd=.2, bev=.03))
    return out

@design("town/paving_slab")
def _():
    st = paving(random.Random(12), 15, (-1.5, -1.5), (1.5, 1.5), (True, True), .04, .18, .05, (.58, .85))
    return dict(about="Mass: big many-sided basalt stones fitted to one another on a bed of grit, bevelled edges, faces at slightly different heights. 3 x 3 m, no kerb: the pattern wraps, so copies tile in both directions.",
        is_="paving", aka=["road paving", "basalt paving", "cobblestones", "flagstones", "roman road"], layers=[L("Basalt", [bound("Stones", [flat("Laid", st)], (-1.5, .04, -1.5), (1.5, .182, 1.5), BAS)], .8), L("Mortar", [box("bed", [0, .05, 0], [2.998, .10, 2.998], "#8a7f6a")], .98)], mats={"Basalt": "basalt", "Mortar": "mortar"})

@design("town/road_section")
def _():
    l = 3.0; r = random.Random(21); w = 1.28
    st = paving(r, 44, (-w, -l/2), (w, l/2), (False, True), .03, .30, .034, (.28, .42), jit=.012)
    camber = cyl("camber", [0, .25-12, 0], 12, l, BAS, axis="z", mode="intersect")
    ruts = cyl("rut", [.72, .31, 0], .095, l+.2, BAS_D, axis="z", mode="sub", mirror="x", blend=.02)
    road = grp("Road", [flat("Laid", st), camber, ruts, box("cut", [0, .2, 0], [2*w, .4, l], BAS, mode="intersect")])
    walk = []
    rows = ((1.40, .24, .40, (.75, .75, .75, .75), 0), (1.64, .24, .36, (.5, .5, .5, .5, .5, .5), .0), (1.88, .24, .36, (.75, .75, .75, .75), .375))
    for i, (x, bw, top, ls, off) in enumerate(rows):
        z = -l/2-off
        for j, ln in enumerate(ls+((.75,) if off else ())):
            a, b = max(z, -l/2), min(z+ln, l/2); z += ln
            if b-a < .05: continue
            walk.append(box(f"slab{i}_{j}", [x, top-.09, (a+b)/2], [bw-.008, .18, b-a-.008], (TRAV, TRAV_L, "#c2af8b")[(i+j) % 3], round=.06, mirror="x"))
    under = grp("Footing", [box("course", [1.64, .11, 0], [.71, .22, l], "#b9a582", mirror="x"), box("joint", [2.0, .11, 0], [.03, .24, .012], TRAV_D, mode="sub", mirror="x", repeat=lin(nz=5, sz=.6))])
    return dict(about="Mass: a cambered carriageway of fitted basalt stones with two wheel ruts, between raised walks of travertine: a kerb row a little higher, two rows of slabs, a footing course. 4 m wide, 3 m along z, ends cut straight; the stones wrap, so copies continue.",
        is_="road", aka=["roman road", "street", "paved road", "road with kerbs"], layers=[L("Basalt", [bound("Carriageway", [road], (-w, .03, -l/2), (w, .28, l/2), BAS)], .8), L("Travertine", [bound("Walks", [under, grp("Slabs", walk)], (-2.0, 0, -l/2), (2.0, .41, l/2), TRAV)], .8), L("Mortar", [box("bed", [0, .06, 0], [2*w+.02, .12, l-.004], "#8a7f6a")], .98)],
        mats={"Basalt": "basalt", "Travertine": "travertine", "Mortar": "mortar"})


@design("town/fountain_bowl")
def _():
    c = MARBLE
    outer = [[.44, 0], [.45, .05], [.40, .09], [.33, .11], [.25, .15], [.22, .21], [.25, .27], [.36, .31], [.55, .38], [.70, .48], [.77, .58], [.76, .66], [.80, .70], [.88, .74], [.90, .79], [.88, .84], [.83, .86]]
    inner = [[.0, .50], [.30, .52], [.52, .59], [.66, .68], [.74, .78], [.76, .90]]
    mid = lambda pr: (pr[0][1]+pr[-1][1])/2
    body = lathe("body", [0, mid(outer), 0], [[r, y-mid(outer)] for r, y in outer], c)
    hollow = lathe("hollow", [0, mid(inner), 0], [[r, y-mid(inner)] for r, y in inner], deep(c), mode="sub")
    n = 30
    lobes = grp("Gadroons", [spl("lobe", [(0, .42, .595, .045), (0, .50, .705, .075), (0, .59, .745, .062)], c)], repeat=rad(24, 0))
    lines = [cyl("neck", [0, .655, 0], .79, .025, c, round=1), cyl("foot_roll", [0, .10, 0], .37, .045, c, round=1)]
    pipe = [lathe("pipe", [0, .66, 0], [[.085, -.17], [.085, -.13], [.042, -.08], [.035, .08], [.06, .11], [.045, .14], [.018, .17]], BRONZE)]
    stone_ = grp("Bowl", [body, lobes, *lines, hollow])
    return dict(about="Mass: a wide marble bowl on a moulded foot: a turned body with thirty round gadroons under a roll, a fat rolled rim, hollowed inside, a small bronze jet pipe standing in the middle. 1.8 m across.",
        is_="fountain", aka=["fountain bowl", "basin", "labrum", "water bowl"], layers=[L("Marble", [stone_], .4), L("Bronze", pipe, .45, .9)], mats={"Marble": {"material": "marble", "finish": ["carved"]}, "Bronze": "bronze"},
        sockets={"water": {"for": "water", "at": [0, .76, 0], "size": 1.45}, "jet": {"for": "water", "at": [0, .83, 0], "dir": [0, 1, 0], "size": .03}})

@design("town/impluvium")
def _():
    c = MARBLE; r = random.Random(6)
    def ringblocks(nm, a, b, y0, y1, n, col, proud=0, rnd=.02):
        """A square ring from half width b out to a, in n blocks a side, corners to one side in turn (four turned copies of one side)."""
        w = a-b; run_ = a+b; bl = run_/n; kids = []
        for i in range(n):
            kids.append(box(f"b{i}", [-a+bl*(i+.5), (y0+y1)/2, a-w/2], [bl-.008, y1-y0, w-.008], col[i % len(col)], round=rnd))
        return grp(nm, [grp("side", kids)], repeat=rad(4, 0))
    pave = [ringblocks("paving", 1.5, 1.22, 0, .12, 4, (TRAV, TRAV_L)), ]
    coping = [ringblocks("coping", 1.23, .93, .02, .34, 3, (c, MARBLE_L)), ringblocks("plinth", 1.27, 1.19, .08, .18, 3, (c,))]
    step = [ringblocks("step", .94, .74, .02, .20, 3, (MARBLE_L, c))]
    floor = grp("floor", [box("slab", [0, .05, 0], [1.50, .10, 1.50], c), box("joints", [0, .10, 0], [.008, .02, 1.5], MARBLE_D, mode="sub", repeat=lin(3, sx=.375)), box("joints_z", [0, .10, 0], [1.5, .02, .008], MARBLE_D, mode="sub", repeat=lin(nz=3, sz=.375)),
                          cyl("sink", [0, .10, .48], .10, .05, MARBLE_D, mode="sub")])
    grate = grp("Drain", [cyl("disc", [0, .083, .48], .095, .018, BRONZE, round=.2), box("slots", [0, .095, .48], [.018, .04, .13], "#4d3d22", mode="sub", repeat=lin(3, sx=.045))])
    return dict(about="Mass: a shallow square pool: a ring of travertine paving, a raised coping of marble blocks with a base roll, a step inside it, a jointed marble floor with a round bronze drain grate. 3 x 3 x .34 m, empty, with a water socket.",
        is_="pool", aka=["impluvium", "atrium pool", "basin", "rain pool"], layers=[L("Marble", [grp("Basin", coping+step+[floor])], .4), L("Travertine", pave, .8), L("Bronze", [grate], .45, .9), L("Mortar", [grp("bed", [box("out", [0, .045, 0], [2.99, .09, 2.99], MORT), box("in", [0, .1, 0], [1.6, .4, 1.6], MORT, mode="sub")])], .95)],
        mats={"Marble": "marble", "Travertine": "travertine", "Bronze": "bronze", "Mortar": "mortar"}, sockets={"water": {"for": "water", "at": [0, .24, 0], "size": 1.8}})

@design("town/milestone")
def _():
    c = TRAV; R = .25
    base = [box("foot", [0, .11, 0], [.82, .22, .82], c, round=.03), box("block", [0, .33, 0], [.62, .23, .62], c, round=.03), turned("roll", [("r", .09, .31), ("f", .02, .28), ("h", .04, .28, R+.005)], c, at=[0, .44, 0])]
    shaft_ = lathe("pillar", [0, 1.17, 0], [[R+.005, -.62], [R, 0], [R-.012, .55], [R-.025, .60], [R-.075, .625], [0, .632]], c)
    zc = lambda n, rr, kids: grp(n, [cyl("skin", [0, 1.36, 0], rr, .8, c), *kids])
    panel = grp("panel", [box("field", [0, 1.36, .25], [.30, .40, .2], deep(c)), cyl("floor", [0, 1.36, 0], R-.033, 1, c, mode="sub")], mode="sub")
    lines = grp("lines", [cyl("skin", [0, 1.36, 0], R-.014, .5, c)]+[box(f"w{i}", [x, y, .25], [w, .026, .2], c, mode="intersect") for i, (x, y, w) in enumerate(())])
    words = grp("Lines", [box("l0", [0, 1.47, .2], [.20, .026, .12], c), box("l1", [-.02, 1.41, .2], [.18, .026, .12], c), box("l2", [.015, 1.35, .2], [.21, .026, .12], c), box("l3", [0, 1.29, .2], [.14, .026, .12], c), box("l4", [0, 1.22, .2], [.19, .026, .12], c),
                          cyl("skin", [0, 1.36, 0], R-.016, .5, c, mode="intersect")])
    return one("Mass: a round pillar with a slight taper and a low domed top, on a moulded roll, a square block and a wider square foot. On the front a sunk frame with five raised lines for the distance. About 1.8 m.",
        "milestone", ["road marker", "mile marker", "stone pillar", "waymarker"], [grp("Base", base), grp("Pillar", [shaft_, panel]), words], "travertine")

@design("town/fountain_trough")
def _():
    c = TRAV
    lion = json.loads((ROOT / D / "carvings/spout_lion/spec.json").read_text(encoding="utf-8"))["layers"][0]["shapes"]
    def paint(x):
        if "color" in x: x["color"] = c if x["color"].lower() in (TERRA, "#a95f3c", TERRA_L) else dark(c)
        for k in x.get("children", []): paint(k)
    for x in lion: paint(x)
    S_ = .74; y_l, z_l = .90, -.30
    mask = grp("Lion", lion, at=[0, y_l, z_l], size=S_)
    zf = .15
    trough = grp("Trough", [box("walls", [0, .39, zf], [2.30, .54, .90], c), box("panel", [0, .38, zf+.455], [.62, .32, .03], deep(c), mode="seam", blend=.016),
                            box("panel_side", [.78, .38, zf+.455], [.52, .32, .03], deep(c), mode="seam", blend=.016, mirror="x"),
                            box("hollow", [0, .55, zf], [2.02, .62, .64], dark(c), mode="sub")])
    rim = grp("Rim", [box("coping", [0, .70, zf], [2.40, .10, 1.00], c, round=.12), box("hole", [0, .70, zf], [2.02, .3, .64], c, mode="sub")])
    foot = grp("Foot", [box("plinth", [0, .06, zf], [2.44, .12, 1.02], c, round=.03), box("roll", [0, .135, zf], [2.36, .05, .96], c, round=.4)])
    post = [box("post", [0, .80, -.44], [.74, 1.60, .24], c), box("cap", [0, 1.62, -.43], [.90, .07, .32], c, round=.08), box("necking", [0, 1.555, -.43], [.82, .06, .28], c, round=.1),
            box("field", [0, 1.12, -.30], [.54, .74, .06], deep(c), mode="seam", blend=.018)]
    ped = grp("Pediment", [box("gable", [0, 1.78, -.44], [.90, .30, .24], c), grp("rake", [grp("r", [box("cut", [0, .2, 0], [1.2, .4, .5], c)], at=[0, 1.92, -.44], rotate=[0, 0, -22])], mirror="x", mode="sub"),
                           grp("moulding", [grp("r", [box("band", [.24, -.03, 0], [.52, .06, .30], c)], at=[0, 1.92, -.44], rotate=[0, 0, -22])], mirror="x")])
    wing = grp("Wings", [spl("sweep", [(.36, 1.36, -.43, .045), (.46, 1.08, -.43, .050), (.66, .92, -.43, .055), (.84, .93, -.43, .055)], c, mirror="x"),
                         box("web", [.55, .84, -.45], [.42, .22, .16], c, mirror="x"),
                         grp("curls", [volute("curl", .87, .87, -.37, .11, c, turns=1.5, t=.026, mirror="x")]), cyl("boss", [.87, .87, -.45], .12, .16, c, axis="z", mirror="x")])
    return one("Mass: a stone trough on a moulded plinth with a broad coping, hollow, three framed panels on its front. Behind it a post with a capped gable, two side wings ending in true scrolls, and on the post the pack's lion mask spouting over the trough. Water sockets in the trough and at the mouth.",
        "fountain", ["street fountain", "trough", "lion fountain", "water trough", "drinking fountain"], [foot, trough, rim, grp("Back", post+[ped, wing, mask])], "travertine",
        sockets={"water": {"for": "water", "at": [0, .66, zf], "size": .62}, "spout": {"for": "water", "at": [0, round(y_l+.167*S_, 3), round(z_l+(.29-.21)*S_, 3)], "dir": [0, 0, 1], "size": .05}})


@design("baths/hypocaust_pillar")
def _():
    n, h, j = 8, .07, .014; br, mo = [], []
    br.append(box("tile_foot", [0, h/2, 0], [.42, h, .42], BRICK, round=.08))
    y = h+j; r = random.Random(4)
    for i in range(n):
        br.append(grp(f"disc{i}", [cyl("disc", [r.uniform(-.003, .003), y+h/2, r.uniform(-.003, .003)], .168+r.uniform(-.003, .002), h, r.choice([BRICK, BRICK_L, "#9c4f36", "#b0603f"]), round=.18),
                                   box("nick", [0, y+h, .165], [r.uniform(.02, .05), .025, .03], BRICK_D, rotate=[45, r.randint(-60, 60), 30], mode="sub")]))
        y += h+j
    br.append(box("tile_head", [0, y+h/2, 0], [.40, h, .40], BRICK_L, round=.08))
    mo.append(cyl("core", [0, (h+y)/2, 0], .156, y-h+.01, "#c3b49a"))
    return dict(about="Mass: a square floor brick, eight round bricks laid one on another with thick mortar beds set back between them, and a square brick on top that takes the floor. .42 wide, .84 high.",
        is_="pillar", aka=["hypocaust pillar", "pila", "brick stack", "floor support"], layers=[L("Brick", [grp("Bricks", br)], .9), L("Mortar", mo, .95)], mats={"Brick": "brick", "Mortar": "mortar"})

@design("orders/pedestal_column")
def _():
    c = MARBLE; a = .34
    base = [("f", .12, .085), ("r", .05, .085), ("f", .015, .06), ("h", .055, .055, .012), ("f", .02, .015)]
    cap = [("f", .02, .012), ("h", .04, .012, .045), ("f", .02, .05), ("o", .035, .055, .08), ("f", .065, .09), ("f", .02, .075)]
    y0 = height(base); y1 = .94
    die = grp("Die", [box("dado", [0, (y0+y1)/2, 0], [2*a, y1-y0+.01, 2*a], c),
                      grp("sinks", [box("panel", [0, (y0+y1)/2, a], [.46, y1-y0-.14, .04], deep(c), mode="seam", blend=.016)], repeat=rad(4, 0))] if False else
                     [box("dado", [0, (y0+y1)/2, 0], [2*a, y1-y0+.01, 2*a], c),
                      box("panel", [0, (y0+y1)/2, a], [.46, y1-y0-.14, .026], deep(c), mode="seam", blend=.014, mirror="z"),
                      box("panel_side", [a, (y0+y1)/2, 0], [.026, y1-y0-.14, .46], deep(c), mode="seam", blend=.014, mirror="x")])
    top = y1+height(cap)
    s = [square("Base", a, base, c), die, square("Cap", a, cap, c, at=[0, y1, 0]), box("seat", [0, top+.03, 0], [.78, .06, .78], c, round=.03)]
    return one("Mass: a square die on a base moulding (plinth, roll, hollow) under a crown (hollow, ovolo, fascia), a sunk frame on each face and a plain seat on top .78 wide that carries the column base. 1.2 m.",
        "pedestal", ["column pedestal", "plinth", "statue base", "column stand"], s, "marble")

@design("temple/steps_wide")
def _():
    c = TRAV; W = 3.7; n, rise, tread = 5, .18, .32; zb = -1.2; zf = 1.15
    H = n*rise; z_top = zf-.22-tread*(n-1)                       # front edge of the landing
    steps = []; r = random.Random(1)
    for i in range(n):
        y = rise*(i+1); z = zf-.22-tread*i; x = -W/2; j = 0
        widths = [W/4]*4 if i % 2 == 0 else [W/8, W/4, W/4, W/4, W/8]
        for w in widths:
            steps.append(box(f"s{i}_{j}", [x+w/2, y-rise/2, (zb+z)/2], [w-.007, rise, z-zb], (TRAV, TRAV_L, "#c3b08c")[r.randrange(3)], round=.012)); x += w; j += 1
    core = box("core", [0, (H-rise)/2, (zb+z_top-.1)/2], [W-.05, H-rise, z_top-.1-zb], TRAV_D)
    xc = W/2+.2; z0 = z_top+.06; z1 = zf-.06; hh = H+.14; h1 = .30; ang = math.degrees(math.atan((hh-h1)/(z1-z0))); ln = math.hypot(z1-z0, hh-h1)
    a = math.radians(ang); mz, my = (z0+z1)/2, (hh+h1)/2
    cheek = grp("Cheek", [box("wall", [xc, hh/2, (zb+z1)/2], [.40, hh, z1-zb], c),
                          box("slope", [xc, my+math.cos(a)*.6, mz+math.sin(a)*.6], [.6, 1.2, ln], c, rotate=[round(ang, 2), 0, 0], mode="sub"),
                          box("end", [xc, h1/2, z1+.09], [.42, h1, .20], c, round=.04),
                          box("joint", [xc, .01+rise*2, zb+.6], [.5, .008, 1.2], dark(c), mode="sub"), box("joint_up", [xc, rise, zb+.45], [.5, .36, .008], dark(c), mode="sub")], mirror="x")
    return one("Mass: five steps 3.7 m wide with treads of .32 up to a landing, each step in blocks with staggered joints, between two cheek walls that run level beside the landing, slope down beside the flight and end in square blocks. 4.5 m over all, .9 m up.",
        "stairs", ["wide steps", "temple steps", "stairway", "stone stairs", "entrance steps"], [core, grp("Flight", steps), cheek], "travertine")


HEX_ROT = 30
if __name__ == "__main__":
    for i in sys.argv[1:] or DESIGNS: DESIGNS[i]()
