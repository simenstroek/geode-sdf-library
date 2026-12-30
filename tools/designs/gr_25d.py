"""Sheet 25, rows 7 and 8: holiday things. python tools/designs/gr_25d.py [id ...]"""
import math, pathlib, random, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *

X = dict(mirror="x")
def T(n, pts, c, blend=0, f=10, **k):
    """Spline at true size: built f times larger (Geode's splines are never thinner than 1 cm)."""
    g = {q: k.pop(q) for q in ("mode", "mirror") if q in k}
    return grp(n, [fine(n, [spl(n, pts, c)], f)], blend=blend, **g, **k)
def E(n, at, d, c, blend=0, **k): return ball(n, P(*at), P(*d), c, blend=blend, **k)
def flat(n, pts, y0, y1, c, **k):
    """Convex plate lying flat: corners (x, z), from height y0 to y1."""
    a = sum(p[0]*q[1]-q[0]*p[1] for p, q in zip(pts, pts[1:]+pts[:1]))
    return poly(n, pts if a > 0 else pts[::-1], -y1, -y0, c, rotate=[90, 0, 0], **k)
def plate(n, pts, z0, z1, c, **k):
    a = sum(p[0]*q[1]-q[0]*p[1] for p, q in zip(pts, pts[1:]+pts[:1]))
    return poly(n, pts if a > 0 else pts[::-1], z0, z1, c, **k)


@piece("skeleton_decoration")
def skeleton_decoration():
    # plastic skeleton 89 cm: knees bent out, arms hanging (picture at 3 mm a pixel)
    B, D, K = "#eadfc2", "#d9caa6", "#4a3b32"
    head = [E("cranium", (0, .815, -.008), (.152, .148, .160), B), E("face", (0, .774, .022), (.122, .10, .11), B, .03),
            E("cheek", (.045, .770, .045), (.046, .036, .050), B, .018, **X),
            bx("maxilla", -.040, .040, .728, .765, .010, .076, B, round=.5, blend=.015),
            E("socket", (.032, .800, .080), (.046, .048, .060), K, .004, mode="sub", **X),
            E("nose_l", (.008, .764, .085), (.016, .026, .04), K, .002, mode="sub", **X),
            E("temple", (.090, .790, .030), (.040, .06, .07), B, .012, mode="sub", **X)]
    jaw = [bx("jaw", -.043, .043, .696, .727, .000, .072, B, round=.7), bx("ramus", .040, .054, .70, .760, -.004, .026, B, round=.6, blend=.006, mirror="x")]
    teeth = [grp("teeth", [bx("gap", -.0014, .0014, .714, .740, .045, .11, K)], mode="sub", repeat=lin(5, 1, 1, .013, 0, 0)),
             bx("mouth", -.033, .033, .7255, .7295, .040, .11, K, mode="sub")]
    skull = grp("skull", [*head, grp("jaw_", jaw, blend=.004), *teeth])
    spine = [E(f"vert{i}", (0, .375+i*.0265, -.030+(.012 if 2 < i < 8 else .004)*math.sin(i*.6)), (.040, .030, .040), D) for i in range(13)]
    spine.append(rod("core", [0, .36, -.022], [0, .735, -.014], .011, D))
    ribs = []
    for i, (y, w, d) in enumerate(((.655, .070, .048), (.625, .093, .058), (.592, .103, .064), (.558, .103, .064), (.524, .092, .056), (.493, .078, .046))):
        front = [(.012, y-.040, d+.004, .0075)] if i < 5 else [(.050, y-.038, d*.8, .0065)]
        ribs.append(T(f"rib{i}", [(.008, y+.008, -.022, .0080), (w*.80, y+.004, -.040, .0078), (w, y-.012, .006, .0078), (w*.68, y-.032, d*.92, .0075), *front], B, **X))
    ribs.append(bx("sternum", -.015, .015, .500, .625, .038, .068, B, round=.7))
    sh = [T("collar", [(.008, .665, .040, .010), (.062, .678, .030, .009), (.118, .668, .000, .011)], B, **X),
          T("blade", [(.040, .645, -.045, .012), (.085, .640, -.048, .022), (.115, .665, -.010, .013)], B, **X)]
    pelvis = [E("wing", (.050, .395, -.012), (.082, .078, .036), B, rotate=[0, 28, -32], **X), E("hole", (.040, .392, .0), (.036, .034, .09), B, .006, mode="sub", **X),
              E("sacrum", (0, .385, -.028), (.055, .075, .042), B, .012),
              T("ring", [(.066, .385, .004, .013), (.042, .345, .024, .011), (.006, .338, .034, .012)], B, .006, **X),
              E("hip", (.056, .352, .004), (.046, .046, .046), B, .012, **X)]
    arms, legs = [], []
    for m, s in ((1, "r"), (-1, "l")):
        x = lambda v: m*v
        arms += [E(f"shoulder{s}", (x(.126), .662, -.002), (.040, .040, .040), B),
                 T(f"humerus{s}", [(x(.128), .655, 0, .017), (x(.158), .575, -.006, .010), (x(.186), .488, -.004, .0155)], B),
                 E(f"elbow{s}", (x(.188), .480, -.004), (.032, .032, .032), B),
                 T(f"radius{s}", [(x(.188), .480, .006, .010), (x(.217), .420, .016, .0075), (x(.236), .352, .016, .012)], B),
                 T(f"ulna{s}", [(x(.190), .478, -.012, .012), (x(.208), .414, -.008, .0065), (x(.227), .352, -.002, .009)], B),
                 E(f"palm{s}", (x(.238), .332, .008), (.040, .042, .024), B)]
        for j, (dx, ex, ey) in enumerate(((-.012, -.014, .266), (0, .002, .258), (.012, .018, .264), (.022, .034, .280))):
            arms.append(T(f"finger{s}{j}", [(x(.236+dx*.6), .328, .008, .0062), (x(.240+ex*.8), .298, .014, .0058), (x(.240+ex), ey, .014, .0052)], B))
        arms.append(T(f"thumb{s}", [(x(.226), .336, .012, .0075), (x(.208), .312, .022, .0065), (x(.204), .292, .026, .0055)], B))
        legs += [T(f"femur{s}", [(x(.058), .350, .004, .0175), (x(.092), .326, .022, .012), (x(.128), .282, .040, .020)], B),
                 E(f"knee{s}", (x(.130), .276, .046), (.040, .040, .040), B),
                 T(f"tibia{s}", [(x(.130), .270, .042, .019), (x(.112), .170, .022, .0105), (x(.096), .065, .006, .015)], B),
                 T(f"fibula{s}", [(x(.146), .268, .030, .008), (x(.136), .170, .006, .0065), (x(.112), .066, -.004, .008)], B),
                 E(f"heel{s}", (x(.100), .030, -.004), (.044, .056, .050), B),
                 E(f"instep{s}", (x(.108), .028, .024), (.048, .036, .060), B, .012)]
        for j, (ex, ez) in enumerate(((.078, .085), (.108, .098), (.136, .090), (.160, .070))):
            legs.append(T(f"toe{s}{j}", [(x(.104+(ex-.108)*.3), .030, .022, .0095), (x(ex*.55+.108*.45), .022, ez*.7, .0085), (x(ex), .009, ez, .0085)], B))
    return "Plastic skeleton decoration 89 cm: grinning skull, curved ribs, pelvis, jointed arms and legs, knees bent out", [
        layer("Plastic", "plastic", [skull, *spine, *ribs, *sh, *pelvis, *arms, *legs], rough=.45, hollow=True)], {"setting": ["home"], "depicts": "skeleton", "sockets": {"head": {"takes": "head", "at": [0, .835, 0], "size": .15}}}


