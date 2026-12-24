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
BARK = ["#916a4e", "#7c5941", "#a27a5c", "#85705f", "#996f55", "#ac8667"]
BARK_D, INNER = "#4a3426", "#b98a60"

def shade(n, x0, x1, y, z, seed, d=.05):
    """Ragged dark line under the lower edge of a course."""
    rn = random.Random(seed); m = max(2, round((x1-x0)/.22)); q = (x1-x0)/m
    return grp(n, [box(f"d{i}", R([x0+q*(i+.5), y+rn.uniform(-.035, .035), z]), R([q, d, .02]), "#3a281c") for i in range(m)])

def bark_row(n, x0, x1, y0, y1, z, seed, w=.19, t=.035, tilt=3.0, ragged=.09, lines=True, clip=True):
    """A course of overlapping bark slabs on the face +z: uneven widths and lengths, split ragged bottoms standing out."""
    rn = random.Random(seed); m = max(1, round((x1-x0)/w)); ws = [rn.uniform(.6, 1.4) for _ in range(m)]; k = (x1-x0)/sum(ws); x = x0; out = []
    h = y1-y0
    for i, q in enumerate(ws):
        q *= k; b = y0+(rn.uniform(-ragged, ragged) if y0 > .09 else 0); top = y1-rn.uniform(0, .03)
        zz = z+(i % 2)*t*.55+rn.uniform(-.005, .005); c = BARK[(i*5+rn.randrange(3)) % len(BARK)]
        a = max(x0, x+.004); e = min(x1, x+q-.004); inner = a > x0+.05 and e < x1-.05; cy = (b+top)/2
        rz = rn.uniform(-2.2, 2.2) if inner else 0
        out.append(box(f"{n}{i}", R([(a+e)/2, cy, zz]), R([e-a, top-b, t]), c, round=.22, rotate=[r4(-tilt), 0, r4(rz)]))
        at_ = lambda y: zz+sin(tilt)*(cy-y)
        tw = (e-a)*rn.uniform(.35, .6); tx = a+tw/2 if i % 3 else e-tw/2; drop = rn.uniform(.03, .09) if y0 > .09 else 0
        out.append(box(f"{n}t{i}", R([tx, b-drop/2+.04, at_(b)+.004]), R([tw, drop+.08, t*.8]), c, round=.45, rotate=[r4(-tilt-3), 0, r4(rz)]))
        if i % 3 == 0:
            fw = (e-a)*.5; fl = rn.uniform(.18, min(.4, h*.6)); fy = rn.uniform(b+fl/2, top-fl/2)
            out.append(box(f"{n}f{i}", R([(a+e)/2+rn.uniform(-.01, .01), fy, at_(fy)+t/2]), R([fw, fl, .022]), BARK[(i+3) % len(BARK)], round=.5, rotate=[r4(-tilt-2), 0, r4(rz*2)]))
        if lines:
            yy = rn.uniform(b+.08, top-.1); ll = rn.uniform(.05, min(.11, q*.8))
            out.append(box(f"{n}l{i}", R([x+q/2, yy, at_(yy)+t/2+.008]), [r4(ll), .016, .016], BARK_D, round=.3))
        x += q
    return grp(n, out)

