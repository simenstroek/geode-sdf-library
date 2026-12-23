"""HE02 (hero pieces): Maori koruru gable mask, African white-faced mask, Asante stool.
Usage: python tools/designs/he02.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)
Grooves that run over a modelled face are laid on the real surface: `front` meshes the uncarved body once (cached) and gives z at (x, y)."""
import hashlib, json, math, os, pathlib, subprocess, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, almond, almond_ring, L
TMP = ROOT / "_scratch/he02"


def R(v): return [round(float(x), 4) for x in v]
def spl(n, pts, c, blend=0, **k): return {"name": n, "points": [R(p) for p in pts], "color": c, "blend": blend, "curvature": 1, **k}
def rod(n, a, b, r, c, **k): return {"name": n, "brush": "cylinder", "from": R(a), "to": R(b), "radius": r, "color": c, "round": k.pop("round", 1), "blend": k.pop("blend", 0), **k}


def front(shapes, step=.002):
    """z of the front surface of `shapes` as a function of (x, y): Geode meshes them, the vertices go into a height map."""
    from render import GEODE
    TMP.mkdir(parents=True, exist_ok=True)
    spec = {"layers": [L("Wood", shapes)]}
    key = hashlib.md5(json.dumps(spec, sort_keys=True).encode()).hexdigest()[:10]; f = TMP / f"h_{key}.npz"
    if not f.exists():
        (TMP / f"{key}.json").write_text(json.dumps(spec))
        run = lambda *a: subprocess.run([str(GEODE), *map(str, a)], check=True, capture_output=True, text=True)
        run("--build", TMP / f"{key}.json", TMP / f"{key}.sdf")
        g = {"nodes": {"s": {"LoadSdf": {"file": f"{key}.sdf", "fit": False, "offset": [0, 0, 0]}}, "r": {"Remesh": {"triangles": 60000}},
                       "o": {"OutMesh": {"folder": str(TMP).replace("\\", "/"), "name": key, "centre": False}}}, "edges": [["s", "r", 0], ["r", "o", 0]]}
        (TMP / f"{key}.g.json").write_text(json.dumps(g))
        run("--build", TMP / f"{key}.g.json", TMP / f"{key}.meshgraph")
        run("--headless", "--mesh-graph", TMP / f"{key}.meshgraph")
        obj = next(TMP.glob(f"{key}*.obj")); V, F = [], []
        for l in open(obj):
            if l.startswith("v "): V.append([float(x) for x in l.split()[1:4]])
            elif l.startswith("f "): F.append([int(x.split("/")[0])-1 for x in l.split()[1:4]])
        T = np.array(V)[np.array(F)]; n = 9; lo = T.min((0, 1)); H = np.full(((T.max((0, 1))-lo)[:2]/step).astype(int)+6, -9.)
        for i in range(n+1):
            for j in range(n+1-i):
                p = (T[:, 0]*(n-i-j)+T[:, 1]*i+T[:, 2]*j)/n; q = ((p[:, :2]-lo[:2])/step).astype(int)+2
                np.maximum.at(H, (q[:, 0], q[:, 1]), p[:, 2])
        np.savez_compressed(f, lo=lo, hi=T.max((0, 1)), H=H)
        for x in TMP.glob(f"{key}*"): x.unlink()
    d = np.load(f); lo, H = d["lo"], d["H"]
    print("probe", key, d["lo"].round(3), d["hi"].round(3))
    def z(x, y, r=2):
        i, j = int((x-lo[0])/step)+2, int((y-lo[1])/step)+2
        w = H[max(0, i-r):i+r+1, max(0, j-r):j+r+1]; w = w[w > -8]
        return float(np.median(w)) if w.size else 0.
    return z


def on(z, pts, r, off):
    """(x, y) points laid on the surface `z`: a tube of radius r whose axis lies `off` in front of it."""
    return [(x, y, z(x, y)+off, r) for x, y in pts]
