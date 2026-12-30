"""Sheet 5, rows 3 to 5: signs (40 to 50 cm), books, paper things."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *
from he01 import euler
import numpy as np

SIGN = {"setting": ["home"]}
def pt(a, r, x=0, y=0): return (x+r*cs(a), y+r*sn(a))
def chain(n, pts, r, c, **k):
    return grp(n, [rod(f"{n}{i}", a, b, r, c, round_=1) for i, (a, b) in enumerate(zip(pts, pts[1:]))], **k)
def quad(n, a, b, d, e, z0, z1, c, soft=0, **k):
    """poly() from four corners in any winding."""
    p = [a, b, d, e]; area = sum(u[0]*v[1]-v[0]*u[1] for u, v in zip(p, p[1:]+p[:1]))
    return poly(n, p if area > 0 else p[::-1], z0, z1, c, soft, **k)
def flat(n, kids, y=0, at=(0, 0)):
    """Lay shapes drawn in the xy plane (z = up out of the drawing) on the table: drawing y -> -z."""
    return grp(n, kids, at=[at[0], y, at[1]], rotate=[-90, 0, 0])

# ================================================================= signs
@piece("spiral")
def spiral():
    # 46 cm: one tube, three turns, standing on its outer turn
    R0, R1, t, turns = .03, .212, .017, 3
    pts = []
    for i in range(109):
        s = i/108; a = -90-360*turns*(1-s); r = R0+(R1-R0)*s; pts.append((r*cs(a), r*sn(a)))
    low = min(p[1] for p in pts)-t
    return "Spiral sign 45 cm: one steel tube wound three turns", [layer("Steel", "stainless_steel", [chain("coil", [(x, y-low, 0) for x, y in pts], t, "#b9bec4")], rough=.3)], SIGN

@piece("infinity_symbol")
def infinity_symbol():
    # 60 x 29 cm tube figure eight; one strand passes over the other
    a, t = .272, .027
    pts = []
    for i in range(73):
        u = math.radians(i*5); d = 1+math.sin(u)**2
        pts.append((a*math.cos(u)/d, a*1.3*math.sin(u)*math.cos(u)/d, t*.95*math.sin(u)))
    low = min(p[1] for p in pts)-t
    return "Infinity sign 60 cm: steel tube, over and under at the crossing", [layer("Steel", "stainless_steel", [chain("loop", [(x, y-low, z) for x, y, z in pts], t, "#b9bec4")], rough=.3)], SIGN

@piece("puzzle_piece")
def puzzle_piece():
    # 45 cm high, 7 cm deep: tabs top, left, right; socket below
    C = "#d2443c"; h = .14; D = .07
    def knob(n, dx, dy, at, mode="add"):
        x, y = at
        neck = quad("neck", (x-dy*.036-dx*.02, y+dx*.036-dy*.02), (x+dy*.036-dx*.02, y-dx*.036-dy*.02), (x+dy*.033+dx*.07, y-dx*.033+dy*.07), (x-dy*.033+dx*.07, y+dx*.033+dy*.07), -D/2, D/2, C, blend=0)
        head = cyl("head", [x+dx*.078, y+dy*.078, 0], .058, D, C, axis="z", round=.3, blend=.012)
        return grp(n, [neck, head], mode=mode, blend=.012)
    cy = h
    body = [box("body", [0, cy, 0], [2*h, 2*h, D], C, round=.22),
            knob("top", 0, 1, (0, cy+h)), knob("left", -1, 0, (-h, cy)), knob("right", 1, 0, (h, cy)),
            grp("socket", [box("neck", [0, .03, 0], [.068, .09, .2], C), cyl("head", [0, .08, 0], .058, .2, C, axis="z")], mode="sub", blend=.014)]
    return "Puzzle piece 41 cm: three tabs, one socket, bevelled", [layer("Plastic", "plastic", [grp("piece", body)])], SIGN

@piece("target_sign_crosshair")
def target_sign_crosshair():
    # 49 cm: stepped rings, crosshair bars in front
    K, W = "#3b3b3e", "#eceae4"; R = .245; y = R
    rings = [cyl(f"r{i}", [0, y, z], r, .03, c, axis="z", round=.25) for i, (r, z, c) in enumerate(((.205, 0, K), (.174, .006, W), (.128, .012, K), (.084, .018, W), (.038, .024, K)))]
    bars = [box("h", [0, y, .040], [2*R, .024, .018], K, round=.3), box("v", [0, y, .040], [.024, 2*R, .0184], K, round=.3),
            box("feet", [0, y-.222, .016], [.022, .046, .03], K, round=.3), box("ends", [.222, y, .016], [.046, .022, .03], K, round=.3, mirror="x"), box("tip", [0, y+.222, .016], [.022, .046, .03], K, round=.3),
            cyl("dot", [0, y, .045], .026, .016, K, axis="z", round=.4)]
    return "Target sign 49 cm: stepped rings and crosshair", [layer("Steel", "steel", rings+bars, finish="painted")], SIGN

@piece("recycling_symbol")
def recycling_symbol():
    # 47 cm wide: three folded arrows chasing round a triangle
    C, C2 = "#4e9e45", "#62b455"; R, w = .235, .088
    V = [np.array(pt(90+120*k, R)) for k in range(3)]
    arrows = []
    for k in range(3):
        P0, Vk, P1 = V[(k-1) % 3], V[k], V[(k+1) % 3]
        def side(a, b):
            u = (b-a)/np.linalg.norm(b-a); n = np.array([-u[1], u[0]])
            if np.dot(n, -(a+b)/2) < 0: n = -n
            return u, n, float(np.linalg.norm(b-a))
        u, n, L = side(P0, Vk); v, m, _ = side(Vk, P1); h = w/2
        inner = Vk - Vk/np.linalg.norm(Vk)*w
        outer = Vk + Vk/np.linalg.norm(Vk)*w
        a0 = P0+u*L*.47; o1 = outer-u*.05; o2 = outer+v*.05
        tail = poly_any(f"tail{k}", [a0-n*h, a0+n*h, inner, o2, o1], -.026, .024, C)
        b0 = Vk+v*L*.235
        fold = poly_any(f"fold{k}", [inner, b0+m*h, b0-m*h, o2], -.030, .032, C2)
        hb = Vk+v*L*.22; tip = Vk+v*L*.405
        head = poly_any(f"head{k}", [hb+m*w*.98, hb-m*w*.98, tip], -.030, .032, C2)
        arrows += [tail, fold, head]
    low = -R/2 - w/2
    return "Recycling sign: three folded green arrows", [layer("Plastic", "plastic", [grp("arrows", arrows, at=[0, -low, 0])])], SIGN
def poly_any(n, pts, z0, z1, c, soft=.005):
    p = [(float(a[0]), float(a[1])) for a in pts]
    if sum(u[0]*v[1]-v[0]*u[1] for u, v in zip(p, p[1:]+p[:1])) < 0: p = p[::-1]
    return poly(n, p, z0, z1, c, soft)

@piece("radioactive_barrel_sign")
def radioactive_barrel_sign():
    # small yellow drum 46 cm high, 31 across, trefoil bent round the front
    Y, K = "#e8b81e", "#2c2a28"; R = .150
    prof = [[R-.006, 0], [R+.008, .006], [R+.008, .018], [R, .024], [R, .136], [R+.009, .146], [R+.009, .160], [R, .170], [R, .290], [R+.009, .300], [R+.009, .314], [R, .324], [R, .436], [R+.008, .442], [R+.008, .454], [R-.002, .46]]
    drum = [lathe("drum", [0, 0, 0], prof, Y), cyl("recess", [0, .46, 0], R-.014, .03, Y, mode="sub", round=0),
            cyl("bung", [.075, .449, .02], .030, .012, Y, round=.3), cyl("bung2", [-.08, .448, -.03], .018, .010, Y, round=.3)]
    cy, z0, z1 = .230, 0, .2
    wedges = grp("wedges", [poly(f"w{i}", [(0, cy), pt(a-30, .11, 0, cy), pt(a+30, .11, 0, cy)], z0-.01, z1+.01, K) for i, a in enumerate((270, 30, 150))], mode="intersect")
    blades = grp("blades", [cyl("o", [0, cy, .1], .068, .2, K, axis="z"), cyl("i", [0, cy, .1], .027, .3, K, axis="z", mode="sub"), wedges])
    decal = grp("sign", [grp("ring", [cyl("o", [0, cy, .1], .098, .2, K, axis="z"), cyl("i", [0, cy, .1], .083, .3, K, axis="z", mode="sub")]),
                         blades, cyl("dot", [0, cy, .1], .018, .2, K, axis="z"),
                         cyl("skin", [0, cy, 0], R+.004, .3, K, mode="intersect"), cyl("core", [0, cy, 0], R-.012, .4, K, mode="sub")])
    return "Yellow drum with rolling hoops, two bungs and a radiation trefoil", [layer("Steel", "steel", drum, finish="painted", hollow=True), layer("Steel_black", "steel", [decal], finish="painted")], SIGN

@piece("stop_hand_sign")
def stop_hand_sign():
    # open right hand 46 cm: four fingers of different length, thumb out to +x, one bevelled body
    C = "#d8603f"; D = .06; t = .0265
    def finger(n, x0, y0, x1, y1, r=t): return rod(n, [x0, y0, 0], [x1, y1, 0], r, C, round_=1, blend=.006)
    palm = [cyl("heel", [-.012, .108, 0], .108, D, C, axis="z"), box("mid", [-.014, .165, 0], [.214, .12, D], C, round=.2, blend=.02),
            finger("index", .064, .21, .070, .425), finger("middle", .010, .22, .010, .46, .027), finger("ring", -.045, .22, -.050, .438), finger("little", -.097, .19, -.110, .375, .0245),
            spl("thumb", [[.03, .075, 0, .045], [.085, .12, 0, .041], [.128, .185, 0, .031], [.150, .255, 0, .028]], C, blend=.028),
            box("slab", [0, .25, 0], [.6, .6, D-.006], C, mode="intersect", round=.0, blend=.012),
            spl("crease", [[-.01, .045, .030, .006], [.012, .12, .030, .0065], [.055, .165, .030, .006], [.10, .172, .030, .005]], C, mode="sub", blend=.008)]
    return "Stop hand sign 46 cm: open palm, solid and bevelled", [layer("Plastic", "plastic", [grp("hand", palm)])], SIGN

def strokes(ch):
    """A, B, C as polylines, in a box -1..1."""
    if ch == "A": return [[(-.75, -1), (0, 1), (.75, -1)], [(-.42, -.3), (.42, -.3)]]
    if ch == "B": return [[(-.6, -1), (-.6, 1), (.15, 1), (.55, .78), (.55, .3), (.15, .05), (-.6, .05)], [(.15, .05), (.68, -.22), (.68, -.75), (.25, -1), (-.6, -1)]]
    return [[(.8*cs(a)+.08, sn(a)) for a in range(45, 316, 27)]]

@piece("letter_blocks")
def letter_blocks():
    # three toy blocks 22 cm, two below and one on top
    W, S_ = "#d9ae72", .22; h = S_/2; COL = {"A": "#c9473a", "B": "#3f6fb5", "C": "#d9a520"}
    wood, paint = [], {k: [] for k in COL}
    for i, (ch, at, turn) in enumerate((("B", (-.122, h, 0), 6), ("C", (.122, h, .006), -9), ("A", (0, 3*h-.001, -.004), 14))):
        wood.append(box(f"cube{i}", list(at), [S_]*3, W, round=.1, rotate=[0, turn, 0]))
        faces = []
        for j, rot in enumerate(([0, 0, 0], [0, 90, 0], [0, -90, 0], [0, 180, 0], [-90, 0, 0])):
            letter = "ABC"[("ABC".index(ch)+(0, 1, 2, 0, 1)[j]) % 3]
            z = h+.001
            frame = [box("t", [0, .082, z], [.182, .018, .008], COL[ch], round=.3), box("b", [0, -.082, z], [.182, .018, .008], COL[ch], round=.3),
                     box("s", [.082, 0, z], [.018, .182, .0084], COL[ch], round=.3, mirror="x")]
            ink = [chain(f"l{n}", [(x*.042, y*.052, h) for x, y in line], .011, COL[ch]) for n, line in enumerate(strokes(letter))]
            faces.append(grp(f"face{j}", frame+ink, rotate=rot))
        paint[ch].append(grp(f"block{i}", [grp("faces", faces)], at=list(at), rotate=[0, turn, 0]))
    return "Three wooden letter blocks with raised A, B and C", [layer("Pine", "pine", wood)]+[layer(f"Pine_{n}", "pine", paint[k], finish="painted") for k, n in (("A", "red"), ("B", "blue"), ("C", "yellow"))], {"setting": ["home"], "mount": "surface"}

# ================================================================= books
PAGE, LINE = "#efe3c4", "#c9b48a"
def book(W, D, T, C, ct=.005, soft=.3, sw=None, lines=5):
    """Closed book lying flat, spine at -x: (case, front board, pages, pivot x)."""
    sw = sw or min(T*.55, .034); x0, x1 = -W/2, W/2; sx = x0+sw/2; ov = .007
    spine = grp("spine", [cyl("round", [sx, T/2, 0], .5, D, C, axis="z", round=.04) | {"size": [sw, D, T]},
                          bx("keep", x0-.01, sx+.0008, -.01, T+.01, -D, D, C, mode="intersect")])
    def board(n, y0, y1, gy):
        return grp(n, [bx("plate", sx, x1, y0, y1, -D/2, D/2, C, round=soft),
                       cyl("groove", [sx+.013, gy, 0], .0032, D+.02, C, axis="z", mode="sub", blend=.001)])
    back = board("back_board", 0, ct, -.0012); front = board("front_board", T-ct, T, T+.0012)
    px = x1-ov
    pages = [bx("block", sx, px, ct-.0004, T-ct+.0004, -D/2+ov, D/2-ov, PAGE),
             cyl("hollow", [px+.5*T-.0025, T/2, 0], .5, D, LINE, axis="z", mode="sub") | {"size": [T, D, T*1.15]}]
    step = (T-2*ct)/(lines+1)
    pages.append(grp("leaves", [bx("leaf", -W, W, -.0006, .0006, -D, D, LINE)], at=[0, ct+step, 0], repeat=lin(1, lines, 1, 0, step, 0), mode="seam", blend=.0016))
    return [back, spine], front, grp("pages", pages), sx

def hinged(mat, W, D, T, C, ct=.005, soft=.3, deco=(), case_extra=(), more=(), finish=None, **bk):
    case, front, pages, sx = book(W, D, T, C, ct, soft, **bk)
    ls = [layer(mat, mat.lower(), case+list(case_extra), finish=finish), layer(f"{mat}_cover", mat.lower(), [front, *deco], finish=finish), layer("Paper", "paper", [pages]), *more]
    cov = [f"{mat}_cover"] + [l["name"] for l in more if l["name"].endswith("_cover")]
    return ls, {"mount": "surface", "setting": ["home", "library", "school"], "parts": {"cover": part(cov, "hinge", [sx, T-ct/2, 0], [0, 0, 1])}}

def ribbon(W, D, T, c, x=.012):
    z = D/2
    return chain("ribbon", [(x, T*.5, z-.02), (x+.002, T*.45, z-.002), (x+.006, .0035, z+.004), (x+.012, .0035, z+.030)], .0035, c)
def bands(W, D, T, c, zs, width=.006, sw=None):
    sw = sw or min(T*.55, .034); sx = -W/2+sw/2
    return [grp(f"band{i}", [cyl("o", [sx, T/2, z], .5, width, c, axis="z") | {"size": [sw+.0026, width, T+.0016]},
                             bx("keep", -W, sx-.001, -.02, T+.02, -D, D, c, mode="intersect")]) for i, z in enumerate(zs)]
def frame(n, cx, cz, w, d, y, c, t=.0035, h=.0018):
    return grp(n, [box("a", [cx, y, cz-d/2], [w+t, h, t], c), box("b", [cx, y, cz+d/2], [w+t, h, t], c), box("c", [cx-w/2, y+.0001, cz], [t, h, d], c), box("d", [cx+w/2, y+.0001, cz], [t, h, d], c)])

@piece("diary")
def diary():
    # 13 x 19 x 3.6 cm soft leather journal with a snap strap
    W, D, T = .135, .19, .036; C, C2, BR = "#8a4a2a", "#7a3f22", "#c9a45a"
    case, front, pages, sx = book(W, D, T, C, ct=.0055, soft=.45, lines=4)
    front["children"].append(grp("stitch", [frame("s", .008, 0, W-.036, D-.018, T, C, t=.0022, h=.003)], mode="sub"))
    x1 = W/2
    top = [bx("tongue", x1-.036, x1+.0035, T-.0008, T+.005, -.017, .017, C2, round=.4), cyl("end", [x1-.036, T+.0021, 0], .017, .0058, C2, round=.3),
           cyl("stud", [x1-.033, T+.006, 0], .0075, .004, BR, round=.6), bx("turn", x1-.002, x1+.0045, T-.014, T+.005, -.0172, .0172, C2, round=.4)]
    low = [bx("side", x1-.0015, x1+.004, .001, T-.012, -.0168, .0168, C2, round=.3), bx("under", x1-.02, x1+.003, 0, .004, -.0166, .0166, C2, round=.3)]
    rib = ribbon(W, D, T, "#a5522f")
    return "Leather diary: rounded spine, stitched cover, snap strap, ribbon", [layer("Leather", "leather", case+low+[rib]), layer("Leather_cover", "leather", [front, *top[:2], top[3]]), layer("Brass_cover", "brass", [top[2]]), layer("Paper", "paper", [pages])], {"mount": "surface", "setting": ["home"], "parts": {"cover": part(["Leather_cover", "Brass_cover"], "hinge", [sx, T-.0028, 0], [0, 0, 1])}}

@piece("dictionary")
def dictionary():
    # 18 x 25 x 8 cm
    W, D, T = .18, .25, .08; C, G = "#7d2c38", "#c9a45a"
    ls, tg = hinged("Leather", W, D, T, C, ct=.0065, case_extra=bands(W, D, T, G, (-.085, -.065, .065, .085)), lines=7)
    return "Thick dictionary: rounded spine with gilt bands, hinge groove, lined page edges", ls, tg

@piece("textbook")
def textbook():
    # 20 x 26 x 5 cm, cloth bound
    W, D, T = .20, .265, .05
    ls, tg = hinged("Cloth", W, D, T, "#3f7a52", ct=.0058, soft=.2, lines=5)
    return "Green textbook: cloth boards over the page block", ls, tg

@piece("stack_of_books")
def stack_of_books():
    # five books, about 24 x 30 cm, 23 cm high
    cols = ("#4a4668", "#2f6a6e", "#b0713b", "#8a3a3c", "#5d7848")
    case, fronts, pages = [], [], []; y = 0
    for i, (w, d, t, dx, dz, a) in enumerate(((.19, .265, .048, 0, 0, 3), (.185, .255, .044, .006, .004, -4), (.18, .25, .052, -.006, -.002, 2), (.172, .235, .040, .004, .002, -3), (.165, .225, .044, -.002, 0, 6))):
        c, f, p, sx = book(w, d, t, cols[i], lines=4)
        def put(n, kids): return grp(f"{n}{i}", kids, at=[dx, y, dz], rotate=[0, a, 0])
        case.append(put("case", c+[f]+bands(w, d, t, "#c9a45a", (-d*.34, -d*.28, d*.28, d*.34), .005))); pages.append(put("block", [p])); y += t-.0004
    return "Stack of five old books, each a little askew", [layer("Cloth", "cloth", case), layer("Paper", "paper", pages)], {"mount": "surface", "setting": ["home", "library"]}

@piece("open_book")
def open_book():
    # 34 x 23 cm, lying open: two humped page blocks on a flat case
    W, D, ct = .17, .235, .0055; C, P_ = "#8a3a30", "#f3ead2"
    case = [bx("board", .006, W, 0, ct, -D/2, D/2, C, round=.3, mirror="x"),
            cyl("back", [0, .0045, 0], .012, D, C, axis="z", round=.1) | {"size": [.03, D, .009]}]
    prof = [(0, .011), (.008, .020), (.022, .0285), (.045, .032), (.075, .030), (.11, .026), (.156, .022)]
    z = D/2-.008
    blocks = [quad(f"q{i}", (a, ct-.0006), (b if i < 5 else W-.006, ct-.0006), (b, hb), (a, ha), -z, z, P_) for i, ((a, ha), (b, hb)) in enumerate(zip(prof, prof[1:]))]
    leaves = grp("leaves", [bx("leaf", -.01, .2, -.0006, .0006, -D, D, LINE)], at=[0, .0095, 0], repeat=lin(1, 4, 1, 0, .0033, 0), mode="seam", blend=.0014)
    half = grp("half", blocks+[leaves], mirror="x")
    return "Open book: case showing all round, two curved page blocks meeting in the gutter", [layer("Cloth", "cloth", case), layer("Paper", "paper", [half])], {"mount": "surface", "setting": ["home", "library", "school"]}

@piece("comic_book")
def comic_book():
    # 17 x 26 cm, 8 mm, stapled; a burst and a blank title panel
    W, D, T = .17, .26, .008; x0 = -W/2
    cov = [bx("back", x0+.004, W/2, 0, .0022, -D/2, D/2, "#c23a2e", round=.2), cyl("fold", [x0+.004, T/2, 0], .004, D, "#c23a2e", axis="z", round=.1)]
    pages = [bx("block", x0+.004, W/2-.0035, .0018, .0062, -D/2+.003, D/2-.003, PAGE), grp("leaves", [bx("leaf", -W, W, -.0004, .0004, -D, D, LINE)], at=[0, .0033, 0], repeat=lin(1, 2, 1, 0, .0016, 0), mode="seam", blend=.0011)]
    front = [bx("front", x0+.004, W/2, .0058, T, -D/2, D/2, "#2f4f8a", round=.2)]
    def star(n, r0, r1, pts, c, z1):
        tri = [poly(f"{n}{i}", [(0, 0), pt(a-200/pts, r0), pt(a, r1[i % len(r1)]), pt(a+200/pts, r0)], 0, z1, c) for i, a in enumerate(360*j/pts+90 for j in range(pts))]
        return grp(n, tri)
    art = [flat("burst", [star("o", .03, (.077, .066, .074), 13, "#d9482f", .001), star("m", .024, (.056, .046), 11, "#f0a32c", .0017), star("i", .017, (.034, .03), 9, "#f7df62", .0024)], y=T-.0002, at=(.004, .022)),
           bx("title", -.052, .066, T-.0002, T+.0018, -.112, -.074, "#f4d34a", round=.1), bx("price", -.070, -.056, T-.0002, T+.0016, -.112, -.086, "#e9e4d8"), bx("corner", -.066, -.032, T-.0002, T+.0017, .088, .108, "#e9e4d8")]
    staples = [bx("staple", x0-.0012, x0+.0012, T/2-.0012, T/2+.0012, z-.011, z+.011, "#b9bec4", round=.5) for z in (-.06, .06)]
    return "Comic: thin stapled booklet, burst on the cover, blank title panel", [layer("Paper", "paper", cov+pages, finish="printed"), layer("Paper_cover", "paper", front+art, finish="printed"), layer("Steel", "steel", staples)], {"mount": "surface", "setting": ["home"], "parts": {"cover": part(["Paper_cover"], "hinge", [x0+.004, .007, 0], [0, 0, 1])}}

@piece("picture_book")
def picture_book():
    # 23 x 30 x 2 cm, a tree on a hill on the cover
    W, D, T = .23, .30, .022
    case, front, pages, sx = book(W, D, T, "#86bfd8", ct=.0055, lines=3)
    y = T-.0003
    def lay(n, h, c, shapes): return grp(n, shapes+[bx("win", -.085, .105, y, y+h, -.135, .135, c, mode="intersect")])
    disc = lambda n, x, z, rx, rz, c: cyl(n, [x, y, z], .5, .02, c) | {"size": [2*rx, .02, 2*rz]}
    hill = lay("hill", .0012, "#8cba4a", [disc("h1", .06, .17, .13, .11, "#8cba4a"), disc("h2", -.06, .17, .10, .09, "#8cba4a")])
    path = lay("path", .0019, "#e3c987", [disc("p1", .02, .125, .022, .03, "#e3c987"), disc("p2", .035, .098, .012, .025, "#e3c987"), disc("p3", .03, .078, .006, .018, "#e3c987")])
    trunk = [bx("trunk", -.040, -.022, y, y+.0024, -.015, .085, "#7a5232", round=.3), rod("limb", [-.031, y+.0005, .02], [-.006, y+.0005, -.025], .0042, "#7a5232")]
    crown = grp("crown", [disc(f"c{i}", x, z, r, r, "#5f9438") for i, (x, z, r) in enumerate(((-.031, -.06, .048), (-.058, -.028, .028), (.0, -.032, .032), (-.012, -.072, .03), (-.05, -.075, .027)))]+[bx("h", -.2, .2, y, y+.0032, -.2, .2, "#5f9438", mode="intersect")])
    cloud = lay("cloud", .001, "#f2f4ee", [disc("k1", .06, -.085, .026, .014, "#f2f4ee"), disc("k2", .08, -.078, .022, .012, "#f2f4ee")])
    art = [hill, path, *trunk, crown, cloud]
    return "Picture book: large, thin, a tree on a hill on the front", [layer("Cardboard", "cardboard", case), layer("Cardboard_cover", "cardboard", [front, *art], finish="printed"), layer("Paper", "paper", [pages])], {"mount": "surface", "setting": ["home", "school"], "parts": {"cover": part(["Cardboard_cover"], "hinge", [sx, T-.0028, 0], [0, 0, 1])}}

@piece("atlas")
def atlas():
    # 27 x 36 x 3.4 cm, a globe stamped on the front
    W, D, T = .27, .36, .036; C, G, L = "#3a6597", "#8fb3d4", "#3a6597"
    y = T-.0003; cx = .012; R = .085
    disc = cyl("sea", [cx, y+.0006, 0], R, .0018, G)
    def land(n, pts): return grp(n, [cyl(f"{n}{i}", [cx+x, y+.0014, z], .5, .0018, L) | {"size": [2*a, .0018, 2*b]} for i, (x, z, a, b) in enumerate(pts)])
    lands = [land("america", [(-.040, -.040, .030, .022), (-.026, -.020, .014, .016), (-.022, .006, .008, .016), (-.006, .028, .019, .018), (-.008, .050, .009, .018)]),
             land("africa", [(.047, .008, .023, .022), (.052, .034, .012, .022), (.038, -.040, .020, .012), (.062, -.028, .012, .020)]), land("ice", [(.006, -.070, .014, .008)])]
    ring_ = torus("rim", [cx, y+.0008, 0], R+.007, .0014, G)
    ls, tg = hinged("Cloth", W, D, T, C, ct=.0062, soft=.2, deco=[disc, ring_, *lands], case_extra=[ribbon(W, D, T, "#2b4a70", x=-.075)], lines=4)
    return "Atlas: big blue cloth book with a globe on the cover and a ribbon", ls, tg

@piece("encyclopedia_set")
def encyclopedia_set():
    # three standing volumes, spines to the front: 29 high, 21 deep, 6.6 thick
    W, D, T = .21, .29, .066; C, G, K = "#27365a", "#c9a45a", "#1c2238"
    rot = euler(np.array([[0, -1, 0], [0, 0, 1], [-1, 0, 0]]))
    case, pages, gilt = [], [], []
    for i in range(3):
        c, f, p, sx = book(W, D, T, C, ct=.0062, lines=4)
        def put(n, kids): return grp(f"{n}{i}", kids, at=[(i-1)*(T-.0004)+T/2, D/2, 0], rotate=rot)
        case.append(put("case", c+[f]+bands(W, D, T, K, (.050,), .050)))
        pages.append(put("block", [p]))
        gilt.append(put("gilt", bands(W, D+.002, T+.0012, G, (.130, .114, .080, .020, -.092, -.108, -.130), .004)))
    return "Three encyclopedia volumes standing, gilt bands on rounded spines", [layer("Leather", "leather", case), layer("Brass", "brass", gilt), layer("Paper", "paper", pages)], {"mount": "surface", "setting": ["home", "library"]}

# ================================================================= paper
def rules(n, x0, x1, zs, y, c, w=.0016):
    return [bx(f"{n}{i}", x0, x1, y-.0006, y+.0005, z-w/2, z+w/2, c) for i, z in enumerate(zs)]

@piece("notepad")
def notepad():
    # 14 x 21 cm pad, the used sheets rolled over the top
    W, D = .14, .21; P_, B = "#f4ecd4", "#c7a272"; x = W/2
    back = [bx("board", -x, x, 0, .003, -D/2, D/2, B, round=.3)]
    block = [bx("block", -x+.002, x-.002, .0026, .016, -D/2+.008, D/2-.004, P_, round=.05), grp("leaves", [bx("leaf", -W, W, -.0005, .0005, -D, D, LINE)], at=[0, .006, 0], repeat=lin(1, 3, 1, 0, .0034, 0), mode="seam", blend=.0014)]
    roll = grp("roll", [cyl("o", [0, .026, -D/2+.014], .0125, W-.004, P_, axis="x", round=.08), cyl("i", [0, .026, -D/2+.014], .0075, W, LINE, axis="x", mode="sub")])
    neck = bx("neck", -x+.002, x-.002, .014, .020, -D/2+.008, -D/2+.022, P_, round=.3)
    lines = rules("r", -x+.008, x-.008, [-.052+.017*i for i in range(9)], .016, "#9db6cc")+[bx("margin", -x+.022, -x+.0236, .0154, .0166, -.066, D/2-.008, "#d58a80")]
    return "Notepad: cardboard back, page block, rolled-over top sheets, ruled lines", [layer("Cardboard", "cardboard", back), layer("Paper", "paper", [grp("pages", block), neck, roll, *lines])], {"mount": "surface", "setting": ["office", "school", "home"]}

@piece("spiral_notebook")
def spiral_notebook():
    # 15 x 21 cm, wire binding through punched holes
    W, D, T = .15, .21, .016; C, S_ = "#2f446b", "#aeb4bb"
    R, t = .0105, .0017; yc = R+t; y0, y1 = yc-T/2, yc+T/2; x0 = -W/2; rx = x0+.002; hx = x0+.0088
    n, p = 14, .0136
    def punched(name, a, b, c):
        return grp(name, [bx("plate", x0, W/2, a, b, -D/2, D/2, c, round=.25), grp("punch", [cyl("hole", [hx, (a+b)/2, 0], .0027, .03, c)], at=[0, 0, -p*(n-1)/2], repeat=lin(1, 1, n, 0, 0, p), mode="sub")])
    back = punched("back", y0, y0+.0028, "#8a8f98"); front = punched("front", y1-.0028, y1, C)
    pages = [bx("block", x0+.0005, W/2-.003, y0+.0024, y1-.0024, -D/2+.003, D/2-.003, PAGE),
             grp("punch", [cyl("hole", [hx, yc, 0], .0027, .03, LINE)], at=[0, 0, -p*(n-1)/2], repeat=lin(1, 1, n, 0, 0, p), mode="sub"),
             grp("leaves", [bx("leaf", -W, W, -.0005, .0005, -D, D, LINE)], at=[0, y0+.0055, 0], repeat=lin(1, 3, 1, 0, .0026, 0), mode="seam", blend=.0012)]
    wire = grp("wire", [torus("loop", [rx, yc, 0], R, t, S_, axis="z")], at=[0, 0, -p*(n-1)/2], repeat=lin(1, 1, n, 0, 0, p))
    return "Spiral notebook: blue cover, wire loops through punched holes, grey back", [layer("Cardboard", "cardboard", [back]), layer("Cardboard_cover", "cardboard", [front]), layer("Paper", "paper", [grp("pages", pages)]), layer("Steel", "steel", [wire])], {"mount": "surface", "setting": ["office", "school", "home"], "parts": {"cover": part(["Cardboard_cover"], "hinge", [hx, y1-.0014, 0], [0, 0, 1])}}

@piece("library_card")
def library_card():
    # kraft pocket 9.5 x 11 cm with the date card standing out of it, lying flat
    K, K2, P_ = "#d4ad75", "#c29a62", "#f1e8cf"
    back = [bx("back", -.047, .047, -.055, .050, 0, .0022, K2, round=.1)]
    front = grp("front", [bx("sheet", -.047, .047, -.055, .030, .0030, .0052, K, round=.1), cyl("thumb", [0, .030, .004], .017, .02, K, axis="z", mode="sub")])
    sides = [bx("glue", .040, .047, -.055, .030, .0016, .0036, K, mirror="x"), bx("foot", -.047, .047, -.055, -.048, .0016, .0037, K), bx("flap", -.043, .043, -.040, -.038, .0048, .0058, K2)]
    card = bx("card", -.037, .037, -.046, .074, .0018, .0034, P_, round=.1)
    ink = [bx(f"row{i}", -.031, .031, y, y+.0014, .0030, .0040, "#7f98ad") for i, y in enumerate((.063, .052, .044, .036))]+[bx(f"col{i}", x, x+.0014, .020, .052, .0030, .0039, "#7f98ad") for i, x in enumerate((-.012, .008))]
    return "Library card pocket with thumb notch and ruled date card", [layer("Paper", "paper", [flat("pocket", back+[front]+sides, y=0, at=(0, .009))]), layer("Cardboard", "cardboard", [flat("datecard", [card]+ink, y=0, at=(0, .009))])], {"mount": "surface", "setting": ["library", "school"]}

@piece("bookmark")
def bookmark():
    # leather strip 5 x 19 cm, swallow tail, eyelet and tied cord
    C, C2, G = "#b8323a", "#9c252e", "#b9bec4"; T = .0042
    strip = grp("strip", [bx("leather", -.025, .025, 0, T, -.085, .105, C, round=.2),
                          flat("notch", [poly("v", [(-.0252, -.032), (.0252, -.032), (0, .004)], -.02, .02, C)], y=0, at=(0, .105-.032)) | {"mode": "sub"},
                          grp("stitch", [frame("s", 0, .01, .037, .136, T, C, t=.0016, h=.0022)], mode="sub"),
                          cyl("hole", [0, T/2, -.072], .004, .02, C, mode="sub")])
    eye = torus("eyelet", [0, T, -.072], .0055, .0015, G)
    cord = [chain("loop", [(0, .0032, -.074), (-.001, T+.002, -.083), (.001, .0028, -.094)], .0026, C2),
            ball("knot", [.001, .0042, -.095], [.010, .0084, .009], C2),
            chain("end1", [(.001, .003, -.095), (-.008, .0026, -.110), (-.010, .0026, -.130)], .0024, C2), chain("end2", [(.001, .003, -.095), (.012, .0026, -.108), (.021, .0026, -.124)], .0024, C2)]
    return "Red leather bookmark: stitched edge, swallow tail, eyelet with knotted cord", [layer("Leather", "leather", [strip]), layer("Steel", "steel", [eye]), layer("Cotton", "cotton", cord)], {"mount": "surface", "setting": ["home", "library"]}

@piece("sticky_notes")
def sticky_notes():
    # 7.6 cm square pad, 2.2 cm high, top sheet curling up at the front
    Y, Y2, Y3 = "#f6e27a", "#d9c25a", "#f9ea94"; h = .038
    pad = [bx("pad", -h, h, 0, .019, -h, h, Y, round=.04), grp("leaves", [bx("leaf", -.1, .1, -.0005, .0005, -.1, .1, Y2)], at=[0, .0035, 0], repeat=lin(1, 5, 1, 0, .0031, 0), mode="seam", blend=.0014)]
    path = [(-h, .0196), (.004, .0196), (.018, .0214), (.028, .0250), (.037, .0318)]   # (z, y)
    top = [quad(f"s{i}", (a, ya-.001), (b, yb-.001), (b, yb+.0012), (a, ya+.0012), -h+.0005, h-.0005, Y3) for i, ((a, ya), (b, yb)) in enumerate(zip(path, path[1:]))]
    return "Sticky note pad with the top note curling up", [layer("Paper", "paper", [grp("pad", pad), grp("sheet", top, rotate=[0, -90, 0])])], {"mount": "surface", "setting": ["office", "home"]}

@piece("index_cards")
def index_cards():
    # 12.7 x 7.6 cm cards, 2.6 cm stack, held by a rubber band
    W, D, t = .127, .076, .0034; x, z = W/2, D/2
    cards = [bx(f"c{i}", -x+dx, x+dx, i*(t-.0001), i*(t-.0001)+t, -z+dz, z+dz, "#f4f2ea" if i % 2 else "#e6e3d8", round=.15) for i, (dx, dz) in enumerate(((0, 0), (.0022, -.001), (-.0012, .0012), (.001, 0), (-.0025, -.0008), (.0016, .0014), (-.0006, -.0012), (0, 0)))]
    H = 8*(t-.0001)+.0001
    ink = rules("r", -x+.004, x-.004, [-.012+.0095*i for i in range(5)], H, "#93aecb")+rules("head", -x+.004, x-.004, [-.024], H+.0001, "#d9807a")
    B = "#c9955a"; bx_ = .014
    band = [bx("top", bx_-.0022, bx_+.0022, H-.0002, H+.0022, -z-.0024, z+.0024, B, round=.4), bx("under", bx_-.0022, bx_+.0022, 0, .0016, -z-.0022, z+.0022, B),
            bx("near", bx_-.0022, bx_+.0022, 0, H+.002, z-.0006, z+.0024, B, round=.4), bx("far", bx_-.0022, bx_+.0022, 0, H+.002, -z-.0024, -z+.0006, B, round=.4)]
    return "Stack of ruled index cards with a rubber band", [layer("Cardboard", "cardboard", cards+ink), layer("Rubber", "rubber", [grp("band", band, rotate=[0, 0, 0])])], {"mount": "surface", "setting": ["office", "library", "school"]}

@piece("file_folder_stack")
def file_folder_stack():
    # three manila folders standing, 31 x 25 cm, tabs staggered, papers inside
    M, M2, P_ = "#e0bd85", "#d1ab70", "#f2efe6"; W = .31
    folders, papers = [], []
    for i, tab in enumerate((-.095, .0, .095)):
        z = (i-1)*.022
        back = [bx("back", -W/2, W/2, .001, .228, -.009, -.005, M2, round=.2), bx("tab", tab-.045, tab+.045, .215, .248, -.009, -.0051, M2, round=.3)]
        front = bx("front", -W/2, W/2, .001, .208+.004*i, .006, .010, M, round=.2)
        fold = cyl("fold", [0, .0065, .0005], .5, W, M2, axis="x", round=.05) | {"size": [.013, W, .0235]}
        lean = (i-1)*3.0
        folders.append(grp(f"folder{i}", [*back, front, fold], at=[0, 0, z], rotate=[lean, 0, 0]))
        papers.append(grp(f"papers{i}", [bx("sheet", -W/2+.014, W/2-.02, .008, .232-.002*i, -.0045, -.001, P_), bx("sheet2", -W/2+.022, W/2-.012, .008, .222, .0005, .0035, P_)], at=[0, 0, z], rotate=[lean, 0, 0]))
    return "Three standing manila folders with staggered tabs and papers", [layer("Cardboard", "cardboard", folders), layer("Paper", "paper", papers)], {"mount": "surface", "setting": ["office"]}

run(__file__)
