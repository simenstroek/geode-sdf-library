"""Fantasy batch FA25: docks, dock crane, bollard, fish rack, hitching rail, hoist beam, chain winch.  python tools/designs/fa_25.py [id ...]"""
import json, math, random, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT/"tools"))
from sdfkit import *
from fantasy_kit import *
from sdfkit import rope as rope_swag

ROPE_D, BARN, FISH, FISH_R, FISH_D = "#8a6c42", "#c4c0b0", "#9ba5aa", "#a5664a", "#6c757c"


def M(s): return L("Metal", s, .45, 1)
def W(s): return L("Wood", s, .85)
def R_(s): return L("Rope", s, .95)


def lobe(r, c, tilt=38): return ball("lobe", [0, 0, 0], [r*1.6, r*2.7, r*2.0], c, rotate=[0, 0, tilt])

def twist(n, a, b, r, c=ROPE):
    """Straight twisted rope from a to b: slanted lobes repeated over a thin core."""
    d = [q-p for p, q in zip(a, b)]; l = math.sqrt(sum(x*x for x in d)); u = [x/l for x in d]
    m = max(2, round(l/(r*1.05))+1)
    turn = [math.degrees(math.asin(u[2])), 0, math.degrees(math.atan2(-u[0], u[1]))]
    return grp(n, [cyl("core", [0, 0, 0], r*.8, l, c, round=1),
                   grp("lobes", [lobe(r, c)], repeat=lin(ny=m, sy=l/(m-1)))],
               at=[(p+q)/2 for p, q in zip(a, b)], rotate=turn)

def coil(n, at, R, r, turns, axis="y", c=ROPE):
    """`turns` twisted rope rings of centre radius R, stacked along `axis`."""
    m = round(2*math.pi*R/(r*1.05))
    i = "xyz".index(axis); step = [0, 0, 0]; step[i] = r*1.9
    ring_ = [cyl("o", [0, 0, 0], R+r*.75, r*1.5, c, axis=axis, round=1), cyl("i", [0, 0, 0], R-r*.75, r*4, c, axis=axis, mode="sub")]
    return grp(n, [grp("turn", [grp("core", ring_), grp("lobes", [lobe(r, c)], repeat=rad(m, R, axis))])], at=at) if turns == 1 else \
        grp(n, [grp("turns", [grp("core", ring_), grp("lobes", [lobe(r, c)], repeat=rad(m, R, axis))], repeat={"linear": [turns if k == i else 1 for k in range(3)], "steps": step})], at=at)

def spline(n, pts, r, c=ROPE): return {"name": n, "points": [[round(v, 4) for v in p]+[r] for p in pts], "color": c, "blend": 0}

def laid(n, way, r, c=ROPE):
    """Rope along smooth way points as two strands wound round each other (one spline each)."""
    p = [way[0]]+way+[way[-1]]; fine = []
    for i in range(1, len(p)-2):
        a, b, cc, d = p[i-1:i+3]
        for k in range(24):
            t = k/24
            fine.append([.5*(2*b[j]+(cc[j]-a[j])*t+(2*a[j]-5*b[j]+4*cc[j]-d[j])*t*t+(3*b[j]-a[j]-3*cc[j]+d[j])*t**3) for j in range(3)])
    fine.append(way[-1])
    path, s, acc = [fine[0]], [0], 0
    for a, b in zip(fine, fine[1:]):
        acc += math.dist(a, b)
        if acc-s[-1] >= r*1.7: path.append(b); s.append(acc)
    out = [[], []]
    for k, (q, l) in enumerate(zip(path, s)):
        a, b = path[max(k-1, 0)], path[min(k+1, len(path)-1)]; t = [y-x for x, y in zip(a, b)]
        side = [-t[2], 0, t[0]]; m = math.hypot(*side) or 1; side = [v/m for v in side] if math.hypot(t[0], t[2]) > 1e-6 else [1, 0, 0]
        tl = math.sqrt(sum(v*v for v in t)); up = [(t[1]*side[2]-t[2]*side[1])/tl, (t[2]*side[0]-t[0]*side[2])/tl, (t[0]*side[1]-t[1]*side[0])/tl]
        th = l/(r*9)*2*math.pi
        for h, o in enumerate(out):
            ph = th+h*math.pi
            o.append([q[j]+r*.42*(math.cos(ph)*side[j]+math.sin(ph)*up[j]) for j in range(3)])
    return grp(n, [spline(f"strand{h}", o, r*.68, c if h == 0 else ROPE_D) for h, o in enumerate(out)])

