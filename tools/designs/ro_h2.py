"""RO_H2, the showpiece buildings of the Roman pack, on classical_kit.  python tools/designs/ro_h2.py [id ...]
Writes candidates/cNN.json (keeps the number it used before, in _scratch/ro_h2/nums.json).
Shared parts: `course` (stacked mouldings round a block or straight), `arch`, `hole`, `joints`, `col` (cheap leafy column), `leaf_pair` (panelled door), `victory`."""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from classical_kit import *
from classical_kit import _bond
from ro_k import fig_stand, fig_sit
from ro_h1 import relief_figure, stand, garland, wreath
NUMS = ROOT / "_scratch/ro_h2/nums.json"
D, DESIGNS = "roman/architecture/", {}
WOOD, WOOD_D, BRONZE, IRON, PATINA = "#7a5233", "#4f3322", "#a07f45", "#565a5f", "#74a08b"
MARB = {"material": "marble", "finish": ["carved"]}


def save(path, about, is_, aka, layers, mats, mount="ground", setting=("town",), **extra):
    d = ROOT / D / path; nums = json.loads(NUMS.read_text()) if NUMS.exists() else {}; (d / "candidates").mkdir(exist_ok=True)
    if path not in nums:
        nums[path] = "c%02d" % (max([0]+[int(p.stem[1:]) for p in (d / "candidates").glob("c*.json")])+1); NUMS.write_text(json.dumps(nums, indent=1))
    tags = {"schema": 1, "is": is_, "aka": aka, "style": ["classical"], "setting": list(setting), "mount": mount, "layers": {k: v if isinstance(v, dict) else {"material": v} for k, v in mats.items()}, **extra}
    (d / "candidates" / f"{nums[path]}.json").write_text(json.dumps({"about": about, "tags": tags, "layers": layers}, indent=1), encoding="utf-8"); print(D+path+":"+nums[path])
def design(path):
    def f(fn): DESIGNS[path.split("/")[-1]] = lambda: save(path, **fn()); return fn
    return f


# ---------------------------------------------------------------- shared parts
def B(n, x0, x1, y0, y1, z0, z1, c, **k): return box(n, [(x0+x1)/2, (y0+y1)/2, (z0+z1)/2], [x1-x0, y1-y0, z1-z0], c, **k)
def bound(n, shapes, x, y0, y1, z0, z1, c):
    """Shapes clipped to their real box, so that geode does not measure the kit's long cutters."""
    return grp(n, [*shapes, B("clip", -x, x, y0, y1, z0, z1, c, mode="intersect")])
def course(n, a, b, prof, c, at=(0, 0, 0), flat=False, **k):
    """Moulding profile round a block of half sizes a, b; flat=True: cut square at x = +-a so that copies continue. Fillets are single boxes."""
    y, kids = 0, []
    for i, m in enumerate(prof):
        if m[0] == "f": kids.append(box(f"band{i}", [0, y+m[1]/2, 0], [2*(a+(0 if flat else m[2])), m[1]+.002, 2*(b+m[2])], c))
        elif not flat and max(a, b) < .8:                   # small blocks: a curve as two steps, plain boxes that can repeat for nothing
            for j, q in enumerate((.70*m[2]+.30*m[-1], .20*m[2]+.80*m[-1])): kids.append(box(f"step{i}{j}", [0, y+m[1]*(.25+.5*j), 0], [2*(a+q), m[1]/2+.002, 2*(b+q)], c))
        elif flat: kids.append(run(f"mould{i}", 2*a, [m], c, b, at=[0, y, 0], mirror="z"))
        else: kids.append(square(f"mould{i}", a, [m], c, b=b, at=[0, y, 0]))
        y += m[1]
    return grp(n, kids, at=at, **k)
def ent(h, o):
    """Entablature profile h high whose cornice stands out by o: two fasciae, a lip, the frieze, dentil band, cornice."""
    return [("f", .15*h, 0), ("f", .16*h, .05*o), ("f", .05*h, .20*o), ("f", .27*h, .02*o), ("f", .11*h, .16*o), ("o", .06*h, .30*o, .48*o), ("f", .10*h, .84*o), ("o", .07*h, .84*o, o), ("f", .03*h, o)]
DENT = .63                                               # the dentils' foot as a share of the entablature's height
def dent_row(n, W, h, o, b, y, c, count, **k):
    """Dentils on both long faces (z = +-b) of an entablature ent(h, o) with its foot at y."""
    return dentils(n, W, count, .10*h, .22*o, c, at=[0, y+DENT*h, b+.14*o], gap=.42, mirror="z", **k)
def hole(n, w, y0, sp, d, c, at=(0, 0, 0), **k):
    """Round-headed cutter: half width w, from y0 to the springing sp and the half round above it, d deep."""
    return grp(n, [B("low", -w, w, y0, sp+.001, -d/2, d/2, c), cyl("head", [0, sp, 0], w, d, c, axis="z")], at=at, mode="sub", **k)
def arch(n, ri, ro, t, c, at, stones=13, key=1.25, out=.06, **k):
    """Round arch of wedge stones: two bands and an outer lip on both faces of a wall t thick, a big keystone. Cutters stay small."""
    w = ro-ri; T = t+2*out; tube = lambda nm, r, d, **q: cyl(nm, [0, 0, 0], r, d, c, axis="z", **q)
    s = [tube("ring", ro, T-out), grp("band2", [tube("o", ro, T), tube("i", ri+.40*w, T+.1, mode="sub")]), grp("lip", [tube("o", ro+.02*w, T+1.4*out), tube("i", ro-.22*w, T+.3, mode="sub")]), tube("opening", ri, T+.4, mode="sub"),
         grp("joints", [box("joint", [0, 0, 0], [.004, w*1.3, T+.4], dark(c), repeat=rad(2*stones, (ri+ro)/2, "z"))], rotate=[0, 0, 90/stones], mode="seam", blend=.016),
         B("upper", -ro*1.03, ro*1.03, 0, ro*1.03, -T, T, c, mode="intersect")]
    if key:
        a = math.pi/stones; h = w*1.22; y0 = ri-.06*w; wb, wt = y0*math.tan(a/2)*2*key, (y0+h)*math.tan(a/2)*2*key; q = math.degrees(math.atan((wt-wb)/2/h))
        s.append(grp("keystone", [box("stone", [0, 0, 0], [wt*1.1, h, T+4*out], c), *[grp(f"cheek{i}", [box("cut", [sg*wt/2, 0, 0], [wt, h*1.4, T+5*out], c)], at=[sg*(wt+wb)/4, 0, 0], rotate=[0, 0, -sg*q], mode="sub") for i, sg in enumerate((1, -1))]], at=[0, y0+h/2, 0]))
    return grp(n, s, at=at, **k)
def joints(n, W, H, y0, course_, length, z, c, depth=.03, joint=.03):
    """Running-bond joints on both faces z = +-z, as one cutter."""
    return grp(n, _bond("bond", W, H, y0, course_, length, z, joint, depth, dark(c), "z")[0], mode="sub")
def side_joints(n, W, H, y0, course_, length, x, c, depth=.03, joint=.03):
    """The same on the end faces x = +-x of a block W deep."""
    return grp(n, _bond("bond", W, H, y0, course_, length, x, joint, depth, dark(c), "z")[0], rotate=[0, 90, 0], mode="sub")
def col(n, H, r, c, order="corinthian", at=(0, 0, 0), flutes=0, base=True, **k):
    """Whole column with a simplified leafy capital: for rows and buildings."""
    r1 = r*.90
    if order != "corinthian": return column(n, order, H, c, r0=r, r1=r1, flutes=flutes, base=base, eggs=12, at=at, **k)
    g = column(n, order, H, c, r0=r, r1=r1, flutes=flutes, base=base, detail=False, at=at, **k); h = 2.5*r1; w = 2*math.pi*r1/8; y = H-h
    ring_ = lambda y0, R_, l: [ball("leaves", [0, y0+l*.46, 0], [w*.98, l*1.12, r1*.40], c, repeat=rad(8, R_)), box("midribs", [0, y0+l*.36, 0], [w*.10, l*.80, r1*.16], dark(c), mode="sub", repeat=rad(8, R_+r1*.20)),
                               ball("tips", [0, y0+l*.92, 0], [w*.74, l*.20, r1*.40], c, repeat=rad(8, R_+r1*.17))]
    # the kit's spiral splines cost most of a colonnade's render time: discs with an eye, folded to four corners, stand in for them
    cap = g["children"][-1]; V = h*.17; X, Y = r1*2.35-V, h*.87-V
    disc = lambda nm, p, ax: [cyl(nm, p(X, Y), V, r1*.30, c, axis=ax, mirror="xz"[ax == "x"]), cyl(nm+"_eye", p(X, Y), V*.46, r1*.46, c, axis=ax, round=.3, mirror="xz"[ax == "x"])]
    cap["children"] = [x for x in cap["children"] if x["name"] not in ("scrolls", "abacus")]+[grp("scrolls", disc("a", lambda x, y: [x, y, 0], "z")+disc("b", lambda x, y: [0, y, x], "x"), rotate=[0, 45, 0]), horned("abacus", r1*1.85, [(h*.13, 0)], c, at=[0, h*.87, 0])]
    g["children"] += [grp("leaves_up", ring_(y+h*.22, r1*1.14, h*.50), rotate=[0, 22.5, 0]), grp("leaves_low", ring_(y+h*.06, r1*1.08, h*.42))]
    return g
def spread(n, g, rep, at=(0, 0, 0), **k):
    """Copies of a column: plain turned and square parts repeat one by one, which costs nothing; only the rest (lathes, leaves, scrolls) is copied as a group."""
    easy, hard = [], []
    def walk(x, off):
        p = [a+b for a, b in zip(x.get("at", (0, 0, 0)), off)]; busy = any(q in x for q in ("rotate", "axis", "repeat", "mirror", "mode", "size" if "children" in x else "mode"))
        if "children" in x and not busy and all(q.get("mode", "add") == "add" for q in x["children"]):
            for q in x["children"]: walk(q, p)
        elif busy or "children" in x or x.get("brush") == "lathe": hard.append({**x, "at": p})
        else: easy.append({**x, "at": p, "repeat": rep})
    walk(g, (0, 0, 0)); return grp(n, [*easy, *([grp("capitals", hard, repeat=rep)] if hard else [])], at=at, **k)
