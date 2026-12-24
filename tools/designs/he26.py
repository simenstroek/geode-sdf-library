"""Batch he26: welcome figure, Catrina, reed boat, market canoe, seated Buddha, palace gate.  python tools/designs/he26.py [type ...]"""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L, _arc
from he01 import Field, view, drape, spl, R, curve
from he04 import paint, stroke, ovoid, eye, brow, inflate
from he16 import up
from kr03 import cr
import people as pp
from people import rod, basis, put, V, unit, SDF, Coat, Tube, Person, T
FR = view([0, 0, 0]); BKV = view([0, 0, 0], 180)
sq = lambda v: math.sqrt(max(0, v))
sn, cs = lambda a: math.sin(math.radians(a)), lambda a: math.cos(math.radians(a))
def fine(n, shapes, f=4, **k): return grp(n, up(shapes, f), size=1/f, **k)
def zf(F): return lambda x, y: float(F.hit(*FR(x, y))[0][2])


# ---------------------------------------------------------------- seated Buddha
def statue_buddha_seated():
    G, GD, GL = "#8f8d84", "#5c5a54", "#9d9b91"; YT = .84
    # figure, seat at y 0
    body = [ball("waist", [0, .40, -.02], [.56, .56, .42], G), ball("chest", [0, .66, -.01], [.70, .50, .44], G, blend=.09), spl("shoulders", [(-.33, .775, -.03, .115), (-.16, .86, -.03, .115), (0, .895, -.03, .11), (.16, .86, -.03, .115), (.33, .775, -.03, .115)], G, .06),
            ball("pec", [.135, .665, .13], [.30, .24, .16], G, blend=.06, mirror="x")]
    Lr = Tube([(-.13, .17, -.02, .175), (-.36, .175, .12, .170), (-.60, .140, .27, .135), (-.46, .135, .43, .120), (-.18, .155, .49, .112), (.10, .185, .47, .088)], ref=(0, 1, 0))
    Ll = Tube([(.13, .17, -.02, .175), (.36, .175, .12, .170), (.60, .140, .27, .135), (.46, .120, .42, .118), (.20, .100, .46, .105), (.0, .09, .44, .09)], ref=(0, 1, 0))
    lap = [Lr.shape("leg_right", G), Ll.shape("leg_left", G, .02), ball("lap", [0, .10, .16], [.78, .26, .60], G, blend=.05), box("sole", [.155, .245, .455], [.26, .10, .13], G, round=.9, rotate=[-20, 12, 8], blend=.02)]
    aR = Tube([(-.375, .765, -.03, .112), (-.455, .60, -.03, .098), (-.485, .44, .03, .084), (-.465, .37, .20, .074), (-.435, .345, .375, .056)])
    aL = Tube([(.375, .765, -.03, .122), (.465, .60, -.04, .112), (.490, .43, .02, .100), (.36, .335, .20, .088), (.215, .305, .325, .060)])
    armR, armL = aR.shape("arm_right", G, .04), aL.shape("arm_left", G, .04)
    # hands: the right one over the shin, fingers to the ground; the left palm up in the lap
    hR = [ball("hand", [-.432, .315, .455], [.125, .10, .16], G, blend=.03)]+[spl(f"finger{i}", [(-.480+.032*i, .325, .49, .021), (-.480+.032*i, .285, .565, .020), (-.478+.031*i, .185-.02*(i in (1, 2)), .590, .017), (-.476+.030*i, .125-.03*(i in (1, 2)), .580, .013)], G, .004) for i in range(4)]+[spl("thumb", [(-.375, .31, .45, .024), (-.350, .275, .52, .021), (-.345, .225, .555, .015)], G, .008)]
    hL = [ball("palm", [.08, .315, .40], [.25, .065, .150], G, blend=.02, rotate=[8, 14, 4])]+[spl(f"lfinger{i}", [(.02, .325, .365+.031*i, .020), (-.06, .335, .372+.031*i, .0185), (-.125+.014*abs(i-1.3), .345, .385+.028*i, .014)], G, .004) for i in range(4)]+[spl("lthumb", [(.13, .335, .43, .024), (.09, .365, .468, .020), (.035, .372, .475, .015)], G, .008)]
    # robe: the torso a little larger, cut off along a slanting line: right shoulder bare
    nb = unit(V(-.60, .80, 0)); robe_s = inflate(body, .020, G); RF = Field(robe_s)
    robe = grp("robe", [*robe_s, put("bare", basis(nb, (0, 0, 1)), V(-.055, .70, 0)+nb, [box("bare", [0, 0, 0], [4, 2, 4], G)], mode="sub")])
    line = lambda d, xs, sag: [(x, .70+.75*(x+.055)-d-sag*(1-((x-xs[0])/(xs[-1]-xs[0])*2-1)**2)) for x in xs]
    r5 = [.013, .018, .020, .020, .018, .013]; hx = np.linspace(-.285, .185, 7)
    hem = [drape(RF, "hem", FR, line(.012, hx, 0), .020, G, rise=.016, mirror=None, taper=False), drape(RF, "hem_back", BKV, [(-x, y) for x, y in line(.012, hx, 0)], .020, G, rise=.016, mirror=None, taper=False)]
    folds = [drape(RF, f"fold{i}", FR, line(.062+.066*i, np.linspace(-.29+.012*i, .245+.012*i, 6), .022+.012*i), r5, GD, sink=.015, mirror=None) for i in range(5)]
    folds += [drape(RF, f"bfold{i}", BKV, [(-x, y) for x, y in line(.075+.095*i, np.linspace(-.27, .24, 6), .03+.015*i)], r5, GD, sink=.014, mirror=None) for i in range(3)]
    sleeve = [aL.ring(f"sleeve{i}", u, .017, GD, -110, 130, lift=.004, slant=.05, fade=True, mode="sub") for i, u in enumerate((.16, .29, .42, .54, .66, .78))]+[aL.cuff("cuff", .93, .05, .020, G, bore=.062, dark=GD)]
    legf = [t.ring(f"{n}{i}", u, .017, GD, a, a+180, lift=.004, slant=.03, fade=True, mode="sub") for n, t, a in (("rl", Lr, -75), ("ll", Ll, -105)) for i, u in enumerate((.20, .31, .42, .56, .67, .78))]
    fan = grp("fan", [S("cylinder", "cloth", [0, .025, .40], [.74, .07, .62], G, round=.5), box("pleat", [0, .065, .40], [.030, .035, .60], GD, mode="sub", round=.5, repeat=rad(22, .32)), S("cylinder", "ripple", [0, .06, .40], [.46, .05, .36], G, round=.6)])
    # head
    hd = [ball("cranium", [0, 1.170, -.015], [.330, .370, .365], G), ball("face", [0, 1.105, .055], [.300, .370, .275], G, blend=.05), ball("jaw", [0, 1.015, .075], [.225, .165, .205], G, blend=.05), ball("cheek", [.078, 1.075, .125], [.130, .120, .105], G, blend=.035, mirror="x"),
          ball("socket", [.068, 1.142, .222], [.120, .058, .075], G, mode="sub", blend=.025, mirror="x"), ball("chin", [0, .975, .145], [.095, .065, .07], G, blend=.03)]
    HF = Field(hd); z = zf(HF)
    face = [spl("nose", [(0, 1.165, z(0, 1.165)-.006, .012), (0, 1.12, z(0, 1.12)+.006, .016), (0, 1.075, z(0, 1.075)+.014, .021)], G, .012), ball("wing", [.021, 1.070, z(0, 1.07)+.006], [.030, .026, .034], G, blend=.008, mirror="x"),
            drape(HF, "brow", FR, [(.012, 1.160), (.045, 1.180), (.085, 1.180), (.122, 1.155)], [.011, .013, .012, .010], G, rise=.007, blend=.004),
            ball("lid", [.066, 1.132, z(.066, 1.132)-.010], [.094, .050, .056], G, blend=.004, mirror="x"), ball("urna", [0, 1.205, z(0, 1.205)], [.026, .026, .016], G),
            spl("upper_lip", [(0, 1.034, z(0, 1.034)+.003, .0125), (.022, 1.037, z(.022, 1.037)+.001, .0120), (.048, 1.031, z(.048, 1.031)-.004, .010)], G, .004, mirror="x"), spl("lower_lip", [(0, 1.011, z(0, 1.011)+.002, .0145), (.026, 1.013, z(.026, 1.013)-.001, .0125), (.044, 1.024, z(.044, 1.024)-.005, .010)], G, .004, mirror="x")]
    H2 = Field(hd+face); fv = [drape(H2, "slit", FR, [(.022, 1.122), (.045, 1.117), (.070, 1.116), (.092, 1.121), (.112, 1.130)], [.004, .0055, .006, .0055, .004], GD, sink=.006), drape(H2, "mouth", FR, [(0, 1.0235), (.025, 1.0235), (.054, 1.031)], [.005, .005, .004], GD, sink=.006)]
    for q in fv: q.pop("mode")
    face.append(fine("lines", fv, mode="sub"))
    ears = [grp("ear", [spl("shell", [(.158, 1.175, -.005, .026), (.170, 1.13, .0, .030), (.164, 1.07, .010, .024), (.158, 1.00, .018, .023), (.154, .965, .02, .018)], G), ball("bowl", [.192, 1.135, .010], [.03, .085, .040], GD, mode="sub"), ball("lobe_hole", [.178, 1.005, .02], [.05, .05, .020], GD, mode="sub")], mirror="x")]
    hy, hz = 1.185, -.020
    curls = [ball(f"curls{i}", [0, hy+.198*sn(a), hz], [.049]*3, G, repeat=rad(m, .180*cs(a))) for i, (a, m) in enumerate(((-26, 22), (-9, 24), (8, 24), (25, 22), (42, 18), (59, 12)))]
    curls += [ball(f"top_curls{i}", [0, 1.375+.075*sn(a), -.03], [.047]*3, G, repeat=rad(m, .092*cs(a))) for i, (a, m) in enumerate(((5, 12), (38, 8)))]
    hair = grp("hair", [ball("cap", [0, hy, hz], [.362, .398, .372], G), ball("ushnisha", [0, 1.375, -.03], [.185, .165, .185], G, blend=.02), *curls, ball("top", [0, 1.452, -.03], [.055, .045, .055], G), ball("face_cut", [0, 1.065, .175], [.330, .385, .36], G, mode="sub"), box("ear_cut", [.17, 1.10, .035], [.10, .20, .085], G, mode="sub", mirror="x"), box("nape", [0, .60, 0], [1, .95, 1], G, mode="sub")])
    neck = [cyl("neck", [0, .95, .005], .098, .18, G, blend=.02), *[S("cylinder", f"neck_line{i}", [0, y, .005], [.5, .006, .5], GD, mode="seam", blend=.010) for i, y in enumerate((.925, .955, .985))]]
    fig = grp("Figure", [grp("lap", [*lap, *legf]), fan, grp("trunk", [*body, *neck]), robe, *hem, *folds, grp("arm_l", [armL, *sleeve]), armR, *hR, *hL, grp("Head", [*hd, *face]), hair, *ears], at=[0, YT-.01, .06])
    # halo: a pointed slab behind, rings and flames in relief
    zs, th = -.40, .17; zt = zs+th/2; hy_ = YT+1.16
    out = lambda d, nm="outline", **k: grp(nm, [S("cylinder", "low", [0, YT+.80, 0], [1.56-2*d, 9, 1.90-2*d], G, axis="z"), S("cylinder", "tip", [0, YT+1.30, 0], [1.02-2*d, 9, 1.66-2*d], G, axis="z", blend=.10)], **k)
    fl = []
    for i, a in enumerate((8, 27, 46, 65, 84)):     # flame tongues along the rim, right half mirrored
        p = V(.66*cs(a)*(1-.12*sn(a)), YT+.86+.93*sn(a)*(1+.06*sn(a)), 0); t, o = V(-sn(a), cs(a), 0), V(cs(a), sn(a), 0)
        for n, q in ((f"flame{i}", ((-.16, -.02, .020), (-.05, .05, .046), (.06, .01, .036), (.15, .05, .014))), (f"tongue{i}", ((-.14, -.10, .014), (-.02, -.055, .026), (.10, -.085, .012)))):
            fl.append(spl(n, [(*(p+t*u+o*v)[:2], zt, r) for u, v, r in q], G, 0, mirror="x"))
    ringz = lambda n, y, ro, w, d, c=G: grp(n, [cyl("o", [0, y, zt], ro, d, c, axis="z", round=.2), cyl("i", [0, y, zt], ro-w, 1, c, axis="z", mode="sub")])
    slab = grp("slab", [out(0), box("thick", [0, YT+.9, zs], [4, 4, th], G, mode="intersect"), box("below", [0, YT-1.06, 0], [4, 2, 4], G, mode="sub"), grp("field", [out(.20), box("deep", [0, YT+.9, zt], [4, 4, .07], G, mode="intersect")], mode="sub")])
    halo = grp("Halo", [slab, *fl, ringz("rim1", hy_, .44, .035, .05), ringz("rim2", hy_, .235, .022, .05), grp("petals", [ball("petal", [0, 0, 0], [.135, .165, .07], G, repeat={"radial": 12, "radius": .325, "axis": "z"})], at=[0, hy_, zt-.02]),
                        grp("back", [out(.10), box("skin", [0, YT+.9, zs-th/2], [4, 4, .01], G, mode="intersect")], mode="seam", blend=.014),
                        box("crack", [.52, YT+1.30, zs], [.75, .004, 1], GD, mode="seam", blend=.013, rotate=[0, 0, 38]), box("chip", [.50, YT+1.78, zs], [.36, .26, 1], GL, mode="sub", rotate=[14, 10, 42]), box("chip2", [-.80, YT+.50, zs+.10], [.12, .25, .3], GL, mode="sub", rotate=[20, 30, 12])])
    # throne
    octa = lambda n, y0, y1, r, c=G, **k: S("polygon", n, [0, (y0+y1)/2, 0], [2*r, y1-y0, 2*r], c, points=8, rotate=[0, 22.5, 0], **k)
    petals = lambda n, y, r, m, sz, tilt, turn=0: grp(n, [grp("p", [ball("petal", [0, 0, 0], sz, G, rotate=[tilt, 0, 0]), ball("bead", [0, 0, sz[2]*.42], [sz[0]*.42, sz[1]*.46, sz[2]*.5], G, rotate=[tilt, 0, 0])], at=[0, y, 0], repeat=rad(m, r))], rotate=[0, turn, 0])
    throne = grp("Throne", [grp("plinth", [octa("p1", 0, .13, 1.02), octa("p2", .12, .21, .93), box("chip", [.60, .12, .80], [.30, .16, .20], GL, rotate=[28, 34, 10], mode="sub"), box("chip2", [-.98, .13, .28], [.20, .13, .34], GL, mode="sub", rotate=[10, 20, 35])]),
              grp("low_lotus", [lathe("low", [0, 0, 0], cr([(.86, .20), (.83, .27), (.70, .34), (.62, .37)], 10), G), petals("petals_low", .262, .76, 12, [.38, .13, .40], 26)]),
              grp("drum", [octa("mid", .35, .57, .60), box("panel", [0, .46, 0], [.30, .13, .05], GD, mode="sub", round=.2, repeat=rad(8, .555)), octa("ring", .355, .395, .645)]),
              grp("up_lotus", [lathe("cup", [0, 0, 0], cr([(.60, .55), (.72, .60), (.84, .70), (.87, .80)], 10), G), petals("petals_back", .725, .815, 12, [.36, .30, .13], 24, 15), petals("petals_up", .680, .815, 12, [.37, .33, .17], 26), cyl("seat", [0, .81, 0], .855, .07, G, round=.3)]),
              box("wear", [.86, .74, .42], [.20, .20, .25], GL, mode="sub", rotate=[20, 40, 25])])
    about = ("Mass: a cross-legged figure of blended masses on an eight-sided plinth, waisted throne between two rings of lotus petals, a pointed halo slab behind. Cut: robe folds that run in parallel curves from the left shoulder, eyelid slits, mouth, neck lines, sunk field of the halo, panels of the drum, worn chips and one crack. "
             "Repeats: lotus petals, hair curls (rings of balls), halo petals, pleats of the cloth fan. Joints: figure, halo and throne are separate blocks that overlap. Mirror: halo and face in x; the pose is not symmetric (right hand touches the earth, left lies in the lap, right shoulder bare).")
    return about, T("statue", ["buddha", "stone buddha", "seated buddha", "temple statue", "shrine statue"], {"Stone": {"material": "granite", "finish": ["carved"], "condition": ["weathered"]}}, depicts="buddha", setting=["shrine"], style=["sacred_buddhist"]), [L("Stone", [grp("Statue", [throne, halo, fig], size=.90)], .92)]


