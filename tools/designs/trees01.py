"""TREES 01: ten trees after a Gemini sheet (26 Dec 2026). Here is only what is solid: trunk, limbs and branches (and coconuts, snow).
Their twigs with leaves are triangles of the game's own (its tools/veg/veg.py), and stand where the `leafy` sockets say (TAGS.md).
Usage: python tools/designs/trees01.py [name ...]   (writes candidates/c09.json; no name: all)"""
import json, math, pathlib, random, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"tools"), str(ROOT/"tools/designs")]
from sdfkit import box, ball, L
from people import spl, unit, V, SDF
from he01 import R, curve
DIRS = dict(oak="everyday/props/nature/oak_tree", maple="everyday/props/nature/maple_tree", willow="everyday/props/nature/willow_tree", palm="everyday/props/nature/palm_tree",
            spruce="norse/props/plants/tree_spruce_snow", acacia="african/props/plants/tree_acacia_umbrella", pine="everyday/props/nature/pine_tree", birch="everyday/props/nature/dwarf_birch",
            juniper="everyday/props/nature/juniper_tree", blossom="everyday/props/nature/blossom_tree")
NEW = dict(pine=("Pine tree", "Tall Scots pine: a long bare orange trunk, flat clouds of needles on the limbs of the upper half.", [6.5, 11], ["pine", "scots pine", "forest tree"], ["forest"]),
           birch=("Dwarf birch", "Low birch with a pale crooked trunk, bent by the wind, with orange leaves.", [1.8, 4], ["birch", "birch tree", "small tree"], ["mountain"]),
           juniper=("Juniper tree", "Old juniper with a pale twisted trunk, dead bare twigs and a few tufts of needles.", [2.4, 5], ["juniper", "twisted tree", "desert juniper"], ["desert"]),
           blossom=("Blossom tree", "Tree of the floating islands: a winding pale lilac trunk under clouds of lilac blossom.", [3.5, 7], ["magic tree", "lilac tree", "purple tree"], ["garden"]))
UP = V(0, 1, 0)