# ================================================================ PART 1
@design("first_nations/architecture/posts/post_notched")
def post_notched():
    W, WD, WL = "#9a6c46", "#4a2c18", "#b3845a"
    a = .35; rn = random.Random(5)
    shaft = [bx("shaft", -a, a, 0, 2.46, -a, a, W, .03),
             bx("neck", -.25, .25, 2.40, 3.02, -.25, .25, WL, .03),
             bx("cheek", -.25, .02, 2.40, 2.78, -a+.015, a-.015, W, .03),
             bx("cheek2", -a+.015, a-.015, 2.40, 2.70, -.02, .25, W, .03),
             bx("top_step", .02, .4, 2.9, 3.2, -.05, .4, WD, mode="sub"),
             bx("top_slot", .0, .04, 2.66, 3.2, -.4, .4, WD, mode="sub"),
             bx("notch_f", -.13, .13, 1.98, 2.33, a-.2, .6, WD, mode="sub", mirror="z"),
             bx("notch_s", a-.2, .6, 1.98, 2.33, -.13, .13, WD, mode="sub", mirror="x")]
    cuts = []
    for f, ry in enumerate((0, 90, 180, 270)):
        k = []
        for j, (x, y, ln, d) in enumerate(((-.17, .55, 1.0, .019), (.12, .95, 1.5, .015), (-.06, 1.75, .9, .017), (.21, 1.95, .7, .02), (-.22, 1.45, .8, .013))):
            x += rn.uniform(-.04, .04); y += rn.uniform(-.2, .2); Rr = .26; d += .004
            k.append(cyl(f"facet{j}", R([x*1.1, y, a+Rr-d]), Rr, r4(ln), ["#8c5f3c", "#a87850", "#94663f"][(j+f) % 3], rotate=[0, 0, r4(rn.uniform(-2.5, 2.5))], round=.02))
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
    slab = grp("deflector", [box("slab", [0, .43, 0], [.52, .68, .14], "#a8674a", round=.1), cyl("head", [0, .76, 0], .26, .14, "#a8674a", axis="z", round=.15, blend=.05),
                             box("c1", [.3, .93, 0], [.2, .3, .3], "#a8674a", rotate=[0, 0, 40], mode="sub"), box("c2", [-.34, .83, 0], [.2, .34, .3], "#a8674a", rotate=[0, 0, -28], mode="sub"),
                             box("chip", [.1, .7, .11], [.4, .4, .1], "#9a5c42", rotate=[6, 14, 20], mode="sub")], at=[.1, 0, -.42], rotate=[-6, -8, 0])
    slab["children"] += [ball(f"pock{i}", R([rn.uniform(-.18, .18), rn.uniform(.45, .9), .075]), R([rn.uniform(.05, .1), rn.uniform(.03, .07), .03]), "#8f5238", mode="sub") for i in range(7)]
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
    C, Cd = "#dcae7c", "#c29060"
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
    rows = 17
    for j in range(rows):
        y = .16+j*.077; s0 = 1 if j % 2 else -1; z = .048
        pts = [(-1.0, y, s0*z, .031)]
        for i, x in enumerate(xs):
            s = s0*(1 if i % 2 == 0 else -1)
            pts.append((x, y+rn.uniform(-.013, .013), s*(z+.002), .031+rn.uniform(-.004, .004)))
        pts.append((1.0, y, s0*z, .031))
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
            pts.append((r*cos(a)-wob*sin(a), y, r*sin(a)+wob*cos(a), .064-.019*(y/H)))
        poles.append(spl(f"arch{i}", pts, POLE[i % 4]))
    for j, y in enumerate((.78, 1.55)):
        pts = []
        for q in range(21):
            a = q*18; r = rat(y)+.035
            pts.append((r*cos(a), y+.02*sin(3*a+j*70), r*sin(a), .044))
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
    for j, (lo, hi) in enumerate(((.07, .46), (.38, .78), (.70, 1.08), (1.0, 1.38), (1.30, 1.69))):
        flap.append(bark_row(f"f{j}", -.495, .495, lo, hi, .026+j*.007, 41+j, w=.13, t=.032, tilt=6, ragged=.07))
    flap += [bark_row("back_rows", -.49, .49, .09, .9, -.03, 4, w=.2, tilt=-2, lines=False), bark_row("back_top", -.49, .49, .82, 1.67, -.038, 5, w=.2, tilt=-2, lines=False)]
    flap += [shade(f"sh{j}", -.49, .49, lo, .026+j*.007-.004, 60+j, .04) for j, lo in enumerate((.38, .70, 1.0, 1.30), 1)]
    flap.append(box("peel", [-.06, 1.06, .11], [.30, .66, .035], "#c59a70", cone=.85, rotate=[14, 0, -58], round=.3))
    flap.append(spl("peel_roll", [(-.33, .83, .095, .02), (-.08, .93, .14, .032), (.20, 1.13, .12, .022), (.30, 1.30, .09, .012)], INNER))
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
        rows = [bark_row("low", -1.5, 1.5, .20, 1.14, .155, s0+1, w=.19, t=.045, tilt=5, ragged=.06), bark_row("mid", -1.5, 1.5, 1.02, 2.0, .175, s0+2, w=.19, t=.045, tilt=5.5, ragged=.11), bark_row("top", -1.5, 1.5, 1.86, 2.78, .195, s0+3, w=.19, t=.045, tilt=5.5, ragged=.11)]
        rows += [shade("sh_mid", -1.5, 1.5, 1.0, .165, s0+7, .07), shade("sh_top", -1.5, 1.5, 1.84, .185, s0+8, .07)]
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
             grp("rows", [bark_row("r0", -.49, .49, -.83, -.40, .025, 31, w=.16, t=.03, tilt=7, ragged=.07), bark_row("r1", -.49, .49, -.47, .0, .045, 33, w=.16, t=.03, tilt=7, ragged=.08), shade("sh", -.45, .45, -.47, .035, 5, .04)])]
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