def beam(n, a, b, w, d, c=OAK, **k):
    """Square timber in an x-y plane from a to b (at a's z), width w, depth d."""
    dx, dy = b[0]-a[0], b[1]-a[1]
    return box(n, [(a[0]+b[0])/2, (a[1]+b[1])/2, a[2]], [math.hypot(dx, dy), w, d], c, rotate=[0, 0, math.degrees(math.atan2(dy, dx))], round=.08, **k)

def pole(n, a, b, r, c=OAK, **k):
    return {"name": n, "brush": "cylinder", "from": list(a), "to": list(b), "radius": r, "color": c, "round": .25, "blend": 0, **k}

def torus(n, at, R, r, c, axis="z", **k):
    return grp(n, [cyl("o", [0, 0, 0], R+r, 2*r, c, axis=axis, round=1), cyl("i", [0, 0, 0], R-r, 6*r, c, axis=axis, mode="sub")], at=at, **k)

def arc(n, cx, cy, R, t, a0, a1, d, c, z=0, **k):
    """Bar bent to a circle arc in x-y (angles a0..a1, span <= 180)."""
    out = R+t/2
    half = lambda m, a: grp(m, [box("half", [0, out+.01, 0], [2*out+.04, 2*out+.02, d+1], c)], rotate=[0, 0, a], mode="intersect")
    return grp(n, [cyl("o", [0, 0, 0], out, d, c, axis="z", round=.3), cyl("i", [0, 0, 0], R-t/2, d+.1, c, axis="z", mode="sub"),
                   half("from", a0), half("to", a1-180)], at=[cx, cy, z], **k)

def hook(n, x, ytop, z=0, s=1.0, c=IRON):
    """Eye, shank and J hook hanging down from ytop."""
    return grp(n, [torus("eye", [0, -.035*s, 0], .028*s, .011*s, c), cyl("shank", [0, -.11*s, 0], .017*s, .1*s, c, round=.4),
                   arc("bend", -.05*s, -.155*s, .05*s, .032*s, -180, 0, .032*s, c), arc("throat", -.05*s, -.155*s, .05*s, .026*s, 0, 20, .03*s, c),
                   ball("tip", [-.1*s, -.155*s, 0], .03*s, c)], at=[x, ytop, z])

def sheave(n, at, R, w, wood=OAK_L):
    """Grooved pulley wheel, axle along z."""
    return grp(n, [cyl("disc", [0, 0, 0], R, w, wood, axis="z", round=.25),
                   torus("groove", [0, 0, 0], R+w*.12, w*.3, OAK_D, mode="sub"),
                   grp("face", [cyl("sink", [0, 0, w/2], R*.6, w*.3, OAK_D, axis="z", mirror="z")], mode="sub")], at=at)


# ---- docks ----
def planks(x0, x1, seed, y=1.0, half=.74):
    """Planks across the walk, varied widths, ragged ends, gaps; x0 and x1 are flush so modules join."""
    r = random.Random(seed); ws = [r.uniform(.14, .24) for _ in range(20)]
    m = next(i for i in range(1, 20) if sum(ws[:i]) >= x1-x0-.06); k = (x1-x0-m*.018)/sum(ws[:m]); x = x0+.009; out = []
    for i, w in enumerate(ws[:m]):
        w *= k; zl, zr = half+r.uniform(-.05, .06), half+r.uniform(-.05, .06); t = r.uniform(.055, .065)
        out.append(box(f"plank{i}", [x+w/2, y-t/2-(0 if i % 3 else .004), (zr-zl)/2], [w, t, zr+zl], r.choice([PLANK, OAK_L, PLANK, "#80603f"]), round=.12,
                       rotate=[0, r.uniform(-.7, .7), 0]))
        x += w+.018
    return out

