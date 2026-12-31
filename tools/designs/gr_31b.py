"""Grow sheet 31, rows 3 and 4: skate, swim cap, playground things and fairground rides."""
import math, pathlib, random, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *
import numpy as np
from he01 import euler, curve
from beasts import foreleg, hindleg, trunk
from gr_16c import horse_head
OUT.clear()

A = lambda v: np.asarray(v, float)
def unit(v): v = A(v); return v/np.linalg.norm(v)
def frame_of(t):
    """Rotation that turns local z along t, local y as upright as it can be."""
    z = unit(t); x = unit(np.cross((0, 1, 0), z)); y = np.cross(z, x)
    return euler(np.column_stack([x, y, z]))
def smooth(pts, m=5):
    out = [pts[0]]
    for row in curve(pts, m+1):
        if math.dist(row, out[-1]) > 1e-4: out.append(tuple(row))
    return [tuple(float(q) for q in p) for p in out]
def sides(path):
    out = []
    for i in range(len(path)):
        t = A(path[min(i+1, len(path)-1)])-A(path[max(i-1, 0)])
        out.append(unit(np.cross((0, 1, 0), t)))
    return out
def trough(n, path, w, t, h, c, rim=None, stacked=False):
    """Open slide trough along a path of floor points: floor, two walls and a round rail on each wall."""
    segs = []
    for i, (a, b) in enumerate(zip(path, path[1:])):
        a, b = A(a), A(b); L = float(np.linalg.norm(b-a))
        kids = [bx("floor", -w/2, w/2, -t, 0, -L/2-t*.6, L/2+t*.6, c, round=.15)]
        if not stacked: kids.append(box("wall", P(w/2-t/2, h/2-t/2, 0), P(t, h, L+t*.55), c, mirror="x", round=0))
        segs.append(grp(f"{n}_s{i}", kids, at=P(*((a+b)/2)), rotate=frame_of(b-a)))
    rails = []
    for sg, nm in ((1, "l"), (-1, "r")):
        pts = [tuple(A(p)+s*sg*(w/2-t/2)+A((0, h-t/2, 0))) for p, s in zip(path, sides(path))]
        rails.append(bent(f"{n}_rail_{nm}", pts, t*.85, rim or c, f=.05, seg=2))
        if stacked:
            low = pts[::2] + ([pts[-1]] if len(pts) % 2 == 0 else [])
            for k, drop in enumerate((.06, .115, .17)):
                q = [tuple(A(p)-A((0, drop, 0))) for p in low]
                rails += [rod(f"{n}_wall_{nm}{k}_{i}", a, b, .034, c, round_=1) for i, (a, b) in enumerate(zip(q, q[1:]))]
    return grp(n, segs, blend=.012), rails

# ---------------------------------------------------------------- roller blades
@piece("roller_blades")
def roller_blades():
    # one inline skate 30 cm long, 27 cm high, four 74 mm wheels; toe to +z
    G, K, B, W, S_ = "#c9d0d8", "#454b55", "#3a93dc", "#e4e6e2", "#c3c7cc"
    def boot(n, d, c, extra=()):
        return grp(n, [spl("foot", [(0, .140, -.090, .050+d), (0, .132, -.025, .046+d), (0, .124, .045, .046+d), (0, .120, .105, .035+d)], c),
                       spl("cuff", [(0, .140, -.078, .050+d), (0, .205, -.070, .046+d), (0, .262, -.064, .048+d)], c, .02),
                       spl("instep", [(0, .200, -.060, .040+d), (0, .150, .025, .036+d)], c, .025),
                       bx("flat", -.1, .1, 0, .097-d, -.2, .2, c, mode="sub"),
                       bx("top", -.1, .1, .268+d, .4, -.2, .1, c, mode="sub", blend=.006),
                       spl("leg_hole", [(0, .150, -.068, .032), (0, .215, -.064, .036), (0, .310, -.058, .040)], K, .008, mode="sub"), *extra])
    shellg = boot("boot", 0, G)
    cap = boot("cap", .0028, K, [bx("keep", -.1, .1, 0, .150, .082, .2, K, mode="intersect", round=.3)])
    heel = boot("heel", .0028, B, [bx("keep", -.1, .1, .095, .185, -.2, -.085, B, mode="intersect", round=.3)])
    swoosh = boot("swoosh", .0022, W, [box("keep", [0, .140, -.015], [.3, .018, .125], W, rotate=[14, 0, 0], mode="intersect", round=.5)])
    cuffs = boot("cuff_strap", .0065, K, [bx("keep", -.1, .1, .228, .254, -.2, .1, K, mode="intersect")])
    liner = boot("liner", .0045, K, [bx("keep", -.1, .1, .253, .275, -.2, .1, K, mode="intersect")])
    insteps = boot("instep_strap", .0065, K, [box("keep", [0, .17, .012], [.3, .2, .027], K, rotate=[-32, 0, 0], mode="intersect")])
    tongue = box("tongue", [0, .258, -.018], [.046, .075, .016], K, round=.45, rotate=[14, 0, 0])
    laces = [rod(f"lace{i}", [-.022, y, z], [.022, y, z], .0045, W, round_=1) for i, (y, z) in enumerate(((.184, .030), (.174, .054), (.163, .078)))]
    lace_tongue = spl("vamp", [(0, .200, -.018, .020), (0, .166, .060, .020), (0, .140, .105, .018)], K, .004)
    buckles = [box("buckle_a", [.056, .241, -.063], [.010, .020, .034], S_, round=.3), box("buckle_b", [.050, .172, .006], [.010, .018, .030], S_, round=.3, rotate=[-32, 0, 0])]
    sole = bx("sole", -.040, .040, .088, .104, -.135, .140, K, round=.45)
    plates = [grp("plate", [bx("web", .0125, .0215, .030, .092, -.135, .135, S_, round=.2),
                            *[cyl(f"scallop{i}", [.017, .024, z], .026, .05, S_, axis="x", mode="sub") for i, z in enumerate((-.078, 0, .078))],
                            *[cyl(f"hole{i}", [.017, .070, z], .011, .05, S_, axis="x", mode="sub") for i, z in enumerate((-.078, 0, .078))]], mirror="x"),
              bx("bridge", -.020, .020, .082, .092, -.130, .130, S_)]
    layers, parts = [], {}
    for i, z in enumerate((-.117, -.039, .039, .117)):
        tyre = grp(f"tyre{i}", [lathe("t", [0, 0, 0], [[.028, -.011], [.035, -.008], [.037, 0], [.035, .008], [.028, .011]], W),
                                cyl("bore", [0, 0, 0], .022, .05, W, mode="sub", round=0)], at=P(0, .037, z), rotate=[0, 0, 90])
        hub = [cyl("hub", [0, .037, z], .0235, .016, B, axis="x", round=.2), cyl("axle", [0, .037, z], .0075, .047, B, axis="x", round=.2)]
        layers += [layer(f"Rubber_wheel_{i+1}", "rubber", [tyre]), layer(f"Plastic_wheel_{i+1}", "plastic", hub)]
        parts[f"wheel_{i+1}"] = part([f"Rubber_wheel_{i+1}", f"Plastic_wheel_{i+1}"], "spin", [0, .037, z], [1, 0, 0])
    brake = box("brake", [0, .042, -.170], [.038, .040, .026], K, round=.35, rotate=[-14, 0, 0])
    arm = rod("brake_arm", [0, .088, -.125], [0, .050, -.170], .008, S_)
    return ("Inline skate 30 cm: hollow moulded boot with tongue, laces, cuff and instep straps with buckles, frame with four wheels and a heel brake",
            [layer("Plastic", "plastic", [shellg], hollow=True), layer("Plastic_trim", "plastic", [cap, cuffs, liner, insteps, tongue, lace_tongue, sole], hollow=True),
             layer("Plastic_accent", "plastic", [heel, swoosh, *laces], hollow=True), layer("Aluminium", "aluminium", [*plates, *buckles, arm]), layer("Rubber", "rubber", [brake]), *layers],
            {"parts": parts, "setting": ["home", "playground"]})

