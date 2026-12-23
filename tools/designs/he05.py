"""HE05 (hero pieces, Maori): figure post, door surround, canoe prow, hei tiki.
Usage: python tools/designs/he05.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)
Shared carving helpers for Maori work: `coil` (raised spiral), `meander` (a row of slanting notches as ONE cutter), `Skin` (lays lines and masses
on any surface), `face` (the carved face of the set: koruru features on any base)."""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, lin, rad, almond, L
from he01 import Field, view, round_y, frame, spl, R
from he02 import W, WD, WM, smooth, offset, scaled, spiral
from he03 import resample
WL = "#a5623a"                                          # raised forms, a touch lighter than the ground
C1, C2, C3 = "#2f7f93", "#7fc4cc", "#eef1ea"            # paua shell eye


# ---------------------------------------------------------------- carving helpers
def coil(cx, cy, r0, r1, turns, a0, hand, t0, t1, z=0, lead=(), per=10):
    """Points (x, y, z, tube) of a raised spiral from the outside in, tube t0 -> t1; `lead` = points (x, y, t) before it."""
    p = spiral(cx, cy, r0, r1, turns, a0, hand, per); n = len(p)-1
    return [(x, y, z, t) for x, y, t in lead]+[(x, y, z, t0+(t1-t0)*i/n) for i, (x, y) in enumerate(p)]
def along(path, step):
    """The 2D path in even steps."""
    q, _ = resample([(*p[:2], 0) for p in path], step); return [tuple(p[:2]) for p in q]
def meander(path, half, pitch, lean=.8, d=0):
    """Rauponga notches: one line that crosses the band, runs on along its edge, crosses back; all crossings slant the same way."""
    m = 6; P = along(path, pitch/m); lo, hi = offset(P, d-half), offset(P, d+half); k = round(lean*m); out = []
    for i, a in enumerate(range(0, len(P)-k, m)):
        out += [lo[a], hi[a+k]] if i % 2 == 0 else [hi[a+k], lo[a]]
    return out
class Skin:
    """A surface to carve: `v(u, y)` gives a ray, `sh` the shapes made so far."""
    def __init__(s, sh, v): s.v = v; s.set(sh)
    def set(s, sh): s.sh = list(sh); s.F = Field(s.sh)
    def at(s, u, y, off=0): q, n = s.F.hit(*s.v(u, y)); return q+n*off, n
    def lay(s, n, pts, r, off, c, blend=0, mirror="x", **k):
        """Tube along (u, y) points. r, off: numbers or lists."""
        g = lambda q, i: q[i] if isinstance(q, (list, tuple, np.ndarray)) else q; out = []
        for i, (u, y) in enumerate(pts):
            p = s.at(u, y, g(off, i))[0]
            if mirror and abs(u) < 1e-6: p[0] = 0
            out.append((*p, g(r, i)))
        return spl(n, out, c, blend, **({"mirror": mirror} if mirror else {}), **k)
    def cut(s, n, pts, r, c=WD, off=.002, **k): return s.lay(n, pts, r, off, c, mode="sub", **k)
    def notch(s, n, pts, r, c=WD, off=.003, **k): d = s.lay(n, pts, r, off, c, mode="sub", **k); d["curvature"] = 0; return d
    def blob(s, n, u, y, off, size, c, mirror="x", tilt=0, **k):
        p, nn = s.at(u, y, off)
        if not mirror and abs(u) < 1e-6: p[0] = 0
        b = ball(n, [0, 0, 0], size, c) if not tilt else ball(n, [0, 0, 0], size, c, rotate=[0, 0, tilt])
        a = frame(nn, (0, 1, 0))
        return grp(n, [b], at=R(p), rotate=a, **k, **({"mirror": mirror} if mirror else {})) if tilt else {**b, "at": R(p), "rotate": a, **k, **({"mirror": mirror} if mirror else {})}


