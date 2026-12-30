"""EV2 b14: tools, toys and the chess set. Usage: python tools/designs/ev2_b14.py [type ...]"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L

CAND = "c02"
ALL = {}


def type_(name):
    def deco(f):
        ALL[name] = f
        return f
    return deco


def folder(t):
    return next((ROOT / "everyday/props").glob(f"*/{t}"))


def write(t, about, layers, **tag):
    d = folder(t)
    tg = json.load(open(d / "meta.json", encoding="utf-8"))["tags"]
    old = tg["layers"]
    tg["layers"] = {l["name"]: old[l["name"]] for l in layers}
    tg.update(tag)
    json.dump({"about": about, "tags": tg, "layers": layers}, open(d / "candidates" / f"{CAND}.json", "w"), indent=1)
    print(t, "written")


r5 = lambda x: round(x, 5)


def turned(n, prof, c, sx=1, sy=1, y=0, **k):
    """Lathe from (radius, height) pairs, scaled; heights are absolute."""
    return lathe(n, [0, y, 0], [[r5(r*sx), r5(h*sy)] for r, h in prof], c, **k)


# ------------------------------------------------------------------ chess set
WHITE, BLACK = ("#dcae66", "#b98a48"), ("#4a2a1b", "#2c180f")
FELT = "#2f5f41"


def foot(R, c):
    """The foot every piece shares: plinth rim, a groove, a full round swell and a bead. Ends at 1.00 R."""
    return [turned("plinth", [(.93, .05), (.985, .075), (1.0, .11), (1.0, .27), (.975, .31), (.91, .335)], c, R, R),
            turned("swell", [(.80, .31), (.855, .345), (.935, .39), (.975, .45), (.975, .50), (.94, .57), (.87, .635), (.78, .69), (.72, .735), (.70, .76)], c, R, R),
            turned("bead", [(.70, .74), (.775, .775), (.80, .82), (.80, .86), (.765, .905), (.69, .93)], c, R, R),
            turned("shoulder", [(.72, .91), (.68, .96), (.63, 1.02), (.55, 1.06)], c, R, R)]


def stem(R, c, top, r0=.64, rn=.34, y0=.98):
    """Waisted stem from the foot up to `top` (metres), narrowing from r0 R to rn R."""
    y0 *= R
    pts = []
    for i in range(12):
        t = i/11
        pts.append((R*(rn+(r0-rn)*(1-t)**2.3), y0+(top-y0)*t))
    return turned("stem", pts, c)


def collar(n, R, c, y, r, h):
    """A flat rounded disc with its edge at r R, its middle at height y."""
    r, h = r*R, h
    return turned(n, [(r*.80, -h/2), (r*.95, -h*.36), (r, -h*.12), (r, h*.12), (r*.95, h*.36), (r*.80, h/2)], c, y=y)


def felt(R):
    return L("Felt", [cyl("felt", [0, .0008, 0], r5(.92*R), .0016, FELT)], rough=.95)


def piece(t, R, body, about):
    for colour, (c, dk) in (("white", WHITE), ("black", BLACK)):
        write(f"chess_{t}_{colour}", f"Chess {t}, {colour}: {about}, on the foot all pieces of the set share, felt underneath.",
              [L("Wood", [grp(t, foot(R, c) + body(R, c, dk))], rough=.32), felt(R)])


@type_("pawn")
def pawn():
    def body(R, c, dk):
        H = .0515
        return [stem(R, c, .0292, rn=.36), collar("collar", R, c, .0298, .66, .0030), collar("neck", R, c, .0322, .43, .0022),
                ball("head", [0, r5(H-.0095), 0], .0180, c)]
    piece("pawn", .0153, body, "a waisted stem, a broad collar and a ball")


@type_("rook")
def rook():
    def body(R, c, dk):
        return [stem(R, c, .0420, r0=.66, rn=.50), collar("collar", R, c, .0425, .72, .0028),
                turned("drum", [(.50, .0430), (.56, .0445), (.73, .0478), (.75, .0490), (.75, .0594), (.72, .0600)], c, sx=R),
                cyl("hollow", [0, .0600, 0], r5(.53*R), .0100, dk, mode="sub"),
                grp("crenels", [box("gap", [0, .0600, r5(.66*R)], [.0042, .0096, .0090], dk)], mode="sub", repeat=rad(6, 0))]
    piece("rook", .0185, body, "a stout tower with a hollow top and six cut battlements")


@type_("bishop")
def bishop():
    def body(R, c, dk):
        return [stem(R, c, .0405, rn=.33), collar("collar", R, c, .0411, .70, .0030), collar("neck", R, c, .0437, .46, .0022), collar("neck2", R, c, .0461, .50, .0024),
                grp("mitre", [turned("egg", [(.34, .0465), (.46, .0490), (.56, .0525), (.595, .0565), (.565, .0605), (.48, .0645), (.37, .0680), (.25, .0708), (.14, .0728), (.07, .0736)], c, sx=R),
                              box("slit", [-.0060, .0626, 0], [.0024, .0170, .0300], dk, mode="sub", rotate=[0, 0, 38])]),
                cyl("pin", [0, .0738, 0], .0020, .0024, c), ball("finial", [0, .0760, 0], .0064, c)]
    piece("bishop", .0178, body, "a waisted stem, two collars, a pointed mitre with its slanting slot and a ball")


@type_("queen")
def queen():
    def body(R, c, dk):
        cup = [turned("cup", [(.40, .0568), (.42, .0610), (.47, .0660), (.55, .0710), (.65, .0750), (.73, .0778), (.75, .0790)], c, sx=R),
               cyl("well", [0, .0795, 0], r5(.60*R), .0090, dk, mode="sub", round=.25),
               grp("scallops", [cyl("scallop", [0, .0806, r5(.68*R)], .0035, .0090, c, axis="z")], mode="sub", repeat=rad(9, 0))]
        return [stem(R, c, .0502, rn=.31), collar("collar", R, c, .0509, .70, .0032), collar("neck", R, c, .0537, .46, .0022), collar("neck2", R, c, .0561, .51, .0026),
                grp("crown", cup), turned("dome", [(.45, .0735), (.45, .0765), (.40, .0788), (.29, .0808), (.14, .0822), (.04, .0825)], c, sx=R),
                cyl("pin", [0, .0830, 0], .0019, .0024, c), ball("orb", [0, .0856, 0], .0068, c)]
    piece("queen", .0195, body, "a tall waisted stem and a flaring crown of nine carved points round a dome and ball")


@type_("king")
def king():
    def body(R, c, dk):
        a = .0136
        cross = grp("cross", [box("plate", [0, 0, 0], [a, a, .0042], c),
                              grp("nicks", [cyl("nick", [.00680, .00680, 0], .0048, .0100, c, axis="z")], mode="sub", mirror="x"),
                              grp("nicks2", [cyl("nick", [.00680, -.00680, 0], .0048, .0100, c, axis="z")], mode="sub", mirror="x")], at=[0, .0946, 0])
        return [stem(R, c, .0560, rn=.32), collar("collar", R, c, .0568, .70, .0034), collar("neck", R, c, .0598, .46, .0024), collar("neck2", R, c, .0624, .52, .0028),
                turned("cup", [(.42, .0632), (.43, .0670), (.47, .0710), (.54, .0750), (.62, .0785), (.66, .0800), (.66, .0815), (.62, .0822)], c, sx=R),
                turned("cap", [(.55, .0815), (.53, .0832), (.42, .0850), (.25, .0862), (.12, .0868)], c, sx=R),
                cyl("pin", [0, .0875, 0], .0022, .0026, c), cross]
    piece("king", .0200, body, "a tall waisted stem, three collars, a flaring crown cap and the cross")


# the knight's head is drawn in units of 100 px of the reference picture: z forward, y up from its foot
PX = .068/568


def P(px, py):
    return [0, round((688-py)/100, 3), round((380-px)/100, 3)]


def horse(R, c, dk):
    def sp(n, pts, col=c, x=0, **k):
        out = []
        for px, py, r in pts:
            p = P(px, py)
            out.append([x, p[1], p[2], r])
        return {"name": n, "points": out, "curvature": 1, "spline_behavior": "smooth", "color": col, "blend": k.pop("blend", 0), **k}

    def teeth(pts, inner, outer, width):
        """One carved lock per step along the mane's crest (points in picture px, outer edge)."""
        kids = []
        for i, (px, py, nx, ny) in enumerate(pts):
            ang = math.degrees(math.atan2(-nx, -ny))
            mid = (inner+outer)/2
            L_ = math.hypot(nx, ny)
            p = P(px - nx/L_*mid*100, py - ny/L_*mid*100)
            kids.append(box(f"lock{i}", p, [width, round(outer-inner, 3), .165], c, round=.35, rotate=[round(ang, 1), 0, 0]))
        return kids

    def along(line, step):
        """Points every `step` px along a picture polyline, with their outward normal (to the back and up)."""
        out, rest = [], 0
        for (ax, ay), (bx, by) in zip(line, line[1:]):
            d = math.hypot(bx-ax, by-ay)
            while rest < d:
                t = rest/d
                out.append((ax+(bx-ax)*t, ay+(by-ay)*t, (by-ay)/d, -(bx-ax)/d))
                rest += step
            rest -= d
        return out

    crest = [(372, 128), (420, 132), (465, 158), (498, 200), (520, 260), (524, 330), (510, 400), (494, 445), (512, 496)]
    neck = grp("neck", [
        sp("column", [(372, 505, 1.14), (398, 420, .93), (410, 330, .80), (400, 240, .68)]),
        sp("chest", [(350, 505, .84), (330, 455, .76), (350, 385, .58), (385, 300, .45)], blend=.14),
        sp("back", [(425, 490, .72), (455, 390, .52), (470, 290, .42), (435, 190, .34)], blend=.10),
        box("flanks", [0, 3.0, 0], [1.80, 7.0, 7.0], c, round=.22, mode="intersect"),
        grp("hollows", [ball("hollow", [1.30, 2.15, .50], [.88, 1.70, .46], c, rotate=[24, 0, 0])], mode="sub", mirror="x", blend=.10),
    ])
    head = grp("head", [
        sp("skull", [(405, 215, .60), (355, 215, .62), (315, 240, .47), (262, 262, .34)]),
        ball("jowl", P(368, 262), [.98, 1.30, 1.22], c, blend=.12),
        sp("muzzle", [(300, 250, .40), (258, 258, .345)], blend=.08),
        sp("jaw", [(375, 290, .36), (322, 305, .20), (270, 318, .15)], blend=.05),
        grp("brows", [sp("brow", [(392, 188, .12), (355, 180, .14), (322, 204, .09)], x=.40, blend=.05)], mirror="x"),
        box("cheeks", [0, 4.3, 1.0], [1.20, 4.0, 5.0], c, round=.30, mode="intersect"),
        box("mouth", P(252, 292), [2.0, .10, .80], dk, mode="sub", rotate=[9, 0, 0]),
        grp("nostril", [ball("nostril", [.34] + P(250, 250)[1:], [.24, .24, .19], dk, rotate=[40, 0, 0])], mode="sub", mirror="x"),
        grp("socket", [ball("socket", [.64] + P(356, 208)[1:], [.30, .36, .50], dk)], mode="sub", mirror="x"),
        grp("eye", [ball("lid", [.485] + P(356, 208)[1:], [.17, .27, .38], c), ball("eye", [.555] + P(357, 209)[1:], [.11, .17, .22], dk)], mirror="x"),
        grp("cheek_line", [cyl("line", [.66, P(345, 320)[1], P(345, 320)[2]], .045, .90, dk, rotate=[118, 0, 0])], mode="sub", mirror="x"),
    ], blend=.05)
    ears = grp("ears", [sp("ear", [(438, 185, .23), (452, 158, .185), (474, 122, .035)], x=.31),
                        ball("ear_in", [.33] + P(447, 156)[1:], [.19, .42, .17], dk, mode="sub", rotate=[-38, 0, 0])], mirror="x")
    mane = grp("mane", [sp("ridge", [(p[0]-30, p[1]+24, .17) for p in crest[1:]][:], col=c), *teeth(along(crest, 24.5), .02, .46, .36),
                        sp("forelock", [(378, 156, .13), (402, 150, .19), (430, 168, .18)])])
    kids = [neck, head, ears, mane, box("floor", [0, P(0, 512)[1]-2, 0], [8, 4, 10], c, mode="sub")]
    return [turned("seat", [(.62, 1.02), (.73, 1.08), (.76, 1.16), (.75, 1.25), (.70, 1.30)], c, R, R),
            grp("horse", kids, at=[0, 0, 0], size=r5(PX*100))]


