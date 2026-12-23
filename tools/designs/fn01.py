"""FN01, First Nations props: dugout canoe, three paddles, three bentwood boxes, box drum, three spoons, painted hat.
Usage: python tools/designs/fn01.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)
Painted patterns are flat inlaid formline (ovoids, eyes, lips, U forms). Generic forms, not copies of one real work."""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, lin, lathe, almond, almond_ring, L
from he04 import ovoid, BLACK, RED, GREEN, CREAM

def inflate(shapes, d, c):
    """he04's inflate, lathes too."""
    out = []
    for x in shapes:
        y = json.loads(json.dumps(x, default=float)); e = -d if y.get("mode") == "sub" else d
        if "children" in y: y["children"] = inflate(y["children"], e, c)
        else:
            y["color"] = c
            if "profile" in y: y["profile"] = [[round(max(0, r+e), 4), h] for r, h in y["profile"]]
            elif "points" in y: y["points"] = [[*p[:3], round(max(.01, p[3]+e), 4)] for p in y["points"]]
            else: y["size"] = [round(max(.001, s+2*e), 4) for s in y["size"]]
        out.append(y)
    return out
def paint(n, skin, outline, c, rise):
    return grp(n, [grp("outline", [{**x, **({} if "children" in x else {"color": c})} for x in outline]), grp("skin", inflate(skin, rise, c), mode="intersect")])


PALE, TAN, BROWN, DARK = "#c9a06a", "#b07f4b", "#8a5a34", "#4f321f"


def spl(n, pts, c, **k): return {"name": n, "points": [[round(float(v), 4) for v in p] for p in pts], "color": c, "blend": k.pop("blend", 0), "curvature": 1, **k}
def wood(mat="cedar", painted=False, **k): return {"material": mat, **({"finish": ["painted"]} if painted else {}), **k}
def tags(is_, aka, mount, layers, **k): return {"schema": 1, "is": is_, "aka": aka, "mount": mount, "layers": layers, **k}


# ---------------------------------------------------------------- flat formline, drawn in local x, y facing +z
# u = how far the lowest colour stands proud; each higher colour stands a little further
def D(u, k): return 2*u*k
def oring(n, x, y, w, h, wi, hi, c, u, dy=0, ang=0):
    return grp(n, [ovoid("o", [0, 0, 0], w, h, c, depth=D(u, 1.7)), ovoid("i", [0, dy, 0], wi, hi, c, depth=1, mode="sub")], at=[x, y, 0], rotate=[0, 0, ang])
def uform(n, x, y, w, h, u, c=RED, ang=0, k=1.0):
    return grp(n, [ovoid("o", [0, 0, 0], w, h, c, depth=D(u, k), ang=(0, 0, 180)), box("slot", [0, h*.30, 0], [w*.40, h*.90, 1], c, mode="sub", round=.9)], at=[x, y, 0], rotate=[0, 0, ang])
def eye_(n, x, y, hw, hh, u, field=CREAM):
    """Almond eye: black lid line, pale white, round black iris."""
    return grp(n, [almond("lid", [0, 0, 0], hh, hw, D(u, 2.0), BLACK, rotate=[0, 0, 90]), almond("white", [0, 0, 0], hh*.68, hw*.76, D(u, 2.4), field, rotate=[0, 0, 90]),
                   cyl("iris", [0, 0, 0], min(hh*.60, hw*.4), D(u, 2.9), BLACK, axis="z")], at=[x, y, 0])
def eye_unit(n, x, y, w, h, u, field=GREEN, ang=0):
    """A big eye: black ovoid with a heavy brow, coloured socket, almond eye."""
    return grp(n, [oring("socket", 0, 0, w, h, w*.76, h*.66, BLACK, u, dy=-h*.06), ovoid("field", [0, -h*.07, 0], w*.64, h*.52, field, depth=D(u, 1.0)),
                   eye_("eye", 0, -h*.08, w*.29, h*.19, u)], at=[x, y, 0], rotate=[0, 0, ang])
def mouth(n, x, y, w, h, u, teeth=0):
    """Wide lips: black ovoid line, red inside, a parting line."""
    kids = [oring("line", 0, 0, w, h, w*.88, h*.66, BLACK, u), ovoid("lips", [0, 0, 0], w*.82, h*.56, RED, depth=D(u, 1.0)), box("parting", [0, 0, 0], [w*.74, h*.11, D(u, 2.0)], BLACK, round=.8)]
    if teeth:
        kids += [box("teeth", [0, 0, 0], [w*.6, h*.34, D(u, 2.2)], CREAM, round=.3), box("gaps", [0, 0, 0], [w*.018, h*.36, D(u, 2.6)], BLACK, repeat=lin(teeth, 1, 1, w*.6/(teeth+.4), 0, 0))]
    return grp(n, kids, at=[x, y, 0])
def nose(n, x, y, w, h, u):
    return grp(n, [uform("bridge", 0, 0, w, h, u, BLACK, ang=180, k=2.0), ball("nostril", [w*.34, -h*.34, 0], [w*.5, h*.3, D(u, 3)], RED, mirror="x"),
                   ovoid("tip", [0, -h*.14, 0], w*.34, h*.42, RED, depth=D(u, 1.2))], at=[x, y, 0])