@piece("tombstone")
def tombstone():
    # headstone 92 cm on a stepped base 80 x 32 cm
    C, C2, C3 = "#bcbeb7", "#a7a9a2", "#55574f"
    def outline(n, w, top, sh, r, z0, z1, c, y0, **k):
        return grp(n, [bx("body", -w, w, y0, sh, z0, z1, c), cyl("arch", [0, sh+top, (z0+z1)/2], r, z1-z0, c, axis="z")], **k)
    slab = grp("slab", [outline("face", .29, 0, .715, .222, -.075, .075, C, .18),
                        outline("panel", .228, -.012, .690, .170, .058, .12, C2, .25, mode="sub", blend=.004),
                        outline("mould", .250, -.006, .702, .192, .066, .092, C, .228), outline("mould_in", .214, -.014, .682, .154, .058, .12, C2, .262, mode="sub"),
                        grp("cracks", [rod("c1", [-.06, .90, .06], [-.02, .80, .06], .005, C3), rod("c2", [-.02, .80, .06], [-.055, .73, .06], .004, C3),
                                       rod("c3", [.23, .50, .062], [.15, .47, .062], .004, C3), rod("c4", [.15, .47, .062], [.11, .39, .062], .004, C3),
                                       rod("c5", [-.30, .42, .078], [-.19, .37, .062], .004, C3)], mode="sub"),
                        E("chip", (-.29, .715, .075), (.05, .035, .05), C2, mode="sub"), E("chip2", (.19, .905, .075), (.03, .045, .04), C2, mode="sub")])
    base = [bx("plinth", -.40, .40, 0, .115, -.16, .16, C, round=.08), bx("step", -.335, .335, .11, .19, -.115, .115, C, round=.1),
            E("nick", (.36, .115, .16), (.07, .03, .05), C2, mode="sub"), rod("c6", [-.22, .13, .161], [-.17, .02, .161], .004, C3, mode="sub")]
    return "Weathered headstone: arched slab with shoulders and a sunk panel, cracks, on a two-step base; no names", [
        layer("Stone", "stone", [slab, grp("base", base)], rough=.9)], {"setting": ["tomb"]}


@piece("coffin")
def coffin():
    # 2.0 m hexagonal coffin, head end +x, closed, empty inside; lid lifts off
    W, W2, W3, BR = "#7d4a32", "#8c5639", "#4e2d20", "#c9a24e"
    def hexa(n, grow, y0, y1, c, **k):
        g = grow
        return flat(n, [(-1.0-g, -.19-g), (.45, -.34-g), (1.0+g, -.235-g), (1.0+g, .235+g), (.45, .34+g), (-1.0-g, .19+g)], y0, y1, c, **k)
    body = [hexa("foot", .015, 0, .055, W3), grp("walls", [hexa("shell", -.012, .05, .335, W), hexa("hollow", -.05, .08, .5, W3, mode="sub")]),
            grp("rim", [hexa("r", .006, .31, .345, W2), hexa("in", -.05, .2, .5, W3, mode="sub")])]
    lid = [hexa("edge", .018, .345, .385, W2), hexa("slope", -.025, .38, .420, W), hexa("top", -.075, .415, .455, W2)]
    cross = [bx("long", .34, .74, .452, .470, -.022, .022, BR, round=.3), bx("short", .595, .645, .452, .470, -.11, .11, BR, round=.3)]
    def handle(n, x, z, yaw):
        return grp(n, [cyl("rose_l", [-.085, 0, .006], .024, .014, BR, axis="z", round=.3), cyl("rose_r", [.085, 0, .006], .024, .014, BR, axis="z", round=.3),
                       bent("bail", [(-.085, 0, .01), (-.075, -.01, .045), (-.045, -.05, .05), (.045, -.05, .05), (.075, -.01, .045), (.085, 0, .01)], .012, BR, f=.02)],
                   at=[x, .235, z], rotate=[0, yaw, 0])
    zf = lambda x: (.19+(x+1)*(.15/1.45) if x < .45 else .34-(x-.45)*(.105/.55))-.014
    hs = grp("handles", [handle("h1", -.45, zf(-.45), -5.9), handle("h2", .22, zf(.22), -5.9), handle("h3", .73, zf(.73), 10.8)], mirror="z")
    return "Wooden coffin 2 m: six-sided, plinth, stepped lid with a brass cross, brass bail handles, empty", [
        layer("Wood", "lumber", body, rough=.45, finish="polished"), layer("Wood_lid", "lumber", lid, rough=.45, finish="polished"),
        layer("Brass", "brass", [hs]), layer("Brass_cross", "brass", cross)], {"setting": ["tomb"], "parts": {"lid": part(["Wood_lid", "Brass_cross"], "loose")}}


@piece("bat_decoration")
def bat_decoration():
    # hanging plastic bat, 62 cm span, with its cord
    K, M, BN, RED, W = "#453c44", "#66555c", "#3a3138", "#d0392e", "#f2efe4"
    body = [E("trunk", (0, .150, 0), (.098, .150, .080), K), E("hips", (0, .100, -.002), (.060, .085, .054), K, .025), E("head", (0, .240, .012), (.094, .082, .082), K, .016),
            E("muzzle", (0, .224, .046), (.046, .032, .034), K, .014), E("eye_socket", (.022, .250, .054), (.026, .024, .016), K, .003, mode="sub", **X)]
    ears = [plate("ear", [(.012, .262), (.047, .258), (.050, .325)], -.006, .020, K, soft=.004, mirror="x"),
            plate("ear_in", [(.024, .268), (.041, .267), (.045, .305)], .012, .040, M, soft=.002, mode="sub", mirror="x")]
    feet = [T("foot", [(.022, .075, .0, .010), (.026, .045, .004, .007), (.030, .030, .016, .0055)], BN, **X), T("claw", [(.026, .046, .004, .006), (.014, .028, .012, .0045)], BN, **X)]
    def wing():
        t = .0045
        mem = grp("membrane", [plate("a", [(.025, .095), (.110, .105), (.120, .255), (.025, .195)], -t, t, M), plate("b", [(.105, .105), (.200, .105), (.185, .283), (.115, .255)], -t, t, M),
                               plate("c", [(.195, .105), (.315, .215), (.185, .283)], -t, t, M),
                               cyl("s1", [.067, .068, 0], .046, .05, M, axis="z", mode="sub"), cyl("s2", [.155, .066, 0], .052, .05, M, axis="z", mode="sub"),
                               cyl("s3", [.270, .110, 0], .070, .05, M, axis="z", mode="sub"), cyl("s0", [.150, .318, 0], .052, .05, M, axis="z", mode="sub")])
        bones = [T("arm", [(.030, .185, .004, .012), (.100, .258, .006, .009), (.183, .278, .006, .0085)], BN), T("lead", [(.183, .278, .006, .0075), (.260, .262, .004, .006), (.314, .215, .002, .0045)], BN),
                 T("f1", [(.183, .278, .004, .006), (.200, .200, .005, .005), (.197, .110, .003, .0042)], BN), T("f2", [(.183, .278, .004, .006), (.135, .200, .005, .005), (.108, .108, .003, .0042)], BN),
                 T("thumb", [(.183, .276, .006, .0065), (.180, .300, .008, .005), (.193, .312, .008, .0042)], BN)]
        return [mem, *bones]
    cord = [rod("cord", [0, .27, -.005], [0, .50, -.005], .0035, "#8a8078"), torus("loop", [0, .510, -.005], .011, .0035, "#8a8078", axis="z")]
    eyes = [E("eye", (.022, .250, .047), (.019, .019, .015), RED, mirror="x"), E("pupil", (.022, .250, .0545), (.007, .010, .004), "#241214", mirror="x"),
            E("nose", (0, .230, .062), (.016, .011, .010), "#8a6068"), rod("fang", [.009, .214, .054], [.009, .200, .056], .0038, W, round_=.6, mirror="x")]
    return "Hanging bat decoration: furry body, pointed ears, red eyes, fangs, scalloped wings on finger bones, on a cord", [
        layer("Plastic", "plastic", [grp("body", body), *ears, *feet, grp("wings", wing(), mirror="x"), *eyes], rough=.55, hollow=True),
        layer("Rope", "rope", cord)], {"mount": "ceiling", "setting": ["home"], "depicts": "bat"}


