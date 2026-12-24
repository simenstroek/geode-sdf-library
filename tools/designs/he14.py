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


def ring_z(n, x, y, ro, ri, t, c, **k): return grp(n, [cyl("o", [x, y, 0], ro, t, c, axis="z", round=.1), cyl("i", [x, y, 0], ri, 1, c, axis="z", mode="sub")], **k)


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
    line = [(-.475, .800, 0), (-.30, .806, 0), (-.13, .786, 0), (-.03, .796, -.014), (.040, .838, -.012), (.022, .888, 0), (-.022, .888, 0), (-.040, .838, .012), (.03, .796, .014), (.13, .786, 0), (.30, .806, 0), (.475, .800, 0)]
    sh += cord("hanging_line", line, TOP, .0115, .0088, .062, fray=(.055, .055))[0]
    k, m = .345, .245                                            # the main cord sags from the hanging line
    arc = [(-k, .800, .004), (-k*.965, .735, .004), (-k*.82, .664, 0), (-k*.50, .612, 0), (0, .588, 0), (k*.50, .612, 0), (k*.82, .664, 0), (k*.965, .735, .004), (k, .800, .004)]
    s, p, t = cord("main_cord", arc, MAIN, .0140, .0105, .074); sh += s
    for x in (-1, 1):                                            # tied on with four turns
        sh.append(grp("tie", [ball("turn", [0, 0, 0], [.024, .078, .074], TOP, repeat=lin(3, 1, 1, .021))], at=[x*k, .803, .002], rotate=[0, 0, -4*x]))
        sh.append(ball("tie_tail", [x*(k-.004*1), .757, .008], [.066, .024, .062], TOP, rotate=[0, 0, 12*x]))
    T = t[-1]; n = 9
    lens_ = [.300, .400, .470, .530, .580, .520, .465, .405, .310]
    knots = [[("long", .45, 3)], [("one", .34), ("long", .64, 3)], [("long", .50, 4)], [("one", .30), ("eight", .62)], [("one", .22), ("long", .52, 5)],
             [("long", .36, 3), ("one", .68)], [("one", .55)], [("eight", .36), ("one", .66)], [("long", .48, 3)]]
    def knot(name, p, d, kind, c):
        a = aim(d)
        if kind[0] == "long": kids = [grp("turns", [ball("turn", [0, 0, 0], [.050, .0215, .049], c, repeat=lin(1, kind[2], 1, 0, .0185, 0))], rotate=[0, 0, 14])]
        elif kind[0] == "one": kids = [ball("over", [0, .004, .003], [.053, .024, .054], c, rotate=[0, 0, 26]), ball("under", [0, -.004, 0], [.050, .023, .050], c, rotate=[0, 0, -24])]
        else: kids = [ball("over", [0, .016, .002], [.053, .024, .056], c, rotate=[0, 0, 22]), ball("mid", [0, 0, .004], [.052, .023, .052], c, rotate=[0, 0, -24]), ball("under", [0, -.016, .002], [.053, .024, .056], c, rotate=[0, 0, 22])]
        return grp(name, kids, at=R(p), rotate=a)
    for i in range(n):
        s0 = T*(.135+.730*i/(n-1)); q = np.array([np.interp(s0, t, p[:, j]) for j in range(3)]); q2 = np.array([np.interp(s0+.01, t, p[:, j]) for j in range(3)]); tg = (q2-q)/np.linalg.norm(q2-q)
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
    Y0, RD, HD = .290, .138, .182
    def dome(n, d, c, **k): return lathe(n, [0, Y0+HD/2-.02, 0], [[(RD+d)*math.sqrt(max(0, 1-(max(0, y)/(HD+d))**2)), y-HD/2+.02] for y in [-.04, 0, *[(HD+d)*sind(a) for a in (10, 20, 30, 40, 50, 60, 68, 75, 81, 86, 90)]]], c, **k)
    cap = [dome("cap", 0, I)]
    bands = grp("bands", [dome("plate", .0075, IL), grp("cross", [box("fore_aft", [0, .4, 0], [.040, 1, 1], IL), box("across", [0, .4, 0], [1, 1, .040], IL)], mode="intersect")])
    edges = grp("band_edges", [box("a", [.0135, .4, 0], [.0035, 1, 1], ID, mirror="x"), box("b", [0, .4, .0135], [1, 1, .0035], ID, mirror="z")], mode="seam", blend=.0035)
    rv = lambda n, a, m, c=IL, s=.0165: (lambda r, y: grp(n, [ball("rivet", [0, 0, 0], s, c, repeat=rad(m, r))], at=[0, y, 0]))((RD+.0065)*cosd(a), Y0+(HD+.0065)*sind(a))
    rivets = [rv(f"rivets{i}", a, 4) for i, a in enumerate((24, 42, 60, 76))]
    brow = [ring("browband", .275, .320, .1490, .12, IL, round=.12), cyl("groove", [0, .2975, 0], .2, .029, ID, mode="seam", blend=.0030),
            grp("band_rivets", [grp("turn", [ball("rivet", [0, 0, 0], [.016, .016, .016], IL, repeat=rad(12, .1485))], rotate=[0, 15, 0])], at=[0, .2975, 0])]
    inside = grp("inside", [dome("room", -.013, ID), cyl("neck", [0, .20, 0], .1255, .22, ID)], mode="sub")
    # the mask: a round shell cut to an outline in front
    ez, ey_, ea, eb = .0590, .2350, .0425, .0285
    ell = lambda n, d, c, **k: S("cylinder", n, [ez, ey_, .15], [2*(ea+d), .3, 2*(eb+d)], c, axis="z", mirror="x", **k)
    shell = lambda ro, ri, c: [cyl("o", [0, .23, 0], ro, .24, c), cyl("i", [0, .24, 0], ri, .3, c, mode="sub")]
    nasal = lambda d, c: poly("nasal", [(-.014-d, .298), (-.0185-d, .195), (0, .140-d*1.5), (.0185+d, .195), (.014+d, .298)], .4, c, soft=.002, at=[0, 0, .15])
    mask = grp("mask", [*shell(.1530, .1395, IL), grp("outline", [ell("goggle", .024, IL), nasal(.004, IL), box("temple", [0, .280, .15], [.290, .046, .3], IL)], mode="intersect", blend=.002), ell("eye", 0, ID, mode="sub")])
    rims = grp("rims", [*shell(.1600, .145, I), grp("outline", [ell("rim", .0140, I), nasal(-.0045, I)], mode="intersect", blend=.003), ell("eye", -.0, ID, mode="sub")])
    mask_rv = [ball(f"mask_rivet{i}", R([.1555*sind(a), y, .1555*cosd(a)]), .0135, IL, mirror="x") for i, (a, y) in enumerate(((52, .232), (24, .1880)))]
    # brass brows, hatched
    on = lambda a, y, r, d=.156: (d*sind(a), y, d*cosd(a), r)
    bw = [on(0, .278, .0130), on(9, .291, .0135), on(21, .3055, .0140), on(35, .3040, .0135), on(49, .2880, .0120), on(61, .2660, .0100)]
    brows = grp("brows", [spl("brow", bw, B, 0, mirror="x"), box("hatch", [0, .30, .155], [.0045, .1, .016], BD, mode="sub", repeat=lin(15, 1, 1, .0135))])
    comb = grp("comb", [dome("ridge", .017, B), dome("hollow", -.005, B, mode="sub"), box("strip", [0, .4, 0], [.0145, 1, 1], B, mode="intersect", blend=.002), box("above_band", [0, .5+.312, 0], [1, 1, 1], B, mode="intersect"),])
    knob = lathe("knob", [0, Y0+HD+.030, 0], [[.030, -.024], [.026, -.014], [.014, -.004], [.013, .001], [.019, .008], [.017, .017], [.007, .026], [0, .032]], B)
    # mail: one slanted link repeated round the head for each row, leaning the other way in the next
    rc = lambda y: .1440+.0085*(1-y/.29)+.042*(max(0, 1-y/.24))**2.2
    back = grp("backing", [lathe("o", [0, .145, 0], [[rc(y), y-.145] for y in np.linspace(.004, .282, 10)], MD), lathe("i", [0, .145, 0], [[rc(max(0, y))-.0145, y-.145] for y in np.linspace(-.02, .31, 10)], MD, mode="sub")])
    rows = []; m = 11; p = .276/m
    for i in range(m):
        y = .012+p*i; h = p*.46*(1 if i % 2 else -1); w = .0100; a = 0 if i % 2 else 180/40
        A, C = np.array([-w, y-h, rc(y-h)+.0005]), np.array([w, y+h, rc(y+h)+.0005]); T = rot([0, a, 0])
        rows.append(rod(f"links{i}", T @ A, T @ C, .0073, M, round=.9, repeat={"radial": 40, "radius": 0, "axis": "y"}))
    opening = grp("face_opening", [grp("lean", [box("cut", [.0, .1, .3], [.40, .9, .6], MD)], at=[-.094, .1, 0], rotate=[0, 0, 1.5]), grp("lean2", [box("cut", [0, .1, .3], [.40, .9, .6], MD)], at=[.094, .1, 0], rotate=[0, 0, -1.5], mode="intersect")], mode="sub")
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
    back = grp("back", [box("planks", [0, .745, zb], [Rr+.02, .640, .044], W), box("joint", [0, .765, zb], [.004, 2, 1], D, mode="seam", blend=.007, repeat=lin(4, 1, 1, .1215))])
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