def leaf_pair(w, h, t, y, z=0, studs=True, rows=((.05, .27), (.33, .67), (.73, .95))):
    """Double door in an opening of half width w: per leaf the shapes of its wood and of its bronze. Three panels a leaf on both faces, studs on the rails, a ring handle."""
    out = {}
    for side, sg in (("left", -1), ("right", 1)):
        g = .006; cx = sg*(w/2+g/2); lw = w-g; pw = lw*.64; wood = [box("leaf", [cx, y+h/2, z], [lw, h, t], WOOD, round=.02)]
        for i, (a, b) in enumerate(rows):
            ph = (b-a)*h; py = y+(a+b)/2*h
            wood += [box(f"sunk{i}", [cx, py, t/2+z], [pw, ph, t*.44], WOOD_D, mode="sub"), box(f"sunk_back{i}", [cx, py, z-t/2], [pw, ph, t*.44], WOOD_D, mode="sub"),
                     box(f"field{i}", [cx, py, z], [pw*.80, ph-pw*.20, t*.76], WOOD), box(f"raised{i}", [cx, py, z], [pw*.56, ph-pw*.44, t*.92], WOOD, round=.03)]
        if sg > 0: wood.append(box("meeting_strip", [w*.012, y+h/2, z+t/2], [w*.09, h, t*.35], WOOD, round=.1))
        rr = lw*.075; hx = sg*lw*.135; hy = y+h*.49
        bronze = [cyl("boss", [hx, hy, z], rr*1.0, t+.5*rr*2, BRONZE, axis="z", round=.2), {"name": "ring", "preset": "torus", "at": [hx, hy-rr*1.5, z+t/2+rr*.55], "major": rr*1.5, "minor": rr*.30, "axis": "z", "color": BRONZE}]
        if studs:
            ys = [y+h*(rows[0][0]*.5), y+h*(rows[0][1]+rows[1][0])/2, y+h*(rows[1][1]+rows[2][0])/2, y+h*(1+rows[2][1])/2]
            bronze += [ball(f"studs{i}", [cx, q, z], [lw*.075, lw*.075, t+lw*.055], BRONZE, repeat=lin(4, sx=lw*.25)) for i, q in enumerate(ys)]
        out[side] = (wood, bronze)
    return out
def doors(w, h, t, y, z=0, **k):
    """leaf_pair as layers, their materials and parts."""
    q = leaf_pair(w, h, t, y, z, **k); ls, ms, ps = [], {}, {}
    for s, (a, b) in q.items():
        ls += [L(f"Wood_{s}", a, .7), L(f"Bronze_{s}", b, .4, 1)]; ms |= {f"Wood_{s}": "oak", f"Bronze_{s}": "bronze"}
        ps[f"leaf_{s}"] = {"layers": [f"Wood_{s}", f"Bronze_{s}"], "joint": "hinge", "pivot": [round(-w if s == "left" else w, 4), round(y, 4), round(z, 4)], "axis": [0, 1, 0]}
    return ls, ms, ps
def victory(n, h, c, at, **k):
    """Winged Victory flying towards -x with a wreath, in deep relief on z = 0, about h high: for the corner beside an arch, mirrored for the other side."""
    q = lambda x, y, z, r: (x*h, y*h, z*h, r*h); b = .02*h
    kids = [spl("wing_arm", [q(-.02, .20, .02, .055), q(.16, .36, .03, .060), q(.40, .42, .03, .045)], c)]
    kids += [spl(f"feather{i}", [q(x0, y0, .02, .045), q(x1, y1, .02, .040), q(x2, y2, .01, .018)], c) for i, (x0, y0, x1, y1, x2, y2) in enumerate(((.38, .42, .56, .36, .70, .24), (.30, .38, .46, .26, .60, .10), (.20, .32, .34, .17, .46, .0), (.10, .26, .20, .12, .30, -.02)))]
    kids += [spl("robe", [q(-.02, .02, .05, .085), q(.10, -.18, .07, .095), q(.24, -.42, .05, .085), q(.42, -.62, .03, .075)], c, blend=b), spl("leg", [q(-.05, .0, .07, .07), q(-.02, -.20, .11, .070), q(.14, -.42, .07, .060), q(.26, -.62, .04, .055)], c, blend=b),
             spl("train", [q(.12, -.10, .04, .05), q(.34, -.32, .04, .055), q(.56, -.48, .02, .030)], c, blend=b), spl("body", [q(-.02, .02, .05, .080), q(-.06, .14, .06, .078), q(-.09, .24, .06, .080)], c, blend=b), spl("neck", [q(-.09, .26, .06, .035), q(-.12, .36, .08, .032)], c, blend=b),
             ball("head", [-.135*h, .405*h, .09*h], [.12*h, .14*h, .13*h], c), ball("hair", [-.115*h, .43*h, .075*h], [.14*h, .12*h, .15*h], c), spl("arm", [q(-.13, .24, .08, .036), q(-.27, .24, .11, .032), q(-.36, .34, .10, .026)], c, blend=b), spl("arm2", [q(-.04, .24, .09, .036), q(-.02, .08, .14, .032), q(-.14, .04, .15, .026)], c, blend=b)]
    kids += [spl(f"fold{i}", [q(x, y, .16, .013), q(x+.12, y-.22, .15, .015), q(x+.26, y-.42, .10, .016)], c, mode="sub", blend=b*.4) for i, (x, y) in enumerate(((.03, -.06), (-.03, -.12)))]
    kids.append({"name": "wreath", "preset": "torus", "at": [-.42*h, .44*h, .08*h], "major": .085*h, "minor": .028*h, "axis": "z", "color": c})
    return grp(n, kids, at=at, **k)
def statue(n, H, c, d, at, kind="stola", hair="wavy", turn=0, props=(), **pose):
    """A standing clothed statue H high, its feet on `at`."""
    base = dict(hands=dict(R=dict(at=(-.05, 1.12, .22), fwd=(.8, .4, .2), palm=(0, 0, -1), pose="rest"), L=dict(at=(.24, 1.00, .16), fwd=(-.2, .5, .6), palm=(-.3, .8, 0), pose="rest")), elbows=dict(R=(-1, -.7, -.1), L=(1, -.8, -.2)), head=(3, 14, 0), **stand("R", .06, 8))
    _, q = relief_figure(kind, c, d, hair, props=props, **{**base, **pose}); return grp(n, [grp("size", q, size=round(H/1.80, 5))], at=at, rotate=[0, turn, 0])
def frame(n, x, y, w, h, z, t, c, o=.08, sink=.05, g=None):
    """Framed sunk panel of outer size w x h on the face z: LIST of its raised frame and the sunk field. t: frame width."""
    return [box(n+"_frame", [x, y, z], [w, h, 2*o], c), box(n+"_field", [x, y, z+o], [w-2*t, h-2*t, 2*(o+sink)], g or deep(c), mode="sub")]


# ---------------------------------------------------------------- door
@design("doors/door_panelled")
def _():
    c = MARBLE; w, y0, y1 = .74, .14, 2.46; t = .27; X = 1.24
    body = grp("Frame", [B("block", -X, X, 0, 2.70, -t, t, c), B("doorway", -w, w, y0, y1, -1, 1, c, mode="sub")])
    trim = grp("Architrave", [grp(f"step{i}", [B("o", -w-q, w+q, y0, y1+q, -t-z_, t+z_, c), B("i", -w-p, w+p, 0, y1+p, -1, 1, c, mode="sub")]) for i, (p, q, z_) in enumerate(((0, .07, .03), (.06, .14, .055), (.13, .175, .085)))])
    step = [B("threshold", -w-.20, w+.20, 0, y0, -t-.10, t+.16, c, round=.03), B("step", -w-.20, w+.20, 0, .07, t, t+.40, c, round=.03)]
    zc = t+.12
    ped = grp("Pedestals", [grp("one", [course("ped", .135, .135, [("f", .09, .035), ("h", .03, .03, .008), ("f", .28, 0), ("o", .03, .004, .03), ("f", .04, .036)], c)], at=[1.075, 0, zc])], mirror="x")
    cols = grp("Columns", [grp("one", [column("column", "corinthian", 2.09, c, r0=.105, r1=.095, flutes=16)], at=[1.075, .47, zc])], mirror="x")
    p = [("f", .07, .0), ("f", .075, .012), ("f", .025, .035), ("f", .13, .004), ("f", .055, .03), ("o", .03, .05, .09), ("f", .05, .17), ("o", .035, .17, .21), ("f", .02, .215)]
    top = [B("lintel", -X, X, 2.55, 3.02, -t, t, c), course("Entablature", X-.02, .32, p, c, at=[0, 2.56, zc-.20]), dentils("Dentils", 2*X-.05, 25, .05, .045, c, at=[0, 2.863, zc+.15]), course("Back_cornice", X-.02, t, p[3:], c, at=[0, 2.73, 0])]
    ls, ms, ps = doors(w, y1-y0, .10, y0, .0)
    return dict(about="Mass: a marble frame .54 deep; cut: the doorway. An architrave of three steps runs round it on both faces. In front two fluted Corinthian columns on pedestals carry an entablature with dentils and a deep cornice. Two oak leaves, each with three sunk and raised panels on both faces, rows of bronze studs on the rails and a ring handle; each leaf is a part. Mirror in x. The hole runs behind the frame.",
        is_="door", aka=["double door", "panelled door", "temple door", "entrance", "portal"], layers=[L("Marble", [bound("Portal", [body, trim, *step, ped, cols, *top], 1.5, 0, 3.2, -.56, .95, c)], .45), *ls], mats={"Marble": MARB, **ms}, mount="opening",
        cut={"shape": "rect", "at": [0, 0, 0], "size": [2.3, 2.94]}, parts=ps)