@type_("knight")
def knight():
    piece("knight", .0180, horse, "a carved horse's head with open mouth, flared nostrils, eyes, pricked ears and a notched mane")


@type_("chess_board")
def chess_board():
    FR, FR2, LIGHT, DARK, LINE = "#4d2814", "#6b3a1e", "#e6c28a", "#6e3b1f", "#d9ad66"
    frame = grp("frame", [
        box("foot", [0, .0035, 0], [.488, .007, .488], FR, round=.3),
        box("step", [0, .0095, 0], [.476, .006, .476], FR2),
        box("top", [0, .0170, 0], [.466, .010, .466], FR, round=.25),
        box("well", [0, .0220, 0], [.4232, .0080, .4232], FR, mode="sub"),
        box("mitres", [0, .0222, 0], [.0012, .003, .66], "#341a0c", mode="sub", rotate=[0, 45, 0]),
        box("mitres2", [0, .0222, 0], [.66, .003, .0012], "#341a0c", mode="sub", rotate=[0, 45, 0]),
    ])
    line = grp("line", [box("o", [0, .0188, 0], [.4236, .0068, .4236], LINE), box("i", [0, .019, 0], [.4166, .02, .4166], LINE, mode="sub")])

    def squares(n, sx, sz, c):
        return grp(n, [box("square", [0, 0, 0], [.0520, .0068, .0520], c)], at=[sx*.026, .0190, sz*.026], repeat=lin(4, 1, 4, .104, 0, .104))

    write("chess_board", "Empty chess board: a stepped and mitred frame, a pale inlaid line, 64 squares of 52 mm in two woods, a light one at each player's right.",
          [L("Frame", [frame], rough=.35), L("Inlay", [line, squares("light0", 1, 1, LIGHT), squares("light1", -1, -1, LIGHT)], rough=.35),
           L("Dark_wood", [squares("dark0", 1, -1, DARK), squares("dark1", -1, 1, DARK)], rough=.35)])


