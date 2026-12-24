"""Nature and sky. python tools/designs/ev_19.py [id ...] [cNN]. Also writes each type.json."""
import math, pathlib, random, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parents[1])]
from animal_kit import *
from ev_09 import rod, leaf, skin, turn
from ev_20 import pol, fl, lat, mktype

PI = math.pi
def thing(is_, aka, about, *layers, mount="ground", setting=("garden",), **k):
    lt = {l[0]: {"material": l[1], **({"finish": ["painted"]} if l[1] == "lumber" else {})} for l in layers}
    return about, tags(is_, list(aka), mount, lt, setting=list(setting), **k), [L(l[0], l[2], *l[3:]) for l in layers]

def snowman():
    w, coal, red = "#f7fbff", "#24242a", "#e02b33"
    snow = [ball("base", [0, .36, 0], [.80, .76, .80], w), ball("mid", [0, .86, 0], .56, w), ball("head", [0, 1.27, 0], .40, w), fl(w, .03, 3)]
    face = [ball(f"eye{s}", [s*.068, 1.32, .178], .05, coal) for s in (-1, 1)]
    face += [ball(f"mouth{i}", [x, y, z], .03, coal) for i, (x, y, z) in enumerate(((-.085, 1.215, .174), (-.045, 1.19, .186), (0, 1.182, .19), (.045, 1.19, .186), (.085, 1.215, .174)))]
    face += [ball(f"button{i}", [0, y, z], .07, coal) for i, (y, z) in enumerate(((.99, .248), (.87, .278), (.75, .26)))]
    nose = [lathe("carrot", [0, 0, 0], [[.042, -.12], [.03, 0], [.005, .12]], "#ff7a14")]
    nose = [grp("nose", nose, at=[0, 1.262, .30], rotate=[90, 0, 0])]
    scarf = [grp("wrap", [cyl("o", [0, 1.09, 0], .185, .09, red, round=.6), cyl("i", [0, 1.09, 0], .11, .2, red, mode="sub")]),
             grp("tail", [box("cloth", [0, -.16, 0], [.11, .34, .05], red, round=.25), box("stripe", [0, -.25, 0], [.114, .04, .054], "#ffd23c"),
                          *[box(f"fr{i}", [x, -.345, 0], [.024, .05, .03], red) for i, x in enumerate((-.036, 0, .036))]], at=[.11, 1.09, .215], rotate=[-16, 0, 9])]
    arms = []
    for s in (-1, 1):
        a, b = [s*.22, .90, 0], [s*.62, 1.12, 0]
        arms += [rod(f"arm{s}", a, b, .026, "#6b4a2a"), rod(f"f1{s}", [s*.52, 1.065, 0], [s*.60, 1.02, .03], .018, "#6b4a2a"), rod(f"f2{s}", [s*.55, 1.08, 0], [s*.57, 1.21, 0], .018, "#6b4a2a")]
    return thing("snowman", ["snow man", "frosty"], "Snowman of three snow balls with coal eyes, mouth and buttons, carrot nose, red scarf and stick arms.",
                 ("Snow", "snow", snow, .9), ("Coal", "coal", face, .5), ("Vegetable_nose", "vegetable", nose, .5), ("Cloth_scarf", "cloth", scarf, .9), ("Wood_arms", "wood", arms, .9))

