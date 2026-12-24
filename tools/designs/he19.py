"""HE19 showpieces: argillite plaque and pendant, plank house, house frontal pole; Dogon granary, earth tower with beams.
Usage: python tools/designs/he19.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, random, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L, almond
from he01 import R, spl, view, drape, frame
from he04 import inflate, ovoid, eye, lips
from he12 import Field, tags, poly, clean
FR = view([0, 0, 0])
sind, cosd = (lambda a: math.sin(math.radians(a))), (lambda a: math.cos(math.radians(a)))
def rod(n, a, b, r, c, **k): return {"name": n, "brush": "cylinder", "from": R(a), "to": R(b), "radius": r, "color": c, "blend": 0, "round": k.pop("round", 0), **k}


# ---------------------------------------------------------------- argillite: the crest style as real carving
SL, SD, SM = "#626b72", "#2a3035", "#474f55"
class Slate:
    """Front face = one shallow dome. `cut` sinks an outline to an even depth, `isl` leaves one standing; shapes are drawn flat, x > 0, and mirrored."""
    def __init__(s, a, b, c, z0): s.a, s.b, s.c, s.zc = a, b, c, z0-c
    def z(s, x, y): return s.zc+s.c*math.sqrt(max(0, 1-(x/s.a)**2-(y/s.b)**2))
    def dome(s, d, c, **k): return ball("dome", [0, 0, s.zc], [2*(s.a+d), 2*(s.b+d), 2*(s.c+d)], c, **k)
    def st(s, n, pts, c, m="x", up=0, **k): return spl(n, [(x, y, s.z(x, y)+up*r, r) for x, y, r in pts], c, **({"mirror": m} if m else {}), **k)
    def ov(s, n, x, y, w, h, c, tl=0, grow=0, d=.36): return ovoid(n, [x, y, s.z(x, y)], w, h, c, d, (0, 0, tl), grow=grow, **({"mirror": "x"} if x else {}))
    def al(s, n, x, y, a, b, c, tl=0, d=.36): return grp(n, [almond("a", [0, 0, 0], b, a, d, c, rotate=[0, 0, 90])], at=[x, y, s.z(x, y)], rotate=[0, 0, tl], **({"mirror": "x"} if x else {}))
    def cut(s, n, kids, d, c=SD, soft=.02): return grp(n, [grp("outline", kids, ), s.dome(-d, c, mode="sub")], mode="sub", blend=soft)
    def isl(s, n, kids, rise, c=SL, soft=.02): return grp(n, [grp("outline", kids), s.dome(rise, c, mode="intersect", blend=.03)], blend=soft)
def chips(items, c): return [box(f"chip{i}", at, sz, c, rotate=a, mode="sub") for i, (at, sz, a) in enumerate(items)]

def panel_argillite():
    P = Slate(4.0, 3.0, .55, .27); st, ov, al = P.st, P.ov, P.al
    slab = [box("slab", [0, 0, -.02], [3.60, .58, 2.66], SL, bevel=.42, round=.35, rotate=[90, 0, 0]), P.dome(0, SL, mode="intersect", blend=.05)]
    # swelling forms on the skin: brows, nose, cheeks
    forms = [st("brow_swell", [(.12, .50, .08), (.40, .72, .16), (.85, .81, .20), (1.24, .67, .17), (1.50, .34, .08)], SL, up=-.45, blend=.12),
             spl("nose", [(0, .62, .27, .08), (0, .25, .31, .13), (0, -.10, .32, .20)], SL, .08), ball("wing", [.21, -.20, .24], [.34, .27, .34], SL, blend=.05, mirror="x")]
    A = [ov("socket", .84, .22, 1.22, .82, SD, -5),
         st("ear", [(.62, 1.02, .05), (.86, 1.065, .10), (1.16, 1.02, .125), (1.40, .85, .11), (1.55, .56, .035)], SD),
         st("forehead", [(0, .97, .15), (.20, .985, .14), (.38, 1.06, .07)], SD),
         st("cheek", [(.94, -.385, .035), (1.20, -.36, .075), (1.42, -.44, .12), (1.49, -.70, .125), (1.38, -.96, .07), (1.26, -1.09, .03)], SD),
         st("nostril_line", [(.30, .02, .025), (.44, -.18, .050), (.50, -.335, .035)], SD)]
    M = [ov("mouth_groove", 0, -.745, 2.26, .80, SD), ]
    lipsw = P.isl("lips", [ov("lip", 0, -.745, 2.04, .60, SL)], .045)
    inner = P.cut("mouth", [ov("m", 0, -.74, 1.62, .30, SD)], .07)
    tong = P.isl("tongue", [st("t", [(0, -.74, .085), (.30, -.74, .080), (.62, -.735, .035)], SL)], .0)
    slit = [ball("nostril", [.20, -.235, .39], [.17, .11, .20], SD, mode="sub", mirror="x", blend=.015)]
    lid = P.isl("eye", [al("lid", .84, .20, .51, .285, SL, -5)], .0)
    ball_ = ball("eyeball", [.84, .20, .10], [.80, .50, .44], SL, blend=.03, mirror="x")
    groove = P.cut("eye_line", [grp("ring", [al("o", .84, .20, .42, .205, SD, -5), {**ov("i", .84, .205, .38, .32, SD, -5), "mode": "sub"}])], .05, soft=.012)
    iris = P.cut("iris_line", [grp("ring", [ov("o", .84, .215, .270, .225, SD, -5), {**ov("i", .84, .215, .170, .135, SD, -5), "mode": "sub"}])], .04, soft=.012)
    isl = P.isl("inner_u", [st("ear_u", [(.90, 1.055, .025), (1.13, 1.02, .055), (1.33, .88, .045), (1.45, .70, .02)], SL), st("cheek_u", [(1.26, -.385, .02), (1.41, -.48, .055), (1.455, -.70, .055), (1.37, -.90, .025)], SL),
                            ov("crest", 0, .975, .30, .15, SL)], -.012)
    edge = chips([([1.80, .72, .26], [.22, .34, .16], [18, 40, 12]), ([-1.42, 1.33, .28], [.36, .18, .18], [40, 8, -14]), ([-1.84, -.55, .22], [.16, .30, .18], [6, -42, 8]), ([.62, -1.36, .24], [.40, .14, .18], [-42, 5, 4]), ([-.75, -1.36, -.30], [.5, .2, .16], [38, 5, -4]), ([1.8, -.3, -.3], [.2, .5, .16], [6, 40, -4])], SM)
    back = [box("back_field", [0, 0, -.36], [2.9, .2, 1.95], SM, bevel=.4, rotate=[90, 0, 0], mode="sub", blend=.05), cyl("hang_hole", [.75, .82, -.2], .075, .3, SD, axis="z", mode="sub", mirror="x")]
    whole = grp("carving", [*slab, *forms, P.cut("ground", A+M, .095), lipsw, inner, tong, *slit, ball_, lid, groove, iris, isl, *edge, *back], at=[0, .133, .03], size=.1)
    about = ("Mass: one slate slab with rounded corners and a slightly domed face. Cut: the crest face is what is left standing: ovoid sockets, ear and cheek U forms, forehead and mouth grooves are sunk to an even depth, so the form lines between them swell and thin like one ribbon. "
             "Added within the mass: brow, nose and wings swell out of the skin, eyeballs, lids and lips are blended islands, narrower U forms stand in the sunk ones. Back: sunk field, two blind hanging holes, worn edge chips. Mirror x.")
    return about, tags("plaque", ["argillite carving", "carved panel", "slate plaque", "crest plaque", "stone relief", "wall art"], "wall", {"Stone": {"material": "slate", "finish": ["carved", "polished"]}}, depicts="face"), [L("Stone", [whole], .38)]

def pendant_argillite():
    P = Slate(2.0, 3.1, .60, .24); st, ov, al = P.st, P.ov, P.al
    slab = [box("slab", [0, 0, -.02], [1.72, .52, 2.70], SL, bevel=.62, round=.42, cone=0, rotate=[90, 0, 0]), cyl("flank", [-3.93, -.35, 0], 4.80, 3, SL, axis="z", mode="intersect", blend=.06), cyl("flank2", [3.93, -.35, 0], 4.80, 3, SL, axis="z", mode="intersect", blend=.06), P.dome(0, SL, mode="intersect", blend=.04)]
    forms = [st("brow_swell", [(.07, .33, .055), (.22, .44, .08), (.44, .46, .09), (.62, .34, .07), (.72, .16, .04)], SL, up=-.4, blend=.07),
             spl("nose", [(0, .40, .24, .05), (0, .14, .27, .085), (0, -.12, .28, .125)], SL, .05), ball("wing", [.13, -.18, .22], [.21, .17, .24], SL, blend=.03, mirror="x")]
    A = [ov("socket", .42, .13, .62, .46, SD, -6),
         st("ear", [(.20, .70, .03), (.30, .80, .07), (.46, .80, .085), (.60, .68, .06), (.70, .50, .02)], SD), 
         st("cheek", [(.50, -.20, .02), (.64, -.21, .05), (.71, -.34, .055), (.70, -.52, .03), (.66, -.62, .015)], SD),
         st("nostril_line", [(.17, -.02, .015), (.255, -.14, .030), (.29, -.235, .02)], SD), ov("mouth_groove", 0, -.47, 1.16, .46, SD),
         st("fin", [(.14, -1.06, .06), (.30, -1.00, .095), (.48, -.88, .10), (.63, -.74, .035)], SD), st("chin", [(0, -.79, .055), (.12, -.80, .04), (.25, -.785, .012)], SD)]
    lipsw = P.isl("lips", [ov("lip", 0, -.47, 1.02, .335, SL)], .03, soft=.012); inner = P.cut("mouth", [ov("m", 0, -.468, .78, .150, SD)], .055, soft=.012)
    tong = P.isl("tongue", [st("t", [(0, -.468, .036), (.18, -.468, .034), (.32, -.466, .012)], SL)], -.005, soft=.008)
    slit = [ball("nostril", [.125, -.205, .32], [.10, .07, .14], SD, mode="sub", mirror="x", blend=.01)]
    ball_ = ball("eyeball", [.42, .12, .10], [.44, .28, .32], SL, blend=.02, mirror="x")
    lid = P.isl("eye", [al("lid", .42, .12, .265, .160, SL, -6)], .0, soft=.012)
    groove = P.cut("eye_line", [grp("ring", [al("o", .42, .12, .205, .108, SD, -6), {**cyl("i", [.42, .122, .2], .082, 1, SD, axis="z", mirror="x"), "mode": "sub"}])], .045, soft=.008)
    isl = P.isl("inner_u", [st("ear_u", [(.33, .80, .015), (.46, .785, .035), (.57, .68, .02)], SL), st("fin_u", [(.24, -1.02, .02), (.37, -.955, .045), (.50, -.86, .03)], SL)], -.012, soft=.01)
    hole = [cyl("hole", [0, 1.02, 0], .135, 2, SD, axis="z", mode="sub", blend=.05)]
    edge = chips([([.86, .55, .22], [.12, .26, .14], [10, 42, 5]), ([-.60, 1.26, .2], [.26, .16, .16], [40, 10, 30]), ([-.86, -.6, .2], [.12, .3, .14], [5, -42, -3]), ([.35, -1.36, .22], [.34, .12, .14], [-42, 0, 8]), ([.4, -1.35, -.24], [.4, .16, .14], [40, 0, 8])], SM)
    back = [P.dome(0, SL)][:0]+[box("back_line", [0, -.12, -.27], [1.26, .10, 1.75], SM, bevel=.5, rotate=[90, 0, 0], mode="sub", blend=.03)]
    CO, r = "#a9744a", .068
    cord = [spl("loop_front", [(-.02, 1.52, .13, r), (-.03, 1.36, .30, r), (0, 1.14, .30, r), (0, 1.00, .16, r), (0, .945, 0, r), (0, 1.00, -.18, r), (0, 1.16, -.33, r), (.03, 1.38, -.30, r), (.02, 1.52, -.12, r)], CO),
            spl("knot", [(-.12, 1.50, .02, .075), (0, 1.47, .17, .080), (.13, 1.52, .03, .075), (.02, 1.60, -.15, .080), (-.13, 1.58, 0, .075), (0, 1.60, .15, .078), (.12, 1.62, .02, .06)], CO),
            spl("neck", [(-.06, 1.58, 0, r), (-.26, 1.98, .02, r), (-.46, 2.30, 0, r), (-.40, 2.56, -.02, r), (0, 2.70, 0, r), (.39, 2.55, .02, r), (.46, 2.28, 0, r), (.24, 1.96, -.02, r), (.06, 1.58, 0, r)], CO),
            spl("tail", [(.05, 1.52, .10, .058), (.20, 1.44, .22, .056), (.27, 1.26, .30, .054), (.30, 1.10, .29, .052)], CO)]
    f = dict(at=[0, .128, .03], size=.095)
    whole = grp("carving", [*slab, *forms, P.cut("ground", A, .075, soft=.014), lipsw, inner, tong, *slit, ball_, lid, groove, isl, *hole, *edge, *back], **f)
    about = ("Mass: a tall slate tablet, wider at the foot, both flanks one big arc, face slightly domed, hole at the top. Cut: the face is what stands between the sunk forms: ovoid sockets, ear, cheek and fin U forms, mouth groove; the form lines between them swell and thin as one ribbon. "
             "Added within the mass: brow, nose, eyeballs, lids and lips blended out of the skin, narrow U forms in the sunk ones. A leather cord passes through the hole, is knotted above the edge and runs on as a neck loop. Mirror x but for cord and worn edge.")
    return about, tags("pendant", ["argillite pendant", "slate pendant", "stone necklace", "amulet", "carved charm"], "held", {"Stone": {"material": "slate", "finish": ["carved", "polished"]}, "Cord": {"material": "leather"}}, depicts="face", scale=3), [L("Stone", [whole], .38), L("Cord", [grp("cord", cord, **f)], .8)]


# ---------------------------------------------------------------- house frontal pole: eagle, bear, frog
CED, CEDD, BLK, RED_, TEAL, CRM, OCH = "#9a5b34", "#3d2214", "#242424", "#a8322a", "#4d8f80", "#e3d3ae", "#cf9430"
BEAR = "#7a4527"
def pole(lite=False):
    """7.3 m high, back flat on z = -.35. Three creatures, each a log drum with its own blended head; colours tell them apart."""
    st = lambda n, pts, c, b=0, m="x", **k: spl(n, pts, c, b, **({"mirror": m} if m else {}), **k)
    aimn = lambda nn, to, k: (lambda v: v/np.linalg.norm(v))(np.array(nn)*k+np.array(to, float)*(1-k))
    # ---- frog: its belly is the doorway
    fs = [cyl("frog_log", [0, 1.15, 0], .88, 2.30, TEAL), ball("frog_head", [0, 2.28, .18], [2.16, 1.30, 1.74], TEAL, blend=.14), ball("eye_mound", [.56, 2.80, .52], [.74, .70, .74], TEAL, blend=.08, mirror="x")]
    F = Field(fs)
    p, nn = F.hit(*FR(.58, 2.86)); fe = eye(p, aimn(nn, [.30, .06, .95], .3), .235, .165, 8, TEAL, iris=.86, sink=-.02, lid=False, cream=CRM)
    mpts = [(0, 1.985), (.32, 1.985), (.62, 2.03), (.86, 2.14), (.985, 2.29)]
    fmouth = [drape(F, "frog_mouth", FR, mpts, [.085, .085, .080, .07, .045], "#1c100c", sink=.115, taper=False)]
    flip = [drape(F, "lip_up", FR, [(a, b+.13+.01*i) for i, (a, b) in enumerate(mpts[:4])]+[(1.0, 2.40)], [.075, .075, .07, .065, .05], RED_, rise=.055, taper=False),
            drape(F, "lip_low", FR, [(a, b-.13) for a, b in mpts[:4]]+[(.99, 2.18)], [.075, .075, .07, .065, .05], RED_, rise=.055, taper=False)]
    fnos = ball("frog_nostril", [.15, 2.46, 1.03], [.11, .08, .16], CEDD, mode="sub", mirror="x", blend=.015)
    hole = lambda g, d, c, **k: S("cylinder", "door", [0, .97, .3], [1.0+2*g, d, 1.54+2*g], c, axis="z", **k)
    rim = grp("door_rim", [hole(.115, .1, RED_), {**hole(0, 3, CEDD), "mode": "sub"}]); rim["children"][0]["at"] = [0, .97, .82]; rim["children"][0]["size"][1] = .24; rim["children"][0]["round"] = .15
    legs = [st("hind_leg", [(.80, .32, .05, .24), (.98, .72, .22, .26), (1.04, 1.12, .42, .20), (.98, .78, .66, .16), (.82, .36, .80, .14)], TEAL, .03),
            ball("hind_foot", [.80, .16, .92], [.44, .32, .56], TEAL, blend=.05, mirror="x"),
            st("fore_leg", [(.84, 1.84, .30, .20), (1.00, 1.60, .58, .17), (.90, 1.38, .80, .13), (.74, 1.36, .90, .11)], TEAL, .03)]
    toes = [st(f"toe{i}", [(.80+dx*.5, .15, 1.02, .085), (.80+dx, .11, 1.24, .075)], TEAL, .02) for i, dx in enumerate((-.17, 0, .17))]
    toes += [st(f"finger{i}", [(.76, 1.36, .92, .070), (.62, 1.36+dy*.6, .97, .062), (.52, 1.36+dy, .97, .066)], TEAL, .01) for i, dy in enumerate((.17, 0, -.17))]
    lo = lambda n, x, y, z, w, h, az: grp(n, [ovoid("black", [0, 0, 0], w, h, BLK, .20), ovoid("ring", [0, 0, .012], w*.70, h*.68, CRM, .20), ovoid("core", [0, 0, .024], w*.42, h*.40, RED_, .20)], at=[x, y, z], rotate=[0, az, 0], mirror="x")
    knee = [lo("knee", 1.13, 1.02, .50, .30, .30, 52)]
    frog = grp("Frog", [grp("frog_body", [*fs, *fmouth, fnos, *legs, *toes]), fe, *flip, *knee, {**hole(0, 4, CEDD), "mode": "sub"}, rim])
    # ---- bear: snout, bared teeth, paws on the frog's head
    bs = [cyl("bear_log", [0, 3.75, 0], .80, 2.40, BEAR), ball("bear_head", [0, 4.20, .16], [1.80, 1.36, 1.52], BEAR, blend=.12),
          st("bear_ridge", [(0, 4.60, .74, .12), (.32, 4.66, .72, .14), (.62, 4.55, .50, .13), (.78, 4.32, .22, .09)], BEAR, .08),
          ball("bear_socket", [.47, 4.32, .90], [.62, .42, .62], CRM, mode="sub", blend=.04, mirror="x"),
          ball("snout", [0, 3.98, .82], [.92, .70, 1.10], BEAR, blend=.08), ball("muzzle_pad", [.19, 3.96, 1.16], [.44, .40, .44], BEAR, blend=.05, mirror="x"), ball("chin", [0, 3.66, .80], [.82, .34, .86], BEAR, blend=.06)]
    B = Field(bs)
    p, nn = B.hit(*FR(.45, 4.32)); be = eye(p, aimn(nn, [.30, .0, .95], .3), .205, .130, -8, BEAR, iris=.92, sink=-.02, lid=False, cream=CRM)
    bb = drape(B, "bear_brow", FR, [(.12, 4.56), (.34, 4.63), (.58, 4.56), (.77, 4.36)], [.085, .105, .10, .06], BLK, rise=.07, taper=False)
    q = view([0, 0, .55], 60); mp = [(0, 3.785, 1.24, .080), (.24, 3.79, 1.15, .080), (.42, 3.82, .86, .075), (.50, 3.88, .62, .05)]
    bm = st("bear_mouth", mp, "#1c100c", mode="sub")
    bl = [st("bear_lip", [(0, 3.905, 1.38, .050), (.23, 3.89, 1.27, .052), (.45, 3.905, .90, .052), (.55, 3.96, .62, .045), (.565, 3.87, .56, .045), (.50, 3.735, .70, .050), (.40, 3.67, .98, .052), (.20, 3.655, 1.19, .052), (0, 3.65, 1.25, .052)], RED_)]
    teeth = [st("fang", [(.225, 3.90, 1.23, .058), (.225, 3.80, 1.23, .046), (.225, 3.71, 1.22, .020)], CRM), box("incisors", [.066, 3.845, 1.30], [.105, .11, .12], CRM, round=.4, mirror="x"),
             st("fang_low", [(.365, 3.68, 1.03, .050), (.365, 3.77, 1.04, .040), (.365, 3.85, 1.04, .018)], CRM), box("molar", [.435, 3.86, .88], [.09, .10, .12], CRM, round=.4, mirror="x")]
    nose = [grp("bear_nose", [ball("pad", [0, 4.16, 1.27], [.46, .30, .34], BLK), ball("nostril", [.11, 4.14, 1.43], [.12, .11, .14], RED_, mode="sub", mirror="x")])]
    ear = grp("bear_ear", [ball("shell", [.64, 4.86, .16], [.60, .66, .34], BEAR), ball("bowl", [.66, 4.86, .33], [.36, .42, .26], RED_, mode="sub", blend=.02)], mirror="x")
    arms = [st("bear_arm", [(.78, 3.70, -.05, .22), (.98, 3.42, .22, .21), (.92, 3.30, .60, .19), (.62, 3.38, .88, .17)], BEAR, .03), ball("paw", [.46, 3.40, .98], [.50, .40, .34], BEAR, blend=.04, mirror="x")]
    claws = [st(f"claw{i}", [(x, 3.40, 1.13, .055), (x, 3.25, 1.18, .046), (x, 3.12, 1.13, .020)], BLK) for i, x in enumerate((.30, .42, .54, .66))]
    cheek = drape(B, "bear_cheek", view([0, 0, 0], 62), [(.10, 4.10), (.22, 4.0), (.24, 3.80), (.12, 3.66)], [.035, .06, .06, .035], RED_, rise=.045, taper=False)
    bear = grp("Bear", [grp("bear_body", [*bs, bm, *arms]), ear, be, bb, *bl, *teeth, *nose, *claws, cheek])
    # ---- eagle: white head, long hooked bill, folded wings
    es = [cyl("eagle_head", [0, 6.55, 0], .70, 1.30, CRM, round=.45), st("eagle_ridge", [(0, 6.90, .60, .11), (.28, 6.96, .58, .13), (.52, 6.88, .42, .12), (.66, 6.68, .14, .08)], CRM, .08),
          ball("eagle_socket", [.42, 6.62, .74], [.62, .42, .58], "#c9b387", mode="sub", blend=.05, mirror="x")]
    body = [cyl("eagle_log", [0, 5.40, 0], .66, 1.30, CED), ball("breast", [0, 5.42, .20], [1.16, 1.36, 1.24], CED, blend=.10)]
    E, T = Field(es), Field(body)
    p, nn = E.hit(*FR(.40, 6.60)); ee = eye(p, aimn(nn, [.32, .0, .95], .3), .185, .120, -8, CRM, iris=.95, sink=-.03, lid=False, cream=OCH)
    eb = drape(E, "eagle_brow", FR, [(.08, 6.84), (.30, 6.94), (.52, 6.86), (.66, 6.66)], [.075, .10, .09, .05], BLK, rise=.08, taper=False)
    x = -.030
    bill = grp("bill", [spl("beak", [(x, 6.70, .50, .20), (x, 6.66, .86, .235), (x, 6.55, 1.18, .215), (x, 6.33, 1.42, .155), (x, 6.08, 1.48, .090), (x, 5.93, 1.44, .035)], OCH, 0, mirror="x"),
                        spl("jaw", [(x, 6.33, .50, .16), (x, 6.27, .86, .145), (x, 6.22, 1.12, .085)], OCH, 0, mirror="x"), ball("cere", [.15, 6.62, .72], [.30, .34, .40], OCH, blend=.04, mirror="x"),
                        ball("nostril", [.235, 6.62, .96], [.12, .11, .16], CEDD, mode="sub", blend=.015, mirror="x")])
    gape = drape(Field(es+bill["children"][:2]), "gape", view([0, 0, 0], 90), [(-1.14, 6.345), (-.86, 6.405), (-.55, 6.42), (-.32, 6.40), (-.16, 6.32)], [.045, .055, .06, .06, .04], RED_, rise=.03, taper=False)
    neck = cyl("neck", [0, 5.955, 0], .735, .13, BLK, round=.4)
    u = lambda n, cx, y, w=.17, h=.24: [drape(T, n, FR, ([(0, y-h), (w*.75, y-h*.68), (w, y+.02)] if cx == 0 else [(cx-w, y+.02), (cx-w*.75, y-h*.68), (cx, y-h), (cx+w*.75, y-h*.68), (cx+w, y+.02)]), .050, BLK, rise=.04, taper=False)]
    us = u("u0", 0, 5.76)+u("u1", .27, 5.50)+u("u2", 0, 5.24)+[drape(T, "heart0", FR, [(0, 5.80), (0, 5.66)], .055, RED_, rise=.035, taper=False), drape(T, "heart1", FR, [(.27, 5.54), (.27, 5.40)], .055, RED_, rise=.035, taper=False), drape(T, "heart2", FR, [(0, 5.27), (0, 5.14)], .055, RED_, rise=.035, taper=False)]
    shell = [cyl("shell", [0, 5.3, 0], .92, 3, CED)]
    sd = view([0, 0, 0], 82)
    wing = grp("wing", [spl("outline", [(.7, 5.82, .02, .34), (.7, 5.45, -.02, .37), (.7, 5.05, -.06, .32), (.7, 4.72, -.10, .20)], BLK), {**shell[0], "color": BLK, "mode": "intersect", "blend": .05}], mirror="x")
    V = Field(shell); wst = lambda n, pts, c, r: drape(V, n, sd, pts, r, c, rise=.035, taper=False)
    wings = [wing, wst("shoulder", [(-.16, 5.80), (-.05, 5.98), (.14, 5.98), (.24, 5.82), (.12, 5.70), (-.06, 5.69), (-.16, 5.80)], CRM, .042), wst("shoulder_eye", [(.0, 5.835), (.08, 5.84)], RED_, .062),
             *[wst(f"quill{i}", [(a, 5.52), (a+.01, 5.25), (a+.03, b)], c, [.035, .055, .035]) for i, (a, b, c) in enumerate(((-.18, 4.98, RED_), (.02, 4.78, CRM), (.22, 4.90, RED_)))]]
    feet = [st("shank", [(.26, 5.10, .52, .15), (.27, 4.97, .72, .13)], OCH, 0)]+[st(f"talon{i}", [(.27+dx*.5, 5.00, .74, .075), (.27+dx, 4.93, .90, .070), (.27+dx*1.1, 4.78, .93, .045), (.27+dx*1.1, 4.70, .90, .018)], OCH) for i, dx in enumerate((-.13, .0, .13))]
    eagle = grp("Eagle", [grp("eagle_body", body), grp("eagle_head", es), neck, *us, *wings, *feet, ee, eb, bill, gape])
    back = [box("flat_back", [0, 4, -2.35], [6, 12, 4], CEDD, mode="sub"), box("back_hollow", [0, 4.55, -.42], [.92, 4.7, .52], CEDD, round=.5, mode="sub")]
    if lite:      # for the house front: the same figures without the smallest parts
        drop = {"core", "ring", "black", "heart0", "heart1", "heart2", "molar", "fang_low", "bear_cheek", "muzzle_pad", "cere", "frog_nostril", "quill0", "quill2", "back_hollow", "eagle_ridge", "bear_ridge", "claw1", "claw3"}
        prune = lambda xs: [({**x, "children": k} if "children" in x else x) for x in xs if x["name"] not in drop for k in [prune(x.get("children", []))] if k or "children" not in x]
        return [grp("Pole", prune([frog, bear, eagle, *back]))]
    return [grp("Pole", [frog, bear, eagle, *back])]
def pole_frontal():
    about = ("Mass: one cedar log, its back hewn flat and hollowed. Three creatures, each a drum of the log with a head of its own blended in: white-headed eagle with a long hooked bill and black folded wings, dark bear with ears, snout and bared teeth, green frog with bulging eyes and a mouth from side to side. "
             "Cut: the frog's belly is the oval door hole right through the log; eye sockets, mouths, nostrils, ear bowls. Added: terraced eyes, lips, brows, feathers draped on the surface, limbs that lock the figures together: talons on the bear, paws on the frog, frog fingers on the red door rim. Mirror x.")
    return about, tags("totem_pole", ["house frontal pole", "totem", "carved pole", "entrance pole", "eagle bear frog pole", "door pole"], "ground", {"Wood": {"material": "cedar", "finish": ["carved", "painted"]}}, depicts="eagle"), [L("Wood", pole(), .65)]


# ---------------------------------------------------------------- plank house
def house_plank():
    W, WD, WR, WR2, LG = "#99683f", "#3a2417", "#867767", "#746556", "#7c4f2e"
    X, Z, EV, AP = 3.9, 3.1, 2.70, 4.30; A = math.degrees(math.atan2(AP-EV, X)); rn = random.Random(4)
    under = grp("under_roof", [grp("half", [box("h", [0, 5, 0], [20, 10, 30], W)], at=[0, AP, 0], rotate=[0, 0, -A], mirror=None)], mirror="x", mode="sub")
    cutA = lambda s: grp(f"roof_cut{s}", [box("h", [0, 5, 0], [20, 10, 30], W)], at=[0, AP, 0], rotate=[0, 0, s*A], mode="sub")
    door = lambda c: S("cylinder", "doorway", [0, .83, Z], [.90, 2.2, 1.36], c, axis="z", mode="sub")
    lines = lambda c, **k: box("board_lines", [0, 2.2, 0], [.02, 6, 9], c, repeat=lin(13, 1, 1, .60, 0, 0), **k)
    body = grp("walls", [box("mass", [0, 2.2, 0], [2*X, 4.4, 2*Z], W), cutA(1), cutA(-1), lines(WD, mode="seam", blend=.042), box("side_lines", [0, 1.35, 0], [9, 6, .02], WD, repeat=lin(1, 1, 9, 0, 0, .66), mode="seam", blend=.042), door(WD)])
    posts = [box("corner_post", [X-.16, EV/2-.02, Z-.14], [.56, EV+.0, .56], LG, round=.12, mirror="xz"), box("front_sill", [2.38, .17, Z], [2.7, .34, .30], LG, round=.15, mirror="xz"), box("side_sill", [X, .17, 0], [.30, .34, 5.6], LG, round=.15, mirror="x"),
             box("back_post", [1.35, 1.7, -Z], [.36, 3.4, .26], LG, round=.12, mirror="x"), box("side_post", [X, 1.25, 1.05], [.24, 2.5, .34], LG, round=.12, mirror="xz")]
    beams = [grp("ridge_beam", [cyl("log", [1.42, AP-1.42*sind(A)/cosd(A)-.33, 0], .27, 7.7, LG, axis="z", round=.12), cyl("end_ring", [1.42, AP-1.42*sind(A)/cosd(A)-.33, 3.90], .17, .2, WD, axis="z", mode="seam", blend=.02)], mirror="x"),
             cyl("eave_beam", [X-.05, EV-.10, 0], .20, 7.5, LG, axis="z", round=.12, mirror="x")]
    run = X/cosd(A)+.42
    barge = grp("bargeboard", [grp("turned", [box("board", [run/2+.1, -.20, 3.50], [run+.16, .40, .13], LG, round=.12), box("groove", [run/2+.1, -.29, 3.57], [run-.5, .035, .03], WD, mode="sub")], at=[0, AP, 0], rotate=[0, 0, -A])], mirror="xz")
    # roof: under planks and wider cover planks, laid down the slope; two weight poles and stones
    ro = [box("under_plank", [run/2, .04, 0], [run, .09, .52], WR2, round=.1, repeat=lin(1, 1, 11, 0, 0, .66)), box("cover_plank", [run/2-.02, .12, 0], [run-.10, .09, .42], WR, round=.12, repeat=lin(1, 1, 12, 0, 0, .66)),
          *[box(f"loose{i}", [px, .185, pz], [ln, .07, .40], c, round=.15, rotate=[0, a, 0]) for i, (px, pz, ln, a, c) in enumerate(((3.1, 1.32, 2.6, 2, "#94836f"), (1.55, -1.32, 2.4, -2, "#94836f"), (3.3, -2.64, 2.0, 1, WR2)))],
          cyl("weight_pole", [1.35, .235, 0], .075, 7.1, LG, axis="z", round=.3), cyl("weight_pole2", [3.35, .255, 0], .075, 6.9, LG, axis="z", round=.3)]
    roof = [grp("Roof", [grp("turned", ro, at=[0, AP, 0], rotate=[0, 0, -A])], mirror="x"), box("ridge_plank", [.10, AP+.17, 0], [.56, .09, 7.25], WR, round=.15, rotate=[0, 0, -8]), box("ridge_plank2", [-.14, AP+.12, 0], [.50, .09, 7.2], WR2, round=.15, rotate=[0, 0, 12])]
    hx, hz = 1.15, -.55; hy = AP-hx*sind(A)/cosd(A)+.18
    hatch = grp("Smoke_hole", [box("frame", [0, .04, 0], [1.05, .34, 1.15], LG, round=.1), box("hole", [0, .2, 0], [.76, .5, .86], WD, mode="sub"), box("shield", [-.52, .42, 0], [.09, .98, 1.32], WR, round=.15, rotate=[0, 0, -24]), rod("prop", [-.40, .55, .3], [.42, .1, .3], .04, LG)], at=[hx, hy, hz], rotate=[0, 0, -A])
    stones = []
    for i, (u, z, s) in enumerate(((1.62, 2.55, 1.0), (1.60, .75, .85), (3.62, 1.75, 1.05), (3.60, -.45, .9), (3.62, -2.3, 1.0))):
        for m in (1, -1):
            sx = m*(u*cosd(A)); y = AP-u*sind(A)+.32; zz = z*m*(1 if i % 2 else -1)+.1*m
            if m == 1 and abs(zz-hz) < .8 and u < 2: zz += 1.2
            stones.append(box(f"stone{i}{m}", [sx, y, zz], [.42*s, .27*s, .50*s], ("#8f8d84", "#7d7b73")[i % 2], round=.62, rotate=[rn.uniform(-9, 9), rn.uniform(0, 90), -m*A]))
    deck = [box("deck_board", [0, .11, 0], [3.3, .10, .27], WR, round=.12)]
    deck = [grp("deck", [box("deck_board", [0, .115, 0], [3.3, .10, .28], WR, round=.12)], at=[0, 0, 4.32], repeat=lin(1, 1, 4, 0, 0, .31)), box("deck_joist", [1.2, .05, 4.25], [.20, .10, 1.45], LG, mirror="x")]
    # the crest front: a raven on each side of the pole
    st = lambda n, pts, c: spl(n, [(x, y, Z+.02, r) for x, y, r in pts], c, mirror="x")
    slab = lambda h, c: box("skin", [0, 2, Z+h/2-.05], [6.66, 4, h+.10], c, mode="intersect")
    ov = lambda n, x, y, w, h, c, tl=0: ovoid(n, [x, y, Z], w, h, c, .4, (0, 0, tl), mirror="x")
    row = lambda n, pts, c: grp(n, [grp("f", [spl("f", [(x, y, Z+.02, r) for x, y, r in pts], c)], at=[2.60, 0, 0], repeat=lin(4, 1, 1, .43, 0, 0))], mirror="x")
    black = [st("brow", [(1.62, 2.44, .06), (1.86, 2.66, .12), (2.30, 2.70, .14), (2.72, 2.50, .12), (2.94, 2.16, .09), (2.86, 1.88, .05)], BLK), st("beak", [(1.84, 2.31, .09), (1.54, 2.32, .14), (1.27, 2.22, .12), (1.12, 2.00, .08), (1.12, 1.80, .03)], BLK),
             st("jaw", [(2.72, 1.80, .05), (2.34, 1.80, .09), (1.92, 1.88, .09), (1.60, 1.92, .075), (1.36, 1.90, .04)], BLK), st("crest", [(1.22, 2.66, .04), (1.27, 2.95, .08), (1.50, 3.10, .10), (1.80, 2.98, .06)], BLK),
             ov("wing_field", 2.92, 1.36, .86, .60, BLK, -4), st("wing_arm", [(1.86, 1.52, .05), (2.10, 1.36, .09), (2.45, 1.20, .10), (2.70, 1.16, .08)], BLK), st("leg", [(1.74, 1.58, .07), (1.50, 1.38, .10), (1.34, 1.08, .085)], BLK),
             *[st(f"claw{i}", [(1.34, 1.05, .08), (a, .84, .065), (b, c, .03)], BLK) for i, (a, b, c) in enumerate(((1.16, 1.10, .60), (1.38, 1.36, .52), (1.58, 1.62, .62)))], row("feathers", [(-.135, 1.00, .045), (-.125, .66, .055), (0, .50, .065), (.125, .66, .055), (.135, 1.00, .045)], BLK)]
    red = [st("mouth", [(1.40, 2.06, .030), (1.66, 2.10, .055), (1.96, 2.08, .045)], RED_), st("crest_red", [(1.42, 2.72, .03), (1.52, 2.90, .06), (1.70, 2.84, .035)], RED_), row("feather_red", [(0, 1.06, .035), (0, .86, .060), (0, .70, .045)], RED_),
           ov("wing_red", 2.92, 1.36, .62, .40, RED_, -4), st("tail", [(3.16, 2.16, .03), (3.22, 1.92, .055), (3.20, 1.74, .03)], RED_)]
    eyes = [ov("eye_field", 2.30, 2.22, .74, .48, TEAL, -4), ov("eye_white", 2.30, 2.215, .56, .32, CRM, -4), ov("iris", 2.29, 2.23, .30, .27, BLK, -4), ov("wing_cream", 2.92, 1.365, .40, .25, CRM, -4), ov("wing_iris", 2.92, 1.375, .20, .15, BLK, -4)]
    lay = lambda n, kids, h, c: grp(n, [grp("shapes", kids), slab(h, c)])
    paintg = grp("Crest_front", [lay("black", black, .040, BLK), lay("red", red, .055, RED_), lay("field", eyes[:1], .050, TEAL), lay("white", [eyes[1], eyes[3]], .068, CRM), lay("iris", [eyes[2], eyes[4]], .080, BLK), box("joints", [0, 2, Z+.12], [.045, 5, .22], WD, repeat=lin(13, 1, 1, .60, 0, 0), mode="sub")])
    P = grp("Frontal", pole(True), at=[0, .10, Z+.30], size=.80)
    about = ("Mass: one broad house block cut by two roof planes; vertical split planks are seams. Cut: the oval doorway through pole and wall, smoke hole. Repeats: under and cover planks laid down the slope, board joints, deck boards, feathers. "
             "Added: corner and side posts, sills, twin ridge beams whose log ends show under the bargeboards, weight poles and stones on the roof, tilted smoke shield, a frontal pole of eagle, bear and frog with the door in the frog. Crest front: a raven on each side of the pole as thin relief in black, red and teal, clipped to one slab per colour. Mirror x but for hatch and stones.")
    C = {"material": "cedar"}
    return about, tags("house", ["plank house", "longhouse", "clan house", "cedar house", "big house", "totem house"], "ground", {"Wood": {**C, "hollow": True}, "Wood_painted": {**C, "finish": ["carved", "painted"]}, "Stone": {"material": "stone"}}, setting=["town"],
                       sockets={"smoke": {"for": "smoke", "at": R([hx+.05, hy+.25, hz]), "size": .7}}), \
        [L("Wood", [body, *posts, *beams, barge, *roof, hatch, *deck], .85), L("Wood_painted", [paintg, P], .65), L("Stone", stones, .9)]


# ---------------------------------------------------------------- mud buildings
MUD, MUDD, MUDL = "#c08d55", "#5a3b20", "#cc9b62"
PALM, PALMD, PALML = "#6b4a2e", "#3f2918", "#85613c"
def granary_dogon():
    rn = random.Random(11); Q = .86; H0, H1 = .56, 2.92; hw = .92
    b = [box("walls", [0, (H0+H1)/2, 0], [2*hw, H1-H0, 2*hw], MUD, round=.24, cone=.10)]
    b += [spl(f"corner{i}", [(sx*.80, .66, sz*.80, .20), (sx*.785, 1.6, sz*.785, .17), (sx*.75, 2.85, sz*.75, .16)], MUD, .10) for i, (sx, sz) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1)))]
    b += [ball("skirt", [.05, .72, .0], [2.12, .50, 2.06], MUD, blend=.14), ball("bulge1", [.80, 1.3, .1], [.42, 1.2, 1.2], MUD, blend=.2), ball("bulge2", [-.78, 1.9, -.2], [.42, 1.1, 1.2], MUD, blend=.2), ball("bulge3", [.1, 1.5, -.82], [1.3, 1.3, .38], MUD, blend=.2), ball("bulge4", [-.2, 1.05, .82], [1.2, .7, .36], MUD, blend=.16)]
    b += [box("ledge", [0, 1.42, 0], [2.02, .13, 2.00], MUDL, round=.8, blend=.05, rotate=[0, 0, 1.2])]
    nic = lambda n, axis: grp(n, [box("n", [0, 0, 0], [.26, .44, .30], MUDD, round=.35)], at=[0, 1.02, 0], mode="sub", blend=.05)
    b += [grp("niches", [grp("row", [box("niche", [0, 1.04, .98], [.25, .40, .32], "#8f6236", round=.4)], repeat=lin(3, 1, 1, .47, 0, 0))], mode="sub", blend=.04, mirror="z"),
          grp("niches_side", [grp("row", [box("niche", [.99, 1.04, 0], [.32, .40, .25], "#8f6236", round=.4)], repeat=lin(1, 1, 3, 0, 0, .47))], mode="sub", blend=.04, mirror="x"),
          grp("knobs", [grp("row", [ball("knob", [0, 2.62, .84], [.17, .17, .26], MUDL)], repeat=lin(5, 1, 1, .29, 0, 0))], blend=.04, mirror="z"),
          grp("vents", [box("vent", [.90, 2.1, 0], [.5, .17, .17], MUDD, rotate=[45, 0, 0])], mode="sub", mirror="x", blend=.02)]
    dy, dz = 1.98, .885
    b += [box("door_surround", [.02, dy, dz-.06], [.98, 1.02, .22], MUDL, round=.5, blend=.08), box("door_hole", [.02, dy, dz+.05], [.62, .72, .44], MUDD, round=.1, mode="sub")]
    mud = [grp("Tower", b)]
    # stones and joists
    st = []
    for i, (x, z, w, h, d) in enumerate(((.78, .78, .62, .50, .58), (-.80, .76, .56, .48, .66), (.80, -.78, .60, .50, .60), (-.76, -.80, .64, .46, .56), (0, .86, .50, .46, .46), (.05, -.86, .52, .46, .48), (.90, 0, .46, .46, .52), (-.90, -.04, .48, .48, .50))):
        st.append(grp(f"rock{i}", [box("rock", [0, 0, 0], [w, h, d], ("#8c857a", "#7b7469", "#978f82")[i % 3], round=.30), grp("plane", [box("p", [1+w*.40, 0, 0], [2, 2, 2], "#7b7469")], mode="sub", rotate=[0, rn.uniform(-25, 25), 38+rn.uniform(-10, 10)]), grp("plane2", [box("p", [0, 0, 1+d*.43], [2, 2, 2], "#8c857a")], mode="sub", rotate=[-16, rn.uniform(-28, 28), 0])], at=[x, h/2-.02, z], rotate=[0, rn.uniform(-25, 25), 0]))
    logs = [S("cylinder", "joist", [0, .53, 0], [.15, 2.32, .15], PALM, axis="z", round=.2, repeat=lin(3, 1, 1, .72, 0, 0)), S("cylinder", "joist_b", [0, .55, .0], [.13, 2.18, .13], PALML, axis="z", round=.2, repeat=lin(2, 1, 1, .72, 0, 0)), cyl("bearer", [0, .47, .72], .085, 2.36, PALM, axis="x", round=.2, mirror="z")]
    # beam ends under the hat
    logs += [S("cylinder", "stick", [0, 2.40, 0], [.085, 2.12, .085], PALM, axis="x", round=.3, repeat=lin(1, 1, 3, 0, 0, .52)), S("cylinder", "stick_z", [0, 2.86, 0], [.10, 2.25, .10], PALM, axis="z", round=.3, repeat=lin(4, 1, 1, .46, 0, 0))]
    # door: frame, leaf with a row of ancestors, lock
    f = [box("lintel", [.02, dy+.40, dz+.05], [.90, .13, .24], PALM, round=.2), box("sill", [.02, dy-.39, dz+.06], [.84, .10, .26], PALM, round=.2), box("jamb", [.33, 0, 0], [.10, .74, .20], PALM, round=.2, mirror="x")]
    f[2] = grp("jambs", [f[2]], at=[.02, dy, dz+.04])
    fig = grp("ancestor", [box("body", [0, -.03, 0], [.046, .13, .05], PALML, round=.3), ball("head", [0, .075, .01], [.055, .075, .06], PALML), grp("limbs", [rod("arm", [.018, .03, 0], [.050, .115, 0], .0125, PALML), rod("leg", [.014, -.08, 0], [.030, -.135, 0], .0145, PALML)], mirror="x")])
    leaf = [box("leaf", [0, 0, 0], [.55, .67, .06], "#8a5a34", round=.08), box("plank_line", [.06, 0, .03], [.012, 1, .02], PALMD, mode="sub"), box("panel", [0, .165, .035], [.45, .27, .03], PALMD, mode="sub", round=.1), box("panel2", [0, -.17, .035], [.45, .25, .03], PALMD, mode="sub", round=.1),
            grp("figures", [fig], at=[0, .165, .028], repeat=lin(4, 1, 1, .112, 0, 0)), grp("zigzag", [box("tooth", [0, 0, 0], [.062, .062, .04], PALML, rotate=[0, 0, 45])], at=[0, -.17, .025], repeat=lin(5, 3, 1, .088, .088, 0)),
            box("lock", [-.19, .0, .06], [.10, .22, .09], PALM, round=.2), box("bolt", [-.225, .0, .085], [.22, .045, .045], PALML, round=.2)]
    door = [grp("Door", leaf, at=[.02, dy, dz+.01])]
    # notched log ladder with a forked top
    a, c = np.array([-.86, .0, 1.92]), np.array([-.66, 1.80, 1.02]); u = c-a; ln = float(np.linalg.norm(u)); pitch = math.degrees(math.atan2(a[2]-c[2], c[1]-a[1]))
    lad = grp("Ladder", [spl("trunk", [(0, -.02, 0, .125), (.01, ln*.5, 0, .115), (0, ln*.93, 0, .110)], PALML), spl("fork", [(0, ln*.86, 0, .10), (.09, ln*1.04, 0, .075), (.17, ln*1.26, .0, .055)], PALML, .03), spl("fork2", [(0, ln*.86, 0, .10), (-.09, ln*1.04, 0, .070), (-.15, ln*1.20, .0, .055)], PALML, .03),
                         grp("notches", [box("notch", [0, .03, .115], [.5, .12, .13], PALM, rotate=[-32, 0, 0])], at=[0, ln*.47, 0], repeat=lin(1, 6, 1, 0, .28, 0), mode="sub"), box("foot", [0, -.54, 0], [2, 1, 2], PALML, mode="sub", rotate=[pitch, 0, 0])], at=R(a), rotate=[-pitch, 0, -3])
    # thatched hat: four lifted courses, combed, ragged
    T1, T2, TD = "#cba862", "#b8924e", "#86672f"
    cs = []
    for i, (y, r0, r1, h) in enumerate(((0, 1.52, 1.02, .52), (.36, 1.20, .72, .50), (.70, .88, .42, .50), (1.04, .56, .16, .52))):
        cs.append(lathe(f"course{i}", [.02*i, y+h/2, 0], [[r0-.16, -h/2-.05], [r0-.02, -h/2-.02], [r0, -h/2+.05], [(r0+r1)/2+.05, 0], [r1+.03, h/2-.03], [r1*.5, h/2]], T1 if i % 2 == 0 else "#c19c57"))
    hat = [grp("cone", [*cs, grp("comb", [box("line", [0, .7, 0], [.02, 3, 1.5], TD)], repeat=rad(19, .8), mode="seam", blend=.022, chamfer=True), grp("comb2", [box("line", [0, .7, 0], [.02, 3, 1.5], TD)], at=[.03, 0, .02], rotate=[0, 7, 0], repeat=rad(11, .8), mode="seam", blend=.030, chamfer=True),
                         grp("ragged", [box("bite", [0, 0, 0], [.07, .30, .13], T2, rotate=[0, 28, 0])], at=[0, -.05, 0], repeat=rad(19, 1.53), mode="sub"), grp("ragged2", [box("bite", [0, 0, 0], [.05, .26, .20], T2, rotate=[0, -25, 0])], at=[.03, -.03, .03], rotate=[0, 6, 0], repeat=rad(11, 1.50), mode="sub")]),
           spl("tip", [(.05, 1.40, 0, .19), (.06, 1.62, .0, .115), (.09, 1.80, .02, .13), (.16, 1.96, .03, .07)], T2), lathe("under", [0, -.02, 0], [[1.0, -.16], [1.25, -.06], [1.3, .06]], TD)]
    pl = dict(at=[0, 2.93, 0], rotate=[1.5, 0, -2.5])
    thatch = [grp("Hat", hat, **pl)]
    rope = [grp("Ties", [cyl("tie", [.06, 1.60, 0], .150, .12, "#8e6d3c", round=.6), cyl("tie2", [.03, 1.02, 0], .60, .06, "#8e6d3c", round=.7)], **pl)]
    about = ("Mass: a tapering mud block with swollen corners and bulging walls blended in, on a floor of joists laid over eight field stones. Cut: a row of niches on all four sides, the high door hole, vents; the stones are cut by tilted planes. Repeats: niches, mud knobs, joists, stick ends, four ancestors on the door leaf. "
             "Added: mud surround, door frame, carved leaf with lock and bolt, a notched log ladder with a forked top; the hat is four lifted thatch courses turned on a lathe, combed by radial seams, bitten along the eave, tied to a topknot and set on a little askew. Not symmetric on purpose.")
    LU = {"material": "lumber"}
    return about, tags("granary", ["mud granary", "dogon granary", "grain store", "thatched hut", "mud tower", "storehouse"], "ground",
                       {"Adobe": {"material": "adobe", "hollow": True, "condition": ["weathered"]}, "Stone": {"material": "stone"}, "Wood": {"material": "log"}, "Wood_door": {**LU, "finish": ["carved"]}, "Wood_ladder": {"material": "log"}, "Thatch": {"material": "thatch", "hollow": True}, "Rope": {"material": "rope", "hollow": True}},
                       setting=["farm"], parts={"door": {"layers": ["Wood_door"], "joint": "hinge", "pivot": R([.29*Q, dy*Q, (dz+.01)*Q]), "axis": [0, 1, 0]}, "ladder": {"layers": ["Wood_ladder"], "joint": "loose"}}), \
        [L(n, [grp("real_size", k, size=Q)], q) for n, k, q in (("Adobe", mud, .95), ("Stone", st, .9), ("Wood", [*logs, *f], .85), ("Wood_door", door, .75), ("Wood_ladder", [lad], .85), ("Thatch", thatch, .95), ("Rope", rope, .9))]

def mosque_tower():
    # half sizes of the core at height y: 1.55 -> .98 in x, 1.40 -> .885 in z over 6.2 m
    H = 6.2; hx = lambda y: 1.55-.57*y/H; hz = lambda y: 1.40-.515*y/H
    m = [box("core", [0, H/2, 0], [3.10, H, 2.80], MUD, round=.14, cone=.368)]
    rib = lambda n, x, z, top, r0, r1, mir, out=.0: spl(n, [(x*(hx(y)+out), y, z*(hz(y)+out), r0+(r1-r0)*y/top) for y in (-.3, 2.6, 5.5)]+[(x*(hx(6.0)-.02), top-.45, z*(hz(6.0)-.02), r1*.92), (x*(hx(6.0)-.02), top, z*(hz(6.0)-.02), r1*.42)], MUD, .10, mirror=mir)
    m += [rib("corner_rib", .90, .90, 7.05, .36, .235, "xz"), rib("front_rib", .36, 1.0, 6.80, .27, .185, "xz"), rib("side_rib", 1.0, 0, 6.85, .34, .215, "x")]
    m += [lathe("crown", [0, 6.72, 0], [[.80, -.75], [.70, -.40], [.52, 0], [.36, .40], [.23, .75], [.12, .98], [0, 1.06]], MUD), ]
    m[-1]["blend"] = .16
    m += [box("footing", [0, .16, 0], [3.75, .56, 3.45], MUDL, round=.55, blend=.16), ball("foot_bulge", [1.3, .25, 1.3], [1.15, .75, 1.15], MUD, blend=.2), ball("foot_bulge2", [-1.45, .3, -.6], [1.2, 1.1, 1.9], MUD, blend=.2), ball("bulge_side", [1.36, 2.0, -.62], [.7, 1.7, 1.1], MUD, blend=.25), ball("bulge_front", [-.85, 3.1, 1.10], [.9, 1.3, .55], MUD, blend=.22), ball("bulge_back", [.5, 2.4, -1.18], [1.5, 1.9, .6], MUD, blend=.25)]
    m += [box("band", [0, y, 0], [2*hx(y)+.16, .17, 2*hz(y)+.16], MUDL, round=.8, blend=.06, rotate=[0, 0, t]) for y, t in ((2.62, .8), (5.62, -.6))]
    # doorway in a pointed niche, slit windows, a frieze of pointed holes
    m += [grp("portal", [box("surround", [0, 1.02, 1.40], [1.24, 2.10, .50], MUDL, round=.4), spl("gable", [(.50, 1.95, 1.40, .15), (.26, 2.26, 1.38, .15), (0, 2.52, 1.36, .15)], MUDL, .06, mirror="x")], blend=.08)]
    dz = 1.40
    m += [grp("door_niche", [box("hole", [0, .98, dz+.05], [.80, 1.74, .86], MUDD, round=.12), box("point", [0, 1.84, dz+.05], [.566, .566, .86], MUDD, rotate=[0, 0, 45])], mode="sub", blend=.03),
          grp("slits", [grp("tilt", [box("slit", [0, 0, 0], [.19, .56, .9], MUDD, round=.3)], at=[0, 3.42, hz(3.4)])], mode="sub", blend=.03, mirror="z"),
          grp("slits_side", [box("slit", [hx(3.2), 3.2, .62], [.8, .50, .18], MUDD, round=.3, mirror="z")], mode="sub", blend=.03, mirror="x"),
          grp("frieze", [grp("one", [box("hole", [0, 5.36, .97], [.17, .17, .46], MUDD, rotate=[0, 0, 45])], repeat=lin(3, 1, 1, .20, 0, 0))], mode="sub", blend=.015, mirror="z"),
          grp("frieze_side", [grp("one", [box("hole", [1.08, 5.36, .47], [.46, .17, .17], MUDD, rotate=[45, 0, 0])])], mode="sub", blend=.015, mirror="xz")]
    m += [box("step", [0, .10, 2.02], [1.70, .32, .70], MUDL, round=.45, blend=.06), box("step2", [.05, .03, 2.42], [2.2, .20, .60], MUDL, round=.45, blend=.05)]
    m += [box("ground", [0, -2, 0], [20, 4, 20], MUD, mode="sub")]
    # palm beams: each stick runs right through the tower, so its two ends match; rows step in as the walls do
    w = []
    for i, y in enumerate((1.98, 3.02, 4.00, 4.90)):
        lz, lx = 2*(hz(y)+.66), 2*(hx(y)+.66); px = 2*hx(y)/4.4; pz = 2*hz(y)/3.6; c = (PALM, PALML)[i % 2]
        if i: w.append(S("cylinder", f"beam_z{i}", [0, y, 0], [.19, lz, .19], c, axis="z", round=.2, repeat=lin(4, 1, 1, px, 0, 0)))
        else: w.append(cyl("beam_z0", [1.02, y, 0], .095, lz, c, axis="z", round=.2, mirror="x"))
        w.append(S("cylinder", f"beam_zb{i}", [.0, y+.16, 0], [.15, lz-.26, .15], PALMD if i % 2 else "#77543a", axis="z", round=.2, repeat=lin(4, 1, 1, px, 0, 0)) if i else cyl("beam_zb0", [1.04, y+.16, 0], .075, lz-.26, PALMD, axis="z", round=.2, mirror="x"))
        w += [S("cylinder", f"beam_x{i}", [0, y+.04, 0], [.19, lx, .19], c, axis="x", round=.2, repeat=lin(1, 1, 4, 0, 0, pz)), S("cylinder", f"beam_xb{i}", [0, y-.12, 0], [.15, lx-.26, .15], PALMD if i % 2 else "#77543a", axis="x", round=.2, repeat=lin(1, 1, 4, 0, 0, pz))]
    w += [cyl("crown_stick", [0, 6.74, 0], .06, 1.7, PALM, axis="x", round=.2), cyl("crown_stick_z", [0, 6.92, 0], .06, 1.6, PALM, axis="z", round=.2), rod("finial_pole", [0, 7.6, 0], [0, 8.02, 0], .05, PALM)]
    w += [box("lintel", [0, 1.80, dz+.0], [.98, .13, .30], PALM, round=.2), box("jamb", [.36, .95, dz-.06], [.10, 1.66, .16], PALM, round=.15, mirror="x")]
    leaf = [grp("Door", [box("leaf", [0, .94, dz-.12], [.66, 1.62, .08], "#8a5a34", round=.05), box("plank_line", [0, .94, dz-.08], [.014, 3, .03], PALMD, mode="sub", repeat=lin(3, 1, 1, .17, 0, 0)), box("batten", [0, .94, dz-.07], [.62, .11, .06], PALM, round=.15, repeat=lin(1, 3, 1, 0, .56, 0))])]
    iron = [ball("studs", [0, .94, dz-.035], [.055, .055, .05], "#565a5f", repeat=lin(4, 3, 1, .17, .56, 0)), grp("ring", [cyl("o", [-.22, 1.20, dz-.055], .070, .035, "#565a5f", axis="z"), cyl("i", [-.22, 1.20, dz-.055], .040, .2, "#565a5f", axis="z", mode="sub")])]
    egg = [ball("egg", [0, 8.06, 0], [.25, .32, .25], "#efe6d0")]
    about = ("Mass: a four-sided mud core that narrows upward, wrapped in buttress ribs that are single tapering strokes from the footing to rounded pinnacles, a steep crown turned on a lathe, all blended like wet mud; the footing and walls bulge unevenly. Cut: pointed door niche, slit windows, a frieze of diamond holes. "
             "Repeats: palm beams in pairs run right through the tower in four rows each way, rows step in with the walls. Added: ledges, gabled door surround, plank door with studs, steps, an egg on the finial. Mirrored ribs, uneven bulges.")
    return about, tags("tower", ["mud tower", "minaret", "mud mosque", "adobe tower", "sahel tower", "earth tower"], "ground",
                       {"Adobe": {"material": "adobe", "hollow": True, "condition": ["weathered"]}, "Wood": {"material": "log"}, "Wood_door": {"material": "lumber"}, "Metal_door": {"material": "iron"}, "Shell": {"material": "shell"}}, setting=["town"],
                       parts={"door": {"layers": ["Wood_door", "Metal_door"], "joint": "hinge", "pivot": R([.33, .94, dz-.12]), "axis": [0, 1, 0]}}), \
        [L("Adobe", [grp("Tower", m)], .95), L("Wood", w, .85), L("Wood_door", leaf, .8), L("Metal_door", iron, .6, .8), L("Shell", egg, .5)]


FN, AF = "first_nations/", "african/"
TYPES = {"panel_argillite": FN+"props/decor", "pendant_argillite": FN+"props/jewellery", "house_plank": FN+"architecture/buildings", "pole_frontal": FN+"architecture/posts",
         "granary_dogon": AF+"architecture/buildings", "mosque_tower": AF+"architecture/buildings"}

if __name__ == "__main__":
    memo = ROOT / "_scratch/he19/numbers.json"; memo.parent.mkdir(parents=True, exist_ok=True)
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