# ---------------------------------------------------------------- swim cap
@piece("swim_cap")
def swim_cap():
    # silicone cap 22 cm front to back, 19 wide, 3.5 mm thick; rests on the back of its rim, opening forward-down
    C, D = "#4fa9cf", "#3a8fb4"
    a = 26; lift = .097*sn(a)+.001
    def dome(n, d, c, extra=()):
        return grp(n, [ball("out", [0, .004, 0], [.182+2*d, .272+2*d, .216+2*d], c), ball("in", [0, .004, 0], [.174, .264, .208], D, mode="sub"),
                       box("open", [0, -.2, 0], [.4, .4, .4], c, mode="sub"), *extra], at=[0, lift, 0], rotate=[-a, 0, 0])
    rim = dome("rim", .0022, D, [bx("keep", -.2, .2, -.001, .013, -.2, .2, D, mode="intersect")])
    seam = dome("seam", .0014, D, [bx("keep", -.0022, .0022, 0, .3, -.2, .2, D, mode="intersect")])
    return ("Swim cap: thin stretched silicone dome with a rolled rim and a centre seam, empty",
            [layer("Rubber", "rubber", [dome("cap", 0, C), rim, seam], rough=.35, hollow=True)],
            {"mount": "surface", "setting": ["home", "bath"], "sockets": {"worn": {"fits": "head", "at": [0, round(lift, 3), 0], "size": .175}}})

# ---------------------------------------------------------------- playground
@piece("playground")
def playground():
    # play tower: deck 1.2 m high and 1.2 m square, roof ridge 3.0 m, slide to +z, stairs to +x
    W, D, R_, Sl, Y = "#c08a52", "#9a6a3c", "#3f8f7a", "#e2643c", "#f0c14b"
    H = 1.2
    posts = [bx("post", .52, .62, 0, 2.42, .52, .62, D, round=.12, mirror="xz")]
    deck = [bx("deck", -.62, .62, H-.09, H, -.62, .62, W, round=.05),
            grp("boards", [bx("gap", -.006, .006, H-.012, H+.05, -.7, .7, D, repeat=lin(6, 1, 1, .2, 0, 0))], at=[-.5, 0, 0])]
    deck = [grp("floor", [deck[0], bx("g", -.006, .006, H-.015, H+.05, -.7, .7, D, mode="sub", repeat=lin(5, 1, 1, .2, 0, 0))])]
    deck[0]["children"][1]["at"] = [0, H+.0175, 0]
    rails = [bx("back_top", -.57, .57, H+.72, H+.80, -.60, -.54, W, round=.2), bx("back_low", -.57, .57, H+.14, H+.20, -.595, -.545, W),
             bx("back_bar", -.025, .025, H, H+.75, -.59, -.55, W, repeat=lin(5, 1, 1, .19, 0, 0))]
    rails[2] = grp("back_bars", [bx("bar", -.025, .025, H, H+.75, -.59, -.55, W)], at=[0, 0, 0], repeat=lin(5, 1, 1, .19, 0, 0))
    rails += [bx("left_top", -.60, -.54, H+.72, H+.80, -.57, .57, W, round=.2), grp("left_bars", [bx("bar", -.59, -.55, H, H+.75, -.025, .025, W)], at=[0, 0, 0], repeat=lin(5, 1, 1, 0, 0, .19))]
    # front guard with an arched opening above the slide
    guard = grp("guard", [bx("board", -.55, .55, H, H+.78, .545, .60, R_, round=.1), bx("way", -.29, .29, H-.1, H+.50, .4, .7, R_, mode="sub"), cyl("arch", [0, H+.50, .57], .29, .3, R_, axis="z", mode="sub")])
    beams = [bx("plate_x", -.62, .62, 2.34, 2.42, .52, .62, D, mirror="z"), bx("plate_z", .52, .62, 2.34, 2.42, -.62, .62, D, mirror="x")]
    ridge, eave = 3.02, 2.40
    pitch = math.degrees(math.atan2(ridge-eave, .72)); sl = math.hypot(ridge-eave, .72)
    roof = []
    for s in (1, -1):
        for i in range(4):
            u = (i+.5)/4
            roof.append(box(f"shingle{s}{i}", P(s*.76*(1-u), eave-.03+(ridge-eave+.03)*u+(.012 if s > 0 else .0121), 0), [round(sl/4+.07, 3), .045, 1.46], R_, round=.15, rotate=[0, 0, -s*(pitch-6)]))
    roof.append(bx("cap", -.07, .07, ridge-.035, ridge+.035, -.74, .74, D, round=.5))
    gable = [grp("gable", [poly("tri", [(-.64, 2.40), (.64, 2.40), (0, 2.98)], .54, .59, W)], mirror="z")]
    # slide: real trough from the deck down to a flat lip
    path = smooth([(0, H-.005, .58), (0, H-.06, .80), (0, .72, 1.25), (0, .36, 1.75), (0, .27, 2.05), (0, .27, 2.35)], 3)
    floor, rr = trough("slide", path, .56, .04, .17, Sl)
    feet = [bx("foot", -.22, .22, 0, .25, 2.12, 2.24, Sl, round=.2)]
    # stairs on +x
    steps = [bx(f"step{i}", .60+i*.18, .60+i*.18+.24, H-(i+1)*.20-.05, H-(i+1)*.20, -.40, .40, W, round=.1) for i in range(5)]
    strings = [rod("stringer", [.58, H-.07, .40], [1.56, .02, .40], .045, D, mirror="z"), bx("foot_board", 1.46, 1.66, 0, .05, -.44, .44, D, round=.1)]
    hand = [rod("hand", [.57, H+.78, .57], [1.56, .80, .42], .030, Y, round_=1, mirror="z"), rod("newel", [1.55, 0, .42], [1.56, .82, .42], .035, D, mirror="z")]
    for i in range(1, 4):
        x = .57+i*.245; yh = H+.78-(x-.57)*(1.18)/.99
        hand.append(rod(f"baluster{i}", [x, H-.07-(x-.58)*1.17, .41], [x, yh, .57-(x-.57)*.15], .022, Y, mirror="z"))
    return ("Playground tower: deck with plank floor and railings under a gable roof, arched way to a trough slide, stairs with handrails",
            [layer("Wood", "lumber", posts+deck+rails+beams+gable+steps+strings+[hand[1]], rough=.75), layer("Wood_painted", "lumber", [guard, *roof], finish="painted"),
             layer("Plastic_slide", "plastic", [floor, *rr, *feet]), layer("Steel", "steel", [hand[0], *hand[2:]], finish="painted", hollow=True)],
            {"setting": ["playground"]})

# ---------------------------------------------------------------- spiral slide
@piece("spiral_slide")
def spiral_slide():
    # deck 1.9 m, one and a quarter turns of true helix (radius .62), rails to 2.8 m, ladder stair on -x
    C, Sl, D, G = "#2f7d9c", "#f2b33d", "#205a73", "#c9ced2"
    H = 1.9; R = .66; ax, az = R, .25
    path = []
    n = 40
    for i in range(n+1):
        phi = math.radians(450*i/n); u = i/n
        y = H-.02-(H-.42)*u
        path.append((ax-R*math.cos(phi), y, az+R*math.sin(phi)))
    end = path[-1]
    path = [(0, H-.015, .0)] + path + [(end[0]+.25, .34, end[2]), (end[0]+.55, .34, end[2])]
    floor, rr = trough("helix", path, .54, .04, .22, Sl, stacked=True)
    pole = [cyl("pole", [ax, 1.45, az], .075, 2.9, D, round=.1), ball("cap", [ax, 2.90, az], .19, C), lathe("base", [ax, 0, az], [[.22, 0], [.20, .04], [.09, .08]], D)]
    arms = []
    for k in (4, 12, 20, 28, 36):
        p = path[1+k]
        arms.append(rod(f"arm{k}", [ax, p[1]-.07, az], [p[0], p[1]-.04, p[2]], .033, D, round_=1))
    arms.append(bx("exit_foot", end[0]+.30, end[0]+.46, 0, .32, end[2]-.20, end[2]+.20, D, round=.2))
    deck = [bx("deck", -.55, .34, H-.08, H, -.80, .02, C, round=.1), bx("lip", -.29, .29, H-.06, H-.012, -.02, .06, Sl)]
    posts = [rod(f"post{i}", [x, 0, z], [x, H+.92, z], .042, D, round_=1) for i, (x, z) in enumerate(((-.51, -.02), (.30, -.02), (-.51, -.76), (.30, -.76)))]
    rails = [rod("top_b", [-.51, H+.82, -.76], [.30, H+.82, -.76], .034, C), rod("low_b", [-.51, H+.14, -.76], [.30, H+.14, -.76], .025, C),
             rod("top_r", [.30, H+.82, -.76], [.30, H+.82, -.02], .034, C), rod("low_r", [.30, H+.14, -.76], [.30, H+.14, -.02], .025, C),
             grp("bars_b", [rod("b", [-.105, H, -.76], [-.105, H+.82, -.76], .020, G)], repeat=lin(4, 1, 1, .17, 0, 0)),
             grp("bars_r", [rod("b", [.30, H, -.39], [.30, H+.82, -.39], .020, G)], repeat=lin(3, 1, 1, 0, 0, .20)),
             bent("hoop", [(-.51, H+.9, -.02), (-.51, H+1.12, -.02), (.30, H+1.12, -.02), (.30, H+.9, -.02)], .034, C, f=.18)]
    stair = [rod("stringer", [-.55, H-.04, -.66], [-1.45, .02, -.66], .040, D, round_=1), rod("stringer2", [-.55, H-.04, -.14], [-1.45, .02, -.14], .040, D, round_=1),
             rod("hand", [-.51, H+.82, -.74], [-1.43, .88, -.68], .030, C, round_=1), rod("hand2", [-.51, H+.82, -.04], [-1.43, .88, -.12], .030, C, round_=1),
             rod("newel", [-1.43, .02, -.68], [-1.43, .90, -.68], .030, D), rod("newel2", [-1.43, .02, -.12], [-1.43, .90, -.12], .030, D)]
    for i in range(1, 7):
        u = i/7
        x, y = -.55-.90*u, H-.04-(H-.06)*u
        stair.append(bx(f"tread{i}", x-.09, x+.09, y-.02, y+.025, -.66, -.14, G, round=.2))
    return ("Spiral slide: railed deck with a stepped ladder, a helical open trough of one and a quarter turns round a centre pole, flat run-out",
            [layer("Plastic_slide", "plastic", [floor, *rr]), layer("Steel", "steel", pole+arms+deck+posts+rails+stair, finish="painted", hollow=True)],
            {"setting": ["playground"]})