def sun():
    y, ray, ink = "#ffd21c", "#ff9d14", "#5a3310"; cy = .50
    disc = [cyl("disc", [0, cy, 0], .30, .16, y, axis="z", round=.35)]
    rays = []
    for i in range(12):
        a = i*30+15; ln = .20 if i % 2 == 0 else .16
        rays.append(grp(f"ray{i}", [box("r", [0, .27+ln/2, 0], [.11, ln, .08], ray if i % 2 else "#ffb414", cone=.8, round=.1)], at=[0, cy, 0], rotate=[0, 0, a]))
    face = []
    for f in (1, -1):
        z = .08*f
        face += [ball(f"eye{f}{s}", [s*.095, cy+.065, z], [.058, .085, .04], ink) for s in (-1, 1)]
        face += [ball(f"glint{f}{s}", [s*.095+.01, cy+.085, z+.019*f], .022, "#ffffff") for s in (-1, 1)]
        face += [ball(f"cheek{f}{s}", [s*.175, cy-.045, z-.006*f], [.075, .055, .025], "#ff7a50") for s in (-1, 1)]
        pts = [(.13*math.sin(turn(a)), cy+.02-.13*math.cos(turn(a)), z) for a in (-55, -33, -11, 11, 33, 55)]
        face += [rod(f"smile{f}{i}", list(p), list(q), .016, ink, round=1) for i, (p, q) in enumerate(zip(pts, pts[1:]))]
    return thing("sun", ["sunshine", "the sun"], "Cheerful yellow painted sun with twelve orange rays and a smiling face on both sides.", ("Lumber", "lumber", [*rays, *disc, *face], .45), setting=("garden", "home"))

def moon():
    c, dk = "#f6efc4", "#d8cf9c"
    s = [cyl("disc", [0, .5, 0], .50, .20, c, axis="z", round=.45), cyl("bite", [.27, .60, 0], .42, .5, c, axis="z", mode="sub")]
    for i, (x, y, d) in enumerate(((-.33, .60, .12), (-.27, .32, .09), (-.06, .14, .11), (-.38, .43, .055), (.16, .10, .06), (-.20, .80, .07))):
        s += [ball(f"crater{i}{int(f>0)}", [x, y, .118*f], [d, d, .07], dk, mode="sub") for f in (1, -1)]
    s += [ball(f"tip{i}", [x, y, 0], [.048, .048, .11], c) for i, (x, y) in enumerate(((.095, .975), (.392, .215)))]
    s.append(fl(c, .025, 3))
    return thing("moon", ["crescent", "crescent moon", "half moon"], "Pale yellow crescent moon with shallow craters, standing on its lower horn.", ("Lumber", "lumber", s, .6), setting=("home", "garden"))

def puffs(w="#f8fbff"):
    return [ball(f"p{i}", [x, y, z], d, w, blend=.03) for i, (x, y, z, d) in enumerate(((0, .34, 0, .52), (-.27, .25, .02, .38), (.28, .27, -.02, .42), (-.47, .16, 0, .26), (.50, .16, .01, .27), (-.12, .20, .15, .32), (.14, .19, .16, .30), (-.14, .22, -.15, .32), (.16, .21, -.15, .30)))]

def cloud():
    w = "#f8fbff"
    return thing("cloud", ["clouds", "fluffy cloud"], "Puffy white cloud with a flat underside.", ("Cloth", "cloth", [*puffs(w), fl(w, .06, 3)], .95), setting=("garden", "home"))

def rainbow():
    cols = ("#e8262c", "#ff8c14", "#ffd91c", "#3cb648", "#2aa4e8", "#3c56c8", "#8a42c0"); R, w, y0 = 1.0, .075, .24
    arch = []
    for i, c in enumerate(cols):
        r = R-i*w; d = .15 if i % 2 == 0 else .12
        arch.append(grp(f"band{i}", [cyl("o", [0, y0, 0], r, d, c, axis="z"), cyl("i", [0, y0, 0], r-w-.002, d+.1, c, axis="z", mode="sub"), box("low", [0, y0-1, 0], [3, 2, 1], c, mode="sub")]))
    x = R-3.5*w
    cl = [grp(f"cloud{s}", [grp("p", puffs(), size=.72), fl("#f8fbff", .045, 3)], at=[s*(x+.02), 0, 0]) for s in (-1, 1)]
    return thing("rainbow", ["rain bow", "colours"], "Seven-colour arch standing between two small white clouds.", ("Lumber", "lumber", arch, .4), ("Cloth_clouds", "cloth", cl, .95), setting=("garden", "home"))