@piece("black_cat_statue")
def black_cat_statue():
    # life-size cat 52 cm to the tail tip: arched back, tail up in an S, head turned to the front
    C, C2, IN, YE, K, N = "#37343d", "#46424c", "#9c6a72", "#e9c93c", "#0d0c10", "#7a555c"
    def leg(n, pts):
        x, y, z, r = pts[-1]
        return [T(n, pts, C, .012), E(n+"_paw", (x-.008, .014, z+.004), (.048, .028, .040), C, .006),
                *[rod(f"{n}_toe{i}", [x-.034, .016, z+dz], [x-.022, .030, z+dz], .0022, K, mode="sub") for i, dz in enumerate((-.007, .009))]]
    body = [T("back", [(-.075, .215, .0, .058), (-.010, .244, -.002, .055), (.060, .262, -.004, .060), (.112, .218, -.004, .070)], C, .02),
            E("chest", (-.068, .205, .004), (.130, .142, .112), C, .03), E("haunch", (.108, .212, -.004), (.128, .140, .116), C, .025),
            T("neck", [(-.085, .235, .005, .048), (-.115, .275, .020, .036), (-.128, .300, .035, .034)], C, .025),
            *leg("fr", [(-.062, .190, .034, .036), (-.080, .100, .036, .020), (-.092, .022, .040, .0175)]),
            *leg("fl", [(-.050, .190, -.034, .036), (-.032, .100, -.036, .020), (-.035, .022, -.038, .0175)]),
            *leg("br", [(.108, .200, .036, .052), (.150, .120, .046, .027), (.132, .070, .046, .0185), (.128, .022, .046, .017)]),
            *leg("bl", [(.104, .200, -.040, .052), (.100, .120, -.046, .027), (.075, .070, -.048, .0185), (.065, .022, -.048, .017)]),
            T("tail", [(.150, .245, -.004, .026), (.192, .300, -.004, .023), (.182, .385, -.004, .021), (.158, .455, -.002, .020)], C, .015),
            T("tail_tip", [(.158, .455, -.002, .020), (.162, .515, 0, .019), (.196, .535, .002, .017), (.225, .515, .004, .013)], C, .008)]
    hx, hy, hz = -.135, .308, .050
    def h(x, y, z): return (hx+x*cs(8)+z*sn(8), hy+y, hz-x*sn(8)+z*cs(8))
    head = [E("skull", h(0, 0, 0), (.112, .098, .092), C, .006), E("cheek", h(-.026, -.016, .012), (.064, .050, .062), C, .02), E("cheek2", h(.026, -.016, .012), (.064, .050, .062), C, .02),
            E("muzzle", h(0, -.022, .042), (.048, .032, .036), C2, .012), E("chin", h(0, -.040, .030), (.032, .022, .030), C, .010),
            E("sock_r", h(.025, .006, .048), (.031, .025, .018), C, .004, mode="sub"), E("sock_l", h(-.025, .006, .048), (.031, .025, .018), C, .004, mode="sub")]
    ears = grp("ears", [grp("ear", [plate("shell", [(-.028, -.012), (.028, -.012), (.006, .058)], -.012, .012, C, soft=.005),
                                    plate("inner", [(-.015, -.004), (.017, -.004), (.005, .040)], .004, .03, IN, soft=.003, mode="sub")], at=P(*h(s*.036, .048, -.004)), rotate=[0, 8+s*10, -s*16]) for s in (1, -1)], blend=.006)
    eyes, face = [], [E("nose", h(0, -.012, .060), (.018, .012, .010), N)]
    for s in (1, -1):
        eyes += [E(f"eye{s}", h(s*.025, .006, .039), (.027, .023, .016), YE), E(f"pupil{s}", h(s*.025, .006, .0465), (.008, .019, .004), K),
                 E(f"glint{s}", h(s*.025+.005, .012, .0478), (.006, .006, .003), "#f5f2dc")]
        for i, dy in enumerate((-.018, -.028)):
            face.append(T(f"whisker{s}{i}", [(*h(s*.014, -.022, .056), .0028), (*h(s*.055, dy, .060), .0026), (*h(s*.090, dy-.008-i*.006, .048), .0024)], "#b9b6bd"))
    return "Black cat statue: arched back, tail up in an S, yellow eyes with slit pupils, pink-lined ears, turned head", [
        layer("Ceramic", "ceramic", [grp("cat", [*body, *head]), ears, *face], rough=.55, hollow=True, finish="painted"),
        layer("Ceramic_eyes", "ceramic", eyes, rough=.12, finish="glazed")], {"setting": ["home"], "depicts": "cat", "sockets": {"head": {"takes": "head", "at": [hx, hy+.03, hz], "size": .112}}}


@piece("witch_broom")
def witch_broom():
    # broom 1.45 m, standing on its bristles, leaning as in the picture
    W, S1, S2, S3, R = "#96673e", "#bd9156", "#a8804a", "#cda564", "#5a3c28"
    stick = [T("stick", [(0, .36, 0, .021), (.014, .62, 0, .019), (-.010, .86, 0, .020), (.008, 1.10, 0, .019), (.030, 1.28, 0, .019), (.012, 1.44, 0, .022)], W),
             T("knot", [(-.008, .86, 0, .016), (-.038, .90, 0, .010)], W, .006)]
    straw = [lathe("core", [0, 0, 0], [[.115, .10], [.092, .22], [.040, .40], [.030, .47]], S2)]
    rnd = random.Random(3)
    for ring_, (n, rx, rz) in enumerate(((19, .235, .110), (11, .140, .065), (4, .060, .030))):
        for i in range(n):
            a = 2*math.pi*(i+.5*ring_)/n; y = rnd.uniform(.012, .070)
            x, z = rx*math.cos(a)*rnd.uniform(.92, 1.08), rz*math.sin(a)*rnd.uniform(.9, 1.1)
            straw.append(T(f"s{ring_}_{i}", [(x*.16, .46, z*.16, .011), (x*.30, .34, z*.45, .015), (x*.72, .19, z*.82, .0135), (x, y, z, .0095)], (S1, S2, S3)[(i+ring_) % 3]))
    ties = [torus("tie1", [0, .395, 0], .041, .011, R), torus("tie2", [0, .435, 0], .036, .011, R)]
    lean = dict(at=[-.30, .135, 0], rotate=[0, 0, -32])
    return "Witch's broom: crooked stick with a knot, a flared bundle of twig bristles bound with two cords", [
        layer("Wood", "lumber", [grp("stick", stick, **lean)]), layer("Straw", "straw", [grp("bundle", straw, **lean)], rough=.85),
        layer("Rope", "rope", [grp("ties", ties, **lean)])], {"mount": "held", "setting": ["home"], "is": "broom", "aka": ["witch broom", "broomstick"]}