# ---------------------------------------------------------------- vaquero saddle (forward = +z)
def saddle():
    LE, LL, LD, LX = "#94502c", "#a9623a", "#4c2614", "#7d4123"
    RH, RD, WO, WD, WL, ME, MD = "#ddcfa6", "#8f7d52", "#a9794a", "#5f4026", "#e3d8bd", "#b9b6ac", "#5d5b55"
    Y, R0 = .470, .236                                           # the horse's back: an upright barrel, everything lies on it
    def barrel(n, r, c, **k): return grp(n, [cyl("round", [0, Y, 0], r, 1.6, c, axis="z"), box("sides", [0, Y-.5, 0], [2*r, 1, 1.6], c)], **k)
    def edge(n, z0, z1, y0, c, d=0, rd=.30, **k): return box(n, [0, (y0+d+1.3)/2, (z0+z1)/2], [3, 1.3-y0-d, z1-z0-2*d], c, round=0, bevel=0, **k)
    def outl(z0, z1, y0, c, d=0, lobe=None, q=.110):              # rounded lower corners in the side view, an optional lobe hanging lower
        z0, z1, y0 = z0+d, z1-d, y0+d; g = [poly("sheet", [(z0+q, y0), (z1-q, y0), (z1-q*.29, y0+q*.29), (z1, y0+q), (z1, 1.3), (z0, 1.3), (z0, y0+q), (z0+q*.29, y0+q*.29)], 3, c, soft=.012)]
        if lobe: g.append(cyl("lobe", [lobe[0], lobe[1], 0], lobe[2]-d, 3, c, axis="z", blend=.05))
        return side12("outline", g)
    def sheet(n, r1, r0, o, c, **k):
        a = outl(*o[:3], c, 0, *o[3:]); a["mode"] = "intersect"; a["blend"] = .005
        l = outl(*o[:3], LD, .020, *o[3:]); l.update(mode="seam", blend=.0045)
        return grp(n, [barrel("skin", r1, c), barrel("horse", r0, c, mode="sub"), a]+([l] if c != WL else []), **k)
    flc = sheet("lining", .2560, R0, (-.375, .252, .338), WL)
    skirt = sheet("skirt", .2720, .2500, (-.365, .242, .350), LE)
    jock = sheet("jockey", .3060, .2650, (-.325, .105, .520, (-.040, .590, .165)), LL)
    surf = lambda r, y: (r if y < Y else math.sqrt(r*r-(y-Y)**2)); lean = lambda r, y: 0 if y < Y else math.degrees(math.asin((y-Y)/r))
    horse = barrel("horse", R0+.012, LD, mode="sub")
    seat = grp("seat_body", [box("loaf", [0, .770, -.085], [.360, .150, .440], LL, round=.75), ball("cantle", [0, .800, -.292], [.410, .290, .100], LL, rotate=[-24, 0, 0], blend=.035),
                             ball("dish", [0, .990, -.090], [.372, .400, .440], LL, mode="sub", blend=.022), box("seat_line", [0, .74, .062], [.5, .4, .004], LD, mode="seam", blend=.0045), horse])
    roll = [(.206*cosd(a), .800+.150*sind(a)*cosd(24), -.297-.150*sind(a)*sind(24), .0185) for a in (-14, 8, 30, 52, 72, 90)]
    roll = [spl("cantle_roll", [roll[-1] if i == 5 else p for i, p in enumerate(roll)], LX, .004, mirror="x")]; roll[0]["points"][-1][0] = 0
    # fenders, tooled
    def tool(z, y, r, x, pet=6, c=LD):
        return grp("flower", [grp("ring", [cyl("o", [0, 0, 0], r, .016, c, axis="z"), cyl("i", [0, 0, 0], r-.0075, .1, c, axis="z", mode="sub")]), grp("petals", [ball("petal", [0, 0, 0], [r*.42, r*.62, .014], c, repeat=rad(pet, r*.50, "z"))]),
                             ], at=[x, y, z], rotate=[0, 90, 0], mode="sub")
    def scroll(z, y, r, hand, a0, x, turns=1.25, c=LD, lead=()):
        q = spiral(z, y, r, r*.22, turns, a0, hand, 9); return spl("scroll", [(x+.0045, b, a, .0105) for a, b in [*lead, *q]], c, .002, mode="sub")
    fz, fx = -.034, .291
    FO = lambda d: [(-.146+d, .275+d*.6), (-.110+d*.6, .222+d), (.042-d*.6, .222+d), (.078-d, .275+d*.6), (.050-d, .505), (-.118+d, .505)]
    ln = side12("line", [poly("p", FO(.017), 1, LD, soft=.012)]); ln.update(mode="seam", blend=.0042)
    X1 = .0115
    fender = grp("fender", [side12("plate", [poly("p", FO(0), .023, LX, soft=.02)]), ln, tool(fz, .322, .056, X1),
                            box("stirrup_leather", [0, .195, fz], [.030, .110, .062], LE, bevel=.2), box("keeper", [0, .213, fz], [.040, .020, .070], LX, bevel=.2)], at=[fx, 0, 0], mirror="x")
    # straps
    def strap(n, z, y0, y1, x, c, w=.042):
        return grp(n, [side12("strap", [poly("p", [(-w/2, y0+.03), (0, y0), (w/2, y0+.03), (w/2, y1), (-w/2, y1)], .019, c, soft=.003)]), cyl("hole", [0, 0, 0], .0062, .1, LD, axis="x", mode="sub") if 0 else grp("holes", [cyl("hole", [0, 0, 0], .0060, .1, LD, axis="x")], at=[0, y0+.085, 0], repeat=lin(1, 3, 1, 0, .034, 0), mode="sub")], at=[x, 0, z], mirror="x")
    straps = [strap("latigo", .122, .130, .500, .286, LL), strap("billet", -.215, .175, .530, .288, LL)]
    def strings(n, z, y, x, l, sp):
        return [spl(f"{n}{i}", [(x-.004, y, z, .0105), (x+.012, y-.035, z+s*.011, .0105), (x+.010, y-l*.45, z+s*(.011+sp*.5), .0105), (x+.013+.004*i, y-l*(1-.10*i), z+s*(.012+sp), .0105)], LX, 0, mirror="x") for i, s in enumerate((1, -1))]
    conch = [(-.285, .575, .306, .036), (.178, .575, .290, .034)]
    st = strings("rear_string", conch[0][0], conch[0][1], surf(.306, conch[0][1]), .345, .012)+strings("front_string", conch[1][0], conch[1][1], surf(.285, conch[1][1])+.002, .27, .010)
    tooled = []
    Lf = Field([barrel("b", .288, LE)])
    # pommel: rawhide over a wooden fork, tall neck, dinner-plate horn
    fork = [spl("fork", [(0, .795, .150, .072), (.085, .785, .152, .070), (.170, .725, .158, .062), (.232, .625, .164, .048), (.262, .525, .168, .030)], RH, 0, mirror="x"),
            spl("neck", [(0, .820, .165, .060), (0, .880, .188, .037), (0, .925, .204, .032), (0, .965, .216, .038)], RH, .025)]
    hc = grp("cap", [cyl("plate", [0, 0, 0], .080, .034, RH, round=.55), ball("crown", [0, .010, 0], [.142, .034, .142], RH, blend=.008), cyl("rim_line", [0, .3, 0], .062, .6, RD, mode="seam", blend=.0040)], at=[0, .982, .222], rotate=[-13, 0, 0], blend=.012)
    lace = [box("fork_line", [0, .7, .150], [1, 1, .0040], RD, mode="seam", blend=.0045), box("gullet", [0, .5, 0], [.0, .0, .0], RD) if 0 else None]
    raw = [grp("pommel", [*fork, hc, lace[0], barrel("horse", R0+.012, RD, mode="sub")]), grp("dally_wrap", [ball("turn", [0, 0, 0], [.098, .0235, .098], RD, repeat=lin(1, 3, 1, 0, .021, 0))], at=[0, .905, .197], rotate=[18, 0, 0])]
    # stirrups
    hz = fz; TR = lambda b, t, y0, y1: [(hz-b, y0), (hz+b, y0), (hz+t, y1), (hz-t, y1)]
    stir = grp("stirrup", [side12("outer", [poly("p", TR(.088, .046, 0, .190), .092, WO, soft=.022)]), {**side12("inner", [poly("p", TR(.064, .028, .030, .160), 1, WD, soft=.018)]), "mode": "sub"},
                           poly("taper", [(-.046, 0), (.046, 0), (.026, .19), (-.026, .19)], 1, WO, soft=.004, mode="intersect", at=[0, 0, 0]),
                           box("grooves", [0, .5, hz], [.034, 3, 1], WD, mode="seam", blend=.0042)], at=[fx, 0, 0], mirror="x")
    # metal: conchos, rigging rings, buckles
    me = []
    for i, (z, y, r, w) in enumerate(conch):
        me.append(grp(f"concho{i}", [cyl("disc", [0, 0, 0], w, .014, ME, axis="z", round=.3), box("scallop", [0, 0, 0], [.0085, .018, .05], MD, mode="sub", repeat=rad(10, w, "z")), cyl("line", [0, 0, 0], w*.62, 1, MD, axis="z", mode="seam", blend=.0032), ball("boss", [0, 0, .004], [w*.8, w*.8, .022], ME)],
                      at=R([surf(r, y)+.004, y, z]), rotate=euler(rot([0, 90, 0]) @ rot([-lean(r, y), 0, 0])), mirror="x"))
    me.append(grp("rigging_ring", [cyl("o", [0, 0, 0], .044, .021, ME, axis="x", round=.4), cyl("i", [0, 0, 0], .025, .1, MD, axis="x", mode="sub")], at=[.291, .500, .126], mirror="x"))
    for n, z, y, x in (("latigo", .122, .355, .294), ("billet", -.215, .400, .292)):
        me.append(grp(f"buckle_{n}", [box("o", [0, 0, 0], [.021, .056, .066], ME, bevel=.3), box("i", [0, 0, 0], [.1, .030, .042], MD, mode="sub"), box("tongue", [.004, -.006, 0], [.012, .046, .0095], ME)], at=[x, y, z], mirror="x"))
    me.append(grp("stirrup_bolt", [cyl("bolt", [fx, .176, hz], .0105, .100, ME, axis="z", round=.3)], mirror="x"))
    sh = lambda l: [grp("s", l, at=[0, 0, .06])]
    return ("Mass: an upright barrel stands for the horse's back; lining, skirt and seat jockey are shells round it, each a little larger, cut to their outlines. Seat: a loaf blended with a leaning cantle, dished by one large ball. Cut: the horse's back from every layer, tooled flowers and scrolls, edge lines as seams. "
            "Added: rawhide fork with a dinner-plate horn, fenders, straps, saddle strings, silver conchos, rigging rings, bent-wood stirrups. Mirror x.",
            tags("saddle", ["horse saddle", "vaquero saddle", "western saddle", "cowboy saddle", "charro saddle", "riding saddle"], "ground",
                 {"Leather": {"material": "leather", "hollow": True}, "Rawhide": {"material": "rawhide", "hollow": True}, "Wool": {"material": "wool", "hollow": True}, "Wood": {"material": "wood"}, "Metal": {"material": "silver", "finish": ["polished"], "hollow": True}}, setting=["farm"]),
            [L("Leather", sh([skirt, *tooled, jock, seat, *roll, fender, *straps, *st]), .48), L("Rawhide", sh(raw), .5), L("Wool", sh([flc]), .95), L("Wood", sh([stir]), .6), L("Metal", sh(me), .3, 1)])