# ---------------------------------------------------------------- amphitheatre
@design("amphitheatre/arcade_bay")
def _():
    c = TRAV; W, X, T = 6.0, 3.0, .65
    def storey(y, ph, hc, he, w, sp, order, r, cr):
        """Wall, arch, half columns cut on the axis x = +-3, entablature; y its floor, ph pedestal height."""
        yc = y+ph; top = yc+hc
        body = grp("Wall", [B("wall", -X, X, y, top+.01, -T, T, c), hole("opening", w, sp-w-.02 if y else -1, sp, 3, c), joints("joints", W, top-y, y, (top-y)/8, 1.5, T, c)])
        imp = grp("Imposts", [grp("one", [course("imp", .30, T+.02, [("f", .10, .0), ("f", .08, .05), ("f", .09, .10)], c)], at=[w+.30, sp-.26, 0])], mirror="x")
        cl = grp("Half_columns", [grp("one", [col("column", hc, r, c, order)], at=[X, yc, T+.04])], mirror="x")
        pd = [grp("Pedestals", [grp("one", [course("ped", r*1.45, .32, [("f", ph*.2, .05), ("f", ph*.62, 0), ("f", ph*.18, .06)], c)], at=[X, y, T+.04])], mirror="x")]
        en = [course("Entablature", X, T+.10, ent(he, cr), c, at=[0, top, 0], flat=True), dent_row("Dentils", W, he, cr, T+.10, top, c, 24)]
        ress = [grp("Breaks", [grp("one", [course("break", r*1.15, .30, ent(he, cr)[:4], c)], at=[X, top, T+.06])], mirror="x")]
        return [body, imp, arch("Arch", w, w+.42, 2*T, c, [0, sp, 0]), cl, *pd, *en, *ress]
    a = storey(0, .45, 3.45, .75, 1.55, 2.02, "tuscan", .40, .40); y1 = 4.65
    b = storey(y1, .75, 2.95, .70, 1.45, y1+1.98, "ionic", .34, .38); y2 = y1+4.40
    para = [B("Parapet", -1.7, 1.7, y1, y1+.62, -.25, .25, c), B("Parapet_cap", -1.7, 1.7, y1+.62, y1+.76, -.33, .33, c)]
    h = 12.0-y2; g = .55
    attic = [grp("Attic", [B("wall", -X, X, y2, 11.6, -T, T, c), B("window", -.42, .42, y2+1.05, y2+1.95, -1, 1, c, mode="sub"), joints("joints", W, h-g-.45, y2+g, (h-g-.45)/4, 1.5, T, c)]),
             course("Attic_base", X, T, [("f", .40, .12), ("o", .08, .11, .02)], c, at=[0, y2, 0], flat=True), grp("Window_frame", [B("o", -.60, .60, y2+.87, y2+2.13, -T-.07, T+.07, c), B("i", -.42, .42, y2+1.05, y2+1.95, -1, 1, c, mode="sub")]),
             grp("Pilasters", [grp("one", [B("shaft", -.34, .34, y2+.45, 11.45, T-.1, T+.16, c), B("foot", -.41, .41, y2+.40, y2+.62, T-.1, T+.22, c), B("neck", -.38, .38, 11.10, 11.16, T-.1, T+.19, c), B("cap", -.43, .43, 11.24, 11.45, T-.1, T+.23, c)], at=[X, 0, 0])], mirror="x"),
             course("Crown", X, T, [("f", .12, .08), ("f", .10, .14), ("f", .14, .42), ("o", .08, .42, .52), ("f", .11, .53)], c, at=[0, 11.45, 0], flat=True), box("Brackets", [0, 11.61, T+.2], [.16, .13, .44], c, mirror="z", repeat=lin(12, sx=.5))]
    return dict(about="One bay of an amphitheatre's outer wall, 6 m wide, 12 m high. Mass: a wall 1.3 thick in three storeys. Cut: two round-headed openings right through, a square attic window, the joints of the blocks. Tuscan half columns below, Ionic above, flat pilasters on the attic. The half columns stand on the bay's edges, x = -3 and 3, and are cut on their axis: a copy 6 m further completes them. Entablatures run through; mirror in x.",
        is_="arcade", aka=["amphitheatre", "colosseum", "arena wall", "arched facade", "arcade bay"], layers=[L("Travertine", [bound("Bay", [*a, *b, *para, *attic], X, 0, 12, -1.25, 1.25, c)], .8)], mats={"Travertine": "travertine"}, setting=("arena",),
        sockets={"left": {"joins": "wall", "at": [-3, 0, 0], "dir": [-1, 0, 0]}, "right": {"joins": "wall", "at": [3, 0, 0], "dir": [1, 0, 0]}})


@design("amphitheatre/arena_gate")
def _():
    c = TRAV; X, T, w, sp = 2.0, .45, 1.12, 1.72; H = 4.2
    body = grp("Front", [B("block", -X, X, 0, 3.55, -T, T, c), hole("opening", w, -.5, sp, 2, c), B("groove", -w-.12, w+.12, -.1, 4.5, -.10, .10, dark(c), mode="sub"), joints("joints", 2*X, 3.5, 0, .5, 1.0, T, c, .022, .022), side_joints("end_joints", 2*T, 3.5, 0, .5, .9, X, c, .022, .022)])
    pil = grp("Piers", [grp("one", [B("shaft", -.24, .24, 0, 3.40, -T-.14, T+.14, c), course("foot", .24, T+.14, [("f", .30, .06), ("h", .07, .05, .0)], c), course("cap", .24, T+.14, [("f", .05, .03), ("f", .08, 0), ("o", .07, .0, .06), ("f", .08, .07)], c, at=[0, 3.17, 0]),
                                    box("beds", [0, 1.75, T+.14], [.6, .022, .05], dark(c), mode="sub", mirror="z", repeat=lin(1, 4, 1, 0, .62, 0))], at=[X-.24, 0, 0])], mirror="x")
    imp = grp("Imposts", [grp("one", [B("a", w-.0, X-.4, sp-.20, sp-.09, -T-.04, T+.04, c), B("b", w-.05, X-.4, sp-.09, sp, -T-.09, T+.09, c), B("slot", w-.2, w+.12, 0, 4, -.10, .10, dark(c), mode="sub")])], mirror="x")
    top = grp("Cornice", [course("mould", X, T+.14, [("f", .11, .0), ("f", .04, .03), ("f", .13, .0), ("o", .06, .03, .10), ("f", .09, .20), ("o", .05, .20, .25), ("f", .03, .25)], c, at=[0, 3.45, 0], flat=True),
                          box("brackets", [0, 3.75, T+.17], [.12, .10, .22], c, mirror="z", repeat=lin(10, sx=.4)), B("parapet", -X, X, 3.95, H, -T-.02, T+.02, c, round=.02), B("groove", -w-.12, w+.12, 3.2, 4.5, -.10, .10, dark(c), mode="sub")])
    a = arch("Arch", w, w+.36, 2*T, c, [0, sp, 0], stones=13, key=1.0, out=.04); a["children"].append(B("slot", -w-.12, w+.12, 0, 2, -.10, .10, dark(c), mode="sub"))
    gw = w+.07; hg = 3.02; n = 9
    iron = [grp("Lattice", [box("uprights", [0, .14+hg/2, .018], [.06, hg-.14, .055], IRON, repeat=lin(n, sx=2*gw/n)), box("bars", [0, 1.62, -.022], [2*gw, .075, .05], IRON, repeat=lin(1, 6, 1, 0, .52, 0)), B("head", -gw, gw, hg-.05, hg+.09, -.07, .07, IRON, round=.05),
                            box("sides", [gw-.035, .16+hg/2, 0], [.07, hg-.16, .10], IRON, mirror="x"), grp("spikes", [box("point", [0, 0, 0], [.095, .095, .055], IRON, rotate=[0, 0, 45])], at=[0, .13, .018], repeat=lin(n, sx=2*gw/n)),
                            ball("rivets", [0, 1.62, .045], [.075, .075, .05], IRON, repeat=lin(n, 6, 1, 2*gw/n, .52, 0)), {"name": "eye", "preset": "torus", "at": [.62, hg+.15, 0], "major": .085, "minor": .024, "axis": "z", "color": IRON, "mirror": "x"}])]
    return dict(about="Mass: a stone front 4 m wide and .9 thick between two flat piers. Cut: a round-headed gateway, a groove .2 wide behind the arch right up through the top for the gate, block joints. Moulded imposts, arch of wedge stones with a keystone, bracketed cornice, plain parapet. The iron gate is a lattice of uprights and bars with points at the foot; it is wider than the opening, runs in the groove and slides up. Ends flat and square.",
        is_="gate", aka=["portcullis", "arena gate", "gladiator gate", "iron gate", "arched gate"], layers=[L("Travertine", [bound("Gate_front", [body, pil, imp, a, top], X, 0, H, -.95, .95, c)], .8), L("Iron_gate", iron, .5, 1)], mats={"Travertine": "travertine", "Iron_gate": {"material": "wrought_iron"}}, setting=("arena",),
        parts={"gate": {"layers": ["Iron_gate"], "joint": "slide", "pivot": [0, 0, 0], "axis": [0, 1, 0]}}, sockets={"left": {"joins": "wall", "at": [-2, 0, 0], "dir": [-1, 0, 0]}, "right": {"joins": "wall", "at": [2, 0, 0], "dir": [1, 0, 0]}})


# ---------------------------------------------------------------- triumphal arches
PED = lambda h: [("f", .13*h, .10), ("h", .06*h, .09, .02), ("f", .63*h, 0), ("o", .06*h, .01, .07), ("f", .12*h, .10)]
def vault_coffers(ri, sp, depth, c, n=9, nz=3, at=0):
    """Square coffers cut into a barrel vault."""
    return grp("Vault_coffers", [grp("row", [box("coffer", [0, 0, 0], [ri*.24, .16, depth/nz*.66], dark(c), repeat=rad(2*n, ri, "z"))], repeat=lin(1, 1, nz, 0, 0, depth/nz)), B("upper", -ri*1.2, ri*1.2, ri*.10, ri*1.2, -depth/2, depth/2, c, mode="intersect")], at=[at, sp, 0], mode="sub")
