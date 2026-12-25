"""Town buildings, more animals, nature. python tools/designs/ev_32.py [id ...] [cNN]. Also writes each type.json (ev_33 uses emit too)."""
import json, math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parents[1])]
import numpy as np
from ev_24 import P
from ev_28 import legs, smile_, beady
from animal_kit import ROOT, clean, spl, patches
from ev_04 import eyes
from ev_06 import make
from ev_07 import bigeyes
from ev_11 import thing, part, rod, span
from he01 import rot
from sdfkit import S, ring, rad, cyl, box, ball, grp, lin, lathe

W_, DK, GREY, CHROME = "#f4f6f8", "#2e333a", "#9aa4ad", "#d3dbe2"
RED, BLUE, YEL, GRN, ORG, PINK, PUR = "#e8453c", "#2f7fd6", "#ffc928", "#3fae5a", "#ff8a1f", "#ff7fb0", "#8a4fd0"
GLASS, WOOD = "#5f9fd0", "#9a5f30"
M = dict(mirror="x")

def extent(shapes, R=np.eye(3), o=np.zeros(3), f=1.):
    """(lo, hi) of the added shapes; knows lathes, rods, repeats and mirrors (beasts.bounds does not)."""
    lo, hi = np.full(3, 1e9), np.full(3, -1e9)
    for x in shapes:
        if x.get("mode", "add") != "add": continue
        at = o+R@(np.array(x.get("at", (0, 0, 0)), float)*f); T = R@rot(x["rotate"]) if "rotate" in x else R
        rep = x.get("repeat") or {}
        if "points" in x:
            p = np.array(x["points"], float); q = o+(p[:, :3]*f)@R.T; r = p[:, 3:]*f; a, b = (q-r).min(0), (q+r).max(0)
        elif "children" in x:
            a, b = extent(x["children"], T, at, f*(x.get("size", 1)))
        elif "from" in x:
            q = o+(np.array([x["from"], x["to"]], float)*f)@R.T; r = x["radius"]*f; a, b = q.min(0)-r, q.max(0)+r
        else:
            if x["brush"] == "lathe":
                r = max(p[0] for p in x["profile"]); ys = [p[1] for p in x["profile"]]; c = np.array([0, (ys[0]+ys[-1])/2, 0]); h = np.array([r, (ys[-1]-ys[0])/2, r])
            else:
                s = x["size"]; h = np.array(s if isinstance(s, list) else [s]*3, float)/2; c = np.zeros(3)
                if "axis" in x and x["axis"] != "y": h = h[[1, 0, 2]] if x["axis"] == "x" else h[[0, 2, 1]]
            mid = at+T@(c*f); e = np.abs(T)@(h*f); a, b = mid-e, mid+e
        if "linear" in rep:
            e = np.abs(R)@(f*np.array([(n-1)*s/2 for n, s in zip(rep["linear"], rep["steps"])])); a, b = a-e, b+e
        if "radial" in rep:
            e = np.full(3, rep["radius"]*f); e["xyz".index(rep.get("axis", "y"))] = 0; a, b = a-e, b+e
        for i, ax in enumerate("xyz"):
            if ax in x.get("mirror", ""):
                m = max(abs(a[i]-o[i]), abs(b[i]-o[i])); a[i], b[i] = o[i]-m, o[i]+m
        lo, hi = np.minimum(lo, a), np.maximum(hi, b)
    return lo, hi

PACKS = dict(building=("everyday/architecture/buildings", "architecture/buildings", "everyday", "14 Buildings and odds"),
             animal=("everyday/props/animals", "props/animals", "everyday", "7 Animals: more"),
             food=("food/props/food", "props/food", "food", "8 Food"),
             **{c: ("everyday/props/"+c, "props/"+c, "everyday", b) for c, b in dict(nature="15 Nature and sky", household="9 Home", kitchen="9 Home", furniture="9 Home",
                decor="9 Home", clothing="13 Clothing", toys="12 Toys and sport", tools="10 Tools, tech and music", tech="10 Tools, tech and music", instruments="10 Tools, tech and music").items()})

def tri(n, w, h, d, c, at=(0, 0, 0), **k):
    """Triangle prism facing z, base w on y = 0 of `at`, apex h above."""
    th = math.atan2(h, w/2); Lb = 2*max(w, h)
    cuts = [box(f"c{i}", [s*(w/4+math.sin(th)*Lb/2), h/2+math.cos(th)*Lb/2, 0], [Lb, Lb, d*3], c, mode="sub", rotate=[0, 0, -s*math.degrees(th)]) for i, s in enumerate((-1, 1))]
    return grp(n, [box("b", [0, h/2, 0], [w, h, d], c), *cuts], at=list(at), **k)

def save(kind, t, dim, about, tg):
    pack, cat, cul, batch = PACKS[kind]; d = ROOT/pack/t; (d/"candidates").mkdir(parents=True, exist_ok=True)
    json.dump({"id": t, "category": cat, "culture": cul, "name": t.replace("_", " ").capitalize(), "brief": about, "max_dim_m": [round(.8*dim, 4), round(1.25*dim, 4)],
               "batch": batch, "aka": tg["aka"]}, open(d/"type.json", "w"), indent=1)
    return d

def emit(table):
    """table: {id: (kind, real largest size, function)}. A function returns (aka, about, [(name, material, shapes)], options);
    or, for animals, what make() returns. Models are designed in any unit: grounded, centred and scaled here."""
    args = sys.argv[1:]; cand = next((a for a in args if a[0] == "c" and a[1:].isdigit()), "c01")
    for t in [a for a in args if a in table] or list(table):
        kind, dim, fn = table[t]; res = fn(t, dim)
        if kind == "animal":
            about, tg, layers = res
            if dim < .2 and t not in ("mole",): tg["scale"] = SCALE.get(t, 5)
        else:
            aka, about, ls, o = res
            lo, hi = extent([s for _, _, ss in ls for s in ss]); k = float(dim/max(hi-lo))
            shift = [-float(lo[0]+hi[0])/2, -float(lo[1]), -float(lo[2]+hi[2])/2]
            mv = lambda p: [round((v+s)*k, 4) for v, s in zip(p, shift)]
            parts = {n: {**q, "pivot": mv(q["pivot"])} if "pivot" in q else q for n, q in (o.get("parts") or {}).items()} or None
            socks = {n: {**q, "at": mv(q["at"]), "size": round(q["size"]*k, 4)} for n, q in (o.get("sockets") or {}).items()} or None
            about, tg, layers = thing(t, aka, about, ls, parts=parts, sockets=socks, hollow=o.get("hollow", ()), mount=o.get("mount", "ground"), setting=o.get("setting", ("home",)))
            layers = [{**l, "shapes": [grp(l["name"]+"_fit", [grp(l["name"]+"_at", l["shapes"], at=shift)], size=round(k, 6))]} for l in layers]
            if "scale" in o: tg["scale"] = o["scale"]
        d = save(kind, t, dim, about, tg)
        json.dump(clean({"about": about, "tags": tg, "layers": layers}), open(d/"candidates"/f"{cand}.json", "w"), indent=1, default=float)
        print(d.relative_to(ROOT).as_posix()+":"+cand)

# ---------------------------------------------------------------- buildings (metres)
TRIM = "#f7f1e2"
def windows(W, D, xs, ys, w, h, faces="fbs", zs=None, trim=TRIM, z0=0):
    """Framed, mullioned windows on a W x D block centred on x = 0, z = z0. -> (trim shapes, glass shapes)."""
    tr, gl = [], []
    def one(i, x, y, z, side):  # x >= 0 only: the other half is the mirror
        sz = lambda a, b, c: [c, b, a] if side else [a, b, c]; k = M if x > 0 else {}
        tr.append(box(f"fr{i}", [x, y, z], sz(w+.22, h+.22, .12), trim, **k)); gl.append(box(f"gl{i}", [x, y, z], sz(w, h, .18), GLASS, **k))
        tr.append(box(f"mv{i}", [x, y, z], sz(.08, h, .22), trim, **k)); tr.append(box(f"sill{i}", [x, y-h/2-.14, z], sz(w+.4, .12, .3), trim, **k))
    n = 0
    for y in ys:
        for x in (v for v in xs if v >= 0):
            for f, s in (("f", 1), ("b", -1)):
                if f in faces: one(n, x, y, z0+s*D/2, False); n += 1
        if "s" in faces:
            for z in (zs or ()): one(n, W/2, y, z0+z, True); n += 1
    return tr, gl

def columns(xs, y0, y1, z, r, c=TRIM):
    out = []
    for i, x in enumerate(xs):
        out += [cyl(f"col{i}", [x, (y0+y1)/2, z], r, y1-y0, c), box(f"base{i}", [x, y0+r*.4, z], [r*2.7, r*.8, r*2.7], c), box(f"cap{i}", [x, y1-r*.35, z], [r*2.7, r*.7, r*2.7], c)]
    return out

def library(t, dim):
    brick = "#c8694a"
    walls = [span("block", -5, 5, 0, 5, -3, 3, brick), span("hole", -1.1, 1.1, 0, 2.7, 2.6, 4, "#5a3526", mode="sub")]
    tr, gl = windows(10, 6, (-3.6, -2.1, 2.1, 3.6), (2.4,), .9, 2.1, zs=(-1.4, 1.4))
    stone = [span("cornice", -5.25, 5.25, 4.85, 5.3, -3.25, 3.25, TRIM), span("plinth", -5.15, 5.15, 0, .4, -3.15, 2.62, "#c9c2b4"), span("plinth_b", 1.3, 5.15, 0, .4, 2.5, 3.15, "#c9c2b4", mirror="x"), span("step", -1.6, 1.6, 0, .25, 2.9, 4.0, "#c9c2b4"),
             span("jamb", 1.1, 1.4, 0, 2.9, 2.9, 3.2, TRIM, mirror="x"), span("lintel", -1.5, 1.5, 2.7, 3.1, 2.9, 3.25, TRIM), span("parapet", -1.9, 1.9, 5.2, 5.8, 2.2, 3.1, TRIM)]
    door = [span("leaf", .04, 1.05, .1, 2.65, 2.75, 2.95, "#2f7d5c", mirror="x"), ball("knob", [.2, 1.3, 2.98], .17, YEL, mirror="x")]
    # the big open book standing on the parapet
    cover = [grp("half", [box("cov", [1.25, 0, 0], [2.6, 2.3, .22], "#2f5fc0")], rotate=[0, -14, 0], mirror="x"), box("spine", [0, 0, -.02], [.3, 2.36, .3], "#2f5fc0")]
    pages = [grp("page", [box("leaf", [1.18, .04, .16], [2.32, 2.02, .2], "#fffaea"), *[box(f"ln{i}", [1.18, .65-i*.36, .28], [1.75, .11, .08], "#5a6270") for i in range(5)]], rotate=[0, -14, 0], mirror="x")]
    book = lambda s: [grp("book", s, at=[0, 6.9, 2.75])]
    return (["public library", "book house"], "Town library of red brick with tall windows, a green double door and a big open book standing over the entrance.",
            [("Brick", "brick", walls), ("Concrete", "concrete", stone), ("Lumber", "lumber", tr), ("Clear_glass", "clear_glass", gl), ("Wood_door", "wood", door), ("Lumber_book", "lumber", book(cover)), ("Paper", "paper", book(pages))],
            dict(hollow=("Brick",), setting=("town",), parts={"door": part(["Wood_door"], "slide", [0, 1.3, 2.85], [1, 0, 0])}))