def face(base, v, g=.013, wide=1.3, pitch=.05, tongue=(.24, .40), fine=True, c=W):
    """The face of the set on any base, y from 0 (chin) to about .85: brow, sunk eyes with lids, nose, open mouth with lips and tongue.
    Returns (wood shapes with the base first, shell shapes). g = groove radius, wide = width of the mouth."""
    s = Skin(base, v); sh = list(base)
    brow = smooth([(0, .615), (.09, .675), (.20, .730), (.36, .728)], 3); lip = [(x*wide, y) for x, y in smooth([(0, .292), (.068, .345), (.140, .335), (.196, .272), (.194, .190), (.145, .125), (.07, .100), (0, .094)], 2)]
    e0, en = s.at(.183, .543, -.052); e1, _ = s.at(.186, .540, -.010); ang = frame(en, (0, 1, 0)); xm = lip[6][0]
    masses = [s.blob("socket", .185, .560, .018, [.32, .23, .18], c, mode="sub", blend=.02), s.blob("cheekbone", .245, .430, -.055, [.19, .13, .14], c, blend=.04),
              s.blob("mouth", 0, .215, .0, [.36*wide, .23, .27], WD, mode="sub", blend=.012, mirror=None),
              s.lay("brow", brow, [.060]*len(brow), [.022+.022*max(0, 1-x/.33) for x, _ in brow], c, .012),
              s.lay("bridge", [(0, .64), (0, .54), (0, .46), (0, .425)], [.036, .038, .050, .052], [.022, .026, .052, .064], c, .03, mirror=None),
              s.blob("wing", .074, .418, .026, [.100, .092, .11], c, blend=.018), s.blob("nostril", .056, .384, .066, [.052, .046, .07], WD, mode="sub", blend=.006),
              s.lay("lips", lip, [.036 if y > .25 else .031 for _, y in lip], [.010+.016*max(0, 1-x/.25) for x, _ in lip], c, .008),
              grp("eye", [grp("lids", [almond("bed", [0, 0, 0], .066, .130, .12, c, grow=.022, round=.10), almond("lid_cut", [0, 0, .055], .066, .130, .05, WM, mode="sub")], rotate=[0, 0, -64])], at=R(e0), rotate=ang, mirror="x")]
    sh += masses; s.set(sh[:-1]); K = []
    # brow: a notched band between two lines, a second line above
    b = [p for p in offset(brow, .004) if p[0] < .345]
    K += [s.notch("brow_notches", meander([p for p in b if p[0] > .012], .026, pitch), g*.85), s.cut("brow_low", offset(b, -.030), g*.9), s.cut("brow_high", offset(b, .030), g*.9)]
    K += [s.cut("brow_line", [(max(0, x-.012), y) for x, y in offset(b, .090)], g)]
    # mouth: notched upper lip, lines that follow it round the cheek
    up = [p for p in lip if p[1] > .20]
    if fine: K += [s.notch("lip_notches", meander(up[1:], .017, pitch*.8, .5), g*.75)]
    K += [s.cut("cheek_line", [p for p in offset(lip, .054) if p[0] > .10 and p[1] > .05], g)]
    if fine: K += [s.cut("cheek_line2", [p for p in offset(lip, .092) if p[0] > .15 and p[1] > .03], g)]
    K += [s.cut("wing_line", [(.040, .470), (.070, .486), (.104, .468), (.124, .430), (.112, .392)], g*.9)]
    if tongue:
        w, h = tongue; p, _ = s.at(0, .30, 0); z0 = s.F.hit(*v(0, .09))[0][2]
        tg = grp("tongue", [ball("blade", [-w*.11, 0, 0], [w*1.22, h, .12], c, mirror="x"), spl("groove", [(0, y, .062*math.sqrt(max(0, 1-(2*y/h)**2))+.001, g) for y in np.linspace(h*.42, -h*.40, 7)], WD, mode="sub")], at=R([0, .30-h/2-.03, z0+.016]), rotate=[-9, 0, 0])
        K.append(tg)
    shell = grp("eye", [S("cylinder", "ring", [0, 0, 0], [.128, .044, .128], C2, axis="z", round=.25), cyl("cut", [0, 0, .022], .047, .013, C1, axis="z", mode="sub"),
                        cyl("iris", [0, 0, 0], .036, .046, C3, axis="z", round=.2), ball("pupil", [0, 0, .018], [.036, .036, .028], "#16262c")], at=R(e1), rotate=ang, mirror="x")
    return sh+K, [shell]
TAG_EYE = {"material": "shell"}