# ------------------------------------------------------------------ tools and toys
def rod(n, a, b, r, c, rnd=1, **k):
    return {"name": n, "brush": "cylinder", "from": [r5(x) for x in a], "to": [r5(x) for x in b], "radius": r, "color": c, "round": rnd, "blend": k.pop("blend", 0), **k}


def tube(n, pts, r, c, bend=.04, seg=3, **k):
    """A bent tube: straight runs with each corner rounded off in `seg` pieces."""
    path = [pts[0]]
    for a, b, d in zip(pts, pts[1:], pts[2:]):
        la, ld = math.dist(a, b), math.dist(b, d)
        t = min(bend, la/2, ld/2)
        p0 = [y+(x-y)*t/la for x, y in zip(a, b)]
        p1 = [y+(x-y)*t/ld for x, y in zip(d, b)]
        for i in range(seg+1):
            u = i/seg
            path.append([(1-u)**2*p0[j]+2*u*(1-u)*b[j]+u*u*p1[j] for j in range(3)])
    path.append(pts[-1])
    return grp(n, [rod(f"s{i}", a, b, r, c) for i, (a, b) in enumerate(zip(path, path[1:])) if math.dist(a, b) > 1e-4], **k)


def spl(n, pts, c, **k):
    return {"name": n, "points": [[r5(v) for v in p] for p in pts], "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": k.pop("blend", 0), **k}


