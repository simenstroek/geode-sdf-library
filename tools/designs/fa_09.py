"""Fantasy batch FA09: arches, doors, gate, barred door and window."""
import json, math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from fantasy_kit import *
from sdfkit import almond

ROOT = pathlib.Path(__file__).resolve().parents[2]


def rock(r):
    return r.choice([STONE, STONE, STONE_L, STONE_D])


def rot(a):
    return round(a, 2)


def sector(n, cx, cy, R, a0, a1, d, c, z=0):
    """Wedge stone: a disc of radius R kept between angles a0..a1 (degrees), edges chamfered. The bore is cut by the caller."""
    half = lambda m, a: grp(m, [box("h", [0, R/2+.03, 0], [2*R+.1, R+.06, d+.1], c)], rotate=[0, 0, rot(a)], mode="intersect", blend=.022, chamfer=True)
    return grp(n, [cyl("disc", [0, 0, 0], R, d, c, axis="z", round=.06), half("from", a0), half("to", a1-180)], at=[cx, cy, z])


def courses(n, side, x, y0, y1, widths, t, r, gap=.02):
    """One jamb of rough blocks: inner face at side*x, the widths alternating to tooth outward, some standing proud."""
    h = (y1-y0)/len(widths); out = []
    for i, w in enumerate(widths):
        d = t + r.choice([0, 0, .035, .06]); w2 = w + r.uniform(-.02, .02)
        out.append(box(f"{n}{i}", [side*(x+w2/2), y0+h*(i+.5), r.uniform(-.008, .008)], [w2, h-gap, d], rock(r), round=.16))
    return out


def chips(n, pts, t, c=STONE_D):
    """Knocked-off corners: small tilted cubes at (x, y) on the front or back face (sign of the third value)."""
    return [box(f"{n}{i}", [x, y, s*(t/2+.035)], [.09, .09, .09], c, rotate=[35, 30, 45], mode="sub") for i, (x, y, s) in enumerate(pts)]


def block_arch(W, spring, t, ringw, n=11, seed=1, jambs=True, key=.11, ncourse=6):
    """The set's round arch of rough blocks: opening half width W, centre at y = spring, wall depth t.
    A recessed joint core, wedge stones of differing length with a bigger keystone, and toothed jambs."""
    r = random.Random(seed); step = 180/n; R = W+ringw
    core = grp("core", [cyl("disc", [0, spring, 0], R-.07, t-.09, JOINT, axis="z"),
                        cyl("bore", [0, spring, 0], W+.025, t+.2, JOINT, axis="z", mode="sub"),
                        box("upper", [0, spring+R/2, 0], [2*R, R, t+.2], JOINT, mode="intersect")])
    stones = []
    for i in range(n):
        k = i == n//2
        a0, a1 = i*step, (i+1)*step
        if k: a0, a1 = a0-1.6, a1+1.6
        elif i == n//2-1: a1 -= 1.6
        elif i == n//2+1: a0 += 1.6
        Ri = R+key if k else R+r.uniform(-.035, .035)
        stones.append(sector(f"key" if k else f"v{i}", 0, spring, Ri, a0+.22, a1-.22, t+(.09 if k else r.choice([0, 0, .025, .05])), STONE_L if k else rock(r)))
    ringg = grp("voussoirs", stones+[cyl("soffit", [0, spring, 0], W, t+.3, STONE_D, axis="z", mode="sub")])
    out = [core, ringg]
    if jambs:
        for side, nm in ((1, "right"), (-1, "left")):
            widths = [ringw+(.11 if (i+(side < 0)) % 2 == 0 else -.03) for i in range(ncourse)]
            widths[0] = ringw+.1
            out += courses(nm, side, W, 0, spring, widths, t, r)
            out.append(box(f"{nm}_core", [side*(W+.025+ringw*.35), spring/2, 0], [ringw*.7, spring, t-.09], JOINT))
        out.append(grp("chips", chips("c", [(W+.01, spring*.5, 1), (-W-.01, spring*.17, 1), (-W-ringw-.02, spring*.83, -1), (W+ringw*.9, .02+spring/ncourse, -1)], t), mode="sub"))
    return out