def spiral(cx, cy, r0, r1, turns, a0, hand=1, per=8):
    """Points from the outside in: r0 outer radius, r1 inner, a0 the angle where it starts."""
    n = max(4, round(turns*per))
    return [(cx+(r0+(r1-r0)*i/n)*math.cos(math.radians(a0+hand*360*turns*i/n)), cy+(r0+(r1-r0)*i/n)*math.sin(math.radians(a0+hand*360*turns*i/n))) for i in range(n+1)]
def smooth(pts, m):
    """Catmull-Rom through 2D points, m samples a span."""
    q = [pts[0], *pts, pts[-1]]; out = []
    for i in range(1, len(q)-2):
        for t in [j/m for j in range(m)]:
            out.append(tuple(.5*(2*q[i][k]+(q[i+1][k]-q[i-1][k])*t+(2*q[i-1][k]-5*q[i][k]+4*q[i+1][k]-q[i+2][k])*t*t+(3*q[i][k]-q[i-1][k]-3*q[i+1][k]+q[i+2][k])*t**3) for k in range(len(pts[0]))))
    return out+[tuple(pts[-1])]
def offset(path, d):
    """The path moved d to its left."""
    out = []
    for i, p in enumerate(path):
        a, b = path[max(0, i-1)], path[min(len(path)-1, i+1)]; l = math.hypot(b[0]-a[0], b[1]-a[1])
        out.append((p[0]-(b[1]-a[1])/l*d, p[1]+(b[0]-a[0])/l*d))
    return out


def scaled(x, f):
    """The same shapes at f times the size."""
    if isinstance(x, list): return [scaled(q, f) for q in x]
    y = dict(x)
    for k in ("at", "size", "from", "to"):
        if k in y: y[k] = [round(v*f, 5) for v in y[k]]
    for k in ("radius", "blend"):
        if k in y: y[k] = round(y[k]*f, 5)
    for k in ("points", "profile"):
        if k in y: y[k] = [[round(v*f, 5) for v in p] for p in y[k]]
    if "repeat" in y: y["repeat"] = {k: [v*f for v in q] if k == "steps" else q*f if k == "radius" else q for k, q in y["repeat"].items()}
    if "children" in y: y["children"] = scaled(y["children"], f)
    return y