@type_("sandbag")
def sandbag():
    J, JD, SEAM, CORD = "#bd9b68", "#a5834f", "#94764a", "#d9c08c"
    body = grp("sack", [
        box("body", [-.090, .082, 0], [.470, .170, .380], J, round=.75),
        ball("belly", [-.140, .085, .012], [.350, .188, .405], J, blend=.045),
        ball("shoulder", [.070, .083, 0], [.270, .160, .320], J, blend=.05),
        box("end_flap", [-.335, .055, 0], [.080, .060, .370], J, round=.35, blend=.050),
        grp("ears", [spl("ear", [(-.32, .055, .150, .040), (-.355, .042, .176, .022), (-.378, .034, .200, .009)], J, blend=.03)], mirror="z"),
        spl("throat", [(.140, .083, 0, .072), (.200, .082, 0, .042), (.245, .080, 0, .032)], J, blend=.05),
        spl("fold1", [(.050, .150, .050, .016), (.135, .132, .026, .014), (.215, .112, .008, .010)], J, blend=.022),
        spl("fold2", [(.040, .148, -.075, .015), (.130, .128, -.042, .013), (.215, .104, -.018, .010)], J, blend=.022),
        grp("side_seam", [box("line", [-.14, .075, 0], [.46, .006, .60], SEAM)], mode="seam", blend=.005),
        grp("end_seam", [box("line", [-.325, .10, 0], [.006, .20, .50], SEAM)], mode="seam", blend=.006),
        box("floor", [0, -.10, 0], [1.2, .20, .8], J, mode="sub"),
    ])
    mouth = grp("mouth", [
        lathe("flare", [0, 0, 0], [[.030, .232], [.033, .262], [.048, .300], [.070, .338], [.082, .358], [.078, .366]], J),
        cyl("open", [0, .365, 0], .058, .070, JD, mode="sub", round=.6),
        grp("pleats", [cyl("pleat", [0, .320, .080], .013, .140, JD, round=1)], mode="sub", repeat=rad(8, 0), blend=.010),
    ], at=[0, .082, 0], rotate=[0, 0, -90])
    cord = grp("tie", [
        grp("wraps", [grp("w", [cyl("o", [0, 0, 0], .042, .010, CORD, round=.7), cyl("i", [0, 0, 0], .029, .03, CORD, mode="sub")], at=[x, .081, 0], rotate=[0, 0, 90]) for x in (.238, .250)]),
        tube("bow_a", [(.245, .120, 0), (.215, .150, .040), (.228, .140, .085), (.252, .118, .045), (.245, .118, .004)], .0065, CORD, bend=.03),
        tube("bow_b", [(.245, .120, 0), (.280, .150, -.035), (.262, .140, -.080), (.244, .118, -.040), (.245, .118, -.004)], .0065, CORD, bend=.03),
        tube("tail_a", [(.245, .116, .016), (.262, .085, .058), (.280, .008, .085), (.335, .007, .120)], .0065, CORD),
        tube("tail_b", [(.245, .118, .008), (.305, .122, .048), (.320, .045, .072), (.296, .007, .148)], .0065, CORD),
        ball("knot", [.245, .124, .002], [.030, .024, .030], CORD),
    ])
    write("sandbag", "Full jute sandbag lying flat: slumped sack with side and end seams and pinched corners, the neck gathered into a flared, pleated mouth and tied with cord in a bow.",
          [L("Sand", [ball("sand", [-.09, .078, 0], [.40, .12, .30], "#d8bd84")], rough=.95),
           L("Jute", [body, mouth], rough=.95), L("Cord", [cord], rough=.9)])