@design("arches/arch_triumphal")
def _():
    c = MARBLE; X, T = 4.35, 1.30; w, sp = 1.62, 3.95; yp, ye, he, ya, H = 1.85, 6.25, 1.0, 7.25, 9.75; xs = (2.45, 4.02); zc = T+.20
    body = grp("Body", [B("block", -X, X, 0, ye+.1, -T, T, c), hole("passage", w, -.5, sp, 4, c), joints("joints", 2*X, ye-yp, yp, .55, 1.45, T, c, .02, .022), side_joints("end_joints", 2*T, ye-yp, yp, .55, 1.3, X, c, .02, .022), vault_coffers(w, sp, 2*T, c),
                        B("panel_field", 2.86, 3.61, 4.55, 5.95, T-.07, T+.2, deep(c), mode="sub"), B("panel_field_back", 2.86, 3.61, 4.55, 5.95, -T-.2, -T+.07, deep(c), mode="sub"), B("panel_field_l", -3.61, -2.86, 4.55, 5.95, T-.07, T+.2, deep(c), mode="sub"), B("panel_field_lb", -3.61, -2.86, 4.55, 5.95, -T-.2, -T+.07, deep(c), mode="sub")])
    base = grp("Base", [course("block", X, T, PED(yp), c), B("passage", -w, w, -1, yp+.1, -3, 3, c, mode="sub")])
    mx = lambda n, s: grp(n, s, mirror="xz")
    peds = mx("Pedestals", [grp(f"p{i}", [course("ped", .36, .30, PED(yp), c)], at=[x, 0, zc]) for i, x in enumerate(xs)])
    cols = mx("Columns", [spread("two", col("column", ye-yp, .29, c), lin(2, sx=xs[1]-xs[0]), at=[sum(xs)/2, yp, zc])])
    e = ent(he, .42)
    en = [course("Entablature", X, T, e, c, at=[0, ye, 0]), mx("Breaks", [spread("two", course("break", .30, .30, e, c), lin(2, sx=xs[1]-xs[0]), at=[sum(xs)/2, ye, zc+.0])]), dent_row("Dentils", 2*1.95, he, .42, T, ye, c, 16)]
    at_ = [("f", .22, .10), ("h", .10, .09, .0), ("f", 1.62, 0), ("o", .08, .0, .08), ("f", .16, .20), ("o", .10, .20, .28), ("f", .22-.0, .29)]; k = (H-ya)/height(at_); at_ = [(m[0], m[1]*k, *m[2:]) for m in at_]
    attic = [grp("Attic", [course("block", X-.05, T-.05, at_, c, at=[0, ya, 0]), *[x for z in (1, -1) for x in ([box("panel_frame", [0, ya+1.18, z*(T-.05)], [3.9, 1.42, .18], c), box("blank_panel", [0, ya+1.18, z*(T+.08)], [3.5, 1.06, .20], deep(c), mode="sub")])]]),
             mx("Attic_piers", [spread("two", course("pier", .30, .22, at_, c), lin(2, sx=xs[1]-xs[0]), at=[sum(xs)/2, ya, T+.08])])]
    imp = grp("Imposts", [grp("one", [course("imp", .24, T+.0, [("f", .12, .03), ("f", .07, .0), ("o", .08, .0, .07), ("f", .10, .08)], c)], at=[w+.24, sp-.37, 0])], mirror="x")
    bay = mx("Side_bays", [grp("frame", [B("o", 2.80, 3.67, 4.48, 6.02, T-.02, T+.07, c), B("i", 2.88, 3.59, 4.56, 5.94, T-.1, T+.2, c, mode="sub")]), fig_stand("standing", 1.28, c, [3.10, 4.55, T-.10], turn=12), fig_stand("soldier", 1.20, c, [3.40, 4.55, T-.13], turn=-24, lift=0),
                           grp("niche", [B("o", 2.86, 3.61, 2.08, 3.72, T-.02, T+.09, c), B("i", 2.99, 3.48, 2.08, 3.56, T-.1, T+.3, c, mode="sub")]), B("niche_back", 2.99, 3.48, 2.08, 3.56, T-.03, T+.012, deep(c)), B("niche_sill", 2.82, 3.65, 1.96, 2.08, T-.02, T+.16, c), B("niche_cornice", 2.80, 3.67, 3.72, 3.86, T-.02, T+.17, c), B("string", 2.6, 3.87, 4.12, 4.26, T-.02, T+.08, c)])
    vic = mx("Victories", [victory("victory", 1.20, c, [1.60, 5.55, T-.01])])
    return dict(about="Mass: one block 8.7 x 2.6 m on a moulded base, with an attic. Cut: the passage with a coffered barrel vault, sunk relief fields, the blank attic panel, block joints. On each face four engaged columns on pedestals; the entablature and the attic break forward over each. Winged Victories fly in the corners beside the arch; standing figures in the side panels, a blind niche below. One quarter is drawn and mirrored in x and z. No inscription.",
        is_="arch", aka=["triumphal arch", "victory arch", "arch of triumph", "monument", "gateway"], layers=[L("Marble", [bound("Arch", [body, base, peds, cols, *en, *attic, imp, arch("Archivolt", w, w+.42, 2*T, c, [0, sp, 0], stones=15), bay, vic], 5.0, 0, H+.01, -2.4, 2.4, c)], .5)], mats={"Marble": MARB}, depicts="victory")


@design("arches/arch_triumphal_triple")
def _():
    c, m = TRAV, MARBLE; X, T = 6.35, 1.75; w, sp = 1.90, 4.75; w2, sp2, xb = .98, 2.75, 4.30; yp, ye, he, ya, H = 2.25, 7.75, 1.25, 9.0, 12.3; xs = (2.72, 5.92); zc = T+.26
    mx = lambda n, s: grp(n, s, mirror="xz"); mid = sum(xs)/2; two = dict(repeat=lin(2, sx=xs[1]-xs[0]))
    body = grp("Body", [B("block", -X, X, 0, ye+.1, -T, T, c), hole("passage", w, -.5, sp, 4.5, c), grp("side_passages", [hole("one", w2, -.5, sp2, 4.5, c, at=[xb, 0, 0])], mirror="x", mode="sub"), joints("joints", 2*X, ye-yp, yp, .61, 1.6, T, c, .025, .028), side_joints("end_joints", 2*T, ye-yp, yp, .61, 1.75, X, c, .025, .028),
                        vault_coffers(w, sp, 2*T, c)])
    body["children"][2]["children"][0].pop("mode")
    base = grp("Base", [course("block", X, T, PED(yp), c), B("passage", -w, w, -1, yp+.1, -3, 3, c, mode="sub"), B("side", xb-w2, xb+w2, -1, yp+.1, -3, 3, c, mode="sub"), B("side_l", -xb-w2, -xb+w2, -1, yp+.1, -3, 3, c, mode="sub")])
    peds = mx("Pedestals", [spread("two", course("ped", .44, .38, PED(yp), c), two["repeat"], at=[mid, 0, zc])])
    e = ent(he, .50); en = [course("Entablature", X, T, e, c, at=[0, ye, 0]), mx("Breaks", [spread("two", course("break", .37, .40, e, c), two["repeat"], at=[mid, ye, zc-.03])]), dent_row("Dentils", 2*2.2, he, .50, T, ye, c, 16)]
    at_ = [("f", .30, .12), ("h", .12, .11, .0), ("f", 2.10, 0), ("o", .10, .0, .10), ("f", .20, .24), ("o", .12, .24, .34), ("f", .28, .35)]; k = (H-ya)/height(at_); at_ = [(q[0], q[1]*k, *q[2:]) for q in at_]
    fields = [x for z in (1, -1) for x in ([box("panel_frame", [0, ya+1.52, z*(T-.05)], [4.3, 1.86, .22], c), box("blank_panel", [0, ya+1.52, z*(T+.10)], [3.86, 1.44, .24], deep(c), mode="sub")])]
    attic = [grp("Attic", [course("block", X-.05, T-.05, at_, c, at=[0, ya, 0]), *fields, grp("side_fields", [box("field", [xb+.02, ya+1.52, T-.05], [.92, 1.70, .24], deep(c), repeat=lin(2, sx=1.12))], mirror="xz", mode="sub")]),
             mx("Attic_piers", [spread("two", course("pier", .36, .20, at_, c), two["repeat"], at=[mid, ya, T+.10])])]
    imp = [grp("Imposts", [grp("one", [course("imp", .26, T, [("f", .14, .03), ("f", .08, .0), ("o", .09, .0, .08), ("f", .12, .09)], c)], at=[w+.26, sp-.43, 0]), grp("side_in", [course("imp", .19, T, [("f", .10, .03), ("o", .07, .0, .07), ("f", .09, .08)], c)], at=[xb-w2-.19, sp2-.26, 0]), grp("side_out", [course("imp", .19, T, [("f", .10, .03), ("o", .07, .0, .07), ("f", .09, .08)], c)], at=[xb+w2+.19, sp2-.26, 0])], mirror="x")]
    arches = [arch("Archivolt", w, w+.48, 2*T, c, [0, sp, 0], stones=15), grp("Side_arches", [arch("arch", w2, w2+.30, 2*T, c, [xb, sp2, 0], stones=11)], mirror="x"), mx("String", [B("low", 3.1, 5.5, 4.42, 4.56, T-.02, T+.09, c), B("high", 3.1, 5.5, 5.20, 5.34, T-.02, T+.09, c)])]
    cols = mx("Columns", [spread("two", col("column", ye-yp, .37, m, flutes=16), two["repeat"], at=[mid, yp, zc])])
    tondo = lambda x, kid: grp("tondo", [grp("rim", [cyl("o", [0, 0, 0], .66, .22, m, axis="z", round=.1), cyl("i", [0, 0, .1], .52, .16, deep(m), axis="z", mode="sub")]), kid], at=[x, 6.42, T+.03])
    ton = mx("Roundels", [tondo(xb-.70, fig_sit("seated", 1.12, m, [.10, -.42, .0])), tondo(xb+.70, grp("pair", [fig_stand("one", .84, m, [-.14, -.42, .0], turn=14), fig_stand("two", .80, m, [.17, -.42, -.02], turn=-20, lift=0)]))])
    fr = mx("Frieze", [B("ground", 3.12, 5.48, 4.56, 5.20, T-.02, T+.02, deep(m)), grp("people", [fig_stand("walker", .58, m, [0, 4.57, T], turn=-25, lift=0)], at=[xb, 0, 0], repeat=lin(6, sx=.38))])
    vic = mx("Victories", [victory("victory", 1.42, m, [1.82, 6.62, T])])
    st = mx("Statues", [grp("two", [B("block", -.34, .34, ya+.02, ya+.42, -.02, .42, m, round=.04), fig_stand("captive", 2.02, m, [0, ya+.42, .18], lift=0)], at=[mid, 0, T+.30], **two)])
    rel = mx("Attic_reliefs", [grp("two", [fig_stand("a", 1.42, m, [-.16, 0, 0], turn=15), fig_stand("b", 1.34, m, [.20, 0, -.03], turn=-20, lift=0)], at=[xb+.02, ya+.72, T-.17], repeat=lin(2, sx=1.12))])
    return dict(about="Mass: one block 12.7 x 3.5 m with a high attic. Cut: a tall middle passage with a coffered vault and two low side passages, sunk attic fields, a blank panel in the middle. Four fluted marble columns on pedestals stand before each face, the entablature and attic break forward over them; a marble statue stands before each attic pier. Marble roundels, a strip of walking figures and winged Victories are set into the travertine. One quarter drawn, mirrored in x and z. No inscription.",
        is_="arch", aka=["triumphal arch", "arch of constantine", "three-bay arch", "victory arch", "monument"], layers=[L("Travertine", [bound("Arch", [body, base, peds, *en, *attic, *imp, *arches], 7.0, 0, H+.01, -3.0, 3.0, c)], .8), L("Marble", [bound("Carvings", [cols, ton, fr, vic, st, rel], 7.0, 0, H, -3.0, 3.0, m)], .45)], mats={"Travertine": "travertine", "Marble": MARB}, depicts="victory")