def face_A(W, H, u):
    """Big eyes that fill the upper half, nose between, one wide toothed mouth."""
    return [eye_unit("eye_r", W*.255, H*.17, W*.42, H*.46, u), eye_unit("eye_l", -W*.255, H*.17, W*.42, H*.46, u),
            nose("nose", 0, H*.06, W*.11, H*.27, u), uform("brow_u", 0, H*.35, W*.11, H*.17, u),
            mouth("mouth", 0, -H*.26, W*.68, H*.27, u, teeth=5),
            grp("cheek", [uform("u", W*.425, -H*.20, W*.12, H*.36, u), uform("u_in", W*.425, -H*.21, W*.035, H*.17, u, BLACK, k=2)]),
            grp("cheek_l", [uform("u", -W*.425, -H*.20, W*.12, H*.36, u), uform("u_in", -W*.425, -H*.21, W*.035, H*.17, u, BLACK, k=2)]),
            uform("chin_r", W*.13, -H*.43, W*.14, H*.10, u), uform("chin_l", -W*.13, -H*.43, W*.14, H*.10, u)]
def side_A(W, H, u):
    """The narrow end: two tall eyes, a long nose, a small mouth, red feather forms below."""
    return [eye_unit("eye_r", W*.235, H*.14, W*.40, H*.54, u, field=CREAM), eye_unit("eye_l", -W*.235, H*.14, W*.40, H*.54, u, field=CREAM),
            nose("nose", 0, -H*.02, W*.15, H*.34, u), mouth("mouth", 0, -H*.27, W*.52, H*.17, u),
            uform("foot_r", W*.34, -H*.34, W*.16, H*.24, u), uform("foot_l", -W*.34, -H*.34, W*.16, H*.24, u), uform("top", 0, H*.38, W*.3, H*.12, u)]


def frame_(W, H, t, u, c=BLACK):
    return grp("frame", [box("o", [0, 0, 0], [W, H, D(u, 1.5)], c, round=.12), box("i", [0, 0, 0], [W-2*t, H-2*t, 1], c, mode="sub", round=.12)])
def face_B(W, H, u):
    """Framed: a head between two columns of red U forms, a second small green face below it."""
    col = lambda s: [uform(f"col{s}{i}", s*W*.405, H*(.25-.25*i), H*.21, W*.115, u, ang=s*90) for i in range(3)]
    return [frame_(W*.99, H*.97, H*.035, u), *col(1), *col(-1),
            eye_unit("eye_r", W*.155, H*.20, W*.27, H*.38, u, field=CREAM), eye_unit("eye_l", -W*.155, H*.20, W*.27, H*.38, u, field=CREAM),
            uform("forehead", 0, H*.37, W*.10, H*.11, u),
            oring("small_face", 0, -H*.21, W*.36, H*.40, W*.29, H*.29, BLACK, u),
            ovoid("small_field", [0, -H*.21, 0], W*.26, H*.25, GREEN, depth=D(u, 1.0)),
            eye_("small_eye_r", W*.065, -H*.16, W*.048, H*.045, u), eye_("small_eye_l", -W*.065, -H*.16, W*.048, H*.045, u),
            mouth("small_mouth", 0, -H*.285, W*.17, H*.10, u),
            grp("corner", [uform("u", W*.245, -H*.27, W*.09, H*.28, u), uform("v", -W*.245, -H*.27, W*.09, H*.28, u)])]
def side_B(W, H, u):
    """One great eye over a upright tongue."""
    return [frame_(W*.97, H*.97, H*.035, u), eye_unit("eye", 0, H*.13, W*.68, H*.54, u, field=CREAM),
            grp("tongue", [ovoid("o", [0, 0, 0], W*.28, H*.42, BLACK, depth=D(u, 1.6), ang=(0, 0, 180)), ovoid("i", [0, 0, 0], W*.18, H*.32, RED, depth=D(u, 2.1), ang=(0, 0, 180)),
                           box("split", [0, 0, 0], [W*.028, H*.30, D(u, 2.6)], BLACK)], at=[0, -H*.27, 0]),
            uform("fin_r", W*.31, -H*.24, W*.17, H*.34, u), uform("fin_l", -W*.31, -H*.24, W*.17, H*.34, u)]


def on_faces(front, side, W, Dp, y):
    """The same drawing on front and back, another on both ends."""
    return [grp("front", front, at=[0, y, Dp/2]), grp("back", front, at=[0, y, -Dp/2], rotate=[0, 180, 0]),
            grp("end_r", side, at=[W/2, y, 0], rotate=[0, 90, 0]), grp("end_l", side, at=[-W/2, y, 0], rotate=[0, -90, 0])]


def carcass(W, Dp, y0, y1, c, rnd=.06):
    """Bentwood body: one kerfed board (rounded corners), stepped onto a base plank."""
    return [box("walls", [0, (y0+y1)/2, 0], [W, y1-y0, Dp], c, round=rnd), box("base", [0, y0/2+.003, 0], [W+.036, y0+.006, Dp+.036], c, round=.12)]
def pegs(W, Dp, y0, y1, n=4):
    """The sewn corner: pegs up one corner only."""
    s = (y1-y0)/(n+.5)
    return [grp("pegs", [cyl("peg", [0, 0, 0], .009, .012, DARK, axis="z", round=.3)], at=[W/2-.022, (y0+y1)/2, Dp/2], repeat=lin(1, n, 1, 0, s, 0))]


