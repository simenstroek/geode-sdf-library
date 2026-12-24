"""EX03: Norse food, furniture and yard pieces; Maori food, clothing, toys, tools, tree fern.  python tools/designs/ex03.py [type ...]"""
import json, math, pathlib, random, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L, almond
from he01 import R, spl, euler, frame, curve as curve3
from he14 import braid
from he16 import up

W, WL, WD, WP = "#7a4a2c", "#a06a3e", "#4a2f20", "#b98d5a"
STRAW, STRAW_D, RED = "#d2b266", "#9c7c3a", "#a63a2b"
IRON, IRON_D, BONE, DARK = "#62676d", "#44484d", "#e2d6b8", "#2b2622"
STONE, STONE_L, STONE_D = "#8f8d84", "#a3a096", "#6c6c66"

def shift(x, d):
    y = dict(x); m = lambda v: [round(v[0]+d[0], 4), round(v[1]+d[1], 4), round(v[2]+d[2], 4)]
    if "at" in y: y["at"] = m(y["at"])
    if "points" in y: y["points"] = [[*m(p), p[3]] for p in y["points"]]
    return y
def M(m, **k): return {"material": m, **k}
def tags(is_, aka, layers, mount="ground", **k): return {"schema": 1, "is": is_, "aka": aka, "mount": mount, "layers": layers, **k}
def V(*a): return np.array(a, float)
def rod(n, a, b, r, c, **k): return {"name": n, "brush": "cylinder", "from": R(a), "to": R(b), "radius": round(r, 4), "color": c, "blend": 0, "round": k.pop("round", 0), **k}
def sp(n, pts, c, blend=0, **k): return spl(n, pts, c, blend, **k)
def aim(d, up=(0, 0, 1)):
    """Euler angles that turn local y along d."""
    y = V(*d)/np.linalg.norm(d); u = V(*up)
    if abs(u@y) > .95: u = V(1, 0, 0)
    z = u-y*(u@y); z /= np.linalg.norm(z)
    return euler(np.column_stack([np.cross(y, z), y, z]))
def along(n, a, b, kids, **k):
    """Group whose local y runs from a to b, origin midway."""
    a, b = V(*a), V(*b); return grp(n, kids, at=R((a+b)/2), rotate=aim(b-a), **k)
def chunk(n, at, size, c, rn, cuts=7, round_=.25, rot=0, **k):
    """A rough stone: a rounded block with tilted planes cut off on all sides."""
    h = V(*size)/2
    kids = [box("core", [0, 0, 0], size, c, round=round_)]
    dirs = [(1, .2, .4), (-1, .3, .2), (.3, 1, -.3), (-.4, .8, .5), (.2, .3, 1), (-.3, .1, -1), (.8, .6, -.6), (-.8, .5, -.5), (.7, -.1, .8), (-.7, .9, .1)]
    for i in range(cuts):
        d = V(*dirs[i % len(dirs)])+V(*[rn.uniform(-.25, .25) for _ in range(3)]); d /= np.linalg.norm(d)
        dist = float(np.linalg.norm(h*d))*rn.uniform(.82, .98); B = 1.25*float(max(size)); T_ = .4*float(max(size))
        kids.append(box(f"plane{i}", R(d*(dist+T_/2)), [B, B, T_], c, mode="sub", rotate=frame(d, (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0))))
    return grp(n, kids, at=R(at), rotate=[0, rot, 0], **k)
def prism(n, pts, t, c, y=0, **k):
    """Convex flat plate facing +z from its corner points (x, y), thickness t."""
    cx = sum(p[0] for p in pts)/len(pts); cy = sum(p[1] for p in pts)/len(pts); B = 2.1*max(max(abs(p[0]-cx), abs(p[1]-cy)) for p in pts)+.004
    kids = [box("blank", [cx, cy, 0], [B, B, t], c)]
    for i, a in enumerate(pts):
        b = pts[(i+1) % len(pts)]; d = V(b[0]-a[0], b[1]-a[1]); d /= np.linalg.norm(d); nn = V(d[1], -d[0])
        if nn@V(a[0]-cx, a[1]-cy) < 0: nn = -nn
        m = V((a[0]+b[0])/2, (a[1]+b[1])/2)+nn*B*.4
        kids.append(box(f"edge{i}", [m[0], m[1], 0], [B*1.5, B*.8, t*3], c, mode="sub", rotate=[0, 0, math.degrees(math.atan2(nn[0], -nn[1]))+180]))
    return grp(n, kids, **k)


# ================================================================ NORSE
def goat_yule_straw():
    def bundle(n, a, b, r, grooves=11, flare=0, tip=True):
        a, b = V(*a), V(*b); ln = float(np.linalg.norm(b-a))
        kids = [cyl("sheaf", [0, 0, 0], r, ln, STRAW, round=.35),
                box("strand", [0, 0, 0], [r*.10, ln+.1, r*.22], STRAW_D, mode="sub", repeat=rad(grooves, r*1.0))]
        return along(n, a, b, kids)
    def tuft(n, at, d, r, ln):
        at, d = V(*at), V(*d)/np.linalg.norm(d)
        kids = [lathe("fan", [0, 0, 0], [[r*.75, -ln/2], [r*.9, -ln*.1], [r*1.25, ln/2]], STRAW),
                box("split", [0, ln*.35, 0], [r*.13, ln*.8, r*.9], STRAW_D, mode="sub", repeat=rad(8, r*1.05)),
                box("cross", [0, ln*.55, 0], [r*3, ln*.5, r*.12], STRAW_D, mode="sub"), box("cross2", [0, ln*.55, 0], [r*.12, ln*.5, r*3], STRAW_D, mode="sub")]
        return along(n, at-d*ln/2, at+d*ln/2, kids)
    def band(n, a, b, t, r, w=.038):
        a, b = V(*a), V(*b); d = (b-a)/np.linalg.norm(b-a); m = a+(b-a)*t
        return rod(n, m-d*w/2, m+d*w/2, r, RED, round=.3)
    body = ((-.30, .50, 0), (.24, .52, 0)); neck = ((.17, .52, 0), (.35, .80, 0)); head = ((.31, .84, 0), (.55, .70, 0))
    straw = [bundle("body", *body, .135, 18), bundle("neck", *neck, .082, 12), bundle("head", *head, .065, 10)]
    bands = [band("girth_f", *body, .80, .143), band("girth_r", *body, .20, .143), band("collar", *neck, .50, .091), band("muzzle", *head, .72, .073)]
    straw += [tuft("rump", (-.33, .51, 0), (-1, .1, 0), .10, .12), tuft("tail", (-.39, .64, 0), (-.5, 1, 0), .048, .19), tuft("chest", (.29, .48, 0), (1, -.35, 0), .09, .10),
              tuft("beard", (.46, .63, 0), (.05, -1, 0), .042, .14)]
    bands.append(band("tail_tie", (-.34, .54, 0), (-.44, .73, 0), .2, .043))
    for i, (x, fx) in enumerate(((.17, .25), (-.22, -.31))):
        for j, s in enumerate((1, -1)):
            a = (x, .48, .072*s); b = (fx+(.02 if s > 0 else -.015), .028, .135*s)
            straw.append(bundle(f"leg{i}{j}", a, b, .050, 9)); bands.append(band(f"knee{i}{j}", a, b, .80, .058, .032))
    for j, s in enumerate((1, -1)):
        straw.append(tuft(f"ear{j}", (.30, .88, .085*s), (-.3, .1, s), .030, .11))
        pts = [(.36, .87, .040*s, .040), (.31, 1.00, .070*s, .038), (.20, 1.07, .105*s, .034), (.08, 1.03, .140*s, .029), (.05, .92, .165*s, .024), (.12, .85, .180*s, .020), (.19, .89, .187*s, .016)]
        straw.append(sp(f"horn{j}", pts, STRAW, .0))
        for q, i in enumerate((1, 2, 3, 4)):
            p = V(*pts[i][:3]); d = V(*pts[i+1][:3])-V(*pts[i-1][:3]); d /= np.linalg.norm(d)
            bands.append(rod(f"hornwrap{j}{q}", p-d*.012, p+d*.012, pts[i][3]+.008, RED, round=.3))
    bow = [grp("bow", [ball("loop", [0, .0, .05], [.05, .065, .10], RED, rotate=[35, 0, 0], mirror="z"), ball("knot", [.02, 0, 0], [.05, .05, .05], RED),
                       sp("tails", [(.015, -.01, .01, .018), (.04, -.09, .035, .016), (.035, -.17, .05, .014)], RED, mirror="z")], at=[.34, .665, 0])]
    for i, y in enumerate((-.0,)):
        bands.append(sp("neck_ribbon", [(.245, .80, 0, .016), (.29, .775, .082, .016), (.345, .71, .055, .016), (.35, .68, 0, .016)], RED, mirror="z"))
    eyes = [ball("eye", [.445, .80, .062], [.030, .030, .024], DARK, mirror="z"), ball("nose", [.565, .70, 0], [.04, .05, .07], DARK)]
    return ("A julbock bound from straw sheaves: body, neck, head and four splayed legs as grooved bundles with frayed ends, two curled horns, red ribbons at every tie.",
            tags("goat", ["yule goat", "julbock", "straw goat", "christmas goat", "straw figure"], {"Straw": M("straw"), "Cloth": M("cloth"), "Horn": M("horn")}, depicts="goat", setting=["home"]),
            [L("Straw", straw, .9), L("Cloth", bands+bow, .65), L("Horn", eyes, .4)])


def throne_bear_hide():
    X = .84
    posts = [box("post_b", [X, .60, -.25], [.14, 1.20, .14], W, bevel=.1, mirror="x"), box("post_f", [X, .37, .25], [.14, .74, .14], W, bevel=.1, mirror="x"),
             box("cap", [X, 1.21, -.25], [.17, .05, .17], WD, bevel=.3, mirror="x"), ball("knob", [X, 1.29, -.25], [.13, .14, .13], W, mirror="x")]
    bench = [box("seat", [0, .43, 0], [1.66, .09, .58], WL, bevel=.12), box("seat_joint", [0, .48, 0], [2, .02, .008], WD, mode="seam", blend=.008, repeat=lin(1, 1, 3, 0, 0, .15)),
             box("apron", [0, .30, .25], [1.62, .19, .07], W, bevel=.08), box("rail_back", [0, .33, -.25], [1.62, .12, .07], W),
             box("arm", [X, .70, .0], [.15, .09, .58], W, bevel=.25, mirror="x"),
             box("side", [X, .30, 0], [.08, .19, .42], W, mirror="x"),
             box("back_board", [0, .77, -.27], [1.62, .48, .06], W), box("back_top", [0, 1.04, -.27], [1.62, .11, .11], WL, bevel=.25),
             box("groove", [0, .92, -.235], [1.56, .014, .03], WD, mode="sub"), box("groove2", [0, .62, -.235], [1.56, .014, .03], WD, mode="sub")]
    heads = [grp("beast", [ball("skull", [0, .0, 0], [.17, .15, .17], W), ball("muzzle", [0, -.025, .095], [.11, .10, .13], W, blend=.04),
                           sp("brow", [(-.07, .035, .05, .022), (0, .06, .085, .02), (.07, .035, .05, .022)], W, .012),
                           box("mouth", [0, -.042, .14], [.2, .014, .11], WD, mode="sub"), ball("eyehole", [.052, .022, .068], [.036, .036, .036], WD, mode="sub", mirror="x"),
                           ball("eye", [.047, .020, .064], [.026]*3, WD, mirror="x")], at=[X, .74, .32], mirror="x")]
    carve = braid("apron_knot", lambda u, v, h: (u, .30+v, .285+h), -.74, .74, .052, .017, 9, WP)
    carve += braid("back_knot", lambda u, v, h: (u, .77+v, -.240+h), -.76, -.40, .085, .022, 3, WP, mirror="x")
    pegs = [cyl("peg", [X, y, .322], .018, .02, WD, axis="z", round=.3, mirror="x") for y in (.12, .30)]
    # ---- the hide: over the back rail, across the seat, down the front
    F, FL, FD, MUZ = "#4f4038", "#6d584a", "#2e241e", "#a8875f"
    hide = [box("on_back", [0, .80, -.222], [.80, .52, .085], F, round=.9, blend=.04),
            box("over_rail", [0, 1.07, -.26], [.72, .12, .18], F, round=.8, blend=.06),
            box("behind", [0, .90, -.33], [.60, .38, .07], F, round=.9, blend=.04),
            box("on_seat", [0, .50, .02], [.88, .09, .60], F, round=.85, blend=.07),
            box("front_fall", [0, .36, .325], [.74, .30, .08], F, round=.9, blend=.055)]
    for i, (x, y, w, h, a) in enumerate(((-.31, .23, .20, .30, -14), (-.12, .25, .22, .25, -4), (.09, .21, .20, .31, 5), (.30, .25, .21, .26, 15))):
        hide.append(ball(f"hem{i}", [x, y, .330], [w, h, .075], F, rotate=[0, 0, a], blend=.035))
    hide += [sp("foreleg", [(.26, .90, -.20, .09), (.52, .82, -.14, .075), (.74, .765, -.02, .062), (.84, .755, .14, .055), (.855, .70, .26, .05)], F, .05, mirror="x"),
             ball("forepaw", [.86, .655, .325], [.15, .13, .11], F, mirror="x", blend=.035),
             sp("hindleg", [(.32, .50, .10, .09), (.53, .47, .30, .075), (.57, .33, .35, .060), (.59, .20, .355, .052)], F, .05, mirror="x"),
             ball("hindpaw", [.595, .155, .365], [.14, .11, .09], F, mirror="x", blend=.03)]
    for i, (a, b) in enumerate((((-.22, .98, -.175), (-.27, .60, -.172)), ((.22, .96, -.175), (.26, .62, -.172)), ((-.15, .55, .05), (-.24, .545, .30)), ((.16, .55, -.05), (.25, .545, .28)), ((-.20, .42, .37), (-.23, .18, .37)), ((.19, .42, .37), (.22, .16, .37)), ((.0, .53, .0), (.01, .545, .24)))):
        hide.append(sp(f"fold{i}", [(*a, .010), (*[(p+q)/2 for p, q in zip(a, b)], .022), (*b, .010)], FD, .035, mode="sub"))
    # head lying on the rail, looking forward
    hd = [ball("neck", [0, 1.07, -.20], [.36, .22, .26], F, blend=.06), ball("skull", [0, 1.16, -.11], [.34, .27, .30], F, blend=.05),
          ball("cheek", [.11, 1.11, -.05], [.17, .15, .18], F, blend=.05, mirror="x"), ball("brow", [.075, 1.225, .005], [.12, .08, .12], F, blend=.03, mirror="x"),
          ball("ear", [.135, 1.29, -.15], [.11, .12, .065], F, blend=.015, mirror="x"), ball("ear_in", [.137, 1.295, -.112], [.062, .072, .05], FD, mode="sub", mirror="x"),
          ball("eyehole", [.075, 1.185, .045], [.062, .046, .06], FD, mode="sub", mirror="x", blend=.008)]
    muzzle = [ball("snout", [0, 1.115, .075], [.165, .125, .23], MUZ, blend=.04), ball("jaw", [0, 1.055, .055], [.13, .07, .18], MUZ, blend=.015),
              box("mouth", [0, 1.078, .16], [.2, .014, .17], DARK, mode="sub")]
    nose = [ball("nose", [0, 1.15, .185], [.085, .062, .055], DARK), ball("eye", [.072, 1.183, .022], [.038, .034, .03], DARK, mirror="x")]
    claws = [grp(f"claw{i}", [sp("c", [(.0, 0, 0, .016), (0, -.028, .022, .012), (0, -.055, .02, .006)], BONE)], at=[x, y, z], mirror="x")
             for i, (x, y, z) in enumerate(((.82, .625, .362), (.865, .615, .372), (.91, .625, .36), (.555, .125, .39), (.60, .115, .398), (.645, .125, .388)))]
    return ("A broad oak bench with carved posts, beast-head arms, plaited apron and back; a whole bear hide lies over the back and seat with the head on the top rail, paws over the arms and a ragged hem in front.",
            tags("bench", ["throne", "bear hide seat", "viking bench", "chieftain seat", "fur chair"], {"Wood": M("oak", finish=["carved"]), "Fur": M("fur"), "Fur_muzzle": M("fur"), "Leather": M("leather"), "Bone": M("bone")}, setting=["home", "palace"]),
            [L("Wood", posts+[grp("frame", bench), *heads, *carve, *pegs], .7), L("Fur", hide+hd, .95), L("Fur_muzzle", muzzle, .9), L("Leather", nose, .45), L("Bone", claws, .5)])


