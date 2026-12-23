"""Panel rework (FORM RULE 17) of the tails: starts from each spec.json, drops the old gaps and box panels and draws
few whole lines that run parallel to leading / trailing edge or cross them at 90 degrees. Run: python tools/designs/sk_p06.py [id ...]"""
import copy, json, math, re, sys
from sk_12 import *          # sets sys.path, Wing, pbox, prims
from sk_05 import ROOT
from panel_lines import follow

DEEP = .024
OLD = {"flap_gap", "aileron_gap", "slat_gap", "rudder_gap", "lead_gap", "panel", "fin_panel", "cap_joint", "nose_cover", "spine_cover"}

def edge(w, which):
    """(z at root, z at tip, unit direction along the edge toward the tip as (s, z))."""
    a, b = (w.l0, w.l1) if which == "le" else (w.e0, w.e1)
    L = math.hypot(w.S, b-a)
    return a, b, (w.S/L, (b-a)/L)

def face(w, name, s, z, u, length, width):
    return pbox(name, w.f, [s, 0, z], [u[0], 0, u[1]], [0, 1, 0], [length, 1, width], DARK, mode="seam", blend=DEEP, round=.2)

def along(w, name, which, a, b, d, W=.8):
    """Line parallel to the edge at distance d inside it, span a..b; its two ends cross that edge at 90 degrees."""
    z0, z1, u = edge(w, which)
    n = (u[1], -u[0]) if which == "le" else (-u[1], u[0])     # into the wing
    s, z = (a+b)/2, z0+(z1-z0)*(a+b)/2/w.S
    return face(w, name, s+n[0]*(d-W/2), z+n[1]*(d-W/2), u, (b-a)/u[0], W)

def te_point(w, s, d):
    """Plan point (s, z) at distance d inside the trailing edge, square off the edge at span s; also u (along) and n (inward)."""
    z0, z1, u = edge(w, "te"); n = (-u[1], u[0])
    return (s+n[0]*d, z0+(z1-z0)*s/w.S+n[1]*d), u, n

def surface(w, name, a, b, d, W=.8):
    """Control surface parallel to the trailing edge whose outboard end is sharp, so that end_line() carries it on."""
    k = along(w, name, "te", a, b, d, W)
    end = along(w, name+"_end", "te", (a+b)/2, b, d, W)
    for x in (k, end): x.pop("mode"); x.pop("blend")
    end["round"] = 0
    return {"name": name, "mode": "seam", "blend": DEEP, "children": [k, end]}

def end_line(w, name, b):
    """The control surface's own end line (span b), run on to the leading edge."""
    p, u, _ = te_point(w, b, 0)
    return face(w, name, p[0]+u[0]*.6, p[1]+u[1]*.6, u, 1.2, 3)

def sunk_panel(w, body, a, b, d, margin=.11, h=.016):
    """Sunk panel on a flat-bottomed wing: even margins to leading edge, control surface, its end line and span a.
    Cutter minus the body moved down by h, so the floor follows the curved upper face."""
    def meet(p, u, q, v):
        t = ((q[0]-p[0])*v[1]-(q[1]-p[1])*v[0])/(u[0]*v[1]-u[1]*v[0]); return p[0]+u[0]*t, p[1]+u[1]*t
    z0, z1, ul = edge(w, "le")
    hinge, u, n = te_point(w, a, d)
    end, _, _ = te_point(w, b, d)
    q = [meet((0, z0), ul, hinge, n), meet((0, z0), ul, end, n), end, hinge]
    pts = [(p[0]+w.f.o[0], .52, p[1]) for p in q]
    cutter = follow("outline", pts, margin=margin, corner=.05, t=1, c=body["children"][0]["color"], inside=(pts[0][0], -1, pts[0][2]))
    low = copy.deepcopy(body) | {"name": "floor", "at": [0, -h, 0], "mode": "sub"}
    return {"name": "sunk", "mode": "sub", "blend": .006, "children": [cutter, low]}

def raised_panel(body, z0, z1, y0, h=.018):
    """Raised skin over the body's shoulders: body grown by h, intersected with the panel cutter."""
    kids = copy.deepcopy([k for k in body if k.get("brush") == "cube" and (k["name"] == "stock" or k.get("mode") == "sub")])
    for k in kids:
        if k["name"] == "stock": k["size"] = [v+2*h for v in k["size"]]; continue
        rx, rz = math.radians(k["rotate"][0]), math.radians(k["rotate"][2])
        nrm = (-math.sin(rz)*math.cos(rx), math.cos(rz)*math.cos(rx), math.sin(rx))
        k["at"] = [round(v+h*m, 4) for v, m in zip(k["at"], nrm)]
    cutter = box("panel", [0, y0+.5, (z0+z1)/2], [1.4, 1, z1-z0], kids[0]["color"], mode="intersect", round=.12, blend=.006)
    return grp("skin", kids+[cutter], blend=.004)

def slot_along(w, k, a, b, d):
    """Turn the existing through slot parallel to the trailing edge, at distance d."""
    z0, z1, u = edge(w, "te")
    s, z = (a+b)/2, z0+(z1-z0)*(a+b)/2/w.S
    n = (-u[1], u[0])
    new = pbox("slot", w.f, [s+n[0]*d, 0, z+n[1]*d], [u[0], 0, u[1]], [0, 1, 0], [(b-a)/u[0], 1, .045], DARK)
    k.update({x: new[x] for x in ("at", "size", "rotate")})