# ---------------------------------------------------------------- tube slide
@piece("tube_slide")
def tube_slide():
    # hollow tube 76 cm across from a panel 1.5 m up to a scooped mouth near the ground, about 3 m long
    T, R_, D, K = "#e8553f", "#f4c04a", "#3d6f9e", "#8c2f22"
    pts = [(-1.20, 1.55, -.55), (-.90, 1.55, -.43), (-.20, 1.10, -.18), (.55, .64, .10), (.90, .56, .26), (1.22, .56, .42)]
    path = pts
    t0 = unit(A(path[1])-A(path[0])); t1 = unit(A(path[-1])-A(path[-2]))
    def run(n, r, c, ext, **k):
        q = [tuple(A(path[0])-t0*ext)] + path + [tuple(A(path[-1])+t1*ext)] if ext else path
        kids = [rod(f"{n}{i}", a, b, r, c) for i, (a, b) in enumerate(zip(q, q[1:]))]
        return grp(n, kids + [ball(f"{n}_j{i}", P(*v), 2*r, c) for i, v in enumerate(q[1:-1])], **k)
    e1 = A(path[-1]); f1 = frame_of(t1); f0 = frame_of(t0)
    tube = grp("tube", [run("outer", .41, T, 0), run("inner", .320, K, .6, mode="sub"),
                        box("cut_in", P(*(A(path[0])-t0*.5)), [1.2, 1.2, 1.0], T, rotate=f0, mode="sub"),
                        box("cut_out", P(*(e1+t1*.5)), [1.2, 1.2, 1.0], T, rotate=f1, mode="sub"),
                        grp("scoop", [box("s", [0, .36, -.20], [1.0, .62, .62], T, round=.5)], at=P(*e1), rotate=f1, mode="sub")])
    def band(n, t, c, more=()):
        u = unit(t); x = unit(np.cross(u, (0, 1, 0)))
        return [cyl("o", [0, 0, 0], .44, .066, c, round=.4), cyl("i", [0, 0, 0], .385, .3, c, mode="sub", round=0), *more], euler(np.column_stack([x, u, np.cross(x, u)]))
    def collar(n, p, t, c=R_):
        kids, turn = band(n, t, c)
        return grp(n, kids, at=P(*p), rotate=turn)
    rings = []
    for i, k in enumerate((1, 2, 3)):
        rings.append(collar(f"joint{i}", path[k], A(path[k+1])-A(path[k-1])))
    lip_kids = [spl("lip", [(*p, .034) for p in [(.38*math.cos(math.radians(q)), .38*math.sin(math.radians(q)), 0) for q in range(-195, 16, 30)]], R_)]
    lipf = grp("lip", lip_kids, at=P(*e1), rotate=f1)
    p0 = A(path[0]); side = unit(np.cross((0, 1, 0), t0))
    panel = grp("panel", [bx("board", -.52, .52, -.58, .62, -.04, .04, D, round=.12), cyl("way", [0, 0, 0], .320, .3, D, axis="z", mode="sub")], at=P(*p0), rotate=frame_of((t0[0], 0, t0[2])))
    posts = []
    for s, nm in ((1, "a"), (-1, "b")):
        q = p0+side*.55*s
        posts.append(rod(f"post_{nm}", [q[0], 0, q[2]], [q[0], 2.32, q[2]], .055, D, round_=.3))
        posts.append(ball(f"knob_{nm}", P(q[0], 2.33, q[2]), .14, R_))
    m = A(path[-3])
    foot = [box("foot", P(m[0], .10, m[2]), [.26, .20, .50], D, round=.2, rotate=[0, round(math.degrees(math.atan2(t1[0], t1[2])), 2), 0])]
    return ("Tube slide: hollow tube in ringed sections from a holed entry panel between two posts to a scooped mouth on a foot",
            [layer("Plastic", "plastic", [tube], hollow=True), layer("Plastic_trim", "plastic", [*rings, collar("entry", p0+t0*.05, t0), lipf], hollow=True),
             layer("Steel", "steel", [panel, *posts, *foot], finish="painted", hollow=True)], {"setting": ["playground"]})

# ---------------------------------------------------------------- horses of the rides
def gallop(c, mane_c, hoof_c, mz, front, hind, neck_top=(.615, .275), head_tilt=44):
    """A carved toy horse, head to +z, saddle top at about .47. front/hind: per leg the points from elbow or stifle down, and the hoof's tilt."""
    ny, nz = neck_top
    body = trunk([(.362, .175, .100), (.345, .055, .112), (.345, -.075, .110), (.372, -.175, .102)], [(.425, .13, .05), (.405, .0, .05), (.425, -.16, .06)], c, None, None, .05)
    neck = [spl("neck", [(0, .375, .155, .090), (0, .50, .235, .062), (0, ny, nz, .048)], c, .035), spl("throat", [(0, .33, .225, .055), (0, .46, .29, .040), (0, ny-.04, nz+.045, .034)], c, .03)]
    legs, hooves = [], []
    for s, nm, (elb, wri, fet, foot, pitch) in ((1, "fl", front[0]), (-1, "fr", front[1])):
        x = s*.068
        J = dict(top=(x*.8, .43, .12), sho=(x*1.1, .335, .215), elb=(x, *elb), wri=(x*1.05, *wri), fet=(x*1.08, *fet), foot=(x*1.08, *foot))
        a, b = foreleg(nm, J, .036, c, hoof=dict(r=.033, h=.042, cloven=False, horn=hoof_c, pitch=pitch), blend=.025); legs += a; hooves += b
    for s, nm, (sti, hock, fet, foot, pitch) in ((1, "hl", hind[0]), (-1, "hr", hind[1])):
        x = s*.072
        J = dict(hip=(x*.85, .43, -.13), but=(x*.8, .38, -.255), sti=(x, *sti), hock=(x*1.05, *hock), fet=(x*1.08, *fet), foot=(x*1.08, *foot))
        a, b = hindleg(nm, J, .037, c, hoof=dict(r=.033, h=.042, cloven=False, horn=hoof_c, pitch=pitch), blend=.028); legs += a; hooves += b
    h = horse_head(c, mz, "#3a1f1c", wide=1.08, short=.05, ear=(.30, .15), eye=(.066, .052))
    hd = h.place((0, ny+.035, nz-.005), (head_tilt, 0, 0), .26)
    M = mane_c
    mane = [spl("crest", [(0, ny+.082, nz+.02, .018), (0, ny+.035, nz-.045, .030), (0, .52, .165, .028), (0, .455, .105, .014)], M)]
    for i, (y, z) in enumerate(((ny+.048, nz-.030), (ny-.025, nz-.070), (.525, .165), (.470, .120))):
        mane.append(spl(f"lock{i}", [(.008, y+.012, z, .026), (.060, y-.020, z-.035, .030), (.078, y-.085, z-.045, .009)], M, .008))
    mane.append(spl("forelock", [(0, ny+.082, nz+.015, .024), (.012, ny+.078, nz+.065, .024), (.028, ny+.035, nz+.098, .007)], M, .006))
    mane += [spl("tail", [(0, .415, -.255, .026), (0, .47, -.345, .048), (0, .40, -.425, .050), (0, .28, -.425, .032), (0, .225, -.470, .007)], M),
             spl("tail2", [(.012, .44, -.31, .022), (.040, .385, -.39, .032), (.030, .30, -.375, .008)], M, .012)]
    return body+neck+legs, hd, mane, hooves