# ---------------------------------------------------------------- figure post
def post_figure_pou():
    """2.6 high, .88 across: head 1.40 to 2.60, squatting figure below, all inside the round of one log."""
    RT = .43; rv = round_y(0); v = lambda u, y: rv(math.degrees(u/RT), y); y0 = 1.42
    vf = lambda u, y: v(u, y+0)
    head = [cyl("head_log", [0, .59, 0], RT, 1.18, W, round=.10)]
    F, shell = face(head, vf, g=.014, wide=1.42, pitch=.052)
    s = Skin([x for x in F if x.get("mode") != "sub"][:1], vf)
    # forehead chevrons, cap with a V edge
    fore = [s.cut("fore1", smooth([(0, .765), (.12, .835), (.26, .885), (.46, .880)], 3), .016), s.cut("fore2", smooth([(0, .855), (.12, .920), (.26, .965), (.46, .962)], 3), .016),
            s.notch("fore_notches", meander(smooth([(.018, .820), (.12, .878), (.26, .925), (.44, .921)], 4), .030, .058), .012)]
    cap = grp("cap", [cyl("band", [0, 1.07, 0], RT+.030, .22, W, round=.10), grp("v_edge", [box("half", [.5, -.5, 0], [1.2, 1, 2], W)], at=[0, .945, 0], rotate=[0, 0, 13], mirror="x", mode="sub")])
    side = [s.cut("temple", [(.50, .33), (.505, .45)]+spiral(.665, .56, .155, .016, 2.6, 180, -1), .017), s.cut("jaw", spiral(.60, .19, .105, .014, 2.1, 100, -1), .015)]
    # back of the head and the log: two tall scrolls and a notched band, like the front
    bk = lambda n, pts, r=.016, **k: s.cut(n, [(math.pi*RT-u, y) for u, y in pts], r, **k)
    back = [bk("back_scroll", [(.05, .06), (.05, .30)]+spiral(.24, .47, .19, .02, 2.2, 180, -1)), bk("back_scroll2", [(.15, .04)]+spiral(.26, .16, .11, .016, 1.8, 180, -1), .015), s.notch("back_notches", meander([(math.pi*RT-u, .80) for u in np.linspace(.045, .53, 20)], .034, .058), .013)]
    Head = grp("Head", F+fore+side+back+[cap], at=[0, y0, 0])
    # ---- body
    body = [cyl("spine", [0, .92, -.075], .335, 1.10, W, round=.04), ball("chest", [0, 1.17, .06], [.58, .70, .58], W, blend=.05), ball("belly", [0, .97, .17], [.50, .46, .48], W, blend=.05),
            ball("hip", [0, .78, .04], [.62, .36, .56], W, blend=.05)]
    arm = [spl("arm", [(.235, 1.385, .10, .115), (.325, 1.29, .10, .125), (.355, 1.12, .12, .108), (.335, .985, .19, .092), (.255, .955, .30, .080), (.165, .985, .372, .074)], W, .012, mirror="x"),
           ball("hand", [.125, 1.01, .392], [.17, .155, .12], W, blend=.015, mirror="x", rotate=[0, 18, 20])]
    leg = [spl("thigh", [(.16, .74, .08, .14), (.27, .775, .20, .150), (.305, .755, .275, .142)], W, .02, mirror="x"), spl("shin", [(.305, .735, .27, .125), (.295, .61, .205, .105), (.275, .50, .20, .092)], W, .015, mirror="x"),
           ball("foot", [.265, .455, .285], [.21, .15, .30], W, blend=.015, mirror="x")]
    B = body+arm+leg; k = Skin(B, view([0, 0, 0]))
    sv = view([.30, 1.29, .1], 38, 6); K2 = Skin(B, sv); tv = view([.30, .755, .27], 34, 0); K3 = Skin(B, tv)
    lines = [K2.cut("shoulder_scroll", spiral(0, 0, .098, .014, 2.2, 200, -1), .014), K3.cut("knee_scroll", spiral(0, .0, .108, .014, 2.3, 160, 1), .014)]
    lines += [k.cut(f"finger{i}", [(.062+.004*i, 1.045-.036*i), (.105, 1.040-.036*i), (.150, 1.050-.036*i)], .0115) for i in range(3)]
    lines += [k.cut(f"toe{i}", [(.215+.05*i, .505), (.213+.052*i, .470), (.212+.053*i, .435)], .0125) for i in range(3)]
    lines += [k.cut("rib", [(0, 1.20), (.09, 1.225), (.17, 1.29), (.20, 1.36)], .014), k.cut("rib2", [(0, 1.135), (.10, 1.155), (.19, 1.22)], .014)]
    maro = [box("apron", [0, .655, .235], [.24, .47, .22], WL, round=.12), box("taper", [.19, .66, .3], [.2, .8, .8], WL, rotate=[0, 0, 9], mode="sub", mirror="x")]
    ch = grp("apron_lines", [grp("v", [box("stroke", [.055, .032, 0], [.024, .16, .05], WD, rotate=[0, 0, -58], mirror="x")], repeat=lin(1, 5, 1, 0, .066, 0))], at=[0, .625, .348], mode="sub")
    belt = k.lay("belt", [(0, .845), (.10, .848), (.20, .862)], .030, .004, WL)
    base = [cyl("foot_log", [0, .20, 0], .44, .40, W, round=.05), cyl("foot_line", [0, .335, 0], .6, .022, WD, mode="seam", blend=.014),
            grp("splits", [box("split", [0, 0, 0], [.03, .60, .12], WD, rotate=[0, 0, 0])], at=[0, .0, 0], repeat=rad(9, .44), mode="seam", blend=.018, chamfer=True)]
    kb = Skin(body[:1], view([0, 0, 0], 180))
    spine = [kb.cut("spine_scroll", spiral(.15, 1.10, .115, .014, 2.0, 90, 1), .015), kb.cut("spine_scroll2", spiral(.15, .74, .115, .014, 2.0, 270, -1), .015)]
    for q in spine: q["points"] = [[abs(p[0]), *p[1:]] for p in q["points"]]
    shapes = [grp("Base", base), grp("Body", B+lines+spine), belt, grp("Maro", [*maro, ch]), Head]
    about = "Mass: one round log. The head keeps its full width, the figure is cut free below it: chest, belly, hips, shoulders, bent arms with hands on the belly, squatting legs, blended as one body. Cut: eye sockets, open mouth, nostrils. Added: brow, nose, lips, tongue, apron (maro), cap with a V edge. Carving: spirals on shoulder, knee, jaw and back; notched bands (one meander cutter each) on brow, lip and forehead. Mirror x. Shell eyes."
    tags = {"schema": 1, "is": "post", "depicts": "ancestor", "aka": ["pou", "carved post", "tiki statue", "tiki", "totem", "wooden statue"], "mount": "ground", "layers": {"Wood": {"material": "lumber"}, "Shell": TAG_EYE}}
    return about, tags, [L("Wood", shapes, .6), L("Shell", [grp("Eyes", shell, at=[0, y0, 0])], .25)]