def mountain():
    rock, dk, lit, snow = "#7d7a78", "#605d60", "#96918a", "#f6f9ff"
    peaks = [(0, 0, 3.0, 6.6), (-2.2, .7, 1.9, 3.7), (2.3, -.4, 2.0, 4.4), (.9, 1.7, 1.5, 2.3)]
    def cone(n, x, z, r, h, c, g=0, cuts=()): return grp(n, [lat("c", [(r+g, 0), (r*.72+g, h*.24), (r*.45+g, h*.55), (r*.22+g, h*.80), (.10+g, h+g)], c), *cuts], at=[x, 0, z])
    def facets(g, c):
        random.seed(4); out = []
        for k, (x, z, r, h) in enumerate(peaks[:3]):
            slope = math.degrees(math.atan2(r*.9, h))
            for i in range(7):
                a = i*51+k*23+random.uniform(-10, 10); y = h*random.uniform(.12, .42); rr = r*(1-.85*y/h)
                out.append(grp(f"cut{k}_{i}", [box("b", [1+rr*.90+g, 0, 0], [2, h*random.uniform(.25, .4), 3], c, rotate=[0, 0, slope+random.uniform(-5, 5)])], at=[0, y, 0], rotate=[0, a, 0], mode="sub") )
        return out
    body = [cone(f"peak{i}", *p, rock if i % 2 == 0 else lit, cuts=[q for q in facets(0, rock if i % 2 == 0 else lit) if q["name"].startswith(f"cut{i}_")]) for i, p in enumerate(peaks)]
    body += [ball(f"boulder{i}", [x, .2, z], [d, d*.7, d*.9], dk if i % 2 else lit) for i, (x, z, d) in enumerate(((-2.9, 1.8, 1.0), (-.6, 2.1, 1.0), (2.6, .9, 1.2), (3.3, -.6, 1.0), (-3.0, -.2, 1.0), (.3, -2.2, 1.3), (-3.7, .65, 1.0)))]
    random.seed(6)
    for i in range(16):
        x, z, r, h = peaks[i % 3]; y = h*random.uniform(.08, .5); a = i*137.5
        rr = next(p+(q-p)*(y/h-u)/(v-u) for (p, u), (q, v) in zip(((r, 0), (r*.72, .24), (r*.45, .55)), ((r*.72, .24), (r*.45, .55), (r*.22, .80))) if u <= y/h <= v)
        px, _, pz = pol(rr*.82, a, 0); d = random.uniform(.5, .8)
        body.append(box(f"crag{i}", [x+px, y, z+pz], [d, d*1.1, d*.9], dk if i % 3 == 0 else rock, rotate=[random.uniform(-25, 25), a, random.uniform(20, 50)], round=.15))
    body.append(fl(dk, 0, 20))
    x, z, r, h = peaks[0]
    ragged = [box("top", [0, h, 0], [3, h*.56, 3], snow)]+[ball(f"tongue{i}", [.85*math.cos(turn(i*40)), h*.72-(.35 if i % 2 else .0), .85*math.sin(turn(i*40))], [.75, 1.4 if i % 2 else 1.0, .75], snow) for i in range(9)]
    cap = [grp("cap", [grp("shell", [cone("s", x, z, r, h, snow, .07)]), grp("where", ragged, mode="intersect")])]
    return thing("mountain", ["hill", "peak", "rock mountain"], "Scenery mountain with faceted rocky flanks, side peaks, boulders and a ragged snow cap.", ("Stone", "stone", body, .95), ("Snow", "snow", cap, .8), setting=("mountain",))