@piece("scarecrow_with_pumpkin_head")
def scarecrow_with_pumpkin_head():
    # 1.88 m scarecrow on a post, arms out 1.6 m
    CL, CL2, CL3, HAT, BAND, ST, W, R, OR, OR2, DK, GR = "#a8925e", "#96814f", "#bca773", "#b59a62", "#80502e", "#d9b355", "#7a5434", "#8a5a34", "#e8821c", "#f09328", "#3c1c08", "#5f6b2c"
    post = [rod("post", [0, 0, -.02], [0, 1.45, -.02], .033, W), rod("arms", [-.66, 1.24, -.02], [.66, 1.24, -.02], .026, W)]
    shirt = [grp("torso", [plate("chest", [(-.17, .93), (.17, .93), (.20, 1.33), (.08, 1.39), (-.08, 1.39), (-.20, 1.33)], -.135, .135, CL, soft=.11)]),
             grp("skirt", [plate("s", [(-.235, .62), (.235, .62), (.155, .98), (-.155, .98)], -.135, .135, CL, soft=.09),
                           *[plate(f"v{i}", [(x-.040, .58), (x+.040, .58), (x+.008, .62+h)], -.2, .2, CL, mode="sub") for i, (x, h) in enumerate(((-.19, .075), (-.095, .11), (.0, .07), (.095, .115), (.19, .08)))]]),
             T("sleeve", [(.13, 1.28, 0, .085), (.30, 1.245, 0, .070), (.46, 1.245, 0, .058), (.57, 1.24, 0, .066)], CL, .02, mirror="x"),
             cyl("cuff_hole", [.585, 1.24, 0], .040, .08, "#5d4d2c", axis="x", mode="sub", mirror="x")]
    trim = [plate("collar_r", [(.008, 1.39), (.105, 1.39), (.040, 1.27)], .11, .150, CL3, soft=.008), plate("collar_l", [(-.008, 1.39), (-.105, 1.39), (-.040, 1.27)], .11, .150, CL3, soft=.008),
            bx("placket", -.022, .022, 1.03, 1.29, .120, .146, CL3, round=.3), *[cyl(f"button{i}", [0, 1.07+i*.075, .149], .017, .014, BAND, axis="z", round=.3) for i in range(3)],
            bx("patch", .055, .135, 1.08, 1.17, .122, .142, CL2, round=.2), bx("patch2", -.15, -.07, .72, .80, .122, .148, BAND, round=.2)]
    belt = [grp("belt", [bx("b", -.180, .180, .945, .992, -.150, .150, BAND, round=.45), bx("in", -.13, .13, .9, 1.05, -.11, .11, BAND, mode="sub")]),
            E("knot", (.07, .968, .153), (.05, .05, .034), BAND), T("end1", [(.07, .97, .157, .014), (.085, .88, .165, .012), (.078, .82, .158, .012)], BAND)]
    tufts = []
    def tuft(n, base, tips):
        for i, t in enumerate(tips): tufts.append(T(f"{n}{i}", [(*base, .026), (*[(a+b)/2 for a, b in zip(base, t)], .021), (*t, .011)], ST))
    tuft("hr", (.565, 1.24, 0), [(.78, 1.31, .01), (.81, 1.24, -.02), (.77, 1.17, .02), (.72, 1.145, -.01), (.71, 1.335, -.01)])
    tuft("hl", (-.565, 1.24, 0), [(-.78, 1.31, .01), (-.81, 1.24, -.02), (-.77, 1.17, .02), (-.72, 1.145, -.01), (-.71, 1.335, -.01)])
    tuft("neck", (0, 1.385, .02), [(-.13, 1.36, .12), (-.05, 1.34, .14), (.06, 1.345, .14), (.14, 1.37, .11)])
    tuft("hem", (0, .70, 0), [(-.14, .57, .05), (-.04, .55, .07), (.07, .56, .06), (.15, .59, .02), (-.08, .57, -.07)])
    cy = 1.56
    pk = [E("core", (0, cy, 0), (.30, .28, .28), OR)]
    for i in range(10):
        pk.append(grp(f"lobe{i}", [E("l", (.082, 0, 0), (.20, .30, .135), OR if i % 2 else OR2)], at=[0, cy, 0], rotate=[0, i*36+18, 0]))
    face = [E("inside", (0, cy, .02), (.25, .22, .25), DK, mode="sub"),
            plate("eye_r", [(.030, cy+.022), (.105, cy+.018), (.068, cy+.082)], .05, .3, DK, mode="sub", mirror="x"),
            plate("nose", [(-.022, cy-.028), (.022, cy-.028), (0, cy+.010)], .05, .3, DK, mode="sub"),
            plate("mouth_a", [(-.105, cy-.040), (.105, cy-.040), (.060, cy-.095), (-.060, cy-.095)], .05, .3, DK, mode="sub"),
            plate("mouth_b", [(.075, cy-.045), (.135, cy-.022), (.095, cy-.070)], .05, .3, DK, mode="sub", mirror="x")]
    teeth = [bx("tooth_u", .020, .048, cy-.060, cy-.034, .105, .135, OR2, mirror="x"), bx("tooth_l", -.015, .015, cy-.100, cy-.074, .100, .132, OR2)]
    hat = [grp("brim", [lathe("b", [0, 0, 0], [[.245, 1.672], [.255, 1.684], [.20, 1.700], [.12, 1.712]], HAT)]),
           lathe("crown", [0, 0, 0], [[.135, 1.690], [.115, 1.75], [.078, 1.81], [.052, 1.845]], HAT),
           T("tip", [(0, 1.825, 0, .055), (.010, 1.875, 0, .032), (.055, 1.895, 0, .020), (.095, 1.868, 0, .011)], HAT, .012),
           lathe("band", [0, 0, 0], [[.140, 1.708], [.128, 1.745], [.118, 1.755]], BAND)]
    return "Scarecrow on a post: carved pumpkin head, brimmed hat with a flopped tip, patched ragged shirt, rope belt, straw at cuffs, neck and hem", [
        layer("Wood", "lumber", post), layer("Cloth", "cloth", [*shirt, *trim], hollow=True), layer("Cloth_belt", "cloth", belt), layer("Straw", "straw", tufts),
        layer("Vegetable", "vegetable", [grp("big", [grp("m", [grp("pumpkin", [*pk, *face]), *teeth], at=[0, -cy, 0])], at=[0, 1.60, 0], size=1.22)], rough=.45, hollow=True), layer("Felt", "felt", [grp("big", [grp("m", hat, at=[0, -cy, 0])], at=[0, 1.60, 0], size=1.22)], hollow=True)], {
        "setting": ["farm"], "is": "scarecrow", "aka": ["pumpkin head", "scarecrow with pumpkin head"], "depicts": "person", "sockets": {"head": {"takes": "head", "at": [0, 1.68, 0], "size": .46}}}