def box_bentwood_painted():
    W, Dp, y0, y1, u = .60, .40, .045, .435, .0045
    body = carcass(W, Dp, y0, y1, TAN)+on_faces(face_A(W*.90, (y1-y0)*.96, u), side_A(Dp*.86, (y1-y0)*.96, u), W, Dp, (y0+y1)/2)+pegs(W+.004, Dp+2*u, y0, y1)
    lid = [box("lid", [0, y1+.040, 0], [W+.075, .092, Dp+.075], PALE, round=.12),
           box("lid_boards", [0, y1+.086, 0], [W+.2, .014, .006], BROWN, mode="seam", blend=.004, repeat=lin(1, 1, 3, 0, 0, .115))]
    return ("Mass: a kerf-bent board box (rounded corners) on a base plank, under a loose overhanging lid. Cut: board joints in the lid. Added: pegs at the sewn corner. "
            "Painted: flat inlaid formline, a wide-eyed face with toothed mouth front and back, a narrow face on each end. Symmetric in the drawing.",
            tags("box", ["bentwood box", "cedar box", "storage box", "painted chest", "treasure box"], "ground",
                 {"Wood": wood(painted=True, hollow=True), "Wood_lid": wood(hollow=False) if False else wood()},
                 parts={"lid": {"layers": ["Wood_lid"], "joint": "loose"}}),
            [L("Wood", body, .6), L("Wood_lid", lid, .55)])


def box_bentwood_full():
    W, Dp, y0, y1, u = .70, .38, .035, .355, .0042
    body = carcass(W, Dp, y0, y1, PALE, rnd=.10)+on_faces(face_B(W*.92, (y1-y0)*.95, u), side_B(Dp*.82, (y1-y0)*.95, u), W, Dp, (y0+y1)/2)+pegs(W+.004, Dp+2*u, y0, y1, 3)
    ly, lh, lw, ld = y1+.040, .092, W+.055, Dp+.055
    top = ly+lh/2
    deco = [frame_(lw*.93, ld*.88, .018, u),
            eye_unit("eye_r", lw*.135, 0, lw*.25, ld*.58, u), eye_unit("eye_l", -lw*.135, 0, lw*.25, ld*.58, u),
            *[uform(f"wing{s}{i}", s*lw*(.315+.075*i), 0, ld*(.56-.16*i), lw*.095, u, c=RED if i == 0 else BLACK, ang=s*90, k=1+i) for s in (1, -1) for i in (0, 1)],
            uform("mid_top", 0, ld*.29, lw*.09, ld*.16, u, ang=180), uform("mid_low", 0, -ld*.29, lw*.09, ld*.16, u)]
    lid = [box("lid", [0, ly, 0], [lw, lh, ld], PALE, round=.10),
           box("rim_band", [0, ly-.010, 0], [lw+.008, lh*.60, ld+.008], BLACK, round=.04),
           grp("top_paint", deco, at=[0, top, 0], rotate=[-90, 0, 0])]
    return ("Mass: a long low kerf-bent box on a base plank with a deep loose lid. Added: pegs at the sewn corner, black painted rim round the lid. "
            "Painted: flat inlaid formline all over, framed head with a second small green face front and back, one great eye and tongue on each end, a winged pair of eyes on the lid.",
            tags("box", ["bentwood box", "cedar chest", "painted chest", "storage box", "feast box"], "ground",
                 {"Wood": wood(painted=True, hollow=True), "Wood_lid": wood(painted=True)},
                 parts={"lid": {"layers": ["Wood_lid"], "joint": "loose"}}),
            [L("Wood", body, .6), L("Wood_lid", lid, .55)])


def box_bentwood_plain():
    W, Dp, y0, y1 = .54, .36, .045, .305
    n, s = 5, (y1-y0)/5
    fingers = grp("fingers", [box("end", [W/2-.020, 0, Dp/2-.020], [.046, s/2, .046], DARK, round=.06)], at=[0, (y0+y1)/2-s/4, 0], mirror="xz", repeat=lin(1, n, 1, 0, s, 0))
    body = [box("walls", [0, (y0+y1)/2, 0], [W, y1-y0, Dp], "#9c6c40", round=.02), box("base", [0, y0/2+.003, 0], [W+.044, y0+.006, Dp+.044], "#9c6c40", round=.14),
            fingers, box("board_joint", [0, y0+(y1-y0)*.52, 0], [W+.2, .006, Dp+.2], DARK, mode="seam", blend=.0045)]
    lid = [box("lid", [0, y1+.028, 0], [W+.085, .062, Dp+.085], "#bd905c", round=.16),
           box("lid_boards", [0, y1+.059, 0], [W+.2, .012, .006], DARK, mode="seam", blend=.0045, repeat=lin(1, 1, 2, 0, 0, .13))]
    return ("Mass: a small low plank box with box-jointed corners on a base plank, under a flat loose lid. Repeats: corner finger ends. Cut: board joints. Symmetric in x and z.",
            tags("box", ["wooden box", "bentwood box", "storage box", "small chest", "plain box"], "ground",
                 {"Wood": wood(hollow=True), "Wood_lid": wood()}, parts={"lid": {"layers": ["Wood_lid"], "joint": "loose"}}),
            [L("Wood", body, .65), L("Wood_lid", lid, .6)])