# ---------------------------------------------------------------- door surround
def flat_face(f, g, **k):
    """The face on a flat-backed domed block, y 0 to 1, front near z .2, scaled by f."""
    base = [ball("dome", [0, .5, 0], [1.0, 1.5, .46], W), box("block", [0, .47, 0], [.84, .94, 1.0], W, mode="intersect", blend=.03)]
    F, sh = face(base, view([0, 0, 0]), g=g, **k)
    s = Skin(base, view([0, 0, 0]))
    F.append(s.cut("fore", smooth([(0, .765), (.12, .83), (.24, .872), (.39, .872)], 2), g*1.1))
    return scaled(F, f), scaled(sh, f)
def ridge(n, pts, z, c=WL, line=(), notch=(), side=1):
    """A raised half-round strand (x, y, z, r). `line` = index ranges with a groove down the back, `notch` = one range with slanting notches instead."""
    out = [spl(n, pts, c)]
    for i, (a, b) in enumerate(line): out.append(spl(f"{n}_line{i}", [(x, y, q+r*.98, max(.0105, r*.21)) for x, y, q, r in pts[a:b]], WD, mode="sub"))
    if notch:
        seg = smooth([(x, y) for x, y, *_ in pts[notch[0]:notch[1]]], 4); r = max(p[3] for p in pts)
        out.append({**spl(n+"_notches", [(x, y, z+r*.93, .0125) for x, y in meander(seg, r*.56, .058, .7)], WD, mode="sub"), "curvature": 0})
    return out
def boss(n, x, y, z, r, d=.11):
    """A ringed knob, the filler between spirals."""
    return grp(n, [cyl("disc", [0, 0, 0], r, d, WL, axis="z", round=.25), cyl("ring", [0, 0, 0], r*.55, 3*d, WD, axis="z", mode="seam", blend=.013)], at=[x, y, z])