def pile(n, x, z, top, r=.095, c=OAK_D):
    return grp(n, [lathe("trunk", [0, 0, 0], [[r*.98, 0], [r*1.04, .12], [r*.97, top*.55], [r, top-.09], [r*.96, top-.045], [r*.74, top-.008], [0, top]], c),
                   box("check", [r*.2, top, 0], [r*1.8, .09, .014], "#38271b", mode="sub", rotate=[0, 37, 0]),
                   box("split", [0, top-.25, r], [.012, .34, .04], "#38271b", mode="sub")], at=[x, 0, z])

def understructure(px, xa, xb, brace=True):
    """Stringers flush at xa..xb, cap beams across at each pile pair, cross braces."""
    s = [box("stringer", [(xa+xb)/2, .875, .6], [xb-xa, .13, .11], OAK, round=.04, mirror="z")]
    for i, x in enumerate(px):
        s.append(box(f"cap{i}", [x+.11, .755, 0], [.11, .12, 1.74], OAK, round=.08))
        ang = math.degrees(math.atan2(.42, 1.45)); ln = math.hypot(.42, 1.45)
        s += [box(f"xbr{i}a", [x+.105, .45, 0], [.04, .085, ln], OAK_D, rotate=[ang, 0, 0]),
              box(f"xbr{i}b", [x+.14, .45, 0], [.04, .085, ln], OAK_D, rotate=[-ang, 0, 0])]
    if brace:
        a, b = px[0], px[-1]
        s += [grp("side_brace", [beam("d1", [a, .2, .76], [b, .72, .76], .08, .045, OAK_D), beam("d2", [a, .72, .72], [b, .2, .72], .08, .04, OAK_D)], mirror="z")]
    return s

def bands(px, z, y, h=.05):
    return [grp(f"band{i}_{int(z > 0)}", [ring("b", y-h/2, y+h/2, .108, .08, IRON, round=.3), ball("nail", [0, y, .108], .028, IRON_L), ball("nail2", [.108, y, 0], .028, IRON_L)], at=[x, 0, z])
            for i, x in enumerate(px)]

def dock_section():
    px = [-.62, .62]
    wood = planks(-1, 1, 3) + understructure(px, -1, 1)
    wood += [pile(f"pile{i}{j}", x, s*.79, 1.34 + .03*((i+j) % 2)) for i, x in enumerate(px) for j, s in enumerate((1, -1))]
    iron = bands(px, .79, 1.17)+bands(px, -.79, 1.17)
    return ("Mass: 2 m plank deck (top y 1.0) on two flush stringers, four round piles standing proud with chamfered checked tops and iron bands. Cross braces across and along. Planks of varied width with ragged ends and gaps; ends flush, tiles.",
            [W(wood), M(iron)])

def barnacles(n, x, z, seed, r=.098):
    """Rings of shells round the pile foot: one shell repeated radially per ring, ring turned and sized by chance."""
    rnd = random.Random(seed); out = []
    for i, (y, m) in enumerate(((.07, 6), (.19, 5), (.3, 3))):
        d = .058-.009*i
        shell = grp("shell", [lathe("cone", [0, 0, 0], [[d*.55, -d*.1], [d*.45, d*.15], [d*.22, d*.34], [0, d*.36]], BARN, axis="z"),
                              ball("mouth", [0, 0, d*.38], d*.3, "#55524a", mode="sub")], repeat=rad(m, r))
        out.append(grp(f"ring{i}", [shell], at=[0, y+rnd.uniform(-.015, .015), 0], rotate=[0, rnd.uniform(0, 70), 0]))
    return grp(n, out, at=[x, 0, z])

