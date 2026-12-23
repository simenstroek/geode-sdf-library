"""Panel lines that follow the shape they sit on (FORM RULE 17, `_brief/scifi_panel_examples.png`).
A line is the outline of a FACE of the body moved in by a margin, so it is parallel to that face's edges by construction."""
import math

def _dot(a, b): return sum(x*y for x, y in zip(a, b))
def _cross(a, b): return [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]
def _unit(a): l = math.sqrt(_dot(a, a)); return [v/l for v in a]

def inset(q, margins):
    """Convex counter-clockwise polygon; edge i (q[i] to q[i+1]) moved in by margins[i] (negative: out)."""
    e = []
    for i, a in enumerate(q):
        b = q[(i+1) % len(q)]; l = math.hypot(b[0]-a[0], b[1]-a[1]); n = ((b[1]-a[1])/l, (a[0]-b[0])/l)
        e.append((*n, n[0]*a[0]+n[1]*a[1]-margins[i]))
    out = []
    for i in range(len(q)):
        (a, b, c), (d, f, g) = e[i-1], e[i]; det = a*f-b*d
        out.append(((c*f-b*g)/det, (a*g-c*d)/det))
    return out

def follow(name, pts, margin=.1, open=(), corner=.06, cut=(), tabs=(), inside=(0, 0, 0), t=.24, c="#30353c", **k):
    """One child for a `mode: "seam"` group: the panel whose outline follows the face `pts` (convex, planar, 3D points IN ORDER).
    margin: one distance, or one per edge (edge i runs from pts[i] to pts[i+1]).  open: edges where the lines run off the face.
    corner: corner radius (keep it below half the shortest side).  cut: edges whose two corners are 45 degree cuts instead of round.
    tabs: (edge, share 0..1 along it, length, depth) - a small notch parallel to its edge (at most one or two per part).
    inside: any point inside the body, to know which way the face looks."""
    m = list(margin) if hasattr(margin, "__len__") else [margin]*len(pts)
    assert len(m) == len(pts), "one margin per edge"
    for i in open: m[i] = -.06
    o = [sum(p[i] for p in pts)/len(pts) for i in range(3)]
    n = _unit(_cross([pts[1][i]-pts[0][i] for i in range(3)], [pts[2][i]-pts[0][i] for i in range(3)]))
    if _dot(n, [o[i]-inside[i] for i in range(3)]) < 0:       # keep the outline counter-clockwise seen from outside
        n = [-v for v in n]; N = len(pts); pts = [pts[-i % N] for i in range(N)]; m = m[::-1]
        flip = lambda i: N-1-i; tabs = [(flip(a), 1-s, l, d) for a, s, l, d in tabs]; cut = [flip(i) for i in cut]
    u = _unit(_cross([0, 1, 0], n)) if abs(n[1]) < .999 else [1, 0, 0]
    v = _cross(n, u); d = lambda p, a: _dot([p[i]-o[i] for i in range(3)], a)
    for p in pts: assert abs(d(p, n)) < .01, (name, "points are not in one plane", p, round(d(p, n), 3))
    q = inset([(d(p, u), d(p, v)) for p in pts], m)
    for i, a in enumerate(q):
        b, z = q[(i+1) % len(q)], q[(i+2) % len(q)]
        assert (b[0]-a[0])*(z[1]-b[1])-(b[1]-a[1])*(z[0]-b[0]) > 0, (name, "margins too big or face not convex")
    xs, ys = [p[0] for p in q], [p[1] for p in q]
    cen, size = [(min(xs)+max(xs))/2, (min(ys)+max(ys))/2, 0], [max(xs)-min(xs)+.4, max(ys)-min(ys)+.4, t]
    kids = [{"name": "face", "brush": "cube", "at": cen, "size": size, "color": c}]
    R = 2*max(size[:2])
    N = len(q); sharp = {x % N for i in cut for x in (i, i+1)}       # corner x lies between edges x-1 and x
    # each cut shapes the corner with the edge before it; the last one also closes on the first, so those two corners must be alike
    first = next((x for x in range(N) if (x in sharp) == ((x-1) % N in sharp)), 0)
    for i in ((first+x) % N for x in range(N)):
        a, b = q[i], q[(i+1) % N]; l = math.hypot(b[0]-a[0], b[1]-a[1]); nx, ny = (b[1]-a[1])/l, (a[0]-b[0])/l
        kids.append({"name": f"edge{i}", "brush": "cube", "at": [(a[0]+b[0])/2+nx*R, (a[1]+b[1])/2+ny*R, 0], "size": [2*R, 2*R, t+.4], "color": c,
                     "mode": "sub", "blend": corner, **({"chamfer": True} if i in sharp else {}), "rotate": [0, 0, math.degrees(math.atan2(ny, nx))]})
    for j, (i, s, L, D) in enumerate(tabs):
        a, b = q[i], q[(i+1) % len(q)]; l = math.hypot(b[0]-a[0], b[1]-a[1]); nx, ny = (b[1]-a[1])/l, (a[0]-b[0])/l
        kids.append({"name": f"tab{j}", "brush": "cube", "at": [a[0]+(b[0]-a[0])*s, a[1]+(b[1]-a[1])*s, 0], "size": [2*D, L, t+.4], "color": c,
                     "mode": "sub", "blend": D*.5, "chamfer": True, "rotate": [0, 0, math.degrees(math.atan2(ny, nx))]})
    rot = [-math.degrees(math.asin(max(-1, min(1, n[1])))), math.degrees(math.atan2(n[0], n[2])) if abs(n[1]) < .999 else 0, 0]
    return {"name": name, "at": o, "rotate": rot, **k, "children": kids}

if __name__ == "__main__":
    sq = [(0, 0), (2, 0), (2, 1), (0, 1)]
    assert inset(sq, [.1]*4) == [(.1, .1), (1.9, .1), (1.9, .9), (.1, .9)]
    for pts in ([(1, 0, 0), (1, 0, 2), (1, 1, 2), (1, 1, 0)], [(1, 1, 0), (1, 1, 2), (1, 0, 2), (1, 0, 0)]):    # either winding
        g = follow("t", pts, open=[1], tabs=[(0, .25, .2, .03)])
        assert g["rotate"][1] == 90 and len(g["children"]) == 6
    g = follow("t", [(0, 0, 1), (2, 0, 1), (2, 1, 1), (0, 1, 1)], cut=[2])
    e = [k for k in g["children"] if k["name"].startswith("edge")]
    assert [k["name"] for k in e if k.get("chamfer")] == ["edge2", "edge3"] and e[-1]["name"] == "edge0", e
    print("ok")
