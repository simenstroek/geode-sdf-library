"""Fantasy batch FA12: spiral, wide, timber, curved, straight and arched stairs, stepped platform.  python tools/designs/fa_12.py [id ...]"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT/"tools"))
from fantasy_kit import *

J = .022   # joint width


def diag(n, R, T, z0, kids, i0=0, count=1, stride=1, **k):
    """`kids` (origin: top front edge of a riser) repeated up a flight: step i has its riser at z0 - i*T and its top at (i+1)*R."""
    a = math.degrees(math.atan2(R, T)); L_ = math.hypot(R, T)*stride; m = i0+stride*(count-1)/2
    return grp(n, [grp("unit", kids, rotate=[-a, 0, 0])], at=[0, (m+1)*R, z0-m*T], rotate=[a, 0, 0], repeat=lin(nz=count, sz=L_), **k)


def treads(n, R, T, W, z0):
    """Nosed step slabs, two or three stones a step, joints staggered between odd and even steps."""
    out = []
    for i0, joints, c in ((0, (-.17, .22), STONE_L), (1, (.05, -.33), "#a39c85")):
        kids = [box("slab", [0, -.045, -T/2+.008], [W, .09, T+.055], c, round=.12)]
        kids += [box(f"joint{j}", [x*W, -.045, -T/2], [J, .2, T+.2], JOINT, mode="sub") for j, x in enumerate(joints)]
        out.append(diag(f"Treads{i0}", R, T, z0, kids, i0=i0, count=(n-i0+1)//2, stride=2))
    return out


def over_steps(n, R, T, W, z0):
    """Cutter: everything above the undersides of the slabs."""
    H = n*R+.6
    return diag("over", R, T, z0, [box("air", [0, H/2-.085, -T/2+.005], [W+.6, H, T+.07], STONE)], count=n, mode="sub")


def wear(R, T, W, z0, spots, chip):
    """Shallow scoops in a few noses and one broken corner."""
    out = [ball(f"worn{j}", [x, (i+1)*R+.008, z0-i*T+.03], [w, .06, .13], STONE_L, mode="sub", blend=.012) for j, (i, x, w) in enumerate(spots)]
    i, s = chip
    return out+[box("chip", [s*(W/2+.012), (i+1)*R+.012, z0-i*T+.05], [.13, .11, .13], STONE_D, mode="sub", rotate=[28, 38*s, 24*s])]


def face(n, w, y0, y1, seed=1, c=JOINT):
    """Cutters for one coursed face in the local x-y plane (z = 0): beds and staggered heads."""
    r = random.Random(seed); m = max(1, round((y1-y0)/.3)); h = (y1-y0)/m; k = []
    for i in range(m):
        if i: k.append(box(f"bed{i}", [0, y0+i*h, 0], [w+.02, .026, .05], c))
        p = max(1, round(w/.55)); s = w/p
        for j in range(p - (0 if i % 2 else 1)):
            x = -w/2+s*(j+(.5 if i % 2 else 1))+r.uniform(-.05, .05)
            k.append(box(f"head{i}_{j}", [x, y0+(i+.5)*h, 0], [.026, h, .05], c))
    return grp(n, k, mode="sub")


def sidewall(n, length, H, t, zc, seed, proud=5):
    """Kit coursed stone running along z, joints on both +-x faces."""
    return grp(n, stone_wall(length, H, t, seed=seed, plinth=0, coping=0, proud=proud), at=[0, 0, zc], rotate=[0, 90, 0])


def flight(n, R, T, W, z0, seed, spots, chip):
    cw = W-.14; H = n*R-.08; back = z0-n*T
    core = grp("Core", [sidewall("Sides", n*T, H, cw, z0-n*T/2, seed), over_steps(n, R, T, W, z0),
                        grp("back", face("back_joints", cw, 0, H, seed)["children"], at=[0, 0, back], mode="sub")])
    return [core]+treads(n, R, T, W, z0)+wear(R, T, W, z0, spots, chip)


def steps_wide():
    return "Six broad worn steps: coursed stepped core, one repeated nosed slab group, worn noses and a broken corner.", [
        L("Stone", flight(6, .16, .31, 2.24, .93, 3, [(0, -.5, .5), (1, .35, .42), (3, -.2, .36), (4, .8, .3)], (1, 1)))]


def stairs_flight():
    return "Straight flight of ten steps, 1.5 m rise, on a solid coursed side.", [
        L("Stone", flight(10, .15, .30, 1.5, 1.5, 7, [(0, -.2, .45), (2, .3, .35), (3, -.3, .3), (6, .1, .4), (8, -.25, .3)], (4, 1)))]


def platform_steps():
    H, R, T = .64, .16, .30
    zf = .2                       # landing front face
    W, D = 2.2, 1.4
    body = grp("Landing", [grp("block", stone_wall(W-.12, H-.08, D-.06, seed=4, plinth=0, coping=0, proud=6), at=[0, 0, zf-D/2+.03]),
                           grp("end_r", face("e", D-.06, 0, H-.08, 5)["children"], at=[W/2-.06, 0, zf-D/2+.03], rotate=[0, 90, 0], mode="sub"),
                           grp("end_l", face("e", D-.06, 0, H-.08, 6)["children"], at=[-W/2+.06, 0, zf-D/2+.03], rotate=[0, 90, 0], mode="sub")])
    top = [box("slab", [0, H-.05, zf-D/2+.015], [W, .1, D+.03], STONE_L, round=.1),
           box("kerb_z", [0, H, zf-D/2+D/2-.25], [W+.1, .05, J], JOINT, mode="sub"), box("kerb_z2", [0, H, zf-D+.25], [W+.1, .05, J], JOINT, mode="sub"),
           box("kerb_x", [W/2-.27, H, zf-D/2], [J, .05, D-.5], JOINT, mode="sub", mirror="x"),
           grp("kerb_cuts", [box("j", [0, H-.04, zf-D/2], [J, .12, D+.1], JOINT)], mode="sub", repeat=lin(nx=3, sx=.62)),
           box("kerb_mid", [0, H-.04, zf-D/2], [W+.1, .12, J], JOINT, mode="sub")]
    # the kerb crosses the middle only: inner flags get their own joints
    inner = [box("flags", [0, H-.04, zf-D/2], [W-.54, .09, D-.5], "#a8a18a"),
             box("row", [0, H, zf-D/2+.03], [W-.54, .05, J], JOINT, mode="sub"),
             box("f1", [-.3, H, zf-.45], [J, .05, .48], JOINT, mode="sub"), box("f2", [.42, H, zf-.45], [J, .05, .48], JOINT, mode="sub"),
             box("f3", [.05, H, zf-D+.45], [J, .05, .48], JOINT, mode="sub"), box("f4", [-.55, H, zf-D+.45], [J, .05, .48], JOINT, mode="sub")]
    top[-3:] = [grp("kerb_cuts", [grp("h", [box("j", [0, H-.04, 0], [J, .12, .27], JOINT)], at=[0, 0, zf-.125], repeat=lin(nx=3, sx=.62)),
                                   grp("h2", [box("j", [0, H-.04, 0], [J, .12, .27], JOINT)], at=[.2, 0, zf-D+.125], repeat=lin(nx=3, sx=.66)),
                                   grp("h3", [box("j", [W/2-.14, H-.04, 0], [.29, .12, J], JOINT, mirror="x")], at=[0, 0, zf-D/2], repeat=lin(nz=2, sz=.46))], mode="sub")]
    short = flight(3, R, T, 1.2, T*3, 9, [(0, .15, .4), (1, -.25, .3)], (0, 1))
    return "Flagged landing with a short stair on its front right corner.", [
        L("Stone", [body, grp("Top", top), grp("Flags", inner),
                    grp("Steps", short, at=[W/2-.6, 0, zf]),
                    ball("top_worn", [-.55, H+.012, zf-.01], [.42, .07, .14], STONE_L, mode="sub", blend=.012),
                    box("top_chip", [-W/2, H, zf], [.14, .12, .14], STONE_D, mode="sub", rotate=[30, -40, -25])])]


def stairs_arch():
    n, R, T = 10, .16, .27
    W, t = 1.2, .24; z0 = 1.95; H = n*R; zl = z0-n*T; zb = -1.95; a = math.degrees(math.atan2(R, T))
    u = (math.cos(math.radians(a)), math.sin(math.radians(a)))       # wall-top normal (y, z)
    ytop = lambda z: R+(z0-z)*R/T+.14
    xw = W/2+t/2-.02; zk = z0-(n-1)*T                                 # zk: where the slope meets the landing parapet
    walls = grp("Walls", [grp("wall", [sidewall("coursed", z0-zb, H+.14, t, (z0+zb)/2, 11, proud=7),
                                        box("slope_cut", [0, ytop(0)+1.5*u[0], 1.5*u[1]], [1, 3, 6.5], STONE_L, mode="sub", rotate=[a, 0, 0])], at=[xw, 0, 0])], mirror="x")
    ln = (z0-zk)/u[0]+.05; zm = (z0+zk)/2
    cope = grp("Coping", [grp("slope", [box("stone", [0, .03, 0], [t+.08, .11, ln], STONE_L, round=.15),
                                         grp("joints", [box("j", [0, .03, 0], [t+.2, .2, J], JOINT)], repeat=lin(nz=5, sz=ln/5.3), mode="sub")], at=[xw, ytop(zm), zm], rotate=[a, 0, 0]),
                          grp("level", [box("stone", [0, 0, 0], [t+.08, .11, zk-zb+.04], STONE_L, round=.15),
                                        grp("joints", [box("j", [0, 0, 0], [t+.2, .2, J], JOINT)], repeat=lin(nz=2, sz=(zk-zb)/2.6), mode="sub")], at=[xw, H+.17, (zk+zb)/2]),
                          box("foot", [xw, .2, z0+.02], [t+.1, .4, .2], STONE_L, round=.12)], mirror="x")
    core = grp("Core", [box("fill", [0, (H-.08)/2, (z0+zb)/2], [W, H-.08, z0-zb-.01], STONE, round=0), 
                        diag("over", R, T, z0, [box("air", [0, H/2+.215, -T/2+.005], [W+.02, H+.6, T+.07], STONE)], count=n, mode="sub"),
                        grp("back", face("back_joints", W, 0, H-.09, 12)["children"], at=[0, 0, zb], mode="sub")])
    deck = grp("Deck", [box("slab", [0, H-.045, (zl+zb)/2], [W, .09, zl-zb], STONE_L, round=.08),
                        box("row", [0, H, (zl+zb)/2], [W+.1, .05, J], JOINT, mode="sub"),
                        box("c1", [-.15, H, zl-.3], [J, .05, .6], JOINT, mode="sub"), box("c2", [.2, H, zb+.3], [J, .05, .6], JOINT, mode="sub")])
    zc, rad_, spring = -1.28, .42, .42
    arch = grp("Arch_cut", [box("legs", [0, spring/2, zc], [2.2, spring+.02, 2*rad_], STONE_D),
                            cyl("head", [0, spring, zc], rad_, 2.2, STONE_D, axis="x")], mode="sub")
    ring_ = grp("Voussoirs", [grp("ring", [cyl("o", [0, spring, zc], rad_+.19, .07, STONE_L, axis="x"), cyl("i", [0, spring, zc], rad_, .4, STONE_L, axis="x", mode="sub"),
                                            box("half", [0, spring+.5, zc], [1, 1, 2], STONE_L, mode="intersect"),
                                            grp("joints", [box("j", [0, 0, 0], [.3, .24, J], JOINT)], at=[0, spring, zc], rotate=[0, 0, 0], mode="sub",
                                                repeat=rad(10, rad_+.1, "x"))]),
                              grp("jambs", [box("jamb", [0, spring/2, rad_+.085], [.07, spring, .17], STONE_L, round=.15),
                                            box("bed", [0, spring/2, rad_+.085], [.2, J, .3], JOINT, mode="sub")], at=[0, 0, zc]),
                              grp("jambs2", [box("jamb", [0, spring/2, -rad_-.085], [.07, spring, .17], STONE_L, round=.15),
                                             box("bed", [0, spring/2, -rad_-.085], [.2, J, .3], JOINT, mode="sub")], at=[0, 0, zc])],
                at=[xw+t/2+.01, 0, 0])
    ring_ = grp("Arch_stones", [ring_], mirror="x")
    return "Arched stair ramp: flight between sloped side walls up to a flagged landing carried over a small arch.", [
        L("Stone", [walls, core, deck]+treads(n, R, T, W+.02, z0)+wear(R, T, W-.2, z0, [(0, -.2, .4), (3, .2, .3), (6, -.1, .35)], (0, 1))[:-1]+[cope, arch, ring_])]


def sector_box(a, b, y0, y1, r, c):
    """Axis-aligned clip round a sector, so its bounds are the sector's and not the whole turned cutters'."""
    ang = [a-6, b]+[q for q in range(-360, 721, 90) if a-6 < q < b]
    pts = [(0, 0)]+[(r*math.cos(math.radians(q)), -r*math.sin(math.radians(q))) for q in ang]
    xs, zs = [p[0] for p in pts], [p[1] for p in pts]; m = .24
    lo, hi = (min(xs)-m, min(zs)-m), (max(xs)+m, max(zs)+m)
    return box("bound", [(lo[0]+hi[0])/2, (y0+y1)/2, (lo[1]+hi[1])/2], [hi[0]-lo[0], y1-y0+.1, hi[1]-lo[1]], c, mode="intersect")


def wedge(n, a, b, y0, y1, r, c, nose=0, extra=(), cuts=(), **k):
    """Sector from angle a to b (degrees, 0 = +x, rising toward -z) around the group origin."""
    big = 2*r+.6
    return grp(n, [cyl("disc", [0, (y0+y1)/2, 0], r, y1-y0, c, round=k.pop("round", 0))]+list(extra) +
               [grp("from", [box("h", [0, (y0+y1)/2, nose-big/2], [2*big, y1-y0+1, big], c)], rotate=[0, a, 0], mode="intersect"),
                grp("to", [box("h", [0, (y0+y1)/2, big/2], [2*big, y1-y0+1, big], c)], rotate=[0, b, 0], mode="intersect"), sector_box(a, b, y0-(.17 if extra else 0), y1+.01, r, c)]+list(cuts), **k)


def arcjoint(n, rj, mid, y, h=.3, l=.5):
    """A joint running along the arc at radius rj, angle mid."""
    return grp(n, [box("j", [rj, y, 0], [J, h, l], JOINT)], rotate=[0, mid, 0], mode="sub")


def polar(r, a, y):
    return [r*math.cos(math.radians(a)), y, -r*math.sin(math.radians(a))]


def stairs_spiral():
    N, H = 16, 2.86; R = H/(N+1); th = 270/N; ro, rn = 1.22, .22
    steps = []
    for i in range(N):
        a = i*th; top = (i+1)*R; lo = top-.19
        corbel = lathe("corbel", [0, lo-.07, 0], [[rn+.01, -.09], [.34, -.07], [.43, -.02], [.46, .03], [.46, .08]], STONE)
        if i < 2: corbel, lo = None, 0
        steps.append(wedge(f"step{i}", a, a+th+2.5, lo, top, ro, STONE_L if i % 2 else "#a39c85", nose=.035, extra=[corbel] if corbel else [],
                           cuts=[arcjoint("joint", .72 if i % 2 else .9, a+th/2, top-.1, h=.5)]))
    a = 270
    landing = wedge("Landing", a, a+50, H-.2, H, ro+.08, STONE_L, nose=.035, cuts=[arcjoint("joint", .8, a+25, H-.1, h=.5, l=.9)])
    brackets = wedge("Landing_corbel", a+4, a+42, H-.42, H-.19, .8, STONE, extra=[
        lathe("under", [0, H-.31, 0], [[rn+.02, -.13], [.45, -.09], [.66, -.01], [.8, .1], [.8, .15]], STONE, mode="intersect")],
        cuts=[arcjoint("joint", .5, a+23, H-.3, l=.6)])
    newel = grp("Newel", [cyl("shaft", [0, (H+.02)/2, 0], rn, H+.02, STONE),
                          grp("beds", [cyl("o", [0, 0, 0], rn+.05, .024, JOINT), cyl("i", [0, 0, 0], rn-.022, .1, JOINT, mode="sub")], at=[0, 1.5, 0], repeat=lin(ny=9, sy=.31), mode="sub"),
                          box("head0", [0, .62, rn], [J, .31, .05], JOINT, mode="sub"), box("head1", [-rn, 1.55, 0], [.05, .31, J], JOINT, mode="sub"),
                          box("head2", [0, 2.48, -rn], [J, .31, .05], JOINT, mode="sub"),
                          cyl("cap", [0, H+.09, 0], rn+.015, .14, STONE_L, round=.12), cyl("dish", [0, H+.19, 0], rn-.07, .1, STONE, mode="sub", round=.3)])
    nose = lambda i, r, w: grp(f"worn{i}", [ball("scoop", [r, (i+1)*R+.008, .02], [w, .06, .12], STONE_L, mode="sub", blend=.012)], rotate=[0, i*th, 0], mode="sub")
    chip = grp("chip", [box("c", [ro, 3*R, .03], [.14, .12, .14], STONE_D, rotate=[30, 40, 25])], rotate=[0, 2*th, 0], mode="sub")
    nose_list = [nose(1, .8, .36), nose(5, .65, .3), nose(9, .9, .34), nose(13, .7, .3)]
    for g in nose_list: g["children"][0].pop("mode")
    return "Spiral stair: sixteen wedge steps on rounded corbels round a drum newel, three quarters of a turn to a landing slab.", [
        L("Stone", steps+[landing, brackets, newel]+nose_list+[chip, bound((-1.36, 0, -1.36), (1.36, 3.3, 1.36), STONE)])]


def stairs_curved():
    N, R = 8, .16; th = 90/N; ri, ro = 1.94, 2.2; px, pz = -1.1, 1.1; big = 2*ro+.6
    steps = []
    for i in range(N):
        a = i*th; top = (i+1)*R; u = math.radians(a); c = STONE_L if i % 2 else "#a39c85"; y1 = top+.36
        def turned(nm, r, z, y, size, ang=a, **k):
            v = math.radians(ang)
            return box(nm, [r*math.cos(v)+z*math.sin(v), y, -r*math.sin(v)+z*math.cos(v)], size, STONE, rotate=[0, ang, 0], **k)
        steps.append(grp(f"step{i}", [
            cyl("cope", [0, top+.3, 0], ro+.04, .1, STONE_L, round=.08),
            cyl("wall", [0, (top+.26)/2, 0], ro, top+.26, STONE),
            cyl("bore", [0, 1, 0], ri, 4, STONE, mode="sub"),
            cyl("riser", [0, (top-.08)/2, 0], ri, top-.08, STONE),
            cyl("tread", [0, top-.045, 0], ri+.04, .09, c),
            turned("joint", 1.32 if i % 2 else .95, 0, top-.04, [J, .2, .5], a+th/2, mode="sub"),
            turned("recess", ri/2, .03, (top-.09)/2, [ri-.04, top-.09, .05], mode="sub"),
            turned("from", 0, .035-big/2, y1/2, [2*big, y1+.2, big], mode="intersect"),
            turned("to", 0, big/2, y1/2, [2*big, y1+.2, big], a+th+.6, mode="intersect"),
            sector_box(a, a+th+.6, 0, y1, ro+.04, STONE)]))
    H = N*R
    beds = grp("beds", [cyl("o", [0, 0, 0], ro+.025, .026, JOINT), cyl("i", [0, 0, 0], ro-.025, .1, JOINT, mode="sub")], at=[0, .7, 0], repeat=lin(ny=4, sy=.28), mode="sub")
    heads = [grp(f"heads{k}", [box("h", [ro, 0, 0], [.05, .28, J], JOINT)], at=[0, .14+.28*k, 0], rotate=[0, 8+7*(k % 2), 0], mode="sub",
                 repeat={"radial": 24, "radius": 0, "axis": "y"}) for k in range(5)]
    end = [box("end_beds", [0, .7, -(ri+.02)/2], [.05, .026, ri], JOINT, mode="sub", repeat=lin(ny=4, sy=.28)),
           box("end_heads", [0, .7, -1.0], [.05, .28, .026], JOINT, mode="sub", repeat=lin(ny=2, nz=3, sy=.56, sz=.6))]
    newel = grp("Newel", [cyl("drum", [0, (H+.12)/2, 0], .3, H+.12, STONE, round=.04),
                          grp("beds", [cyl("o", [0, 0, 0], .35, .024, JOINT), cyl("i", [0, 0, 0], .275, .1, JOINT, mode="sub")], at=[0, .7, 0], repeat=lin(ny=4, sy=.3), mode="sub"),
                          cyl("cap", [0, H+.16, 0], .33, .09, STONE_L, round=.2)])
    worn = grp("worn", [ball(f"scoop{i}", polar(r, i*th-.9, (i+1)*R+.008), [w, .06, .12], STONE_L, rotate=[0, i*th, 0])
                        for i, r, w in ((0, 1.1, .5), (2, 1.5, .36), (4, .8, .3), (6, 1.3, .4))], mode="sub", blend=.012)
    chip = box("chip", polar(ro+.04, th+.5, 2*R+.35), [.14, .12, .14], STONE_D, rotate=[30, 40, 25], mode="sub")
    return "Curved stair: quarter turn of eight fanned steps round a corner newel, inside a curved outer wall whose coping climbs one riser a tread.", [
        L("Stone", [grp("Stair", steps+[beds]+heads+end+[newel, worn, chip], at=[px, 0, pz]), bound((-1.5, 0, -1.2), (1.2, 1.7, 1.5), STONE)])]


def stairs_timber():
    R, T = .175, .235; z0 = 1.35; n = 11; H = n*R; zd = z0-(n-1)*T; zb = zd-.62
    a = math.degrees(math.atan2(R, T)); c_, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
    line = lambda z: R+(z0-z)*R/T           # nose line
    zs, ze = z0+.24, zd-.1; zm = (zs+ze)/2
    strings = grp("Strings", [grp("string", [box("board", [.535, line(zm)-.06, zm], [.08, .26, (zs-ze)/c_], OAK, round=.06, rotate=[a, 0, 0]),
                                             box("clip", [.535, (H+.06)/2, (zd-.1+zs)/2], [.3, H+.06, zs-zd+.1], OAK_D, mode="intersect")])], mirror="x")
    step = [box("plank", [0, -.028, -.13], [1.03, .055, .28], PLANK, round=.1),
            box("check", [.12, .0, -.13], [.6, .02, .007], OAK_D, mode="sub")]
    tr = diag("Treads", R, T, z0, step, count=n-1)
    deck = grp("Deck", [grp("planks", [box("p", [0, H-.028, 0], [1.03, .055, (zd-zb)/4-.014], PLANK, round=.1)], at=[0, 0, (zd+zb)/2], repeat=lin(nz=4, sz=(zd-zb)/4)),
                        box("bearer", [.53, H-.12, (zd+zb)/2], [.09, .14, zd-zb+.1], OAK_D, round=.08, mirror="x"),
                        box("cross_f", [0, H-.12, zd-.02], [1.2, .14, .09], OAK_D, round=.08), box("cross_b", [0, H-.12, zb+.08], [1.36, .14, .09], OAK_D, round=.08)])
    zf, zr, zs0 = zd-.02, zb+.08, z0-.12; hp = H+1.0; fp = line(zs0)+.98
    def post(nm, z, h): return box(nm, [.63, h/2, z], [.12, h, .12], OAK, round=.25)
    posts = grp("Posts", [post("foot", zs0, fp), post("front", zf, hp), post("rear", zr, hp),
                          box("check_f", [.69, .7, zf+.015], [.03, .5, .008], OAK_D, mode="sub")], mirror="x")
    zr_m = (zs0+zf)/2
    rails = grp("Rails", [box(f"slope{i}", [.63, line(zr_m)+h, zr_m], [w, w, (zs0-zf)/c_], OAK_L, round=.5, rotate=[a, 0, 0]) for i, (h, w) in enumerate(((.86, .09), (.45, .065)))]
                + [box(f"level{i}", [.63, H+h, (zf+zr)/2], [w, w, zf-zr], OAK_L, round=.5) for i, (h, w) in enumerate(((.875, .09), (.465, .065)))], mirror="x")
    back_rails = grp("Back_rails", [box("top", [0, H+.875, zr], [1.26, .085, .085], OAK_L, round=.5), box("mid", [0, H+.465, zr], [1.26, .06, .06], OAK_L, round=.5)])
    dz = zf-zr
    def brace(nm, x, y0, y1, c=OAK_L):
        ang = math.degrees(math.atan2(y1-y0, dz))
        return box(nm, [x, (y0+y1)/2, (zf+zr)/2], [.05, .09, math.hypot(dz, y1-y0)], c, round=.1, rotate=[ang, 0, 0])
    trestle = grp("Trestle", [box("rail", [.63, .6, (zf+zr)/2], [.07, .1, dz], OAK_D, round=.1), brace("brace", .645, .66, H-.14), brace("brace2", .615, H-.14, .66, OAK)], mirror="x")
    back = grp("Back_brace", [box("rail", [0, .6, zr], [1.2, .1, .07], OAK_D, round=.1),
                              box("diag", [0, (.66+H-.18)/2, zr], [math.hypot(1.16, H-.84), .09, .055], OAK_L, round=.1, rotate=[0, 0, math.degrees(math.atan2(H-.84, 1.16))])])
    peg = lambda nm, y, z, x=.69: cyl(nm, [x, y, z], .022, .05, OAK_D, axis="x", round=.3)
    joints = [(line(zs0)+.86, zs0), (line(zs0)+.45, zs0)]+[(y, z) for z in (zf, zr) for y in (H+.875, H+.465, H-.12, .6)]
    pegs = grp("Pegs", [peg(f"p{k}", y, z) for k, (y, z) in enumerate(joints)]
               + [peg(f"s{k}", line(z)-.07, z, x=.578) for k, z in enumerate((z0-.1, (z0+zd)/2, zd+.2))], mirror="x")
    return "Timber stair: open plank treads housed in two strings, with post-and-rail handrails, up to a railed plank landing on a braced, pegged trestle.", [
        L("Wood", [strings, tr, deck, posts, rails, back_rails, trestle, back, pegs,
                   ball("worn1", [-.1, 3*R+.006, z0-2*T+.015], [.42, .04, .1], OAK_L, mode="sub", blend=.008),
                   ball("worn2", [.12, 7*R+.006, z0-6*T+.015], [.36, .04, .1], OAK_L, mode="sub", blend=.008),
                   bound((-.73, 0, zb-.08), (.73, H+1.05, z0+.25), OAK)])]


def bound(lo, hi, c):
    """Last intersect of a layer, round the real extents: turned cutters otherwise inflate the reported size."""
    return box("extent", [(a+b)/2 for a, b in zip(lo, hi)], [b-a for a, b in zip(lo, hi)], c, mode="intersect")


ALL = [stairs_spiral, steps_wide, stairs_timber, stairs_curved, stairs_flight, platform_steps, stairs_arch]
if __name__ == "__main__":
    for f in ALL:
        if len(sys.argv) > 1 and f.__name__ not in sys.argv[1:]: continue
        about, layers = f()
        d = ROOT/"fantasy/architecture/stairs"/f.__name__/"candidates"; d.mkdir(exist_ok=True)
        json.dump({"about": about, "layers": layers}, open(d/("c02.json" if f in (stairs_curved, stairs_timber) else "c01.json"), "w"))