def door_surround_whakairo():
    """2.50 wide, 2.72 high; opening 1.26 x 2.10. Two posts and a lintel, carved the same on both sides."""
    X0, JW, H, LH = .63, .46, 2.10, .54; zf, zr = .288, .340
    # ---- post, local x from -.23 to .23
    cx = X0+JW/2
    post = [box("post", [0, H/2+.01, 0], [JW, H+.02, 2*zr], W, round=.03), box("field", [0, .86, zr], [JW-.07, 1.32, 2*(zr-zf)], WM, mode="sub", round=.1)]
    z = zf+.006
    # one S from volute to volute, its body notched; a small curl in each corner that leaves
    up = coil(0, 1.31, .128, .014, 1.7, 180, -1, .054, .030, z); lo = coil(0, .42, .128, .014, 1.7, 0, -1, .054, .030, z)
    S1 = up[::-1]+[(-.112, 1.13, z, .064), (-.050, .95, z, .074), (.050, .78, z, .074), (.112, .60, z, .064)]+lo; m = len(up)
    rel = ridge("serpent", S1, z, line=[(0, m-1), (m+5, len(S1))], notch=(m-2, m+6))
    rel += ridge("curl_r", coil(.104, 1.060, .058, .006, 1.15, 330, 1, .030, .022, z, lead=[(.110, .850, .012), (.145, .930, .026)]), z)+ridge("curl_l", coil(-.104, .670, .058, .006, 1.15, 150, 1, .030, .022, z, lead=[(-.110, .880, .012), (-.145, .800, .026)]), z)
    small = [boss(f"bud{i}", x, y, zf, .040) for i, (x, y) in enumerate([(.150, .245), (-.150, .245), (.150, 1.475), (-.150, 1.475)])]
    f = JW/.84; fz = zr-.105; jf, js = flat_face(f, .020, pitch=.085, wide=1.25, tongue=(.24, .34), fine=False)
    post += [box("neck", [0, 1.80, zr], [JW-.0, .55, .06], W, mode="sub")]
    foot = [box("foot_line", [0, .165, 0], [2, .02, 2], WD, mode="seam", blend=.012)]
    head = lambda x: grp("Head", x, at=[0, 1.555, fz])
    P = post+foot+[grp("Relief", rel+small)]+[head(jf)]
    # ---- lintel, right half
    ly = H; lw = X0+JW+.16
    lint = [box("beam", [0, ly+LH/2, 0], [2*lw, LH, 2*zr+.03], W, round=.03), box("field", [(.27+lw-.045)/2, ly+LH/2, zr+.015], [lw-.045-.27, LH-.09, 2*(zr+.015-zf)], WM, mode="sub", round=.1)]
    q = lambda x, y: (x, ly+y)
    a = coil(.505, ly+.262, .155, .014, 1.75, 90, 1, .058, .032, z); o = coil(.985, ly+.275, .155, .014, 1.75, 270, 1, .058, .032, z)
    S2 = a[::-1]+[(.630, ly+.395, z, .066), (.745, ly+.270, z, .074), (.860, ly+.140, z, .066)]+o; m = len(a)
    lr = ridge("serpent", S2, z, line=[(0, m-1), (m+4, len(S2))], notch=(m-2, m+5))
    lb = [boss(f"bud{i}", x, ly+y, zf, r) for i, (x, y, r) in enumerate([(.805, .430, .052), (.680, .110, .052), (1.170, .085, .038), (1.170, .455, .038)])]
    ff = .70; lf, ls = flat_face(ff, .017, pitch=.068, wide=1.3, tongue=(.26, .38)); la = [0, ly-.035, zr-.07]
    wood = grp("Surround", [grp("Post", P, at=[cx, 0, 0], mirror="x"), grp("Lintel", lint+[box("head_block", [0, la[1]+.325, 0], [.84*ff-.03, .65, 2*zr+.06], W, round=.06)], mirror="x"), grp("Lintel_relief", lr+lb, mirror="x"), grp("Pare_head", lf, at=la)], mirror="z")
    shell = grp("Eyes", [grp("post_eyes", js, at=[cx, 1.555, fz], mirror="x"), grp("pare_eyes", ls, at=la)], mirror="z")
    about = "Mass: two posts and a lintel, square timbers butted together. Cut: a sunk field in each front, a foot line. Added in the field: raised spiral strands with a line down the back, ringed bosses. A carved face in the round at the head of each post and, larger, over the middle of the door: brow, eye sockets, lids, nose, lips, tongue. Mirror x, and z so that both sides of the wall are carved. Shell eyes."
    tags = {"schema": 1, "is": "door_frame", "depicts": "ancestor_face", "aka": ["door surround", "whakairo", "carved doorway", "pare", "lintel", "meeting house door"], "mount": "opening",
            "cut": {"shape": "rect", "at": [0, 0, 0], "size": [round(2*(X0+JW-.03), 3), H+LH-.04]}, "layers": {"Wood": {"material": "lumber"}, "Shell": TAG_EYE}}
    return about, tags, [L("Wood", [wood], .6), L("Shell", [shell], .25)]