def jail(t, dim):
    st, iron = "#9ba3ad", "#3a414b"
    holes = [(x, y) for x in (-3.0, -1.6, 1.6, 3.0) for y in (1.6, 3.7)]
    walls = [span("block", -4, 4, 0, 5, -3, 3, st), span("tower", -1.2, 1.2, 0, 6.6, 1.6, 3.35, "#848d99"),
             *[span(f"h{i}", x-.45, x+.45, y-.55, y+.55, 2.6, 4, "#1d2128", mode="sub") for i, (x, y) in enumerate(holes)],
             span("doorhole", -.7, .7, 0, 2.3, 2.95, 4, "#1d2128", mode="sub"), span("top_win", -.45, .45, 4.3, 5.4, 2.9, 4, "#1d2128", mode="sub"),
             *[span(f"sh{i}", 3.6, 5, 1.1, 2.1, z-.45, z+.45, "#1d2128", mode="sub") for i, z in enumerate((-1.2, 1.2))], *[span(f"sl{i}", -5, -3.6, 1.1, 2.1, z-.45, z+.45, "#1d2128", mode="sub") for i, z in enumerate((-1.2, 1.2))],
             grp("beds", [box("b", [0, 2.55, 0], [8.4, .05, 6.4], "#6f7883", mode="sub"), box("bt", [0, 2.55, 3.35], [2.5, .05, .1], "#6f7883", mode="sub")], mode="sub")]
    cren = [grp("cf", [box("m", [0, 0, 0], [.7, .55, .45], "#848d99")], at=[0, 5.2, 2.78], repeat=lin(2, 1, 1, 6.5, 0, 0)), grp("cf2", [box("m", [0, 0, 0], [.7, .55, .45], "#848d99")], at=[0, 5.2, 2.78], repeat=lin(2, 1, 1, 4.0, 0, 0)),
            grp("cb", [box("m", [0, 0, 0], [.7, .55, .45], "#848d99")], at=[0, 5.2, -2.78], repeat=lin(6, 1, 1, 1.46, 0, 0)), grp("cs", [box("m", [3.78, 0, 0], [.45, .55, .7], "#848d99")], at=[0, 5.2, 0], repeat=lin(1, 1, 4, 0, 0, 1.5), mirror="x"),
            grp("ct", [box("m", [0, 0, 0], [.55, .5, .55], "#848d99")], at=[0, 6.8, 2.47], repeat=lin(3, 1, 3, .92, 0, .59))]
    bars = []
    for i, (x, y) in enumerate(holes): bars += [rod(f"v{i}_{j}", [x+d, y-.58, 2.96], [x+d, y+.58, 2.96], .065, iron) for j, d in enumerate((-.24, 0, .24))] + [rod(f"hz{i}", [x-.5, y, 2.96], [x+.5, y, 2.96], .06, iron)]
    bars += [rod(f"tw{j}", [d, 4.25, 3.3], [d, 5.45, 3.3], .065, iron) for j, d in enumerate((-.22, 0, .22))]
    for s in (-1, 1):
        for i, z in enumerate((-1.2, 1.2)): bars += [rod(f"s{s}{i}{j}", [s*3.95, 1.05, z+d], [s*3.95, 2.15, z+d], .065, iron) for j, d in enumerate((-.24, 0, .24))]
    gate = [rod(f"g{j}", [x, .05, 3.2], [x, 2.28, 3.2], .07, iron) for j, x in enumerate((-.55, -.28, 0, .28, .55))] + [rod(f"gh{j}", [-.68, y, 3.2], [.68, y, 3.2], .08, iron) for j, y in enumerate((.3, 1.3, 2.1))] + [box("lock", [.3, 1.1, 3.25], [.3, .35, .14], YEL)]
    return (["prison", "police cell", "gaol"], "Grey stone jail with a gate tower, battlements and barred windows all round.",
            [("Stone", "stone", walls+cren), ("Iron", "iron", bars), ("Iron_gate", "iron", gate)], dict(hollow=("Stone",), setting=("town",), parts={"gate": part(["Iron_gate"], "hinge", [-.68, 1.2, 3.2], [0, 1, 0])}))

def mansion(t, dim):
    wall, roofc = "#f3dfae", "#3f5f86"
    walls = [span("mid", -3.6, 3.6, 0, 6.2, -3, 2.6, wall), span("wing", 3.5, 7.4, 0, 4.6, -2.6, 2.2, wall, mirror="x"), span("doorhole", -.8, .8, .4, 3.1, 2.3, 3, "#5a3526", mode="sub"),
             span("ch", 2.2, 2.9, 6.0, 8.6, -1.6, -.9, "#b8583a", mirror="x")]
    roof = [
        grp("mr", [tri("m", 6.2, 2.1, 7.6, roofc)], at=[0, 6.15, -.2], rotate=[0, 90, 0]), grp("wr", [grp("w", [tri("w", 5.4, 1.7, 4.2, roofc)], at=[5.6, 4.55, -.2], rotate=[0, 90, 0])], mirror="x"),
        tri("front", 4.4, 1.7, 1.6, roofc, at=(0, 6.15, 3.1))]
    tr, gl = windows(7.2, 5.6, (-2.6, 2.6), (1.7, 4.4), .9, 1.5, z0=-.2)
    tr2, gl2 = windows(14.8, 4.8, (-6.4, -4.8, 4.8, 6.4), (1.5, 3.4), .85, 1.2, zs=(-1.2, 1.2), z0=-.2)
    tr3, gl3 = windows(7, 5.6, (0,), (4.5,), 1.1, 1.4, faces="f", z0=-.2)
    stone = [span("porch", -2.4, 2.4, 0, .4, 2.4, 4.4, "#d8d2c6"), span("step", -1.8, 1.8, 0, .2, 4.3, 4.9, "#d8d2c6"), span("balcony", -2.4, 2.4, 3.25, 3.6, 2.5, 4.3, TRIM),
             *columns((-2.0, -1.15, 1.15, 2.0), .4, 3.3, 3.95, .2), span("band", -3.7, 3.7, 6.0, 6.3, -3.1, 2.7, TRIM), span("wband", 3.55, 7.5, 4.45, 4.7, -2.7, 2.3, TRIM, mirror="x"),
             *[rod(f"bal{i}", [x, 3.5, 4.15], [x, 4.05, 4.15], .07, TRIM) for i, x in enumerate((-2.2, -1.65, -1.1, -.55, 0, .55, 1.1, 1.65, 2.2))], span("rail", -2.35, 2.35, 4.0, 4.15, 4.05, 4.25, TRIM)]
    door = [span("leaf", .03, .76, .4, 3.05, 2.45, 2.65, "#7a2f3a", mirror="x"), ball("knob", [.17, 1.6, 2.7], .14, YEL, mirror="x")]
    return (["villa", "manor", "manor house", "big house"], "Grand cream mansion with two wings, a columned porch with a balcony, blue roofs, two chimneys and many windows.",
            [("Plaster", "plaster", walls), ("Roof_tile", "roof_tile", roof), ("Lumber", "lumber", tr+tr2+tr3), ("Clear_glass", "clear_glass", gl+gl2+gl3), ("Marble", "marble", stone), ("Wood_door", "wood", door)],
            dict(hollow=("Plaster",), setting=("town",), parts={"door": part(["Wood_door"], "slide", [0, 1.7, 2.55], [1, 0, 0])}))

def museum(t, dim):
    st, col = "#e4d9c0", "#fbf6ea"
    steps = [span(f"s{i}", -6.4+i*.3, 6.4-i*.3, 0, .35*(i+1), -4.2+i*.2, 5.4-i*.5, "#c9c0ac") for i in range(3)]
    walls = [span("cella", -5.2, 5.2, 1.0, 5.6, -3.6, 1.6, st), span("doorhole", -1.0, 1.0, 1.0, 3.9, 1.2, 2.4, "#4a3322", mode="sub"),
             *[span(f"n{i}", x-.4, x+.4, 2.0, 4.4, 1.45, 2.4, "#8a7f6a", mode="sub") for i, x in enumerate((-4, -2.4, 2.4, 4))],
             grp("side", [box("n", [5.2, 3.2, z], [.3, 2.4, .8], "#8a7f6a", mode="sub") for z in (-2.4, -.9, .6)], mode="sub", mirror="x")]
    cols = columns([-5.0+i*2.0 for i in range(6)], 1.0, 5.6, 3.3, .38, col)
    top = [span("beam", -5.6, 5.6, 5.55, 6.3, -3.9, 3.9, st), tri("pediment", 11.4, 2.5, .9, col, at=(0, 6.25, 3.35)), tri("back", 11.4, 2.5, .9, col, at=(0, 6.25, -3.35)),
           tri("tymp", 9.0, 1.9, .25, "#c9a86a", at=(0, 6.4, 3.85)), cyl("disc", [0, 7.1, 3.98], .5, .2, col, axis="z"), grp("trigl", [box("t", [0, 0, 0], [.3, .5, .12], "#b9ae94")], at=[0, 5.95, 3.93], repeat=lin(11, 1, 1, 1.0, 0, 0))]
    roof = [grp("roof", [tri("r", 11.8, 2.6, 6.0, "#b5523a")], at=[0, 6.25, 0])]
    door = [span("leaf", .03, .98, 1.0, 3.85, 1.35, 1.6, "#5a7a68", mirror="x"), ball("knob", [.2, 2.3, 1.66], .18, YEL, mirror="x")]
    return (["art museum", "gallery", "art gallery"], "Museum like a temple: wide steps, six white columns, a triangular gable and a red roof.",
            [("Marble", "marble", walls+cols+top), ("Concrete", "concrete", steps), ("Roof_tile", "roof_tile", roof), ("Bronze_door", "bronze", door)],
            dict(hollow=("Marble",), setting=("town",), parts={"door": part(["Bronze_door"], "slide", [0, 2.4, 1.5], [1, 0, 0])}))

