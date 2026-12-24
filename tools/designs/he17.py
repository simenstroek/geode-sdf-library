"""HE17 heroes: Celtic bagpipes and spinning wheel, Norse sled, stave church and longhouse, Korean garden pavilion.
Usage: python tools/designs/he17.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, random, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L, _arc
from he01 import R, spl, curl, euler
from he04 import inflate
from he12 import Field, tags, poly, clean
from he14 import braid
from kr03 import cr
sind, cosd = (lambda a: math.sin(math.radians(a))), (lambda a: math.cos(math.radians(a)))


def rod(n, a, b, r, c, **k): return {"name": n, "brush": "cylinder", "from": R(a), "to": R(b), "radius": r, "color": c, "blend": 0, "round": k.pop("round", 0), **k}
def aim(a, b):
    """Origin and turn that lay the local y axis from a to b, and the length."""
    a, b = np.array(a, float), np.array(b, float); d = b-a; l = np.linalg.norm(d); y = d/l
    x = np.cross(y, [0, 0, 1.]); x = x/np.linalg.norm(x); return R(a), euler(np.column_stack([x, y, np.cross(x, y)])), float(l)
def turned(n, a, b, prof, c, **k):
    """A turned stick from a to b: profile of (radius, fraction of the length)."""
    at, ro, l = aim(a, b); return grp(n, [lathe("turning", [0, 0, 0], [[r, round(f*l, 4)] for r, f in prof], c)], at=at, rotate=ro, **k)
def resize(x, f):
    """The same shape at f times the size, repeats too."""
    y = dict(x)
    for k in ("at", "size", "from", "to"):
        if k in y: y[k] = R([v*f for v in y[k]])
    for k in ("radius", "blend"):
        if k in y: y[k] = round(y[k]*f, 5)
    for k in ("points", "profile"):
        if k in y: y[k] = [R([v*f for v in p]) for p in y[k]]
    if y.get("repeat"): y["repeat"] = {k: [v*f for v in q] if k == "steps" else q*f if k == "radius" else q for k, q in y["repeat"].items()}
    if "children" in y: y["children"] = [resize(c, f) for c in y["children"]]
    return y
def ringx(n, zc, yc, ro, ri, w, c, x=0, **k):
    return grp(n, [cyl("o", [x, yc, zc], ro, w, c, axis="x"), cyl("i", [x, yc, zc], ri, w+1, c, axis="x", mode="sub")], **k)


# ---------------------------------------------------------------- bagpipes
def bagpipes():
    G, N, RD, CR = "#2f6244", "#1d3350", "#b8392d", "#e6d9b4"; BL, BR, BO, DK, CO = "#3a2a25", "#b8923f", "#e4d8bb", "#17110f", "#8f2430"
    bag = [ball("belly", [-.105, .505, 0], [.47, .275, .185], G), ball("front", [.085, .490, 0], [.34, .185, .140], G, blend=.06, rotate=[0, 0, -12]), spl("neck", [(.12, .490, 0, .062), (.215, .462, 0, .047), (.272, .415, 0, .038), (.287, .372, 0, .034)], G, .04)]
    F = Field(bag); pts = []
    ray = lambda o, d: pts.append((*F.hit(np.array([*o, 0.]), np.array([*d, 0.]))[0][:2], 0, .0118))
    for x in np.linspace(.285, -.06, 9): ray((x, .9), (0, -1))                     # over the top, round the back, along the underside into the neck
    for a in np.linspace(100, 260, 11): ray((-.10+.6*cosd(a), .505+.6*sind(a)), (-cosd(a), -sind(a)))
    for x in np.linspace(-.06, .245, 9): ray((x, .1), (0, 1))
    stripes = lambda n, w, h, c, d, off=0: grp(n, [grp("turned", [box("up", [off, 0, 0], [w, 2, 1], c, repeat=lin(5, 1, 1, .135)), box("across", [0, off*.6, 0], [2, h, 1], c, repeat=lin(1, 3, 1, 0, .105))], at=[-.03, .5, 0], rotate=[0, 0, -14]), grp("skin", inflate(bag, d, c), mode="intersect")])
    cloth = [*bag, stripes("dark_bands", .056, .044, N, .0022), stripes("red_lines", .013, .012, RD, .0040), stripes("pale_lines", .008, .008, CR, .0040, .058)]
    wood, brass, bone, dark = [], [], [], []
    def pipe(n, base, ang, joints, bell=True, tilt=0):
        """joints: lengths of the wooden joints above the stock; brass tuning slides between them."""
        w, m, b = [], [], []; k = dict(at=R(base), rotate=[tilt, 0, ang])
        w.append(lathe("stock", [0, 0, 0], [[.020, -.05], [.021, .02], [.025, .045], [.026, .062]], BL)); b.append(cyl("stock_ring", [0, .068, 0], .0285, .014, BO, round=.35)); m.append(cyl("ferrule", [0, .081, 0], .0225, .016, BR, round=.15))
        y = .086
        for i, l in enumerate(joints):
            last = i == len(joints)-1
            pr = [[.0150, 0], [.0160, .012], [.0205, .020], [.0205, .028], [.0160, .036], [.0155, l*.45], [.0195, l*.45+.008], [.0195, l*.45+.016], [.0160, l*.45+.024], [.0175, l-.045], [.0215, l-.035], [.0215, l-.024], [.0190, l-.016]]
            pr += [[.0240, l]] if not (last and bell) else [[.0220, l], [.0300, l+.035], [.0310, l+.055]]
            if l < .128: pr = pr[:5]+pr[9:]
            w.append(lathe(f"joint{i}", [0, y, 0], pr, BL)); y += l
            m.append(cyl(f"band{i}", [0, y-l*.55-.012, 0], .0190, .012, BR, round=.2))
            if last and bell: y += .055; b.append(cyl("cap", [0, y+.006, 0], .0345, .020, BO, round=.45)); b.append(cyl("bore", [0, y+.016, 0], .0135, .06, DK, mode="sub")); w.append(cyl("bore", [0, y+.016, 0], .0135, .06, DK, mode="sub"))
            elif not last: b.append(cyl(f"mount{i}", [0, y+.007, 0], .0315, .018, BO, round=.45)); m.append(cyl(f"slide{i}", [0, y+.035, 0], .0125, .06, BR)); m.append(cyl(f"slide_ring{i}", [0, y+.054, 0], .0185, .012, BR, round=.3)); y += .058
        wood.append(grp(n, w, **k)); brass.append(grp(n+"_brass", m, **k)); bone.append(grp(n+"_bone", b, **k)); a = math.radians(ang)
        return lambda t, o=0: np.array([base[0]-t*math.sin(a), base[1]+t*math.cos(a), base[2]+o]), y
    bass, _ = pipe("bass_drone", (-.025, .610, 0), 7, [.140, .140, .125]); t1, _ = pipe("tenor_drone", (-.125, .620, 0), 21, [.135, .115]); t2, _ = pipe("tenor_drone2", (-.215, .588, 0), 35, [.135, .115])
    blow, yb = pipe("blowpipe", (.085, .560, 0), -30, [.165], bell=False)
    p0, p1 = blow(yb), blow(yb+.075); bone += [turned("mouthpiece", p0-(p1-p0)*.1, p1, [(.0255, 0), (.0255, .14), (.013, .24), (.0115, .75), (.0145, .88), (.0125, 1)], BO)]
    # chanter: hangs from the neck, conical, holes to the front
    a, ro, l = aim((.288, .392, 0), (.322, .012, 0)); hole = [ball("hole", [0, .150+.030*i, -.0195], [.0135, .0135, .013], DK, mode="sub") for i in range(7)]
    wood.append(grp("chanter", [lathe("body", [0, 0, 0], [[.027, -.02], [.027, .035], [.031, .050], [.031, .070], [.019, .085], [.0175, .115], [.0225, .125], [.0225, .133], [.0175, .143], [.0205, .300], [.0235, .335], [.034, .366], [.036, .375]], BL), *[{**h, "at": [0, h["at"][1], .0195]} for h in hole]], at=a, rotate=ro))
    bone.append(grp("chanter_bone", [cyl("sole", [0, .3735, 0], .0445, .019, BO, round=.45), cyl("bore", [0, .384, 0], .016, .05, DK, mode="sub"), cyl("ring", [0, .078, 0], .0345, .015, BO, round=.4)], at=a, rotate=ro)); brass.append(grp("chanter_brass", [cyl("ferrule", [0, .093, 0], .0215, .013, BR)], at=a, rotate=ro))
    # silk cord slung between the drones, tassels
    def swag(n, p, q, s): m = (p+q)/2-np.array([0, s, 0]); return spl(n, [(*p, .0130), (*(p*.5+m*.5-np.array([0, s*.28, 0])), .0130), (*m, .0130), (*(q*.5+m*.5-np.array([0, s*.28, 0])), .0130), (*q, .0130)], CO)
    c0, c1, c2 = bass(.340, .020), t1(.268, .020), t2(.268, .020); wraps = [grp(f"wrap{i}", [cyl("turns", [0, h, 0], .0245, .024, CO, round=.6), cyl("groove", [0, h, 0], .2, .003, "#5f1520", mode="seam", blend=.004)], at=R(b), rotate=[0, 0, g]) for i, (b, g, h) in enumerate((((-.025, .610, 0), 7, .340), ((-.125, .620, 0), 21, .268), ((-.215, .588, 0), 35, .268)))]
    rope = [spl("piping", pts, CR), *wraps, swag("swag", c0, c1, .085), swag("swag2", c1, c2, .075)]
    for i, (p, h) in enumerate(((c2, .115), (c2+np.array([-.023, .004, -.012]), .165))):
        rope += [rod(f"tail{i}", p, p-np.array([0, h, 0]), .0110, CO), grp(f"tassel{i}", [lathe("skirt", [0, 0, 0], [[.0205, -.075], [.0185, -.045], [.0125, -.018], [.0175, -.006], [.0165, .006], [.009, .014]], CO), box("threads", [0, -.055, 0], [.005, .07, .012], "#5f1520", mode="sub", repeat=rad(7, .021))], at=R(p-np.array([0, h, 0])))]
    return ("Mass: a pear-shaped bag of blended ellipsoids in a checked cover; every pipe is a lathe. Cut: bores, finger holes, tassel threads. Repeats: check bands, clipped once by an inflated copy of the bag. Added: bone mounts, brass slides, silk cord. "
            "One bass drone (two slides), two tenors, blowpipe and chanter, laid out in one plane as on a wall. Not symmetric.",
            tags("bagpipes", ["highland pipes", "scottish bagpipe", "pipes", "musical instrument", "drones"], "held", {"Cloth": {"material": "wool", "hollow": True}, "Wood": {"material": "ebony"}, "Metal": {"material": "brass", "hollow": True}, "Bone": {"material": "bone"}, "Rope": {"material": "silk"}}),
            [L(n, [resize(x, .85) for x in q], *a) for n, q, *a in (("Cloth", cloth, .95), ("Wood", wood, .35), ("Metal", brass, .3, 1), ("Bone", bone, .4), ("Rope", rope, .7))])


# ---------------------------------------------------------------- spinning wheel
def spinning_wheel():
    W, WL, WD, IR, CO, WO = "#96562f", "#b87843", "#5f3520", "#565a5f", "#d8c69c", "#e8dcc0"
    TA = 5; top = lambda x: .545-math.tan(math.radians(TA))*x; AX = (.24, .935); RW = .37
    leg = [(.022, 0), (.026, .02), (.022, .10), (.021, .16), (.030, .175), (.030, .195), (.021, .21), (.0235, .30), (.0285, .46), (.0275, .60), (.022, .66), (.031, .675), (.031, .695), (.023, .71), (.031, .725), (.031, .745), (.023, .76), (.027, .84), (.029, 1)]
    legs = [((-.33, top(-.33)-.04, .05), (-.47, 0, .17)), ((.27, top(.27)-.04, .05), (.41, 0, .17)), ((.02, top(.02)-.04, -.07), (.07, 0, -.35))]
    at_y = lambda q, y: np.array(q[1])+(np.array(q[0])-np.array(q[1]))*(y/q[0][1])
    table = grp("table", [box("plank", [-.03, -.035, 0], [.96, .070, .25], W, bevel=.12), box("edge_line", [-.03, -.035, 0], [2, .006, .9], WD, mode="seam", blend=.005), box("waist", [0, -.035, .175], [.36, .2, .14], W, mode="sub", round=.5, mirror="z")], at=[0, .545, 0], rotate=[0, 0, -TA])
    ground = box("ground", [0, -.5, 0], [4, 1, 4], W, mode="sub")
    wood = [table, *[turned(f"leg{i}", b, a, leg, W) for i, (a, b) in enumerate(legs)], ground]
    post = [(.030, 0), (.030, .06), (.022, .09), (.030, .12), (.030, .15), (.021, .18), (.027, .42), (.024, .62), (.031, .66), (.031, .70), (.022, .74), (.022, .82), (.030, .86), (.036, .93), (.034, 1.0), (.018, 1.07)]
    wood += [turned("upright", (.36, top(.36)-.03, .092), (AX[0]-.004, AX[1]+.012, .092), post, WL, mirror="z")]
    # the head: tension screw, cross bar, two maidens
    FX, FY = -.30, .815; ty = top(FX)
    wood += [box("shoe", [FX, ty+.022, .07], [.115, .065, .20], W, bevel=.15), grp("mother", [lathe("bar", [0, 0, 0], [[.022, -.185], [.030, -.170], [.030, -.150], [.023, -.135], [.033, -.115], [.033, .115], [.023, .135], [.030, .150], [.030, .170], [.022, .185]], WL, axis="z")], at=[FX, ty+.070, .07]),
             grp("screw", [lathe("handle", [0, 0, 0], [[.018, -.02], [.018, .05], [.031, .058], [.031, .072], [.020, .085], [.025, .13], [.031, .155], [.026, .178], [.010, .186]], WL)], at=[-.505, top(-.505)-.036, 0], rotate=[0, 0, 90-TA])]
    maid = [(.024, 0), (.018, .06), (.025, .12), (.025, .18), (.017, .24), (.023, .40), (.018, .52), (.027, .58), (.029, .68), (.027, .76), (.016, .82), (.025, .88), (.024, .95), (.010, 1)]
    for i, z in enumerate((-.070, .205)): wood.append(turned(f"maiden{i}", (FX, ty+.075, z), (FX, ty+.405, z), maid, W))
    # wheel
    sp = [(.013, 0), (.013, .08), (.019, .16), (.0135, .22), (.0125, .38), (.0195, .46), (.0195, .54), (.0125, .62), (.0135, .78), (.019, .84), (.013, .92), (.013, 1)]
    wh = [grp("rim", [cyl("o", [0, 0, 0], RW, .078, W, axis="z", round=.12), cyl("bore", [0, 0, 0], .292, 1, W, axis="z", mode="sub"), grp("groove", [cyl("go", [0, 0, 0], .5, .034, WD, axis="z"), cyl("gi", [0, 0, 0], RW-.018, 1, WD, axis="z", mode="sub")], mode="sub"),
                      cyl("line", [0, 0, 0], .352, 1, WD, axis="z", mode="seam", blend=.0045), cyl("line2", [0, 0, 0], .310, 1, WD, axis="z", mode="seam", blend=.0045), grp("joints", [box("j", [0, 0, 0], [.003, .12, 1], WD)], repeat=rad(4, .33, "z"), rotate=[0, 0, 45], mode="seam", blend=.005)]),
          grp("spokes", [grp("one", [lathe("spoke", [0, -.127, 0], [[r, round(f*.254, 4)] for r, f in sp], WL)])], repeat=rad(12, .177, "z")),
          lathe("hub", [0, 0, 0], [[.026, -.066], [.040, -.056], [.040, -.044], [.030, -.036], [.058, -.026], [.062, 0], [.058, .026], [.030, .036], [.040, .044], [.040, .056], [.026, .066]], W, axis="z")]
    wheel = [grp("wheel", wh, at=[*AX, 0])]
    zc = -.158; metal_w = [rod("axle", (*AX, -.165), (*AX, .138), .0125, IR), rod("crank", (*AX, zc), (AX[0]-.050, AX[1]-.040, zc), .0125, IR, round=.5), rod("crank_pin", (AX[0]-.050, AX[1]-.040, zc+.01), (AX[0]-.050, AX[1]-.040, -.205), .0125, IR, round=.3), cyl("axle_nut", [*AX, .134], .021, .016, IR, axis="z", round=.3)]
    # flyer: whorl, bobbin, U with hooks
    fl = [lathe("whorl", [FX, FY, 0], [[.030, -.034], [.054, -.026], [.054, -.014], [.041, 0], [.054, .014], [.054, .026], [.030, .034]], WL, axis="z"), cyl("flange", [FX, FY, .043], .046, .012, W, axis="z"), cyl("flange2", [FX, FY, .137], .040, .012, W, axis="z"),
          grp("yoke", [cyl("bow", [FX, FY, .115], .088, .024, W, axis="y"), cyl("bow_in", [FX, FY, .115], .064, 1, W, axis="y", mode="sub"), box("front_half", [FX, FY, .215], [.4, .4, .2], W, mode="intersect"), box("arms", [FX+.076, FY, .075], [.024, .024, .09], W)]) if 0 else
          grp("yoke", [box("block", [FX, FY, .095], [.180, .026, .150], W, round=.25), box("inside", [FX, FY, .070], [.130, 1, .150], W, mode="sub", round=.2)])]
    fmet = [rod("spindle", (FX, FY, -.095), (FX, FY, .255), .0135, IR, round=.2), cyl("orifice", [FX, FY, .252], .0065, .04, "#2b2b2b", axis="z", mode="sub"), grp("hooks", [cyl("hook", [FX+.078, FY+.017, .075], .0065, .024, IR, repeat=lin(1, 1, 3, 0, 0, .040)), cyl("hook_l", [FX-.078, FY+.017, .075], .0065, .024, IR, repeat=lin(1, 1, 3, 0, 0, .040))])]
    yarn = [grp("yarn", [lathe("cop", [FX, FY, .090], cr([(.026, -.043), (.036, -.025), (.041, 0), (.036, .022), (.024, .043)], 14), WO, axis="z"), cyl("turns", [FX, FY, .090], .2, .002, "#b8a67e", axis="z", mode="seam", blend=.004, repeat=lin(1, 1, 1))])]
    # drive cord
    c1, c2, r1, r2 = np.array(AX), np.array([FX, FY]), RW-.010, .048; d = c2-c1; D = np.linalg.norm(d); th = math.atan2(d[1], d[0]); be = math.acos((r1-r2)/D)
    cord = [grp("on_wheel", [cyl("o", [*AX, 0], RW-.002, .020, CO, axis="z", round=.4), cyl("i", [*AX, 0], RW-.022, 1, CO, axis="z", mode="sub")]), grp("on_whorl", [cyl("o", [FX, FY, 0], .056, .020, CO, axis="z", round=.4), cyl("i", [FX, FY, 0], .038, 1, CO, axis="z", mode="sub")])]
    for i, s in enumerate((1, -1)): u = np.array([math.cos(th+s*be), math.sin(th+s*be)]); cord.append(rod(f"run{i}", (*(c1+u*r1), 0), (*(c2+u*r2), 0), .010, CO))
    cord += [spl("yarn_end", [(FX, FY, .250, .0100), (FX-.005, FY-.030, .275, .0100), (FX-.012, FY-.115, .272, .0100), (FX+.004, FY-.185, .262, .0100), (FX+.002, ty+.012, .200, .0100), (FX+.010, ty+.012, .125, .0100)], WO)] if 0 else []
    # treadle
    f0, f1 = at_y(legs[0][::1], .105), at_y(legs[1], .105); fz = float(f0[2]); xf = AX[0]-.050
    tre = [turned("hinge_bar", f0+np.array([.004, 0, 0]), f1-np.array([.004, 0, 0]), [(.014, 0), (.014, .05), (.022, .08), (.016, .11), (.022, .3), (.022, .7), (.016, .89), (.022, .92), (.014, .95), (.014, 1)], WL),
           grp("board", [box("tread", [0, 0, 0], [.34, .026, .30], WL, bevel=.12), box("taper", [.245, 0, -.10], [.2, 1, .6], WL, mode="sub", rotate=[0, 20, 0], mirror="x"), box("ribs", [0, .013, .02], [.30, .006, .010], WD, mode="seam", blend=.005, repeat=lin(1, 1, 4, 0, 0, .05))], at=[-.02, .112, fz-.135]),
           rod("arm", (-.03, .100, fz-.200), (xf+.02, .100, -.190), .018, W, round=.3), rod("footman", (xf, .085, -.190), (xf, AX[1]-.020, -.190), .0135, WL, round=.3)]
    return ("Mass: a sloping plank on three splayed turned legs, a wheel between two uprights. Cut: rim bore, cord groove, waisted table edge, whorl groove. Repeats: twelve turned spokes, rim joints, hooks. Joints: rim felloes and mouldings are seams. "
            "Added: flyer and bobbin between two maidens with its axis along the wheel's axle, tension screw, treadle, footman rod and crank behind. Drive cord on true tangents. Not symmetric.",
            tags("spinning_wheel", ["spinning wheel", "saxony wheel", "yarn maker", "wool spinner", "flax wheel"], "ground", {"Wood": {"material": "lumber", "finish": ["varnished"]}, "Wood_wheel": {"material": "lumber", "finish": ["varnished"]}, "Metal_wheel": {"material": "iron"}, "Wood_flyer": {"material": "lumber"}, "Metal_flyer": {"material": "iron"},
                 "Wool_flyer": {"material": "wool"}, "Rope": {"material": "rope"}, "Wood_treadle": {"material": "lumber"}}, setting=["home", "workshop"],
                 parts={"wheel": {"layers": ["Wood_wheel", "Metal_wheel"], "joint": "spin", "pivot": [*AX, 0], "axis": [0, 0, 1]}, "flyer": {"layers": ["Wood_flyer", "Metal_flyer", "Wool_flyer"], "joint": "spin", "pivot": [FX, FY, 0], "axis": [0, 0, 1]},
                        "treadle": {"layers": ["Wood_treadle"], "joint": "hinge", "pivot": R([0, .105, fz]), "axis": [1, 0, 0]}}),
            [L("Wood", wood, .55), L("Wood_wheel", wheel, .55), L("Metal_wheel", metal_w, .5, 1), L("Wood_flyer", fl, .55), L("Metal_flyer", fmet, .5, 1), L("Wool_flyer", yarn, .95), L("Rope", cord, .9), L("Wood_treadle", tre, .6)])


# ---------------------------------------------------------------- sled
def sled_chair():
    W, WL, WD, G, IR = "#94643a", "#bb8a54", "#6b4527", "#3f2817", "#565a5f"
    X, ZC, RR, T, WX = .315, .50, .37, .090, .075                 # runner: half track, start of the bend, its radius, thickness, width
    runner = [grp("runner", [grp("bend", [cyl("o", [X, RR, ZC], RR, WX, W, axis="x"), cyl("i", [X, RR, ZC], RR-T, 1, W, axis="x", mode="sub"), box("quarter", [X, RR/2-.01, ZC+.25], [1, RR+.02, .5], W, mode="intersect")]),
                             box("sole", [X, T/2, (ZC-.89)/2+.005], [WX, T, ZC+.90], W), box("horn", [X, RR+.065, ZC+RR-T/2], [WX, .15, T], W), box("tail_cut", [X, .160, -.93], [1, .16, .24], W, mode="sub", rotate=[-38, 0, 0]),
                             box("side_line", [X, T*.70, -.2], [1, .004, 1.32], G, mode="seam", blend=.005)], mirror="x")]
    zt, yt = ZC+RR-.082, RR+.165
    runner += [grp("tips", [curl("curl_out", [X+WX/2-.022, yt, zt], [0, 90, 0], .088, .060, W, G, turns=1.6, w=.015, start=-10, hand=-1), curl("curl_in", [X-WX/2+.022, yt, zt], [0, -90, 0], .088, .060, W, G, turns=1.6, w=.015, start=190, hand=1)], mirror="x")]
    YR = .365                                                      # top of the side rails
    zs = (-.70, -.24, .20)
    stan = []
    for i, z in enumerate(zs):
        stan += [box(f"stanchion{i}", [X-.002, .215, z], [.058, .29, .088], WL, bevel=.12, mirror="x"), grp(f"foot{i}", [box("block", [X, .100, z], [.082, .055, .150], W, bevel=.25)], mirror="x"), box(f"beam{i}", [0, .292, z], [.78, .060, .075], W, bevel=.12)]
        stan.append(box(f"knee{i}", [X-.075, .235, z], [.15, .045, .050], WL, rotate=[0, 0, 38], mirror="x"))
    rail = [grp("rail", [box("bar", [X+.004, YR-.032, -.085], [.070, .068, 1.50], W, bevel=.10), box("line", [X, YR-.032, -.085], [1, .004, 1.36], G, mode="seam", blend=.005)], mirror="x"),
            box("front_tie", [X-.004, .345, .735], [.055, .055, .27], W, mirror="x"), grp("front_bar", [lathe("bar", [0, .345, .775], [[.021, -.33], [.021, -.26], [.031, -.24], [.031, -.22], [.022, -.20], [.029, 0], [.022, .20], [.031, .22], [.031, .24], [.021, .26], [.021, .33]], WL, axis="x")])]
    deck = [box("slats", [0, YR+.012, -.265], [.092, .030, 1.02], WL, repeat=lin(6, 1, 1, .102), bevel=.12), box("deck_nose", [0, YR+.008, .258], [.67, .050, .045], W, bevel=.2)]
    # back: posts leaning, slats, carved top rail
    lean = 9; back = grp("back", [grp("post", [box("shaft", [X-.004, .345, 0], [.074, .76, .074], W, bevel=.10), box("cap_neck", [X-.004, .655, .037], [.2, .018, .02], G, mode="sub", round=.3), ball("cap", [X-.004, .722, 0], [.098, .098, .098], WL)], mirror="x"),
                                 box("low_rail", [0, .115, 0], [.60, .055, .045], W, bevel=.12), box("splats", [0, .28, 0], [.062, .36, .030], WL, repeat=lin(4, 1, 1, .122), bevel=.15),
                                 grp("top_rail", [box("board", [0, .545, 0], [.60, .200, .056], W), cyl("crest", [0, .545-.36, 0], .52, .056, W, axis="z"), box("crest_clip", [0, .575, 0], [.60, .26, 1], W, mode="intersect"), box("panel", [0, .540, .032], [.52, .122, .026], G, mode="sub", mirror="z", round=.1)])], at=[0, YR-.03, -.765], rotate=[-lean, 0, 0])
    kn = []
    for s in (1, -1): kn += braid(f"knot{'f' if s > 0 else 'b'}", lambda a, b, h, s=s: (a, .540+b, s*(.0225+h)), -.245, .245, .036, .0125, 6, WL)
    back["children"].append(grp("knots", kn))
    # arms: sweeping arcs
    y0 = YR+.525; D, H = .86, .275; z0 = -.845; zc, yc, RA = _arc(D, H, .105); yb = y0-H
    ringa = grp("arm", [cyl("o", [X, yb+yc, z0+zc], RA+.030, .074, W, axis="x"), cyl("i", [X, yb+yc, z0+zc], RA-.030, 1, W, axis="x", mode="sub"), box("clip", [X, yb+.15, z0+D/2+.01], [1, .7, D-.02], W, mode="intersect"), cyl("groove", [X, yb+yc, z0+zc], RA, 1, G, axis="x", mode="seam", blend=.005)], mirror="x")
    ya = lambda z: yb+yc-math.sqrt(RA*RA-(z-z0-zc)**2)
    arms = [ringa, curl("arm_scroll", [X, ya(.0)-.012, .02], [0, 90, 0], .055, .084, WL, G, turns=1.3, w=.011, start=100, hand=1, mirror="x")]
    for i, (z, dz) in enumerate(((-.060, .10), (-.24, .055), (-.42, .025), (-.60, .0))): arms.append(turned(f"spindle{i}", (X, YR-.03, z+(dz if i else .16)-(.0 if i else 0)), (X, ya(z)-.005, z), [(.019, 0), (.019, .15), (.026, .22), (.026, .28), (.018, .34), (.024, .55), (.018, .82), (.018, 1)] if i else [(.030, 0), (.027, .5), (.030, 1)], WL, mirror="x"))
    iron = [grp("shoe", [cyl("o", [X, RR, ZC], RR+.013, .050, IR, axis="x"), cyl("i", [X, RR, ZC], RR-.012, 1, IR, axis="x", mode="sub"), box("quarter", [X, RR/2-.02, ZC+.25], [1, RR+.02, .5], IR, mode="intersect"), box("strip", [X, -.001, (ZC-.86)/2], [.050, .024, ZC+.86], IR)], mirror="x"),
            *[ball(f"pegs{i}", [X+.040, .333, z], [.022, .034, .034], IR, mirror="x") for i, z in enumerate(zs)], *[ball(f"foot_pegs{i}", [X+.041, .100, z], [.016, .026, .026], IR, repeat=lin(1, 1, 2, 0, 0, .092), mirror="x") for i, z in enumerate(zs)],
            grp("tow", [cyl("eye", [0, .345, .775], .037, .030, IR, axis="x", round=.2), cyl("ro", [0, .318, .838], .052, .022, IR, axis="x", round=.5), cyl("ri", [0, .318, .838], .030, 1, IR, axis="x", mode="sub")])]
    up = lambda l: [grp("sled", l, at=[0, .013, 0])]
    return ("Mass: two runners (a straight sole, a quarter ring, an upright horn) under a rail frame. Cut: ring bores, sunk panel in the crest rail, spirals in the runner tips and arm ends. Repeats: six deck slats, four splats, pegs. "
            "Joints: edge lines as seams; stanchions stand in blocks on the runners, tied by cross beams and knees. Added: two-strand plait on both sides of the crest rail, iron shoes, tow ring. Mirror x.",
            tags("sled", ["sledge", "sleigh", "snow sled", "viking sled", "sled chair", "winter chair"], "ground", {"Wood": {"material": "oak", "finish": ["carved"]}, "Metal": {"material": "iron"}}),
            [L("Wood", up([*runner, *stan, *rail, *deck, back, *arms]), .7), L("Metal", up(iron), .5, 1)])


# ---------------------------------------------------------------- Norse building parts
W, WL, WD, G, T1, T2, IV, RD, IR, ST, ST_D = "#8a5836", "#b57d49", "#6e4429", "#38241a", "#84705a", "#675542", "#d9c69a", "#9a3a28", "#565a5f", "#8f8d84", "#6c6b64"
def zrow(n, at, rad_, d, c, m, step, **k):
    """A row along x of upright discs (axis z), one repeated shape: the disc's own x is still x."""
    return {**cyl(n, at, rad_, d, c, axis="z", **k), "repeat": lin(m, 1, 1, step)}