# ---------------------------------------------------------------- canoe prow
def waka_prow():
    """2.6 long, prow to +x. Hull: two leaning ellipsoids meeting in a keel; sheer bands are concentric rings about one point high above."""
    HC, HD, HB = "#8a4a2b", "#43210f", "#6b3820"
    XB = -1.30; A, B, C, D, CX, CY = 2.50, 1.30, .95, .40, -1.60, 1.24
    SX, SY, SR = -1.45, 13.15, 12.0                       # sheer: radius SR gives the top edge
    hz = lambda x, y, g=0: -D+(C+g)*math.sqrt(max(0, 1-((x-CX)/(A+g))**2-((y-CY)/(B+g))**2))
    sheer = lambda x, d: SY-math.sqrt((SR+d)**2-(x-SX)**2)     # d below the top edge
    hull = lambda n, g, c, **k: grp(n, [ball("side", [CX, CY, -D], [2*(A+g), 2*(B+g), 2*(C+g)], c)], mirror="z", **k)
    top = lambda n, d, c, **k: cyl(n, [SX, SY, 0], SR+d, 6, c, axis="z", **k)
    under = lambda d, c: top("under", d, c, mode="intersect")
    H = grp("Hull", [hull("shell", 0, HC), top("sheer", 0, HC, mode="sub")])
    def strip(n, g, d0, d1, c, **k): return grp(n, [hull("skin", g, c), top("above", d0, c, mode="sub"), top("below", d1, c, mode="intersect")], **k)
    strakes = [strip("rail", .055, -.035, .055, WL), strip("strake", .028, .05, .31, W), strip("batten", .050, .315, .375, HB)]
    hollow = grp("hollow", [hull("inside", -.075, HB), box("fore", [-1.2, 1.5, 0], [1.75, 4, 3], HB, mode="intersect", blend=.03)], mode="sub")
    cutb = box("section", [XB+2, 1.5, 0], [4, 6, 4], W, mode="intersect")
    # strake: a running wave of scrolls between two lines
    on = lambda x, d, g, off=0: (x, sheer(x, d), hz(x, sheer(x, d), g)+off)
    wave = []; n = 5; xs = np.linspace(-1.22, .30, n+1)
    for i in range(n):
        a, b = xs[i], xs[i+1]; m = (a+b)/2; w = (b-a)
        pts = [(m-w*.62, .27), (m-w*.40, .245), (m-w*.22, .16)]+[(m+w*.08+(.31-.25*t)*w*math.cos(math.radians(200-430*t)), .178-(.31-.25*t)*w*.95*math.sin(math.radians(200-430*t))) for t in np.linspace(.05, 1, 12)]
        wave.append(spl(f"wave{i}", [(*on(x, d, .028, .001), .021) for x, d in pts], HD, mode="sub", mirror="z"))
    zz = [(*on(x, .300 if i % 2 else .392, .050, .006), .020) for i, x in enumerate(np.linspace(-1.26, .44, 25))]
    # ---- crest: volutes in a plank
    T = .055; V = [("tip", .930, 1.960, .185, 1.7, 200, 1, .055), ("second", .500, 1.790, .150, 1.6, 200, 1, .050), ("big", .250, 1.400, .215, 1.9, 150, -1, .058), ("aft", -.160, 1.270, .145, 1.6, 140, -1, .048), ("chin", .800, 1.500, .150, 1.6, 30, -1, .048)]
    leads = {"tip": [], "second": [], "big": [], "aft": [], "chin": []}
    crest = [cyl("web_"+n, [x, y, 0], r, 2*T, HD, axis="z") for n, x, y, r, *_ in V]
    crest += [spl("web_sweep", [(-.45, 1.10, 0, .10), (-.05, 1.25, 0, .16), (.35, 1.50, 0, .22), (.70, 1.70, 0, .20), (.95, 1.95, 0, .16)], HD), box("web_faces", [0, 1.5, 0], [4, 3, 2*T], HD, mode="intersect")]
    crest = [grp("web", crest)]
    for n, x, y, r, tn, a0, hd, t in V:
        crest.append(spl(n, coil(x, y, r, .018, tn, a0, hd, t, t*.62, T), WL, mirror="z"))
        crest.append(spl(n+"_line", [(a, b, z+t_*.98, .012) for a, b, z, t_ in coil(x, y, r, .018, tn, a0, hd, t, t*.62, T)], HD, mode="sub", mirror="z"))
    band = lambda n, pts, c=WL, line=True: [spl(n, [(x, y, T, r) for x, y, r in pts], c, mirror="z")]+([spl(n+"_line", [(x, y, T+r*.98, .012) for x, y, r in pts], HD, mode="sub", mirror="z")] if line else [])
    crest += band("sweep", [(-.62, 1.10, .035), (-.45, 1.13, .050), (-.33, 1.24, .056), (-.24, 1.42, .056), (-.05, 1.50, .056), (.05, 1.62, .056), (.22, 1.70, .056), (.32, 1.86, .056), (.46, 1.985, .056), (.64, 1.99, .056), (.76, 2.10, .056), (.93, 2.19, .054), (1.10, 2.26, .042), (1.22, 2.37, .016)])
    crest += band("front", [(.62, 1.22, .050), (.80, 1.30, .055), (.98, 1.42, .056), (1.03, 1.58, .056), (1.10, 1.74, .056), (1.17, 1.92, .054), (1.20, 2.08, .046), (1.29, 2.20, .016)])
    for i, (x, y, a) in enumerate([(-.31, 1.38, 330), (.0, 1.62, 330), (.32, 1.89, 330), (.72, 2.10, 300)]):     # curls riding on the edge
        crest += [cyl(f"curl{i}_web", [x, y, 0], .09, 2*T, HD, axis="z"), spl(f"curl{i}", coil(x, y, .096, .010, 1.4, a, 1, .040, .028, T, per=8), WL, mirror="z")]
    crest += [spl("tip_a", [(1.02, 2.20, 0, .10), (1.08, 2.33, 0, .065), (1.05, 2.47, 0, .016)], WL)]
    fills = [grp(f"bud{i}", [cyl("disc", [0, 0, 0], r, .24, WL, axis="z", round=.2), cyl("ring", [0, 0, 0], r*.52, .5, HD, axis="z", mode="seam", blend=.013)], at=[x, y, 0]) for i, (x, y, r) in enumerate([(.62, 1.56, .062), (.03, 1.47, .0), (.72, 1.84, .050), (.50, 1.33, .055)]) if r]
    # ---- stem post with the figurehead, breakwater board
    stem = grp("stem", [spl("post", [(.0, .52, 0, .05), (.26, .665, 0, .095), (.50, .84, 0, .125), (.72, 1.06, 0, .145), (.86, 1.34, 0, .13), (.95, 1.60, 0, .08)], W), box("sides", [0, 1, 0], [4, 4, .21], W, mode="intersect", blend=.02)])
    fb = [ball("skull", [0, .46, -.10], [.90, 1.12, .70], W)]
    ff, fs = face(fb, view([0, 0, 0]), g=.022, wide=1.15, pitch=.09, tongue=(.24, .44), fine=False)
    sk = Skin(fb, round_y(-.10)); ff.append(sk.cut("temple", [(82+26*x, .48+.17*y) for x, y in spiral(0, 0, 1, .10, 1.9, 180, -1)], .024))
    fh = lambda x: grp("Figurehead", scaled(x, .56), at=[.84, .93, 0], rotate=[0, 90, 0])
    brk = grp("Breakwater", [cyl("round", [-.52, 1.12, 0], .40, .10, W, axis="x", round=.15), box("low", [-.52, 1.55, 0], [1, 1.0, 2], W, mode="intersect"),
                             cyl("edge", [-.52, 1.12, 0], .335, 1, HD, axis="x", mode="seam", blend=.014),
                             spl("scroll", [(-.572, y, z, .014) for z, y in spiral(.155, 1.27, .105, .014, 1.9, 200, -1)], HD, mode="sub", mirror="z")])
    thwart = grp("thwart", [box("seat", [-.98, .98, 0], [.17, .06, 1.02], WL, round=.2)])
    shapes = [grp("Canoe", [H, *strakes, hollow, *wave, cutb]), thwart, grp("Stem", [stem]), brk, grp("Crest", [*crest, *fills], at=[0, .06, 0]), fh(ff)]
    about = "Mass: a hull of two ellipsoids meeting in a keel line, hollowed and cut flat at the back. Bands (rail, carved strake, batten) are the same hull a little larger, clipped by concentric sheer rings. Crest: an upright plank of raised spiral strands on a sunk web, flame tips along its edge. Stem post with a figurehead, a breakwater board behind the crest, a thwart. Mirror z. Lashing over the batten; shell eyes."
    tags = {"schema": 1, "is": "boat_prow", "aka": ["waka", "tauihu", "war canoe", "canoe prow", "canoe bow", "ship prow"], "style": ["ornate"], "mount": "water",
            "layers": {"Wood": {"material": "lumber", "finish": ["carved"]}, "Rope": {"material": "rope"}, "Shell": TAG_EYE}}
    return about, tags, [L("Wood", shapes, .6), L("Rope", [{**spl("lashing", zz, "#e6dcc0", mirror="z"), "curvature": .6}], .9), L("Shell", [fh(fs)], .25)]