@piece("easter_basket")
def easter_basket():
    # basket 32 cm across, 39 cm to the top of the handle
    W, W2, W3, G1, G2 = "#c5995e", "#ad824b", "#d6ae74", "#8fbf4a", "#a9d063"
    prof = [[.108, 0], [.126, .018], [.142, .070], [.152, .135]]
    rr = lambda y: next(a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1]) for a, b in zip(prof, prof[1:]) if a[1] <= y <= b[1])
    bowl = [shell("bowl", prof, .012, W2)]
    bowl += [torus(f"band{i}", [0, y, 0], rr(y)-.001, .0085, W if i % 2 else W3) for i, y in enumerate((.012, .036, .062, .088, .114))]
    bowl += [grp(f"stave{i}", [rod("s", [rr(.01)+.004, .01, 0], [rr(.13)+.004, .13, 0], .0065, W)], rotate=[0, i*18+9, 0]) for i in range(20)]
    bowl += [torus("rim", [0, .136, 0], .153, .011, W2)]
    bowl += [grp(f"braid{i}", [E("b", (.155, .137, 0), (.028, .026, .046), W3, rotate=[35, 0, 0])], rotate=[0, i*15, 0]) for i in range(24)]
    arc = [(-.150, .12, 0, .012), (-.150, .24, 0, .012), (-.095, .345, 0, .012), (0, .380, 0, .012), (.095, .345, 0, .012), (.150, .24, 0, .012), (.150, .12, 0, .012)]
    bowl += [T("handle", arc, W)]
    bowl += [grp(f"wrap{i}", [torus("w", [0, 0, 0], .012, .0045, W3)], at=[x, y, 0], rotate=[0, 0, a]) for i, (x, y, a) in enumerate(((-.150, .20, 0), (-.128, .295, -35), (-.052, .368, -70), (.052, .368, 70), (.128, .295, 35), (.150, .20, 0)))]
    grass = [lathe("bed", [0, 0, 0], [[.115, .03], [.136, .10], [.138, .125], [.09, .140]], G1)]
    rnd = random.Random(5)
    for i in range(22):
        a = math.radians(i*360/22+rnd.uniform(-6, 6)); c_, s_ = math.cos(a), math.sin(a); top = rnd.uniform(.160, .190); out = rnd.uniform(.155, .192)
        grass.append(T(f"g{i}", [(.11*c_, .125, .11*s_, .007), (.143*c_, top, .143*s_, .0055), (out*c_+.012*s_, top-.022, out*s_-.012*c_, .0042)], (G1, G2)[i % 2]))
    eggs = []
    for i, (x, y, z, c, tx, tz) in enumerate(((-.082, .165, .048, "#8fd0d6", 8, 22), (.008, .160, .088, "#efa8c4", 18, -4), (.090, .165, .040, "#b9a4dc", 6, -24),
                                              (-.070, .175, -.050, "#efa8c4", -14, 16), (.062, .178, -.055, "#8fd0d6", -16, -14), (-.002, .212, .012, "#f2dc7c", 4, 8), (0, .165, 0, "#b9a4dc", 0, 0), (.008, .188, -.085, "#f2dc7c", -20, 0))):
        eggs.append(E(f"egg{i}", (x, y+.008, z), (.068, .090, .068), c, rotate=[tx, 0, tz]))
    return "Easter basket: woven bands and staves, braided rim, arched handle, green paper grass and pastel eggs", [
        layer("Wicker", "wicker", bowl, hollow=True), layer("Paper", "paper", grass, hollow=True), layer("Plastic_eggs", "plastic", eggs, rough=.3, hollow=True)], {"mount": "surface", "setting": ["home"]}


@piece("easter_chick")
def easter_chick():
    # fluffy chick 12 cm in the lower half of its shell
    Y, Y2, SH, IN, OR, OR2, K = "#f6d54c", "#eec53a", "#eed3b2", "#f7ead6", "#ee9a2c", "#d67f1c", "#1b1410"
    zig = grp("zig", [grp("z", [bx("d", -.0108, .0108, -.0108, .0108, -.03, .03, IN, rotate=[0, 0, 45])], at=[0, 0, .046], mirror="z")], at=[0, .060, 0], mode="sub")
    cuts = [grp(f"zig{i}", [zig["children"][0]], at=[0, .060, 0], rotate=[0, i*36, 0], mode="sub") for i in range(5)]
    egg = [grp("egg", [lathe("out", [0, 0, 0], [[.014, 0], [.033, .007], [.045, .023], [.050, .042], [.0495, .061]], SH),
                       lathe("in", [0, 0, 0], [[.012, .006], [.030, .012], [.0415, .026], [.0465, .044], [.046, .08]], IN, mode="sub"), *cuts])]
    chick = [E("body", (0, .048, -.002), (.082, .074, .080), Y), E("breast", (.003, .058, .008), (.070, .064, .066), Y, .016),
             E("head", (.006, .099, .009), (.063, .059, .059), Y, .012), E("cheek", (.010, .088, .022), (.048, .032, .040), Y, .012),
             E("wing_r", (.037, .056, -.002), (.020, .040, .050), Y2, .005, rotate=[20, 0, 18]), E("wing_l", (-.037, .056, -.002), (.020, .040, .050), Y2, .005, rotate=[20, 0, -18]),
             T("tuft", [(.006, .122, .008, .0075), (.002, .132, .006, .0045), (-.008, .136, .004, .0022)], Y, .004),
             T("tuft2", [(.010, .122, .006, .006), (.016, .133, .002, .0024)], Y, .004)]
    head = (.006, .099, .009)
    def on(yaw, el, r=.0285):
        return (head[0]+r*cs(el)*sn(yaw), head[1]+r*sn(el), head[2]+r*cs(el)*cs(yaw))
    eyes = [E("eye_r", on(52, 12), (.0115, .0125, .0115), K), E("eye_l", on(-14, 12), (.0115, .0125, .0115), K),
            E("glint_r", on(50, 18, .0338), (.0033, .0033, .0033), "#f8f6ee"), E("glint_l", on(-13, 18, .0338), (.0033, .0033, .0033), "#f8f6ee")]
    b0, b1 = on(20, -6, .026), on(20, -10, .047)
    beak = [T("upper", [(*b0, .0090), (*[(p+q)/2 for p, q in zip(b0, b1)], .0062), (*b1, .0022)], OR),
            T("lower", [(b0[0], b0[1]-.006, b0[2], .0065), (b1[0]*.9+b0[0]*.1, b1[1]-.0075, b1[2]*.85+b0[2]*.15, .0022)], OR2)]
    return "Easter chick: round yellow down, small wings and head tuft, orange beak, sitting in a jagged half egg shell", [
        layer("Shell", "shell", egg, rough=.6), layer("Feather", "feather", [grp("chick", chick)], rough=.95, hollow=True),
        layer("Horn", "horn", beak), layer("Eyes", "obsidian", eyes)], {"mount": "surface", "setting": ["home"], "depicts": "chicken", "sockets": {"head": {"takes": "head", "at": [.006, .112, .009], "size": .062}}}


