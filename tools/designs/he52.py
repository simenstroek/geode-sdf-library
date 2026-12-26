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
NUDGE = {}                                           # springing heights: moved a little where the validator's coarse grid loses single cells at cusp tips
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

def hood(n, y, hx, hz, out, drop, t, c, cl, cz=0.):
    """Four sided sloping stone eave with a lip; y is its lower edge."""
    ax, az = hx+out, hz+out
    return grp(n, [box("slope", [0, r4(y+drop/2), 0], R([2*ax, drop, 2*az]), c, cone=r4(out/max(ax, az))), bx("lip", -ax-.03, ax+.03, y-t, y+.015, -az-.03, az+.03, cl), bx("under", -hx-out*.55, hx+out*.55, y-t-1, y-t*.35, -az+out*.45, az-out*.45, c, mode="sub")], at=R([0, 0, cz]))
def lintel(n, w, y0, y1, a, sp, rise, d, c, cl, lobes=2, rim=.045):
    """Slab with a cusped arch, facing z: w wide, from y0 up to y1; the arch springs at sp."""
    k = [bx("slab", -w/2, w/2, y0, y1, -d/2, d/2, c), cusped("cut", a, sp, rise, y0-.5, lobes, d+1, c, mode="sub")]
    return grp(n, k+[grp("rim", [cusped("o", a+rim, sp, rise+rim*1.3, y0-.5, lobes, d+.05, cl), cusped("i", a, sp, rise, y0-.6, lobes, d+1, cl, mode="sub"), bx("cl", -w/2, w/2, y0, y1, -1, 1, cl, mode="intersect")])])
def kiosk(y, hw, hc, C, D, E, J, base=.35, rib=0):
    """Square domed kiosk standing on y: hw half width to the column axes, hc column height. Returns (stone, brass)."""
    f = y+base; t = f+hc; b = hw+.20
    q = [post_col("c", hw, f-.01, t, hw, .095, C, E)]
    q += [seg("lf", [lintel("l", 2*hw, t-.68, t+.28, hw-.22, t-.62, hw-.16, .20, C, E, 3)], [0, 0, hw]), seg("ls", [lintel("l", 2*hw, t-.68, t+.28, hw-.22, t-.66, hw-.17, .14, C, E, 3)], [hw, 0, 0], 90),
          bx("pier", hw-.12, hw+.12, t-.05, t+.28, hw-.12, hw+.12, E)]
    sh = [bx("base0", -b-.06, b+.06, y, y+.08, -b-.06, b+.06, D), bx("base1", -b, b, y+.07, f-.07, -b, b, C), bx("base2", -b-.07, b+.07, f-.08, f, -b-.07, b+.07, E), grp("bays", q, mirror="xz"),
          bx("roof", -hw-.16, hw+.16, t+.24, t+.38, -hw-.16, hw+.16, E), hood("eave", t+.30, hw+.12, hw+.12, .44, .22, .06, C, E), octa("drum", t+.50, t+.74, hw+.13, C), octa("drum1", t+.72, t+.80, hw+.19, E)]
    R0, y0 = hw+.05, t+.78; H = R0*1.12
    pr = [(.90, 0), (.97, .10), (1.0, .22), (.98, .36), (.91, .50), (.79, .64), (.62, .78), (.42, .90), (.20, .975)]
    sh += [turned("dome", [(0, y0-.02)]+[(R0*r, y0+H*v) for r, v in pr]+[(0, y0+H)], C), turned("dome_foot", [(0, y0-.02), (R0*.98, y0-.01), (R0*1.03, y0+.03), (R0*.98, y0+.08), (0, y0+.081)], E),
           grp("leaves", [ball("lf", [0, y0+.13, 0], [.12, .19, .05], E, repeat=rad(24, r4(R0*.965)))]),
           lotus_cap("cap", y0+H*.93, R0*.46, .15, 12, E, C)]
    k = y0+H+.10
    br = [turned("kalash", [(0, k-.06), (.06, k-.05), (.05, k+.02), (.115, k+.09), (.12, k+.14), (.05, k+.22), (.045, k+.25), (.085, k+.30), (.04, k+.37), (.03, k+.45), (.012, k+.62), (0, k+.63)], "#b98f3c")]
    return sh, br