# ---------------------------------------------------------------- welcome figure
def beam(n, a, b, w, h, c, up_=(0, 1, 0), over=0, **k):
    """A squared, chamfered timber from a to b: w wide, h along `up_`."""
    a, b = V(a), V(b); d = unit(b-a); a, b = a-d*over, b+d*over
    return put(n, basis(d, up_), (a+b)/2, [box(n, [0, 0, 0], [w, float(np.linalg.norm(b-a)), h], c, bevel=k.pop("bevel", .32))], **k)
def adze(n, y0, y1, r, m, c, step=.115, d=.30, deep=.013):
    """Rows of shallow scoops round an upright log."""
    N = max(2, round((y1-y0)/step)); return grp(n, [grp("a", [ball("scoop", [0, 0, 0], [2*math.pi*r/m*1.15, step*1.35, d], c, repeat=rad(m, r+d/2-deep))], at=[0, (y0+y1)/2, 0], repeat=lin(1, N, 1, 0, step, 0))], mode="sub")
def post_welcome():
    W, WD, WL, BL, RD = "#94694a", "#53382a", "#ac8159", "#2d2a28", "#8b3a2c"; RL = .46
    ends = lambda n, y, r, k, x=0, z=0: [cyl(f"{n}{i}", [x, y, z], r*(i+1)/(k+.6), .04, WD, mode="seam", blend=.009) for i in range(k)]
    Yb = .44; base = grp("Base", [cyl("log", [0, Yb/2, 0], .64, Yb, W, round=.05), adze("adze", .13, .30, .64, 17, W, .16, .5, .018), *ends("year_ring", Yb, .62, 4), cyl("band", [0, Yb-.075, 0], .637, .07, BL),
                          *[box(f"check{i}", [math.sin(a)*.62, .2, math.cos(a)*.62], [.020, h, .22], WD, mode="sub", rotate=[0, math.degrees(a), 2]) for i, (a, h) in enumerate(((.35, .55), (1.5, .40), (2.9, .6), (4.4, .45), (5.6, .30)))]])
    # one log from the feet to the shoulders; legs, waist and neck are cut into it
    log = [cyl("log", [0, 1.52, 0], RL, 2.26, W, round=.04)]
    legs = [ball("thigh", [.225, 1.28, .20], [.40, .66, .62], W, blend=.04, mirror="x"), ball("knee", [.225, 1.03, .33], [.30, .30, .34], W, blend=.04, mirror="x"), ball("calf", [.225, .76, .19], [.32, .46, .46], W, blend=.04, mirror="x"),
            box("slot", [0, .93, .36], [.115, 1.02, .60], WD, mode="sub", round=.1), cyl("side_bite", [.60, .92, .02], .22, 2, W, axis="z", mode="sub", mirror="x", blend=.02), box("ankle_cut", [.225, .635, .52], [.50, .09, .50], W, mode="sub", rotate=[24, 0, 0], mirror="x")]
    trunk = grp("trunk", [*log, adze("adze_t", .62, 2.42, RL, 13, W, .165, .5, .016), ball("belly", [0, 1.86, .14], [.76, .62, .74], W, blend=.05), box("chest_plane", [0, 2.36, .10], [.86, .54, .80], W, bevel=.35, blend=.03), box("under_chest", [0, 2.055, .56], [1.2, .09, .30], WD, mode="sub", rotate=[-28, 0, 0]), *legs,
                          *[box(f"grain{i}", [math.sin(a)*RL, y, math.cos(a)*RL], [.016, h, d], WD, mode="sub", rotate=[0, math.degrees(a), t]) for i, (a, y, h, d, t) in enumerate(((3.05, 1.7, 1.9, .24, 1), (2.3, 1.3, 1.1, .12, -1), (3.9, 2.0, 1.0, .12, 1), (1.45, 1.75, .6, .10, 2), (4.75, 1.6, .7, .10, -2), (.30, 1.86, .50, .12, 1)))]])
    foot = grp("foot", [box("block", [.235, .50, .36], [.31, .20, .56], W, bevel=.2), box("slope", [.235, .69, .58], [.5, .22, .60], W, mode="sub", rotate=[18, 0, 0]), box("toes", [.235, .52, .62], [.024, .20, .18], WD, mode="sub", repeat=lin(3, 1, 1, .078))], mirror="x")
    skin = [box("chest_plane", [0, 2.36, .10], [.86, .54, .80], W)]
    ov = lambda n, w, h, c, y=2.35: ovoid(n, [0, y, .50], w, h, c, .5)
    crest = [paint("crest_black", skin, [ov("a", .46, .30, BL), spl("wing", [(.27, 2.24, .5, .020), (.335, 2.30, .5, .034), (.345, 2.40, .5, .038), (.29, 2.48, .5, .022)], BL, mirror="x")], BL, .012), paint("crest_wood", skin, [ov("b", .34, .20, WL)], WL, .019), paint("crest_red", skin, [ov("c", .19, .11, RD)], RD, .026)]
    # apron in low relief, a belt of twisted bark
    apron = grp("apron", [cyl("cloth", [0, 1.40, .07], RL+.09, .50, W), box("width", [0, 1.4, .5], [.50, 2, .9], W, mode="intersect"), box("strands", [0, 1.32, .60], [.022, .40, .10], WD, mode="sub", repeat=lin(6, 1, 1, .072)), box("top_line", [0, 1.55, .6], [1, .012, .4], WD, mode="seam", blend=.016)])
    belt = [S("cylinder", "belt", [0, 1.655, .03], [1.0, .10, 1.02], BL, round=.3), S("cylinder", "belt_line", [0, 1.655, .03], [1.015, .034, 1.035], RD)]
    # arms: separate squared timbers pegged to the shoulders, held out and forward, palms up
    s0, el, wr = V(.44, 2.42, .02), V(.96, 2.10, .14), V(1.36, 2.24, .56); d = unit(wr-el); hu = np.cross(unit(np.cross(d, V(0, 1, 0))), d)
    hand = put("hand", basis(d, hu), wr+d*.17, [box("palm", [0, 0, 0], [.31, .32, .12], W, bevel=.3), box("fingers", [0, .27, -.004], [.31, .34, .09], W, bevel=.3), box("curl", [0, .41, .034], [.30, .08, .11], W, bevel=.3, rotate=[-24, 0, 0]), box("gaps", [0, .31, 0], [.022, .34, .4], WD, mode="sub", repeat=lin(3, 1, 1, .077)), box("thumb", [-.19, .07, .03], [.10, .27, .10], W, bevel=.3, rotate=[0, 0, 32])])
    dz = unit(np.cross(unit(el-s0), V(0, 1, 0))); peg = lambda n, p, z0: [cyl(n, R(p), .058, z0, WL, axis="z", round=.08), cyl(n+"_ring", R(p), .030, z0+.004, WD, axis="z")]
    arm = grp("arms", [beam("upper", s0, el, .29, .30, W, over=.06), beam("fore", el, wr, .26, .25, W, over=.09), beam("band", el+(wr-el)*.66, el+(wr-el)*.80, .285, .275, BL), hand, *peg("peg", (.52, 2.385, .03), .42), *peg("elbow_peg", el+V(0, .005, -.005), .40)], mirror="x")
    # head: the same log, a face cut into it
    hm = [cyl("head_log", [0, 3.02, 0], .475, .94, W, round=.10), ball("socket", [.200, 3.130, .475], [.40, .27, .26], W, mode="sub", blend=.02, mirror="x"), ball("cheek", [.215, 2.925, .315], [.30, .25, .24], W, blend=.05, mirror="x"), ball("mouth_mound", [0, 2.760, .36], [.54, .24, .26], W, blend=.06), ball("jaw_cut", [0, 2.52, .50], [1.3, .16, .50], W, mode="sub", blend=.03)]
    H = Field(hm); z = zf(H); WW = {"#262626": WD}
    def rc(x): return {**{k: ([rc(q) for q in v] if k == "children" else v) for k, v in x.items()}, **({"color": WW.get(x["color"], x["color"])} if "color" in x else {})}
    nose = [grp("nose", [spl("bridge", [(0, 3.25, z(0, 3.25)-.02, .045), (0, 3.10, z(0, 3.10)+.030, .060), (0, 2.96, z(0, 2.96)+.055, .082)], W, .025), ball("wing", [.088, 2.940, z(.08, 2.94)+.005], [.14, .12, .15], W, blend=.025, mirror="x"), box("under", [0, 2.845, .62], [.5, .10, .5], W, mode="sub", rotate=[-10, 0, 0])]), ball("nostril", [.056, 2.895, z(.05, 2.90)+.040], [.055, .04, .08], WD, mode="sub", mirror="x")]
    p, nn = H.hit(*FR(.200, 3.105)); nn = unit(V(nn)*.35+V(.26, -.06, .96)*.65)
    ey = rc(eye(p, nn, .125, .050, -3, W, iris=.70, sink=-.012, lid=True, cream=WL))
    brows = paint("brows", hm, [brow(H, FR, [(.03, 3.255, .034), (.12, 3.290, .044), (.24, 3.300, .044), (.345, 3.245, .034), (.40, 3.16, .018)], .030)], BL, .014)
    under = paint("under_eye", hm, [stroke(H, "u", FR, [(.075, 3.03, .012), (.15, 2.995, .022), (.26, 3.000, .024), (.355, 3.055, .014)])], RD, .009)
    li = [drape(H, "upper_lip", FR, [(0, 2.790), (.07, 2.796), (.15, 2.786), (.215, 2.764)], [.027, .028, .025, .016], W, rise=.026, taper=False), drape(H, "lower_lip", FR, [(0, 2.735), (.08, 2.735), (.15, 2.742), (.212, 2.758)], [.030, .029, .025, .016], W, rise=.026, taper=False)]
    li.append(drape(Field(hm+li), "mouth_line", FR, [(0, 2.763), (.08, 2.764), (.16, 2.763), (.245, 2.760)], [.013, .013, .012, .010], WD, sink=.016, taper=False))
    ears = [grp("ear", [box("shell", [.475, 3.07, -.03], [.10, .32, .22], W, bevel=.4), box("bowl", [.53, 3.08, -.02], [.06, .20, .12], WD, mode="sub", round=.6)], mirror="x")]
    hback = grp("back_cuts", [box(f"b{i}", [math.sin(a)*.475, y, math.cos(a)*.475], [.018, h, .14], WD, rotate=[0, math.degrees(a), 0]) for i, (a, y, h) in enumerate(((2.2, 3.05, .8), (2.75, 3.0, .7), (3.35, 3.1, .8), (3.95, 3.0, .7)))], mode="sub")
    rings = [grp("rings", [cyl("ring1", [0, 3.55, -.02], .37, .15, W, round=.10), cyl("ring2", [0, 3.69, -.02], .345, .14, W, round=.10), cyl("ring3", [0, 3.82, -.02], .32, .13, W, round=.10), *ends("top_ring", 3.885, .31, 3, 0, -.02), box("top_check", [.10, 3.86, .06], [.42, .12, .020], WD, mode="sub", rotate=[0, 32, 0])]), cyl("crown_band", [0, 3.475, 0], .435, .07, BL, round=.2)]
    whole = [base, trunk, foot, *crest, apron, *belt, arm, cyl("neck", [0, 2.60, -.03], .36, .20, W), grp("head", [*hm, *nose, hback, brows, under]), ey, *li, *ears, *rings]
    about = ("Mass: one upright cedar log that stays round from the feet to the rings on the head, on a wider round log base. Cut into it: slot between the legs, bites beside the knees, waist, line under the chest, eye sockets, mouth line, chin, toes; rows of adze scoops, long drying checks, year rings on the cut ends. "
             "Added: arms from squared timbers held by pegs, palms up; feet, nose, ears. A little crest paint in black and red as thin relief clipped by the body. Repeats: scoops, apron strands, finger gaps. Mirror x.")
    return about, T("statue", ["welcome figure", "welcome post", "carved figure", "totem", "wooden statue", "cedar figure"], {"Wood": {"material": "cedar", "finish": ["carved", "painted"], "condition": ["weathered"]}}, depicts="human", setting=["village"]), [L("Wood", whole, .85)]