@piece("bunny_chocolate_egg_nest")
def bunny_chocolate_egg_nest():
    # chocolate rabbit 23 cm sitting in a straw nest 30 cm across with foil eggs
    C, C2, C3, K, S1, S2 = "#7d4424", "#935430", "#6a371d", "#2a140a", "#d6b165", "#bd9449"
    body = [E("haunch", (.030, .064, -.014), (.108, .098, .112), C), E("chest", (-.012, .078, .012), (.080, .102, .076), C, .030),
            E("back", (.012, .090, -.008), (.078, .086, .086), C, .030), T("neck", [(-.010, .100, .010, .033), (-.022, .128, .018, .028)], C, .018),
            E("thigh", (.050, .050, .014), (.052, .072, .082), C2, .006, rotate=[25, 0, 0]), E("thigh_l", (-.032, .045, -.010), (.038, .064, .072), C, .010),
            T("hind", [(.055, .022, .000, .017), (.040, .018, .040, .013), (.028, .018, .062, .012)], C2, .005),
            T("fore", [(-.008, .080, .034, .019), (-.014, .045, .048, .013), (-.017, .020, .058, .013)], C, .008),
            T("fore2", [(-.038, .078, .024, .018), (-.044, .045, .034, .012), (-.048, .020, .044, .0125)], C, .008),
            E("tail", (.070, .040, -.052), (.044, .044, .042), C2, .006)]
    hd = [E("skull", (-.026, .140, .022), (.076, .070, .072), C, .010), E("snout", (-.040, .127, .050), (.048, .040, .046), C, .016), E("cheek_r", (-.012, .130, .040), (.040, .034, .036), C, .012),
          E("socket", (-.006, .149, .052), (.019, .019, .014), C3, .002, mode="sub"), E("socket2", (-.055, .149, .040), (.015, .019, .017), C3, .002, mode="sub")]
    nose = [E("nose", (-.043, .133, .073), (.015, .010, .010), C3), rod("mouth", [-.043, .128, .073], [-.043, .115, .066], .0025, K),
            E("eye_r", (-.008, .149, .0475), (.013, .014, .012), K), E("eye_l", (-.053, .149, .0365), (.012, .014, .012), K),
            E("glint", (-.005, .152, .0535), (.004, .004, .003), "#f0e2d0"), E("glint2", (-.055, .152, .0432), (.0035, .0035, .0035), "#f0e2d0")]
    ears = []
    for n, pts, yaw in (("ear_r", [(-.012, .165, .014), (.014, .230, -.004)], -15), ("ear_l", [(-.040, .165, .012), (-.040, .234, -.004)], 10)):
        (x0, y0, z0), (x1, y1, z1) = pts; L = math.dist(pts[0], pts[1])
        roll = math.degrees(math.atan2(-(x1-x0), y1-y0))
        ears.append(grp(n, [E("blade", (0, L*.52, 0), (.033, L*1.08, .018), C), E("hollow", (0, L*.55, .012), (.018, L*.78, .012), C3, .002, mode="sub")], at=[x0, y0, z0], rotate=[-12, yaw, round(roll, 1)], blend=.008))
    nest = [torus("ring", [0, .013, .004], .118, .014, S2)]
    rnd = random.Random(2)
    for i in range(14):
        a = i*360/14+rnd.uniform(-8, 8)
        nest.append(T(f"straw{i}", [(r*cs(a+d), y, .004+r*sn(a+d), .0048) for d, r, y in ((-30, .108+rnd.uniform(-.006, .008), .014), (0, .128+rnd.uniform(-.008, .008), .024+rnd.uniform(-.004, .006)), (32, .120+rnd.uniform(-.008, .016), .016))], (S1, S2)[i % 2]))
    nest.append(cyl("mat", [0, .004, .004], .105, .008, S2, round=.3))
    eggs = []
    for i, (x, z, c, yaw, y) in enumerate(((-.094, .034, "#d9ae45", 20, .030), (-.052, .086, "#3f93c9", -35, .029), (.062, .080, "#d96f92", 30, .029), (.102, .022, "#4f9d55", -15, .030), (-.090, -.042, "#c2683a", -50, .030))):
        eggs.append(E(f"egg{i}", (x, y, z), (.052, .040, .040), c, rotate=[0, yaw, 8]))
    return "Chocolate Easter bunny sitting in a straw nest among foil-wrapped eggs", [
        layer("Chocolate", "chocolate", [grp("bunny", [*body, *hd]), *ears, *nose], rough=.28, hollow=True), layer("Straw", "straw", nest),
        layer("Aluminium", "aluminium", eggs, rough=.3, metal=.55, hollow=True, finish="painted")], {"mount": "surface", "setting": ["home"], "depicts": "rabbit"}


@piece("pot_of_gold")
def pot_of_gold():
    # cauldron 34 cm with three feet, heaped with coins
    G, G2, G3, C1, C2 = "#e8b845", "#d6a536", "#bd8c2a", "#ffd766", "#f2c34a"
    pot = [shell("belly", [[.055, .040], [.110, .052], [.145, .085], [.156, .125], [.146, .170], [.120, .210], [.116, .226], [.132, .248], [.134, .258]], .012, G, inside=G3),
           torus("lip", [0, .258, 0], .128, .012, G), torus("neck", [0, .214, 0], .119, .0065, G2)]
    feet = [grp(f"foot{i}", [T("f", [(0, .068, .095, .026), (0, .034, .112, .016), (0, .016, .122, .017)], G2, .008), E("pad", (0, .010, .125), (.040, .020, .040), G2, .006)], rotate=[0, a, 0]) for i, a in enumerate((55, -55, 180))]
    handles = grp("handles", [E("lug", (.146, .180, 0), (.038, .040, .040), G2), grp("ring", [torus("r", [0, 0, 0], .038, .0085, G, axis="x")], at=[.163, .146, .010], rotate=[0, -42, 12])], mirror="x")
    def coin(n, x, y, z, tx, tz, yaw, c):
        return grp(n, [cyl("disc", [0, 0, 0], .030, .010, c, round=.25), cyl("face", [0, .006, 0], .022, .005, c, mode="sub"), cyl("boss", [0, .002, 0], .011, .005, c, round=.3)], at=P(x, y, z), rotate=[tx, yaw, tz])
    coins = [lathe("fill", [0, 0, 0], [[.10, .19], [.114, .235], [.075, .262], [.02, .275]], G3)]
    rnd = random.Random(7); k = 0
    for n, r, y, tilt in ((12, .100, .254, 24), (8, .065, .274, 18), (4, .032, .290, 14), (1, 0, .303, 0)):
        for i in range(n):
            a = i*360/n+rnd.uniform(-9, 9)+k*7
            x, z = r*sn(a), r*cs(a)
            coins.append(coin(f"c{k}", x, y+.010+rnd.uniform(-.005, .006), z, tilt*cs(a)+rnd.uniform(-7, 7), -tilt*sn(a)+rnd.uniform(-7, 7), rnd.uniform(0, 90), (C1, C2)[k % 2])); k += 1
    coins.append(coin("front", -.035, .262, .112, 55, 10, 0, C1))
    return "Pot of gold: three-footed cauldron with ring handles, heaped with gold coins", [
        layer("Brass", "brass", [*pot, *feet, handles], rough=.28, metal=.6, hollow=True), layer("Gold", "gold", coins, rough=.3, metal=.6, hollow=True)], {"setting": ["home"], "aka": ["pot of gold", "gold pot"]}


