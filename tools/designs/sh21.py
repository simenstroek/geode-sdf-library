"""SH21: Native American fittings, frames, walls, fences, shelters from reference sheets, and a First Nations notched post.
Usage: python tools/designs/sh21.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from he01 import spl, R
from sh19 import wrap

FUN, TYPES = {}, {}
NA = "native_american/architecture/"
def design(p):
    def f(fn):
        t = p.split("/")[-1]; TYPES[t] = p; FUN[t] = fn; return fn
    return f
def M(m, **k): return {"material": m, **k}
def tags(is_, aka, mount, layers, **k): return {"schema": 1, "is": is_, "aka": aka, "mount": mount, "layers": layers, **k}
def r4(v): return round(float(v), 4)
def sin(a): return math.sin(math.radians(a))
def cos(a): return math.cos(math.radians(a))
def walls(x=1.5): return {"left": {"joins": "wall", "at": [-x, 0, 0], "dir": [-1, 0, 0]}, "right": {"joins": "wall", "at": [x, 0, 0], "dir": [1, 0, 0]}}
def bx(n, x0, x1, y0, y1, z0, z1, c, rd=0, **k): return box(n, R([(x0+x1)/2, (y0+y1)/2, (z0+z1)/2]), R([x1-x0, y1-y0, z1-z0]), c, round=rd, **k)
def rod(n, a, b, r, c, rd=.2, **k): return {"name": n, "brush": "cylinder", "from": R(a), "to": R(b), "radius": r4(r), "color": c, "round": rd, "blend": 0, **k}
def bent(n, pts, c, blend=0, **k):
    """Pole through points (x, y, z, radius)."""
    return spl(n, pts, c, blend, **k)
def count(x): return sum(count(q) for q in x["children"]) if "children" in x else 1

AD, AD_D, AD_L = "#cfa87a", "#b08a5f", "#dbba8e"
ROPE, ROPE_D = "#c0a06a", "#8f7246"
POLE = ["#8a6a4a", "#7b5b3e", "#98795a", "#85603f"]
BARK = ["#8a6248", "#6f4e3a", "#a27a5c", "#7a6a5e", "#96705a", "#b08c6c"]
BARK_D, INNER = "#4a3426", "#b98a60"

def bark_row(n, x0, x1, y0, y1, z, seed, w=.19, t=.035, tilt=3.0, ragged=.09, lines=True, clip=True):
    """A course of overlapping bark strips on the face +z, bottom edges ragged and standing out."""
    rn = random.Random(seed); m = max(1, round((x1-x0)/w)); ws = [rn.uniform(.7, 1.3) for _ in range(m)]; k = (x1-x0)/sum(ws); x = x0; out = []
    h = y1-y0; dz = sin(tilt)*h/2
    for i, q in enumerate(ws):
        q *= k; b = y0+rn.uniform(-ragged, ragged)*(1 if y0 > .05 else 0); top = y1-rn.uniform(0, .03)
        zz = z+(i % 2)*t*.45+rn.uniform(-.004, .004); c = BARK[(i*5+rn.randrange(3)) % len(BARK)]
        a = max(x0, x-.012); e = min(x1, x+q+.012)
        out.append(box(f"{n}{i}", R([(a+e)/2, (b+top)/2, zz]), R([e-a, top-b, t]), c, round=.12, rotate=[r4(-tilt), 0, r4(rn.uniform(-1, 1)) if (a > x0+.05 and e < x1-.05) else 0]))
        if lines:
            for j in range(2):
                yy = rn.uniform(b+.12, top-.15); ll = rn.uniform(.06, min(.13, q*.8))
                zs = zz+sin(tilt)*((b+top)/2-yy)+t/2
                out.append(box(f"{n}l{i}_{j}", R([x+q/2+rn.uniform(-.02, .02), yy, zs]), [r4(ll), .016, .012], BARK_D, round=.3))
        x += q
    return grp(n, out)

# ================================================================ PART 1
@design("first_nations/architecture/posts/post_notched")
def post_notched():
    W, WD, WL = "#9a6c46", "#4a2c18", "#b3845a"
    a = .31; rn = random.Random(5)
    shaft = [bx("shaft", -a, a, 0, 2.46, -a, a, W, .03),
             bx("neck", -.215, .215, 2.40, 3.02, -.215, .215, WL, .04),
             bx("cheek", -.215, .215, 2.40, 2.76, -a+.02, a-.02, W, .04),
             bx("top_slot", -.035, .035, 2.66, 3.2, -.4, .4, WD, mode="sub"),
             bx("notch_f", -.09, .09, 2.02, 2.30, a-.17, .5, WD, mode="sub", mirror="z"),
             bx("notch_s", a-.17, .5, 2.02, 2.30, -.09, .09, WD, mode="sub", mirror="x")]
    cuts = []
    for f, ry in enumerate((0, 90, 180, 270)):
        k = []
        for j, (x, y, ln, d) in enumerate(((-.17, .55, 1.0, .019), (.12, .95, 1.5, .015), (-.06, 1.75, .9, .017), (.21, 1.95, .7, .02), (-.22, 1.45, .8, .013))):
            x += rn.uniform(-.04, .04); y += rn.uniform(-.2, .2); Rr = .24
            k.append(cyl(f"facet{j}", R([x, y, a+Rr-d]), Rr, r4(ln), ["#8c5f3c", "#a87850", "#94663f"][(j+f) % 3], rotate=[0, 0, r4(rn.uniform(-2.5, 2.5))], round=.02))
        for j, (x, y0, y1) in enumerate((((.07, -.05, .85), (-.12, 1.25, 1.95), (.17, 1.45, 2.5)), ((-.1, -.05, .65), (.1, .9, 1.9), (-.16, 2.0, 2.5)), ((.13, -.05, 1.1), (-.08, 1.6, 2.5), (.2, .3, .8)), ((-.02, -.05, .7), (.15, 1.2, 2.1), (-.18, .8, 1.5)))[f]):
            k.append(spl(f"crack{j}", [(x, y0, a, .014), (x+.02, y0+(y1-y0)*.35, a, .017), (x-.008, y0+(y1-y0)*.7, a, .013), (x+.012, y1, a, .01)], WD))
        cuts.append(grp(f"face{f}", k, rotate=[0, ry, 0], mode="sub"))
    for j, (sx, sz, y, h) in enumerate(((1, 1, .25, .4), (-1, 1, 1.3, .5), (1, -1, 1.7, .35), (-1, -1, .7, .45), (1, 1, 1.95, .25))):
        cuts.append(box(f"nick{j}", [sx*(a+.022), y, sz*(a+.022)], [.1, h, .1], "#8c5f3c", rotate=[0, 45, 0], mode="sub", round=.3))
    about = ("Mass: a heavy square hewn cedar post with a narrower split head. Cut: through notches on the four faces under the shoulder, long shallow adze facets, deep vertical cracks, small nicks on the corners.")
    return about, tags("post", ["notched post", "cedar post", "house post", "beam post", "timber pillar"], "ground", {"Wood": M("cedar", finish=["carved"])}), [L("Wood", shaft+cuts, .85)]


@design(NA+"interior/fire_pit_deflector")
def fire_pit_deflector():
    rn = random.Random(8); C = ["#bfa17c", "#cdb08a", "#b3936e", "#c4a27a"]
    stones = []
    for i, (y, h, rr, m) in enumerate(((.075, .165, .585, 15), (.215, .15, .575, 15), (.35, .15, .565, 14))):
        for j in range(m):
            an = 360*j/m+i*12+rn.uniform(-3, 3); w = 2*math.pi*rr/m
            stones.append(box(f"s{i}_{j}", R([rr*sin(an), y+rn.uniform(-.006, .006), rr*cos(an)]), R([w*1.0-.008+rn.uniform(-.015, .015), h, .22+rn.uniform(-.02, .02)]), C[(j*3+i) % 4], rotate=[r4(rn.uniform(-3, 3)), r4(an), r4(rn.uniform(-3, 3))], round=.45))
    core = grp("core", [cyl("o", [0, .2, 0], .61, .38, AD_D), cyl("i", [0, .2, 0], .51, .6, AD_D, mode="sub")])
    slab = grp("deflector", [box("slab", [0, .50, 0], [.50, .76, .14], "#a8674a", round=.1), cyl("head", [0, .86, 0], .25, .14, "#a8674a", axis="z", round=.15, blend=.05),
                             box("c1", [.29, 1.04, 0], [.2, .3, .3], "#a8674a", rotate=[0, 0, 40], mode="sub"), box("c2", [-.33, .93, 0], [.2, .34, .3], "#a8674a", rotate=[0, 0, -28], mode="sub"),
                             box("chip", [.1, .7, .11], [.4, .4, .1], "#9a5c42", rotate=[6, 14, 20], mode="sub")], at=[.1, 0, -.42], rotate=[-6, -8, 0])
    ash = [cyl("bed", [0, .06, 0], .53, .12, "#77726a"), ball("heap", [0, .11, .02], [.62, .14, .62], "#8a847a", blend=.05)]
    wood = []
    for i in range(8):
        an = i*45+rn.uniform(-12, 12); r1 = rn.uniform(.33, .43)
        p = (r1*sin(an), .15, r1*cos(an)); q = (-.04*sin(an), .23+.015*(i % 3), -.04*cos(an))
        wood.append(rod(f"stick{i}", p, q, .034, ["#4a3a2e", "#6b4e36", "#36302b"][i % 3], .3))
    about = ("Mass: a round stone-lined pit three courses high with an upright red deflector slab at the back. Added: rounded blocks, an ash bed and charred sticks laid in a star, unlit, fire socket.")
    sockets = {"flame": {"for": "fire", "at": [0, .24, 0], "size": .5}}
    return about, tags("fire_pit", ["fire pit", "hearth", "campfire ring", "stone fire ring", "kiva hearth"], "ground", {"Sandstone": M("sandstone"), "Ash": M("ash"), "Charcoal": M("charcoal")}, sockets=sockets, setting=["home"]), \
        [L("Sandstone", stones+[core, slab], .92), L("Ash", ash, .98), L("Charcoal", wood, .9)]


@design(NA+"interior/niche_adobe")
def niche_adobe():
    C, Cd = "#c8915f", "#a97448"
    def arch(n, w, y0, ys, z0, z1, c, rd=.0, **k):
        return grp(n, [bx("b", -w, w, y0, ys, z0, z1, c, rd), cyl("t", [0, ys, (z0+z1)/2], w, z1-z0, c, axis="z", round=min(rd, .12))], **k)
    body = [arch("mass", .41, 0, .60, -.255, .30, C, .08), ball("lump", [-.30, .25, .2], [.2, .4, .2], C, blend=.08), ball("lump2", [.22, .84, .19], [.3, .2, .22], C, blend=.08),
            ball("lump3", [.33, .12, .2], [.18, .2, .2], C, blend=.08), box("floor_cut", [0, -.3, 0], [2, .6, 2], C, mode="sub"),
            arch("recess", .235, .20, .64, -.09, .6, Cd, .02, mode="sub", blend=.025),
            arch("splay", .265, .185, .64, .255, .6, C, .02, mode="sub", blend=.04),
            spl("crack", [(.30, .72, .302, .01), (.33, .60, .302, .012), (.31, .50, .302, .01)], "#8d5f3a", mode="sub"),
            spl("crack2", [(-.12, .13, .302, .01), (-.02, .09, .302, .012), (.05, .03, .302, .01)], "#8d5f3a", mode="sub")]
    about = "Mass: a thick round-headed adobe surround, hand smoothed with slight swells. Cut: a deep arched recess with a flat floor to stand things on. Set into a wall."
    return about, tags("niche", ["wall niche", "alcove", "adobe shelf", "shrine niche", "recess"], "opening", {"Adobe": M("adobe")}, cut={"shape": "arch", "at": [0, .08, 0], "size": [.62, .84]}, setting=["home"]), [L("Adobe", body, .97)]


@design(NA+"floors/floor_stone_spiral")
def floor_stone_spiral():
    C, G = "#c3ab87", "#8d775a"
    k = [bx("slab", -.5, .5, 0, .16, -.5, .5, C, .03)]
    for i, (x, z, ry) in enumerate(((0, .48, 0), (.48, .03, 90), (-.03, -.48, 0), (-.48, -.05, 90))):
        k.append(box(f"joint{i}", [x, .16, z], [.02, .32, .2], G, rotate=[0, ry, 0], mode="sub"))
    k += [grp("dish", [cyl("o", [0, .16, 0], .425, .044, "#b59c78"), cyl("i", [0, .16, 0], .392, .2, "#b59c78", mode="sub")], mode="sub")]
    pts = []
    n = 46
    for i in range(n+1):
        t = i/n; th = t*360*3.25; r = .355-.33*t
        pts.append((r*cos(th), .166, r*sin(th), .027-.006*t))
    k.append(spl("spiral", pts, G, mode="sub"))
    k.append(ball("eye", [.0, .15, -.018], [.05, .05, .05], G, mode="sub"))
    for i, (x, z, d) in enumerate(((.5, .5, .1), (-.5, -.5, .13), (.5, -.22, .06), (-.3, .5, .07))):
        k.append(box(f"chip{i}", [x, .16, z], [d, d, d], "#ad9471", rotate=[35, 45, 20], mode="sub"))
    for i, (x, z) in enumerate(((-.38, .36), (.4, .38), (.36, -.39), (-.41, -.2))):
        k.append(ball(f"pit{i}", [x, .172, z], [.1, .035, .07], "#b7a07e", mode="sub"))
    about = "Mass: a square worn flagstone 1 m across with flat square edges. Cut: a ring groove and a deep spiral of three turns, short joints at the edge middles, chips."
    return about, tags("flagstone", ["spiral floor stone", "paving slab", "floor tile", "carved stone floor", "spiral carving"], "ground", {"Sandstone": M("sandstone", finish=["carved"])}, setting=["ruins", "shrine"]), [L("Sandstone", k, .93)]


@design(NA+"fences/fence_wattle_na")
def fence_wattle_na():
    rn = random.Random(4); W2 = ["#9a7248", "#85603c", "#ad8458", "#8f6a45"]
    posts, weave, cord = [], [], []
    xs = [-.8, -.4, 0, .4, .8]
    for i, x in enumerate(xs):
        h = 1.62+rn.uniform(-.03, .07)
        posts.append(rod(f"post{i}", (x, 0, 0), (x+rn.uniform(-.012, .012), h, 0), .037, W2[i % 4], .25))
    rows = 14
    for j in range(rows):
        y = .17+j*.092; s0 = 1 if j % 2 else -1; z = .048
        pts = [(-1.0, y, s0*z, .027)]
        for i, x in enumerate(xs):
            s = s0*(1 if i % 2 == 0 else -1)
            pts.append((x, y+rn.uniform(-.013, .013), s*(z+.002), .027+rn.uniform(-.004, .004)))
        pts.append((1.0, y, s0*z, .027))
        weave.append(spl(f"weaver{j}", pts, W2[(j*3) % 4]))
    ends = box("ends", [0, 1.0, 0], [2.0, 3, 1], W2[0], mode="intersect")
    for j, (y, z) in enumerate(((.085, .045), (1.48, .045))):
        posts.append(cyl(f"rail{j}", [0, y, z], .036, 2.0, W2[2], axis="x", round=.05))
        for i, x in enumerate(xs):
            cord += wrap(f"tie{j}_{i}", (x, y, z-.02), "y", .062, .028, 2)
    weave.append(ends)
    about = "Mass: a 2 m panel of willow rods woven over and under five upright stakes between two lashed rails. Repeats: rods end flat at both ends at the same depth, stakes keep a .4 m pitch."
    return about, tags("fence", ["wattle fence", "willow fence", "woven fence", "hurdle", "windbreak"], "ground", {"Willow": M("willow"), "Rope": M("rope")}, setting=["farm"]), [L("Willow", [grp("Stakes", posts), grp("Weave", weave)], .85), L("Rope", cord, .95)]


@design(NA+"buildings/frame_wigwam")
def frame_wigwam():
    rn = random.Random(7); Rr, H = 1.72, 2.12
    def rat(y): return Rr*max(0, 1-(y/H)**2)**.55
    def yat(r, H_): return H_*math.sqrt(max(0, 1-(r/Rr)**(1/.55)))
    poles, cord = [], []
    angs = [0, 36, 72, 108, 144]
    for i, a in enumerate(angs):
        Hh = H-.045+i*.022; pts = []
        ts = [-90, -78, -63, -46, -25, 0, 25, 46, 63, 78, 90]
        for t in ts:
            r = rat(H*cos(t)) if abs(t) < 90 else Rr
            y = Hh*cos(t) if abs(t) < 90 else 0
            r = r*(1 if t >= 0 else -1)
            wob = rn.uniform(-.025, .025)
            pts.append((r*cos(a)-wob*sin(a), y, r*sin(a)+wob*cos(a), .054-.016*(y/H)))
        poles.append(spl(f"arch{i}", pts, POLE[i % 4]))
    for j, y in enumerate((.78, 1.55)):
        pts = []
        for q in range(21):
            a = q*18; r = rat(y)+.035
            pts.append((r*cos(a), y+.02*sin(3*a+j*70), r*sin(a), .038))
        poles.append(spl(f"hoop{j}", pts, POLE[(j+2) % 4]))
        for q in range(10):
            a = q*36; r = rat(y)+.02
            yy = y+.02*sin(3*a+j*70)
            cord.append(grp(f"tie{j}_{q}", [cyl("band", [0, 0, 0], .075, .085, ROPE, round=.5), box("x1", [.066, 0, 0], [.03, .17, .035], ROPE_D, rotate=[42, 0, 0], round=.5), box("x2", [.066, 0, 0], [.03, .17, .035], ROPE_D, rotate=[-42, 0, 0], round=.5)], at=R([r*cos(a), yy, r*sin(a)]), rotate=[0, -a, 0]))
    cord += [cyl("crown", [0, H-.01, 0], .11, .13, ROPE, round=.6), box("crown_x", [0, H+.055, 0], [.3, .04, .05], ROPE_D, rotate=[0, 30, 0], round=.5), box("crown_y", [0, H+.055, 0], [.3, .04, .05], ROPE_D, rotate=[0, -40, 0], round=.5)]
    ground = box("above", [0, 3, 0], [6, 6, 6], POLE[0], mode="intersect")
    about = "Mass: a 3.5 m dome of bent saplings without cover. Five arches cross at the crown and two hoops ring them, lashed with cord at every crossing."
    return about, tags("frame", ["wigwam frame", "wickiup frame", "dome frame", "sapling lodge", "sweat lodge frame"], "ground", {"Sapling": M("willow"), "Rope": M("rope")}, setting=["home"]), [L("Sapling", [grp("poles", poles), ground], .9), L("Rope", cord, .95)]


@design(NA+"doors/door_bark")
def door_bark():
    rn = random.Random(9)
    frame, cord = [], []
    for i, x in enumerate((-.56, .56)):
        frame.append(spl(f"post{i}", [(x, -.02, 0, .062), (x+.012*(1 if i else -1), .7, 0, .058), (x-.006, 1.4, 0, .062), (x, 1.98+i*.04, 0, .055)], POLE[i]))
        for j, y in enumerate((.22, .95, 1.55)): cord += wrap(f"band{i}_{j}", (x, y, 0), "y", .062, .032, 3)
        cord += [rod(f"tie{i}a", (x-.09, 1.74, .085), (x+.09, 1.92, .085), .022, ROPE, 1), rod(f"tie{i}b", (x-.09, 1.92, .085), (x+.09, 1.74, .085), .022, ROPE, 1)]
    frame.append(cyl("bar", [0, 1.83, .035], .062, 1.42, POLE[2], axis="x", round=.15))
    frame.append(box("floor", [0, -1, 0], [3, 2, 2], POLE[0], mode="sub"))
    flap = [bx("back", -.485, .485, .08, 1.66, -.022, .022, BARK_D)]
    flap += [bark_row("low", -.495, .495, .07, .68, .03, 1, w=.15), bark_row("mid", -.495, .495, .6, 1.2, .04, 2, w=.15), bark_row("top", -.495, .495, 1.1, 1.69, .05, 3, w=.15)]
    flap += [bark_row("back_rows", -.49, .49, .09, .9, -.03, 4, w=.2, tilt=-2, lines=False), bark_row("back_top", -.49, .49, .82, 1.67, -.038, 5, w=.2, tilt=-2, lines=False)]
    flap += [spl("peel", [(-.40, .93, .10, .012), (-.10, .98, .13, .03), (.12, 1.14, .12, .022), (.30, 1.36, .08, .01)], INNER), spl("peel_edge", [(-.42, .91, .10, .02), (-.12, .92, .15, .045), (.05, 1.0, .13, .03), (.16, 1.14, .1, .012)], "#c59a70")]
    loops = []
    for i, x in enumerate((-.34, 0, .34)):
        loops.append(grp(f"loop{i}", [cyl("o", [0, 0, 0], .095, .045, ROPE, axis="x", round=.4), cyl("i", [0, 0, 0], .064, .2, ROPE, axis="x", mode="sub")], at=[x, 1.825, .035]))
        loops.append(rod(f"strap{i}", (x, 1.77, .05), (x, 1.62, .055), .022, ROPE, .8))
    loops += [spl("latch", [(.47, 1.44, .10, .016), (.30, 1.30, .13, .016), (.10, 1.18, .14, .016)], ROPE_D)]
    about = "Mass: two lashed poles and a crossbar carry a hanging flap of overlapping bark strips on cord loops, one strip peeled back diagonally."
    parts = {"flap": {"layers": ["Bark_door", "Rope_door"], "joint": "hinge", "pivot": [0, 1.825, .035], "axis": [1, 0, 0]}}
    return about, tags("door", ["bark door", "door flap", "wigwam door", "longhouse door", "bark curtain"], "opening", {"Wood": M("log"), "Rope": M("rope"), "Bark_door": M("bark"), "Rope_door": M("rope")}, parts=parts, cut={"shape": "rect", "at": [0, 0, 0], "size": [1.12, 1.83]}, setting=["home"]), \
        [L("Wood", frame, .9), L("Rope", cord, .95), L("Bark_door", flap, .95), L("Rope_door", loops, .95)]


@design(NA+"walls/wall_bark")
def wall_bark():
    rn = random.Random(12)
    logs = []
    n = 12; h = 3.0/n
    for i in range(n):
        y = h*(i+.5); r = h*.54
        logs += [cyl(f"log{i}", [0, r4(y), 0], r, 3.0, POLE[i % 4], axis="x", round=.02), cyl(f"end{i}", [1.5, r4(y), 0], r*.62, .012, "#b8946a", axis="x", mirror="x")]
    logs.append(bx("trim", -1.5, 1.5, 0, 3.0, -.3, .3, POLE[0], mode="intersect"))
    bark = []
    for side, s0 in ((0, 0), (180, 20)):
        rows = [bark_row("low", -1.5, 1.5, .03, 1.12, .150, s0+1, w=.2, t=.04, tilt=2.2), bark_row("mid", -1.5, 1.5, .98, 2.04, .162, s0+2, w=.2, t=.04, tilt=2.6), bark_row("top", -1.5, 1.5, 1.88, 2.93, .172, s0+3, w=.2, t=.04, tilt=2.6)]
        bark.append(grp(f"face{side}", rows, rotate=[0, side, 0]))
    bark.append(bx("trim", -1.5, 1.5, -.1, 3.1, -.4, .4, BARK[0], mode="intersect"))
    about = "Mass: stacked horizontal poles 3 x 3 m, ends flat and square, covered on both faces with three overlapping courses of elm bark strips with dark lenticels."
    return about, tags("wall", ["bark wall", "elm bark wall", "longhouse wall", "shingle wall", "lodge wall"], "ground", {"Wood": M("log"), "Bark": M("bark")}, sockets=walls(), setting=["home"]), [L("Wood", logs, .9), L("Bark", bark, .95)]


@design(NA+"windows/window_bark_flap")
def window_bark_flap():
    wood = [spl("lintel", [(-.69, 1.12, 0, .088), (0, 1.135, 0, .094), (.69, 1.14, 0, .086)], POLE[2]),
            spl("sill", [(-.68, .085, 0, .08), (0, .075, 0, .074), (.68, .085, 0, .082)], POLE[0])]
    for i, x in enumerate((-.48, .48)): wood.append(rod(f"post{i}", (x, .08, 0), (x, 1.12, 0), .065, POLE[1+i], .1))
    for i, (x, y) in enumerate(((-.69, 1.12), (.72, 1.14), (-.68, .085), (.68, .085))):
        wood.append(cyl(f"end{i}", [x, y, 0], .05, .018, "#b8946a", axis="x"))
    wood.append(box("floor", [0, -1, 0], [3, 2, 2], POLE[0], mode="sub"))
    A = 42
    # flap drawn hanging down from its hinge, then swung out
    def swung(n, kids): return grp(n, kids, at=[0, 1.09, .10], rotate=[-A, 0, 0])
    sheet = [bx("back", -.46, .46, -.78, .0, -.018, .018, BARK_D),
             grp("rows", [bark_row("r0", -.49, .49, -.84, -.38, .03, 31, w=.17, ragged=.05), bark_row("r1", -.49, .49, -.44, .0, .045, 32, w=.17, ragged=.06)])]
    def P(x, d, off=0.0): return (x, 1.09-d*cos(A)-off*sin(A), .10+d*sin(A)-off*cos(A))
    loops = []
    for i, x in enumerate((-.33, .33)):
        loops += [rod(f"strap{i}", (x, 1.16, .075), P(x, .10, -.05), .026, ROPE, .8), cyl(f"wrap{i}", [x, 1.135, 0], .104, .05, ROPE, axis="x", round=.4)]
    prop = [rod("prop", (-.30, .10, .03), P(-.30, .62, .0), .026, POLE[3], .2)]
    about = "Mass: a frame of round poles with long lintel and sill. A bark flap hangs from the lintel on cord ties, swung out and held by a prop stick."
    parts = {"flap": {"layers": ["Bark_flap", "Rope_flap", "Wood_prop"], "joint": "hinge", "pivot": [0, 1.13, .09], "axis": [1, 0, 0]}}
    return about, tags("window", ["bark window", "flap window", "shutter window", "propped shutter", "lodge window"], "opening", {"Wood": M("log"), "Bark_flap": M("bark"), "Rope_flap": M("rope"), "Wood_prop": M("lumber")}, parts=parts, cut={"shape": "rect", "at": [0, .08, 0], "size": [.96, 1.05]}, setting=["home"]), \
        [L("Wood", wood, .9), L("Bark_flap", [swung("flap", sheet)], .95), L("Rope_flap", loops, .95), L("Wood_prop", prop, .9)]


@design("native_american/props/materials/bark_sheet")
def bark_sheet():
    rn = random.Random(21); C, LN, EDGE, ROOT_ = "#e3d8c2", "#8b6a50", "#c59a6c", "#8a5a34"
    Rr, hw, hl, t = 1.15, .56, .78, .034
    y0 = math.sqrt(Rr*Rr-hw*hw)
    def Y(x): return math.sqrt(Rr*Rr-x*x)-y0+t/2
    def ang(x): return -math.degrees(math.asin(x/Rr))
    def shell(n, ro, ri, z0, z1, c, x0=-hw, x1=hw):
        return grp(n, [cyl("o", [0, -y0, (z0+z1)/2], ro, z1-z0, c, axis="z"), cyl("i", [0, -y0, (z0+z1)/2], ri, z1-z0+.2, c, axis="z", mode="sub"), bx("clip", x0, x1, -.02, 1, z0, z1, c, mode="intersect")])
    sheet = [shell("sheet", Rr+t, Rr, -hl, hl, C), shell("lip_a", Rr+t+.012, Rr, hl-.05, hl, EDGE), shell("lip_b", Rr+t+.012, Rr, -hl, -hl+.05, EDGE)]
    for i, (x, z, w) in enumerate(((-.5, hl, .1), (.2, hl, .07), (-.56, .2, .08), (.56, -.35, .09), (-.18, -hl, .11), (.56, .5, .06))):
        sheet.append(box(f"tear{i}", [x, Y(x), z], [.05, .2, w], EDGE, rotate=[0, 45, ang(x)], mode="sub"))
    for i in range(34):
        x = rn.uniform(-.47, .47); z = rn.uniform(-.70, .70)
        if abs(z-.1) < .09 or abs(x-.14) < .09: continue
        sheet.append(box(f"len{i}", R([x, Y(x)+t/2, z]), R([rn.uniform(.06, .15), .012, .018]), LN, rotate=[0, 0, r4(ang(x))], round=.4))
    for s, x in enumerate((-hw+.012, hw-.012)):
        sheet.append(rod(f"curl{s}", (x, Y(x)+.012, -hl+.02), (x, Y(x)+.012, hl-.02), .026, EDGE, .5))
    cord = []
    for i in range(19):   # seam along the sheet
        z = -.74+i*.082; x = .14
        cord.append(box(f"st{i}", R([x, Y(x)+t/2+.003, z]), [.12, .022, .024], ROOT_, rotate=[0, r4(24 if i % 2 else -24), r4(ang(x))], round=.4))
    for i in range(14):   # seam across
        x = -.50+i*.076
        cord.append(box(f"sx{i}", R([x, Y(x)+t/2+.003, .10]), [.024, .022, .12], ROOT_, rotate=[0, r4(24 if i % 2 else -24), r4(ang(x))], round=.4))
    cord += [spl("seam_a", [(.14, Y(.14)+t/2, -.76, .011), (.14, Y(.14)+t/2, .76, .011)], ROOT_),
             spl("seam_b", [(x, Y(x)+t/2, .10, .011) for x in (-.52, -.35, -.15, .05, .25, .4, .52)], ROOT_)]
    for i, (x, z, ry) in enumerate(((-.53, -.55, 8), (-.53, .45, -10), (.53, -.45, -6), (.53, .35, 12), (-.3, .76, 82), (.35, -.76, 96))):
        cord.append(box(f"peg{i}", R([x, Y(x)+t/2+.012, z]), [.13, .028, .034], ROOT_, rotate=[0, ry, r4(ang(x))], round=.4))
    about = "Mass: one sheet of birchbark humped over its length, lips at the ends and curled side edges. Added: two spruce root seams crossing, tie sticks at the edges, dark lenticels."
    return about, tags("bark_sheet", ["birchbark", "birch bark sheet", "bark roll", "roofing bark", "sewn bark"], "ground", {"Birchbark": M("birchbark"), "Root": M("spruce_root")}, setting=["home"]), [L("Birchbark", sheet, .75), L("Root", cord, .9)]


def main(args):
    nf = ROOT / "_scratch/sh21/numbers.json"; nf.parent.mkdir(parents=True, exist_ok=True); nums = json.loads(nf.read_text()) if nf.exists() else {}
    out = []
    for t in args or list(TYPES):
        about, tg, layers = FUN[t]()
        d = TYPES[t] if "/" in TYPES[t] and TYPES[t].count("/") >= 3 else TYPES[t]
        cd = ROOT / d / "candidates"; cd.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (cd / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        (cd / f"{nums[t]}.json").write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, indent=1, default=float))
        out.append(f"{d}:{nums[t]}")
        print(t, nums[t], sum(count(x) for l in layers for x in l["shapes"]))
    nf.write_text(json.dumps(nums))
    (ROOT / "_scratch/sh21/last.txt").write_text("\n".join(out))
if __name__ == "__main__":
    main(sys.argv[1:])