def box_drum():
    W, Dp, y0, y1, u = .56, .40, .075, .875, .006
    H = y1-y0; w, h = W*.92, H*.94
    front = [eye_unit("eye_r", w*.25, h*.30, w*.44, h*.27, u, field=CREAM), eye_unit("eye_l", -w*.25, h*.30, w*.44, h*.27, u, field=CREAM),
             uform("crest", 0, h*.45, w*.22, h*.09, u),
             nose("nose", 0, h*.17, w*.17, h*.21, u), mouth("mouth", 0, h*.015, w*.82, h*.13, u, teeth=6),
             oring("belly", 0, -h*.225, w*.40, h*.27, w*.29, h*.19, BLACK, u), ovoid("belly_field", [0, -h*.225, 0], w*.24, h*.15, GREEN, depth=D(u, 1.0)),
             eye_("belly_eye", 0, -h*.225, w*.09, h*.028, u),
             *[grp(f"hand{s}", [uform("palm", 0, 0, w*.23, h*.22, u), uform("finger", 0, -h*.025, w*.09, h*.12, u, BLACK, k=2),
                                ovoid("claw", [0, -h*.14, 0], w*.065, h*.05, BLACK, depth=D(u, 1.5), ang=(0, 0, 180))], at=[s*w*.35, -h*.22, 0]) for s in (1, -1)],
             uform("foot_r", w*.17, -h*.43, w*.28, h*.10, u, BLACK, ang=180), uform("foot_l", -w*.17, -h*.43, w*.28, h*.10, u, BLACK, ang=180)]
    end = [eye_unit("eye", 0, h*.24, Dp*.66, h*.25, u), uform("u1", 0, h*.01, Dp*.5, h*.16, u), uform("u2", 0, -h*.16, Dp*.40, h*.13, u, BLACK), uform("u3", 0, -h*.31, Dp*.30, h*.11, u)]
    body = [box("walls", [0, (y0+y1)/2, 0], [W, H, Dp], TAN, round=.08), box("base", [0, y0/2+.003, 0], [W+.05, y0+.006, Dp+.05], BROWN, round=.10),
            box("top", [0, y1+.035, 0], [W+.05, .08, Dp+.05], BROWN, round=.16),
            cyl("lashing_holes", [W*.30, y1+.07, 0], .030, .07, DARK, mode="sub", mirror="x"),
            *on_faces(front, end, W, Dp, (y0+y1)/2), *pegs(W+.004, Dp+2*u, y0, y1, 6)]
    hang = [spl("loop", [(-W*.30, y1+.030, 0, .021), (-W*.27, y1+.135, 0, .021), (-W*.13, y1+.215, 0, .021), (0, y1+.235, 0, .021), (W*.13, y1+.215, 0, .021), (W*.27, y1+.135, 0, .021), (W*.30, y1+.030, 0, .021)], "#b0905c"),
            ball("knot", [W*.30, y1+.082, 0], [.078, .066, .078], "#9a7b49", mirror="x"),
            cyl("wrap", [0, y1+.235, 0], .031, .13, "#9a7b49", axis="x", round=.3)]
    return ("Mass: a tall kerf-bent cedar box with a thick fixed top and base band. Cut: two lashing holes. Added: pegs at the sewn corner, a thick rope loop it hangs by. "
            "Painted: flat inlaid formline, a whole figure (eyes, nose, mouth, belly face, hands) on front and back, an eye and U forms on the ends.",
            tags("drum", ["box drum", "hanging drum", "wooden drum", "ceremonial drum", "bentwood drum"], "ground",
                 {"Wood": wood(painted=True, hollow=True), "Rope": {"material": "rope"}}),
            [L("Wood", body, .6), L("Rope", hang, .9)])


# ---------------------------------------------------------------- paddles: upright, grip on y = 0, blade up
def flat(n, prof, T, c, W, mid=True):
    """A flat shape of half width given by prof [(half width, y)], with a lens cross section T thick."""
    R = (W*W+(T/2)**2)/T
    ys = [p[1] for p in prof]; y0, y1 = min(ys), max(ys)
    kids = [lathe("outline", [0, 0, 0], [[w, y] for w, y in prof], c)]
    kids += [cyl("lens", [0, (y0+y1)/2, -(R-T/2)], R, y1-y0+.1, c, mode="intersect", mirror="z")] if mid else [box("slab", [0, (y0+y1)/2, 0], [3*W, y1-y0+.1, T], c, mode="intersect", round=.5)]
    return grp(n, kids)
def grip(c, w=.066):
    return flat("grip", [(w*.55, 0), (w, .014), (w*.93, .034), (w*.56, .062), (.029, .10), (.021, .15)], .050, c, w*2.2)
def shaft(y1, c): return cyl("shaft", [0, (.09+y1)/2, 0], .0235, y1-.09, c, round=.3)