# ---- arches ----
def arch_round():
    W, sp, t, rw = .84, 2.2, .46, .40
    r = random.Random(4)
    shapes = block_arch(W, sp, t, rw, n=11, seed=4, jambs=False, key=.1)
    y0, y1 = .34, sp-.2; h = (y1-y0)/5
    pier = [box("core", [W+rw/2, (y0+y1)/2, 0], [rw-.07, y1-y0, t-.07], JOINT)]
    for i in range(5):
        y = y0+h*(i+.5)
        pier.append(box(f"block{i}", [W+rw/2+r.uniform(-.006, .006), y, 0], [rw, h-.018, t], rock(r), round=.06))
        # attached pilaster strip on front, back and soffit side, sharing the courses
        pier.append(box(f"strip{i}", [W+rw*.4, y, 0], [rw*.42, h-.018, t+.12], rock(r), round=.05))
        pier.append(box(f"inner{i}", [W+.02, y, 0], [.1, h-.018, t*.46], rock(r), round=.05))
    pier += [box("plinth", [W+rw/2, .09, 0], [rw+.2, .18, t+.24], STONE_D, round=.06),
             box("base_step", [W+rw/2, .235, 0], [rw+.12, .11, t+.18], STONE, round=.04),
             cyl("base_roll_f", [W+rw/2, .3, t/2+.04], .05, rw+.08, STONE_L, axis="x", round=.15, mirror="z"),
             box("base_neck", [W+rw/2, .325, 0], [rw+.06, .07, t+.08], STONE_L),
             box("neck", [W+rw/2, sp-.17, 0], [rw+.05, .06, t+.15], STONE, round=.05),
             box("bed", [W+rw/2, sp-.11, 0], [rw+.11, .07, t+.2], STONE_L, round=.05),
             box("abacus", [W+rw/2, sp-.04, 0], [rw+.19, .08, t+.28], STONE_L, round=.08)]
    shapes.append(grp("piers", pier, mirror="x"))
    shapes.append(grp("chips", chips("c", [(W+rw+.1, .18, 1), (-W-.05, sp-.02, 1), (-W-rw, 1.1, -1)], t+.1), mode="sub"))
    return "Mass: two block piers and a ring of wedge stones (shared block_arch). Repeats: courses per pier; mirror x for the piers. Joints: stones stand apart over a sunk joint core.", [L("Stone", shapes)]


def torus(n, cx, cy, z, R, a, c, **k):
    """Ring of circular section (axis z): a disc with a half-round rim minus a waisted bore."""
    s = math.sqrt(.5)
    pr = lambda g: [[R+g*a*math.cos(math.radians(d)), a*math.sin(math.radians(d))] for d in (-90, -60, -30, 0, 30, 60, 90)]
    bore = [[R, -a-.1]] + pr(-1) + [[R, a+.1]]
    return grp(n, [lathe("rim", [0, 0, 0], pr(1), c, axis="z"), lathe("bore", [0, 0, 0], bore, c, axis="z", mode="sub")], at=[cx, cy, z], **k)