def airport(t, dim):
    wall = "#eef1f4"
    ground = [span("apron", -8, 8, 0, .15, -4, 5, "#7d848d"), *[span(f"ln{i}", x, x+1.0, .1, .19, 3.6, 3.85, YEL) for i, x in enumerate((-7.2, -5.2, -3.2, -1.2, .8, 2.8, 4.8))]]
    hall = [span("hall", -7, 2.6, .1, 3.0, -2.8, 1.0, wall), grp("vault", [cyl("o", [0, 0, 0], 2.3, 10.0, "#3b86c8", axis="x"), box("low", [0, -2.5, 0], [12, 5, 6], "#3b86c8", mode="sub")], at=[-2.2, 2.9, -.9], size=1)]
    hall[1]["children"][0]["size"] = [4.6, 10.0, 4.6]
    tr, gl = [], [span("front", -6.6, 2.2, .5, 2.6, .9, 1.1, GLASS)]
    tr = [grp("mull", [box("m", [0, 0, 0], [.14, 2.2, .14], W_)], at=[-2.2, 1.55, 1.1], repeat=lin(8, 1, 1, 1.25, 0, 0)), span("sill", -6.8, 2.4, .35, .55, .9, 1.2, W_), span("canopy", -7.2, 2.8, 2.6, 2.85, .8, 2.1, W_),
          *[rod(f"cp{i}", [x, .1, 1.95], [x, 2.7, 1.95], .09, W_) for i, x in enumerate((-6.8, -3.8, -.6, 2.4))]]
    tower = [cyl("shaft", [5.2, 3.4, -.6], .85, 6.8, wall), cyl("collar", [5.2, 6.7, -.6], 1.3, .35, "#c9ced4"), cyl("cap", [5.2, 8.45, -.6], 1.75, .35, RED), cyl("cap2", [5.2, 8.75, -.6], .9, .35, RED),
             *[span(f"slit{i}", 5.0, 5.4, y, y+.7, .15, .35, "#3b4a5a") for i, y in enumerate((1.3, 3.0, 4.7))], rod("link", [2.4, 1.2, -.6], [4.6, 1.2, -.6], .55, wall)]
    cab = [lathe("cab", [5.2, 7.55, -.6], [[1.15, -.75], [1.55, .75]], GLASS)]
    mast = [rod("ant", [5.2, 8.8, -.6], [5.2, 10.2, -.6], .1, DK), ball("light", [5.2, 10.2, -.6], .35, RED), *[rod(f"cm{i}", [5.2+1.2*math.cos(a), 6.75, -.6+1.2*math.sin(a)], [5.2+1.62*math.cos(a), 8.4, -.6+1.62*math.sin(a)], .08, W_) for i, a in enumerate(np.arange(8)*math.tau/8)]]
    plane = [rod("fus", [-4.1, 6.0, .2], [-.5, 6.0, .2], .42, W_, round=1), box("wing", [-2.4, 6.0, .2], [1.0, .2, 4.2], RED), box("fin", [-3.85, 6.65, .2], [.7, 1.0, .18], RED, rotate=[0, 0, 25]), box("tail", [-3.9, 6.05, .2], [.55, .14, 1.6], RED),
             ball("nose", [-.6, 6.05, .2], .84, W_), box("cockpit", [-.55, 6.25, .2], [.35, .25, .7], "#3b86c8"), rod("post", [-2.4, 4.9, .2], [-2.4, 6.0, .2], .16, GREY)]
    return (["airport terminal", "control tower"], "Small airport: glass terminal with a blue curved roof and a plane model on top, and a control tower with an antenna.",
            [("Concrete", "concrete", ground), ("Plaster", "plaster", hall+tower), ("Clear_glass", "clear_glass", gl+cab), ("Steel", "steel", tr+mast), ("Plastic", "plastic", plane)], dict(hollow=("Plaster",), setting=("town",)))

def gym(t, dim):
    wall = "#ff9a2e"
    walls = [span("block", -5, 5, 0, 4.6, -3.5, 2.5, wall), span("front", -4.4, 4.4, .5, 3.4, 2.2, 3, "#3a3f48", mode="sub"),
             *[span(f"sw{i}", x0, x1, 1.6, 3.4, z-.7, z+.7, "#3a3f48", mode="sub") for i, (x0, x1, z) in enumerate(((4.8, 6, -1.6), (4.8, 6, .7), (-6, -4.8, -1.6), (-6, -4.8, .7)))]]
    gl = [span("g", -4.4, 4.4, .5, 3.4, 2.15, 2.3, GLASS), *[span(f"sg{i}", x, x+.12, 1.6, 3.4, z-.7, z+.7, GLASS) for i, (x, z) in enumerate(((4.78, -1.6), (4.78, .7), (-4.9, -1.6), (-4.9, .7)))]]
    tr = [*[span(f"m{i}", x-.08, x+.08, .5, 3.4, 2.25, 2.45, W_) for i, x in enumerate((-2.9, -1.2, 1.2, 2.9))], span("sill", -4.5, 4.5, .3, .55, 2.25, 2.65, W_), span("roofedge", -5.2, 5.2, 4.4, 4.85, -3.7, 2.7, DK), span("door", -1.1, 1.1, 0, 2.6, 2.3, 2.5, DK), span("dg", -.9, -.1, .2, 2.4, 2.4, 2.56, GLASS), span("dg2", .1, .9, .2, 2.4, 2.4, 2.56, GLASS), span("canopy", -1.6, 1.6, 2.7, 2.95, 2.4, 3.5, DK)]
    bell = [rod("bar", [-2.9, 6.1, .6], [2.9, 6.1, .6], .2, CHROME), grp("pl", [cyl("big", [2.1, 6.1, .6], 1.15, .5, BLUE, axis="x", round=.2), cyl("small", [2.65, 6.1, .6], .8, .45, RED, axis="x", round=.2)], mirror="x"),
            *[rod(f"st{i}", [x, 4.7, .6], [x, 6.1, .6], .16, DK) for i, x in enumerate((-.8, .8))]]
    return (["fitness center", "sports hall", "gymnasium"], "Orange gym with a wide glass front and a giant dumbbell on the roof.",
            [("Brick", "brick", walls), ("Clear_glass", "clear_glass", gl), ("Steel", "steel", tr), ("Steel_sign", "steel", bell)], dict(hollow=("Brick",), setting=("town",)))

def supermarket(t, dim):
    wall = "#f6efdd"
    walls = [span("block", -6, 6, 0, 4.2, -4, 2, wall), span("gable", -3, 3, 4.0, 6.6, 1.0, 2.15, "#2f9e58"), span("hole", -1.4, 1.4, 0, 2.6, 1.6, 2.6, "#3a3f48", mode="sub"),
             *[span(f"w{i}", x-1.5, x+1.5, .7, 2.6, 1.7, 2.6, "#3a3f48", mode="sub") for i, x in enumerate((-3.8, 3.8))]]
    roof = [span("edge", -6.2, 6.2, 4.0, 4.5, -4.2, 2.1, "#2f9e58"), span("cap", -3.2, 3.2, 6.5, 6.9, .9, 2.3, W_)]
    gl = [span("door", -1.4, 1.4, 0, 2.6, 1.7, 1.8, "#8fc8ea"), grp("w", [box("g", [3.8, 1.65, 1.82], [3.0, 1.9, .12], GLASS)], mirror="x")]
    tr = [span("dm", -.06, .06, 0, 2.6, 1.75, 1.9, DK), span("df", 1.35, 1.5, 0, 2.7, 1.8, 2.05, DK, mirror="x"), span("dt", -1.5, 1.5, 2.55, 2.72, 1.8, 2.06, DK),
          grp("wm", [box("m", [3.8, 1.65, 1.9], [.1, 1.9, .12], W_), box("s", [3.8, .65, 1.95], [3.2, .14, .25], W_)], mirror="x")]
    awn = []
    for i in range(16):
        x = -5.625+i*.75; c = RED if i % 2 else W_
        awn += [box(f"a{i}", [x, 3.15, 2.55], [.755, .12, 1.3], c, rotate=[20, 0, 0]), cyl(f"s{i}", [x, 2.9, 3.16], .18, .755, c, axis="x")]
    Y, z, c = 5.35, 2.3, W_
    cart = [rod(f"c{i}", [a, b, z], [d, e, z], .11, c) for i, (a, b, d, e) in enumerate(((-1.9, Y+.85, -1.35, Y+.7), (-1.35, Y+.7, -.75, Y-.45), (-.75, Y-.45, 1.0, Y-.45), (-1.2, Y+.45, 1.55, Y+.45), (1.55, Y+.45, 1.0, Y-.45), (-.95, Y, 1.28, Y),
             (-.4, Y+.45, -.2, Y-.45), (.5, Y+.45, .4, Y-.45), (-.75, Y-.45, -.55, Y-.75)))]
    cart += [cyl(f"wh{i}", [x, Y-.82, z], .22, .25, YEL, axis="z") for i, x in enumerate((-.55, .8))] + [rod("ax", [-.55, Y-.75, z], [.8, Y-.75, z], .08, c)] + [rod("mt", [x, Y, 2.05], [x, Y, z], .1, c) for x in (-1.0,)]
    return (["grocery store", "grocery", "market"], "Supermarket with sliding glass doors, big windows, a red and white awning and a shopping cart sign.",
            [("Plaster", "plaster", walls), ("Steel_roof", "steel", roof), ("Clear_glass", "clear_glass", gl), ("Steel", "steel", tr), ("Canvas", "canvas", awn), ("Plastic_sign", "plastic", cart)], dict(hollow=("Plaster",), setting=("town", "market")))

def chicken_coop(t, dim):
    wood, roofc, dk = "#c98a4a", "#c23b2e", "#3a2a1e"
    body = [span("box", -.9, .9, .55, 1.7, -.65, .65, wood), tri("gable", 1.8, .65, 1.3, wood, at=(0, 1.69, 0)), span("hole", -.25, .25, .6, 1.12, .3, 1, dk, mode="sub"), cyl("arch", [0, 1.12, .65], .25, .7, dk, axis="z", mode="sub"),
            grp("boards", [box("g", [0, 1.1, .66], [.025, 1.3, .05], "#8a5a2c", mode="sub")], at=[0, 0, 0], mode="sub", repeat=lin(2, 1, 1, 1.1, 0, 0)), cyl("win", [0, 1.9, .65], .15, .2, dk, axis="z", mode="sub"),
            span("nest", .85, 1.35, .7, 1.25, -.5, .4, wood)]
    frame = [grp("leg", [box("l", [.78, .32, .53], [.14, .66, .14], "#7a4a26")], mirror="xz"), ring("winrim", -.03, .03, .2, .14, TRIM), grp("trim", [box("t", [.9, 1.12, .65], [.1, 1.2, .1], TRIM)], mirror="x"),
             box("sill", [0, .56, .7], [1.85, .1, .12], TRIM), grp("ramp", [box("plank", [0, 0, 0], [.46, .06, .95], wood), *[box(f"r{i}", [0, .045, -.33+i*.22], [.44, .045, .06], "#7a4a26") for i in range(4)]], at=[0, .29, 1.0], rotate=[34, 0, 0])]
    frame[1] = grp("rim", [ring("r", -.03, .03, .2, .14, TRIM)], at=[0, 1.9, .67], rotate=[90, 0, 0])
    a = math.degrees(math.atan2(.65, .9))
    roof = [grp(f"sl{s}", [box("s", [0, 0, 0], [1.3, .1, 1.62], roofc), *[box(f"j{i}", [-.4+i*.4, .06, 0], [.025, .05, 1.7], "#8a2a22", mode="sub") for i in range(3)]], at=[s*.54, 2.0, 0], rotate=[0, 0, -s*a]) for s in (-1, 1)]
    roof += [rod("ridge", [0, 2.4, -.82], [0, 2.4, .82], .08, "#8a2a22"), box("nestlid", [1.14, 1.3, -.05], [.6, .09, 1.0], roofc, rotate=[0, 0, -18])]
    straw = [ball(f"st{i}", [x, .06, z], [.3, .12, .22], "#e8c450") for i, (x, z) in enumerate(((-.7, .55), (-.55, .75), (.7, .5), (.78, -.3)))]
    return (["hen house", "henhouse", "chicken house"], "Little wooden chicken coop on legs with a red roof, a ramp up to its door and a nest box on the side.",
            [("Lumber", "lumber", body), ("Wood", "wood", frame), ("Roof_tile", "roof_tile", roof), ("Straw", "straw", straw)], dict(hollow=("Lumber",), setting=("farm",)))