def volcano():
    rock, dk, lava, hot = "#6e5448", "#4c3830", "#2a1210", "#c8380c"; H = 4.6
    prof = [(3.9, 0), (2.9, .9), (2.05, 2.0), (1.45, 3.2), (1.15, H)]
    crater = lambda c, g=0: lat("crater", [(.30-g, H-1.0), (.95-g, H+.1)], c, mode="sub")
    body = [lat("cone", prof, rock), crater("#3a1c14")]
    random.seed(8)
    for i in range(16):
        a = i*22.5+random.uniform(-6, 6); y = random.uniform(.5, 3.0); rr = next(r0+(r1-r0)*(y-y0)/(y1-y0) for (r0, y0), (r1, y1) in zip(prof, prof[1:]) if y0 <= y <= y1)
        body.append(ball(f"knob{i}", pol(rr-.18, a, y), [random.uniform(.55, .95) for _ in range(3)], dk if i % 2 else rock))
    body += [ball(f"rim{i}", pol(1.08, i*36, H-.02+(.1 if i % 3 == 0 else -.05)), .42, dk) for i in range(10)]
    body += [crater("#3a1c14"), fl(dk, 0, 20)]
    streak = []
    for k, (a0, low) in enumerate(((10, .1), (75, 1.7), (140, .6), (215, .1), (290, 1.3))):
        pts = []
        for j in range(7):
            y = H+.05-(H+.05-low)*j/6
            rr = 1.15 if y >= H else next(r0+(r1-r0)*(y-y0)/(y1-y0) for (r0, y0), (r1, y1) in zip(prof, prof[1:]) if y0 <= y <= y1)
            pts.append((*[pol(rr+.02, a0+(9 if j % 2 else -5), y)][0], .17+.05*(j/6)+(.08 if j == 6 else 0)))
        pts.insert(0, (*pol(.78, a0, H-.35), .16))
        streak.append(spl(f"flow{k}", pts, lava if k % 2 else hot))
    streak.append(lat("pool", [(.34, H-1.03), (.52, H-.72)], hot))
    socket = {"flame": {"for": "fire", "at": [0, H-.72, 0], "size": .9}, "smoke": {"for": "smoke", "at": [0, H, 0], "size": 1.6}}
    return thing("volcano", ["lava mountain", "eruption"], "Scenery volcano with an open crater and solid cooled lava streaks; fire and smoke come from the sockets.",
                 ("Scoria", "scoria", body, .95), ("Basalt_lava", "basalt", streak, .5), setting=("mountain",), sockets=socket)

def oak_tree():
    bark, g1, g2, g3 = "#7a5232", "#3f8f30", "#54a83a", "#347a2a"
    wood = [lat("trunk", [(.55, 0), (.36, .25), (.29, .8), (.28, 1.7), (.34, 2.3)], bark)]
    wood += [rod(f"root{i}", pol(.2, i*72+20, .28), pol(.75, i*72+20, .06), .13, bark, round=1) for i in range(5)]
    wood += [rod(f"limb{i}", [0, y, 0], pol(r, a, y1), .13, bark, round=1) for i, (a, y, r, y1) in enumerate(((10, 1.7, 1.15, 2.85), (140, 1.9, 1.05, 2.95), (255, 1.6, 1.1, 2.7), (0, 2.2, 0, 3.4)))]
    leaves = [ball("heart", [0, 3.45, 0], [2.6, 2.1, 2.6], g1)]
    for i, (r, a, y, d) in enumerate(((1.15, 0, 3.0, 1.6), (1.15, 60, 3.35, 1.5), (1.15, 120, 2.95, 1.55), (1.15, 180, 3.3, 1.6), (1.15, 240, 2.95, 1.5), (1.15, 300, 3.3, 1.55),
                                      (.8, 30, 4.05, 1.4), (.8, 150, 4.1, 1.45), (.8, 270, 4.0, 1.4), (0, 0, 4.45, 1.5))):
        leaves.append(ball(f"c{i}", pol(r, a, y), d, (g2, g1, g3)[i % 3]))
    random.seed(2)
    for i in range(40):
        u = 1-2*(i+.5)/40; a = i*137.5; q = math.sqrt(1-u*u)
        leaves.append(ball(f"tuft{i}", pol(1.55*q, a, 3.55+1.3*u), random.uniform(.6, .8), (g2, g1, g3)[i % 3]))
    return thing("tree", ["oak", "oak tree"], "Leafy oak with a stout trunk, roots and a big round bumpy crown.", ("Wood", "wood", wood, .95), ("Leaf", "leaf", leaves, .85), setting=("forest", "garden"))

