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
                        sp("forelock", [(372, 148, .2), (400, 152, .2), (430, 168, .18)])])
    kids = [neck, head, ears, mane, box("floor", [0, P(0, 512)[1]-2, 0], [8, 4, 10], c, mode="sub")]
    return [turned("seat", [(.62, 1.02), (.73, 1.08), (.75, 1.16), (.70, 1.22), (.52, 1.25)], c, R, R),
            grp("horse", kids, at=[0, 0, 0], size=r5(PX*100))]


@type_("knight")
def knight():
    piece("knight", .0180, horse, "a carved horse's head with open mouth, flared nostrils, eyes, pricked ears and a notched mane")


if __name__ == "__main__":
    for n in (sys.argv[1:] or ALL):
        ALL[n]()