def arch_pointed():
    W, sp, c = .86, 1.85, .5
    R = W+c; base = .36
    # profile: three orders (u outward from the opening, half depth), a roll on each arris and a hollow beside it
    orders = [(0, .14, .11), (.14, .28, .2), (.28, .43, .29)]
    rolls = [(.035, .1), (.175, .19), (.315, .28)]
    holl = [(.105, .125), (.245, .215), (.385, .305)]
    arc, sh = [], []
    for i, (u0, u1, d) in enumerate(orders):
        col = [STONE, STONE, STONE_L][i]
        arc.append(grp(f"order{i}", [cyl("o", [-c, sp, 0], R+u1, 2*d, col, axis="z"), cyl("i", [-c, sp, 0], R+u0-(.004 if i else 0), 2*d+1, col, axis="z", mode="sub")]))
        sh.append(box(f"order{i}", [W+(u0+u1)/2, (base+sp)/2, 0], [u1-u0+.004, sp-base, 2*d], col))
    for i, ((u, z), (hu, hz)) in enumerate(zip(rolls, holl)):
        for s, nm in ((1, "f"), (-1, "b")):
            arc.append(torus(f"roll{i}{nm}", -c, sp, s*z, R+u, .042, STONE_L))
            sh.append(cyl(f"roll{i}{nm}", [W+u, (base+sp)/2, s*z], .042, sp-base, STONE_L))
    for i, (hu, hz) in enumerate(holl):
        for s, nm in ((1, "f"), (-1, "b")):
            arc.append(torus(f"hollow{i}{nm}", -c, sp, s*hz, R+hu, .036, STONE_D, mode="sub"))
            sh.append(cyl(f"hollow{i}{nm}", [W+hu, (base+sp)/2, s*hz], .036, sp-base, STONE_D, mode="sub"))
    for i, a in enumerate((11, 23, 35, 47, 58)):
        m = R+.22; q = math.radians(a)
        arc.append(box(f"joint{i}", [-c+m*math.cos(q), sp+m*math.sin(q), 0], [.62, .01, .9], JOINT, rotate=[0, 0, a], mode="seam", blend=.012))
    arc.append(box("springing", [1.0, sp+1.2, 0], [2.6, 2.4, 1], STONE, mode="intersect"))
    for i, y in enumerate((.72, 1.09, 1.46)):
        sh.append(box(f"bed{i}", [W+.22, y, 0], [.7, .01, .9], JOINT, mode="seam", blend=.012))
    stepped = lambda n, y, h, g, col: grp(n, [box(f"s{i}", [W+(u0+u1)/2, y, 0], [u1-u0+2*g, h, 2*(d+g)+.02], col, round=.04) for i, (u0, u1, d) in enumerate(orders)])
    side = sh + [box("plinth", [W+.215, .08, 0], [.6, .16, .76], STONE_D, round=.06),
                 stepped("base_low", .22, .13, .055, STONE), stepped("base_mid", .31, .06, .03, STONE_L), stepped("base_top", .36, .04, .045, STONE_L),
                 stepped("neck", sp-.14, .05, .025, STONE), stepped("bell", sp-.07, .09, .045, STONE), stepped("abacus", sp+.01, .08, .08, STONE_L)]
    shapes = [grp("Arch", arc, mirror="x"), grp("Shafts", side, mirror="x"),
              grp("chips", chips("c", [(W+.5, .17, 1), (-W-.45, sp+.04, 1), (-W-.42, 1.0, -1), (.75, sp+1.27, 1)], .56), mode="sub")]
    return "Mass: one moulded section (three stepped orders, rolls and hollows) as straight shafts below the springing and as rings about two centres above, so it runs unbroken. Symmetry: mirror x. Joints: seam cuts.", [L("Stone", shapes)]


# ---- doors ----
def leaf(n, x0, x1, W, spring, board, zt=.09, y0=.03):
    """Plank leaf between x0 and x1 inside a round head (radius W at spring): board seams cut in both faces."""
    g = .008
    shape = grp("outline", [box("body", [(x0+x1)/2, (y0+spring)/2, 0], [x1-x0, spring-y0, zt], OAK),
                            grp("head", [cyl("d", [0, spring, 0], W-g, zt, OAK, axis="z"),
                                         box("cut", [(x0+x1)/2, spring+W/2, 0], [x1-x0, W+.01, 1], OAK, mode="intersect")])])
    m = round((x1-x0)/board); s = (x1-x0)/m
    seams = grp("seams", [box("s", [0, (spring+W)/2, zt/2], [.016, spring+W+.2, .032], OAK_D, mirror="z")],
                at=[(x0+x1)/2, 0, 0], repeat=lin(m-1, 1, 1, s, 0, 0), mode="sub")
    return grp(n, [shape, seams]), m, s


def strap(n, x, y, length, d, z):
    """Forged strap hinge from the hanging edge at x, running d (+1/-1) for `length`, its end a fleur with a spear point."""
    tip = x+d*length
    k = [box("bar", [x+d*(length-.06)/2, 0, 0], [length-.06, .075, .022], IRON, round=.1),
         almond("spear", [tip, 0, 0], .042, .11, .022, IRON, rotate=[0, 0, 90]),
         almond("leaf_up", [tip-d*.1, .06, 0], .025, .08, .02, IRON, rotate=[0, 0, -45*d]),
         almond("leaf_dn", [tip-d*.1, -.06, 0], .025, .08, .02, IRON, rotate=[0, 0, 45*d]),
         box("collar", [tip-d*.13, 0, .004], [.035, .11, .026], IRON_L, round=.2),
         cyl("knuckle", [x, 0, .005], .032, .17, IRON, round=.2),
         grp("nails", [ball("nail", [0, 0, .012], [.038, .038, .028], IRON_L)], at=[x+d*(length-.2)/2, 0, 0], repeat=lin(4, 1, 1, (length-.24)/3, 0, 0))]
    return grp(n, k, at=[0, y, z])