# ================================================================ PART 2
@design(NA+"posts/post_forked")
def post_forked():
    C, Cl, D, END_ = "#bd8a55", "#cc9c66", "#7a5130", "#dcb888"
    wood = [spl("trunk", [(0, -.06, 0, .215), (-.02, .45, .0, .185), (.02, .9, .01, .175), (.0, 1.28, 0, .19)], C, .06),
            spl("arm_l", [(0, 1.1, 0, .15), (-.16, 1.45, 0, .115), (-.29, 1.82, .01, .098), (-.34, 2.22, 0, .092)], C, .09),
            spl("arm_r", [(0, 1.1, 0, .15), (.19, 1.5, 0, .11), (.31, 1.88, -.01, .095), (.40, 2.30, 0, .088)], C, .09),
            ball("knot", [.13, .72, .13], [.12, .14, .12], Cl, blend=.05), ball("knot_eye", [.155, .72, .185], [.05, .06, .04], D, mode="sub"),
            ball("swell", [-.09, .2, .07], [.24, .5, .24], C, blend=.12),
            box("foot", [0, -.5, 0], [2, 1, 2], C, mode="sub"),
            box("cut_l", [-.34, 2.67, 0], [.5, 1.0, .5], END_, mode="sub", rotate=[0, 0, 5]), box("cut_r", [.40, 2.74, 0], [.5, 1.0, .5], END_, mode="sub", rotate=[0, 0, -7])]
    for j, pts in enumerate(([(.02, .02, .207), (.0, .25, .195), (.035, .55, .18)], [(.01, .85, .178), (-.015, 1.1, .178), (.01, 1.30, .185)], [(-.10, .35, .17), (-.085, .65, .162)],
                             [(-.20, 1.55, .10), (-.27, 1.80, .10), (-.31, 2.05, .092)], [(.19, .05, -.08), (.16, .5, -.08)], [(-.05, .6, -.175), (-.02, 1.15, -.175)])):
        wood.append(spl(f"crack{j}", [(x, y, z, .013) for x, y, z in pts], D, mode="sub"))
    about = "Mass: one peeled trunk that forks into two arms, blended where they part, with flat sawn ends. Added: a knot and a swell at the foot. Cut: long drying cracks."
    return about, tags("post", ["forked post", "y post", "crotch pole", "support post", "forked pole"], "ground", {"Wood": M("log")}, setting=["home", "farm"]), [L("Wood", wood, .82)]


def lash(n, c, d, r, m=4, w=.036, col=ROPE):
    """m turns of cord round a pole running along direction d, centred on c."""
    l = math.sqrt(sum(x*x for x in d)); u = [x/l for x in d]; out = []
    for k in range(m):
        o = (k-(m-1)/2)*w*.93
        p = [c[i]+u[i]*o for i in range(3)]
        out.append(rod(f"{n}{k}", [p[i]-u[i]*w/2 for i in range(3)], [p[i]+u[i]*w/2 for i in range(3)], r+w*.5, [col, "#ab8b58"][k % 2], .9))
    return out


