"""SH23: Native American bark redos and adobe pieces; first pieces of the Chinese kit (walls, pier, column, bases, tiles, roof).
Usage: python tools/designs/sh23.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)

Chinese kit, to be reused: brickwork(), coping(), tile_row(), eave_disc(), drip_tile(), roof_section(), column(); measures below."""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from he01 import spl, R

FUN, TYPES = {}, {}
def design(p):
    def f(fn):
        t = p.split("/")[-1]; TYPES[t] = p; FUN[t] = fn; return fn
    return f
NA, CH = "native_american/architecture/", "chinese/architecture/"
def M(m, **k): return {"material": m, **k}
def tags(is_, aka, mount, layers, **k): return {"schema": 1, "is": is_, "aka": aka, "mount": mount, "layers": layers, **k}
def r4(v): return round(float(v), 4)
def sin(a): return math.sin(math.radians(a))
def cos(a): return math.cos(math.radians(a))
def walls(x=1.5): return {"left": {"joins": "wall", "at": [-x, 0, 0], "dir": [-1, 0, 0]}, "right": {"joins": "wall", "at": [x, 0, 0], "dir": [1, 0, 0]}}
def bx(n, x0, x1, y0, y1, z0, z1, c, rd=0, **k): return box(n, R([(x0+x1)/2, (y0+y1)/2, (z0+z1)/2]), R([x1-x0, y1-y0, z1-z0]), c, round=rd, **k)
def rod(n, a, b, r, c, rd=.2, **k): return {"name": n, "brush": "cylinder", "from": R(a), "to": R(b), "radius": r4(r), "color": c, "round": rd, "blend": 0, **k}
def count(x): return sum(count(q) for q in x["children"]) if "children" in x else 1
def floor(c, s=8): return box("floor", [0, -s/2, 0], [s, s, s], c, mode="sub")

# ================================================================ NATIVE AMERICAN
AD, AD_D, AD_L = "#cb9f72", "#b08358", "#d9b186"
ROPE, ROPE_D = "#c0a06a", "#8f7246"
POLE = ["#8a6a4a", "#7b5b3e", "#98795a", "#85603f"]
BARK = ["#8f654a", "#73533c", "#a07253", "#7d6c5d", "#9a6a49", "#86624a"]
BARK_D, INNER, END = "#3f2c20", "#b98a60", "#c29a6e"

def slab(n, x, y0, y1, z, w, seed, t=.04, tilt=4, sag=.022, flakes=True):
    """One broad rough slab of bark facing +z: cupped across, ragged lower end, a deep crack, a lifting flake, ridges."""
    rn = random.Random(seed); h = y1-y0; c = BARK[rn.randrange(6)]; c2 = BARK[rn.randrange(6)]
    Rr = w*w/(8*sag); t *= rn.uniform(.8, 1.3); hh = h/2
    k = [cyl("o", [0, 0, t/2-Rr], Rr, h, c), cyl("i", [0, 0, t/2-Rr], Rr-t, h+.2, BARK_D, mode="sub"),
         box("clip", [0, 0, 0], [w, h+.1, 2*(sag+t)+.04], c, mode="intersect")]
    xs = -w/2
    for i in range(3):   # ragged foot: V notches and a slanting end
        xs = -w/2+w*(i+rn.uniform(.1, .9))/3; s = rn.uniform(.05, .12)
        k.append(box(f"notch{i}", R([xs, -hh, 0]), R([s*.7, s*rn.uniform(.8, 1.7), .4]), INNER, mode="sub", rotate=[0, 0, r4(45+rn.uniform(-18, 18))]))
    k.append(box("foot_slant", R([rn.choice([-1, 1])*w*.5, -hh, 0]), R([w*.7, rn.uniform(.08, .2), .4]), INNER, mode="sub", rotate=[0, 0, r4(rn.uniform(18, 35)*rn.choice([-1, 1]))]))
    k.append(box("head_slant", R([rn.choice([-1, 1])*w*.5, hh, 0]), R([w*.5, .09, .4]), INNER, mode="sub", rotate=[0, 0, r4(rn.uniform(-30, 30))]))
    cx = rn.uniform(-.25, .25)*w; cl = rn.uniform(.3, .6)*h
    k.append(spl("crack", [(cx, -hh-.02, t/2, .018), (cx+rn.uniform(-.03, .03), -hh+cl*.5, t/2+.002, .014), (cx+rn.uniform(-.04, .04), -hh+cl, t/2+.004, .01)], BARK_D, mode="sub"))
    if flakes:
        for i, rx in enumerate((-w*rn.uniform(.18, .34), w*rn.uniform(.16, .34))):
            zz = t/2-sag*(2*rx/w)**2; y_ = rn.uniform(-.2, .25)*h
            k.append(spl(f"furrow{i}", [(rx, y_+h*.22, zz+.004, .011), (rx+rn.uniform(-.03, .03), y_, zz+.006, .012), (rx+rn.uniform(-.03, .03), y_-h*.24, zz+.004, .01)], BARK_D, mode="sub"))
        k.append(box("plate", R([rn.uniform(-.12, .12)*w, rn.uniform(-.3, .1)*h, t/2-.012]), R([w*.34, h*.5, .03]), c, cone=.5, rotate=[-3, 0, r4(rn.uniform(-9, 9))]))
    return grp(n, k, at=R([x, (y0+y1)/2, z]), rotate=[r4(-tilt+rn.uniform(-1.2, 1.2)), r4(rn.uniform(-5, 5)), r4(rn.uniform(-2.5, 2.5))])

def tier(n, x0, x1, y0, y1, z, seed, wmin=.24, wmax=.38, jag=.11, **k):
    """A row of broad bark slabs, each a different width, length and stand-off."""
    rn = random.Random(seed); ws = []
    while sum(ws) < (x1-x0)-wmin*.5: ws.append(rn.uniform(wmin, wmax))
    f = (x1-x0)/sum(ws); x = x0; out = []
    for i, w in enumerate(ws):
        w *= f
        a = max(x0, x+.001); b = min(x1, x+w-.001)
        out.append(slab(f"{n}{i}", (a+b)/2, y0+rn.uniform(-jag, jag*.6) if y0 > .1 else y0+rn.uniform(0, .04), y1-rn.uniform(0, .07), z+(i % 2)*.018+rn.uniform(-.006, .006), b-a, seed*31+i, **k))
        if y0 > .1: out.append(box(f"{n}shade{i}", R([x+w/2, y0+rn.uniform(-.06, .01), z-.022]), R([w+.01, .075, .03]), BARK_D, rotate=[0, 0, r4(rn.uniform(-9, 9))]))
        x += w
    return grp(n, out)

@design(NA+"walls/wall_bark")
def wall_bark():
    logs = []; n = 11; h = 3.0/n; rn = random.Random(3)
    for i in range(n):
        y = h*(i+.5); r = h*.5+.006; z = rn.uniform(-.012, .012)
        logs += [rod(f"log{i}", (-1.5, y, z), (1.5, y, z), r, POLE[i % 4], .04),
                 cyl(f"end{i}", [1.497, r4(y), r4(z)], r*.72, .012, END, axis="x", mirror="x"), cyl(f"heart{i}", [1.499, r4(y), r4(z)], r*.28, .016, "#9a7450", axis="x", mirror="x")]
    logs += [box("trim", [0, 1.5, 0], [3.0, 3.0, .6], POLE[0], mode="intersect")]
    bark = []
    for side, s0 in ((0, 0), (180, 20)):
        rows = [tier("low", -1.27, 1.27, .03, 1.16, .148, s0+1, tilt=3.0, flakes=side == 0),
                tier("mid", -1.30, 1.30, .98, 2.10, .185, s0+2, tilt=3.5, flakes=side == 0),
                tier("top", -1.27, 1.27, 1.92, 2.99, .222, s0+3, tilt=3.5, flakes=side == 0)]
        bark.append(grp(f"face{side}", rows, rotate=[0, side, 0]))
    bark.append(box("trim", [0, 1.5, 0], [2.8, 3.0, .8], BARK[0], mode="intersect"))
    about = ("Mass: horizontal poles stacked 3 m high, their pale sawn ends showing both sides of the covering. Added: on both faces three overlapping tiers of broad warped slabs of elm bark, 25 to 40 cm wide, uneven in thickness, with ragged notched feet, deep cracks and lifting flakes. Log ends flat at x +-1.5.")
    return about, tags("wall", ["bark wall", "elm bark wall", "longhouse wall", "slab bark wall", "lodge wall"], "ground", {"Wood": M("log"), "Bark": M("bark")}, sockets=walls(), setting=["home"]), [L("Wood", logs, .9), L("Bark", bark, .95)]

def band(n, x, y, z, r, turns=3, w=.035, c=ROPE):
    return [cyl(f"{n}{i}", R([x, y+(i-(turns-1)/2)*w*.95, z]), r+w*.3, w, [c, "#ab8b58"][i % 2], round=.9) for i in range(turns)]
def cross(n, x, y, z, s=.11, r=.022):
    return [rod(f"{n}a", (x-s, y-s, z), (x+s, y+s, z), r, ROPE, 1), rod(f"{n}b", (x-s, y+s, z), (x+s, y-s, z), r, ROPE_D, 1)]
def pole(n, a, b, r, c, seed, wob=.012):
    rn = random.Random(seed); j = lambda: rn.uniform(-wob, wob)
    pts = [(a[0], a[1], a[2], r), (*[a[i]+(b[i]-a[i])*.35+j() for i in range(3)], r*1.07), (*[a[i]+(b[i]-a[i])*.7+j() for i in range(3)], r*.93), (b[0], b[1], b[2], r*.97)]
    return spl(n, pts, c)