def hotel(t, dim):
    wall = "#e7788f"
    walls = [span("block", -4, 4, 0, 11, -2.5, 2.5, wall), span("lobby", -2.2, 2.2, 0, 2.6, 2.0, 3, "#4a3040", mode="sub")]
    tr, gl = windows(8, 5, (-3, -1, 1, 3), (4.1, 6.3, 8.5), 1.0, 1.3, zs=(-1.1, 1.1))
    tr2, gl2 = windows(8, 5, (-3.1,  3.1), (1.6,), .9, 1.5, faces="f")
    trim = [span("top", -4.25, 4.25, 10.8, 11.35, -2.75, 2.75, TRIM), span("band", -4.15, 4.15, 2.75, 3.05, -2.65, 2.65, TRIM)]
    for i, y in enumerate((3.3, 5.5, 7.7)):
        trim += [span(f"bal{i}", -3.8, 3.8, y-.12, y+.06, 2.4, 3.15, TRIM), span(f"rail{i}", -3.8, 3.8, y+.55, y+.67, 3.03, 3.15, TRIM), grp(f"posts{i}", [box("p", [0, 0, 0], [.09, .55, .09], TRIM)], at=[0, y+.31, 3.09], repeat=lin(16, 1, 1, .5, 0, 0))]
    door = [span("door", -.9, .9, 0, 2.5, 2.05, 2.15, "#8fc8ea"), span("dm", -.06, .06, 0, 2.5, 2.1, 2.25, YEL), span("df", .9, 1.05, 0, 2.6, 2.05, 2.4, YEL, mirror="x")]
    canopy = [span("canopy", -2.0, 2.0, 2.65, 2.95, 2.3, 4.2, "#7a2a4a"), *[rod(f"pole{i}", [x, 0, 4.0], [x, 2.75, 4.0], .09, YEL) for i, x in enumerate((-1.8, 1.8))], span("carpet", -.9, .9, 0, .06, 2.0, 4.6, RED)]
    bed = [span("frame", -2.0, 2.0, 11.7, 12.05, -.2, .5, "#3b5fb0"), span("head", -2.2, -1.85, 11.2, 13.2, -.2, .5, "#3b5fb0"), span("foot", 1.85, 2.2, 11.2, 12.55, -.2, .5, "#3b5fb0"), span("mattress", -1.85, 1.85, 12.0, 12.45, -.15, .45, W_),
           ball("pillow", [-1.35, 12.65, .15], [1.0, .5, .55], W_), span("blanket", -.6, 1.9, 12.2, 12.65, -.22, .52, YEL, round=.2)]
    return (["inn", "motel"], "Tall pink hotel with rows of windows and balconies, a canopy with a red carpet and a big bed sign on the roof.",
            [("Plaster", "plaster", walls), ("Concrete", "concrete", trim), ("Lumber", "lumber", tr+tr2), ("Clear_glass", "clear_glass", gl+gl2+door[:1]), ("Brass", "brass", door[1:]), ("Cloth", "cloth", canopy), ("Steel_sign", "steel", bed)], dict(hollow=("Plaster",), setting=("town",)))

def office_building(t, dim):
    c = "#d5dbe2"
    core = [span("core", -3.5, 3.5, 0, 12, -2.8, 2.8, "#3d78b0"), span("lobby", -1.4, 1.4, 0, 2.3, 2.4, 3, "#2a3440", mode="sub")]
    frame = [grp("slabs", [box("s", [0, 0, 0], [7.4, .6, 6.0], c), box("hole", [0, 0, 0], [6.8, 1, 5.4], c, mode="sub")], at=[0, 7.4, 0], repeat=lin(1, 5, 1, 0, 2.2, 0)),
             grp("corner", [box("p", [3.55, 6, 2.85], [.45, 12, .45], c)], mirror="xz"), grp("mf", [box("m", [0, 0, 0], [.16, 9.2, .16], c)], at=[0, 7.4, 2.86], repeat=lin(5, 1, 1, 1.18, 0, 0)),
             grp("mb", [box("m", [0, 0, 0], [.16, 9.2, .16], c)], at=[0, 7.4, -2.86], repeat=lin(5, 1, 1, 1.18, 0, 0)), grp("ms", [box("m", [3.56, 0, 0], [.16, 9.2, .16], c)], at=[0, 7.4, 0], repeat=lin(1, 1, 4, 0, 0, 1.15), mirror="x"),
             span("roof", -3.8, 3.8, 11.9, 12.4, -3.1, 3.1, c), span("canopy", -2.0, 2.0, 2.45, 2.7, 2.6, 3.9, DK), span("plinth", -3.8, 3.8, 0, .2, -3.1, 3.6, "#9aa0a8")]
    top = [span("unit", -2.4, -.8, 12.3, 13.1, -1.6, -.2, GREY), span("unit2", .5, 2.2, 12.3, 12.9, .2, 1.6, GREY), cyl("fan", [-1.6, 13.15, -.9], .5, .15, DK), span("hut", .8, 2.2, 12.3, 13.7, -2.0, -.8, c), rod("ant", [1.5, 13.6, -1.4], [1.5, 15.0, -1.4], .1, DK)]
    door = [span("leaf", .03, 1.2, .1, 2.25, 2.55, 2.68, "#9fd4f0", mirror="x"), span("handle", .15, .28, .9, 1.5, 2.65, 2.82, CHROME, mirror="x")]
    return (["office", "office block", "offices"], "Six-floor office block of blue glass between pale floor bands, with a canopy door and machines on the flat roof.",
            [("Clear_glass", "clear_glass", core), ("Concrete", "concrete", frame), ("Steel", "steel", top), ("Steel_door", "steel", door)], dict(hollow=("Clear_glass",), setting=("town",), parts={"door": part(["Steel_door"], "slide", [0, 1.2, 2.6], [1, 0, 0])}))

def factory(t, dim):
    brick, roofc = "#b8573c", "#5d6b7a"
    walls = [span("hall", -5, 3, 0, 4, -3, 3, brick), span("gate", -2.6, .2, 0, 2.8, 2.6, 4, "#2a2f36", mode="sub"),
             *[span(f"w{i}", x-.5, x+.5, 1.6, 3.2, 2.85, 4, "#2a2f36", mode="sub") for i, x in enumerate((-3.9, 1.5))], grp("bs", [box("b", [0, 2.2, z], [8.4, 1.4, .9], "#2a2f36", mode="sub") for z in (-1.6, .9)], at=[-1, 0, 0], mode="sub")]
    saw = []
    for i, x in enumerate((-3.67, -1.0, 1.67)):
        saw.append(grp(f"t{i}", [tri("r", 5.3, 1.6, 6.2, roofc), box("half", [-2.0, 1.0, 0], [4, 3, 8], roofc, mode="sub")], at=[x-1.33, 3.95, 0]))
    gl = [*[span(f"sk{i}", x-1.45, x-1.3, 4.15, 5.3, -2.7, 2.7, GLASS) for i, x in enumerate((-3.67, -1.0, 1.67))], *[span(f"g{i}", x-.5, x+.5, 1.6, 3.2, 2.8, 2.9, GLASS) for i, x in enumerate((-3.9, 1.5))],
          grp("bsg", [box(f"g{z}", [s*3.9, 2.2, z], [.14, 1.4, .9], GLASS) for z in (-1.6, .9) for s in (-1, 1)], at=[-1, 0, 0])]
    chim = []
    for i, (x, h) in enumerate(((3.9, 10.0), (5.5, 8.4))):
        chim += [lathe(f"ch{i}", [x, h/2, -1.2], [[.75, -h/2], [.5, h/2]], brick), ring(f"lip{i}", h-.3, h+.1, .68, .36, "#e8e2d4", at=(x, 0, -1.2)),
                 ring(f"b{i}", h-1.6, h-1.0, .66, .4, "#e8e2d4", at=(x, 0, -1.2))]
    chim += [span("link", 2.8, 5.8, 0, 2.6, -2.2, -.2, brick)]
    door = [span("roll", -2.6, .2, 1.3, 2.8, 2.7, 2.85, "#c9d0d8"), *[span(f"sl{i}", -2.6, .2, 1.5+i*.35, 1.58+i*.35, 2.8, 2.92, GREY) for i in range(4)]]
    trim = [span("lintel", -2.85, .45, 2.8, 3.1, 2.9, 3.15, YEL), span("base", -5.15, -2.7, 0, .35, -3.15, 3.15, "#8d8f94"), span("base2", .3, 3.15, 0, .35, -3.15, 3.15, "#8d8f94"), span("base3", -2.8, .4, 0, .35, -3.15, 2.4, "#8d8f94")]
    smoke = {f"smoke_{i+1}": {"for": "smoke", "at": [x, h+.1, -1.2], "size": .7} for i, (x, h) in enumerate(((3.9, 10.0), (5.5, 8.4)))}
    return (["works", "workshop building", "manufacturing plant"], "Brick factory with a saw-tooth glass roof, a half-open roller door and two tall banded chimneys.",
            [("Brick", "brick", walls+chim), ("Steel_roof", "steel", saw), ("Clear_glass", "clear_glass", gl), ("Concrete", "concrete", trim), ("Steel_door", "steel", door)], dict(hollow=("Brick",), setting=("town", "factory"), sockets=smoke))