def dock_end_roped():
    px = [-.62, .84]
    wood = planks(-1, 1, 8) + understructure(px, -1, .96, brace=True)
    piles = [(x, s*.79) for x in px for s in (1, -1)]
    wood += [pile(f"pile{i}", x, z, 1.46 + .03*(i % 3), .105) for i, (x, z) in enumerate(piles)]
    wood += [box("fender", [.99, .875, 0], [.09, .13, 1.45], OAK, round=.1)]
    rope = [coil(f"coil{i}", [x, 1.15, z], .118, .024, 3) for i, (x, z) in enumerate(piles)]
    hang = lambda n, half, sag, at, ry=0: grp(n, [rope_swag("r", half, sag, .022, ROPE)], at=at, rotate=[0, ry, 0])
    rope += [hang("swag_front", .66, .42, [.11, 1.13, .915]), hang("swag_end", .72, .3, [.965, 1.13, 0], 90)]
    shells = [barnacles(f"barn{i}", x, z, i, .108) for i, (x, z) in enumerate(piles)]
    return ("Mass: the dock section's deck and stringers (joins at x -1), outer piles at the end with a fender beam. Added: three-turn rope coils on all four piles, two sagging swags, barnacles on the feet.",
            [W(wood), R_(rope), L("Barnacle", shells, .9)])



# ---- crane ----
def crane_dock():
    z = .27
    wood = [grp("sills", [box("sill", [.05, .08, .56], [1.75, .15, .17], OAK, round=.08),
                          box("foot_pad", [.86, .035, .56], [.2, .07, .26], OAK_D, round=.1), box("foot_pad2", [-.76, .035, .56], [.2, .07, .26], OAK_D, round=.1)], mirror="z"),
            box("cross", [0, .185, 0], [.2, .13, 1.38], OAK, round=.08), box("cross_back", [-.68, .185, 0], [.16, .12, 1.3], OAK_D, round=.08),
            grp("post", [box("post", [0, 1.25, z], [.17, 2.1, .14], OAK, round=.07), box("cap", [0, 2.33, z], [.2, .07, .17], OAK_D, round=.2),
                         beam("brace_f", [.55, .18, z], [.02, .9, z], .1, .11, OAK_D), beam("brace_b", [-.55, .18, z], [-.02, .9, z], .1, .11, OAK_D),
                         box("brace_out", [0, .5, .42], [.11, .72, .09], OAK_D, rotate=[-28, 0, 0])], mirror="z"),
            box("tie_low", [0, .98, 0], [.13, .12, .5], OAK_D, round=.1),
            beam("jib", [-.16, 2.02, 0], [1.66, 2.86, 0], .15, .17), beam("strut", [.07, .99, 0], [1.02, 2.5, 0], .12, .12, OAK_D),
            grp("head", [box("cheek", [1.68, 2.88, .105], [.24, .17, .045], OAK_D, round=.4)], mirror="z"),
            sheave("top_wheel", [1.72, 2.9, 0], .15, .11),
            grp("bearing", [beam("arm", [-.02, .74, .2], [-.52, .74, .2], .12, .08, OAK_D), beam("arm_brace", [-.06, .25, .2], [-.46, .7, .2], .08, .07, OAK_D)], mirror="z"),
            grp("flange", [sheave("wheel", [0, 0, .4], .3, .09, OAK_L), box("spoke_joint", [0, 0, .45], [.62, .012, .03], OAK_D, mode="seam", blend=.01),
                           box("spoke_joint2", [0, 0, .45], [.012, .62, .03], OAK_D, mode="seam", blend=.01)], at=[-.48, .74, 0]),
            sheave("wheel_far", [-.48, .74, -.34], .26, .08, OAK_L)]
    iron = [cyl("pivot", [0, 2.08, 0], .035, .74, IRON_L, axis="z", round=.2), grp("pivot_heads", [cyl("h", [0, 2.08, .36], .075, .04, IRON, axis="z", round=.3)], mirror="z"),
            cyl("axle", [-.48, .74, .03], .045, .98, IRON, axis="z", round=.2), cyl("hub", [-.48, .74, .46], .085, .06, IRON_L, axis="z", round=.3),
            cyl("head_axle", [1.72, 2.9, 0], .03, .34, IRON_L, axis="z", round=.3),
            box("crank_arm", [-.48, .83, .52], [.045, .22, .03], IRON, round=.4), cyl("crank_grip", [-.48, .92, .6], .028, .16, OAK_L, axis="z", round=.3),
            box("jib_strap", [1.02, 2.56, 0], [.07, .2, .2], IRON, rotate=[0, 0, 24.8], round=.15)]
    drum = lathe("wound", [-.48, .74, 0], [[.11, -.3]]+[[.165 if i % 2 else .14, -.27+i*.033] for i in range(17)]+[[.11, .3]], ROPE, axis="z")
    zf = 0
    rope = [drum, twist("haul", [-.5, .9, zf], [-.02, 2.2, zf], .019), twist("along", [-.02, 2.2, zf], [1.68, 3.05, zf], .019),
            twist("fall_a", [1.87, 2.9, .0], [1.87, 1.62, 0], .017), twist("fall_b", [1.57, 2.84, 0], [1.67, 1.62, 0], .017)]
    block = [grp("block", [ball("shell", [0, 0, 0], [.3, .36, .14], OAK), box("slot", [0, .13, 0], [.19, .2, .05], OAK_D, mode="sub"),
                           box("strap", [0, 0, 0], [.33, .03, .16], OAK_D, mode="seam", blend=.012)], at=[1.77, 1.47, 0]),
             sheave("block_wheel", [1.77, 1.53, 0], .105, .045, OAK_L)]
    iron += [cyl("block_pin", [1.77, 1.45, 0], .03, .19, IRON_L, axis="z", round=.4), hook("hook", 1.77, 1.32, 0, 1.5)]
    return ("Mass: two braced oak posts on a sill frame, a pivoting jib with diagonal strut and grooved head wheel. Winding drum with two wheel flanges and crank behind; rope from drum over post and jib to a pulley block and iron hook.",
            [W(wood+block), M(iron), R_(rope)])