class Tree:
    def __init__(s, seed, bark, bark2, dark): s.r = random.Random(seed); s.c = (bark, bark2, dark); s.wood = []; s.limbs = []; s.leaves = {}; s.more = []
    def flat(s, a): return V(math.sin(a), 0, math.cos(a))
    def trunk(s, pts, roots=0, r=.15, long=.9):
        s.stem = curve(pts, 24); s.wood.append(spl("trunk", pts, s.c[0]))
        foot, wide = V(*pts[0][:3]), pts[0][3]
        for i in range(roots):
            a = math.tau*i/roots+s.r.uniform(-.25, .25); d, e = s.flat(a), s.flat(a+.3); l = long*s.r.uniform(.8, 1.15)
            s.wood.append(spl(f"root{i}", [(*(foot+d*wide*.45+UP*l*.62), r*.75), (*(foot+d*wide*.85+UP*l*.26), r), (*(foot+e*(wide*.6+l*.5)+UP*.06), r*.7), (*(foot+e*(wide*.6+l)-UP*.03), r*.34)], s.c[i % 2], .10))
    def at(s, h): return min(s.stem, key=lambda q: abs(q[1]-h))
    def limb(s, h, a, out, up, r, sag=.0, wind=0.):
        """From the trunk at height h: so far out and up. It leaves flat and turns upward, or with `sag` the other way."""
        q = s.at(h); d, side = s.flat(a), s.flat(a+math.pi/2); p = [(*q[:3], min(r*1.05, q[3])), (*(q[:3]+d*out*.42+UP*up*(.30+sag)+side*wind), r*.80), (*(q[:3]+d*out*.78+UP*up*(.66+sag)-side*wind*.6), r*.58), (*(q[:3]+d*out+UP*up), r*.36)]
        s.wood.append(spl(f"limb{len(s.limbs)}", p, s.c[len(s.limbs) % 2], .09)); s.limbs.append(curve(p, 9)); return s.limbs[-1]
    def branch(s, to, r=None, low=.45, end=.028):
        """From the limb that lies best for it to there."""
        to = V(*to); best = min((np.linalg.norm(q[:3]-(to-UP*low)), k, j) for k, l in enumerate(s.limbs) for j, q in enumerate(l) if j > 2)
        l = s.limbs[best[1]]; q = l[best[2]]; f = l[min(len(l)-1, best[2]+1)]; a = unit(f[:3]-l[best[2]-1][:3]); long = np.linalg.norm(to-q[:3]); m = q[:3]+a*long*.22+(to-q[:3])*.30
        w = max(min(r or 1, q[3]*.70), end); p = [(*q[:3], w), (*m, max(w*.85, end)), (*((m+to)/2-UP*.05*long), max(w*.62, end)), (*to, end)]; n = sum(x["name"].startswith("branch") for x in s.wood); s.wood.append(spl(f"branch{n}", p, s.c[n % 2], .05)); return curve(p, 9)
    def leaf(s, kind, land, at, d, size): s.leaves.setdefault((kind, land), []).append([round(float(x), 3) for x in (*at, *unit(V(*d)), size)])
    def spread(s, kind, land, line, size, middle, side=2, up=.35):
        """Twigs at the end of a branch and beside it, away from the middle of the crown."""
        end = V(*line[-1][:3]); o = unit(end-V(*middle)); s.leaf(kind, land, line[-1][:3], o+UP*up+unit(end-line[-3][:3])*.5, size)
        for k in range(side):
            q = line[-3-2*(k//2)][:3]; t = unit(np.cross(o, UP) if abs(o[1]) < .95 else V(1, 0, 0)); s.leaf(kind, land, q, t*(1 if k % 2 else -1)+o*.7+UP*(up*.6+s.r.uniform(-.15, .15)), size*s.r.uniform(.8, .95))
    def grooves(s, n, y0, y1, r=.04):
        F = SDF([x for x in s.wood if x["name"].startswith(("trunk", "root"))])
        for i in range(n):
            a = math.tau*i/n+s.r.uniform(-.1, .1); lo, hi = y0+s.r.uniform(0, .2)*(y1-y0), y1-s.r.uniform(0, .3)*(y1-y0); pts = []
            for k in range(5):
                y = lo+(hi-lo)*k/4; q = s.at(y); d = s.flat(a+.12*math.sin(3*k/4+i)); o = V(q[0], y, q[2]); h = F.hits([o+d*3], [-d])[0]
                if len(h): p = h[0]; pts.append((*(p+d*.012), r*(.3, 1, 1.15, .9, .3)[k]))
            if len(pts) > 2: s.wood.append(spl(f"groove{i}", pts, s.c[2], .02, mode="sub"))
    def write(s, n, about, mats, **tags):
        d = ROOT/DIRS[n]; (d/"candidates").mkdir(parents=True, exist_ok=True); material = mats.pop("Wood")
        if n in NEW:
            name, brief, size, aka, setting = NEW[n]
            (d/"type.json").write_text(json.dumps(dict(id=d.name, category="props/nature", culture="everyday", name=name, brief=brief, max_dim_m=size, batch="Trees 01", aka=aka), indent=1), encoding="utf-8")
            t = {"schema": 1, "is": "tree", "aka": aka, "mount": "ground", "setting": setting}
        else: t = {k: v for k, v in json.loads((d/"meta.json").read_text(encoding="utf-8"))["tags"].items() if k != "sockets"}
        t["layers"] = {"Wood": {"material": material}, **{k: {"material": v} for k, v in mats.items()}}
        t["sockets"] = {("leaves" if len(s.leaves) == 1 else f"leaves_{i+1}"): {"leafy": k, "land": l, "places": p} for i, ((k, l), p) in enumerate(s.leaves.items())}
        cut = box("ground", [0, -2, 0], [14, 4, 14], s.c[2], mode="sub")
        layers = [L("Wood", s.wood+[cut], .9)]+[L(k, x+([cut] if k == "Snow" else []), .7) for k, x in s.more]
        (d/"candidates/c09.json").write_text(json.dumps({"about": about, "tags": t, "layers": layers}, default=float), encoding="utf-8"); print(n, len(s.wood), "shapes,", sum(map(len, s.leaves.values())), "twigs")


def sphere(n, middle, radii, low=-.5, turn=0):
    """So many places over a round crown, evenly, down to `low` of its height."""
    for k in range(n): y = 1-(k+.5)/n*(1-low); q = math.sqrt(1-y*y); a = 2.399963*k+turn; yield V(middle[0]+math.sin(a)*q*radii[0], middle[1]+y*radii[1], middle[2]+math.cos(a)*q*radii[0])


def oak():
    t = Tree(11, "#6b5039", "#7a5d44", "#4d3a2a"); t.trunk([(0, -.05, 0, .50), (0, .28, 0, .40), (.03, .8, .01, .335), (0, 1.3, 0, .33), (-.02, 1.75, 0, .36)], 6, .17, 1.05)
    for i, (h, a, o, u, r) in enumerate(((1.45, .9, 1.9, 1.75, .25), (1.4, 2.1, 1.7, 1.9, .24), (1.5, 3.3, 1.9, 1.7, .245), (1.4, 4.5, 1.75, 1.95, .24), (1.5, 5.7, 1.85, 1.75, .25), (1.6, .2, .35, 2.9, .28))): t.limb(h, a, o, u, r, 0, .12)
    M = (0, 3.3, 0)
    for p in sphere(30, (0, 3.45, 0), (2.25, 1.65), -.42): t.spread("oaktwig", "forest", t.branch(p, .11), 1.12, M)
    t.grooves(9, .35, 1.6, .045); t.write("oak", "A stout flared trunk on roots; five limbs fork low and carry a round crown.", dict(Wood="oak"))


def maple():
    t = Tree(5, "#6a5144", "#7a5f50", "#4a382f"); t.trunk([(0, -.05, 0, .30), (.02, .4, 0, .235), (.05, 1.6, .02, .20), (0, 2.9, 0, .185), (.02, 4.6, .02, .14), (0, 6.6, 0, .05)], 5, .11, .7)
    for i in range(9): h = 2.2+.36*i; t.limb(h, 2.4*i, 1.75-.12*i, 1.55-.02*i, .15-.006*i, 0, .1)
    for p in sphere(34, (0, 4.9, 0), (2.0, 2.7), -.72): t.spread("mapletwig", "savanna", t.branch(p, .08, .5, .058), 1.15, (0, 4.3, 0))
    t.leaf("mapletwig", "savanna", (0, 6.5, 0), UP, 1.0); t.grooves(7, .3, 2.0, .025); t.write("maple", "A slim trunk runs up through an egg-shaped crown of autumn leaves.", dict(Wood="wood"))


def willow():
    t = Tree(7, "#5d4a37", "#6d5842", "#43352a"); t.trunk([(0, -.05, 0, .62), (0, .35, 0, .48), (.05, 1.1, 0, .40), (0, 1.9, .03, .40), (0, 2.5, 0, .40)], 7, .20, 1.1)
    for i in range(9): t.limb(2.1+.05*(i % 3), .7*i+.1, 2.7-.5*(i % 2), 3.1+.75*(i % 2), .21, .16, .14)
    t.limb(2.4, 1, .3, 4.0, .24)
    for i, p in enumerate([*sphere(26, (0, 4.6, 0), (3.1, 1.85), .02), *sphere(9, (0, 4.5, 0), (3.25, .2), -.9, 1)]):
        l = t.branch(p, .08, .5, .022); out = unit(V(p[0], 0, p[2])+V(1e-3, 0, 0))
        for k in (-1, -4, -6): t.leaf("curtain", "meadow", l[k][:3], out+t.flat(k*2.1)*.5, (2.0, 1.8, 1.6)[(-k)//2 % 3])
    t.grooves(10, .3, 2.2, .05); t.write("willow", "A stout trunk; limbs arch up and out, and long curtains of leaves hang from them nearly to the ground.", dict(Wood="willow"))


def palm():
    t = Tree(3, "#8a6a48", "#9a7a56", "#5f4831"); P = [(0, -.05, 0, .27), (.03, .3, 0, .20), (.22, 1.5, 0, .155), (.36, 3.0, .02, .14), (.34, 4.4, .03, .135), (.30, 4.95, .03, .16)]
    t.trunk(P, 0); l = curve(P, 40)
    for i in range(3, 37, 2): q, f = l[i], l[i+1]; d = unit(f[:3]-q[:3]); t.wood.append(spl(f"ring{i}", [(*(q[:3]-d*.035), q[3]*1.12), (*(q[:3]+d*.035), q[3]*1.42)], t.c[1], .02))
    top = V(.30, 4.98, .03); t.wood.append(ball("heart", R(top), [.36, .42, .36], "#7f8a45"))
    for i in range(17): a = 2.399963*i; e = -.15+.95*i/16; d = t.flat(a)*math.cos(e)+UP*math.sin(e); t.leaf("frond", "meadow", top+d*.10+UP*.05, d, 1.18-.012*i)
    nuts = [ball(f"nut{i}", R(top+t.flat(2.1*i+.4)*.235+UP*(-.14-.05*(i % 2))), [.21, .24, .21], ("#7a5230", "#8a6238")[i % 2]) for i in range(5)]
    t.more = [("Fruit", nuts)]; t.write("palm", "A slim curved trunk with rings, coconuts under a crown of long arching fronds.", dict(Wood="wood", Fruit="fruit"))


def spruce():
    t = Tree(9, "#5e4636", "#6c5241", "#42322a"); t.trunk([(0, -.05, 0, .26), (0, .35, 0, .19), (.03, 2.2, 0, .145), (0, 4.4, .02, .09), (0, 6.45, 0, .025)], 5, .09, .5)
    for k in range(13):
        y = .95+.44*k; u = k/12; long = 1.95*(1-u)**.85+.30; n = round(9-4.5*u)
        for i in range(n):
            a = math.tau*(i+.5*(k % 2))/n+t.r.uniform(-.12, .12); d = t.flat(a); q = t.at(y); w = .058*(1-.3*u); s_ = long*t.r.uniform(.9, 1.08); f = lambda x: q[:3]+d*x*s_+UP*(.16*x-.38*x*x)*s_*.8
            if k < 10: t.wood.append(spl(f"bough{k}_{i}", [(*f(0), w), (*f(.35), w*.8), (*f(.68), w*.85)], t.c[i % 2], .02))
            t.leaf("bough", "snow", f(.05)+UP*.02, d+UP*(.16-.05*(1-u)), s_)
            if k < 9: b = f(.45); [t.leaf("bough", "snow", b, t.flat(a+x)+UP*.05, s_*.62) for x in (.75, -.75)]
    t.leaf("bough", "snow", (0, 6.05, 0), UP+V(.02, 0, 0), .55); t.leaf("bough", "snow", (0, 6.05, 0), UP+V(0, 0, .3), .42); t.leaf("bough", "snow", (0, 6.05, 0), UP-V(0, 0, .3), .42)
    t.more = [("Snow", [ball("heap", [.05, .0, .02], [1.35, .34, 1.2], "#eef4fb"), ball("heap2", [-.45, .0, .35], [.8, .24, .7], "#e6eef8", blend=.1), ball("heap3", [.5, .0, -.3], [.75, .22, .8], "#eef4fb", blend=.1)])]
    t.write("spruce", "A straight trunk with storey upon storey of drooping boughs, long below and short above, snow at its foot.", dict(Wood="log", Snow="snow"))


def pine():
    t = Tree(4, "#a8623c", "#b87048", "#6f3f2a"); t.trunk([(0, -.05, 0, .32), (.02, .5, 0, .24), (.12, 2.6, 0, .20), (.05, 5.0, .05, .17), (-.05, 7.0, 0, .12), (0, 8.6, 0, .05)], 5, .12, .7)
    for i in range(13):
        u = i/12; a = 2.4*i; o = (2.0-1.05*u)*t.r.uniform(.8, 1.1); l = t.limb(4.4+3.6*u, a, o, .75-.1*u, .13-.035*u, .1, .10); e = l[-1][:3]; s_ = 1.75-.55*u
        t.leaf("pinepad", "forest", e, t.flat(a), s_*1.1); t.leaf("pinepad", "forest", l[5][:3]+t.flat(a+1.6)*.18+UP*.06, t.flat(a+1.6), s_*.8)
        if u < .7: b = e+t.flat(a+1.1)*.55-UP*.05; t.wood.append(spl(f"fork{i}", [(*l[5][:3], .06), (*((l[5][:3]+b)/2-UP*.05), .055), (*b, .05)], t.c[0], .02)); t.leaf("pinepad", "forest", b, t.flat(a+1), s_*.72)
    for d, s_ in ((V(0, 0, 0), 1.3), (V(.3, -.35, .1), 1.05), (V(-.25, -.4, -.2), 1.05)): t.leaf("pinepad", "forest", V(0, 8.45, 0)+d, V(1, 0, .3), s_)
    for i in range(4): a = 1.9*i+.7; q = t.at(2.6+.45*i); t.wood.append(spl(f"snag{i}", [(*q[:3], .06), (*(q[:3]+t.flat(a)*.42+UP*.04), .05)], t.c[1], .02))
    t.grooves(8, .3, 3.6, .028); t.write("pine", "A long bare trunk, orange above; flat clouds of needles on the limbs of the upper half.", dict(Wood="pine"))


def birch():
    t = Tree(6, "#e0d8c8", "#cfc5b2", "#5a4a40"); t.trunk([(0, -.03, 0, .13), (.03, .25, 0, .10), (.20, .7, .04, .085), (.14, 1.15, -.03, .075), (.38, 1.6, .02, .055), (.62, 2.0, .03, .03)], 4, .05, .35)
    for h, a, o, u, r in ((.75, 4.4, .55, .65, .05), (.95, 1.5, .85, .45, .055), (1.1, 3.2, .6, .6, .045), (1.25, .2, .65, .55, .045), (1.45, 1.8, .85, .35, .04), (1.55, 5.2, .5, .5, .035)): t.limb(h, a, o, u, r, .05, .06)
    for p in sphere(15, (.40, 1.55, 0), (.85, .62), -.45): t.spread("birchtwig", "tundra", t.branch(p, .025, .2, .010), .62, (.35, 1.45, 0))
    for i in range(7): q = t.at(.2+.19*i); a = 1.7*i; d = t.flat(a); t.wood.append(ball(f"scar{i}", R(q[:3]+d*q[3]*.93), [.075, .022, .075], t.c[2]))
    t.write("birch", "A pale crooked trunk leaning with the wind; short limbs under a flat crown of small orange leaves.", dict(Wood="wood"))


def acacia():
    t = Tree(8, "#75553c", "#85644a", "#543c2a"); t.trunk([(0, -.05, 0, .30), (0, .3, 0, .22), (.05, .9, 0, .19), (0, 1.35, 0, .20)], 5, .11, .6)
    for i in range(6): t.limb(1.15+.04*(i % 3), math.tau*i/6+.2, 1.75-.55*(i % 2), 2.55+.55*(i % 2), .145, -.04, .1)
    M = V(0, 3.4, 0)
    for k, (n, rad, y, s_) in enumerate(((13, 2.35, 3.75, 1.35), (10, 1.45, 4.25, 1.40), (4, .6, 4.55, 1.35))):
        for i in range(n):
            a = math.tau*(i+.4*k)/n; p = t.flat(a)*rad*t.r.uniform(.9, 1.06)+UP*(y+t.r.uniform(-.08, .08)); l = t.branch(p, .065, .75, .038); t.leaf("acaciapad", "savanna", l[-1][:3], t.flat(a), s_)
            if k < 2: t.leaf("acaciapad", "savanna", l[-4][:3]+UP*.05, t.flat(a+1.4), s_*.8)
    t.grooves(7, .25, 1.2, .03); t.write("acacia", "A short trunk opens into a V of limbs that carry flat storeys of small leaves like an umbrella.", dict(Wood="log"))


def juniper():
    t = Tree(2, "#b39a80", "#c8b196", "#7a6350"); t.trunk([(0, -.05, 0, .36), (.05, .3, .02, .27), (.26, .8, .08, .22), (.10, 1.35, -.10, .20), (-.20, 1.85, .02, .15), (-.10, 2.4, .12, .09), (.12, 2.9, .05, .04)], 6, .13, .75)
    for k in range(5):  # cords that wind up the trunk
        p = []
        for j in range(9): u = j/8; q = t.stem[int(u*17)]; d = t.flat(math.tau*k/5+u*3.2); p.append((*(q[:3]+d*q[3]*.72), q[3]*(.46-.06*u)))
        t.wood.append(spl(f"cord{k}", p, t.c[k % 2], .03))
    for h, a, o, u, r in ((1.0, 1.4, 1.15, .75, .11), (1.35, 4.2, 1.05, .8, .10), (1.6, 2.8, .9, .7, .085), (1.85, 5.6, 1.0, .5, .08), (2.1, .5, .8, .6, .06)):
        l = t.limb(h, a, o, u, r, .12, .16); e = l[-1][:3]; t.leaf("tuft", "tundra", e, t.flat(a), 1.35)
        for x in (.9, -.8): b = e+t.flat(a+x)*.42+UP*t.r.uniform(-.02, .2); t.wood.append(spl(f"fork{h}_{x}", [(*l[5][:3], .04), (*((l[5][:3]+b)/2-UP*.04), .03), (*b, .014)], t.c[0], .02)); t.leaf("tuft", "tundra", b, t.flat(a+x), 1.05)
    t.leaf("tuft", "tundra", t.stem[-1][:3], V(1, 0, 0), 1.25); t.leaf("tuft", "tundra", t.stem[-3][:3], V(0, 0, 1), .95)
    for h, a in ((.95, 3.6), (1.5, .4), (1.9, 4.0), (2.3, 2.0)):  # dead ones
        q = t.at(h)[:3]; d = t.flat(a); m = q+d*.38+UP*.16; t.wood += [spl(f"dead{h}", [(*q, .05), (*m, .032), (*(q+d*.62+UP*.48), .012)], t.c[1], .02), spl(f"dead{h}b", [(*m, .028), (*(m+t.flat(a+.9)*.26+UP*.10), .010)], t.c[1], .01)]
    t.write("juniper", "A pale trunk of twisted cords; a few tufts of needles at the ends of its limbs, and dead bare twigs between them.", dict(Wood="wood"))


def blossom():
    t = Tree(12, "#c9b6d6", "#d9c8e2", "#8f7aa6"); t.trunk([(0, -.05, 0, .36), (.02, .3, 0, .27), (.24, .9, .06, .22), (.08, 1.6, -.10, .20), (-.16, 2.2, .04, .17), (0, 2.9, .06, .12)], 6, .13, .85)
    for k in range(4):
        p = []
        for j in range(9): u = j/8; q = t.stem[int(u*20)]; d = t.flat(math.tau*k/4+u*3.6); p.append((*(q[:3]+d*q[3]*.70), q[3]*(.48-.08*u)))
        t.wood.append(spl(f"cord{k}", p, t.c[k % 2], .03))
    for h, a, o, u, r in ((1.55, 1.3, 1.5, 1.0, .13), (1.75, 3.6, 1.45, 1.05, .125), (2.0, 5.3, 1.35, 1.1, .12), (2.2, .2, 1.1, 1.3, .11), (2.4, 2.5, 1.0, 1.35, .10), (2.6, 4.4, .8, 1.5, .10)): t.limb(h, a, o, u, r, .05, .18)
    for i, p in enumerate(sphere(17, (0, 3.35, 0), (1.75, 1.15), -.35)): l = t.branch(p, .07, .4, .036); t.leaf("blossom", "isles", l[-1][:3], unit(V(p[0], 0, p[2])+V(.01, 0, 0)), 1.45); t.leaf("blossom", "isles", l[-4][:3]+UP*.05, t.flat(i), 1.0)
    t.write("blossom", "A winding trunk of pale cords; its limbs carry round clouds of blossom.", dict(Wood="wood"))


if __name__ == "__main__":
    for n in sys.argv[1:] or DIRS: globals()[n]()