def shingles(n, width, Dz, Hy, p=.27, w=.28, t=.055, clip=None, **k):
    """Slope of round-ended shingles facing +z: top edge at y = Hy, z = 0, lower edge at y = 0, z = Dz. Two rows of one repeated shape, the pair repeated down the slope."""
    a = math.degrees(math.atan2(Hy, Dz)); sl = math.hypot(Dz, Hy); m = max(1, math.ceil(sl/p/2)); p = sl/(2*m); nx = max(1, round(width/w)); w = width/nx
    row = lambda nm, z, q, c: grp(nm, [S("cylinder", "shingle", [0, 0, 0], [w*.93, t, p*2.25], c, repeat=lin(q, 1, 1, w))], at=[0, t*.75, z], rotate=[-math.degrees(math.atan2(t*.95, p*1.2)), 0, 0])
    return grp(n, [grp("turn", [box("under", [0, -.015, sl/2], [width, .055, sl], T2), grp("rows", [row("a", -p/2-p*.12, nx, T1), row("b", p/2-p*.12, nx+1, T2)], at=[0, 0, sl/2], repeat=lin(1, 1, m, 0, 0, 2*p))], at=[0, Hy, 0], rotate=[a, 0, 0]),
                   box("sides", [0, Hy/2, Dz/2], [width, 2*Hy+2, 2*Dz+2], T2, mode="intersect"), *(clip or [])], **k)