def saddle_on(n, d, c, z0, z1, y0, q=.3):
    return grp(n, [spl("skin", [(0, .362, .175, .100+d), (0, .345, .055, .112+d), (0, .345, -.075, .110+d), (0, .372, -.175, .102+d)], c),
                   spl("top", [(0, .425, .13, .05+d), (0, .405, .0, .05+d), (0, .425, -.16, .06+d)], c, .05), box("cut", P(0, (y0+.7)/2, (z0+z1)/2), P(.6, .7-y0, z1-z0), c, mode="intersect", round=q)])

@piece("seesaw_spring_horse")
def spring_horse():
    # spring rider: seat 49 cm, ears about 80 cm, on one coil spring and a bolted plate
    C, M, Hf, Mz, Sd, St, Sp = "#ecb768", "#7d4522", "#4a2c1c", "#c98d5c", "#c4473a", "#9aa0a6", "#53595f"
    front = [((.285, .185), (.235, .325), (.150, .310), (.100, .318), 30), ((.280, .165), (.205, .285), (.125, .245), (.080, .245), 45)]
    hind = [((.285, -.125), (.250, -.320), (.165, -.375), (.118, -.415), 30), ((.280, -.140), (.230, -.330), (.150, -.405), (.105, -.450), 45)]
    coat, hd, mane, hooves = gallop(C, M, Hf, Mz, front, hind)
    seat = [saddle_on("saddle", .014, Sd, -.135, .085, .39), ball("pommel", [0, .475, .062], [.075, .075, .055], Sd, blend=.015), ball("cantle", [0, .475, -.125], [.11, .075, .055], Sd, blend=.015)]
    strap = [saddle_on("girth", .007, M, -.035, .000, .20, .1)]
    bars = [rod("hand_bar", [-.135, .655, .29], [.135, .655, .29], .017, St, round_=1), rod("foot_bar", [-.175, .268, .06], [.175, .268, .06], .017, St, round_=1)]
    grips = [rod("grip", [.095, .655, .29], [.140, .655, .29], .023, Sd, round_=.6, mirror="x"), rod("peg", [.13, .268, .06], [.180, .268, .06], .023, Sd, round_=.6, mirror="x")]
    plate = [bx("plate", -.17, .17, 0, .028, -.17, .17, Sp, round=.15), cyl("bolt", [.13, .032, .13], .017, .018, St, round=.2, mirror="xz"), cyl("seat", [0, .038, 0], .09, .024, Sp, round=.2)]
    coil = []
    n, turns = 60, 4.6
    pts = [(.072*math.cos(2*math.pi*turns*i/n), .055+.165*i/n, .072*math.sin(2*math.pi*turns*i/n)) for i in range(n+1)]
    coil = [rod(f"coil{i}", a, b, .0125, Sp, round_=1) for i, (a, b) in enumerate(zip(pts, pts[1:]))]
    top = [cyl("top", [0, .232, 0], .09, .030, Sp, round=.2)]
    horse_layers = ["Plastic", "Plastic_mane", "Obsidian", "Plastic_hoof", "Leather", "Steel_bar", "Rubber"]
    return ("Spring rider: carved galloping pony with broad mane locks, red saddle, hand and foot bars, on a coil spring and ground plate",
            [layer("Plastic", "plastic", coat+hd["coat"], rough=.45), layer("Plastic_mane", "plastic", mane, rough=.5), layer("Obsidian", "obsidian", hd["eyes"]),
             layer("Plastic_hoof", "plastic", hooves), layer("Leather", "leather", seat+strap, hollow=True), layer("Steel_bar", "steel", bars, finish="painted", hollow=True),
             layer("Rubber", "rubber", grips), layer("Steel_spring", "steel", coil+top), layer("Steel", "steel", plate, finish="painted")],
            {"setting": ["playground"], "depicts": "horse", "parts": {"rider": part(horse_layers+["Steel_spring"], "ball", [0, .05, 0])}})

@piece("carousel_horse")
def carousel_horse():
    # painted wooden horse 1.35 m long on a 2.45 m brass pole; saddle at about 1.15 m
    C, M, Hf, Mz, Sd, Bl, Tr, Br, Go = "#f6efe0", "#d39a48", "#6e4a2c", "#e6b9a4", "#8a4a2c", "#3c9a94", "#c94a3d", "#8a5a33", "#e0b04a"
    front = [((.300, .200), (.285, .350), (.195, .325), (.145, .330), 30), ((.285, .175), (.200, .290), (.115, .250), (.068, .252), 45)]
    hind = [((.270, -.125), (.205, -.265), (.085, -.255), (.010, -.225), 0), ((.275, -.150), (.215, -.325), (.110, -.375), (.050, -.400), 25)]
    coat, hd, mane, hooves = gallop(C, M, Hf, Mz, front, hind, neck_top=(.610, .265), head_tilt=56)
    S, Y = 1.55, .56
    big = lambda n, sh: grp(n, sh, at=[0, Y, 0], size=S)
    blanket = [saddle_on("blanket", .008, Bl, -.155, .100, .325, .45)]
    trim = [saddle_on("hem", .010, Tr, -.160, .105, .315, .45), saddle_on("breast_band", .007, Tr, .135, .175, .20, .1)]
    trim[0]["children"].append(box("field", [0, .40, -.028], [.6, .135, .215], Tr, mode="sub", round=.4))
    seat = [saddle_on("saddle", .016, Sd, -.115, .060, .395), ball("pommel", [0, .475, .045], [.07, .08, .055], Sd, blend=.015), ball("cantle", [0, .475, -.11], [.11, .08, .055], Sd, blend=.015)]
    studs = [ball(f"stud{i}", [.117, .345, z], [.026, .026, .026], Go, mirror="x") for i, z in enumerate((-.11, -.055, .0, .055))]
    hw = lambda p: tuple(A((0, .645, .26))+A(p))
    bridle = [torus("noseband", [0, .565, .41], .046, .0085, Tr, axis="z", rotate=[52, 0, 0]),
              rod("cheek", [.046, .572, .395], [.064, .678, .292], .0085, Tr, round_=1, mirror="x"),
              spl("rein", [(.050, .562, .39, .008), (.095, .50, .26, .008), (.060, .47, .075, .008)], Tr, mirror="x")]
    pz = .135*S
    pole = [rod("pole", [0, .03, pz], [0, 2.40, pz], .024, Go), ball("finial", [0, 2.43, pz], .10, Go), lathe("base", [0, 0, pz], [[.17, 0], [.17, .025], [.07, .055], [.035, .085]], Go),
            cyl("collar_top", [0, 2.33, pz], .040, .03, Go, round=.4), cyl("collar_low", [0, .11, pz], .040, .03, Go, round=.4)]
    n, turns = 130, 9
    tw = [(.027*math.cos(2*math.pi*turns*i/n), .12+2.2*i/n, pz+.027*math.sin(2*math.pi*turns*i/n)) for i in range(n+1)]
    pole += [rod(f"twist{i}", a, b, .010, Go, round_=1) for i, (a, b) in enumerate(zip(tw, tw[1:])) if i not in (53, 55, 56, 57, 58, 59, 60)]   # those lie inside the horse
    return ("Carousel horse: prancing white painted wooden horse with carved mane and tail, saddle, blanket and bridle, on a twisted brass pole",
            [layer("Wood", "lumber", [big("horse", coat+hd["coat"])], rough=.35, finish="painted"), layer("Wood_mane", "lumber", [big("mane", mane)], rough=.4, finish="painted"),
             layer("Wood_hoof", "lumber", [big("hooves", hooves)], finish="painted"), layer("Obsidian", "obsidian", [big("eyes", hd["eyes"])]),
             layer("Wood_blanket", "lumber", [big("blanket", blanket)], finish="painted", hollow=True), layer("Wood_trim", "lumber", [big("trim", trim+bridle)], finish="painted", hollow=True),
             layer("Leather", "leather", [big("saddle", seat)], hollow=True), layer("Brass_studs", "brass", [big("studs", studs)]), layer("Brass", "brass", pole, hollow=True)],
            {"setting": ["playground"], "depicts": "horse"})