def bed_box_carved():
    Z = .50
    frame_ = [box("post_head", [-.95, .42, Z], [.13, .84, .13], W, bevel=.12, mirror="z"), box("post_foot", [.95, .36, Z], [.13, .72, .13], W, bevel=.12, mirror="z"),
              box("side", [0, .34, Z], [1.86, .26, .07], W, mirror="z"), box("side_rail", [0, .48, Z], [1.86, .05, .10], WL, bevel=.25, mirror="z"),
              box("side_line", [0, .235, Z+.035], [1.74, .014, .03], WD, mode="sub"),
              box("end_foot", [.95, .36, 0], [.07, .30, .94], W), box("end_head", [-.95, .52, 0], [.07, .60, .94], W), box("end_head_cap", [-.95, .83, 0], [.10, .05, .94], WL, bevel=.25),
              box("slats", [0, .26, 0], [1.84, .05, .96], WD),
              lathe("finial", [.95, .80, Z], [[.001, -.09], [.045, -.085], [.04, -.05], [.075, -.01], [.06, .045], [.001, .085]], WL, mirror="z")]
    carve = braid("side_knot", lambda u, v, h: (u, .345+v, Z+.035+h), -.80, .80, .060, .020, 8, WP, mirror="z")
    carve += braid("foot_knot", lambda u, v, h: (.985+h, .36+v, u), -.38, .38, .060, .020, 5, WP)
    # crossed boards with beast heads at the head end
    cross = []
    for j, (s, x) in enumerate(((1, -1.015), (-1, -.945))):
        pts = [(x, .46, -.50*s, .058), (x, .86, -.17*s, .056), (x, 1.18, .12*s, .052), (x, 1.36, .30*s, .048), (x, 1.47, .43*s, .046), (x, 1.49, .53*s, .048)]
        cross.append(sp(f"neck{j}", pts, W))
        q = [ball("skull", [x, 1.49, .55*s], [.13, .14, .16], W, blend=.03), sp("muzzle", [(x, 1.48, .60*s, .060), (x, 1.45, .70*s, .040), (x, 1.455, .755*s, .034)], W, .02),
             sp("jaw", [(x, 1.42, .57*s, .034), (x, 1.355, .66*s, .024), (x, 1.37, .725*s, .020)], W, .012),
             sp("crest", [(x, 1.54, .54*s, .03), (x, 1.62, .48*s, .025), (x, 1.63, .39*s, .018), (x, 1.575, .37*s, .013)], W, .012),
             ball("eyehole", [x+.058, 1.515, .585*s], [.045]*3, WD, mode="sub"), ball("eyehole2", [x-.058, 1.515, .585*s], [.045]*3, WD, mode="sub")]
        cross.append(grp(f"head{j}", up([shift(k_, (-x, -1.47, -.53*s)) for k_ in q], 1.3), at=[x, 1.47, .53*s]))
        cross.append(grp(f"eyes{j}", up([ball("e", [.052, .045, .055*s], [.032]*3, WD), ball("e2", [-.052, .045, .055*s], [.032]*3, WD)], 1.3), at=[x, 1.47, .53*s]))
        for i, t in enumerate((1, 2)):
            p = V(*pts[t][:3]); cross.append(cyl(f"peg{j}{i}", R(p+V(.055 if x > -.98 else -.055, 0, 0)), .019, .022, WD, axis="x", round=.3))
    # bedding
    CL = "#d9cba8"
    matt = [box("mattress", [.02, .42, 0], [1.80, .26, .92], CL, round=.45), box("tick", [0, .55, 0], [2.2, .03, .012], "#a9987a", mode="seam", blend=.012, repeat=lin(1, 1, 3, 0, 0, .24))]
    pillow = [grp("pillow", [ball("p", [0, 0, 0], [.40, .20, .74], "#a3432f"), box("core", [0, -.005, 0], [.28, .12, .66], "#a3432f", round=.8, blend=.05),
                             sp("dent", [(.02, .12, -.18, .03), (.04, .10, .0, .05), (.02, .12, .2, .03)], "#a3432f", .06, mode="sub")], at=[-.69, .62, 0], rotate=[0, 0, -14])]
    F, F2, FD = "#8a6440", "#b69a70", "#563a24"
    fur = [box("throw", [.33, .58, 0], [1.16, .11, .98], F, round=.85)]
    for i, (x, y, w, h) in enumerate(((-.08, .46, .34, .30), (.22, .41, .34, .38), (.50, .47, .32, .28), (.76, .43, .30, .34))):
        fur.append(ball(f"drop{i}", [x, y, .565], [w, h, .075], F, blend=.045, mirror="z"))
    for i, (x, z, a) in enumerate(((.0, -.2, 20), (.36, .18, -30), (.62, -.12, 12), (.20, -.02, 70))):
        fur.append(sp(f"fold{i}", [(x-.12, .635, z-.12*math.sin(math.radians(a)), .012), (x, .638, z, .030), (x+.13, .635, z+.12*math.sin(math.radians(a)), .012)], FD, .04, mode="sub"))
    for i, (x, y) in enumerate(((.07, .38), (.36, .33), (.63, .40), (.88, .36))):
        fur.append(sp(f"lock{i}", [(x, y+.14, .615, .006), (x+.012, y+.02, .62, .018), (x-.005, y-.07, .61, .008)], FD, .02, mode="sub", mirror="z"))
    fur2 = [box("pale", [-.22, .615, .02], [.36, .085, 1.0], F2, round=.85), ball("pale_drop", [-.22, .52, .56], [.30, .24, .07], F2, blend=.04, mirror="z"),
            sp("pale_fold", [(-.30, .66, -.3, .012), (-.22, .665, 0, .026), (-.14, .66, .3, .012)], "#8c734f", .03, mode="sub")]
    return ("A box bed: four posts, carved side boards with plaits, two boards crossing high at the head and ending in open-mouthed beast heads; a ticked mattress, a pillow, a pale fleece and a heavy brown fur with a ragged hem.",
            tags("bed", ["viking bed", "ship bed", "carved bed", "box bed", "fur bed"], {"Wood": M("oak", finish=["carved"]), "Linen": M("linen"), "Wool": M("wool"), "Fur": M("fur"), "Fur_fleece": M("fur")}, setting=["bedroom", "home"]),
            [L("Wood", [grp("frame", frame_), *carve, *cross], .7), L("Linen", matt, .9), L("Wool", pillow, .85), L("Fur", fur, .97), L("Fur_fleece", fur2, .97)])


def table_feast_long():
    H = .80
    top = [box("top", [0, H-.035, 0], [2.60, .07, .90], WL, bevel=.08), box("plank", [0, H, 0], [3, .02, .008], WD, mode="seam", blend=.008, repeat=lin(1, 1, 4, 0, 0, .225)),
           box("batten", [1.24, H-.035, 0], [.09, .09, .93], W, bevel=.2, mirror="x")]
    leg = [grp("trestle", [box("foot", [0, .05, 0], [.14, .10, .82], W, bevel=.2), grp("panel", [prism("low", [(-.30, .08), (.30, .08), (.17, .42), (-.17, .42)], .09, W), prism("high", [(-.17, .40), (.17, .40), (.27, .735), (-.27, .735)], .09, W)]),
                           box("head", [0, .715, 0], [.13, .07, .78], W, bevel=.2)], at=[.90, 0, 0], mirror="x")]
    leg[0]["children"][1] = grp("turned", [leg[0]["children"][1]], rotate=[0, 90, 0])
    leg[0]["children"].append(cyl("hole", [0, .50, 0], .07, .3, WD, axis="x", mode="sub"))
    stretch = [box("stretcher", [0, .30, 0], [2.08, .11, .07], W, bevel=.1), box("wedge", [1.0, .30, 0], [.045, .20, .045], WD, bevel=.2, mirror="x"),
               *braid("trestle_knot", lambda u, v, h: (.950+h, .62+v, u), -.20, .20, .040, .014, 3, WP, mirror="x")]
    y = H
    plat = [grp("platter", [cyl("dish", [0, .022, 0], .26, .044, W, round=.3), cyl("well", [0, .055, 0], .22, .04, WD, mode="sub")], at=[0, y, 0])]
    bowls = [grp(f"bowl{i}", [lathe("o", [0, 0, 0], [[.055, 0], [.075, .008], [.10, .035], [.115, .09]], W), ball("in", [0, .10, 0], [.20, .14, .20], WD, mode="sub")], at=[x, y, z]) for i, (x, z) in enumerate(((-.55, -.20), (.58, .22)))]
    MEAT, CRISP, FAT = "#9c4f2a", "#6e3018", "#e3bd8c"
    meat = [grp("roast", [ball("body", [0, .12, 0], [.38, .20, .25], MEAT), ball("ham", [.10, .14, 0], [.22, .22, .23], MEAT, blend=.04),
                          box("score", [-.02, .22, 0], [.014, .09, .5], CRISP, mode="sub", rotate=[0, 30, 0], repeat=lin(4, 1, 1, .07)),
                          sp("shank", [(-.14, .12, .02, .06), (-.25, .13, .05, .035)], MEAT, .03)], at=[0, y, 0], size=1.25)]
    bone = [sp("shankbone", [(-.29, y+.162, .06, .03), (-.40, y+.19, .081, .028)], BONE), ball("knuckle", [-.415, y+.195, .09], [.075, .07, .07], BONE)]
    greens = [ball(f"apple{i}", [x, y+.062, z], [.095, .09, .095], c) for i, (x, z, c) in enumerate(((.20, .09, "#8fa83c"), (.19, -.09, "#a8392c"), (-.17, -.11, "#c8892f"), (.56, .20, "#a8392c"), (.61, .25, "#c7a233")))]
    BR, BRD = "#c8914c", "#8a5426"
    def loaf(n, x, yy, z, r=.13, tilt=0):
        return grp(n, [ball("loaf", [0, r*.40, 0], [2*r, r*1.05, 2*r], BR), box("flat", [0, -.5, 0], [1, 1, 1], BR, mode="sub"), box("slash", [0, r*.95, 0], [r*1.5, r*.30, r*.11], BRD, mode="sub", rotate=[0, 35, 0], repeat=lin(1, 1, 3, 0, 0, r*.45))], at=[x, yy, z], rotate=[0, tilt, 0])
    bread = [loaf("b1", -.93, y, .12, .14), loaf("b2", -.70, y, .24, .11, 40), loaf("b3", .98, y, -.14, .13, -30)]
    # drinking horns in iron stands
    HC, HC2 = "#d9c9a0", "#6b5238"
    horns, iron = [], []
    for i, (x, z, a) in enumerate(((-.38, .28, 25), (.36, -.27, 200), (.90, .25, -20))):
        k = [sp("tip", [(-.15, .075, 0, .022), (-.11, .045, 0, .028), (-.05, .05, 0, .034)], HC2), sp("horn", [(-.06, .045, 0, .028), (.02, .09, 0, .040), (.07, .17, 0, .050), (.085, .235, 0, .054)], HC),
             cyl("mouth", [.089, .28, 0], .038, .08, HC2, mode="sub", rotate=[0, 0, -10])]
        horns.append(grp(f"horn{i}", k, at=[x, y, z], rotate=[0, a, 0]))
        iron.append(grp(f"stand{i}", [grp("ring", [cyl("o", [.035, .11, 0], .068, .05, IRON, round=.3), cyl("i", [.035, .11, 0], .040, .1, IRON, mode="sub")], rotate=[0, 0, 0]),
                                      sp("legs", [(.035, .11, .048, .024), (.06, .05, .075, .024), (.07, .016, .085, .026)], IRON, mirror="z"), sp("leg_b", [(-.015, .11, 0, .024), (-.06, .05, 0, .024), (-.07, .016, 0, .026)], IRON)], at=[x, y, z], rotate=[0, a, 0]))
    wax, sockets = [], {}
    for i, (x, z, h) in enumerate(((-.28, -.22, .24), (.30, .24, .20), (1.14, .05, .17))):
        iron.append(grp(f"holder{i}", [cyl("pan", [0, .012, 0], .085, .024, IRON_D, round=.3), cyl("cup", [0, .045, 0], .048, .05, IRON_D, round=.2)], at=[x, y, z]))
        wax += [cyl(f"candle{i}", [x, y+.05+h/2, z], .033, h, "#e8dcb4", round=.3), ball(f"drip{i}", [x+.028, y+.03+h, z+.012], [.022, .06, .022], "#e8dcb4"),
                cyl(f"wick{i}", [x, y+.06+h, z], .022, .05, DARK)]
        sockets[f"flame_{i+1}"] = {"for": "fire", "at": [x, round(y+.075+h, 3), z], "size": .025}
    return ("A long trestle table: a thick plank top on two waisted trestles with a wedged stretcher; a roast on a platter with apples, round loaves, three drinking horns in iron stands, wooden bowls and three unlit candles with flame sockets.",
            tags("table", ["feast table", "banquet table", "trestle table", "viking table", "dining table"], {"Wood": M("oak"), "Meat": M("meat"), "Bone": M("bone"), "Bread": M("bread"), "Fruit": M("fruit"), "Horn": M("horn"), "Iron": M("wrought_iron"), "Wax": M("wax")}, setting=["home", "tavern", "palace"], sockets=sockets),
            [L("Wood", [grp("top", top), *leg, *stretch, *plat, *bowls], .7), L("Meat", meat, .35), L("Bone", bone, .5), L("Bread", bread, .8), L("Fruit", greens, .35), L("Horn", horns, .3), L("Iron", iron, .45, .8), L("Wax", wax, .5)])