def apartment_building(t, dim):
    brick = "#e8b25a"
    walls = [span("block", -4, 4, 0, 10, -2.6, 2.6, brick), span("dh", -.9, .9, 0, 2.5, 2.2, 3, "#4a3322", mode="sub")]
    tr, gl = windows(8, 5.2, (-2.8, 2.8), (1.6, 4.0, 6.4, 8.7), 1.3, 1.3, zs=(-1.2, 1.2))
    tr2, gl2 = windows(8, 5.2, (0,), (4.0, 6.4, 8.7), 1.0, 1.3, faces="fb")
    trim = [span("top", -4.25, 4.25, 9.85, 10.3, -2.85, 2.85, "#8a5a3a"), span("base", 1.0, 4.15, 0, .4, -2.75, 2.75, "#9a9ea4", mirror="x"), span("hood", -1.4, 1.4, 2.6, 2.85, 2.5, 3.4, "#8a5a3a"), span("step", -1.2, 1.2, 0, .18, 2.5, 3.4, "#b9bcc0")]
    bal = []
    for i, y in enumerate((3.15, 5.55, 7.85)):
        for s, col in ((-1, "#2f8fd6"), (1, "#2f8fd6")):
            bal += [span(f"sl{i}{s}", s*2.8-1.0, s*2.8+1.0, y-.1, y+.08, 2.5, 3.35, TRIM), span(f"fr{i}{s}", s*2.8-1.0, s*2.8+1.0, y+.05, y+.65, 3.22, 3.34, col),
                    *[span(f"si{i}{s}{j}", s*2.8+e-.06, s*2.8+e+.06, y+.05, y+.65, 2.55, 3.3, col) for j, e in enumerate((-.94, .94))]]
    pots = [ball(f"pl{i}", [x, y, 3.1], [.6, .5, .4], GRN) for i, (x, y) in enumerate(((-3.3, 3.45), (2.4, 5.85), (-2.4, 8.15), (3.3, 8.15)))]
    tank = [cyl("tank", [-2, 11.3, -.5], .9, 1.4, "#9a6a3a"), lathe("lid", [-2, 12.3, -.5], [[1.05, -.3], [.05, .3]], "#5d6b7a"), *[rod(f"tl{i}", [-2+a, 10.2, -.5+b], [-2+a, 10.7, -.5+b], .09, DK) for i, (a, b) in enumerate(((.6, .6), (.6, -.6), (-.6, .6), (-.6, -.6)))], span("hut", 1.2, 3.0, 10.25, 11.4, -1.5, .2, brick)]
    door = [span("leaf", .03, .88, .15, 2.45, 2.35, 2.55, "#2f8f66", mirror="x"), ball("knob", [.18, 1.25, 2.6], .14, YEL, mirror="x")]
    return (["apartments", "flats", "apartment block", "block of flats"], "Four-floor apartment block with balconies and pot plants, a water tank on the roof and a green front door.",
            [("Brick", "brick", walls), ("Concrete", "concrete", trim), ("Lumber", "lumber", tr+tr2), ("Clear_glass", "clear_glass", gl+gl2), ("Steel", "steel", bal), ("Leaf", "leaf", pots), ("Wood", "wood", tank), ("Wood_door", "wood", door)],
            dict(hollow=("Brick",), setting=("town",), parts={"door": part(["Wood_door"], "slide", [0, 1.3, 2.45], [1, 0, 0])}))

# ---------------------------------------------------------------- animals (about 2 units long; make() scales them)
def beast(t, dim, aka, about, coat, E=(), core=None, **k):
    k.setdefault("mat", "fur"); k.setdefault("name", "Fur"); k.setdefault("setting", "forest"); k.setdefault("thick", .03)
    return make(t, aka, about, dim, coat, E, list(core or coat[:1]), **k)
def B_(n, at, d, c, b=.02, **k): return ball(n, list(at), list(d) if isinstance(d, (tuple, list)) else [d]*3, c, blend=b, **k)
def ears(c, inner, a, b, r, n="ear"):
    mid = [(x+y)/2 for x, y in zip(a, b)]
    return [spl(n, [(*a, r*.8), (*mid, r), (*b, .022)], c, .01, **M), rod(n+"_in", [a[0], a[1]+.03, a[2]+r*.7], [mid[0], mid[1], mid[2]+r*.8], r*.45, inner, **M)]

def warthog(t, dim):
    c, dk, pale = "#8a7468", "#3d2e28", "#b59c8c"
    body = [spl("body", [(0, .72, .32, .33), (0, .68, -.05, .32), (0, .70, -.42, .25)], c, 0)]
    head = [spl("head", [(0, .84, .52, .27), (0, .70, .80, .18), (0, .52, 1.02, .14)], c, .06), B_("disc", (0, .50, 1.13), (.36, .28, .14), pale, .02), B_("nostril", (.07, .52, 1.20), (.07, .09, .06), dk, 0, **M),
            spl("wart", [(.17, .74, .80, .07), (.30, .76, .83, .03)], pale, .01, **M), spl("wart2", [(.12, .60, .97, .05), (.22, .60, 1.00, .025)], pale, .01, **M)]
    tusk = [spl("tusk", [(.11, .48, 1.02, .055), (.27, .47, 1.12, .045), (.33, .62, 1.12, .03), (.30, .74, 1.08, .018)], "#f6efd8", 0, **M)]
    mane = [spl("mane", [(0, 1.14, .52, .04), (0, 1.12, .28, .09), (0, .98, -.05, .07), (0, .94, -.30, .03)], dk, .02)]
    mane += [spl(f"br{i}", [(0, 1.08-i*.03, .42-i*.14, .05), (0, 1.33-i*.05, .32-i*.15, .02)], dk, .01) for i in range(5)]
    lg = legs("fl", c, [(.19, .66, .32, .13), (.21, .36, .34, .085), (.21, .11, .36, .065)], dk)+legs("hl", c, [(.18, .66, -.38, .15), (.21, .38, -.44, .085), (.21, .11, -.38, .065)], dk)
    tl = [spl("tail", [(0, .80, -.62, .045), (0, 1.02, -.78, .032), (0, 1.28, -.78, .025)], c, .01), B_("tuft", (0, 1.30, -.78), (.11, .17, .11), dk)]
    E = bigeyes(head[:1], (0, .84, .60), 46, 26, .045)
    return beast(t, dim, ["wild pig", "boar"], "Warthog: grey-brown wild pig with a big flat snout, curved tusks, face warts, a bristly dark mane and its tufted tail held straight up.",
                 body+head+ears(c, "#d8a89a", (.17, 1.00, .56), (.30, 1.22, .52), .08)+mane+lg+tl, E, body, meat="pork", mat="skin", name="Skin", horn=tusk, extra=[("Hair", "hair", [], .8)])
def mole(t, dim):
    c, pk = "#3d3a44", "#f2a0a8"
    body = [spl("body", [(0, .44, .10, .30), (0, .46, -.18, .35), (0, .38, -.50, .22)], c, 0)]
    head = [spl("head", [(0, .46, .24, .26), (0, .44, .52, .13), (0, .42, .72, .065)], c, .06), B_("nose", (0, .43, .79), (.15, .13, .11), pk, .01)]
    paws = [B_("paw", (.37, .25, .40), (.30, .10, .26), pk, .01, rotate=[0, 25, 0], **M), *[spl(f"claw{i}", [(.30+i*.09, .24, .47-i*.02, .032), (.31+i*.11, .20, .62-i*.04, .022)], "#fff2dc", 0, **M) for i in range(3)],
            spl("arm", [(.22, .38, .28, .10), (.36, .26, .38, .07)], c, .03, **M), B_("foot", (.24, .22, -.40), (.18, .09, .24), pk, **M)]
    tl = [spl("tail", [(0, .36, -.66, .05), (0, .42, -.84, .025)], pk, .01)]
    E = eyes(head[:1], (0, .46, .34), 34, 24, .030, .3, c="#08070a")
    hill = [lathe("hill", [0, .11, 0], [[.82, -.11], [.62, .04], [.34, .12]], "#8a5a38"), *[ball(f"cl{i}", [.66*math.cos(i*1.26), .08, .66*math.sin(i*1.26)], [.2, .14, .2], "#6e4428") for i in range(5)]]
    return beast(t, dim, ["moles", "digger"], "Mole on its earth mound: round dark velvet body, pink pointed nose and broad pink digging paws with pale claws.",
                 body+head+paws+tl, E, body, extra=[("Soil", "soil", hill, .95)], setting="garden")
def coyote(t, dim):
    c, lt, dk = "#b89568", "#ecdcbe", "#3a2a20"
    body = [spl("body", [(0, .98, .34, .24), (0, .95, .0, .19), (0, .96, -.38, .18)], c, 0)]
    head = [spl("neck", [(0, 1.02, .38, .18), (0, 1.32, .60, .13)], c, .06), B_("head", (0, 1.38, .66), (.34, .30, .32), c, .03), spl("snout", [(0, 1.35, .76, .105), (0, 1.28, 1.08, .050)], c, .03),
            B_("jaw", (0, 1.26, .86), (.14, .09, .34), lt, .02), B_("cheek", (.09, 1.30, .72), (.16, .16, .18), lt, .02, **M), B_("nose", (0, 1.29, 1.13), (.09, .08, .07), "#181214", .005), B_("chest", (0, .92, .46), (.26, .40, .24), lt, .05)]
    lg = legs("fl", c, [(.14, .94, .34, .10), (.15, .52, .38, .055), (.15, .09, .40, .045)], lt)+legs("hl", c, [(.13, .94, -.36, .13), (.16, .62, -.28, .07), (.15, .36, -.50, .05), (.15, .09, -.42, .042)], lt)
    tl = [spl("tail", [(0, 1.00, -.52, .07), (0, .72, -.82, .15), (0, .44, -.98, .10)], c, .02), spl("tip", [(0, .49, -.96, .11), (0, .30, -1.05, .025)], dk, .02)]
    E = bigeyes(head[1:2], (0, 1.38, .66), 36, 16, .048)
    return beast(t, dim, ["prairie wolf", "coyotes"], "Coyote: lean sandy-tan wild dog with big pointed ears, a narrow muzzle, cream chest and a bushy black-tipped tail hanging low.",
                 body+head+ears(c, "#e8b8a0", (.11, 1.48, .62), (.24, 1.80, .58), .085)+lg+tl, E, body, setting="desert")
def groundhog(t, dim):
    c, c2, dk = "#8a5c38", "#d4a870", "#3e2818"
    body = [spl("body", [(0, .38, -.10, .38), (0, .72, -.02, .30), (0, 1.02, .08, .21)], c, 0)]
    head = [B_("head", (0, 1.24, .14), (.50, .42, .42), c, .06), B_("muzzle", (0, 1.16, .33), (.28, .20, .18), c2, .02), B_("nose", (0, 1.21, .43), (.10, .07, .06), "#2a1a14", .005),
            box("teeth", [0, 1.07, .395], [.09, .10, .045], "#fffaf0", round=.2), B_("ear", (.21, 1.43, .10), (.13, .13, .08), dk, .01, **M)]
    belly = patches("belly", body, [B_("u", (0, .68, .28), (.34, .80, .34), c2, 0)], c2, .006)
    arms = [spl("arm", [(.21, .88, .10, .09), (.20, .72, .28, .07), (.07, .72, .34, .055)], c, .02, **M), B_("paw", (.07, .71, .36), (.11, .09, .09), dk, **M)]
    feet = [B_("thigh", (.26, .25, .02), (.28, .36, .40), c, .05, **M), B_("foot", (.23, .055, .28), (.18, .11, .32), dk, .02, **M)]
    tl = [spl("tail", [(0, .20, -.40, .13), (0, .10, -.74, .09)], dk, .04)]
    E = eyes(head[:1], (0, 1.24, .14), 34, 14, .050, .3)
    return beast(t, dim, ["woodchuck", "marmot"], "Groundhog standing up on its hind legs: chubby brown body, cream belly, small round ears, two big front teeth and a short dark tail.",
                 body+head+[belly]+arms+feet+tl, E, body, setting="garden")