def skirt(n, X1, Z1, y1, X0, y0, hips=True, back=True, **k):
    """Four shingled slopes round a rectangle: half sizes X1, Z1 at height y1 down to X0, Z1+X0-X1 at y0. Returns (tiles, wood)."""
    D = X0-X1; Z0 = Z1+D; e = X1-Z1; q = 20/math.sqrt(2)*1
    hc = lambda o: box("hip_clip", [0, 0, q-o], [20, 40, 20], T2, mode="intersect", rotate=[0, 45, 0])
    sl = lambda nm, wd, off, o, m: grp(nm, [grp("shift", [shingles("slope", 2*wd, D, y1-y0, clip=None, **k)], at=[0, y0, off]), hc(o)])
    f, s = sl("front", X0, Z1, e, "z"), sl("side", Z0, X1, -e, "x")
    tiles = [grp(n+"_fb", [f], mirror="z"), grp(n+"_lr", [grp("turned", [s], rotate=[0, 90, 0])], mirror="x")]
    wood = [rod(n+"_hip", (X1-.03, y1+.035, Z1-.03), (X0+.03, y0+.045, Z0+.03), .062, WL, mirror="xz", round=.2),
            box(n+"_fascia", [0, y0-.035, Z0-.045], [2*X0-.06, .11, .06], WD, mirror="z"), box(n+"_fascia2", [X0-.045, y0-.035, 0], [.06, .11, 2*Z0-.06], WD, mirror="x")]
    return tiles, wood
