"""Repairs of ev2 b03: swordfish and snake_charmer_basket as candidates/c02.json. python tools/designs/ev2_r2.py [id ...]"""
import builtins, sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import ev2_b03 as b3
from ev2_b03 import B, T, F, grp, lathe, patches, meat, eyes, sring, box, cyl, rad, A
from redo10 import poly

# make() of b03 writes c01.json: send it to c02.json instead, the first version stays
b3.open = lambda p, *a, **k: builtins.open(str(p).replace("c01.json", "c02.json"), *a, **k)


def bez(a, c, b, n):
    return [tuple((1-t)**2*a[i]+2*t*(1-t)*c[i]+t*t*b[i] for i in (0, 1)) for t in (j/n for j in range(n+1))]

def sickle(n, lead, trail, tip, th, c, segs=6, x=0):
    """Curved pointed blade in the plane x: lead and trail are (base, control) in (z, y), both curves end at tip. Built of triangles."""
    L_, T_ = bez(lead[0], lead[1], tip, segs), bez(trail[0], trail[1], (tip[0]+.022, tip[1]), segs)
    tris = []
    for i in range(segs):
        tris.append((L_[i], L_[i+1], T_[i]))
        tris.append((L_[i+1], T_[i+1], T_[i]))
    kids = []
    for j, t in enumerate(tris):
        cx, cy = sum(p[0] for p in t)/3, sum(p[1] for p in t)/3
        big = [(p[0]+(p[0]-cx)*.05+math.copysign(.002, p[0]-cx), p[1]+(p[1]-cy)*.05+math.copysign(.002, p[1]-cy)) for p in t]
        w = th*(1-.3*(j/len(tris))**2)
        kids.append(poly(f"t{j}", big, -w/2, w/2, c))
    edge = [(0, q[1], q[0], th*(.36-.18*i/3)) for i, q in enumerate(bez(lead[0], lead[1], tip, 3))]
    return grp(n, [grp("flat", kids, rotate=[0, -90, 0]), T("edge", edge, c)], at=[x, 0, 0])


def swordfish():
    top, mid, sil, fin, dk = "#3f78ad", "#86b4d8", "#eef3f5", "#7688d2", "#4a6488"
    y = .66
    core = [B("body", (0, y, .14), (.28, .44, 1.35), mid), B("chest", (0, y+.01, .38), (.28, .43, .78), mid, .08),
            T("rear", [(0, y, -.18, .125), (0, y, -.60, .070), (0, y, -.98, .034)], mid, .07),
            T("snout", [(0, y+.01, .60, .145), (0, y+.025, .84, .082), (0, y+.035, 1.04, .040)], mid, .07)]
    bill = [T("sword", [(0, y+.040, .98, .046), (0, y+.045, 1.45, .024), (0, y+.047, 1.98, .010)], dk, .02),
            T("jaw", [(0, y-.070, .64, .058), (0, y-.065, .88, .028), (0, y-.040, 1.12, .010)], sil, .015)]
    back = patches("back", core, [B("u", (0, y+.29, .0), (.8, .46, 2.4), top)], top, .004)
    belly = patches("belly", core, [B("d", (0, y-.22, .22), (.8, .36, 1.75), sil), B("cheek", (0, y-.06, .66), (.6, .22, .42), sil)], sil, .007)
    fins = [sickle("dorsal", ((.50, y+.15), (.42, y+.58)), ((.10, y+.18), (.20, y+.40)), (.08, y+.70), .046, fin),
            sickle("dorsal_long", ((.18, y+.17), (.10, y+.26)), ((-.34, y+.12), (-.10, y+.19)), (-.36, y+.17), .040, fin, 3),
            sickle("tail_up", ((-.88, y+.035), (-1.14, y+.20)), ((-1.05, y-.01), (-1.15, y+.22)), (-1.40, y+.60), .052, fin),
            sickle("tail_dn", ((-.88, y-.035), (-1.14, y-.20)), ((-1.05, y+.01), (-1.15, y-.22)), (-1.38, y-.56), .052, fin),
            sickle("dorsal2", ((-.62, y+.055), (-.70, y+.14)), ((-.76, y+.035), (-.74, y+.07)), (-.82, y+.14), .036, fin, 3),
            sickle("anal", ((-.14, y-.17), (-.24, y-.34)), ((-.36, y-.13), (-.34, y-.24)), (-.48, y-.40), .042, fin, 4),
            sickle("anal2", ((-.62, y-.055), (-.70, y-.14)), ((-.76, y-.035), (-.74, y-.07)), (-.82, y-.14), .036, fin, 3),
            grp("pecs", [grp("pec", [sickle("p", ((.46, 0), (.26, -.20)), ((.30, .02), (.20, -.15)), (-.02, -.46), .040, fin)],
                             at=[.115, y-.12, 0], rotate=[0, 0, 32])], mirror="x"),
            grp("pelvics", [grp("pv", [sickle("v", ((.30, 0), (.20, -.10)), ((.22, .01), (.18, -.08)), (.02, -.24), .030, fin, 4)],
                                at=[.04, y-.19, 0], rotate=[0, 0, 14])], mirror="x"),
            B("keel", (0, y, -.90), (.12, .034, .22), top, .02)]
    head = [B("gill", (.128, y-.015, .46), (.045, .27, .085), "#7896ad", .0, mirror="x"), B("gill_in", (.122, y-.015, .49), (.048, .26, .085), sil, .0, mirror="x")]
    E = eyes(core, (0, y+.045, .70), 72, 6, .044, "#e6dfb4", "#14100c")
    b3.make("swordfish", [("Fish", "fish", meat(core, .025), .6), ("Skin", "skin", [grp("coat", [*core, back, belly, *fins, *bill, *head])], .35), ("Eyes", "obsidian", E, .12)],
            ["sailfish", "marlin", "billfish", "broadbill"], "Swordfish: slim deep-blue back and silver belly, long flat sword over a short lower jaw, tall sickle back fin, slim pointed pectorals and a wide thin crescent tail.",
            head=((0, y+.135, .72), .19), hollow=("Skin",), setting=("harbour",), ground=True)