def weasel(t, dim):
    c, w, dk = "#a8602c", "#f8efd8", "#2a1c16"
    body = [spl("body", [(0, .46, .36, .16), (0, .50, .0, .15), (0, .46, -.42, .17)], c, 0)]
    head = [spl("neck", [(0, .50, .38, .13), (0, .78, .60, .10)], c, .05), B_("head", (0, .84, .66), (.26, .22, .28), c, .03), spl("snout", [(0, .82, .74, .075), (0, .79, .94, .035)], c, .02),
            B_("nose", (0, .795, .97), (.06, .05, .05), "#c8606a", .004), B_("ear", (.11, .95, .60), (.11, .12, .06), c, .008, **M), B_("earin", (.11, .95, .63), (.06, .07, .03), "#e8a890", 0, **M)]
    belly = patches("belly", body+head[:1], [spl("u", [(0, .74, .76, .10), (0, .44, .46, .12), (0, .34, .0, .11), (0, .32, -.36, .10)], w, 0), B_("chin", (0, .76, .80), (.14, .08, .20), w, 0)], w, .006)
    lg = legs("fl", c, [(.10, .42, .32, .07), (.12, .08, .38, .042)], w, .04)+legs("hl", c, [(.11, .44, -.40, .09), (.14, .24, -.34, .055), (.13, .07, -.42, .042)], w, .06)
    tl = [spl("tail", [(0, .48, -.56, .07), (0, .46, -.86, .06), (0, .58, -1.08, .055)], c, .02), spl("tip", [(0, .56, -1.05, .065), (0, .72, -1.22, .025)], dk, .02)]
    E = eyes(head[1:2], (0, .84, .66), 42, 18, .035, .25)
    return beast(t, dim, ["stoat", "ermine"], "Weasel: long slim russet body on short legs, cream throat and belly, small round ears and a long tail with a black tip.", body+head+[belly]+lg+tl, E, body)
def opossum(t, dim):
    c, w, k, pk = "#9a98a0", "#f4f2ee", "#2a262c", "#f0a8a8"
    body = [spl("body", [(0, .50, .22, .25), (0, .55, -.14, .31), (0, .48, -.46, .24)], c, 0)]
    head = [spl("head", [(0, .62, .38, .24), (0, .55, .66, .13), (0, .50, .92, .055)], w, .04), B_("nose", (0, .50, .96), (.11, .09, .08), "#e8707c", .004),
            B_("ear", (.19, .86, .38), (.19, .22, .07), k, .008, rotate=[0, 0, -20], **M), spl("mask", [(.09, .63, .66, .035), (.15, .68, .52, .055)], "#57525c", .01, **M)]
    lg = legs("fl", k, [(.18, .44, .24, .10), (.24, .10, .30, .055)], pk, .05)+legs("hl", k, [(.19, .46, -.36, .12), (.25, .10, -.38, .060)], pk, .05)
    tl = [spl("tail", [(0, .48, -.62, .085), (0, .24, -.90, .060), (.16, .10, -1.12, .048), (.44, .10, -1.08, .040), (.54, .22, -.88, .030)], pk, .01)]
    E = bigeyes(head[:1], (0, .62, .48), 40, 22, .045)
    wh = [spl(f"wh{i}", [(.05, .52-.02*i, .86, .02), (.28, .54-.07*i, .86, .02)], "#e8e4e0", 0, **M) for i in range(2)]
    return beast(t, dim, ["possum"], "Opossum: shaggy grey body, pointed white face with a pink nose, round black ears and a long bare pink tail curled at the end.",
                 body+head+lg+tl, E, body, extra=[("Hair", "hair", wh, .7)])
def cougar(t, dim):
    c, w, dk = "#c8904c", "#f6ead4", "#4a3020"
    body = [spl("body", [(0, .92, .40, .28), (0, .88, .0, .23), (0, .92, -.46, .24)], c, 0)]
    head = [spl("neck", [(0, .98, .46, .22), (0, 1.20, .70, .17)], c, .06), B_("head", (0, 1.28, .78), (.44, .38, .38), c, .03), B_("muzzle", (.07, 1.20, .96), (.17, .14, .14), w, .02, **M), B_("chin", (0, 1.11, .93), (.17, .10, .13), w, .02),
            B_("nose", (0, 1.265, 1.04), (.11, .07, .06), "#b86a68", .006), B_("ear", (.17, 1.48, .72), (.15, .17, .08), c, .01, **M), B_("earin", (.17, 1.48, .755), (.08, .10, .04), dk, 0, **M),
            spl("tear", [(.075, 1.29, .965, .022), (.10, 1.20, .99, .022)], dk, 0, **M), B_("chest", (0, .86, .54), (.30, .36, .24), w, .05)]
    lg = legs("fl", c, [(.19, .88, .40, .14), (.21, .46, .44, .09), (.21, .11, .48, .085)], c, .05, (.21, .16, .27))+legs("hl", c, [(.17, .88, -.44, .18), (.20, .56, -.34, .10), (.20, .32, -.60, .07), (.20, .11, -.50, .075)], c, .05, (.20, .16, .26))
    tl = [spl("tail", [(0, .96, -.66, .085), (0, .56, -.96, .075), (0, .34, -1.28, .075), (0, .42, -1.54, .070)], c, .02), spl("tip", [(0, .40, -1.48, .085), (0, .52, -1.66, .045)], dk, .02)]
    E = eyes(head[1:2], (0, 1.28, .80), 27, 12, .050, .3, c="#20180a")
    wh = [spl(f"wh{i}", [(.12, 1.21-.03*i, 1.0, .02), (.34, 1.23-.07*i, .96, .02)], "#ffffff", 0, **M) for i in range(2)]
    return beast(t, dim, ["mountain lion", "puma"], "Cougar: sleek tawny big cat with a small round head, white muzzle and chest, rounded ears and a very long dark-tipped tail.",
                 body+head+lg+tl, E, body, extra=[("Hair", "hair", wh, .7)], setting="mountain")

def six(c, pts, n="leg", zs=(.18, .0, -.18), dz=(.16, .02, -.16), r=.028):
    """Three pairs of jointed legs: pts = (root x, root y, knee x, knee y, foot x, foot y)."""
    x0, y0, x1, y1, x2, y2 = pts
    return [spl(f"{n}{i}", [(x0, y0, z, r*1.4), (x1, y1, z+d*.5, r), (x2, y2, z+d, r)], c, 0, **M) for i, (z, d) in enumerate(zip(zs, dz))]
def wing(n, root, tip, w, c, th=.035, **k):
    """Flat wing from root toward tip (x, z offsets), lying level."""
    dx, dz = tip[0]-root[0], tip[2]-root[2]; L_ = math.hypot(dx, dz); yaw = -math.degrees(math.atan2(dz, dx)); tilt = math.degrees(math.atan2(tip[1]-root[1], L_))
    return ball(n, [(a+b)/2 for a, b in zip(root, tip)], [math.hypot(L_, tip[1]-root[1])+.05, th, w], c, rotate=[0, yaw, tilt], **k)
def pebble(y=.06, r=.45): return [("Stone", "stone", [cyl("rock", [0, y/2, 0], r, y, "#9a968c", round=.25)], .9)]

def wasp(t, dim):
    y, k = "#ffc81a", "#221c1a"
    body = [B_("thorax", (0, .52, .12), (.34, .32, .36), k, .0), B_("head", (0, .56, .42), (.34, .30, .24), y, .02)]
    abd = [B_(f"seg{i}", (0, .50-.045*i-.008*i*i, -.26-.14*i), (w, w, .2), y if i % 2 == 0 else k, .0) for i, w in enumerate((.26, .36, .36, .30, .20))]
    abd += [spl("waist", [(0, .52, -.02, .06), (0, .50, -.22, .06)], k, 0), spl("sting", [(0, .27, -.86, .045), (0, .17, -1.03, .022)], k, 0)]
    lg = six(k, (.10, .46, .30, .40, .42, .05), zs=(.24, .10, -.02), dz=(.2, .0, -.3))
    ant = [spl("ant", [(.07, .68, .48, .028), (.14, .92, .60, .024), (.26, .90, .80, .022)], k, 0, **M)]
    wings = [wing("fw", (.08, .66, .10), (.80, .88, -.34), .28, "#cfe6f4", **M), wing("hw", (.08, .63, .04), (.56, .70, -.52), .18, "#cfe6f4", **M)]
    E = [B_("eye", (.13, .59, .50), (.14, .17, .11), k, 0, **M), B_("glint", (.14, .63, .55), .045, "#ffffff", 0, **M)]
    return beast(t, dim, ["hornet", "yellow jacket"], "Wasp: yellow and black striped pointed abdomen with a sting, pinched waist, four clear wings, six legs and two feelers.",
                 body+abd+lg+ant+[smile_(body[1:], .50, .055, k, .016)], E, body, mat="shell", name="Shell", extra=[("Skin_wings", "skin", wings, .25), *pebble()], setting="garden")
def mosquito(t, dim):
    c, dk, lt = "#6e6258", "#2e2824", "#cfc4b0"
    body = [B_("thorax", (0, .80, .12), (.22, .26, .30), c, .0), B_("head", (0, .82, .34), .20, dk, .02)]
    abd = [B_(f"seg{i}", (0, .74-.05*i, -.08-.14*i), (.17-.012*i, .17-.012*i, .2), c if i % 2 == 0 else lt, 0) for i in range(5)]
    nose = [spl("proboscis", [(0, .77, .40, .030), (0, .55, .66, .025), (0, .34, .82, .022)], dk, 0), spl("ant", [(.05, .90, .38, .024), (.16, 1.08, .56, .022)], dk, 0, **M)]
    lg = [spl(f"leg{i}", [(.06, .72, z, .035), (.38, .96-.1*i, z+d*.5, .026), (.58, .04, z+d, .026)], dk, 0, **M) for i, (z, d) in enumerate(((.20, .34), (.10, .02), (.0, -.36)))]
    wings = [wing("w", (.05, .93, .08), (.50, 1.12, -.72), .24, "#d8ecf6", **M)]
    E = [B_("eye", (.08, .85, .40), .13, "#b02a30", 0, **M), B_("glint", (.09, .89, .455), .04, "#ffffff", 0, **M)]
    return beast(t, dim, ["mozzie", "skeeter"], "Mosquito: thin striped body, long pointed needle nose, two clear wings, red eyes and six very long bent legs.",
                 body+abd+nose+lg, E, body, mat="shell", name="Shell", extra=[("Skin_wings", "skin", wings, .25), *pebble(.05, .6)], setting="garden")
def cockroach(t, dim):
    c, dk, lt = "#8a3e18", "#3a180a", "#b8662a"
    body = [B_("body", (0, .24, -.16), (.58, .24, 1.04), c, 0), B_("shield", (0, .28, .34), (.50, .22, .34), lt, .0), B_("head", (0, .22, .54), (.26, .18, .2), dk, .02)]
    seam = [spl("seam", [(0, .368, .12, .022), (0, .358, -.2, .022), (0, .31, -.54, .022)], dk, 0), spl("spot", [(.09, .385, .34, .05), (.13, .375, .30, .04)], dk, .0, **M)]
    lg = six(dk, (.20, .20, .50, .34, .66, .03), zs=(.22, -.02, -.24), dz=(.26, .02, -.36), r=.032)
    ant = [spl("ant", [(.07, .28, .60, .028), (.22, .52, .90, .024), (.50, .56, 1.00, .022), (.80, .40, .82, .022)], dk, 0, **M), spl("cerci", [(.10, .22, -.62, .04), (.22, .16, -.86, .022)], dk, 0, **M)]
    E = [B_("eye", (.10, .27, .62), .09, "#100808", 0, **M), B_("glint", (.11, .30, .66), .03, "#ffffff", 0, **M)]
    return beast(t, dim, ["roach", "bug"], "Cockroach: flat glossy brown oval body with a shield behind its head, six jointed legs and two very long feelers.",
                 body+seam+lg+ant, E, body[:1], mat="shell", name="Shell", setting="home", thick=.02)