def ring_handle(n, x, y, z):
    return grp(n, [cyl("plate", [0, 0, .008], .085, .018, IRON, axis="z", round=.2),
                   box("diamond", [0, 0, .006], [.15, .15, .014], IRON, rotate=[0, 0, 45]),
                   ball("boss", [0, .02, .025], [.065, .065, .05], IRON_L),
                   grp("ring", [cyl("o", [0, -.065, .034], .09, .028, IRON, axis="z", round=.5), cyl("i", [0, -.065, .034], .062, .1, IRON, axis="z", mode="sub")]),
                   ball("eye", [0, .022, .042], [.04, .055, .032], IRON)], at=[x, y, z])


def ledges(n, x0, x1, ys, z):
    """Back of a leaf: ledges and braces nailed across the boards."""
    w = x1-x0-.08; cx = (x0+x1)/2
    k = [box(f"ledge{i}", [cx, y, z], [w, .13, .035], OAK_D, round=.06) for i, y in enumerate(ys)]
    nails = []
    for i, (p, q) in enumerate(zip(ys, ys[1:])):
        dx, dy = w-.1, q-p-.13
        k.append(box(f"brace{i}", [cx, (p+q)/2, z+.004], [math.hypot(dx, dy), .1, .028], OAK, rotate=[0, 0, rot(math.degrees(math.atan2(dy, dx)))], round=.05))
    for i, y in enumerate(ys):
        nails.append(grp(f"nails{i}", [ball("nail", [0, 0, 0], [.035, .035, .024], IRON_L)], at=[cx, y, z-.018], repeat=lin(5, 1, 1, (w-.08)/4, 0, 0)))
    return grp(n, k), grp(n+"_nails", nails)


def door_single_arch():
    W, sp, t = .63, 1.78, .4
    stone = block_arch(W, sp, t, .32, n=11, seed=7, key=.1, ncourse=6)
    lf, m, s = leaf("Leaf", -W+.008, W-.008, W, sp, .21)
    wood = [lf, box("proud_board", [-.5*s, 1.0, .042], [s-.022, 1.9, .012], OAK, round=.1),
            box("worn", [.2, .03, .05], [.16, .05, .06], OAK_D, rotate=[0, 0, 12], mode="sub")]
    back, bn = ledges("Ledges", -W, W, [.28, 1.02, 1.76], -.058)
    wood.append(back)
    iron = [strap(f"strap{i}", -W+.04, y, .92, 1, .052) for i, y in enumerate((.3, 1.05, 1.78))]
    iron += [ring_handle("handle", W-.2, 1.43, .045), bn]
    return "Mass: block_arch doorway, one plank leaf with board seams. Three strap hinges with spear fleurs, ring on a plate, ledges and braces on the back.", [L("Stone", stone), L("Wood", wood), L("Metal", iron, .45, .8)]


def door_double_arch():
    W, sp, t = .93, 1.88, .44
    stone = block_arch(W, sp, t, .35, n=13, seed=11, key=.12, ncourse=6)
    right, m, s = leaf("Right_leaf", .006, W-.008, W, sp, .185)
    left, _, _ = leaf("Left_leaf", -W+.008, -.006, W, sp, .185)
    wood = [right, left, box("meeting_stile", [.03, (sp+W)/2, .046], [.075, sp+W-.05, .026], OAK_D, round=.15)]
    back_r, nr = ledges("Ledges_right", .006, W, [.3, 1.08, 1.86], -.058)
    back_l, nl = ledges("Ledges_left", -W, -.006, [.3, 1.08, 1.86], -.058)
    wood += [back_r, back_l]
    iron = [nr, nl]
    for side, d, nm in ((1, -1, "right"), (-1, 1, "left")):
        iron += [strap(f"{nm}_strap{i}", side*(W-.035), y, .66, d, .052) for i, y in enumerate((.62, 1.72))]
    iron += [ring_handle("handle_r", .2, 1.22, .045), ring_handle("handle_l", -.14, 1.22, .045),
             grp("kick_plates", [box("plate", [W/2, .17, .048], [W-.07, .24, .016], IRON, round=.05),
                                 grp("nails", [ball("nail", [0, 0, 0], [.038, .038, .028], IRON_L)], at=[W/2, .17, .058], repeat=lin(5, 2, 1, (W-.2)/4, .15, 0))], mirror="x")]
    return "Mass: block_arch doorway, two plank leaves with board seams and a cover stile. Strap hinges with spear fleurs, two ring handles, studded kick plates, ledges behind.", [L("Stone", stone), L("Wood", wood), L("Metal", iron, .45, .8)]