def gable_roof(n, X0, H, y0, z0, z1, barge=(True, True), crest=True, **k):
    """Steep shingled roof, ridge along z from z0 to z1 at y0 + H; carved boards along the gables."""
    ln = z1-z0; zm = (z0+z1)/2; a = math.degrees(math.atan2(H, X0)); sl = math.hypot(X0, H)
    tiles = [grp(n, [grp("turned", [shingles("slope", ln, X0, H, **k)], at=[0, y0, zm], rotate=[0, 90, 0])], mirror="x")]
    wood = [box(n+"_ridge", [0, y0+H+.075, zm], [.17, .17, ln+.10], W, bevel=.15), box(n+"_fascia", [X0-.06, y0-.030, zm], [.06, .11, ln-.04], WD, mirror="x")]
    if crest: m = max(2, round((ln-.2)/.27)); wood.append(grp(n+"_crest", [zrow("disc", [0, .215, 0], .125, .085, WL, m, (ln-.2)/m), zrow("eye", [0, .235, .045], .055, .04, G, m, (ln-.2)/m, mode="sub", mirror="z")], at=[0, y0+H, zm], rotate=[0, 90, 0]))
    for i, (on, z) in enumerate(zip(barge, (z0, z1))):
        if on: s = 1 if i else -1; wood.append(grp(f"{n}_barge{i}", [grp("turn", [box("board", [sl/2, -.055, 0], [sl*1.2, .30, .085], W), box("field", [sl/2, -.075, s*.045], [sl*.80, .125, .03], G, mode="sub"), box("bead", [sl/2, -.075, s*.030], [sl*.76, .045, .05], WL, round=.4), box("cap", [sl/2, .110, 0], [sl*1.2, .055, .15], WL)], at=[0, y0+H, z], rotate=[0, 0, -a]), box("half", [2, y0+H/2-.03, z], [4, H+.40, 1], W, mode="intersect")], mirror="x"))
    return tiles, wood
def dragon(n, at, s, **k):
    """Carved dragon head on a gable tip, neck rising from the ridge end, looking along +z. s = size."""
    P = lambda pts: [(p[0]*s if len(p) == 4 else 0, p[-3]*s, p[-2]*s, p[-1]*s) for p in pts]; b = .03*s; B = lambda nm, p, d, c, **q: ball(nm, [v*s for v in p], [v*s for v in d], c, **q)
    sh = [spl("neck", P([(-.22, -.16, .15), (.10, .10, .15), (.38, .19, .125), (.62, .15, .115), (.84, .22, .115)]), W), B("skull", (0, .90, .30), (.27, .27, .38), W, blend=b), spl("snout", P([(.94, .36, .105), (.94, .58, .080), (.98, .76, .066), (1.08, .86, .052), (1.18, .83, .030)]), W, b),
          spl("jaw", P([(.80, .32, .078), (.71, .50, .058), (.68, .66, .050), (.73, .76, .026)]), W, b), B("eye", (.105, .965, .40), (.10, .10, .12), IV, mirror="x"), spl("brow", P([(.075, 1.03, .50, .030), (.125, 1.045, .38, .040), (.125, 1.06, .22, .040), (.125, 1.18, .04, .034), (.12, 1.30, -.01, .014)]), WL, mirror="x"),
          spl("tongue", P([(.80, .42, .036), (.81, .68, .032), (.86, .90, .022)]), RD), spl("fang", P([(.045, .93, .72, .030), (.045, .82, .74, .012)]), IV, mirror="x")]
    for i, (y, z) in enumerate(((.92, .16), (.66, .06), (.40, .09), (.14, .02))): sh.append(spl(f"mane{i}", P([(y-.04, z, .066), (y+.06, z-.16, .050), (y+.19, z-.22, .014)]), WL, .01*s))
    sh.append(cyl("collar", [0, .10*s, .10*s], .185*s, .075*s, WL, round=.4, rotate=[35, 0, 0]))
    return grp(n, sh, at=at, **k)
def portal(zf, y0, hw, h, half, jw):
    """Carved door case on the plane z = zf: arched opening of half width hw and height h over y0; jamb boards jw wide with plaits. Returns (wood, cut, door wood, door iron)."""
    ya = y0+h-hw; arch = lambda m, g, d, z, c, **q: grp(m, [box("leg", [0, (y0+ya)/2-.05, z], [2*(hw+g), ya-y0+.1, d], c), cyl("top", [0, ya, z], hw+g, d, c, axis="z")], **q)
    cut = arch("doorway", 0, .30, zf, G, mode="sub")
    wood = [box("jamb", [hw+jw/2+.02, (y0+ya)/2+.12, zf+.02], [jw, ya-y0+.24, .10], W, mirror="x"), box("jamb_field", [hw+jw/2+.02, (y0+ya)/2+.10, zf+.08], [jw-.07, ya-y0+.06, .05], G, mode="sub", mirror="x"),
            grp("arch_band", [arch("o", .12, .13, zf+.045, WL), arch("i", .0, 1, zf, WL, mode="sub")]), box("threshold", [0, y0+.035, zf+.02], [2*(hw+jw)+.06, .07, .16], WL)]
    n = max(3, round((ya-y0)/.27)); wood += braid("plait", lambda a, b, q: (hw+jw/2+.045+b, a, zf+.052+q), y0+.17, ya+.11, jw*.235, .0235, n, WL, mirror="x")
    zd = zf-.085; cl = arch("shape", -.012, 1, zd, WL, mode="intersect")
    door = [grp("leaf", [box("boards", [0, y0+h/2, zd], [2*hw, h, .06], WD), box("joints", [0, y0+h/2, zd], [.006, 4, 1], G, mode="seam", blend=.012, repeat=lin(5, 1, 1, .19)), box("bottom", [0, y0+h/2+.075, zd], [4, h, 1], WD, mode="intersect"), cl])]
    zi = zd+.040; iron = []
    for i, y in enumerate((y0+.42, ya-.02)):
        iron.append(grp(f"hinge{i}", [box("strap", [-.05, y, zi], [2*hw-.16, .065, .035], IR), cyl("co", [-hw+.24, y, zi], .19, .035, IR, axis="z"), cyl("ci", [-hw+.24, y, zi], .135, 1, IR, axis="z", mode="sub"), box("open", [-hw+.46, y, zi], [.30, .5, 1], IR, mode="sub"), box("strap2", [-.02, y, zi], [2*hw-.12, .065, .035], IR)]))
    iron += [cyl("ring", [hw-.15, (y0+ya)/2+.05, zi+.012], .075, .035, IR, axis="z", round=.4), cyl("ring_hole", [hw-.15, (y0+ya)/2+.05, zi+.012], .042, 1, IR, axis="z", mode="sub"), ball("ring_boss", [hw-.15, (y0+ya)/2+.125, zi+.01], .06, IR)]
    return wood, cut, door, iron