# ---------------------------------------------------------------- theatre
@design("theatre/stage_front")
def _():
    c, m = TRAV, MARBLE; X = 3.5; y0, h1, e1, y2, h2, e2 = .95, 3.25, .62, 5.10, 2.45, .58; zb, zf = -1.55, -.30; H = y2+h2+e2; R = 1.12; xc = 2.15; dx = 1.25; zc = .62
    wall = grp("Wall", [B("wall", -X, X, 0, H-.1, zb, zf, c), grp("niche", [cyl("low", [0, (y0+2.95)/2, zf], R, 2.95-y0, deep(c)), ball("head", [0, 2.95, zf], 2*R, deep(c))], mode="sub"),
                        B("doorway", -.62, .62, y0, 3.0, zb-.5, zf, c, mode="sub"), grp("upper_niche", [cyl("low", [0, y2+.95, zf], .82, 1.5, deep(c)), ball("head", [0, y2+1.70, zf], 1.64, deep(c))], mode="sub"),
                        B("window", xc-.36, xc+.36, y0+1.0, y0+2.45, zf-.30, 0, deep(c), mode="sub"), B("window_l", -xc-.36, -xc+.36, y0+1.0, y0+2.45, zf-.30, 0, deep(c), mode="sub"), B("window_up", xc-.32, xc+.32, y2+.65, y2+1.65, zf-.30, 0, deep(c), mode="sub"), B("window_up_l", -xc-.32, -xc+.32, y2+.65, y2+1.65, zf-.30, 0, deep(c), mode="sub"),
                        grp("bond", [grp("face", _bond("j", 2*X, H-y0, y0, .6, 1.4, (zf-zb)/2, .024, .022, dark(c), "z")[0], at=[0, 0, (zf+zb)/2])], mode="sub")])
    pod = [B("Stage", -X, X, 0, y0-.12, zf-.1, 1.35, c), B("Stage_edge", -X, X, y0-.12, y0, zf-.1, 1.43, c), B("Stage_foot", -X, X, 0, .16, 0, 1.45, c), box("Stage_panels", [0, .46, 1.35], [.98, .42, .12], deep(c), mode="sub", repeat=lin(5, sx=1.4))]
    pod = [grp("Stage", pod)]
    p1, p2 = ent(e1, .30), ent(e2, .30)
    def tier(y, h, e, p):
        """The wall's entablature, straight through, and the block that breaks forward over a pair of columns."""
        ym = y+h; a = [course("Wall_entablature", X, .30, p, c, at=[0, ym, zf-.22], flat=True), grp("Pavilion_entablature", [grp("one", [course("block", dx/2+.24, .72, p, c), dentils("dentils", dx+.48, 11, .10*e, .066, c, at=[0, DENT*e, .72+.042], gap=.42)], at=[xc, ym, zc-.50])], mirror="x")]
        return a
    ents = tier(y0, h1, e1, p1)+tier(y2, h2, e2, p2)
    upper = [grp("Upper_pedestals", [course("ped", dx/2+.28, .75, [("f", .08, .03), ("f", y2-y0-h1-e1-.16+.0, 0), ("f", .08, .04)], c, at=[xc, y0+h1+e1, zc-.50])], mirror="x"), B("Upper_sill", -X, X, y0+h1+e1, y2, zb+.1, zf+.12, c)]
    cap = [B("Coping", -X, X, H-.1, H, zb, zf+.1, c)]
    rows = [grp("Columns_low", [spread("pair", col("column", h1, .20, m), lin(2, sx=dx), at=[xc, y0, zc])], mirror="x"), grp("Columns_up", [spread("pair", col("column", h2, .155, m), lin(2, sx=dx), at=[xc, y2, zc])], mirror="x"),
            grp("Responds", [grp("pair", [B("low", -.17, .17, y0, y0+h1, 0, .10, m), B("low_cap", -.23, .23, y0+h1-.30, y0+h1, 0, .17, m), B("low_foot", -.23, .23, y0, y0+.18, 0, .17, m), B("up", -.14, .14, y2, y2+h2, 0, .09, m), B("up_cap", -.19, .19, y2+h2-.25, y2+h2, 0, .15, m), B("up_foot", -.19, .19, y2, y2+.15, 0, .15, m)], at=[xc, 0, zf-.01], repeat=lin(2, sx=dx))], mirror="x"),
            grp("Door_frame", [B("o", -.80, .80, y0, 3.18, -1.45, -1.10, m), B("lip", -.84, .84, 3.18, 3.30, -1.45, -1.02, m), B("lip2", -.92, .92, 3.30, 3.40, -1.45, -.94, m), B("i", -.60, .60, y0-.1, 2.98, -2, 0, m, mode="sub"), B("step", -.66, .66, .97, 1.02, -1.45, -.95, m)]),
            grp("Niche_shell", [ball("shell", [0, y2+1.70, zf], 1.66, m), ball("bowl", [0, y2+1.70, zf], 1.50, m, mode="sub"), grp("ribs", [cyl("rib", [0, 0, 0], .075, .86, m, round=.5, repeat=rad(18, .50, "z"))], at=[0, y2+1.70, zf], mode="sub"), B("clip", -.9, .9, y2+1.70, y2+2.6, zf-1, zf-.0, m, mode="intersect")]),
            grp("Niche_arches", [arch("low", R-.0, R+.20, .20, m, [0, 2.95, zf], stones=13, out=.03), arch("up", .80, .97, .18, m, [0, y2+1.70, zf], stones=11, out=.03)]),
            grp("Window_frames", [grp("low", [B("o", xc-.45, xc+.45, y0+.90, y0+2.55, zf-.05, zf+.07, m), B("head", xc-.52, xc+.52, y0+2.55, y0+2.67, zf-.05, zf+.15, m), B("i", xc-.34, xc+.34, y0+1.02, y0+2.43, -1, 1, m, mode="sub")]), grp("up", [B("o", xc-.40, xc+.40, y2+.57, y2+1.73, zf-.05, zf+.06, m), B("i", xc-.30, xc+.30, y2+.67, y2+1.63, -1, 1, m, mode="sub")])], mirror="x")]
    ls, ms, ps = doors(.60, 1.96, .10, 1.02, -1.28, studs=False)
    return dict(about="One bay of a theatre's stage wall, 7 m wide, 8 m high. Mass: a wall 1.25 thick on a stage plinth. Cut: a round niche with a half dome and a doorway in it, a shell niche above, four blind windows. On each side a pair of marble columns in two storeys carries an entablature that breaks forward, with flat responds behind. Plinth, wall and wall entablatures end flat at x = -3.5 and 3.5: repeats sideways every 7 m, no column is cut. Mirror in x. The two oak door leaves are parts.",
        is_="stage", aka=["theatre stage", "stage wall", "scaenae frons", "theatre facade", "columned facade"], layers=[L("Travertine", [bound("Stage_wall", [wall, *pod, *upper, *ents, *cap], X, 0, H+.01, zb-.31, 1.55, c)], .8), L("Marble", rows, .45), *ls], mats={"Travertine": "travertine", "Marble": MARB, **ms}, setting=("theatre",), parts=ps,
        sockets={"left": {"joins": "wall", "at": [-3.5, 0, -.9], "dir": [-1, 0, 0]}, "right": {"joins": "wall", "at": [3.5, 0, -.9], "dir": [1, 0, 0]}})


# ---------------------------------------------------------------- temples
@design("buildings/temple_rectangular")
def _():
    c = MARBLE; sx, sz = 1.5, 1.55; ax = 2.5*sx; zf = 4.75; zr = zf-7*sz; zm = (zf+zr)/2; az = (zf-zr)/2; yp, hc, he = 1.5, 4.8, .92; ye = yp+hc; r = .30; yt = ye+he; px, pz0, pz1 = ax+.52, zr-.52, zf+.50
    pm = (pz0+pz1)/2; pb = (pz1-pz0)/2; n = 7; st = yp/n
    pod = [course("Podium", px, pb, [("f", .22, .12), ("h", .09, .11, .0), ("f", .88, 0), ("o", .08, .0, .09), ("f", .23, .10)], c, at=[0, 0, pm]), grp("Steps", [B(f"step{i}", -px+.95, px-.95, 0, yp-st*i, pz1-.2, pz1+.28*i, c) for i in range(1, n)]),
           grp("Cheeks", [course("cheek", .46, 1.02, [("f", .22, .10), ("h", .09, .09, .0), ("f", .88, 0), ("o", .08, .0, .07), ("f", .23, .08)], c, at=[px-.48, 0, pz1+.92])], mirror="x"), box("Podium_joints", [0, .75, pm], [2*px+.0, .88, .004], dark(c), mode="seam", blend=.016, repeat=lin(1, 1, 8, 0, 0, 1.45))]
    one = lambda: col("column", hc, r, c)
    cols = [grp("Front_and_back", [spread("row", one(), lin(3, sx=sx), at=[1.5*sx, yp, az])], at=[0, 0, zm], mirror="xz"), grp("Sides", [spread("row", one(), lin(1, 1, 3, 0, 0, sz), at=[ax, yp, 1.5*sz])], at=[0, 0, zm], mirror="xz")]
    fx, fz = ax+.27, az+.27; e = ent(he, .42); X = fx+.42; Z = fz+.42
    en = [course("Entablature", fx, fz, e, c, at=[0, ye, zm]), dent_row("Dentils", 2*fx, he, .42, fz, ye, c, 28, ), grp("Dentils_side", [dent_row("row", 2*fz, he, .42, fx, ye, c, 40)], at=[0, 0, zm], rotate=[0, 90, 0])]
    en[1] = grp("Dentils", [en[1]], at=[0, 0, zm])
    cx, cz0, cz1, t = 1.5*sx, zf-6*sz, zf-2*sz, .38; w, hd = .72, 3.25
    cella = grp("Cella", [B("walls", -cx, cx, yp, ye+.05, cz0, cz1, c), B("room", -cx+t, cx-t, yp, ye+.06, cz0+t, cz1-t, c, mode="sub"), B("doorway", -w, w, yp, yp+hd, cz1-1, cz1+1, c, mode="sub"), grp("bond", [grp("ends", _bond("j", 2*cx, hc, yp, .6, 1.5, (cz1-cz0)/2, .025, .022, dark(c), "z")[0]), grp("sides", _bond("k", cz1-cz0, hc, yp, .6, 1.55, cx, .025, .022, dark(c), "z")[0], rotate=[0, 90, 0])], at=[0, 0, (cz0+cz1)/2], mode="sub")])
    cel = [cella, grp("Cella_corners", [grp("four", [B("pilaster", cx-.42, cx+.05, yp, ye, (cz1-cz0)/2-.42, (cz1-cz0)/2+.05, c), B("cap", cx-.48, cx+.11, ye-.42, ye, (cz1-cz0)/2-.48, (cz1-cz0)/2+.11, c), B("foot", cx-.48, cx+.11, yp, yp+.24, (cz1-cz0)/2-.48, (cz1-cz0)/2+.11, c)], mirror="xz")], at=[0, 0, (cz0+cz1)/2]),
           grp("Door_frame", [B("o", -w-.24, w+.24, yp, yp+hd+.24, cz1-.30, cz1+.10, c), B("i", -w, w, yp-.1, yp+hd, cz1-1, cz1+1, c, mode="sub"), B("lintel", -w-.36, w+.36, yp+hd+.24, yp+hd+.44, cz1-.1, cz1+.24, c)])]
    # the corner blocks must not close the room or the doorway: they only touch the walls' outer corners
    a = math.radians(20.5); rise = X*math.tan(a); ln = X/math.cos(a); tilt = -math.degrees(a)
    under = lambda nm, dy, z0, z1, cc=c: grp(nm, [B("cut", -ln*.62, ln*.62, 0, 2.6, z0, z1, cc)], at=[X/2, yt+rise/2+dy/math.cos(a), 0], rotate=[0, 0, tilt], mode="sub")
    gable = grp("Gable", [grp("half", [B("mass", 0, X-.2, yt-.02, yt+rise, zm-fz-.02, zm+fz+.02, c), under("slope", -.02, zm-Z-.1, zm+Z+.1)], mirror="x")])
    disc = grp("Pediment_shield", [grp("one", [cyl("rim", [0, 0, 0], .36, .20, c, axis="z"), cyl("dish", [0, 0, .12], .29, .12, deep(c), axis="z", mode="sub"), rosette("rosette", .24, .12, c, at=[0, 0, .05])], at=[0, yt+.62, fz])], at=[0, 0, zm], mirror="z")
    rk = [("f", .10, .06), ("o", .06, .10, .22), ("f", .12, .40), ("o", .08, .40, .50), ("f", .05, .51)]; hr = height(rk)
    rake = grp("Rakes", [grp("right", [grp("rake", [run("mould", ln+.9, rk, c, .20), dentils("dentils", ln-.3, 20, .09, .10, c, at=[0, .0, .25], gap=.42)], at=[X/2, yt+rise/2-.16/math.cos(a), fz-.12], rotate=[0, 0, tilt]), B("plumb", -.0, X+.06, yt-.01, yt+rise+1, fz-.2, fz+.6, c, mode="intersect")], mirror="xz")], at=[0, 0, zm])
    pal = lambda nm, x, y, w_, h_: grp(nm, [B("block", x-w_*.42, x+w_*.42, y-.30, y+.05, fz-.05, fz+.42, c, round=.03), palmette("palmette", w_, h_, .16, c, at=[x, y+.03, fz+.12], pairs=2, scrolls=False)])
    yr = yt+rise+(hr-.16)/math.cos(a)
    acro = grp("Akroteria", [grp("ends", [pal("top", 0, yr+.02, .80, .95), grp("corners", [pal("corner", X-.25, yt+.42, .60, .72)], mirror="x")], mirror="z")], at=[0, 0, zm])
    tiles = grp("Tiles", [grp("slope", [tile_roof("tiles", 2*fz+.10, X+.02, rise, pitch=.62, row=.66, t=.07, antefix=False)], rotate=[0, 90, 0], at=[0, yt+.02, zm])], mirror="x"); ridge = grp("Ridge", [ridge_tiles("ridge", 2*fz+.10, .17, pitch=.62)], at=[0, yt+rise+.08, zm], rotate=[0, 90, 0])
    ls, ms, ps = doors(w, hd, .12, yp, cz1-.16)
    parts_ = [bound("Temple", [*pod, *cols, *en, *cel, gable, disc, rake, acro], px+.2, 0, yr+1.1, pz0-.2, pz1+2.1, c)]
    return dict(about="Mass: a moulded podium 1.5 high with a flight of steps between two cheek blocks. Six columns in front, eight along each side, all copies of one column with a simplified leafy capital. Entablature with dentils, a slab over the whole width. The cella is a hollow box with block joints and a framed door; its two oak leaves are parts. Gables closed by raking cornices that meet at the top, palmettes on their corners. Two slopes of flat and half round terracotta tiles, a row of ridge tiles. Mirror in x.",
        is_="temple", aka=["roman temple", "shrine", "columned building", "sanctuary", "maison carree"], layers=[L("Marble", parts_, .5), L("Terracotta", [tiles, ridge], .85), *ls], mats={"Marble": MARB, "Terracotta": "roof_tile", **ms}, setting=("temple", "town"), parts=ps)


