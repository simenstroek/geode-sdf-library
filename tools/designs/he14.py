"""HE14 heroes: Latin American quipu, vaquero saddle, lion door knocker; Norse spectacle helmet with mail, gable with dragon finial, high seat.
Usage: python tools/designs/he14.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, lin, rad, L, lathe, ring
from he01 import view, drape, frame, R, spl, curl, rot, euler
from he02 import spiral, scaled
from he03 import weave
from he04 import inflate
from he12 import Field, tags, rod, poly, clean
from he12 import side as side12
MX = {"mirror": "x"}
sind, cosd = (lambda a: math.sin(math.radians(a))), (lambda a: math.cos(math.radians(a)))


# ---------------------------------------------------------------- quipu
def walk(pts, step):
    """3D points in even steps along a smooth curve, with the running length."""
    from he01 import curve
    c = curve([[*p, 0][:4] for p in pts], 20)[:, :3]; c = c[np.r_[True, np.linalg.norm(np.diff(c, axis=0), axis=1) > 1e-7]]
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; n = max(4, round(s[-1]/step)); t = np.linspace(0, s[-1], n+1)
    return np.column_stack([np.interp(t, s, c[:, i]) for i in range(3)]), t
def cord(n, pts, c, r=.0105, off=.0078, pitch=.056, fray=(0, 0), splay=.026, chunk=50):
    """Two-ply cord: two strands turning about each other; `fray` = length left open at the start and the end."""
    p, t = walk(pts, pitch/6); out = []; tan = np.gradient(p, axis=0); tan /= np.linalg.norm(tan, axis=1)[:, None]
    nn = np.cross(tan, [0, 0, 1.]); nn /= np.linalg.norm(nn, axis=1)[:, None]; bb = np.cross(tan, nn); T = t[-1]
    f0, f1 = fray; tt = np.clip(t, f0, T-f1)
    o = off+splay*(np.clip((f0-t)/(f0 or 1), 0, 1)**.8+np.clip((t-T+f1)/(f1 or 1), 0, 1)**.8)
    a0 = 2*math.pi*tt/pitch-2*math.pi*(T-f1)/pitch                # the plies part in the plane of the picture
    for h in (0, 1):
        a = a0+math.pi*h; q = p+nn*(o*np.cos(a))[:, None]+bb*(o*np.sin(a))[:, None]
        for m, i in enumerate(range(0, len(q)-1, chunk)):
            s = [(*x, r) for x in q[i:i+chunk+1]]
            if len(s) > 1: out.append(spl(f"{n}_ply{h}_{m}", s, c))
    return out, p, t
def aim(d):
    """Rotation about z that takes -y to the direction d (in the xy plane)."""
    return [0, 0, math.degrees(math.atan2(d[0], -d[1]))]
def quipu():
    TOP, MAIN = "#b98f57", "#a87c48"
    cols = ["#e0cfa4", "#8c5531", "#d9b26a", "#a23a2b", "#e0cfa4", "#3f6480", "#c98f3f", "#7b4a2c", "#e0cfa4"]
    sh = []
    line = [(-.445, .800, 0), (-.30, .806, 0), (-.13, .786, 0), (-.03, .796, -.014), (.040, .838, -.012), (.022, .888, 0), (-.022, .888, 0), (-.040, .838, .012), (.03, .796, .014), (.13, .786, 0), (.30, .806, 0), (.445, .800, 0)]
    sh += cord("hanging_line", line, TOP, .0115, .0088, .062, fray=(.055, .055))[0]
    k, m = .300, .245                                            # the main cord sags from the hanging line
    arc = [(-k, .800, .004), (-k*.955, .735, .004), (-k*.80, .655, 0), (-k*.52, .590, 0), (0, .556, 0), (k*.52, .590, 0), (k*.80, .655, 0), (k*.955, .735, .004), (k, .800, .004)]
    s, p, t = cord("main_cord", arc, MAIN, .0140, .0105, .074); sh += s
    for x in (-1, 1):                                            # tied on with four turns
        sh.append(grp("tie", [ball("turn", [0, 0, 0], [.024, .078, .074], TOP, repeat=lin(3, 1, 1, .021))], at=[x*k, .803, .002], rotate=[0, 0, -4*x]))
        sh.append(ball("tie_tail", [x*(k-.004*1), .757, .008], [.066, .024, .062], TOP, rotate=[0, 0, 12*x]))
    T = t[-1]; n = 9
    lens_ = [.235, .325, .400, .455, .500, .445, .395, .330, .240]
    knots = [[("long", .45, 3)], [("one", .30), ("long", .62, 4)], [("one", .26), ("one", .36), ("one", .66)], [("long", .28, 4), ("eight", .62)], [("one", .22), ("long", .46, 5), ("one", .70)],
             [("one", .33), ("one", .43), ("long", .68, 3)], [("long", .30, 3), ("one", .60)], [("eight", .36), ("one", .66)], [("long", .48, 3)]]
    def knot(name, p, d, kind, c):
        a = aim(d)
        if kind[0] == "long": kids = [grp("turns", [ball("turn", [0, 0, 0], [.056, .0225, .054], c, repeat=lin(1, kind[2], 1, 0, .0185, 0))], rotate=[0, 0, 14])]
        elif kind[0] == "one": kids = [ball("over", [0, .004, .003], [.060, .027, .054], c, rotate=[0, 0, 26]), ball("under", [0, -.004, 0], [.056, .026, .056], c, rotate=[0, 0, -24])]
        else: kids = [ball("over", [0, .016, .002], [.060, .027, .056], c, rotate=[0, 0, 22]), ball("mid", [0, 0, .004], [.058, .025, .058], c, rotate=[0, 0, -24]), ball("under", [0, -.016, .002], [.060, .027, .056], c, rotate=[0, 0, 22])]
        return grp(name, kids, at=R(p), rotate=a)
    for i in range(n):
        s0 = T*(.150+.700*i/(n-1)); q = np.array([np.interp(s0, t, p[:, j]) for j in range(3)]); q2 = np.array([np.interp(s0+.01, t, p[:, j]) for j in range(3)]); tg = (q2-q)/np.linalg.norm(q2-q)
        u = (i-(n-1)/2)/((n-1)/2); lean = u*21; l = lens_[i]; w = .012*(1 if i % 2 else -1)
        d = np.array([sind(lean), -cosd(lean), 0]); e = np.array([cosd(lean), sind(lean), 0]); c = cols[i]
        P = lambda f: q+d*l*f+e*(w*math.sin(2.1*math.pi*f)-u*.040*f*f)+np.array([0, 0, .008*math.sin(3*f+i)])
        s, pp, tt = cord(f"cord{i}", [P(f) for f in np.linspace(.0, 1, 7)], c, fray=(0, .060), splay=.021); sh += s
        sh.append(grp(f"hitch{i}", [ball("loop", [0, 0, 0], [.024, .076, .074], c, repeat=lin(2, 1, 1, .032)), ball("bar", [0, -.030, .006], [.058, .026, .060], c)], at=R(q), rotate=[0, 0, math.degrees(math.atan2(tg[1], tg[0]))]))
        for j, kk in enumerate(knots[i]+[("one", 1-.062/l)]):
            f = kk[1]*tt[-1]; a = np.array([np.interp(f, tt, pp[:, z]) for z in range(3)]); b = np.array([np.interp(f+.01, tt, pp[:, z]) for z in range(3)]); sh.append(knot(f"knot{i}_{j}", a, b-a, kk, c))
        if i in (2, 6):                                          # a side cord of its own colour
            f = .13*tt[-1]; a = np.array([np.interp(f, tt, pp[:, z]) for z in range(3)]); sd = -1 if i == 2 else 1; c2 = "#a23a2b" if i == 2 else "#3f6480"
            sh.append(ball(f"side_hitch{i}", R(a), [.054, .030, .054], c2, rotate=[0, 0, lean]))
            pts = [a, a+[sd*.032, -.045, .012], a+[sd*.043+u*.03, -.12, .012], a+[sd*.040+u*.055, -.195, .010]]
            s, pp, tt = cord(f"side_cord{i}", pts, c2, fray=(0, .045), splay=.018); sh += s
            a = np.array([np.interp(tt[-1]-.047, tt, pp[:, z]) for z in range(3)]); sh.append(knot(f"side_knot{i}", a, pts[-1]-pts[-2], ("one",), c2))
    low = min(x["points"][j][1]-x["points"][j][3] for x in sh if "points" in x for j in range(len(x["points"])))
    return ("Repeats: knot turns and hitch loops. Added: a hanging line with a loop to hang it by, the thick main cord sagging from it, nine pendant cords and two side cords, all laid from two plies that part at the frayed ends; "
            "each pendant is hitched over the main cord and tied with single knots, figure-eights and long knots of several turns. Not symmetric: every cord has its own colour, length and knots.",
            tags("quipu", ["khipu", "knotted cords", "inca record", "knotted string", "talking knots", "tally cords"], "wall", {"Rope": {"material": "cotton"}}),
            [L("Rope", [grp("quipu", sh, at=[0, -low, 0])], .9)])


# ---------------------------------------------------------------- spectacle helmet with mail
def helmet_mail():
    I, IL, ID, M, MD, B, BD = "#5d6268", "#7b8087", "#33373b", "#757b83", "#2b2e32", "#b8934a", "#6b5122"
    Y0, RD, HD = .300, .138, .165
    def dome(n, d, c, **k): return lathe(n, [0, Y0+HD/2-.02, 0], [[(RD+d)*math.sqrt(max(0, 1-(max(0, y)/(HD+d))**2)), y-HD/2+.02] for y in [-.04, 0, *[(HD+d)*sind(a) for a in (10, 20, 30, 40, 50, 60, 68, 75, 81, 86, 90)]]], c, **k)
    cap = [dome("cap", 0, I)]
    bands = grp("bands", [dome("plate", .0075, IL), grp("cross", [box("fore_aft", [0, .4, 0], [.040, 1, 1], IL), box("across", [0, .4, 0], [1, 1, .040], IL)], mode="intersect")])
    edges = grp("band_edges", [box("a", [.0135, .4, 0], [.0035, 1, 1], ID, mirror="x"), box("b", [0, .4, .0135], [1, 1, .0035], ID, mirror="z")], mode="seam", blend=.0035)
    rv = lambda n, a, m, c=IL, s=.0165: (lambda r, y: grp(n, [ball("rivet", [0, 0, 0], s, c, repeat=rad(m, r))], at=[0, y, 0]))((RD+.0065)*cosd(a), Y0+(HD+.0065)*sind(a))
    rivets = [rv(f"rivets{i}", a, 4) for i, a in enumerate((24, 42, 60, 76))]
    brow = [ring("browband", .283, .325, .1490, .12, IL, round=.12), cyl("groove", [0, .304, 0], .2, .027, ID, mode="seam", blend=.0030),
            grp("band_rivets", [grp("turn", [ball("rivet", [0, 0, 0], [.016, .016, .016], IL, repeat=rad(12, .1485))], rotate=[0, 15, 0])], at=[0, .304, 0])]
    inside = grp("inside", [dome("room", -.013, ID), cyl("neck", [0, .20, 0], .1255, .22, ID)], mode="sub")
    # the mask: a round shell cut to an outline in front
    ez, ey_, ea, eb = .0520, .2490, .0365, .0225
    ell = lambda n, d, c, **k: S("cylinder", n, [ez, ey_, .15], [2*(ea+d), .3, 2*(eb+d)], c, axis="z", mirror="x", **k)
    shell = lambda ro, ri, c: [cyl("o", [0, .24, 0], ro, .20, c), cyl("i", [0, .24, 0], ri, .3, c, mode="sub")]
    nasal = lambda d, c: poly("nasal", [(-.014-d, .330), (-.0165-d, .215), (0, .172-d*1.5), (.0165+d, .215), (.014+d, .330)], .4, c, soft=.002, at=[0, 0, .15])
    mask = grp("mask", [*shell(.1530, .1395, IL), grp("outline", [ell("goggle", .021, IL), nasal(.004, IL), box("temple", [0, .292, .15], [.268, .040, .3], IL)], mode="intersect", blend=.002), ell("eye", 0, ID, mode="sub")])
    rims = grp("rims", [*shell(.1600, .145, I), grp("outline", [ell("rim", .0125, I), nasal(-.0045, I)], mode="intersect", blend=.003), ell("eye", -.0, ID, mode="sub")])
    mask_rv = [ball(f"mask_rivet{i}", R([.1555*sind(a), y, .1555*cosd(a)]), .0135, IL, mirror="x") for i, (a, y) in enumerate(((46.5, .249), (20.5, .2160)))]
    # brass brows, hatched
    on = lambda a, y, r, d=.156: (d*sind(a), y, d*cosd(a), r)
    bw = [on(0, .286, .0125), on(9, .296, .0125), on(20, .308, .0130), on(33, .3075, .0125), on(45, .296, .0115), on(55, .280, .0100)]
    brows = grp("brows", [spl("brow", bw, B, 0, mirror="x"), box("hatch", [0, .30, .155], [.0045, .1, .016], BD, mode="sub", repeat=lin(15, 1, 1, .0135))])
    comb = grp("comb", [dome("ridge", .017, B), box("strip", [0, .4, 0], [.0145, 1, 1], B, mode="intersect", blend=.002), box("above_band", [0, .5+.318, 0], [1, 1, 1], B, mode="intersect"),
                        grp("notches", [box("notch", [0, 0, 0], [.1, .0060, .012], BD, repeat=rad(56, HD+.002, "x"))], at=[0, Y0-.004, 0], mode="sub")])
    knob = lathe("knob", [0, Y0+HD+.030, 0], [[.030, -.024], [.026, -.014], [.014, -.004], [.013, .001], [.019, .008], [.017, .017], [.007, .026], [0, .032]], B)
    # mail: one slanted link repeated round the head for each row, leaning the other way in the next
    rc = lambda y: .1440+.0085*(1-y/.29)+.042*(max(0, 1-y/.24))**2.2
    back = grp("backing", [lathe("o", [0, .145, 0], [[rc(y), y-.145] for y in np.linspace(.004, .290, 10)], MD), lathe("i", [0, .145, 0], [[rc(max(0, y))-.0145, y-.145] for y in np.linspace(-.02, .31, 10)], MD, mode="sub")])
    rows = []; m = 13; p = .286/m
    for i in range(m):
        y = .012+p*i; h = p*.40*(1 if i % 2 else -1); w = .0070; a = 0 if i % 2 else 180/46
        A, C = np.array([-w, y-h, rc(y-h)+.0005]), np.array([w, y+h, rc(y+h)+.0005]); T = rot([0, a, 0])
        rows.append(rod(f"links{i}", T @ A, T @ C, .0058, M, round=.9, repeat={"radial": 46, "radius": 0, "axis": "y"}))
    opening = grp("face_opening", [grp("lean", [box("cut", [.0, .1, .3], [.40, .9, .6], MD)], at=[-.117, .1, 0], rotate=[0, 0, 6]), grp("lean2", [box("cut", [0, .1, .3], [.40, .9, .6], MD)], at=[.117, .1, 0], rotate=[0, 0, -6], mode="intersect")], mode="sub")
    mail = grp("mail", [back, *rows, opening, box("ground", [0, -.5, 0], [1, 1, 1], MD, mode="sub")])
    return ("Mass: a domed cap turned as one lathe, hollowed; the same dome a little larger, clipped to a cross, is the banding. Cut: a round shell cut to a goggle outline with a pointed nose guard, eye holes, seams along the bands. "
            "Repeats: rivets and brow hatching; the mail curtain is a flared shell with one slanted link repeated round it per row, leaning the other way in every second row, cut open at the face. Added: brass brows, comb, knob. Mirror x.",
            tags("helmet", ["viking helmet", "spectacle helmet", "gjermundbu helmet", "helm", "chainmail helmet", "warrior helmet"], "surface",
                 {"Metal": {"material": "iron", "hollow": True}, "Brass": {"material": "brass", "hollow": True}, "Metal_mail": {"material": "wrought_iron", "hollow": True}}, setting=["battlefield"]),
            [L("Metal", [grp("helmet", [*cap, bands, edges, *rivets, *brow, inside]), mask, rims, *mask_rv], .38, 1), L("Brass", [brows, comb, knob], .32, 1), L("Metal_mail", [mail], .45, 1)])


# ---------------------------------------------------------------- high seat
def braid(n, put, u0, u1, half, r, turns, c, rings=False, **k):
    """Two strands plaited between u0 and u1, closed at both ends into one loop; optional ring round every crossing."""
    m = 10*turns; a = [(u0+(u1-u0)*t, half*math.sin(math.pi*turns*t), r) for t in np.linspace(0, 1, m+1)]; b = [(u, -v, r) for u, v, _ in a]
    st = [a, b]
    if rings: st += [[(u0+(u1-u0)*(i/turns)+half*.80*cosd(x), half*1.02*sind(x), r*.80) for x in np.linspace(20, 380, 15)] for i in range(1, turns)]
    return weave(n, st, put, c, amp=.60, step=(u1-u0)/m, **k)
def chair_high_seat():
    W, WL, D, P = "#8e5b36", "#b98049", "#4d2f1e", "#6b4328"
    X, ZB, ZF, w = .355, -.255, .240, .112
    post = lambda n, z, h: [box(n, [X, h/2, z], [w, h, w], W, bevel=.06, mirror="x")]
    sh = post("back_post", ZB, 1.235)+post("front_post", ZF, .70)
    sunk = lambda n, x, y0, y1, z, face: box(n, [x+(w/2 if face == "x" else 0), (y0+y1)/2, z+(w/2 if face == "z" else 0)], [.030 if face == "x" else .076, y1-y0, .030 if face == "z" else .076], D, mode="sub", mirror="x")
    pan = [sunk("panel_back", X, .80, 1.17, ZB, "z"), sunk("panel_front", X, .13, .635, ZF, "z"), sunk("panel_side", X, .24, .635, ZF, "x"), sunk("panel_back_side", X, .80, 1.17, ZB, "x"), sunk("panel_back_low", X, .24, .635, ZB, "x")]
    fz = lambda z: (lambda u, v, h: (X+v, u, z+w/2-.012+h)); fx = lambda z: (lambda u, v, h: (X+w/2-.012+h, u, z-v))
    kn = braid("braid_back", fz(ZB), .818, 1.152, .0235, .0125, 5, WL, mirror="x")+braid("braid_front", fz(ZF), .148, .617, .0235, .0125, 7, WL, mirror="x")+braid("braid_side", fx(ZF), .258, .617, .0235, .0125, 5, WL, mirror="x")
    kn += braid("braid_back_side", fx(ZB), .818, 1.152, .0235, .0125, 5, WL, mirror="x")+braid("braid_back_low", fx(ZB), .258, .617, .0235, .0125, 5, WL, mirror="x")
    fin = [box("post_cap", [X, 1.243, ZB], [.138, .030, .138], W, bevel=.3, mirror="x"),
           lathe("finial", [X, 1.335, ZB], [[.040, -.080], [.036, -.070], [.030, -.060], [.040, -.045], [.055, -.026], [.060, -.006], [.054, .016], [.038, .038], [.020, .060], [.008, .078], [0, .086]], W, mirror="x"),
           cyl("finial_line", [X, 1.329, ZB], .1, .005, D, mode="seam", blend=.005, mirror="x")]
    # back: planks and the arched crest
    zb = ZB; Rr = 2*X-w
    back = grp("back", [box("planks", [0, .765, zb], [Rr+.02, .70, .044], W), box("joint", [0, .765, zb], [.004, 2, 1], D, mode="seam", blend=.007, repeat=lin(4, 1, 1, .1215))])
    cr, cy_ = .298, 1.090
    arch = lambda n, d, z0, z1, c, low=1.045, **k: grp(n, [cyl("round", [0, cy_, (z0+z1)/2], cr-d, z1-z0, c, axis="z"), box("foot", [0, low+.5+d, 0], [2, 1, 2], c, mode="intersect")], **k)
    crest = grp("crest", [arch("board", 0, zb-.036, zb+.040, W), arch("field", .042, zb+.018, zb+.1, D, mode="sub", blend=.004), arch("field_back", .042, zb-.1, zb-.022, D, mode="sub", blend=.004), arch("edge_line", .020, zb-1, zb+1, D, low=1.045, mode="seam", blend=.0045)])
    rail = [box("crest_rail", [0, 1.052, zb], [Rr+.02, .050, .092], W, bevel=.2)]
    cx, cyk, s = 0, 1.196, .150
    tre = [(cx+1.18*s*(math.sin(t)+2*math.sin(2*t))/3*1.12, cyk-s*(math.cos(t)-2*math.cos(2*t))/3*1.05*-1*-1, .0185) for t in np.linspace(.3, 2*math.pi+.3, 49)]
    rg = [(cx+.112*math.cos(t), cyk+.004+.084*math.sin(t), .0135) for t in np.linspace(.2, 2*math.pi+.2, 25)]
    kn += weave("crest_knot", [tre, rg], lambda u, v, h: (u, v, zb+.030+h), WL, amp=.60, step=.024)
    kn += [curl("crest_curl", [.2050, 1.1220, zb+.026], [0, 0, 0], .034, .030, WL, D, turns=1.2, w=.0105, start=60, hand=-1, mirror="x")]
    # seat, rails, pegs
    seat = grp("seat", [box("boards", [0, .470, .005], [2*X+w+.018, .040, ZF-ZB+w+.030], WL, bevel=.12), box("joint", [0, .47, .005], [2, 1, .004], D, mode="seam", blend=.006, repeat=lin(1, 1, 3, 0, 0, .152))])
    rails = [box("apron_front", [0, .405, ZF], [Rr+.02, .090, .050], W), box("apron_back", [0, .405, ZB], [Rr+.02, .090, .050], W), box("apron_side", [X, .405, -.01], [.050, .090, .45], W, mirror="x"),
             box("stretcher_side", [X, .175, -.01], [.050, .062, .45], W, mirror="x"), box("stretcher_front", [0, .175, ZF], [Rr+.02, .062, .050], W), box("stretcher_back", [0, .175, ZB], [Rr+.02, .062, .050], W)]
    apron_cut = box("apron_line", [0, .405, ZF+.025], [Rr-.05, .040, .016], D, mode="sub")
    apron = [grp("apron_beads", [ball("bead", [0, .405, ZF+.018], [.052, .034, .026], WL, repeat=lin(9, 1, 1, .060))])]
    pegs = [grp(f"pegs{i}", [cyl("peg", [X+dx, y, z+w/2+.001], .011, .012, D, axis="z", round=.3)], mirror="x") for i, (dx, y, z) in enumerate(((0, .100, ZF), (0, .665, ZF), (0, .760, ZB)))]
    # arms ending in beast heads
    ay = .728
    arm = [box("arm", [X, ay, .025], [.116, .058, .56], W, bevel=.22, mirror="x")]
    hd = [ball("skull", [X, ay+.022, .325], [.134, .118, .150], W, blend=.02, mirror="x"), ball("muzzle", [X, ay+.004, .405], [.100, .078, .110], W, blend=.028, mirror="x"), ball("nose", [X, ay+.022, .447], [.070, .038, .034], W, blend=.012, mirror="x"),
          spl("brow", [(X-.050, ay+.056, .345, .016), (X-.022, ay+.074, .372, .017), (X, ay+.062, .392, .014), (X+.022, ay+.074, .372, .017), (X+.050, ay+.056, .345, .016)], W, .010, mirror="x")]
    cuts = [box("mouth", [X, ay-.014, .43], [.2, .0095, .100], D, mode="sub", mirror="x"), cyl("mouth_end", [X, ay-.014, .380], .010, .2, D, axis="x", mode="sub", mirror="x"),
            *[ball(f"nostril{j}", [X+s_*.017, ay+.026, .464], [.014, .012, .016], D, mode="sub", mirror="x") for j, s_ in enumerate((-1, 1))]]
    eyes = [ball(f"eye{j}", [X+s_*.042, ay+.045, .377], [.024, .026, .026], D, mirror="x") for j, s_ in enumerate((-1, 1))]
    ears = [spl(f"ear{j}", [(X+s_*.044, ay+.060, .312, .020), (X+s_*.050, ay+.084, .280, .018), (X+s_*.047, ay+.088, .240, .010)], W, .010, mirror="x") for j, s_ in enumerate((-1, 1))]
    jaw = [curl(f"jaw_curl", [X+.062, ay+.006, .318], [0, 90, 0], .034, .020, WL, D, turns=1.3, w=.0105, start=180, mirror="x"), curl(f"jaw_curl_in", [X-.062, ay+.006, .318], [0, -90, 0], .034, .020, WL, D, turns=1.3, w=.0105, start=0, hand=-1, mirror="x")]
    return ("Mass: four square posts, a plank back, an arched crest board, a boarded seat. Cut: sunk panels in the posts and the crest, joints as seams. Added: plaits in the post panels, a three-looped knot with a ring in the crest, turned finials, "
            "arms that end in beast heads, rails with pegs. Mirror x.",
            tags("throne", ["high seat", "viking chair", "chieftain's chair", "carved chair", "jarl throne", "armchair"], "ground", {"Wood": {"material": "oak", "finish": ["carved"]}}, setting=["home", "palace"]),
            [L("Wood", [grp("posts", sh+pan), *kn, *fin, back, crest, *rail, seat, grp("rails", rails+[apron_cut]), *apron, *pegs, grp("arms", arm+hd+cuts), *eyes, *ears, *jaw], .7)])


TYPES = {"quipu": "latin_american/props/writing", "saddle": "latin_american/props/travel", "knocker_lion": "latin_american/props/hardware", "helmet_mail": "norse/props/armour",
         "gable_dragon": "norse/architecture/roofs", "chair_high_seat": "norse/props/furniture"}
if __name__ == "__main__":
    memo = ROOT / "_scratch/he14/numbers.json"; memo.parent.mkdir(parents=True, exist_ok=True)
    nums = json.load(open(memo)) if memo.exists() else {}
    for t in sys.argv[1:] or TYPES:
        d = ROOT / TYPES[t] / t / "candidates"; d.mkdir(exist_ok=True)
        about, tg, layers = globals()[t]()
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        json.dump(clean({"about": about, "tags": tg, "layers": layers}), open(d / f"{nums[t]}.json", "w"), indent=1, default=float)
        json.dump(nums, open(memo, "w"))