def palm_parts():
    bark, dk, g1, g2 = "#a57a48", "#7c5830", "#3f9a34", "#5cb83e"
    xs = lambda t: .9*t*t
    wood = []
    for i in range(12):
        t = i/12; a = [xs(t), 4.2*t, 0]; b = [xs(t+1/12), 4.2*(t+1/12), 0]; r = .24-.09*t
        h = math.hypot(b[0]-a[0], b[1]-a[1]); ang = -math.degrees(math.atan2(b[0]-a[0], b[1]-a[1]))
        wood.append(grp(f"seg{i}", [lathe("s", [0, h/2, 0], [[r*.82, -h/2-.02], [r*1.12, h/2+.02]], bark if i % 2 else "#b48854")], at=a, rotate=[0, 0, ang]))
    wood.append(ball("foot", [0, .08, 0], [.66, .3, .66], dk))
    top = [.9, 4.22, 0]; fr = [ball("bud", top, .34, g1)]
    for i in range(8):
        a = i*45+10; kids = []; p = (0, 0)
        for j, pitch in enumerate((-32, -6, 20, 46)):
            ln = .5; w = (.46, .52, .42, .24)[j]; c, s = math.cos(turn(pitch)), math.sin(turn(pitch))
            mid = [0, p[0]-s*ln/2, p[1]+c*ln/2]
            kids.append(grp(f"b{j}", [ball("blade", [0, 0, 0], [w, .13, ln*1.5], g1 if i % 2 else g2), box("rib", [0, .035, 0], [.045, .04, ln*1.1], "#9ccc52", round=.5),
                                      *[box(f"n{f}{m}", [f*w*.5, 0, z], [w*.5, .3, .05], g1, mode="sub", rotate=[0, f*35, 0]) for f in (-1, 1) for m, z in enumerate((-.12, .12))]], at=mid, rotate=[pitch, 0, 0]))
            p = (p[0]-s*ln, p[1]+c*ln)
        fr.append(grp(f"frond{i}", kids, at=top, rotate=[-8 if i % 2 else 4, a, 0]))
    nuts = [ball(f"nut{i}", [.9+.19*math.cos(turn(a)), 3.98, .19*math.sin(turn(a))], .30, "#7a4a22") for i, a in enumerate((40, 160, 280))]
    return wood, fr, nuts

def palm_tree():
    wood, fr, nuts = palm_parts()
    return thing("palm_tree", ["palm", "coconut tree", "tree"], "Curved palm trunk with drooping notched fronds and three coconuts.", ("Wood", "wood", wood, .95), ("Leaf", "leaf", fr, .7), ("Fruit", "fruit", nuts, .7), setting=("desert", "harbour"))

def rock():
    c, dk, lit = "#8f8c88", "#6f6c6c", "#a5a19a"
    s = [box("a", [0, .40, 0], [.95, .75, .85], c, round=.16, rotate=[8, 20, 6]), box("b", [-.30, .30, .16], [.62, .58, .62], lit, round=.13, blend=.07, rotate=[-14, 52, 12]),
         box("d", [.34, .30, -.12], [.60, .62, .66], dk, round=.13, blend=.07, rotate=[12, -28, -16]), box("top", [.04, .72, -.04], [.60, .36, .52], c, round=.12, blend=.09, rotate=[-9, 38, 11]),
         box("crack", [.12, .80, .30], [.03, .5, .3], "#55525a", mode="sub", rotate=[20, 10, 28]), fl(dk, .02, 4)]
    return thing("rock", ["boulder", "stone", "big rock"], "One big rounded grey boulder with flat worn faces and a crack.", ("Stone", "granite", s, .95), setting=("mountain", "forest"))