# ---------------------------------------------------------------- lion door knocker
def knocker_lion():
    C, G, H, HB, GR = "#6b665f", "#25231f", "#5d5852", "#45413b", "#45413b"
    m = MX
    mass = [ball("cranium", [0, .435, .070], [.226, .250, .190], C), ball("forehead", [0, .462, .110], [.150, .110, .120], C, blend=.03), ball("cheek", [.062, .355, .100], [.110, .140, .140], C, blend=.025, **m),
            ball("muzzle", [0, .332, .150], [.136, .092, .120], C, blend=.024),
            spl("bridge", [(0, .462, .142, .024), (0, .420, .172, .025), (0, .385, .196, .025), (0, .366, .208, .023)], C, .020),
            ball("pad", [.0310, .327, .188], [.076, .066, .076], C, blend=.012, **m),
            ball("jaw", [0, .247, .120], [.108, .060, .120], C, blend=.018), ball("chin", [0, .246, .165], [.068, .056, .060], C, blend=.014),
            spl("cheekbone", [(.050, .372, .150, .018), (.082, .388, .128, .024), (.108, .402, .085, .026)], C, .022, **m),
            spl("brow", [(.014, .4340, .166, .0170), (.040, .4500, .160, .0210), (.070, .4680, .134, .0195), (.096, .4660, .098, .0150)], C, .012, **m)]
    F = Field(mass); fr = view([0, 0, 0]); sv = view([0, 0, 0], 90)
    nose = [grp("nose", [ball("top", [0, .3745, .2150], [.066, .028, .034], C), ball("tip", [0, .3560, .2190], [.036, .034, .028], C, blend=.012), ball("wing", [.0215, .3650, .2110], [.028, .028, .032], C, blend=.008, **m),
                         ball("nostril", [.0165, .3570, .2290], [.017, .012, .022], G, mode="sub", blend=.003, rotate=[0, 0, 28], **m)])]
    F2 = Field(mass+[{**x, "blend": .004} for x in nose[0]["children"][:3]])
    mouth = grp("mouth", [ball("throat", [0, .2800, .135], [.128, .052, .130], G), box("gape", [0, .2790, .200], [.104, .040, .140], G, round=.8, blend=.01), ball("corner", [.056, .2730, .150], [.034, .030, .080], G, blend=.008, **m)], mode="sub", blend=.006)
    E0 = [.0485, .4180]; ve = view([.0485, .4180, .150], 22, 4); ec, en = F.hit(*ve(0, 0)); ang = frame(en, [-.16, 1, 0])
    eye = [ball("socket", R(ec+en*.004), [.062, .040, .034], G, mode="sub", blend=.006, rotate=ang, **m), ball("eyeball", R(ec-en*.0130), .0410, "#8d877c", **m), ball("pupil", R(ec+en*.0068), [.0150, .0150, .0130], G, mode="sub", rotate=ang, **m),
           drape(F, "lid_up", ve, [(-.034, -.016), (-.019, .0040), (.002, .0150), (.021, .0160), (.036, .0070)], [.0100, .0100, .0105, .0100, .0100], C, rise=.0085, blend=.003),
           drape(F, "lid_low", ve, [(-.034, -.016), (-.014, -.0180), (.006, -.0165), (.023, -.0075), (.036, .0070)], [.0100, .0100, .0100, .0100, .0100], C, rise=.0050, blend=.003)]
    gr = lambda n, v, pts, sink=.0042, r=.0125, **k: drape(F2, n, v, pts, r, "#3a3732", sink=sink, blend=.004, **k)
    def nick(n, x, y, size, turn, c=GR, sink=.001, **k):          # a small oval cut on the surface, long axis turned
        q, nn = F2.hit(*view([x, y, .15], math.degrees(math.atan2(x, .10)))(0, 0)); return ball(n, R(q+nn*sink), size, c, mode="sub", blend=.002, rotate=euler(rot(frame(nn, [0, 1, 0])) @ rot([0, 0, turn])), **({} if x == 0 else m))
    cuts = [box("philtrum", [0, .324, .226], [.0060, .046, .030], GR, mode="sub", blend=.004), nick("frown", .0130, .4600, [.0085, .046, .012], -10), nick("frown2", .0270, .4800, [.0070, .036, .010], -24),
            nick("bridge_fold", .0290, .3930, [.0080, .034, .010], 24), nick("cheek_fold", .0740, .3420, [.0100, .066, .013], 14), nick("cheek_fold2", .0900, .3500, [.0080, .050, .010], 14)]
    for i, (x, y) in enumerate([(.026, .336), (.042, .336), (.058, .333), (.030, .322), (.046, .321), (.060, .318)]): cuts.append(nick(f"whisker_pit{i}", x, y, [.0090, .0090, .0110], 0, G))
    lip = [drape(Field(mass), "lip_low", fr, [(0, .2570), (.022, .2580), (.044, .2640)], .0100, C, rise=.0060, taper=False, blend=.004)]
    fang = lambda n, a, b, r: spl(n, [(*a, r), (*(np.array(a)*.45+np.array(b)*.55), r*.82), (*b, .010)], "#a39d90", 0, **m)
    teeth = [grp("fang_up", [S("sphere", "tooth", [.0330, .2850, .1980], [.0200, .0520, .0200], "#a8a294", rotate=[8, 0, 0])], mirror="x"), grp("fang_low", [ball("tooth", [.0225, .2710, .1800], [.0160, .0400, .0160], "#a8a294")], mirror="x"),
             ball("incisor", [.0095, .2960, .2010], [.0150, .0220, .0140], "#a8a294", **m)]
    ear = grp("ear", [ball("shell", [0, 0, 0], [.092, .104, .050], C), ball("bowl", [0, -.004, .026], [.060, .072, .044], G, mode="sub", blend=.005)], at=[.128, .532, .112], rotate=[-6, 22, -38], mirror="x", blend=.010)
    # the mane: a domed mass under two ranks of long flowing locks, each with a finer lock lying along it
    locks = [ball("mane_mass", [0, .412, .030], [.366, .376, .150], HB)]; ctr = np.array([0, .408])
    def rank(nm, angs, r0, r1, z, rr, col, sw, twin):
        for i, a in enumerate(angs):
            j = (1, .94, 1.04)[i % 3]
            def lock(n, da, dz, f, c):
                k = []
                for t, d in ((0, .55), (.28, .70), (.56, .10), (.82, -.62), (1, -.35)):
                    e = a+da+sw*d; q = (r0[0]+(r1[0]*j-r0[0])*t, r0[1]+(r1[1]*j-r0[1])*t); k.append((max(0, q[0]*cosd(e)), ctr[1]+q[1]*sind(e), float(np.interp(t, [0, .28, .56, .82, 1], z))+dz, max(.0100, float(np.interp(t, [0, .28, .56, .82, 1], rr))*f)))
                return spl(n, k, c, .002, **m)
            locks.append(lock(f"{nm}{i}", 0, 0, 1, col)); q = locks[-1]["points"]; q1, q0 = np.array(q[-1][:3]), np.array(q[-2][:3])
            d = q1-q0; d /= np.linalg.norm(d); d = d+.95*np.array([sind(a), -cosd(a), 0]); d /= np.linalg.norm(d); ez_ = np.array([0, 0, 1.])-d*d[2]; ez_ /= np.linalg.norm(ez_)      # a pointed tip in place of the last stretch
            q[-1] = R([*(q0+d*.020), q[-2][3]*.85]); locks.append(ball(f"{nm}_tip{i}", R(q0+d*.024), [q[-2][3]*2.1, .084, q[-2][3]*1.7], col, blend=.006, rotate=euler(np.column_stack([np.cross(d, ez_), d, ez_])), **m))
            if twin: locks.append(lock(f"{nm}_twin{i}", twin, .008, .62, C))
    rank("back_lock", np.linspace(84, -80, 13), (.120, .130), (.208, .210), (.066, .070, .058, .040, .026), (.020, .025, .023, .017, .0100), H, 13, 5.0)
    rank("front_lock", np.linspace(88, -58, 11), (.082, .100), (.160, .170), (.100, .114, .108, .090, .070), (.014, .021, .021, .016, .0100), H, 15, 6.0)
    beard = [spl("beard_mid", [(0, .236, .150, .020), (0, .205, .146, .019), (0, .178, .128, .0110)], H, .006), spl("beard", [(.030, .240, .138, .018), (.036, .212, .134, .018), (.030, .184, .114, .0105)], H, .006, **m), spl("beard2", [(.058, .254, .112, .018), (.068, .226, .108, .017), (.060, .196, .092, .0105)], H, .006, **m)]
    plate = [S("cylinder", "back_plate", [0, .412, .013], [.330, .026, .345], HB, axis="z", round=.2)]
    wall = box("wall", [0, .4, -.5], [2, 2, 1], HB, mode="sub")
    hd = grp("head", [*mass, mouth, *cuts])
    # ring
    ry, RR, zr = .1575, .1260, .1580
    n = 20; pts = [(RR*sind(a), ry+RR*cosd(a), zr, .0165+.0030*(1-cosd(a))/2) for a in np.linspace(0, 180, n)]; pts[0] = (0, *pts[0][1:]); pts[-1] = (0, *pts[-1][1:])
    B, BL, BD = "#77716a", "#8b857c", "#2b2824"
    rg = [spl("ring", pts, B, 0, **m), grp("knob", [ball("ball", [0, 0, 0], .062, B), cyl("collar", [.030, 0, 0], .0245, .011, BL, axis="x", round=.4, mirror="x"), cyl("waist", [0, 0, 0], .1, .0125, BD, axis="x", mode="seam", blend=.0032), ball("boss", [0, 0, .026], [.026, .026, .022], BL)], at=[0, ry-RR+.0005, zr])]
    for i, a in enumerate((62, 122)): rg.append(grp(f"band{i}", [cyl("band", [0, 0, 0], .0235, .012, BL, axis="x", round=.5)], at=R([RR*sind(a), ry+RR*cosd(a), zr]), rotate=[0, 0, -a], mirror="x"))
    return ("Mass: skull, cheeks, whisker pads, nose bridge, brows and chin blended as one casting. Cut: mouth, nostrils, eye hollows, ear bowls, frown and whisker lines draped on the surface, a split line down every lock. "
            "Repeats: three ranks of S-shaped locks round the face, one side mirrored. Added: lids, eyeballs, fangs, nose, back plate; the ring hangs through the mouth and has a striking knob. Mirror x, back flat to the door.",
            tags("door_knocker", ["knocker", "lion head knocker", "lion head", "door ring", "door handle", "lion"], "wall", {"Metal": {"material": "bronze", "hollow": True}, "Metal_ring": {"material": "bronze"}},
                 depicts="lion", scale=2, parts={"ring": {"layers": ["Metal_ring"], "joint": "hinge", "pivot": R([0, ry+RR, zr]), "axis": [1, 0, 0]}}),
            [L("Metal", [*plate, *locks, *beard, hd, *lip, *eye, *nose, ear, *teeth, wall], .38, 1), L("Metal_ring", rg, .32, 1)])


