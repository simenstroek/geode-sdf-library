"""ev2 repair batch r1: second round for ten weak pieces. Usage: python tools/designs/ev2_r1.py [id ...]   (writes candidates/c02.json)"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import box, cyl, ball, lathe, grp, lin, rad, ring, L
import ev2_b05 as b5, ev2_b06 as b6, ev2_b07 as b7

FUN = {}
def design(p):
    def f(fn): FUN[p.split("/")[-1]] = (p, fn); return fn
    return f
def R(v): return [round(float(x), 5) for x in v]
def spl(n, pts, c, blend=0, **k): return {"name": n, "points": [R(p) for p in pts], "color": c, "blend": blend, "curvature": 1, **k}
def rod(n, a, b, r, c, **k): return {"name": n, "brush": "cylinder", "from": R(a), "to": R(b), "radius": round(r, 5), "color": c, "blend": 0, "round": k.pop("round", 0), **k}

# ================================================================ piggy bank
@design("everyday/props/toys/piggy_bank")
def piggy_bank():
    P, PD, DK = "#ffb6c8", "#e87f98", "#3a1f27"
    s = [ball("body", [0, .78, -.05], [1.46, 1.34, 1.66], P), ball("brow", [0, .90, .38], [1.02, .95, .9], P, blend=.12),
         cyl("snout", [0, .72, .80], .29, .34, P, axis="z", round=.4, blend=.05)]
    s.append(grp("legs", [lathe("leg", [.40, .19, 0], [[0, -.19], [.14, -.188], [.175, -.15], [.19, 0], [.19, .12], [.10, .24]], P, blend=.08)], at=[0, 0, .39], mirror="x", blend=.08))
    s.append(grp("legs_hind", [lathe("leg", [.42, .19, 0], [[0, -.19], [.14, -.188], [.175, -.15], [.19, 0], [.19, .12], [.10, .24]], P, blend=.08)], at=[0, 0, -.50], mirror="x", blend=.08))
    ear = [ball("a", [-.12, 0, 0], [.64, .66, .24], P), ball("b", [.12, 0, 0], [.64, .66, .24], P, mode="intersect"),
           ball("hollow", [0, -.02, .13], [.22, .36, .10], PD, mode="sub")]
    s.append(grp("ears", [grp("ear", ear, at=[.39, 1.34, .38], rotate=[10, 6, -30])], mirror="x", blend=.035))
    s += [ball("nostril", [.105, .73, .975], [.09, .15, .13], PD, mode="sub"), ball("nostril2", [-.105, .73, .975], [.09, .15, .13], PD, mode="sub"),
          grp("eyes", [ball("eye", [.27, 1.03, .775], [.11, .13, .09], DK)], mirror="x"),
          spl("smile", [(-.15, .40, .76, .018), (0, .36, .785, .022), (.15, .40, .76, .018)], PD, mode="sub"),
          spl("tail", [(0, .87, -.84, .06), (.10, .97, -.98, .048), (0, 1.07, -1.0, .042), (-.07, .97, -.99, .036), (.04, .92, -1.04, .025)], P),
          box("slot", [0, 1.45, -.12], [.10, .28, .50], DK, mode="sub", round=.1)]
    about = "Glazed pale pink pottery pig with a coin slot in its back, two small triangular ears, round snout, four short feet and a curled tail."
    tg = b7.tags("piggy_bank", ["money box", "pig bank", "coin bank"], "surface", {"Ceramic": {"material": "ceramic", "finish": ["glazed"], "hollow": True}}, ["home"],
                 sockets={"head": {"takes": "head", "at": [0, .127, .035], "size": .115}})
    return about, tg, b7.scaled([L("Ceramic", s, .15)], .1)

# ================================================================ marbles
@design("everyday/props/toys/marbles")
def marbles():
    C, CL, CD, ROPE = "#cfb285", "#c7a877", "#8d7450", "#94713f"
    bag = [lathe("sack", [0, 0, 0], [[0, 0], [.52, .004], [.65, .05], [.70, .18], [.69, .48], [.64, .70], [.50, .90], [.35, 1.03], [.29, 1.10], [.29, 1.18], [0, 1.181]], C)]
    for i in range(11):   # long soft gathers running down from the cord
        a = math.tau*(i+.5)/11; long = .50+.12*((i*4) % 3)/2
        bag.append(grp(f"gather{i}", [ball("fold", [0, -long*.45, .15], [.11, long, .14], C, rotate=[-31, 0, 0])], at=[.29*math.sin(a), 1.10, .29*math.cos(a)], rotate=[0, math.degrees(a), 0], blend=.09))
    bag.append(grp("mouth", [lathe("frill", [0, 0, 0], [[0, 1.08], [.29, 1.10], [.36, 1.22], [.55, 1.43], [.54, 1.47], [0, 1.471]], CL),
                             lathe("inside", [0, 0, 0], [[0, 1.19], [.30, 1.24], [.49, 1.47], [.53, 1.56], [0, 1.561]], CD, mode="sub"),
                             grp("scallops", [ball("s", [0, 0, 0], [.17, .20, .17], CL)], at=[0, 1.50, 0], repeat=rad(9, .54), mode="sub", blend=.03)], blend=.03))
    for i in range(9):
        a = math.tau*(i+.5)/9
        bag.append(grp(f"pleat{i}", [ball("p", [0, .14, .085], [.075, .38, .075], CL, rotate=[36, 0, 0])], at=[.30*math.sin(a), 1.12, .30*math.cos(a)], rotate=[0, math.degrees(a), 0], blend=.05))
    rope = [ring("band", 1.07, 1.155, .365, .27, ROPE, round=.45)]
    for sx, z in ((1, .14), (-1, .02)):
        rope.append(spl(f"cord{sx}", [(sx*.33, 1.11, z, .034), (sx*.60, .96, z+.08, .034), (sx*.76, .60, z+.12, .034)], ROPE))
        rope.append(ball(f"knot{sx}", [sx*.765, .57, z+.12], [.14, .15, .14], ROPE))
        rope.append(cyl(f"fray{sx}", [sx*.775, .47, z+.12], .055, .12, ROPE, cone=-.35))
    cols = ["#d0392b", "#2f6fc0", "#3f9a5a", "#e8ae26", "#8450b0", "#2ea7ad", "#e06f28"]
    g = []
    def marble(n, p, d, i):
        g.append(ball(n, p, d, cols[i % 7])); g.append(ball(n+"_eye", [p[0]+d*.08, p[1]+d*.34, p[2]+d*.30], d*.24, "#f4f1e6"))
    for i in range(7):
        a = math.tau*i/7+.2; marble(f"rim{i}", [.25*math.sin(a), 1.36+.02*(i % 2), .25*math.cos(a)], .26, i)
    marble("mid", [0, 1.36, 0], .27, 6)
    for i in range(4):
        a = math.tau*i/4+.9; marble(f"top{i}", [.14*math.sin(a), 1.52+.02*(i % 2), .14*math.cos(a)], .26, i+3)
    marble("peak", [.01, 1.67, 0], .24, 1)
    for i, (x, z, d) in enumerate([(.58, .55, .31), (.86, .42, .28), (.80, .70, .24), (.93, .14, .25)]):
        marble(f"loose{i}", [x, d/2, z], d, i)
    for i, (x, z) in enumerate([(.58, .55), (.93, .14)]):
        bag.append(ball(f"foot{i}", [x*.78, .05, z*.78], [.3, .1, .3], C, blend=.04))
    about = "Open burlap drawstring pouch with soft gathers, heaped with bright glass marbles, several more rolled out beside it."
    tg = b7.tags("marbles", ["bag of marbles", "glass marbles", "marble pouch"], "surface", {"Cloth": "linen", "Rope": "rope", "Glass": "glass"}, ["home"])
    return about, tg, b7.scaled([L("Cloth", bag, .95), L("Rope", rope, .9), L("Glass", g, .08, .1)], .09)

# ================================================================ toy car
@design("everyday/props/toys/toy_car")
def toy_car():
    RED, RD, GL, K, CH, LAMP = "#e8302a", "#a81c16", "#2b3a4c", "#1d1e21", "#d5dae0", "#e6f2fa"
    _, tg, old = b7.toy_car()
    wheels = [l for l in old if "wheel" in l["name"]]
    WX, WZ, WY, WR = .235, .365, .112, .112
    def cabin(e, c):
        return grp("cabin", [ball("dome", [0, .235, -.085], [.50+2*e, .45+2*e, .99+2*e], c), box("base", [0, .46, -.085], [.8, .50, 1.3], c, mode="intersect")])
    shell = [box("lower", [0, .178, 0], [.50, .17, 1.18], RED, round=.6),
             ball("bonnet", [0, .212, .29], [.49, .17, .62], RED, blend=.03),
             ball("boot", [0, .222, -.38], [.49, .17, .42], RED, blend=.03),
             cabin(0, RED) | {"blend": .025}]
    for i, z in enumerate((WZ, -WZ)):
        shell.append(grp(f"wing{i}", [cyl("arch", [0, WY, z], WR+.052, .565, RED, axis="x", round=.25),
                                      box("half", [0, WY+.2, z], [.8, .40, .5], RED, mode="intersect")], blend=.015))
    shell += [box("under", [0, .02, 0], [.9, .1, 1.5], K, mode="sub"),
              *[cyl(f"well{i}", [0, WY, z], WR+.02, .9, K, axis="x", mode="sub") for i, z in enumerate((WZ, -WZ))]]
    body = [grp("shell", shell),
            box("axle_f", [0, WY, WZ], [.42, .035, .035], K), box("axle_r", [0, WY, -WZ], [.42, .035, .035], K), box("floor", [0, .115, 0], [.30, .06, 1.0], K),
            box("grille", [0, .19, .590], [.20, .045, .02], K, round=.4), box("intake", [0, .108, .570], [.28, .026, .04], K, round=.4),
            box("plate", [0, .19, -.592], [.16, .05, .016], CH, round=.2)]
    for sx in (1, -1):
        body += [ball(f"mirror{sx}", [sx*.29, .305, .17], [.085, .06, .055], RED), rod(f"stalk{sx}", [sx*.21, .28, .17], [sx*.28, .30, .17], .016, RD),
                 box(f"handle{sx}", [sx*.249, .255, -.17], [.018, .018, .07], CH, round=.5),
                 box(f"sill{sx}", [sx*.232, .108, 0], [.045, .05, .46], K, round=.4)]
    body.append(box("door", [0, .20, -.06], [.7, .15, .30], RD, mode="seam", blend=.007))
    def glass(n, x, y, z):
        return grp(n, [cabin(.005, GL), box("mask", [sum(x)/2, sum(y)/2, sum(z)/2], [x[1]-x[0], y[1]-y[0], z[1]-z[0]], GL, mode="intersect", round=.3)])
    gl = [glass("side_front_l", (.13, .35), (.292, .415), (-.065, .14)), glass("side_front_r", (-.35, -.13), (.292, .415), (-.065, .14)),
          glass("side_rear_l", (.13, .35), (.292, .41), (-.315, -.11)), glass("side_rear_r", (-.35, -.13), (.292, .41), (-.315, -.11)),
          glass("windscreen", (-.175, .175), (.30, .435), (.14, .42)), glass("rear_window", (-.165, .165), (.31, .425), (-.62, -.34))]
    for sx in (1, -1):
        gl.append(ball(f"headlight{sx}", [sx*.163, .212, .555], [.13, .065, .09], LAMP))
    lights = [ball(f"tail{sx}", [sx*.17, .225, -.568], [.11, .055, .05], "#ff7a3c") for sx in (1, -1)]
    layers = b7.scaled([L("Metal", body, .22, .4), L("Glass", gl, .08, .2), L("Plastic", lights, .3)], .1)
    about = "Die-cast toy coupe: glossy red body with curved bonnet, rounded roof and wheel arches, black windows, headlights, mirrors and four spoked wheels that turn."
    return about, tg, layers+wheels

# ================================================================ water balloon
@design("everyday/props/toys/water_balloon")
def water_balloon():
    G, G2, G3 = "#86d96c", "#4fae3f", "#2f8a2c"
    prof = [[0, 0], [.19, .022], [.35, .11], [.45, .27], [.475, .45], [.45, .64], [.38, .83], [.27, 1.00], [.165, 1.12], [.085, 1.19], [.06, 1.24], [0, 1.25]]
    a = math.radians(19)
    low = min(-r*math.sin(a)+y*math.cos(a) for r, y in prof)
    body = [lathe("skin", [0, 0, 0], prof, G), cyl("neck", [0, 1.265, 0], .052, .09, G2, round=.3, blend=.02),
            ball("knot", [.012, 1.31, 0], [.15, .085, .13], G2, blend=.012), ball("knot2", [-.028, 1.34, .012], [.085, .075, .085], G2, blend=.01),
            grp("lip", [cyl("o", [0, 1.385, 0], .085, .05, G2, round=.7), cyl("i", [0, 1.42, 0], .038, .07, G3, mode="sub")])]
    s = [grp("tilted", body, at=[0, -low-.004, 0], rotate=[0, 0, -19])]
    about = "Small pale green rubber balloon full of water: an egg shape, round end down, tied with a little knot and rolled lip, leaning."
    tg = b7.tags("water_balloon", ["water bomb", "balloon", "splash balloon"], "surface", {"Rubber": {"material": "rubber", "hollow": True}}, ["garden"], contents=["water"])
    return about, tg, b7.scaled([L("Rubber", s, .06)], .095)

# ================================================================ shoe horn
@design("everyday/props/household/shoe_horn")
def shoe_horn():
    BR, BL = "#c6a14e", "#d9bb6c"
    # x ten: tip at x -1, hanging hole at x +.93
    tip, end = -.98, .93
    def tilt(x0, y0, x1, y1, c, **k):
        """Keeps what lies under the straight line from (x0, y0) to (x1, y1)."""
        ang = math.atan2(y1-y0, x1-x0); h = 1.0; mx, my = (x0+x1)/2, (y0+y1)/2
        return box("under", [mx+math.sin(ang)*h/2, my-math.cos(ang)*h/2, 0], [3.4, h, 1], c, mode="intersect", rotate=[0, 0, math.degrees(ang)], **k)
    xa = tip+.235
    ang = math.degrees(math.atan2(.235-.095, .30-xa)); c_, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    mx, mz = (xa+.30)/2, (.235+.095)/2
    outline = grp("outline", [cyl("round", [xa, .1, 0], .235, .5, BL),
                              grp("taper", [box("mid", [(xa+.34)/2, .1, 0], [.34-xa, .5, .47], BL),
                                            grp("cuts", [box("c", [mx+s_*.3, .1, mz+c_*.3], [1.7, .7, .6], BL, rotate=[0, round(ang, 2), 0])], mirror="z", mode="sub")])], mode="intersect")
    horn = [grp("blade", [cyl("outer", [-.06, .30, 0], .30, 1.9, BR, axis="x"),
                          grp("hollow", [cyl("floor", [-.3, .345, 0], .30, 2.0, BL, axis="x"),
                                         grp("plan", [cyl("round", [xa, .2, 0], .200, .8, BL),
                                                      grp("taper", [box("mid", [(xa+.34)/2, .2, 0], [.34-xa, .8, .40], BL),
                                                                    grp("cuts", [box("c", [mx+s_*.265, .2, mz+c_*.265], [1.7, 1.0, .6], BL, rotate=[0, round(ang, 2), 0])], mirror="z", mode="sub")])], mode="intersect")], mode="sub"),
                          tilt(tip, .175, .30, .045, BL),
                          tilt(tip, .065, tip+.42, .19, BL),
                          outline]),
            box("flat", [.56, .0225, 0], [.60, .045, .19], BR, round=.2, blend=.015),
            cyl("palm", [end-.02, .0225, 0], .145, .045, BR, round=.3, blend=.05),
            cyl("hole", [end, .02, 0], .062, .3, "#8f7134", mode="sub")]
    about = "Mass: a long brass shoehorn lying flat: one smooth curved scoop with a round tip, narrowing evenly into a flat rounded handle with a hanging hole."
    tg = b6.tags("shoe_horn", ["shoehorn", "shoe spoon"], "surface", {"Brass": b6.M("brass", "polished")})
    return about, tg, [L("Brass", [grp("fit", horn, size=.1)], .22, 1)]

# ================================================================ pocket watch
@design("everyday/props/household/pocket_watch")
def pocket_watch():
    about, tg, layers = b6.pocket_watch()
    GL = "#d8bc6e"; R_ = .028; cy = R_
    for l in layers:
        if l["name"] == "Brass_lid":
            l["shapes"][0]["rotate"] = [0, -108, 0]
        if l["name"] == "Brass_chain":
            pts = [(.001, cy+R_+.020, -.003), (.014, cy+R_+.014, -.011), (.026, .050, -.017), (.032, .030, -.020), (.037, .010, -.022), (.043, .0018, -.020),
                   (.052, .0018, -.009), (.053, .0018, .006), (.047, .0018, .019), (.036, .0018, .028), (.024, .0018, .032)]
            step, out = .0062, [list(pts[0])]
            for a, b in zip(pts, pts[1:]):
                for i in range(1, 41):
                    p = [a[j]+(b[j]-a[j])*i/40 for j in range(3)]
                    if math.dist(out[-1], p) >= step: out.append(p)
            chain = []
            for i, p in enumerate(out):
                a = out[max(i-1, 0)]; b = out[min(i+1, len(out)-1)]
                t = [b[j]-a[j] for j in range(3)]; n = math.sqrt(sum(v*v for v in t)); t = [v/n for v in t]
                yaw = math.degrees(math.atan2(-t[2], t[0])); pitch = math.degrees(math.asin(max(-1, min(1, t[1]))))
                lying = i % 2 == 0
                ground = p[1] < .004
                link = b6.ringz("r", [0, 0, 0], .0047, .0027, GL, axis="y" if lying else "z", t=.0018)
                y = (.0012 if lying else .0046) if ground else p[1]
                chain.append(grp(f"l{i}", [grp("p", [link], rotate=[0, 0, round(pitch, 1)])], at=R([p[0], y, p[2]]), rotate=[0, round(yaw, 1), 0]))
            end = out[-1]
            chain.append(b6.ringz("end", [end[0]-.008, .0012, end[2]+.001], .0064, .0043, GL, axis="y", t=.0022))
            l["shapes"] = chain
    about = "Mass: a standing gilt pocket watch: fat round case, ivory dial with stroke marks and hands, small seconds dial, knurled crown and bow, the lid swung back, a link chain dropping behind the case and curling on the table beside it."
    return about, tg, layers

# ================================================================ four leaf clover
@design("everyday/props/garden/four_leaf_clover")
def four_leaf_clover():
    g, g2, pale, st = "#4f9c35", "#44892f", "#97cc6c", "#6aa33c"
    S = 10   # built ten times too big, so the stem can be a thin spline
    centre = [0, .84, 0]
    def nrm(v): m = math.sqrt(sum(x*x for x in v)); return [x/m for x in v]
    n = nrm([0, .62, .78]); up = nrm([0, .78, -.62]); side = [up[1]*n[2]-up[2]*n[1], up[2]*n[0]-up[0]*n[2], up[0]*n[1]-up[1]*n[0]]
    def disc(nm, at, w, t, l, c, yaw, **k):
        return grp(nm, [cyl("d", [0, 0, 0], .5, 1, c, round=.6) | {"size": [w, t, l]}], at=R(at), rotate=[0, yaw, 0], **k)
    leaves = []
    for i in range(4):
        a = math.pi/4+math.pi/2*i
        d = [up[j]*math.cos(a)+side[j]*math.sin(a) for j in range(3)]
        t = .040+.002*(i % 2)
        kids = [disc("lobe_r", [.066, 0, .310], .25, t, .46, g, 13), disc("lobe_l", [-.066, 0, .310], .25, t, .46, g, -13, blend=.006),
                disc("heart", [0, 0, .250], .26, t, .36, g, 0, blend=.02), ball("base", [0, 0, .09], [.07, t*.8, .19], g, blend=.02)]
        for sx in (1, -1):
            kids.append(disc(f"band{sx}", [sx*.068, t/2+.001, .300], .046, .016, .18, pale, sx*54))
        kids.append(box("midrib", [0, t/2+.001, .22], [.008, .012, .30], "#6ea848"))
        leaves.append(b5.put(f"leaflet{i}", b5.basis(n, d), [centre[j]+d[j]*.012+n[j]*.004*(i % 2) for j in range(3)], kids))
    stem = [spl("stalk", [(.24, .036, .05, .033), (.085, .32, -.02, .033), (0, .60, -.06, .03), (-.005, .835, -.025, .028)], st),
            ball("heart", R([centre[j]+n[j]*.008 for j in range(3)]), .085, "#7db84a")]
    about = "Four-leaf clover: four clean heart-shaped leaflets with a notch, a pale V band and a centre line, on an evenly curved stem."
    tg = {"schema": 1, "is": "four_leaf_clover", "aka": ["clover", "shamrock", "lucky clover", "lucky charm"], "mount": "ground", "setting": ["garden"],
          "layers": {"Stem": {"material": "plant"}, "Leaf": {"material": "leaf"}}}
    return about, tg, [L("Stem", [grp("fit_s", stem, size=.1)], .7), L("Leaf", [grp("fit_l", leaves, size=.1)], .55)]

# ================================================================ corn maze
@design("everyday/props/garden/corn_maze")
def corn_maze():
    core, core2, leaf, leaf2, tas = "#6a982c", "#7fae36", "#93bb3c", "#b0cc52", "#ecd272"
    H = 4.6
    walls = []   # (axis, fixed, from, to)
    def seg(x0, z0, x1, z1): walls.append(("x", z0, min(x0, x1), max(x0, x1)) if z0 == z1 else ("z", x0, min(z0, z1), max(z0, z1)))
    a, b, c = 4.0, 2.7, 1.4
    seg(-a, a, -.7, a); seg(.7, a, a, a); seg(-a, -a, a, -a); seg(-a, -a, -a, a); seg(a, -a, a, a)
    seg(-b, b, b, b); seg(-b, -b, -.7, -b); seg(.7, -b, b, -b); seg(-b, -b, -b, b); seg(b, -b, b, -.7); seg(b, .7, b, b)
    seg(-c, c, c, c); seg(-c, -c, c, -c); seg(-c, -c, -c, -.45); seg(-c, .75, -c, c); seg(c, -c, c, c)
    seg(1.4, b, 1.4, a); seg(-a, 0, -b, 0); seg(0, -a, 0, -b); seg(c, -.2, b, -.2); seg(-.4, -.4, c, -.4)
    plants = []
    for i, (ax, f, p0, p1) in enumerate(walls):
        ln = p1-p0; m = max(2, round(ln/.40)+1); st = ln/(m-1); mid = (p0+p1)/2
        at = (lambda u, y, o=0: [u, y, f+o]) if ax == "x" else (lambda u, y, o=0: [f+o, y, u])
        sz = (lambda l, h, t: [l, h, t]) if ax == "x" else (lambda l, h, t: [t, h, l])
        plants.append(box(f"hedge{i}", at(mid, .46), sz(ln+.30, .72, .30), core, round=.5))
        kids = [ball("blade_a", [0, .72, 0], [.19, .72, .30], leaf, rotate=[34, 40, 0]), ball("blade_b", [0, .80, 0], [.19, .70, .30], leaf2, rotate=[-36, 40, 0]),
                ball("blade_c", [0, .62, 0], [.19, .66, .28], core2, rotate=[0, 40, 38]), cyl("spike", [0, 1.04, 0], .100, .36, leaf2, cone=.45),
                ball("tassel", [0, 1.24, 0], [.17, .38, .17], tas)]
        plants.append(grp(f"row{i}", kids, at=at(mid, 0), repeat=lin(m if ax == "x" else 1, 1, 1 if ax == "x" else m, st if ax == "x" else 0, 0, 0 if ax == "x" else st)))
    W = 8.8
    soil = [box("ground", [0, .06, 0], [W, .12, W], "#d8b47a", round=.05)]
    for i, (ax, f, p0, p1) in enumerate(walls):
        mid = (p0+p1)/2; l = p1-p0+.40
        soil.append(box(f"bed{i}", [mid, .11, f] if ax == "x" else [f, .11, mid], [l, .05, .40] if ax == "x" else [.40, .05, l], "#7d5630", round=.3))
    wood = [grp("edge_x", [box("plank", [0, .09, W/2+.06], [W+.26, .18, .14], "#6f4a2b", round=.1)], mirror="z"),
            grp("edge_z", [box("plank", [W/2+.06, .09, 0], [.14, .18, W], "#7a5331", round=.1)], mirror="x")]
    about = "Corn maze: narrow hedges of young corn with gold tassels in nested squares, wide light earth paths between, one way in at the front, edged with boards."
    tg = {"schema": 1, "is": "corn_maze", "aka": ["maize maze", "corn field", "labyrinth", "maze"], "mount": "ground", "setting": ["farm", "festival"],
          "layers": {"Soil": {"material": "soil"}, "Corn": {"material": "leaf"}, "Wood": {"material": "lumber"}}}
    return about, tg, [L("Soil", soil, .95), L("Corn", plants, .8), L("Wood", wood, .8)]

# ================================================================ parking meter
@design("everyday/props/garden/parking_meter")
def parking_meter():
    st, st2, st3, dk = "#d4dae0", "#aab1b8", "#eef1f4", "#3a3e44"
    def shield(n, grow, depth, z, c, **k):
        return grp(n, [box("mid", [0, 1.27, z], [.40+2*grow, .26, depth], c),
                       grp("sides", [box("cut", [.335+grow, 1.27, z], [.30, .8, depth+.1], c, rotate=[0, 0, -9])], mirror="x", mode="sub"),
                       cyl("crown", [0, 1.268, z], .172+grow, depth, c, axis="z") | {"blend": 0}], **k)
    head = grp("head", [box("low", [0, 1.215, 0], [.36, .19, .15], st),
                        grp("flank_cut", [box("c", [.287, 1.24, 0], [.24, .6, .3], st, rotate=[0, 0, -10])], mirror="x", mode="sub"),
                        cyl("dome", [0, 1.305, 0], .170, .15, st, axis="z", round=.12)])
    body = [lathe("foot", [0, 0, 0], [[0, 0], [.15, .002], [.15, .025], [.11, .045], [.055, .065], [.048, .09], [0, .091]], st2),
            cyl("post", [0, .50, 0], .042, .90, st), cyl("collar", [0, .925, 0], .062, .06, st2, round=.3),
            cyl("drum", [0, 1.055, 0], .130, .15, st, axis="z", round=.3), cyl("drum_ring", [0, 1.055, .072], .105, .02, st2, axis="z", round=.3),
            head,
            box("band", [0, 1.142, 0], [.30, .022, .17], st2, round=.35),
            cyl("knob", [0, 1.055, .100], .082, .05, st3, axis="z", round=.25), box("grip", [0, 1.055, .130], [.035, .125, .030], st2, round=.4),
            grp("frame", [cyl("o", [0, 1.29, .077], .142, .022, st3, axis="z"), box("half", [0, 1.45, .077], [.4, .33, .1], st3, mode="intersect")]),
            box("sill", [0, 1.283, .078], [.30, .024, .03], st3, round=.3),
            box("coin_plate", [-.052, 1.215, .078], [.062, .085, .016], st3, round=.25), box("coin_slot", [-.052, 1.215, .089], [.012, .052, .012], dk),
            box("lever_plate", [.052, 1.215, .078], [.062, .085, .016], st3, round=.25), box("lever", [.052, 1.205, .092], [.026, .06, .022], st2, round=.3),
            box("back_door", [0, 1.29, -.076], [.21, .20, .012], st2, round=.3), cyl("lock", [0, 1.055, -.078], .022, .02, st3, axis="z", round=.3)]
    dial = [grp("face", [cyl("o", [0, 1.29, .082], .120, .016, "#f4f1e6", axis="z"), box("half", [0, 1.458, .082], [.4, .32, .1], "#f4f1e6", mode="intersect")]),
            grp("flag", [cyl("o", [0, 1.298, .088], .062, .008, "#d9463a", axis="z"), box("half", [0, 1.398, .088], [.2, .2, .05], "#d9463a", mode="intersect")]),
            grp("ticks", [box(f"t{i}", [.096*math.sin(math.radians(a)), .096*math.cos(math.radians(a)), 0], [.007, .022, .008], dk, rotate=[0, 0, -a]) for i, a in enumerate(range(-64, 65, 16))], at=[0, 1.29, .090]),
            rod("needle", [0, 1.302, .095], [.042, 1.385, .095], .0045, dk), cyl("pivot", [0, 1.304, .095], .013, .012, dk, axis="z")]
    about = "Parking meter: a round foot and post under a coin drum with a big turning knob and a shield-shaped head widening upward, arched window with dial and needle, coin slot and lever."
    tg = {"schema": 1, "is": "parking_meter", "aka": ["meter", "parking machine", "coin meter"], "mount": "ground", "setting": ["street", "town", "road"],
          "layers": {"Steel": {"material": "steel", "finish": ["painted"], "hollow": True}, "Paper": {"material": "paper"}}}
    return about, tg, [L("Steel", body, .35, .7), L("Paper", dial, .6)]

# ================================================================ lemonade stand
@design("everyday/props/garden/lemonade_stand")
def lemonade_stand():
    got = {}
    keep = b5.write
    b5.write = lambda folder, about, layers, is_, aka, setting, mats, **tags: got.update(about=about, layers=layers, aka=aka, setting=setting, mats=mats, tags=tags)
    b5.lemonade_stand(); b5.write = keep
    GL, GL2, LEM, LEM2 = "#cfe8ee", "#a9d3dd", "#f9d423", "#eec113"
    Y = .963
    def vessel(n, x, z, outer, rin, floor, top):
        return grp(n, [lathe("wall", [0, 0, 0], outer, GL), cyl("in", [0, (floor+top+.1)/2, 0], rin, top+.1-floor, GL2, mode="sub")], at=[x, Y, z])
    jar = [vessel("jar", -.40, .06, [[0, 0], [.115, .002], [.135, .025], [.135, .27], [.105, .31], [.103, .34], [0, .341]], .09, .03, .34),
           ring("jar_thread", Y+.315, Y+.345, .117, .092, GL2, at=[-.40, 0, .06], round=.4)]
    jug = [vessel("jug", .36, .06, [[0, 0], [.10, .002], [.135, .05], [.138, .13], [.095, .24], [.085, .28], [.108, .37], [0, .371]], .072, .03, .37),
           spl("handle", [(.44, Y+.32, .06, .018), (.555, Y+.29, .06, .018), (.56, Y+.17, .06, .018), (.47, Y+.10, .06, .018)], GL2),
           ball("spout", [.265, Y+.358, .06], [.09, .035, .065], GL2)]
    lem = []
    def lemon(n, x, y, z, yaw):
        lem.append(grp(n, [ball("body", [0, 0, 0], [.105, .082, .082], LEM), ball("tip", [.050, 0, 0], [.028, .024, .024], LEM2), ball("tip2", [-.050, 0, 0], [.028, .024, .024], LEM2)],
                       at=[x, round(y, 4), z], rotate=[0, yaw, 0]))
    for i, (x, z, yw) in enumerate([(-.70, .15, 20), (-.60, .18, -35), (-.65, .06, 70), (-.20, .27, -15), (-.09, .30, 40), (.62, .24, -30), (.73, .22, 25), (.68, .12, 80)]):
        lemon(f"lemon{i}", x, Y+.038, z, yw)
    lemon("lemon_top", -.65, Y+.105, .12, 10); lemon("lemon_top2", .675, Y+.105, .19, -5)
    cups = [lathe(f"cup{i}", [.06, Y+i*.036, .12], [[0, 0], [.038, .002], [.054, .085], [.061, .092], [.058, .10], [0, .101]], "#f8f4ea" if i % 2 == 0 else "#e9e2d0") for i in range(5)]
    layers = got["layers"]+[L("Glass", jar+jug, .08, .1), L("Food", lem, .5), L("Paper", cups, .8)]
    mats = dict(got["mats"]) | {"Glass": {"material": "glass"}, "Food": {"material": "food"}, "Paper": {"material": "paper"}}
    about = "Lemonade stand: a plank counter with two glass jugs, lemons and a stack of paper cups, a striped scalloped awning, yellow bunting, a painted lemon slice, a cart wheel and a crate."
    tg = {"schema": 1, "is": "lemonade_stand", "aka": got["aka"], "mount": "ground", "setting": got["setting"], "layers": mats, **got["tags"],
          "sockets": {"jar": {"for": "juice", "at": [-.40, round(Y+.26, 3), .06], "size": .18}, "jug": {"for": "juice", "at": [.36, round(Y+.14, 3), .06], "size": .14}}}
    return about, tg, layers

if __name__ == "__main__":
    for t in sys.argv[1:] or list(FUN):
        path, fn = FUN[t]; about, tg, layers = fn(); d = ROOT / path / "candidates"
        (d / "c02.json").write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, indent=1), encoding="utf-8"); print(t)