# ---------------------------------------------------------------- Catrina
def rose(n, at, r, c, c2, rotate, m=6):
    """An open flower facing local z: two staggered rows of petals and a heart."""
    return grp(n, [ball("petal", [0, 0, 0], [r*1.05, r*1.0, r*.55], c, repeat=rad(m, r*.62, "z")), ball("inner", [0, 0, r*.22], [r*.72, r*.66, r*.50], c2, repeat=rad(5, r*.32, "z")), ball("heart", [0, 0, r*.36], [r*.42, r*.42, r*.40], "#e0a02c")], at=R(at), rotate=R(rotate))
def skeleton_catrina():
    BN, DK, TL, TLD, MG, OR, YL, RD, GN, CR = "#ece2cb", "#241c1c", "#1f6f72", "#124648", "#c02f6b", "#e07a22", "#e8b13a", "#b32a2a", "#3f7d43", "#f0e6d0"
    kw = dict(H=1.66, sex="f", pelvis=dict(at=(.015, 0), rot=(0, 8, 4)), chest=(-3, -4, -5), head=(2, 16, 7), hands=dict(R=dict(grip=(-.285, 1.150, .285), along=(-.32, .94, .10), r=.016, fwd=(.35, 0, .95)), L=dict(at=(.345, .885, .10), fwd=(.35, -.90, .22), palm=(-.7, -.2, -.6), pose="open")), elbows=dict(R=(-1, -.5, -.3), L=(1, .1, -.7)))
    P = Person(build=.98, **kw); B = Person(build=.45, **kw); P.report(); y0 = .10
    # skull (head units)
    sk = [ball("cranium", [0, .665, -.070], [.70, .66, .84], BN), ball("face", [0, .44, .100], [.52, .56, .56], BN, blend=.06), ball("cheekbone", [.200, .400, .215], [.17, .12, .22], BN, blend=.04, mirror="x"), ball("jaw", [0, .135, .130], [.40, .27, .44], BN, blend=.05), ball("chin", [0, .045, .285], [.20, .11, .12], BN, blend=.04),
          ball("cheek_hollow", [.285, .215, .20], [.20, .24, .34], BN, mode="sub", blend=.05, mirror="x"), ball("temple", [.385, .60, .17], [.14, .30, .32], BN, mode="sub", blend=.05, mirror="x")]
    HS = SDF(sk); zz = lambda x, y: float(HS.hits([[x, y, 1.5]], [[0, 0, -1]])[0][0, 2]); ze = zz(.150, .515)
    sk += [grp("eye_petals", [ball("petal", [0, 0, 0], [.082, .078, .075], MG, repeat=rad(11, .128, "z"))], at=R([.148, .505, ze-.018]), rotate=[0, 24, 0], mirror="x"),
           ball("eye_hole", [.146, .505, ze+.02], [.212, .218, .30], DK, mode="sub", mirror="x"), ball("pupil", [.142, .505, ze-.105], [.085, .085, .06], YL, mirror="x"), ball("nose_hole", [.030, .345, zz(.03, .345)], [.062, .125, .16], DK, mode="sub", mirror="x", rotate=[0, 0, 12])]
    zt = zz(0, .20)-.20
    teeth = grp("teeth", [cyl("arch", [0, .205, zt], .205, .150, CR, round=.25), box("gaps", [0, .205, zt], [.014, .3, .07], DK, mode="sub", repeat=rad(22, .205)), cyl("bite", [0, .205, zt], .5, .010, DK, mode="seam", blend=.014), box("front", [0, .2, zt+.30], [.335, .4, .46], CR, mode="intersect")])
    deco = [spl("grin", [(x, y, zz(min(x, .16), y)-.003, r) for x, y, r in ((.165, .205, .016), (.195, .235, .018), (.215, .275, .012))], DK, mirror="x"),
            grp("forehead", [ball("petal", [0, 0, 0], [.095, .095, .05], OR, repeat=rad(6, .068, "z")), ball("eye", [0, 0, .012], [.075, .075, .06], TL)], at=R([0, .735, zz(0, .735)-.002]), rotate=[-22, 0, 0]), ball("chin_dot", [0, .048, zz(0, .05)], [.07, .07, .04], MG), *[ball(f"chin_dot{i}", R([x, y, zz(x, y)]), [.045, .045, .04], TL, mirror="x") for i, (x, y) in enumerate(((.075, .070), (.115, .110)))]]
    head = P.headgrp("Skull", [*sk, teeth, *deco])
    a, b = P.on("chest", (0, .36, -.018)), P.on("head", (0, .14, -.10)); neck = [rod("spine", a, b, .024, BN), put("vertebrae", basis(b-a, (0, 0, 1)), (a+b)/2, [S("cylinder", "disc", [0, 0, 0], [.074, .017, .070], BN, round=.5, repeat=lin(1, 4, 1, 0, .026, 0))])]
    o, M = P.chest_; ribs = put("Ribs", M, o, [spl("collarbone", [(.012, .345, .062, .011), (.075, .352, .058, .0105), (.150, .345, .005, .012)], BN, mirror="x"), spl("sternum", [(0, .335, .068, .014), (0, .27, .090, .013), (0, .19, .105, .012)], BN),
                                               *[spl(f"rib{i}", [(.010, y, z_, .010), (.060, y+.012, z_-.006, .0105), (.110, y+.018, z_-.045, .0105), (.140, y+.022, z_-.10, .010)], BN, mirror="x") for i, (y, z_) in enumerate(((.312, .076), (.283, .088), (.254, .097)))], ball("dark", [0, .27, -.01], [.25, .22, .15], DK)])
    arms = []
    for q in "LR":
        S0, E, Wr = (P.J[k+q] for k in ("shoulder", "elbow", "wrist")); s = unit(np.cross(unit(Wr-E), V(0, .3, 1)))
        l = lambda n, a, b, r0, r1, off=0*s: spl(n+q, [(*(a+off*.4), r1), (*(a+(b-a)*.12+off*.8), r0*1.15), (*(a+(b-a)*.5+off), r0), (*(b+(a-b)*.12+off*.8), r0*1.15), (*(b+off*.4), r1)], BN)
        arms += [l("humerus", S0, E, .0165, .029), l("ulna", E, Wr, .0115, .017, s*.017), l("radius", E, Wr, .0115, .017, -s*.017), *[rod(f"bangle{q}{i}", E+(Wr-E)*u, E+(Wr-E)*(u+.055), .037, c, round=.3) for i, (u, c) in enumerate(((.76, YL), (.68, RD)))], *B.hand(q, BN)]
    # dress: bodice, hips, flare with folds, flounces
    PB = P.torso(TL, .008, arms=False); cutn = put("neckline", M, o, [box("n", [0, .60, 0], [1, .64, 1], TL), S("cylinder", "dip", [0, .30, .15], [.15, .5, .10], TL, axis="z")], mode="sub")
    hip = [spl("hips", [(*P.on("pelvis", (0, -.02, -.005)), .150), (.02, .70, 0, .150), (.02, .60, 0, .150)], TL, .05), ball("seat", R(P.on("pelvis", (0, -.05, -.02))), [.36, .30, .30], TL, blend=.05)]
    bodice = grp("bodice", [*PB, *hip, cutn]); BC = Coat([*PB, *hip])
    flare = pp.skirt("flare", TL, (.02, .70, 0, .152, .150), (0, y0+.02, -.05, .385, .420), folds=17, r=(.014, .048), ease=1.55, seed=5, inner=0)
    def flounce(n, y, a, h, c, m, xc, zc, r): return grp(n, [grp("f", [ball("pleat", [0, 0, 0], [r*2.0, h, r*1.7], c, rotate=[-16, 0, 0])], repeat=rad(m, a))], at=R([xc, y, zc]))
    ruff = [flounce("flounce_hem", y0+.065, .425, .150, MG, 24, 0, -.05, .062), flounce("flounce_edge", y0+.135, .395, .055, YL, 34, 0, -.048, .034), flounce("flounce_knee", .625, .165, .120, MG, 14, .02, 0, .044), flounce("flounce_knee_edge", .678, .155, .040, YL, 18, .02, 0, .026)]
    FC = Coat([flare]); fls = []
    for i, (az, y, c, c2) in enumerate(((-6, .40, OR, YL), (36, .30, RD, OR), (-48, .29, CR, YL), (78, .42, CR, YL), (120, .30, OR, YL), (170, .38, RD, OR), (-140, .28, CR, YL), (-92, .40, OR, YL))):
        at, ro = FC.frame(az, y, .002); fls.append(rose(f"painted{i}", at, .040, c, c2, ro, 5)); u = FC.frame(az+13, y-.045, -.004); fls.append(ball(f"leaf{i}", u[0], [.030, .070, .022], GN, rotate=u[1]))
    at, ro = BC.frame(-28, float(P.J["waist"][1])+.005, .012); sash = [P.belt(P.torso(TL, .008, arms=False), MG, .125, .065, .010), rose("sash_rose", at, .046, OR, YL, ro, 6)]
    slv = []
    for q in "LR": S0, E = P.J["shoulder"+q], P.J["elbow"+q]; slv += [ball("sleeve"+q, R(S0+(E-S0)*.24), [.135, .150, .140], TL), put("sleeve_band"+q, basis(E-S0, (0, 0, 1)), S0+(E-S0)*.46, [cyl("band", [0, 0, 0], .046, .030, YL, round=.4)])]
    # feather boa: two lumpy cords wound together
    path = curve([(.305, .56, .15), (.265, .80, .185), (.235, 1.02, .165), (.215, 1.235, .095), (.170, 1.355, -.03), (0, 1.375, -.105), (-.165, 1.360, -.035), (-.205, 1.235, .115), (-.165, 1.02, .200), (-.185, .84, .215), (-.215, .68, .230)], 6)
    l_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]; m = 58; pt = np.column_stack([np.interp(np.linspace(0, l_[-1], m), l_, path[:, k]) for k in range(3)])
    boa = [spl(f"boa{j}", [(*(p+.013*V(math.sin(i*1.9+j*3), math.cos(i*2.3+j*3), math.sin(i*1.3+2*j))), .052 if (i+j) % 2 else .033) for i, p in enumerate(pt)], c) for j, c in enumerate((RD, "#cf4038"))]
    # fan: a pleated half disc
    al = unit(V(-.32, .94, .10)); half = lambda c: box("half", [0, .5, 0], [2, .92, 1], c, mode="intersect")
    fan = put("Fan", basis(al, (.25, 0, 1)), V(-.285, 1.150, .285)+al*.03, [grp("leaf", [cyl("disc", [0, 0, 0], .235, .020, OR, axis="z"), cyl("inner", [0, 0, 0], .105, .1, OR, axis="z", mode="sub"), *[box("pleats", [0, 0, s*.012], [.010, .30, .012], RD, mode="sub", repeat=rad(28, .15, "z")) for s in (1, -1)], half(OR)]),
          grp("edge", [cyl("o", [0, 0, 0], .245, .030, MG, axis="z"), cyl("i", [0, 0, 0], .215, .1, MG, axis="z", mode="sub"), half(MG)]), *[rod(f"stick{a}", (0, -.005, 0), (.115*sn(a), .115*cs(a), 0), .0095, YL) for a in (-68, -34, 0, 34, 68)], rod("handle", (0, -.12, 0), (0, .02, 0), .0165, YL, round=.4)])
    # hat (head units, tipped to one side)
    hat = [lathe("brim", [0, 0, 0], [[.30, -.06], [.95, -.050], [1.38, .045], [1.47, .11], [1.42, .135]], TLD), lathe("dish", [0, 0, 0], [[.42, .0], [.95, .035], [1.30, .10], [1.40, .14]], TLD, mode="sub"), lathe("crown", [0, 0, 0], [[.44, -.05], [.43, .12], [.47, .34], [.46, .42], [.38, .46]], TLD), cyl("ribbon", [0, .10, 0], .455, .13, MG, round=.1)]
    roses = [rose(f"rose{i}", (r*sn(a), y, r*cs(a)), s, c, c2, (-e, a, 0)) for i, (a, r, y, s, e, c, c2) in enumerate(((8, .66, .24, .30, 38, RD, "#d6483f"), (58, .70, .22, .27, 38, OR, YL), (-40, .70, .22, .27, 38, YL, OR), (104, .68, .22, .24, 36, MG, "#dc6a98"), (-84, .68, .20, .22, 36, MG, "#dc6a98"), (32, .42, .52, .24, 58, CR, YL), (-22, .40, .50, .22, 60, MG, "#dc6a98")))]
    lv = [spl(f"hat_leaf{i}", [(.72*sn(q), .16, .72*cs(q), .05), (1.02*sn(q), .17, 1.02*cs(q), .085), (1.28*sn(q), .16, 1.28*cs(q), .02)], GN) for i, q in enumerate([33, -14, 80, -62, 128])]
    plume = [spl(f"plume{i}", [(-.20+dx, .30, -.22, .09), (-.34+dx, .72, -.40, .17), (-.62+dx*1.6, 1.00, -.55, .19), (-.98+dx*2, 1.02, -.58, .14), (-1.16+dx*2, .84, -.54, .06)], c) for i, (dx, c) in enumerate(((0, CR), (.24, TL), (.44, OR)))]
    hatg = P.headgrp("Hat", [grp("tilted", [grp("felt", hat), *lv, *roses, *plume], at=[.02, .845, -.06], rotate=[-9, 0, -9])])
    base = [cyl("plinth", [0, .05, -.04], .50, .10, TLD, round=.18), cyl("plinth_top", [0, .098, -.04], .455, .02, YL), ball("marigolds", [0, .050, -.04], [.085, .062, .05], OR, repeat=rad(24, .492))]
    whole = [*base, bodice, flare, *ruff, *fls, *sash, *slv, ribs, *neck, *arms, fan, *boa, head, hatg]
    about = ("Mass: a slender bodice and hips run down to a flaring skirt of blended folds on a round painted base; above it a skull, spine, ribs and arm bones. Cut: eye holes, nose, tooth gaps, cheek hollows, fan pleats. "
             "Repeats: flounce pleats, petals round the eyes, flowers, marigolds on the base. Added: wide tipped hat loaded with roses and plumes, lumpy feather boa, open fan, bangles, painted flowers in relief on the skirt. Not symmetric: hips and shoulders tilt against each other, head turned.")
    return about, T("statue", ["catrina", "day of the dead figure", "skeleton lady", "sugar skull", "calavera", "skeleton"], {"Clay": {"material": "terracotta", "finish": ["painted"], "hollow": True}}, depicts="skeleton"), [L("Clay", whole, .6)]


#BOATS
TYPES = {"post_welcome": "first_nations/architecture/posts", "skeleton_catrina": "latin_american/props/statues", "statue_buddha_seated": "korean/props/statues",
         "boat_reed": "latin_american/props/vehicles", "canoe_market": "african/props/vehicles", "gate_palace": "korean/architecture/buildings"}
NUM = {"post_welcome": "c02"}
def clean(x):
    if isinstance(x, dict): return {k: clean(v) for k, v in x.items() if v is not None}
    if isinstance(x, (list, tuple)): return [clean(v) for v in x if v is not None]
    return x.item() if isinstance(x, np.generic) else round(x, 5) if isinstance(x, float) else x
if __name__ == "__main__":
    for t in sys.argv[1:] or TYPES:
        about, tg, layers = globals()[t](); d = ROOT/TYPES[t]/t/"candidates"; json.dump({"about": about, "tags": tg, "layers": clean(layers)}, open(d/f"{NUM.get(t, 'c01')}.json", "w"), indent=1)
        n = lambda x: sum(n(q) for q in x["children"]) if "children" in x else 1
        print(t, NUM.get(t, "c01"), sum(n(x) for l in layers for x in l["shapes"]), "shapes")
