"""HE52 Indian buildings: fort gate, gate with kiosks, garden palace, haveli, stepwell corner, ghat pavilion, temple chariot.
Usage: python tools/designs/he52.py [type ...]   (writes the candidate number in NUM)

New here: masonry() a block wall whose joints are repeated seams (cheap at any size), niche(), merlons(), spikes()."""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from sh29 import (RED, RED_D, RED_L, RED_J, BUFF, BUFF_D, BUFF_L, BUFF_J, MAR, MAR_L, TEAK, TEAK_D, TEAK_L, BRASS, CARVED, M, tags, walls, bx, disc, turned, sq, octa, sin, cos, count, R, r4, pointed, cusped, ringz)
from sh32 import spl, polar, bud, dome, lotus_cap, post_col
from he41 import clean
X, Z, XZ = dict(mirror="x"), dict(mirror="z"), dict(mirror="xz")
RT = [RED, "#a15246", "#b05e50"]                     # block tones of wall_fort_red
DARK = "#3a211d"

def turnrep(n, at, d, h, c, nx, ny, px, py, rd=0, **k):
    """Round pins along z, base at `at`, standing in a grid of nx x ny: one shape."""
    return {"name": n, "brush": "cylinder", "at": R(at), "size": R([d, h, d]), "color": c, "round": rd, "blend": 0, "rotate": [90, 0, 0], "repeat": {"linear": [nx, 1, ny], "steps": R([px, 0, py])}, **k}
def spikes(n, at, w, h, c, nx, ny, px, py):
    """Four sided forged spikes along z in a grid, middle of their length at `at`: one shape."""
    return {"name": n, "brush": "cube", "at": R(at), "size": R([w, h, w]), "cone": .93, "color": c, "blend": 0, "round": 0, "rotate": [90, 0, 0], "repeat": {"linear": [nx, 1, ny], "steps": R([px, 0, py])}}