def diamond():
    c, lit = "#aee6ff", "#d6f4ff"; R = .10; yg = .125
    def oct8(n, y, h, cone, c, c2, **k):
        return grp(n, [box("a", [0, 0, 0], [2*R, h, 2*R], c, cone=cone), box("b", [0, 0, 0], [2*R, h, 2*R], c2, cone=cone, rotate=[0, 45, 0], mode="intersect")], at=[0, y, 0], **k)
    s = [oct8("pavilion", yg/2, yg, .88, c, "#48aeea", rotate=[180, 0, 0]), oct8("girdle", yg+.004, .009, 0, lit, c), oct8("crown", yg+.031, .046, .45, lit, "#7accf6")]
    return thing("diamond", ["gem", "jewel", "crystal"], "Big light blue cut diamond with eight-sided facets, standing on a small flat tip.", ("Diamond", "diamond", s, .05), mount="ground", setting=("palace", "shop"), scale=15)

def cactus():
    g, dk, pink = "#3f9a48", "#2c7436", "#ff5ca0"
    def col(n, x, y0, y1, r):
        kids = [cyl("c", [0, (y0+y1-r)/2, 0], r, y1-y0-r, g), ball("cap", [0, y1-r, 0], 2*r, g)]
        kids += [rod(f"rib{i}", pol(r*.93, i*36, y0+.02), pol(r*.93, i*36, y1-r), r*.17, "#57b45a", round=1) for i in range(10)]
        kids += [ball(f"sp{i}_{j}", pol(r*1.12, i*36, y0+.12+j*.22+(i % 2)*.11), .03, "#f4eeb8") for i in range(0, 10, 2) for j in range(int((y1-y0-r-.1)/.22))]
        return grp(n, kids, at=[x, 0, 0])
    s = [col("trunk", 0, 0, 2.1, .24),
         rod("elbowL", [-.18, .90, 0], [-.56, .90, 0], .15, g, round=.8), ball("kL", [-.56, .90, 0], .30, g), col("armL", -.56, .90, 1.62, .15),
         rod("elbowR", [.18, 1.20, 0], [.54, 1.20, 0], .14, g, round=.8), ball("kR", [.54, 1.20, 0], .28, g), col("armR", .54, 1.20, 1.80, .14)]
    fw = [ball(f"petal{i}", pol(.10, i*45, 2.12), [.17, .07, .09], pink, rotate=[0, i*45, 0]) for i in range(8)]+[ball(f"inner{i}", pol(.05, i*60+20, 2.15), [.10, .08, .06], "#ff8cc0", rotate=[0, i*60+20, 0]) for i in range(6)]+[ball("eye", [0, 2.16, 0], .10, "#ffd92a")]
    return thing("cactus", ["saguaro", "cacti"], "Tall ribbed saguaro cactus with two raised arms and a pink flower on top.", ("Plant", "plant", s, .7), ("Flower", "flower", fw, .5), setting=("desert",))

