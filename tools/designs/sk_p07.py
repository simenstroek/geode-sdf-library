"""Panel job P07 (FORM RULE 17), wings: every old seam removed; few whole lines that run parallel to the leading or
trailing edge or cross them at 90 degrees. Starts from each spec.json. Run: python tools/designs/sk_p07.py [id ...]"""
import json, math, sys
from sk_12 import *          # sys.path, Wing, Frame, pbox

D = .022                     # groove depth; .028 on the parts 3 to 5 m wide

def offset(body, d):
    """Copy of a plane-cut body with every face moved out by d (negative: shrunk)."""
    g = json.loads(json.dumps(body))
    for k in g["children"]:
        if k.get("mode") == "sub":
            x, z = math.radians(k["rotate"][0]), math.radians(k["rotate"][2])
            n = (-math.sin(z)*math.cos(x), math.cos(z)*math.cos(x), math.sin(x))
            k["at"] = [a+d*b for a, b in zip(k["at"], n)]
        else: k["size"] = [v+2*d for v in k["size"]]
    g.pop("blend", None)
    return g

def raised(body, h, *cuts, **k):
    """Skin panel h proud of `body`: the grown body inside all of `cuts`."""
    return grp("raised", [offset(body, h), *[c | {"mode": "intersect"} for c in cuts]], blend=.006, **k)

def sunk(body, h, first, *more):
    """Panel h deep: (first, trimmed by `more`) minus the shrunk body, subtracted."""
    return grp("sunk", [first, *more, offset(body, -h) | {"mode": "sub"}], mode="sub", blend=.006)

def patch(w, edge, s0, s1, b0, b1, y0, c):
    """Solid edge-squared box like cutter(), from local height y0 upward."""
    k = cutter(w, edge, s0, s1, b0, b1, .07)
    del k["mode"], k["blend"]
    k["at"][1] = round(w.f.o[1]+y0+.5, 4); k["color"] = c
    return k

def cutter(w, edge, s0, s1, b0, b1, r=.08):
    """Seam box squared to the leading ("le") or trailing ("te") edge: span s0..s1 along it, b0..b1 aft of it (negative: forward)."""
    a, b = (w.l0, w.l1) if edge == "le" else (w.e0, w.e1)
    ln = math.hypot(w.S, b-a); us, uz = w.S/ln, (b-a)/ln
    s, o = (s0+s1)/2, (b0+b1)/2
    size = [(s1-s0)/us, 1, b1-b0]
    return pbox(f"{edge}_line", w.f, [s+uz*o, 0, a+(b-a)*s/w.S-us*o], [us, 0, uz], [0, 1, 0], size, DARK,
                round=round(min(.9, 2*r/min(size)), 3), mode="seam", blend=D)

def spar(w, s0, s1, d):   return cutter(w, "le", s0, s1, -.5, d)     # line d behind the leading edge, turning over it at both ends
def ctrl(w, s0, s1, d):   return cutter(w, "te", s0, s1, -d, .5)     # control surface, hinge d ahead of the trailing edge
def rib(w, s):            return cutter(w, "le", s, s+3, -1, 2, 0)   # one chordwise joint, over the leading edge

def area(n, x, y, z, **k):
    return box(n, [sum(v)/2 for v in (x, y, z)], [v[1]-v[0] for v in (x, y, z)], DARK, **k)

def joint(*kids):
    """One body line: the outline of the union of `kids`."""
    for k in kids[1:]: k["blend"] = .08
    return grp("joint", list(kids), mode="seam", blend=D)

def find(shapes, name):
    if isinstance(shapes, dict): shapes = shapes["children"]
    for s in shapes:
        if s.get("name") == name: return s
        r = find(s.get("children", []), name)
        if r: return r

def strip(shapes, drop=()):
    shapes[:] = [s for s in shapes if s.get("mode") != "seam" and s.get("name") not in drop]
    for s in shapes:
        if "children" in s: strip(s["children"], drop)

def after(group, name, *new):
    k = group["children"]; i = next(i for i, c in enumerate(k) if c["name"] == name)+1
    k[i:i] = new

def wing_canard(h):
    global D; D = .028
    w = Wing(1.66, 1.5, .36, .8, .28, .19, .075, Frame((.22, .06, 0)))
    after(find(h, "Canards"), "wedge", spar(w, -.4, 1.2, .19), ctrl(w, .4, 1.4, .19))
    wedge = find(find(h, "Canards"), "wedge"); c = wedge["children"][0]["color"]
    after(find(h, "Canards"), "wedge", sunk(wedge, .02, patch(w, "le", .45, 1.02, .27, 1.5, .03, c),
                                            patch(w, "te", 0, 1.66, -1.5, -.27, .03, c) | {"mode": "intersect"}))
    find(h, "nose")["children"].append(joint(area("front", (-1, 1), (-1, 2), (1.14, 3)),
                                             area("waist", (-1, 1), (-1, .18), (-1, 3))))