def paddle_painted():
    y0, ym, yt = .74, 1.13, 1.64
    prof = [(.020, .66), (.028, y0), (.052, .81), (.095, .91), (.128, 1.02), (.141, ym), (.137, 1.25), (.118, 1.38), (.084, 1.50), (.040, 1.59), (.006, yt)]
    blade = [flat("blade", prof, .050, PALE, .15)]
    skin = blade
    def P(n, items, c, rise): return paint(n, skin, items, c, rise)
    Z = .2
    def ov(n, y, w, h, c, x=0, ang=0): return ovoid(n, [x, y, 0], w, h, c, depth=Z, ang=(0, 0, ang))
    def ring_(n, y, w, h, wi, hi, c, x=0): return grp(n, [ov("o", 0, w, h, c), ovoid("i", [0, -h*.04, 0], wi, hi, c, depth=1, mode="sub")], at=[x, y, 0])
    black = [box("tip", [0, 1.57, 0], [.4, .17, Z], BLACK),
             ring_("head", 1.335, .200, .205, .140, .132, BLACK),
             almond("eye", [0, 1.33, 0], .026, .058, Z, BLACK, rotate=[0, 0, 90]),
             ring_("joint", 1.085, .165, .175, .105, .100, BLACK),
             cyl("pupil", [0, 1.085, 0], .026, Z, BLACK, axis="z"),
             grp("rails", [box("rail", [.118, 1.085, 0], [.030, .25, Z], BLACK, rotate=[0, 0, -3]), box("rail2", [-.118, 1.085, 0], [.030, .25, Z], BLACK, rotate=[0, 0, 3])]),
             box("bar", [0, 1.205, 0], [.3, .022, Z], BLACK)]
    red = [uform("crest", 0, 1.455, .14, .07, .1, ang=180), uform("cheek_r", .088, .945, .065, .115, .1, ang=-28), uform("cheek_l", -.088, .945, .065, .115, .1, ang=28),
           ov("tongue", .905, .060, .125, RED, ang=180), box("band", [0, 1.45, 0], [.001, .001, .001], RED)][:4]
    green = [ov("socket", 1.33, .130, .112, GREEN), ov("inner", 1.085, .092, .086, GREEN)]
    white = [almond("white", [0, 1.33, 0], .018, .043, Z, CREAM, rotate=[0, 0, 90])]
    iris = [cyl("iris", [0, 1.33, 0], .016, Z, BLACK, axis="z")]
    parts = [P("black_forms", black, BLACK, .0040), P("red_forms", red, RED, .0032), P("green_forms", green, GREEN, .0024), P("white", white, CREAM, .0050), P("iris", iris, BLACK, .0062)]
    bands = [cyl("band_red", [0, .30, 0], .0255, .11, RED), cyl("band_black", [0, .365, 0], .026, .022, BLACK), cyl("band_green", [0, .41, 0], .0255, .065, GREEN),
             cyl("band_black2", [0, .455, 0], .026, .022, BLACK), cyl("band_red2", [0, .235, 0], .026, .022, BLACK)]
    shapes = [shaft(.76, PALE), grip(PALE), *bands, *blade, *parts]
    return ("Mass: a pointed leaf blade with a lens section on a round shaft, flared grip. Added: painted bands on the shaft. Painted: black tip, two stacked ovoid joints with a green eye, red feather forms, inlaid on both faces. Symmetric in x and z.",
            tags("paddle", ["painted paddle", "canoe paddle", "oar", "ceremonial paddle"], "held", {"Wood": wood(painted=True)}),
            [L("Wood", shapes, .5)])


def paddle_notched():
    prof = [(.020, .60), (.030, .72), (.062, .79), (.118, .87), (.132, .95), (.130, 1.20), (.110, 1.38), (.072, 1.50), (.030, 1.60), (.004, 1.645)]
    C = "#bc8a55"
    blade = flat("blade", prof, .052, C, .14)
    notch = grp("notches", [box("notch", [.130, 0, 0], [.130, .058, .2], C, round=.12)], at=[0, 1.12, 0], mirror="x", repeat=lin(1, 3, 1, 0, .135, 0))
    ridge = [spl("midrib", [(0, .70, .016, .014), (0, 1.0, .019, .016), (0, 1.35, .015, .014), (0, 1.56, .006, .008)], C, mirror="z")]
    shapes = [shaft(.74, C), grip(C), grp("head", [blade, grp("cut", [notch], mode="sub"), *ridge])]
    return ("Mass: a long pointed blade with a lens section and a raised midrib on a round shaft, flared grip. Cut: three square notches in each edge, leaving teeth. Symmetric in x and z.",
            tags("paddle", ["notched paddle", "war paddle", "canoe paddle", "oar", "toothed paddle"], "held", {"Wood": wood()}),
            [L("Wood", shapes, .55)])


def paddle_plain():
    prof = [(.020, .66), (.028, .76), (.055, .84), (.098, .91), (.112, .98), (.118, 1.15), (.126, 1.38), (.122, 1.46), (.100, 1.51), (.060, 1.535), (.004, 1.545)]
    blade = flat("blade", prof, .042, "#aa7446", .20)
    shapes = [shaft(.80, "#aa7446"), grip("#aa7446", .060), blade,
              box("laminate", [.040, 1.2, 0], [.005, .9, .3], DARK, mode="seam", blend=.0028, mirror="x"),
              spl("spine", [(0, .72, .008, .018), (0, .90, .012, .017), (0, 1.12, .012, .010)], "#aa7446", mirror="z")]
    return ("Mass: a broad straight-sided blade with rounded end and sloping shoulders on a round shaft, flared grip. Cut: two grain joints. Added: a short spine running from the shaft into the blade. Symmetric in x and z.",
            tags("paddle", ["plain paddle", "canoe paddle", "oar", "wooden paddle"], "held", {"Wood": wood()}),
            [L("Wood", shapes, .55)])