@type_("screw")
def screw():
    C, DK = "#c3ccd5", "#4d565f"
    th = lambda n, s, y: grp(n, [lathe("turn", [0, 0, 0], [[.0046*s, -.0022*s], [.0090*s, -.0002], [.0090*s, .0004], [.0046*s, .0018*s]], C, rotate=[0, 0, 7])], at=[0, y, 0])
    steel = grp("screw", [
        lathe("tip", [0, 0, 0], [[.0002, 0], [.0027, .0060], [.0052, .0130]], C),
        cyl("core", [0, .0290, 0], .0053, .0340, C),
        th("thread_tip", .56, .0085), th("thread_low", .80, .0138),
        grp("threads", [th("thread", 1, 0)], at=[0, .0269, 0]),
        lathe("neck", [0, 0, 0], [[.0058, .0430], [.0060, .0465], [.0122, .0558], [.0124, .0580], [.0118, .0595], [.0108, .0600]], C),
        box("slot_a", [0, .0600, 0], [.0164, .0076, .0028], DK, mode="sub"),
        box("slot_b", [0, .0600, 0], [.0028, .0076, .0164], DK, mode="sub"),
        box("socket", [0, .0600, 0], [.0050, .0080, .0050], DK, mode="sub", rotate=[0, 45, 0]),
    ])
    steel["children"][4]["repeat"] = lin(1, 4, 1, 0, .0053, 0)
    write("screw", "Steel wood screw standing on its sharp tip: slanting thread turns, a smooth neck and a countersunk head with a cross slot; real size, 6 cm.",
          [L("Steel", [grp("life", [steel], size=.93)], rough=.3, metal=.6)])


@type_("shovel")
def shovel():
    from redo10 import poly
    ST, STL, STD, WD, BK = "#8b949c", "#c6cdd3", "#575e65", "#bd8a4e", "#25282c"
    outline = [(0, 0), (.050, .020), (.088, .060), (.108, .115), (.113, .180), (.110, .285), (-.110, .285), (-.113, .180), (-.108, .115), (-.088, .060), (-.050, .020)]
    edge = [(0, 0), (.050, .020), (.088, .060), (.103, .100), (.066, .068), (0, .032), (-.066, .068), (-.103, .100), (-.088, .060), (-.050, .020)]
    dish = lambda: [cyl("dish_o", [0, .15, .150], .160, .7, ST, mode="intersect"), cyl("dish_i", [0, .15, .150], .151, .8, ST, mode="sub")]
    blade = grp("blade", [poly("outline", outline, -.04, .06, ST), *dish()])
    bright = grp("bright", [poly("edge_l", [(0, 0), (.050, .020), (.088, .060), (.106, .108), (.062, .066), (0, .030)], -.04, .06, STL),
                            poly("edge_r", [(0, 0), (0, .030), (-.062, .066), (-.106, .108), (-.088, .060), (-.050, .020)], -.04, .06, STL),
                            cyl("o", [0, .15, .150], .1612, .7, STL, mode="intersect"), cyl("i", [0, .15, .150], .1498, .8, STL, mode="sub")])
    treads = grp("treads", [box("tread", [.070, .287, .012], [.078, .012, .026], STD, round=.3, rotate=[0, -24, 0])], mirror="x")
    socket = grp("socket", [
        spl("rib", [(0, .100, -.008, .010), (0, .200, -.012, .016), (0, .290, -.012, .022)], ST),
        rod("sleeve", (0, .270, -.011), (0, .400, -.004), .022, STD, rnd=.1),
        rod("collar", (0, .390, -.0045), (0, .520, 0), .0215, STD, rnd=.1),
        grp("rivets", [cyl("rivet", [0, y, .0185], .0065, .010, STL, axis="z", round=.5) for y in (.405, .475)]),
    ])
    wood = grp("shaft", [rod("shaft", (0, .50, 0), (0, .935, 0), .0180, WD, rnd=.15),
                         rod("grip_bar", (-.055, 1.072, 0), (.055, 1.072, 0), .0190, WD, rnd=.3)])
    grip = grp("grip", [
        rod("ferrule", (0, .880, 0), (0, .945, 0), .0225, BK, rnd=.15),
        tube("arm", [(.004, .925, 0), (.050, 1.000, 0), (.062, 1.068, 0), (.048, 1.072, 0)], .0130, BK, bend=.03, mirror="x"),
        cyl("cap", [.064, 1.072, 0], .0185, .014, BK, axis="x", round=.3, mirror="x"),
        cyl("pin", [0, .912, .022], .0070, .008, STL, axis="z", round=.4),
    ])
    write("shovel", "Round-point digging shovel standing on its point: a dished steel blade with a ground edge and folded foot treads, a riveted socket, an ash shaft and a D grip.",
          [L("Steel", [blade, bright, treads, socket], rough=.38, metal=.7), L("Wood", [wood], rough=.55), L("Plastic", [grip], rough=.4)])