def gate_portcullis():
    W, sp, t = .96, 1.98, .46
    stone = block_arch(W, sp, t, .36, n=13, seed=17, key=.13, ncourse=8)
    E = W+.09; rust = "#5d4d44"
    clip = lambda: [box("low", [0, sp/2, 0], [2*E, sp, 1], rust), cyl("top", [0, sp, 0], E, 1, rust, axis="z")]
    nv, sv = 7, .262
    nh, sh = 9, .31
    bars = [grp("uprights", [grp("bar", [box("v", [0, 1.72, 0], [.065, 3.1, .055], rust, round=.12),
                                        lathe("foot", [0, .1, 0], [[0, -.1], [.042, .03], [.03, .075]], IRON)], repeat=lin(nv, 1, 1, sv, 0, 0)),
                             grp("in_arch", clip(), mode="intersect")]),
            grp("rails", [box("h", [0, .36+sh*(nh-1)/2, .038], [2*E, .07, .032], rust, round=.12, repeat=lin(1, nh, 1, 0, sh, 0)), grp("in_arch", clip(), mode="intersect")])]
    nails = grp("rivets", [ball("r", [0, .36+sh*(nh-1)/2, .056], [.045, .045, .032], IRON_L, repeat=lin(nv, nh, 1, sv, sh, 0)),
                           ball("rb", [0, .36+sh*(nh-1)/2, -.029], [.045, .045, .032], IRON_L, repeat=lin(nv, nh, 1, sv, sh, 0)),
                           grp("in_arch", [box("low", [0, sp/2, 0], [2*W, sp, 1], IRON), cyl("top", [0, sp, 0], W, 1, IRON, axis="z")], mode="intersect")])
    return "Mass: block_arch gateway with an iron grid whose ends sink into the jambs; uprights end in spikes. Repeats: uprights, rails and rivets front and back.", [L("Stone", stone), L("Metal", bars+[nails], .5, .75)]


def door_barred():
    W, H, t = .6, 2.14, .4
    r = random.Random(23)
    stone = []
    for side, nm in ((1, "right"), (-1, "left")):
        widths = [.4 if (i+(side < 0)) % 2 == 0 else .26 for i in range(7)]
        stone += courses(nm, side, W, 0, H, widths, t, r)
        stone.append(box(f"{nm}_core", [side*(W+.14), H/2, 0], [.2, H, t-.09], JOINT))
    stone.append(box("lintel_core", [0, H+.17, 0], [2*W+.4, .26, t-.09], JOINT))
    for i, (x, w) in enumerate(((-.64, .5), (-.01, .72), (.63, .52))):
        stone.append(box(f"lintel{i}", [x, H+.185, 0], [w, .35+r.uniform(-.012, .012), t+r.choice([.02, .05])], rock(r), round=.12))
    stone.append(grp("chips", chips("c", [(W, 1.2, 1), (-W-.4, .9, -1), (.27, H+.35, 1), (-W-.02, H+.02, 1)], t), mode="sub"))
    w, top = 2*W-.04, H-.02
    door = [box("stile", [w/2-.035, (top+.04)/2, 0], [.07, top-.04, .06], IRON, mirror="x", round=.08),
            grp("uprights", [cyl("bar", [0, top/2+.02, 0], .024, top-.08, IRON)], repeat=lin(5, 1, 1, w/6, 0, 0)),
            box("rail", [0, .075, 0], [w, .07, .06], IRON, round=.08),
            box("rails", [0, (.075+top-.035)/2, 0], [w, .06, .052], IRON, round=.08, repeat=lin(1, 4, 1, 0, (top-.11)/5, 0)),
            box("head_rail", [0, top-.035, 0], [w, .07, .06], IRON, round=.08),
            grp("rivets", [ball("r", [0, (.075+top-.035)/2, .03], [.034, .034, .022], IRON_L, repeat=lin(5, 4, 1, w/6, (top-.11)/5, 0), mirror="z")]),
            grp("lock", [box("case", [-w/2+.13, 1.0, 0], [.22, .28, .11], IRON, round=.1),
                         cyl("key_eye", [-w/2+.13, 1.03, .065], .025, .05, "#1d1d1f", axis="z", mode="sub", mirror="z"),
                         box("key_slot", [-w/2+.13, .985, .065], [.022, .07, .05], "#1d1d1f", mode="sub", mirror="z"),
                         box("hasp", [-w/2-.02, 1.0, 0], [.14, .055, .045], IRON_L, round=.2)]),
            grp("hinges", [box("strap", [w/2-.1, 0, 0], [.24, .08, .08], IRON, round=.15), cyl("knuckle", [w/2+.015, 0, 0], .042, .18, IRON, round=.15),
                           cyl("pin", [w/2+.015, .1, 0], .022, .05, IRON_L, round=.5),
                           ball("n", [w/2-.15, 0, .04], [.036, .036, .024], IRON_L, mirror="z")], at=[0, 1.07, 0], repeat=lin(1, 2, 1, 0, 1.3, 0))]
    return "Mass: square frame of toothed blocks, three-piece lintel; iron bar door with lock box, hasp into the jamb, two pintle hinges. Both faces alike.", [L("Stone", stone), L("Metal", door, .45, .8)]