def rose():
    red, mid, dk, g = "#d81830", "#b80c24", "#8c0618", "#2f7a2c"; y = .052
    head = [ball("heart", [0, .004, 0], [.058, .06, .058], dk)]
    for ring_, (m, r, d, tilt, c) in enumerate(((5, .032, .062, 34, red), (4, .020, .052, 16, mid), (3, .010, .040, 4, "#e42440"))):
        for i in range(m):
            a = i*360/m+ring_*37
            cup = [ball("o", [0, 0, 0], [.017, d, d*1.1], c)]
            head.append(grp(f"pet{ring_}_{i}", [grp("p", cup, at=[r-.004, .006+ring_*.006, 0], rotate=[0, 0, -tilt])], rotate=[0, a, 0]))
    head.append(ball("bud", [0, .03, 0], [.022, .028, .022], mid))
    bloom = [grp("bloom", head, at=[.135, y, 0], rotate=[0, 0, -62])]
    stem = [rod("stem", [-.20, .008, 0], [.02, .012, 0], .0065, g), rod("neck", [.02, .012, 0], [.108, .040, 0], .0065, g)]
    stem += [rod(f"thorn{i}", [x, .011, 0], [x-.012, .013, z], .0035, "#6a8a2a") for i, (x, z) in enumerate(((-.12, .016), (-.06, -.016), (.0, .016)))]
    sep = [grp(f"sep{i}", [ball("b", [0, .028, 0], [.014, .06, .009], g)], at=[.108, .040, 0], rotate=[i*72, 0, -62-38]) for i in range(5)]
    lv = [leaf((-.085, .008, .034), .07, .042, 25, 0, c="#3c8f32", t=.008), leaf((-.015, .010, -.034), .065, .038, 160, 0, c="#3c8f32", t=.008)]
    lst = [rod("l1", [-.105, .009, 0], [-.085, .008, .036], .0042, g), rod("l2", [-.005, .010, 0], [-.016, .010, -.034], .0042, g)]
    return thing("rose", ["red rose", "flower"], "Single red rose lying down, layered petals, thorny green stem and two leaves.", ("Flower", "flower", bloom, .55), ("Plant_stem", "plant", [*stem, *sep, *lst], .7), ("Leaf", "leaf", lv, .6))

def island():
    sand, wet = "#f2d48a", "#d9b266"
    s = [lat("base", [(2.05, 0), (1.98, .12), (1.6, .26), (1.0, .42), (.45, .50), (0, .52)], sand)]
    s += [ball(f"spit{i}", [x, .02, z], [d, .32, d*.8], sand) for i, (x, z, d) in enumerate(((1.6, .9, 1.3), (-1.5, -1.0, 1.4), (-1.6, .9, 1.0)))]
    s.append(fl(wet, .001, 12))
    wood, fr, nuts = palm_parts(); k = .72
    place = lambda kids: [grp("palm", [grp("p", kids, size=k)], at=[-.35, .42, -.1])]
    extra = [ball("shell", [.9, .34, .7], [.24, .12, .2], "#ff9a8a"), ball("pebble", [-.9, .34, .8], [.3, .2, .26], "#b8b0a4"),
             grp("star", [ball(f"a{i}", pol(.11, i*72, 0), [.24, .07, .08], "#ff6a3c", rotate=[0, i*72, 0]) for i in range(5)], at=[.25, .42, 1.15], rotate=[18, 0, 0])]
    return thing("island", ["desert island", "tropical island"], "Small sand island with a palm tree, a starfish, a shell and a pebble.",
                 ("Sand", "sand", s, .95), ("Wood", "wood", place(wood), .95), ("Leaf", "leaf", place(fr), .7), ("Fruit", "fruit", place(nuts), .7), ("Shell", "shell", [extra[0], extra[2]], .5), ("Stone", "stone", [extra[1]], .9), setting=("harbour",))

# id: largest dimension in metres
DIMS = dict(snowman=1.46, sun=.98, moon=.97, cloud=1.27, rainbow=2.4, mountain=8.0, volcano=7.9, oak_tree=5.2, palm_tree=5.0, rock=1.45, diamond=.2, cactus=2.2, rose=.39, island=4.6)
TYPES = {n: globals()[n] for n in DIMS}
if __name__ == "__main__":
    names = [n for n in sys.argv[1:] if n in TYPES] or list(TYPES)
    for n in names: mktype("everyday/props/nature", "props/nature", "everyday", "15 Nature and sky", n, TYPES[n](), DIMS[n])
    write(TYPES, names, pack="everyday/props/nature")