# ---- bollard ----
def bollard_roped():
    h = .135
    chip = lambda n, at, s, c=STONE_L: box(n, at, [s, s, s], c, rotate=[35, 45, 20], mode="sub")
    stone = [box("foot", [0, .055, 0], [.52, .11, .5], STONE_D, round=.1), chip("foot_chip", [.27, .11, .25], .11, STONE_D), chip("foot_chip2", [-.26, .11, -.2], .07, STONE_D),
             grp("post", [box("shaft", [0, .55, 0], [2*h, .92, 2*h], STONE, round=.14),
                          box("crown", [0, .97, 0], [2*h-.004, .14, 2*h-.004], STONE, round=.45),
                          chip("chip0", [h, 1.02, h*.6], .09, STONE), chip("chip1", [-h, .9, h], .06, STONE), chip("chip2", [h*1.02, .24, h], .07, STONE)])]
    r = .033; e = h+r*.8; k = e-.045
    turn = [twist("front", [-k, 0, e], [k, 0, e], r), twist("back", [k, 0, -e], [-k, 0, -e], r),
            twist("right", [e, 0, k], [e, 0, -k], r), twist("left", [-e, 0, -k], [-e, 0, k], r),
            *[twist(f"corner{i}", a, b, r) for i, (a, b) in enumerate((([k, 0, e], [e, 0, k]), ([e, 0, -k], [k, 0, -e]), ([-k, 0, -e], [-e, 0, -k]), ([-e, 0, k], [-k, 0, e])))]]
    rope = [grp("turns", turn, at=[0, .63, 0], repeat=lin(ny=3, sy=.064))]
    g = r*.95
    rope += [laid("loop", [[-e, .57, .03], [-.23, .36, .09], [-.31, .14, .2], [-.4, g, .3], [-.43, g, .44], [-.3, g, .52], [-.13, g, .45], [-.12, g, .34], [-.27, g, .29], [-.3, g+.02, .12], [-.27, .1, -.02]], r),
             laid("tail", [[e, .57, -.04], [.22, .34, -.08], [.29, .15, -.1], [.36, g, -.08], [.46, g, .04], [.55, g, .06]], r),
             cyl("whip", [.55, g, .06], r*1.15, .05, ROPE_D, rotate=[0, -8, 90], round=.4)]
    return ("Mass: square stone post with domed crown on a slab foot, chipped corners. Added: three rounded-square turns of twisted rope (one turn, repeated), a trailing loop and a whipped tail on the ground.",
            [L("Stone", stone, .9), R_(rope)])