# ---------------------------------------------------------------- canoe (along x)
def canoe_plain():
    HL, HB = 2.92, .54
    R1 = 10.0; yk = lambda x: R1-math.sqrt(R1*R1-x*x)
    R2, ys = 5.8, .66; sheer = lambda x: ys+R2-math.sqrt(R2*R2-x*x)
    Ry, Rz, yc = .86, .57, .84
    Rp = (HB*HB+HL*HL)/(2*HB)
    def half(x, y):
        plan = math.sqrt(max(0, Rp*Rp-x*x))-(Rp-HB)
        sec = Rz*math.sqrt(max(0, 1-((y-yc)/Ry)**2)) if y < yc else Rz
        return max(0, min(plan, sec))
    C, IN, RAIL = "#a75d38", "#c4895a", "#5d5348"
    def body(c): return [cyl("keel", [0, R1, 0], R1, 2.0, c, axis="z"),
                         grp("plan", [almond("a", [0, 0, 0], HB, HL, 4.0, c, rotate=[0, 0, 90])], rotate=[90, 0, 0], mode="intersect"),
                         S("cylinder", "bilge", [0, yc, 0], [2*Ry, 7, 2*Rz], c, axis="x", mode="intersect")]
    bil = [box("top_room", [0, yc+1, 0], [7, 2, 2*Rz], C)]
    # the bilge clip is an upright-sided U: ellipse below, straight above
    hullclip = lambda c: [S("cylinder", "keel", [0, 1.46, 0], [6.04, 2.4, 2.92], c, axis="z"),
                          grp("plan", [almond("a", [0, 0, 0], HB, HL, 4.0, c, rotate=[0, 0, 90])], rotate=[90, 0, 0], mode="intersect"),
                          grp("u_section", [{"name": "bilge", "brush": "cylinder", "at": [0, yc, 0], "rotate": [0, 0, 90], "size": [2*Ry, 7, 2*Rz], "color": c, "blend": 0},
                                            box("upper", [0, yc+1, 0], [7, 2, 2*Rz], c)], mode="intersect", blend=.14)]
    sheer_cut = cyl("sheer", [0, ys+R2, 0], R2, 3.0, C, axis="z", mode="sub")
    cavity = grp("cavity", inflate(hullclip(IN), -.065, IN), mode="sub")
    xs = [0, .5, 1.0, 1.5, 2.0, 2.35, 2.62, 2.80]
    rail = spl("gunwale", [(x, sheer(x)-.005, max(.0, half(x, sheer(x))-.018), .046 if x < 2.5 else .040) for x in xs], RAIL, mirror="xz")
    e = sheer(2.80)
    stem = spl("stem", [(2.45, sheer(2.45)-.13, 0, .085), (2.76, e-.10, 0, .080), (2.97, e+.08, 0, .066), (3.02, e+.27, 0, .046), (2.94, e+.38, 0, .032)], C, mirror="x")
    cap = spl("stem_cap", [(2.72, sheer(2.72)+.01, 0, .048), (2.95, e+.11, 0, .044), (3.03, e+.28, 0, .040), (2.94, e+.39, 0, .036)], RAIL, mirror="x")
    thwarts = [cyl(f"thwart{i}", [x, sheer(x)-.075, 0], .045, 2*half(x, sheer(x)-.075)-.05, PALE, axis="z") for i, x in enumerate((-1.55, -.5, .55, 1.6))]
    wale = spl("strake", [(x, sheer(x)-.14, half(x, sheer(x)-.14)-.008, .016) for x in xs[:-1]]+[(2.72, sheer(2.72)-.12, half(2.72, sheer(2.72)-.12)-.008, .012)], DARK, mirror="xz")
    shapes = [grp("hull", hullclip(C)+[sheer_cut, cavity]), stem, cap, rail, wale, *thwarts]
    return ("Mass: one log shaped by a rocker arc below, a pointed plan and a round bilge. Cut: the sheer arc and the dug-out hull. Added: gunwale rails, raised stems, four thwarts, a low strake. Symmetric in x and z.",
            tags("canoe", ["dugout canoe", "boat", "log canoe", "war canoe", "cedar canoe"], "water", {"Wood": wood()}),
            [L("Wood", shapes, .55)])


# ---------------------------------------------------------------- spoons: upright, bowl up, hollow to +z
def bowl(y, w, h, d, c, ci, t=.009, tilt=0):
    """Half an ellipsoid shell, its mouth at z = 0 facing +z."""
    return grp("bowl", [ball("outer", [0, 0, .002], [w, h, 2*d], c), box("face", [0, 0, d], [2*w, 2*h, 2*d-.012], c, mode="sub"),
                        ball("hollow", [0, .002, .014], [w-2*t, h-2.2*t, 2*(d-t)+.012], ci, mode="sub")], at=[0, y, 0], rotate=[tilt, 0, 0])
def scoop(y, w, h, d, c, t=.009):
    """Clears the bowl again after the handle has joined it."""
    return ball("scoop", [0, y+.002, .014], [w-2*t, h-2.2*t, 2*(d-t)+.012], c, mode="sub")
def samp(pts, m=40):
    from he01 import curve
    c = curve(pts, 30); return c[np.linspace(0, len(c)-1, m).astype(int)]
def bands(path, spans, c, grow, name="band", **k):
    """Rings of colour or ridges: short pieces of the same spline, a little fatter. spans in 0..1 along the path."""
    n = len(path); out = []
    for i, (a, b) in enumerate(spans):
        pts = [path[int(round(t*(n-1)))] for t in (a, (a+b)/2, b)]
        out.append(spl(f"{name}{i}", [[p[0], p[1], p[2], p[3]+grow] for p in pts], c, **k))
    return out