@design(NA+"doors/door_bark")
def door_bark():
    frame, cord = [], []; ZF = .235
    for i, x in enumerate((-.58, .58)):
        for j, z in enumerate((ZF, -ZF)):
            frame.append(pole(f"post{i}{j}", (x, -.04, z), (x, 2.10+.04*((i+j) % 2), z), .073, POLE[(i+j) % 4], 3+i*2+j))
            frame.append(cyl(f"cap{i}{j}", R([x, 2.10+.04*((i+j) % 2)+.045, z]), .05, .06, END, round=.1))
        for k, y in enumerate((.20, .98)): cord += band(f"band{i}_{k}", x, y, ZF, .073)
        cord += cross(f"x{i}", x, 1.95, ZF+.085, .10) + cross(f"xb{i}", x, 1.95, -ZF-.085, .10)
    for j, z in enumerate((ZF, -ZF)):
        frame.append(pole(f"bar{j}", (-.80, 1.95, z+(.02 if j == 0 else -.02)), (.80, 1.96, z+(.02 if j == 0 else -.02)), .072, POLE[2-j], 8+j))
        for x in (-.815, .815): frame.append(cyl(f"barend{j}{x}", [x, 1.955, z+(.02 if j == 0 else -.02)], .052, .03, END, axis="x"))
    for x in (-.56, .56): frame.append(bx(f"jamb{x}", x-.06, x+.06, -.05, 1.92, -.255, .255, "#6b4c33", .12))
    frame += [bx("head", -.62, .62, 1.80, 1.91, -.255, .255, "#755438", .15), floor(POLE[0])]
    Z = .175
    flap = [bx("back", -.47, .47, .09, 1.72, Z-.04, Z, BARK_D),
            tier("t0", -.49, .49, .06, .74, Z+.012, 71, .26, .36, .05, t=.034, tilt=2),
            tier("t1", -.49, .49, .66, 1.28, Z+.034, 72, .28, .40, .08, t=.034, tilt=2.5),
            tier("t2", -.49, .49, 1.18, 1.78, Z+.056, 73, .26, .36, .08, t=.034, tilt=2.5),
            grp("rear", [tier("b0", -.49, .49, .08, .95, .005, 74, .3, .46, .05, t=.028, flakes=False), tier("b1", -.49, .49, .86, 1.72, .012, 75, .3, .46, .06, t=.028, flakes=False)], at=[0, 0, Z-.045], rotate=[0, 180, 0])]
    # the peeled corner: a broad curl of bark turned out across the middle
    flap.append(grp("peel", [box("sheet", [0, 0, 0], [.48, .48, .032], "#b07d55", rotate=[0, 0, 45], round=.03),
                             box("half", [0, .4, 0], [.9, .8, .2], INNER, mode="sub")], at=[0, 1.22, Z+.085], rotate=[-32, 0, 38]))
    flap.append(spl("fold", [(-.27, 1.01, Z+.085, .026), (0, 1.22, Z+.095, .032), (.27, 1.43, Z+.085, .02)], "#c59a70"))
    flap.append(spl("tear", [(.20, 1.37, Z+.09, .016), (.36, 1.60, Z+.085, .01)], BARK_D))
    flap.append(floor(BARK_D))
    loops = []
    for i, x in enumerate((-.34, 0, .34)):
        loops.append(grp(f"loop{i}", [cyl("o", [0, 0, 0], .107, .048, ROPE, axis="x", round=.4), cyl("i", [0, 0, 0], .07, .2, ROPE, axis="x", mode="sub")], at=[x, 1.952, ZF+.02]))
        loops.append(rod(f"strap{i}", (x, 1.87, Z+.09), (x, 1.66, Z+.09), .024, ROPE, .8))
    about = ("Mass: a doorway of two pole frames, front and back, lashed to crossbars and lined with split jambs and a head, deeper than the bark wall. A flap of broad overlapping bark slabs hangs on three cord loops, one corner peeled out diagonally.")
    parts = {"flap": {"layers": ["Bark_door", "Rope_door"], "joint": "hinge", "pivot": [0, 1.952, .255], "axis": [1, 0, 0]}}
    return about, tags("door", ["bark door", "door flap", "wigwam door", "longhouse door", "bark curtain"], "opening", {"Wood": M("log"), "Rope": M("rope"), "Bark_door": M("bark"), "Rope_door": M("rope")}, parts=parts, cut={"shape": "rect", "at": [0, 0, 0], "size": [1.12, 1.85]}, setting=["home"]), \
        [L("Wood", frame, .9), L("Rope", cord, .95), L("Bark_door", flap, .95), L("Rope_door", loops, .95)]

@design(NA+"windows/window_bark_flap")
def window_bark_flap():
    ZF = .23; wood = []
    for j, z in enumerate((ZF, -ZF)):
        wood += [rod(f"lintel{j}", (-.72, 1.16, z), (.72, 1.17, z), .09, POLE[2-j], .25), rod(f"sill{j}", (-.70, .09, z), (.70, .085, z), .088, POLE[j], .25)]
        for x in (-.715, .715): wood.append(cyl(f"endl{j}{x}", [x, 1.165, z], .062, .035, END, axis="x"))
        for x in (-.695, .695): wood.append(cyl(f"ends{j}{x}", [x, .088, z], .06, .035, END, axis="x"))
        for i, x in enumerate((-.53, .53)): wood.append(pole(f"post{i}{j}", (x, .09, z), (x, 1.15, z), .067, POLE[1+i], 24+i+j*2))
    for x in (-.50, .50): wood.append(bx(f"jamb{x}", x-.06, x+.06, .08, 1.14, -.25, .25, "#6b4c33", .12))
    wood += [bx("head", -.56, .56, 1.04, 1.17, -.25, .25, "#755438", .15), bx("cill", -.56, .56, .04, .16, -.25, .25, "#755438", .15), floor(POLE[0])]
    A = 44; hy, hz = 1.14, ZF+.11
    sheet = grp("flap", [bx("back", -.47, .47, -.89, -.02, -.035, .028, BARK_D),
                         tier("r1", -.50, .50, -.50, .02, .012, 33, .22, .32, .05, t=.03, tilt=2),
                         tier("r0", -.50, .50, -.82, -.40, .042, 35, .24, .34, .02, t=.03, tilt=3)], at=[0, hy, hz], rotate=[-A, 0, 0])
    def P(x, d, off=0.0): return (x, hy-d*cos(A)-off*sin(A), hz+d*sin(A)-off*cos(A))
    loops = []
    for i, x in enumerate((-.34, .34)):
        loops += [rod(f"strap{i}", (x, 1.245, ZF+.03), P(x, .14, -.045), .03, ROPE, .8), cyl(f"wrap{i}", [x, 1.165, ZF], .112, .055, ROPE, axis="x", round=.4)]
    prop = [rod("prop", (-.38, .15, ZF+.02), P(-.38, .62, .02), .028, POLE[3], .2)]
    about = ("Mass: front and back frames of round logs, long lintel and sill over posts, lined with split boards, deeper than the bark wall. A flap of broad overlapping bark slabs hangs from the lintel on cord ties, swung out and held by a prop stick.")
    parts = {"flap": {"layers": ["Bark_flap", "Rope_flap", "Wood_prop"], "joint": "hinge", "pivot": [0, 1.165, ZF], "axis": [1, 0, 0]}}
    return about, tags("window", ["bark window", "flap window", "shutter window", "propped shutter", "lodge window"], "opening", {"Wood": M("log"), "Bark_flap": M("bark"), "Rope_flap": M("rope"), "Wood_prop": M("lumber")}, parts=parts, cut={"shape": "rect", "at": [0, .10, 0], "size": [1.0, 1.0]}, setting=["home"]), \
        [L("Wood", wood, .9), L("Bark_flap", [sheet], .95), L("Rope_flap", loops, .95), L("Wood_prop", prop, .9)]

def clods(n, rn, m, fx, c, size=(.12, .25)):
    """m flat soft clods: fx() gives (point, flat axis)."""
    out = []
    for i in range(m):
        p, ax = fx(); s = [rn.uniform(*size), rn.uniform(size[0]*.6, size[1]*.6), rn.uniform(*size)]; s[ax] = .06
        out.append(ball(f"{n}{i}", R(p), R(s), c[i % len(c)], blend=.015))
    return out

@design(NA+"doors/doorway_stone_low")
def doorway_stone_low():
    rn = random.Random(45); A, Ad = AD, "#a57c55"; D = .42
    body = [bx("mass", -.90, .90, 0, 1.64, -D, D, A, .16),
            ball("swell", [-.45, 1.58, 0], [.8, .18, .82], A, blend=.1), ball("swell2", [.44, 1.59, .02], [.72, .16, .80], A, blend=.1),
            box("lean_l", [-1.17, 1.1, 0], [.5, 2.6, 1.2], A, rotate=[0, 0, -9], mode="sub", blend=.06), box("lean_r", [1.17, 1.1, 0], [.5, 2.6, 1.2], A, rotate=[0, 0, 9], mode="sub", blend=.06),
            box("lean_f", [0, 1.3, D+.23], [3, 2.6, .5], A, rotate=[-4, 0, 0], mode="sub", blend=.05), box("lean_b", [0, 1.3, -D-.23], [3, 2.6, .5], A, rotate=[4, 0, 0], mode="sub", blend=.05),
            floor(A), bx("hole", -.36, .36, -.2, 1.15, -.8, .8, Ad, .02, mode="sub", blend=.02)]
    for s in (1, -1):
        body += clods(f"c{s}_", rn, 16, lambda: ((rn.choice([-1, 1])*rn.uniform(.45, .7), rn.uniform(.6, 1.45), s*(D-.04)), 2), [A])
    body += clods("side", rn, 14, lambda: ((rn.choice([-1, 1])*(.80 - rn.uniform(0, .03)), rn.uniform(.6, 1.35), rn.uniform(-.3, .3)), 0), [A])
    body += clods("top", rn, 10, lambda: ((rn.uniform(-.6, .6), 1.63, rn.uniform(-.3, .3)), 1), [A])
    for i, (x, y) in enumerate(((-.3, 1.50), (.12, 1.56), (.48, 1.42))):
        body.append(spl(f"crack{i}", [(x, y, D-.025, .013), (x+.04, y-.10, D-.015, .013), (x+.02, y-.19, D-.01, .01)], "#7d5a3b", mode="sub"))
    for i in range(90):   # pocked hand plaster
        s = rn.choice([-1, 1]); w = rn.uniform(.06, .17); h = w*rn.uniform(.45, .8)
        if i % 3 == 0: p, sz = (s*(.90-rn.uniform(0, .02)-.0), rn.uniform(.65, 1.5), rn.uniform(-.34, .34)), (.05, h, w)
        elif i % 3 == 1: p, sz = (rn.uniform(-.7, .7), 1.655, rn.uniform(-.36, .36)), (w, .05, h)
        else: p, sz = (s*rn.uniform(.45, .72), rn.uniform(.8, 1.5), rn.choice([-1, 1])*(D-.005)), (w, h, .05)
        body.append(ball(f"pock{i}", R(p), R(sz), "#b58c63", mode="sub", blend=.012))
    st = []; C = ["#c2a884", "#ab9272", "#cdb590", "#b69b7a"]
    def rock(n, x, y, z, sx, sy, sz):
        st.append(box(n, R([x, y, z]), R([sx, sy, sz]), C[rn.randrange(4)], round=.85, rotate=[r4(rn.uniform(-8, 8)), r4(rn.uniform(-10, 10)), r4(rn.uniform(-8, 8))]))
    for side in (-1, 1):
        for face in (1, -1):
            y = 0
            for j, (h, m, top) in enumerate(((.24, 3, .92), (.20, 2, .9), (.18, 2, .87), (.16, 1, .84))):
                x = .43; end = top if m > 1 else .68
                for k in range(m):
                    w = (end-.43)/m*rn.uniform(.9, 1.1)
                    rock(f"st{side}{face}{j}{k}", side*(x+w/2), y+h/2, face*(D-.025-.014*j), w+.02, h+.02, .2)
                    x += w
                y += h
        y = 0
        for j, (h, zs) in enumerate(((.24, (-.2, .05, .25)), (.20, (-.25, .2)), (.18, (.25, -.22)))):
            for k, z in enumerate(zs): rock(f"sd{side}{j}{k}", side*(.895-.022*j), y+h/2, z, .2, h+.02, rn.uniform(.22, .3))
            y += h
    wood = []
    for s, nm in ((1, "f"), (-1, "b")):
        wood += [box(f"jl{nm}", [-.40, .59, s*(D+.0)], [.11, 1.20, .14], "#8a6440", round=.15), box(f"jr{nm}", [.40, .59, s*D], [.11, 1.20, .14], "#946e48", round=.15),
                 box(f"lintel{nm}", [0, 1.23, s*(D+.015)], [1.14, .14, .17], "#7d5a3a", round=.15, rotate=[0, 0, 1.5*s])]
    about = ("Mass: a deep, low adobe surround, much thicker than the kit wall, battered with a soft uneven head and clay clods. Rounded stones are set into its corners on faces and sides. Cut: a low square passage right through. Added: timber jambs and lintel on both faces.")
    return about, tags("doorway", ["low doorway", "stone doorway", "pueblo entrance", "crawl door", "kiva entrance"], "opening", {"Adobe": M("adobe"), "Sandstone": M("sandstone"), "Wood": M("log")}, cut={"shape": "rect", "at": [0, 0, 0], "size": [1.2, 1.34]}, setting=["home", "ruins"]), \
        [L("Adobe", body, .97), L("Sandstone", st, .92), L("Wood", wood, .85)]