@design("buildings/temple_round")
def _():
    c = MARBLE; ys = .92; Rc, hc, r, he, N = 3.50, 4.10, .25, .72, 12; ye = ys+hc; yt = ye+he; Ri = 2.15; t = .34; w, hd = .60, 2.65; zd = Ri
    steps = grp("Steps", [cyl(f"step{i}", [0, (i+1)*ys/8, 0], 4.75-.27*i, (i+1)*ys/4, c, round=.01) for i in range(4)]+[cyl("joints_ring", [0, ys, 0], 3.05, .1, dark(c), mode="seam", blend=.014), box("joints", [0, ys/2, 0], [.004, ys+.1, 1.9], dark(c), mode="seam", blend=.014, repeat=rad(28, 4.0))])
    def ring_of(g):                                       # a quarter of the capitals, folded to all twelve
        q = spread("ring", g, rad(N, Rc))["children"]; k = q[-1]["children"]
        return [grp("plain", q[:-1], rotate=[0, 15, 0]), grp("capitals", [grp(f"capital{i}", [grp("out", k, at=[0, 0, Rc])], rotate=[0, a, 0]) for i, a in enumerate((15, 45, 75))], mirror="xz")]
    cols = grp("Columns", [*ring_of(col("column", hc, r, c))], at=[0, ys, 0])
    f = Rc+.24; pr = [(m_[0], m_[1], *[f+x for x in m_[2:]]) for m_ in ent(he, .40)]
    en = [grp("Entablature", [turned("mould", pr, c, at=[0, ye, 0]), cyl("ceiling", [0, ye, 0], Rc-.24, .70, c, mode="sub")]), box("Dentils", [0, ye+(DENT+.05)*he, 0], [.13, .10*he, .11], c, repeat=rad(72, f+.10))]
    cella = grp("Cella", [cyl("wall", [0, (ys+yt+.9)/2, 0], Ri, yt+.9-ys, c), cyl("room", [0, (ys+yt+.3)/2, 0], Ri-t, yt+.3-ys, c, mode="sub"), B("doorway", -w, w, ys, ys+hd, 0, 3, c, mode="sub"),
                          grp("beds", [cyl("bed", [0, ys+hc/2, 0], Ri+.2, .004, dark(c), repeat=lin(1, 6, 1, 0, .6, 0))], mode="seam", blend=.018), grp("heads", [box("odd", [0, ys+hc/2, 0], [.004, .6, .4], dark(c), repeat={"radial": 9, "radius": Ri, "axis": "y"})], repeat=lin(1, 3, 1, 0, 1.2, 0), mode="seam", blend=.018),
                          grp("heads2", [box("even", [0, ys+hc/2+.6, 0], [.004, .6, .4], dark(c), repeat={"radial": 9, "radius": Ri, "axis": "y"})], repeat=lin(1, 3, 1, 0, 1.2, 0), rotate=[0, 20, 0], mode="seam", blend=.018)])
    door = grp("Door_frame", [B("o", -w-.22, w+.22, ys, ys+hd+.22, zd-.35, zd+.16, c), B("lintel", -w-.34, w+.34, ys+hd+.22, ys+hd+.40, zd-.35, zd+.30, c), B("i", -w, w, ys-.1, ys+hd, zd-1, zd+1, c, mode="sub"), cyl("room", [0, 3, 0], Ri-t, 6, c, mode="sub")])
    # tiled ring roof
    ro, ri_, y0, y1 = f+.46, 2.62, yt, yt+.72; k = 4; prof = []
    for i in range(k):
        a, b = i/k, (i+1)/k; prof += [[ro+(ri_-ro)*a, (y1-y0)*a+(.055 if i else 0)], [ro+(ri_-ro)*b+.05, (y1-y0)*b+.05]]
    prof = [[round(p, 4), round(q-(y1-y0)/2, 4)] for p, q in prof]; ang = math.degrees(math.atan2(y1-y0, ro-ri_)); l = math.hypot(ro-ri_, y1-y0)
    roof = [grp("Pans", [lathe("rings", [0, (y0+y1)/2, 0], prof, TERRA), cyl("inside", [0, y0, 0], 2.3, 4, TERRA, mode="sub")]),
            *[{"name": n_, "brush": "cylinder", "from": [0, round(y0+.055+(y1-y0)*a, 4), round(ro+.03+(ri_-ro)*a, 4)], "to": [0, round(y0+.055+(y1-y0)*b, 4), round(ro+.03+(ri_-ro)*b, 4)], "radius": q, "color": TERRA_L, "round": 0, "blend": 0, "repeat": rad(44, 0)}
              for n_, a, b, q in [("covers", -.03, 1.03, .085)]+[(f"collars{i}", i/4-.03, i/4+.04, .105) for i in range(4)]]]
    yd = yt+.60; Rd = 2.70; hd_ = 1.38; Rs = (2.42**2+hd_**2)/(2*hd_); y3 = yd+.98
    dome = grp("Dome", [turned("drum", [("f", .42, Rd), ("o", .07, Rd+.01, Rd+.09), ("f", .09, Rd+.13), ("f", .14, Rd-.02), ("f", .13, Rd-.13), ("f", .13, Rd-.24)], c, at=[0, yd, 0]), grp("shell", [ball("cap", [0, y3+hd_-Rs, 0], 2*Rs, c), cyl("low", [0, y3+1, 0], 2.42, 2.02, c, mode="intersect"), box("ribs", [0, y3+hd_/2, 0], [.004, 3, 5.4], dark(c), mode="seam", blend=.016, repeat=rad(6, 0)), cyl("ring_line", [0, y3+.92, 0], 3, .004, dark(c), mode="seam", blend=.016)]),
                        turned("eye", [("f", .12, .62), ("f", .07, .70), ("f", .08, .50)], c, at=[0, y3+hd_-.10, 0]), cyl("hollow", [0, yd-.1, 0], Ri-t, 1.2, c, mode="sub")])
    ls, ms, ps = doors(w, hd, .11, ys, zd-.12)
    return dict(about="Mass: four round steps, one ring of twelve columns (a radial repeat), a turned entablature with dentils. The cella is a hollow drum with block joints and a framed doorway; two oak leaves are parts. Ring roof of stepped terracotta pans with a cover tile repeated round the axis. Above it a stepped drum and a flat dome with a closed eye.",
        is_="temple", aka=["round temple", "tholos", "temple of vesta", "rotunda", "domed temple"], layers=[L("Marble", [steps, cols, *en, cella, door, dome], .5), L("Terracotta", roof, .85), *ls], mats={"Marble": MARB, "Terracotta": "roof_tile", **ms}, setting=("temple", "town"), parts=ps)