# ---------------------------------------------------------------- koruru
W, WD, WM = "#93542f", "#43210f", "#6b3820"
def mask_koruru():
    """0.92 high. Outline prism clipped from a domed ellipsoid; brow, nose, lips, tongue as carved masses; grooves laid on the surface."""
    outline = grp("outline", [box("sides", [0, .5, 0], [.655, 1.2, 1], W),
                              S("cylinder", "crown", [0, .30, 0], [1.18, 1, 1.24], W, axis="z", mode="intersect", blend=.05),
                              S("cylinder", "jaw", [0, .62, 0], [.84, 1, 1.12], W, axis="z", mode="intersect", blend=.03)], mode="intersect", blend=.012)
    brow = smooth([(0, .628), (.09, .690), (.20, .735), (.345, .705)], 3)
    browr = [.050+.0*i for i in range(len(brow))]
    lip = smooth([(0, .298), (.068, .345), (.140, .330), (.196, .268), (.194, .190), (.145, .132), (.07, .105), (0, .098)], 2)
    dome = lambda x, y: .215*math.sqrt(max(.05, 1-(x/.47)**2-((y-.5)/.68)**2))
    body = [
        ball("dome", [0, .5, 0], [.94, 1.36, .43], W),
        ball("socket", [.185, .560, .215], [.31, .23, .17], W, mode="sub", blend=.02, mirror="x"),
        ball("cheekbone", [.235, .43, .125], [.16, .12, .13], W, blend=.04, mirror="x"),
        ball("mouth", [0, .215, .23], [.36, .22, .26], WD, mode="sub", blend=.012),
        spl("brow", [(x, y, dome(x, y)+.012+.018*(1-x/.33), r) for (x, y), r in zip(brow, browr)], W, .012, mirror="x"),
        spl("bridge", [(0, .64, .235, .036), (0, .54, .235, .036), (0, .46, .262, .046), (0, .425, .272, .046)], W, .03),
        ball("wing", [.066, .420, .235], [.088, .088, .10], W, blend=.018, mirror="x"),
        ball("nostril", [.050, .388, .272], [.050, .046, .07], WD, mode="sub", blend=.006, mirror="x"),
        spl("lips", [(x, y, dome(x, y)+.008+.016*(1-x/.23), .034 if y > .25 else .029) for x, y in lip], W, .008, mirror="x"),
        # eye: lid rim round a sunk almond, tilted up to the temple
        grp("eye", [almond("bed", [0, 0, 0], .056, .112, .12, W, grow=.018, round=.10), almond("lid_cut", [0, 0, .055], .056, .112, .05, WM, mode="sub")],
            at=[.183, .538, .147], rotate=[-6, 20, -62], mirror="x"),
        outline,
        grp("tongue", [ball("blade", [-.034, 0, 0], [.316, .39, .11], W, mirror="x")], at=[0, .184, .218], rotate=[-12, 0, 0]),
    ]
    z = front(body)
    def cut(n, pts, r=.0105, off=.002, c=WD, **k): return spl(n, on(z, pts, r, off), c, mode="sub", mirror="x", **k)
    carve = []
    # forehead: nested U in the middle, a scroll on each side, a line following the brow
    carve += [cyl(f"crest{i}", [0, .905, .35], r, .5, WD, axis="z", mode="seam", blend=.011) for i, r in enumerate((.035, .068, .101, .134))]
    b2 = smooth([(.020, .708), (.09, .756), (.19, .797), (.300, .776)], 2)
    carve += [cut("brow_line", b2, .011)]
    carve += [cut("scroll_brow", spiral(.215, .838, .027, .006, 1.2, 250, -1))]
    # brow: two lines and slanting notches between them (rauponga)
    lo, hi = [[p for p in offset(brow, d)[1:] if p[0] < .305] for d in (-.027, .027)]
    carve += [cut("brow_low", lo[::1], .010, .003), cut("brow_high", hi[::1], .010, .003)]
    def notch(n, a, b, r=.0085):
        return rod(n, (*a, z(*a)+.002), (*b, z(*b)+.002), r, WD, mode="sub", mirror="x")
    P = smooth(brow, 3); lo2, hi2 = offset(P, -.014), offset(P, .014)
    idx = [round(3+i*(len(P)*.82-3)/9) for i in range(10)]
    carve += [notch(f"notch{i}", lo2[j], hi2[min(j+2, len(P)-1)]) for i, j in enumerate(idx)]
    # upper lip the same, plain lower lip with one line
    Q = smooth(lip, 3); top = [i for i, p in enumerate(Q) if p[1] > .20 or p[0] > .125]
    a2, b3 = offset(Q, .012), offset(Q, -.012)
    li = [top[1]+round(i*(len(top)-3)/14) for i in range(15)]
    carve += [notch(f"lipcut{i}", a2[min(j+2, len(Q)-1)], b3[j]) for i, j in enumerate(li)]
    # cheekbone, cheek and jaw: spirals
    carve += [cut("cheek", spiral(.268, .305, .050, .007, 1.9, 120, -1)), cut("temple", spiral(.283, .422, .036, .006, 1.4, 170, -1)), 
              cut("lip_line", [p for p in offset(smooth(lip, 2), .040) if .15 < p[1] < .30 and p[0] > .11], .010, .002)]
    carve += [cut("wing_line", [(.048, .462), (.064, .474), (.088, .462), (.103, .43), (.094, .395)], .010, .003)]
    carve += [cut("cheek_fold", smooth([(.118, .455), (.165, .448), (.215, .463), (.265, .474), (.322, .484)], 1), .0105)]
    carve += [cut("cheek_fold2", smooth([(.122, .424), (.165, .412), (.200, .380)], 1), .0105)]
    tz = [(0, y, z(0, y)+.002, .010) for y in (.25, .20, .15, .10, .05, .012)]
    carve += [spl("tongue_line", tz, WD, mode="sub")]
    hollow = [ball("hollow", [0, .50, -.02], [.50, .76, .20], WM, mode="sub"), box("wall_side", [0, .5, .5], [2, 2, 1], W, mode="intersect")]
    C1, C2, C3 = "#2f7f93", "#7fc4cc", "#eef1ea"
    eye = grp("eye", [S("cylinder", "ring", [0, 0, 0], [.100, .040, .100], C1, axis="z", round=.25), cyl("cut", [0, 0, .02], .036, .012, C1, axis="z", mode="sub"),
                      cyl("iris", [0, 0, 0], .029, .044, C2, axis="z", round=.2), ball("pupil", [0, 0, .018], [.032, .032, .026], C3)], at=[.186, .536, .184], rotate=[-6, 20, 0], mirror="x")
    about = "Mass: a domed ellipsoid clipped by the shield outline. Cut: eye sockets, mouth, nostrils, hollow back. Added and blended: overhanging brow, bridge and nose wings, lip ring, tongue. Carving: grooves laid on the surface, spirals on cheek and jaw, notched bands (rauponga) on brow and lip, nested arcs on the crown as seams. Mirror x. Shell eyes set into carved almond lids."
    tags = {"schema": 1, "is": "mask", "depicts": "ancestor_face", "aka": ["koruru", "gable mask", "carved face", "tiki mask", "meeting house carving"], "mount": "wall",
            "layers": {"Wood": {"material": "lumber"}, "Shell": {"material": "shell"}}}
    return about, tags, [L("Wood", scaled([grp("mask", body+carve+hollow)], .94), .6), L("Shell", scaled([eye], .94), .25)]