@design(NA+"brackets/brace_lashed")
def brace_lashed():
    C = ["#8c6644", "#94704c", "#7d5a3b"]
    wood = [rod("post", (-.34, 0, 0), (-.34, 1.22, 0), .085, C[0], .12),
            rod("beam", (-.66, 1.17, .03), (.72, 1.33, .03), .092, C[1], .1),
            rod("diag", (-.33, .30, 0), (.45, 1.25, 0), .066, C[2], .15)]
    for i, (p, q, r) in enumerate((((-.66, 1.17, .03), (-.667, 1.169, .03), .06), ((.72, 1.33, .03), (.727, 1.331, .03), .06), ((-.34, -.004, 0), (-.34, .004, 0), .05))):
        wood.append(rod(f"end{i}", p, q, r, "#c29a6e", 0))
    for j, (x0, x1, y0) in enumerate(((-.6, -.1, 1.25), (.1, .6, 1.29))):
        wood.append(spl(f"check{j}", [(x0, y0-.02, .118, .012), ((x0+x1)/2, y0+.012, .122, .012), (x1, y0+.03, .118, .011)], "#5a3d26", mode="sub"))
    cord = []
    d1 = (.78, .95, 0); db = (1.38, .16, 0)
    cord += lash("top_post", (-.34, 1.02, 0), (0, 1, 0), .085, 4)
    cord += lash("foot_post", (-.34, .33, 0), (0, 1, 0), .125, 4)
    cord += lash("beam_l", (-.34, 1.207, .02), db, .11, 4)
    cord += lash("beam_r", (.40, 1.293, .02), db, .12, 4)
    for n, x, y in (("l", -.34, 1.21), ("r", .40, 1.29)):
        cord += [rod(f"x{n}a", (x-.11, y-.13, .14), (x+.11, y+.12, .10), .022, ROPE, 1), rod(f"x{n}b", (x-.11, y+.11, .11), (x+.11, y-.10, .14), .022, ROPE_D, 1)]
    about = "Mass: an upright pole, a beam across its top and a slanting strut between them. Added: thick turns of cord at all three joints, crossed over the beam."
    return about, tags("brace", ["lashed brace", "corner brace", "bracket", "strut", "support frame"], "ground", {"Wood": M("log"), "Rope": M("rope")}, setting=["home"]), [L("Wood", wood, .88), L("Rope", cord, .95)]


@design("native_american/props/household/mat_reed")
def mat_reed():
    rn = random.Random(31); C = ["#c9a764", "#b8954f", "#d6b776", "#bfa05c"]
    reeds, cord = [], []
    n = 27
    for i in range(n):
        z = -.66+i*1.32/(n-1)
        reeds.append(rod(f"reed{i}", (-.74+rn.uniform(-.06, .03), .045, z), (.74+rn.uniform(-.03, .06), .045, z+rn.uniform(-.006, .006)), .019, C[(i*3+rn.randrange(2)) % 4], .4))
    for i, x in enumerate((-.62, .62)):
        reeds.append(rod(f"batten{i}", (x, .052, -.76), (x, .052, .76), .036, "#a8854a", .25))
        for j in range(9):
            cord.append(rod(f"tie{i}_{j}", (x-.05, .08, -.62+j*.155-.03), (x+.05, .08, -.62+j*.155+.03), .017, ROPE_D, 1))
        cord += lash(f"end{i}a", (x, .052, -.69), (0, 0, 1), .034, 2, .028) + lash(f"end{i}b", (x, .052, .69), (0, 0, 1), .034, 2, .028)
    for i, x in enumerate((-.37, -.125, .125, .37)):
        pts = [(x+(.008 if k % 2 else -.008), .072 if (k+i) % 2 else .040, -.66+k*1.32/(n-1), .014) for k in range(n)]
        cord.append(spl(f"weft{i}", pts, "#8f7442"))
    about = "Mass: a square mat 1.5 m wide of reeds laid side by side with ragged ends, held by two cross battens and four twined cords that go over and under."
    return about, tags("mat", ["reed mat", "floor mat", "sleeping mat", "woven mat", "rush mat"], "ground", {"Reed": M("reed"), "Cord": M("rope")}, setting=["home"]), [L("Reed", reeds, .85), L("Cord", cord, .95)]


def forked(n, x, z, h, seed, r=.075, axis="z"):
    rn = random.Random(seed); c = POLE[seed % 4]
    j = lambda: rn.uniform(-.025, .025)
    k = [spl("shaft", [(x, -.03, z, r*1.05), (x+j(), h*.35, z+j(), r*.9), (x+j(), h*.68, z+j(), r*.95), (x, h-.22, z, r*.9)], c)]
    for s in (-1, 1):
        dx, dz = (0, s) if axis == "z" else (s, 0)
        k.append(spl(f"tine{s}", [(x, h-.34, z, r*.8), (x+dx*.13, h-.14, z+dz*.13, r*.62), (x+dx*.2, h+.12, z+dz*.2, r*.5)], c, .03))
    return grp(n, k)