# ---------------------------------------------------------------- stave church
def church_stave():
    Z = .85; wood, tile, stone = [], [], []
    def add(tw): tile.extend(tw[0]); wood.extend(tw[1])
    # tier 1: the covered gallery with its arcade
    GX, y0, y1 = 2.30, .28, 1.92
    ZB = -4.05; CX = 1.45                                                       # back of the chancel, its half width
    arc = lambda nm, m, st, z, **k: [box(nm+"_slot", [0, 1.27, z], [.31, .40, .30], G, repeat=lin(m, 1, 1, st), **k), zrow(nm+"_arch", [0, 1.47, z], .155, .30, G, m, st, **k)]
    gal = [box("gallery", [0, (y0+y1)/2, 0], [2*GX, y1-y0, 2*GX], W), box("chancel_gallery", [0, (y0+y1)/2, ZB/2], [2*CX, y1-y0, -ZB], W),
           box("planks", [0, .62, 0], [.007, .58, 20], G, mode="seam", blend=.030, repeat=lin(20, 1, 1, .235)), box("planks_side", [0, .62, -.88], [20, .58, .007], G, mode="seam", blend=.030, repeat=lin(1, 1, 27, 0, 0, .235)),
           *arc("bays", 10, .455, GX, mirror="z", mode="sub"), *arc("bays_back", 6, .455, ZB, mode="sub"),
           grp("arcade_lr", [grp("turned", arc("bays", 10, .455, GX), rotate=[0, 90, 0])], mirror="x", mode="sub"), grp("arcade_ch", [grp("turned", arc("bays", 3, .455, CX), at=[0, 0, -3.18], rotate=[0, 90, 0])], mirror="x", mode="sub")]
    wood += [grp("walls", gal), box("rail", [0, .985, 0], [2*GX+.10, .085, 2*GX+.10], WL), box("rail_ch", [0, .985, ZB/2-.02], [2*CX+.10, .085, -ZB+.06], WL), box("sill", [0, y0+.07, 0], [2*GX+.16, .16, 2*GX+.16], WD), box("sill_ch", [0, y0+.07, ZB/2-.02], [2*CX+.16, .16, -ZB+.12], WD),
             cyl("corner_stave", [GX, 1.08, GX], .125, 1.72, WL, mirror="xz"), cyl("corner_stave_ch", [CX, 1.08, ZB], .115, 1.72, WL, mirror="x")]
    add(skirt("skirt1", 1.62, 1.62, 3.00, 2.72, 1.86))
    # chancel: skirt on three sides, its own gable
    ct, cw = skirt("skirt_ch", .82, 1.20, 2.92, 1.86, 1.86); clip = lambda c: box("only_back", [0, 3, ZB+1.2-2.0], [8, 8, 4.6], c, mode="intersect")
    zc = ZB+1.62; tile.append(grp("chancel_skirt", [*ct], at=[0, 0, zc])); wood.append(grp("chancel_skirt_wood", cw, at=[0, 0, zc]))
    wood.append(grp("chancel_nave", [box("walls", [0, 3.05, -2.30], [1.80, 1.30, 2.55], W), box("planks", [0, 3.2, -2.3], [.007, 2, 9], G, mode="seam", blend=.030, repeat=lin(8, 1, 1, .235)), box("planks_side", [0, 3.2, -2.3], [9, 2, .007], G, mode="seam", blend=.030, repeat=lin(1, 1, 11, 0, 0, .235))]))
    add(gable_roof("chancel_roof", 1.28, 1.66, 3.36, -3.86, -1.0, barge=(True, False)))
    wood.append(grp("chancel_gable", [poly("tri", [(-1.12, 0), (1.12, 0), (0, 1.48)], .12, WD), box("planks", [0, 1, 0], [.007, 4, 1], G, mode="seam", blend=.030, repeat=lin(9, 1, 1, .235)), cyl("oculus", [0, .55, 0], .17, 1, G, axis="z", mode="sub"), cyl("oculus_floor", [0, .55, .02], .2, .05, G, axis="z")], at=[0, 3.40, -3.60]))
    # tier 2: aisles
    wood.append(grp("aisle", [box("walls", [0, 3.15, 0], [3.40, 1.05, 3.40], W), grp("eyes_fb", [cyl("eye", [0, 3.36, 1.70], .105, .2, G, axis="z", repeat=lin(7, 1, 1, .46), mirror="z")], mode="sub"), grp("eyes_lr", [cyl("eye", [1.70, 3.36, 0], .105, .2, G, axis="x", repeat=lin(1, 1, 7, 0, 0, .46), mirror="x")], mode="sub")]))
    wood += [box("aisle_rail", [0, 3.175, 0], [3.50, .07, 3.50], WL), cyl("aisle_corner", [1.70, 3.2, 1.70], .10, .9, WL, mirror="xz")]
    add(skirt("skirt2", .98, 1.28, 4.72, 2.00, 3.55))
    # tier 3: tall nave with St Andrew's crosses
    brace = lambda nm, m, st: grp(nm, [box("a", [0, 0, 0], [.055, .62, .05], WL, rotate=[0, 0, 38]), box("b", [0, 0, 0], [.055, .62, .05], WL, rotate=[0, 0, -38])], repeat=lin(m, 1, 1, st))
    wood += [box("nave", [0, 4.85, 0], [2.10, 1.60, 2.70], WD), grp("braces_fb", [grp("row", [brace("x", 4, .48)], at=[0, 5.02, 1.355])], mirror="z"), grp("braces_lr", [grp("row", [brace("x", 5, .50)], at=[1.055, 5.02, 0], rotate=[0, 90, 0])], mirror="x"),
             cyl("nave_corner", [1.05, 5.0, 1.35], .095, 1.3, WL, mirror="xz"), box("nave_plate", [0, 5.33, 0], [2.22, .10, 2.82], WL)]
    H3, Y3 = 2.25, 5.28
    add(gable_roof("nave_roof", 1.50, H3, Y3, -1.78, 1.78))
    wood.append(grp("nave_gable", [grp("tri", [poly("tri", [(-1.30, 0), (1.30, 0), (0, 1.95)], .12, WD), box("planks", [0, 1, 0], [.007, 4, 1], G, mode="seam", blend=.030, repeat=lin(11, 1, 1, .235)),
                                  grp("lights", [box("slot", [0, .60, .05], [.17, .44, .12], G), cyl("head", [0, .82, .05], .085, .12, G, axis="z")], repeat=lin(3, 1, 1, .30), mode="sub")], at=[0, 5.36, 1.50])], mirror="z"))
    # turret and spire
    wood += [box("turret", [0, 7.33, 0], [.86, 1.05, .86], W), grp("turret_slots", [box("slot", [0, 7.58, .43], [.15, .30, .10], "#2b1b13", repeat=lin(3, 1, 1, .24), mirror="z"), box("slot2", [.43, 7.58, 0], [.10, .30, .15], "#2b1b13", repeat=lin(1, 1, 3, 0, 0, .24), mirror="x")]), cyl("turret_post", [.43, 7.32, .43], .065, 1.0, WL, mirror="xz"), box("turret_rail", [0, 7.38, 0], [.95, .06, .95], WL)]
    add(skirt("tier1", .24, .24, 8.42, .74, 7.74, p=.19, w=.21, t=.045))
    wood += [box("lantern", [0, 8.50, 0], [.48, .56, .48], WD), cyl("lantern_post", [.24, 8.50, .24], .048, .56, WL, mirror="xz")]
    add(skirt("spire", .03, .03, 9.52, .47, 8.62, p=.18, w=.19, t=.042))
    wood += [cyl("finial", [0, 9.52, 0], .085, .16, WL, round=.4), box("cross_up", [0, 9.78, 0], [.075, .50, .075], WL), box("cross_arm", [0, 9.84, 0], [.31, .075, .075], WL)]
    # dragons on the tall gable (both ends) and on the chancel
    wood += [grp("dragons", [dragon("head", [0, Y3+H3+.05, 1.80], 1.05)], mirror="z"), grp("back_dragon", [dragon("head", [0, 0, 0], .80)], at=[0, 5.06, -3.90], rotate=[0, 180, 0])]
    # porch with the carved portal
    zf = 3.02; pw, cut, dw, di = portal(zf, .32, .47, 1.90, .95, .27)
    wood += [grp("porch", [box("body", [0, 1.25, 2.5], [1.70, 1.94, 1.04], W), grp("gable", [poly("tri", [(-.98, 0), (.98, 0), (0, 1.22)], .9, W)], at=[0, 2.16, zf-.45]), box("gable_planks", [0, 2.86, 0], [.007, 1.2, 9], G, mode="seam", blend=.014, repeat=lin(7, 1, 1, .235)),
                          box("side_planks", [0, 1.2, 2.6], [9, 1.7, .007], G, mode="seam", blend=.014, repeat=lin(1, 1, 5, 0, 0, .2)), cut]), *pw, cyl("porch_post", [.86, 1.24, zf+.02], .095, 1.92, WL, mirror="x")]
    add(gable_roof("porch_roof", 1.20, 1.38, 2.12, 1.55, 3.36, barge=(False, True))); wood.append(dragon("porch_dragon", [0, 3.54, 3.36], .66))
    # apse
    ZA = ZB-.02; wood += [cyl("apse", [0, 1.12, ZA], .80, 1.68, W), cyl("apse_staves", [0, 1.12, ZA], .055, 1.70, WL, repeat=rad(14, .80)), cyl("apse_sill", [0, .36, ZA], .90, .16, WD)]
    tile.append(grp("apse_cone", [lathe("cone", [0, 0, ZA], [[1.02, 1.80], [1.02, 1.86], [.80, 2.05], [.40, 2.50], [.02, 2.94]], T2), *[cyl(f"ring{i}", [0, y, ZA], r, .07, T1 if i % 2 else T2, cone=.14) for i, (r, y) in enumerate(((.90, 2.04), (.72, 2.24), (.54, 2.44), (.36, 2.64)))]]))
    # stone footing and steps
    stone = [box("foot", [0, .15, 0], [2*GX+.44, .30, 2*GX+.44], ST), box("foot_ch", [0, .15, ZB/2-.1], [2*CX+.44, .30, -ZB+.24], ST), cyl("foot_apse", [0, .15, ZA], 1.06, .30, ST), box("foot_porch", [0, .15, 2.70], [2.16, .30, 1.0], ST),
             box("joint_x", [.1, .15, 0], [.02, 1, 20], ST_D, mode="seam", blend=.022, repeat=lin(9, 1, 1, .57)), box("joint_z", [0, .15, -1], [20, 1, .02], ST_D, mode="seam", blend=.022, repeat=lin(1, 1, 13, 0, 0, .61)),
             box("step", [0, .105, 3.42], [1.75, .21, .52], ST, round=.10), box("step2", [.03, .05, 3.78], [2.05, .10, .50], ST_D, round=.10)]
    sh = lambda l: [grp("church", l, at=[0, 0, Z])]
    return ("Mass: stacked boxes, each smaller, every one under its own shingled skirt roof; a steep nave roof, a ridge turret with a spire, a chancel with a round apse behind, a gabled porch in front. Cut: arcade of the gallery, round aisle windows, doorway. "
            "Repeats: a slope is two rows of one repeated shingle, the pair repeated down the slope; bays, crosses, ridge crest. Joints: staves and footing stones are seams. Symmetry: skirts mirrored in x and z, everything else in x. Added: dragon heads on the gables, plaited door case.",
            tags("church", ["stave church", "norwegian church", "viking church", "wooden church", "dragon church", "chapel"], "ground", {"Wood": {"material": "pine", "finish": ["carved"], "hollow": True}, "Tile": {"material": "lumber", "condition": ["weathered"], "hollow": True}, "Stone": {"material": "granite"}, "Wood_door": {"material": "pine"}, "Metal_door": {"material": "iron"}},
                 style=["dragon"], setting=["church", "town"], parts={"door": {"layers": ["Wood_door", "Metal_door"], "joint": "hinge", "pivot": R([-.47, 0, zf-.085+Z]), "axis": [0, 1, 0]}}),
            [L("Wood", sh(wood), .75), L("Tile", sh(tile), .85), L("Stone", sh(stone), .9), L("Wood_door", sh(dw), .75), L("Metal_door", sh(di), .5, 1)])