@type_("tamping_rammer")
def tamping_rammer():
    Y, YD, AL, ALD, ST, DK, RB, WD, BK = "#f0b416", "#b98508", "#aab0b5", "#7d848a", "#666d74", "#363a40", "#202226", "#8d6236", "#2b2e33"
    wood = box("packer", [0, .022, .020], [.270, .044, .360], WD, round=.15)
    shoe = grp("shoe", [box("plate", [0, .056, .020], [.280, .026, .340], ST, round=.2),
                        grp("toe", [box("lip", [0, .062, .192], [.280, .022, .070], ST, rotate=[-22, 0, 0])]),
                        grp("flange", [box("f", [0, .078, 0], [.190, .026, .180], ST, round=.2)]),
                        grp("bolts", [cyl("bolt", [.075, .093, .068], .014, .020, AL, round=.2)], mirror="xz")])
    leg = grp("leg", [lathe("foot", [0, 0, 0], [[.082, .086], [.072, .110], [.058, .160], [.064, .175], [.064, .195]], AL),
                      lathe("top", [0, 0, 0], [[.066, .425], [.084, .440], [.084, .468], [.070, .480]], AL)])
    bellows = grp("bellows", [cyl("core", [0, .310, 0], .058, .245, RB),
                              grp("folds", [lathe("fold", [0, 0, 0], [[.060, -.022], [.090, -.007], [.092, .006], [.060, .022]], RB)], at=[0, .310, 0], repeat=lin(1, 5, 1, 0, .046, 0))])
    case = grp("case", [box("gear_case", [0, .555, .022], [.215, .180, .190], AL, round=.3),
                        cyl("cover", [0, .552, .116], .073, .022, ALD, axis="z", round=.15),
                        cyl("hub", [0, .552, .128], .026, .014, AL, axis="z", round=.2),
                        grp("screws", [cyl("screw", [0, 0, 0], .0085, .012, DK, axis="z")], at=[0, .552, .128], repeat=rad(6, .056, "z"))])
    engine = [box("crankcase", [0, .690, -.005], [.200, .100, .185], DK, round=.25),
              grp("barrel", [box("core", [0, .770, -.030], [.130, .085, .130], DK),
                             grp("fins", [box("fin", [0, 0, 0], [.170, .009, .165], DK, round=.2)], at=[0, .772, -.030], repeat=lin(1, 4, 1, 0, .022, 0))]),
              cyl("flywheel", [-.112, .692, -.005], .076, .048, BK, axis="x", round=.2),
              cyl("pull_hub", [-.142, .692, -.005], .034, .018, ALD, axis="x", round=.2),
              rod("pull_cord", (-.130, .745, -.040), (-.150, .760, -.060), .012, BK),
              cyl("muffler", [0, .722, .112], .048, .185, BK, axis="x", round=.25),
              cyl("muffler_cap", [.102, .722, .112], .030, .022, ALD, axis="x", round=.2),
              box("filter", [.108, .775, -.030], [.075, .090, .115], BK, round=.3),
              box("carb", [.105, .715, -.030], [.050, .040, .060], ALD, round=.2)]
    tank = [box("tank", [0, .868, -.008], [.222, .100, .200], BK, round=.4),
            box("tank_rim", [0, .858, -.008], [.234, .012, .212], BK, round=.2),
            cyl("cap", [.045, .924, .020], .030, .024, DK, round=.25)]
    frame = grp("frame", [
        grp("sides", [tube("upright", [(.104, .520, .075), (.176, .600, .150), (.176, .935, .150), (.176, .955, -.190), (.176, .895, -.350), (.150, .880, -.395)], .0170, Y),
                      tube("middle", [(.176, .775, .150), (.176, .760, -.130), (.176, .905, -.312)], .0140, Y),
                      tube("low", [(.100, .520, -.055), (.176, .640, -.120), (.176, .764, -.130)], .0140, Y),
                      box("plate", [.115, .560, .040], [.020, .110, .105], Y, round=.3)], mirror="x"),
        rod("top_front", (-.176, .935, .150), (.176, .935, .150), .0170, Y),
        rod("mid_front", (-.176, .775, .150), (.176, .775, .150), .0140, Y),
        rod("handle", (-.160, .880, -.395), (.160, .880, -.395), .0160, Y),
        rod("top_rear", (-.176, .955, -.190), (.176, .955, -.190), .0140, Y),
    ])
    grips = [rod("grip", (-.085, .880, -.395), (.085, .880, -.395), .0215, BK, rnd=.4),
             box("throttle", [-.195, .945, -.150], [.028, .030, .060], "#c4382c", round=.4)]
    write("tamping_rammer", "Tamping rammer: a wooden packer under a steel shoe, five-fold rubber bellows, aluminium gear case, finned engine with muffler, filter and pull starter, black fuel tank, and a yellow tube cage that ends in the handle at the back.",
          [L("Painted_steel", [frame], rough=.4, metal=.3), L("Steel", [shoe, leg, case], rough=.4, metal=.6), L("Dark_steel", engine, rough=.5, metal=.4),
           L("Rubber", [bellows, *grips], rough=.8), L("Wood", [wood], rough=.7), L("Plastic", tank, rough=.45)])