@piece("leprechaun_hat")
def leprechaun_hat():
    # top hat: opening 17 cm, 22 cm high, brim 31 cm, to be worn
    G, G2, G3, K, AU, SH = "#268a47", "#2fa054", "#1a6633", "#1d1c20", "#edc552", "#6fd055"
    hat = [grp("body", [lathe("crown", [0, 0, 0], [[.093, .006], [.087, .060], [.091, .130], [.101, .195], [.103, .212], [.096, .222], [.04, .225]], G),
                        lathe("brim", [0, 0, 0], [[.140, 0], [.154, .006], [.155, .014]], G),
                        lathe("open", [0, 0, 0], [[.085, -.02], [.080, .06], [.084, .13], [.092, .196], [.08, .210]], G3, mode="sub")]),
           torus("edge", [0, .017, 0], .148, .010, G2), torus("top_seam", [0, .213, 0], .0985, .0055, G2)]
    band = [grp("band", [lathe("b", [0, 0, 0], [[.102, .014], [.098, .040], [.097, .068]], K), cyl("in", [0, .04, 0], .086, .2, K, mode="sub")])]
    buckle = grp("buckle", [grp("frame", [bx("o", -.030, .030, -.028, .028, -.006, .007, AU, round=.2), bx("i", -.018, .018, -.016, .016, -.03, .03, AU, mode="sub")])], at=[sn(-18)*.102, .041, cs(-18)*.102], rotate=[0, -18, 0])
    leaves = [grp(f"leaf{i}", [E("a", (-.0095, .030, 0), (.026, .030, .012), SH), E("b", (.0095, .030, 0), (.026, .030, .012), SH), E("stalk", (0, .014, 0), (.014, .030, .011), SH, .010),
                               bx("vein", -.0010, .0010, .010, .040, .004, .02, G, mode="sub")], rotate=[0, 0, a]) for i, a in enumerate((0, 115, -115))]
    clover = grp("shamrock", [*leaves, E("mid", (0, 0, .001), (.016, .016, .013), SH), T("stem", [(0, 0, 0, .0048), (.006, -.022, 0, .0042), (.018, -.040, 0, .0040)], SH)],
                 at=[sn(32)*.098, .094, cs(32)*.098], rotate=[-2, 32, 0])
    return "Leprechaun's green felt top hat: curled brim, black band with a gold buckle, a shamrock", [
        layer("Felt", "felt", hat, hollow=True), layer("Leather", "leather", band, hollow=True), layer("Brass", "brass", [buckle]), layer("Felt_shamrock", "felt", [clover])], {
        "mount": "surface", "setting": ["home"], "sockets": {"worn": {"fits": "head", "at": [0, .015, 0], "size": .165}}}


@piece("valentine_heart")
def valentine_heart():
    # puffy stitched heart cushion 30 cm
    C, C2 = "#c9202c", "#9c141f"
    outline = grp("outline", [cyl("lobes", [.072, .190, 0], .085, .2, C, axis="z", mirror="x"),
                              plate("point", [(0, .012), (.1265, .1245), (.072, .19), (-.072, .19), (-.1265, .1245)], -.1, .1, C, soft=.014)])
    parts = [outline, E("puff", (0, .150, 0), (.43, .41, .110), C, .048, mode="intersect")]
    parts.append(bx("seam", -.25, .25, -.05, .35, -.0012, .0012, C2, mode="seam", blend=.004))
    return "Puffy red velvet heart with a stitched seam round its edge", [layer("Velvet", "velvet", [grp("heart", parts)], rough=.65, hollow=True)], {
        "mount": "surface", "setting": ["home"], "aka": ["heart box", "heart", "heart cushion"]}


@piece("love_letter")
def love_letter():
    # envelope 22 x 15 cm lying flat, flaps up, sealed with a wax heart
    A, B_, C_, D, RED, R2 = "#e8d8b4", "#f0e2c0", "#e2d0a8", "#f4e8ca", "#b51d28", "#cf3340"
    env = [bx("back", -.11, .11, 0, .005, -.075, .075, A, round=.2),
           flat("side_l", [(-.11, -.075), (-.012, .006), (-.11, .075)], .004, .0068, C_),
           flat("side_r", [(.11, -.075), (.012, .006), (.11, .075)], .004, .0068, C_),
           flat("bottom", [(-.108, .075), (0, -.008), (.108, .075)], .0045, .0085, B_),
           flat("top", [(-.11, -.075), (.11, -.075), (.008, .016), (-.008, .016)], .0065, .0105, D)]
    def heart(n, s, y0, y1, c, **k):
        return grp(n, [cyl("l", [-.0105*s, (y0+y1)/2, .010], .0145*s, y1-y0, c), cyl("r", [.0105*s, (y0+y1)/2, .010], .0145*s, y1-y0, c),
                       flat("v", [(-.0230*s, .010+.0092*s), (0, .010-.004*s), (.0230*s, .010+.0092*s), (0, .010+.033*s)], y0, y1, c)], **k)
    seal = [heart("wax", 1.12, .009, .0165, RED), heart("press", .78, .0145, .03, RED, mode="sub"), heart("boss", .66, .013, .0168, R2)]
    return "Love letter: cream envelope with folded flaps and a red wax heart seal", [layer("Paper", "paper", env), layer("Wax", "wax", [grp("seal", seal)], rough=.25)], {"mount": "surface", "setting": ["home"]}