def moth(t, dim):
    c, lt, dk = "#b89470", "#efe0c4", "#5a3a26"
    body = [spl("body", [(0, .60, .24, .12), (0, .59, .0, .13), (0, .52, -.46, .07)], lt, 0), B_("head", (0, .63, .40), (.24, .22, .22), lt, .03)]
    w = [wing("fw", (.06, .60, .12), (1.0, .80, .34), .52, c, .05, **M), wing("hw", (.06, .58, -.10), (.74, .70, -.60), .46, lt, .05, **M),
         ball("spot", [.64, .745, .27], [.24, .05, .24], dk, rotate=[0, 0, 12], **M), ball("spot_in", [.64, .77, .27], [.11, .05, .11], "#ffd04a", rotate=[0, 0, 12], **M),
         ball("hspot", [.45, .66, -.37], [.17, .05, .17], "#c8603a", rotate=[0, 0, 9], **M), wing("tipf", (.72, .725, .28), (1.02, .805, .34), .34, dk, .056, **M)]
    ant = [spl("ant", [(.06, .72, .46, .030), (.20, .92, .66, .026), (.34, .96, .72, .022)], dk, 0, **M)]
    for i in range(4):
        x, y, z = .10+.07*i, .77+.055*i, .52+.055*i
        ant += [spl(f"f{i}{s}", [(x, y, z, .022), (x+s*.09, y+.01, z-s*.07, .02)], dk, 0, **M) for s in (-1, 1)]
    lg = six(dk, (.05, .52, .18, .34, .28, .05), zs=(.18, .06, -.06), dz=(.14, 0, -.18))
    E = [B_("eye", (.09, .66, .47), .10, "#1a1012", 0, **M), B_("glint", (.10, .69, .515), .035, "#ffffff", 0, **M)]
    return beast(t, dim, ["night butterfly", "moths"], "Moth with its wings spread: furry cream body, tan front wings with round eye spots, pale hind wings and two feathery feelers.",
                 body+w+lg+ant, E, body, mat="fur", name="Fur", extra=[("Wood", "wood", [cyl("twig", [0, .05, 0], .34, .10, "#7a5030", round=.2)], .8)], setting="garden")

def fin(n, pts, c):
    """Filled flat fin (axis x) between base points pts[0], pts[2] and tip pts[1]."""
    a, t, b = (np.array(p, float) for p in pts)
    rays = [spl(f"r{i}", [tuple(a+(b-a)*i/5), tuple((a+(b-a)*i/5+t)/2+(t-(a+t+b)/3)*.1), tuple(t)], c, 0) for i in range(6)]
    rays += [spl("base", [tuple(a), tuple((a+t)/2), tuple((t+b)/2), tuple(b)], c, 0), spl("spine", [tuple(a), tuple((a+b)/2), tuple(b)], c, 0)]
    return grp(n, rays+[box("slab", [0, float(t[1]+a[1])/2, float(t[2]+a[2])/2], [.05, 3, 3], c, mode="intersect")])
def post(y, z=0): return [("Sand", "sand", [cyl("base", [0, .05, z], .34, .10, "#e2c890", round=.25)], .95), ("Wood", "wood", [cyl("post", [0, y/2, z], .05, y, "#8a5c34")], .8)]

def catfish(t, dim):
    c, lt, dk = "#5c6a62", "#d8d4c0", "#2e3a34"
    y = .62
    body = [spl("body", [(0, y, .50, .25), (0, y, .16, .27), (0, y-.02, -.30, .16), (0, y, -.78, .055)], c, 0), B_("head", (0, y-.01, .60), (.62, .38, .46), c, .08)]
    fins = [fin("dorsal", [(0, y+.14, .12, .06), (0, y+.48, -.04, .03), (0, y+.10, -.20, .05)], dk), fin("tail", [(0, y, -.66, .06), (0, y+.30, -1.04, .05), (0, y+.02, -.94, .03)], dk),
            fin("tail2", [(0, y, -.66, .06), (0, y-.26, -1.02, .05), (0, y-.02, -.94, .03)], dk), wing("pec", (.20, y-.14, .30), (.60, y-.30, .06), .24, dk, .08, **M)]
    bel = patches("belly", body, [B_("u", (0, y-.30, .20), (.7, .34, 1.1), lt, 0)], lt, .006)
    wh = [spl("barb", [(.18, y-.02, .78, .040), (.46, y+.02, .86, .030), (.70, y-.14, .70, .022)], dk, 0, **M), spl("chin", [(.09, y-.14, .76, .030), (.16, y-.34, .84, .022)], dk, 0, **M)]
    E = bigeyes(body[1:], (0, y-.01, .60), 42, 30, .062)
    return beast(t, dim, ["cat fish", "whiskered fish"], "Catfish on a little post: broad flat grey-green head with long whiskers, pale belly, fins and a forked tail.",
                 body+fins+[bel]+wh+[smile_(body[1:], y-.07, .15, "#1c2420", .022)], E, body, meat="fish", mat="skin", name="Skin", extra=post(y-.14, .0), setting="harbour")
def tuna(t, dim):
    b, s, y_, dk = "#24508a", "#cdd8e2", "#ffcf20", "#16345e"
    y = .72
    body = [spl("body", [(0, y, .90, .05), (0, y, .60, .24), (0, y, .10, .33), (0, y, -.44, .19), (0, y, -.86, .06)], b, 0)]
    bel = patches("belly", body, [B_("u", (0, y-.32, .14), (.8, .46, 1.5), s, 0)], s, .006)
    fins = [fin("d1", [(0, y+.26, .28, .08), (0, y+.56, .0, .025), (0, y+.26, -.06, .05)], dk), fin("d2", [(0, y+.22, -.22, .06), (0, y+.50, -.52, .022), (0, y+.16, -.42, .04)], y_),
            fin("a2", [(0, y-.22, -.22, .06), (0, y-.46, -.50, .022), (0, y-.16, -.42, .04)], y_), fin("tu", [(0, y, -.84, .07), (0, y+.26, -1.0, .055), (0, y+.50, -1.20, .022)], dk), fin("td", [(0, y, -.84, .07), (0, y-.26, -1.0, .055), (0, y-.50, -1.20, .022)], dk),
            *[ball(f"fl{i}{j}", [0, y+j*(.17-.033*i), -.56-.09*i], [.045, .08, .065], y_) for i in range(3) for j in (-1, 1)], wing("pec", (.26, y-.04, .36), (.50, y-.20, -.08), .16, dk, .045, **M)]
    E = bigeyes(body, (0, y, .62), 58, 8, .062)
    gill = [spl("gill", [(.215, y+.14, .50, .024), (.27, y, .40, .024), (.215, y-.16, .46, .024)], dk, 0, **M), spl("mouth", [(.04, y-.04, .93, .022), (.13, y-.09, .78, .022)], "#10243f", 0, **M)]
    return beast(t, dim, ["tuna fish", "tunny"], "Tuna on a post: big torpedo-shaped fish with a dark blue back, silver belly, small yellow finlets and a crescent tail.",
                 body+[bel]+fins+gill, E, body, meat="fish", mat="skin", name="Skin", extra=post(y-.2), setting="harbour")
def rattlesnake(t, dim):
    c, dk, y_ = "#c8a064", "#5a3a22", "#e8cf9a"
    pts = []
    for i in range(41):
        u = i/40; a = u*4.4*math.pi+math.pi*1.1; R_ = .80-.36*u
        pts.append((R_*math.cos(a), .14+.30*u, R_*math.sin(a), .075+.065*min(1, u*3)))
    ex, ey, ez, _ = pts[-1]
    body = [spl("coil", pts, c, 0), spl("neck", [(ex, ey, ez, .14), (ex*.5, .72, ez*.5, .11), (0, 1.00, .22, .095), (0, 1.02, .42, .095)], c, .04), B_("head", (0, 1.04, .52), (.34, .22, .36), c, .04)]
    diam = [B_(f"d{i}", (pts[i][0], pts[i][1]+pts[i][3]*.98, pts[i][2]), (.13, .07, .13), dk, 0) for i in range(5, 39, 3)]
    tl = [spl("tailup", [(pts[0][0], .14, pts[0][2], .08), (pts[0][0]*1.12, .34, pts[0][2]*1.12, .06), (pts[0][0]*1.12, .50, pts[0][2]*1.12, .05)], c, .01)]
    rattle = [ball(f"r{i}", [pts[0][0]*1.12, .55+.085*i, pts[0][2]*1.12], [.15-.018*i, .10, .12-.012*i], y_ if i % 2 else "#b08a50") for i in range(4)]
    face = [spl("tongue", [(0, .99, .68, .025), (0, .95, .84, .022)], "#d8303a", 0), spl("fork", [(0, .95, .83, .022), (.07, .94, .94, .02)], "#d8303a", 0, **M), spl("stripe", [(.14, 1.06, .50, .028), (.15, 1.0, .36, .028)], dk, 0, **M)]
    E = [B_("eye", (.12, 1.10, .60), .11, "#f4c020", 0, **M), B_("pupil", (.145, 1.115, .645), (.03, .09, .04), "#140c06", 0, **M)]
    return beast(t, dim, ["rattle snake", "rattler"], "Rattlesnake coiled with its head raised and forked tongue out, brown diamonds along its back and the rattle held up at the tail.",
                 body+diam+tl+face, E, body, mat="skin", name="Skin", horn=rattle, setting="desert", thick=.02)
def tadpole(t, dim):
    c, lt = "#4a5236", "#8a925c"
    y = .40
    body = [B_("body", (0, y, .30), (.64, .56, .72), c, 0), spl("tail", [(0, y, .02, .16), (0, y+.02, -.45, .085), (0, y-.02, -.85, .045), (0, y+.06, -1.12, .025)], c, .08)]
    fins = [fin("top", [(0, y+.05, -.05, .08), (0, y+.20, -.50, .10), (0, y+.04, -1.05, .03)], lt), fin("bot", [(0, y-.05, -.05, .08), (0, y-.18, -.50, .09), (0, y+.0, -1.05, .03)], lt)]
    bel = patches("belly", body[:1], [B_("u", (0, y-.30, .32), (.6, .3, .7), "#b8b884", 0)], "#b8b884", .006)
    E = bigeyes(body[:1], (0, y, .30), 34, 24, .10)
    return beast(t, dim, ["polliwog", "pollywog"], "Tadpole: big round dark olive head with large eyes and a smile, and a long wavy finned tail, resting on a pebble.",
                 body+fins+[bel, smile_(body[:1], y-.10, .12, "#1c2012", .022)], E, body, mat="skin", name="Skin", extra=pebble(.14, .3), setting="garden")