def snake_charmer_basket():
    got = {}
    real = b3.make
    b3.make = lambda t, layers, aka, about, **k: got.update(t=t, layers=layers, aka=aka, about=about, k=k)
    b3.snake_charmer_basket()
    b3.make = real
    wk, wkl, wkd, braid = "#c99a58", "#dcb473", "#8f6532", "#b5864a"
    ys = [0, .02, .05, .09, .13, .17, .20, .222]
    rs = [.150, .183, .213, .232, .231, .214, .194, .186]
    def r_at(y):
        for (y0, r0), (y1, r1) in zip(zip(ys, rs), zip(ys[1:], rs[1:])):
            if y0 <= y <= y1: return r0+(r1-r0)*(y-y0)/(y1-y0)
        return rs[-1]
    body = [lathe("wall", [0, 0, 0], [[r, y] for y, r in zip(ys, rs)], wkd),
            lathe("hollow", [0, 0, 0], [[.10, .025], [.170, .05], [.197, .12], [.180, .19], [.163, .25]], wkd, mode="sub")]
    for i, y in enumerate((.030, .056, .082, .108, .134, .160, .186)):
        ro = r_at(y)+.007
        body.append(sring(f"rope{i}", y-.0125, y+.0125, ro, ro-.035, wk if i % 2 else wkl, round=.8))
    body += [sring("foot", 0, .022, .172, .12, wkd, round=.5),
             grp("rim", [sring("rimring", .203, .243, .206, .160, braid, round=.8),
                         grp("twist", [box("cut", [0, 0, 0], [.07, .060, .006], wkd, rotate=[40, 0, 0])], at=[0, .223, 0], repeat=rad(34, .195), mode="seam", blend=.007)])]
    disc = [lathe("disc", [0, 0, 0], [[.168, -.016], [.180, -.004], [.170, .006], [.10, .014], [0, .018]], wkd),
            sring("c0", .000, .020, .160, .122, wk, round=.6), sring("c1", .004, .025, .116, .080, wkl, round=.6), sring("c2", .008, .029, .074, .038, wk, round=.6),
            cyl("boss", [0, .022, 0], .032, .022, wkl, round=.8),
            sring("edge", -.020, .016, .194, .160, braid, round=.8)]
    lid = [grp("lid", disc, at=[.240, .190, .03], rotate=[0, 0, -68])]
    layers = [("Wicker", "wicker", body, .85), ("Wicker_lid", "wicker", lid, .85)] + [l for l in got["layers"] if not l[0].startswith("Wicker")]
    b3.make(got["t"], layers, got["aka"], got["about"].replace("Round wicker basket with a braided rim", "Round-bellied basket of calm rope rings with a braided rim"), **got["k"])


if __name__ == "__main__":
    for f in (swordfish, snake_charmer_basket):
        if len(sys.argv) == 1 or f.__name__ in sys.argv[1:]: f()
