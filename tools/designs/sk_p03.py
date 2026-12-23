"""Batch P03, FORM RULE 17: panel work redone so lines follow the shape. Starts from each part's spec.json (newer than the old
scripts), drops the box-shaped outlines and adds new ones; the body is untouched. Run: python tools/designs/sk_p03.py [type ...]"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from panel_lines import follow
from scifi_kit import DARK, WHITE
PARTS = ROOT / "scifi_kitbash/parts"

def span(n, x0, x1, y0, y1, z0, z1, r=0, c=DARK, **k):
    return {"name": n, "brush": "cube", "at": [(x0+x1)/2, (y0+y1)/2, (z0+z1)/2], "size": [x1-x0, y1-y0, z1-z0], "color": c, "round": r, **k}
def seam(n, kids, d=.024, **k): return {"name": n, "mode": "seam", "blend": d, "children": kids, **k}
def fol(n, pts, **k): return follow(n, pts, c=k.pop("c", DARK), **k)

def load(part):
    return json.loads((PARTS / part / "spec.json").read_text())
def shapes(d, layer="Hull"):
    return next(l for l in d["layers"] if l["name"] == layer)["shapes"]
def swap(lst, drop, new):
    """Removes the named shapes and puts `new` where the first of them was."""
    have = [s.get("name") for s in lst]
    assert set(drop) <= set(have), (drop, have)
    i = min(have.index(n) for n in drop)
    lst[i:] = new + [s for s in lst[i:] if s.get("name") not in drop]
def write(part, d):
    c = PARTS / part / "candidates"
    n = max((int(p.stem[1:]) for p in c.glob("c*.json")), default=0)+1
    (c / f"c{n:02d}.json").write_text(json.dumps(d, indent=1))
    print(part, f"c{n:02d}")


def cockpit_shuttle():
    d = load("hull/cockpit_shuttle")
    swap(shapes(d), ["lower_skin", "rear_quarter", "roof_cover"], [
        # roof cover parallel to the roof edges; its joint crosses the shoulders at 90 and ends in the door tracks
        # one box each: the roof and the front flank are rectangles square to the axes (budget 170)
        seam("roof_cover", [span("roof", -.36, .36, .5, 1.3, .34, 1.23, r=.2),
                            # everything behind z 1.03: one line over each shoulder, turning round the front of the roof panel
                            span("aft", -1.3, 1.3, .023, 1.3, -1, 1.03, blend=.05)]),
        seam("flank_cover", [span("flank", .5, 1.4, -.43, .013, 1.59, 2.29, r=.35)], mirror="x")])
    write("hull/cockpit_shuttle", d)


def nose_wedge():
    d = load("hull/nose_wedge")
    on = lambda y, z: ((.686-.738*y-.302*z)/.604, y, z)      # the big flank facet, .604x + .738y + .302z = .686
    # parallel to the roof edge, ridge and collar; the bottom runs level with the grille's top edge (y .04), .1 above it
    panel = [on(y, z) for z, y in ((.14, .29), (.5, .14), (1.32, .14), (1.32, .243), (.53, .62), (.14, .62))]
    belly = [(-.45, -.7, .08), (.45, -.7, .08), (.45, -.7, 1.3), (-.45, -.7, 1.3)]
    swap(shapes(d), ["top_cover", "shoulder_skin", "nose_cap", "belly"], [
        seam("flank_skin", [fol("skin", panel, margin=0, corner=.05, inside=(0, 0, 1), mirror="x")]),
        seam("ridge_joint", [span("fwd", -1.3, 1.3, -1.3, 1.3, 1.64, 3.4)]),
        seam("belly", [fol("belly", belly, margin=.09, corner=.08, inside=(0, 0, 1))])])
    write("hull/nose_wedge", d)


def nose_cone_faired():
    d = load("hull/nose_cone_faired")
    shell = next(s for s in shapes(d) if s["name"] == "shell")["children"]
    ty = lambda z: .52-(z-.8)*.2545
    top = [(-.326, ty(1.1), 1.1), (.326, ty(1.1), 1.1), (.271, ty(1.62), 1.62), (-.271, ty(1.62), 1.62)]
    belly = [(-.34, -.52, .1), (.34, -.52, .1), (.34, -.52, 1.35), (-.34, -.52, 1.35)]
    swap(shell, ["joint", "hatch", "flank_cover", "belly"], [
        seam("joint", [span("fwd", -1.2, 1.2, -1.2, 1.2, 1.62, 3)]),
        seam("hatch", [fol("top", top, margin=[.07, .075, 0, .075], open=[2], corner=.05, inside=(0, 0, 1)),
                       span("past_ring", -1, 1, -1, 1, 1.62, 3, mode="sub")]),
        # one line: from the rear along into the side intake, then up and over both top edges to the bay
        seam("frame_joint", [span("aft", -1.2, 1.2, -.05, 1.2, -1, 1.04, blend=.04)]),
        seam("belly", [fol("belly", belly, margin=.11, corner=.07, inside=(0, 0, 1))])])
    write("hull/nose_cone_faired", d)


def radome():
    d = load("sensors/radome")
    ball = next(s for s in shapes(d) if s["name"] == "ball")["children"]
    cy, r = .98, .72
    def wedge(n, half, y0, y1, corner, c=WHITE, yaw=0, cy=cy, z0=0, **k):
        """Between two latitudes and two meridians (`half` degrees each side of `yaw`)."""
        kids = [span("core", -1, 1, y0-cy, y1-cy, z0, 1.2, c=c)]
        for s in (1, -1):
            a = math.radians(half*s)
            kids.append({"name": f"side{'+' if s > 0 else '-'}", "brush": "cube", "at": [s*math.cos(a), (y0+y1)/2-cy, -s*math.sin(a)],
                         "size": [2, 2, 4], "rotate": [0, half*s, 0], "color": c, "mode": "sub", "blend": corner})
        return {"name": n, "at": [0, cy, 0], "rotate": [0, yaw, 0], "children": kids, **k}
    frame = {"name": "front_frame", "blend": .008, "children": [
        {"name": "skin", "brush": "sphere", "at": [0, cy, 0], "size": [2*(r+.012)]*3, "color": WHITE},
        wedge("cut", 23, cy-.27, cy+.27, .08, yaw=-21, mode="intersect")]}
    swap(ball, ["front_frame", "hatch_line", "joint"], [
        frame,
        seam("hatch_line", [wedge("hatch", 16, cy-.19, cy+.19, .06, DARK, -21)]),
        seam("joint", [span("lower", -1, 1, -1.02, .56, -1, 1)]),
        # rear skin panel: meridians down across the equator joint into the gasket
        seam("rear_skin", [wedge("panel", 34, .2, 1.4, .09, DARK, 180)])])
    # base covers: a segment of the ring itself, level edges round the arc, ends on radii
    base = next(s for s in shapes(d) if s["name"] == "base_casting")["children"]
    next(s for s in base if s["name"] == "covers")["children"] = [wedge("cover", 23, .145, .29, .03, DARK, cy=0, z0=.56)]
    write("sensors/radome", d)


def armour_pod_faceted():
    d = load("panels/armour_pod_faceted")
    face = [(x, y, .46) for x, y in ((-.21, -.23), (.21, -.23), (.34, -.1), (.34, .1), (.21, .23), (-.21, .23), (-.34, .1), (-.34, -.1))]
    swap(shapes(d), ["front_hatch", "top_line"], [
        # face panel parallel to the eight edges; a cover strip runs from it over the top facet to the flange
        seam("front_hatch", [fol("face", face, margin=.048, corner=.03, inside=(0, 0, .2)),
                             span("strap", -.12, .06, .05, 1, -.5, 1, blend=.035)], .016)])
    b = next(s for s in shapes(d, "Metal") if s["name"] == "front_bolts")
    b["at"], b["repeat"]["steps"] = [0, 0, .46], [.43, .2, 0]
    write("panels/armour_pod_faceted", d)


def armour_pod_strapped():
    d = load("panels/armour_pod_strapped")
    slope = [(-.342, .23, .46), (.342, .23, .46), (.342, .42, .27), (-.342, .42, .27)]
    joint = next(s for s in shapes(d) if s["name"] == "end_joint")
    joint["children"] = [c for c in joint["children"] if c["name"] != "step"]      # plain line round the end cap
    swap(shapes(d), ["plate_hatch", "top_hatch"], [
        # one hatch between the straps: parallel to the facet edges, then over the edge onto the top face
        seam("top_hatch", [fol("slope", slope, margin=[.045, .055, 0, .055], open=[2], corner=.04, inside=(0, 0, .2)),
                           span("over_edge", -.287, .287, .37, 1, .09, .3)], .016)])
    write("panels/armour_pod_strapped", d)


if __name__ == "__main__":
    for f in (cockpit_shuttle, nose_wedge, nose_cone_faired, radome, armour_pod_faceted, armour_pod_strapped):
        if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]:
            f()
