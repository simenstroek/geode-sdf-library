"""EX01: redos (togu na, T door), First Nations architecture, Korean desk, shelf and food, African props.
Usage: python tools/designs/ex01.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from he01 import Field, view, spl, R
from he04 import eye, ovoid, lips, paint, stroke, brow
from he16 import up
from ar02 import salmon

def tags(is_, aka, mount, layers, **k):
    return {"schema": 1, "is": is_, "aka": aka, "mount": mount, "layers": {n: ({"material": v} if isinstance(v, str) else v) for n, v in layers.items()}, **k}
def rod(n, a, b, r, c, **k): return {"name": n, "brush": "cylinder", "from": R(a), "to": R(b), "radius": round(r, 4), "color": c, "blend": 0, "round": k.pop("round", 0), **k}

# First Nations colours
CED, CEDL, CEDD, DARK = "#99683f", "#b07c4c", "#6e4527", "#2c1b10"
BLK, RED, TEAL, CRM = "#242424", "#a8322a", "#4d8f80", "#e3d3ae"
WR, WR2 = "#867767", "#746556"
CEDAR = {"material": "cedar"}
CP = {"material": "cedar", "finish": ["carved", "painted"]}


def face(n, at, s, rise=.018, rot=(0, 0, 0), **k):
    """Formline face 1 wide, .6 high, on a flat surface facing local +z at `at`, drawn size s."""
    r = rise/s
    st = lambda nm, pts, c, z: spl(nm, [(x, y, z-w, w) for x, y, w in pts], c)
    ov = lambda nm, x, y, w, h, c, z: ovoid(nm, [x, y, z-.05], w, h, c, .10)
    half = [st("brow", [(.03, .17, .035), (.17, .265, .060), (.38, .25, .055), (.47, .12, .030)], BLK, r*1.5),
            ov("field", .24, .045, .40, .25, TEAL, r*.5), ov("eye", .23, .045, .27, .17, BLK, r), ov("white", .23, .045, .20, .11, CRM, r*1.45), ov("iris", .23, .05, .09, .09, BLK, r*1.9),
            st("cheek", [(.45, .0, .022), (.47, -.14, .038), (.40, -.26, .022)], RED, r*1.5),
            st("lip_up", [(0, -.125, .033), (.17, -.12, .040), (.31, -.17, .030)], RED, r*1.6), st("lip_low", [(0, -.27, .035), (.17, -.265, .040), (.31, -.19, .026)], RED, r*1.6),
            st("tooth_line", [(0, -.195, .022), (.20, -.195, .018)], CRM, r*1.2), st("nose", [(0, .08, .030), (.035, -.02, .040), (.065, -.05, .025)], BLK, r*1.6)]
    return grp(n, [grp("tilt", [grp("half", half, mirror="x")], rotate=list(rot), size=s)], at=R(at), **k)


def gable_planks(hx, eave, ridge, length, n=9):
    """Two slopes of split-plank shakes, ridge along z. Returns shapes: under planks, cover planks, ridge."""
    a = math.degrees(math.atan2(ridge-eave, hx)); run = math.hypot(hx, ridge-eave); p = length/n
    ro = [box("under", [run/2, 0, 0], [run, .07, p*.96], WR2, round=.12, repeat=lin(1, 1, n, 0, 0, p)),
          box("cover", [run/2-.03, .06, 0], [run-.10, .07, p*.62], WR, round=.14, repeat=lin(1, 1, n-1, 0, 0, p)),
          cyl("weight", [run*.55, .135, 0], .055, length-.08, CEDD, axis="z", round=.3)]
    return [grp("Roof", [grp("turned", ro, at=[0, ridge, 0], rotate=[0, 0, -a])], mirror="x")]


# ================================================================ PART 1
def shelter_togu():
    r = random.Random(8); W1, W2, CARVE = "#8c5a34", "#a26d42", "#4a2a16"
    STONE, STONE_D = "#a99a84", "#8c7d69"
    stone = [box("floor", [0, .07, 0], [4.0, .14, 2.8], STONE, round=.3),
             grp("floor_joints", [box("j", [0, .14, 0], [.03, .1, 4], STONE_D)], repeat=lin(4, 1, 1, .9, 0, 0), mode="sub")]
    wood = []
    for i, x in enumerate((-1.45, 0, 1.45)):
        for j, z in enumerate((-.9, 0, .9)):
            if x == 0 and z == 0: continue
            c = W1 if (i+j) % 2 else W2
            sh = [cyl("trunk", [0, .72, 0], .17, 1.24, c, round=.12), spl("fork", [(0, 1.18, 0, .13), (.17, 1.36, 0, .09), (.20, 1.56, 0, .075)], c, mirror="x"),
                  box("base_ring", [0, .20, 0], [.40, .12, .40], CARVE, round=.3),
                  ball("head", [0, 1.10, .15], [.18, .23, .14], c), box("brow", [0, 1.135, .218], [.14, .026, .03], CARVE), box("nose", [0, 1.07, .222], [.030, .085, .04], c),
                  box("eye", [.038, 1.108, .225], [.035, .02, .03], CARVE, mode="sub", mirror="x"),
                  box("torso", [0, .80, .155], [.18, .36, .08], c, round=.35), rod("arm", (.12, .95, .16), (.06, .72, .21), .034, c, mirror="x", round=.5),
                  box("wrap", [0, .60, .165], [.21, .12, .08], CARVE, round=.25), box("leg", [.052, .41, .155], [.06, .28, .07], c, round=.35, mirror="x")]
            face_ = 180 if z < 0 else (90 if (z == 0 and x > 0) else -90 if z == 0 else 0)
            wood.append(grp(f"post{i}{j}", sh, at=[x, .06, z], rotate=[0, face_, 0]))
    wood += [box(f"beam{j}", [0, 1.63, z], [3.7, .16, .22], "#6e4a2c", round=.3) for j, z in enumerate((-.9, 0, .9))]
    # thatch: five courses of millet bundles laid crosswise, ends hanging unevenly
    cols = ["#9d7c40", "#c4a05a", "#a98843", "#cfae66", "#b5924c"]
    th = []
    y = 1.80; hx, hz = 2.05, 1.50
    for i in range(5):
        along_x = i % 2 == 0; c = cols[i]; H = hz if along_x else hx; A = hx if along_x else hz
        n = int(2*H/.175); p = 2*H/n; kids = [box("core", [0, y, 0], [2*hx-.6, .24, 2*hz-.6], cols[(i+2) % 5], round=.25)]
        for k in range(n):
            q = -H+p*(k+.5); ends = []
            for s in (-1, 1):
                e = A+r.uniform(-.28, .20); d = r.uniform(.05, .30)*(1 if i else .7); ends.append((s*e, d))
            (e0, d0), (e1, d1) = ends; yy = y+r.uniform(-.035, .04); w = r.uniform(.092, .112)
            pts = [(e0, yy-d0, .066), (e0*.84, yy-d0*.22, w), (e0*.4, yy+.02, w), (e1*.4, yy+.02, w), (e1*.84, yy-d1*.22, w), (e1, yy-d1, .066)]
            kids.append(spl(f"b{k}", [(u, v, q+r.uniform(-.035, .035), rr) if along_x else (q+r.uniform(-.035, .035), v, u, rr) for u, v, rr in pts], c if k % 3 else cols[(i+1) % 5]))
        th.append(grp(f"course{i}", kids)); y += .185
    for k in range(9):   # loose stalks lying on top
        x, z, a = r.uniform(-1.3, 1.3), r.uniform(-1.0, 1.0), r.uniform(-.5, .5)
        th.append(rod(f"loose{k}", (x-.7*math.cos(a), y-.11, z-.7*math.sin(a)), (x+.7*math.cos(a), y-.04+r.uniform(0, .05), z+.7*math.sin(a)), .048, cols[(k*2) % 5], round=.5))
    return ("Mass: a paved floor, eight short forked posts carved with standing figures, three beams, and one very thick shaggy block of millet stalks. Added: five courses of stalk bundles laid crosswise, every bundle its own length with drooping ragged ends; loose stalks on top.",
            tags("shelter", ["togu na", "meeting house", "palaver hut", "village shelter", "pavilion"], "ground", {"Stone": "sandstone", "Wood": {"material": "lumber", "finish": ["carved"]}, "Thatch": {"material": "thatch", "hollow": True}}, setting=["town"]),
            [L("Stone", stone, .95), L("Wood", wood, .75), L("Thatch", th, .98)])


def door_t_shaped():
    import ar04b
    about, tg, layers = ar04b.door_t_shaped()
    H1, H2, H3, TIE = "#b58254", "#a5744a", "#c59466", "#5a3a22"
    zc = .385
    def fold(n, pts, c, flat=.075):
        return spl(n, [(x, y, z, w) for x, y, z, w in pts], c, .06)
    # right edge of the hide at height y: full at the pole, pulled in at the tie, flaring below
    body = [fold("f0", [(-.60, 1.92, zc, .06), (-.62, 1.45, zc, .065), (-.57, 1.02, zc, .07), (-.62, .55, zc, .07), (-.63, .13, zc, .06)], H2),
            fold("f1", [(-.34, 1.93, zc, .055), (-.45, 1.45, zc+.03, .06), (-.47, 1.02, zc+.03, .065), (-.46, .55, zc+.04, .07), (-.45, .09, zc+.02, .06)], H1),
            fold("f2", [(-.07, 1.93, zc, .055), (-.25, 1.45, zc, .055), (-.40, 1.02, zc+.01, .06), (-.27, .55, zc, .065), (-.25, .12, zc, .055)], H2),
            fold("f3", [(.22, 1.92, zc, .05), (-.04, 1.50, zc+.03, .055), (-.33, 1.03, zc+.05, .055), (-.09, .52, zc+.04, .06), (-.04, .07, zc+.02, .05)], H3)]
    # the flat skin between the folds: thin webs
    web = []
    ys = [(1.90, -.62, .24), (1.66, -.62, .10), (1.42, -.61, -.08), (1.18, -.59, -.27), (1.02, -.56, -.33), (.82, -.58, -.24), (.56, -.62, -.09), (.30, -.62, -.05), (.14, -.63, -.05)]
    for i, (y, a, b) in enumerate(ys): web.append(spl(f"web{i}", [(a, y, zc-.04, .03), ((a+b)/2, y+.01, zc-.035, .03), (b, y, zc-.04, .03)], H1, .0))
    sheet = []
    for (y0, a0, b0), (y1, a1, b1) in zip(ys, ys[1:]):
        for k in range(3):
            u = (k+.5)/3; x0 = a0+(b0-a0)*u; x1 = a1+(b1-a1)*u; w = max(.03, (b0+b1-a0-a1)/2/5.0)
            sheet.append((k, x0, y0, x1, y1, w))
    skin = [spl(f"panel{k}_{i}", [(x0, y0, zc-.045, .045), (x1, y1, zc-.045, .045)], H2 if k % 2 else H1, .09) for i, (k, x0, y0, x1, y1, w) in enumerate(sheet)]
    hide = [grp("skin", [*skin, *body]),
            box("flatten", [0, 1.0, zc+.55], [3, 3, 1.0], H1, mode="sub"),
            grp("roll", [cyl("sleeve", [-.19, 1.95, zc-.01], .075, .96, H2, axis="x", round=.6)]),
            box("hem", [-.2, .19, zc+.04], [1.4, .022, .2], TIE, mode="seam", blend=.018, rotate=[0, 0, 4]),
            box("band", [-.2, .30, zc+.04], [1.4, .05, .2], "#8c3a26", mode="seam", blend=.018, rotate=[0, 0, 4])]
    lace = [grp("lace", [cyl("o", [0, 1.955, zc-.01], .088, .04, TIE, axis="x", round=.5)], at=[-.19, 0, 0], repeat=lin(5, 1, 1, .21, 0, 0)),
            spl("strap", [(-.70, 1.12, .30, .028), (-.66, 1.02, zc+.07, .030), (-.45, .97, zc+.11, .030), (-.29, 1.01, zc+.09, .030), (-.28, 1.06, zc-.03, .028)], TIE),
            spl("strap_end", [(-.62, 1.0, zc+.09, .028), (-.66, .84, zc+.09, .024), (-.64, .70, zc+.08, .030)], TIE)]
    pole = [cyl("rod", [0, 1.98, zc-.01], .045, 1.52, "#553722", axis="x", round=.3),
            cyl("peg", [.66, 1.98, .31], .04, .20, "#553722", axis="z", round=.2, mirror="x"),
            ball("knob", [.77, 1.98, zc-.01], [.09, .13, .13], "#7d5636", mirror="x")]
    wood = [s for l in layers if l["name"] == "Wood" for s in l["shapes"] if s["name"] != "rod"]
    keep = [l for l in layers if l["name"] in ("Adobe", "Stone")]
    about = "Mass: an adobe jamb panel with a rounded head and plinth. Cut: the T opening. Added: stone blocks edging the T, lintels, threshold; a flat hide laced to a pole on pegs, hanging in front and drawn to the left by a strap into soft vertical folds, so half the T stands open."
    return about, tg, [*keep, L("Wood", [*wood, *pole], .8), L("Leather", [grp("hide", hide), *lace], .85)]


def beam_fluted():
    y = .34
    log = [cyl("log", [-.2, y, 0], .26, 3.5, CED),
           grp("flutes", [cyl("flute", [0, 0, 0], .058, 2.75, CEDL, axis="x", round=.9)], at=[-.28, y, 0], repeat=rad(12, .285, "x"), mode="sub"),
           cyl("collar_a", [-1.82, y, 0], .315, .24, CED, axis="x", round=.15), cyl("collar_b", [1.24, y, 0], .30, .16, CED, axis="x", round=.15),
           cyl("butt", [-2.02, y, 0], .24, .20, CEDL, axis="x", round=.15),
           grp("rings", [cyl("o", [-2.13, y, 0], r, .05, CEDD, axis="x") for r in (.17,)] + [cyl("i", [-2.13, y, 0], .12, .2, CEDD, axis="x", mode="sub")], mode="sub"),
           box("notch", [-1.82, y, 0], [.035, .8, .8], CEDD, mode="seam", blend=.02)]
    head = [cyl("neck", [1.42, y, 0], .29, .30, CED, axis="x", round=.15),
            ball("skull", [1.78, y+.03, 0], [.78, .66, .60], CED, blend=.05),
            box("jaw", [1.68, .14, 0], [.50, .28, .46], CED, round=.4, blend=.05),
            spl("beak", [(1.95, y+.11, 0, .175), (2.22, y+.10, 0, .13), (2.40, y-.01, 0, .085), (2.45, y-.17, 0, .030)], CRM, 0),
            spl("beak_low", [(1.92, y-.11, 0, .105), (2.13, y-.14, 0, .07), (2.27, y-.17, 0, .032)], CRM, 0)]
    paintk = [spl("brow", [(1.55, y+.20, .255, .040), (1.72, y+.30, .255, .055), (1.95, y+.25, .235, .048), (2.06, y+.15, .17, .030)], BLK, mirror="z"),
              grp("eye", [ovoid("field", [0, 0, 0], .34, .25, TEAL, .06), ovoid("black", [0, 0, .012], .25, .17, BLK, .06), ovoid("white", [0, 0, .024], .18, .11, CRM, .06), ovoid("iris", [0, .005, .036], .085, .085, BLK, .06)], at=[1.76, y+.08, .283], rotate=[0, 0, -4], mirror="z"),
              spl("mouth", [(1.52, y-.08, .25, .032), (1.76, y-.09, .295, .040), (2.00, y-.06, .20, .032), (2.14, y-.05, .11, .02)], RED, mirror="z"),
              spl("cheek", [(1.50, y+.10, .24, .025), (1.45, y-.06, .25, .045), (1.57, y-.20, .23, .025)], RED, mirror="z"),
              ball("nostril", [2.16, y+.17, .10], [.09, .05, .05], BLK, mirror="z"),
              cyl("band_r", [1.24, y, 0], .315, .055, RED, axis="x"), cyl("band_t", [-1.82, y, 0], .328, .06, BLK, axis="x")]
    return ("Mass: one long cedar log along x. Cut: twelve adzed flutes between two collars, a ring in the butt end. Added: the far end carved into a raven head with a hooked beak, formline eyes, brows and mouth painted in relief, painted bands on the collars. Mirror z.",
            tags("beam", ["roof beam", "carved beam", "rafter", "ridge beam", "log beam"], "surface", {"Wood": {**CP}, "Wood_painted": CP}, setting=["home"], depicts="raven"),
            [L("Wood", [*log, *head], .75), L("Wood_painted", paintk, .6)])


def post_welcome():
    W, WD = "#a6713f", "#4a2c17"
    base = [box("base", [0, .11, -.02], [1.20, .22, .90], CEDD, round=.12), box("base_top", [0, .25, -.02], [1.02, .10, .74], W, round=.15), box("base_line", [0, .17, 0], [3, .03, 3], DARK, mode="seam", blend=.02)]
    legs = [spl("leg", [(.24, .42, .02, .15), (.23, .75, .06, .19), (.21, .92, .02, .165), (.19, 1.35, 0, .23)], W, mirror="x"),
            box("foot", [.25, .36, .14], [.30, .17, .50], W, round=.55, blend=.04, mirror="x"),
            box("toe_gap", [.25, .39, .40], [.02, .2, .18], WD, mode="sub", mirror="x")]
    torso = [ball("hips", [0, 1.36, 0], [.82, .50, .50], W, blend=.1), ball("belly", [0, 1.65, .02], [.70, .78, .46], W, blend=.16),
             ball("chest", [0, 2.12, .02], [.98, .76, .54], W, blend=.16), spl("shoulders", [(0, 2.36, -.02, .20), (.34, 2.33, -.02, .20), (.56, 2.22, 0, .16)], W, .08, mirror="x")]
    arms = [spl("arm", [(.54, 2.24, 0, .175), (.78, 1.93, .09, .145), (.90, 1.76, .20, .125)], W, .05, mirror="x"),
            spl("forearm", [(.90, 1.76, .20, .13), (1.07, 1.88, .52, .12), (1.20, 2.02, .80, .085)], W, .03, mirror="x"),
            ball("palm", [1.25, 2.05, .91], [.27, .12, .28], W, blend=.05, mirror="x")]
    arms += [spl(f"finger{i}", [(1.18+.062*i, 2.055, .98, .034), (1.19+.075*i, 2.08, 1.15, .030), (1.19+.080*i, 2.13, 1.22, .028)], W, .012, mirror="x") for i in range(4)]
    arms += [spl("thumb", [(1.16, 2.06, .86, .048), (1.06, 2.14, .96, .034), (1.05, 2.21, 1.01, .030)], W, .02, mirror="x")]
    hm = [cyl("neck", [0, 2.55, -.02], .20, .30, W), cyl("head_log", [0, 3.02, -.04], .34, .72, W, round=.45), ball("face_mass", [0, 2.95, .09], [.62, .80, .52], W, blend=.08),
          spl("brow_ridge", [(0, 3.13, .31, .055), (.13, 3.20, .31, .065), (.25, 3.15, .23, .060), (.31, 3.03, .12, .04)], W, .04, mirror="x"),
          ball("socket", [.165, 3.02, .39], [.31, .22, .26], W, mode="sub", blend=.02, mirror="x"), ball("cheek", [.17, 2.86, .22], [.22, .19, .20], W, blend=.05, mirror="x"),
          spl("nose", [(0, 3.13, .31, .040), (0, 3.02, .40, .050), (0, 2.90, .46, .068)], W, .025), ball("nose_wing", [.068, 2.875, .39], [.11, .10, .14], W, blend=.025, mirror="x"),
          ball("mouth_mound", [0, 2.73, .23], [.40, .20, .22], W, blend=.06), ball("chin", [0, 2.62, .20], [.30, .16, .24], W, blend=.06)]
    H = Field(hm)
    p, nn = H.hit(*view([0, 0, 0])(.155, 3.01))
    ey = eye(p, nn*.4+[.14, -.02, .59], .105, .058, -5, W, iris=.9, sink=-.01, lid=False, cream="#e0c893")
    brows = paint("brows", hm, [brow(H, view([0, 0, 0]), [(-.02, 3.15, .040), (.07, 3.17, .045), (.16, 3.205, .050), (.25, 3.17, .045), (.31, 3.07, .022)], .03)], BLK, .012)
    lip = lips(H, view([0, 0, 0]), [(0, 2.765), (.06, 2.775), (.13, 2.755), (.17, 2.725), (.13, 2.695), (.06, 2.678), (0, 2.678)], [.024, .028, .025, .018, .025, .029, .029], .022)
    mouth = spl("mouth", [(x, 2.727, float(H.hit(*view([0, 0, 0])(x, 2.727))[0][2])-.002, r) for x, r in ((0, .022), (.08, .02), (.15, .012))], DARK, mode="sub", mirror="x")
    cheek = paint("cheek_paint", hm, [spl("c", [(.21, 2.93, .42, .026), (.29, 2.85, .34, .034), (.29, 2.74, .30, .014)], TEAL, mirror="x")], TEAL, .012)
    ears = [grp("ear", [ball("shell", [.35, 3.00, -.02], [.13, .27, .18], W), ball("bowl", [.41, 3.01, .0], [.08, .17, .11], RED, mode="sub", blend=.006)], mirror="x")]
    hair = [ball("cap", [0, 3.22, -.09], [.80, .50, .74], BLK), box("face_open", [0, 2.96, .40], [.9, .70, .60], BLK, mode="sub", round=.5),
            spl("lock", [(.27, 3.20, -.10, .13), (.34, 2.90, -.18, .11), (.30, 2.62, -.20, .07)], BLK, .05, mirror="x"),
            ball("back_hair", [0, 2.90, -.27], [.62, .76, .30], BLK, blend=.08),
            box("comb", [0, 3.35, -.1], [.022, .5, 1.2], "#3a3a3a", mode="sub", repeat=lin(7, 1, 1, .10, 0, 0))]
    band = [grp("band", [cyl("o", [0, 3.24, -.06], .425, .10, RED, round=.4), cyl("i", [0, 3.24, -.06], .30, .4, RED, mode="sub")], rotate=[0, 0, 0]),
            ball("knot", [0, 3.24, .36], [.15, .15, .09], TEAL)]
    collar = [spl("collar", [(0, 2.12, .31, .045), (.19, 2.20, .28, .048), (.30, 2.36, .17, .050), (.23, 2.47, .03, .045)], RED, mirror="x"),
              grp("pendant", [ovoid("a", [0, 0, 0], .24, .20, BLK, .06), ovoid("b", [0, 0, .014], .17, .14, TEAL, .06), ovoid("c", [0, 0, .028], .08, .08, CRM, .06)], at=[0, 2.02, .30])]
    wrap = [lathe("kilt", [0, 1.19, 0], [[.47, -.33], [.475, -.28], [.45, 0], [.44, .22], [.40, .30]], "#8d2f24"),
            box("flat", [0, 1.2, 0], [1.2, 1, .66], "#8d2f24", mode="intersect", round=.6),
            box("front_panel", [0, 1.02, .30], [.34, .56, .10], "#8d2f24", round=.15),
            box("hem", [0, .92, 0], [3, .035, 3], BLK, mode="seam", blend=.022), box("hem2", [0, 1.02, 0], [3, .03, 3], CRM, mode="seam", blend=.018),
            grp("folds", [cyl("f", [0, 0, 0], .030, .55, "#6e2018", round=.6)], at=[0, 1.03, 0], repeat=rad(14, .50), mode="sub")]
    belt = [grp("belt", [lathe("b", [0, 1.45, 0], [[.45, -.06], [.46, 0], [.43, .06]], BLK), box("flat", [0, 1.45, 0], [1.2, .3, .60], BLK, mode="intersect", round=.6)])]
    emblem = [grp("apron_eye", [ovoid("a", [0, 0, 0], .22, .24, BLK, .05), ovoid("b", [0, 0, .012], .16, .17, CRM, .05), ovoid("c", [0, 0, .024], .08, .09, BLK, .05)], at=[0, 1.14, .33])]
    whole = [*torso, *arms, *legs, *hm[:1]]
    about = ("Mass: a cedar figure standing on a low carved block, weight even, forearms held out forward with open palms in welcome. Cut: eye sockets, closed mouth, ear bowls, toe lines. Added: brow, nose, lips, terraced eyes, hair, red headband, neck ring with a painted ovoid, a wrap with hem lines and apron, belt. Mirror x.")
    return about, tags("statue", ["welcome figure", "welcome pole", "carved man", "totem figure", "greeter", "house post"], "ground", {"Wood": CP, "Wood_painted": CP}, depicts="man", setting=["town"]), \
        [L("Wood", [*base, *whole, grp("head", [*hm, mouth]), *ears], .72), L("Wood_painted", [grp("wrap", wrap), *belt, *emblem, *hair, *band, *collar, brows, cheek, ey, lip], .62)]


def fish_hang(n, x, y, z, s=1.15, turn=0):
    return grp(n, up([salmon("s", 0)], s), at=[x, y-.37*s, z], rotate=[0, turn, 0])


def smokehouse():
    W, D_, H0, H1, AP = 1.20, 1.0, .55, 2.20, 3.02
    a = math.degrees(math.atan2(AP-H1, W))
    cut = lambda s: grp(f"rc{s}", [box("h", [0, 2, 0], [8, 4, 8], CED)], at=[0, AP-.02, 0], rotate=[0, 0, s*a], mode="sub")
    walls = grp("walls", [box("mass", [0, (H0+AP)/2, 0], [2*W, AP-H0, 2*D_], CED), cut(1), cut(-1),
                          box("room", [0, 1.75, 0], [2*W-.24, 2.6, 2*D_-.24], DARK, mode="sub"),
                          box("door", [0, H0+.85, D_], [1.56, 1.70, .6], CEDD, mode="sub"),
                          box("gable_slots", [0, 2.60, D_], [.085, .30, .5], DARK, mode="sub", repeat=lin(5, 1, 1, .24, 0, 0)),
                          box("side_slots", [0, 1.72, 0], [4, .75, .065], DARK, mode="sub", repeat=lin(1, 1, 4, 0, 0, .40)),
                          box("boards", [0, 2, 0], [.022, 5, 9], DARK, mode="seam", blend=.03, repeat=lin(9, 1, 1, .27, 0, 0)),
                          box("boards_z", [0, 2, 0], [9, 5, .022], DARK, mode="seam", blend=.03, repeat=lin(1, 1, 7, 0, 0, .29))])
    frame = [box("sill", [0, H0, 0], [2*W+.14, .16, 2*D_+.14], CEDD, round=.12),
             box("corner", [W-.04, 1.38, D_-.04], [.18, 1.68, .18], CEDD, round=.12, mirror="xz"),
             box("jamb", [.84, 1.40, D_+.02], [.13, 1.72, .12], CEDD, round=.15, mirror="x"),
             box("lintel", [0, H0+1.76, D_+.02], [1.95, .16, .14], CEDD, round=.15),
             cyl("post", [W-.12, H0/2, D_-.14], .13, H0, CEDD, round=.12, mirror="xz"), cyl("post_mid", [W-.12, H0/2, 0], .11, H0, CEDD, round=.12, mirror="x"),
             box("step", [0, .24, D_+.30], [1.1, .10, .32], CEDD, round=.15), box("step_leg", [.42, .11, D_+.30], [.12, .22, .26], CEDD, mirror="x")]
    door = [grp("leaf", [box("board", [.39, 0, 0], [.76, 1.64, .07], CEDL, round=.1), box("line", [.39, 0, .03], [.018, 2, .05], DARK, mode="seam", blend=.02, repeat=lin(3, 1, 1, .19, 0, 0)),
                         box("batten", [.39, 0, .045], [.70, .11, .05], CEDD, round=.2, repeat=lin(1, 2, 1, 0, .95, 0))], at=[-.80, H0+.87, D_+.06], rotate=[0, -118, 0])]
    racks = [rod("rack", (-W+.05, 2.10, z), (W-.05, 2.10, z), .04, CEDL) for z in (.55, -.25)]
    racks += [rod("rack_low", (-W+.05, 1.25, -.45), (W-.05, 1.25, -.45), .04, CEDL)]
    fish = [fish_hang(f"f{i}", x, 2.08, .55, 1.25, (6, -5, 3, -7)[i]) for i, x in enumerate((-.51, -.17, .17, .51))]
    fish += [fish_hang(f"g{i}", x, 2.08, -.25, 1.2, 4) for i, x in enumerate((-.34, 0, .34))]
    roof = gable_planks(W+.26, AP-(W+.26)*math.tan(math.radians(a))+.05, AP+.05, 2*D_+.56, 9)
    vent = [box("curb", [.0, AP+.14, -.2], [.50, .20, .66], CEDD, round=.1), box("mouth", [0, AP+.20, -.2], [.34, .36, .50], DARK, mode="sub"),
            box("leg", [.23, AP+.30, -.2], [.08, .22, .08], CEDD, mirror="x"),
            grp("cap", [box("half", [.20, AP+.46, -.2], [.50, .07, .86], WR, round=.2, rotate=[0, 0, -a])], mirror="x"),
            cyl("ridge", [0, AP+.555, -.2], .045, .90, CEDD, axis="z", round=.3)]
    about = ("Mass: a small gabled plank hut raised on six short posts. Cut: the hollow room, a wide doorway, smoke slots in the sides and front gable; board joints as seams. Added: corner posts and jambs, a plank door swung open, rack poles with split salmon hanging, a roof of overlapping split planks, a raised smoke vent with its own little cap, a step.")
    return about, tags("smokehouse", ["fish smokehouse", "smoke hut", "smokery", "shed", "fish house"], "ground",
                       {"Wood": {**CEDAR, "hollow": True}, "Wood_door": CEDAR, "Fish": "fish", "Wood_roof": CEDAR}, setting=["town", "farm"],
                       sockets={"smoke": {"for": "smoke", "at": [0, AP+.30, -.2], "size": .34}},
                       parts={"door": {"layers": ["Wood_door"], "joint": "hinge", "pivot": [-.80, 1.4, 1.06], "axis": [0, 1, 0]}}), \
        [L("Wood", [walls, *frame, *racks, *vent], .85), L("Wood_door", door, .85), L("Fish", fish, .45), L("Wood_roof", roof, .9)]


def platform_drying():
    LOG, LOG2, END = "#8a5c38", "#99683f", "#b98a58"
    X, Z, P = .95, .75, 1.55
    posts = [cyl("post", [X-.08, P/2, Z-.08], .14, P, CEDD, round=.08, mirror="xz"),
             cyl("guard", [X-.08, P-.16, Z-.08], .24, .10, END, round=.25, mirror="xz"),
             rod("brace", (X-.08, .45, Z-.08), (X-.55, P, Z-.08), .055, CEDD, mirror="xz"),
             box("bearer", [X-.08, P+.07, 0], [.22, .16, 2*Z+.30], CEDD, round=.12, mirror="x"),
             grp("floor", [box("plank", [0, P+.19, 0], [.23, .10, 2*Z+.34], LOG2, round=.12)], repeat=lin(9, 1, 1, .245, 0, 0))]
    y0 = P+.34; r = .115
    logs = []
    for i in range(5):
        y = y0+i*.205
        logs += [cyl(f"f{i}", [0, y, Z-.08], r, 2*X+.34, LOG if i % 2 else LOG2, axis="x", round=.25, mirror="z"),
                 cyl(f"s{i}", [X-.08, y+.10, 0], r, 2*Z+.34, LOG2 if i % 2 else LOG, axis="z", round=.25, mirror="x")]
    top = y0+4*.205+.10
    a = math.degrees(math.atan2(.72, X)); AP = top+.74
    gab = []
    for i in range(3):
        w = (X-.05)*(1-(i+.45)/3.4)
        gab.append(cyl(f"g{i}", [0, top+.10+i*.20, Z-.08], r, 2*w+.16, LOG if i % 2 else LOG2, axis="x", round=.25, mirror="z"))
    door = [box("frame", [0, y0+.40, Z+.02], [.76, .90, .16], CEDD, round=.12), box("hole", [0, y0+.37, Z+.10], [.58, .76, .14], DARK, mode="sub")]
    leaf = [box("leaf", [0, y0+.37, Z+.05], [.56, .74, .07], END, round=.08), box("line", [0, y0+.37, Z+.09], [.018, 1, .05], CEDD, mode="seam", blend=.02, repeat=lin(3, 1, 1, .14, 0, 0)),
            box("batten", [0, y0+.37, Z+.095], [.52, .09, .05], CEDD, round=.2, repeat=lin(1, 2, 1, 0, .42, 0)), ball("knob", [.18, y0+.37, Z+.13], [.08, .08, .07], DARK)]
    ridge = [cyl("ridge", [0, AP-.05, 0], .10, 2*Z+.62, CEDD, axis="z", round=.2)]
    roof = gable_planks(X+.30, AP-(X+.30)*math.tan(math.radians(a))+.02, AP+.07, 2*Z+.60, 8)
    lz0, lz1, lx = 1.62, Z+.14, 0
    lad = [rod("rail", (.27, .02, lz0), (.27, P+.45, lz1), .055, LOG2, round=.3, mirror="x")]
    for i in range(6):
        t = (i+.8)/7; y = .02+(P+.43)*t; z = lz0+(lz1-lz0)*t
        lad.append(rod(f"rung{i}", (-.32, y, z), (.32, y, z), .042, END, round=.3))
    lad.append(box("lad_floor", [0, -1, 0], [4, 2, 6], LOG2, mode="sub"))
    about = ("Mass: a small log cabin on four tall posts. Cut: the door opening; post feet on the ground. Added: rodent-guard collars, braces, bearers and floor planks, notched log courses with crossing ends, short gable logs, a plank door, ridge log, split-plank roof, a rung ladder.")
    return about, tags("cache", ["raised cache", "food cache", "storehouse on stilts", "stilt house", "larder", "tree house"], "ground",
                       {"Wood": {**CEDAR, "hollow": True}, "Wood_door": CEDAR, "Wood_roof": CEDAR, "Wood_ladder": CEDAR}, setting=["town", "forest"],
                       parts={"door": {"layers": ["Wood_door"], "joint": "hinge", "pivot": [-.28, round(y0+.37, 3), Z+.05], "axis": [0, 1, 0]}, "ladder": {"layers": ["Wood_ladder"], "joint": "loose"}}), \
        [L("Wood", [*posts, *logs, *gab, grp("doorway", door), *ridge], .85), L("Wood_door", leaf, .8), L("Wood_roof", roof, .9), L("Wood_ladder", lad, .85)]


def bench_house():
    TOP = "#ab7747"
    body = [box("low", [0, .21, .36], [2.80, .42, .72], CED, round=.03), box("high", [0, .42, -.36], [2.80, .84, .72], CED, round=.03),
            box("tread_low", [0, .44, .38], [2.86, .08, .80], TOP, round=.2), box("tread_high", [0, .86, -.33], [2.86, .08, .80], TOP, round=.2),
            box("kick", [0, .03, .36], [2.90, .06, .78], CEDD), box("back_rail", [0, 1.02, -.68], [2.86, .26, .10], CEDD, round=.15),
            box("plank_line", [0, .88, -.31], [3.2, .05, .022], DARK, mode="seam", blend=.022, repeat=lin(1, 1, 3, 0, 0, .23)),
            box("plank_line2", [0, .46, .37], [3.2, .05, .022], DARK, mode="seam", blend=.022, repeat=lin(1, 1, 3, 0, 0, .23)),
            box("panel_gap", [0, .23, .72], [.035, .34, .05], DARK, mode="sub", repeat=lin(2, 1, 1, .92, 0, 0)),
            box("panel_gap2", [0, .65, .0], [.035, .34, .05], DARK, mode="sub", repeat=lin(2, 1, 1, .92, 0, 0))]
    ends = [box("end", [1.45, .30, .38], [.16, .60, .86], CEDD, round=.18, mirror="x"), box("end_back", [1.45, .60, -.34], [.16, 1.20, .80], CEDD, round=.18, mirror="x"),
            ball("knob", [1.45, 1.21, -.34], [.20, .18, .30], CEDL, mirror="x"), ball("knob_low", [1.45, .62, .62], [.18, .14, .24], CEDL, mirror="x")]
    paintk = []
    for i, x in enumerate((-.92, 0, .92)):
        paintk.append(face(f"low{i}", [x, .215, .72], .66, .022))
        paintk.append(face(f"high{i}", [x, .66, .0], .66, .022))
    paintk += [box("stripe", [0, .82, .065], [2.78, .03, .03], RED), box("stripe_l", [0, .40, .775], [2.78, .03, .03], BLK)]
    paintk += [grp("end_eye", [ovoid("a", [0, 0, 0], .34, .26, BLK, .05), ovoid("b", [0, 0, .012], .25, .18, RED, .05), ovoid("c", [0, 0, .024], .12, .10, CRM, .05)], at=[1.53, .30, .40], rotate=[0, 90, 0], mirror="x")]
    about = ("Mass: a two-step platform of cedar, a low sitting tier in front of a high sleeping tier. Cut: gaps between the front boards, plank seams on the treads. Added: end uprights with knobs, a back rail, a formline face painted in relief on every front board. Mirror x.")
    return about, tags("bench", ["house platform", "sleeping platform", "stepped bench", "dais", "house bench", "longhouse bench"], "ground", {"Wood": {**CP, "hollow": True}, "Wood_painted": CP}, setting=["home"]), \
        [L("Wood", [*body, *ends], .75), L("Wood_painted", paintk, .6)]


def walkway_beach():
    r = random.Random(12); LOG, END = "#7a5436", "#a47a50"
    xs, zs = (-1.22, 0, 1.22), (-.50, .50)
    piles = []
    for i, x in enumerate(xs):
        for j, z in enumerate(zs):
            h = .66+r.uniform(-.01, .01)
            piles += [cyl(f"pile{i}{j}", [x, h/2, z], .13+r.uniform(-.008, .012), h, LOG, round=.1),
                      cyl(f"ring{i}{j}", [x, .17, z], .16, .025, CEDD, mode="seam", blend=.02)]
    frame = [cyl("cross", [x, .60, 0], .085, 1.34, END, axis="z", round=.2) for x in xs]
    frame += [cyl("stringer", [0, .72, .48], .085, 2.96, LOG, axis="x", round=.15, mirror="z"), rod("brace", (-1.22, .15, .60), (0, .58, .60), .045, END), rod("brace2", (0, .58, .60), (1.22, .15, .60), .045, END)]
    planks = []
    n = 12; p = 3.0/n
    for i in range(n):
        x = -1.5+p*(i+.5); ln = r.uniform(1.30, 1.50); c = r.choice(["#99683f", "#8d6a4c", "#a87a50", "#867767"])
        planks.append(box(f"plank{i}", [x, .835+r.uniform(-.008, .008), r.uniform(-.05, .05)], [p-.028, .085, ln], c, round=.14, rotate=[0, r.uniform(-1.6, 1.6), 0]))
    planks.append(grp("pegs", [cyl("peg", [0, .88, .48], .028, .025, DARK, round=.3, mirror="z")], repeat=lin(n, 1, 1, p, 0, 0)))
    rope = []
    for x in xs:
        for z in zs:
            rope.append(grp(f"lash{x}{z}", [cyl("o", [0, 0, 0], .155, .09, "#b0905c", round=.6), cyl("i", [0, 0, 0], .118, .3, "#b0905c", mode="sub"), box("turn", [0, 0, 0], [.5, .016, .5], "#7a5c34", mode="seam", blend=.016)], at=[x, .46, z]))
    stones = []
    for k, (x, z, s) in enumerate(((-1.34, .56, 1.0), (-1.05, .42, .65), (.14, -.57, .9), (1.30, .55, .8), (1.10, -.45, 1.1), (-.1, .60, .6))):
        stones.append(grp(f"rock{k}", [ball("r", [0, 0, 0], [.42*s, .30*s, .36*s], "#8f8d84"), box("cut", [0, .33*s, 0], [1, .4*s, 1], "#8f8d84", mode="sub", rotate=[r.uniform(-20, 20), 0, r.uniform(-20, 20)]),
                                        box("cut2", [.30*s, 0, 0], [.22*s, 1, 1], "#7d7b73", mode="sub", rotate=[0, r.uniform(-40, 40), 20])], at=[x, .09*s, z], rotate=[0, r.uniform(0, 180), 0]))
    stones = [grp("rocks", [*stones, box("floor", [0, -1, 0], [6, 2, 6], "#7d7b73", mode="sub")])]
    about = ("Mass: a straight run of deck planks on six round log piles. Added: cross logs, two stringers, diagonal braces, planks of uneven length and tone pegged down, rope lashings on the piles, beach stones at their feet. Ends flat so that runs join.")
    return about, tags("boardwalk", ["walkway", "dock", "pier", "jetty", "wooden bridge", "landing"], "ground", {"Wood": CEDAR, "Rope": "rope", "Stone": "stone"}, setting=["coast"]), \
        [L("Wood", [*piles, *frame, *planks], .85), L("Rope", rope, .95), L("Stone", stones, .95)]


# ---------------------------------------------------------------- Korean furniture
RW, RW_L, RW_D = "#7a3f24", "#8f5030", "#4a2416"
BR, BR_D = "#c09a45", "#6e561f"

def desk_writing_low():
    top = [box("top", [0, .30, 0], [.74, .036, .32], RW_L, round=.12),
           box("flange", [.400, .327, 0], [.105, .034, .32], RW_L, round=.2, rotate=[0, 0, 32], mirror="x"),
           cyl("roll", [.446, .358, 0], .026, .345, RW, axis="z", round=.3, mirror="x")]
    case = [box("case", [0, .232, 0], [.62, .105, .28], RW, round=.03),
            box("drawer_cut", [.145, .232, .14], [.275, .080, .03], RW_D, mode="sub", mirror="x")]
    drawers = [box("front", [.145, .232, .134], [.262, .068, .028], RW_L, round=.12, mirror="x")]
    legs = [grp("side", [box("panel", [.31, .125, 0], [.040, .25, .27], RW, round=.08),
                         grp("window", [box("w", [.31, .09, 0], [.2, .10, .15], RW_D, round=.1), cyl("arch", [.31, .14, 0], .075, .2, RW_D, axis="x")], mode="sub"),
                         box("notch", [.31, .0, 0], [.2, .07, .13], RW_D, mode="sub", round=.5),
                         box("foot", [.315, .016, 0], [.062, .032, .31], RW_D, round=.2),
                         spl("bracket", [(.30, .185, .128, .016), (.265, .172, .128, .013), (.245, .140, .128, .010)], RW_D)], mirror="x")]
    rail = [box("stretcher", [0, .085, -.10], [.60, .036, .030], RW, round=.2)]
    brass = [grp("pull", [cyl("plate", [.145, .244, .149], .022, .008, BR, axis="z", round=.3),
                          grp("ring", [cyl("o", [.145, .222, .157], .026, .012, BR, axis="z", round=.4), cyl("i", [.145, .222, .157], .015, .1, BR, axis="z", mode="sub")])], mirror="x"),
             box("corner", [.338, .318, .150], [.062, .008, .026], BR, round=.2, mirror="xz"),
             ball("stud", [.285, .232, .143], [.022, .022, .014], BR, mirror="x"), box("divider_plate", [0, .232, .142], [.018, .06, .008], BR, round=.3)]
    about = ("Mass: a narrow top board over a shallow drawer case, on two solid side boards. Cut: two drawer openings, an arched window and a foot notch in each side. Added: upturned ends with a rolled lip, two drawer fronts with brass plates and ring pulls, brass corner mounts, feet, a back stretcher. Mirror x.")
    return about, tags("desk", ["scholar's desk", "writing table", "low table", "reading desk", "seoan", "calligraphy desk"], "ground", {"Wood": "lumber", "Wood_drawers": "lumber", "Metal_drawers": "brass"}, setting=["home"], style=["elegant"],
                       parts={"drawers": {"layers": ["Wood_drawers", "Metal_drawers"], "joint": "slide", "pivot": [0, .232, .134], "axis": [0, 0, 1]}}), \
        [L("Wood", [grp("case", case), *top, *legs, *rail], .35), L("Wood_drawers", drawers, .3), L("Metal_drawers", brass, .35, .8)]


def bookcase_open():
    r = random.Random(4); X, Z = .27, .18
    frame = [box("post", [X, .75, Z], [.038, 1.50, .038], RW_D, round=.12, mirror="xz")]
    ys = [.14, .49, .83, 1.14, 1.46]
    for i, y in enumerate(ys):
        frame += [box(f"shelf{i}", [0, y, 0], [2*X+.01, .024, 2*Z+.01], RW_L, round=.04),
                  box(f"rail{i}", [0, y-.012, Z], [2*X+.04, .038, .036], RW, round=.12, mirror="z"),
                  box(f"side{i}", [X, y-.012, 0], [.036, .038, 2*Z+.03], RW, round=.12, mirror="x")]
    frame += [box("top_lip", [0, 1.497, 0], [2*X+.075, .030, 2*Z+.07], RW_D, round=.25), box("apron", [0, .09, Z], [2*X, .05, .020], RW, round=.2, mirror="z"),
              box("apron_cut", [0, .045, 0], [.34, .05, 1], RW_D, mode="sub", round=.5)]
    blue, cream, thread = ["#2f4a6b", "#b98d3f", "#3e5c4a", "#7c3528", "#46618a"], "#e2d6b8", "#f2ead6"
    books = []
    def stack(n, x, y, z, count, w=.20, d=.25):
        yy = y
        for i in range(count):
            h = r.uniform(.030, .042); cx = x+r.uniform(-.012, .012); cz = z+r.uniform(-.01, .01); c = blue[r.randrange(5)]; t = r.uniform(-7, 7)
            books.append(grp(f"{n}{i}", [box("cover", [0, h/2, 0], [w, h, d], c, round=.06), box("cut_f", [0, h/2, d/2], [w+.1, h*.52, .012], cream, mode="sub"), box("pages", [.0, h/2, d/2-.012], [w-.012, h*.52, .014], cream),
                                         box("cut_s", [w/2, h/2, 0], [.012, h*.52, d+.1], cream, mode="sub"), box("page_s", [w/2-.012, h/2, 0], [.014, h*.52, d-.012], cream),
                                         box("spine", [-w/2+.022, h, 0], [.007, .006, d+.004], thread), box("stitch", [-w/2+.012, h, 0], [.030, .006, .008], thread, repeat=lin(1, 1, 4, 0, 0, d*.26)),
                                         box("label", [w*.16, h, d*.08], [.036, .006, d*.52], cream)], at=[cx, yy, cz], rotate=[0, t, 0]))
            yy += h-.001
    stack("a", -.12, ys[0]+.011, .01, 5); stack("a2", .12, ys[0]+.011, -.01, 3)
    stack("b", .11, ys[1]+.011, .01, 4); stack("c", -.10, ys[2]+.011, .0, 6, .22, .26); stack("d", .10, ys[3]+.011, .0, 2); stack("e", -.08, ys[4]+.014, .0, 3, .22, .25)
    jar = [lathe("jar", [-.13, ys[1]+.011, 0], [[.050, 0], [.056, .012], [.092, .06], [.105, .11], [.094, .155], [.055, .19], [.040, .205], [.042, .225], [.054, .235]], "#8fb59d"),
           cyl("mouth", [-.13, ys[1]+.25, 0], .030, .09, "#4f6e5c", mode="sub")]
    rolls = [cyl(f"roll{i}", [.12+dx, ys[2]+.045+dy, 0], .035, .28, "#e2d6b8", axis="z", round=.2) for i, (dx, dy) in enumerate(((-.036, 0), (.038, 0), (0, .060)))]
    rolls += [cyl(f"end{i}", [.12+dx, ys[2]+.045+dy, 0], .020, .33, "#6e4527", axis="z", round=.3) for i, (dx, dy) in enumerate(((-.036, 0), (.038, 0), (0, .060)))]
    pot = [lathe("pot", [-.13, ys[3]+.012, 0], [[.055, 0], [.062, .01], [.060, .13], [.070, .15]], "#a86a3c"), cyl("bore", [-.13, ys[3]+.16, 0], .048, .22, "#4a2416", mode="sub")]
    brushes = [rod(f"brush{i}", (-.13+a*.3, ys[3]+.04, b*.3), (-.13+a, ys[3]+.25, b), .009, "#b98d5a", round=.4) for i, (a, b) in enumerate(((-.05, .02), (.03, -.02), (.045, .03)))]
    brushes += [ball(f"tip{i}", [-.13+a*1.1, ys[3]+.27, b*1.1], [.030, .056, .030], "#2b2b2b") for i, (a, b) in enumerate(((-.05, .02), (.03, -.02), (.045, .03)))]
    brass = [box("cap", [X, 1.497, Z], [.078, .036, .078], BR, round=.15, mirror="xz"), box("shoe", [X, .022, Z], [.046, .044, .046], BR, round=.2, mirror="xz")]
    about = ("Mass: four slim square posts carrying five thin boards, four open tiers. Cut: page edges recessed into each thread-bound book, pot and jar mouths. Added: rails under each board, brass caps and shoes, stacks of books with stitched spines and title slips set slightly askew, a celadon jar, scrolls, a brush pot with brushes.")
    return about, tags("bookcase", ["bookshelf", "sabang takja", "shelf unit", "display shelf", "open shelves", "book rack"], "ground", {"Wood": "lumber", "Metal": "brass", "Paper": "paper", "Ceramic": "porcelain", "Wood_brushes": "lumber"}, setting=["home"], style=["elegant"]), \
        [L("Wood", frame, .35), L("Metal", brass, .35, .8), L("Paper", [*books, *rolls], .85), L("Ceramic", jar, .25), L("Wood_brushes", [*pot, *brushes], .55)]


TYPES = {"shelter_togu": "african/architecture/buildings", "door_t_shaped": "native_american/architecture/doors", "beam_fluted": "first_nations/architecture/roofs", "post_welcome": "first_nations/architecture/posts",
         "smokehouse": "first_nations/architecture/buildings", "platform_drying": "first_nations/architecture/buildings", "bench_house": "first_nations/architecture/interior", "walkway_beach": "first_nations/architecture/docks",
         "desk_writing_low": "korean/props/furniture", "bookcase_open": "korean/props/furniture"}
NUM = ROOT / "_scratch/ex01/numbers.json"


def main(names):
    if (ROOT / "tools/designs/ex01b.py").exists():
        import ex01b
        TYPES.update(ex01b.TYPES); globals().update({k: getattr(ex01b, k) for k in ex01b.TYPES})
    num = json.loads(NUM.read_text()) if NUM.exists() else {}
    for t in names or TYPES:
        d = ROOT / TYPES[t] / t
        if t not in num:
            i = 1
            while (d / "candidates" / f"c{i:02d}.json").exists(): i += 1
            num[t] = f"c{i:02d}"
        about, tg, layers = globals()[t]()
        (d / "candidates").mkdir(exist_ok=True)
        (d / "candidates" / f"{num[t]}.json").write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, indent=1), encoding="utf-8")
        NUM.write_text(json.dumps(num))
        print(f"{TYPES[t]}/{t}:{num[t]}", end=" ")


if __name__ == "__main__":
    sys.modules["ex01"] = sys.modules[__name__]
    main(sys.argv[1:])