# ---------------------------------------------------------------- monument column
@design("temple/monument_column")
def _():
    c, d = MARBLE, MARBLE_D; g = deep(c); yp = 3.0; y0, y1 = 3.42, 9.10; r0, r1 = .66, .58; R_ = lambda y: r0+(r1-r0)*(y-y0)/(y1-y0); turns = 5; p = (y1-y0-.30)/turns; ys = y0+.12
    ped = grp("Pedestal", [course("block", 1.08, 1.08, [("f", .30, .42), ("f", .22, .28), ("h", .14, .26, .02), ("f", 1.62, 0), ("o", .12, .01, .14), ("f", .14, .22), ("f", .10, .27), ("f", .16, .05), ("f", .20, -.10)], c), grp("fields", [box("field", [0, 1.47, 1.08], [1.66, 1.20, .12], g)], repeat=rad(4, 0), mode="sub")])
    gar = grp("Garlands", [grp("one", [grp("size", [garland("garland", .60, .88, .30, .05, c, d, r=.085, m=6)], size=1.0), rosette("rosette", .17, .10, c, at=[0, .98, .02])], at=[0, .85, 1.02])], repeat=rad(4, 0))
    base = turned("Base", [("r", .20, .92), ("f", .05, .78), ("h", .10, .76, .68), ("f", .07, .72)], c, at=[0, yp, 0])
    shaft_ = lathe("Shaft", [0, (y0+y1)/2-.02, 0], [[r0, -(y1-y0)/2-.02], [(r0+r1)/2+.012, 0], [r1, (y1-y0)/2+.02]], g)
    m = 16; hel = lambda off: [(R_(y)*math.sin(t), y, R_(y)*math.cos(t), .040) for i in range(int(turns*m)+1) for t, y in [(2*math.pi*i/m, ys+off+p*i/m)]]
    line = spl("Band_edge", hel(0), c)
    tilt = math.degrees(math.atan((r0-r1)/(y1-y0))); figs = []; nf = 9; F = p*.80
    kinds = [dict(turn=-25, lift=0), dict(turn=20, lift=1), dict(turn=-10, lift=0), None, dict(turn=35, lift=0), "tree", dict(turn=0, lift=1), "shield", dict(turn=-30, lift=0)]
    for i, q in enumerate(kinds):
        a = 360*(i+.5)/nf; yb = p*(i+.5)/nf; ym = ys+yb+p*(turns-1)/2+.055; k = dict(at=[0, ym, R_(ym)-.035], rotate=[-tilt, 0, 0], repeat=lin(1, turns, 1, 0, p, 0))
        if q is None: s = [B("tower", -.20, .20, 0, F*.72, -.05, .10, c), B("roof", -.25, .25, F*.72, F*.80, -.05, .14, c), box("merlons", [0, F*.86, .04], [.10, F*.12, .16], c, repeat=lin(3, sx=.18)), B("gate", -.07, .07, 0, F*.36, .06, .2, d, mode="sub")]
        elif q == "tree": s = [spl("trunk", [(0, 0, .03, .05), (.03, F*.35, .04, .035), (-.01, F*.62, .04, .03)], c), *[ball(f"crown{j}", [x, F*y, .04], [w_, w_*.8, .16], c) for j, (x, y, w_) in enumerate(((-.11, .62, .24), (.12, .66, .24), (0, .84, .28)))]]
        elif q == "shield": s = [fig_stand("fig", F*.92, c, [.05, 0, 0], turn=10, lift=0), S("cylinder", "shield", [-.13, F*.44, .11], [.26, .07, F*.52], c, axis="z", round=.3), ball("boss", [-.13, F*.44, .15], [.09, .09, .06], c)]
        else: s = [fig_stand("fig", F, c, [0, 0, 0], **q)]
        figs.append(grp(f"turn{i}", [grp("stack", s, **k)], rotate=[0, a, 0]))
    cap = [turned("Capital", [("r", .10, .66), ("f", .10, .59), ("o", .24, .62, .88)], c, at=[0, y1, 0]), egg_ring("Eggs", .64, .92, .24, 18, c, at=[0, y1+.20, 0]), square("Abacus", .88, [("f", .16, .04), ("o", .07, .05, .12), ("f", .06, .13)], c, at=[0, y1+.44, 0])]
    yt = y1+.73; top = [course("Statue_base", .46, .46, [("f", .16, .08), ("f", .34, 0), ("f", .08, .07), ("f", .14, -.06)], c, at=[0, yt, 0])]; ys_ = yt+.72
    st = statue("Emperor", 1.62, PATINA, "#38564a", [0, ys_+.05, 0], kind="toga", hair="short", hands=dict(R=dict(grip=(-.40, 1.42, .16), along=(0, 1, 0), r=.022, fwd=(0, 0, 1)), L=dict(at=(.24, 1.02, .20), fwd=(-.1, .3, .9), palm=(0, 1, 0), pose="rest")), elbows=dict(R=(-1, -.5, -.2), L=(1, -.8, -.2)),
                props=lambda P: [{"name": "spear", "brush": "cylinder", "from": [-.40, .0, .16], "to": [-.40, 1.98, .16], "radius": .026, "color": PATINA, "blend": 0, "round": 0}, ball("spear_head", [-.40, 2.04, .16], [.10, .26, .06], PATINA)])
    plate = [cyl("Plate", [0, ys_+.03, 0], .36, .10, PATINA)]
    return dict(about="Mass: a square pedestal, a turned base, a drum shaft 5.7 m high, a capital with a square abacus. Cut: sunk fields on the pedestal. A raised edge winds up the shaft in five turns, one spline along a true helix. Nine scenes (walking men, a gate tower, a tree, a man with a shield) stand on it: each is copied five times straight up, one winding apart, so all follow the band. A garland on each side of the pedestal. A bronze statue of a man in a toga with a spear stands on top.",
        is_="column", aka=["victory column", "trajan's column", "monument", "spiral column", "triumphal column"], layers=[L("Marble", [ped, gar, base, shaft_, line, grp("Relief", figs), *cap, *top], .5), L("Bronze", [st, *plate], .5, 1)], mats={"Marble": MARB, "Bronze": {"material": "bronze", "condition": ["tarnished"], "hollow": True}})


# ---------------------------------------------------------------- town
@design("town/fountain_grand")
def _():
    c, d = MARBLE, MARBLE_D; g = deep(c); X = 3.10; zb, zf = -1.45, 0.0; yb = .80; ye, he = 4.05, .55; ya = ye+he; H = 6.35; R = 1.05; sp = 4.30; xn, rn, spn = 2.20, .46, 2.75; xs = 1.42
    wall = grp("Wall", [B("low", -X, X, 0, ya, zb, zf, c), B("tall", -1.72, 1.72, ya-.1, H-.3, zb, zf, c), grp("niche", [cyl("low", [0, (yb+sp)/2, zf], R, sp-yb, g), ball("head", [0, sp, zf], 2*R, g)], mode="sub"),
                        grp("side_niches", [grp("one", [cyl("low", [0, (1.45+spn)/2, zf], rn, spn-1.45, g), ball("head", [0, spn, zf], 2*rn, g)], at=[xn, 0, 0])], mirror="x", mode="sub")])
    foot = grp("Foot", [course("mould", X, (zf-zb)/2, [("f", .16, .10), ("f", yb-.42, .05), ("o", .10, .05, .12), ("f", .16, .14)], c, at=[0, 0, (zf+zb)/2]), cyl("niche", [0, 1, zf], R, 1.0, g, mode="sub")])
    pil = grp("Pilasters", [grp(f"p{i}", [B("ped", -.22, .22, 0, 1.25, -.1, .20, c), B("ped_cap", -.27, .27, 1.25, 1.36, -.1, .26, c), B("shaft", -.17, .17, 1.36, ye, -.1, .13, c), B("sunk", -.09, .09, 1.68, 3.45, .10, .2, g, mode="sub"), B("foot", -.22, .22, 1.36, 1.54, -.1, .19, c), grp("cap", [B("neck", -.19, .19, 3.60, 3.66, -.1, .16, c), box("leaves", [0, 3.80, .15], [.10, .26, .08], c, round=.5, repeat=lin(3, sx=.125)), scroll("scroll", .085, .12, c, at=[.145, 3.90, .14], turns=1.5, back=False, mirror="x"), B("abacus", -.25, .25, 3.97, ye, -.1, .22, c)])], at=[x, 0, zf]) for i, x in enumerate((xs, X-.22))], mirror="x")
    e = ent(he, .26); zc = (zf+zb)/2; b = (zf-zb)/2
    en = grp("Entablature", [course("run", X-.04, b, e, c, at=[0, ye, zc]), grp("breaks", [grp(f"b{i}", [course("break", .20, .12, e, c)], at=[x, ye, zf+.03]) for i, x in enumerate((xs, X-.22))], mirror="x"), grp("niche", [cyl("low", [0, sp-.5, zf], R, 1.0, g), ball("head", [0, sp, zf], 2*R, g), B("front", -R, R, ye-.2, sp+.4, zf-.05, 1, g)], mode="sub")])
    attic = [grp("Attic_piers", [B("pier", xs-.20, xs+.20, ya, H-.3, zf-.1, zf+.11, c), B("sunk", xs-.10, xs+.10, ya+.22, H-.62, zf+.07, zf+.3, g, mode="sub")], mirror="x"), course("Attic_cornice", 1.70, b, [("f", .10, .05), ("f", .06, .0), ("o", .07, .06, .14), ("f", .11, .24), ("o", .06, .24, .31), ("f", .05, .32)], c, at=[0, H-.45, zc]),
             grp("Buttress_scrolls", [B("block", 1.70, 2.75, ya-.02, ya+1.05, -.62, -.12, c), cyl("curve", [2.92, ya+1.24, -.37], 1.06, 1, c, axis="z", mode="sub"), B("lip", 1.70, 2.75, ya-.02, ya+.10, -.68, -.06, c), scroll("volute", .19, .56, c, at=[2.60, ya+.19, -.37], turns=1.6), ], mirror="x"),
             grp("Urns", [course("block", .20, .20, [("f", .12, .04), ("f", .22, 0), ("f", .07, .04)], c), lathe("urn", [0, .72, 0], [[.10, -.32], [.06, -.24], [.07, -.18], [.17, -.04], [.21, .08], [.18, .18], [.11, .24], [.15, .28], [.08, .34], [.03, .42], [0, .46]], c)], at=[X-.22, ya, zf-.25], mirror="x")]
    ar = [arch("Arch", R, R+.32, .10, c, [0, sp, zf], stones=13, out=.05), grp("Side_arches", [arch("arch", rn, rn+.15, .06, c, [xn, spn, zf], stones=9, out=.03), B("imposts", xn-.66, xn-rn+.0, spn-.12, spn, -.05, .08, c), B("imposts2", xn+rn, xn+.66, spn-.12, spn, -.05, .08, c), B("sill", xn-.62, xn+.62, 1.33, 1.46, -.4, .14, c)], mirror="x")]
    # basin: straight sides with a bowed middle, hollow
    zo = 1.05; rb = 1.95; bh = .62
    plan = lambda nm, q, y0_, y1_, cc, **k: grp(nm, [B("bar", -X-.10+q, X+.10-q, y0_, y1_, zf-.1+(0 if not q else q), zo-q, cc), cyl("bow", [0, (y0_+y1_)/2, .62], rb-q, y1_-y0_, cc)], **k)
    basin = grp("Basin", [plan("foot", -.07, 0, .14, c), plan("wall", 0, 0, bh, c), plan("rim", -.08, bh-.13, bh, c), plan("hollow", .20, .20, 2, g, mode="sub"), B("behind", -4, 4, -1, 3, zb-2, zf-.02, c, mode="sub")])
    # two bowls on drums, the goddess on the upper one
    zc_ = .42
    bowls = grp("Bowls", [cyl("drum", [0, .62, 0], .92, .96, c), cyl("drum_niches", [0, .62, 0], .10, .52, g, mode="sub", repeat=rad(16, .93), round=.5), turned("low_bowl", [("o", .16, .94, 1.16), ("f", .10, 1.20)], c, at=[0, 1.02, 0]), cyl("low_hollow", [0, 1.28, 0], 1.06, .30, g, mode="sub"),
                          cyl("stem", [0, 1.55, 0], .46, .92, c), box("stem_ribs", [0, 1.58, 0], [.10, .60, .08], c, round=.3, repeat=rad(12, .46)), turned("top_bowl", [("o", .15, .50, .70), ("f", .09, .73)], c, at=[0, 1.92, 0]), cyl("top_hollow", [0, 2.15, 0], .63, .26, g, mode="sub"), cyl("statue_foot", [0, 2.12, 0], .34, .30, c), cyl("statue_foot2", [0, 2.24, 0], .28, .14, c)], at=[0, 0, zc_])
    god = statue("Goddess", 1.72, c, d, [0, 2.29, zc_], kind="stola", hair="wavy")
    side = grp("Nymphs", [grp("block", [B("foot", -.27, .27, 1.44, 1.60, -.24, .24, c)], at=[xn, 0, -.12]), statue("nymph", 1.22, c, d, [xn, 1.59, -.12], kind="toga", hair="veil", turn=-12, head=(3, -14, 0))], mirror="x")
    spouts = grp("Spouts", [cyl("mask", [xn, 1.02, .16], .17, .12, c, axis="z", round=.4), cyl("mouth", [xn, .98, .24], .055, .24, d, axis="z", mode="sub"), rosette("petals", .19, .06, c, at=[xn, 1.02, .14], petals=10), cyl("lip", [xn, .98, .20], .085, .12, c, axis="z", round=.3), cyl("bore", [xn, .98, .26], .05, .14, d, axis="z", mode="sub")], mirror="x")
    w = lambda x, y, z, s, **k: {"for": "water", "at": [x, y, z], "size": s, **k}
    return dict(about="Mass: a wall 1.45 deep, its middle bay raised. Cut: a deep round niche with a half dome, two small niches, the hollow basin and bowls. Pilasters, an entablature that breaks forward over them, scrolled buttresses and urns beside the raised middle. In front a basin with a bowed middle; two bowls on drums rise from it and carry a goddess, a statue stands in each side niche. Built empty: the water is in the sockets. The architecture mirrors in x, the goddess does not. Back flat.",
        is_="fountain", aka=["wall fountain", "nymphaeum", "monumental fountain", "statue fountain", "water basin"], layers=[L("Marble", [bound("Fountain", [wall, foot, pil, en, *attic, *ar, basin, spouts], 3.55, 0, H, zb-.35, 2.75, c), bowls, god, side], .45)], mats={"Marble": MARB}, depicts="goddess",
        sockets={"basin": w(0, .50, 1.6, 3.0), "bowl_low": w(0, 1.23, zc_, 2.1), "bowl_top": w(0, 2.12, zc_, 1.2), "spout_left": w(-xn, .98, .27, .1, dir=[0, 0, 1]), "spout_right": w(xn, .98, .27, .1, dir=[0, 0, 1])})