@design(NA+"buildings/arbour_flat")
def arbour_flat():
    rn = random.Random(41); wood, cord = [], []
    H = 2.35
    for i, (x, z) in enumerate(((-1.55, 1.1), (1.55, 1.1), (-1.55, -1.1), (1.55, -1.1))):
        wood.append(forked(f"post{i}", x, z, H, 50+i))
    for i, z in enumerate((-1.1, 1.1)):
        wood.append(spl(f"beam{i}", [(-1.95, H-.03, z, .07), (-.6, H+.0, z+.02, .076), (.7, H-.02, z-.02, .072), (1.95, H, z, .066)], POLE[i]))
    xs = [-1.6, -1.0, -.34, .34, 1.0, 1.6]
    for i, x in enumerate(xs):
        a, b = rn.uniform(-.1, .1), rn.uniform(-.1, .1)
        wood.append(spl(f"joist{i}", [(x+rn.uniform(-.04, .04), H+.10, -1.45+a, .052), (x+rn.uniform(-.06, .06), H+.11, 0, .056), (x+rn.uniform(-.04, .04), H+.10, 1.45+b, .048)], POLE[(i+1) % 4]))
        for z in (-1.1, 1.1): cord += lash(f"tie{i}{z}", (x, H+.10, z), (0, 0, 1), .055, 2, .034)
    for i, z in enumerate((-1.3, -.66, 0, .66, 1.3)):
        a, b = rn.uniform(-.12, .08), rn.uniform(-.08, .12)
        wood.append(spl(f"lath{i}", [(-1.85+a, H+.19, z+rn.uniform(-.04, .04), .042), (0, H+.20, z+rn.uniform(-.07, .07), .046), (1.85+b, H+.19, z+rn.uniform(-.04, .04), .038)], POLE[(i+2) % 4]))
    about = "Mass: four forked posts, 3 m by 2.2 m, carrying two beams, six cross joists and five laths laid over them, an open lattice roof lashed with cord."
    return about, tags("arbour", ["pole arbour", "ramada", "shade shelter", "pergola", "brush shelter frame"], "ground", {"Wood": M("log"), "Rope": M("rope")}, setting=["home", "farm"]), [L("Wood", wood, .9), L("Rope", cord, .95)]


@design(NA+"buildings/arbour_arched")
def arbour_arched():
    rn = random.Random(43); wood, rods, cord = [], [], []
    HE, W_, rise = 2.0, 1.25, .72
    for i, (x, z) in enumerate(((-1.35, W_-.1), (1.35, W_-.1), (-1.35, -W_+.1), (1.35, -W_+.1))):
        wood.append(spl(f"post{i}", [(x, -.03, z, .08), (x+rn.uniform(-.03, .03), 1.0, z, .068), (x, HE+.06, z, .065)], POLE[i]))
    for i, z in enumerate((-W_+.1, W_-.1)):
        wood.append(rod(f"plate{i}", (-1.7, HE+.03, z), (1.7, HE+.03, z), .062, POLE[1], .3))
    zz = lambda a: W_*1.06*sin(a)
    yy = lambda a: HE-.06+rise*max(0, cos(a*.98))**.8
    for i, x in enumerate((-1.45, -.5, .5, 1.45)):
        wood.append(spl(f"rib{i}", [(x+rn.uniform(-.02, .02), yy(a), zz(a), .045) for a in (-90, -68, -45, -22, 0, 22, 45, 68, 90)], POLE[(i+2) % 4]))
    C = ["#a8875c", "#967650", "#b5976a", "#8a6c49"]
    m = 15
    for k in range(m):
        a = -88+k*176/(m-1); y = yy(a)+.065*cos(a*.8); z = zz(a)+.065*sin(a*.8)
        rods.append(spl(f"rod{k}", [(-1.78+rn.uniform(-.1, .08), y+rn.uniform(-.02, .02), z, .033), (rn.uniform(-.2, .2), y+rn.uniform(-.015, .025), z+rn.uniform(-.03, .03), .036),
                                     (1.78+rn.uniform(-.08, .1), y+rn.uniform(-.02, .02), z, .03)], C[(k*3) % 4]))
    for i, x in enumerate((-1.45, -.5, .5, 1.45)):
        cord.append(spl(f"bind{i}", [(x, yy(a)+.085*cos(a*.8), zz(a)+.085*sin(a*.8), .022) for a in (-88, -66, -44, -22, 0, 22, 44, 66, 88)], ROPE_D))
    about = "Mass: four posts and two plates carry four bent ribs; fifteen long brush rods laid along the barrel vault over them, bound down along each rib. Open sides."
    return about, tags("arbour", ["arched arbour", "brush arbour", "shade tunnel", "arched shelter", "ramada"], "ground", {"Wood": M("log"), "Brush": M("willow"), "Rope": M("rope")}, setting=["home"]), [L("Wood", wood, .9), L("Brush", rods, .9), L("Rope", cord, .95)]


