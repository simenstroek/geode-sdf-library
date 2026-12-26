"""SH38: African buildings and stele, Native American buildings (culture run).
Usage: python tools/designs/sh38.py type [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L

FUN, TYPES = {}, {}
def design(p):
    def deco(f):
        t = p.split("/")[-1]; TYPES[t] = p; FUN[t] = f; return f
    return deco
def r4(v): return round(float(v), 4)
def R(v): return [r4(x) for x in v]
def bx(n, x0, x1, y0, y1, z0, z1, c, rd=0, **k): return box(n, R([(x0+x1)/2, (y0+y1)/2, (z0+z1)/2]), R([x1-x0, y1-y0, z1-z0]), c, round=rd, **k)
def disc(n, x, y, z0, z1, r, c, **k): return cyl(n, R([x, y, (z0+z1)/2]), r4(r), r4(z1-z0), c, axis="z", **k)
def post(n, x, y0, y1, z, r, c, **k): return cyl(n, R([x, (y0+y1)/2, z]), r4(r), r4(y1-y0), c, **k)
def turn(n, a, kids, at=(0, 0, 0), **k): return grp(n, kids, at=R(at), rotate=[0, r4(a), 0], **k)
def M(m, **k): return {"material": m, **k}
def tags(is_, aka, mount, layers, **k): return {"schema": 1, "is": is_, "aka": aka, "mount": mount, "layers": layers, **k}
def count(x): return sum(count(q) for q in x["children"]) if "children" in x else 1
def rise(hw, d): return math.sqrt((hw+d)**2-d*d)
def parch(n, cx, y0, sp, hw, d, z0, z1, c, tip=0.0, **k):
    """Pointed arch prism facing +z: jambs y0..sp, two offset circles above; tip > 0 adds a small ogee point."""
    zc, dp = (z0+z1)/2, z1-z0
    head = grp("head", [disc("a", cx+d, sp, z0, z1, hw+d, c), disc("b", cx-d, sp, z0, z1, hw+d, c, mode="intersect"),
                        bx("up", cx-hw-.01, cx+hw+.01, sp-.01, sp+hw+d+.1, z0-.01, z1+.01, c, mode="intersect")])
    kids = [bx("jambs", cx-hw, cx+hw, y0, sp+.012, z0, z1, c), head]
    if tip:
        kids.append(box("tip", R([cx, sp+rise(hw, d)-tip*.25, zc]), R([tip*1.5, tip*1.5, dp-.004]), c, rotate=[0, 0, 45]))
    return grp(n, kids, **k)
def aring(n, cx, y0, sp, hw, d, w, z0, z1, c, tip=0.0, **k):
    """Raised band round a pointed arch, from y0 up."""
    return grp(n, [parch("out", cx, y0, sp, hw+w, d, z0, z1, c, tip and tip+w*.6),
                   parch("in", cx, y0-.2, sp, hw, d, z0-.2, z1+.2, c, tip, mode="sub")], **k)


# ================================================================ PART 1  african
CO, CO_D, CO_L, CO_S = "#d4c5a6", "#a89878", "#e2d6bb", "#bfae8d"   # coral rag and lime
TK, TK_D, TK_L = "#6a4329", "#452a1a", "#85593a"

@design("african/architecture/buildings/house_swahili_front")
def house_swahili_front():
    wall = [bx("body", -3.45, 3.45, .1, 6.2, -1.75, 1.70, CO, .03)]
    for y0, y1, n in ((.35, 3.14, "g"), (3.45, 6.0, "u")):
        wall.append(bx(n+"_gallery", -3.05, 3.05, y0, y1, .40, 1.32, CO_D, mode="sub"))
    bays = ((-2.1, .76), (0, .82), (2.1, .76))
    stone, wood, left, right = [], [], [], []
    for yf, sp, n in ((.35, 2.13, "g"), (3.45, 5.0, "u")):
        for i, (x, hw) in enumerate(bays):
            wall.append(parch(f"{n}_arch{i}", x, yf, sp, hw, .10, 1.0, 2.2, CO_S, .13, mode="sub"))
            stone.append(aring(f"{n}_ring{i}", x, sp, sp, hw, .10, .09, 1.62, 1.755, CO_L, .13))
        for x in (-3.23, -1.08, 1.08, 3.23):
            stone += [bx(f"{n}_pil{x}", x-.17, x+.17, yf-.05, sp+1.02, 1.62, 1.79, CO_L, .03),
                      bx(f"{n}_imp{x}", x-.27, x+.27, sp-.10, sp+.04, 1.27, 1.84, CO_L, .02),
                      bx(f"{n}_base{x}", x-.24, x+.24, yf-.02, yf+.20, 1.28, 1.83, CO_S, .03)]
    stone += [bx("plinth", -3.6, 3.6, 0, .36, -1.88, 1.86, CO_S, .06),
              bx("plinth_joint", -3.7, 3.7, .165, .19, -2, 2, CO_D, mode="sub"),
              bx("floor_course", -3.53, 3.53, 3.14, 3.30, -1.83, 1.83, CO_L, .02),
              bx("floor_course_top", -3.57, 3.57, 3.34, 3.46, -1.87, 1.87, CO_L, .03),
              bx("cornice", -3.53, 3.53, 6.04, 6.20, -1.83, 1.83, CO_L, .02),
              bx("cornice_top", -3.60, 3.60, 6.18, 6.31, -1.90, 1.90, CO_L, .03),
              bx("step1", -1.15, 1.15, 0, .12, 1.7, 2.45, CO_S, .03), bx("step2", -.95, .95, .1, .24, 1.7, 2.18, CO_S, .03)]
    # roof parapet with round-pointed merlons
    for n, x0, x1, z0, z1 in (("pf", -3.48, 3.48, 1.46, 1.74), ("pb", -3.48, 3.48, -1.78, -1.50), ("pl", -3.48, -3.20, -1.6, 1.6), ("pr", 3.20, 3.48, -1.6, 1.6)):
        wall.append(bx(n, x0, x1, 6.18, 6.60, z0, z1, CO, .03))
    def merlons(n, m, p, along, fixed):
        at = lambda y: R([0, y, fixed]) if along == "x" else R([fixed, y, 0])
        rep = lin(m, 1, 1, p, 0, 0) if along == "x" else lin(1, 1, m, 0, 0, p)
        return [box(n+"_stem", at(6.66), [.30, .24, .26] if along == "x" else [.26, .24, .30], CO, round=.1, repeat=rep, mirror="z" if along == "x" else "x"),
                ball(n+"_cap", at(6.79), [.31, .42, .27] if along == "x" else [.27, .42, .31], CO_L, repeat=rep, mirror="z" if along == "x" else "x")]
    fm = merlons("mf", 13, .48, "x", 1.60); fm[0]["mirror"] = fm[1]["mirror"] = None
    for q in fm: q.pop("mirror")
    bm = merlons("mb", 13, .48, "x", -1.64)
    for q in bm: q.pop("mirror")
    wall += fm+bm+merlons("ms", 5, .5, "z", 3.34)
    wall += [bx(f"corner{a}{b}", a*3.34-.19, a*3.34+.19, 6.2, 7.06, b*1.62-.19, b*1.62+.19, CO_L, .1) for a in (-1, 1) for b in (-1, 1)]
    # windows and doors on the gallery back wall
    def window(n, x, y, w, h, z, face=0, at=None, slats=True):
        """In a face looking +z at depth z (turned by `face`)."""
        cut = bx(n+"_hole", x-w/2, x+w/2, y, y+h, z-.2, z+.2, CO_D, mode="sub")
        fr = [grp("frame", [bx("o", x-w/2-.09, x+w/2+.09, y-.09, y+h+.09, z-.08, z+.06, TK, .012),
                            bx("h", x-w/2+.02, x+w/2-.02, y+.02, y+h-.02, z-1, z+1, TK, mode="sub")]),
              bx("leaf", x-w/2, x+w/2, y, y+h, z-.21, z-.12, TK_D),
              bx("mid", x-.035, x+.035, y, y+h, z-.13, z-.075, TK_L),
              bx("rails", x-w/2, x+w/2, y+h*.5-.03, y+h*.5+.03, z-.13, z-.08, TK_L, repeat=lin(1, 2, 1, 0, r4(h*.32), 0)),
              bx("sill", x-w/2-.14, x+w/2+.14, y-.14, y-.07, z-.08, z+.11, TK_L, .01),
              bx("lintel", x-w/2-.14, x+w/2+.14, y+h+.07, y+h+.15, z-.08, z+.09, TK_L, .01)]
        return turn(n+"_c", face, [cut], mode="sub"), turn(n, face, fr)
    def put(n, *a, **k):
        c, f = window(n, *a, **k); wall.append(c); wood.append(f)
    for x in (-2.1, 2.1):
        put(f"gw{x}", x, 1.15, .74, 1.15, .40)
    for x in (-2.1, 0, 2.1):
        put(f"uw{x}", x, 3.75, .80, 1.55, .40)
        put(f"bk_u{x}", x, 4.1, .6, 1.05, 1.75, face=180)
    for x in (-2.1, 2.1):
        put(f"bk_g{x}", x, 1.2, .6, 1.05, 1.75, face=180)
    for s in (90, -90):
        for z, y, n in ((-.8, 1.3, "a"), (-.8, 4.25, "b")):
            u = z*(-1 if s > 0 else 1)
            put(f"side{s}{n}", u, y, .55, .95, 3.45, face=s)
        for yf, sp, n in ((.95, 2.0, "g"), (4.05, 4.9, "u")):      # openings at the gallery ends
            u = -.86 if s > 0 else .86
            wall.append(turn(f"end{s}{n}_c", s, [parch("e", u, yf, sp, .30, .1, 2.8, 3.8, CO_S, .06)], mode="sub"))
            stone.append(turn(f"end{s}{n}", s, [aring("r", u, yf, sp, .30, .1, .08, 3.40, 3.51, CO_L, .06), bx("sill", u-.45, u+.45, yf-.1, yf+.02, 3.38, 3.56, CO_L, .01)]))
    # back door (plank, fixed)
    wall.append(turn("bdoor_c", 180, [bx("h", -.55, .55, .34, 2.4, 1.55, 2.1, CO_D)], mode="sub"))
    wood.append(turn("bdoor", 180, [bx("leaf", -.55, .55, .34, 2.4, 1.52, 1.62, TK), bx("j", -.008, .008, .36, 2.4, 1.6, 1.66, TK_D),
                                    bx("rail", -.5, .5, .7, .84, 1.6, 1.66, TK_D), bx("rail2", -.5, .5, 1.85, 1.99, 1.6, 1.66, TK_D),
                                    bx("lintel", -.72, .72, 2.4, 2.56, 1.66, 1.83, TK_L, .01), bx("jambs", -.70, -.54, .34, 2.42, 1.66, 1.80, TK_L, .01, mirror="x")]))
    # main door: carved arched double leaf
    wall.append(parch("door_c", 0, .3, 2.05, .68, .12, .08, .8, CO_D, .08, mode="sub"))
    wood.append(aring("door_frame", 0, .34, 2.05, .62, .12, .14, .18, .50, TK_D, .08))
    for lst, s in ((left, -1), (right, 1)):
        x0, x1 = (-.64, -.006) if s < 0 else (.006, .64)
        lst.append(grp("leaf", [parch("full", 0, .35, 2.05, .64, .12, .22, .30, TK, .08), bx("half", x0, x1, 0, 3.2, 0, .6, TK, mode="intersect")]))
        for y0, y1 in ((.55, 1.15), (1.28, 2.0)):
            lst += [bx(f"panel{y0}", s*.12 if s > 0 else -.52, .52 if s > 0 else -.12, y0, y1, .29, .335, TK_L, .01),
                    bx(f"panel_in{y0}", s*.19 if s > 0 else -.45, .45 if s > 0 else -.19, y0+.07, y1-.07, .32, .36, TK, .008)]
        lst += [ball("boss", R([s*.32, y, .34]), [.1, .1, .09], TK_D) for y in (.45, 1.215, 2.12)]
        lst.append(disc("ring", s*.08, 1.3, .29, .37, .045, TK_D))
    # balustrades of the upper gallery
    for i, (x, hw) in enumerate(bays):
        wood += [bx(f"rail{i}", x-hw-.04, x+hw+.04, 4.30, 4.42, 1.44, 1.60, TK, .02),
                 bx(f"low{i}", x-hw-.04, x+hw+.04, 3.56, 3.66, 1.47, 1.57, TK, .01),
                 bx(f"mid{i}", x-hw-.04, x+hw+.04, 4.12, 4.18, 1.49, 1.55, TK_L),
                 post(f"bal{i}", x, 3.44, 4.32, 1.52, .032, TK_D, repeat=lin(9, 1, 1, r4(2*hw/9), 0, 0))]
    tg = tags("house", ["swahili house", "coral house", "arcaded house", "two storey house", "stone town house", "merchant house"], "ground",
              {"Plaster": M("plaster", hollow=True, condition=["cracked"]), "Stone": M("limestone"), "Wood": M("teak", finish=["carved"]),
               "Wood_left": M("teak", finish=["carved"]), "Wood_right": M("teak", finish=["carved"])},
              setting=["home", "town"],
              parts={"door_left": {"layers": ["Wood_left"], "joint": "hinge", "pivot": [-.64, .35, .26], "axis": [0, 1, 0]},
                     "door_right": {"layers": ["Wood_right"], "joint": "hinge", "pivot": [.64, .35, .26], "axis": [0, 1, 0]}})
    return ("Mass: a two-storey coral and lime house 7 m wide, 3.6 m deep, 7 m high. Front: two open galleries of three pointed ogee arches on piers with impost capitals, moulded arch bands, "
            "string courses, a flat roof with round-pointed merlons and taller corner blocks. Upper gallery has turned-baluster railings; carved double door (two hinged leaves) up two steps. "
            "Sides have the gallery end arches and shuttered windows, the back shuttered windows and a plank door.",
            tg, [L("Plaster", wall, .92), L("Stone", stone, .88), L("Wood", wood, .75), L("Wood_left", left, .7), L("Wood_right", right, .7)])


WH, WH_D, WH_L, WH_S = "#ddd2b9", "#b3a68a", "#ece3cd", "#cabb9c"    # limewash on coral

def cusps(n, hw, sp, d, z0, z1, c, r, angs, **k):
    """Small circular bites along the pointed arch (cx 0): they leave a cusped edge."""
    out = []
    for i, a in enumerate(angs):
        a = math.radians(a); x = -d+(hw+d)*math.cos(a); y = sp+(hw+d)*math.sin(a)
        out.append(disc(f"c{i}", x-r*.35*math.cos(a), y-r*.35*math.sin(a), z0, z1, r, c, mirror="x"))
    return grp(n, out, **k)

def colonnette(n, x, y0, y1, z, r, c=WH_L):
    return [post(n+"_shaft", x, y0+.1, y1-.14, z, r, c),
            post(n+"_base", x, y0, y0+.14, z, r*1.45, c, round=.02), post(n+"_ring", x, y0+.14, y0+.2, z, r*1.25, c),
            post(n+"_neck", x, y1-.30, y1-.25, z, r*1.3, c),
            post(n+"_cap", x, y1-.18, y1-.09, z, r*1.35, c, round=.02), bx(n+"_abacus", x-r*1.6, x+r*1.6, y1-.10, y1, z-r*1.6, z+r*1.6, c, .01)]

def merlon_row(n, xs, y, z, w, c, cl, d=.22):
    out = []
    for i, x in enumerate(xs):
        out += [bx(f"{n}{i}", x-w/2, x+w/2, y, y+.22, z-d/2, z+d/2, c, .03), ball(f"{n}{i}t", R([x, y+.22, z]), [w, .26, d], cl)]
    return out

@design("african/architecture/buildings/mosque_porch_white")
def mosque_porch_white():
    wall, trim = [], []
    # --- central frame with the great cusped arch
    wall += [bx("front", -2.15, 2.15, .15, 5.55, -.2, 1.40, WH, .02)]
    hw, sp, d, tip = 1.22, 2.75, .62, .22
    wall += [parch("niche", 0, .3, sp, hw, d, .15, 2.0, WH_S, tip, mode="sub"),
             cusps("cusp", hw, sp, d, 1.05, 2.0, WH_S, .19, (9, 24, 39, 54), mode="sub")]
    trim.append(grp("arch_band", [parch("out", 0, sp, sp, hw+.31, d, 1.36, 1.46, WH_L, tip+.14),
                                  parch("in", 0, sp-.2, sp, hw+.19, d, 1.0, 1.9, WH_L, tip+.04, mode="sub")]))
    # inner niche: small pointed recess between two colonnettes
    wall.append(parch("mihrab", 0, .5, 2.55, .58, .32, -.08, .3, WH_D, .12, mode="sub"))
    trim.append(aring("mihrab_ring", 0, 2.55, 2.55, .58, .32, .09, .12, .21, WH_L, .12))
    for x in (-.66, .66):
        trim += colonnette(f"in{x}", x, .3, 2.62, .28, .075)
    for x in (-1.14, 1.14):
        trim += colonnette(f"out{x}", x, .3, sp+.02, 1.22, .10)
    trim += [bx("niche_course", -1.2, -.72, 2.42, 2.56, .12, .24, WH_L, .01, mirror="x")]
    # frame: two raised rectangles with a carved band between
    def frame(n, x, y, w, z1, c=WH_L):
        return [bx(n+"_side", x-w, x, .2, y, 1.30, z1, c, .012, mirror="x"), bx(n+"_top", -x+.01, x-.01, y-w, y, 1.30, z1-.004, c, .012)]
    trim += frame("outer", 2.17, 5.62, .13, 1.52)+frame("mid", 1.73, 5.18, .10, 1.49)+frame("inner", 1.55, 4.98, .06, 1.45)
    trim += [bx("parapet_cap", -2.21, 2.21, 5.60, 5.74, -.25, 1.54, WH_L, .03)]
    # carved band: lozenges with a knob, up both sides and along the top
    for k, (w_, h_, c_) in enumerate(((.17, .045, WH_L), (.075, .065, WH_S))):
        trim += [box(f"loz_side{k}", [1.885, .52, 1.40+h_/2-.01], [w_, w_, h_], c_, rotate=[0, 0, 45], mirror="x", repeat=lin(1, 17, 1, 0, .29, 0)),
                 box(f"loz_top{k}", [0, 5.34, 1.40+h_/2-.01], [w_, w_, h_], c_, rotate=[0, 0, 45], repeat=lin(13, 1, 1, .29, 0, 0))]
        trim[-2] = grp(f"loz_side{k}g", [box("l", [0, 0, 0], [w_, w_, h_], c_, rotate=[0, 0, 45])], at=[1.885, 2.84, r4(1.40+h_/2-.01)], mirror="x", repeat=lin(1, 17, 1, 0, .29, 0))
        trim[-1] = grp(f"loz_top{k}g", [box("l", [0, 0, 0], [w_, w_, h_], c_, rotate=[0, 0, 45])], at=[0, 5.34, r4(1.40+h_/2-.01)], repeat=lin(13, 1, 1, .29, 0, 0))
    for x, y, r in ((1.12, 4.55, .2), (.78, 4.78, .09), (1.38, 3.95, .1)):
        trim += [disc(f"ros{x}", x, y, 1.36, 1.44, r, WH_L, mirror="x"), disc(f"rosi{x}", x, y, 1.36, 1.47, r*.45, WH_S, mirror="x")]
    # --- wings, swung back 35 degrees from the frame's corners
    def wing(s):
        W, z = 1.55, 0.0
        body = [bx("wing", -.1, W, .15, 4.6, -.75, 0, WH, .02), bx("parapet", -.05, W, 4.6, 4.78, -.3, 0, WH, .02),
                parch("niche", .76, .3, 2.55, .42, .32, -.45, .3, WH_S, .1, mode="sub")]
        t = [aring("ring", .76, 2.55, 2.55, .42, .32, .09, -.03, .06, WH_L, .1),
             bx("j0", .12, .20, .2, 3.62, -.03, .05, WH_L, .01), bx("j1", 1.32, 1.40, .2, 3.62, -.03, .05, WH_L, .01), bx("j2", .12, 1.40, 3.56, 3.66, -.03, .06, WH_L, .01),
             *colonnette("cl", .34, .3, 2.6, -.04, .065), *colonnette("cr", 1.18, .3, 2.6, -.04, .065),
             bx("course", -.02, W+.05, 3.86, 3.98, -.3, .09, WH_L, .015), bx("panel", .16, W-.12, 4.08, 4.42, -.02, .045, WH_L, .01),
             grp("panel_carve", [box("l", [0, 0, 0], [.13, .13, .04], WH_S, rotate=[0, 0, 45])], at=[.76, 4.25, .05], repeat=lin(5, 1, 1, .23, 0, 0)),
             bx("cornice", -.02, W+.07, 4.58, 4.70, -.34, .10, WH_L, .02), bx("end", W-.08, W+.05, .2, 4.62, -.12, .06, WH_L, .012),
             bx("plinth", -.05, W+.14, 0, .3, -.8, .18, WH_S, .03),
             *merlon_row("m", (.22, .62, 1.02, 1.42), 4.72, -.12, .27, WH, WH_L)]
        return body, t
    wb, wt = wing(1)
    place = lambda n, kids: grp(n, [turn("right", 35, kids, at=(2.12, 0, 1.22))], mirror="x")
    wall.append(place("wings", wb)); trim.append(place("wing_trim", wt))
    # --- hall behind, drum and dome
    wall += [bx("hall", -2.55, 2.55, .15, 4.6, -2.3, .1, WH, .02), bx("hall_parapet", -2.55, 2.55, 4.6, 4.78, -2.3, -2.0, WH, .02),
             bx("hall_parapet_side", 2.25, 2.55, 4.6, 4.78, -2.05, -.3, WH, .02, mirror="x")]
    for x in (-1.5, 0, 1.5):
        wall.append(turn(f"bk{x}", 180, [parch("h", x, 1.3, 2.7, .34, .26, 2.05, 2.6, WH_D, .08)], mode="sub"))
        trim.append(turn(f"bkr{x}", 180, [aring("r", x, 2.7, 2.7, .34, .26, .08, 2.27, 2.35, WH_L, .08), bx("sill", x-.5, x+.5, 1.18, 1.3, 2.25, 2.4, WH_L, .012),
                                          bx("jamb", x-.42, x-.34, 1.3, 2.72, 2.27, 2.34, WH_L), bx("jamb2", x+.34, x+.42, 1.3, 2.72, 2.27, 2.34, WH_L)]))
    for x in (-1.0, 0, 1.0):
        wall.append(turn(f"side{x}", 90, [parch("h", x+.9, 1.5, 2.6, .18, .14, 2.3, 2.9, WH_D, .05)], mode="sub", mirror=None) if False else
                    bx(f"slit{x}", 2.35, 2.8, 3.5, 3.95, x-1.0-.09, x-1.0+.09, WH_D, .05, mode="sub", mirror="x"))
    trim += [bx("hall_cornice", -2.62, 2.62, 4.56, 4.68, -2.37, -.6, WH_L, .02), bx("hall_plinth", -2.64, 2.64, 0, .3, -2.39, -.2, WH_S, .03),
             *merlon_row("bm", [-2.25+.5*i for i in range(10)], 4.76, -2.16, .28, WH, WH_L),
             bx("floor", -2.3, 2.3, 0, .3, -.3, 1.68, WH_S, .03), bx("step", -1.5, 1.5, 0, .15, 1.6, 1.95, WH_S, .03)]
    cz = -.45
    wall += [post("drum", 0, 4.5, 5.6, cz, 1.55, WH),
             lathe("dome", [0, 5.55, cz], [[1.5, 0], [1.53, .25], [1.45, .6], [1.22, .98], [.86, 1.3], [.42, 1.52], [.14, 1.64], [0, 1.68]], WH_L)]
    trim += [post("drum_base", 0, 4.6, 4.8, cz, 1.66, WH_L, round=.02), post("drum_rim", 0, 5.5, 5.66, cz, 1.62, WH_L, round=.04),
             lathe("finial", [0, 7.18, cz], [[.16, 0], [.19, .07], [.07, .13], [.13, .24], [.13, .28], [.05, .38], [0, .42]], WH_L)]
    tg = tags("porch", ["domed porch", "mosque entrance", "prayer porch", "white mosque porch", "portal", "qibla porch"], "ground",
              {"Plaster": M("plaster", hollow=True, finish=["whitewashed"]), "Stone": M("limestone", finish=["carved"])}, setting=["temple", "town"])
    return ("Mass: a tall rectangular portal 4.3 m wide and 5.7 m high with a deep cusped pointed arch niche, two wings swung back 35 degrees with smaller arched niches, a flat-roofed hall behind and a drum with a slightly pointed dome and finial. "
            "Carving: two raised frames with a band of lozenges, rosettes in the spandrels, colonnettes at both arches, round-topped merlons. Back has three arched windows, sides small slits.",
            tg, [L("Plaster", wall, .92), L("Stone", trim, .85)])


def octa(n, a, y0, y1, c, rd=0, **k):
    """Octagonal prism with a face to the front, apothem a."""
    return grp(n, [bx("sq", -a, a, y0, y1, -a, a, c, rd), box("turned", R([0, (y0+y1)/2, 0]), R([2*a, y1-y0+.02, 2*a]), c, rotate=[0, 45, 0], round=rd, mode="intersect")], **k)

@design("african/architecture/buildings/tomb_domed")
def tomb_domed():
    A = 2.45; half = A*math.tan(math.radians(22.5))
    wall = [octa("body", A, .2, 3.75, WH), octa("room", A-.42, .28, 3.42, WH_D, mode="sub")]
    trim = []
    for i in range(4):          # arched openings straight through two opposite faces each
        wall.append(turn(f"arch{i}", 45*i, [parch("o", 0, .28, 2.15, .60, .22, -A-.3, -A+.75, WH_S, .12),
                                            parch("p", 0, .28, 2.15, .60, .22, A-.75, A+.3, WH_S, .12)], mode="sub"))
    for i in range(8):
        f = [aring("ring", 0, 2.15, 2.15, .60, .22, .10, A-.02, A+.06, WH_L, .12),
             bx("top", -.86, .86, 3.24, 3.33, A-.03, A+.07, WH_L, .01), bx("side", .78, .86, .3, 3.3, A-.03, A+.06, WH_L, .01, mirror="x"),
             bx("imp", .57, .80, 2.05, 2.16, A-.25, A+.10, WH_L, .012, mirror="x"), bx("imp2", .59, .76, 1.93, 1.98, A-.22, A+.08, WH_S, 0, mirror="x"),
             post("col", .69, .3, 2.06, A+.01, .075, WH_L, mirror="x"),
             bx("colbase", .59, .79, .2, .42, A-.1, A+.12, WH_L, .02, mirror="x"),
             grp("spandrel", [disc("ros", .55, 3.02, A-.02, A+.045, .12, WH_L), disc("rosi", .55, 3.02, A-.02, A+.07, .055, WH_S),
                              disc("dot", .30, 3.14, A-.02, A+.045, .05, WH_L), disc("dot2", .70, 2.72, A-.02, A+.045, .05, WH_L)], mirror="x")]
        trim.append(turn(f"face{i}", 45*i, f))
        # parapet: low wall, four rounded merlons, a knobbed post on the corner
        m = [bx("low", -half-.02, half+.02, 3.92, 4.08, A-.22, A+.04, WH_L, .02)]
        for j in range(4):
            x = -.66+.44*j
            m += [bx(f"m{j}", x-.14, x+.14, 4.05, 4.30, A-.19, A+.01, WH, .03), ball(f"m{j}t", R([x, 4.30, A-.09]), [.28, .34, .20], WH_L)]
        trim.append(turn(f"parapet{i}", 45*i, m))
        a = math.radians(22.5+45*i); r = (A+.02)/math.cos(math.radians(22.5)); cx, cz = r*math.sin(a), r*math.cos(a)
        trim += [box(f"corner{i}", R([cx*.992, 1.95, cz*.992]), [.30, 3.4, .30], WH, rotate=[0, r4(22.5+45*i), 0], round=.02),
                 post(f"cpost{i}", cx*.97, 3.9, 4.45, cz*.97, .15, WH_L, round=.04), ball(f"cknob{i}", R([cx*.97, 4.52, cz*.97]), [.27, .42, .27], WH_L)]
    trim += [octa("plinth", A+.34, 0, .16, WH_S, .02), octa("plinth2", A+.20, .12, .30, WH_L, .02),
             grp("cornice", [octa("c1", A+.09, 3.50, 3.66, WH_L, .02), octa("hole", A-.3, 3.3, 4.0, WH_L, mode="sub")]),
             grp("cornice2", [octa("c2", A+.19, 3.70, 3.90, WH_L, .03), octa("hole", A-.3, 3.5, 4.2, WH_L, mode="sub")]),
             # the grave inside
             bx("grave1", -.55, .55, .28, .46, -1.0, .75, WH_S, .03), bx("grave2", -.42, .42, .44, .72, -.87, .62, WH_L, .03),
             cyl("grave_top", R([0, .72, -.125]), .26, 1.3, WH_L, axis="z", round=.05), post("head_stone", 0, .4, 1.25, -1.0, .13, WH_L, round=.08)]
    wall += [octa("roof", A-.05, 3.66, 3.92, WH), post("drum", 0, 3.85, 4.62, 0, 1.98, WH)]
    wall.append(lathe("dome", [0, 4.55, 0], [[1.88, 0], [1.93, .30], [1.85, .72], [1.62, 1.18], [1.22, 1.62], [.72, 1.94], [.28, 2.12], [0, 2.18]], WH_L))
    trim += [post("drum_rim", 0, 4.50, 4.66, 0, 2.05, WH_L, round=.04), post("drum_foot", 0, 3.9, 4.04, 0, 2.06, WH_L, round=.02),


             ball("petals", [0, 4.10, 0], [.25, .58, .25], WH_L, repeat=rad(32, 2.0)),
             lathe("finial", [0, 6.68, 0], [[.20, 0], [.24, .09], [.09, .17], [.16, .30], [.16, .36], [.06, .46], [.11, .53], [.05, .62], [0, .72]], WH_L)]
    tg = tags("tomb", ["domed tomb", "mausoleum", "tomb pavilion", "shrine", "qubba", "domed pavilion"], "ground",
              {"Plaster": M("plaster", hollow=True, finish=["whitewashed"]), "Stone": M("limestone", finish=["carved"])}, setting=["temple", "town"])
    return ("Mass: an octagonal limewashed pavilion 5.8 m across with a pointed arch open in each of its eight faces, on a two-step plinth, a double cornice, a parapet of rounded merlons with knobbed corner posts, "
            "a drum ringed with petals and a tall pointed dome with a turned finial, 7.3 m high. Inside stands a stepped grave with a head stone. Eight-fold symmetric.",
            tg, [L("Plaster", wall, .92), L("Stone", trim, .85)])


RK, RK_D, RK_L, RK_H = "#c28562", "#ab7052", "#d49c77", "#5a3526"    # red tuff

@design("african/architecture/buildings/church_rock_hewn")
def church_rock_hewn():
    rn = random.Random(12)
    F = .7                                                            # pit floor
    pit = [bx("mass", -4.55, 4.55, 0, 4.25, -4.55, 4.35, RK_D, .12),
           bx("pit", -3.45, 3.45, F, 6, -3.45, 3.45, RK_D, .04, mode="sub"),
           bx("front_low", -5, 5, 1.25, 6, 3.2, 5, RK_D, .05, mode="sub"),
           bx("side_step", -5, 5, 2.55, 6, 1.5, 5, RK_D, .05, mode="sub"),
           bx("side_step2", 3.0, 5, 3.4, 6, -.4, 5, RK_D, .05, mode="sub"),
           bx("entry", -.8, .8, F, 3, 3.0, 5, RK_D, .02, mode="sub")]
    # broad chisel facets down the outside, broken blocks along the top
    for i in range(6):
        t = -3.9+1.56*i+rn.uniform(-.25, .25)
        for n, at, yaw, lean, size in (("l", [-5.02, 2.2, t], rn.uniform(-16, 16), rn.uniform(-5, 2), [1.1, 6, 1.9]),
                                       ("r", [5.02, 2.2, -t], rn.uniform(-16, 16), rn.uniform(-2, 5), [1.1, 6, 1.9]),
                                       ("b", [t, 2.2, -5.02], rn.uniform(-16, 16), rn.uniform(-5, 2), [1.9, 6, 1.1])):
            rot = [0, yaw, lean] if n != "b" else [-lean, yaw, 0]
            pit.append(box(n+f"cut{i}", R(at), size, RK, rotate=R(rot), mode="sub", round=.08))
        for n, at in (("tb", [t, 4.5, rn.uniform(-4.4, -3.7)]), ("tl", [rn.uniform(-4.4, -3.7), 4.5, t*.6-1.4]), ("tr", [rn.uniform(3.7, 4.4), 4.5, t*.6-1.6])):
            pit.append(box(n+f"top{i}", R(at), [r4(rn.uniform(.7, 1.3)), r4(rn.uniform(.55, .8)), r4(rn.uniform(.7, 1.3))], RK_L,
                           rotate=R([rn.uniform(-9, 9), rn.uniform(0, 90), rn.uniform(-9, 9)]), mode="sub", round=.1))
    # rock strata and monks' cells in the pit walls
    pit += [bx("bed1", -5, 5, 1.72, 1.76, -5, 5, RK, mode="seam", blend=.03), bx("bed2", -5, 5, 3.05, 3.09, -5, 5, RK, mode="seam", blend=.025)]
    for x in (-2.3, 1.9):
        pit.append(parch(f"cell{x}", x, F+.55, F+1.45, .34, .10, -4.15, -3.2, RK_H, mode="sub"))
    pit.append(turn("cell_side", -90, [parch("c", -1.1, F+.4, F+1.4, .38, .10, -4.2, -3.2, RK_H)], mode="sub"))
    # stair cut along the left wall up to the ground
    for i in range(12):
        pit.append(bx(f"stair{i}", -3.5, -2.95, F-.05, F+.28*(i+1), 2.55-.34*(i+1), 2.55-.34*i+.02, RK_L, .02))
    # --- the church
    def cross(n, w, l, y0, y1, c, rd=.03, **k):
        return grp(n, [bx("ew", -l, l, y0, y1, -w, w, c, rd), bx("ns", -w, w, y0, y1, -l, l, c, rd)], **k)
    W, E, top = 1.0, 2.55, 4.85
    church = [cross("step1", W+.48, E+.42, F-.05, F+.2, RK_D), cross("step2", W+.32, E+.28, F+.15, F+.4, RK), cross("step3", W+.16, E+.14, F+.35, F+.6, RK_L),
              cross("body", W, E, F+.55, top, RK, .02),
              cross("base_band", W+.07, E+.07, F+.55, F+.85, RK_L), cross("band1", W+.07, E+.07, 2.72, 2.88, RK_L), cross("band2", W+.06, E+.06, 3.70, 3.80, RK_L),
              cross("cornice", W+.11, E+.11, top-.28, top-.08, RK_L), cross("coping", W+.15, E+.15, top-.11, top+.04, RK_L),
              # three crosses one inside another on the flat roof
              cross("roof1", W-.16, E-.16, top, top+.14, RK_D), cross("roof2", W-.38, E-.34, top+.1, top+.25, RK_L), cross("roof3", W-.66, E-.52, top+.21, top+.37, RK)]
    wood, door = [], []
    def upper(n, a, x, z, hw=.20):
        church.append(turn(n+"c", a, [parch("h", x, 3.95, 4.22, hw, .10, z-.35, z+.3, RK_H, .09, mode="sub")], mode="sub"))
        church.append(turn(n, a, [aring("hood", x, 4.05, 4.22, hw, .10, .09, z-.04, z+.09, RK_L, .09), bx("sill", x-hw-.13, x+hw+.13, 3.86, 3.96, z-.05, z+.11, RK_L, .015)]))
        wood.append(turn(n+"w", a, [bx("m", x-.03, x+.03, 3.93, 4.50, z-.22, z-.15, TK), bx("t", x-hw-.02, x+hw+.02, 4.16, 4.22, z-.22, z-.16, TK)]))
    def lower(n, a, x, z):
        church.append(turn(n+"c", a, [bx("h", x-.24, x+.24, 1.95, 2.52, z-.22, z+.3, RK_H, mode="sub")], mode="sub"))
        church.append(turn(n, a, [grp("fr", [bx("o", x-.35, x+.35, 1.84, 2.63, z-.04, z+.08, RK_L, .012), bx("i", x-.24, x+.24, 1.95, 2.52, z-.5, z+.5, RK_L, mode="sub")]),
                                  bx("v", x-.035, x+.035, 1.93, 2.54, z-.09, z+.01, RK_L), bx("hz", x-.26, x+.26, 2.20, 2.27, z-.09, z+.01, RK_L),
                                  bx("ears", x+.30, x+.43, 2.55, 2.67, z-.04, z+.13, RK_L, .01), bx("ears2", x-.43, x-.30, 2.55, 2.67, z-.04, z+.13, RK_L, .01),
                                  bx("ears3", x+.30, x+.43, 1.80, 1.92, z-.04, z+.13, RK_L, .01), bx("ears4", x-.43, x-.30, 1.80, 1.92, z-.04, z+.13, RK_L, .01)]))
    for i, a in enumerate((0, 90, 180, 270)):
        upper(f"end{i}a", a, -.45, E); upper(f"end{i}b", a, .45, E)
        if a:
            lower(f"low{i}", a, 0, E)
    for i, a in enumerate((0, 90, 180, 270)):                        # the eight flanks of the arms
        u = (E+W)/2+.05
        upper(f"flank{i}a", a, u, W, .18); upper(f"flank{i}b", a, -u, W, .18)
    # west door with its Aksumite frame of square beam ends
    church.append(bx("door_hole", -.55, .55, F+.6, 3.35, E-.4, E+.4, RK_H, .01, mode="sub"))
    church += [bx("jamb", .53, .72, F+.55, 3.5, E-.05, E+.13, RK_L, .015, mirror="x"), bx("lintel", -.86, .86, 3.33, 3.52, E-.05, E+.15, RK_L, .015),
               bx("over", -.66, .66, 3.54, 3.64, E-.05, E+.10, RK_L, .01)]
    church += [bx(f"beam{y}", .66, .83, y, y+.17, E-.02, E+.23, RK_D, .02, mirror="x") for y in (1.42, 2.35, 3.33)]
    door += [bx("leaf", -.56, .56, F+.6, 3.36, E-.18, E-.10, TK), bx("split", -.008, .008, F+.62, 3.35, E-.11, E-.06, TK_D),
             bx("rail", -.54, .54, 1.62, 1.74, E-.11, E-.06, TK_D, .008), bx("rail2", -.54, .54, 2.55, 2.67, E-.11, E-.06, TK_D, .008),
             ball("stud", [0, 1.68, E-.055], [.07, .07, .06], TK_L, repeat=lin(6, 1, 1, .18, 0, 0)), ball("stud2", [0, 2.61, E-.055], [.07, .07, .06], TK_L, repeat=lin(6, 1, 1, .18, 0, 0))]
    tg = tags("church", ["rock church", "rock-hewn church", "lalibela church", "cross church", "carved church", "monolithic church"], "ground",
              {"Stone": M("tuff", condition=["weathered"]), "Wood": M("lumber"), "Wood_door": M("lumber")}, setting=["temple", "ruins"],
              parts={"door": {"layers": ["Wood_door"], "joint": "hinge", "pivot": [-.56, F+.6, E-.14], "axis": [0, 1, 0]}})
    return ("Mass: a cross-shaped church cut from red tuff, standing free in its square pit of the same rock; the pit is cut down at the front to show it, with a stair along the left wall and monks' cells in the walls. "
            "The church stands on three steps, has string courses, a deep cornice, three nested crosses on its flat roof, ogee-hooded upper windows, barred lower windows and a west door framed with square beam ends.",
            tg, [L("Stone", pit+church, .93), L("Wood", wood, .75), L("Wood_door", door, .7)])


GR, GR_D, GR_L, GR_H = "#aca598", "#8a847a", "#c4beb0", "#4c4842"    # weathered granite

@design("african/props/monuments/obelisk_aksum")
def obelisk_aksum():
    W, D, Y0, TOP = .86, .42, .5, 8.3
    st = [bx("shaft", -W, W, Y0-.1, TOP, -D, D, GR, .03)]
    # the rounded head on a narrowed neck
    st += [disc("head", 0, 8.52, -D+.04, D-.04, .80, GR, round=.04), bx("head_neck", -.66, .66, 8.2, 8.55, -D+.04, D-.04, GR),
           disc("neck_l", -.90, 8.33, -1, 1, .24, GR_D, mode="sub"), disc("neck_r", .90, 8.33, -1, 1, .24, GR_D, mode="sub"),
           grp("half_ring", [disc("o", 0, 8.55, D-.07, D+.012, .63, GR_L), disc("i", 0, 8.55, D-.3, D+.2, .50, GR_L, mode="sub"),
                             bx("up", -1, 1, 8.55, 9.5, 0, 1, GR_L, mode="intersect")], mirror="z"),
           bx("head_bar", -.63, .63, 8.45, 8.58, D-.08, D+.012, GR_L, .012, mirror="z"),
           disc("boss", 0, 8.86, D-.08, D+.02, .17, GR_L, mirror="z", round=.02), disc("boss_in", 0, 8.86, D-.08, D+.045, .075, GR_D, mirror="z", round=.02)]
    # sunk middle field between two corner strips, both faces
    st.append(bx("field", -.60, .60, 1.78, 8.04, D-.07, D+.3, GR_D, mode="sub", mirror="z"))
    P, n = 1.04, 6
    y = 1.90                                                          # foot of the first storey
    win = grp("windows", [bx("frame", .08, .50, .20, .80, D-.09, D-.015, GR_L, .012), bx("hole", .17, .41, .29, .71, D-.2, D+.1, GR_H, mode="sub"),
                          bx("mv", .27, .31, .27, .73, D-.12, D-.05, GR_L), bx("mh", .15, .43, .48, .52, D-.12, D-.05, GR_L),
                          bx("sill", .03, .55, .14, .22, D-.09, D+.012, GR_L, .01)], mirror="x")
    # each storey: two barred windows and a beam course with round beam ends
    for i in range(n):
        st.append(grp(f"storey{i}", [win], at=[0, r4(y+i*P-.04), 0], mirror="z"))
    beam = [bx("bar", -.89, .89, 0, .15, D-.09, D+.015, GR_L, .015, mirror="z"),
            disc("end", 0, .075, D-.05, D+.09, .068, GR_L, mirror="z", repeat=lin(5, 1, 1, .33, 0, 0), round=.015),
            bx("side_bar", W-.03, W+.015, 0, .15, -D-.01, D+.01, GR_L, .012, mirror="x"),
            cyl("side_end", [W+.035, .075, 0], .068, .11, GR_L, axis="x", mirror="x", round=.015, repeat=lin(1, 1, 2, 0, 0, .34))]
    for i in range(n+1):
        st.append(grp(f"beams{i}", beam, at=[0, r4(1.74+i*P), 0]))
    st += [bx("side_groove", W-.05, W+.2, 1.0, 8.1, -.05, .05, GR_D, mode="sub", mirror="x")]
    # the false door at the foot, both faces: frame with square beam ends, sunk leaf, a knocker ring
    st += [bx("door_frame", -.52, .52, Y0-.02, 1.66, D-.05, D+.05, GR_L, .012, mirror="z"),
           bx("door_sunk", -.38, .38, Y0, 1.50, D-.05, D+.3, GR_D, mode="sub", mirror="z"),
           bx("door_split", -.012, .012, Y0, 1.50, D-.09, D+.3, GR_H, mode="sub", mirror="z"),
           bx("door_panel", .07, .31, .66, 1.34, D-.08, D-.025, GR, .008, mirror="xz"),
           bx("door_beam", .42, .60, 1.50, 1.68, D-.05, D+.10, GR_L, .015, mirror="xz"), bx("door_beam2", .42, .60, .52, .68, D-.05, D+.10, GR_L, .015, mirror="xz"),
           {"name": "knocker", "preset": "torus", "at": [0, 1.02, D-.015], "major": .09, "minor": .025, "axis": "z", "color": GR_L, "blend": 0, "mirror": "z"}]
    # chips on the old edges
    rn = random.Random(5)
    for i, (x, yy) in enumerate(((W, 7.3), (-W, 5.6), (W, 3.2), (-W, 2.0), (.72, 8.92), (-W, 7.9))):
        st.append(box(f"chip{i}", R([x*1.03, yy, rn.choice((-D, D))]), R([rn.uniform(.14, .22), rn.uniform(.18, .4), rn.uniform(.16, .26)]), GR_D,
                      rotate=R([rn.uniform(20, 50), rn.uniform(25, 55), rn.uniform(20, 50)]), mode="sub"))
    # stepped stone footing and the offering slab with its cups
    st += [bx("foot1", -1.75, 1.75, 0, .28, -1.2, 1.2, GR_D, .05), bx("foot2", -1.35, 1.35, .24, .52, -.85, .85, GR, .04),
           bx("foot_joint", -.03, .03, .1, .28, -2, 2, GR_H, mode="seam", blend=.02, repeat=lin(3, 1, 1, 1.1, 0, 0)),
           bx("altar", -1.05, 1.05, 0, .22, 1.1, 2.0, GR, .04), bx("altar_rim", -.93, .93, .2, .3, 1.27, 1.88, GR_L, .02),
           bx("altar_field", -.86, .86, .24, .5, 1.34, 1.81, GR_D, mode="sub")]
    st += [grp("cups", [cyl("cup", [0, .275, 1.575], .15, .09, GR_L, round=.02), cyl("in", [0, .33, 1.575], .10, .09, GR_H, mode="sub")], repeat=lin(3, 1, 1, .55, 0, 0))]
    tg = tags("stele", ["obelisk", "aksum obelisk", "carved stele", "monolith", "standing stone", "monument"], "ground",
              {"Stone": M("granite", finish=["carved"], condition=["weathered", "chipped"])}, setting=["temple", "ruins", "town"])
    return ("Mass: a single granite slab 1.7 m wide and 9.3 m high carved as a tall narrow house, with a rounded head on a notched neck, on a two-step footing with an offering slab and three cups in front. "
            "Front and back: a false door with frame, square beam ends and a ring, six storeys of paired barred windows in a sunk field, beam courses with round beam ends that carry round the sides.",
            tg, [L("Stone", st, .9)])


# ================================================================ PART 2  native_american
AD, AD_D, AD_L, AD_HOLE = "#cfa87a", "#b08a5f", "#dbba8e", "#4a3424"
LOG, LOG_D, LOG_L = "#7d5636", "#553722", "#a07a52"
SS1, SS2, SS3, MORTAR = "#bd9468", "#a87f58", "#cda77a", "#8a6a4c"
SMOKE = lambda at, size: {"smoke": {"for": "smoke", "at": R(at), "size": size}}

def radial(n, x_w, y, h, r_c, d, c, m, phase, rd=.3, **k):
    """m copies of a block round the y axis, its long side along the circle."""
    return turn(n, phase, [box("stone", [0, r4(y), 0], R([x_w, h, d]), c, round=rd, repeat=rad(m, r4(r_c)))], **k)

def masonry(n, y0, y1, ch, rf, m, rn, d=.26, lay=(.40, .27, .33)):
    """Dry-laid sandstone courses round a tower: rf(y) is the outer radius. Three stone sizes, repeated m times a course."""
    out = []; k = round((y1-y0)/ch); ch = (y1-y0)/k
    for j in range(k):
        y = y0+ch*(j+.5); r = rf(y); pitch = 2*math.pi*r/m; off = rn.uniform(0, 1)
        sizes = list(lay); rn.shuffle(sizes); x = 0.0
        for i, f in enumerate(sizes):
            w = pitch*f; proud = rn.uniform(-.015, .03)
            out.append(radial(f"{n}{j}_{i}", w-.03, y+rn.uniform(-.008, .008), ch-rn.uniform(.018, .04), r-d/2+proud, d,
                              rn.choice((SS1, SS1, SS2, SS3)), m, (off*pitch+x+w/2)/pitch*360/m, rn.uniform(.22, .4)))
            x += w
    return out

def ladder(n, foot, top, half, r, rungs, c=LOG, cr=LOG_L):
    """Two poles from foot to top (x centred on foot's x) with rungs."""
    (x, y0, z0), (_, y1, z1) = foot, top
    out = []
    for s in (-1, 1):
        out.append({"name": f"{n}pole{s}", "brush": "cylinder", "from": R([x+s*half, y0, z0]), "to": R([x+s*half, y1, z1]), "radius": r, "color": c, "blend": 0, "round": .02})
    for i in range(rungs):
        t = (i+1)/(rungs+1.6)
        out.append(cyl(f"{n}rung{i}", R([x, y0+(y1-y0)*t, z0+(z1-z0)*t]), r*.62, r4(2*half+r*3.2), cr, axis="x", round=.3))
    return out

@design("native_american/architecture/buildings/kiva_roofed")
def kiva_roofed():
    rn = random.Random(3); RO = 2.98; H = 1.18
    stone = [grp("core", [post("o", 0, 0, H-.16, 0, RO-.09, MORTAR), post("i", 0, -.2, 2, 0, RO-.5, MORTAR, mode="sub")])]
    stone += masonry("s", 0, H-.17, .2, lambda y: RO, 14, rn, .3)
    # coping blocks on the rim
    stone += [radial("cap_a", .50, H-.085, .18, RO-.27, .54, SS3, 20, 0, .25), radial("cap_b", .40, H-.095, .17, RO-.265, .52, SS1, 20, 9.1, .3)]
    a = 38
    stone += [turn("gap", a, [bx("cut", -.55, .55, .02, 2, 2.2, 3.4, MORTAR, mode="sub")], mode="sub"),
              turn("steps", a, [bx("s1", -.57, .57, 0, .24, 2.6, 3.22, SS1, .03), bx("s2", -.56, .56, 0, .50, 2.5, 2.93, SS3, .03),
                                bx("s3", -.56, .56, 0, .74, 2.35, 2.66, SS1, .03),
                                bx("jamb", .52, .80, 0, .42, 2.6, 3.05, SS2, .06, mirror="x"), bx("jamb2", .53, .79, .43, .80, 2.55, 3.0, SS1, .06, mirror="x"),
                                bx("jamb3", .52, .80, .81, H, 2.48, 2.99, SS3, .05, mirror="x")])]
    hx, hz = .15, .35
    roof = [post("disc", 0, 0, .88, 0, RO-.42, AD),
            ball("patch1", [-1.3, .84, .9], [1.8, .11, 1.4], "#d2ac7f", blend=.04), ball("patch2", [.9, .84, -1.2], [2.0, .10, 1.5], "#c9a276", blend=.04),
            turn("step_gap", a, [bx("cut", -.57, .57, .5, 2, 2.3, 3.4, AD_D, mode="sub")], mode="sub"),
            bx("hatch", hx-.56, hx+.56, .1, 2, hz-.56, hz+.56, AD_HOLE, .03, mode="sub")]
    vx, vz = 1.15, -1.1
    roof += [grp("vent", [bx("curb", vx-.3, vx+.3, .82, 1.06, vz-.24, vz+.24, AD_L, .08), bx("hole", vx-.17, vx+.17, .9, 1.3, vz-.11, vz+.11, AD_HOLE, .04, mode="sub")])]
    wood = [bx("curb_f", hx-.72, hx+.72, .85, 1.02, hz+.55, hz+.72, LOG, .05), bx("curb_b", hx-.72, hx+.72, .85, 1.02, hz-.72, hz-.55, LOG, .05),
            bx("curb_l", hx-.72, hx-.55, .86, 1.0, hz-.6, hz+.6, LOG_D, .05), bx("curb_r", hx+.55, hx+.72, .86, 1.0, hz-.6, hz+.6, LOG_D, .05),
            bx("lining", hx-.58, hx+.58, .66, .80, hz-.58, hz+.58, LOG_D), bx("lining_in", hx-.50, hx+.50, .5, 1, hz-.50, hz+.50, LOG_D, mode="sub")]
    wood[-2:] = [grp("lining", wood[-2:])]
    wood += ladder("l", (hx-.08, .08, hz+.42), (hx-.08, 3.15, hz-.72), .29, .055, 9)
    tg = tags("kiva", ["round kiva", "pueblo kiva", "ceremonial room", "underground room", "kiva with ladder"], "ground",
              {"Stone": M("sandstone", condition=["weathered"]), "Adobe": M("adobe", hollow=True), "Wood": M("log")}, setting=["temple", "town"],
              sockets=SMOKE((vx, 1.08, vz), .25))
    return ("Mass: a round kiva 6 m across: a low ring of coursed sandstone with a coping of blocks round a flat adobe roof. A square hatch with a log curb, the ladder standing in it and reaching above; "
            "a small stone-curbed smoke vent; three steps in a gap of the wall. Smoke socket on the vent.",
            tg, [L("Stone", stone, .92), L("Adobe", roof, .97), L("Wood", wood, .85)])

@design("native_american/architecture/buildings/tower_round_stone")
def tower_round_stone():
    rn = random.Random(8); H = 5.6
    rf = lambda y: 2.45-.47*(y/H)**.9
    core = [lathe("core", [0, 0, 0], [[r4(rf(y)-.11), r4(y)] for y in (0, 1.4, 2.8, 4.2, H-.5)], MORTAR),
            grp("parapet", [lathe("o", [0, 0, 0], [[r4(rf(H-.55)-.11), r4(H-.55)], [r4(rf(H)-.1), H-.02]], MORTAR),
                            post("i", 0, H-.8, H+1, 0, rf(H)-.45, MORTAR, mode="sub")])]
    stone = core+masonry("s", 0, H, .2, rf, 11, rn, .28)
    rt = rf(H)
    stone += [radial("cap_a", .44, H+.04, .2, rt-.2, .46, SS1, 17, 0, .3), radial("cap_b", .34, H+.08, .24, rt-.19, .44, SS3, 17, 10, .3),
              radial("lip_a", .42, H-.42, .16, rt-.4, .24, SS2, 14, 4, .3)]
    # roof floor of clay
    roof = [post("floor", 0, H-.55, H-.34, 0, rt-.33, AD),
            ball("patch", [-.6, H-.36, .4], [1.4, .07, 1.1], "#d2ac7f", blend=.03),
            grp("hatch", [bx("curb", -.45, .45, H-.4, H-.2, -.45, .45, AD_L, .06), bx("hole", -.27, .27, H-.7, H+.2, -.27, .27, AD_HOLE, .02, mode="sub")])]
    wood = []
    def opening(n, a, y0, w, h, door=False):
        r = rf(y0+h/2)
        stone.append(turn(n+"c", a, [bx("h", -w/2, w/2, y0, y0+h, r-(1.0 if door else .55), r+.5, "#3a2a1e", mode="sub")], mode="sub"))
        rl = rf(y0+h+.08)
        wood.append(turn(n+"l", a, [bx("lintel", -w/2-.2, w/2+.2, y0+h-.01, y0+h+.15, rl-.42, rl+.07, LOG, .05)]))
        rb = rf(y0)
        stone.append(turn(n+"s", a, [bx("sill", -w/2-.12, w/2+.12, y0-.12, y0+.02, rb-.35, rb+.09, SS3, .03),
                                     bx("jl", w/2-.02, w/2+.17, y0, y0+h*.5, r-.3, r+.035, SS1, .05, mirror="x"),
                                     bx("ju", w/2-.02, w/2+.13, y0+h*.52, y0+h, r-.3, r+.025, SS2, .05, mirror="x")]))
    opening("door", 30, .12, .9, 1.75, True)
    r0 = rf(0)
    stone.append(turn("doorstep", 30, [bx("slab", -.68, .68, 0, .12, r0-1.1, r0+.45, SS3, .03)]))
    for i, (a, y) in enumerate(((-38, 1.5), (-12, 3.45), (48, 3.45), (-70, 3.45), (135, 3.6), (215, 3.6), (178, 1.8), (100, 1.6))):
        opening(f"w{i}", a, y, .42, .48)
    # roof beam ends under the parapet
    for i, a in enumerate((-92, -58, 92, 58, 160, 200)):
        r = rf(H-.62)
        wood.append(turn(f"viga{i}", a, [cyl("log", R([0, H-.64, r+.05]), .085, .7, LOG, axis="z", round=.02), cyl("end", R([0, H-.64, r+.41]), .05, .04, LOG_L, axis="z")]))
    tg = tags("tower", ["round tower", "stone tower", "pueblo tower", "watchtower", "lookout tower"], "ground",
              {"Stone": M("sandstone", hollow=True, condition=["weathered"]), "Adobe": M("adobe"), "Wood": M("log")}, setting=["town", "ruins"])
    return ("Mass: a tapering round tower 6 m high and 5 m across of coursed dry-laid sandstone with a parapet of coping blocks, a clay roof floor with a hatch, a low open doorway with a timber lintel and stone sill, "
            "small square windows on two levels all round and log beam ends under the parapet.",
            tg, [L("Stone", stone, .93), L("Adobe", roof, .97), L("Wood", wood, .85)])


def crod(n, a, b, r, c, **k): return {"name": n, "brush": "cylinder", "from": R(a), "to": R(b), "radius": r, "color": c, "blend": 0, "round": k.pop("round", .05), **k}
def spl(n, pts, c, rr, **k): return {"name": n, "points": [R([*q, rr]) for q in pts], "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": 0, **k}

SOIL, SOIL_D = "#8a6a45", "#6d5134"
GRN, GRN_D, GRN_L = "#758a43", "#62773a", "#8da052"

@design("native_american/architecture/buildings/house_earth_lodge")
def house_earth_lodge():
    rn = random.Random(4)
    N, RV = 12, 3.05; A = RV*math.cos(math.pi/N); half = RV*math.sin(math.pi/N)
    Y0, TOP = 1.45, 3.15
    dr = lambda y: 2.93*math.sqrt(max(0, 1-((y-Y0)/(TOP-Y0+.02))**2))
    dome = [lathe("earth", [0, 0, 0], [[2.82, 0], [2.86, Y0]]+[[r4(dr(Y0+(TOP-Y0)*t)), r4(Y0+(TOP-Y0)*t)] for t in (.2, .4, .6, .75, .87, .95, 1.0)], "#80703f")]
    SOD, BARE = "#758a43", "#8a6a45"
    sy = lambda r: Y0+(TOP-Y0+.02)*math.sqrt(max(0, 1-(r/2.93)**2))          # height of the dome at radius r
    dome[0] = lathe("earth", [0, 0, 0], [[2.82, 0], [2.86, Y0]]+[[r4(dr(Y0+(TOP-Y0)*t)), r4(Y0+(TOP-Y0)*t)] for t in (.15, .3, .45, .6, .72, .83, .91, .97, 1.0)], SOD)
    for i, (ang, r, w) in enumerate(((20, 1.9, 1.7), (85, 2.2, 1.4), (150, 1.7, 1.8), (215, 2.1, 1.5), (285, 1.8, 1.6), (335, 2.25, 1.3))):
        q = math.radians(ang)                                                   # slight unevenness, same green
        dome.append(ball(f"rise{i}", R([r*math.sin(q), sy(r)-.225, r*math.cos(q)]), R([w*.75, .46, w*.75]), SOD, blend=.14))
    # bare earth round the smoke hole, with a ragged border
    edge = [cyl("mid", [0, 3, 0], .78, 2, BARE)]
    for i in range(11):
        q = 2*math.pi*(i+rn.uniform(-.3, .3))/11; r = rn.uniform(.62, .9)
        edge.append(cyl(f"bite{i}", R([r*math.sin(q), 3, r*math.cos(q)]), r4(rn.uniform(.17, .38)), 2, BARE, blend=.12))
    dome.append(grp("bare", [lathe("skin", [0, .016, 0], [[r4(dr(Y0+(TOP-Y0)*t)), r4(Y0+(TOP-Y0)*t)] for t in (.4, .6, .72, .83, .91, .97, 1.0)], BARE),
                             grp("outline", edge, mode="intersect")], blend=.05))
    thin = [cyl("mid", [0, 3, 0], .98, 2, "#7c7640")]
    for i in range(13):
        q = 2*math.pi*(i+rn.uniform(-.3, .3))/13; r = rn.uniform(.86, 1.12)
        thin.append(cyl(f"bite{i}", R([r*math.sin(q), 3, r*math.cos(q)]), r4(rn.uniform(.1, .28)), 2, "#7c7640", blend=.1))
    dome.insert(-1, grp("worn", [lathe("skin", [0, .008, 0], [[r4(dr(Y0+(TOP-Y0)*t)), r4(Y0+(TOP-Y0)*t)] for t in (.4, .6, .72, .83, .91, .97, 1.0)], "#7c7640"),
                                 grp("outline", thin, mode="intersect")], blend=.05))
    # the sod's edge: long overlapping strips along the eaves
    for i in range(1, N):
        lift = .05 if i % 2 else .0
        dome.append(turn(f"eave{i}", 360/N*i+rn.uniform(-2, 2), [box("strip", R([rn.uniform(-.08, .08), 1.60+lift, 2.88+lift*.3]), R([rn.uniform(1.8, 2.05), .16, .50]), SOD, rotate=[r4(rn.uniform(26, 34)), 0, r4(rn.uniform(-3, 3))], round=.7)]))
    dome += [bx("porch_sod", -.82, .82, 1.78, 2.00, 2.4, 3.98, SOD, .6, blend=.12),
             ball("porch_rise", [.1, 1.94, 3.2], [1.3, .24, 1.3], SOD, blend=.15),
             bx("floor_cut", -5, 5, -2, 0, -5, 5, SOIL, mode="sub"),
             lathe("inside", [0, 0, 0], [[2.45, -.1], [2.45, 1.2], [1.7, 1.9], [.3, 2.4]], "#2e2118", mode="sub"),
             bx("door_hole", -.62, .62, -.1, 1.62, 1.6, 4.4, "#3a2a1c", .06, mode="sub"),
             post("smoke_hole", 0, 2.2, 3.8, 0, .27, "#241a12", mode="sub")]
    # thick tufts, each leaning its own way
    grass = []
    spots = [(r, (i+rn.uniform(-.3, .3))*360/m) for r, m in ((2.6, 11), (2.05, 8), (1.4, 5)) for i in range(m)]
    for j, (r, ang) in enumerate(spots):
        q = math.radians(ang); r += rn.uniform(-.14, .14); x, z = r*math.sin(q), r*math.cos(q)
        if abs(x) < .9 and z > 2.2: continue
        lx, lz = rn.uniform(-24, 24), rn.uniform(-24, 24)
        for k, (dx, dz, tx, tz) in enumerate(((0, 0, 0, 0), (.13, .04, 4, -26), (-.1, .09, 24, 15), (-.01, -.13, -26, 4))):
            h = rn.uniform(.38, .52) if k == 0 else rn.uniform(.28, .42)
            base = sy(math.hypot(x+dx, z+dz))-.09
            grass.append(box(f"blade{j}_{k}", R([x+dx, base+h/2, z+dz]), R([.16, h, .13]), "#90a152", cone=.86, rotate=R([lx+tx, 0, lz+tz])))
    wood = []
    for i in range(N):
        a = 360/N*(i+.5); ar = math.radians(a)
        wood += [post(f"post{i}", RV*math.sin(ar), -.0, 1.78 if i % 2 else 1.70, RV*math.cos(ar), .12, LOG_D, round=.12),
                 post(f"postcap{i}", RV*math.sin(ar), 1.66, (1.805 if i % 2 else 1.725), RV*math.cos(ar), .075, LOG_L)]
    for i in range(N):
        if i == 0: continue
        logs = [cyl("log", [0, .57, A], .115, r4(2*half+.06), LOG, axis="x", repeat=lin(1, 3, 1, 0, .46, 0), round=.06),
                cyl("log2", [.02, .80, A-.012], .112, r4(2*half+.02), "#8d6440", axis="x", repeat=lin(1, 3, 1, 0, .46, 0), round=.06),
                cyl("plate", [0, 1.50, A+.01], .095, r4(2*half+.1), LOG_D, axis="x", round=.1)]
        wood.append(turn(f"side{i}", 360/N*i, logs))
    # the entrance passage
    for x in (-.74, .74):
        wood += [post(f"door_post{x}", x, 0, 1.80, 3.98, .12, LOG, round=.1), post(f"door_cap{x}", x, 1.7, 1.83, 3.98, .075, LOG_L),
                 post(f"mid_post{x}", x, 0, 1.70, 3.42, .10, LOG_D, round=.1)]
        wood += [cyl(f"pass_log{x}_{i}", R([x, .12+.23*i, 3.45]), r4(.108-.004*(i % 2)), 1.05, LOG if i % 2 else "#8d6440", axis="z", round=.06) for i in range(7)]
    wood += [cyl("lintel", [0, 1.73, 3.98], .13, 1.95, LOG, axis="x", round=.08), cyl("lintel_core", [0, 1.73, 3.98], .07, 1.98, LOG_L, axis="x"),
             cyl("lintel_in", [0, 1.69, 3.42], .11, 1.7, LOG_D, axis="x", round=.08),
             *[cyl(f"roof_pole{i}", R([x, 1.83, 3.35]), .075, r4(1.55+.05*(i % 2)), LOG_D if i % 2 else LOG, axis="z", round=.1) for i, x in enumerate((-.66, -.44, -.22, 0, .22, .44, .66))],
             grp("smoke_collar", [post("o", 0, 2.98, 3.36, 0, .42, LOG, round=.08), post("i", 0, 2.5, 3.8, 0, .27, "#241a12", mode="sub")])]
    tg = tags("house", ["earth lodge", "sod lodge", "earth house", "plains lodge", "log lodge"], "ground",
              {"Turf": M("turf", hollow=True), "Grass": M("grass"), "Wood": M("log")}, setting=["home", "village", "camp"],
              sockets=SMOKE((0, 3.36, 0), .5))
    return ("Mass: an earth lodge 6.3 m across: a twelve-sided wall of horizontal logs between upright posts, a broad smooth sod dome with bare earth round the smoke hole, long sod strips at the eaves and leaning grass tufts, "
            "a projecting entrance passage of posts and logs roofed with sod, and a wooden-collared smoke hole at the top. Smoke socket on the hole.",
            tg, [L("Turf", dome, .97), L("Grass", grass, .95), L("Wood", wood, .86)])

ST_, ST_D, ST_L = "#c2a066", "#9b7d48", "#d6b97e"

@design("native_american/architecture/buildings/house_grass")
def house_grass():
    rn = random.Random(6)
    RB, H = 2.5, 3.6
    rf = lambda y: RB*max(0.0, 1-(y/H)**2.3)**(1/2.0)
    ys = [0, .52, 1.04, 1.54, 2.02, 2.46, 2.86, 3.18, 3.40]
    prof = []
    for i, (a, b) in enumerate(zip(ys, ys[1:])):
        prof += [[r4(rf(a)+.10), r4(a+(.001 if i else 0))], [r4(rf(b)+.015), r4(b-.012)]]
    prof += [[r4(rf(3.45)), 3.47], [.45, 3.55]]
    th = [lathe("thatch", [0, 0, 0], prof, ST_)]
    for i, (a, b) in enumerate(zip(ys, ys[1:])):           # stalks: grooves and pale straws course by course
        rm = (rf(a)+rf(b))/2+.06; dy = b-a; tilt = math.degrees(math.atan2(rf(a)-rf(b)+.085, dy)); ln = math.hypot(dy, rf(a)-rf(b))
        m = max(14, round(2*math.pi*rm/.23)); ym = (a+b)/2
        th.append(turn(f"groove{i}", rn.uniform(0, 20), [grp("ring", [box("g", [0, 0, 0], R([.035, ln*.98, .10]), ST_D, rotate=R([-tilt, 0, 0]))], at=[0, r4(ym), 0], repeat=rad(m, r4(rm+.02)))], mode="sub"))
        th.append(turn(f"straw{i}", 180/m+rn.uniform(0, 8), [grp("ring", [box("s", [0, 0, 0], R([.05, ln*1.02, .05]), ST_L, rotate=R([-tilt, 0, 0]), round=.3)], at=[0, r4(ym-.04), 0], repeat=rad(m//2, r4(rm-.008)))]))
    th.append(turn("crown_grooves", 4, [grp("ring", [box("g", [0, 0, 0], R([.03, .62, .09]), ST_D, rotate=[-70, 0, 0])], at=[0, 3.44, 0], repeat=rad(26, .72))], mode="sub"))
    # ragged foot
    for k, (m, h, c) in enumerate(((47, .34, ST_), (31, .26, ST_D), (23, .42, ST_L))):
        th.append(turn(f"fringe{k}", 7*k, [box("blade", [0, r4(h/2), 0], R([.11, h, .07]), c, repeat=rad(m, r4(RB+.10+.012*k)))]))
    th += [lathe("inside", [0, 0, 0], [[rf(0)-.22, -.1]]+[[r4(rf(y)-.22), y] for y in (1.0, 2.0, 2.7)]+[[.5, 3.15]], "#4a3820", mode="sub"),
           post("smoke_hole", 0, 2.8, 4.2, 0, .30, "#2e2213", mode="sub")]
    A = 24; hw, sp = .55, 1.35
    th.append(turn("door", A, [parch("h", 0, -.2, sp, hw, .12, 1.4, 3.3, "#4a3820", mode="sub")], mode="sub"))
    bind = []
    for i, y in enumerate(ys[1:-1]):
        r = rf(y)+.11
        bind.append({"name": f"band{i}", "preset": "torus", "at": [0, r4(y-.10), 0], "major": r4(r-.0 if i else r), "minor": .042, "axis": "y", "color": "#a98c55" if i % 2 else "#cdb178", "blend": 0})
    bind.append({"name": "crown", "preset": "torus", "at": [0, 3.50, 0], "major": .34, "minor": .07, "axis": "y", "color": ST_D, "blend": 0})
    for i, a in enumerate((A+75, A+140, A+215, A+285)):
        s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
        bind.append(spl(f"rib{i}", [(s*(rf(y)+.12), y, c*(rf(y)+.12)) for y in (.04, .6, 1.2, 1.8, 2.4, 2.9, 3.3)]+[(s*.36, 3.50, c*.36)], "#b89a60", .035))
    bind.append(turn("door_cut", A, [parch("h", 0, -.2, sp, hw, .12, 1.4, 3.3, "#4a3820", mode="sub")], mode="sub"))
    # the bent bundle that frames the doorway
    pts = []
    zf = lambda x, y: math.sqrt(max(.01, (rf(y)+.08)**2-x*x))
    top = sp+rise(hw, .12)
    for x, y in ((-hw-.06, .03), (-hw-.06, .7), (-hw-.05, sp), (-hw*.66, sp+(top-sp)*.72), (0, top+.07), (hw*.66, sp+(top-sp)*.72), (hw+.05, sp), (hw+.06, .7), (hw+.06, .03)):
        pts.append((x, y, zf(x, y)))
    bind.append(turn("door_frame", A, [spl("arch", pts, "#d6b97e", .085), spl("arch2", [(x*1.19, y*1.06 if y > 1 else y, z-.02) for x, y, z in pts], "#a98c55", .055)]))
    tg = tags("house", ["grass house", "grass lodge", "beehive house", "thatched hut", "reed house"], "ground",
              {"Thatch": M("thatch", hollow=True), "Reed": M("reed")}, setting=["home", "village", "camp"], sockets=SMOKE((0, 3.55, 0), .55))
    return ("Mass: a tall beehive of bundled grass 5.2 m across and 3.6 m high, laid in eight overlapping courses of stalks over an empty inside, with a ragged foot, "
            "bound by rings and four upright saplings, an arched doorway framed by a bent bundle and a smoke hole at the crown. Smoke socket on the hole.",
            tg, [L("Thatch", th, .97), L("Reed", bind, .93)])

@design("native_american/architecture/buildings/courtyard_adobe")
def courtyard_adobe():
    rn = random.Random(2)
    def wavy(n, a, b, y, r, c, k, amp=.045):
        """Rounded wall top from a to b (x, z) with a slightly wavy line."""
        pts = [(a[0]+(b[0]-a[0])*i/k, y+(rn.uniform(-amp, amp) if 0 < i < k else -.01), a[1]+(b[1]-a[1])*i/k) for i in range(k+1)]
        return spl(n, pts, c, r, blend=.04)
    ad = [bx("floor", -3.0, 3.0, 0, .10, -2.5, 2.35, "#b4895f", .2),
          # back wall, side walls, front walls: body, wavy rounded top, thicker foot
          bx("back", -3.02, 3.02, .02, 2.72, -2.53, -2.02, AD, .12),
          wavy("back_top", (-2.77, -2.275), (2.77, -2.275), 2.70, .245, AD, 7),
          bx("left", -2.99, -2.53, .02, 1.38, -2.2, 2.40, AD, .2, blend=.04), bx("right", 2.53, 2.99, .02, 1.38, -2.2, 2.40, AD, .2, blend=.04),
          wavy("left_top", (-2.76, -2.15), (-2.76, 2.16), 1.37, .22, AD, 6), wavy("right_top", (2.76, -2.15), (2.76, 2.16), 1.37, .22, AD, 6),
          bx("front_l", -2.97, -.9, .02, 1.36, 1.94, 2.40, AD, .2, blend=.04), bx("front_r", .9, 2.97, .02, 1.36, 1.94, 2.40, AD, .2, blend=.04),
          wavy("front_l_top", (-2.76, 2.17), (-1.0, 2.17), 1.35, .22, AD, 3), wavy("front_r_top", (1.0, 2.17), (2.76, 2.17), 1.35, .22, AD, 3),
          # the gateway is one block with the opening cut in it: no seams
          grp("gate", [bx("block", -1.14, 1.14, .02, 2.46, 1.84, 2.52, AD_L, .12),
                       wavy("gate_top", (-.84, 2.18), (.84, 2.18), 2.30, .30, AD_L, 4, .03),
                       bx("opening", -.62, .62, .09, 2.12, 1.0, 3.2, AD, .04, mode="sub")]),
          bx("foot_b", -3.05, 3.05, 0, .50, -2.59, -2.00, AD_D, .3, blend=.13),
          bx("foot_l", -3.03, -2.50, 0, .42, -2.25, 2.43, AD_D, .3, blend=.11), bx("foot_r", 2.50, 3.03, 0, .42, -2.25, 2.43, AD_D, .3, blend=.11),
          bx("foot_fl", -3.0, -.9, 0, .40, 1.91, 2.44, AD_D, .3, blend=.11), bx("foot_fr", .9, 3.0, 0, .40, 1.91, 2.44, AD_D, .3, blend=.11),
          bx("foot_cut", -.62, .62, .10, .8, 1.0, 3.2, AD_D, .04, mode="sub")]
    # a small window through each side wall
    for x in (-2.76, 2.76):
        ad.append(bx(f"window{x}", x-.45, x+.45, .78, 1.16, -.45, .05, AD_HOLE, .12, mode="sub"))
    # adobe benches inside
    for n, x0, x1, z0, z1 in (("bench_back", -.05, 2.6, -2.05, -1.52), ("bench_l", -2.6, -2.02, -1.8, 1.2), ("bench_r", 2.02, 2.6, -1.65, 1.2), ("bench_bl", -2.6, -1.75, -2.05, -1.55)):
        ad += [bx(n, x0, x1, .05, .46, z0, z1, AD, .22, blend=.02), bx(n+"_top", x0-.03, x1+.03, .42, .53, z0-.02, z1+.03, AD_L, .4)]
    ad += [bx("door_hole", -1.42, -.48, .10, 1.95, -2.38, -1.9, AD_HOLE, .05, mode="sub"),
           grp("niche", [bx("b", .85, 1.4, 1.05, 1.5, -2.25, -1.6, AD_HOLE, .15), cyl("h", [1.125, 1.5, -1.92], .275, .65, AD_HOLE, axis="z")], mode="sub")]
    wood = [bx("door_lintel", -1.62, -.28, 1.94, 2.10, -2.2, -1.92, LOG, .25), bx("door_jamb_l", -1.50, -1.40, .08, 1.96, -2.14, -1.96, LOG_D, .2),
            bx("door_jamb_r", -.50, -.40, .08, 1.96, -2.14, -1.96, LOG_D, .2), bx("door_sill", -1.48, -.42, .06, .17, -2.2, -1.92, LOG_D, .2),
            bx("gate_lintel", -1.02, 1.02, 2.0, 2.18, 1.90, 2.57, LOG, .2), bx("gate_jamb_l", -.66, -.50, .05, 2.02, 2.04, 2.28, LOG_D, .25),
            bx("gate_jamb_r", .50, .66, .05, 2.02, 2.04, 2.28, LOG_D, .25)]
    for i, x in enumerate((-2.25, -1.55, -.6, .25, 1.15, 2.1)):
        y = 2.42+rn.uniform(-.02, .02); z1 = -1.55+rn.uniform(-.05, .05)
        wood += [crod(f"viga{i}", (x, y, -2.35), (x, y, z1), .095, LOG), crod(f"viga_end{i}", (x, y, z1-.02), (x, y, z1+.012), .062, LOG_L, round=0)]
    for i, x in enumerate((-2.25, -1.55, -.6, .25, 1.15, 2.1)):   # the same beams come out at the back
        y = 2.30+rn.uniform(-.02, .02); z1 = -2.86+rn.uniform(-.04, .04)
        wood += [crod(f"beam_back{i}", (x, y, -2.4), (x, y, z1), .095, LOG), crod(f"beam_back_end{i}", (x, y, z1+.02), (x, y, z1-.012), .062, LOG_L, round=0)]
    for x in (-2.76, 2.76):
        wood += [bx(f"w_lintel{x}", x-.29, x+.29, 1.14, 1.25, -.55, .15, LOG, .2), bx(f"w_sill{x}", x-.28, x+.28, .72, .80, -.50, .10, LOG_D, .2),
                 cyl(f"w_bar{x}", [x, .97, -.20], .03, .40, LOG_D)]
    door = [bx("leaf", -1.42, -.48, .13, 1.96, -2.19, -2.11, "#8a6540", .08), bx("board", -1.11, -1.096, .15, 1.95, -2.12, -2.05, LOG_D),
            bx("board2", -.80, -.786, .15, 1.95, -2.12, -2.05, LOG_D),
            bx("rail", -1.40, -.50, .45, .57, -2.12, -2.075, LOG, .2), bx("rail2", -1.40, -.50, 1.48, 1.60, -2.12, -2.075, LOG, .2),
            crod("handle", (-.62, .92, -2.07), (-.62, 1.16, -2.07), .028, LOG_D)]
    tg = tags("courtyard", ["adobe forecourt", "pueblo courtyard", "adobe yard", "walled courtyard", "adobe gateway"], "ground",
              {"Adobe": M("adobe", condition=["weathered"]), "Wood": M("log"), "Wood_door": M("lumber")}, setting=["home", "town"],
              parts={"door": {"layers": ["Wood_door"], "joint": "hinge", "pivot": [-1.42, .13, -2.15], "axis": [0, 1, 0]}})
    return ("Mass: a walled adobe forecourt 6 m by 5 m: a tall back wall with a plank door, a row of viga ends inside and out and an arched niche, low side and front walls with a small barred window in each side, wavy rounded tops and a thicker foot, "
            "a taller gateway with timber lintel and jambs, adobe benches round the inside and an earth floor.",
            tg, [L("Adobe", ad, .97), L("Wood", wood, .85), L("Wood_door", door, .8)])


def main(args):
    store = ROOT / "_scratch/sh38/nums.json"
    nums = json.loads(store.read_text()) if store.exists() else {}
    for t in args:
        d = ROOT / TYPES[t]; (d / "candidates").mkdir(exist_ok=True)
        if t not in nums:
            have = [int(p.stem[1:]) for p in (d / "candidates").glob("c*.json") if p.stem[1:].isdigit()]
            nums[t] = f"c{max(have, default=0)+1:02d}"
            store.write_text(json.dumps(nums))
        about, tg, layers = FUN[t]()
        (d / "candidates" / f"{nums[t]}.json").write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, indent=1), encoding="utf-8")
        print(t, nums[t], sum(count(s) for l in layers for s in l["shapes"]), "shapes")


if __name__ == "__main__":
    main(sys.argv[1:])