def roast_boar_spit():
    MEAT, CRISP, DEEP = "#9a4c27", "#71321a", "#4c2012"
    Y = .80
    body = [ball("barrel", [0, Y, 0], [.82, .44, .38], MEAT), ball("shoulder", [.25, Y+.03, 0], [.42, .46, .40], MEAT, blend=.07), ball("ham", [-.30, Y, 0], [.40, .43, .40], MEAT, blend=.07),
            ball("neck", [.45, Y+.01, 0], [.30, .34, .30], MEAT, blend=.07), ball("head", [.57, Y-.01, 0], [.27, .27, .26], MEAT, blend=.05),
            sp("snout", [(.62, Y-.03, 0, .10), (.73, Y-.08, 0, .068), (.81, Y-.11, 0, .058)], MEAT, .04), cyl("disc", [.825, Y-.115, 0], .066, .045, CRISP, round=.4, rotate=[0, 0, 68]),
            ball("nostril", [.85, Y-.115, .024], [.025, .034, .024], DEEP, mode="sub", mirror="z"),
            box("mouth", [.74, Y-.125, 0], [.20, .014, .2], DEEP, mode="sub", rotate=[0, 0, -18]),
            sp("ear", [(.52, Y+.10, .09, .045), (.48, Y+.19, .13, .028), (.45, Y+.25, .145, .010)], CRISP, .02, mirror="z"),
            sp("eye_lid", [(.645, Y+.045, .105, .014), (.68, Y+.035, .095, .012)], DEEP, .006, mode="sub", mirror="z"),
            sp("foreleg", [(.28, Y-.08, .14, .085), (.40, Y-.22, .17, .050), (.55, Y-.20, .14, .036), (.66, Y-.17, .09, .030)], MEAT, .035, mirror="z"),
            sp("hindleg", [(-.32, Y-.05, .13, .11), (-.45, Y-.20, .17, .060), (-.60, Y-.17, .12, .038), (-.70, Y-.12, .07, .030)], MEAT, .04, mirror="z"),
            sp("tail", [(-.48, Y+.05, 0, .026), (-.56, Y+.10, 0, .016), (-.55, Y+.15, 0, .012)], CRISP),
            box("score", [-.20, Y+.20, 0], [.018, .10, .7], DEEP, mode="sub", rotate=[0, 22, 0], repeat=lin(5, 1, 1, .11)),
            box("score2", [-.20, Y+.20, 0], [.014, .06, .7], DEEP, mode="sub", rotate=[0, -28, 0], repeat=lin(5, 1, 1, .11)),
            sp("back", [(-.40, Y+.215, 0, .025), (0, Y+.225, 0, .03), (.38, Y+.25, 0, .028), (.52, Y+.16, 0, .02)], CRISP, .03)]
    trot = [ball("hoof_f", [.685, Y-.16, .08], [.07, .06, .06], DARK, mirror="z"), ball("hoof_h", [-.72, Y-.11, .06], [.07, .06, .06], DARK, mirror="z"), ball("eye", [.668, Y+.038, .093], [.022]*3, DARK, mirror="z")]
    tusk = [sp("tusk", [(.72, Y-.135, .058, .022), (.765, Y-.115, .085, .016), (.775, Y-.06, .09, .007)], BONE, mirror="z")]
    X = .96
    iron = [cyl("spit", [0, Y, 0], .022, 2.14, IRON_D, axis="x", round=.3),
            cyl("collar", [X, Y, 0], .050, .06, IRON_D, axis="x", round=.3, mirror="x"),
            sp("crank", [(1.06, Y, 0, .022), (1.08, Y-.14, 0, .022), (1.13, Y-.15, 0, .024)], IRON_D),
            grp("upright", [cyl("post", [X, .38, 0], .030, .76, IRON, round=.2), sp("fork", [(X, .84, -.085, .022), (X, .805, -.045, .028), (X, .785, 0, .034), (X, .805, .045, .028), (X, .84, .085, .022)], IRON),
                            sp("foot", [(X, .22, 0, .024), (X, .09, .12, .024), (X, .025, .23, .028)], IRON, mirror="z"), sp("foot_x", [(X, .22, 0, .024), (X+.11, .025, 0, .028)], IRON),
                            cyl("knop", [X, .45, 0], .048, .05, IRON_D, round=.5)], mirror="x")]
    BK, END, CH = "#5d3d28", "#c49a68", "#2e2620"
    def log(n, a, b, r):
        a, b = V(*a), V(*b); ln = float(np.linalg.norm(b-a))
        return along(n, a, b, [cyl("bark", [0, 0, 0], r, ln, BK, round=.12), box("split", [0, 0, 0], [.014, ln*1.2, .03], CH, mode="sub", repeat=rad(7, r))]), along(n+"_ends", a, b, [cyl("cut", [0, 0, 0], r*.72, ln+.016, END), cyl("heart", [0, 0, 0], r*.32, ln+.05, CH, mode="sub")])
    logs, ends = [], []
    ashes = [S("cylinder", "ash", [0, .016, 0], [2.04, .060, .98], "#8d8880", round=.7)]
    for i, (a, b) in enumerate((((-.62, .06, .20), (.55, .06, .16)), ((-.55, .06, -.18), (.60, .06, -.21)), ((-.40, .17, -.33), (-.22, .17, .31)), ((.02, .17, .32), (.14, .17, -.32)), ((.40, .17, -.31), (.33, .17, .32)))):
        p, q = log(f"log{i}", a, b, .065); logs.append(p); ends.append(q)
    rn = random.Random(5)
    stones = [box(f"stone{i}", [x, .07, z], [rn.uniform(.19, .26), rn.uniform(.14, .19), rn.uniform(.17, .22)], [STONE, STONE_D, STONE_L][i % 3], round=.6, rotate=[rn.uniform(-12, 12), rn.uniform(0, 180), rn.uniform(-12, 12)]) for i, (x, z) in enumerate(((-.66, .28), (-.73, -.05), (-.62, -.33), (-.34, -.46), (.06, -.45), (.45, -.45), (.66, -.28), (.71, .08), (.60, .37), (.28, .46), (-.12, .47), (-.48, .45)))]
    return ("A whole boar roasting on an iron spit with a crank, resting in two forked irons over crossed logs in a ring of stones; scored crackling, tucked legs, tusks. Unlit, with fire and smoke sockets.",
            tags("boar", ["roast boar", "hog roast", "pig on a spit", "spit roast", "cooking fire"], {"Meat": M("meat"), "Horn": M("horn"), "Bone": M("bone"), "Iron": M("wrought_iron"), "Wood": M("log"), "Wood_cut": M("lumber"), "Stone": M("stone"), "Ash": M("ash")}, setting=["camp", "kitchen"],
                 sockets={"flame": {"for": "fire", "at": [0, .2, 0], "size": .6}, "smoke": {"for": "smoke", "at": [0, 1.15, 0], "size": .5}}),
            [L("Meat", body, .3), L("Horn", trot, .4), L("Bone", tusk, .45), L("Iron", iron, .45, .8), L("Wood", logs, .9), L("Wood_cut", ends, .85), L("Ash", ashes, 1.0), L("Stone", stones, .95)])


def bread_flat_stack():
    CR, CRD, CRB = "#d8aa66", "#b47c3c", "#80501f"
    board = [box("board", [-.02, .014, 0], [.42, .028, .30], W, round=.12), box("grip", [.225, .014, 0], [.09, .026, .08], W, round=.6),
             cyl("hole", [.243, .014, 0], .017, .1, WD, mode="sub"), box("joint", [0, .028, .048], [.6, .006, .004], WD, mode="seam", blend=.004)]
    bread, spots = [], []
    def flat(n, at, r, rot=(0, 0, 0), seed=1):
        rn = random.Random(seed); t = .024
        k = [lathe("disc", [0, 0, 0], [[r*.90, 0], [r, t*.45], [r*.95, t*.8], [r*.75, t*.98], [r*.45, t]], CR), cyl("hole", [0, t/2, 0], .017, t*3, CRD, mode="sub")]
        for i in range(9):
            a = i*2.4+seed; q = rn.uniform(.30, .76)*r
            k.append(ball(f"prick{i}", [q*math.cos(a), t*1.02, q*math.sin(a)], [.012, .012, .012], CRD, mode="sub"))
        bread.append(grp(n, k, at=list(at), rotate=list(rot)))
        sp_ = [ball(f"s{i}", [rn.uniform(.35, .70)*r*math.cos(i*1.7+seed), t*.90, rn.uniform(.35, .70)*r*math.sin(i*1.7+seed)], [rn.uniform(.020, .036), .008, rn.uniform(.018, .030)], CRB) for i in range(4)]
        spots.append(grp(n+"_brown", sp_, at=list(at), rotate=list(rot)))
    for i, (dx, dz, a) in enumerate(((0, 0, 0), (.008, -.006, 40), (-.006, .004, 85), (.004, .002, 130))):
        flat(f"flat{i}", (-.11+dx, .028+i*.022, -.02+dz), .10, (0, a, 0), i+1)
    flat("leaning", (-.005, .098, .048), .082, (58, 22, 0), 9)
    CH, RIND, EYE = "#efcb62", "#c98a2e", "#cfa53f"
    def wedge(n, c, a0, r, h, pos, turn):
        ang = math.radians(a0)
        half = lambda nm, a, s: box(nm, [-math.sin(a)*s*.3, 0, math.cos(a)*s*.3], [.6, .3, .6], c, rotate=[0, -math.degrees(a), 0], mode="sub")
        return grp(n, [cyl("wheel", [0, h/2, 0], r, h, c, round=.12), half("cut_a", 0, -1), half("cut_b", ang, 1)], at=pos, rotate=[0, turn, 0])
    cheese = [wedge("wedge", CH, 52, .16, .072, [.015, .028, -.075], -5)]
    cheese[0]["children"] += [ball(f"eye{i}", p, [d]*3, EYE, mode="sub") for i, (p, d) in enumerate((([.07, .045, .002], .022), ([.115, .022, .002], .016), ([.10, .074, .035], .022), ([.06, .074, .018], .013)))]
    rind = [grp("rind", [cyl("o", [0, .036, 0], .167, .064, RIND, round=.1), cyl("i", [0, .036, 0], .157, .2, RIND, mode="sub"),
                         box("a", [0, 0, -.3], [.6, .3, .6], RIND, mode="sub"), box("b", [-math.sin(math.radians(52))*.3, 0, math.cos(math.radians(52))*.3], [.6, .3, .6], RIND, rotate=[0, -52, 0], mode="sub")], at=[.015, .028, -.075], rotate=[0, -5, 0])]
    crumb = [box("piece", [.14, .046, .085], [.052, .036, .045], CH, round=.2, rotate=[0, 28, 0])]
    knife_h = [sp("grip", [(.02, .040, .125, .013), (.09, .040, .120, .012)], WD)]
    blade = [prism("blade", [(.0, -.016), (.095, -.014), (.125, .004), (.09, .016), (.0, .016)], .009, "#9a9fa5")]
    blade = [grp("flat", [grp("b", blade, rotate=[90, 0, 0])], at=[.085, .033, .12], rotate=[0, 4, 0])]
    return ("A wooden board with a stack of round flatbreads with holes, one leaning on the stack, a cut cheese wheel wedge with rind and eyes, a cube of cheese and a small knife.",
            tags("bread", ["flatbread", "cheese board", "bread and cheese", "food", "loaf"], {"Wood": M("oak"), "Bread": M("bread"), "Bread_crust": M("bread"), "Cheese": M("cheese"), "Cheese_rind": M("cheese"), "Horn": M("horn"), "Iron": M("iron")}, "surface", setting=["kitchen", "home", "tavern"]),
            [L("Wood", board, .7), L("Bread", bread, .85), L("Bread_crust", spots, .75), L("Cheese", cheese+crumb, .5), L("Cheese_rind", rind, .45), L("Horn", knife_h, .4), L("Iron", blade, .35, .8)])