# ---------------------------------------------------------------- splash pad
@piece("splash_pad")
def splash_pad():
    # dry splash pad 4.6 m across: raised segmented kerb, painted floor in rings, eight ring jets and a centre fountain head
    Kb, F1, F2, St, Y = "#ded8cc", "#55b4d4", "#8ad3e4", "#b9c0c6", "#f2bd45"
    kerb = grp("kerb", [lathe("o", [0, 0, 0], [[2.30, 0], [2.30, .14], [2.25, .19]], Kb), cyl("i", [0, .1, 0], 2.02, .6, Kb, mode="sub", round=0),
                        grp("joints", [box(f"j{i}", [0, .19, 0], [.018, .05, 4.9], "#a8a296", rotate=[0, i*22.5+11, 0]) for i in range(8)], mode="seam", blend=.012)])
    floor = [cyl("floor", [0, .025, 0], 2.05, .05, F1, round=0)]
    inlay = [ring("ring_out", .02, .058, 1.72, 1.56, F2), ring("ring_in", .02, .058, .92, .76, F2), cyl("middle", [0, .035, 0], .42, .05, F2, round=.1)]
    jets, sockets = [], {}
    for i in range(8):
        a = math.radians(i*45+22.5); x, z = 1.28*math.cos(a), 1.28*math.sin(a)
        jets.append(grp(f"jet{i}", [lathe("dome", [0, 0, 0], [[.16, .04], [.15, .08], [.10, .115], [.05, .125]], St), cyl("hole", [0, .14, 0], .032, .07, "#5b646c", mode="sub")], at=P(x, 0, z)))
        sockets[f"jet_{i+1}"] = {"for": "water", "at": P(x, .12, z), "size": .06}
    mid = [grp("head", [lathe("stem", [0, 0, 0], [[.20, .05], [.17, .09], [.075, .14], [.062, .36], [.14, .42], [.15, .46], [.11, .49]], St), cyl("hole", [0, .5, 0], .05, .09, "#5b646c", mode="sub")])]
    nubs = [ball(f"nub{i}", P(.30*math.cos(math.radians(i*60)), .06, .30*math.sin(math.radians(i*60))), [.11, .09, .11], Y) for i in range(6)]
    sockets["jet_top"] = {"for": "water", "at": [0, .47, 0], "size": .10}
    return ("Splash pad, dry: round segmented kerb, blue floor with inlaid rings, eight domed jets and a centre spray head",
            [layer("Concrete", "concrete", [kerb]), layer("Rubber", "rubber", floor+inlay, rough=.6), layer("Steel", "stainless_steel", jets+mid), layer("Plastic", "plastic", nubs)],
            {"setting": ["playground"], "sockets": sockets})

# ---------------------------------------------------------------- swings
def a_frame(c, c2, half=1.45, top=2.34, spread=.78, r=.050):
    tubes = [rod("leg_f", [half, top, 0], [half+.14, .02, spread], r, c, round_=1, mirror="x"), rod("leg_b", [half, top, 0], [half+.14, .02, -spread], r, c, round_=1, mirror="x"),
             rod("brace", [half+.088, .88, -.52], [half+.088, .88, .52], r*.72, c, mirror="x"), rod("beam", [-half-.10, top, 0], [half+.10, top, 0], r*1.15, c2, round_=.5)]
    feet = [cyl("foot_f", [half+.14, .015, spread], r*2.0, .03, "#4b5056", round=.2, mirror="x"), cyl("foot_b", [half+.14, .015, -spread], r*2.0, .03, "#4b5056", round=.2, mirror="x"),
            cyl("joint", [half, top, 0], r*1.6, .15, "#4b5056", axis="x", round=.25, mirror="x")]
    return tubes, feet

@piece("swing_set")
def swing_set():
    # 2.4 m high, 3.3 m wide: two A-frames, a flat swing and a toddler bucket seat
    Fr, Bm, S1, S2, Ch = "#3f9e8c", "#f0c24a", "#e8763a", "#8b5fb0", "#b8bec4"
    tubes, feet = a_frame(Fr, Bm)
    layers, parts = [], {}
    for i, x in enumerate((-.66, .66)):
        ch = [rod(f"chain{s}", [x+s*.22, 2.36, 0], [x+s*(.22 if i == 0 else .17), .55 if i == 0 else .76, 0], .017, Ch, round_=1) for s in (1, -1)]
        ch += [cyl(f"eye{s}", [x+s*.22, 2.34, 0], .070, .045, Ch, axis="x", round=.3) for s in (1, -1)]
        if i == 0:
            seat = [spl("belt", [(x-.23, .565, 0, .024), (x-.14, .505, 0, .024), (x+.14, .505, 0, .024), (x+.23, .565, 0, .024)], S1),
                    bx("plank", x-.18, x+.18, .485, .525, -.09, .09, S1, round=.45)]
        else:
            seat = [grp("bucket", [bx("shell", x-.20, x+.20, .46, .79, -.17, .17, S2, round=.45), bx("in", x-.15, x+.15, .52, .95, -.12, .12, S2, mode="sub", round=.45),
                                   bx("leg_holes", x+.035, x+.125, .50, .64, 0, .3, S2, mode="sub", round=.4), bx("leg_holes2", x-.125, x-.035, .50, .64, 0, .3, S2, mode="sub", round=.4)])]
        layers += [layer(f"Steel_chain_{i+1}", "steel", ch), layer(f"Plastic_seat_{i+1}", "plastic", seat)]
        parts[f"swing_{i+1}"] = part([f"Steel_chain_{i+1}", f"Plastic_seat_{i+1}"], "hinge", [x, 2.34, 0], [1, 0, 0])
    return ("Swing set 2.4 m: two tube A-frames and a beam, one belt swing and one toddler bucket seat on chains",
            [layer("Steel", "steel", tubes+feet, finish="painted", hollow=True), *layers], {"setting": ["playground", "home"], "parts": parts})

@piece("tire_swing")
def tire_swing():
    # 2.4 m frame, a 76 cm tyre hung flat on four ropes from two eyes
    Fr, Bm, Ty, Ro, St = "#4a7cc0", "#e2574a", "#33353a", "#cfa76a", "#b8bec4"
    tubes, feet = a_frame(Fr, Bm, half=1.30)
    y = .70
    tyre = grp("tyre", [lathe("body", [0, 0, 0], [[.33, -.115], [.385, -.075], [.392, 0], [.385, .075], [.33, .115]], Ty),
                        cyl("hole", [0, 0, 0], .195, .5, Ty, mode="sub", round=0),
                        torus("groove_top", [0, .118, 0], .265, .016, Ty, mode="sub"),
                        torus("groove_mid", [0, 0, 0], .395, .014, Ty, mode="sub"),
                        grp("tread", [box(f"n{i}", [0, 0, 0], [.028, .17, .86], Ty, rotate=[0, i*18, 0]) for i in range(10)] + [cyl("keep", [0, 0, 0], .362, .4, Ty, mode="sub")], mode="sub")], at=[0, y, 0])
    ropes, eyes = [], []
    for s, nm in ((1, "r"), (-1, "l")):
        eyes.append(torus(f"eye_{nm}", [s*.34, 2.245, 0], .045, .015, St, axis="z"))
        for q, zz in ((1, "f"), (-1, "b")):
            ropes.append(rod(f"rope_{nm}{zz}", [s*.34, 2.205, 0], [s*.205, y+.10, q*.215], .017, Ro, round_=1))
            eyes.append(torus(f"anchor_{nm}{zz}", [s*.205, y+.13, q*.215], .030, .014, St, axis="z"))
    return ("Tyre swing: painted A-frame, a flat car tyre hung level on four ropes",
            [layer("Steel", "steel", tubes+feet, finish="painted", hollow=True), layer("Rubber", "rubber", [tyre], hollow=True), layer("Rope", "rope", ropes), layer("Steel_eyes", "steel", eyes)],
            {"setting": ["playground", "home"], "parts": {"swing": part(["Rubber", "Rope", "Steel_eyes"], "ball", [0, 2.3, 0])}})