@design("town/city_gate")
def _():
    c, b = TRAV, BRICK; xt, R, Ht = 4.45, 1.75, 9.0; xw, T, Hw = 2.95, .95, 6.9; ys = 4.05; w, sp, xa = 1.0, 2.25, 1.50; ts = 1.9; co, ln = .26, .84
    stone = [grp("Gate_wall", [B("wall", -xw, xw, 0, ys, -T, T, c), grp("arches", [hole("one", w, -.5, sp, 3, c, at=[xa, 0, 0])], mirror="x", mode="sub"), joints("joints", 2*xw+.1, ys, 0, .5, 1.2, T, c, .03, .028)]), grp("Arches", [arch("arch", w, w+.34, 2*T, c, [xa, sp, 0], stones=11, out=.05)], mirror="x"),
             grp("Imposts", [B("mid", -.02, xa-w+.05, sp-.18, sp, -T-.08, T+.08, c), B("out", xa+w-.05, xw, sp-.18, sp, -T-.08, T+.08, c)], mirror="x"), course("String", xw, T, [("f", .12, .06), ("f", .12, .13)], c, at=[0, ys-.02, 0], flat=True), box("Panel", [0, 3.66, 0], [3.4, .36, 2*T+.10], c),
             grp("Tower_feet", [grp("one", [cyl("drum", [0, ts/2, 0], R+.05, ts, c), cyl("foot", [0, .17, 0], R+.16, .34, c), grp("beds", [cyl("bed", [0, ts/2+.1, 0], R+.2, .004, dark(c), repeat=lin(1, 3, 1, 0, .48, 0))], mode="seam", blend=.022), box("heads", [0, ts/2+.1, 0], [.004, .48, .5], dark(c), mode="seam", blend=.022, repeat=rad(12, R)), grp("heads2", [box("h", [0, ts/2+.1, 0], [.004, .48, .5], dark(c), repeat=rad(12, R))], at=[0, 0, 0], rotate=[0, 15, 0], repeat=lin(1, 2, 1, 0, .96, 0), mode="seam", blend=.022)], at=[xt, 0, 0])], mirror="x"),
             grp("Tower_strings", [grp("one", [cyl("ring", [0, 5.62, 0], R+.10, .20, c), cyl("ring_top", [0, 7.78, 0], R+.10, .22, c), cyl("cap_low", [0, 7.62, 0], R+.05, .14, c)], at=[xt, 0, 0])], mirror="x"), grp("Side_foot", [B("foot", 6.0, 7.0, 0, .9, -.62, .62, c), B("bed", 5.9, 7.1, .44, .465, .58, .7, dark(c), mode="sub")], mirror="x")]
    ring_beds = grp("beds", [cyl("bed", [0, ts+co*13, 0], R+.1, .004, dark(b), repeat=lin(1, 25, 1, 0, co, 0))], mode="seam", blend=.024)
    heads = lambda nm, q, y: grp(nm, [box("h", [0, y, 0], [.004, co, .3], dark(b), repeat=rad(14, R))], rotate=[0, q, 0], repeat=lin(1, 13, 1, 0, 2*co, 0), mode="seam", blend=.024)
    win = lambda nm, y, a: grp(nm, [grp("slot", [B("low", -.13, .13, 0, .42, -.45, .3, BRICK_D), cyl("head", [0, .42, -.08], .13, .75, BRICK_D, axis="z")], at=[0, y, R])], rotate=[0, a, 0], mode="sub")
    tower = grp("Towers", [grp("one", [cyl("drum", [0, (ts+Ht-.62)/2, 0], R, Ht-.62-ts+.0, b), ring_beds, heads("heads", 0, ts+co*13.5-co*.5), heads("heads2", 360/28, ts+co*12.5+co*1.0-co*.5),
                                      *[win(f"win{i}", y, a) for i, (y, a) in enumerate(((4.55, -38), (4.55, 0), (4.55, 38), (6.55, -38), (6.55, 0), (6.55, 38), (6.55, 180)))],
                                      cyl("deck", [0, 8.35, 0], R-.34, .9, b, mode="sub"), grp("merlons", [grp("ring", [cyl("o", [0, 8.62, 0], R+.06, .76, b), cyl("i", [0, 8.62, 0], R-.34, 1, b, mode="sub"), box("gaps", [0, 8.82, 0], [.40, .50, .9], b, mode="sub", repeat=rad(12, R-.1))]), ])], at=[xt, 0, 0])], mirror="x")
    wall = grp("Upper_wall", [B("wall", -xw, xw, ys+.2, Hw-.55, -T, T, b), grp("windows", [grp("slot", [B("low", -.15, .15, 0, .45, -2, 2, BRICK_D), cyl("head", [0, .45, 0], .15, 4, BRICK_D, axis="z")], at=[0, 4.85, 0], repeat=lin(6, sx=.86))], mode="sub"), joints("joints", 2*xw+.1, Hw-.55-ys-.2, ys+.2, co, ln, T, b, .024, .024), B("walk", -xw, xw, 5.95, 8, -T+.35, T-.35, b, mode="sub"),
                              B("parapets", -xw, xw, 5.9, Hw-.36, T-.35, T, b, mirror="z"), box("merlons", [0, Hw-.18, T-.175], [.48, .42, .35], b, mirror="z", repeat=lin(6, sx=.86))])
    sw = grp("Side_walls", [B("wall", 5.9, 7.0, .85, 4.75, -.55, .55, b), grp("bond", _bond("j", 14, 3.9, .85, co, ln, .55, .024, .024, dark(b), "z")[0], mode="sub"), B("walk", 5.9, 7.1, 4.25, 6, -.27, .27, b, mode="sub"), box("merlon", [6.60, 4.95, .41], [.42, .44, .28], b, mirror="z")], mirror="x")
    return dict(about="Mass: a gate wall of travertine with a brick storey above, between two round brick towers on stone feet. Cut: two round-headed passages right through, a row of six arched openings, arched slits in the towers, the walkway and the towers' decks sunk behind the parapets, brick and block joints. Merlons are gaps cut in a ring (towers) and one repeated block (wall). Short wall ends with a flat end face at x = -7 and 7 join the city wall. Mirror in x.",
        is_="gate", aka=["city gate", "gatehouse", "town gate", "fortress gate", "twin towers"], layers=[L("Travertine", [bound("Stone", stone, 7.0, 0, 8.2, -2.1, 2.1, c)], .8), L("Brick", [bound("Bricks", [tower, wall, sw], 7.0, 0, Ht, -2.1, 2.1, b)], .85)], mats={"Travertine": "travertine", "Brick": {"material": "brick", "hollow": True}},
        sockets={"left": {"joins": "wall", "at": [-7, 0, 0], "dir": [-1, 0, 0]}, "right": {"joins": "wall", "at": [7, 0, 0], "dir": [1, 0, 0]}})


if __name__ == "__main__":
    for i in sys.argv[1:] or DESIGNS: DESIGNS[i]()