def fish_stockfish_rack():
    P, P2 = "#8a6440", "#6e4c30"
    H, D = 2.10, .95; L_ = 1.22
    frame_ = [grp("a_frame", [rod("leg_f", (0, 0, D), (0, H+.20, -.10), .055, P, round=.3), rod("leg_b", (0, 0, -D), (0, H+.20, .10), .055, P, round=.3),
                             rod("cross", (.0, .55, -.70), (0, .55, .70), .035, P2, round=.3), cyl("lash", [0, H-.02, 0], .10, .13, "#b0905c", round=.5)], at=[L_, 0, 0], mirror="x"),
              cyl("ridge", [0, H+.06, 0], .050, 2.78, P2, axis="x", round=.3)]
    ropes = [grp("turns", [cyl("t", [0, 0, 0], .112, .022, "#8a6c40", round=.4, repeat=lin(1, 3, 1, 0, .045, 0))], at=[L_, H-.065, 0], mirror="x")]
    zat = lambda y: D-(D+.10)*y/(H+.20)
    rails = [("low", 1.02, zat(1.02)+.07), ("mid", 1.62, zat(1.62)+.07)]
    for n, y, z in rails:
        frame_.append(cyl(f"rail_{n}", [0, y, z], .045, 2.66, P2, axis="x", round=.3, mirror="z"))
    COD, COD_D, SKIN = "#d9b77c", "#a8854f", "#7d6a4c"
    def cod(n, s, tw, c, ln=.46):
        body = [(-.030, 0), (.030, 0), (.045, -.08), (.092, -.19), (.090, -.29), (.052, -.37)]
        k = [sp("body", [(0, .0, 0, .022), (0, -.11, 0, .030), (.004*s, -.22, 0, .056), (.006*s, -.31, 0, .052), (0, -.41, 0, .030)], c),
             ball("flaps", [0, -.265, 0], [.160, .29, .056], c),
             prism("tail", [(-.016, -.085), (.016, -.085), (.092, .012), (-.092, .012)], .048, COD_D),
             box("fork", [0, .030, 0], [.070, .070, .12], COD_D, mode="sub", rotate=[0, 0, 45]),
             prism("head", [(-.054, -.385), (.054, -.385), (.008, -.505), (-.008, -.505)], .070, SKIN),
             box("slit", [0, -.25, .062], [.016, .22, .05], COD_D, mode="sub"),
             ball("eye", [.020, -.42, .034], [.030]*3, DARK)]
        return grp(n, up(k, 1.24), rotate=[0, tw, 3*s])
    fish = []
    for n, y, z in rails:
        for side in (1, -1):
            for v, (s, tw, c, x0) in enumerate(((1, 12, COD, -.98), (-1, -16, "#cda663", -.70))):
                q = cod("cod", s, tw, c)
                fish.append(grp(f"row_{n}{side}{v}", [grp("one", [q], repeat=lin(4, 1, 1, .56, 0, 0))], at=[x0+.84, y-.02, side*z+side*.0]))
    ties = []
    for n, y, z in rails:
        ties.append(grp(f"ties_{n}", [cyl("loop", [0, 0, 0], .062, .06, "#b0905c", axis="x", round=.4, repeat=lin(10, 1, 1, .235, 0, 0))], at=[0, y, z], mirror="z"))
    return ("Two A-frames of lashed poles joined by a ridge pole and two rails a side, hung with rows of split dried cod by the tail.",
            tags("rack", ["stockfish rack", "fish drying rack", "dried fish", "cod", "fish rack"], {"Wood": M("lumber"), "Rope": M("rope"), "Fish": M("fish_flesh", condition=["weathered"])}, setting=["harbour", "camp"]),
            [L("Wood", frame_, .85), L("Rope", ropes+ties, .9), L("Fish", fish, .75)])


def hnefatafl_board():
    S_ = .44; T = .05; P = .0335
    board = [box("board", [0, T/2+.012, 0], [S_, T, S_], WL, bevel=.08), box("rim", [0, T+.012, 0], [S_, .022, S_], W, bevel=.2), box("field", [0, T+.04, 0], [11*P+.01, .056, 11*P+.01], WL, mode="sub"),
             grp("lines_x", [box("l", [0, 0, 0], [.0045, .006, 11*P], WD, repeat=lin(12, 1, 1, P))], at=[0, T+.012, 0], mode="sub"),
             grp("lines_z", [box("l", [0, 0, 0], [11*P, .006, .0045], WD, repeat=lin(1, 1, 12, 0, 0, P))], at=[0, T+.012, 0], mode="sub"),
             box("foot", [.18, .012, .18], [.05, .028, .05], WD, bevel=.2, mirror="xz")]
    mark = [grp("throne", [box("m", [0, 0, 0], [P*.82, .006, P*.82], RED), box("in", [0, 0, 0], [P*.45, .05, P*.45], RED, mode="sub")], at=[0, T+.012, 0]),
            box("corner", [5*P, T+.012, 5*P], [P*.8, .006, P*.8], RED, mirror="xz")]
    handles = [grp("handle", [sp("neck", [(.21, .045, 0, .020), (.228, .055, 0, .017), (.234, .090, 0, .017)], W), ball("head", [.238, .100, 0], [.048, .042, .040], W, blend=.008), ball("snout", [.255, .092, 0], [.038, .026, .028], W, blend=.008),
                              ball("eye", [.246, .110, .019], [.012]*3, WD, mirror="z")], mirror="x")]
    y = T+.012
    def pawn(n, i, j, c, h=.040, r=.0125):
        return lathe(n, [i*P, y-.002, j*P], [[r, 0], [r*1.02, h*.12], [r*.62, h*.45], [r*.45, h*.62], [r*.80, h*.78], [r*.55, h*.95], [r*.1, h]], c)
    AM, BO, JET = "#d5892a", "#eadfbe", "#38302b"
    king = [pawn("king", 0, 0, AM, .085, .019), ball("crown", [0, y+.090, 0], [.020]*3, AM)]
    guards = [pawn(f"g{k}", i, j, BO, .046) for k, (i, j) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1), (2, 0), (-2, 0), (0, 2), (0, -2), (1, 1), (-1, 1), (1, -1), (-1, -1)))]
    att = []
    for s in (1, -1):
        for k, (a, b) in enumerate(((-2, 5), (-1, 5), (0, 5), (1, 5), (2, 5), (0, 4))):
            att += [pawn(f"a{s}{k}x", a, s*b, JET, .040), pawn(f"a{s}{k}z", s*b, a, JET, .040)]
    return ("A square game board with a raised rim, an incised 11 by 11 grid, painted throne and corner squares and two beast-head handles; an amber king, twelve bone guards and twenty-four dark attackers in their opening places.",
            tags("board_game", ["hnefatafl", "viking chess", "game board", "tafl", "chess"], {"Wood": M("oak"), "Paint": M("wood", finish=["painted"]), "Amber": M("amber", finish=["polished"]), "Bone": M("bone"), "Horn": M("horn")}, "surface", setting=["home", "tavern"]),
            [L("Wood", board+handles, .6), L("Paint", mark, .6), L("Amber", king, .15), L("Bone", guards, .4), L("Horn", att, .3)])


def anvil_stump():
    BK, CUT, BKD = "#5d3f2b", "#c49a68", "#3c281b"
    H = .50
    bark = [lathe("trunk", [0, 0, 0], [[.30, 0], [.245, .07], [.225, .18], [.215, .36], [.232, H]], BK)]
    for i, (a, ln) in enumerate(((20, .36), (95, .33), (165, .37), (245, .34), (315, .35))):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        bark.append(sp(f"root{i}", [(.17*c, .16, .17*s, .075), (.27*c, .055, .27*s, .052), (ln*c, .022, ln*s, .024)], BK, .05))
    bark += [box("furrow", [0, .28, 0], [.022, .7, .04], BKD, mode="sub", repeat=rad(13, .232), blend=.012),
             cyl("top_hollow", [0, H+.04, 0], .20, .10, BKD, mode="sub")]
    top = [cyl("face", [0, H-.035, 0], .203, .074, CUT), grp("ring1", [cyl("o", [0, H, 0], .165, .016, BKD), cyl("i", [0, H, 0], .157, .1, BKD, mode="sub")], mode="sub"),
           grp("ring2", [cyl("o", [.012, H, .008], .115, .016, BKD), cyl("i", [.012, H, .008], .108, .1, BKD, mode="sub")], mode="sub"),
           sp("check", [(.02, H+.004, .03, .004), (.08, H+.004, .12, .012), (.12, H+.004, .19, .016)], BKD, mode="sub")]
    A, A2 = "#565b61", "#7b8188"
    anvil = [prism("waist_low", [(-.085, H-.01), (.085, H-.01), (.055, H+.085), (-.055, H+.085)], .12, A), prism("waist_high", [(-.055, H+.07), (.055, H+.07), (.11, H+.14), (-.11, H+.14)], .12, A),
             box("base", [0, H+.012, 0], [.22, .04, .16], A, bevel=.2), box("table", [-.015, H+.175, 0], [.27, .09, .14], A, round=.08),
             sp("horn", [(.10, H+.18, 0, .046), (.18, H+.19, 0, .030), (.245, H+.205, 0, .010)], A, .01),
             box("heel", [-.165, H+.19, 0], [.06, .058, .11], A, round=.08),
             box("hardy", [-.085, H+.22, .02], [.030, .08, .030], DARK, mode="sub"), cyl("pritchel", [-.155, H+.2, -.02], .013, .2, DARK, mode="sub")]
    face = [box("plate", [-.015, H+.222, 0], [.268, .014, .138], A2)]
    face[0] = grp("plate", [face[0], box("h", [-.085, H+.22, .02], [.030, .08, .030], DARK, mode="sub")])
    spikes = [sp("staple", [(-.11, H+.05, .075, .012), (-.13, H+.0, .10, .012)], A, mirror="x")]
    # hammer: head on the ground, haft leaning on the stump
    ha, hb = V(.16, .06, .40), V(.11, .60, .215); hd = (hb-ha)/np.linalg.norm(hb-ha)
    haft = [rod("haft", ha, hb, .022, WL, round=.4), rod("grip_end", hb-hd*.14, hb, .028, WL, round=.6)]
    head = [along("hhead", ha-hd*.0, ha+hd*.10, [box("block", [0, -.012, 0], [.17, .085, .085], IRON_D, bevel=.16), cyl("face", [.095, -.012, 0], .040, .035, IRON, axis="x", round=.25),
                                               box("peen", [-.10, -.012, 0], [.07, .055, .07], IRON_D, cone=0, round=.3)])]
    tongs = []
    for j, s in enumerate((1, -1)):
        tongs.append(sp(f"rein{j}", [(-.40-.045*s, .015, .18, .016), (-.33-.02*s, .19, .17, .016), (-.265, .38, .15, .019), (-.235+.028*s, .46, .14, .018), (-.235+.020*s, .545, .14, .017), (-.232+.004*s, .575, .14, .015)], IRON))
    tongs.append(cyl("rivet", [-.262, .385, .162], .026, .035, IRON_D, axis="z", round=.3))
    return ("A rooted stump with furrowed bark and ringed cut top carrying a small waisted anvil with a short horn, hardy and pritchel holes; a hammer leans head down, tongs stand against the side.",
            tags("anvil", ["blacksmith anvil", "forge", "anvil and hammer", "smithy", "tongs"], {"Bark": M("log"), "Wood_top": M("oak"), "Iron": M("iron"), "Steel": M("steel"), "Wood_haft": M("oak")}, setting=["workshop"]),
            [L("Bark", bark, .95), L("Wood_top", top, .8), L("Iron", anvil+spikes+head+tongs, .5, .8), L("Steel", face, .3, .9), L("Wood_haft", haft, .6)])