# ---- fish rack ----
def fish(n, at, c, turn, lean):
    body = [lathe("trunk", [0, 0, 0], [[.012, -.2], [.03, -.16], [.066, -.07], [.082, .04], [.07, .13], [.04, .19], [.012, .225]], c),
            cyl("lens_a", [0, 0, -.11], .155, .6, c, mode="intersect"), cyl("lens_b", [0, 0, .11], .155, .6, c, mode="intersect"),
            torus("gill", [0, .2, 0], .09, .01, FISH_D, mode="sub"),
            ball("eye", [.02, .165, .043], .022, "#26282a", mirror="z")]
    fins = [grp("tail", [box("fan", [0, -.245, 0], [.135, .1, .022], FISH_D, cone=.75, round=.15), box("notch", [0, -.3, 0], [.055, .055, .08], FISH_D, rotate=[0, 0, 45], mode="sub")]),
            box("fin_back", [-.082, -.005, 0], [.045, .12, .016], FISH_D, rotate=[0, 0, -12], round=.5),
            box("fin_belly", [.078, -.055, 0], [.04, .08, .016], FISH_D, rotate=[0, 0, 22], round=.5)]
    return grp(n, [grp("body", body)]+fins, at=at, rotate=[0, turn, lean])

def rack_fish():
    X, zf, yb = .86, .42, 1.3
    wood = [grp("trestle", [pole("leg_f", [X+.03, 0, zf], [X+.03, yb+.2, -.1], .036), pole("leg_b", [X-.03, 0, -zf], [X-.03, yb+.2, .1], .034, OAK_D),
                            pole("low", [X, .3, -.36], [X, .3, .36], .027)], mirror="x"),
            pole("bar", [-1.02, yb, 0], [1.02, yb+.012, 0], .034, OAK_L)]
    rope = [grp("lash", [coil("head", [X+.045, yb+.01, 0], .065, .014, 3, "x"), coil("low_f", [X, .3, .3], .045, .011, 2, "z"), coil("low_b", [X, .3, -.3], .045, .011, 2, "z")], mirror="x")]
    fishes = []
    for i, (turn, lean) in enumerate(((14, 3), (-8, -2), (22, 0), (-16, 2), (5, -3))):
        x = -.56+i*.28; y = yb-.37-(.015 if i % 2 else 0)
        fishes.append(fish(f"fish{i}", [x, y, 0], FISH_R if i == 2 else FISH, turn, lean))
        rope.append(torus(f"loop{i}", [x, yb-.058, 0], .075, .012, ROPE, "x"))
        rope.append(twist(f"cord{i}", [x, yb-.13, 0], [x-math.sin(math.radians(lean))*.215, y+.21, 0], .012))
    return ("Mass: two crossed-pole A trestles (one, mirrored) lashed to a bar with rope turns. Five fish bodies (lens section, forked tail, two fins, gill cut, eye) repeated with small turns, each hung by a rope loop.",
            [W(wood), R_(rope), L("Fish", fishes, .5)])