def gate_chhatris():
    C, D, E, J = RED, RED_D, RED_L, RED_J; BF, BFD = BUFF, BUFF_D
    H, F, B = 4.2, 1.5, -1.5; h = .46; ya = .6; yt = ya+14*h                 # 7.04
    a, sp, rise = 1.85, 3.05, 2.15; zf = F-.16
    # wings: fort wall height, buff panels, a doorway
    wing = [masonry("w", 3.9, 6.0, .6, h, 8, -.5, .5, .70, RT, J, 8, 4, sides=False),
            bx("s0", 3.9, 6.0, 0, .22, -.64, .66, D), bx("s1", 3.9, 6.0, .22, .42, -.57, .59, C), bx("s2", 3.9, 6.0, .42, .62, -.52, .54, D), bx("up", 3.9, 6.0, 4.28, 5.0, -.5, .5, C)]
    xw = 5.08
    wing += [grp("wing_cuts", [bx("panel", xw-.62, xw+.62, 2.82, 4.14, .47, .7, BF), bx("panel_b", xw-.62, xw+.62, 2.82, 4.14, -.7, -.47, BF), pointed("door", .46, 1.72, .60, -.1, 3, D, x=xw), pointed("rec", .60, 1.72, .78, -.1, .4, D, x=xw, z=.62)], mode="sub"),
             grp("door_rim", [pointed("o", .70, 1.72, .90, 0, .1, E, x=xw, z=.50), pointed("i", .60, 1.72, .78, -.1, 1, E, x=xw, z=.50, mode="sub"), bx("i2", xw-.60, xw+.60, -.2, .3, 0, 2, E, mode="sub")]),
             grp("pframe", [bx("o", xw-.70, xw+.70, 2.74, 4.20, .40, .54, E), bx("i", xw-.62, xw+.62, 2.82, 4.12, 0, 1, E, mode="sub")]),
             bx("b0", 3.9, 6.0, 4.24, 4.34, -.55, .55, E), bx("b1", 3.9, 6.0, 4.96, 5.06, -.55, .58, E), bx("par", 3.9, 6.0, 5.0, 5.32, .14, .5, C), bx("curb", 3.9, 6.0, 5.0, 5.2, -.5, -.36, D),
             row("mer", merlon(.42, .72, .36, C, D, J), 4, .45, [5.10+.225*0+.005, 5.28, .32])]
    win = [cusped("sink", .34, 3.42, .42, 2.98, 3, .4, BFD, x=xw, z=.52), ]
    wing += [grp("wn", win, mode="sub"), grp("wn_rim", [cusped("o", .41, 3.42, .50, 2.92, 3, .08, BUFF_L, x=xw, z=.48), cusped("i", .34, 3.42, .42, 2.98, 3, 1, BUFF_L, x=xw, z=.48, mode="sub")]),
             grp("jali", [box("d1", R([xw, 3.42, .40]), [2.2, .05, .05], BUFF_L, rotate=[0, 0, 45], repeat=lin(1, 7, 1, 0, .165, 0)), box("d2", R([xw, 3.42, .40]), [2.2, .05, .05], BUFF_L, rotate=[0, 0, -45], repeat=lin(1, 7, 1, 0, .165, 0)), cusped("cl", .36, 3.42, .44, 2.96, 3, 2, BUFF_L, x=xw, mode="intersect")])]
    sh = [grp("Wings", wing, mirror="x")]
    # tower
    cuts = [bx("field", -2.42, 2.42, -1, 5.90, zf, F+1, C), pointed("o1", a+.30, sp+.03, rise+.36, -1, .6, C, z=zf+.02), cusped("o2", 1.60, sp, 1.88, -1, 4, .9, C, z=F-.75), pointed("o3", a+.10, sp, rise+.12, -1, 4.0, C, z=F-.80-2.0),
            bx("fieldb", -2.42, 2.42, -1, 5.90, B-1, B+.10, C), grp("m", [bx("low", 2.86, 3.74, 1.25, 2.92, F-.05, F+1, BF), cusped("low_n", .30, 2.10, .36, 1.40, 2, .5, BFD, x=3.30, z=F-.05), pointed("jdoor", .36, 4.50, .46, 3.72, .9, DARK, x=3.30, z=F),
                 bx("lowb", 2.86, 3.74, 1.25, 2.92, B-1, B+.05, BF), bx("upb", 2.86, 3.74, 3.70, 5.20, B-1, B+.05, BF), cusped("upb_n", .30, 4.40, .36, 3.88, 2, .5, BFD, x=3.30, z=B+.05), grp("wd", [grp("t", [pointed("d", .42, 6.0, .54, 5.06, .7, DARK)], at=[H, 0, 0], rotate=[0, 90, 0])])], mirror="x"),
            grp("pan", [box("p", [0, 6.42, F], [.40, .30, .12], D, repeat=lin(11, 1, 1, .72, 0, 0)), box("q", [0, 6.42, B], [.40, .30, .12], D, repeat=lin(11, 1, 1, .72, 0, 0))])]
    sh.append(grp("Tower", [masonry("walls", -H, H, ya, h, 14, B, F, .70, RT, J, 4, 9, top=12), bx("foot", -H, H, 0, ya+.01, B, F, D), grp("Cuts", cuts, mode="sub")]))
    sh += [grp("rim1", [pointed("o", a+.42, sp+.03, rise+.51, 0, .14, E, z=zf), pointed("i", a+.30, sp+.03, rise+.36, -1, 1, E, z=zf, mode="sub")]),
           grp("rim2", [cusped("o", 1.68, sp, 1.98, 0, 4, .10, E, z=zf-.26), cusped("i", 1.60, sp, 1.88, -1, 4, 1, E, z=zf-.26, mode="sub"), pointed("cl", a+.30, sp+.03, rise+.36, -1, 1, E, z=zf-.26, mode="intersect")]),
           grp("rimb", [pointed("o", a+.24, sp, rise+.29, 0, .10, E, z=B+.10), pointed("i", a+.10, sp, rise+.12, -1, 1, E, z=B+.10, mode="sub")]),
           grp("frames", [bx("o", -2.62, 2.62, 0, 6.08, B-.07, F+.08, E), bx("i", -2.42, 2.42, -1, 5.90, -3, 3, E, mode="sub")])]
    # engaged shafts beside the opening
    sh.append(grp("shafts", [grp("s", [turned("t", [(0, .9), (.13, .901), (.13, 1.0), (.09, 1.06), (.105, 1.2), (.085, 2.62), (.12, 2.68), (.085, 2.74), (.14, 2.94), (.14, 3.02), (0, 3.021)], E), sq("b", 0, .92, .15, C), sq("c", 3.0, 3.12, .16, C)], at=R([a+.10, 0, zf-.16]))], mirror="x"))
    def plinth(x0, x1, z0, z1): return [bx("p0", x0-.15, x1+.15, 0, .22, z0-.15, z1+.15, D), bx("p1", x0-.10, x1+.10, .22, .72, z0-.10, z1+.10, C), bx("p2", x0-.14, x1+.14, .72, .82, z0-.14, z1+.14, E), bx("p3", x0-.06, x1+.06, .82, .92, z0-.06, z1+.06, D)]
    sh.append(grp("bases", plinth(2.72, H, B, F)+[bx("sunk", 2.86, 3.98, .32, .62, F+.07, F+1, D, mode="sub"), bx("sunkb", 2.86, 3.98, .32, .62, B-1, B-.07, D, mode="sub")], mirror="x"))
    def band(n, y0, y1, g, c): return bx(n, -H-g, H+g, y0, y1, B-g, F+g, c)
    sh += [band("s0", 6.10, 6.18, .06, E), band("s1", 6.66, 6.74, .06, E), band("c0", 6.96, 7.08, .10, C),
           grp("corbels", [box("f", [0, 6.92, 0], [.13, .22, 2*(F+.34)], D, repeat=lin(17, 1, 1, .53, 0, 0)), box("s", [0, 6.92, 0], [2*(H+.34), .22, .13], D, repeat=lin(1, 1, 6, 0, 0, .53)), box("f2", [0, 6.82, 0], [.10, .16, 2*(F+.20)], E, repeat=lin(17, 1, 1, .53, 0, 0)), box("s2", [0, 6.82, 0], [2*(H+.20), .16, .10], E, repeat=lin(1, 1, 6, 0, 0, .53))]),
           hood("eave", 7.02, H, F, .62, .26, .07, C, E), bx("roof", -H-.05, H+.05, 7.1, 7.42, B-.05, F+.05, C)]
    # merlons between the kiosks, a curb round the rest
    sh += [grp("curb", [bx("o", -H, H, 7.38, 7.62, B, F, C), bx("i", -H+.30, H-.30, 7.44, 8, B+.30, F-.30, D, mode="sub")]), grp("mer", [row("f", merlon(.54, .80, .28, C, D, J), 3, .60, [.90, 7.58, F-.15])], mirror="xz")]
    ks, kb = kiosk(7.40, .86, 1.68, C, D, E, J); sh.append(grp("Kiosks", [grp("k", ks, at=[3.17, 0, .17])], mirror="x"))
    # window balconies on the flanks
    y = 3.62
    jb = [bx("c0", -.30, .30, y-.62, y-.44, -.1, .22, D, .1), bx("c1", -.42, .42, y-.46, y-.28, -.1, .42, C, .1), bx("c2", -.54, .54, y-.30, y-.12, -.1, .60, D, .1), bx("fl", -.64, .64, y-.13, y, -.1, .72, E),
          grp("bud", [bud("b", 0, .07, .20, E)], at=[0, y-.60, .10], rotate=[180, 0, 0]), grp("cols", [post_col("f", .50, y, y+1.12, .58, .052, C, E), post_col("w", .50, y, y+1.12, .06, .052, C, E)], mirror="x"),
          grp("par", [bx("o", -.54, .54, y, y+.42, 0, .62, C), bx("i", -.44, .44, y-.01, y+.6, -.2, .53, D, mode="sub"), box("h", [0, y+.21, .60], [.13, .20, .06], D, mode="sub", repeat=lin(5, 1, 1, .19, 0, 0)), box("hs", [.54, y+.21, .30], [.06, .20, .13], D, mode="sub", repeat=lin(1, 1, 3, 0, 0, .17))]), bx("rail", -.58, .58, y+.40, y+.47, 0, .66, E),
          grp("rin", [bx("i", -.42, .42, y+.3, y+.6, -.2, .51, D)], mode="sub"),
          seg("arch", [lintel("l", 1.0, y+.80, y+1.34, .34, y+.82, .38, .10, C, E, 2, .03)], [0, 0, .58]), grp("sides", [seg("t", [lintel("l", .52, y+.92, y+1.34, .17, y+.96, .24, .10, C, E, 1, .03)], [.50, 0, .32], 90)], mirror="x"),
          bx("top", -.60, .60, y+1.30, y+1.40, -.1, .68, E), grp("roof", [hood("eave", y+1.38, .58, .66, .22, .13, .04, C, E), bx("back", -3, 3, 0, 9, -3, -.05, C, mode="sub")]),
          grp("vault", [ball("v", [0, y+1.46, .0], [1.16, .86, 1.24], C), box("ribs", [0, y+1.5, 0], [.03, 1.4, 2], E, mode="seam", blend=.012, repeat=lin(7, 1, 1, .15, 0, 0)), bx("cl", -1, 1, y+1.44, 9, -.05, 2, C, mode="intersect")]), grp("fin", [bud("f", y+1.84, .075, .30, E)], at=[0, 0, .24])]
    sh.append(grp("Balconies", [grp("j", jb, at=R([3.30, 0, F]))], mirror="x"))
    # marble: line inlay round the frame, stars in the spandrels, line on the frieze
    def star(n, x, y, r, z): return grp(n, [box("a", [0, 0, 0], R([r*1.42, r*1.42, .05]), MAR), box("b", [0, 0, 0], R([r*1.42, r*1.42, .05]), MAR, rotate=[0, 0, 45]), cyl("hole", [0, 0, 0], r4(r*.52), 1, MAR, axis="z", mode="sub"), cyl("eye", [0, 0, 0], r4(r*.30), .06, MAR, axis="z")], at=R([x, y, z]))
    mar = [grp("line", [bx("o", -2.56, 2.56, 0.02, 6.02, F+.05, F+.095, MAR), bx("i", -2.49, 2.49, -1, 5.95, 0, 3, MAR, mode="sub")]), grp("stars", [star("s", 1.88, 5.18, .30, zf+.01), star("t", 1.88, 5.18, .30, B+.09)], mirror="x"),
           grp("arch_line", [pointed("o", a+.52, sp+.03, rise+.63, .02, .06, MAR, z=zf+.005), pointed("i", a+.46, sp+.03, rise+.56, -1, 1, MAR, z=zf, mode="sub")]),
           box("dia", [0, 6.42, F-.045], [.15, .15, .06], MAR, repeat=lin(11, 1, 1, .72, 0, 0)), box("dib", [0, 6.42, B+.045], [.15, .15, .06], MAR, repeat=lin(11, 1, 1, .72, 0, 0))]
    about = ("Mass: a red sandstone gate block 8.4 m wide, 3 m deep and 7.4 m high between two wings 1 m thick with the profile of the 6 m fort wall, 12 m from end to end and 11.6 m to the finials. Cut: a sunk front field, a pointed arch with a cusped inner arch and an open passage, buff panels with cusped niches, a small doorway and a pierced window in each wing. Repeats: corbels, frieze panels, merlons, joints as seams. Added: two hanging window balconies with bowed roofs, a deep sloping eave on corbels, two open domed kiosks on four columns with brass finials, white marble line inlay and stars. Mirror symmetric in x. Wall sockets at x +-6.")
    return about, tags("gate", ["palace gate", "city gate", "archway", "rajput gate", "chhatri gate", "gateway"], "ground", {"Stone": M("sandstone", finish=["carved"], hollow=True), "Marble": M("marble"), "Brass": M("brass", hollow=True)}, setting=["palace", "town", "fortress"], sockets=walls(6.0)), \
        [L("Stone", sh, .85), L("Marble", mar, .4), L("Brass", [grp("k", [grp("t", kb, at=[3.17, 0, .17])], mirror="x")], .25, 1)]

def kalash(k, s=1., x=0., z=0.):
    """Brass pot finial standing at height k."""
    q = [(0, -.08), (.10, -.07), (.10, 0), (.06, .04), (.055, .08), (.15, .16), (.175, .25), (.13, .34), (.055, .40), (.05, .43), (.11, .49), (.05, .57), (.04, .66), (.07, .71), (.03, .77), (.012, 1.02), (0, 1.03)]
    return grp("kalash", [turned("k", [(r*s, k+v*s) for r, v in q], "#b98f3c")], at=R([x, 0, z]))
def pierced(n, w, y0, y1, d, c, cl, cd, p=.24, r=.085):
    """Pierced parapet panel facing z, centred on x 0: rails, a field of staggered round holes."""
    m = max(1, round((w-.10)/p)); p = (w-.10)/m; ym = (y0+y1)/2
    return grp(n, [grp("f", [bx("fld", -w/2, w/2, y0, y1, -d*.35, d*.35, c), turnrep("h", [0, ym, 0], 2*r, 1, cd, m, 2, p, p*1.02, mode="sub"), turnrep("h2", [0, ym, 0], r*.95, 1, cd, max(1, m-1), 3, p, p*1.02, mode="sub")]),
                   bx("low", -w/2, w/2, y0-.09, y0+.01, -d/2, d/2, cl), bx("top", -w/2, w/2, y1-.01, y1+.08, -d/2-.03, d/2+.03, cl)])