@design(NA+"walls/buttress_adobe")
def buttress_adobe():
    rn = random.Random(51); A = AD; T = .25
    k = [bx("back_x", -1.02, .1, -.1, 1.86, -T, T, A, .14), bx("back_z", -T, T, -.1, 1.84, -1.02, .1, A, .14)]
    def butt(n, along):
        ang = math.degrees(math.atan2(.52, 1.7))
        sh = [bx("fin", -.1, 1.14, -.1, 1.70, -T, T, A, .14),
              box("batter", [1.14+.4*cos(ang)-.02, .95, 0], [.8, 3.2, 1], A, rotate=[0, 0, r4(ang)], mode="sub", blend=.05)]
        for s in (1, -1): sh.append(box(f"side{s}", [.6, 1.0, s*(T+.19)], [1.6, 3.0, .3], A, rotate=[r4(-2.6*s), 0, 0], mode="sub", blend=.03))
        return grp(n, sh, rotate=[0, along, 0], blend=.02)
    k += [butt("butt_x", 0), butt("butt_z", -90)]
    k += clods("cx", rn, 9, lambda: ((rn.uniform(.1, .65), rn.uniform(.2, 1.6), T-.035), 2), [A], (.14, .28))
    k += clods("cz", rn, 9, lambda: ((T-.035, rn.uniform(.2, 1.6), rn.uniform(.1, .65)), 0), [A], (.14, .28))
    k += clods("bx", rn, 8, lambda: ((rn.uniform(-.85, -.3), rn.uniform(.3, 1.8), rn.choice([-1, 1])*(T-.025)), 2), [A], (.14, .28))
    k += clods("bz", rn, 8, lambda: ((rn.choice([-1, 1])*(T-.025), rn.uniform(.3, 1.8), rn.uniform(-.85, -.3)), 0), [A], (.14, .28))
    for i in range(72):
        w = rn.uniform(.12, .28); h = w*rn.uniform(.5, .9); y = rn.uniform(.15, 1.6); g = i % 6; u = rn.uniform(.44, .62); v = rn.uniform(.3, .95)
        p, sz = [((u, y, T+.022), (w, h, .06)), ((T+.022, y, u), (.06, h, w)), ((-v, y, T+.022), (w, h, .06)), ((-v, y, -T-.012), (w, h, .06)), ((T+.022, y, -v), (.06, h, w)), ((-T-.012, y, -v), (.06, h, w))][g]
        k.append(ball(f"pock{i}", R(p), R(sz), "#bd9068", mode="sub", blend=.04))
    for i, (x, y) in enumerate(((.3, 1.3), (.55, .45))):
        k.append(spl(f"crack{i}", [(x, y, T+.008, .013), (x+.05, y-.12, T+.012, .013), (x+.02, y-.24, T+.01, .01)], "#8a6240", mode="sub"))
    k.append(floor(A))
    about = ("Mass: two adobe wall stubs crossing, with a battered buttress standing out on the two front arms, each sloping from a wide foot to a narrower shoulder. Soft edges, hand-plaster hollows and two cracks. Not mirrored.")
    return about, tags("buttress", ["adobe buttress", "wall support", "pueblo buttress", "mud brick buttress", "wall corner support"], "ground", {"Adobe": M("adobe")}, setting=["ruins", "home"]), [L("Adobe", k, .97)]

SAND = ["#b9a084", "#a8917a", "#c4ab8a", "#9d8a73", "#b39578"]
def stonerun(n, rn, a, b, top, at_, thick, ch=.135):
    """Flat stones in courses from a to b; top(s) is the wall height at s; at_(s) -> (x, z, turn)."""
    st, core = [], []; j = 0; y = 0
    while y < 1.8:
        h = ch*rn.uniform(.85, 1.15); s = a-(.12 if j % 2 else 0)
        while s < b-.02:
            w = rn.uniform(.22, .38); s0, s1 = max(a, s), min(b, s+w)
            if b-s1 < .1: s1 = b
            m = (s0+s1)/2
            if s1-s0 > .07 and y+h <= top(m)+.05:
                x, z, ry = at_(m)
                st.append(box(f"{n}{j}_{len(st)}", R([x, y+h/2, z]), R([s1-s0-.012, h-.012, thick+rn.uniform(-.03, .03)]), SAND[rn.randrange(5)], round=.28, rotate=[0, r4(ry+rn.uniform(-3, 3)), 0]))
                x0, z0, _ = at_(s0+.03); x1, z1, _ = at_(s1-.03)
                core.append(box(f"{n}m{j}_{len(core)}", R([x, y+h/2-.03, z]), R([max(.02, s1-s0), h, thick-.12]), "#8a6a4a", rotate=[0, r4(ry), 0]))
            s = s1 if s1 == b else s+w
        y += h; j += 1
    return st, core

@design(NA+"buildings/ruin_corner")
def ruin_corner():
    rn = random.Random(61)
    left = stonerun("l", rn, -1.45, 1.55, lambda z: 1.42 + (.08 if z < .2 else -.04 if z < .9 else 0), lambda z: (-1.55, z, 90), .36)
    def ftop(x): return 1.40 if x < -1.1 else max(.16, 1.4-(x+1.1)*1.05)
    front = stonerun("f", rn, -1.37, .15, ftop, lambda x: (x, 1.38, 0), .36)
    stones = [grp("left", left[0]), grp("front", front[0])]; core = left[1]+front[1]
    A = AD
    mud = [bx("back", -1.60, 1.75, -.1, 1.50, -1.66, -1.30, A, .14), bx("bench", -.55, 1.75, -.1, .48, -1.36, -.82, A, .16, blend=.03),
           bx("bench_l", -1.42, -.90, -.1, .46, -1.36, -.45, A, .16), bx("bench_b", -1.42, -.5, -.1, .47, -1.36, -.86, A, .16, blend=.02)]
    mud += clods("c", rn, 14, lambda: ((rn.uniform(-1.2, 1.5), rn.uniform(.65, 1.35), -1.31), 2), [A], (.18, .34))
    mud += clods("t", rn, 8, lambda: ((rn.uniform(-1.3, 1.5), 1.49, -1.48), 1), [A], (.18, .3))
    mud.append(spl("crack", [(.6, 1.45, -1.295, .014), (.68, 1.15, -1.292, .015), (.62, .9, -1.295, .01)], "#8a6240", mode="sub"))
    mud.append(floor(A))
    rubble = []
    for i, (x, z, s) in enumerate(((.24, 1.40, .24), (.43, 1.30, .18), (.28, 1.21, .16), (.42, 1.45, .14))):
        rubble.append(box(f"fall{i}", [x, s*.27, z], [s*1.3, s*.6, s], SAND[i], round=.35, rotate=[0, r4(rn.uniform(-50, 50)), 0]))
    ties = []
    about = ("Mass: a ruined room corner. Two walls of flat coursed sandstone, the front one broken down in steps with fallen blocks lying by it; a plastered adobe back wall with a low bench along it, turning along the left side. Open to the sky and one side.")
    return about, tags("ruin", ["ruined room", "ruin corner", "pueblo ruin", "broken walls", "stone ruin"], "ground", {"Stone": M("sandstone"), "Mud": M("mud"), "Adobe": M("adobe")}, setting=["ruins"]), \
        [L("Stone", stones+[grp("rubble", rubble+ties)], .95), L("Mud", core, .97), L("Adobe", mud, .97)]