# ---- hitching rail ----
def rail_hitching():
    X, ry = .82, .93
    wood = [grp("post", [box("post", [X, .57, 0], [.17, 1.14, .17], OAK, round=.06), box("cap", [X, 1.17, 0], [.17, .09, .17], OAK_L, cone=.55),
                         box("check", [X, .5, .09], [.012, .5, .04], OAK_D, mode="sub"), box("check2", [X+.09, .8, .02], [.04, .3, .012], OAK_D, mode="sub")], mirror="x"),
            cyl("rail", [0, ry, .105], .066, 2.16, OAK_L, axis="x", round=.12),
            ]
    wood[1] = grp("rail_g", [wood[1], torus("growth", [1.08, ry, .105], .032, .007, OAK_D, "x", mode="sub"), torus("growth2", [-1.08, ry, .105], .032, .007, OAK_D, "x", mode="sub"),
                             box("split", [-.1, ry+.066, .105], [.6, .03, .01], OAK_D, mode="sub")])
    iron = [grp("strap", [box("plate", [X, ry, .03], [.2, .11, .14], IRON, round=.08), torus("hoop", [X, ry, .105], .07, .012, IRON, "x"),
                          ball("nail", [X+.055, ry+.025, .105], .03, IRON_L), ball("nail2", [X-.055, ry-.025, -.056], .03, IRON_L)], mirror="x")]
    a = .47
    rope = [grp("wraps", [coil("turns", [a, ry, .105], .082, .022, 3, "x")], mirror="x"),
            rope_swag("swag", a-.04, .33, .021, ROPE, at=[0, ry-.085, .15]),
            grp("tails", [twist("tail", [a+.04, ry-.07, .15], [a+.05, .4, .165], .02), cyl("whip", [a+.05, .42, .165], .027, .045, ROPE_D, round=.3),
                          lathe("frayed", [a+.05, .355, .165], [[.034, -.045], [.029, -.01], [.017, .045]], ROPE)], mirror="x")]
    return ("Mass: two square oak posts with pyramid caps, a round rail lapped on their front. Cut: checks, end rings. Added: iron straps, three rope turns near each post, a sagging loop and hanging whipped tails.",
            [W(wood), M(iron), R_(rope)])


# ---- hoist beam ----
def hoist_beam():
    top = 2.0; zt = 1.22
    wood = [box("post", [0, 1.14, .08], [.17, 1.9, .16], OAK, round=.06),
            box("jib", [0, top, .72], [.17, .19, 1.44], OAK_L, round=.06),
            box("brace", [0, 1.5, .5], [.12, .14, 1.0], OAK_D, rotate=[-45, 0, 0], round=.06),
            box("end_check", [.02, top, 1.45], [.012, .15, .08], OAK_D, mode="sub"), box("post_check", [.02, .6, .17], [.012, .6, .04], OAK_D, mode="sub")]
    nails = lambda n, at: grp(n, [ball("n", [.108, 0, 0], .035, IRON_L, mirror="x"), ball("n2", [0, .11, 0], .035, IRON_L)], at=at)
    iron = [box("strap_back", [0, top, .11], [.195, .215, .1], IRON, round=.08), nails("nb", [0, top, .11]),
            box("strap_end", [0, top, zt], [.195, .215, .11], IRON, round=.08), nails("ne", [0, top, zt]),
            box("strap_foot", [0, .34, .085], [.195, .09, .185], IRON, round=.08),
            torus("staple", [0, top-.14, zt], .04, .014, IRON_L, "x"), torus("eye", [0, top-.215, zt], .042, .015, IRON_L, "z")]
    yw = top-.5
    pulley = grp("block", [grp("cheek", [cyl("disc", [0, 0, .048], .15, .022, IRON, axis="z", round=.2), box("neck", [0, .14, .048], [.075, .16, .022], IRON, round=.3),
                                          cyl("boss", [0, 0, .068], .05, .03, IRON_L, axis="z", round=.4), torus("lip", [0, 0, .06], .122, .009, IRON_L)], mirror="z"),
                           cyl("crown", [0, .21, 0], .028, .13, IRON_L, axis="z", round=.3), cyl("axle", [0, 0, 0], .022, .18, IRON_L, axis="z", round=.4),
                           sheave("wheel", [0, 0, 0], .13, .065, IRON_L)], at=[0, yw, zt])
    rope = [twist("fall", [-.128, yw, zt], [-.128, .5, zt], .019), cyl("whip", [-.128, .53, zt], .027, .07, ROPE_D, round=.3),
            twist("fall2", [.128, yw, zt], [.128, .86, zt], .019), arc("over", 0, yw, .128, .04, 0, 180, .04, ROPE, z=zt),
            torus("tie", [.128, .86, zt], .018, .014, ROPE_D, "z")]
    iron += [hook("hook", .128, .845, zt, 1.2)]
    return ("Mass: wall post (back on z 0), jib and 45 degree brace. Added: nailed iron straps, staple and eye, a pulley block with grooved wheel and axle, rope over it with a whipped fall and a hook.",
            [W(wood), M(iron+[pulley]), R_(rope)])