def barrow_burial():
    rn = random.Random(11)
    A, B = 2.75, 1.35                      # half length, half beam
    Rr = (A*A+B*B)/(2*B)
    def zat(x): return math.sqrt(Rr*Rr-x*x)-(Rr-B)
    ground = lambda n, grow, y0, y1, c: grp(n, [grp("turned", [almond("oval", [0, 0, 0], B+grow, A+grow*2.1, y1-y0, c)], rotate=[90, 0, 0])], at=[0, (y0+y1)/2, 0])
    turf = [grp("field", [grp("p", [ground("a", .42, 0, .14, "#5f7a3a")], rotate=[0, 0, 0])])]
    turf = [grp("field", [grp("x", [almond("oval", [0, 0, 0], B+.40, A+.78, .14, "#647f3c")], rotate=[90, 0, 0])], at=[0, .07, 0]),
            ball("mound", [0, .08, 0], [4.6, .38, 1.9], "#6f8b42", blend=.2),
            box("flat", [0, -.5, 0], [12, 1, 6], "#647f3c", mode="sub")]
    turf[0] = grp("field", [grp("turned", [grp("o", [almond("oval", [0, 0, 0], B+.40, A+.60, .14, "#647f3c")], rotate=[0, 0, 90])], rotate=[90, 0, 0]), box("bounds", [0, 0, 0], [2*A+1.0, 1, 2*B+.9], "#647f3c", mode="intersect")], at=[0, .07, 0])
    for i in range(28):
        x = rn.uniform(-A, A); z = rn.uniform(-1, 1)*zat(x*.95)*.85
        turf.append(grp(f"tuft{i}", [sp("t", [(0, 0, 0, .055), (rn.uniform(-.08, .08), .12, rn.uniform(-.08, .08), .014)], "#7d9a49"), sp("u", [(.03, 0, .02, .045), (.13, .09, .05, .012)], "#7d9a49")], at=[x, .12+.14*max(0, 1-(x/2.3)**2-(z/.95)**2), z]))
    stones = []
    def stone(n, x, z, w, h, d):
        yaw = math.degrees(math.atan2(-(-x/math.sqrt(Rr*Rr-x*x))*(1 if z > 0 else -1), 1)) if abs(x) < A-.01 else 0
        stones.append(chunk(n, [x, h/2-.04, z], [w, h, d], [STONE, STONE_L, "#827f76"][len(stones) % 3], rn, 8, .3, rot=-yaw))
    stone("stem", A, 0, .46, 1.90, .52); stone("stern", -A, 0, .46, 1.75, .52)
    for i, x in enumerate((-2.22, -1.62, -.98, -.33, .33, .98, 1.62, 2.22)):
        for s in (1, -1):
            xx = x+rn.uniform(-.06, .06)
            h = .72+.55*(abs(x)/2.3)**2+rn.uniform(-.07, .09)
            stone(f"s{i}{s}", xx, s*zat(xx), .48*rn.uniform(.85, 1.1), h, .36)
    stones.append(chunk("middle", [.05, .28, 0], [.62, .34, .52], STONE_D, rn, 8, .3, rot=25))
    return ("A ship setting: rough standing stones in a pointed oval, tall stem and stern stones and lower ones amidships, a low mound with grass tufts and a flat stone in the middle.",
            tags("stone_setting", ["ship setting", "barrow", "viking grave", "standing stones", "burial mound"], {"Turf": M("turf"), "Stone": M("granite", condition=["weathered"])}, setting=["graveyard", "ruins"]),
            [L("Turf", turf, 1.0), L("Stone", stones, .95)])


NORSE = {"goat_yule_straw": "decor", "throne_bear_hide": "furniture", "bed_box_carved": "furniture", "table_feast_long": "furniture", "roast_boar_spit": "food", "bread_flat_stack": "food",
         "fish_stockfish_rack": "food", "hnefatafl_board": "toys", "anvil_stump": "workshop", "barrow_burial": "monuments"}
TYPES = {t: f"norse/props/{c}" for t, c in NORSE.items()}

# ================================================================ MAORI
FLAX, FLAX_L, FLAX_D, BLK, MRED, WHT = "#c4a465", "#ddc48b", "#94763f", "#2e2824", "#9c3b2a", "#e9e0c8"
MWOOD, MWOOD_D, MWOOD_L = "#7c3f27", "#4c2719", "#9a5634"
def ringf(n, y, R_, r, c, **k):
    """A rounded ring lying flat."""
    return lathe(n, [0, y, 0], [[round(R_+r*math.cos(a), 4), round(r*math.sin(a), 4)] for a in np.linspace(-math.pi/2, math.pi/2, 7)], c, **k) if False else grp(n, [cyl("o", [0, y, 0], R_+r, 2*r, c, round=.9), cyl("i", [0, y, 0], R_-r, 4*r, c, mode="sub")], **k)
def kete(n, R_, H, c, cd, weave_n=16, handles=True, at=(0, 0, 0)):
    """Flax basket: a rounded tub with diagonal plaiting cut both ways, a rim and two looped handles; open inside."""
    prof = [[R_*.62, 0], [R_*.82, H*.10], [R_*.97, H*.34], [R_, H*.58], [R_*.95, H*.82], [R_*.91, H]]
    w = 2*math.pi*R_/weave_n
    kids = [lathe("body", [0, 0, 0], prof, c),
            grp("plait_a", [box("g", [0, 0, 0], [w*.13, H*1.35, R_*.09], cd, rotate=[0, 0, 40])], at=[0, H*.48, 0], repeat=rad(weave_n, R_*.995), mode="sub"),
            grp("plait_b", [box("g", [0, 0, 0], [w*.13, H*1.35, R_*.09], cd, rotate=[0, 0, -40])], at=[0, H*.48, 0], repeat=rad(weave_n, R_*.995), mode="sub"),
            lathe("inside", [0, 0, 0], [[R_*.55, H*.14], [R_*.86, H*.5], [R_*.82, H*1.1]], cd, mode="sub")]
    out = [grp("tub", kids), ringf("rim", H, R_*.90, H*.055, cd)]
    if handles:
        for s in (1, -1):
            out.append(sp(f"handle{s}", [(s*R_*.88, H*.92, -R_*.32, H*.048), (s*R_*1.06, H*1.20, -R_*.17, H*.05), (s*R_*1.10, H*1.28, 0, H*.05), (s*R_*1.06, H*1.20, R_*.17, H*.05), (s*R_*.88, H*.92, R_*.32, H*.048)], cd))
    return grp(n, out, at=list(at))
def kumara(n, at, ln, r, yaw, pitch, c, i):
    b = .18 if i % 2 else -.14
    return grp(n, [sp("tuber", [(-ln*.5, 0, 0, r*.16), (-ln*.3, r*.06, r*b, r*.78), (0, 0, -r*b, r), (ln*.27, -r*.05, 0, r*.80), (ln*.5, r*.1, r*b, r*.14)], c, r*.5),
                   ball("eye", [ln*.10, r*.92, 0], [r*.5, r*.25, r*.3], c, mode="sub")], at=list(at), rotate=[0, yaw, pitch])


def hangi_oven():
    EA, EAD, EAL = "#6d4a31", "#4e3321", "#85603f"
    rn = random.Random(8)
    earth = [grp("lip", [cyl("o", [0, .05, 0], .60, .13, EA, round=.9), cyl("i", [0, .12, 0], .44, .16, EAD, mode="sub", round=.4)]),
             cyl("floor", [0, .02, 0], .50, .04, EAD)]
    for i, (a, d) in enumerate(((200, .30), (222, .36), (248, .27), (180, .21))):
        earth.append(ball(f"heap{i}", [.62*math.cos(math.radians(a)), .03, -.62*math.sin(math.radians(a))*-1], [d*1.5, d*.9, d*1.2], EAL if i % 2 else EA, blend=.06))
    for i in range(14):
        a = rn.uniform(150, 290); q = rn.uniform(.58, .69); earth.append(chunk(f"clod{i}", [q*math.cos(math.radians(a)), .03, q*math.sin(math.radians(a))], [.09, .065, .08], EA if i % 2 else EAD, rn, 4, rot=rn.uniform(0, 180)))
    earth.append(box("ground", [0, -.5, 0], [3, 1, 3], EAD, mode="sub"))
    stones = []
    spots = [(0, 0)]+[(.17*math.cos(a), .17*math.sin(a)) for a in np.linspace(0, 6.28, 7)[:-1]]+[(.33*math.cos(a+.2), .33*math.sin(a+.2)) for a in np.linspace(0, 6.28, 12)[:-1]]
    for i, (x, z) in enumerate(spots):
        stones.append(chunk(f"stone{i}", [x+rn.uniform(-.02, .02), .09, z], [rn.uniform(.15, .19), .12, rn.uniform(.14, .18)], ["#5c5a57", "#6f6b66", "#4a4745"][i % 3], rn, 4, .6, rot=rn.uniform(0, 180)))
    baskets = [kete("basket_a", .17, .15, FLAX, FLAX_D, 12, at=(-.14, .13, .06)), kete("basket_b", .15, .135, FLAX_L, FLAX_D, 12, at=(.18, .13, -.08))]
    food_r, food_y, greens = [], [], []
    for i, (x, y, z, yaw, pi_) in enumerate(((-.19, .27, .09, 20, 8), (-.09, .28, .02, 110, -12), (-.14, .31, .08, 160, 4), (-.10, .27, .13, 60, 6))):
        food_r.append(kumara(f"kumara{i}", (x, y, z), .17, .042, yaw, pi_, "#8b3f5c" if i % 2 else "#a04a3c", i))
    for i, (x, y, z, yaw) in enumerate(((.15, .25, -.11, 30), (.23, .255, -.05, 100), (.18, .30, -.08, 160))):
        greens.append(grp(f"parcel{i}", [box("leaf", [0, 0, 0], [.13, .07, .10], "#58703a" if i % 2 else "#6c8440", round=.7), box("fold", [0, .04, 0], [.012, .04, .14], "#3e522a", mode="sub"), box("tie", [.03, 0, 0], [.02, .082, .112], "#8c7a40", round=.5)], at=[x, y, z], rotate=[0, yaw, 0]))
    # mat pushed aside, lapping the lip
    mat = [grp("mat", [box("m", [0, 0, 0], [.52, .032, .42], FLAX, round=.3), box("a", [0, .016, 0], [.008, .012, .5], FLAX_D, mode="sub", repeat=lin(9, 1, 1, .056)),
                       box("b", [0, .016, 0], [.6, .012, .008], FLAX_D, mode="sub", repeat=lin(1, 1, 7, 0, 0, .056)), box("band", [0, .012, .16], [.50, .016, .04], BLK)], at=[.62, .125, .22], rotate=[0, -28, -6]),
           grp("roll", [cyl("r", [0, 0, 0], .045, .40, FLAX_D, axis="x", round=.5), cyl("in", [0, 0, 0], .022, .6, BLK, axis="x", mode="sub")], at=[.84, .12, .11], rotate=[0, 62, 0])]
    spade = [rod("shaft", (.25, .06, .56), (-.42, .09, .60), .022, MWOOD_L, round=.5), grp("blade", [box("b", [0, 0, 0], [.22, .04, .13], MWOOD_L, round=.6)], at=[.33, .056, .555], rotate=[0, 4, 0])]
    return ("A hangi: a shallow pit inside a lip of dug earth, filled with hot stones, two flax baskets of kumara and leaf parcels set on them, the covering mat pushed aside and a wooden spade; steam socket.",
            tags("oven", ["hangi", "earth oven", "cooking pit", "feast pit", "fire pit"], {"Soil": M("soil"), "Stone": M("stone"), "Flax": M("flax"), "Vegetable": M("vegetable"), "Leaf": M("leaf"), "Wood": M("lumber")}, setting=["camp", "kitchen"],
                 sockets={"steam": {"for": "steam", "at": [0, .34, 0], "size": .6}}),
            [L("Soil", earth, 1.0), L("Stone", stones, .9), L("Flax", baskets+mat, .85), L("Vegetable", food_r, .7), L("Leaf", greens, .7), L("Wood", spade, .7)])


def kumara_basket():
    R_, H = .20, .17
    bask = [kete("kete", R_, H, FLAX, FLAX_D, 18), ringf("foot", .012, R_*.66, .012, FLAX_D), ringf("band", H*.72, R_*.975, .010, BLK)]
    red, pur, skin2 = [], [], []
    spots = [(-.08, .15, .05, 15, 5), (.08, .15, .05, -30, -8), (0, .15, -.09, 80, 3), (-.09, .165, -.04, 120, 10), (.09, .165, -.05, 55, -6), (.0, .175, .09, 175, 4),
             (-.045, .205, .02, -55, 16), (.055, .21, .0, 25, -14), (.0, .215, -.055, 140, 5), (.005, .25, .01, 80, -7)]
    for i, (x, y, z, yaw, pi_) in enumerate(spots):
        (pur if i % 2 == 0 else red).append(kumara(f"k{i}", (x, y, z), .165+.02*((i*7) % 3-1), .043+.004*(i % 2), yaw, pi_, "#7a3560" if i % 2 == 0 else "#a8473a", i))
    loose = [kumara("loose", (.20, .040, .17), .17, .042, -40, 0, "#a8473a", 1)]
    fill = [cyl("bed", [0, .09, 0], .15, .09, "#6d3048", round=.8)]
    return ("A round plaited flax kete with a black band, rim and two loop handles, heaped with red and purple kumara; one lies beside it.",
            tags("basket", ["kumara", "sweet potatoes", "flax basket", "kete", "vegetable basket"], {"Flax": M("flax"), "Flax_dyed": M("flax", finish=["painted"]), "Vegetable": M("vegetable"), "Vegetable_red": M("vegetable")}, "surface", setting=["kitchen", "market"]),
            [L("Flax", bask[:2], .85), L("Flax_dyed", bask[2:], .8), L("Vegetable", pur+fill, .65), L("Vegetable_red", red+loose, .65)])