# ---------------------------------------------------------------- longhouse
def longhouse():
    TU, TU_L, TU_D, BK = "#6a7a40", "#76874a", "#5d6d38", "#4c3a26"; rnd = random.Random(4)
    LX, WZ, BOW = 4.25, 2.05, .50; Rw = (LX**2+BOW**2)/(2*BOW); zw = lambda x, z=WZ: z-Rw+math.sqrt(Rw*Rw-x*x)          # the bowed wall line
    YR, EZ, EY = 4.25, 2.62, 1.62; A = math.degrees(math.atan2(YR-EY, EZ)); nn = np.array([0, cosd(A), sind(A)]); RX, DR = 4.55, .42; Rr = (RX**2+DR**2)/(2*DR)
    def slab(n, off, c, **k): p = np.array([0, YR, 0])+nn*(off-Rr); return cyl(n, R(p), Rr, 14, c, rotate=[90+A, 0, 0], **k)      # skin of the roof: a huge cylinder lying along the slope
    plan = lambda n, z, c, **k: cyl(n, [0, 2, z-Rw], Rw, 12, c, **k)
    yr = lambda x, z, off=0: (YR+(math.sqrt((Rr+off)**2-x*x)-Rr)/cosd(A)-z*math.tan(math.radians(A)))                      # height of that skin
    half = lambda n, y0, y1, z, lx, c, extra=(), **k: grp(n, [box("block", [0, (y0+y1)/2, 1.6], [2*lx, y1-y0, 3.2], c), plan("bow", z, c, mode="intersect"), *extra], mirror="z", **k)
    wood = [grp("house", [half("walls", .20, 4.6, WZ, LX, W, [slab("under_roof", -.30, W, mode="intersect")]), box("staves", [0, 1, 0], [.008, 9, 20], G, mode="seam", blend=.032, repeat=lin(33, 1, 1, .262)), box("gable_staves", [0, 1, 0], [20, 9, .008], G, mode="seam", blend=.032, repeat=lin(1, 1, 13, 0, 0, .262))]),
            half("sill", .18, .42, WZ+.07, LX+.07, WD), half("plate", 1.52, 1.72, WZ+.07, LX+.07, WL), half("gable_beam", 1.98, 2.10, 1.35, LX+.07, WL),
            grp("roof_boards", [box("block", [0, 2.7, 1.4], [2*RX-.04, 3.4, 2.8], WD), slab("top", -.24, WD, mode="intersect"), slab("bottom", -.36, WD, mode="sub"), plan("eave", EZ+.05, WD, mode="intersect")], mirror="z")]
    # gable ends: carved boards, two dragon heads back to back, a smoke eye
    sl = math.hypot(YR-EY, EZ); yv = yr(RX, 0)
    wood += [grp("barge", [grp("turn", [box("board", [0, -.16, sl/2], [.11, .40, sl*1.3], W), box("field", [.06, -.18, sl/2+.02], [.04, .17, sl*.84], G, mode="sub"), box("bead", [.045, -.18, sl/2+.02], [.05, .060, sl*.80], WL, round=.4), box("cap", [-.02, .065, sl/2], [.20, .07, sl*1.3], WL)], at=[RX, yv+.02, 0], rotate=[A, 0, 0]), box("ends", [RX, 3, 1.32], [1, 6, 2.64], W, mode="intersect")], mirror="xz"),
             grp("gable_heads", [dragon("head", [RX-.02, yv-.12, .10], .88)], mirror="xz"),
             grp("smoke_eye", [cyl("ring", [LX+.03, 2.62, 0], .23, .12, WL, axis="x"), cyl("hole", [LX+.09, 2.62, 0], .155, .12, G, axis="x", mode="sub"), box("bars", [LX+.05, 2.62, 0], [.05, .34, .045], WL, repeat=lin(1, 1, 3, 0, 0, .10))], mirror="x")]
    # raking posts outside, their feet on stones
    xs = (1.42, 2.27, 3.12, 3.97); stone = [half("footing", 0, .24, WZ+.20, LX+.20, ST)]
    stone = [grp("base", [*stone, box("joints", [.13, .1, 0], [.02, 1, 20], ST_D, mode="seam", blend=.024, repeat=lin(15, 1, 1, .60)), box("joints_z", [0, .1, .1], [20, 1, .02], ST_D, mode="seam", blend=.024, repeat=lin(1, 1, 7, 0, 0, .63))])]
    for i, x in enumerate(xs):
        z = zw(x); an = math.degrees(math.atan2(.74, 1.62)); wood.append(grp(f"raker{i}", [box("post", [x, .90, z+.40], [.165, 1.86, .165], WL if i % 2 else W, rotate=[-an, 0, 0], bevel=.12), box("cleat", [x, 1.50, z+.10], [.25, .15, .22], WD, bevel=.15)], mirror="xz"))
        stone.append(ball(f"pad{i}", [x+.03, .03, z+.80], [.46, .26, .40], ST_D if i % 2 else ST, mirror="xz", rotate=[0, 25*i, 5]))
    for i, (x, z, s) in enumerate(((4.55, 1.35, .55), (4.62, .80, .38), (-4.60, .9, .5), (-4.55, -1.2, .6), (4.55, -.95, .5))): stone.append(ball(f"boulder{i}", [x, s*.20, z], [s*1.05, s*.80, s*.9], ST if i % 2 else ST_D, rotate=[8, 40*i, 12]))
    stone.append(box("ground", [0, -1, 0], [20, 2, 20], ST, mode="sub"))
    # porch
    zf = 3.02; PY = .26; pw, cut, dw, di = portal(zf, PY, .47, 1.86, .95, .27)
    wood += [grp("porch", [box("body", [0, 1.18, 2.4], [1.70, 1.86, 1.24], W), grp("gable", [poly("tri", [(-.98, 0), (.98, 0), (0, 1.02)], .9, W)], at=[0, 2.08, zf-.45]), box("planks", [0, 2.75, 0], [.007, 1.2, 9], G, mode="seam", blend=.014, repeat=lin(7, 1, 1, .235)), box("side_planks", [0, 1.15, 2.7], [9, 1.7, .007], G, mode="seam", blend=.014, repeat=lin(1, 1, 5, 0, 0, .2)), cut]), *pw, cyl("porch_post", [.86, 1.18, zf+.02], .095, 1.84, WL, mirror="x")]
    pt, pwd = gable_roof("porch_roof", 1.22, 1.18, 2.04, 1.10, 3.38, barge=(False, True)); wood += pwd; wood.append(dragon("porch_dragon", [0, 3.27, 3.38], .72))
    stone[1:1] = [box("porch_foot", [0, .12, 2.75], [2.12, .24, .95], ST), box("step", [.03, .07, 3.42], [1.85, .14, .60], ST_D, round=.12)]
    # turf: thick, soft-edged, a few swells and tufts
    porch_cut = grp("porch_gap", [grp("tri", [poly("t", [(-1.24, 0), (1.24, 0), (0, 1.20)], 4, TU_D)], at=[0, 2.02, 3.0]), box("t2", [0, 1.4, 3.0], [2.44, 1.3, 4], TU_D)], mode="sub")
    turf = [grp("skin", [box("block", [0, 2.8, 1.4], [2*RX-.14, 3.4, 2.8], BK), slab("top", 0, TU, mode="intersect"), slab("bottom", -.245, BK, mode="sub"), plan("eave", EZ, BK, mode="intersect"),
                         box("sod_rows", [0, 3, 1.62], [20, 9, .012], TU_D, mode="seam", blend=.042, repeat=lin(1, 1, 4, 0, 0, .52)),
                         *[box(f"sod_ends{i}", [.55*(i % 2)-.1, 3, .30+.52*i], [.012, 9, .52], TU_D, mode="seam", blend=.042, repeat=lin(9, 1, 1, 1.12)) for i in range(5)]], mirror="z")]
    turf[0]["children"][3]["blend"] = .07
    sw = [ball(f"swell{i}", R([x, yr(x, z)-.075, z]), [w, .30, .95], TU, rotate=[A, 0, 0], blend=.16) for i, (x, z, w) in enumerate(((-3.3, .95, 1.7), (-1.9, 1.75, 1.5), (-.4, .8, 1.6), (2.0, 1.0, 1.8), (3.4, 1.75, 1.5), (3.5, .6, 1.2)))]
    turf[0]["children"][3:3] = sw
    for i, x in enumerate(np.linspace(-4.0, 4.0, 9)): turf.append(ball(f"ridge_sod{i}", R([x, yr(x, 0)-.10, 0]), [1.45, .36+.06*(i % 2), .95], TU_L if i % 2 else TU, blend=.14))
    turf.append(porch_cut)
    # eave logs that hold the sods, on hooks
    ze = [(x, yr(x, zw(x, EZ), 0)-.10, zw(x, EZ)+.045, .085) for x in np.linspace(1.18, 4.62, 6)]; zb = [(x, yr(x, zw(x, EZ), 0)-.10, -zw(x, EZ)-.045, .085) for x in np.linspace(0, 4.62, 7)]
    wood += [spl("eave_log", ze, WL, 0, mirror="x"), spl("eave_log_back", zb, WL, 0, mirror="x")]
    # smoke louvre on the ridge
    lx = -2.1; ly = yr(lx, 0); wood += [grp("louvre", [box("box", [0, .10, 0], [.80, .62, .62], W), box("slot", [0, .24, 0], [.62, .17, 2], G, mode="sub"), box("slot2", [0, .24, 0], [2, .17, .44], G, mode="sub"), box("mid", [0, .24, 0], [.07, .2, .5], WL)], at=[lx, ly, 0])]
    pt.append(grp("louvre_roof", [grp("turned", [shingles("slope", 1.08, .56, .40, p=.18, w=.22, t=.045)], at=[0, .36, 0])], at=[lx, ly, 0])); pt[-1]["children"] = [grp("both", pt[-1]["children"], mirror="z")]
    wood.append(box("louvre_ridge", [lx, ly+.80, 0], [1.16, .11, .13], WL, bevel=.15))
    # shields between the rakers
    sh, bo = [], []
    for i, (x, a, b) in enumerate(((1.845, "#a63a2b", "#e2d6b8"), (2.695, "#2f4a63", "#d2a13e"), (3.545, "#e2d6b8", "#a63a2b"))):
        z = zw(x)+.085; yaw = math.degrees(math.asin(x/Rw)); g = dict(at=R([x, .84, z]), rotate=[0, round(yaw, 2), 0], mirror="x")
        sh.append(grp(f"shield{i}", [cyl("board", [0, 0, 0], .335, .060, a, axis="z"), grp("quarters", [cyl("face", [0, 0, .004], .333, .066, b, axis="z"), grp("two", [box("q1", [.5, .5, 0], [1, 1, 1], b), box("q2", [-.5, -.5, 0], [1, 1, 1], b)], mode="intersect")]), box("cracks", [0, 0, 0], [.004, 2, 1], G, mode="seam", blend=.008, repeat=lin(5, 1, 1, .125))], **g))
        bo.append(grp(f"iron{i}", [cyl("rim", [0, 0, .005], .362, .085, IR, axis="z", round=.2), cyl("rim_in", [0, 0, .005], .318, 1, IR, axis="z", mode="sub"), cyl("flange", [0, 0, .038], .125, .03, IR, axis="z"), ball("boss", [0, 0, .045], [.19, .19, .15], IR)], **g))
    return ("Mass: a long house whose walls bow out like a ship (a block clipped by two huge upright cylinders) under a roof skin of two huge cylinders lying along the slopes, so that the ridge arches and the eaves bow. Cut: doorway, smoke eyes, louvre. "
            "Repeats: rakers (one of four, mirrored both ways), shingles, joints. Joints: staves and footing stones are seams. Added: thick sods with swells and tufts held by eave logs, porch with plaited door case, dragon heads, shields under the eaves.",
            tags("longhouse", ["viking house", "viking hall", "mead hall", "turf house", "great hall", "norse house"], "ground", {"Wood": {"material": "oak", "finish": ["carved"], "hollow": True}, "Turf": {"material": "turf", "hollow": True}, "Tile": {"material": "lumber", "condition": ["weathered"], "hollow": True}, "Stone": {"material": "granite"}, "Wood_shields": {"material": "lumber", "finish": ["painted"]}, "Metal": {"material": "iron", "hollow": True},
                 "Wood_door": {"material": "oak"}, "Metal_door": {"material": "iron"}}, style=["dragon"], setting=["town", "home", "farm"], sockets={"smoke": {"for": "smoke", "at": R([lx, ly+.24, 0]), "size": .5}},
                 parts={"door": {"layers": ["Wood_door", "Metal_door"], "joint": "hinge", "pivot": [-.47, 0, zf-.085], "axis": [0, 1, 0]}}),
            [L("Wood", wood, .75), L("Turf", turf, .95), L("Tile", pt, .85), L("Stone", stone, .9), L("Wood_shields", sh, .7), L("Metal", bo, .5, 1), L("Wood_door", dw, .75), L("Metal_door", di, .5, 1)])