def spoon_horn():
    DK, LT, TN = "#40352b", "#c2a06c", "#856c4e"
    path = [(0, .255, -.022, .022), (.000, .215, -.020, .0165), (.004, .165, -.016, .0180), (.016, .115, -.012, .0165), (.040, .070, -.010, .0130), (.072, .040, -.008, .0080), (.114, .037, -.006, .0022)]
    path = np.array(path); path[:, 1] -= path[-3:, 1].min()-path[-2, 3]
    y_off = float((path[:, 1]-path[:, 3]).min()); path[:, 1] -= y_off
    p = samp(path, 60)
    top = float(path[0, 1])
    horn_ = [spl("handle", path, TN), *bands(p, [(.24, .31), (.38, .42), (.50, .58), (.66, .70), (.79, .84)], LT, .0007),
             *bands(p, [(.33, .36), (.61, .63), (.74, .76), (.89, 1.0)], DK, .0009, "dark"),
             *bands(p, [(.0, .20)], DK, .0012, "neck"),
             bowl(top+.055, .122, .165, .052, DK, "#5a4834"), scoop(top+.055, .122, .165, .052, "#5a4834")]
    return ("Mass: a bowl opened out of black horn, the horn's tip left as a long curving handle. Cut: the hollow of the bowl. Added: coloured bands of the horn's layers. Not symmetric: the handle curls to one side.",
            tags("spoon", ["horn spoon", "black spoon", "ladle", "feast spoon"], "held", {"Horn": {"material": "horn", "finish": ["polished"]}}),
            [L("Horn", horn_, .3)])


def spoon_ram_horn():
    BONE, HORN, RIDGE = "#e0cd9f", "#a68a62", "#7c6344"
    def spiral(cx, cy, r0, r1, a0, a1, th0, th1, n=12, z=-.012):
        out = []
        for i in range(n):
            t = i/(n-1); a = math.radians(a0+(a1-a0)*t); r = r0+(r1-r0)*t
            out.append((cx+r*math.cos(a), cy+r*math.sin(a), z-.050*math.sin(math.pi*t*.85)+.045*t*t, th0+(th1-th0)*t**1.2))
        return out
    cx, cy = .052, .076
    path = np.array(spiral(cx, cy, .060, .036, 165, -105, .022, .0028, 18))
    y_off = float((path[:, 1]-path[:, 3]).min())
    path[:, 1] -= y_off
    root = path[0]
    p = samp(path, 80)
    horns = [spl("horn", path, HORN), *bands(p, [(a, a+.018) for a in np.arange(.03, .72, .07)], RIDGE, .0022, "ridge")]
    ytop = float(root[1])
    neck = spl("neck", [(0, ytop-.012, -.014, .022), (0, ytop+.040, -.016, .017), (0, ytop+.085, -.026, .021)], BONE)
    head = [ball("skull", [0, ytop-.004, -.006], [.058, .062, .048], BONE), spl("muzzle", [(0, ytop-.004, .008, .022), (0, ytop-.034, .026, .017), (0, ytop-.056, .034, .012)], BONE, blend=.008),
            ball("eye", [.021, ytop-.006, .015], [.013, .011, .011], DARK, mirror="x"), ball("nostril", [.007, ytop-.059, .045], [.007, .006, .008], DARK, mirror="x")]
    shapes = [grp("horns", horns), grp("horns_l", [grp("m", [{**x, "points": [[-q[0], q[1], q[2], q[3]] for q in x["points"]]} for x in horns])]),
              neck, *head, bowl(ytop+.150, .125, .160, .055, BONE, "#cdb684"), scoop(ytop+.150, .125, .160, .055, "#cdb684")]
    return ("Mass: a wide pale bowl steamed out of mountain sheep horn, its handle carved into a ram's head with two big curled ridged horns. Cut: the bowl hollow. Repeats: ridges round each horn. Mirror x.",
            tags("ladle", ["ram horn ladle", "horn spoon", "sheep horn spoon", "feast ladle", "spoon"], "held", {"Horn": {"material": "horn", "finish": ["carved"]}}, depicts="ram"),
            [L("Horn", shapes, .45)])


def spoon_wood():
    W_, IN = "#9a5f37", "#b07446"
    hy = .030
    path = [(0, .048, -.004, .0125), (.000, .100, -.012, .0115), (-.004, .150, -.022, .0110), (-.002, .190, -.028, .0130), (0, .222, -.026, .0180)]
    tab = grp("tab", [cyl("disc", [0, hy, -.004], .029, .016, W_, axis="z", round=.6), cyl("hole", [0, hy-.002, -.004], .0115, .05, DARK, axis="z", mode="sub")])
    shapes = [tab, spl("handle", path, W_, blend=.008), bowl(.285, .128, .142, .054, W_, IN, t=.008), scoop(.285, .128, .142, .054, IN, t=.008)]
    return ("Mass: one piece of wood, a round deep bowl and a slim gently bent handle ending in a round tab. Cut: the bowl hollow and a hanging hole. Symmetric in x.",
            tags("spoon", ["wooden spoon", "ladle", "kitchen spoon", "serving spoon"], "held", {"Wood": wood("wood")}),
            [L("Wood", shapes, .45)])