@type_("wire")
def wire():
    RED, RED2, BK, CU = "#e03a2a", "#c42c20", "#202328", "#df8a4a"
    w, N = .0046, 26

    def turn(i, R, y, dx, dz, tx, tz, c):
        seg = 2*R*math.sin(math.pi/N)
        return grp(f"turn{i}", [grp("ring", [rod("seg", (-seg/2, 0, R*math.cos(math.pi/N)), (seg/2, 0, R*math.cos(math.pi/N)), w, c)], repeat=rad(N, 0))],
                   at=[dx, y, dz], rotate=[tx, 0, tz])
    T = [(.1000, .0047, 0, 0, 0, 0), (.1092, .0047, .001, 0, 0, 0), (.1184, .0047, 0, .001, 0, 0),
         (.1048, .0122, .002, -.001, .8, 0), (.1140, .0124, -.002, .001, 0, -.6),
         (.1002, .0200, 0, .002, -.7, .4), (.1094, .0202, .001, -.002, .5, .5), (.1188, .0196, -.001, 0, 0, .9),
         (.1050, .0278, -.001, .001, .9, -.5), (.1142, .0280, .002, .001, -.9, -.3), (.1095, .0352, 0, -.001, .6, .8)]
    coil = grp("coil", [turn(i, R, y, dx, dz, tx, tz, RED if i % 3 else RED2) for i, (R, y, dx, dz, tx, tz) in enumerate(T)])
    tie = lambda n, ang: grp(n, [grp("band", [box("o", [0, .0205, .1095], [.014, .0430, .0400], BK, round=.35), box("i", [0, .0205, .1095], [.030, .0360, .0300], BK, mode="sub", round=.35),
                                              box("head", [0, .0430, .122], [.017, .009, .012], BK, round=.3)])], rotate=[0, ang, 0])
    a = [(.118, .006, .010), (.130, .0047, .055), (.118, .0047, .105), (.150, .0047, .128)]
    b = [(-.106, .034, -.020), (-.135, .030, -.060), (-.140, .0047, -.098), (-.168, .0047, -.108)]
    ends = grp("ends", [grp("big", [spl("end_a", [(*[v*10 for v in p], w*10) for p in a], RED), spl("end_b", [(*[v*10 for v in p], w*10) for p in b], RED)], size=.1)])
    bare = [rod("bare_a", a[-1], (.171, .0032, .137), .0030, CU, rnd=.5), rod("bare_b", b[-1], (-.190, .0032, -.113), .0030, CU, rnd=.5)]
    write("wire", "Coil of red insulated electric wire lying flat, eleven turns held by two black cable ties, both ends led out and stripped to bare copper.",
          [L("Plastic", [coil, ends, tie("tie0", 58), tie("tie1", -122)], rough=.35), L("Copper", bare, rough=.35, metal=.8)])