def rework(part, wings, lid=None):
    """wings: body-group name ("wedge"/"fin") -> (Wing, lines, slot args or None). lid: extra shapes for the Body group."""
    d = json.loads((ROOT/part/"spec.json").read_text())
    done = set()
    def walk(shapes, parent=None):
        out = [k for k in shapes if k.get("name") not in OLD]
        for k in out:
            if k.get("name") in ("front_line", "aft_line", "nose_line", "root_line", "root_line_aft"):
                k["blend"] = DEEP; del k["children"][1:]        # one straight ring, no jog
                k["children"][0]["at"][1], k["children"][0]["size"][1] = .3, 3      # taller than the body: no line along it
            if "children" in k: walk(k["children"], k)
        shapes[:] = out
        names = [k.get("name") for k in out]
        for key, (w, lines, slot) in wings.items():
            if key in names and any(c.get("name") == "stock" for c in out[names.index(key)].get("children", [])):
                if slot: slot_along(w, out[names.index("slot")], *slot)
                i = names.index(key)+1
                lines = [x(out[i-1]) if callable(x) else x for x in lines]
                shapes[i:i] = lines; done.add(key)
    hull = next(l for l in d["layers"] if l["name"] == "Hull")["shapes"]
    walk(hull)
    assert done == set(wings), (part, done)
    if lid: lid(hull)
    d["about"] = d["about"].replace("stepped panels", "skin joints that follow the leading and trailing edges")
    d["about"] = re.sub(r"(?i)\b(slat|flap), [\w, ]+? gaps", "control surface joints", d["about"])
    d["about"] = d["about"].replace(". control", ". Control").replace("a raised stepped cover", "a raised lid tapered with the nose")
    return d

def tail_cross():
    w = Wing(1.35, -.05, -.95, -.72, -1.25, .15, .06, Frame((.18, .12, 0)))
    f = Wing(1.35, -.05, -1.12, -.95, -1.4, .15, .06, Frame((0, .34, 0), (0, 1, 0), (1, 0, 0)), sym=True)
    return rework("tail_cross", {
        "wedge": (w, [along(w, "spar", "le", -.3, .98, .15), along(w, "elevator", "te", .22, 1.14, .17)], None),
        "fin": (f, [surface(f, "rudder", .2, 1.08, .2), end_line(f, "cap", 1.08)], (.2, 1.08, .2))})

def tail_folding():
    w = Wing(1.85, .45, -.88, -.25, -1.0, .2, .075, Frame((.34, 0, 0)))
    a = math.radians(8)
    f = Wing(1.45, .35, -.85, -.5, -1.08, .14, .065, Frame((-.24, .44, 0), (-math.sin(a), math.cos(a), 0), (math.cos(a), math.sin(a), 0)), sym=True)
    return rework("tail_folding", {
        "wedge": (w, [lambda body: sunk_panel(w, body, .24, 1.5, .23), surface(w, "elevator", .16, 1.5, .23), end_line(w, "tip_joint", 1.5)], None),
        "fin": (f, [along(f, "spar", "le", -.3, 1.08, .17), along(f, "rudder", "te", .18, 1.18, .2)], (.18, 1.18, .2))})

def tail_delta_fin():
    w = Wing(1.6, .75, -.95, -.72, -1.15, .2, .055)
    f = Wing(1.35, .2, -.98, -.72, -1.22, .16, .06, Frame((0, .12, 0), (0, 1, 0), (1, 0, 0)), sym=True)
    def lid(hull):
        # raised lid on the nose slope, its sides parallel to the nose taper
        y = lambda z: .3-(z-.37)*.23/.85
        pts = [(x, y(z), z) for x, z in ((-.237, .6), (.237, .6), (.118, 1.07), (-.118, 1.07))]
        hull.insert(1, follow("nose_lid", pts, margin=.05, corner=.045, t=.03, c=HULL, inside=(0, 0, .6), blend=.004))
    return rework("tail_delta_fin", {
        "wedge": (w, [along(w, "spar", "le", -.3, 1.22, .19), along(w, "elevator", "te", .4, 1.3, .18)], None),
        "fin": (f, [surface(f, "rudder", .28, 1.06, .2), end_line(f, "cap", 1.06)], (.28, 1.06, .2))}, lid)

def tail_l():
    w = Wing(1.9, .2, -.75, -.22, -.82, .17, .08, Frame((.14, 0, 0)))
    f = Wing(1.4, .3, -.82, -.55, -1.08, .18, .08, Frame((0, .26, 0), (0, 1, 0), (1, 0, 0)), sym=True)
    def lid(hull):
        y = lambda z: .3-(z-.4)*.21/.62
        pts = [(x, y(z), z) for x, z in ((-.158, .58), (.214, .58), (.102, .9), (-.072, .9))]
        body = next(k for k in hull if k["name"] == "Body")["children"]
        body.append({"name": "nose_hatch", "mode": "seam", "blend": DEEP, "children":
                     [follow("hatch", pts, margin=.045, corner=.035, inside=(0, 0, .7), c=DARK)]})
        body.append(raised_panel(body, -.43, .18, .12))
    return rework("tail_l", {
        "wedge": (w, [surface(w, "elevator", .2, 1.4, .2), end_line(w, "tip_joint", 1.4)], None),
        "fin": (f, [along(f, "spar", "le", -.3, 1.02, .18), along(f, "rudder", "te", .26, 1.14, .21)], (.26, 1.14, .21))}, lid)

if __name__ == "__main__":
    for f, c, cap in ((tail_cross, "c06", 85), (tail_folding, "c06", 75), (tail_delta_fin, "c07", 60), (tail_l, "c07", 62)):
        if sys.argv[1:] and f.__name__ not in sys.argv[1:]: continue
        d = f()
        n = sum(prims(x) for l in d["layers"] for x in l["shapes"])
        print(f.__name__, c, n, "primitives"); assert n <= cap
        (ROOT/f.__name__/"candidates"/f"{c}.json").write_text(json.dumps(d, indent=1))