@design(NA+"interior/hearth_camp_frame")
def hearth_camp_frame():
    rn = random.Random(62); stones = []; m = 19; rr = .92
    C = ["#aaa193", "#bcb2a0", "#968d80", "#b0a28c"]
    for i in range(m):
        an = 360*i/m+rn.uniform(-3, 3); w = rn.uniform(.22, .29); h = rn.uniform(.15, .21)
        stones.append(box(f"s{i}", R([rr*sin(an), h/2-.01, rr*cos(an)]), R([w, h, rn.uniform(.19, .25)]), C[i % 4], round=.7, rotate=[r4(rn.uniform(-7, 7)), r4(an+rn.uniform(-8, 8)), r4(rn.uniform(-7, 7))]))
    ash = [cyl("bed", [0, .03, 0], .90, .06, "#776a5c", round=.2), ball("heap", [0, .05, 0], [.95, .14, .9], "#8d857a", blend=.04)]
    for i in range(14): ash.append(ball(f"peb{i}", R([rn.uniform(-.65, .65), .065, rn.uniform(-.65, .65)]), [.09, .06, .08], "#6f655a"))
    wood_c = []
    for i in range(8):
        an = i*45+rn.uniform(-10, 10); r1 = rn.uniform(.36, .46)
        p = (r1*sin(an), .11, r1*cos(an)); q = (-.05*sin(an), .38+.03*(i % 3), -.05*cos(an))
        wood_c.append(rod(f"stick{i}", p, q, .055, ["#5a4030", "#72503a", "#3d342c"][i % 3], .25))
    wood, cord = [], []
    X = .80; yx = 1.55
    for sx in (-1, 1):
        for k, sz in enumerate((-1, 1)):
            x = sx*X
            foot = (x+sx*.06, -.02, sz*.62); top = (x-sx*.02+(.045 if k else -.045), 1.86, -sz*.125)
            wood.append(pole(f"leg{sx}{sz}", foot, top, .042, POLE[(k+sx) % 4], 70+k+sx, .014))
        for j in range(4): cord.append(cyl(f"lash{sx}{j}", R([sx*X-.055+j*.037, yx, 0]), .085, .036, [ROPE, ROPE_D][j % 2], axis="x", round=.8))
        cord += [rod(f"xx{sx}a", (sx*X, yx-.11, -.09), (sx*X, yx+.11, .09), .024, ROPE, 1), rod(f"xx{sx}b", (sx*X, yx+.11, -.09), (sx*X, yx-.11, .09), .024, ROPE, 1)]
    wood.append(pole("bar", (-1.10, 1.63, 0), (1.10, 1.64, 0), .046, POLE[2], 77, .008))
    wood += [cyl("barend", [1.108, 1.64, 0], .034, .02, END, axis="x", mirror="x"), floor(POLE[0])]
    cord += [cyl("knot", [0, 1.635, 0], .065, .09, ROPE, axis="x", round=.5), rod("hang", (0, 1.60, 0), (0, .98, 0), .022, ROPE_D, .2),
             cyl("knot2", [-.42, 1.63, 0], .062, .05, ROPE, axis="x", round=.5), rod("tail", (-.42, 1.60, .02), (-.44, 1.22, .03), .022, ROPE, .5)]
    wood += [rod("toggle", (0, 1.02, 0), (0, .84, 0), .032, POLE[3], .4), rod("barb", (0, .85, 0), (.09, .93, 0), .026, POLE[3], .5)]
    about = ("Mass: a ring of rounded stones round a bed of ash with charred sticks leaning to the middle, unlit. Over it two crossed pairs of poles lashed at the top carry a bar with a hanging cord and wooden pot hook. The pot is its own asset.")
    return about, tags("hearth", ["campfire", "fire pit", "cooking frame", "pot hanger", "camp hearth"], "ground", {"Stone": M("stone"), "Ash": M("ash"), "Charcoal": M("charcoal"), "Wood": M("log"), "Rope": M("rope")},
                       sockets={"flame": {"for": "fire", "at": [0, .30, 0], "size": .5}}, setting=["home"]), [L("Stone", stones, .92), L("Ash", ash, .98), L("Charcoal", wood_c, .9), L("Wood", wood, .9), L("Rope", cord, .95)]

@design(NA+"garden/well_adobe")
def well_adobe():
    rn = random.Random(63); A = AD
    prof = [[.70, -.42], [.76, -.36], [.775, -.1], [.75, .16], [.735, .26], [.80, .31], [.805, .39], [.77, .43]]
    drum = [lathe("drum", [0, .41, 0], prof, A), cyl("bore", [0, .55, 0], .55, .9, "#7a5538", mode="sub", round=.06)]
    for i in range(20):
        an = i*18+rn.uniform(-7, 7); y = rn.uniform(.1, .62); rr = .745
        drum.append(ball(f"clod{i}", R([rr*sin(an), y, rr*cos(an)]), R([rn.uniform(.18, .3), rn.uniform(.1, .17), .07]), A, rotate=[0, r4(an), 0], blend=.02))
    drum.append(spl("crack", [(.30, .66, .735, .014), (.34, .46, .72, .014), (.30, .30, .715, .011)], "#8a6240", mode="sub"))
    drum.append(floor(A))
    wood, cord = [], []
    for i, x in enumerate((-.86, .86)):
        wood.append(pole(f"post{i}", (x, -.02, 0), (x, 2.02, 0), .07, POLE[i], 80+i))
        for s in (-1, 1): wood.append(spl(f"tine{i}{s}", [(x, 1.90, 0, .055), (x, 2.04, s*.085, .045), (x, 2.20, s*.105, .034)], POLE[i], .02))
        cord += band(f"neck{i}", x, 1.93, 0, .082, 3, .04)
        cord += cross(f"xx{i}", x, 2.08, .10, .09)
    wood.append(pole("bar", (-1.12, 2.08, 0), (1.12, 2.11, 0), .058, POLE[2], 83, .008))
    wood += [cyl("be_r", [1.128, 2.11, 0], .042, .02, END, axis="x"), cyl("be_l", [-1.128, 2.08, 0], .042, .02, END, axis="x"),
             rod("stay", (-.84, 1.38, .03), (.04, 1.82, .02), .032, POLE[3], .2), floor(POLE[0])]
    cord += [cyl("sling", [.08, 2.095, 0], .082, .06, ROPE, axis="x", round=.6), rod("drop", (.08, 2.04, 0), (.08, 1.92, 0), .024, ROPE_D),
             grp("ring", [cyl("o", [0, 0, 0], .11, .06, ROPE, axis="z", round=.5), cyl("i", [0, 0, 0], .05, .2, ROPE, axis="z", mode="sub")], at=[.08, 1.83, 0]),
             rod("rope", (.17, 1.83, 0), (.17, .30, 0), .024, ROPE), ball("knot", [.17, .32, 0], [.09, .12, .09], ROPE_D),
             rod("rope_low", (.17, .30, 0), (.17, .12, 0), .024, ROPE), rod("rope_foot", (.17, .12, 0), (.60, .14, 0), .024, ROPE)]
    about = ("Mass: a round hand-plastered adobe drum with a swollen rim and a deep dark shaft. Added: two forked posts carrying a lashed crossbar, a brace, a hanging ring pulley and a rope down the shaft. No bucket: it is its own asset.")
    return about, tags("well", ["adobe well", "water well", "pueblo well", "stone well", "village well"], "ground", {"Adobe": M("adobe"), "Wood": M("log"), "Rope": M("rope")},
                       sockets={"water": {"for": "water", "at": [0, .24, 0], "size": 1.08}}, setting=["home", "town"]), [L("Adobe", drum, .97), L("Wood", wood, .88), L("Rope", cord, .95)]

@design(NA+"stairs/seat_terrace_adobe")
def seat_terrace_adobe():
    rn = random.Random(64); A = AD; W = 1.5
    k = [bx("back", -W, W, -.1, 1.66, -.90, -.40, A, .14), bx("mid", -W-.0, W, -.1, .86, -.50, .22, A, .10, blend=.02), bx("low", -W, W, -.1, .43, .12, .90, A, .16, blend=.02)]
    for nm, y, z, m in (("a", .43, .55, 9), ("b", .86, -.09, 9), ("c", 1.65, -.65, 9)):
        xs = iter([-1.3+2.6*(i+rn.uniform(.2, .8))/m for i in range(m)])
        k += clods(nm, rn, m, lambda: ((next(xs), y-.022, z+rn.uniform(-.14, .14)), 1), [A], (.22, .4))
    for nm, y, z in (("fa", .22, .875), ("fb", .65, .195), ("fc", 1.2, -.425)):
        k += clods(nm, rn, 7, lambda: ((rn.uniform(-1.3, 1.3), y+rn.uniform(-.1, .1), z), 2), [A], (.2, .36))
    for i, (x, y, z) in enumerate(((-.8, .80, .222), (.6, .38, .895), (1.1, 1.0, -.398))):
        k.append(spl(f"crack{i}", [(x, y, z, .013), (x+.08, y-.09, z+.003, .013), (x+.07, y-.2, z, .01)], "#8a6240", mode="sub"))
    for x, y, z in ((-1.48, .43, .90), (1.48, .86, .22), (.3, .43, .91)):
        k.append(ball(f"chip{x}", [x, y, z], [.2, .11, .14], A, mode="sub", blend=.02))
    k.append(box("ends", [0, 1.0, 0], [2*W-.01, 2.2, 2.2], A, mode="intersect", round=.012)); k.append(floor(A))
    wood = []
    for i, x in enumerate((-.96, -.48, 0, .48, .96)):
        wood += [rod(f"peg{i}", (x, 1.30, -.50), (x, 1.34+.008*(i % 2), -.17-.02*(i % 3)), .047, POLE[i % 4], .2), rod(f"pe{i}", (x, 1.338, -.19), (x, 1.3405+.008*(i % 2), -.165-.02*(i % 3)), .03, "#9a7450", 0)]
    about = ("Mass: adobe seating: a high back wall and two broad steps as seats, 3 m long with flat ends. Soft worn edges, hollows, cracks and chips. Added: a row of five wooden pegs on the back wall.")
    return about, tags("bench", ["adobe seats", "stepped benches", "terrace seating", "pueblo steps", "banco"], "ground", {"Adobe": M("adobe"), "Wood": M("log")}, setting=["home", "town"]), [L("Adobe", k, .97), L("Wood", wood, .85)]

# ================================================================ CHINESE KIT
LAC, LAC_D, OCH, OCH_D, OCH_L, GRN = "#8f2f26", "#6e231d", "#c98a2b", "#9c661c", "#dc9f3c", "#3f7a62"
BRICK, MORTAR, TILE, TILE_D, TILE_L = "#6d6f6e", "#b4b2aa", "#55595a", "#3d4142", "#696e6f"
MARBLE, MARBLE_D, TIMB, PLAST, GRAN, GRAN_D, GOLD = "#d3d0c8", "#aeaaa0", "#6e4630", "#ddd9cf", "#8d8b83", "#66645d", "#c39a3c"
WL, WH, WT = 3.0, 3.0, .4   # wall length, height, thickness