# ---------------------------------------------------------------- hei tiki
def pendant_hei_tiki():
    """0.36 high without the cord (3 x life size). A flat slab of greenstone, .05 thick, pierced and rounded over."""
    G, GD = "#3f7f5a", "#25573d"
    # body in the plane of the slab: limbs are fat rounded strands clipped by two faces
    body = [ball("chest", [0, .188, 0], [.100, .110, .064], G), ball("belly", [0, .118, .002], [.106, .100, .078], G, blend=.010),
            spl("shoulder", [(.0, .205, 0, .030), (.055, .203, 0, .034), (.098, .180, 0, .031), (.116, .146, 0, .0245), (.098, .112, .004, .0215), (.078, .088, .010, .020)], G, .008, mirror="x"),
            spl("leg", [(.028, .092, 0, .030), (.075, .096, 0, .034), (.116, .078, 0, .034), (.120, .046, 0, .028), (.088, .023, 0, .023), (.045, .021, 0, .021)], G, .006, mirror="x"),
            ball("foot", [.020, .022, .004], [.060, .044, .060], G, blend=.004, mirror="x")]
    hole = [ball("arm_gap", [.071, .152, 0], [.034, .052, .3], GD, mode="sub", blend=.006, mirror="x", rotate=[0, 0, 25]), ball("leg_gap", [.034, .056, 0], [.074, .024, .3], GD, mode="sub", blend=.005, mirror="x")]
    faces = [box("faces", [0, .2, 0], [1, 1, .058], G, mode="intersect", blend=.012)]
    k = Skin(body, view([0, 0, 0])); g = .0032
    hands = [spl("palm", [(.088, .100, .026, .0175), (.090, .078, .030, .0185)], G, .006, mirror="x")]
    B = body+hole+faces+hands; k.set(B); dk = dict(c=GD, off=.0076)
    soft = [k.cut("arm_line", [(.040, .210), (.080, .200), (.108, .172), (.112, .142)], .010, **dk), k.cut("leg_line", [(.118, .092), (.129, .076), (.129, .060), (.118, .040), (.094, .025), (.062, .021)], .010, **dk),
            k.cut("rib", [(0, .176), (.020, .182), (.034, .196)], .010, **dk)]
    fingers = [box("finger_cut", [.0835+.0115*i, .073, .045], [.0035, .030, .03], GD, mode="sub", mirror="x") for i in (0, 1)]
    lines = soft+fingers+[box("feet_line", [0, .015, 0], [.0045, .07, .2], GD, mode="seam", blend=.004), cyl("navel", [0, .118, 0], .028, .3, GD, axis="z", mode="seam", blend=.0060)]
    # ---- head, upright here, tilted as a group
    h = [ball("skull", [0, .072, 0], [.186, .158, .076], G), ball("jaw", [0, .040, 0], [.150, .110, .070], G, blend=.02), ball("crown", [0, .125, 0], [.112, .070, .062], G, blend=.02)]
    s = Skin(h, view([0, 0, 0]))
    brow = smooth([(0, .083), (.020, .104), (.048, .119), (.078, .109), (.090, .083)], 3); lip = smooth([(0, .036), (.018, .046), (.040, .043), (.053, .027), (.044, .008), (.020, .001), (0, .004)], 2)
    h += [s.blob("socket", .0455, .079, .004, [.070, .066, .036], G, mode="sub", blend=.006), s.blob("mouth", 0, .023, .010, [.094, .036, .036], GD, mode="sub", blend=.004, mirror=None),
          s.lay("brow", brow, .0115, -.001, G, .006), s.lay("nose", [(0, .098), (0, .076), (0, .062)], [.010, .011, .0145], [.002, .003, .006], G, .006, mirror=None), s.blob("wing", .013, .058, .003, [.022, .019, .026], G, blend=.005),
          s.lay("lips", lip, .0085, .001, G, .003), s.blob("tongue", .0, .016, -.004, [.044, .026, .024], G, blend=.002, mirror=None)]
    s.set(h)
    e, en = s.at(.0455, .079)
    h += [s.cut("crown_line", [(.020, .146), (.030, .136), (.050, .137), (.068, .129)], .010, GD, .0074), s.cut("cheek_line", [(.034, .052), (.058, .046), (.068, .028), (.060, .008)], .010, GD, .0074), cyl("bail", [0, .145, 0], .0095, .3, GD, axis="z", mode="sub", blend=.003, chamfer=True)]
    tilt = lambda n, x: grp(n, x, at=[-.004, .222, .002], rotate=[0, 0, 14])
    eye = grp("eye", [cyl("ring", [0, 0, 0], .0235, .016, "#b3261e", axis="z", round=.25), cyl("line", [0, 0, 0], .0165, .1, "#5c0f0c", axis="z", mode="seam", blend=.0022), ball("pupil", [0, 0, .006], [.027, .027, .013], "#15100f")], at=R(e+np.array([0, 0, .004])), mirror="x")
    a = math.radians(14); bx, by = -.004-.145*math.sin(a), .222+.145*math.cos(a)
    C = "#b0905c"; cr = .0062
    cord = [spl("loop", [(bx, by-.004, -.030, cr), (bx, by, 0, cr), (bx, by-.004, .032, cr), (bx, by+.016, .040, cr), (bx, by+.040, .020, cr)], C), spl("loop_back", [(bx, by-.004, -.030, cr), (bx, by+.016, -.038, cr), (bx, by+.040, -.012, cr)], C),
            ball("knot", [bx, by+.045, .004], [.030, .022, .040], C), cyl("whip", [bx, by+.058, .004], .012, .016, C, round=.4),
            spl("end_l", [(bx, by+.050, .004, .0070), (bx-.012, by+.080, .004, .0066), (bx-.030, by+.105, .004, .0066)], C), spl("end_r", [(bx, by+.050, .004, .0070), (bx+.014, by+.080, .004, .0066), (bx+.034, by+.105, .004, .0066)], C)]
    about = "Mass: a slab of greenstone. Head and jaw blended masses, tilted to one side; body, arms and legs one blended strand each, clipped flat between two faces. Cut: eye sockets, mouth, gaps at arms and legs right through, cord hole. Added: brows, nose, lips, tongue, hands. Mirror x for body and head apart. Red wax rings in the eyes, cord looped through the hole."
    tags = {"schema": 1, "is": "pendant", "depicts": "human_figure", "aka": ["hei tiki", "tiki", "greenstone necklace", "pounamu", "jade amulet", "charm"], "mount": "held", "scale": 3,
            "layers": {"Greenstone": {"material": "jade", "finish": ["polished"]}, "Wax": {"material": "wax"}, "Rope": {"material": "rope"}}}
    return about, tags, [L("Greenstone", [grp("Body", B+lines), tilt("Head", h)], .22), L("Wax", [tilt("Eyes", [eye])], .25), L("Rope", cord, .9)]


TYPES = {"post_figure_pou": "maori/architecture/posts", "door_surround_whakairo": "maori/architecture/doors", "waka_prow": "maori/props/vehicles", "pendant_hei_tiki": "maori/props/jewellery"}
if __name__ == "__main__":
    TMP = ROOT / "_scratch/he05"; memo = TMP / "numbers.json"; TMP.mkdir(parents=True, exist_ok=True)
    nums = json.load(open(memo)) if memo.exists() else {}
    for t in sys.argv[1:] or TYPES:
        d = ROOT / TYPES[t] / t / "candidates"
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        about, tags, layers = globals()[t]()
        json.dump({"about": about, "tags": tags, "layers": layers}, open(d / f"{nums[t]}.json", "w"), indent=1)
        print(t, nums[t])
    json.dump(nums, open(memo, "w"))
