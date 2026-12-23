"""Fantasy batch FA13: flagstone, cobble, herringbone and rosette floors, trapdoor, floor grate, well ring.  python tools/designs/fa_13.py [id ...]"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT/"tools"))
from fantasy_kit import *

MORTAR = "#55503f"
BED = box("bed", [0, .0425, 0], [2, .085, 2], MORTAR)


def clip(n, kids):
    """Cut to the 2 x 2 tile: what crosses an edge comes back from the other side (the caller emits both)."""
    return grp(n, kids+[box("tile", [0, .5, 0], [2, 1, 2], STONE_D, mode="intersect")])


def split(a, b, h=1.0, m=.012):
    """Interval a..b on a wrapping axis -h..h: the pieces inside, each `m` past the border so the clip leaves a flat face there.
    Little overshoot: the size gate measures every shape, clipped or not."""
    return [(p, q) for p, q in ((max(a+s, -h-m), min(b+s, h+m)) for s in (-2*h, 0, 2*h)) if q-p > 3*m]


def stone(n, x, z, w, d, top, c, rnd=.25, y0=.05, **k):
    return box(n, [x, (y0+top)/2, z], [w, top-y0, d], c, round=rnd, **k)


def chip(n, x, y, z, s, c=STONE_D):
    """A broken corner or edge: a tilted cube bitten out."""
    return box(n, [x, y, z], [s, s, s], c, rotate=[35, 45, 30], mode="sub")


def crack(n, pts, top, c=MORTAR):
    out = []
    for i, ((x0, z0), (x1, z1)) in enumerate(zip(pts, pts[1:])):
        out.append(box(f"{n}{i}", [(x0+x1)/2, top, (z0+z1)/2], [math.hypot(x1-x0, z1-z0)+.008, .03, .011], c, rotate=[0, math.degrees(math.atan2(z0-z1, x1-x0)), 0], mode="sub"))
    return out


def floor_flagstone():
    U = .25   # layout on a wrapping 8 x 8 grid: (col, row, width, depth)
    # rows of slabs, each row shifted by its own amount so no joint runs straight across and edge slabs wrap
    cells = []
    for row, (z, d, shift, widths) in enumerate([(1, 3, 1, (3, 2, 3)), (4, 2, 3, (2, 3, 1, 2)), (6, 3, 6, (3, 3, 2))]):
        x = shift
        for i, w in enumerate(widths):
            if (row, i) in ((0, 1), (2, 0)): cells += [(x % 8, z % 8, w, 1), (x % 8, (z+1) % 8, w, d-1)]     # a split pair of small ones
            else: cells.append((x % 8, z % 8, w, d))
            x += w
    used = [((x+i) % 8, (z+j) % 8) for x, z, w, d in cells for i in range(w) for j in range(d)]
    assert len(used) == 64 == len(set(used)), "layout must cover the torus once"
    r = random.Random(4); out = []
    for k, (x, z, w, d) in enumerate(cells):
        top = .116 if k == 4 else .15-r.uniform(0, .01); c = r.choice([STONE, STONE, STONE_L, STONE_D, "#a49c86"])
        gx, gz = r.uniform(.016, .028), r.uniform(.016, .028); yaw = r.uniform(-.5, .5)
        cx, cz = -1+(x+w/2)*U, -1+(z+d/2)*U
        for i, (x0, x1) in enumerate(split(cx-w*U/2+gx/2, cx+w*U/2-gx/2)):
            for j, (z0, z1) in enumerate(split(cz-d*U/2+gz/2, cz+d*U/2-gz/2)):
                out.append(stone(f"slab{k}_{i}{j}", (x0+x1)/2, (z0+z1)/2, x1-x0, z1-z0, top, c, rnd=.22, rotate=[0, yaw if max(x1-x0, z1-z0) == 0 else 0, 0]))
    out += crack("crack_a", [(-.93, -.55), (-.72, -.62), (-.6, -.5), (-.4, -.53)], .15)
    out += crack("crack_b", [(.3, .28), (.36, .5), (.27, .66), (.34, .9)], .15)
    return "Flagstone tile 2x2x.15: big and small slabs on a wrapping grid (edge slabs continue on the far side), one sunk, two cracked.", [
        L("Stone", [BED, clip("Slabs", out)])]


def floor_cobble():
    r = random.Random(11); unit = []
    for row in range(5):
        ws = [r.uniform(.8, 1.2) for _ in range(5)]; k = 1/sum(ws); x = -.5+r.uniform(-.08, .08); z = -.4+row*.2
        for j, w in enumerate(ws):
            w *= k; g = r.uniform(.018, .03); d = .2-r.uniform(.018, .03); top = .15-r.uniform(0, .016); c = r.choice([STONE, STONE, STONE_L, STONE_D])
            zz = z+r.uniform(-.006, .006); yaw = r.uniform(-2, 2); pieces = split(x+g/2, x+w-g/2, h=.5, m=.02)
            for i, (a, b) in enumerate(pieces):
                unit.append(stone(f"sett{row}_{j}_{i}", (a+b)/2, zz, b-a, d, top-(.01 if b-a < .1 else 0), c, rnd=.5, rotate=[0, yaw if len(pieces) == 1 and abs(x+w/2) < .35 else 0, 0]))
            x += w
    setts = grp("unit", unit, repeat=lin(2, 1, 2, 1, 0, 1))       # 1 m pattern wrapping on itself, so it repeats over the tile edges
    sunk = [stone("sunk", .31, -.2, .21, .2, .2, STONE_D, y0=.126, rnd=.2, mode="sub")]     # one sett trodden down
    return "Cobbled tile 2x2x.15: rounded setts in staggered rows of uneven width, a 1 m pattern repeated and clipped, one sunk sett.", [
        L("Stone", [BED, clip("Setts", [setts]+sunk)])]


def floor_herringbone():
    W = 2/(12*math.sqrt(2)); q = math.sqrt(.5)*W; A, B, C, M = "#99604a", "#a96f52", "#86503e", "#4a4038"
    world = lambda u, v: (q*(u+v), q*(v-u))                 # brick frame (in brick widths, turned 45) -> tile
    bricks = [(u+a+3*b, v+a-3*b, w, h) for u, v, w, h in ((0, 0, 3, 1), (3, -2, 1, 3)) for a in range(-14, 15) for b in range(-5, 6)]
    edges = set()
    for u, v, w, h in bricks:
        edges |= {(0, v+t, u+i) for t in (0, h) for i in range(w)} | {(1, u+t, v+i) for t in (0, w) for i in range(h)}
    lim = 1.006; cuts = []
    for ax, line in sorted({(e[0], e[1]) for e in edges}):
        run = sorted(e[2] for e in edges if e[:2] == (ax, line)); start = prev = run[0]
        for i in run[1:]+[None]:
            if i == prev+1 if i is not None else False: prev = i; continue
            p0, p1 = [world(t, line) if ax == 0 else world(line, t) for t in (start, prev+1)]
            d = (p1[0]-p0[0], p1[1]-p0[1]); t0, t1 = 0, 1
            for c in (0, 1):
                lo, hi = sorted(((-lim-p0[c])/d[c], (lim-p0[c])/d[c])); t0, t1 = max(t0, lo), min(t1, hi)
            if (t1-t0)*math.hypot(*d) > .02:
                x, z = p0[0]+d[0]*(t0+t1)/2, p0[1]+d[1]*(t0+t1)/2
                cuts.append(box(f"joint{len(cuts)}", [x, .154, z], [(t1-t0)*math.hypot(*d), .04, .012], M, rotate=[0, 45 if ax == 0 else -45, 0]))
            start = prev = i
    rows = {}
    for c in cuts:
        rows.setdefault((round(c["size"][0], 4), c["rotate"][1], round(c["at"][2], 4)), []).append(c)
    cuts = []
    for row in rows.values():                       # equal runs 1/6 m apart along x: one repeat
        row.sort(key=lambda c: c["at"][0])
        while row:
            n = 1
            while n < len(row) and abs(row[n]["at"][0]-row[0]["at"][0]-n/6) < 1e-4: n += 1
            c = row[0]; x, y, z = c["at"]
            cuts.append(box(c["name"], [x+(n-1)/12, y, z], c["size"], M, rotate=c["rotate"], **({"repeat": lin(n, 1, 1, 1/6)} if n > 1 else {})))
            row = row[n:]
    r = random.Random(6)
    inside = [b for b in bricks if max(abs(c) for c in world(b[0]+b[2]/2, b[1]+b[3]/2)) < .82]
    def on(n, b, y0, y1, c, grow=-.012, **k):
        x, z = world(b[0]+b[2]/2, b[1]+b[3]/2)
        return box(n, [x, (y0+y1)/2, z], [b[2]*W+grow, y1-y0, b[3]*W+grow], c, rotate=[0, 45, 0], **k)
    pick = r.sample(inside, 22); tone = [B, C, "#b58063"]
    high = [on(f"high{i}", b, .1, .149+h, tone[i % 3], grow=0) for i, (b, h) in enumerate(zip(pick[:6], (.008, .012, .015, .009, .011, .013)))]
    flat = [on(f"tone{i}", b, .1, .1492, tone[i % 3], grow=0) for i, b in enumerate(pick[6:14])]
    low = [on(f"low{i}", b, .149-h, .19, tone[(i+1) % 3], mode="sub") for i, (b, h) in enumerate(zip(pick[14:20], (.008, .01, .015, .009, .013, .011)))]
    gone = on("missing", pick[20], .098, .2, M, grow=0, mode="sub")
    x, z = world(pick[21][0]+pick[21][2]/2, pick[21][1]+pick[21][3]/2)
    broken = [box("broken_corner", [x+.1, .15, z-.09], [.13, .08, .13], M, rotate=[8, 20, 6], mode="sub"),
              *crack("break", [(x-.05, z-.05), (x-.01, z+.005), (x+.05, z+.04)], .149)]
    return "Herringbone tile 2x2x.15: 3:1 bricks at 45 degrees, periodic over 2 m, chamfered joints as merged repeated runs; bricks of odd tone, raised or sunk, one broken, one missing.", [
        L("Stone", [box("slab", [0, .0745, 0], [2, .149, 2], A), *high, *flat, grp("Joints", cuts, mode="sub", blend=.006, chamfer=True), *low, gone, *broken], rough=.85)]


def petal(n, a, b, h, y, c, rep, r, yaw=0):
    """Domed almond standing h above y, repeated round the centre: a lens of two arcs clipped by a flat ellipsoid, a centre groove."""
    R = (a*a+b*b)/(2*a)
    body = grp("body", [cyl("arc", [a-R, y+h/2, 0], R, h+.02, c, mirror="x"),
                        ball("dome", [0, y-.012, 0], [2.7*a, 2*(h+.012), 2.25*b], c, mode="intersect")])
    vein = cyl("vein", [0, y+h+.002, 0], a*.11, b*1.25, JOINT, axis="z", round=1, mode="sub")
    return grp(n, [grp(n+"_cell", [body, vein], repeat=rad(rep, r))], rotate=[0, yaw, 0])


def floor_rosette():
    R = 1.2; ri = .97; F = .11                       # F: the sunk field, .04 under the border
    field = [cyl("bed", [0, F/2, 0], ri+.02, F, STONE_D),
             ring("moulding", F-.02, .14, .955, .895, STONE, round=.4),
             petal("petals", .108, .235, .04, F, STONE_L, 12, .455),
             petal("buds", .06, .115, .03, F, STONE_L, 12, .765, yaw=15),
             ring("boss_ring", F-.02, .132, .235, .175, STONE_L, round=.3),
             ball("boss", [0, F-.01, 0], [.25, .1, .25], STONE_L),
             ball("bead", [0, F+.006, 0], [.052, .046, .052], STONE_L, repeat=rad(18, .148))]
    border = [ring("Border", 0, .15, R, ri, STONE, round=.02),
              grp("border_joints", [box("j", [0, .12, 0], [.018, .1, .3], MORTAR)], repeat=rad(18, (R+ri)/2), mode="sub"),
              chip("chip", R*math.sin(.52), .16, R*math.cos(.52), .1), chip("chip2", -R*math.sin(.3), .165, -R*math.cos(.3), .08)]
    border += crack("crack", [(-1.16, .1), (-1.06, .14), (-1.0, .09)], .15)
    return "Rosette floor, 2.4 m round: field sunk .04, 12 domed almond petals and 12 small ones standing out of it, beaded centre boss, inner moulding, 18 border blocks.", [
        L("Stone", field+border)]


def trapdoor():
    r = random.Random(3); H = .65    # half opening
    frame = []
    for i, (x, z, w, d) in enumerate([(-.66, -.825, .68, .35), (.02, -.825, .68, .35), (.68, -.825, .64, .35), (-.62, .825, .76, .35), (.1, .825, .68, .35), (.72, .825, .56, .35),
                                      (-.825, -.325, .35, .65), (-.825, .325, .35, .65), (.825, -.21, .35, .88), (.825, .44, .35, .42)]):
        frame.append(stone(f"flag{i}", x, z, w-.016, d-.016, .15-r.uniform(0, .009), r.choice([STONE, STONE_L, STONE]), y0=0, rnd=.14))
    frame += [box("shaft_floor", [0, .012, 0], [1.34, .024, 1.34], "#24211c")]+crack("crack", [(-.9, -.4), (-.8, -.33), (-.7, -.38), (-.66, -.3)], .15)
    frame += [chip("chip", 1.0, .165, 1.0, .1)]
    wood = [grp("lip", [box("o", [0, .07, 0], [1.32, .13, 1.32], OAK_D, round=.04), box("i", [0, .1, 0], [1.2, .4, 1.2], OAK_D, mode="sub")])]
    pw = .598/4
    for i in range(8):
        x = (i-3.5)*pw+(.004 if i > 3 else -.004)
        wood.append(box(f"plank{i}", [x, .07+r.uniform(-.004, .004), 0], [pw-.008, .09, 1.19], [PLANK, OAK_L, "#7d5a3b"][(i*2+i//3) % 3], round=.1))
    wood += [box("split", [.3, .115, .5], [.006, .02, .24], OAK_D, mode="sub", rotate=[0, 3, 0]), ball("knot", [-.37, .12, .08], [.045, .016, .07], OAK_D, mode="sub"),
             grp("dish", [cyl("d", [.19, .118, 0], .095, .03, OAK_D)], mode="sub", mirror="x")]
    strap = [box("band", [.405, .116, 0], [.5, .024, .085], IRON, round=.1), ball("tip", [.155, .112, 0], [.11, .03, .11], IRON),
             cyl("knuckle", [.65, .128, 0], .022, .17, IRON_L, axis="z", round=.2), box("plate", [.69, .151, 0], [.085, .012, .13], IRON, round=.1),
             grp("nail", [ball("n", [0, .128, 0], [.034, .022, .034], IRON_L)], at=[.4, 0, 0], repeat=lin(3, 1, 1, .17))]
    metal = [grp("Straps", [grp("strap", strap, at=[0, 0, .39]), grp("strap2", strap, at=[0, 0, -.39])], mirror="x"),
             grp("Pulls", [ring("pull", .103, .126, .078, .053, IRON_L, at=[.19, 0, 0], round=.3), box("staple", [.19, .12, -.072], [.05, .024, .04], IRON, round=.2)], mirror="x")]
    return "Trapdoor tile 2x2: flagged frame, oak lip, two leaves of four planks, two strap hinges a leaf, ring pulls sunk in dishes.", [
        L("Stone", frame), L("Wood", wood), L("Metal", metal, .55, .7)]


def drain_grate():
    r = random.Random(5); R_ = "#4d4640"
    st = [box("floor", [0, .008, 0], [1.02, .016, 1.02], "#171511")]
    sides = [(-.3, -.53, .6, .14), (.3, -.53, .6, .14), (-.2, .53, .8, .14), (.4, .53, .4, .14), (-.53, -.1, .14, .72), (-.53, .36, .14, .2), (.53, -.23, .14, .46), (.53, .23, .14, .46)]
    for i, (x, z, w, d) in enumerate(sides):
        st.append(stone(f"kerb{i}", x, z, w-.012, d-.012, .15-r.uniform(0, .006), r.choice([STONE, STONE_L]), y0=0, rnd=.1))
    st += [chip("chip", .6, .165, .6, .09)]+crack("crack", [(.12, .6), (.16, .53), (.11, .46)], .15)
    metal = [grp("frame", [box("o", [0, .085, 0], [.93, .12, .93], R_, round=.04), box("i", [0, .1, 0], [.79, .4, .79], R_, mode="sub")]),
             box("middle", [0, .11, 0], [.82, .064, .07], R_, round=.12),
             grp("bars", [box("bar", [0, .11, .21], [.05, .064, .4], R_, round=.18, mirror="z")], repeat=lin(7, 1, 1, .108)),
             grp("rivets", [ball("rivet", [.43, .145, .43], [.035, .022, .035], IRON_L), ball("rivet_m", [.43, .145, 0], [.035, .022, .035], IRON_L)], mirror="xz")]
    return "Floor grate 1.2 x 1.2: stone kerb, iron frame, two rows of seven bars with a middle rail over a dark shaft.", [
        L("Stone", st), L("Metal", metal, .55, .7)]


def well_ring():
    r = random.Random(8); Ro, Ri = .76, .54
    drum = [ring("wall", 0, .82, Ro, Ri, STONE),
            grp("beds", [ring(f"bed{i}", y-.011, y+.011, 1.0, Ro-.018, JOINT) for i, y in enumerate((.33, .52))]
                        + [ring(f"bed_in{i}", y-.011, y+.011, Ri+.018, .1, JOINT) for i, y in enumerate((.33, .52))], mode="sub")]
    for i, (y, h, n, turn) in enumerate([(.235, .19, 9, 0), (.425, .19, 11, 17), (.605, .17, 10, 5)]):
        drum.append(grp(f"heads{i}", [grp("h", [box("head", [0, y, 0], [.022, h, .26], JOINT)], repeat=rad(n, (Ro+Ri)/2))], rotate=[0, turn, 0], mode="sub"))
    for i in range(9):
        a = r.uniform(0, 360); y, h = r.choice([(.235, .165), (.425, .165), (.605, .145)])
        drum.append(grp(f"proud{i}", [box("b", [0, y, Ro-.035], [r.uniform(.2, .3), h, .1], r.choice([STONE_L, STONE_D, STONE]), round=.5)], rotate=[0, a, 0]))
    def course(n, y0, y1, ro, ri, num, turn, c, rnd):
        return grp(n, [ring("r", y0, y1, ro, ri, c, round=rnd),
                       grp("joints", [grp("j", [box("j", [0, (y0+y1)/2, 0], [.02, y1-y0+.1, ro-ri+.1], JOINT)], repeat=rad(num, (ro+ri)/2))], rotate=[0, turn, 0], mode="sub")])
    foot = course("Foot", 0, .18, .86, .55, 9, 8, STONE_D, .14)
    cope = course("Coping", .68, .86, .85, .51, 11, 0, STONE_L, .18)
    cope["children"] += [chip("chip", .85*math.sin(.3), .875, .85*math.cos(.3), .1, STONE),
                         chip("chip2", -.83, .875, .19, .08, STONE)]
    return "Well ring: hollow coursed drum with proud blocks, wider foot course and coping blocks, a chip or two.", [
        L("Stone", drum+[foot, cope, cyl("floor", [0, .012, 0], Ri+.02, .024, "#171511")])]


ALL = [floor_flagstone, floor_cobble, floor_herringbone, floor_rosette, trapdoor, drain_grate, well_ring]
if __name__ == "__main__":
    want = sys.argv[1:]
    for f in ALL:
        if want and f.__name__ not in want: continue
        d = ROOT/"fantasy/architecture/floors"/f.__name__/"candidates"; d.mkdir(exist_ok=True)
        rec = ROOT/"_scratch/fa13"/(f.__name__+".txt")      # rebuilds overwrite this batch's own candidate
        if rec.exists(): n = rec.read_text().strip()
        else:
            i = 1
            while (d/f"c{i:02d}.json").exists(): i += 1
            n = f"c{i:02d}"; rec.write_text(n)
        about, layers = f()
        json.dump({"about": about, "layers": layers}, open(d/f"{n}.json", "w"), indent=1)
        print(f.__name__, n)
