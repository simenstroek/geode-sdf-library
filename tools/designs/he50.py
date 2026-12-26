"""HE50 Indian statues and seats: brass elephant, Nandi, Ganesha, Nataraja; Buddha, temple dancer, lion throne, howdah.
Usage: python tools/designs/he50.py [type ...]   (writes candidates/c01.json)"""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from he01 import spl, R, frame, curve, rot, euler
from beasts import Hide, lay, groove, front, side, back, over, look, unit, shade, tone
from he44 import elephant, elephant_head, rings_on, ear, beads, DOWN, CARVED, tags, bx, turned, sq, sin, cos, count
from he41 import clean
from sh29 import BUFF, BUFF_D, BUFF_L, BUFF_J
X, XZ = dict(mirror="x"), dict(mirror="xz")
V = lambda *a: np.array(a, float)
r4 = lambda v: round(float(v), 4)
BRS = dict(C="#a5803a", G="#5a4019", D="#8a6829", E="#c6a052")

def heads(at, size, **k): return {"head": {"takes": "head", "at": R(at), "size": r4(size), **k}}

# ================================================================ brass elephant with a saddle cloth
def statue_elephant():
    P = BRS; C, G, D, E = P["C"], P["G"], P["D"], P["E"]; f = .222
    body = elephant(P, DOWN, head_at=(0, .93, .52), head_rot=(4, 0, 0), hs=.66, stride=.13, cloth=False, collar=False, ear_a=52, rings=16, tusk=.95)
    base = body[:5]; F = Hide([b for b in body if b["name"] not in ("Head",) and b.get("mode") != "sub"][:10])
    g = .050; big = [{**b, "size": R(V(*b["size"])+g)} for b in base[:3]]+[{**base[3], "points": [[*q[:3], round(q[3]+g/2, 4)] for q in base[3]["points"]]}]
    H = Hide(big); z0, z1, y0 = -.50, .10, .44; zm = (z0+z1)/2
    def rv(z, u):       # u 0: along the back, 90: level with the middle of the side, more: cm below that
        if u <= 90: return V(3*sin(u), .62+3*cos(u), z), V(-sin(u), -cos(u), 0)
        return V(3, .62-(u-90)*.01, z), V(-1, 0, 0)
    low = 90+(.62-y0)*100
    def frame_(n, d, r, off, c):      # a line that runs parallel to the hem, d inside it
        us = (0, 25, 50, 72, 90, low-d*100-2); pts = [(z0+d, u) for u in us]+[(zm, low-d*100)]+[(z1-d, u) for u in us[::-1]]
        return lay(n, H, rv, pts, r, off, c, **X)
    cl = [grp("Cloth", big+[bx("cut", -1, 1, y0, 2, z0, z1, D, 0, mode="intersect")])]
    cl += [frame_("hem", .012, .017, .008, E), frame_("line1", .062, .0095, .005, E), frame_("line2", .112, .013, .006, C), frame_("line3", .150, .008, .005, E)]
    # beads between the hem and the first line; a round of petals between the second and third
    rows = [(z, low-3.6) for z in np.linspace(z0+.037, z1-.037, 11)]+[(z, u) for z in (z0+.037, z1-.037) for u in (8, 19, 30, 41, 52, 63, 74, 85, 94, 101)]
    Pp, Nn = H.hits([rv(*q) for q in rows]); cl += [ball(f"bead{i}", R(p+n*.002), [.034]*3, E, **X) for i, (p, n) in enumerate(zip(Pp, Nn))]
    # the field: a drop in a ring of petals, a sickle below it, sprays of leaves
    (p,), (nn,) = H.hits([rv(zm, 62)]); fr = frame(nn, (0, 1, 0))
    leaf = lambda n, x, y, l, w, a, c=E, z=.004: ball(n, R([x, y, z]), R([w, l, .030]), c, rotate=[0, 0, a])
    med = [ball("disc", [0, 0, -.004], [.17, .20, .026], C), ball("drop", [0, -.012, .012], [.080, .100, .036], E), spl("tip", [(0, .02, .012, .026), (0, .058, .010, .017), (.010, .084, .006, .010)], E, .01), spl("sickle", [(sg*x, y, z, r) for sg, x, y, z, r in ((-1, .105, .015, .002, .010), (-1, .085, -.065, .004, .016), (1, 0, -.115, .006, .022), (1, .085, -.065, .004, .016), (1, .105, .015, .002, .010))], C, 0),
           *[leaf(f"ray{i}", .112*sin(a), .125*cos(a), .056, .034, -a) for i, a in enumerate(range(-75, 76, 25))]]
    cl.append(grp("Medallion", med, at=R(p+nn*.004), rotate=fr, **X))
    (p,), (nn,) = H.hits([rv(zm, low-23)]); sp = [ball("heart", [0, .004, .006], [.040, .040, .026], E)]+[leaf(f"l{i}", sg*l*.55*sin(a), l*.55*cos(a)+dy, l, .034, -sg*a) for i, (sg, a, l, dy) in enumerate([(s, a, l, dy) for s in (1, -1) for a, l, dy in ((88, .115, .0), (124, .085, -.005), (52, .075, .005))])]
    cl.append(grp("Spray", sp, at=R(p), rotate=frame(nn, (0, 1, 0)), **X))
    for i, (z, u, a) in enumerate(((z0+.205, 86, 35), (z1-.205, 86, -35), (z0+.205, 36, 145), (z1-.205, 36, -145))):
        (p,), (nn,) = H.hits([rv(z, u)]); cl.append(grp(f"Corner{i}", [leaf("a", 0, .01, .085, .036, 0), leaf("b", .030, -.012, .060, .030, -48), leaf("c", -.030, -.012, .060, .030, 48)], at=R(p), rotate=frame(nn, (0, 1, 0)), **X))
    # crupper strap to the tail, breast cord with drops
    out = [lay("crupper", F, side(1), [(z0+.01, .775), (-.575, .765), (-.640, .775)], .014, .004, E, **X)]
    vf = lambda a, y: (V(3*sin(a), y, .15+3*cos(a)), V(-sin(a), 0, -cos(a))); q = [(0, .515), (28, .55), (52, .64), (74, .76), (84, .88)]
    out += [lay("collar", F, vf, q, .019, .008, D, **X), lay("collar2", F, vf, [(a, y+.040) for a, y in q], .014, .006, E, **X)]
    Pp, Nn = F.hits([vf(a, np.interp(a, [t[0] for t in q], [t[1] for t in q])-.038) for a in (0, 13, 26, 39, 52, 64)]); out += [ball(f"drop{i}", R(p+n*.010), [.036, .056, .036], E, **(X if i else {})) for i, (p, n) in enumerate(zip(Pp, Nn))]
    sh = [grp("Elephant", body+cl+out, at=[0, 0, -.028], size=f)]
    about = ("Cast brass elephant, walking, looks along +z, stands on its own feet. Mass: barrel, shoulders and rump blended with pillar legs that stride in pairs, a big domed head with a ringed trunk that curls in at its tip. Cloth: the body a little larger, clipped to a rectangle, with a corded hem, three inner border lines, a row of beads, and on each side a drop medallion with a sickle and leaf sprays. Cut: trunk rings, eye folds, ear veins, flank creases. Added: tusks with a ring, cap with a point and curls, breast cords with drops, crupper, anklets, toenails, tufted tail. Cloth and head mirrored in x, the legs not.")
    return about, tags("statue", ["elephant statue", "brass elephant", "elephant figurine", "elephant ornament"], "surface", {"Metal": {"material": "brass"}}, setting=["home", "temple", "palace"], depicts="elephant", sockets=heads((0, .25, .11), .06)), [L("Metal", sh, .38, .85)]

# ================================================================ writing
IP = "indian/props/"
TYPES = {"statue_elephant": "statues", "nandi": "statues", "statue_ganesha": "religious", "statue_nataraja": "religious", "statue_buddha_indian": "religious", "statue_apsara": "statues", "throne_lion_indian": "furniture", "howdah": "vehicles"}
def main(args):
    for t in args or TYPES:
        about, tg, layers = globals()[t](); d = ROOT/IP/TYPES[t]/t/"candidates"; d.mkdir(exist_ok=True)
        json.dump(clean({"about": about, "tags": tg, "layers": layers}), open(d/"c01.json", "w"), indent=1); print(t, sum(count(x) for l in layers for x in l["shapes"]), end="; ")
    print()
if __name__ == "__main__": main(sys.argv[1:])