@piece("climbing_frame_rope")
def rope_frame():
    # rope pyramid 3.1 m high on a steel mast, 8 anchors 1.9 m out, six rope rings
    Ro, Kn, St, An = "#c4633c", "#3f4a57", "#aeb4bb", "#5b6269"
    top, R = 3.0, 1.9
    def pt(i, u): a = math.radians(i*45+22.5); return (R*(1-u)*math.cos(a), top*u, R*(1-u)*math.sin(a))
    mast = [cyl("mast", [0, 1.55, 0], .065, 3.1, St, round=.1), lathe("cap", [0, 0, 0], [[.10, 2.94], [.10, 3.04], [.04, 3.16]], St), lathe("base", [0, 0, 0], [[.20, 0], [.20, .04], [.09, .07]], St)]
    ropes = [rod(f"radial{i}", pt(i, .02), pt(i, .985), .022, Ro, round_=1) for i in range(8)]
    knots, levels = [], (.11, .23, .36, .49, .62, .75)
    for k, u in enumerate(levels):
        for i in range(8):
            a, b = A(pt(i, u)), A(pt(i+1, u)); m = (a+b)/2-A((0, .035, 0))
            ropes += [rod(f"ring{k}_{i}a", a, m, .019, Ro, round_=1), rod(f"ring{k}_{i}b", m, b, .019, Ro, round_=1)]
            knots.append(ball(f"knot{k}_{i}", P(*a), .085, Kn))
    for k in (1, 3):
        u = levels[k]
        for i in range(0, 8, 2 if k == 1 else 1):
            ropes.append(rod(f"spoke{k}_{i}", (0, top*u+.02, 0), pt(i, u), .019, Ro, round_=1))
    anchors = [lathe(f"anchor{i}", [pt(i, 0)[0], 0, pt(i, 0)[2]], [[.085, 0], [.075, .045], [.03, .09]], An) for i in range(8)]
    return ("Rope climbing pyramid: steel mast, eight guy ropes to ground anchors tied by six rings of rope with knot joints and inner spokes",
            [layer("Steel", "steel", mast+anchors, hollow=True), layer("Rope", "rope", ropes), layer("Plastic", "plastic", knots)], {"setting": ["playground"]})

@piece("tree_swing")
def tree_swing():
    # tree about 4.6 m with one stout level bough at 3 m that carries a plank swing
    Bk, Bk2, Ro, Wd = "#85603f", "#765335", "#cdb078", "#d18b4a"
    tx = -1.05
    wood = [spl("trunk", [(tx, 0, 0, .33), (tx+.02, .35, 0, .23), (tx-.04, 1.55, 0, .20), (tx+.02, 2.75, 0, .17), (tx-.06, 3.45, -.02, .12)], Bk),
            spl("bough", [(tx, 2.55, 0, .16), (tx+.55, 3.00, 0, .12), (.45, 3.06, 0, .095), (1.45, 3.22, .02, .055)], Bk, .10),
            spl("limb_l", [(tx, 2.75, 0, .13), (tx-.55, 3.35, .10, .085), (tx-1.00, 3.75, .22, .035)], Bk, .08),
            spl("limb_top", [(tx-.05, 3.35, -.02, .12), (tx+.05, 3.95, -.12, .08), (tx+.30, 4.45, -.15, .030)], Bk, .06),
            spl("limb_back", [(tx, 3.15, -.02, .10), (tx+.25, 3.55, -.50, .060), (tx+.60, 3.90, -.80, .028)], Bk, .06),
            spl("limb_front", [(tx, 3.30, 0, .09), (tx-.20, 3.75, .45, .055), (tx-.15, 4.20, .70, .028)], Bk, .05),
            spl("twig_a", [(tx+.05, 3.95, -.12, .055), (tx-.45, 4.30, -.30, .025)], Bk, .04),
            spl("twig_b", [(.45, 3.08, 0, .06), (.75, 3.55, -.20, .030)], Bk, .04), spl("twig_c", [(1.0, 3.14, .01, .05), (1.40, 3.05, .35, .022)], Bk, .03)]
    for i, (dx, dz) in enumerate(((.55, .20), (-.45, .30), (-.20, -.52), (.30, -.42), (.15, .50))):
        wood.append(spl(f"root{i}", [(tx, .38, 0, .13), (tx+dx*.6, .09, dz*.6, .09), (tx+dx, .035, dz, .035)], Bk2, .10))
    ends = [(1.45, 3.22, .02), (.95, 3.14, .0), (.75, 3.55, -.20), (1.40, 3.05, .35), (tx-1.0, 3.75, .22), (tx-.6, 3.40, .10), (tx+.30, 4.45, -.15), (tx+.05, 3.95, -.12),
            (tx-.45, 4.30, -.30), (tx+.60, 3.90, -.80), (tx+.25, 3.55, -.50), (tx-.15, 4.20, .70), (tx-.20, 3.75, .45), (tx-.06, 3.50, -.02)]
    g = random.Random(4); places = []
    for i in range(56):
        x, y, z = ends[i % len(ends)]
        j = .08 if i < len(ends) else .30
        d = unit((x-tx+g.uniform(-.6, .6), g.uniform(.1, 1), z+g.uniform(-.6, .6)))
        places.append(P(x+g.uniform(-j, j), y+g.uniform(-j*.4, j), z+g.uniform(-j, j), *d, g.uniform(.45, .65)))
    seat = [bx("plank", .02, .72, .53, .585, -.13, .13, Wd, round=.25)]
    ropes = []
    for i, x in enumerate((.08, .66)):
        ropes += [rod(f"rope{i}", [x, 3.06, 0], [x, .56, 0], .022, Ro), torus(f"wrap{i}", [x, 3.065 if i == 0 else 3.078, .002], .105, .024, Ro, axis="x"), ball(f"knot{i}", [x, .515, 0], .085, Ro)]
    return ("Tree swing: an old tree with flared roots and a level bough, a plank seat hung from it on two knotted ropes",
            [layer("Bark", "bark", wood), layer("Rope", "rope", ropes), layer("Wood", "lumber", seat)],
            {"setting": ["garden", "forest"], "sockets": {"leaves": {"leafy": "oaktwig", "land": "forest", "places": places}},
             "parts": {"swing": part(["Rope", "Wood"], "hinge", [.37, 3.06, 0], [1, 0, 0])}})