def brickwork(n, x0, x1, y0, y1, d, c=BRICK, m=MORTAR, bl=.375, ch=.13, j=.018, deep=.016, z=0, seed=1, tone=True):
    """Running-bond brickwork: one slab, grooves cut as three repeated cutters on each face, a few bricks of another tone.
    Length x1-x0 should be a whole number of bricks, so that pieces repeat."""
    L_ = x1-x0; H = y1-y0; nc = max(1, round(H/ch)); ch = H/nc; nb = max(1, round(L_/bl)); bl = L_/nb; cx = (x0+x1)/2
    k = [bx("slab", x0, x1, y0, y1, z-d/2, z+d/2, c)]
    for s in (1, -1):
        fz = z+s*d/2
        k.append(box(f"bed{s}", R([cx, (y0+y1)/2, fz]), R([L_+.1, j, 2*deep]), m, mode="sub", repeat=lin(1, nc+1, 1, 0, ch, 0)))
        for par in (0, 1):
            rows = [i for i in range(nc) if i % 2 == par]
            if not rows: continue
            mid = y0+ch*(rows[0]+rows[-1]+1)/2
            k.append(box(f"head{s}{par}", R([cx+(bl/2 if par else 0)-(bl/2 if par else 0), mid, fz]) if not par else R([cx, mid, fz]), R([j, ch, 2*deep]), m, mode="sub",
                         repeat=lin(nb+1 if not par else nb, len(rows), 1, bl, 2*ch, 0)))
    slabs = [grp("laid", k)]
    if tone:
        rn = random.Random(seed)
        for i in range(34):
            s = 1 if i < 20 else -1; row = rn.randrange(nc); off = bl/2 if row % 2 else 0
            col = rn.randrange(nb if row % 2 == 0 else nb-1)
            xx = x0+off+bl*(col+.5); yy = y0+ch*(row+.5)
            slabs.append(box(f"tone{i}", R([xx, yy, z+s*(d/2-.012)]), R([bl-j, ch-j, .027]), ["#626563", "#797b78", "#5d6061"][i % 3], round=.05))
    return grp(n, slabs)

def blocks(n, x0, x1, y0, y1, d, c=GRAN, m=GRAN_D, lens=(.75, .6, .9, .75), rd=.12, z=0):
    """A course of dressed stone blocks; end blocks finish flat on x0 and x1."""
    f = (x1-x0)/sum(lens); x = x0; k = [bx("core", x0, x1, y0, y1-.012, z-d/2+.02, z+d/2-.02, m)]
    for i, w in enumerate(lens):
        w *= f
        k.append(bx(f"b{i}", x+.006, x+w-.006, y0, y1, z-d/2, z+d/2, [c, "#85837b", "#96948b"][i % 3], rd))
        x += w
    k.append(box("clip", [(x0+x1)/2, (y0+y1)/2, z], [x1-x0, y1-y0+.1, d+.1], c, mode="intersect"))
    return grp(n, k)

def eave_disc(n, at, r, c=TILE, c2=TILE_D, c3=TILE_L, **k):
    """Round eave tile end facing +z: rim, sunk field, boss and five petals."""
    return grp(n, [cyl("disc", [0, 0, 0], r, .05, c, axis="z", round=.08), cyl("field", [0, 0, .028], r*.74, .024, c2, axis="z", mode="sub"),
                   cyl("boss", [0, 0, .016], r*.24, .026, c3, axis="z", round=.4),
                   ball("petal", [0, 0, .012], [r*.3, r*.34, .026], c3, repeat=rad(5, r*.47, "z"))], at=R(at), **k)

def drip_tile(n, at, w, h, c=TILE, c2=TILE_D, c3=TILE_L, **k):
    """Pointed drip tile hanging below `at` (its top middle), facing +z, with a raised inner outline."""
    def tongue(nm, s, d, z, col):
        a = w*s; top = h*.42*s; tip = h*s
        return grp(nm, [box("top", [0, -top/2, 0], [a, top, d], col), box("point", [0, -top, 0], [a/math.sqrt(2), a/math.sqrt(2), d], col, rotate=[0, 0, 45]),
                        box("clip", [0, -top-a, 0], [a*2, 2*a, d+.1], col, mode="sub") if False else box("keep", [0, -tip/2, 0], [a, tip, d+.1], col, mode="intersect")], at=[0, -(h-h*s)*.35, z])
    return grp(n, [tongue("plate", 1, .045, 0, c), tongue("sunk", .72, .03, .028, c3), ball("bud", [0, -h*.4, .042], [w*.28, h*.3, .025], c2)], at=R(at), **k)

def tile_row(n, pts, r, c=TILE, c2=TILE_L):
    """A row of half-round tiles along the points (y, z), each tile with a collar at its lower end."""
    k = []
    for i in range(len(pts)-1):
        (ya, za), (yb, zb) = pts[i], pts[i+1]; d = math.hypot(yb-ya, zb-za); uy, uz = (yb-ya)/d, (zb-za)/d
        k.append(rod(f"t{i}", (0, ya, za), (0, yb, zb), r, c, .05))
        k.append(rod(f"c{i}", (0, yb-uy*.04, zb-uz*.04), (0, yb+uy*.012, zb+uz*.012), r*1.14, c2, .15))
    return grp(n, k)

def roof_section(c=TILE, c2=TILE_L, cd=TILE_D, ma="roof_tile"):
    """3 m of curved tiled slope, ridge at the back (-z), eave at +z; repeats sideways (ends flat at x +-1.5).
    The same function makes the glazed roof: pass the glaze colours."""
    Z0, Z1, YR, YE, n = -.95, .98, 1.22, .30, 7
    def y(z): t = (z-Z0)/(Z1-Z0); return YE+(YR-YE)*(1-t)**1.7
    zs = [Z0+(Z1-Z0)*i/n for i in range(n+1)]
    deck, under = [], []
    def seg(nm, za, zb, x0, x1, off, th, col, lap=.02):
        ya, yb = y(za)+off, y(zb)+off; d = math.hypot(zb-za, yb-ya)
        return box(nm, R([(x0+x1)/2, (ya+yb)/2, (za+zb)/2]), R([x1-x0, th, d+lap]), col, rotate=[r4(math.degrees(math.atan2(ya-yb, zb-za))), 0, 0])
    for i in range(n):
        deck.append(seg(f"pan{i}", zs[i], zs[i+1], -1.5, 1.5, -.035, .07, c if i % 2 else cd))
    deck.append(box("troughs", [0, .9, 0], [.012, 2.2, 3], cd, mode="sub", repeat=lin(9, 1, 1, .3, 0, 0)))
    pts = [(y(z)+.012, z) for z in zs]
    rows = grp("rows", [tile_row("row", pts, .072, c, c2)], repeat=lin(10, 1, 1, .3, 0, 0))
    eave = [eave_disc("disc", [0, y(Z1)+.012, Z1+.03], .09, c, cd, c2, repeat=lin(10, 1, 1, .3, 0, 0))]
    drips = [drip_tile(f"drip{i}", [-1.5+.3*i, y(Z1)-.02, Z1-.005], .2, .19, c, cd, c2) for i in range(11)]
    ridge = [bx("ridge_base", -1.5, 1.5, YR-.08, YR+.14, Z0-.12, Z0+.09, c), bx("ridge_band", -1.5, 1.5, YR+.14, YR+.18, Z0-.135, Z0+.105, c2),
             cyl("ridge_roll", [0, YR+.245, Z0-.015], .10, 3.0, c, axis="x"),
             box("joints", [0, YR+.26, Z0-.015], [.016, .14, .3], cd, mode="sub", repeat=lin(10, 1, 1, .3, 0, 0))]
    ridge = [grp("ridge", ridge)]
    body = [grp("all", deck+[rows]+eave+drips+ridge), box("ends", [0, 1.0, 0], [3.0, 3.0, 3.0], c, mode="intersect")]
    for i in range(6):
        x = -1.25+.5*i
        for j in range(n):
            under.append(seg(f"raft{i}_{j}", zs[j]+(0 if j else .02), zs[j+1]-(.05 if j == n-1 else 0), x-.045, x+.045, -.115, .10, TIMB, .03))
    under += [bx("plate_f", -1.5, 1.5, .10, .26, .60, .74, TIMB, .06), bx("plate_b", -1.5, 1.5, 0, y(-.8)-.15, -.86, -.72, TIMB, .06),
              bx("fascia", -1.5, 1.5, y(Z1)-.12, y(Z1)-.04, Z1-.08, Z1-.025, "#8a5a3c")]
    return [L("Tile", body, .5 if c == TILE else .3), L("Wood", under, .8)]

@design(CH+"roofs/roof_grey_tile")
def roof_grey_tile():
    about = ("Mass: a concave roof slope 3 m wide. Repeats: ten rows of half-round tile at a .3 m pitch over flat pan tiles, round petal end discs, pointed drip tiles between them, a stacked ridge at the back, rafters beneath. Ends cut flat at x +-1.5 (half a drip each end) so that copies set 3 m apart run on.")
    return about, tags("roof", ["tiled roof", "grey tile roof", "chinese roof", "roof section", "eaves"], "roof", {"Tile": M("roof_tile"), "Wood": M("lumber")}, setting=["home", "town"]), roof_section()

def coping(n, y0, hd, rise, pitch=.2, L_=3.0, c=TILE, c2=TILE_L, cd=TILE_D):
    """Small two-slope tiled cap on a wall: eaves at y0, half depth hd, ridge y0+rise. Repeats along x."""
    ang = math.degrees(math.atan2(rise, hd)); sl = math.hypot(rise, hd); nx = round(L_/pitch); p = L_/nx
    half = [box("pan", R([0, y0+rise/2+.0, hd/2]), R([L_, .06, sl]), cd, rotate=[r4(ang), 0, 0]),
            grp("roll", [rod("r", (0, y0+rise+.035, 0), (0, y0+.035, hd+.005), p*.28, c, .05), rod("collar", (0, y0+.035+rise*.5, hd*.5), (0, y0+.035+rise*.42, hd*.58), p*.33, c2, .2),
                         eave_disc("disc", [0, y0+.03, hd+.012], p*.36, c, cd, c2)], repeat=lin(nx, 1, 1, p, 0, 0))]
    half += [drip_tile(f"drip{i}", [-L_/2+p*i, y0+.005, hd-.015], p*.6, .1, c, cd, c2) for i in range(nx+1)]
    k = [grp("front", half), grp("back", half, rotate=[0, 180, 0]),
         bx("fill", -L_/2, L_/2, y0-.02, y0+rise*.55, -hd*.45, hd*.45, c), bx("ridge", -L_/2, L_/2, y0+rise-.04, y0+rise+.11, -.065, .065, c2),
         cyl("ridge_roll", [0, y0+rise+.13, 0], .065, L_, c, axis="x"), box("rj", [0, y0+rise+.15, 0], [.014, .12, .2], cd, mode="sub", repeat=lin(9, 1, 1, L_/10, 0, 0))]
    return grp(n, [grp("all", k), box("ends", [0, y0, 0], [L_, 2.0, 2.0], c, mode="intersect")])