# ---- winch ----
def winch_chain():
    y, z, X = .86, .24, .36
    plate = [box("plate", [X, y, .025], [.13, .62, .05], IRON, round=.08),
             ball("bolt_hi", [X, y+.24, .052], [.06, .06, .035], IRON_L), ball("bolt_lo", [X, y-.24, .052], [.06, .06, .035], IRON_L),
             box("bolt_slot", [X, y+.24, .07], [.045, .01, .02], JOINT, mode="sub"),
             grp("bearing", [box("arm", [X, y, .13], [.07, .2, .22], IRON, round=.1), cyl("boss", [X, y, z], .12, .08, IRON, axis="x", round=.15),
                             cyl("cap", [X+.05, y, z], .06, .045, IRON_L, axis="x", round=.4)]),
             grp("gear", [cyl("disc", [0, 0, 0], .18, .07, IRON, axis="x", round=.12),
                          grp("teeth", [box("tooth", [0, 0, 0], [.055, .05, .05], IRON, round=.15)], repeat=rad(14, .188, "x")),
                          torus("rim", [.036, 0, 0], .135, .008, IRON_L, "x"),
                          grp("rivets", [ball("rivet", [0, 0, 0], .025, IRON_L)], at=[.036, 0, 0], repeat=rad(8, .158, "x"))], at=[X-.085, y, z])]
    iron = [grp("side", plate, mirror="x"), cyl("axle", [0, y, z], .035, .9, IRON_L, axis="x", round=.2),
            box("crank", [X+.1, y-.11, z], [.04, .28, .055], IRON_L, round=.4), cyl("crank_boss", [X+.1, y, z], .05, .06, IRON, axis="x", round=.3),
            cyl("pin", [X+.18, y-.23, z], .018, .16, IRON_L, axis="x", round=.4)]
    R = .115
    wound = lathe("wound", [0, y, z], [[.08, -.25]]+[[R if i % 2 else R-.022, -.23+i*.02875] for i in range(17)]+[[.08, .25]], "#77644a", axis="x")
    ch, ln = chain("Chain", [.07, y-.02, z+R+.012], .84, link=.085)
    wood = [cyl("grip", [X+.245, y-.23, z], .037, .14, OAK_L, axis="x", round=.35)]
    return ("Mass: two bolted wall plates (mirrored, back on z 0) carrying a grooved drum between two toothed wheels on an axle. Added: crank with wooden grip on one side, hanging chain (kit).",
            [M(iron+[ch]), L("Drum", [wound], .6, .6), W(wood)])


ALL = [(dock_end_roped, "architecture/docks"), (dock_section, "architecture/docks"), (crane_dock, "props/workshop"), (bollard_roped, "props/street"),
       (rack_fish, "props/market"), (rail_hitching, "props/street"), (hoist_beam, "props/workshop"), (winch_chain, "props/workshop")]

if __name__ == "__main__":
    for f, cat in ALL:
        if sys.argv[1:] and f.__name__ not in sys.argv[1:]: continue
        about, layers = f()
        p = ROOT/"fantasy"/cat/f.__name__/"candidates/c01.json"
        p.write_text(json.dumps({"about": about, "layers": layers}, indent=1))
        print(f.__name__)