@design(NA+"fences/fence_rails")
def fence_rails():
    rn = random.Random(44); wood = []
    C = ["#8a6a4c", "#7c5d42", "#977557", "#856447"]
    for i, x in enumerate((-.5, .5)):
        for j, z in enumerate((-.105, .105)):
            h = 1.22+rn.uniform(-.06, .07)
            wood.append(spl(f"post{i}{j}", [(x, -.02, z, .068), (x+rn.uniform(-.015, .015), .6, z, .06), (x+rn.uniform(-.012, .012), h, z, .062)], C[(i*2+j) % 4]))
            wood.append(cyl(f"cap{i}{j}", [x, h+.052, z], .04, .016, "#c0996e"))
    for k, y in enumerate((.32, .66, 1.0)):
        wood.append(spl(f"rail{k}", [(-1.08, y, 0, .052), (-.5, y+rn.uniform(-.008, .008), 0, .052), (0, y+rn.uniform(-.02, .02), rn.uniform(-.015, .015), .05), (.5, y+rn.uniform(-.008, .008), 0, .052), (1.08, y, 0, .052)], C[(k+1) % 4]))
    for j, (x, y, z) in enumerate(((-.5, .15, .165), (.5, .75, .165), (-.5, .7, -.165), (.5, .2, -.165))):
        wood.append(spl(f"crack{j}", [(x, y, z, .011), (x+.012, y+.18, z, .012), (x, y+.33, z, .01)], "#4f3724", mode="sub"))
    wood.append(box("ends", [0, .7, 0], [2.0, 2.0, 1.0], C[0], mode="intersect"))
    wood.append(box("floor", [0, -1, 0], [4, 2, 2], C[0], mode="sub"))
    about = "Mass: two pairs of posts at a 1 m pitch with three rails held between them. Repeats: the rails end flat half a pitch beyond the posts, so copies 2 m apart run on unbroken."
    return about, tags("fence", ["rail fence", "pole fence", "corral fence", "wooden fence", "paddock rails"], "ground", {"Wood": M("log")}, setting=["farm"]), [L("Wood", wood, .9)]


def lump(n, at, size, c, rn, rd=.55, tilt=6): return box(n, R(at), R(size), c, round=rd, rotate=[r4(rn.uniform(-tilt, tilt)), r4(rn.uniform(-tilt, tilt)), r4(rn.uniform(-tilt, tilt))])