def fish_dried_line():
    X, H = .74, 1.18
    posts = [grp("post", [cyl("p", [0, H/2+.03, 0], .050, H+.06, MWOOD, round=.25), cyl("knob", [0, H+.09, 0], .064, .08, MWOOD_L, round=.6),
                          sp("fork", [(0, H-.09, 0, .03), (0, H+.01, .075, .026)], MWOOD), sp("fork2", [(0, H-.09, 0, .03), (0, H+.01, -.075, .026)], MWOOD),
                          box("notch", [0, .80, .05], [.2, .022, .04], MWOOD_D, mode="sub", repeat=lin(1, 3, 1, 0, .07, 0))], at=[X, 0, 0], mirror="x"),
             chunk("foot_r", [X, .035, 0], [.22, .09, .24], STONE, random.Random(2), 6), chunk("foot_l", [-X, .035, 0], [.23, .09, .22], STONE_D, random.Random(3), 6),
             cyl("pole", [0, H, 0], .034, 2*X+.22, MWOOD_L, axis="x", round=.4)]
    ties = [cyl("lash", [X, H, 0], .066, .055, FLAX_D, axis="x", round=.5, mirror="x")]
    FL, SK, BONEC = "#d89a55", "#6d6a5e", "#f0d9ac"
    def split(n, s, ln):
        k = [prism("flesh_top", [(-.035, -.02), (.035, -.02), (.11, -ln*.42), (-.11, -ln*.42)], .050, FL), prism("flesh_low", [(-.11, -ln*.40), (.11, -ln*.40), (.045, -ln*.80), (-.045, -ln*.80)], .050, FL),
             prism("tail", [(-.015, -.01), (.015, -.01), (.078, .085), (-.078, .085)], .040, SK), prism("head", [(-.052, -ln*.78), (.052, -ln*.78), (.022, -ln), (-.022, -ln)], .062, SK),
             box("spine", [0, -ln*.42, .030], [.018, ln*.68, .022], BONEC, mode="sub"),
             grp("ribs_r", [box("r", [0, 0, 0], [.075, .013, .022], BONEC, mode="sub", rotate=[0, 0, -30])], at=[.047, -ln*.22, .030], repeat=lin(1, 5, 1, 0, -ln*.105, 0), mode="sub"),
             grp("ribs_l", [box("l", [0, 0, 0], [.075, .013, .022], BONEC, mode="sub", rotate=[0, 0, 30])], at=[-.047, -ln*.22, .030], repeat=lin(1, 5, 1, 0, -ln*.105, 0), mode="sub"),
             ball("eye", [.015, -ln*.89, .030], [.026]*3, BLK)]
        return grp(n, k)
    fish = [grp(f"fish{i}", [split("f", 1, ln)], at=[x, H+.005, z], rotate=[0, yaw, roll]) for i, (x, ln, yaw, roll, z) in enumerate(((-.56, .50, 14, 3, 0), (-.30, .56, -10, -2, .005), (.20, .53, 8, 2, 0), (.46, .48, -16, -3, -.005)))]
    eels = []
    for i, (x, z, drop1, drop2, c) in enumerate(((-.07, .0, .64, .46, "#4c4436"), (.04, 0, .50, .68, "#5a4c36"))):
        pts = [(x-.035, H-drop1, .055, .012), (x+.015, H-drop1*.72, .06, .026), (x-.020, H-drop1*.40, .058, .031), (x, H-.06, .054, .033), (x, H+.050, 0, .033), (x, H-.06, -.054, .033), (x+.025, H-drop2*.5, -.06, .029), (x-.015, H-drop2*.78, -.056, .022), (x+.015, H-drop2, -.052, .012)]
        eels.append(sp(f"eel{i}", pts, c))
        eels.append(ball(f"eelhead{i}", [x-.035, H-drop1-.01, .055], [.050, .085, .040], c, rotate=[0, 0, -20], blend=.0))
        eels.append(ball(f"eeleye{i}", [x-.030, H-drop1-.02, .074], [.018]*3, FLAX_L))
    return ("Two notched posts set in stones carry a lashed pole hung with four split fish, flesh and ribs to the front, and two eels draped over it.",
            tags("rack", ["dried fish", "fish line", "eel drying", "fish rack", "smoked fish"], {"Wood": M("lumber"), "Stone": M("stone"), "Flax": M("flax"), "Fish": M("fish_flesh", condition=["weathered"]), "Fish_eel": M("fish_flesh")}, setting=["harbour", "camp"]),
            [L("Wood", [posts[0], posts[3]], .75), L("Stone", posts[1:3], .95), L("Flax", ties, .9), L("Fish", fish, .7), L("Fish_eel", eels, .4)])


def shellfish_pile():
    R_, H = .20, .095
    bask = [kete("kete", R_, H, FLAX, FLAX_D, 20, handles=False)]
    bed = [cyl("bed", [0, .045, 0], .16, .045, FLAX_D, round=.6)]
    OUT, NAC, NAC2, NAC3 = "#8a5a48", "#2f9e93", "#3f6fb5", "#8fd0b4"
    outer, inner, inner2, lips = [], [], [], []
    def paua(i, at, rot, a=.085, b=.062):
        g = dict(at=list(at), rotate=list(rot))
        outer.append(grp(f"paua{i}", [ball("dome", [0, 0, 0], [2*a, .085, 2*b], OUT), box("open", [0, .5, 0], [1, 1, 1], OUT, mode="sub"), ball("bowl", [0, .004, 0], [2*a-.022, .060, 2*b-.022], OUT, mode="sub"),
                                      ball("spire", [a*.52, -.026, -b*.25], [.038, .030, .038], OUT, blend=.01), grp("holes", [ball("h", [0, 0, 0], [.012]*3, BLK)], at=[0, 0, 0]),
                                      *[ball(f"hole{j}", [a*.62*math.cos(t), -.014, b*.80*math.sin(t)+.004], [.015]*3, BLK, mode="sub") for j, t in enumerate(np.linspace(.6, 2.2, 5))]], **g))
        inner.append(grp(f"nacre{i}", [ball("lining", [0, .003, 0], [2*a-.016, .068, 2*b-.016], NAC), box("open", [0, .5, 0], [1, .994, 1], NAC, mode="sub"), ball("bowl", [0, .012, 0], [2*a-.030, .054, 2*b-.030], NAC, mode="sub")], **g))
        inner2.append(grp(f"swirl{i}", [ball("s1", [.008, -.022, 0], [a*.95, .016, b*.85], NAC2), ball("s2", [.022, -.017, -.006], [a*.50, .012, b*.42], NAC3)], **g))
    paua(0, (-.075, .158, .060), (24, 0, 12)); paua(1, (.088, .150, .040), (20, -35, -16)); paua(2, (.005, .150, -.090), (30, 70, 0), .08, .058); paua(3, (.155, .040, .180), (14, 30, 0), .078, .056)
    MUS, MUSG, FLESH = "#22303a", "#3c5a38", "#d8893c"
    mus, green = [], []
    def mussel(i, at, yaw, pitch=0, roll=0, ln=.125):
        t = [(-ln*.5, 0, 0, .008), (-ln*.22, 0, .004, .020), (ln*.12, 0, .006, .029), (ln*.36, 0, .002, .024), (ln*.47, 0, -.004, .011)]
        g = dict(at=list(at), rotate=[roll, yaw, pitch])
        mus.append(grp(f"mussel{i}", [sp("shell", t, MUS), sp("seam", [(-ln*.45, .030, .0, .004), (0, .034, .006, .004), (ln*.42, .028, 0, .004)], MUS, mode="sub")], **g))
        green.append(grp(f"lip{i}", [sp("lip", [(ln*.0, .006, .030, .010), (ln*.25, .006, .027, .012), (ln*.45, .002, .006, .010)], MUSG)], **g))
    for i, (p, yaw, pi_, ro) in enumerate((((-.10, .135, -.045), 40, 14, 20), ((.11, .130, -.055), -50, 8, -25), ((.02, .145, .110), 10, -6, 40), ((-.015, .165, .005), 115, 20, 0), ((.05, .178, -.02), -10, -12, -15), ((-.06, .18, -.01), 65, 8, 10), ((-.20, .028, .16), -30, 0, 0), ((-.13, .030, .22), 50, 0, 15))):
        mussel(i, p, yaw, pi_, ro)
    heap = [ball("heap", [0, .085, 0], [.33, .11, .33], "#2b3138")]
    return ("A low flax kete heaped with green-lipped mussels and open paua shells showing blue-green nacre; a shell and two mussels lie in front.",
            tags("shellfish", ["paua", "mussels", "seafood", "shell basket", "kai moana"], {"Flax": M("flax"), "Shell": M("shell"), "Shell_nacre": M("shell", finish=["polished"]), "Shell_blue": M("shell", finish=["polished"]), "Shell_mussel": M("shell"), "Shell_lip": M("shell")}, "surface", setting=["kitchen", "harbour"]),
            [L("Flax", bask+bed, .85), L("Shell", outer, .7), L("Shell_nacre", inner, .15), L("Shell_blue", inner2, .15), L("Shell_mussel", mus+heap, .25), L("Shell_lip", green, .3)])


def cloak_feather():
    R_, ZC = .62, -.62+.10
    YT, YB, WT, WB = 1.30, .24, .36, .54
    def trap(c, grow=0, lift=0, n="outline", **k):
        return prism(n, [(-WB-grow, YB+lift-grow), (WB+grow, YB+lift-grow), (WT+grow, YT+grow), (-WT-grow, YT+grow)], 1.2, c, **k)
    def shell(n, ri, ro, c): return grp(n, [cyl("o", [0, .75, ZC], ro, 1.6, c), cyl("i", [0, .75, ZC], ri, 2.0, c, mode="sub")])
    KIWI, KIWI_D, KIWI_L = "#7a5134", "#56361f", "#9a7048"
    def clip(c, grow=0, **k): return grp("clip", [trap(c, grow)], mode="intersect", **k)
    body = [shell("sheet", R_-.04, R_, FLAX_D), clip(FLAX_D), box("twine", [0, .52, ZC+R_-.04], [1.3, .012, .10], BLK, mode="sub", repeat=lin(1, 8, 1, 0, .095, 0))]
    # folds in the sheet
    folds = [rod(f"fold{i}", (x, YB-.05, ZC+math.sqrt(R_*R_-x*x)+.012), (x*.55, YT-.2, ZC+math.sqrt(R_*R_-(x*.55)**2)+.04), .022, FLAX_D, mode="sub", blend=.04) for i, x in enumerate((-.24, .20))]
    def rows(ys, c, n, phase, w=.070, h=.135, out=.008):
        m = round(2*math.pi*R_/.074); out_ = []
        for j, y in enumerate(ys):
            q = S("sphere", "feather", [0, y, 0], [w, h, .030], c, repeat=rad(m, R_+out+(.004 if j % 2 else 0)))
            out_.append(grp(f"{n}row{j}", [grp("turn", [q], rotate=[0, (phase+(j % 2)*.5)*360/m, 0])], at=[0, 0, ZC]))
        return out_
    ys = [round(1.21-.078*i, 3) for i in range(11)]
    feathers = rows(ys[0::2], KIWI, "f", 0)+[clip(KIWI, -.012)]
    feathers_d = rows(ys[1::2], KIWI_D, "g", .25)+[clip(KIWI_D, -.012)]
    tufts = rows([1.10, .79, .50], WHT, "t", .1, .030, .12, .020)
    for t_ in tufts: t_["children"][0]["children"][0]["repeat"] = rad(13, R_+.022)
    tufts += [clip(WHT, -.05)]
    # taniko border: black band, white and red triangles; fringe at the hem and collar
    band = lambda n, y0, y1, ro, c: grp(n, [shell("s", R_-.045, ro, c), box("slab", [0, (y0+y1)/2, 0], [3, y1-y0, 3], c, mode="intersect"), clip(c, .006)])
    black = [band("low", YB, YB+.20, R_+.024, BLK), band("top", YT-.055, YT+.006, R_+.024, BLK)]
    m = 40
    def tri(n, y, s, up_, c, ph):
        q = grp("one", [box("t", [0, 0, 0], [s*1.25, s*1.25, .022], c, rotate=[0, 0, 45])], at=[0, y, 0], repeat=rad(m, R_+.028))
        return grp(n, [grp("at", [grp("turn", [q], rotate=[0, ph*360/m, 0])], at=[0, 0, ZC]), clip(c, -.02)])
    white = [tri("tri_w", YB+.070, .045, 1, WHT, 0), band("line_w", YB+.150, YB+.172, R_+.032, WHT)]
    red = [tri("tri_r", YB+.118, .040, -1, MRED, .5), band("line_r", YB+.005, YB+.030, R_+.034, MRED), band("collar_r", YT-.035, YT-.012, R_+.032, MRED)]
    fringe = [grp("fringe", [grp("at", [cyl("s", [0, YB-.035, 0], .012, .13, FLAX_L, round=.8, repeat=rad(84, R_-.012))], at=[0, 0, ZC]), box("sector", [0, 0, ZC+R_], [2*WB-.03, 1.0, .5], FLAX_L, mode="intersect")])]
    # stand
    wood = [rod("pole", (0, 0, -.02), (0, YT+.06, .03), .035, MWOOD, round=.3), rod("bar", (-WT-.10, YT+.0, .0), (WT+.10, YT+.0, .0), .030, MWOOD, round=.4),
            ball("finial", [0, YT+.115, .03], [.10, .13, .10], MWOOD_L), ball("end", [WT+.11, YT, 0], [.085]*3, MWOOD_L, mirror="x"),
            box("foot", [0, .032, -.04], [.70, .064, .13], MWOOD, bevel=.2), box("foot_z", [0, .032, -.04], [.13, .064, .52], MWOOD, bevel=.2),
            box("cuts", [0, .065, -.04], [.018, .02, .6], MWOOD_D, mode="sub", repeat=lin(8, 1, 1, .08))]
    ties = [sp("cord", [(-WT+.02, YT-.01, ZC+math.sqrt(R_*R_-(WT-.02)**2), .016), (-.15, YT+.02, .09, .015), (0, YT-.06, .155, .015)], FLAX_L, mirror="x"),
            sp("cord_end", [(0, YT-.06, .155, .020), (.02, YT-.16, .158, .013), (.03, YT-.22, .148, .016)], FLAX_L)]
    return ("A feather cloak hung on a carved stand: a curved flax ground covered in overlapping brown feather rows with white tags, a black taniko border with white and red triangles, a flax fringe and neck ties.",
            tags("cloak", ["kahu huruhuru", "feather cloak", "kiwi cloak", "cape", "chief's cloak"], {"Flax": M("flax"), "Feather": M("feather"), "Feather_dark": M("feather"), "Feather_white": M("feather"), "Flax_black": M("flax", finish=["painted"]), "Flax_white": M("flax", finish=["painted"]), "Flax_red": M("flax", finish=["painted"]), "Flax_fringe": M("flax"), "Wood": M("lumber", finish=["carved"])}, setting=["home", "palace"]),
            [L("Flax", body+folds, .9), L("Feather", feathers+folds, .85), L("Feather_dark", feathers_d+folds, .85), L("Feather_white", tufts, .8), L("Flax_black", black, .8), L("Flax_white", white, .8), L("Flax_red", red, .8), L("Flax_fringe", fringe+ties, .85), L("Wood", wood, .65)])