def wing_engine_pod(h):
    global D; D = .022
    w = Wing(2.0, .5, -.85, -.05, -.95, .26, .18, Frame((.1, .14, 0)))
    after(find(h, "Plane"), "wedge", spar(w, .55, 3, .3), ctrl(w, .35, 1.55, .26))
    X, Y = 2.35, .42; x = (X-1, X+1)
    find(h, "Pod")["children"].append(joint(area("front", x, (-1, 2), (.86, 3)), area("aft", x, (-1, 2), (-3, -1.08)),
                                            area("keel", x, (-1, Y-.28), (-3, 3))))

def wing_straight_body(h):
    global D; D = .028
    w = Wing(2.0, .6, -.5, .05, -.62, .26, .09, Frame((.2, 0, 0)))
    after(find(h, "Wings"), "wedge", spar(w, -.4, 1.72, .24), rib(w, 1.72), ctrl(w, .35, 1.34, .27))
    find(h, "Body")["children"].append(joint(area("front", (-1, 1), (-1, 2), (.56, 3)),
                                             area("waist", (-1, 1), (-1, .14), (-3, 3))))
    core = find(find(h, "Body"), "core"); c = core["children"][0]["color"]
    taper = next(k for k in offset(core, -.09)["children"] if k["name"] == "face0")
    find(h, "Body")["children"].insert(2, sunk(core, .022, area("nose_panel", (-1, 1), (.25, 1.5), (.7, 1.1), round=.3) | {"color": c}, taper | {"blend": .04}))

def wing_swept_canted(h):
    global D; D = .028
    w = Wing(2.05, .55, -.95, -.72, -1.3, .24, .085)
    after(find(h, "Wings"), "wedge", spar(w, -.4, 1.55, .25), ctrl(w, .55, 1.65, .24))
    c = math.radians(70)
    fin = Wing(.8, -.5, -1.42, -1.14, -1.54, .11, .05, Frame((2.0, .04, 0), (math.cos(c), math.sin(c), 0), (-math.sin(c), math.cos(c), 0)), sym=True)
    after(find(h, "canted"), "fin", ctrl(fin, .17, .64, .27))
    core = find(find(h, "Body"), "core"); c = core["children"][0]["color"]
    find(h, "Body")["children"].insert(1, raised(core, .024, area("shoulder_skin", (.1, .7), (.19, 1), (-.62, .24), round=.25) | {"color": c}, mirror="x"))
    find(h, "Body")["children"].append(joint(area("front", (-1, 1), (-1, 2), (.66, 3))))

def wing_tip_pod(h):
    global D; D = .022
    w = Wing(2.0, .55, -.7, .1, -.8, .22, .1, Frame((.2, 0, 0)))
    after(find(h, "wing"), "wedge", spar(w, .8, 3, .27), ctrl(w, .3, 1.35, .25))
    wedge = find(find(h, "wing"), "wedge"); c = wedge["children"][0]["color"]
    after(find(h, "wing"), "wedge", raised(wedge, .02, patch(w, "le", 1.0, 1.72, -.5, .17, .012, c)))
    fin = Wing(.95, .15, -.8, -.5, -1.0, .14, .06, Frame((.17, .3, 0), (0, 1, 0), (1, 0, 0)), sym=True)
    after(find(h, "Fin"), "fin", ctrl(fin, .19, .74, .22))
    find(h, "Body")["children"].append(joint(area("front", (-1, .6), (-1, 2), (.28, 3))))

PARTS = [wing_canard, wing_engine_pod, wing_straight_body, wing_swept_canted, wing_tip_pod]

if __name__ == "__main__":
    for f in PARTS:
        if sys.argv[1:] and f.__name__ not in sys.argv[1:]: continue
        d = PARTS_DIR / "wings" / f.__name__
        spec = json.loads((d / "spec.json").read_text())
        hull = next(l for l in spec["layers"] if l["name"] == "Hull")["shapes"]
        strip(hull, drop=("pocket_tab", "slot"))
        f(hull)
        n = max(int(p.stem[1:]) for p in (d / "candidates").glob("c*.json"))+1
        if len(sys.argv) > 2 and sys.argv[-1].startswith("c"): n = int(sys.argv[-1][1:])
        (d / "candidates" / f"c{n:02d}.json").write_text(json.dumps(spec, indent=1))
        print(f.__name__, f"c{n:02d}")