# ---------------------------------------------------------------- painted basketry hat
def hat_painted():
    STRAW, DK_ = "#c5924f", "#9a6c34"
    prof = [[.228, 0], [.224, .014], [.196, .030], [.160, .052], [.132, .080], [.112, .114], [.098, .152], [.086, .196], [.076, .236], [.070, .252], [.058, .260], [0, .262]]
    body = [lathe("cone", [0, 0, 0], prof, STRAW)]
    inner = lathe("inside", [0, 0, 0], [[.214, -.02], [.205, .004], [.170, .026], [.128, .062], [.098, .112], [.078, .170], [.060, .212], [0, .220]], DK_, mode="sub")
    coils = box("coils", [0, .010, 0], [.7, .009, .7], DK_, mode="seam", blend=.0036, repeat=lin(1, 1, 1))
    coils = grp("coil_lines", [{**box("coil", [0, 0, 0], [.7, .0085, .7], DK_), "repeat": lin(1, 13, 1, 0, .0188, 0)}], at=[0, .132, 0], mode="seam", blend=.0036)
    Z = .3
    def at_(shapes): return [grp("front", shapes, at=[0, 0, Z/2+.012])]
    def ov(n, x, y, w, h, c, ang=0, **k): return ovoid(n, [x, y, 0], w, h, c, depth=Z, ang=(0, 0, ang), **k)
    def ring_(n, x, y, w, h, wi, hi, c): return grp(n, [ov("o", 0, 0, w, h, c), ovoid("i", [0, -h*.05, 0], wi, hi, c, depth=1, mode="sub")], at=[x, y, 0])
    ex, ey = .050, .119
    black = [ring_(f"eye{s}", s*ex, ey, .096, .074, .072, .046, BLACK) for s in (1, -1)]
    black += [almond(f"lid{s}", [s*ex, ey-.004, 0], .015, .028, Z, BLACK, rotate=[0, 0, 90]) for s in (1, -1)]
    black += [ring_("mouth", 0, .052, .160, .044, .140, .026, BLACK), box("parting", [0, .052, 0], [.13, .006, Z], BLACK), box("fangs", [0, .052, 0], [.006, .024, Z], BLACK, repeat=lin(5, 1, 1, .025, 0, 0))]
    black += [ring_(f"wing{s}", s*.112, .078, .036, .072, .016, .044, BLACK) for s in (1, -1)]
    green = [ov(f"field{s}", s*ex, ey-.004, .076, .050, GREEN) for s in (1, -1)]
    white = [almond(f"white{s}", [s*ex, ey-.004, 0], .0105, .021, Z, CREAM, rotate=[0, 0, 90]) for s in (1, -1)]
    iris = [cyl(f"iris{s}", [s*ex, ey-.004, 0], .0095, Z, BLACK, axis="z") for s in (1, -1)]
    red = [ov("nose", 0, .092, .026, .052, RED), ov("lips", 0, .052, .144, .030, RED), ov("chin", 0, .022, .075, .016, RED, ang=180)]
    red += [ov(f"cheek{s}", s*.083, .072, .018, .040, RED) for s in (1, -1)] + [ov(f"wing_in{s}", s*.112, .078, .017, .044, RED) for s in (1, -1)]
    black += [ring_(f"low{s}", s*.128, .050, .052, .040, .030, .022, BLACK) for s in (1, -1)]
    black += [box("bridge", [s*.020, .091, 0], [.006, .050, Z], BLACK) for s in (1, -1)]
    red += [ov(f"low_in{s}", s*.128, .049, .028, .020, RED) for s in (1, -1)]
    parts = [paint("black_forms", body, at_(black), BLACK, .0034), paint("green_forms", body, at_(green), GREEN, .0022), paint("red_forms", body, at_(red), RED, .0027),
             paint("whites", body, at_(white), CREAM, .0045), paint("irises", body, at_(iris), BLACK, .0056)]
    shapes = [grp("hat", [*body, coils, inner]), grp("paint", parts+[{**inner, "name": "keep_inside_clear"}]),
              cyl("top_knot", [0, .262, 0], .034, .010, DK_, round=.4)]
    return ("Mass: one woven cone with a wide flared brim and flat crown, turned as a lathe. Cut: the hollow underside and the coil rows round it. Painted: flat formline face on the front, green eye fields, black ovoids, red lips. Symmetric in x.",
            tags("hat", ["basket hat", "woven hat", "painted hat", "rain hat", "spruce root hat"], "surface", {"Wicker": {"material": "spruce_root", "finish": ["painted"]}}),
            [L("Wicker", shapes, .75)])


TYPES = {"canoe_plain": "vehicles", "paddle_painted": "travel", "paddle_notched": "travel", "paddle_plain": "travel", "box_bentwood_painted": "containers",
         "box_bentwood_full": "containers", "box_bentwood_plain": "containers", "box_drum": "instruments", "spoon_horn": "kitchen", "spoon_ram_horn": "kitchen",
         "spoon_wood": "kitchen", "hat_painted": "clothing"}

if __name__ == "__main__":
    memo = ROOT / "_scratch/fn01/numbers.json"; memo.parent.mkdir(parents=True, exist_ok=True)
    nums = json.load(open(memo)) if memo.exists() else {}
    for t in sys.argv[1:] or TYPES:
        d = ROOT / "first_nations/props" / TYPES[t] / t / "candidates"; d.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        about, tg, layers = globals()[t]()
        json.dump({"about": about, "tags": tg, "layers": layers}, open(d / f"{nums[t]}.json", "w"), indent=1, default=float)
        print(t, nums[t]); json.dump(nums, open(memo, "w"))