@design(NA+"doors/doorway_stone_low")
def doorway_stone_low():
    rn = random.Random(45); A, Ad = "#bd9266", "#a57c55"
    body = [bx("mass", -.84, .84, 0, 1.50, -.27, .27, A, .1),
            ball("swell", [-.45, 1.42, 0], [.75, .34, .56], A, blend=.14), ball("swell2", [.42, 1.45, .02], [.7, .28, .54], A, blend=.14),
            ball("swell3", [-.66, .85, .06], [.34, .7, .46], A, blend=.12), ball("swell4", [.67, .7, -.04], [.3, .8, .48], A, blend=.12),
            box("lean_l", [-1.11, 1.0, 0], [.5, 2.4, 1], A, rotate=[0, 0, -10], mode="sub", blend=.06), box("lean_r", [1.11, 1.0, 0], [.5, 2.4, 1], A, rotate=[0, 0, 10], mode="sub", blend=.06),
            box("floor", [0, -1, 0], [4, 2, 2], A, mode="sub"),
            bx("hole", -.36, .36, -.2, 1.12, -.6, .6, Ad, .02, mode="sub", blend=.02)]
    for i in range(18):
        x = rn.choice([-1, 1])*rn.uniform(.45, .62); y = rn.uniform(.6, 1.4); z = .26 if i % 2 else -.26
        body.append(ball(f"clod{i}", R([x, y, z]), R([rn.uniform(.1, .24), rn.uniform(.07, .14), .07]), ["#b48b62", A, "#c69a6e"][i % 3], blend=.015))
    for i, (x, y) in enumerate(((-.3, 1.34), (.12, 1.40), (.45, 1.28))):
        body.append(spl(f"crack{i}", [(x, y, .27, .012), (x+.04, y-.09, .272, .012), (x+.02, y-.17, .27, .01)], "#7d5a3b", mode="sub"))
    st = []; C = ["#c2a884", "#ab9272", "#cdb590", "#b69b7a"]
    for side in (-1, 1):
        for face in (1, -1):
            y = 0
            for j, (h, m) in enumerate(((.2, 2), (.18, 2), (.16, 2), (.15, 1))):
                x = .43
                for k in range(m):
                    w = rn.uniform(.18, .26)*(1.25 if m == 1 else 1)
                    if j == 1 and k == 0: w *= .8
                    st.append(lump(f"st{side}{face}{j}{k}", [side*(x+w/2), y+h/2, face*(.265-.012*j)], [w+.005, h+.012, .17], C[rn.randrange(4)], rn, .85, 10))
                    x += w
                y += h
    wood = [bx("jamb_l", -.40, -.30, 0, 1.14, .14, .33, "#8a6440", .12), bx("jamb_r", .30, .40, 0, 1.14, .14, .33, "#946e48", .12),
            bx("jamb_bl", -.40, -.30, 0, 1.14, -.33, -.14, "#8a6440", .12), bx("jamb_br", .30, .40, 0, 1.14, -.33, -.14, "#946e48", .12),
            box("lintel", [0, 1.17, .25], [1.02, .13, .19], "#7d5a3a", round=.15, rotate=[0, 0, 1.5]), box("lintel_b", [0, 1.17, -.25], [1.0, .13, .19], "#7d5a3a", round=.15, rotate=[0, 0, -1])]
    about = "Mass: a low battered adobe surround with a soft uneven head, rounded stones set into its foot on both faces. Cut: a low square passage right through. Added: timber jambs and lintel."
    return about, tags("doorway", ["low doorway", "stone doorway", "pueblo entrance", "crawl door", "kiva entrance"], "opening", {"Adobe": M("adobe"), "Sandstone": M("sandstone"), "Wood": M("log")}, cut={"shape": "rect", "at": [0, 0, 0], "size": [1.2, 1.34]}, setting=["home", "ruins"]), \
        [L("Adobe", body, .97), L("Sandstone", st, .92), L("Wood", wood, .85)]


@design(NA+"walls/wall_sandstone")
def wall_sandstone():
    rn = random.Random(46); C = ["#b7a083", "#a9937a", "#c5ad8c", "#9f8c74", "#b59877"]
    hs = [.3, .15, .27, .26, .13, .31, .16, .27, .14, .29, .27, .25]
    k = 3.0/sum(hs); y = 0; st = []
    for j, h in enumerate(hs):
        h *= k; x = -1.5; i = 0
        while x < 1.5-.001:
            w = rn.uniform(.24, .5) if h > .18 else rn.uniform(.18, .36)
            if 1.5-(x+w) < .17: w = 1.5-x
            zf, zb = .235+rn.uniform(-.045, .028), .235+rn.uniform(-.045, .028)
            end = x <= -1.499 or x+w >= 1.499
            st.append(box(f"s{j}_{i}", R([x+w/2, y+h/2, (zf-zb)/2]), R([w-.022 if not end else w+.04, h-.018-(0 if end else rn.uniform(0, .025)), zf+zb]), C[rn.randrange(5)], round=.55, rotate=[0, 0 if end else r4(rn.uniform(-2.5, 2.5)), 0 if end else r4(rn.uniform(-3.5, 3.5))]))
            x += w; i += 1
        y += h
    core = [bx("core", -1.5, 1.5, 0, 2.95, -.17, .17, "#7b6a55")]
    ends = [bx("trim", -1.5, 1.5, 0, 3.0, -.4, .4, C[0], mode="intersect")]
    about = "Mass: a 3 x 3 m wall of thin and thick sandstone courses over a recessed mortar core, stones with rounded arrises, ends flat and square."
    return about, tags("wall", ["sandstone wall", "stone wall", "coursed masonry", "pueblo stone wall", "dry stone wall"], "ground", {"Sandstone": M("sandstone")}, sockets=walls(), setting=["home", "ruins"]), [L("Sandstone", [grp("stones", core+st+ends)], .93)]