@design(CH+"walls/wall_brick_grey")
def wall_brick_grey():
    brick = [brickwork("bricks", -1.5, 1.5, .42, 2.80, WT),
             grp("cornice", [bx("c1", -1.5, 1.5, 2.80, 2.87, -.22, .22, "#7b7d7a"), bx("c2", -1.5, 1.5, 2.87, 2.93, -.24, .24, "#626564"), bx("cap", -1.5, 1.5, 2.93, 3.0, -.26, .26, "#737572", .1),
                             box("cj", [0, 2.965, 0], [.014, .08, .7], MORTAR, mode="sub", repeat=lin(7, 1, 1, .375, 0, 0)),
                             box("dj", [0, 2.835, 0], [.014, .075, .6], MORTAR, mode="sub", repeat=lin(8, 1, 1, .375, 0, 0))])]
    stone = [blocks("foot", -1.5, 1.5, 0, .42, .48)]
    about = ("Mass: a grey brick wall 3 m long, 3 m high, .4 thick. Cut: tight mortar joints in running bond, both faces. Added: a foot of dressed stone blocks and a three-step brick cornice. Ends flat and square at x +-1.5 with half joints, so copies run on.")
    return about, tags("wall", ["brick wall", "grey brick wall", "chinese wall", "courtyard wall", "city wall"], "ground", {"Brick": M("brick"), "Stone": M("granite")}, sockets=walls(), setting=["town", "home"]), [L("Brick", brick, .9), L("Stone", stone, .85)]

@design(CH+"walls/wall_plaster_tiled")
def wall_plaster_tiled():
    white = [bx("panel", -1.5, 1.5, .58, 2.55, -.19, .19, PLAST)]
    brick = [brickwork("plinth", -1.5, 1.5, .30, .66, .42, tone=False, ch=.12), bx("sill", -1.5, 1.5, .66, .72, -.225, .225, "#626564", .1),
             bx("frieze", -1.5, 1.5, 2.45, 2.57, -.22, .22, BRICK), bx("corbel", -1.5, 1.5, 2.57, 2.64, -.25, .25, "#7b7d7a")]
    stone = [blocks("foot", -1.5, 1.5, 0, .30, .48)]
    tile = [coping("coping", 2.64, .36, .19)]
    about = ("Mass: a white lime-plastered garden wall on a brick plinth and stone foot. Added: a brick frieze and a two-slope grey tile coping with ridge, end discs and drip tiles. 3 m long, 3 m high; ends flat at x +-1.5 so copies run on.")
    return about, tags("wall", ["garden wall", "white wall", "tiled wall", "chinese wall", "courtyard wall"], "ground", {"Plaster": M("plaster"), "Brick": M("brick"), "Stone": M("granite"), "Tile": M("roof_tile")}, sockets=walls(), setting=["home", "town"]), \
        [L("Plaster", white, .95), L("Brick", brick, .9), L("Stone", stone, .85), L("Tile", tile, .55)]

@design(CH+"walls/wall_timber_red")
def wall_timber_red():
    w = []
    for i, x in enumerate((-1.5, -.75, 0, .75, 1.5)):
        post = i % 2 == 0; a = .09 if post else .055; d = .20 if post else .15
        w.append(bx(f"stile{i}", x-a, x+a, .16, 3.0, -d, d, LAC, .12 if post else .08))
    for n, y0, y1, d, c in (("sill", .16, .34, .20, LAC), ("rail_low", 1.02, 1.14, .17, LAC), ("rail_mid", 1.26, 1.36, .15, LAC), ("rail_up", 2.50, 2.62, .17, LAC), ("lintel", 2.82, 3.0, .20, LAC)):
        w.append(bx(n, -1.5, 1.5, y0, y1, -d, d, c, .06))
    for i, x in enumerate((-1.125, -.375, .375, 1.125)):
        for n, y0, y1, half in (("skirt", .32, 1.04, .30), ("frieze", 1.12, 1.28, .30), ("top", 2.60, 2.84, .30)):
            w.append(bx(f"{n}{i}", x-.34, x+.34, y0, y1, -.06, .06, "#86291f"))
            g = [bx("o", -half+.04, half-.04, y0+.05, y1-.04, -.085, .085, LAC, .04), bx("i", -half+.085, half-.085, y0+.095, y1-.085, -.2, .2, "#7a271f", mode="sub")]
            w.append(grp(f"{n}frame{i}", g, at=[x, 0, 0]))
        w.append(grp(f"skirt_panel{i}", [bx("p", -.17, .17, .46, .90, -.08, .08, "#9d382c", .25)], at=[x, 0, 0]))
        # lattice: square frame, a grid and a middle square
        lat = [bx("v", -.017, .017, 1.34, 2.52, -.045, .045, LAC, repeat=lin(3, 1, 1, .155, 0, 0)), bx("h", -.31, .31, 1.91, 1.95, -.045, .045, LAC, repeat=lin(1, 5, 1, 0, .22, 0)),
               grp("mid", [bx("o", -.15, .15, 1.73, 2.13, -.06, .06, LAC), bx("i", -.11, .11, 1.77, 2.09, -.2, .2, LAC, mode="sub")]),
               grp("edge", [bx("o", -.33, .33, 1.34, 2.52, -.07, .07, LAC), bx("i", -.285, .285, 1.385, 2.475, -.2, .2, LAC, mode="sub")])]
        w.append(grp(f"lattice{i}", lat, at=[x, 0, 0]))
    w = [grp("all", w), box("ends", [0, 1.6, 0], [3.0, 3.0, 1], LAC, mode="intersect")]
    paper = [bx("paper", -1.46, 1.46, 1.33, 2.53, -.011, .011, "#e5dcc4")]
    gilt = [grp("studs", [cyl(f"s{y}", [0, y, .145], .028, .12, GOLD, axis="z", round=.3, repeat=lin(4, 1, 1, .75, 0, 0), mirror="z") for y in (1.08, 2.56)])]
    stone = [blocks("foot", -1.5, 1.5, 0, .17, .46, lens=(.75, .75, .75, .75), rd=.1)]
    about = ("Mass: a red lacquered timber wall between square posts. Cut: framed skirting and frieze panels. Repeats: four bays with a square lattice over paper. Added: gilt studs, a stone sill. Half posts at x +-1.5, so copies run on.")
    return about, tags("wall", ["red wall", "timber wall", "lattice wall", "chinese wall", "wooden screen wall"], "ground", {"Wood": M("lumber", finish=["lacquered"]), "Paper": M("paper"), "Gilt": M("gold"), "Stone": M("granite")}, sockets=walls(), setting=["home", "town"]), \
        [L("Wood", w, .3), L("Paper", paper, .9), L("Gilt", gilt, .3, .8), L("Stone", stone, .85)]

@design(CH+"walls/wall_rammed_earth")
def wall_rammed_earth():
    rn = random.Random(31); E, Ed = "#b58a5a", "#8f6a43"
    earth = [bx("body", -1.6, 1.6, .25, 2.68, -.20, .20, E)]
    y = .25; i = 0
    for i, y in enumerate((.56, .86, 1.17, 1.46, 1.77, 2.07, 2.37)):
        for s in (1, -1):
            pts = [(-1.6+.4*k, y+(0 if k in (0, 8) or abs(-1.6+.4*k) > 1.45 else rn.uniform(-.022, .022)), s*.202, .019) for k in range(9)]
            earth.append(spl(f"lift{i}{s}", pts, Ed, mode="sub"))
    for i in range(70):
        s = 1 if i % 2 else -1
        earth.append(ball(f"pit{i}", R([rn.uniform(-1.35, 1.35), rn.uniform(.35, 2.55), s*.205]), R([rn.uniform(.035, .09), rn.uniform(.025, .05), .035]), ["#9a7048", "#a57c50"][i % 2], mode="sub"))
    for i, x in enumerate((-.9, 0, .9)):
        for s in (1, -1): earth.append(cyl(f"putlog{i}{s}", [x, 1.62, s*.2], .042, .07, "#6b4c30", axis="z", mode="sub"))
    earth.append(box("ends", [0, 1.5, 0], [3.0, 3.2, 1], E, mode="intersect"))
    stone = []
    for j, (y0, h, m, off) in enumerate(((0, .15, 11, 0), (.14, .14, 10, .07))):
        x = -1.5; ws = [rn.uniform(.7, 1.3) for _ in range(m)]; f = 3.0/sum(ws)
        for i, w in enumerate(ws):
            w *= f; end = i in (0, m-1)
            stone.append(box(f"s{j}{i}", R([x+w/2, y0+h/2, 0]), R([w+(.05 if end else -.008), h, .47+rn.uniform(-.02, .03)-j*.02]), [GRAN, "#9a968a", "#7f7c73"][rn.randrange(3)], round=.5)); x += w
    stone = [grp("stones", stone), bx("core", -1.5, 1.5, 0, .26, -.17, .17, GRAN_D), box("ends", [0, .3, 0], [3.0, .7, 1], GRAN, mode="intersect")]
    ST = ["#cdb06a", "#b99a55", "#d8bd78"]
    cap = [bx("bed", -1.5, 1.5, 2.66, 2.74, -.27, .27, "#8a6c40")]
    for s in (1, -1):
        cap.append(box(f"slope{s}", [0, 2.81, s*.15], [3.0, .14, .42], ST[0], rotate=[r4(28*s), 0, 0]))
        for row, (z, y, ln) in enumerate(((.27, 2.755, .20), (.15, 2.845, .22))):
            for i in range(22):
                x = -1.5+3.0*(i+.5+(.35 if row else 0))/22
                cap.append(box(f"tuft{s}{row}{i}", R([x, y+rn.uniform(-.015, .015), s*(z+rn.uniform(-.02, .03))]), R([3.0/22+.004, .065, ln]), ST[(i+row) % 3], round=.5, rotate=[r4(s*(31+rn.uniform(-4, 6))), r4(rn.uniform(-8, 8)), 0]))
    cap += [cyl("ridge", [0, 2.915, 0], .09, 3.0, ST[1], axis="x"), cyl("binder", [0, 2.915, 0], .102, .05, "#8a6c40", axis="x", repeat=None) if False else box("ties", [0, 2.955, 0], [.035, .09, .2], "#7b5b33", repeat=lin(8, 1, 1, .375, 0, 0)),
            box("ends", [0, 2.8, 0], [3.0, 1.0, 1.0], ST[0], mode="intersect")]
    about = ("Mass: a rammed earth wall on a foot of rounded field stones. Cut: wavy lift lines of the tamped layers, pebble pits and putlog holes. Added: a ragged straw thatch cap with a ridge roll. 3 m long, ends flat at x +-1.5.")
    return about, tags("wall", ["rammed earth wall", "mud wall", "thatched wall", "village wall", "clay wall"], "ground", {"Earth": M("soil"), "Stone": M("granite"), "Straw": M("straw")}, sockets=walls(), setting=["farm", "home"]), \
        [L("Earth", earth, .97), L("Stone", stone, .9), L("Straw", cap, .95)]