# ---------------------------------------------------------------- gable with dragon finial
def gable_dragon():
    W, WL, WD, G, T1, T2, IV, RD = "#8a5836", "#b57d49", "#6e4429", "#40281a", "#7d6a54", "#675542", "#d9c69a", "#8a3b28"
    H, D, Z1 = 1.90, 1.60, -1.45; A = math.degrees(math.atan2(H, D)); sl = math.hypot(H, D); u, v_ = (cosd(A), -sind(A)), (sind(A), cosd(A))
    slope = lambda n, kids, **k: grp(n, [grp("turn", kids, at=[0, H, 0], rotate=[0, 0, -A]), box("half", [2, 1.5, 0], [4, 3, 6], W, mode="intersect")], mirror="x", **k)
    # roof covering: rows of round-ended shingles, one repeated shape a row
    m = 11; p = (sl+.02)/m; tiles = []
    for i in range(m):
        s = p*(i+.5)+.03; nz = 8 if i % 2 else 7
        tiles.append(grp(f"row{i}", [S("cylinder", "shingles", [0, 0, 0], [p*2.3, .062, .186], T1 if i % 2 else T2, repeat=lin(1, 1, nz, 0, 0, .200))], at=[s-.02, .058, (Z1-.02)/2], rotate=[0, 0, 6.5]))
    roof = slope("shingles", [box("under", [sl/2, .020, (Z1-.02)/2], [sl, .050, -Z1-.02], T2)]+tiles[::-1]+[box("ends", [sl/2, 0, (Z1-.02)/2], [sl*1.2, 1, -Z1-.02], T2, mode="intersect")])
    # frame under it
    frame_ = slope("under_roof", [box("boards", [sl/2, -.035, (Z1+.02)/2], [sl, .060, -Z1], WD), box("rafters", [sl/2, -.115, 0], [sl, .11, .11], W) if 0 else grp("rafters", [box("rafter", [sl/2, -.115, 0], [sl, .120, .110], W)], at=[0, 0, -.93], repeat=lin(1, 1, 2, 0, 0, .90)),
                                  box("purlin", [1.18, -.16, (Z1+.04)/2], [.14, .15, -Z1-.04], WL), box("wall_plate", [2.28, -.16, (Z1+.04)/2], [.15, .15, -Z1-.04], WL)])
    wall = grp("wall", [poly("planks", [(-1.56, 0), (1.56, 0), (0, 1.853)], .07, WD, soft=.001, at=[0, 0, -.20]), box("joints", [0, 1, -.20], [.006, 4, 1], G, mode="seam", blend=.013, repeat=lin(13, 1, 1, .215))])
    beam = [box("tie_beam", [0, .115, -.13], [2.70, .17, .14], W, bevel=.12), box("beam_line", [0, .115, -.13], [4, .085, 1], G, mode="seam", blend=.010)]
    beam = [grp("tie", [*beam, slope("clip", [box("inside", [1.2, -1.55, 0], [6, 3.0, 3], W)], mode="intersect")])]
    vent = [grp("vent", [ring_z("ring", 0, 0, .150, .098, .10, W), cyl("dark", [0, 0, -.02], .11, .05, G, axis="z"), box("bar", [0, 0, .012], [.040, .24, .05], WL, repeat=lin(3, 1, 1, .075))], at=[0, .74, -.15])]
    # bargeboards
    barge = slope("bargeboard", [box("board", [sl/2, -.100, .050], [sl*1.3, .420, .120], W), box("field", [1.29, -.085, .110], [1.83, .230, .050], G, mode="sub", bevel=.15),
                                 grp("scallops", [cyl("scallop", [0, 0, 0], .118, 1, W, axis="z")], at=[1.29, -.365, 0], repeat=lin(9, 1, 1, .232), mode="sub"),
                                 box("edge_line", [sl/2, .066, .11], [9, .004, .08], G, mode="seam", blend=.010)])
    cap = slope("verge_cap", [box("cap", [sl/2, .135, .020], [sl*1.3, .075, .230], WL, bevel=.2)])
    put = lambda a, b, h: (a*u[0]+(b-.085)*v_[0], H+a*u[1]+(b-.085)*v_[1], .092+h)
    knots = braid("bargeknot", put, .415, 2.165, .068, .0245, 8, WL, rings=True, mirror="x")
    # king post, neck
    post = grp("king_post", [box("post", [0, 1.66, .100], [.230, .86, .200], W), box("tipl", [0, 1.15, .1], [.36, .36, 1], W, rotate=[0, 0, 45], mode="add") if 0 else None, box("sunk", [0, 1.70, .200], [.150, .58, .050], G, mode="sub"),
                             ] )
    post["children"] = [x for x in post["children"] if x]+[ball("drop", [0, 1.20, .100], [.200, .200, .180], W, blend=.02), cyl("drop_line", [0, 1.262, .1], .4, .012, G, mode="seam", blend=.010)]
    pk = braid("postknot", lambda a, b, h: (b, a, .186+h), 1.445, 1.955, .043, .0215, 4, WL)
    NP = [(1.98, .085, .170), (2.18, .070, .185), (2.42, .020, .180), (2.66, .010, .170), (2.86, .085, .165), (3.00, .200, .160)]
    neck = [spl("neck", [(0, *q) for q in NP], W, .02), cyl("collar", [0, 2.055, .080], .215, .075, WL, round=.4), cyl("collar_low", [0, 1.990, .080], .195, .050, W, round=.3)]
    mane = []
    from he03 import Path
    NPp = Path(NP)
    for i, d in enumerate(np.linspace(.20, NPp.len-.02, 7)):
        q = NPp.at(d); nn = NPp.nrm(d); tt = np.array([nn[1], -nn[0]]); s_ = 1 if nn[1] < 0 else -1; nn = nn*s_; tt = tt if tt[0] > 0 else -tt; l = .185+.022*i*(1 if i < 5 else .85)
        f = lambda a, b: q[:2]+nn*(q[2]+a)+tt*b
        mane.append(spl(f"mane{i}", [(0, *f(-.07, -.10), .070), (0, *f(l*.45, -.02), .052), (0, *f(l*.82, .085), .033), (0, *f(l*.86, .185), .014)], [W, WL][i % 2], .012))
    # head
    hd = [ball("skull", [0, 3.030, .270], [.370, .370, .480], W), ball("jaw_muscle", [.085, 2.890, .270], [.250, .330, .330], W, mirror="x", blend=.04),
          spl("snout", [(0, 3.070, .380, .145), (0, 3.080, .620, .110), (0, 3.105, .840, .092), (0, 3.155, .990, .090)], W, .05),
          spl("upper_lip", [(.105, 2.985, .420, .068), (.100, 3.005, .620, .055), (.080, 3.040, .840, .050), (0, 3.085, 1.000, .055)], W, .03, mirror="x"),
          spl("jawbone", [(.130, 2.840, .280, .105), (.105, 2.720, .460, .066), (.078, 2.655, .660, .052), (0, 2.650, .830, .058)], W, .03, mirror="x"), ball("jaw_floor", [0, 2.720, .500], [.190, .100, .520], W, blend=.03, rotate=[12, 0, 0])]
    F = Field(hd); sv = view([0, 0, 0], 90); sd = lambda *q: [(-z, y) for z, y in q]
    maw = side12("maw", [poly("gape", [(.420, 2.850), (.900, 2.700), (1.4, 2.62), (1.4, 3.13), (.90, 2.995), (.420, 2.905)], 2, G, soft=.03)]); maw.update(mode="sub", blend=.012)
    ve = view([.15, 3.095, .420], 64, 6); ec, en = F.hit(*ve(0, 0)); ang = frame(en, [0, 1, .12])
    eyes = [ball("socket", R(ec+en*.012), [.215, .160, .110], G, mode="sub", blend=.015, mirror="x", rotate=ang), ball("eyeball", R(ec-en*.040), .160, IV, mirror="x"), ball("pupil", R(ec+en*.040), [.056, .056, .05], G, mode="sub", mirror="x", rotate=ang),
            drape(F, "lid_up", ve, [(-.135, -.035), (-.075, .050), (0, .085), (.075, .058), (.135, -.010)], [.016, .024, .027, .024, .016], W, rise=.028, blend=.006), drape(F, "lid_low", ve, [(-.135, -.035), (-.065, -.075), (.02, -.080), (.085, -.052), (.135, -.010)], [.016, .019, .020, .019, .016], W, rise=.020, blend=.006)]
    cuts = [drape(F, f"snout_fold{i}", sv, sd((z, 3.045), (z+.022, 3.100), (z-.012, 3.150), (z-.07, 3.170)), .017, G, sink=.016, blend=.006) for i, z in enumerate((.830, .745, .660))]
    nose = [curl("nostril_curl", [.070, 3.170, 1.000], [0, 90, 0], .088, .080, W, G, turns=1.3, w=.019, start=250, mirror="x", blend=.02),
            spl("snout_lappet", [(0, 3.200, 1.010, .070), (0, 3.300, 1.030, .050), (0, 3.375, .975, .040), (0, 3.365, .900, .034), (0, 3.320, .895, .024)], WL, .02)]
    p_, nn = F.hit(*sv(-.235, 2.880)); jc = [curl("jaw_curl", p_-nn*.010, frame(nn, [0, 1, 0]), .125, .085, W, G, turns=1.6, w=.020, start=20, mirror="x", blend=.012)]
    horn_ = [spl("brow", [(.070, 3.165, .610, .034), (.135, 3.205, .480, .050), (.185, 3.215, .330, .056), (.200, 3.215, .150, .052), (.215, 3.255, -.020, .042), (.220, 3.350, -.130, .028), (.215, 3.440, -.130, .014)], WL, .018, mirror="x"),
             grp("ear", [spl("leaf", [(0, 0, .06, .060), (.025, .030, -.08, .072), (.045, .070, -.23, .046), (.050, .115, -.35, .014)], W), spl("bowl", [(.062, .012, .010, .026), (.088, .045, -.09, .036), (.085, .085, -.22, .022), (.075, .110, -.30, .012)], G, .008, mode="sub")], at=[.165, 3.030, .110], mirror="x", blend=.02)]
    teeth = []
    for i, (z, y, x) in enumerate(((.520, 2.945, .112), (.615, 2.962, .110), (.710, 2.982, .103))):
        teeth.append(spl(f"tooth_up{i}", [(x, y+.02, z, .036), (x-.002, y-.045, z+.010, .026), (x-.004, y-.095, z+.012, .010)], IV, 0, mirror="x"))
        teeth.append(spl(f"tooth_low{i}", [(x-.012-.006*i, 2.745-.036*i, z-.015, .034), (x-.012-.006*i, 2.800-.036*i, z-.004, .024), (x-.012-.006*i, 2.845-.036*i, z+.004, .010)], IV, 0, mirror="x"))
    teeth += [spl("fang_up", [(.066, 3.060, .915, .042), (.070, 2.965, .940, .033), (.068, 2.870, .925, .011)], IV, 0, mirror="x"), spl("fang_low", [(.052, 2.665, .790, .038), (.056, 2.760, .815, .029), (.054, 2.845, .805, .011)], IV, 0, mirror="x")]
    tongue = [spl("tongue", [(0, 2.830, .380, .060), (0, 2.800, .620, .048), (0, 2.815, .850, .042), (0, 2.855, 1.020, .036)], RD), spl("tongue_fork", [(0, 2.855, 1.010, .034), (.035, 2.880, 1.110, .026), (.080, 2.880, 1.190, .013)], RD, .01, mirror="x")]
    beard = [spl(f"barb{i}", [(x, y, z, .045), (x, y-.085, z-.020, .036), (x, y-.150, z-.085, .013)], WL, .012, **({} if x == 0 else MX)) for i, (x, y, z) in enumerate(((0, 2.640, .760), (.080, 2.680, .560)))]
    NF = Field(neck[:1])
    lines = [drape(NF, f"neck_line{i}", sv, sd(*q), .020, G, sink=.018, blend=.006) for i, q in enumerate([[(.175, 2.16), (.125, 2.40), (.110, 2.60), (.165, 2.74)], [(.090, 2.14), (.035, 2.40), (.025, 2.62), (.090, 2.78)], [(.005, 2.16), (-.055, 2.40), (-.060, 2.62), (.000, 2.80)]])]
    # ridge with a crest of volutes
    ridge = [box("ridge_board", [0, H+.135, (Z1+.0)/2], [.200, .170, -Z1], W, bevel=.15), box("ridge_line", [0, H+.150, Z1/2], [1, .006, 9], G, mode="seam", blend=.010),
             grp("crest", [cyl("disc", [0, 0, 0], .122, .105, WL, axis="x", round=.2), spl("spiral", [(.052, b, a, .0205-.0045*i/16) for i, (a, b) in enumerate(spiral(0, 0, .108, .026, 1.75, -90, 1, 9))], G, .004, mode="sub", mirror="x"), ball("eye", [.050, 0, 0], [.03, .045, .045], WL, mirror="x")],
                 at=[0, H+.300, -.835], repeat=lin(1, 1, 5, 0, 0, .240))]
    ground = box("ground", [0, -1, 0], [9, 2, 9], W, mode="sub")
    dragon = [*neck, *lines, *mane, grp("Head", [*hd, maw, *cuts], blend=.04), *eyes, *nose, *jc, *horn_, *beard, *teeth, *tongue]
    c0 = .25
    return ("Mass: two roof slopes at the kit's pitch over a plank gable; two bargeboards; a king post that grows into the neck of a dragon. Cut: sunk fields, scalloped lower edges, plank joints as seams, the open maw, spirals. "
            "Repeats: each row of round-ended shingles is one shape; crest volutes, scallops, rafters. Added: ring-chain interlace woven over and under, mane, horns, teeth, forked tongue. Mirror x. The back end is square, to butt against more roof.",
            tags("gable", ["dragon gable", "viking roof", "longhouse roof", "stave church roof", "dragon finial", "gable end"], "roof", {"Wood": {"material": "oak", "finish": ["carved"]}, "Tile": {"material": "lumber", "condition": ["weathered"]}}, depicts="dragon", style=["dragon"], setting=["town", "palace"]),
            [L("Wood", [grp("gable", [frame_, wall, *beam, *vent, barge, cap, *ridge, post, ground], at=[0, 0, c0]), grp("carving", [*knots, *pk], at=[0, 0, c0]), grp("dragon", dragon, at=[0, 0, c0])], .7), L("Tile", [grp("roof", [roof, ground], at=[0, 0, c0])], .8)])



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