def masonry(n, x0, x1, y0, h, m, z0, z1, ln, tones, joint, seed=1, odd=9, g=.020, solid=(), sides=True, top=0):
    """Block wall from y0, m courses of height h, blocks ln long: one solid, joints as repeated seams, `odd` blocks a hair proud in other tones on front and back.
    solid: shapes (cuts) that act on the wall after its joints."""
    rn = random.Random(seed); w = x1-x0; xm, zm, y1 = (x0+x1)/2, (z0+z1)/2, y0+m*h; k = max(1, round(w/ln)); ln = w/k
    out = [bx("body", x0, x1, y0, y1, z0, z1, tones[0])]
    used = set()
    for i in range(odd*2):
        r, q = rn.randrange(min(m, top or m)), rn.randrange(k); off = 0 if r % 2 == 0 else -.5
        a, b = max(x0, x0+(q+off)*ln), min(x1, x0+(q+off+1)*ln); f = i % 2
        if (r, q, f) in used: continue
        used.add((r, q, f)); out.append(bx(f"tone{i}", a, b, y0+r*h, y0+(r+1)*h, (z1-.1) if f else z0-.006, (z1+.006) if f else z0+.1, tones[1+i//2 % (len(tones)-1)]))
    sm = dict(mode="seam", blend=g)
    if m > 1: out.append(box("beds", R([xm, y0+m*h/2, zm]), R([w+1, .006, z1-z0+1]), joint, repeat=lin(1, m-1, 1, 0, h, 0), **sm))
    e, o = (m+1)//2, m//2
    if k > 1: out.append(box("heads_a", R([xm, y0+h/2+(e-1)*h, zm]), R([.006, h, z1-z0+1]), joint, repeat=lin(k-1, e, 1, ln, 2*h, 0), **sm))
    if o: out.append(box("heads_b", R([xm, y0+h*1.5+(o-1)*h, zm]), R([.006, h, z1-z0+1]), joint, repeat=lin(k, o, 1, ln, 2*h, 0), **sm))
    d = z1-z0; kd = round(d/ln)
    if sides and kd > 1:
        out.append(box("side_a", R([xm, y0+h/2+(e-1)*h, zm]), R([w+1, h, .006]), joint, repeat=lin(1, e, kd-1, 0, 2*h, d/kd), **sm))
        if o: out.append(box("side_b", R([xm, y0+h*1.5+(o-1)*h, zm]), R([w+1, h, .006]), joint, repeat=lin(1, o, kd, 0, 2*h, d/kd), **sm))
    return grp(n, out+list(solid))
def merlon(w, h, d, c, cd, cj):
    """Leaf shaped merlon on the origin, a sunk pointed panel on both faces and a slot."""
    a = w/2; y0 = h*.45
    return [pointed("leaf", a, y0, r4(h*.55), -.05, d, c), pointed("sink", a*.56, y0, h*.34, h*.18, .07, cd, z=d/2, mode="sub"), pointed("sink_b", a*.56, y0, h*.34, h*.18, .07, cd, z=-d/2, mode="sub"), bx("slot", -.03, .03, h*.28, h*.55, -d, d, cj, mode="sub")]
def row(n, shapes, k, p, at, turn=0, **q): return grp(n, [grp("one", shapes, repeat=lin(k, 1, 1, r4(p), 0, 0))], at=R(at), rotate=[0, turn, 0], **q)
def seg(n, parts, at=(0, 0, 0), turn=0, **k): return grp(n, parts, at=R(at), rotate=[0, turn, 0], **k)
def niche(n, w, h, c, cl, cd, ch, cut=.20):
    """Framed panel facing +z on the origin plane: raised frame, sunk field, a cusped niche in it. Returns (cuts, adds); w, h outer sizes, y from 0."""
    f = .075; a = w/2-f-.10
    cuts = [bx("field", -w/2+f, w/2-f, f, h-f, -.05, .5, cd), cusped("hole", a, h*.56, a*1.15, f+.10, 2, cut*2, ch, z=-.05)]
    adds = [grp("frame", [bx("o", -w/2, w/2, 0, h, -.1, .045, cl), bx("i", -w/2+f, w/2-f, f, h-f, -1, 1, cl, mode="sub")])]
    return [grp(n, cuts)], [grp(n+"_f", adds)]

# ================================================================ PART 1
def gate_fort():
    C, D, E, J = RED, RED_D, RED_L, RED_J
    H, F, B = 4.5, 2.0, -2.0                          # tower half width, front, back
    ya, h = .6, .46; yt = ya+17*h                     # 8.42: roof level; courses run on from the fort wall
    a, sp, rise = 2.05, 3.95, 2.45                    # gateway
    a2 = a+.42
    # ---- wings: the fort wall's own profile
    wing = [masonry("w", 4.25, 6.5, .6, h, 8, -.5, .5, .75, RT, J, 5, 6, sides=False),
            bx("s0", 4.25, 6.5, 0, .22, -.64, .66, D), bx("s1", 4.25, 6.5, .22, .42, -.57, .59, C), bx("s2", 4.25, 6.5, .42, .62, -.52, .54, D), bx("up", 4.25, 6.5, 4.28, 5.0, -.5, .5, C),
            bx("b0", 4.25, 6.5, 4.24, 4.34, -.55, .55, E), bx("b1", 4.25, 6.5, 4.96, 5.06, -.55, .58, E), bx("par", 4.25, 6.5, 5.0, 5.32, .14, .5, C), bx("curb", 4.25, 6.5, 5.0, 5.2, -.5, -.36, D),
            grp("slits", [box("s", [5.5, 4.65, .5], [.056, .4, .6], DARK, repeat=lin(5, 1, 1, .375, 0, 0))], mode="sub"),
            row("mer", merlon(.42, .72, .36, C, D, J), 4, .5, [5.5, 5.28, .32])]
    sh = [grp("Wings", wing, mirror="x")]
    # ---- tower: one block; cuts go through the masonry
    zf = F-.22                                        # sunk field round the arch
    cuts = [bx("field", -2.95, 2.95, -1, 7.04, zf, F+1, C), pointed("order1", a2, sp+.05, rise+.50, -1, .70, C, z=zf-.02), pointed("order2", a, sp, rise, -1, 2.0, C, z=.95+.6),
            bx("chamber", -2.45, 2.45, -1, 6.72, -1.45, .95, D), pointed("back_arch", 2.2, sp, rise+.1, -1, 1.2, C, z=-1.8), pointed("back_order", 2.55, sp+.05, rise+.45, -1, .4, C, z=B)]
    trim = []
    xn = 3.80
    for i, (y, nh) in enumerate(((1.62, 1.75), (3.90, 1.10), (5.45, 1.10))):
        c_, a_ = niche(f"n{i}", .95, nh, C, E, D, DARK); cuts.append(grp(f"nc{i}", c_, at=R([xn, y, F]), mirror=None)); trim.append(grp(f"nf{i}", a_, at=R([xn, y, F])))
    cuts = [q if not q["name"].startswith("nc") else grp("m"+q["name"], [q], mirror="x") for q in cuts]
    top = grp("panels", [box("p", [0, 7.73, 0], [.52, .50, 2*F-.12], D, mode="add")], mode="sub")
    # row of small sunk panels under the cornice, front and back; sides
    cuts += [grp("pan", [box("p", [0, 7.71, F], [.50, .46, .14], D, repeat=lin(9, 1, 1, .95, 0, 0)), box("q", [0, 7.71, B], [.50, .46, .14], D, repeat=lin(9, 1, 1, .95, 0, 0))]),
             grp("pan_s", [box("p", [H, 7.71, 0], [.14, .46, .50], D, repeat=lin(1, 1, 4, 0, 0, .95))], mirror="x"),
             grp("walk_door", [grp("t", [pointed("d", .48, 6.35, .62, 5.06, .7, DARK)], at=[H, 0, 0], rotate=[0, 90, 0])], mirror="x")]
    sh.append(grp("Tower", [masonry("walls", -H, H, ya, h, 17, B, F, .75, RT, J, 3, 22, top=14), bx("foot", -H, H, 0, ya+.01, B, F, D), grp("Cuts", cuts, mode="sub")]))
    sh.append(grp("Niches", trim, mirror="x"))
    # rims
    sh += [grp("rim1", [pointed("o", a2+.13, sp+.05, rise+.66, 0, .16, E, z=zf), pointed("i", a2, sp+.05, rise+.50, -1, 1, E, z=zf, mode="sub")]),
           grp("rim2", [pointed("o", a+.10, sp, rise+.12, 0, .12, E, z=1.45), pointed("i", a, sp, rise, -1, 1, E, z=1.45, mode="sub")]),
           grp("rimb", [pointed("o", 2.68, sp+.05, rise+.61, 0, .12, E, z=B), pointed("i", 2.55, sp+.05, rise+.45, -1, 1, E, z=B, mode="sub")]),
           grp("frame", [bx("o", -3.13, 3.13, 0, 7.2, F-.1, F+.09, E), bx("i", -2.93, 2.93, -1, 7.02, F-1, F+1, E, mode="sub")]),
           grp("frame_groove", [bx("o", -3.06, 3.06, -1, 7.13, F+.07, F+.2, J), bx("i", -3.00, 3.00, -2, 7.07, F-1, F+1, J, mode="sub")], mode="sub")]
    ros = [disc("d", 0, 0, .30, -.02, .07, D), disc("r", 0, 0, .30, .05, .10, E), disc("ri", 0, 0, .24, .06, .3, D, mode="sub"), ball("p", [0, 0, .07], [.10, .17, .08], E, repeat=rad(8, .13, "z")), disc("eye", 0, 0, .06, 0, .13, C, round=.4)]
    sh.append(grp("roses", [grp("r", ros, at=R([2.18, 6.28, zf]))], mirror="x"))
    # base blocks beside the gate, plinth all round
    def plinth(x0, x1, z0, z1): return [bx("p0", x0-.18, x1+.18, 0, .24, z0-.18, z1+.18, D), bx("p1", x0-.12, x1+.12, .24, .80, z0-.12, z1+.12, C), bx("p2", x0-.17, x1+.17, .80, .90, z0-.17, z1+.17, E), bx("p3", x0-.07, x1+.07, .90, 1.0, z0-.07, z1+.07, D)]
    sh.append(grp("bases", [grp("b", plinth(3.30, H, B, F)+[bx("sunk", 3.42, 4.38, .36, .68, F+.09, F+1, D, mode="sub"), bx("sunkb", 3.42, 4.38, .36, .68, B-1, B-.09, D, mode="sub"), bx("in", 2, 3.12, -1, 2, -3, 3, D, mode="sub"), bx("thru", 4.6, 5, .1, 2, -.5, .5, D, mode="intersect") if False else bx("n", 9, 9.1, 0, 1, 0, 1, D, mode="sub")])], mirror="x"))
    # bands
    def band(n, y0, y1, g, c): return bx(n, -H-g, H+g, y0, y1, B-g, F+g, c)
    sh += [grp("Bands", [band("s0", 7.20, 7.30, .07, E), band("s1", 7.30, 7.36, .03, D), band("c0", 8.10, 8.20, .06, E), band("c1", 8.20, 8.34, .15, C), band("c2", 8.34, yt+.04, .22, E)]),
           grp("dentils", [box("f", [0, 8.14, F+.08], [.12, .12, .12], D, repeat=lin(31, 1, 1, .30, 0, 0)), box("k", [0, 8.14, B-.08], [.12, .12, .12], D, repeat=lin(31, 1, 1, .30, 0, 0))]),
           grp("dentils_s", [box("s", [H+.08, 8.14, 0], [.12, .12, .12], D, repeat=lin(1, 1, 13, 0, 0, .30))], mirror="x")]
    # parapet, merlons, corner turrets
    t = .42; py = yt+.36
    sh += [grp("Parapet", [bx("o", -H, H, yt, py, B, F, C), bx("i", -H+t, H-t, yt+.03, py+1, B+t, F-t, D, mode="sub")]),
           grp("mer", [row("f", merlon(.84, 1.30, .38, C, D, J), 4, .97, [1.94, py, F-.21]), seg("s1", merlon(.84, 1.30, .38, C, D, J), [H-.21, py, .97], 90), seg("s0", merlon(.84, 1.30, .38, C, D, J), [H-.21, py, 0], 90)], mirror="xz")]
    tur = [sq("p", yt, py+1.02, .33, C, 0), sq("p1", py+.02, py+.10, .37, E, 0), sq("p2", py+1.0, py+1.10, .40, E, 0), sq("p3", py+1.10, py+1.16, .35, D, 0),
           turned("d", [(0, py+1.15), (.27, py+1.151), (.335, py+1.24), (.345, py+1.34), (.30, py+1.46), (.20, py+1.57), (.09, py+1.64), (.055, py+1.70), (.085, py+1.75), (.07, py+1.80), (0, py+1.88)], E)]
    zc = (F+B)/2
    sh.append(grp("Turrets", [grp("t", tur, at=R([H-.23, 0, F-.23]))], mirror="xz"))
    # ---- door leaves, closing against the back of the arch
    def leaf(s):
        c, cl, cd = TEAK, TEAK_L, TEAK_D; x0, x1 = sorted((s*.006, s*2.22)); xm = s*1.02; rows = 9
        clip = lambda col: pointed("clip", a-.03, sp, rise-.03, -.1, 1, col, z=1.0, mode="intersect")
        w = [bx("board", x0, x1, .03, 6.62, .78, .955, c), grp("grid", [bx("o", *sorted((s*.02, s*2.1)), .06, 6.6, .94, 1.04, cl),
                  grp("p", [box("c", R([xm, 3.36, 1.04]), [.80, .56, .12], cd, repeat=lin(2, 9, 1, .98, .72, 0))], mode="sub"), clip(cl)]),
             grp("fields", [box("f", R([xm, 3.36, .97]), [.60, .36, .07], c, repeat=lin(2, 9, 1, .98, .72, 0)), clip(c)]),
             grp("backs", [box("b", R([s*1.12, 3.2, .75]), [2.1, .22, .10], cd, repeat=lin(1, 4, 1, 0, 1.7, 0))])]
        if s > 0: w.append(grp("lip", [bx("l", -.07, .07, .06, 6.6, 1.0, 1.075, cl), clip(cl)]))
        m = [grp("iron", [spikes("spike", [xm, 3.36, 1.20], .15, .40, "#4a4d51", 2, 9, .98, .72), turnrep("rose", [xm, 3.36, 1.01], .24, .045, "#5d6165", 2, 9, .98, .72, .2), turnrep("stud", [xm, 3.36, 1.045], .085, .05, "#5d6165", 5, 8, .49, .72, .5), clip("#4a4d51")]),
             grp("ring", [cyl("o", [0, 0, 0], .15, .04, "#5d6165", axis="z", round=.4), cyl("i", [0, 0, 0], .10, .2, "#5d6165", axis="z", mode="sub"), ball("k", [0, .13, 0], [.09, .09, .09], "#4a4d51")], at=R([s*.27, 1.56, 1.065])),
             grp("hinges", [bx("h", *sorted((s*2.20, s*2.27)), -.12, .12, .78, .93, "#4a4d51")], at=[0, 3.3, 0], repeat=lin(1, 3, 1, 0, 2.6, 0))]
        return w, m
    wl, ml = leaf(-1); wr, mr = leaf(1)
    # floor sill
    sh.append(bx("sill", -2.5, 2.5, 0, .035, -1.5, 1.75, D))
    about = ("Mass: a square gate tower 9 m wide, 4 m deep and 10.9 m high in red sandstone, standing across the 6 m fort wall, with a 2 m stub of that wall on each side (same three plinth steps, courses, slits, walk at 5 m and merlons), so 13 m from end to end. Cut: a sunk front field, two pointed arches one inside the other, a square door chamber, a pointed arch at the back, framed niches, a row of sunk panels, a door from each wall walk. Repeats: joints as seams, panels, dentils, merlons on all four sides. Added: raised frame, roundels, moulded bases, cornice, corner turrets with small domes. Two teak leaves close against the back of the arch and swing inwards into the chamber, with iron spikes against elephants. Wall sockets at x +-6.5.")
    LW = {f"Wood_door_{n}": M("teak") for n in "lr"}; LM = {f"Metal_door_{n}": M("iron") for n in "lr"}
    parts = {f"door_{n}": {"layers": [f"Wood_door_{n}", f"Metal_door_{n}"], "joint": "hinge", "pivot": R([s*2.22, 0, .86]), "axis": [0, 1, 0]} for s, n in ((-1, "l"), (1, "r"))}
    return about, tags("gate", ["fort gate", "castle gate", "gatehouse", "spiked door gate", "red fort gate", "city gate"], "ground", {"Stone": M("sandstone", finish=["carved"], hollow=True), **LW, **LM}, setting=["fortress", "palace"], sockets=walls(6.5), parts=parts), \
        [L("Stone", sh, .85), L("Wood_door_l", wl, .65), L("Metal_door_l", ml, .5, 1), L("Wood_door_r", wr, .65), L("Metal_door_r", mr, .5, 1)]

# ================================================================
IA = "indian/architecture/"
TYPES = {"gate_fort": IA+"gates", "gate_chhatris": IA+"gates", "palace_pavilion": IA+"buildings", "haveli": IA+"buildings", "stepwell_corner": IA+"town", "ghat_pavilion": IA+"town", "rath_chariot": "indian/props/vehicles"}
NUM = {}
def main(args):
    for t in args or [q for q in TYPES if q in globals()]:
        about, tg, layers = globals()[t]()
        d = ROOT/TYPES[t]/t/"candidates"/f"{NUM.get(t, 'c01')}.json"; d.parent.mkdir(exist_ok=True)
        json.dump(clean({"about": about, "tags": tg, "layers": layers}), open(d, "w"), indent=1); print(t, sum(count(x) for l in layers for x in l["shapes"]), end="; ")
    print()
if __name__ == "__main__": main(sys.argv[1:])