# ---------------------------------------------------------------- white-faced mask
CH, HA, HD, LI = "#e6dcc6", "#5a402e", "#2a1b12", "#7d3a28"
def lens(n, at, a, b, dz, c, **k):
    """Pointed cushion: half width a (points), half height b, bulge dz."""
    d = b*.8; ry = b+d; f = math.sqrt(1-(d/ry)**2)
    return grp(n, [ball("low", [0, -d, 0], [2*a/f, 2*ry, 2*dz/f], c), ball("high", [0, d, 0], [2*a/f, 2*ry, 2*dz/f], c, mode="intersect")], at=at, **k)
def mask_punu():
    """0.48 high: white heart-shaped face with closed eyes in a dark hair frame, two-lobed crest and side tresses."""
    face = [
        ball("brow_mass", [0, .250, .035], [.240, .210, .190], CH),
        ball("jaw_mass", [0, .165, .035], [.190, .292, .172], CH, blend=.05),
        ball("chin", [0, .045, .078], [.062, .050, .060], CH, blend=.03),
        ball("cheek", [.054, .150, .088], [.076, .080, .060], CH, blend=.03, mirror="x"),
        ball("socket", [.054, .214, .148], [.088, .056, .054], CH, mode="sub", blend=.018, mirror="x"),
        ball("lid", [.053, .206, .098], [.070, .046, .050], CH, blend=.004, mirror="x"),
        spl("nose", [(0, .262, .118, .012), (0, .215, .126, .0125), (0, .165, .139, .015), (0, .146, .143, .0165)], CH, .012),
        ball("wing", [.0165, .143, .128], [.026, .025, .034], CH, blend=.007, mirror="x"),
        ball("philtrum", [0, .122, .138], [.012, .022, .012], CH, mode="sub", blend=.005),
    ]
    z = front(face)
    white = grp("face", face+[
        grp("slit", [almond("eye", [0, 0, 0], .0044, .034, .05, HD)], at=[.053, .2005, .125], rotate=[0, 0, 86], mode="sub", mirror="x"),
        ball("nostril", [.0125, .1315, .136], [.013, .012, .02], HD, mode="sub", mirror="x")])
    zm = z(0, .092)
    lips = [lens("upper", [0, .0975, zm-.006], .042, .0165, .020, LI), lens("lower", [0, .0815, zm-.006], .040, .0185, .022, LI),
            ball("cupid", [0, .118, zm+.012], [.022, .017, .07], LI, mode="sub", blend=.004)]
    lips = [grp("lips", lips)]
    brow = [spl("brow", on(z, smooth([(.006, .236), (.024, .258), (.055, .268), (.086, .254), (.104, .228)], 1), .010, -.0055), HA, mirror="x")]
    def scale(n, x, y, s, c="#9a6a45"):
        return box(n, [x, y, z(x, y)], [s, s, .012], c, rotate=[0, 0, 45], cone=0, round=.35, **({"mirror": "x"} if x else {}))
    p = .0135
    marks = [scale(f"scale{i}", x*p, .299+y*p, .0155) for i, (x, y) in enumerate([(0, 2), (0, 0), (0, -2), (1, 1), (1, -1), (2, 0)])]
    marks += [scale(f"cheek{i}", .078+x*.0105, .150+y*.0105, .0125) for i, (x, y) in enumerate([(0, 1), (0, -1), (1, 0), (-1, 0)])]
    # hair frame behind the face
    frame = [ball("cap", [0, .250, .010], [.274, .236, .190], HA), ball("beard", [0, .160, .010], [.232, .320, .170], HA, blend=.05)]
    hatch = []
    for i, a in enumerate(range(200, 269, 9)):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        hatch.append(rod(f"hatch{i}", (-c*.098, .165+s*.140, .07), (-c*.135, .165+s*.185, .02), .006, HD, mode="sub", mirror="x"))
    ear = grp("ear", [ball("shell", [0, 0, 0], [.050, .088, .040], HA), ball("bowl", [-.002, .004, .020], [.030, .058, .030], HD, mode="sub", blend=.003),
                      ball("tragus", [-.012, -.004, .008], [.016, .026, .018], HA, blend=.004), ball("lobe", [-.004, -.038, .006], [.026, .026, .026], HA, blend=.006)],
              at=[.143, .190, .040], rotate=[0, 0, -8], mirror="x")
    crest = grp("crest", [ball("lobe", [.017, .372, .036], [.162, .218, .138], HA)] +
                [cyl(f"comb{i}", [-.055, .285, .05], .078+.0135*i, .4, HD, axis="z", mode="seam", blend=.0055) for i in range(10)] + [box("hairline", [.227, .803, 0], [1.4, 1, 1], HA, rotate=[0, 0, -27], mode="intersect")], mirror="x")
    tress = grp("tress", [spl("lobe", [(.080, .322, .030, .038), (.118, .322, .030, .038), (.148, .292, .030, .026), (.166, .250, .030, .010)], HA)] +
                [cyl(f"comb{i}", [.075, .240, .05], .048+.0125*i, .4, HD, axis="z", mode="seam", blend=.005) for i in range(6)], mirror="x")
    band = spl("band", [(0, .352, .098, .011), (.045, .345, .094, .011), (.085, .320, .080, .011), (.112, .280, .062, .011), (.1215, .235, .050, .011)], HA, mirror="x")
    whole = [*frame, *hatch, tress, crest, ear, white, *lips, *brow, *marks, band,
             ball("hollow", [0, .200, -.02], [.176, .270, .130], HA, mode="sub"), box("back", [0, .25, .5], [1, 1, 1], HA, mode="intersect")]
    about = "Mass: heart-shaped face of blended brow, cheek, jaw and chin masses in a dark hair frame. Cut: eye sockets, slit eyes, nostrils, philtrum, ear bowls, hollow back. Added: lids, long nose, two cushion lips, arched brows, raised scar lozenges on brow and cheeks, two-lobed crest and side tresses with combed grooves (seams of nested cylinders). Mirror x."
    tags = {"schema": 1, "is": "mask", "depicts": "woman_face", "aka": ["punu mask", "white mask", "okuyi mask", "face mask", "tribal mask"], "mount": "wall",
            "layers": {"Wood": {"material": "lumber", "finish": ["painted"]}}}
    return about, tags, [L("Wood", scaled(whole, .96), .7)]