@design(NA+"stairs/steps_adobe")
def steps_adobe():
    rn = random.Random(47); C = ["#cfa077", "#c89870", "#d6aa82"]; Cd = "#9a6f4c"
    k = []
    for j, (front, cuts) in enumerate(((.68, (-.9, -.08, .5, .9)), (.24, (-.9, -.28, .28, .9)), (-.20, (-.9, -.02, .9)))):
        y0 = j*.24
        for i in range(len(cuts)-1):
            a, b = cuts[i], cuts[i+1]
            k.append(box(f"b{j}{i}", R([(a+b)/2, y0+.12+rn.uniform(-.004, .004), (front-.66)/2+rn.uniform(-.008, .008)]), R([b-a-.006, .255, front+.66]), C[(i+j) % 3], round=.28, rotate=[0, r4(rn.uniform(-.7, .7)), 0]))
    k.append(bx("fill", -.88, .88, 0, .22, -.64, .6, Cd))
    for i, (x, y, z) in enumerate(((-.62, .24, .68), (.2, .48, .24), (-.45, .72, -.2), (.7, .24, .5), (.4, .72, -.4), (-.2, .48, .1), (.55, .10, .68))):
        k.append(spl(f"crack{i}", [(x, y, z, .011), (x+.07, y-.035, z-.001, .012), (x+.09, y-.09, z, .01)], Cd, mode="sub"))
    for i, (x, y, z) in enumerate(((-.9, .24, .68), (.5, .48, .24), (-.02, .72, -.2), (.9, .24, .3))):
        k.append(ball(f"chip{i}", [x, y, z], [.12, .08, .1], C[1], mode="sub", blend=.02))
    k.append(box("floor", [0, -1, 0], [4, 2, 4], C[0], mode="sub"))
    about = "Mass: three adobe steps 1.8 m wide, each a course of soft rounded blocks with open joints, cracks and worn chips."
    return about, tags("stairs", ["adobe steps", "steps", "mud brick stairs", "pueblo steps", "staircase"], "ground", {"Adobe": M("adobe")}, setting=["home"]), [L("Adobe", k, .97)]


@design(NA+"columns/corbel_capital_wood")
def corbel_capital_wood():
    C, Cl, Cd = "#9a6c42", "#ae7f52", "#5c3c22"
    wood = [bx("post", -.14, .14, 0, 1.02, -.13, .13, C, .06),
            bx("cap", -.70, .70, 1.0, 1.34, -.16, .16, Cl, .06),
            cyl("saddle", [0, 1.655, 0], .40, .6, "#8a5f39", axis="z", mode="sub"),
            bx("band", -.71, .71, 1.075, 1.10, .148, .2, Cd, mode="sub", mirror="z"),
            spl("check", [(-.64, 1.24, .16, .011), (-.48, 1.215, .16, .012), (-.36, 1.22, .16, .01)], Cd, mode="sub"),
            spl("check2", [(.02, .08, .13, .012), (.035, .4, .13, .012), (.01, .66, .13, .01)], Cd, mode="sub"),
            spl("check3", [(-.06, .6, .13, .01), (-.05, .9, .13, .012)], Cd, mode="sub")]
    br = grp("brace", [bx("b", .12, .50, .55, 1.02, -.095, .095, "#8c6039", .04), cyl("hollow", [.55, .55, 0], .40, .4, "#8c6039", axis="z", mode="sub"),
                       cyl("notch", [.50, .99, 0], .035, .4, Cd, axis="z", mode="sub")], mirror="x")
    pegs = [cyl(f"peg{i}", [x, 1.17, 0], .036, .36, Cd, axis="z", round=.3) for i, x in enumerate((-.56, .56))]
    about = "Mass: a square post stub carrying a long zapata block with a scooped saddle on top and two concave knee braces under it. Cut: a groove line along the block, drying checks. Added: pegs."
    return about, tags("capital", ["corbel capital", "zapata", "post bracket", "carved corbel", "beam support"], "ground", {"Wood": M("cedar", finish=["carved"])}, setting=["home"]), [L("Wood", wood+[br]+pegs, .8)]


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