@design(CH+"posts/post_corner_chinese")
def post_corner_chinese():
    a = .425
    brick = []
    cores = [bx("shaft", -a+.02, a-.02, .42, 2.62, -a+.02, a-.02, MORTAR)]
    nc = 17; ch = (2.62-.42)/nc
    for i in range(nc):
        y0 = .42+ch*i; along = i % 2
        u = [(-a, -a+.283), (-a+.283, a-.283), (a-.283, a)] if along else [(-a, 0), (0, a)]
        for j, (p, q) in enumerate(u):
            c = ["#6d6f6e", "#747673", "#646766"][(i+j*2) % 3]
            if along: cores.append(bx(f"b{i}_{j}", p+.008, q-.008, y0+.008, y0+ch-.008, -a, a, c, .03))
            else: cores.append(bx(f"b{i}_{j}", -a, a, y0+.008, y0+ch-.008, p+.008, q-.008, c, .03))
    brick = [grp("shaft", cores), bx("c1", -.45, .45, 2.60, 2.68, -.45, .45, "#7b7d7a"), bx("c2", -.48, .48, 2.68, 2.75, -.48, .48, "#626564"), bx("c3", -.51, .51, 2.75, 2.83, -.51, .51, "#737572", .05)]
    stone = [bx("foot", -.49, .49, 0, .34, -.49, .49, GRAN, .08), bx("lip", -.455, .455, .34, .43, -.455, .455, "#96948b", .2),
             bx("panel", -.34, .34, .07, .27, .475, .6, GRAN_D, .05, mode="sub", mirror="z"), bx("panel_x", .475, .6, .07, .27, -.34, .34, GRAN_D, .05, mode="sub", mirror="x")]
    # tiled pyramid cap
    E, hd, top = 2.85, .57, 3.0
    cap = [bx("eave", -hd+.02, hd-.02, 2.82, 2.87, -hd+.02, hd-.02, TILE_D), box("pyr", [0, (2.86+top+.01)/2, 0], [2*hd-.06, top+.01-2.86, 2*hd-.06], TILE_D, cone=.78)]
    for f in range(4):
        side = []
        for i, x in enumerate((-.36, -.18, 0, .18, .36)):
            zt = max(abs(x), .12); yt = 2.89+(hd-zt)/(hd-.12)*.13
            side += [rod(f"r{i}", (x, yt, zt), (x, 2.885, hd-.01), .046, TILE, .05), eave_disc(f"d{i}", [x, 2.875, hd], .062)]
        side += [drip_tile(f"dr{i}", [x, 2.845, hd-.02], .11, .09) for i, x in enumerate((-.45, -.27, -.09, .09, .27, .45))]
        side += [rod("hip", (.10, 3.02, .10), (hd-.03, 2.90, hd-.03), .052, TILE_L, .1), ball("hip_end", [hd-.02, 2.92, hd-.02], [.11, .11, .11], TILE_L)]
        cap.append(grp(f"side{f}", side, rotate=[0, 90*f, 0]))
    cap += [bx("seat", -.15, .15, 2.96, 3.03, -.15, .15, TILE_L, .2), ball("finial", [0, 3.065, 0], [.17, .12, .17], TILE), ball("tip", [0, 3.115, 0], [.07, .08, .07], TILE_L)]
    about = ("Mass: a square brick pier .85 wide on a panelled stone foot, a three-step brick cornice and a tiled four-slope cap with hips, end discs and a knob. 3.15 m: a little higher than the walls, wide enough to hide the corner notch.")
    return about, tags("post", ["corner post", "brick pier", "gate pier", "chinese pillar", "wall pillar"], "ground", {"Brick": M("brick"), "Stone": M("granite"), "Tile": M("roof_tile")}, sockets={"post": {"joins": "wall", "at": [0, 0, 0]}}, setting=["town", "home"]), \
        [L("Brick", brick, .9), L("Stone", stone, .85), L("Tile", cap, .55)]

def column(h=3.4, r=.21, c=LAC, base_h=.34, gold=True):
    """A lacquered column of total height h on a stone drum base, centred on the axis: returns (stone, wood, gilt) shapes."""
    bh = base_h
    stone = [bx("plinth", -.33, .33, 0, .10, -.33, .33, GRAN, .08),
             lathe("drum", [0, .10+(bh-.10)/2, 0], [[.27, -(bh-.10)/2], [.305, -(bh-.10)*.36], [.325, -(bh-.10)*.05], [.315, (bh-.10)*.2], [.28, (bh-.10)*.4], [.245, (bh-.10)/2]], MARBLE),
             cyl("bead", [0, .13, 0], .30, .035, MARBLE_D, round=.5),
             ball("stud", [0, .25, 0], [.05, .05, .05], MARBLE, repeat=rad(18, .31))]
    ht = h-bh
    wood = [lathe("shaft", [0, bh+ht/2, 0], [[r*1.0, -ht/2], [r*1.015, -ht*.25], [r*.99, 0], [r*.95, ht*.25], [r*.89, ht/2]], c),
            cyl("foot_ring", [0, bh+.03, 0], r+.014, .06, LAC_D, round=.3)]
    gilt = []
    if gold:
        ry = r*.91
        gilt = [cyl("band", [0, h-.36, 0], ry+.012, .17, GOLD, round=.04), cyl("lo", [0, h-.455, 0], ry+.028, .035, GOLD, round=.4), cyl("hi", [0, h-.265, 0], ry+.026, .035, GOLD, round=.4),
                grp("lozenges", [box("l", [0, 0, 0], [.07, .07, .03], "#dcb658", rotate=[0, 0, 45])], at=[0, h-.36, 0], repeat=rad(10, ry+.012)),
                cyl("top_ring", [0, h-.06, 0], r*.89+.018, .045, GOLD, round=.4)]
    return stone, wood, gilt

@design(CH+"orders/column_red")
def column_red():
    stone, wood, gilt = column()
    about = ("Mass: a 3.4 m lacquered timber column, tapering a little, on a white marble drum with a bead ring and boss studs over a square granite plinth. Added: a gilt band with lozenges and rings below the flat top. Centred on the axis.")
    return about, tags("column", ["red column", "red pillar", "chinese column", "temple column", "lacquered post"], "ground", {"Stone": M("granite"), "Wood": M("lumber", finish=["lacquered"]), "Gilt": M("gold")}, setting=["temple", "town"]), \
        [L("Stone", stone, .6), L("Wood", wood, .25), L("Gilt", gilt, .3, .8)]

@design(CH+"orders/base_lotus")
def base_lotus():
    C, D, Lt = MARBLE, "#b3afa5", "#dedbd3"
    prof = [[.31, 0], [.345, .015], [.345, .085], [.31, .10], [.30, .17], [.235, .215], [.25, .245], [.31, .30], [.34, .37], [.325, .44], [.27, .50], [.262, .545], [.30, .555], [.305, .62], [.295, .63]]
    body = [lathe("body", [0, .315, 0], [[r_, y-.315] for r_, y in prof], C)]
    def petal(n, w, h, tip):
        # front faces +z: a broad U-shaped leaf packed against its neighbours, a groove round a swelling heart, lobes at the fixed end
        u = -tip
        def heart(nm, g, z, d, col, **k):
            return grp(nm, [ball("l", [-w*.13*g, u*h*.12, 0], [w*.40*g, h*.44*g, d], col), ball("r", [w*.13*g, u*h*.12, 0], [w*.40*g, h*.44*g, d], col, blend=.008),
                            ball("v", [0, -u*h*.08, 0], [w*.40*g, h*.56*g, d], col, blend=.022)], at=[0, 0, z], **k)
        return [box("leaf", [0, 0, 0], [w, h, .07], C, round=.92), heart("groove", 1.38, .040, .05, D, mode="sub"), heart("heart", 1.0, .022, .056, Lt)]
    body.append(grp("upper", [grp("p", petal("u", .146, .215, -1), rotate=[4, 0, 0])], at=[0, .375, 0], repeat=rad(14, .322)))
    body.append(grp("upper_between", [ball("tip", [0, 0, 0], [.055, .10, .05], D)], at=[0, .45, 0], rotate=[0, r4(180/14), 0], repeat=rad(14, .31)))
    body.append(grp("lower", [grp("p", petal("l", .118, .14, 1), rotate=[-36, 0, 0])], at=[0, .15, 0], repeat=rad(16, .295)))
    body.append(ball("bead", [0, .522, 0], [.042, .042, .042], Lt, repeat=rad(40, .268)))
    body += [cyl("bead_top", [0, .552, 0], .292, .022, C, round=.5), cyl("foot_nick", [0, 0, 0], .03, .03, D, mode="sub", repeat=rad(24, .342)), floor(C, 2)]
    about = ("Mass: a turned marble drum: foot ring, waist, swelling belly and flat seat. Carved: a lower ring of 16 down-turned lotus petals and an upper ring of 14 large petals, each a raised rim round a sunk field and swelling heart, a bead band under the seat.")
    return about, tags("column_base", ["lotus base", "lotus pedestal", "pillar base", "stone drum base", "lotus stand"], "ground", {"Marble": M("marble", finish=["carved"])}, setting=["temple"]), [L("Marble", body, .45)]