# ---------------------------------------------------------------- Asante stool
A, AD, AL = "#a06a38", "#5c3617", "#b27a45"
def stool_asante():
    """0.62 wide, 0.44 high: curved seat on a pierced post between two notched rings, on a flat base."""
    base_t, y0, y1 = .045, .035, .315
    seat = grp("seat", [cyl("under", [0, .722, 0], .455, .33, AL, axis="z", round=.02), cyl("scoop", [0, .782, 0], .470, 1, AL, axis="z", mode="sub", blend=.006, chamfer=True),
                        box("ends", [0, .40, 0], [.584, .6, .32], AL, mode="intersect", blend=.006, round=.02), cyl("roll", [.288, .391, 0], .0225, .311, AL, axis="z", round=.12, blend=.010, mirror="x")])
    line = [box("end_line", [.262, .42, 0], [.018, .3, .236], AD, mode="seam", blend=.005, mirror="x")]
    motif = [grp("motif", [S("cylinder", "ring", [0, 0, 0], [.040, .2, .040], AD), S("cylinder", "eye", [0, 0, 0], [.016, .3, .016], AD)], at=[.205, .43, 0], repeat=lin(1, 1, 3, 0, 0, .066), mode="seam", blend=.006, mirror="x")]
    ring = grp("rings", [cyl("disc", [0, .175, .098], .185, .050, A, axis="z", round=.12),
                         grp("cogs", [cyl("cog", [0, 0, 0], .018, .050, A, axis="z", round=.12)], at=[0, .175, .098], repeat=rad(26, .186, "z")),
                         S("cylinder", "opening", [0, .176, .098], [.262, .2, .196], AD, axis="z", mode="sub", blend=.007, chamfer=True),
                         S("cylinder", "line", [0, .176, .155], [.312, .1, .246], AD, axis="z", mode="seam", blend=.005),
                         box("fit", [0, .20, .1], [.6, .33, .2], A, mode="intersect"), cyl("seat_fit", [0, .722, .1], .440, 1, A, axis="z", mode="sub")], mirror="z")
    def lattice(n, **k):    # diamonds in quincunx inside a border, cut right through along z
        d = lambda m, at, nx, ny: grp(m, [box("diamond", [0, 0, 0], [.029, .029, .3], AD, rotate=[0, 0, 45])], at=at, repeat=lin(nx, ny, 1, .058, .058, 0))
        return grp(n, [d("a", [0, .167, 0], 1, 4), d("b", [0, .167, 0], 2, 3), box("border", [0, .167, 0], [.082, .214, .4], AD, mode="intersect")], mode="sub", **k)
    post = grp("post", [box("shaft", [0, .165, 0], [.114, .27, .114], A, round=.04), box("core", [0, .167, 0], [.074, .206, .074], AD, mode="sub"), lattice("lattice_z"), lattice("lattice_x", rotate=[0, 90, 0])])
    base = [box("base", [0, base_t/2, 0], [.56, base_t, .31], A, round=.12), box("base_line", [0, .5, 0], [.515, .96, .265], AD, mode="seam", blend=.004)]
    shapes = [*base, post, ring, grp("top", [seat, *line, *motif])]
    about = "Carved from one block. Mass: seat (a disc minus an off-centre disc, clipped to length), flat base, two discs. Cut: oval openings, diamond lattice through the hollow post both ways. Repeats: notches round the rings, lattice diamonds, seat motifs. Mirror x and z. Seams: border lines."
    tags = {"schema": 1, "is": "stool", "aka": ["asante stool", "ashanti stool", "african stool", "carved seat", "throne"], "mount": "ground", "layers": {"Wood": {"material": "lumber"}}}
    return about, tags, [L("Wood", shapes, .6)]


TYPES = {"mask_koruru": "maori/architecture/carvings", "mask_punu": "african/props/masks", "stool_asante": "african/props/furniture"}

if __name__ == "__main__":
    memo = TMP / "numbers.json"; TMP.mkdir(parents=True, exist_ok=True)
    nums = json.load(open(memo)) if memo.exists() else {}
    for t in sys.argv[1:] or TYPES:
        d = ROOT / TYPES[t] / t / "candidates"
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        about, tags, layers = globals()[t]()
        json.dump({"about": about, "tags": tags, "layers": layers}, open(d / f"{nums[t]}.json", "w"), indent=1)
        print(t, nums[t])
    json.dump(nums, open(memo, "w"))