def palace_pavilion():
    C, D, E, J = BUFF, BUFF_D, BUFF_L, BUFF_J; RF, RFD, EV, EVL = "#dccdaa", "#bfae88", "#c79473", "#d6a988"
    X1, Z1, f1, s1, t1 = 6.0, 3.6, 1.05, NUDGE.get("palace", 3.24), 4.62          # ground floor: column axes, floor, springing, top of the arches; bays 2.4
    X2, Z2, f2, s2, t2 = 5.5, 3.3, 5.18, 7.05, 8.18          # upper floor: bays 2.2
    sh = [bx("p0", -6.5, 6.5, 0, .20, -4.1, 4.1, D), bx("p1", -6.38, 6.38, .19, .88, -3.98, 3.98, C), bx("p2", -6.52, 6.52, .86, f1, -4.12, 4.12, E), bx("p3", -6.42, 6.42, .20, .28, -4.02, 4.02, E)]
    sh.append(grp("plinth_cut", [box("f", [0, .57, 0], [.98, .34, 2*3.98-.10], D, repeat=lin(11, 1, 1, 1.15, 0, 0)), ] if False else [box("f", [0, .57, 3.98], [.98, .36, .10], D, repeat=lin(11, 1, 1, 1.15, 0, 0)), box("b", [0, .57, -3.98], [.98, .36, .10], D, repeat=lin(11, 1, 1, 1.15, 0, 0)), box("s", [6.38, .57, 0], [.10, .36, .98], D, repeat=lin(1, 1, 7, 0, 0, 1.12)), box("t", [-6.38, .57, 0], [.10, .36, .98], D, repeat=lin(1, 1, 7, 0, 0, 1.12))], mode="sub"))
    def storey(X, Z, f, sp, t, nx, nz, r):
        """One quarter of an arcade: columns, cusped arches, a strip and a bracket over every column."""
        px, pz = 2*X/nx, 2*Z/nz; q = []; xs = [X-px*i for i in range(nx//2+1) if X-px*i > .1]; zs = [Z-pz*i for i in range(nz//2+1) if Z-pz*i > .1]
        spots = [(x, Z, 0) for x in xs]+[(X, z, 90) for z in zs[1:]]
        for i, (x, z, a) in enumerate(spots):
            q.append(post_col(f"col{i}", x, f-.01, sp+.02, z, r, C, E))
            if i: q.append(seg(f"over{i}", [bx("strip", -.13, .13, sp, t+.02, 0, .15, E), bx("b0", -.07, .07, t-.20, t+.04, .1, .34, C), bx("b1", -.06, .06, t-.06, t+.08, .1, .60, E)], [x, 0, z], a))
        q.append(bx("corner", X-.16, X+.16, sp, t+.02, Z-.16, Z+.16, E))
        q.append(grp("cbr", [bx("b0", -.07, .07, t-.20, t+.04, .1, .44, C), bx("b1", -.06, .06, t-.06, t+.08, .1, .84, E)], at=R([X, 0, Z]), rotate=[0, 45, 0]))
        ax, az = px/2-.33, pz/2-.33; rise = t-sp-.34
        for i in range(nx//2+1): q.append(seg(f"af{i}", [lintel("l", px+.01, sp, t, ax, sp+.02, rise, .20, C, E, 3)], [px*i, 0, Z]))
        for i in range(nz//2+1): q.append(seg(f"as{i}", [lintel("l", pz+.01, sp, t, az, sp+.02, rise, .20, C, E, 3)], [X, 0, pz*i], 90))
        return grp(f"storey{f}", q, mirror="xz")
    sh += [storey(X1, Z1, f1, s1, t1, 5, 3, .17), storey(X2, Z2, f2, s2, t2, 5, 3, .14)]
    # walled room behind the ground floor arcade, a stair in it
    xr, zr = 3.6, 1.5
    room = [bx("w", -xr, xr, f1-.02, t1+.1, -zr, zr, C), bx("in", -xr+.28, xr-.28, f1-.01, t1+.02, -zr+.28, zr-.28, D, mode="sub"),
            grp("ways", [cusped("d", .55, 2.70, .68, f1, 3, 4, D), grp("sd", [grp("t", [cusped("d", .55, 2.70, .68, f1, 3, 9, D)], rotate=[0, 90, 0])])], mode="sub")]
    room += [grp("wins", [bx("w", 2.4-.50, 2.4+.50, 1.75, 3.15, zr-.10, zr+1, D), bx("wb", 2.4-.50, 2.4+.50, 1.75, 3.15, -zr-1, -zr+.10, D)], mode="sub", mirror=None) if False else
             grp("wins", [grp("m", [bx("w", 1.92, 2.88, 1.75, 3.15, zr-.09, zr+1, D)], mirror="xz")], mode="sub")]
    sh.append(grp("Room", room))
    sh.append(grp("room_trim", [bx("fr", 1.80, 3.0, 1.63, 1.75, zr-.05, zr+.10, E), bx("hd", 1.80, 3.0, 3.15, 3.27, zr-.05, zr+.12, E), box("bar", [2.4, 2.45, zr-.07], [.05, 1.4, .06], E, repeat=lin(5, 1, 1, .19, 0, 0)), box("bar2", [2.4, 2.45, zr-.07], [.98, .05, .06], E, repeat=lin(1, 6, 1, 0, .23, 0)),
                                 grp("dr", [cusped("o", .63, 2.70, .78, f1, 3, .10, E, z=zr), cusped("i", .55, 2.70, .68, 0, 3, 1, E, z=zr, mode="sub")]), bx("base", 0, xr+.05, f1, f1+.22, zr-.1, zr+.05, E), bx("bases", xr-.1, xr+.05, f1, f1+.22, 0, zr+.05, E), bx("cut", -1, .56, 0, 1.4, zr-.5, zr+.5, E, mode="sub"), bx("cut2", xr-.5, xr+.5, 0, 1.4, -1, .56, E, mode="sub")], mirror="xz"))
    n = 21; rs = (f2-f1)/n; run = .275; xs0 = -2.95
    sh.append(grp("Stair", [bx(f"s{i}", xs0+run*i, xs0+run*n, f1+rs*i-.01, f1+rs*(i+1), -1.24, -.30, D if i % 2 else C) for i in range(n)]))
    # floor between the storeys, lower eave
    hole = lambda c: bx("hole", -.9, xs0+run*n+.01, 4.0, 9, -1.23, -.30, c, mode="sub")
    sh += [grp("Floor", [bx("beam", -X1-.18, X1+.18, t1-.02, t1+.18, -Z1-.18, Z1+.18, E), hood("eave", t1-.02, X1+.10, Z1+.10, 1.15, .52, .08, EV, EVL), bx("deck", -6.2, 6.2, t1+.1, f2, -3.95, 3.95, C),
                         box("ej", [0, t1+.2, 0], [.004, 1.2, 12], J, mode="seam", blend=.018, repeat=lin(13, 1, 1, 1.0, 0, 0)), box("ejs", [0, t1+.2, 0], [20, 1.2, .004], J, mode="seam", blend=.018, repeat=lin(1, 1, 9, 0, 0, 1.0)), hole(D)]),
           grp("well_curb", [bx("o", -1.02, xs0+run*n+.01, f2-.02, f2+.55, -1.35, -.18, C), bx("i", -.90, 9, 4, 9, -1.23, -.30, C, mode="sub")])]
    # balustrade round the upper floor
    xr2, zr2 = 6.08, 3.83; pw = 2*xr2/5; pz = 2*zr2/3
    rail = [seg(f"f{i}", [pierced("p", pw, f2+.14, f2+.74, .16, C, E, J)], [pw*i, 0, zr2]) for i in range(3)]+[seg(f"s{i}", [pierced("p", pz, f2+.14, f2+.74, .16, C, E, J)], [xr2, 0, pz*i], 90) for i in range(2)]
    post = lambda n, x, z: grp(n, [bx("p", -.12, .12, f2-.06, f2+.92, -.12, .12, C), bx("c", -.16, .16, f2+.90, f2+.98, -.16, .16, E), bud("b", f2+.96, .10, .22, E)], at=R([x, 0, z]))
    rail += [post("p0", pw/2, zr2), post("p1", pw*1.5, zr2), post("p2", xr2, zr2), post("p3", xr2, pz/2)]
    sh.append(grp("Rail", rail, mirror="xz"))
    # upper eave, cornice and vaulted roof
    y = t2; yb = y+.62; A, B, H, rx = 5.35, 3.15, 2.0, 1.9
    sh += [bx("beam2", -X2-.18, X2+.18, y-.02, y+.18, -Z2-.18, Z2+.18, E), grp("Eave2", [hood("eave2", y-.02, X2+.10, Z2+.10, .95, .42, .08, EV, EVL), box("ej", [0, y+.1, 0], [.004, 1.2, 12], J, mode="seam", blend=.018, repeat=lin(13, 1, 1, 1.0, 0, 0)), box("ejs", [0, y+.1, 0], [20, 1.2, .004], J, mode="seam", blend=.018, repeat=lin(1, 1, 9, 0, 0, 1.0))]), bx("cor0", -A-.12, A+.12, y+.30, yb-.10, -B-.12, B+.12, C), bx("cor1", -A-.24, A+.24, yb-.12, yb+.02, -B-.24, B+.24, E)]
    def ends(g, c): return grp("ends", [bx("m", -A+rx, A-rx, 0, 20, -9, 9, c), S("cylinder", "e", [A-rx, yb, 0], R([2*(rx+g), 20, 2*(H+g)]), c, axis="z", mirror="x")], mode="intersect")
    def rolls(n, at, d1, d2, w, k, p, turn, c):   # flat elliptic discs side by side along x (turn 0) or z
        return {"name": n, "brush": "cylinder", "at": R(at), "size": R([d1, w, d2]), "color": c, "round": .35, "blend": 0, "rotate": [0, 0, 90] if turn == 0 else [90, 0, 0], "repeat": {"linear": [1, k, 1], "steps": R([0, p, 0])}}
    g = .055; px = 2*A/27
    roof = [grp("long", [S("cylinder", "v", [0, yb, 0], R([2*H, 2*A+1, 2*B]), RF, axis="x"), rolls("ribs", [0, yb, 0], 2*(H+g), 2*(B+g), px*.84, 27, px, 0, RF), ends(g*.2, RF)])]
    roof += [grp("short", [grp("e", [S("cylinder", "v", [A-rx, yb, 0], R([2*rx, 2*B, 2*H]), RF, axis="z"), rolls("ribs", [A-rx, yb, 0], 2*(rx+g), 2*(H+g), .335, 15, .395, 1, RF), S("cylinder", "cl", [0, yb, 0], R([2*(H+g*.2), 2*A+4, 2*(B+g*.2)]), RF, axis="x", mode="intersect")])], mirror="x")]
    sh.append(grp("Roof", [*roof, bx("flat", -9, 9, 0, yb, -9, 9, RF, mode="sub")]))
    sh.append(grp("roof_foot", [bx("o", -A-.10, A+.10, yb, yb+.16, -B-.10, B+.10, RFD), bx("i", -A+.3, A-.3, yb+.01, yb+1, -B+.3, B-.3, RFD, mode="sub")]))
    top = yb+H
    sh += [bx("ridge", -A+rx-.25, A-rx+.25, top-.10, top+.10, -.30, .30, E), bx("ridge2", -A+rx-.32, A-rx+.32, top+.09, top+.17, -.36, .36, C)]
    # steps up to the middle bay
    sh.append(grp("Steps", [bx(f"s{i}", -1.0, 1.0, .175*i, .175*(i+1), 3.9, 4.12+.32*(5-i), E if i % 2 else C) for i in range(6)]+[bx("ch0", 1.0, 1.28, 0, .50, 3.9, 5.75, D, mirror="x"), bx("ch1", 1.0, 1.28, .4, .86, 3.9, 4.80, D, mirror="x"), bx("cc0", .97, 1.31, .48, .57, 4.75, 5.80, E, mirror="x")]))
    about = ("Mass: a garden palace of buff sandstone, 14.6 m across the lower eave, 10 m deep, 11.8 m high. A panelled plinth with steps to the middle bay; a ground floor of 5 x 3 cusped arches on turned columns round a walled room with a stair; a deep sloping stone eave on brackets; an upper floor open all round with 5 x 3 smaller arches behind a pierced balustrade; a second eave; a long vaulted roof, ribbed on all four sides, with a ridge and three brass finials. One quarter of every storey is built and mirrored; panels, holes, ribs and joints are repeats. Bare inside.")
    return about, tags("palace", ["garden palace", "pavilion", "baradari", "summer palace", "indian palace", "garden house"], "ground", {"Stone": M("sandstone", finish=["carved"], hollow=True), "Brass": M("brass", hollow=True)}, setting=["palace", "garden"]), \
        [L("Stone", sh, .8), L("Brass", [kalash(top+.17, 1.15), grp("m", [kalash(top+.17, 1., x=2.7)], mirror="x")], .25, 1)]

def two_faces(n, shapes, inner=False, **k):
    """Shapes drawn on the front (+z), mirrored across the diagonal x = z onto the right side (+x). Keep them where z > x. inner: x > z, for an inside corner."""
    a = 45 if inner else 225
    return grp(n, [grp("fold", [grp("back", shapes, rotate=[0, 360-a, 0])], mirror="x")], rotate=[0, a, 0], **k)
def haveli():
    C, D, E, J = "#cda880", "#ab8561", "#dfc09a", "#85644a"; P, PD, PL = "#b98565", "#96684c", "#cc9c7d"; V = "#46332a"; RFC = "#c39272"
    H = 5.2; f = .95; m1 = 4.90; f2 = 5.25; f3 = 8.55; top = 11.60          # half width, floors, lower eave, roof
    # ---- body with its recesses
    rec = lambda x: [cusped("r", .98, 3.05, 1.14, f, 4, 1.10, D, x=x, z=H)]
    cuts = [grp("mid", rec(0)), grp("side", rec(3.35), mirror="x"), bx("door", -.72, .72, f, 3.30, H-.95, H, V),
            grp("wins", [bx("w", 3.35-.58, 3.35+.58, 2.0, 3.25, H-.75, H, V), *[bx(f"u{i}", 3.45-.36, 3.45+.36, y+.95, y+2.15, H-.30, H+.2, V) for i, y in enumerate((f2, f3))]], mirror="x"),
            *[bx(f"b{i}", -1.30, 1.30, y+.05, y+2.25, H-.40, H+.2, V) for i, y in enumerate((f2, f3))]]
    body = [bx("block", -H, H, .8, top, -H, H, C), box("beds", [0, 5.9, 0], [30, .006, 30], J, mode="seam", blend=.020, repeat=lin(1, 20, 1, 0, .55, 0)), two_faces("Cuts", cuts, mode="sub"),
            grp("party", [box("w", [0, 8.55, -H], [.70, 1.2, .5], V, repeat=lin(3, 2, 1, 3.0, 3.3, 0)), box("w2", [-H, 8.55, 0], [.5, 1.2, .70], V, repeat=lin(1, 2, 3, 0, 3.3, 3.0))], mode="sub")]
    sh = [grp("Body", body)]
    sh += [bx("p0", -H-.24, H+.24, 0, .16, -H-.24, H+.24, D), bx("p1", -H-.16, H+.16, .15, .80, -H-.16, H+.16, C), bx("p2", -H-.26, H+.26, .78, f, -H-.26, H+.26, E)]
    lattice_ = lambda n, x, y0, y1, z, w, k, c: grp(n, [box("v", [x, (y0+y1)/2, z], [.045, y1-y0, .05], c, repeat=lin(k, 1, 1, w/(k+1), 0, 0)), box("h", [x, (y0+y1)/2, z], [w, .045, .05], c, repeat=lin(1, max(2, round((y1-y0)/.22)), 1, 0, .22, 0))])
    # party walls: sills and heads, a lattice in every window
    sh += [grp("party_trim", [box("s", [0, 7.90, -H], [.96, .10, .22], E, repeat=lin(3, 2, 1, 3.0, 3.3, 0)), box("h", [0, 9.20, -H], [.96, .10, .26], E, repeat=lin(3, 2, 1, 3.0, 3.3, 0)), box("b", [0, 8.55, -H+.12], [.06, 1.2, .06], E, repeat=lin(3, 2, 1, 3.0, 3.3, 0)), box("c", [0, 8.55, -H+.12], [.70, .06, .06], E, repeat=lin(3, 2, 1, 3.0, 3.3, 0)),
                              box("s2", [-H, 7.90, 0], [.22, .10, .96], E, repeat=lin(1, 2, 3, 0, 3.3, 3.0)), box("h2", [-H, 9.20, 0], [.26, .10, .96], E, repeat=lin(1, 2, 3, 0, 3.3, 3.0)), box("b2", [-H+.12, 8.55, 0], [.06, 1.2, .06], E, repeat=lin(1, 2, 3, 0, 3.3, 3.0)), box("c2", [-H+.12, 8.55, 0], [.06, .06, .70], E, repeat=lin(1, 2, 3, 0, 3.3, 3.0))])]
    # ---- ground floor front
    g = [grp("plinth_frieze", [box("dia", [0, .47, H+.15], [.26, .26, .08], E, rotate=[0, 0, 45]), box("rail", [0, .20, H+.16], [2*H+.3, .06, .10], E), box("rail2", [0, .74, H+.16], [2*H+.3, .06, .10], E)])]
    g[0]["children"][0] = grp("dias", [box("dia", [0, 0, 0], [.24, .24, .09], E, rotate=[0, 0, 45])], at=[0, .47, H+.155], repeat=lin(17, 1, 1, .62, 0, 0))
    rim = lambda x: grp("rim", [cusped("o", 1.06, 3.05, 1.26, f, 4, .10, E, x=x, z=H+.01), cusped("i", .98, 3.05, 1.14, f-.2, 4, 1, E, x=x, z=H, mode="sub")])
    side = [rim(3.35), bx("apron", 3.35-.96, 3.35+.96, f, 1.90, H-.50, H-.10, P), bx("apron_top", 3.35-.98, 3.35+.98, 1.88, 1.98, H-.50, H-.04, PL), grp("ap_cut", [bx("c", 3.35-.80, 3.35+.80, 1.12, 1.74, H-.13, H, PD)], mode="add"),
            grp("wf", [bx("o", 3.35-.68, 3.35+.68, 1.95, 3.36, H-.56, H-.46, PL), bx("i", 3.35-.56, 3.35+.56, 2.05, 3.24, H-1, H, PL, mode="sub")]), lattice_("lat", 3.35, 2.0, 3.25, H-.62, 1.16, 4, PL), bx("hood", 3.35-.76, 3.35+.76, 3.34, 3.43, H-.56, H-.30, PL)]
    side[3] = bx("ap_field", 3.35-.78, 3.35+.78, 1.14, 1.72, H-.12, H-.07, PL)
    pil = lambda x, w: [bx("b", x-w-.05, x+w+.05, f, f+.30, H-.1, H+.17, E), bx("s", x-w, x+w, f+.29, 4.30, H-.1, H+.10, C), bx("k", x-w-.05, x+w+.05, 4.28, 4.42, H-.1, H+.17, E)]
    g += [rim(0), grp("sides", side+pil(1.70, .22)+pil(4.96, .24), mirror="x"),
          grp("door_frame", [bx("o", -.90, .90, f, 3.46, H-.58, H-.42, PL), bx("i", -.70, .70, f-1, 3.28, H-1, H, PL, mode="sub")])]
    g += [bx(f"st{i}", -1.15-.22*(4-i)*0, 1.15, 0, .19*(i+1), H+.1, H+.34+.30*(4-i), (D, C)[i % 2]) for i in range(5)]+[grp("cheeks", [bx("c", 1.14, 1.42, 0, .55, H+.1, H+1.30, C), bx("cc", 1.11, 1.45, .54, .64, H+.1, H+1.34, E)], mirror="x")]
    # ---- balcony of three arches
    def balcony(y, w, o, hc, vh=1.36, fins=True):
        a = w/2; t = y+hc; k = w/3
        half = [bx("br0", k/2-.10, k/2+.10, y-.62, y-.38, -.05, o*.40, PD, .1), bx("br1", k/2-.09, k/2+.09, y-.42, y-.18, -.05, o*.78, P, .1), bx("bs0", a-.16, a+.04, y-.62, y-.38, -.05, o*.40, PD, .1), bx("bs1", a-.15, a+.03, y-.42, y-.18, -.05, o*.78, P, .1),
                post_col("c0", k/2, y+.55, t, o-.10, .060, PL, P), post_col("c1", a-.10, y, t, o-.10, .066, PL, P), post_col("c2", a-.10, y, t, .06, .060, PL, P),
                seg("sa", [lintel("l", o-.10, t-.05, t+.46, o*.30, t-.03, o*.36, .10, P, PL, 2, .03)], [a-.10, 0, (o-.04)/2], 90)]
        ar = [seg(f"fa{i}", [lintel("l", k+.01, t-.05, t+.46, k/2-.15, t-.03, .36, .10, P, PL, 2, .03)], [x, 0, o-.10]) for i, x in enumerate((0, k-.02))]
        return [bx("sl0", -a, a, y-.20, y-.10, -.05, o*.92, P), bx("sl", -a-.08, a+.08, y-.11, y+.02, -.05, o+.05, PL),
                grp("par", [bx("o", -a, a, y, y+.52, -.05, o, P), bx("i", -a+.10, a-.10, y+.01, y+1, -.2, o-.10, PD, mode="sub"), box("p", [0, y+.27, o], [.20, .30, .07], PD, mode="sub", repeat=lin(10, 1, 1, w/10.4, 0, 0)), box("ps", [0, y+.27, o/2], [w, .30, .16], PD, repeat=lin(1, 1, 3, 0, 0, o/3.6), mode="sub") if False else box("ps", [a, y+.27, o/2], [.07, .30, .18], PD, mode="sub", mirror="x", repeat=lin(1, 1, 3, 0, 0, o/3.4))]),
                bx("rail", -a-.04, a+.04, y+.50, y+.58, -.05, o+.04, PL), grp("inn", [bx("i", -a+.12, a-.12, y+.45, y+.65, -.2, o-.12, PD)], mode="sub"), grp("half", half+ar, mirror="x"),
                bx("beam", -a-.06, a+.06, t+.42, t+.54, -.05, o+.04, PL), grp("roof", [hood("eave", t+.50, a, o, .30, .17, .05, RFC, PL), bx("w", -9, 9, 0, 30, -9, -.05, C, mode="sub")]),
                grp("vault", [ball("v", [0, t+.64, 0], R([w+.04, vh, 2*o+.02]), RFC), box("ribs", [0, t+.8, 0], [.04, 2, 4], PD, mode="seam", blend=.016, repeat=lin(9, 1, 1, w/9, 0, 0)), bx("cl", -4, 4, t+.60, 40, -.05, 4, RFC, mode="intersect")]),
                bx("foot", -a+.02, a-.02, t+.62, t+.70, -.05, o-.02, PL), *[bud(f"fin{i}", t+1.28-(.10 if i else 0), .065, .28, PL, z=.12, x=x) for i, x in enumerate((0, .55, -.55) if fins else ())]]
    up = [grp("bal2", balcony(f2+.30, 3.1, .95, 1.62), at=[0, 0, H]), grp("bal3", balcony(f3+.30, 3.1, .95, 1.62, .74, False), at=[0, 0, H])]
    # small windows on both floors, under hoods, with hanging sills
    win = []
    for i, y in enumerate((f2, f3)):
        win += [grp(f"wf{i}", [bx("o", 3.45-.48, 3.45+.48, y+.83, y+2.27, H-.05, H+.10, P), cusped("i", .27, y+1.62, .34, y+.98, 2, 1, PD, x=3.45, z=H, mode="sub")]), lattice_(f"lt{i}", 3.45, y+.95, y+2.1, H-.12, .70, 2, PL),
                bx(f"sill{i}", 3.45-.58, 3.45+.58, y+.70, y+.84, H-.05, H+.24, PL), bx(f"sl{i}", 3.45-.44, 3.45+.44, y+.56, y+.71, H-.05, H+.15, P),
                grp(f"hd{i}", [seg("h", [hood("h", y+2.27, .48, .10, .20, .15, .05, RFC, PL)], [3.45, 0, H]), ball("v", [3.45, y+2.40, H], [.92, .56, .34], RFC), bx("cl", 0, 9, 0, 30, H-.05, 9, RFC, mode="intersect")])]
    up += [grp("wins", win+[bx("corner", H-.34, H+.05, f2, top-.3, H-.34, H+.05, E), bx("pil", 2.05, 2.30, f2, top-.3, H-.05, H+.05, E)], mirror="x")]
    sh += [two_faces("Fronts", g+up)]
    # ---- eaves and bands: square, all round
    band = lambda n, y0, y1, gg, c: bx(n, -H-gg, H+gg, y0, y1, -H-gg, H+gg, c)
    def eave(tag, y, out, drop):          # sloping stone eave on the two street sides, a plain band on the party walls
        e = [box("slope", [0, y+drop/2, 0], R([2*(H+out), drop, 2*(H+out)]), RFC, cone=r4(out/(H+out))), bx("lip", -H-out-.03, H+out+.03, y-.07, y+.015, -H-out-.03, H+out+.03, PL),
             box("j1", [0, y, 0], [.004, 2, 30], PD, mode="seam", blend=.016, repeat=lin(13, 1, 1, .95, 0, 0)), box("j2", [0, y, 0], [30, 2, .004], PD, mode="seam", blend=.016, repeat=lin(1, 1, 13, 0, 0, .95)), bx("cl", -H-.12, 9, 0, 40, -H-.12, 9, C, mode="intersect")]
        return [grp(tag, e), grp(tag+"_corb", [box("a", [0, y-.13, H+.05], [.13, .20, .60], P, repeat=lin(15, 1, 1, .70, 0, 0)), box("b", [H+.05, y-.13, 0], [.60, .20, .13], P, repeat=lin(1, 1, 15, 0, 0, .70))]), band(tag+"_b", y-.34, y-.22, .07, E)]
    sh += eave("Eave1", m1, .72, .34)+eave("Eave2", top-.02, .85, .38)+[band("str", f3-.10, f3+.02, .08, E), band("deck", top-.1, top+.38, -.02, C)]
    # ---- roof parapet with pierced panels on the street sides, plain on the others, a stair head
    y = top+.36; r = H-.10; k = 2*r/5
    rail = [seg("p", [pierced("p", 2*r, y+.14, y+.86, .15, C, E, J, .26, .10)], [0, 0, r])]
    post = [box("posts", [0, y+.50, r], [.26, 1.08, .26], E, repeat=lin(6, 1, 1, r4(k), 0, 0)), box("caps", [0, y+1.05, r], [.33, .07, .33], PL, repeat=lin(6, 1, 1, r4(k), 0, 0)), ball("knobs", [0, y+1.17, r], [.22, .28, .22], PL, repeat=lin(6, 1, 1, r4(k), 0, 0))]
    sh += [two_faces("Parapet", rail+post), grp("plain", [bx("a", -H+.02, H-.02, y-.05, y+.80, -H+.02, -H+.25, C), bx("b", -H+.02, -H+.25, y-.05, y+.80, -H+.02, H-.02, C), bx("ac", -H-.04, H-.0, y+.78, y+.88, -H-.04, -H+.31, E), bx("bc", -H-.04, -H+.31, y+.78, y+.88, -H-.04, H, E)]),
           grp("Stairhead", [bx("b", -3.6, -1.4, y-.1, y+2.0, -3.6, -1.2, C), bx("d", -2.95, -2.05, y, y+1.80, -1.55, 0, V, mode="sub")]), bx("sh_top", -3.75, -1.25, y+1.98, y+2.10, -3.75, -1.0, E),
           ]
    # ---- doors, front and side
    def leaves(tag):
        dl, dr = [], []
        for s, o in ((-1, dl), (1, dr)):
            a, b = sorted((s*.006, s*.715)); xm = s*.36
            o += [bx("board", a, b, f+.02, 3.29, -.055, .025, "#6e4630"), grp("rails", [bx("o", a, b, f+.02, 3.27, .02, .06, "#8a5c3e"), box("p", R([xm, f+1.15, .05]), [.50, .42, .2], "#6e4630", mode="sub", repeat=lin(1, 4, 1, 0, .56, 0))]), box("boss", R([xm, f+1.15, .03]), [.24, .20, .07], "#8a5c3e", repeat=lin(1, 4, 1, 0, .56, 0)), ball("knob", R([s*.10, f+1.05, .075]), [.08, .08, .08], "#4a2f20")]
        return dl, dr
    dl, dr = leaves("f"); z = H-.60
    place = lambda q, a: [grp("leaf", [grp("t", q, at=[0, 0, z])], rotate=[0, a, 0])]
    Ls = [L("Stone", sh, .8), L("Wood_front_l", place(dl, 0), .65), L("Wood_front_r", place(dr, 0), .65), L("Wood_side_l", place(dl, 90), .65), L("Wood_side_r", place(dr, 90), .65)]
    hg = lambda lay, x, zz: {"layers": [lay], "joint": "hinge", "pivot": R([x, f, zz]), "axis": [0, 1, 0]}
    parts = {"front_l": hg("Wood_front_l", -.715, z-.015), "front_r": hg("Wood_front_r", .715, z-.015), "side_l": hg("Wood_side_l", z-.015, .715), "side_r": hg("Wood_side_r", z-.015, -.715)}
    about = ("Mass: a merchant's corner house, 10.4 m square in plan and 13 m high, three storeys of buff sandstone on a carved plinth. The two street sides (+z and +x) are one design mirrored across the corner; the back and left are party walls with small windows. Cut: three cusped recesses a side on the ground floor with a door in the middle and latticed windows beside it, dark openings behind the balconies. Added: pilasters, steps, on both upper floors a hanging balcony with three arches under a bowed roof, small hooded windows, two sloping stone eaves on corbels, a pierced roof parapet with posts, a stair head on the roof. Repeats: panels, corbels, joints. Four door leaves are parts.")
    return about, tags("house", ["haveli", "merchant house", "indian mansion", "town house", "corner house", "carved house"], "ground", {"Stone": M("sandstone", finish=["carved"], hollow=True), **{q["name"]: M("teak", finish=["carved"]) for q in Ls[1:]}}, setting=["town", "home", "palace"], parts=parts), Ls

def flights(N, T, c, low=False):
    """Stepwell stairs on the arm along x that ends at x = N, against the terrace walls: 8 risers of .3, the top step .84 wide and level with the next terrace.
    low: also one from the well's floor. Returns (cuts that free the way of mouldings, steps, parapet posts, parapet opening)."""
    clear, steps, w = [], [], .82
    for i, (y0, y1, zf, run) in enumerate([(2.4, 4.8, 0, .36), (4.8, 7.2, -1.6, .36)]+([(0, 2.4, 1.6, .30)] if low else [])):
        x0 = N-.84-7*run
        clear.append(bx(f"clear{i}", x0, N+.5, y0+.004, y1+.02, zf+.02, zf+w+.1, c))
        steps += [bx(f"s{i}_{k}", x0+run*k, N, y0+.3*k-(.02 if k else 0), y0+.3*(k+1), zf-.05, zf+w, T[k % 3]) for k in range(8)]
    x = N-.84
    return clear, steps, [bx("jamb", x-.24, x, 7.19, 8.06, -1.92, -1.56, T[0]), bx("jamb_cap", x-.28, x+.02, 8.04, 8.14, -1.96, -1.52, c)], [bx("gate", x-.02, N+.5, 7.2, 9, -2.2, -1.2, c)]
def stepwell_side():
    """The finished side piece of sh34 with its flights moved against the walls, so that they arrive."""
    import sh34
    about, tg, layers = sh34.stepwell_side(); W = 4.0; T = [sh34.SS, "#bc9a75", "#ccab85"]
    sh = [q for q in layers[0]["shapes"] if not q["name"].startswith("flight") and q["name"] != "par"]; par = [q for q in layers[0]["shapes"] if q["name"] == "par"][0]
    for q in sh:                                             # terraces 1.6 m deep instead of 1.5: room for a flight and a way beside it
        i = int(q["name"][-1]); d = .1*i; q["at"] = [q["at"][0], q["at"][1], r4(q["at"][2]-(d/2 if q["name"].startswith("block") else d))]
        if q["name"].startswith("block"): q["size"] = [*q["size"][:2], r4(q["size"][2]-d)]
    par["at"] = [0, 0, -.2]
    clear, steps, posts, gate = flights(W, T, sh34.SS_L)
    sh += [grp("Clear", clear, mode="sub", mirror="x"), grp("Parapet", [par, grp("gate", gate, mode="sub", mirror="x")]), grp("Flights", steps+posts, mirror="x")]
    about = about.replace("two flights of steps on each ledge rising from the middle to the ends so that they meet the next copy in a point, a parapet on top.", "two flights of steps on each ledge against the wall, rising from the middle to the ends so that they meet the next copy in a point; each top step, .84 m wide, is level with the terrace above and touches it, the highest one at an opening in the parapet. Terraces 1.6 m deep. The cornices are cut back over the flights; a way .8 m wide stays free along the edge.")
    assert "touches it" in about
    return about, tg, [{**layers[0], "shapes": sh}]
def stepwell_corner():
    from sh34 import SS, SS_L, SS_D, SS_J
    T = [SS, "#bc9a75", "#ccab85"]; N = 5.6                  # N: where the next side piece begins, on both arms
    lev = [(0, 2.4, 1.6), (2.4, 4.8, 0), (4.8, 7.2, -1.6)]   # as stepwell_side: foot, top, face
    ell = lambda n, x0, y0, y1, z0, z1, c: [bx(n, x0, N, y0, y1, z0, z1, c), bx(n+"_", z0, z1, y0, y1, x0, N, c)]     # a straight bar on both arms
    body, cuts, arms, trim = [], [], [], []                  # cuts and arms: drawn on the arm along x, mirrored over x = z
    for i, (y0, y1, zf) in enumerate(lev):
        body += ell(f"block{i}", -2.6, y0, y1, -2.6, zf, T[i])
        xs = [N-1-2*j for j in range(int((N-zf+.01)//2))]; xe = xs[-1]-1
        cuts += [pointed("p", .62, y0+1.30, .80, y0+.16, 1.4, SS_J, x=x, z=zf) for x in xs]
        rim = [pointed("o", .72, y0+1.30, .93, y0+.16, .12, SS_L, z=zf), pointed("i", .62, y0+1.30, .80, y0, .5, SS_L, z=zf, mode="sub")]
        col = [bx("s", -.09, .09, y0+.1, y0+1.35, zf-.36, zf-.14, SS_L), bx("c", -.17, .17, y0+1.25, y0+1.42, zf-.42, zf-.08, SS_L), bx("beam", -.66, .66, y0+1.41, y0+1.55, zf-.36, zf-.14, SS_L)]
        arms += [grp(f"bay{i}_{j}", [grp("rim", rim), *col], at=[x, 0, 0]) for j, x in enumerate(xs)]
        arms += [bx(f"pier{i}_{j}", x-.10, x+.10, y0, y1-.2, zf-.05, zf+.10, SS_L) for j, x in enumerate([x-1 for x in xs if x-1-zf > .15])]
        arms += [bx(f"end{i}", N-.10, N, y0, y1-.2, zf-.05, zf+.10, SS_L)]
        trim += [bx(f"nook{i}", zf-.1, zf+.24, y0, y1-.2, zf-.1, zf+.24, SS_L), *ell(f"corn{i}", zf-.3, y1-.22, y1, zf-.3, zf+.20, SS_L), *ell(f"corn_low{i}", zf-.3, y1-.34, y1-.21, zf-.3, zf+.10, SS_D)]
        w = xe-zf                                            # plain wall left between the last bay and the corner: a lamp niche
        if w > .8:
            cuts += [pointed("n", .22, y0+1.25, .30, y0+.80, .5, SS_J, x=(xe+zf)/2+.10, z=zf)]
            arms += [grp(f"lampf{i}", [pointed("o", .30, y0+1.25, .40, y0+.70, .10, SS_L, x=(xe+zf)/2+.10, z=zf), pointed("i", .22, y0+1.25, .30, y0+.80, 1, SS_L, x=(xe+zf)/2+.10, z=zf, mode="sub")])]
    clear, steps, posts, gate = flights(N, T, SS_L, low=True)
    par = [grp("par", [*ell("w", -1.86, 7.19, 7.9, -1.86, -1.62, SS), two_faces("holes", [pointed("p", .12, 7.55, .18, 7.34, .6, SS_J, x=N-.25-.5*j, z=-1.74) for j in range(2, 13)], inner=True, mode="sub")]), *ell("cap", -1.90, 7.88, 8.0, -1.90, -1.58, SS_L)]
    par = grp("Parapet", par+[two_faces("gate", gate, inner=True, mode="sub")])
    # floor of the well with a kerbed pool, let into the corner
    a, b = 3.6, 5.1
    floor = [bx("fl", -1, N, 0, .14, -1, N, T[1]), bx("k0", a-.34, b+.34, .02, .28, a-.34, b+.34, SS_D), bx("k1", a-.18, b+.18, .27, .54, a-.18, b+.18, SS_L), bx("pool", a, b, .08, 2, a, b, SS_J, mode="sub")]
    sm = dict(mode="seam", blend=.014); c0 = (N-2.6)/2           # block joints, five courses to a terrace, right round
    body += [box("beds", [c0, 3.6, c0], [12, .006, 12], SS_J, repeat=lin(1, 14, 1, 0, .48, 0), **sm)]
    for t, o in (("a", 0), ("b", .41)):
        y = 3.6+(.24 if o else -.24)
        body += [box("hx"+t, [c0+o, y, c0], [.006, .48, 12], SS_J, repeat=lin(9, 7, 1, .82, .96, 0), **sm), box("hz"+t, [c0, y, c0+o], [12, .48, .006], SS_J, repeat=lin(1, 7, 9, 0, .96, .82), **sm)]
    sh = [grp("Body", body+[two_faces("Cuts", cuts, inner=True, mode="sub")]), *trim, two_faces("Arms", arms, inner=True), two_faces("Clear", clear, inner=True, mode="sub"), par, two_faces("Flights", steps+posts, inner=True)]
    about = ("Mass: the inner corner of a stepwell, 8.2 x 8.2 m in plan and 8 m high. Both arms carry the exact section of the straight side piece (three terraces 2.4 m high, niches on 2 m centres, cornices, parapet). The arms end flat at x 4.1 and z 4.1: a side piece goes on with its origin at (8.1, 0, -1.5), another, turned 90 degrees to face +x, at (-1.5, 0, 8.1). The flights lie against the walls and fall from the joint towards the corner, so that with the neighbour's flight they form one of the zigzag points; each top step, .84 m wide, is level with the terrace above and touches it, the highest one at an opening in the parapet, the lowest flight ends beside the pool. The cornices are cut back over the flights; a way .8 m wide stays free along the edge of each terrace. Joints: seams. Added: corner piers, lamp niches, a low floor with a kerbed pool. One arm is built and mirrored over the diagonal.")
    tg = tags("stepwell", ["stepwell corner", "baori", "vav", "stepped tank", "terraced well", "step well"], "ground", {"Stone": M("sandstone", finish=["carved"], hollow=True)}, setting=["town", "temple", "village"], sockets={"pool": {"for": "water", "at": R([(a+b)/2-1.5, .42, (a+b)/2-1.5]), "size": r4(b-a)}})
    return about, tg, [L("Stone", [grp("Corner", sh+floor, at=[-1.5, 0, -1.5])], .8)]

def ghat_pavilion():
    from sh34 import SS, SS_L, SS_D, SS_J
    T = [SS, "#bc9a75", "#cfae88"]; C, E, D = "#c9a783", "#dbbe99", "#a58664"; W, X, F, rise, run, n = 4.0, 2.6, .90, .26, .38, 12; top = n*rise
    sh = []
    for k in range(n):                                       # the ghat's own steps, seen on both sides of the platform
        z1 = 2.6-run*k
        sh += [bx(f"s{k}", -W, W, rise*k, rise*(k+1), -2.6, z1, T[k % 3]), bx(f"nose{k}", -W, W, rise*(k+1)-.07, rise*(k+1)+.012, z1-.10, z1+.05, SS_L)]
    sh.append(grp("joints", [box("j", [3.32, 1.6, 0], [.022, 4.0, 6], SS_J, mirror="x")], mode="seam", blend=.022))
    # platform of ashlar
    pl = [bx("p", -X, X, 0, top-.16, -2.6, F, SS)]; sm = dict(mode="seam", blend=.018)
    pl += [bx(f"tone{i}", x0, x1, .1+.52*r, .1+.52*(r+1), F-.2, F+.006, c, mirror="x") for i, (r, x0, x1, c) in enumerate(((0, 1.3, 2.17, T[1]), (2, 2.17, 2.6, T[2]), (4, 1.3, 2.17, T[2]), (3, 1.73, 2.6, T[1])))]
    pl += [box("beds", [0, 1.40, 0], [12, .006, 12], SS_J, repeat=lin(1, 6, 1, 0, .52, 0), **sm), box("ha", [0, 1.40, 0], [.006, .52, 12], SS_J, repeat=lin(5, 3, 1, .867, 1.04, 0), **sm), box("hb", [0, 1.40, 0], [.006, .52, 12], SS_J, repeat=lin(6, 2, 1, .867, 1.04, 0), **sm), box("hs", [0, 1.40, -.85], [12, .52, .006], SS_J, repeat=lin(1, 3, 4, 0, 1.04, .867), **sm)]
    pl.append(grp("shrines", [cusped("n", .30, 2.10, .38, 1.52, 2, .56, SS_J, x=1.80, z=F)], mode="sub", mirror="x"))
    sh += [grp("Platform", pl), bx("plat_foot", -X-.08, X+.08, 0, .16, -2.6, F+.10, SS_D), bx("plat_lip", -X-.09, X+.09, top-.17, top+.012, -2.6, F+.10, SS_L), bx("plat_under", -X-.04, X+.04, top-.27, top-.16, -2.6, F+.05, SS_D),
           grp("shrine_frames", [grp("f", [cusped("o", .39, 2.10, .49, 1.45, 2, .12, SS_L, x=1.80, z=F), cusped("i", .30, 2.10, .38, 1.52, 2, 1, SS_L, x=1.80, z=F, mode="sub")]), bx("sill", 1.32, 2.28, 1.36, 1.47, F-.1, F+.16, SS_L)], mirror="x")]
    # middle flight standing out into the river
    fl = []
    for k in range(n-1):
        z1 = F+run*(n-1-k); fl += [bx(f"m{k}", -1.0, 1.0, rise*k, rise*(k+1), F-.1, z1, T[(k+1) % 3]), bx(f"mn{k}", -1.0, 1.0, rise*(k+1)-.07, rise*(k+1)+.012, z1-.10, z1+.05, SS_L)]
    zp = F+run*(n-1)-.55
    pier = [sq("a", 0, .20, .30, SS_D, 0), sq("b", .19, 1.02, .24, SS, 0), sq("c", 1.0, 1.10, .30, SS_L, 0), octa("d", 1.09, 1.20, .22, SS), turned("bud", [(0, 1.19), (.14, 1.195), (.13, 1.22), (.205, 1.30), (.215, 1.38), (.16, 1.50), (.07, 1.58), (.04, 1.64), (.055, 1.68), (0, 1.73)], SS_L)]
    sh += [*fl, grp("piers", [grp("p", pier, at=R([1.23, 0, zp]))], mirror="x")]
    # pavilion: 4 x 2 columns
    f = top+.30; hc = NUDGE.get("ghat", 2.45); t = f+hc; x0, zf, zb = 2.05, .40, -2.10; zc = (zf+zb)/2; hz = (zf-zb)/2; px = 2*x0/3; u = .90
    q = [post_col("c0", x0, f-.01, t, hz, .14, C, E), post_col("c1", px/2, f-.01, t, hz, .14, C, E),
         seg("a0", [lintel("l", px+.01, t-.02, t+u, px/2-.21, t+.02, .60, .17, C, E, 3)], [0, 0, hz]), seg("a1", [lintel("l", px+.01, t-.02, t+u, px/2-.21, t+.02, .60, .17, C, E, 3)], [px, 0, hz]),
         seg("s", [lintel("l", 2*hz+.01, t-.38, t+u, .86, t-.35, .93, .17, C, E, 4)], [x0, 0, 0], 90),
         bx("corner", x0-.14, x0+.14, t-.02, t+u, hz-.14, hz+.14, E), bx("strip", px/2-.09, px/2+.09, t-.02, t+u, hz, hz+.13, E)]
    q += [grp(f"br{i}", [bx("a", -.06, .06, t+u-.24, t+u, 0, .32, C), bx("b", -.05, .05, t+u-.10, t+u+.04, 0, .56, E)], at=R([x, 0, hz])) for i, x in enumerate((px/2, x0-.03))]+[grp("brs", [bx("a", 0, .32, t+u-.24, t+u, -.06, .06, C), bx("b", 0, .56, t+u-.10, t+u+.04, -.05, .05, E)], at=R([x0, 0, hz-.03]))]
    y = t+u
    pav = [bx("base0", -x0-.32, x0+.32, top, top+.09, -hz-.32, hz+.32, D), bx("base1", -x0-.26, x0+.26, top+.08, f-.07, -hz-.26, hz+.26, C), bx("base2", -x0-.33, x0+.33, f-.08, f, -hz-.33, hz+.33, E), grp("bays", q, mirror="xz"),
           bx("beam", -x0-.17, x0+.17, y-.03, y+.12, -hz-.17, hz+.17, E),
           grp("eave", [hood("h", y+.02, x0+.10, hz+.10, .78, .32, .07, "#c99f7c", E), box("j", [0, y, 0], [.004, 2, 12], SS_J, repeat=lin(7, 1, 1, .85, 0, 0), **sm), box("jz", [0, y, 0], [12, 2, .004], SS_J, repeat=lin(1, 1, 5, 0, 0, .85), **sm)]),
           grp("attic", [bx("o", -x0-.10, x0+.10, y+.28, y+.76, -hz-.10, hz+.10, C), bx("i", -x0+.12, x0-.12, y+.48, y+2, -hz+.12, hz-.12, D, mode="sub"),
                         grp("pn", [box("f", [0, y+.57, hz+.10], [.44, .20, .06], D, repeat=lin(7, 1, 1, .58, 0, 0), mirror="z"), box("s", [x0+.10, y+.57, 0], [.06, .20, .44], D, repeat=lin(1, 1, 4, 0, 0, .58), mirror="x")], mode="sub")]),
           grp("coping", [bx("o", -x0-.18, x0+.18, y+.75, y+.86, -hz-.18, hz+.18, E), bx("i", -x0+.08, x0-.08, y, y+2, -hz+.08, hz-.08, E, mode="sub")]), bx("att_foot", -x0-.16, x0+.16, y+.30, y+.40, -hz-.16, hz+.16, E)]
    sh.append(grp("Pavilion", pav, at=R([0, 0, zc])))
    about = ("Mass: an 8 m stretch of the river steps (the ghat's own twelve steps, rise .26, run .38, top at 3.12 m, back flat at z -2.6) with an ashlar platform standing out over them in the middle, and from it a flight of eleven more steps down into the river. On the platform an open flat-roofed pavilion of 4 x 2 columns with cusped arches, a sloping stone eave on brackets and a low panelled attic. Cut: two small shrine niches in the platform. Added: two bud piers at the foot of the flight. The sides are flat at x +-4: the ghat steps go on there with their origin at x +-6.5. Mirror symmetric in x.")
    return about, tags("pavilion", ["ghat pavilion", "bathing pavilion", "river steps", "ghat", "riverside shelter", "bathing ghat"], "ground", {"Stone": M("sandstone", finish=["carved"], hollow=True)}, setting=["town", "temple", "village"]), [L("Stone", sh, .85)]

def eighth(n, shapes, **k):
    """Shapes drawn on the right half of the front (0 < x < z), mirrored to all four sides of a square plan."""
    return grp(n, [two_faces("f", shapes)], mirror="xz", **k)
def rath_chariot():
    from he46 import flower
    from fantasy_kit import wheel
    W, WD, WL, WR = TEAK, TEAK_D, TEAK_L, "#8f3a2a"; RD, YL, GD, GN = "#a8362a", "#dba23a", "#c08a2c", "#2f6a55"
    wd, cl, br = [], [], []
    # ---- undercarriage: two axles under long beams, cross beams, a draw beam in front
    R0, xw, zw = 1.16, 1.80, 1.30
    wd += [grp("axles", [cyl("a", [0, R0, zw], .095, 2*xw+.10, WD, axis="x"), bx("bed", -1.42, 1.42, R0-.13, R0+.16, zw-.15, zw+.15, W)], mirror="z"),
           grp("beams", [bx("long", .80, 1.12, R0+.12, R0+.44, -2.35, 2.35, WD), bx("nose", .77, 1.15, R0+.09, R0+.47, 2.28, 2.40, WL)], mirror="xz"), box("cross", [0, R0+.30, 0], [2.6, .22, .20], W, repeat=lin(1, 1, 5, 0, 0, .95)),
           bx("draw", -1.30, 1.30, R0+.14, R0+.38, 2.40, 2.62, W)]
    br += [grp("draw_rings", [ringz("r", .70, R0+.12, .15, .095, 2.60, 2.67, BRASS), disc("p", .70, R0+.26, .10, 2.55, 2.68, BRASS, round=.3)], mirror="x"), grp("caps", [cyl("c", [1.36, R0+.26, 2.51], .16, .10, BRASS, axis="x", round=.3)], mirror="x")]
    # ---- carved body: it stays between the wheels, then steps out over them
    y = R0+.42
    wd += [sq("b0", y, y+.12, 1.36, WD, 0), sq("b1", y+.11, y+.62, 1.28, W, 0), sq("b2", y+.61, y+.72, 1.37, WL, 0), sq("b3", y+.71, y+.82, 1.46, WR, 0)]
    wd += [eighth("panels", [bx("f0", -.27, .27, y+.18, y+.55, 1.2, 1.32, WD), bx("f1", .35, .89, y+.18, y+.55, 1.2, 1.32, WD), flower("r0", 0, y+.365, .15, YL, WR, 8, 1.33, .06), flower("r1", .62, y+.365, .15, YL, WR, 8, 1.33, .06), bx("pil", .97, 1.24, y+.10, y+.64, 1.2, 1.34, WL), box("dia", [1.105, y+.37, 1.34], [.13, .13, .05], YL, rotate=[0, 0, 45])])]
    y1 = y+.82                                               # 2.26: above the wheels
    wd += [grp("corbels", [box("cx", [0, y1+.10, 0], [.13, .22, 3.84], WD, repeat=lin(8, 1, 1, .47, 0, 0)), box("cz", [0, y1+.10, 0], [3.84, .22, .13], WD, repeat=lin(1, 1, 8, 0, 0, .47))]), sq("c0", y1-.02, y1+.12, 1.66, W, 0),
           sq("c1", y1+.18, y1+.30, 1.98, WR, 0), sq("deck", y1+.29, y1+.40, 2.10, WL, 0), box("dj", [0, y1+.40, 0], [.004, .3, 4.0], WD, mode="add")]
    wd[-1] = grp("deck_line", [box("teeth", [0, y1+.24, 0], [.10, .07, 4.02], YL, repeat=lin(19, 1, 1, .21, 0, 0)), box("teeth2", [0, y1+.24, 0], [4.02, .07, .10], YL, repeat=lin(1, 1, 19, 0, 0, .21))])
    d = y1+.40                                               # 2.66 deck
    rail = eighth("r", [bx("low", -2.0, 2.0, d+.06, d+.13, 1.88, 1.98, WL), bx("top", -2.0, 2.0, d+.54, d+.62, 1.85, 2.01, WL), cyl("bal", [0, d+.33, 1.93], .040, .44, WR, repeat=lin(17, 1, 1, .225, 0, 0)), ball("belly", [0, d+.30, 1.93], [.11, .16, .11], YL, repeat=lin(17, 1, 1, .225, 0, 0)), bx("post", 1.84, 2.02, d-.02, d+.70, 1.84, 2.02, W), turned("pb", [(0, d), (.01, d+.01), (0, d+.02)], W)])
    rail["children"][0]["children"][0]["children"][0]["children"].pop()
    wd += [grp("Rail", [rail, bx("gate", -.48, .48, d+.02, d+1, 1.5, 2.5, W, mode="sub")]), grp("newels", [bx("n", .44, .60, d-.02, d+.72, 1.85, 2.01, W), bud("b", d+.71, .09, .20, YL, z=1.93, x=.52)], mirror="x"), grp("corner_buds", [bud("b", d+.69, .10, .22, YL, z=1.93, x=1.93)], mirror="xz")]
    # ---- open shrine: 4 x 4 posts, cusped arches, an empty throne
    h = 1.42; t = d+1.62; k = 2*h/3
    wd += [eighth("shrine", [post_col("c0", h, d-.01, t, h, .085, WR, YL), post_col("c1", k/2, d-.01, t, h, .075, WR, YL), seg("a0", [lintel("l", k+.01, t-.34, t+.34, k/2-.14, t-.32, .40, .10, W, YL, 2, .035)], [0, 0, h]), seg("a1", [lintel("l", k+.01, t-.34, t+.34, k/2-.14, t-.32, .40, .10, W, YL, 2, .035)], [k, 0, h]),
                              bx("cn", h-.10, h+.10, t-.03, t+.34, h-.10, h+.10, WL)]), sq("ceiling", t+.24, t+.42, h+.16, WD, 0),
           sq("th0", d-.01, d+.16, .78, WD, 0), sq("th1", d+.15, d+.42, .66, WR, 0), sq("th2", d+.41, d+.52, .74, WL, 0)]
    br += [grp("throne", [ball("lp", [0, d+.52, 0], [.20, .10, .30], BRASS, repeat=rad(14, .46)), cyl("seat", [0, d+.54, 0], .48, .10, BRASS, round=.3)])]
    # ---- cloth tower: puffed tiers of gathered stripes on wooden frames, each with a scalloped valance
    def tier(i, yb, B, H, n, val):
        p = 2*B/n; e = .035; mr = n//4 if n//4 % 2 else n//4+1; my = mr+1      # red flaps on the axis, yellow ones between
        roll = lambda nm, c, m: {"name": nm, "brush": "cylinder", "at": R([0, yb, 0]), "size": R([2*(H+e), p*.96, 2*(B+e)]), "color": c, "round": .5, "blend": 0, "rotate": [0, 0, 90], "repeat": {"linear": [1, m, 1], "steps": R([0, 2*p, 0])}}
        return eighth(f"tier{i}", [grp("t", [S("cylinder", "v", R([0, yb, 0]), R([2*H, 2*B+1, 2*B]), YL, axis="x"), roll("red", RD, n//2+1), roll("yel", YL, n//2), bx("flat", -9, 9, yb-9, yb, -9, 9, YL, mode="sub")]),
                                   bx("band", -B-.05, B+.05, yb-.10, yb+.05, B-.12, B+.075, GN),
                                   box("flap", [0, yb-.10-val*.30, B+.02], R([p*1.94, val*.62, .06]), RD, repeat=lin(mr, 1, 1, r4(4*p), 0, 0)), turnrep("lobe", [0, yb-.10-val*.60, B+.02], p*1.94, .06, RD, mr, 1, 4*p, 1),
                                   box("flap_y", [0, yb-.10-val*.30, B+.015], R([p*1.98, val*.62, .055]), YL, repeat=lin(my, 1, 1, r4(4*p), 0, 0)), turnrep("lobe_y", [0, yb-.10-val*.60, B+.015], p*1.98, .055, YL, my, 1, 4*p, 1),
                                   ball("tassel", [0, yb-.12-val*.60-p, B+.02], [.07, .13, .07], GD, repeat=lin(n//2+1, 1, 1, r4(2*p), 0, 0))])
    T = [(t+.62, 2.02, 1.20, 20, .34), (t+1.50, 1.46, 1.02, 16, .26), (t+2.26, 1.02, .88, 12, .20)]
    cl += [tier(i, *q) for i, q in enumerate(T)]
    wd += [sq("fr0", t+.36, t+.60, 1.92, W, 0)]
    yt = T[2][0]+.64
    cl += [turned("neck", [(0, yt-.2), (.72, yt-.19), (.72, yt+.02), (.60, yt+.07), (0, yt+.08)], GN), dome("dome", yt+.05, .98, .74, 16, RD, YL, mid=.34), grp("hem", [ball("p", [0, yt-.12, 0], [.20, .24, .07], YL, repeat=rad(18, .72))])]
    k0 = yt+.99
    br += [lotus_cap("cap", k0-.06, .34, .12, 12, BRASS, "#b98f3c"), kalash(k0+.08, 1.05)]
    # hanging side cloths tied back at the corner posts
    cl += [eighth("drapes", [spl("dr", [(h-.13, t+.30, h+.10, .10), (h-.17, t-.10, h+.11, .095), (h-.11, t-.55, h+.10, .055), (h-.13, t-.95, h+.10, .085), (h-.12, t-1.22, h+.10, .10)], YL), ball("tie", [h-.11, t-.55, h+.10], [.16, .09, .16], RD)])]
    layers = [L("Wood", wd, .7), L("Cloth", cl, .9), L("Brass", br, .3, 1)]; parts = {}; lt = {"Wood": M("teak", finish=["carved", "painted"]), "Cloth": M("cotton", hollow=True), "Brass": M("brass", hollow=True)}
    for nm, sx, sz in (("front_l", -1, 1), ("front_r", 1, 1), ("back_l", -1, -1), ("back_r", 1, -1)):
        a, b = wheel("wheel", R([sx*xw, R0, sz*zw]), R0, .24, 12, True, WR, "#565a5f")
        for q in a["children"]:
            if q["name"] == "spokes": q["children"][0].update(color=YL, size=[.12, .81, .15])
            if q["name"] == "hub": q["color"] = YL
        layers += [L("Wood_wheel_"+nm, [a], .7), L("Metal_wheel_"+nm, [b], .5, 1)]; lt["Wood_wheel_"+nm] = M("teak", finish=["painted"]); lt["Metal_wheel_"+nm] = M("iron")
        parts["wheel_"+nm] = {"layers": ["Wood_wheel_"+nm, "Metal_wheel_"+nm], "joint": "spin", "pivot": R([sx*xw, R0, sz*zw]), "axis": [1, 0, 0]}
    about = ("Mass: a temple procession chariot of painted teak, 4.3 m square and 9.2 m high. Two axles under long beams carry a carved body that stays between the wheels and steps out over them on corbels to a railed deck; on it an open shrine of posts and cusped arches with an empty lotus throne; above it a tower of three puffed tiers of gathered red and yellow cloth, each on a green band with a scalloped valance and tassels, and a ribbed cloth dome with a brass pot finial. Built as one eighth of the square plan and mirrored to all sides; stripes, balusters, corbels and flaps are repeats. Four spoked wheels with iron tyres spin; brass rings on the draw beam take the ropes.")
    return about, tags("chariot", ["temple chariot", "rath", "ratha", "temple car", "juggernaut", "festival chariot"], "ground", lt, setting=["temple", "town"], parts=parts), layers

# ================================================================
IA = "indian/architecture/"
TYPES = {"gate_fort": IA+"gates", "gate_chhatris": IA+"gates", "palace_pavilion": IA+"buildings", "haveli": IA+"buildings", "stepwell_corner": IA+"town", "stepwell_side": IA+"town", "ghat_pavilion": IA+"town", "rath_chariot": "indian/props/vehicles"}
NUM = {"stepwell_corner": "c02", "stepwell_side": "c02"}      # the first corner, c01, had its flights standing free
def main(args):
    for t in args or [q for q in TYPES if q in globals()]:
        about, tg, layers = globals()[t]()
        d = ROOT/TYPES[t]/t/"candidates"/f"{NUM.get(t, 'c01')}.json"; d.parent.mkdir(exist_ok=True)
        json.dump(clean({"about": about, "tags": tg, "layers": layers}), open(d, "w"), indent=1); print(t, sum(count(x) for l in layers for x in l["shapes"]), end="; ")
    print()
if __name__ == "__main__": main(sys.argv[1:])