def skirt_piupiu():
    Y = .80; R0, R1 = .185, .285
    def pt(t, L_, bow, extra=0):
        r = R0+(R1-R0)*t**.8+bow*math.sin(math.pi*t)+extra; return (0, Y-t*L_, r)
    flax, dark = [], []
    def strands(tag, n, ph, L_, bow, c):
        one = sp("s", [(*pt(t, L_, bow), .0125) for t in np.linspace(0, 1, 4)], c)
        flax.append(grp(f"set{tag}", [grp("one", [one], repeat=rad(n, .001))], rotate=[0, ph, 0]))
        flax.append(grp(f"tips{tag}", [grp("one", [cyl("tip", list(pt(.985, L_, bow)), .0145, .035, c, round=.6)], repeat=rad(n, .001))], rotate=[0, ph, 0]))
        for j, (a, b) in enumerate(((.22, .34), (.50, .58), (.74, .86))):
            seg = sp("d", [(*pt(t, L_, bow, .002), .0150) for t in np.linspace(a, b, 3)], BLK)
            dark.append(grp(f"band{tag}{j}", [grp("one", [seg], repeat=rad(n, .001))], rotate=[0, ph, 0]))
    strands("a", 30, 0, Y-.02, .008, FLAX_L); strands("b", 30, 6, Y-.055, -.012, FLAX); strands("c", 15, 3, Y-.015, .024, FLAX_L)
    belt = [cyl("waist", [0, Y+.012, 0], R0+.022, .085, FLAX, round=.35), cyl("hole", [0, Y+.012, 0], R0-.020, .3, FLAX_D, mode="sub"),
            box("twine", [0, Y+.034, 0], [.010, .02, .06], FLAX_D, mode="sub", repeat=rad(56, R0+.022))]
    taniko = [grp("diamond", [box("d", [0, 0, 0], [.040, .040, .016], BLK, rotate=[0, 0, 45])], at=[0, Y+.010, 0], repeat=rad(20, R0+.020)),
              ringf("edge_top", Y+.050, R0+.016, .010, BLK), ringf("edge_low", Y-.030, R0+.016, .010, BLK)]
    red = [grp("chip", [box("d", [0, 0, 0], [.022, .022, .018], MRED, rotate=[0, 0, 45])], at=[0, Y+.010, 0], repeat=rad(20, R0+.0215))]
    ties = [sp("tie", [(.0, Y+.01, R0+.025, .022), (.04, Y-.03, R1+.01, .013), (.055, Y-.20, R1+.015, .012)], FLAX_D),
            sp("tie2", [(.0, Y+.01, R0+.025, .022), (-.035, Y-.04, R1+.008, .013), (-.03, Y-.24, R1+.02, .012)], FLAX_D), ball("knot", [0, Y+.01, R0+.03], [.065, .05, .045], FLAX_D)]
    return ("A piupiu: two rows of rolled flax strands with black dyed bands hanging full and uneven from a woven waistband with black and red taniko and a tied cord.",
            tags("skirt", ["piupiu", "flax skirt", "grass skirt", "haka skirt", "kilt"], {"Flax": M("flax"), "Flax_black": M("flax", finish=["painted"]), "Flax_red": M("flax", finish=["painted"]), "Flax_belt": M("flax")}, setting=["home"]),
            [L("Flax", flax, .7), L("Flax_black", dark+taniko, .75), L("Flax_red", red, .8), L("Flax_belt", belt+ties, .85)])


def poi_pair():
    R_ = .062
    flax, blk, red, white, cord = [], [], [], [], []
    def poi(i, x, z, y):
        k = [ball("ball", [0, 0, 0], [2*R_]*3, FLAX_L),
             grp("plait", [box("g", [0, 0, 0], [.0055, R_*2.4, .012], FLAX_D, rotate=[0, 0, 35])], repeat=rad(12, R_-.001), mode="sub"),
             grp("plait2", [box("g", [0, 0, 0], [.0055, R_*2.4, .012], FLAX_D, rotate=[0, 0, -35])], repeat=rad(12, R_-.001), mode="sub")]
        flax.append(grp(f"poi{i}", k, at=[x, y, z]))
        band = lambda n, dy, h, c, grow: grp(n, [ball("s", [0, 0, 0], [2*(R_+grow)]*3, c), box("slab", [0, dy, 0], [1, h, 1], c, mode="intersect")], at=[x, y, z])
        red.append(band(f"mid{i}", 0, .030, MRED, .0035))
        blk.extend([band(f"up{i}", .026, .014, BLK, .0045), band(f"dn{i}", -.026, .014, BLK, .0045)])
        white.append(grp(f"teeth{i}", [grp("one", [box("t", [0, 0, 0], [.016, .016, .012], WHT, rotate=[0, 0, 45])], repeat=rad(12, R_+.002))], at=[x, y, z]))
        flax.append(grp(f"tassel{i}", [grp("one", [sp("s", [(0, y-R_*.82, .012, .012), (0, .035, .040, .011), (0, .010, .062, .010)], FLAX)], repeat=rad(12, .001)), cyl("neck", [0, y-R_-.004, 0], .026, .028, FLAX_D, round=.5)], at=[x, 0, z]))
    poi(0, -.085, .030, .140); poi(1, .080, -.020, .128)
    top = (0.0, .41, 0.0)
    for i, (a, b) in enumerate((((-.085, .195, .030), (-.070, .31, .045)), ((.080, .183, -.020), (.085, .30, -.01)))):
        pts = [(*a, .012), (*b, .012), (-.02 if i == 0 else .02, .385, .008, .012), (*top, .012)]
        cord.append(sp(f"cord{i}", pts, FLAX_D))
        c_ = curve3([p[:3] for p in pts])
        cord.append(grp(f"knots{i}", [ball(f"k{j}", R(c_[q]), [.031, .026, .031], FLAX) for j, q in enumerate(range(3, len(c_)-3, 4))]))
        blk.append(ball(f"cap{i}", [a[0], a[1]+.004, a[2]], [.040, .024, .040], BLK))
    cord += [ringf("loop", 0, .030, .010, BLK)]
    cord[-1] = grp("loop", [grp("turned", [ringf("r", 0, .030, .011, FLAX_D)], rotate=[90, 0, 0])], at=[0, .438, 0])
    return ("A pair of poi: plaited flax balls banded in red, black and white with flax tassels, on knotted plaited cords joined in a finger loop.",
            tags("poi", ["poi balls", "dance balls", "juggling balls", "maori toy"], {"Flax": M("flax"), "Flax_red": M("flax", finish=["painted"]), "Flax_black": M("flax", finish=["painted"]), "Flax_white": M("flax", finish=["painted"]), "Rope": M("flax")}, "surface", setting=["home"]),
            [L("Flax", flax, .85), L("Flax_red", red, .7), L("Flax_black", blk, .7), L("Flax_white", white, .7), L("Rope", cord, .85)])


def kite_bird():
    BARK, BARK2, REED = "#d8bd86", "#b8925a", "#7e5f30"
    cloth, cloth2, reed, wood, red, shell, feath = [], [], [], [], [], [], []
    Y = 1.28
    wing = [(0.05, Y+.22), (1.18, Y+.02), (.50, Y-.34), (0.05, Y-.42)]
    for s in (1, -1):
        pts = [(s*x, y) for x, y in wing]
        cloth.append(grp(f"wing{s}", [prism("sail", pts if s > 0 else pts[::-1], .040, BARK), box("strips", [0, Y, .024], [.012, 2, .016], BARK2, mode="sub", repeat=lin(14, 1, 1, .165))]))
        for i, (a, b) in enumerate(zip(wing, wing[1:]+wing[:1])):
            if i < 3: reed.append(rod(f"edge{s}{i}", (s*a[0], a[1], 0), (s*b[0], b[1], 0), .028, REED, round=.6))
        for i, b in enumerate(((1.18, Y+.02), (.50, Y-.34), (.80, Y+.09))):
            reed.append(rod(f"rib{s}{i}", (0, Y-.10, .030), (s*b[0], b[1], .026), .018, REED, round=.6))
        for i, (p, a) in enumerate((((1.18, Y+.02), -100), ((.86, Y-.14), -150), ((.50, Y-.34), -170))):
            for j, (da, c) in enumerate(((-20, "#3c2c22"), (8, WHT), (30, "#3c2c22"))):
                t = math.radians(a+da); d = (math.cos(t), math.sin(t)); ln = .20 if j == 1 else .16
                feath.append(grp(f"plume{s}{i}{j}", [almond("v", [0, ln/2, 0], .032, ln/2, .030, c)], at=[s*p[0], p[1], .004*j], rotate=[0, 0, s*(math.degrees(math.atan2(d[1], d[0]))-90)]))
    cloth2 = [prism("body", [(-.13, Y+.24), (.13, Y+.24), (.19, Y-.20), (-.19, Y-.20)], .070, BARK2), prism("belly", [(-.19, Y-.18), (.19, Y-.18), (.07, .62), (-.07, .62)], .060, BARK2),
              prism("tail", [(-.06, .66), (.06, .66), (.30, .06), (-.30, .06)], .040, BARK2),
              box("strips", [0, .4, .024], [.012, .7, .016], BARK, mode="sub", repeat=lin(5, 1, 1, .09))]
    reed += [rod("spine", (0, .03, .044), (0, Y+.30, .050), .026, REED, round=.6), rod("tail_bar", (-.30, .07, .01), (.30, .07, .01), .030, REED, round=.6),
             rod("tail_l", (-.06, .66, .02), (-.30, .06, .012), .020, REED, round=.6), rod("tail_r", (.06, .66, .02), (.30, .06, .012), .020, REED, round=.6),
             rod("cross", (-.15, Y+.06, .046), (.15, Y+.06, .046), .022, REED, round=.6)]
    lash_ = [cyl(f"lash{i}", [0, y, .046], .042, .045, "#4b3a26", round=.5) for i, y in enumerate((.64, Y-.20, Y+.06))]
    # head: a carved mask
    hy = Y+.45
    wood = [ball("head", [0, hy, .045], [.36, .42, .15], MWOOD, blend=.02), ball("crown", [0, hy+.15, .04], [.30, .17, .13], MWOOD, blend=.04),
            sp("brow", [(-.155, hy+.040, .105, .026), (-.085, hy+.105, .128, .032), (-.012, hy+.040, .130, .030)], MWOOD_L, .012, mirror="x"),
            ball("eyesock", [.077, hy+.025, .128], [.105, .085, .07], MWOOD_D, mode="sub", mirror="x", blend=.008),
            ball("nose", [0, hy-.015, .128], [.062, .11, .055], MWOOD_L, blend=.018), ball("nostril", [.030, hy-.05, .125], [.045, .042, .045], MWOOD_L, mirror="x", blend=.012),
            ball("mouth", [0, hy-.115, .122], [.19, .085, .09], MWOOD_D, mode="sub", blend=.006),
            sp("lip_up", [(-.11, hy-.105, .103, .018), (-.05, hy-.068, .128, .020), (0, hy-.085, .132, .020), (.05, hy-.068, .128, .020), (.11, hy-.105, .103, .018)], MWOOD_L, .008),
            sp("lip_dn", [(-.11, hy-.105, .103, .018), (-.06, hy-.158, .115, .020), (0, hy-.170, .118, .020), (.06, hy-.158, .115, .020), (.11, hy-.105, .103, .018)], MWOOD_L, .008),
            box("crown_cut", [0, hy+.175, .11], [.014, .12, .05], MWOOD_D, mode="sub", repeat=lin(5, 1, 1, .052))]
    red = [sp("tongue", [(0, hy-.12, .10, .032), (0, hy-.19, .14, .030), (0, hy-.26, .11, .018)], MRED, .02)]
    shell = [grp("eye", [ball("e", [0, 0, 0], [.078, .060, .034], "#46b0a8"), ball("pupil", [0, 0, .018], [.030, .030, .020], BLK)], at=[.077, hy+.022, .103], mirror="x")]
    return ("A manu aute bird kite: bark-cloth wings on a reed frame with stitched strips, feather plumes at the wing edges, a long flared tail and a carved mask head with paua eyes and tongue out.",
            tags("kite", ["bird kite", "manu", "manu aute", "maori kite", "flying toy"], {"Cloth": M("cloth"), "Bark": M("bark"), "Reed": M("reed"), "Flax": M("flax"), "Wood": M("lumber", finish=["carved"]), "Paint": M("wood", finish=["painted"]), "Shell": M("shell", finish=["polished"]), "Feather": M("feather")}, setting=["home"]),
            [L("Cloth", cloth, .9), L("Bark", cloth2, .9), L("Reed", reed, .7), L("Flax", lash_, .9), L("Wood", wood, .55), L("Paint", red, .5), L("Shell", shell, .15), L("Feather", feath, .8)])