# ---------------------------------------------------------------- playhouse
@piece("kids_house")
def kids_house():
    # playhouse 1.3 x 1.2 m, eaves 1.2 m, ridge 1.8 m: open door in the front gable, open window on +x and at the back
    W, W2, D, Rf, Rf2, Fr = "#d9a266", "#c99055", "#9a6a3c", "#b8563c", "#a84b33", "#f2e6cf"
    hx, hz, eave, ridge = .65, .60, 1.20, 1.78
    walls = grp("walls", [bx("out", -hx, hx, 0, eave, -hz, hz, W),
                          poly("gable", [(-hx, eave-.01), (hx, eave-.01), (0, ridge-.02)], -hz, hz, W),
                          bx("in", -hx+.05, hx-.05, .05, eave+.02, -hz+.05, hz-.05, W2, mode="sub"),
                          poly("attic", [(-hx+.08, eave), (hx-.08, eave), (0, ridge-.09)], -hz+.05, hz-.05, W2, mode="sub"),
                          bx("door", -.36, .14, .05, .98, hz-.2, hz+.2, W2, mode="sub"),
                          bx("window_side", hx-.2, hx+.2, .55, .95, -.18, .20, W2, mode="sub"),
                          bx("window_back", -.20, .20, .55, .95, -hz-.2, -hz+.2, W2, mode="sub"),
                          bx("window_front", .30, .52, .55, .86, hz-.2, hz+.2, W2, mode="sub"),
                          *[bx(f"groove_f{i}", -hx-.1, hx+.1, y-.006, y+.006, hz-.008, hz+.1, D, mode="sub") for i, y in enumerate((.20, .36, .52, .68, .84, 1.00, 1.16))],
                          *[bx(f"groove_b{i}", -hx-.1, hx+.1, y-.006, y+.006, -hz-.1, -hz+.008, D, mode="sub") for i, y in enumerate((.20, .36, .52, .68, .84, 1.00, 1.16))],
                          *[bx(f"groove_r{i}", hx-.008, hx+.1, y-.006, y+.006, -hz-.1, hz+.1, D, mode="sub") for i, y in enumerate((.20, .36, .52, .68, .84, 1.00))],
                          *[bx(f"groove_l{i}", -hx-.1, -hx+.008, y-.006, y+.006, -hz-.1, hz+.1, D, mode="sub") for i, y in enumerate((.20, .36, .52, .68, .84, 1.00))]])
    corner = [bx("corner", hx-.04, hx+.022, 0, eave, hz-.04, hz+.022, D, round=.15, mirror="xz")]
    frames = [bx("jamb_l", -.42, -.355, 0, 1.04, hz-.03, hz+.028, Fr, round=.15), bx("jamb_r", .135, .20, 0, 1.04, hz-.03, hz+.028, Fr, round=.15),
              bx("lintel", -.45, .23, .975, 1.055, hz-.03, hz+.034, Fr, round=.15), bx("sill_door", -.36, .14, 0, .065, hz-.06, hz+.05, D, round=.15)]
    for n, x0, x1, y0, y1 in (("wf", .30, .52, .55, .86),):
        frames.append(grp(n, [bx("o", x0-.05, x1+.05, y0-.05, y1+.05, hz-.02, hz+.028, Fr, round=.1), bx("i", x0, x1, y0, y1, hz-.3, hz+.3, Fr, mode="sub")]))
    frames.append(grp("ws", [bx("o", hx-.02, hx+.03, .49, 1.01, -.24, .26, Fr, round=.1), bx("i", hx-.3, hx+.3, .55, .95, -.18, .20, Fr, mode="sub")]))
    frames.append(bx("ws_sill", hx-.02, hx+.075, .47, .52, -.26, .28, Fr, round=.2))
    frames.append(bx("ws_cross", hx-.01, hx+.022, .735, .765, -.18, .20, Fr))
    frames.append(bx("ws_cross2", hx-.01, hx+.022, .55, .95, -.005, .025, Fr))
    frames.append(grp("wb", [bx("o", -.26, .26, .49, 1.01, -hz-.03, -hz+.02, Fr, round=.1), bx("i", -.20, .20, .55, .95, -hz-.3, -hz+.3, Fr, mode="sub")]))
    truss = [bx("tie", -hx, hx, eave-.035, eave+.035, hz-.01, hz+.035, D), bx("king", -.03, .03, eave, ridge-.05, hz-.01, hz+.030, D),
             rod("strut_l", [-.02, eave+.03, hz+.012], [-.27, eave+.30, hz+.012], .024, D), rod("strut_r", [.02, eave+.03, hz+.012], [.27, eave+.30, hz+.012], .024, D)]
    ex, ey = hx+.17, eave-.085
    pitch = math.degrees(math.atan2(ridge-ey, ex)); sl = math.hypot(ridge-ey, ex)
    roof = []
    for s in (1, -1):
        for i in range(5):
            u = (i+.5)/5
            roof.append(box(f"board{s}{i}", P(s*ex*(1-u), ey+(ridge-ey)*u+.035+(0 if s > 0 else .001), 0), [round(sl/5+.05, 3), .042, 1.46], Rf if i % 2 == 0 else Rf2, round=.12, rotate=[0, 0, -s*(pitch-5)]))
    roof.append(bx("ridge", -.065, .065, ridge+.01, ridge+.085, -.75, .75, D, round=.4))
    barge = [rod("barge_l", [-ex+.02, ey+.01, hz+.10], [0, ridge+.015, hz+.10], .030, D, mirror="z")]
    barge = [rod("barge_l", [-ex+.02, ey+.01, .70], [0, ridge+.015, .70], .030, D, mirror="z"), rod("barge_r", [ex-.02, ey+.01, .70], [0, ridge+.015, .70], .030, D, mirror="z")]
    return ("Wooden playhouse: plank walls with an open doorway and framed open windows, trussed gable, overlapping roof boards; empty inside",
            [layer("Wood", "lumber", [walls], rough=.75, hollow=True), layer("Wood_trim", "lumber", corner+truss+barge), layer("Wood_frame", "lumber", frames, finish="painted"),
             layer("Wood_roof", "lumber", roof, finish="painted")], {"setting": ["home", "playground"]})

# ---------------------------------------------------------------- rides
def wheel(i, x, y, z, r, parts, layers, hub="#c9ced3"):
    out = 1 if x > 0 else -1
    layers.append(layer(f"Rubber_wheel_{i}", "rubber", [cyl("tyre", [x, y, z], r, r*.8, "#26282c", axis="x", round=.45)]))
    layers.append(layer(f"Steel_wheel_{i}", "steel", [cyl("hub", [x+out*r*.38, y, z], r*.5, r*.18, hub, axis="x", round=.3)]))
    parts[f"wheel_{i}"] = part([f"Rubber_wheel_{i}", f"Steel_wheel_{i}"], "spin", [x, y, z], [1, 0, 0])

@piece("roller_coaster_car")
def coaster_car():
    # one car 2.3 m long, 1.25 wide, 1.15 high: two rows of two seats, sloping nose to +z
    R_, Y, K, Ch, S_ = "#d8432f", "#f5c542", "#2f3238", "#565c64", "#c9ced3"
    def hull(n, d, c, extra=()):
        return grp(n, [bx("tub", -.56-d, .56+d, .34, .84+d, -1.05-d, .42, c, round=.32),
                       spl("nose_l", [(.27, .58, .25, .29+d), (.20, .52, .72, .22+d), (.13, .48, .98, .14+d)], c, .16, mirror="x"),
                       spl("nose_m", [(0, .62, .22, .28+d), (0, .53, .74, .21+d), (0, .48, 1.00, .14+d)], c, .18),
                       bx("flat", -1, 1, 0, .36, -2, 2, c, mode="sub"),
                       bx("cock_back", -.46, .46, .48, 1.4, -.94, -.50, K, mode="sub", round=.25),
                       bx("cock_front", -.46, .46, .48, 1.4, -.30, .20, K, mode="sub", round=.25),
                       cyl("door_back", [0, .88, -.66], .20, 2.0, c, axis="x", mode="sub"),
                       cyl("door_front", [0, .88, -.01], .20, 2.0, c, axis="x", mode="sub"), *extra])
    body = hull("body", 0, R_)
    stripe = hull("stripe", .012, Y, [bx("keep", -1, 1, .545, .605, -2, 2, Y, mode="intersect")])
    seats, bars = [], []
    for k, z in enumerate((-.83, -.20)):
        for s in (1, -1):
            x = s*.235
            seats += [bx(f"seat{k}{s}", x-.19, x+.19, .46, .57, z-.10, z+.28, K, round=.35),
                      box(f"back{k}{s}", [x, .80, z-.11], [.36, .56, .13], K, round=.45, rotate=[-9, 0, 0]),
                      box(f"head{k}{s}", [x, 1.12, z-.165], [.24, .20, .12], K, round=.5, rotate=[-9, 0, 0])]
        bars.append(bent(f"lap{k}", [(-.49, .70, z+.33), (-.49, .90, z+.27), (.49, .90, z+.27), (.49, .70, z+.33)], .028, S_, f=.12))
    chassis = [bx("frame", -.62, .62, .25, .375, -1.12, .92, Ch, round=.2), bx("bumper_b", -.45, .45, .22, .32, -1.22, -1.08, Ch, round=.4), bx("bumper_f", -.40, .40, .24, .34, .88, 1.14, Ch, round=.4),
               rod("axle_f", [-.70, .16, .62], [.70, .16, .62], .032, Ch), rod("axle_b", [-.70, .16, -.78], [.70, .16, -.78], .032, Ch),
               bx("hanger_f", .50, .58, .14, .28, .57, .67, Ch, mirror="x"), bx("hanger_b", .50, .58, .14, .28, -.83, -.73, Ch, mirror="x"),
               rod("side_bar", [.63, .16, -.78], [.63, .16, .62], .026, Ch, mirror="x")]
    lamps = [ball("lens", [.20, .575, 1.085], [.16, .11, .11], "#eef4f6", mirror="x", rotate=[18, 22, 0])]
    rims = [ball("rim", [.198, .573, 1.062], [.20, .145, .11], S_, mirror="x", rotate=[18, 22, 0])]
    layers, parts = [], {}
    for i, (x, z) in enumerate(((.70, .62), (-.70, .62), (.70, -.78), (-.70, -.78))): wheel(i+1, x, .16, z, .16, parts, layers)
    return ("Roller coaster car: red hull with a sloping nose, two rows of two high-backed seats with lap bars, wheeled chassis",
            [layer("Plastic", "plastic", [body], rough=.25, hollow=True), layer("Plastic_stripe", "plastic", [stripe], hollow=True), layer("Leather", "leather", seats),
             layer("Steel", "steel", bars+rims, hollow=True), layer("Steel_chassis", "steel", chassis, finish="painted", hollow=True), layer("Clear_glass", "clear_glass", lamps), *layers],
            {"setting": ["playground"], "parts": parts})