def window_barred():
    W, H, t, b = .6, .82, .36, .25          # opening half width and height, depth, block size
    r = random.Random(31)
    stone = []
    for y, nm in ((b/2, "sill"), (b+H+b/2, "head")):
        x = -W-b
        for i, w in enumerate([.26, .23, .27, .22, .25, .23, .24]):
            w *= (2*W+2*b)/1.70
            stone.append(box(f"{nm}{i}", [x+w/2, y+r.uniform(-.008, .008), r.uniform(-.008, .008)], [w-.018, b-.012, t+r.choice([0, .02, .05])], rock(r), round=.2))
            x += w
    for side, nm in ((1, "right"), (-1, "left")):
        stone += courses(nm, side, W, b, b+H, [b, b+.05, b] if side > 0 else [b+.04, b, b+.03], t, r)
    stone.append(grp("core", [box("o", [0, b+H/2, 0], [2*W+b*1.3, H+b*1.3, t-.1], JOINT), box("i", [0, b+H/2, 0], [2*W+.04, H+.04, 1], JOINT, mode="sub")]))
    stone.append(grp("chips", chips("c", [(W+.02, b+H, 1), (-W-b, b, 1), (.3, 2*b+H, -1), (-.2, 0.0, 1)], t), mode="sub"))
    cy = b+H/2
    iron = [grp("uprights", [cyl("bar", [0, cy, 0], .024, H+.1, IRON)], repeat=lin(5, 1, 1, 2*W/6, 0, 0)),
            grp("rails", [box("rail", [0, 0, 0], [2*W+.1, .036, .036], IRON, round=.2)], at=[0, cy, 0], repeat=lin(1, 3, 1, 0, H/4, 0)),
            grp("collars", [ball("c", [0, 0, 0], [.072, .064, .072], IRON_L)], at=[0, cy, 0], repeat=lin(5, 3, 1, 2*W/6, H/4, 0))]
    return "Mass: square frame of rough blocks all round; iron grid let into the stone, a collar at every crossing.", [L("Stone", stone), L("Metal", iron, .45, .8)]


TYPES = {arch_pointed: "arches", arch_round: "arches", door_double_arch: "doors", door_single_arch: "doors",
         gate_portcullis: "doors", door_barred: "doors", window_barred: "windows"}

if __name__ == "__main__":
    for f, cat in TYPES.items():
        if sys.argv[1:] and f.__name__ not in sys.argv[1:]: continue
        d = ROOT/"fantasy/architecture"/cat/f.__name__/"candidates"
        about, layers = f()
        (d/"c01.json").write_text(json.dumps({"about": about, "layers": layers}, indent=1))
        print(f.__name__)