@piece("rose_bouquet")
def rose_bouquet():
    # hand bouquet 50 cm: ten roses in a paper cone, tied with a ribbon
    KR, KR2, RED, RED2, RED3, LF, LF2, ST, RB = "#ecd3a6", "#dcc090", "#c3142b", "#a80c22", "#d92a3e", "#3f7a34", "#52903f", "#4f7a30", "#c0182c"
    def rose(n, at, d, tilt, yaw, c):
        k = [E("cup", (0, 0, 0), (d, d*.80, d), c),
             grp("swirl1", [cyl("o", [0, .32*d, 0], .345*d, .4*d, RED2), cyl("i", [0, .32*d, 0], .265*d, .6*d, RED2, mode="sub")], mode="sub"),
             grp("swirl2", [cyl("o", [.025*d, .36*d, 0], .185*d, .4*d, RED2), cyl("i", [.025*d, .36*d, 0], .105*d, .6*d, RED2, mode="sub")], mode="sub")]
        for i in range(5):
            a = math.tau*i/5+yaw
            k.append(grp(f"petal{i}", [E("p", (0, .06*d, 0), (.76*d, .64*d, .19*d), RED3 if c == RED else RED, rotate=[26, 0, 0])], at=P(.44*d*math.sin(a), -.02*d, .44*d*math.cos(a)), rotate=[0, round(math.degrees(a), 1), 0]))
        return grp(n, k, at=P(*at), rotate=[tilt, 0, round(-at[0]*260, 1)])
    heads = [(0, .452, .030, 34), (-.062, .436, -.010, 14), (.064, .440, -.006, 14), (.004, .470, -.052, -8), (-.040, .392, .062, 50), (.044, .390, .066, 52),
             (-.108, .385, .020, 30), (.108, .388, .016, 30), (-.055, .445, -.070, -16), (.066, .440, -.068, -16), (.002, .360, .088, 62)]
    roses = [rose(f"rose{i}", (x, y, z), .072, t, i*1.3, RED if i % 3 else "#b91027") for i, (x, y, z, t) in enumerate(heads)]
    bed = [lathe("bed", [0, 0, 0], [[.06, .26], [.10, .33], [.11, .37], [.07, .40], [.01, .41]], LF)]
    leaves = []
    for i, (a, r, y) in enumerate(((0, .125, .355), (45, .148, .385), (88, .150, .405), (135, .128, .440), (180, .105, .475), (225, .128, .440), (272, .150, .405), (315, .148, .385), (20, .06, .475), (-32, .12, .345))):
        leaves.append(grp(f"leaf{i}", [E("b", (0, .010, 0), (.040, .082, .011), (LF, LF2)[i % 2]), bx("rib", -.0012, .0012, -.02, .05, .004, .02, LF, mode="sub")], at=P(r*sn(a), y, r*cs(a)*.72), rotate=[round(22*cs(a), 1), 0, round(-38*sn(a), 1)]))
        if i not in (0, 9): leaves.append(rod(f"lstem{i}", [r*.3*sn(a), .30, r*.2*cs(a)], [r*sn(a), y, r*cs(a)*.72], .0038, ST))
    cone = [grp("cone", [lathe("o", [0, 0, 0], [[.034, .140], [.052, .185], [.150, .385], [.168, .430]], KR),
                         lathe("i", [0, 0, 0], [[.028, .130], [.046, .185], [.144, .385], [.166, .45]], KR2, mode="sub"),
                         plate("v_front", [(-.150, .50), (0, .300), (.150, .50)], 0, .3, KR, mode="sub"),
                         plate("v_side_r", [(.020, .50), (.175, .36), (.215, .50)], -.3, .0, KR, mode="sub", mirror="x"),
                         plate("v_back", [(-.05, .52), (0, .41), (.05, .52)], -.3, 0, KR, mode="sub")]),
            T("fold_r", [(.040, .170, .042, .0065), (.012, .230, .078, .0060), (-.040, .310, .108, .0050)], KR2),
            T("fold_l", [(-.040, .170, .042, .0065), (-.006, .215, .072, .0055), (.052, .295, .103, .0045)], KR)]
    stems = []
    for i in range(11):
        a = i*360/11
        stems.append(rod(f"stem{i}", [.052*sn(a), .006, .040*cs(a)], [.016*sn(a), .165, .016*cs(a)], .0050, ST))
    stems.append(cyl("bunch", [0, .150, 0], .024, .07, ST, round=.3))
    ribbon = [torus("wrap", [0, .160, 0], .042, .012, RB), E("knot", (0, .160, .056), (.030, .026, .022), RB),
              grp("bows", [grp("loop", [torus("l", [0, 0, 0], .022, .0075, RB, axis="z")], at=[.033, .166, .056], rotate=[0, 0, 14]),
                           T("tail", [(.006, .156, .060, .0075), (.030, .115, .068, .0068), (.045, .072, .066, .0065)], RB)], mirror="x")]
    return "Rose bouquet: eleven red roses with leaves in a kraft paper cone, stems below, red ribbon bow", [
        layer("Flower", "flower", roses, rough=.6), layer("Leaf", "leaf", [*bed, *leaves]), layer("Plant", "plant", stems), layer("Paper", "paper", cone, hollow=True), layer("Silk", "silk", ribbon, rough=.35)], {
        "mount": "held", "setting": ["home"], "aka": ["roses", "bouquet"]}


@piece("thanksgiving_turkey")
def thanksgiving_turkey():
    # roast turkey on an oval platter 48 x 36 cm
    W, RIM, SK, SK2, SK3, BONE, OR, GR = "#eeece4", "#d9d6cb", "#cd7526", "#bb6220", "#dd8c34", "#ecd3a4", "#e0902c", "#5c8a30"
    platter = [S("cylinder", "foot", [0, .006, 0], [.34, .012, .25], W), S("cylinder", "dish", [0, .015, 0], [.50, .012, .38], W, round=.3),
               grp("rim", [S("cylinder", "o", [0, .024, 0], [.50, .012, .38], RIM, round=.4), S("cylinder", "i", [0, .024, 0], [.45, .05, .33], RIM, mode="sub")])]
    bird = [E("body", (-.012, .100, 0), (.260, .150, .190), SK), E("breast", (-.052, .116, 0), (.180, .140, .170), SK3, .030), E("rear", (.078, .085, 0), (.120, .100, .130), SK, .030),
            T("cleft", [(-.140, .172, 0, .006), (-.060, .197, 0, .006), (.030, .185, 0, .006)], SK2, .012, mode="sub")]
    limbs = []
    for s, n in ((1, "r"), (-1, "l")):
        limbs += [T(f"thigh_{n}", [(.010, .070, s*.085, .038), (.060, .068, s*.108, .040), (.105, .100, s*.092, .034)], SK2, .010),
                  T(f"drum_{n}", [(.096, .092, s*.094, .036), (.135, .155, s*.066, .029), (.162, .190, s*.036, .013)], SK, .012),
                  T(f"wing_{n}", [(-.090, .115, s*.076, .026), (-.040, .070, s*.104, .022), (-.085, .048, s*.108, .016), (-.130, .044, s*.090, .009)], SK2, .006)]
    bones = []
    for s, n in ((1, "r"), (-1, "l")):
        bones += [rod(f"bone_{n}", [.156, .184, s*.042], [.178, .215, s*.028], .0085, BONE, round_=.5), E(f"knob_{n}", (.179, .216, s*.034), (.020, .020, .018), BONE, .004), E(f"knob2_{n}", (.182, .218, s*.021), (.019, .019, .018), BONE, .004)]
    veg = [E(f"potato{i}", (x, .040, z), (.042, .038, .042), (OR, "#cf7a1e")[i % 2]) for i, (x, z) in enumerate(((-.170, .085), (-.130, .118), (-.078, .140), (.150, .095), (.182, .058), (-.185, -.055), (.135, -.115), (-.095, -.133)))]
    veg += [E(f"sprout{i}", (x, .036, z), (.030, .030, .030), "#8aa53c") for i, (x, z) in enumerate(((.100, .128), (-.200, .040), (.195, -.040)))]
    greens = []
    for i, a in enumerate(range(0, 360, 20)):
        x, z = .197*cs(a), .142*sn(a)
        greens.append(E(f"leaf{i}", (x, .029+(i % 2)*.003, z), (.062, .012, .030), (GR, "#70a03a")[i % 2], rotate=[0, -a+(35 if i % 2 else -30), 0]))
    return "Roast turkey on an oval platter: golden breast, tied legs with bone ends, folded wings, roast vegetables and leaves", [
        layer("Porcelain", "porcelain", platter), layer("Poultry", "poultry", [grp("bird", bird), *limbs], rough=.3), layer("Bone", "bone", bones),
        layer("Vegetable", "vegetable", veg), layer("Leaf", "leaf", greens)], {"mount": "surface", "setting": ["kitchen"], "is": "roast_turkey", "aka": ["thanksgiving turkey", "turkey"]}


run(__file__)