@type_("baton")
def baton():
    SV, SVD, RED, WH, YE, YD = "#d7dee5", "#8a929b", "#dc3b30", "#f3f0e8", "#ffc928", "#d9a214"
    y = .027
    steel = [rod("shaft", (-.300, y, 0), (.290, y, 0), .0095, SV, rnd=.1),
             grp("ferrules", [cyl("ferrule", [x, y, 0], .0125, .030, SVD, axis="x", round=.15) for x in (-.288, .274)])]
    bands = [cyl(f"band{i}", [x, y, 0], .0112, l, RED, axis="x", round=.12) for i, (x, l) in enumerate(((-.235, .026), (-.198, .012), (-.02, .085), (.040, .012), (-.080, .012), (.180, .012), (.220, .026)))]
    big = grp("bulb", [lathe("cup", [0, 0, 0], [[.0125, -.045], [.0145, -.030], [.0250, .014], [.0268, .022], [.0268, .032], [.0235, .040], [.0120, .045]], WH),
                       cyl("groove", [0, .020, 0], .030, .004, "#c9c6bd", mode="sub"), cyl("keep", [0, .020, 0], .0252, .005, WH)], at=[.318, y, 0], rotate=[0, 0, -90])
    small = grp("tip", [lathe("cup", [0, 0, 0], [[.0125, -.030], [.0140, -.018], [.0205, .012], [.0215, .022], [.0180, .030], [.0090, .034]], WH)], at=[-.318, y, 0], rotate=[0, 0, 90])
    loop = tube("cord", [(-.345, y, 0), (-.370, .014, .012), (-.368, .012, .050), (-.350, .012, .066)], .0042, YE, bend=.02)
    tassel = grp("tassel", [ball("head", [-.345, .016, .072], [.034, .032, .032], YE),
                            cyl("tie", [-.327, .015, .077], .0135, .009, YD, axis="x", round=.3),
                            grp("strands", [spl(f"s{i}", [(-3.25, .13, .78+.01*i, .075), (-2.75, .08+.01*(i % 2), .80+dz*.6, .060), (-2.25, .055, .80+dz, .038)], YE if i % 2 == 0 else YD)
                                            for i, dz in enumerate((-.25, -.12, 0, .13, .26))], size=.1)])
    write("baton", "Twirling baton lying flat: a chromed shaft with red taped bands and grip, a bell-shaped white rubber ball at one end and a small tip at the other, with a yellow tassel on a cord.",
          [L("Steel", steel, rough=.2, metal=.75), L("Rubber", [big, small, *bands], rough=.6), L("Cotton", [loop, tassel], rough=.9)])


@type_("beanbag")
def beanbag():
    G, GD, GS = "#3fae5a", "#35994d", "#2a7c3f"
    bag = grp("bag", [
        ball("base", [0, .270, 0], [1.020, .640, 1.000], G),
        ball("seat_roll", [0, .200, .040], [1.040, .460, .980], G, blend=.08),
        ball("back", [0, .500, -.150], [.760, .660, .600], G, blend=.14),
        ball("peak", [0, .680, -.250], [.440, .300, .330], G, blend=.10),
        ball("dent", [0, .690, .175], [.620, .420, .600], GD, mode="sub", blend=.09, rotate=[20, 0, 0]),
        grp("folds", [spl("fold_l", [(-.30, .620, -.035, .048), (-.18, .545, .070, .034), (-.07, .495, .170, .016)], GD, blend=.05),
                      spl("fold_m", [(-.04, .720, -.185, .050), (.00, .590, -.030, .034), (.02, .500, .110, .016)], GD, blend=.05),
                      spl("fold_r", [(.28, .620, -.050, .046), (.18, .545, .055, .033), (.09, .490, .150, .016)], GD, blend=.05)]),
        grp("gores", [box("cut", [0, .45, .55], [.010, 1.3, .9], GS, mode="add")] + [], mode="seam", blend=.010),
        box("floor", [0, -.20, 0], [1.6, .40, 1.6], G, mode="sub"),
    ])
    gores = bag["children"][6]
    gores["children"] = [grp(f"g{a}", [box("cut", [0, .45, .42], [.008, 1.3, .70], GS)], rotate=[0, a, 0]) for a in (0, 62, 124, 180, 236, 298)]
    tab = grp("handle", [tube("strap", [(-.070, .780, -.285), (-.050, .860, -.300), (.050, .860, -.300), (.070, .780, -.285)], .020, GS, bend=.05)])
    write("beanbag", "Squashy green beanbag chair: a fat round base, a raised back, a deep seat dent with gathered folds, sewn panel seams and a carry strap on top.",
          [L("Cloth", [bag, tab], rough=.85)])


if __name__ == "__main__":
    for n in (sys.argv[1:] or ALL):
        ALL[n]()