def tattoo_chisel_set():
    mat = [box("mat", [0, .006, 0], [.34, .012, .25], FLAX, round=.3), box("a", [0, .012, 0], [.0035, .006, .3], FLAX_D, mode="sub", repeat=lin(17, 1, 1, .020)),
           box("b", [0, .012, 0], [.4, .006, .0035], FLAX_D, mode="sub", repeat=lin(1, 1, 12, 0, 0, .020))]
    edge = [box("edge", [0, .008, .115], [.345, .016, .022], BLK, round=.4, mirror="z")]
    wood, bone, ties = [], [], []
    for i, (x, z, yaw, ln, cw) in enumerate(((-.120, .0, 4, .17, .030), (-.070, -.005, -3, .185, .042), (-.018, .004, 6, .16, .022))):
        g = dict(at=[x, .012, z], rotate=[0, yaw, 0])
        wood.append(grp(f"handle{i}", [rod("h", (0, .011, .092), (0, .012, -ln+.09), .0105, MWOOD_L, round=.6), ball("butt", [0, .012, .092], [.026, .022, .022], MWOOD)], **g))
        bone.append(grp(f"comb{i}", [box("blade", [cw/2+.004, .011, -ln+.098], [cw+.012, .014, .046], BONE, round=.2), box("teeth", [.012, .011, -ln+.085], [.0045, .03, .012], BONE, mode="sub", repeat=lin(1, 1, 1))], **g))
        bone[-1]["children"][1] = grp("cuts", [box("t", [0, 0, 0], [.005, .03, .034], BONE, mode="sub", repeat=lin(max(2, int(cw/.010)), 1, 1, .0100))], at=[cw/2+.006, .011, -ln+.075], mode="sub")
        ties.append(grp(f"tie{i}", [cyl("t", [0, 0, 0], .0145, .024, FLAX_D, round=.4), grp("g", [cyl("o", [0, 0, 0], .02, .003, BLK), cyl("in", [0, 0, 0], .0125, .02, BLK, mode="sub")], mode="sub")], at=[0, .012, -ln+.098], **{}))
        ties[-1] = grp(f"tie{i}", [grp("turned", [ties[-1]["children"][0], ties[-1]["children"][1]], at=[0, .012, -ln+.098], rotate=[90, 0, 0])], **g)
    mallet = [grp("mallet", [sp("handle", [(0, 0, .095, .010), (0, 0, .03, .0105), (0, 0, -.015, .012)], MWOOD), ball("pommel", [0, 0, .100], [.030, .022, .024], MWOOD_L),
                             box("head", [0, 0, -.062], [.040, .024, .11], MWOOD, round=.75), box("line", [0, .012, -.062], [.004, .008, .085], MWOOD_D, mode="sub"),
                             box("nick", [0, .012, -.062], [.05, .008, .004], MWOOD_D, mode="sub", repeat=lin(1, 1, 5, 0, 0, .016))], at=[.042, .024, .0], rotate=[0, -10, 0])]
    px, pz = .115, -.030
    pot = [grp("pot", [lathe("body", [0, 0, 0], [[.028, 0], [.045, .012], [.052, .034], [.046, .058], [.037, .068], [.040, .076]], MWOOD_D),
                       cyl("mouth", [0, .076, 0], .029, .05, BLK, mode="sub"), ringf("g1", .026, .052, .0035, BLK, mode="sub"), ringf("g2", .048, .051, .0035, BLK, mode="sub"),
                       box("notch", [0, .037, 0], [.006, .016, .008], BLK, mode="sub", repeat=rad(16, .051))], at=[px, .011, pz], size=.85)]
    lid = [grp("lid", [cyl("disc", [0, .007, 0], .037, .014, MWOOD_L, round=.4), ball("knob", [0, .020, 0], [.024, .022, .024], MWOOD)], at=[.118, .012, .060])]
    cake = [ball("pigment", [px, .036, pz], [.050, .028, .050], "#1d2226")]
    return ("Tattooing tools on a plaited mat: three uhi with toothed bone combs bound to wooden handles, a carved mallet, a small carved pigment pot and its lid.",
            tags("tattoo_tools", ["chisel set", "ta moko", "uhi", "tattoo kit", "tattoo chisels"], {"Flax": M("flax"), "Flax_black": M("flax", finish=["painted"]), "Wood": M("lumber", finish=["carved"]), "Bone": M("bone"), "Flax_cord": M("flax"), "Charcoal": M("charcoal")}, "surface", setting=["workshop", "home"]),
            [L("Flax", mat, .85), L("Flax_black", edge, .8), L("Wood", wood+mallet+pot+lid, .5), L("Bone", bone, .4), L("Flax_cord", ties, .85), L("Charcoal", cake, .7)])


def loom_weaving_pegs():
    X = .58; Y = 1.04
    peg = [grp("peg", [lathe("shaft", [0, 0, 0], [[.022, 0], [.036, .12], [.040, .80], [.034, 1.05], [.030, 1.10]], MWOOD),
                       ball("head", [0, 1.16, 0], [.11, .15, .095], MWOOD_L), ball("crest", [0, 1.24, 0], [.07, .06, .06], MWOOD_L, blend=.012),
                       ball("eye", [.027, 1.175, .046], [.036, .032, .025], MWOOD_D, mode="sub", mirror="x"), ball("mouth", [0, 1.125, .045], [.065, .026, .035], MWOOD_D, mode="sub"),
                       cyl("ring", [0, .93, 0], .05, .022, MWOOD_L, round=.5, repeat=lin(1, 3, 1, 0, -.05, 0)),
                       box("notch", [0, .45, 0], [.014, .05, .02], MWOOD_D, mode="sub", repeat=rad(8, .040))], at=[X, 0, 0], mirror="x")]
    base = [chunk("base_r", [X, .03, 0], [.20, .08, .26], "#6d4a31", random.Random(1), 5, .5), chunk("base_l", [-X, .03, 0], [.22, .08, .24], "#6d4a31", random.Random(7), 5, .5)]
    def wave(x): return .030*math.sin(x*9.5)
    cloth, warp, black, red, white = [], [], [], [], []
    W_ = .47; n = 20
    for i in range(n):
        x = -W_+2*W_*i/(n-1); z = wave(x); low = .10+.05*math.sin(i*2.3)
        warp.append(sp(f"warp{i}", [(x, .70, z, .012), (x+.006, .42, z*1.2+.004, .011), (x-.008*math.sin(i), low, z*1.5, .012)], FLAX_L))
        cloth.append(sp(f"col{i}", [(x, Y-.01, z*.4, .027), (x, .88, z*.8, .027), (x, .68-.03*(x/W_), z, .026)], FLAX))
    for j, y in enumerate((.96, .89, .82, .75)):
        cloth.append(sp(f"weft{j}", [(x, y-.02*(x/W_)*(j/3), wave(x)*(.5+j/6)+.020, .012) for x in np.linspace(-W_-.01, W_+.01, 15)], FLAX_D))
    def line(nm, y0, y1, c, out):
        return sp(nm, [(x, y0 if i % 2 == 0 else y1, wave(x)+.028, out) for i, x in enumerate(np.linspace(-W_, W_, 25))], c)
    black = [sp("top_band", [(x, .995, wave(x)*.4+.022, .018) for x in np.linspace(-W_-.01, W_+.01, 15)], BLK), line("zig", .705, .775, BLK, .014)]
    red = [sp("red_band", [(x, .683-.012*(x/W_), wave(x)+.024, .015) for x in np.linspace(-W_, W_, 15)], MRED)]
    white = [line("zig_w", .735, .800, WHT, .011)]
    cord = [sp("cord", [(-X, Y+.015, 0, .016), (-.30, Y-.008, wave(-.30)*.4, .016), (0, Y-.015, 0, .016), (.30, Y-.008, wave(.30)*.4, .016), (X, Y+.015, 0, .016)], FLAX_D),
            cyl("wrap", [X, Y+.015, 0], .048, .04, FLAX_D, round=.5, mirror="x")]
    hank = [sp("hank", [(.64, .80, .04, .016), (.67, .62, .06, .045), (.65, .48, .05, .018)], FLAX_L), sp("hang", [(.60, 1.0, .03, .012), (.645, .80, .045, .016)], FLAX_D)]
    return ("Two carved weaving pegs set in clods with a cord between them and a half-woven cloak hanging from it: a twined upper part with a taniko band, loose warp threads below, a spare hank on one peg.",
            tags("loom", ["weaving pegs", "turuturu", "cloak weaving", "flax weaving", "half woven cloak"], {"Wood": M("lumber", finish=["carved"]), "Soil": M("soil"), "Flax": M("flax"), "Flax_warp": M("flax"), "Flax_black": M("flax", finish=["painted"]), "Flax_red": M("flax", finish=["painted"]), "Flax_white": M("flax", finish=["painted"])}, setting=["workshop", "home"]),
            [L("Wood", peg, .6), L("Soil", base, 1.0), L("Flax", cloth+cord, .85), L("Flax_warp", warp+hank, .8), L("Flax_black", black, .8), L("Flax_red", red, .8), L("Flax_white", white, .8)])


def fern_tree():
    TK, TKD, TKL = "#6b4a32", "#3c2a1c", "#8a6342"
    TOP = 2.05
    trunk = [lathe("core", [0, 0, 0], [[.22, 0], [.165, .14], [.135, .50], [.125, 1.40], [.135, 1.90], [.165, TOP], [.09, TOP+.14]], TK)]
    for j in range(17):
        y = .24+j*.105; r = .135 if y < 1.6 else .14+.06*(y-1.6)
        trunk.append(grp(f"scales{j}", [grp("ring", [grp("stub", [box("s", [0, 0, 0], [.085, .085, .06], TKL if j > 12 else TK, round=.3, rotate=[0, 0, 45]),
                                                                  ball("scar", [0, .006, .036], [.038, .052, .03], TKD, mode="sub")], rotate=[-10, 0, 0])], at=[0, y, 0], repeat=rad(9, r))], rotate=[0, 20*(j % 2), 0]))
    for i, (a, ln) in enumerate(((30, .34), (150, .30), (262, .36))):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); trunk.append(sp(f"root{i}", [(.11*c, .18, .11*s, .075), (ln*c, .03, ln*s, .030)], TKD, .05))
    GT, GT2, UND, RIB = "#4f7d35", "#679440", "#b9ccb4", "#8a7a3a"
    def frond(path, n, wmax, c):
        P = curve3(path); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; T = d[-1]
        at = lambda s: V(*[np.interp(s, d, P[:, k]) for k in range(3)])
        top, under = [], []
        for i in range(n):
            u = .12+.83*i/(n-1); p = at(u*T); t = at(min(T, u*T+.02))-at(u*T-.02); t /= np.linalg.norm(t)
            side = V(1, 0, 0); nn = np.cross(t, side); nn /= np.linalg.norm(nn)
            if nn[1] < 0: nn = -nn
            ln = wmax*(.45+.55*math.sin(math.pi*min(1, u*.95)**.8))*(1 if u < .85 else .75)
            for s in (1, -1):
                dirv = side*s*.90+t*.45-nn*.16; dirv /= np.linalg.norm(dirv)
                y_ = dirv; z_ = nn-y_*(nn@y_); z_ /= np.linalg.norm(z_); rot_ = euler(np.column_stack([np.cross(y_, z_), y_, z_]))
                mid = p+dirv*ln*.5
                top.append(S("sphere", f"l{i}{s}", R(mid), [T/n*.88, ln, .042], c, rotate=rot_))
                under.append(S("sphere", f"u{i}{s}", R(mid-z_*.020), [T/n*.66, ln*.92, .040], UND, rotate=rot_))
        rib = [sp("rib", [(*at(s), .036*(1-.65*s/T)) for s in np.linspace(0, T, 12)], RIB)]
        return top, under, rib
    big = [(0, TOP+.05, .06), (0, TOP+.55, .42), (0, TOP+.66, .90), (0, TOP+.48, 1.38), (0, TOP+.10, 1.72)]
    young = [(0, TOP+.10, .03), (0, TOP+.66, .20), (0, TOP+.96, .52), (0, TOP+.92, .92)]
    low = [(0, TOP-.02, .10), (0, TOP+.20, .55), (0, TOP+.08, 1.05), (0, TOP-.40, 1.42)]
    leaf, under, ribs = [], [], []
    for nm, path, n, w, c, k, ph in (("big", big, 13, .36, GT, 6, 0), ("young", young, 10, .25, GT2, 3, 30), ("low", low, 11, .30, GT, 3, 90)):
        t_, u_, r_ = frond(path, n, w, c)
        for out, parts in ((leaf, t_), (under, u_), (ribs, r_)):
            out.append(grp(f"{nm}_fronds", [grp("frond", parts, repeat=rad(k, .001))], rotate=[0, ph, 0]))
    koru = []
    for i, (a, h) in enumerate(((10, .46), (135, .36), (250, .28))):
        pts = [(0, TOP, .04, .040), (0, TOP+h*.6, .08, .034)]
        for t in np.linspace(0, 1, 14):
            q = math.pi-t*3.6*math.pi/2*1.6; r_ = .095*(1-.6*t); pts.append((0, TOP+h*.6+r_*math.sin(q)+.02, .08+.095+r_*math.cos(q), .032*(1-.4*t)))
        koru.append(grp(f"koru{i}", [sp("k", pts, "#8f7a3c")], rotate=[0, a, 0]))
    return ("A silver tree fern: a slender trunk covered in scale stubs with leaf scars and a flared root base, a crown of long arching fronds of paired leaflets on midribs with silver undersides, and curled new fronds in the middle.",
            tags("tree", ["tree fern", "silver fern", "ponga", "fern", "jungle plant"], {"Wood": M("wood"), "Leaf": M("leaf"), "Leaf_under": M("leaf"), "Leaf_stem": M("leaf")}, setting=["forest", "garden"]),
            [L("Wood", trunk, .95), L("Leaf", leaf, .75), L("Leaf_under", under, .6), L("Leaf_stem", ribs+koru, .7)])


MAORI = {"hangi_oven": "kitchen", "kumara_basket": "food", "fish_dried_line": "food", "shellfish_pile": "food", "cloak_feather": "clothing", "skirt_piupiu": "clothing",
         "poi_pair": "toys", "kite_bird": "toys", "tattoo_chisel_set": "tools", "loom_weaving_pegs": "workshop", "fern_tree": "plants"}
TYPES.update({t: f"maori/props/{c}" for t, c in MAORI.items()})

def main(names):
    memo = ROOT / "_scratch/ex03/numbers.json"
    nums = json.load(open(memo)) if memo.exists() else {}
    for t in names:
        d = ROOT / TYPES[t] / t / "candidates"; d.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        about, tg, layers = globals()[t]()
        json.dump({"about": about, "tags": tg, "layers": layers}, open(d / f"{nums[t]}.json", "w"), indent=1, default=float)
        json.dump(nums, open(memo, "w"))
    print(" ".join(f"{TYPES[t]}/{t}:{nums[t]}" for t in names))


if __name__ == "__main__":
    main(sys.argv[1:] or list(TYPES))