# ---------------------------------------------------------------- Korean pavilion
def pavilion():
    ST, ST_D, W, W_D, FL, T, T_D, T_L = "#a7a49b", "#7b7871", "#93392a", "#5f241b", "#9a6440", "#565b60", "#3f4347", "#737a7f"; GR, GR_D, BLU, CRM, YL, RED = "#3d8068", "#2a5a4a", "#355f8c", "#e6dcc0", "#d3a13c", "#b8402e"
    P, YF = 1.30, .62; YE, D, H, LIFT = 3.06, 2.30, 1.42, .40
    sag = .19; zc, yc, RS = _arc(D, H, sag); k0 = RS*RS-(D-zc)**2; ax = RS*D/math.sqrt(k0-(math.sqrt(k0)-LIFT)**2)        # ellipsoid: x half axis for the lift at the corners
    ysurf = lambda x, z, g=0: YE+yc-math.sqrt(max(0, (RS+g)**2*(1-x*x/(ax+g)**2)-(z-zc)**2))
    ell = lambda n, g, c, **k: ball(n, [0, YE+yc, zc], [2*(ax+g), 2*(RS+g), 2*(RS+g)], c, **k)
    OUT = .13; Rp = D*D/(2*OUT); swing = lambda c, z=D-OUT+.13: cyl("swing", [0, 3, z-OUT+Rp], Rp, 9, c, mode="sub")                               # eaves swing out at the corners
    zeave = lambda x, z=D: z-OUT+x*x/(2*Rp)
    q = 20/math.sqrt(2); hip = lambda c: box("hip_clip", [0, 0, q], [20, 40, 20], c, mode="intersect", rotate=[0, 45, 0])
    ext = lambda c, z=D: grp("extent", [box("b", [0, YE, 2], [8, 6, 4], c), cyl("swing", [0, YE, z-OUT+Rp], Rp, 9, c, mode="sub")], mode="intersect")
    nroll = 17; pit = 2*(D+.02)/nroll
    # eave curve: a circle in a tilted plane (it lifts and swings out together)
    def eave_ring(n, kids, y0, z0, dirz, lift, step):
        """Copies along the eave: at the middle (y0, z0), rising by `lift` at x = D, every copy square to the plane whose normal is `dirz` degrees below +z."""
        Re = (D*D+lift*lift)/(2*lift); m = round(2*math.pi*Re/step)
        return grp(n, [grp("ring", [grp("row", kids(Re, m), at=[0, Re, 0]), box("near", [0, 0, 0], [2*D+.5, 3, 3], T, mode="intersect")], at=[0, y0, z0], rotate=[dirz, 0, 0])])
    lift = lambda zf, g, tilt: (ysurf(1.75, zf(1.75), g)-ysurf(0, zf(0), g))*(D/1.75)**2/cosd(tilt); ye0 = ysurf(0, zeave(0)); disc = lambda Re, m: [cyl("disc", [0, 0, 0], .082, .10, T_L, axis="z", repeat=rad(m, Re, "y")), cyl("boss", [0, 0, .05], .040, .035, T, axis="z", repeat=rad(m, Re, "y"))]
    tile_side = [grp("shell", [ell("low", .085, T_D), ell("up", 0, T_D, mode="sub"), box("courses", [0, YE+1, 1.2], [9, 6, .006], "#2c3034", mode="seam", blend=.030, repeat=lin(1, 1, 8, 0, 0, .29)), ext(T_D), hip(T_D)]),
                 grp("rolls", [box("slabs", [0, YE+1, 1.5], [pit*.46, 5, 4], T, repeat=lin(nroll, 1, 1, pit)), ell("top", .02, T, mode="intersect"), ell("under", -.062, T, mode="sub"), box("courses", [0, YE+1, 1.2], [9, 6, .006], T_D, mode="seam", blend=.024, repeat=lin(1, 1, 8, 0, 0, .29)), ext(T), hip(T)]),
                 grp("ends", [eave_ring("discs", disc, ye0+.005, zeave(0)+.012, 18, lift(zeave, 0, 18), pit), hip(T)])]
    # hip ridges along the diagonal
    r2 = math.sqrt(2); ds = np.linspace(.10, D+.02, 9); hp = [(ysurf(t, t)+.045, t*r2) for t in ds]
    ridge = grp("hips", [grp("hip", [grp("wall", [spl("sweep", [(0, y, z, .125) for y, z in hp], T_L), box("faces", [0, 4, 2], [.15, 6, 8], T_L, mode="intersect")]), spl("line", [(0, y+.035, z, .101) for y, z in hp], T_D, 0) if 0 else spl("cap", [(0, y+.120, z, .070) for y, z in hp], T),
                                     cyl("end", [0, hp[-1][0]+.045, hp[-1][1]+.02], .135, .09, T, axis="z", round=.15), cyl("end_boss", [0, hp[-1][0]+.045, hp[-1][1]+.075], .070, .04, T_L, axis="z", round=.4), box("horn", [0, hp[-1][0]+.20, hp[-1][1]-.04], [.13, .20, .16], T, rotate=[24, 0, 0], round=.2)], rotate=[0, 45, 0])], mirror="xz")
    ya = ysurf(0, 0); knob = lathe("finial", [0, ya, 0], [[.34, -.12], [.34, .04], [.27, .06], [.27, .13], [.16, .15], [.12, .20], [.20, .26], [.245, .34], [.20, .43], [.10, .48], [.13, .53], [.145, .58], [.10, .65], [.045, .70], [.05, .74], [.01, .80]], T_L)
    both = lambda n, kids: [grp(n+"_fb", kids, mirror="z"), grp(n+"_lr", [grp("turned", kids, rotate=[0, 90, 0])], mirror="x")]
    tile = [*both("slope", tile_side), ridge, knob]
    # under the eaves: boards and two rows of round rafters with green ends
    a_r = 17; zr = 1.80; yr0 = ysurf(0, zr, .13)-.045
    raf = lambda Re, m: [cyl("pole", [0, 0, -.42], .052, 1.30, RED, axis="z", repeat=rad(m, Re, "y")), cyl("tip", [0, 0, .235], .056, .06, GR, axis="z", repeat=rad(m, Re, "y")), cyl("tip_eye", [0, 0, .268], .026, .02, CRM, axis="z", repeat=rad(m, Re, "y"))]
    under = [grp("boards", [ell("low", .125, CRM), ell("up", .075, CRM, mode="sub"), ext(CRM, D-.05), hip(CRM)]), grp("rafters", [eave_ring("poles", raf, yr0, zr, a_r, lift(lambda x: zr+x*x/(2*Rp), .13, a_r), .215), hip(RED)]),
             grp("eave_board", [ell("low", .150, GR_D), ell("up", .06, GR_D, mode="sub"), grp("strip", [box("b", [0, YE, 2], [8, 6, 4], GR_D), cyl("so", [0, YE, D-.05-OUT+Rp], Rp, 9, GR_D, mode="sub"), cyl("si", [0, YE, D-.13-OUT+Rp], Rp, 8.9, GR_D, mode="intersect")], mode="intersect"), hip(GR_D)])]
    # frame
    YB = 2.80; beam = [box("beam", [0, YB, P], [2*P+.62, .20, .15], GR, bevel=.10), *[box(f"stripe{i}", [x, YB, P], [w, .212, .162], c, mirror="x") for i, (x, w, c) in enumerate(((1.02, .055, CRM), (.955, .075, RED), (.89, .055, YL), (.80, .125, BLU), (.71, .055, CRM)))],
                       box("low_beam", [0, YB-.30, P], [2*P, .11, .11], GR_D), box("slats", [0, YB-.17, P], [.06, .17, .07], RED, repeat=lin(9, 1, 1, .26)),
                       grp("flower_board", [cyl("petal", [0, 0, 0], .085, .07, c0, axis="z") if 0 else cyl("lotus", [0, YB+.17, P], .115, .08, RED, axis="z"), cyl("lotus_eye", [0, YB+.17, P], .05, .10, YL, axis="z"), box("leaf", [.13, YB+.14, P], [.17, .10, .07], GR_D, mirror="x", round=.4)], at=[0, 0, 0], repeat=None),
                       cyl("purlin", [0, YB+.36, P], .095, 2*P+.70, GR, axis="x"), box("purlin_band", [0, YB+.36, P], [.09, .20, .20], CRM, mirror="x", repeat=None)]
    beam[-1] = cyl("purlin_band", [.78, YB+.36, P], .101, .10, YL, axis="x", mirror="x")
    # winged bracket on every pillar: two arms crossing, curled undersides
    arm = lambda y, l, h, c: grp("arm", [box("bar", [0, y, 0], [.12, h, 2*l], c, bevel=.06), cyl("bite", [0, y-h*.62, l-.03], h*.78, 1, c, axis="x", mode="sub", mirror="z"), cyl("tip", [0, y+h*.18, l-.015], h*.30, .13, YL, axis="x", mirror="z")])
    brk = [grp("bracket", [grp("a", [arm(YB+.02, .52, .20, GR_D), arm(YB+.17, .68, .17, BLU)]), grp("b", [arm(YB+.02, .52, .20, GR_D), arm(YB+.17, .68, .17, BLU)], rotate=[0, 90, 0]), box("block", [0, YB+.27, 0], [.30, .13, .30], RED, cone=-.0 or 0)], at=[P, 0, P], mirror="xz")]
    pil = [lathe("pillar", [P, 0, P], cr([(.135, YF-.02), (.146, 1.2), (.142, 1.9), (.128, YB+.12)], 10), W, mirror="xz"), cyl("pillar_band", [P, YB-.16, P], .149, .10, CRM, mirror="xz"), cyl("pillar_band2", [P, YB-.27, P], .150, .10, GR, mirror="xz")]
    # floor on short posts
    FX = 1.62; floor = [box("deck", [0, YF-.05, 0], [2*FX, .10, 2*FX], FL), box("deck_joints", [0, YF, 0], [.006, .08, 2*FX-.30], W_D, mode="seam", blend=.022, repeat=lin(12, 1, 1, .245)), box("deck_frame", [0, YF, 0], [2*FX-.28, 1, 2*FX-.28], W_D, mode="seam", blend=.022)]
    floor = [grp("floor", floor), box("skirting", [0, YF-.16, FX-.07], [2*FX-.06, .15, .10], W, mirror="z"), box("skirting2", [FX-.07, YF-.16, 0], [.10, .15, 2*FX-.06], W, mirror="x")]
    # railing: three full sides, the front open in the middle
    RZ = FX-.09; YT = YF+.47
    def rail(n, l, x):          # centred at x, length l
        m = max(2, round(l/.40)); s = l/m
        return grp(n, [cyl("hand", [x, YT, 0], .045, l+.10, W, axis="x"), box("mid", [x, YF+.29, 0], [l, .055, .06], W), box("foot", [x, YF+.035, 0], [l, .07, .08], W), box("posts", [x, YF+.17, 0], [.065, .30, .075], W, repeat=lin(m+1, 1, 1, s)),
                       box("panel", [x, YF+.165, 0], [l, .20, .030], GR), grp("eyes", [box("slot", [0, 0, 0], [s*.52, .085, 1], GR_D, round=.9)], at=[x, YF+.165, 0], repeat=lin(m, 1, 1, s), mode="sub"),
                       grp("cups", [lathe("lotus_cup", [0, 0, 0], [[.022, YF+.31], [.026, YF+.35], [.060, YT-.055], [.066, YT-.03]], YL)], at=[x, 0, 0], repeat=lin(m+1, 1, 1, s))])
    # the slots must not eat the rails: panel and slots in a group of their own
    def rail2(n, l, x): g = rail(n, l, x); k = g["children"]; g["children"] = [grp("panel", [k[4], k[5]]), *k[:4], k[6]]; return g
    rails = [grp("rail_back", [rail2("r", 2*RZ, 0)], at=[0, 0, -RZ]), grp("rail_sides", [grp("t", [rail2("r", 2*RZ, 0)], at=[RZ, 0, 0], rotate=[0, 90, 0])], mirror="x"), grp("rail_front", [grp("t", [rail2("r", .92, RZ-.46)], at=[0, 0, RZ])], mirror="x")]
    # stone: terrace, footings, steps
    TX = 2.02; stone = [grp("terrace", [box("slab", [0, .11, 0], [2*TX, .22, 2*TX], ST), box("cope_line", [0, .15, 0], [9, .006, 9], "#5f5c56", mode="seam", blend=.024), box("jx", [0, .06, 0], [.012, .18, 9], "#5f5c56", mode="seam", blend=.024, repeat=lin(5, 1, 1, .78)), box("jz", [0, .06, 0], [9, .18, .012], "#5f5c56", mode="seam", blend=.024, repeat=lin(1, 1, 5, 0, 0, .78)),
                                        box("top_ring", [0, .22, 0], [2*TX-.62, .2, 2*TX-.62], "#5f5c56", mode="seam", blend=.024)]),
                         grp("footing", [box("base", [P, .25, P], [.44, .10, .44], ST_D, bevel=.2), lathe("drum", [P, 0, P], [[.20, .28], [.215, .36], [.19, .46], [.165, .54]], ST)], mirror="xz"), grp("mid_footing", [box("m", [P, .36, 0], [.24, .34, .24], ST, cone=.15, mirror="x"), box("m2", [0, .36, -P], [.24, .34, .24], ST, cone=.15)]),
                         box("step1", [0, .055, TX+.20], [1.35, .11, .46], ST, bevel=.15), box("step2", [0, .33, FX+.17], [1.10, .24, .36], ST, bevel=.12)]
    beams = both("beams", [b for b in beam])
    return ("Mass: a pyramid roof whose four slopes are shells of a huge ellipsoid, so that every eave rises and swings out to its corners; four swelling pillars; a deck over a stone terrace. Cut: rail slots, bracket undersides. "
            "Repeats: tile rolls (one slab), eave discs and rafters (rings in a tilted plane that follows the lifted eave), slats, rail posts. Joints: floor boards and terrace stones are seams. Symmetry: slopes, beams and brackets mirrored in x and z; the front railing is open for the steps. Added: hip ridges with end tiles, jar finial, painted bands.",
            tags("pavilion", ["gazebo", "korean pavilion", "garden house", "summer house", "jeongja", "shelter"], "ground", {"Stone": {"material": "granite"}, "Wood": {"material": "pine", "finish": ["painted"]}, "Tile": {"material": "roof_tile", "hollow": True}}, setting=["garden", "palace"]),
            [L("Stone", stone, .9), L("Wood", [*both("under", under), *beams, *brk, *pil, *floor, *rails], .7), L("Tile", tile, .7)])


C, N_ = "celtic/props/", "norse/architecture/buildings"
TYPES = {"bagpipes": C+"instruments", "spinning_wheel": C+"workshop", "sled_chair": "norse/props/vehicles", "church_stave": N_, "longhouse": N_, "pavilion": "korean/architecture/buildings"}
if __name__ == "__main__":
    memo = ROOT / "_scratch/he17/numbers.json"; memo.parent.mkdir(parents=True, exist_ok=True)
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