@design(CH+"orders/base_square_carved")
def base_square_carved():
    C, D, Lt = MARBLE, "#a9a59b", "#e0ddd5"
    a = .27
    body = [bx("foot", -a-.015, a+.015, 0, .055, -a-.015, a+.015, C, .08), bx("block", -a, a, .045, .40, -a, a, C, .02),
            bx("ledge", -a-.01, a+.01, .39, .425, -a-.01, a+.01, C, .1), bx("torus", -.29, .29, .42, .50, -.29, .29, C, .9), bx("neck", -.215, .215, .495, .53, -.215, .215, C, .1),
            box("shaft", [0, .665, 0], [.36, .30, .36], C, round=.06)]
    for f in range(4):
        def sp(n, pts, r=.017, c=Lt): return spl(n, [(x, y, a-.014, r) for x, y in pts], c)
        k = [bx("panel", -.205, .205, .095, .35, a-.022, a+.1, D, .02, mode="sub"), box("shaft_line", [0, .665, .19], [.012, .24, .03], D, rotate=[0, 0, 8], mode="sub")] if False else []
        face = [sp("stem", [(0, .115), (0, .20), (0, .30), (0, .33)], .016)]
        for s in (1, -1):
            face += [sp(f"curl{s}", [(0, .155), (s*.06, .135), (s*.135, .145), (s*.17, .20), (s*.14, .255), (s*.085, .25), (s*.075, .205), (s*.11, .19), (s*.125, .21)], .017),
                     sp(f"upper{s}", [(0, .245), (s*.035, .30), (s*.10, .33), (s*.16, .315), (s*.165, .285), (s*.135, .283)], .016),
                     sp(f"leaf{s}", [(s*.11, .13), (s*.175, .12), (s*.185, .155)], .013)]
        face.append(ball("bud", [0, .235, a-.012], [.055, .075, .035], Lt))
        drape = grp("drape", [box("d", [0, 0, 0], [.17, .17, .022], Lt, rotate=[0, 0, 45]), box("clip", [0, -.1, 0], [.4, .2, .1], Lt, mode="intersect"),
                              box("in", [0, 0, .014], [.11, .11, .02], D, rotate=[0, 0, 45], mode="sub")], at=[0, .80, .182])
        hem = [spl(f"hem{s}", [(0, .665, .184, .012), (s*.075, .73, .184, .012), (s*.14, .76, .184, .012), (s*.178, .815, .184, .012)], Lt) for s in (1, -1)]
        body.append(grp(f"cut{f}", [bx("panel", -.215, .215, .09, .355, a-.026, a+.1, D, .03, mode="sub")], rotate=[0, 90*f, 0], mode="sub"))
        body.append(grp(f"face{f}", face+hem+[drape, ball("tassel", [0, .655, .185], [.04, .055, .03], Lt)], rotate=[0, 90*f, 0]))
    body.append(box("top_trim", [0, 0, 0], [1, 1.63, 1], C, mode="intersect"))
    about = ("Mass: a marble base in three stages: a square block, a thick rounded moulding and a plain square seat. Cut: a sunk panel on each face, carved with our own mirrored scrolls and a bud. Added: a scalloped cloth point and tassel hanging on each face of the upper block.")
    return about, tags("column_base", ["carved plinth", "square column base", "stone pedestal", "pillar base", "marble block"], "ground", {"Marble": M("marble", finish=["carved"])}, setting=["temple", "town"]), [L("Marble", body, .45)]

@design(CH+"roofs/tile_tong")
def tile_tong():
    r, t = .10, .022
    def half(n, z0, z1, rr, c): return grp(n, [cyl("o", [0, 0, (z0+z1)/2], rr, z1-z0, c, axis="z", round=.04), cyl("i", [0, 0, (z0+z1)/2], rr-t, z1-z0+.1, OCH_D, axis="z", mode="sub")])
    body = [half("main", -.075, .21, r, OCH), half("tail", -.21, -.07, r*.91, "#b87c24"),
            half("lip_f", .187, .212, r+.006, OCH_L), half("lip_m", -.078, -.058, r+.004, OCH_D),
            box("cut", [0, -.5, 0], [1, 1, 1], OCH_D, mode="sub"),
            spl("line", [(-.085, .06, -.02, .01), (0, .103, -.02, .01), (.085, .06, -.02, .01)], OCH_D, mode="sub")]
    about = ("Mass: a half-round glazed cover tile: a thick arched shell standing on its two edges, the back third stepped in to slide under the next tile, a rolled lip at the front.")
    return about, tags("tile", ["roof tile", "glazed tile", "barrel tile", "half round tile", "chinese tile"], "ground", {"Tile": M("roof_tile", finish=["glazed"])}, setting=["home"]), [L("Tile", [grp("tile", body)], .25)]

@design(CH+"roofs/tile_end_dragon")
def tile_end_dragon():
    C, F, Hi = OCH, "#8f5a1a", "#e0a542"
    cy = .2; zf = .024
    body = [cyl("disc", [0, cy, 0], .20, .06, C, axis="z", round=.06), cyl("field", [0, cy, .04], .162, .036, F, axis="z", mode="sub")]
    zf = .026
    body += [grp("rim_joints", [box("j", [0, 0, .03], [.004, .04, .012], F)], at=[0, cy, 0], repeat=rad(16, .182, "z"), mode="sub")]
    def sp(n, pts, c=Hi, blend=0): return spl(n, [(x, y+cy, z, max(.01, r*(.74 if n == "body" else 1))) for x, y, z, r in pts], c, blend)
    z = .028
    body += [sp("body", [(-.028, .062, z, .022), (.035, .040, z+.004, .025), (.092, .005, z+.004, .027), (.055, -.036, z+.004, .027), (-.020, -.028, z+.004, .026),
                         (-.085, -.054, z+.004, .025), (-.072, -.105, z, .022), (.000, -.120, z, .019), (.070, -.102, z, .015), (.112, -.065, z-.002, .011), (.135, -.030, z-.004, .01)])]
    # spine beads and belly nicks
    spine = [(.02, .070), (.066, .048), (.110, .022), (.120, -.012), (.03, -.004), (-.05, -.008), (-.11, -.04), (-.107, -.09)]
    body += [ball(f"spine{i}", [x, y+cy, z+.006], [.022, .022, .022], C) for i, (x, y) in enumerate(spine)]
    for i, (x, y, a) in enumerate(((.035, .040, 60), (.075, .022, 40), (.088, -.012, -50), (.02, -.033, 80), (-.05, -.040, 65), (-.082, -.078, 0), (-.035, -.113, 70), (.035, -.112, 100))):
        for j, (off, turn) in enumerate(((.007, 40), (-.007, -40))):
            an = math.radians(a)
            body.append(box(f"scale{i}_{j}", [r4(x-off*math.cos(an)), r4(y+cy-off*math.sin(an)), z+.026], [.0035, .018, .012], F, rotate=[0, 0, a+turn], mode="sub"))
    # head, facing out, at the top
    hx, hy = -.030, .082
    body += [ball("skull", [hx, hy+cy, .035], [.072, .066, .055], Hi), ball("snout", [hx, hy+cy-.028, .05], [.060, .036, .044], Hi, blend=.008),
             ball("brow", [hx+.021, hy+cy+.012, .058], [.033, .018, .022], C), ball("brow2", [hx-.021, hy+cy+.012, .058], [.033, .018, .022], C),
             ball("eye", [hx+.018, hy+cy-.001, .061], [.018, .018, .016], "#f0c568"), ball("eye2", [hx-.018, hy+cy-.001, .061], [.018, .018, .016], "#f0c568"),
             box("mouth", [hx, hy+cy-.033, .075], [.042, .007, .02], F, mode="sub")]
    for s in (1, -1):
        body += [sp(f"horn{s}", [(hx+s*.018, hy+.022, .035, .012), (hx+s*.040, hy+.050, .033, .01), (hx+s*.070, hy+.062, .028, .01)]),
                 sp(f"mane{s}a", [(hx+s*.030, hy+.006, .028, .014), (hx+s*.065, hy+.016, .028, .011), (hx+s*.090, hy+.040, .022, .01)]),
                 sp(f"mane{s}b", [(hx+s*.028, hy-.020, .028, .013), (hx+s*.064, hy-.022, .028, .011), (hx+s*.092, hy-.010, .022, .01)]),
                 sp(f"whisker{s}", [(hx+s*.020, hy-.035, .05, .01), (hx+s*.055, hy-.055, .032, .01), (hx+s*.090, hy-.045, .022, .01)])]
    body.append(sp("mane_top", [(hx, hy+.024, .032, .014), (hx+.004, hy+.052, .03, .011), (hx-.012, hy+.072, .022, .01)]))
    # legs with three claws
    for i, (p, q, e) in enumerate((((.06, .02), (.105, .055), (.085, .09)), ((-.02, -.028), (-.06, .012), (-.115, .016)), ((-.075, -.07), (-.035, -.075), (-.012, -.066)), ((.06, -.105), (.072, -.062), (.040, -.062)))):
        body.append(sp(f"leg{i}", [(p[0], p[1], .03, .015), (q[0], q[1], .034, .012), (e[0], e[1], .03, .011)]))
        dx, dy = e[0]-q[0], e[1]-q[1]; an = math.atan2(dy, dx)
        for j, da in enumerate((-.8, 0, .8)):
            body.append(sp(f"claw{i}{j}", [(e[0], e[1], .03, .01), (e[0]+.028*math.cos(an+da), e[1]+.028*math.sin(an+da), .026, .01)]))
    body.append(ball("pearl", [.112, cy+.030-.082, .032], [.001, .001, .001], Hi) if False else ball("pearl", [-.128, cy+.064, .03], [.038, .038, .038], "#f0c568"))
    for i, (x, y, s) in enumerate(((-.128, -.010, 1), (.125, .085, -1), (.11, -.11, -1))):
        pts = [(x+s*.030, y-.012), (x+s*.006, y-.022), (x-s*.016, y-.004), (x-s*.006, y+.016), (x+s*.011, y+.008)]
        body.append(sp(f"cloud{i}", [(u, v, .022, .01) for u, v in pts], C))
    body.append(floor(C, 1.0))
    about = ("Mass: a thick glazed disc with a raised jointed rim and sunk field, standing on its edge. Deep relief of our own: a coiling S-shaped dragon with scales and spine beads, a full face with horns, mane and whiskers, four three-clawed legs, a pearl and cloud curls. Modelled 2 times life size.")
    return about, tags("tile_end", ["dragon tile", "eave tile", "roof tile end", "dragon medallion", "chinese plaque"], "surface", {"Tile": M("roof_tile", finish=["glazed"])}, scale=2, setting=["temple"]), [L("Tile", body, .28)]


def main(args):
    nf = ROOT / "_scratch/sh23/numbers.json"; nf.parent.mkdir(parents=True, exist_ok=True); nums = json.loads(nf.read_text()) if nf.exists() else {}
    for t in args or list(TYPES):
        about, tg, layers = FUN[t]()
        d = TYPES[t]; cd = ROOT / d / "candidates"; cd.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (cd / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        (cd / f"{nums[t]}.json").write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, indent=1, default=float))
        print(t, nums[t], sum(count(x) for l in layers for x in l["shapes"]), end="; ")
        nf.write_text(json.dumps(nums))
if __name__ == "__main__":
    main(sys.argv[1:])