def eel(t, dim):
    c, lt, dk = "#6c7a2e", "#e0d478", "#3c4618"
    path = [(0, .74, .92, .11), (.10, .60, .66, .13), (-.20, .42, .34, .14), (.22, .28, -.02, .13), (-.22, .20, -.38, .11), (.18, .18, -.72, .08), (-.04, .20, -1.02, .035)]
    body = [spl("body", path, c, 0), B_("head", (0, .76, 1.0), (.27, .24, .38), c, .04)]
    bel = [spl("belly", [(x, y-r*.55, z+r*.15, r*.62) for x, y, z, r in path[:6]], lt, .02)]
    fins = [spl("ridge", [(x, y+r*.95, z, .032) for x, y, z, r in path[1:]], dk, .02), wing("pec", (.10, .70, .84), (.32, .66, .68), .12, dk, .04, **M)]
    E = bigeyes(body[1:], (0, .76, 1.0), 40, 26, .052)
    return beast(t, dim, ["moray", "eels"], "Eel: long wavy olive snake-like fish with a yellow belly, a low fin along its back and its head raised from a sandy stone.",
                 body+bel+fins+[smile_(body[1:], .72, .075, "#1c2008", .018)], E, body, meat="fish", mat="skin", name="Skin", extra=[("Sand", "sand", [cyl("base", [0, .07, -.3], .5, .14, "#e2c890", round=.25)], .95)], setting="harbour")

ANIMAL_DIMS = dict(warthog=1.45, mole=.17, coyote=1.2, groundhog=.6, weasel=.35, opossum=.75, wasp=.16, mosquito=.16, cockroach=.16, moth=.16, catfish=.8, tuna=1.8, rattlesnake=.55, tadpole=.15, eel=.9, cougar=2.0)

# ---------------------------------------------------------------- nature
def gem(t, dim, name, aka, c, lit, deep, sx, sz, cut45):
    """Cut stone standing on its flat tip: pavilion, girdle, crown; the footprint is a clipped square sx x sz."""
    def layer(n, y, h, cone, col, c2, **k):
        return grp(n, [box("a", [0, 0, 0], [sx, h, sz], col, cone=cone), box("b", [0, 0, 0], [(sx+sz)*cut45, h, (sx+sz)*cut45], c2, cone=cone, rotate=[0, 45, 0], mode="intersect")], at=[0, y, 0], **k)
    s = [layer("pavilion", .06, .12, .82, c, deep, rotate=[180, 0, 0]), layer("girdle", .128, .018, 0, lit, c), layer("crown", .16, .05, .42, lit, c)]
    return ([*aka], f"Big {name} cut gem, standing on a small flat tip.", [(t.capitalize(), t, s)], dict(setting=("palace", "shop"), scale=15))
def ruby(t, dim): return gem(t, dim, "oval red", ["red gem", "red jewel"], "#d81440", "#ff6a80", "#8c0626", .26, .19, .66)
def emerald(t, dim): return gem(t, dim, "green step-cut oblong", ["green gem", "green jewel"], "#0f9c58", "#62e0a0", "#066034", .17, .27, .60)

def lf(n, a, b, w, c, rib="#8fd070", th=.035):
    """Leaf from a to b, w wide."""
    d = [q-p for p, q in zip(a, b)]; L_ = math.sqrt(sum(v*v for v in d)); yaw = math.degrees(math.atan2(d[0], d[2])); pitch = -math.degrees(math.asin(d[1]/L_))
    return grp(n, [ball("blade", [0, 0, 0], [w, th, L_], c), box("rib", [0, th*.45, 0], [.025, .02, L_*.8], rib)], at=[(p+q)/2 for p, q in zip(a, b)], rotate=[pitch, yaw, 0])

def poppy(t, dim):
    red, g = "#e8261c", "#4a8a30"
    soil = [cyl("soil", [0, .05, 0], .22, .10, "#7a4c2c", round=.3)]
    stem = [rod("stem", [0, .05, 0], [.02, .55, 0], .028, g), rod("stem2", [.02, .55, 0], [0, .80, .04], .028, g), rod("bs", [.01, .3, 0], [-.18, .58, .02], .022, g), ball("bud", [-.19, .63, .02], [.11, .16, .11], "#6aa838")]
    lv = [lf("l0", (0, .09, 0), (.34, .24, .12), .13, g), lf("l1", (0, .09, 0), (-.32, .2, .14), .13, g), lf("l2", (0, .1, 0), (.02, .26, -.3), .12, g)]
    pet = [grp(f"p{i}", [ball("outer", [0, .02, .17], [.40, .09, .36], red), box("cup", [0, .0, .30], [.5, .02, .02], red, mode="sub")], at=[0, 0, 0], rotate=[-26 if i % 2 else -36, i*90+45, 0]) for i in range(4)]
    head = [cyl("eye", [0, .06, 0], .085, .07, "#221a20", round=.3), ball("pod", [0, .11, 0], [.09, .08, .09], "#7a9a40"), *[ball(f"st{i}", [.11*math.cos(i*math.tau/10), .09, .11*math.sin(i*math.tau/10)], .045, "#1c141a") for i in range(10)],
            *[rod(f"fi{i}", [0, .05, 0], [.11*math.cos(i*math.tau/10), .09, .11*math.sin(i*math.tau/10)], .014, "#2a2028") for i in range(10)]]
    flower = lambda s: [grp("bloom", s, at=[0, .80, .04], rotate=[38, 0, 0])]
    return (["red poppy", "poppies"], "Red poppy flower with four papery petals round a black centre, on a stem with a bud and leaves.",
            [("Flower", "flower", flower(pet+head)), ("Plant", "plant", stem), ("Leaf", "leaf", lv), ("Soil", "soil", soil)], dict(setting=("garden",)))

def holly(t, dim):
    g, g2 = "#1f7a3a", "#2f9448"
    def spiky(n, yaw, pitch, c):
        kids = [ball("b", [0, 0, .42], [.46, .07, .84], c), spl("tip", [(0, 0, .74, .035), (0, .0, .92, .022)], c, 0)]
        for s in (-1, 1):
            kids += [spl(f"sp{s}{i}", [(s*.14, 0, z, .038), (s*.29, .0, z+.07, .022)], c, 0) for i, z in enumerate((.25, .45, .62))]
            kids += [cyl(f"bite{s}{i}", [s*.265, 0, z], .075, .3, c, mode="sub") for i, z in enumerate((.20, .41, .60))]
        kids += [box("rib", [0, .033, .40], [.03, .02, .68], "#9ad070")]
        return grp(n, kids, at=[0, .12, 0], rotate=[pitch, yaw, 0])
    lv = [spiky("a", 80, -12, g), spiky("b", -80, -12, g2), spiky("c", 180, -20, g), spiky("d", 0, -4, g2)]
    berries = [ball(f"be{i}", [x, y, z], .17, "#e01c28") for i, (x, y, z) in enumerate(((-.09, .20, .04), (.09, .20, .05), (.0, .20, -.09), (0, .31, .0), (.02, .17, .13)))]
    dots = [ball(f"dt{i}", [x, y+.08, z], .04, "#5a1418") for i, (x, y, z) in enumerate(((-.09, .20, .04), (.09, .20, .05), (0, .31, .0)))]
    stem = [cyl("knot", [0, .08, 0], .08, .12, "#6a4a28"), rod("tw", [0, .05, 0], [-.06, .05, -.3], .03, "#6a4a28")]
    return (["holly leaf", "holly berries"], "Sprig of holly: spiky glossy dark green leaves with a cluster of bright red berries.",
            [("Leaf", "leaf", lv), ("Fruit", "fruit", berries+dots), ("Wood", "wood", stem)], dict(setting=("garden", "festival"), mount="surface"))

def maple_leaf(t, dim):
    c, v = "#e2451c", "#ffa040"
    def lobe(n, ang, L_, w):
        return grp(n, [tri("p", w, L_*.62, .06, c, at=(0, L_*.38, 0)), tri("q", w, L_*.38, .06, c, at=(0, L_*.38, 0), rotate=[180, 0, 0]),
                       tri("tl", w*.4, L_*.28, .06, c, at=(-w*.30, L_*.44, 0), rotate=[0, 0, 52]), tri("tr", w*.4, L_*.28, .06, c, at=(w*.30, L_*.44, 0), rotate=[0, 0, -52]),
                       rod("vein", [0, 0, .03], [0, L_*.85, .03], .014, v)], rotate=[0, 0, ang])
    leaf_ = [grp("leaf", [lobe("top", 0, .86, .42), lobe("ul", 55, .74, .36), lobe("ur", -55, .74, .36), lobe("ll", 110, .48, .26), lobe("lr", -110, .48, .26), cyl("mid", [0, .0, 0], .20, .06, c, axis="z")], at=[0, .50, 0])]
    stem = [rod("stem", [0, .10, 0], [0, .48, 0], .03, "#a8301a")]
    base = [cyl("base", [0, .06, 0], .24, .12, WOOD, round=.2)]
    return (["autumn leaf", "fall leaf", "red leaf"], "Single orange-red maple leaf with five pointed lobes, standing upright in a small wooden base.",
            [("Leaf", "leaf", leaf_+stem), ("Wood", "wood", base)], dict(setting=("garden", "forest"), mount="surface"))

def bird_nest(t, dim):
    def torus(n, R_, y, r, c, ph, wob):
        return spl(n, [(R_*math.cos(a+ph), y+wob*math.sin(3*a+ph), R_*math.sin(a+ph), r) for a in np.linspace(0, math.tau, 19)], c, 0)
    cols = ("#8a5c30", "#a8763e", "#6e4622", "#c29454")
    tw = [cyl("floor", [0, .07, 0], .38, .12, "#7a5028", round=.4)]+[torus(f"r{i}", R_, y, r, cols[i % 4], i*1.3, w) for i, (R_, y, r, w) in enumerate(((.42, .10, .10, .02), (.46, .20, .08, .03), (.43, .29, .065, .045), (.50, .16, .04, .08), (.37, .31, .035, .05), (.48, .27, .03, .07)))]
    tw += [rod(f"st{i}", [.34*math.cos(a), .12+.03*(i % 3), .34*math.sin(a)], [.56*math.cos(a+.7), .22+.05*(i % 2), .56*math.sin(a+.7)], .022, cols[(i+1) % 4]) for i, a in enumerate(np.arange(9)*.7)]
    eggs = [ball(f"e{i}", [x, .27, z], [.21, .28, .21], "#7fd0e0", rotate=[rx, 0, rz]) for i, (x, z, rx, rz) in enumerate(((-.13, .06, 20, 30), (.13, .08, 25, -28), (.0, -.13, -32, 0)))]
    return (["nest", "birds nest", "nest with eggs"], "Round nest woven from brown twigs holding three pale blue eggs.",
            [("Wood", "wood", tw), ("Food_eggs", "food", eggs)], dict(setting=("forest", "garden"), mount="surface"))

ANIMALS = {n: ("animal", d, globals()[n]) for n, d in ANIMAL_DIMS.items()}
NATURE = {n: ("nature", d, globals()[n]) for n, d in dict(ruby=.2, emerald=.2, poppy=.45, holly=.2, maple_leaf=.2, bird_nest=.22).items()}
B = dict(library=10.5, jail=8.2, mansion=15, museum=12.8, airport=16, gym=10.4, supermarket=12.4, chicken_coop=2.45, hotel=13.6, office_building=15, factory=11, apartment_building=12.4)
TABLE = {n: ("building", d, globals()[n]) for n, d in B.items()}
SCALE = dict(wasp=8, mosquito=12, cockroach=4, moth=3, tadpole=5)

if __name__ == "__main__": emit({**TABLE, **ANIMALS, **NATURE})