@piece("bumper_car")
def bumper_car():
    # dodgem 1.75 m long, 1.15 wide: fat rubber ring, rounded shell, two seats, wheel, contact pole to 2.0 m
    Bd, W, K, Ru, S_ = "#3479c9", "#f4f1e8", "#2f3238", "#3a3c42", "#c9ced3"
    def oval(n, w, l, y0, y1, c, z=0, rnd=.3, **k): return {"name": n, "brush": "cylinder", "at": P(0, (y0+y1)/2, z), "size": P(w, y1-y0, l), "color": c, "round": rnd, "blend": 0, **k}
    bumper = grp("bumper", [oval("o", 1.22, 1.82, .05, .29, Ru, rnd=.85), oval("i", .86, 1.44, -.2, .6, Ru, rnd=0, mode="sub"),
                            oval("line", 1.30, 1.90, .158, .182, Ru, rnd=0, mode="sub") if False else grp("g", [oval("a", 1.3, 1.9, .160, .180, Ru, rnd=0), oval("b", 1.19, 1.79, 0, .4, Ru, rnd=0, mode="sub")], mode="sub")])
    pan = [oval("pan", .98, 1.56, .07, .25, K, rnd=.2)]
    def hull(n, d, c, extra=()):
        return grp(n, [oval("skirt", .96+2*d, 1.56+2*d, .22, .46+d, c, rnd=.5),
                       ball("nose", [0, .40, .26], [.90+2*d, .46+2*d, 1.02+2*d], c, blend=.08),
                       spl("shoulder", [(.32, .42, .20, .13+d), (.34, .56, -.28, .13+d), (.27, .66, -.62, .12+d)], c, .16, mirror="x"),
                       spl("tail", [(-.20, .60, -.66, .15+d), (.20, .60, -.66, .15+d)], c, .14),
                       bx("flat", -1, 1, 0, .24, -2, 2, c, mode="sub"),
                       bx("cockpit", -.34, .34, .36, 1.3, -.57, .10, K, mode="sub", round=.45, blend=.03), *extra])
    body = hull("body", 0, Bd)
    stripe = hull("stripe", .007, W, [bx("keep", -.085, .085, .3, 1.2, .10, 1.2, W, mode="intersect")])
    coam = grp("coaming", [torus("t", [0, 0, 0], .34, .032, K)], at=[0, .0, 0])
    seats = []
    for s in (1, -1):
        x = s*.165
        seats += [bx(f"seat{s}", x-.155, x+.155, .34, .47, -.48, -.14, K, round=.35),
                  grp(f"back{s}", [bx("pad", -.15, .15, -.24, .28, -.06, .06, K, round=.55), *[bx(f"rib{i}", -.012+dx, .012+dx, -.18, .20, .045, .09, K, mode="sub", blend=.015) for i, dx in enumerate((-.06, .06))]], at=[x, .66, -.50], rotate=[-13, 0, 0])]
    column = rod("column", [0, .44, .20], [0, .68, -.02], .030, S_)
    wheel_ = [grp("steer", [torus("rim", [0, 0, 0], .135, .024, K), rod("spoke", [-.135, 0, 0], [.135, 0, 0], .016, K), rod("spoke2", [0, 0, 0], [0, 0, .135], .016, K), ball("hub", [0, 0, 0], .06, K)], at=[0, .69, -.03], rotate=[-48, 0, 0])]
    pole = [rod("pole", [0, .55, -.76], [0, 1.96, -.76], .022, S_), rod("contact", [0, 1.94, -.76], [0, 2.02, -.66], .026, S_, round_=1), lathe("boot", [0, 0, -.76], [[.07, .66], [.06, .72], [.028, .80]], S_)]
    lamps = [ball("lens", [.215, .455, .722], [.17, .095, .09], "#eef4f6", mirror="x", rotate=[30, 24, 0])]
    rims = [ball("rim", [.212, .450, .700], [.215, .135, .09], S_, mirror="x", rotate=[30, 24, 0])]
    return ("Bumper car: fat oval rubber ring, glossy blue shell with a white nose stripe, open two-seat cockpit with steering wheel, headlights and a tall contact pole",
            [layer("Plastic", "plastic", [body], rough=.2, hollow=True), layer("Plastic_stripe", "plastic", [stripe], rough=.2, hollow=True), layer("Rubber", "rubber", [bumper], hollow=True),
             layer("Rubber_wheel", "rubber", wheel_), layer("Leather", "leather", seats), layer("Steel", "steel", [column, *pole, *rims], hollow=True), layer("Steel_pan", "steel", pan, finish="painted", hollow=True), layer("Clear_glass", "clear_glass", lamps)],
            {"setting": ["playground"]})

@piece("teacup_ride")
def teacup_ride():
    # one giant cup 1.6 m across on a 2.3 m saucer, rim 1.25 m: door notch to +z, handle to +x, bench and turn wheel inside
    Cp, Tr, Sc, Se, S_ = "#ef8fa0", "#fbf3df", "#6fc4b4", "#8a5fb0", "#c9ced3"
    saucer = [grp("plate", [lathe("saucer", [0, 0, 0], [[.72, 0], [.80, .07], [1.00, .12], [1.14, .185], [1.155, .23]], Sc), lathe("dish", [0, 0, 0], [[.74, .17], [.98, .185], [1.12, .25]], Sc, mode="sub")])]
    bowl = grp("bowl", [shell("cup", [[.40, .165], [.47, .22], [.455, .29], [.62, .36], [.75, .50], [.805, .70], [.81, .98], [.85, 1.25]], .06, Cp, floor=.08),
                        bx("door", -.27, .27, .52, 1.6, .4, 1.2, Cp, mode="sub", round=.35)])
    lip = grp("lip", [torus("t", [0, 1.25, 0], .82, .042, Tr), bx("door", -.27, .27, .9, 1.6, .4, 1.2, Tr, mode="sub")])
    jambs = [bent("door_edge", [(-.295, 1.25, .766), (-.29, .80, .735), (-.22, .545, .70), (.22, .545, .70), (.29, .80, .735), (.295, 1.25, .766)], .034, Tr, f=.12)]
    foot = torus("foot_ring", [0, .24, 0], .455, .032, Tr)
    band = grp("band", [lathe("b", [0, 0, 0], [[.79, .84], [.828, .87], [.832, .94], [.80, .955]], Tr), cyl("in", [0, .9, 0], .775, .5, Tr, mode="sub", round=0), bx("door", -.33, .33, .4, 1.2, .4, 1.2, Tr, mode="sub")])
    ear = grp("ear", [torus("ring", [.92, .82, 0], .25, .065, Cp, axis="z"), cyl("keep", [0, .82, 0], .80, 1.0, Cp, mode="sub", round=0)])
    bench = grp("bench", [lathe("o", [0, 0, 0], [[.38, .24], [.56, .34], [.68, .46], [.70, .56]], Se), cyl("in", [0, .5, 0], .36, 1.0, Se, mode="sub", round=0), bx("door", -.30, .30, .0, 1.4, .3, 1.2, Se, mode="sub")])
    spin = [cyl("post", [0, .52, 0], .055, .56, S_, round=.1), torus("turn", [0, .84, 0], .27, .032, S_),
            rod("sp1", [-.27, .84, 0], [.27, .84, 0], .022, S_), rod("sp2", [0, .84, -.27], [0, .84, .27], .022, S_), ball("hub", [0, .84, 0], .12, S_)]
    cup_layers = ["Plastic", "Plastic_trim", "Plastic_seat", "Steel"]
    return ("Teacup ride: a giant pink cup with a door notch, rim, band and handle on a saucer, a ring bench and a turning wheel inside",
            [layer("Plastic", "plastic", [bowl, ear], rough=.25, hollow=True), layer("Plastic_trim", "plastic", [lip, *jambs, foot, band], hollow=True), layer("Plastic_seat", "plastic", [bench], hollow=True),
             layer("Steel", "steel", spin, hollow=True), layer("Plastic_saucer", "plastic", saucer, rough=.25, hollow=True)],
            {"setting": ["playground"], "parts": {"cup": part(cup_layers, "spin", [0, .2, 0], [0, 1, 0])}})

run(__file__)
