"""Everyday birds from one body: chicken, rooster, chick, duck, goose, turkey, songbird, canary, parrot, owl, penguin, flamingo."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from animal_kit import *
from ev_04 import S, B, M, DARK, eyes, cut, ground

RED, ORANGE, BEAK = "#d22f2c", "#ee8a1d", "#e9a72c"
def scaled(res, k):
    """Designed large, then shrunk as one group: Geode thickens any spline thinner than about a centimetre."""
    about, tg, layers = res
    return about, tg, [{**l, "shapes": [grp(l["name"]+"_scale", l["shapes"], size=round(k, 5))]} for l in layers]

def bird(is_, aka, about, dim, c, barrel, head, neck=None, beak=None, legs=None, wing=None, tail=(), more=(), eye=(58, 8, .17), horn=(), skin=(), extra=(), meat="meat", setting=("farm",), extra_eyes=()):
    """barrel: (y, z, r) breast to rump. head: (y, z, r). neck: (y, z, r) from the breast up to the head. beak: (kind cone|flat|hook|open, length, radius, colour).
    legs: dict(x, z, r, c, web, top, skin). wing: (x, y, z, thick, height, length, tip down degrees, colour). Designed in any unit; `dim` is the largest dimension in metres."""
    core = [S("barrel", [(0, y, z, r) for y, z, r in barrel], c, 0)]
    hy, hz, hr = head
    coat = core+[B("head", (0, hy, hz), 2*hr, c, hr*.4)]
    if neck: coat.append(S("neck", [(0, y, z, r) for y, z, r in neck], c, hr*.5))
    hornl, skinl = list(horn), list(skin)
    if beak:
        kind, l, r, bc = beak; z = hz+hr*.78
        if kind == "cone": hornl.append(S("beak", [(0, hy-hr*.10, z, r), (0, hy-hr*.18, hz+hr+l*.5, r*.6), (0, hy-hr*.26, hz+hr+l, r*.22)], bc, 0))
        if kind == "open": hornl += [S("upper", [(0, hy, z, r), (0, hy+l*.25, hz+hr+l, r*.22)], bc, 0), S("lower", [(0, hy-hr*.3, z, r*.75), (0, hy-hr*.3-l*.4, hz+hr+l*.7, r*.2)], bc, 0)]
        if kind == "hook": hornl += [S("upper", [(0, hy+hr*.05, z, r), (0, hy+hr*.05, hz+hr+l*.55, r*.75), (0, hy-l*.45, hz+hr+l*.8, r*.45), (0, hy-l*.85, hz+hr+l*.6, r*.15)], bc, 0),
                                     S("lower", [(0, hy-hr*.42, z-.01, r*.7), (0, hy-hr*.58, hz+hr+l*.3, r*.25)], "#3a3230", 0)]
        if kind == "flat": hornl += [B("bill", (0, hy-hr*.28, hz+hr+l*.35), (r*2.3, r*.85, l*1.5), bc, 0), B("bill_tip", (0, hy-hr*.30, hz+hr+l*.9), (r*2.0, r*.6, r*1.6), bc, r*.4),
                                     S("bill_root", [(0, hy-hr*.18, z-hr*.1, r*.85), (0, hy-hr*.28, hz+hr+l*.2, r*.55)], bc, r*.5),
                                     B("nare", (r*.4, hy-hr*.28+r*.40, hz+hr+l*.4), (r*.25, r*.25, r*.6), "#7a4410", 0, mode="sub", **M)]
    if wing:
        x, y, z, th, h, ln, tip, wc = wing
        a = math.radians(tip)
        coat += [grp("wing", [B("plate", (0, 0, 0), (th, h, ln), wc, 0), S("tip", [(0, -h*.05, -ln*.20, th*.55), (0, -h*.10, -ln*.64, th*.22)], wc, th*.6)], at=R((x, y, z)), rotate=[tip, 0, 0], **M)]
        coat += [B("shoulder", (x*.72, y+h*.1, z+ln*.12), (th*1.6, h*.6, ln*.45), wc, th, **M)]
    if legs:
        x, z, r, lc, top = legs["x"], legs["z"], legs["r"], legs["c"], legs["top"]; lg = []
        for sx in legs.get("sides", (1, -1)):
            X = x*sx; t = legs.get("toe", r*4.2)
            lg.append(S(f"leg{sx}", [(X, top, z-.02, r*1.15), (X, r*1.3, z+.01, r)], lc, 0))
            for i, dx in enumerate((-.62, 0, .62)): lg.append(S(f"toe{sx}{i}", [(X, r*.95, z, r*.95), (X+dx*t, r*.7, z+t*(1-abs(dx)*.3), r*.7)], lc, r*.4))
            lg.append(S(f"spur{sx}", [(X, r*.95, z, r*.9), (X, r*.7, z-t*.55, r*.65)], lc, r*.4))
            if legs.get("web"): lg.append(B(f"web{sx}", (X, r*.65, z+t*.42), (t*1.35, r*1.0, t*1.15), lc, r*.4))
        (skinl if legs.get("skin") else hornl).extend(lg)
    tail = list(tail); more = list(more)
    coat += tail
    E = eyes(coat, (0, hy, hz), eye[0], eye[1], hr*eye[2], .35) if eye else []
    E += list(extra_eyes)
    everything = coat+more+hornl+skinl+E+[s for _, _, ss, _ in extra for s in ss]
    lo, hi = bounds(everything); k = float(dim/max(np.array(hi)-np.array(lo)))
    return scaled(ground(animal(is_, aka, about, meat, core, coat+more, dict(coat=[], eyes=E, horn=[], bone=[]), hornl, skinl, list(extra), coat_material="feather", coat_name="Feather", thick=.035, setting=setting)), k)

def feathers(n, pts, c, b=.015): return S(n, pts, c, b)
def comb(y, z, s, wattle=True):
    out = [B(f"comb{i}", (0, y+dy*s, z+dz*s), (.055*s, d*s, d*s*.85), RED, .012*s) for i, (dy, dz, d) in enumerate(((0, .075, .10), (.035, 0, .125), (.005, -.075, .10)))]
    if wattle: out.append(B("wattle", (.022*s, y-.215*s, z+.115*s), (.045*s, .11*s, .055*s), RED, .008, **M))
    return out

def hen(is_, aka, about, dim, c, wc, neck, head, tail, **k):
    return bird(is_, aka, about, dim, c, [(.47, .17, .185), (.45, 0, .235), (.52, -.17, .17), (.60, -.27, .08)], head, neck,
                legs=dict(x=.10, z=.02, r=.030, c=BEAK, top=.33), wing=(.205, .49, -.04, .085, .24, .40, 14, wc), tail=tail, meat="poultry", **k)
def chicken():
    W, W2 = "#f4f1e8", "#e4dfd2"; hy, hz = .84, .23
    tail = [feathers(f"tail{i}", [(x, .55, -.18, .07), (x*1.3, y, z, .055), (x*1.5, y+.07, z-.025, .008)], W) for i, (x, y, z) in enumerate(((0, .77, -.38), (.055, .72, -.39), (-.055, .72, -.39)))]
    return hen("chicken", ["hen"], "Standing white hen: plump body, folded wings, upright tail feathers, small red comb and wattles, yellow beak and feet.",
               .45, W, W2, [(.52, .14, .15), (.68, .21, .105), (hy, hz, .10)], (hy, hz, .12), tail, beak=("cone", .085, .042, BEAK), skin=comb(hy+.125, hz, .9))
def rooster():
    br, gold, g, g2 = "#9a3d1c", "#e59a2c", "#1d5a45", "#14403c"; hy, hz = .98, .21
    tail = [feathers(f"sickle{i}", [(x, .55, -.20, .065), (x*1.6, .88+h, -.36, .050), (x*2.2, .92+h, -.55-l, .042), (x*2.6, .66+h*1.4, -.66-l, .016)], g if i % 2 else g2)
            for i, (x, h, l) in enumerate(((0, .10, .02), (.04, .02, .07), (-.04, .02, .07), (.075, -.10, 0), (-.075, -.10, 0)))]
    hackle = [feathers("hackle", [(0, hy-.04, hz-.01, .098), (0, .76, .17, .125), (0, .57, .11, .165)], gold, .02)]
    return hen("rooster", ["cockerel", "cock-a-doodle"], "Crowing rooster: head thrown up with open beak, big red comb and wattles, golden neck feathers, red-brown body, tall arching dark green tail.",
               .66, br, "#5e2412", [(.52, .14, .15), (.74, .20, .10), (hy, hz, .09)], (hy, hz, .11), tail+hackle, beak=("open", .10, .040, BEAK), skin=comb(hy+.12, hz, 1.25), eye=(60, 14, .17))
def chick():
    Y, Y2 = "#ffd83c", "#f2c224"
    return bird("chick", ["baby chicken", "chickie"], "Round fluffy yellow chick: ball body and big head, stubby wings, tiny tail, orange beak and feet.",
                .10, Y, [(.36, .06, .22), (.34, -.04, .235), (.40, -.19, .13)], (.64, .09, .20), beak=("cone", .06, .045, ORANGE),
                legs=dict(x=.10, z=.02, r=.024, c=ORANGE, top=.18, toe=.11), wing=(.215, .36, -.05, .07, .17, .24, 8, Y2), tail=[feathers("tail", [(0, .42, -.20, .07), (0, .47, -.30, .02)], Y)],
                more=[feathers("tuft", [(0, .82, .09, .022), (.015, .875, .065, .009)], Y, .01)], eye=(38, 6, .18), meat="poultry")
def duck():
    W, W2 = "#f5f2e9", "#e2ddd0"
    return bird("duck", ["duckling", "drake"], "Standing white farm duck: boat-shaped body with a turned-up tail, curved neck, round head, broad flat orange bill, webbed orange feet.",
                .45, W, [(.37, .18, .18), (.35, -.02, .22), (.39, -.22, .17), (.50, -.36, .055)], (.74, .24, .125), [(.42, .17, .14), (.56, .25, .085), (.73, .23, .09)],
                beak=("flat", .13, .060, ORANGE), legs=dict(x=.11, z=.0, r=.036, c=ORANGE, top=.25, web=True, toe=.15), wing=(.185, .41, -.06, .085, .20, .42, 6, W2),
                tail=[feathers("curl", [(0, .47, -.32, .045), (0, .57, -.36, .025), (0, .59, -.31, .012)], W)], eye=(56, 16, .16), meat="poultry")
def goose():
    W, G, G2 = "#f3f0e6", "#b9b4aa", "#938e86"
    return bird("goose", ["gander", "gosling"], "Standing farm goose: long upright neck, big body with grey wings, orange bill and webbed feet.",
                .80, W, [(.47, .20, .19), (.45, -.02, .235), (.49, -.24, .17), (.58, -.40, .055)], (1.20, .33, .105), [(.52, .18, .15), (.72, .31, .085), (.95, .28, .068), (1.19, .32, .075)],
                beak=("flat", .12, .048, ORANGE), legs=dict(x=.12, z=.0, r=.040, c=ORANGE, top=.33, web=True, toe=.17), wing=(.195, .52, -.07, .095, .23, .48, 9, G),
                tail=[feathers("rear", [(0, .52, -.36, .075), (0, .64, -.50, .02)], W)], more=[B("flank", (.20, .45, -.20), (.09, .14, .26), G2, .02, **M)], eye=(58, 18, .17), meat="poultry")
def turkey():
    br, br2, bz, cr, sk = "#5b3620", "#3f2415", "#9a5a26", "#ead9b0", "#c9787a"
    fan = []
    for i, a in enumerate(range(-96, 97, 24)):
        t = math.radians(a); at = lambda d, dz: (round(d*math.sin(t), 4), round(.52+d*math.cos(t), 4), -.30+dz)
        z = .012*(i % 2)
        fan += [B(f"fan{i}", at(.28, z), (.175, .52, .07), bz if i % 2 else br, .0, rotate=[0, 0, -a]), B(f"band{i}", at(.50, z+.004), (.15, .12, .07), br2, .008, rotate=[0, 0, -a]), B(f"tip{i}", at(.555, z+.006), (.12, .07, .065), cr, .006, rotate=[0, 0, -a])]
    hy, hz = .90, .34
    skin = [B("skull", (0, hy, hz), .15, sk, .02), S("neck_skin", [(0, hy-.02, hz-.01, .060), (0, .76, .29, .050), (0, .64, .24, .060)], sk, .02), B("caruncle", (0, .66, .34), (.11, .14, .09), RED, .02),
            S("snood", [(0, hy+.07, hz+.04, .022), (.022, hy+.03, hz+.12, .024), (.03, hy-.09, hz+.13, .022)], RED, .008), S("wattle", [(0, hy-.06, hz+.06, .030), (0, .70, .38, .036)], RED, .015)]
    return bird("turkey", ["gobbler", "guajolote"], "Standing turkey: round dark body, big fanned banded tail, bare pink head with red wattle and snood.",
                .90, br, [(.50, .17, .23), (.50, -.02, .27), (.54, -.20, .19), (.58, -.29, .10)], (hy, hz, .068), [(.55, .15, .17), (.65, .24, .09)],
                beak=("cone", .085, .038, "#d9b36a"), legs=dict(x=.12, z=.03, r=.038, c="#c58a76", top=.35), wing=(.235, .52, -.03, .10, .29, .40, 16, br2), tail=fan, skin=skin, eye=None,
                extra_eyes=eyes([ball("h", [0, hy, hz], [.15]*3, sk)], (0, hy, hz), 55, 12, .022, .3), meat="poultry")
def small(is_, aka, about, dim, c, wc, beakc, tailc, legc="#8a5f45", fork=.0, more=(), **k):
    # one flat closed tail: three blades that overlap, the outer two longer, so the end is slightly notched
    blades = [B("mid", (0, 0, -.175), (.085, .042, .36), tailc, .015), B("side", (.052+fork, 0, -.20), (.085, .040, .42+fork*2), tailc, .015, **M)]
    tail = [grp("tail", blades, at=[0, .49, -.15], rotate=[11, 0, 0], blend=.02)]
    return bird(is_, aka, about, dim, c, [(.45, .09, .185), (.43, -.04, .20), (.47, -.19, .11)], (.68, .13, .155), beak=("cone", .075, .045, beakc),
                legs=dict(x=.09, z=.02, r=.019, c=legc, top=.30, toe=.10), wing=(.175, .47, -.08, .070, .18, .36, -4, wc), tail=tail, more=more, eye=(55, 8, .17), setting=("garden",), **k)
def songbird():
    br, br2, red = "#8a623f", "#5e4129", "#e4602a"
    core = [S("barrel", [(0, y, z, r) for y, z, r in ((.45, .09, .185), (.43, -.04, .20), (.47, -.19, .11))], br, 0), ball("head", [0, .68, .13], [.31]*3, br, blend=.06)]
    breast = patches("breast", core, [patch("b", (0, .50, .28), (.38, .42, .34))], red, .006, blend=.02)
    return small("bird", ["birdie", "robin", "sparrow"], "Small standing robin: round brown body, orange-red breast and face, pointed beak, long tail.", .18, br, br2, "#4a3a2c", br2, more=[breast])
def canary():
    Y, Y2 = "#ffdf2e", "#e8b81c"
    return small("canary", ["songbird", "budgie"], "Small standing canary, all yellow with darker wings, pink beak and feet and a forked tail.", .14, Y, Y2, "#eda37e", Y2, legc="#d8917a", fork=.018,
                 more=[feathers("crest", [(0, .81, .17, .045), (0, .87, .12, .015)], Y, .01)])
def parrot():
    red, blue, yel, W = "#dc2a22", "#1f62c4", "#ffc61e", "#f2ede2"; hy, hz = .99, .10
    tail = [feathers(f"tail{i}", [(x, .60, -.08, .060), (x*1.4, .38, -.20-d, .045), (x*1.8, l, -.27-d*1.6, .018)], col) for i, (x, l, d, col) in enumerate(((0, .06, .03, red), (.045, .17, 0, blue), (-.045, .17, 0, blue)))]
    perch = [cyl("perch", [0, .41, .02], .040, .56, "#8a5c34", axis="x", round=.2), cyl("post", [0, .21, .02], .040, .40, "#7a4e2c"), cyl("foot", [0, .030, -.06], .24, .06, "#6b4426", round=.3)]
    mask = patches("face", [ball("head", [0, hy, hz], [.27]*3, red)], [patch("m", (s*.13, hy-.01, hz+.09), (.12, .16, .14)) for s in (1, -1)], W, .004, blend=.004)
    wings = [B("band", (.155, .66, -.035), (.075, .16, .20), yel, .008, rotate=[-52, 0, 0], **M), B("flight", (.145, .56, -.09), (.070, .17, .30), blue, .012, rotate=[-55, 0, 0], **M)]
    return parrot_built(tail, wings, mask, perch, hy, hz, red)
def parrot_built(tail, wings, mask, perch, hy, hz, red):
    grip = []
    for s in (1, -1):
        X = s*.075
        grip += [S(f"leg{s}", [(X, .58, .0, .040), (X, .46, .02, .034)], "#6a625c", 0), S(f"front{s}", [(X, .46, .02, .030), (X, .462, .066, .026), (X, .415, .072, .022)], "#6a625c", .01),
                 S(f"back{s}", [(X, .46, .02, .030), (X, .455, -.028, .026), (X, .405, -.026, .022)], "#6a625c", .01)]
    return bird("parrot", ["macaw", "lorikeet"], "Scarlet macaw on a perch: red body, yellow and blue wings, white face, big hooked beak, long tail.",
                .45, red, [(.76, .05, .135), (.66, .0, .155), (.56, -.05, .105)], (hy, hz, .135), [(.74, .05, .12), (.90, .09, .11)], beak=("hook", .12, .070, "#e9dcc0"),
                tail=tail+wings, more=[mask], horn=grip, eye=(48, 10, .16), extra=[("Wood", "wood", perch, .8)], setting=("home",))
def owl():
    br, br2, cr, W = "#8b5f37", "#5c3b20", "#f0dfbc", "#8a5c34"; hy, hz = .86, .03
    stump = [cyl("stump", [0, .15, 0], .235, .30, W, round=.1), cyl("top", [0, .30, 0], .20, .02, "#c79a62"), cyl("ring", [0, .31, 0], .12, .02, "#a2763f", mode="sub"), cyl("heart", [0, .305, 0], .06, .02, "#c79a62"),
             S("root", [(.16, .12, .06, .085), (.30, .03, .12, .04)], W, .04), S("root2", [(-.14, .12, -.08, .085), (-.28, .03, -.16, .04)], W, .04)]
    hb = [ball("head", [0, hy, hz], [.44, .40, .40], br)]
    face = patches("disc", hb, [patch("d", (s*.085, hy+.005, hz+.18), (.21, .23, .20)) for s in (1, -1)], cr, .006, blend=.02)
    body_ = [S("barrel", [(0, .66, .02, .19), (0, .52, 0, .20), (0, .40, -.04, .13)], br, 0)]
    belly = patches("belly", body_, [patch("b", (0, .53, .18), (.27, .34, .22))], cr, .005)
    E = [ball("eye", [.082, hy+.012, hz+.198], [.105, .105, .06], "#f0a01c", **M)]
    P = [ball("pupil", [.080, hy+.012, hz+.228], [.060, .060, .030], DARK, **M), ball("glint", [.094, hy+.030, hz+.243], [.018]*3, "#ffffff", **M)]
    tufts = [feathers("tuft", [(.12, hy+.14, hz, .055), (.17, hy+.22, hz-.01, .012)], br2, .02)]
    tufts[0]["mirror"] = "x"
    toes = [S(f"toe{s}{i}", [(s*.09+dx, .36, .09, .032), (s*.09+dx*1.3, .315, .17, .024)], "#d8a23c", .006) for s in (1, -1) for i, dx in enumerate((-.04, 0, .04))]
    return bird("owl", ["barn owl", "hoot"], "Owl upright on a tree stump: big round head with cream face discs, large amber eyes, ear tufts, small hooked beak, folded wings and claws.",
                .40, br, [(.66, .02, .19), (.52, 0, .20), (.40, -.04, .13)], (hy, hz, .20), wing=(.19, .55, -.03, .085, .36, .24, 6, br2), tail=[feathers("tail", [(0, .44, -.12, .09), (0, .30, -.25, .045)], br2)],
                more=[face, belly, *tufts], horn=toes+[S("beak", [(0, hy-.04, hz+.19, .032), (0, hy-.07, hz+.228, .020), (0, hy-.095, hz+.215, .006)], "#d8a23c", 0)], eye=None, extra_eyes=P,
                extra=[("Amber", "amber", E, .15), ("Wood", "wood", stump, .85)], setting=("forest",))
def penguin():
    K, W, Y = "#1f222b", "#f4f2ea", "#ffb31c"; hy, hz = 1.01, .02
    barrel = [(.70, .0, .15), (.45, .0, .215), (.25, -.02, .19), (.13, -.05, .11)]
    core = [S("barrel", [(0, y, z, r) for y, z, r in barrel], K, 0), S("neck", [(0, .68, .0, .145), (0, .86, .02, .11), (0, hy, hz, .11)], K, .06)]
    front_ = patches("belly", core, [patch("a", (0, .42, .17), (.33, .66, .30)), patch("b", (0, .70, .12), (.24, .28, .20))], W, .006, blend=.05)
    collar = patches("collar", core+[ball("head", [0, hy, hz], [.25]*3, K)], [patch("y", (s*.085, .90, .075), (.085, .15, .10)) for s in (1, -1)]+[patch("y2", (0, .80, .13), (.16, .09, .10))], Y, .009, blend=.02)
    flip = [S("flipper", [(.145, .72, 0, .055), (.245, .50, -.02, .050), (.285, .30, -.03, .022)], K, .02)]; flip[0]["mirror"] = "x"
    return bird("penguin", ["emperor penguin"], "Standing emperor penguin: upright black body with white belly, yellow neck patches, flippers held a little out, short pointed beak, orange feet.",
                .90, K, barrel, (hy, hz, .125), [(.68, .0, .145), (.86, .02, .11), (hy, hz, .11)], beak=("cone", .14, .042, "#3a302c"),
                legs=dict(x=.09, z=.05, r=.042, c=ORANGE, top=.20, web=True, toe=.14), tail=flip+[feathers("tail", [(0, .18, -.14, .08), (0, .07, -.27, .025)], K)], more=[front_, collar], eye=(48, 14, .17), setting=("harbour",))
def flamingo():
    P, P2, Pk = "#ff8fa6", "#ef5f86", "#e0708a"; hy, hz = 1.60, .46
    base = [cyl("base", [0, .035, 0], .30, .07, "#a8a59c", round=.3)]
    legs = [S("stand", [(.07, .90, -.03, .040), (.07, .50, -.05, .036), (.07, .10, -.02, .034)], Pk, 0), B("knee", (.07, .50, -.05), .095, Pk, .02), B("foot", (.07, .082, .03), (.15, .05, .20), Pk, .02),
            S("lifted", [(-.07, .90, -.03, .040), (-.075, .62, .20, .036), (-.072, .60, -.02, .033), (-.07, .52, -.13, .028)], Pk, .012), B("foot2", (-.07, .52, -.13), (.09, .05, .11), Pk, .02)]
    beak = [S("upper", [(0, hy, hz+.07, .050), (0, hy-.02, hz+.16, .040), (0, hy-.09, hz+.19, .030)], "#f6e3d8", .008), S("tip", [(0, hy-.085, hz+.188, .032), (0, hy-.17, hz+.165, .012)], "#1c1616", .004)]
    return bird("flamingo", ["pink bird"], "Pink flamingo standing on one leg on a stone base: S-curved neck, down-bent beak with a black tip, raised other leg.",
                1.30, P, [(.99, .12, .13), (.98, -.02, .17), (1.00, -.18, .12), (.98, -.33, .045)], (hy, hz, .085), [(1.00, .12, .085), (1.17, .34, .052), (1.35, .24, .046), (1.53, .28, .048), (hy, hz, .060)],
                wing=(.145, 1.03, -.08, .075, .19, .38, -8, P2), horn=beak, skin=legs, eye=(62, 16, .20), extra=[("Stone", "stone", base, .9)], setting=("garden",))

TYPES = {f.__name__.replace("songbird", "bird"): f for f in (chicken, rooster, chick, duck, goose, turkey, songbird, canary, parrot, owl, penguin, flamingo)}
if __name__ == "__main__": write(TYPES, sys.argv[1:])
