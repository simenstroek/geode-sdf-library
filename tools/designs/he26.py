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
              grp("up_lotus", [lathe("cup", [0, 0, 0], cr([(.60, .55), (.72, .60), (.84, .70), (.87, .80)], 10), G), petals("petals_back", .725, .815, 12, [.36, .30, .13], 24, 15), petals("petals_up", .680, .815, 12, [.37, .33, .17], 26), cyl("seat", [0, .81, 0], .855, .07, G, round=.3)])])
    about = ("Mass: a cross-legged figure of blended masses on an eight-sided plinth, waisted throne between two rings of lotus petals, a pointed halo slab behind. Cut: robe folds that run in parallel curves from the left shoulder, eyelid slits, mouth, neck lines, sunk field of the halo, panels of the drum, worn chips and one crack. "
             "Repeats: lotus petals, hair curls (rings of balls), halo petals, pleats of the cloth fan. Joints: figure, halo and throne are separate blocks that overlap. Mirror: halo and face in x; the pose is not symmetric (right hand touches the earth, left lies in the lap, right shoulder bare).")
    return about, T("statue", ["buddha", "stone buddha", "seated buddha", "temple statue", "shrine statue"], {"Stone": {"material": "granite", "finish": ["carved"], "condition": ["weathered"]}}, depicts="buddha", setting=["shrine"], style=["sacred_buddhist"]), [L("Stone", [grp("Statue", [throne, halo, fig], size=.90)], .92)]


# ---------------------------------------------------------------- welcome figure
def beam(n, a, b, w, h, c, up_=(0, 1, 0), over=0, **k):
    """A squared, chamfered timber from a to b: w wide, h along `up_`."""
    a, b = V(a), V(b); d = unit(b-a); a, b = a-d*over, b+d*over
    return put(n, basis(d, up_), (a+b)/2, [box(n, [0, 0, 0], [w, float(np.linalg.norm(b-a)), h], c, bevel=k.pop("bevel", .32))], **k)
def adze(n, y0, y1, r, m, c, step=.115, d=.07, deep=.018):
    """Rows of shallow scoops round an upright log."""
    N = max(2, round((y1-y0)/step)); return grp(n, [grp("a", [ball("scoop", [0, 0, 0], [2*math.pi*r/m*1.15, step*1.35, d], c, repeat=rad(m, r+d/2-deep))], at=[0, (y0+y1)/2, 0], repeat=lin(1, N, 1, 0, step, 0))], mode="sub")
def post_welcome():
    W, WD, WL, BL, RD = "#94694a", "#53382a", "#ac8159", "#2d2a28", "#8b3a2c"; RL = .46
    ends = lambda n, y, r, k, x=0, z=0: [cyl(f"{n}{i}", [x, y, z], r*(i+1)/(k+.6), .04, WD, mode="seam", blend=.009) for i in range(k)]
    Yb = .44; base = grp("Base", [cyl("log", [0, Yb/2, 0], .64, Yb, W, round=.05), adze("adze", .13, .30, .64, 17, W, .16), *ends("year_ring", Yb, .62, 4), cyl("band", [0, Yb-.075, 0], .637, .07, BL),
                          *[box(f"check{i}", [math.sin(a)*.62, .2, math.cos(a)*.62], [.020, h, .22], WD, mode="sub", rotate=[0, math.degrees(a), 2]) for i, (a, h) in enumerate(((.35, .55), (1.5, .40), (2.9, .6), (4.4, .45), (5.6, .30)))]])
    # one log from the feet to the shoulders; legs, waist and neck are cut into it
    log = [cyl("log", [0, 1.52, 0], RL, 2.26, W, round=.04)]
    legs = [ball("thigh", [.225, 1.28, .20], [.40, .66, .62], W, blend=.04, mirror="x"), ball("knee", [.225, 1.03, .33], [.30, .30, .34], W, blend=.04, mirror="x"), ball("calf", [.225, .76, .19], [.32, .46, .46], W, blend=.04, mirror="x"),
            box("slot", [0, .93, .36], [.115, 1.02, .60], WD, mode="sub", round=.1), cyl("side_bite", [.60, .92, .02], .22, 2, W, axis="z", mode="sub", mirror="x", blend=.02), box("ankle_cut", [.225, .635, .52], [.50, .09, .50], W, mode="sub", rotate=[24, 0, 0], mirror="x")]
    trunk = grp("trunk", [*log, adze("adze_t", .62, 2.42, RL, 13, W, .165), ball("belly", [0, 1.86, .14], [.76, .62, .74], W, blend=.05), box("chest_plane", [0, 2.36, .10], [.86, .54, .80], W, bevel=.35, blend=.03), *legs,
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
    kw = dict(H=1.66, head_size=1.22, sex="f", pelvis=dict(at=(.015, 0), rot=(0, 8, 4)), chest=(-3, -4, -5), head=(2, 16, 7), hands=dict(R=dict(grip=(-.285, 1.150, .285), along=(-.32, .94, .10), r=.016, fwd=(.35, 0, .95)), L=dict(at=(.345, .885, .10), fwd=(.35, -.90, .22), palm=(-.7, -.2, -.6), pose="open")), elbows=dict(R=(-1, -.5, -.3), L=(1, .1, -.7)))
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
    ruff = [flounce("flounce_hem", y0+.065, .385, .150, MG, 24, 0, -.05, .062), flounce("flounce_edge", y0+.140, .345, .055, YL, 34, 0, -.048, .034), flounce("flounce_knee", .625, .165, .120, MG, 14, .02, 0, .044), flounce("flounce_knee_edge", .678, .155, .040, YL, 18, .02, 0, .026)]
    FC = Coat([flare]); fls = []
    for i, (az, y, c, c2) in enumerate(((-6, .40, OR, YL), (36, .30, RD, OR), (-48, .29, CR, YL), (78, .42, CR, YL), (120, .30, OR, YL), (170, .38, RD, OR), (-140, .28, CR, YL), (-92, .40, OR, YL))):
        at, ro = FC.frame(az, y, .010); fls.append(rose(f"painted{i}", at, .056, c, c2, ro, 5)); u = FC.frame(az+15, y-.060, .002); fls.append(ball(f"leaf{i}", u[0], [.040, .085, .026], GN, rotate=u[1]))
    at, ro = BC.frame(-28, float(P.J["waist"][1])+.005, .012); sash = [P.belt(P.torso(TL, .008, arms=False), MG, .125, .065, .010), rose("sash_rose", at, .046, OR, YL, ro, 6)]
    slv = []
    for q in "LR": S0, E = P.J["shoulder"+q], P.J["elbow"+q]; slv += [ball("sleeve"+q, R(S0+(E-S0)*.24), [.135, .150, .140], TL), put("sleeve_band"+q, basis(E-S0, (0, 0, 1)), S0+(E-S0)*.46, [cyl("band", [0, 0, 0], .046, .030, YL, round=.4)])]
    # marigold garland: three lumpy cords wound together
    path = curve([(.305, .56, .15), (.265, .80, .185), (.235, 1.02, .165), (.215, 1.235, .095), (.170, 1.355, -.03), (0, 1.375, -.105), (-.165, 1.360, -.035), (-.205, 1.235, .115), (-.165, 1.02, .200), (-.185, .84, .215), (-.215, .68, .230)], 6)
    l_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]; m = 64; pt = np.column_stack([np.interp(np.linspace(0, l_[-1], m), l_, path[:, k]) for k in range(3)])
    boa = [spl(f"garland{j}", [(*(p+(0, .020, .020)[j]*V(math.sin(i*1.9+j*3), math.cos(i*2.3+j*3), math.sin(i*1.3+2*j))), (.047, .040, .040)[j] if i % 2 else .020) for i, p in enumerate(pt)], c) for j, c in enumerate((OR, YL, "#cc5f18"))]
    # fan: a pleated half disc
    al = unit(V(-.32, .94, .10)); half = lambda c: box("half", [0, .5, 0], [2, .92, 1], c, mode="intersect")
    fan = put("Fan", basis(al, (.25, 0, 1)), V(-.285, 1.150, .285)+al*.03, [grp("leaf", [cyl("disc", [0, 0, 0], .235, .020, OR, axis="z"), cyl("inner", [0, 0, 0], .105, .1, OR, axis="z", mode="sub"), *[box("pleats", [0, 0, s*.012], [.010, .30, .012], RD, mode="sub", repeat=rad(28, .15, "z")) for s in (1, -1)], half(OR)]),
          grp("edge", [cyl("o", [0, 0, 0], .245, .030, MG, axis="z"), cyl("i", [0, 0, 0], .215, .1, MG, axis="z", mode="sub"), half(MG)]), *[rod(f"stick{a}", (0, -.005, 0), (.115*sn(a), .115*cs(a), 0), .0095, YL) for a in (-68, -34, 0, 34, 68)], rod("handle", (0, -.12, 0), (0, .02, 0), .0165, YL, round=.4)])
    # hat (head units, tipped to one side)
    hat = [lathe("brim", [0, 0, 0], [[.30, -.06], [.95, -.050], [1.38, .045], [1.47, .11], [1.42, .135]], TLD), lathe("dish", [0, 0, 0], [[.42, .0], [.95, .035], [1.30, .10], [1.40, .14]], TLD, mode="sub"), lathe("crown", [0, 0, 0], [[.44, -.05], [.43, .12], [.47, .34], [.46, .42], [.38, .46]], TLD), cyl("ribbon", [0, .10, 0], .455, .13, MG, round=.1)]
    roses = [rose(f"rose{i}", (r*sn(a), y, r*cs(a)), s, c, c2, (-e, a, 0)) for i, (a, r, y, s, e, c, c2) in enumerate(((8, .66, .24, .30, 38, RD, "#d6483f"), (58, .70, .22, .27, 38, OR, YL), (-40, .70, .22, .27, 38, YL, OR), (104, .68, .22, .24, 36, MG, "#dc6a98"), (-84, .68, .20, .22, 36, MG, "#dc6a98"), (32, .42, .52, .24, 58, CR, YL), (-22, .40, .50, .22, 60, MG, "#dc6a98")))]
    lv = [spl(f"hat_leaf{i}", [(.72*sn(q), .16, .72*cs(q), .05), (1.02*sn(q), .17, 1.02*cs(q), .085), (1.28*sn(q), .16, 1.28*cs(q), .02)], GN) for i, q in enumerate([33, -14, 80, -62, 128])]
    plume = [spl(f"plume{i}", [(-.20+dx, .30, -.22, .09), (-.34+dx, .72, -.40, .17), (-.62+dx*1.6, 1.00, -.55, .19), (-.98+dx*2, 1.02, -.58, .14), (-1.16+dx*2, .84, -.54, .06)], c) for i, (dx, c) in enumerate(((0, CR), (.24, TL), (.44, OR)))]
    hatg = P.headgrp("Hat", [grp("tilted", [grp("felt", hat), *lv, *roses, *plume], at=[.02, .87, -.09], rotate=[-24, 0, -10])])
    base = [cyl("plinth", [0, .05, -.04], .50, .10, TLD, round=.18), cyl("plinth_top", [0, .098, -.04], .455, .02, YL), ball("marigolds", [0, .050, -.04], [.085, .062, .05], OR, repeat=rad(24, .492))]
    whole = [*base, bodice, flare, *ruff, *fls, *sash, *slv, ribs, *neck, *arms, fan, *boa, head, hatg]
    about = ("Mass: a slender bodice and hips run down to a flaring skirt of blended folds on a round painted base; above it a skull, spine, ribs and arm bones. Cut: eye holes, nose, tooth gaps, cheek hollows, fan pleats. "
             "Repeats: flounce pleats, petals round the eyes, flowers, marigolds on the base. Added: wide tipped hat loaded with roses and plumes, garland of marigolds round the shoulders, open fan, bangles, painted flowers in relief on the skirt. Not symmetric: hips and shoulders tilt against each other, head turned.")
    return about, T("statue", ["catrina", "day of the dead figure", "skeleton lady", "sugar skull", "calavera", "skeleton"], {"Clay": {"material": "terracotta", "finish": ["painted"], "hollow": True}}, depicts="skeleton"), [L("Clay", whole, .6)]


# ---------------------------------------------------------------- reed boat
def boat_reed():
    R1, R2, R3, RP, DK, WH = "#c9a95f", "#b8954c", "#d8bd78", "#7a5a34", "#2f241c", "#ece0bd"
    U = np.linspace(.004, .996, 17); up_ = (0, 1, 0)
    main = Tube([(-2.30, 1.10, .05, .085), (-2.02, .70, .12, .145), (-1.5, .40, .22, .22), (-.7, .295, .285, .280), (0, .285, .305, .290), (.7, .295, .285, .280), (1.5, .40, .22, .22), (2.02, .74, .12, .155), (2.28, 1.18, .05, .115)], up_)
    side = Tube([(-2.12, 1.02, .13, .055), (-1.75, .74, .27, .080), (-1.2, .620, .42, .100), (-.5, .575, .50, .110), (.5, .575, .50, .110), (1.2, .620, .42, .100), (1.75, .76, .27, .080), (2.10, 1.08, .13, .060)], up_)
    def reeds(n, t, m, k, off=0):
        out = [spl(f"{n}_core", [[*q[:3], q[3]*.93] for q in t.p], R2, mirror="z")]
        for i in range(m):
            az = off+360*i/m; out.append(spl(f"{n}{i}", [[*t.on(u, az, -t.at(u)[3]*k*.72)[0], max(.012, t.at(u)[3]*k)] for u in U], (R1, R2, R3)[i % 3], mirror="z"))
        return out
    hull = [*reeds("reed", main, 15, .235), *reeds("rail", side, 7, .46, 12)]
    # rope: hoops round each bundle, a running lashing that ties the rails down
    ropes = [main.ring(f"hoop{i}", u, .024, RP, lift=.006, slant=.012*(-1)**i, m=11, mirror="z") for i, u in enumerate((.075, .15, .24, .33, .42, .51, .60, .69, .78, .86, .93))]
    ropes += [side.wrap("rail_lashing", .02, .98, 17, .020, RP, lift=.004, per=6, mirror="z")]
    # deck of cross bundles, two seats of tied reeds
    deck = [grp("deck", [cyl("roll", [0, .505, 0], .052, .80, R3, axis="z", round=.2)], repeat=lin(21, 1, 1, .104)), *[box("deck_cord", [0, .548, z], [2.20, .030, .034], RP, round=.4, mirror="z") for z in (.22,)]]
    seat = []
    for x in (-.95, .80):
        seat += [grp("seat", [cyl("bundle", [0, 0, 0], .075, 1.06, R1, axis="z", round=.25), cyl("tie", [0, 0, .30], .084, .045, RP, axis="z", round=.3, mirror="z"), cyl("tie_mid", [0, 0, 0], .084, .045, RP, axis="z", round=.3)], at=[x+dx, .665+dy, 0]) for dx, dy in ((-.07, 0), (.07, 0), (0, .10))]
    # stern: both bundles tied together and curled over like a tail
    tail = Tube([(-2.20, .95, 0, .15), (-2.36, 1.25, 0, .125), (-2.36, 1.55, 0, .105), (-2.16, 1.70, 0, .092), (-1.97, 1.58, 0, .080), (-2.03, 1.42, 0, .068)], (0, 0, 1))
    stern = [tail.shape("tail", R2), *[spl(f"tail_reed{i}", [[*tail.on(u, 40*i, -tail.at(u)[3]*.25)[0], tail.at(u)[3]*.34] for u in np.linspace(0, .99, 11)], (R1, R3, R2)[i % 3]) for i in range(9)], *[tail.ring(f"tail_tie{i}", u, .022, RP, lift=.004, m=9) for i, u in enumerate((.10, .30, .52, .74, .93))]]
    # bow: a neck of reeds and a puma head, built facing +z and turned to +x
    nk = Tube([(2.16, .95, 0, .17), (2.34, 1.24, 0, .185), (2.40, 1.50, 0, .19)], (1, 0, 0))
    neck = [nk.shape("neck", R2), *[spl(f"neck_reed{i}", [[*nk.on(u, 30*i, -.040)[0], .054] for u in np.linspace(0, 1, 6)], (R1, R3, R2)[i % 3]) for i in range(12)], *[nk.ring(f"neck_tie{i}", u, .026, RP, lift=.004, m=9) for i, u in enumerate((.18, .42, .80))]]
    hm = [ball("skull", [0, .16, .02], [.50, .42, .50], R1), ball("muzzle", [0, .07, .26], [.30, .22, .30], R1, blend=.05), ball("cheek", [.155, .07, .12], [.20, .24, .26], R1, blend=.05, mirror="x"), ball("jaw", [0, -.075, .19], [.25, .11, .34], R1, blend=.03)]
    F = Field(hm); z = zf(F)
    head = [*hm, spl("mouth", [(0, -.020, .43, .034), (.075, -.018, .37, .033), (.130, .002, .25, .026), (.150, .022, .17, .014)], DK, mode="sub", mirror="x"), ball("throat", [0, -.022, .30], [.19, .055, .24], DK, mode="sub"),
            spl("brow", [(.030, .235, z(.03, .235)-.01, .030), (.105, .262, z(.105, .262)-.008, .036), (.180, .225, z(.18, .225)-.012, .026)], R3, .01, mirror="x"),
            ball("eye_rim", [.112, .190, z(.112, .19)-.012], [.118, .092, .070], DK, mirror="x"), ball("eye", [.114, .190, z(.112, .19)+.008], [.082, .062, .062], WH, mirror="x"), ball("pupil", [.116, .190, z(.112, .19)+.032], [.030, .052, .034], DK, mirror="x"),
            ball("nose", [0, .125, z(0, .115)-.004], [.130, .075, .070], DK), spl("ear", [(.165, .29, -.02, .085), (.205, .375, -.03, .060), (.225, .425, -.03, .026)], R2, mirror="x"), ball("ear_bowl", [.196, .345, .035], [.080, .115, .055], RP, mode="sub", mirror="x", rotate=[0, 0, -22]),
            *[spl(f"fang{i}", [(x, y0, z0, .021), (x, (y0+y1)/2, z0+.004, .018), (x, y1, z0, .010)], WH, mirror="x") for i, (x, y0, y1, z0) in enumerate(((.062, .022, -.050, .352), (.052, -.070, -.012, .318)))],
            *[spl(f"stripe{i}", [[*(F.hit(*view([0, .14, 0], az)(0, y))[0]), r] for y, r in ((.17, .012), (.09, .019), (.0, .018), (-.08, .011))], RP, mirror="x") for i, az in enumerate((66, 92, 120))],
            *[spl(f"crown{i}", [[*(F.hit(*view([0, .10, 0], a, 78)(x, 0))[0]), r] for x, r in ((-.16, .012), (-.05, .020), (.06, .020), (.16, .012))], RP) for i, a in enumerate((0,))]]
    puma = grp("Puma", head, at=[2.42, 1.52, 0], rotate=[8, 90, 0])
    whole = [*hull, *deck, *seat, *stern, *neck]
    about = ("Mass: two thick bundles of totora reed side by side, thin and upturned at both ends, with a smaller bundle on each as a rail. The reeds are long swelling cords laid round each core. Added: rope hoops, a running lashing round the rails, a deck of cross rolls (one repeated), two seats of three tied bundles, a neck of reeds with a puma head at the bow, the stern curled over like a tail. "
             "Cut: the puma's mouth and ears. Mirror z for the hull. No cargo and no paddle: those are assets of their own.")
    return about, T("boat", ["reed boat", "totora boat", "straw boat", "balsa", "fishing boat", "raft"], {"Reed": {"material": "reed"}}, "water", setting=["harbour"]), [L("Reed", [grp("Boat", [*whole, puma, *ropes], at=[0, -.0, 0])], .9)]


# ---------------------------------------------------------------- market canoe
def canoe_market():
    W, WD, WI, WL, BL, YL, RD, WH, BK, RP = "#7b4c2e", "#4a2c1b", "#94623c", "#a87647", "#2b6a86", "#d9a32f", "#b0402c", "#e8dfc8", "#2a2624", "#b79a66"
    M, A, B, C, CY = 1.9, 1.62, .78, .53, .80; Rs = 11.0; ys = .70; yc_ = ys+Rs                # half length A of the end pieces; sheer: one big circle
    def hull(n, g, c, **q): return grp(n, [ball("end", [M/2, CY, 0], [2*(A+g), 2*(B+g), 2*(C+g)], c, mirror="x"), S("cylinder", "mid", [0, CY, 0], [2*(B+g), M+.02, 2*(C+g)], c, axis="x")], **q)
    above = lambda d, c, m="sub": cyl("sheer", [0, yc_-d, 0], Rs, 4, c, axis="z", mode=m)     # all that lies above the sheer lowered by d
    ysh = lambda x, d=0: yc_-d-sq(Rs*Rs-x*x); half = lambda x, y, g=0: (C+g)*sq(1-(max(0, abs(x)-M/2)/(A+g))**2-((y-CY)/(B+g))**2)
    log = grp("Hull", [hull("body", 0, W), above(0, W), box("flat", [0, -.44, 0], [9, 1, 4], W, mode="sub", blend=.03), box("sole", [0, .10, 0], [3.0, .12, .46], W, bevel=.3)])
    # swept ends: a beak grown out of the log at bow and stern
    bow = Tube([(1.95, .50, 0, .25), (2.35, .74, 0, .205), (2.70, .95, 0, .150), (2.96, 1.16, 0, .115), (3.06, 1.34, 0, .085)], (0, 0, 1)); st = Tube([(-1.95, .50, 0, .25), (-2.33, .72, 0, .205), (-2.66, .88, 0, .150), (-2.86, .97, 0, .120)], (0, 0, 1))
    beaks = [bow.shape("bow", W, .12), st.shape("stern", W, .12)]
    inside = grp("hollow", [hull("in", -.085, WI), box("ends", [0, 1, 0], [4.55, 4, 4], WI, mode="intersect", round=.0), box("floor", [0, -.32, 0], [9, 1, 4], WI, mode="sub")], mode="sub")
    scoop = grp("adze", [ball("mark", [0, .195, z], [.24, .05, .17], WI, repeat=lin(15, 1, 1, .25, 0, 0)) for z in (-.13, .0, .13)], mode="sub")
    rim = lambda n, g, d0, d1, c, gi=-.10: grp(n, [hull("skin", g, c), hull("in", gi, c, mode="sub"), above(d0, c), above(d1, c, "intersect"), box("len", [0, 1, 0], [4.72, 4, 4], c, mode="intersect")])
    rails = [rim("gunwale", .045, -.035, .060, WL)]
    # painted frieze: a blue band, a row of triangles, a white line above and below
    band = [rim("band", .012, .075, .325, BL, -.02), rim("line_low", .022, .325, .360, WH, -.02), rim("line_top", .022, .060, .092, WH, -.02)]
    def tri(n, c, g, dx, up1, size, m, step):          # triangles seen from the side: boxes on edge, cut by the band
        kids = [box("diamond", [0, 0, 0], [size, size, 4], c, rotate=[0, 0, 45])]
        return kids
    fr = []; N = 13
    for i in range(-6, 7):
        x = i*.335; y = ysh(x, .325); a = math.degrees(math.asin(x/Rs)); fr.append((x, y, a))
    tr = lambda n, c, g, sz, dy, keep: grp(n, [grp("all", [box(f"d{i}", [x, y+dy, 0], [sz, sz, 4], c, rotate=[0, 0, 45+a]) for i, (x, y, a) in enumerate(fr) if keep(i)]), hull("skin", g, c, mode="intersect"), above(.325, c, "intersect"), hull("in", -.02, c, mode="sub")])
    tris = [tr("tri_yellow", YL, .026, .225, 0, lambda i: i % 2 == 0), tr("tri_red", RD, .026, .225, 0, lambda i: i % 2 == 1), tr("tri_white", WH, .036, .098, 0, lambda i: True)]
    # painted ends: rings round the beaks, an eye on each side of the bow
    ends = [t.band(n, u, w, .014, c, round=.1) for t, n, u, w, c in ((bow, "bow_red", .56, .14, RD), (bow, "bow_white", .66, .05, WH), (bow, "bow_blue", .75, .11, BL), (bow, "bow_white2", .84, .05, WH), (st, "stern_red", .60, .13, RD), (st, "stern_white", .73, .05, WH), (st, "stern_blue", .85, .11, BL))]
    ends += [ball("bow_knob", R(bow.p[-1][:3]+V(.015, .06, 0)), [.20, .22, .20], YL), ball("stern_knob", R(st.p[-1][:3]+V(-.06, .02, 0)), [.20, .20, .22], YL)]
    q, nn = bow.on(.30, 90); ex = 2.17; ey_ = .70; F = SDF([hull("h", 0, W), *beaks]); (P_, N_), = [F.hits([[ex, ey_, 2]], [[0, 0, -1]])]; fo = basis((0, 1, 0), N_[0])
    from people import lens
    eye_ = [grp("eyes", [put("eye", basis((0, 1, 0)-N_[0]*N_[0][1], N_[0]), P_[0], [lens("white", [0, 0, 0], .185, .105, .055, WH), ball("iris", [0, 0, .016], [.125, .125, .050], BK), ball("spark", [0, 0, .034], [.050, .050, .030], YL)])], mirror="z")]
    # thwarts sit in notches of the rim, each tied down with rope
    thw, ropes = [], []
    for i, x in enumerate((-1.30, -.45, .45, 1.30)):
        y = ysh(x)+.035; w = half(x, ysh(x))+.11; thw.append(box(f"thwart{i}", [x, y, 0], [.20, .065, 2*w], WL, bevel=.25))
        zr = w-.115; ropes += [grp(f"lash{i}", [S("cylinder", "loop", [dx, y-.045, zr], [.235, .040, .235], RP, axis="x", round=.4) for dx in (-.045, .045)], at=[x, 0, 0], mirror="z")]
    stern_deck = grp("stern_deck", [box("deck", [-2.02, ysh(-2.0)+.015, 0], [.52, .07, 1.2], WL), hull("fit", .05, WL, mode="intersect"), box("joint", [-2.02, .9, 0], [.012, 2, 2], WD, mode="seam", blend=.014, repeat=lin(3, 1, 1, .15))])
    bow_deck = grp("bow_deck", [box("deck", [2.04, ysh(2.04)+.015, 0], [.44, .07, 1.2], WL), hull("fit", .05, WL, mode="intersect"), box("joint", [2.04, .9, 0], [.012, 2, 2], WD, mode="seam", blend=.014, repeat=lin(2, 1, 1, .15))])
    body = grp("Dugout", [log, *beaks, inside, scoop, box("check", [2.30, .60, .0], [.5, .014, 2], WD, mode="seam", blend=.016, rotate=[0, 0, 22])])
    wood = [body, *rails, *band, *tris, *ends, *eye_, *thw, stern_deck, bow_deck]
    about = ("Mass: one long log: two ellipsoid ends with the same section drawn straight between them, flat underneath, growing into a swept beak at bow and stern. Cut: the hollow with a flat floor and rows of adze scoops, a sheer that is one big circle, a drying check. "
             "Bands (gunwale, painted frieze, lines) are the same hull a little larger between concentric lines; triangles are boxes on edge clipped by the frieze. Added: four thwarts with bevelled edges lashed to the rim, small decks at the ends, painted rings, knobs and an eye on each side of the bow. Mirror z. No goods and no paddle: those are assets of their own.")
    return about, T("canoe", ["dugout canoe", "market canoe", "pirogue", "wooden boat", "fishing boat", "river boat"], {"Wood": {"material": "wood", "finish": ["carved", "painted"]}, "Rope": {"material": "rope"}}, "water", setting=["market", "harbour"]), [L("Wood", [grp("Canoe", wood, size=.94)], .75), L("Rope", [grp("Lashings", ropes, size=.94)], .9)]


# ---------------------------------------------------------------- palace gate
def gate_palace():
    ST, ST_D, ST_W, BR, BR_D = "#a8a092", "#59534a", "#b09b80", "#85807a", "#5b5752"; W, W_D, GR, GR_D, BLU, CRM, YL, RED = "#8a3428", "#54201a", "#3d8068", "#265547", "#355f8c", "#ddd5c0", "#d3a13c", "#a83b2b"; T1, T_D, T_L, PL = "#565b60", "#3f4347", "#737a7f", "#d6d0c1"
    GS = .79; HB, X0, Z0, CN = 3.6, 5.0, 2.35, .13; tile, wood, plaster = [], [], []
    def hiproof(n, A, B, H, YE, LIFT, step, ridge):
        """Hipped roof on half sizes A, B: every slope is a shell of a huge ellipsoid, so that the eaves lift and swing out to the corners."""
        e = A-B; OUT = .16; sag = .062*math.hypot(B, H); zc, yc, RS = _arc(B, H, sag); k0 = RS*RS-(B-zc)**2; Q = 24/math.sqrt(2)
        def slope(Wd, off):
            ax = RS*Wd/math.sqrt(k0-(math.sqrt(k0)-LIFT)**2); Rp = Wd*Wd/(2*OUT); ys = lambda x, z, g=0: YE+yc-math.sqrt(max(0, (RS+g)**2*(1-x*x/(ax+g)**2)-(z-zc)**2))
            ell = lambda n, g, c, **k: ball(n, [0, YE+yc, zc], [2*(ax+g), 2*(RS+g), 2*(RS+g)], c, **k); hip = lambda c: box("hip_clip", [0, 0, Q-off], [24, 40, 24], c, mode="intersect", rotate=[0, 45, 0])
            ext = lambda c, z=B: grp("extent", [box("b", [0, YE, 2], [2*Wd+1, 6, 4], c), cyl("swing", [0, YE, z-OUT+Rp], Rp, 9, c, mode="sub")], mode="intersect"); zeave = lambda x, z=B: z-OUT+x*x/(2*Rp)
            nr = 2*round(Wd/step)+1; pit = 2*Wd/nr
            def eave_ring(n, kids, y0, z0, tilt, lift, c):
                Re = (Wd*Wd+lift*lift)/(2*lift); return grp(n, [grp("ring", [grp("row", kids(Re), at=[0, Re, 0]), box("near", [0, 0, 0], [2*Wd+.5, 3, 3], c, mode="intersect")], at=[0, y0, z0], rotate=[tilt, 0, 0])])
            xm = Wd*.75; lift = lambda zf_, g, tilt: (ys(xm, zf_(xm), g)-ys(0, zf_(0), g))/.75**2/cs(tilt); cnt = lambda Re, st: round(2*math.pi*Re/st)
            t = [grp("shell", [ell("low", .10, T_D), ell("up", 0, T_D, mode="sub"), ext(T_D), hip(T_D)]),
                 grp("rolls", [box("slabs", [0, YE+1, 1.5], [pit*.50, 6, 4], T1, repeat=lin(nr, 1, 1, pit)), ell("top", .03, T1, mode="intersect"), ell("under", -.075, T1, mode="sub"), box("courses", [0, YE+1, 1.3], [2*Wd+1, 6, .006], T_D, mode="seam", blend=.026, repeat=lin(1, 1, 8, 0, 0, .34)), ext(T1), hip(T1)]),
                 grp("ends", [eave_ring("discs", lambda Re: [cyl("disc", [0, 0, 0], pit*.31, .12, T_L, axis="z", repeat=rad(cnt(Re, pit), Re, "y"))], ys(0, zeave(0))-.005, zeave(0)+.012, 14, lift(zeave, 0, 14), T1), hip(T1)])]
            zr = B-.62; ar = 15; rf = lambda x: zr+x*x/(2*Rp)
            u = [grp("boards", [ell("low", .15, GR_D), ell("up", .09, GR_D, mode="sub"), ext(GR_D, B-.06), hip(GR_D)]),
                 grp("rafters", [eave_ring("poles", lambda Re: [cyl("pole", [0, 0, -.40], .066, 1.50, RED, axis="z", repeat=rad(cnt(Re, .27), Re, "y")), cyl("tip", [0, 0, .37], .072, .07, GR, axis="z", repeat=rad(cnt(Re, .27), Re, "y"))], ys(0, zr, .15)-.055, zr, ar, lift(rf, .15, ar), RED), hip(RED)])]
            return t, u, ys
        tf, uf, yf = slope(A, e); ts, us, ys_ = slope(B, 0)
        tile.extend([grp(n+"_fb", tf, mirror="z"), grp(n+"_lr", [grp("turned", ts, at=[e, 0, 0], rotate=[0, 90, 0])], mirror="x")]); wood.extend([grp(n+"_under_fb", uf, mirror="z"), grp(n+"_under_lr", [grp("turned", us, at=[e, 0, 0], rotate=[0, 90, 0])], mirror="x")])
        # plastered hip ridges with a tile cap, a horn and a row of small guardians
        r2 = math.sqrt(2); t0 = .06 if ridge else B-1.72; ds = np.linspace(t0, B+.0, 9); hp = [(max(ys_(t, t), yf(t+e, t))+.05, t*r2) for t in ds]; tilt = lambda i: 0
        hipg = lambda n, kids: grp(n, [grp("hip", kids, at=[e, 0, 0], rotate=[0, 45, 0])], mirror="xz")
        plaster.append(hipg(n+"_hip_wall", [spl("sweep", [(0, y+.05, z, .17) for y, z in hp], PL), box("faces", [0, YE+1, 2], [.19, 8, 8], PL, mode="intersect")]))
        hy = lambda z: float(np.interp(z, [q[1] for q in hp], [q[0] for q in hp])); zz = [B*r2-.42-.27*i for i in range(4)]
        tile.append(hipg(n+"_hip_cap", [spl("cap", [(0, y+.215, z, .085) for y, z in hp], T1), cyl("end", [0, hp[-1][0]+.06, hp[-1][1]+.02], .165, .12, T1, axis="z", round=.15), box("horn", [0, hp[-1][0]+.31, hp[-1][1]-.03], [.15, .26, .19], T1, rotate=[24, 0, 0], round=.2),
                                        *[spl(f"guardian{i}", [(0, hy(z)+.27, z-.03, .055), (0, hy(z)+.38, z, .050), (0, hy(z)+.44, z+.03, .038)], T_L) for i, z in enumerate(zz)]]))
        if ridge:
            xs = np.linspace(-e-.12, e+.12, 9); rp = [(x, yf(x, 0)+.13+.10*(x/e)**2) for x in xs]
            plaster.append(grp("main_ridge", [spl("sweep", [(x, y, 0, .24) for x, y in rp], PL), box("faces", [0, YE+2, 0], [2*e+.24, 6, .24], PL, mode="intersect")]))
            tile.extend([spl("ridge_cap", [(x, y+.235, 0, .10) for x, y in rp], T1), grp("chwidu", [box("block", [e+.12, rp[-1][1]+.16, 0], [.26, .62, .32], T1, bevel=.2), spl("horn", [(e+.10, rp[-1][1]+.42, 0, .12), (e-.02, rp[-1][1]+.62, 0, .085), (e-.18, rp[-1][1]+.62, 0, .045)], T1), ball("eye", [e+.16, rp[-1][1]+.26, .15], [.12, .12, .08], T_L, mirror="z")], mirror="x")])
        return yf, e
    Y1, Y2 = 5.42, 7.02; yl, e1 = hiproof("lower", 4.85, 2.85, 1.75, Y1, .42, .30, False); yu, e2 = hiproof("upper", 4.45, 2.50, 1.62, Y2, .42, .30, True)
    # stone base, battered; courses and staggered head joints are seams
    base_ = lambda n, g, c, **k: box(n, [0, HB/2, 0], [2*(X0+g), HB, 2*(Z0+g)], c, cone=CN, **k); rx = 1.08; sy = 1.55
    arch = lambda n, r, c, z0, z1: grp(n, [cyl("round", [0, sy, (z0+z1)/2], r, z1-z0, c, axis="z"), box("straight", [0, sy/2-.5, (z0+z1)/2], [2*r, sy+1, z1-z0], c)])
    J = dict(mode="seam", blend=.030); ch = HB/8
    opening = [{**arch("arch", rx, ST_D, .55, 4), "mode": "sub"}, box("passage", [0, 1.38, -1.7], [2.66, 2.80, 4.6], ST_D, mode="sub")]
    stone = [grp("base", [base_("body", 0, ST), box("beds", [0, HB/2, 0], [12, .008, 8], ST_D, repeat=lin(1, 7, 1, 0, ch, 0), **J), box("heads_a", [0, HB/2-ch/2, 0], [.008, ch-.02, 8], ST_D, repeat=lin(9, 4, 1, 1.12, 2*ch, 0), **J), box("heads_b", [0, HB/2+ch/2, 0], [.008, ch-.02, 8], ST_D, repeat=lin(8, 4, 1, 1.12, 2*ch, 0), **J),
                          box("side_a", [0, HB/2-ch/2, 0], [12, ch-.02, .008], ST_D, repeat=lin(1, 4, 5, 0, 2*ch, .95), **J), box("side_b", [0, HB/2+ch/2, 0], [12, ch-.02, .008], ST_D, repeat=lin(1, 4, 4, 0, 2*ch, .95), **J), *opening]),
             grp("warm_stones", [*[box(f"s{i}", [x, ch*(k+.5), z], [w-.05, ch-.05, 1.4], ST_W) for i, (x, k, z, w) in enumerate(((-3.36, 1, 2, 1.12), (3.92, 2, 2, 1.12), (-2.8, 4, 2, 1.12), (2.24, 0, 2, 1.12), (3.36, 5, 2, 1.12), (-3.92, 0, -2, 1.12), (2.8, 3, -2, 1.12), (-2.24, 5, -2, 1.12), (-3.92, 6, 2, 1.12), (4.48, 1, 2, 1.12), (-1.96, 2, 2, .7)))], base_("skin", .006, ST_W, mode="intersect")]),
             grp("arch_ring", [arch("outer", rx+.46, ST, .9, 4), box("jamb_joints", [0, .72, 2], [4, .035, 5], ST_D, mode="sub", repeat=lin(1, 3, 1, 0, .48, 0)), grp("radials", [box("r", [0, 0, 0], [.040, 1.1, 5], ST_D, repeat=rad(24, rx+.40, "z")), box("upper", [0, 2.02, 0], [8, 4, 8], ST_D, mode="intersect")], at=[0, sy, 2], mode="sub"), base_("skin", .055, ST, mode="intersect"), *[{**arch("bore", rx, ST_D, .4, 5), "mode": "sub"}]]),
             box("cornice", [0, HB+.04, 0], [2*X0*(1-CN)+.24, .16, 2*Z0*(1-CN)+.24], ST_W, bevel=.15), grp("spout", [box("beam", [1.95, 3.02, 2.10], [.22, .20, .80], ST_D, bevel=.2), box("channel", [1.95, 3.12, 2.35], [.09, .08, .50], ST_D, mode="sub")], mirror="xz"), box("threshold", [0, .05, .62], [2.3, .10, .30], ST, bevel=.2)]
    # stubs of the palace wall, their walk leads to the pavilion
    XE = 6.05; hw = 3.0; stone += [grp("wall", [box("stub", [(XE+4.4)/2, hw/2, 0], [XE-4.4, hw, 1.5], ST), box("beds", [5.3, hw/2, 0], [3, .008, 4], ST_D, repeat=lin(1, 6, 1, 0, .43, 0), **J), box("heads", [5.52, hw/2, 0], [.008, .41, 4], ST_D, repeat=lin(1, 4, 1, 0, .86, 0), **J), box("heads2", [5.20, hw/2+.43, 0], [.008, .41, 4], ST_D, repeat=lin(1, 3, 1, 0, .86, 0), **J)], mirror="x")]
    XP, ZP = X0*(1-CN)+.02, Z0*(1-CN)+.02; hp_ = .62
    brick = [grp("parapet", [box("outer", [0, HB+.12+hp_/2, 0], [2*XP, hp_, 2*ZP], BR), box("inner", [0, HB+.6, 0], [2*XP-.56, 2, 2*ZP-.56], BR, mode="sub"), box("side_door", [XP, HB+.6, 0], [1, 1.2, .90], BR, mode="sub", mirror="x"), box("beds", [0, HB+.43, 0], [12, .006, 8], BR_D, mode="seam", blend=.014, repeat=lin(1, 4, 1, 0, .13, 0)), box("heads", [0, HB+.43, 0], [.006, .8, 8], BR_D, mode="seam", blend=.012, repeat=lin(27, 1, 1, .33)), box("heads_side", [0, HB+.43, 0], [12, .8, .006], BR_D, mode="seam", blend=.012, repeat=lin(1, 1, 12, 0, 0, .33))]),
             box("coping", [0, HB+.12+hp_+.03, ZP-.14], [2*XP-.2, .09, .40], BR, bevel=.3, mirror="z"), box("corner", [XP-.17, HB+.12+.46, ZP-.17], [.46, .94, .46], BR, bevel=.06, mirror="xz"), box("corner_cap", [XP-.17, HB+1.09, ZP-.17], [.56, .11, .56], BR_D, bevel=.4, mirror="xz"),
             grp("merlons", [box("merlon", [5.5, hw+.30, .58], [XE-4.4+.52, .66, .30], BR), box("beds", [5.3, hw+.3, 0], [3, .006, 4], BR_D, mode="seam", blend=.014, repeat=lin(1, 4, 1, 0, .13, 0)), box("notch", [5.55, hw+.52, .58], [.24, .36, 1], BR, mode="sub"), box("xe", [2+XE-4, hw, 0], [8, 8, 8], BR, mode="intersect")], mirror="xz")]
    # pavilion: outer pillars, a closed core that carries the upper storey
    X1, Z1, X2, Z2 = 3.45, 1.42, 3.05, 1.10; yb = 5.02
    both = lambda n, f, *a: [grp(n+"_fb", f(*a[0]), mirror="z"), grp(n+"_lr", [grp("turned", f(*a[1]), rotate=[0, 90, 0])], mirror="x")]
    core = [grp("core", [box("body", [0, 5.35, 0], [2*X2, 3.6, 2*Z2], W), box("boards", [0, 4.4, 0], [.008, 3, 8], W_D, mode="seam", blend=.018, repeat=lin(17, 1, 1, .34)), box("boards_side", [0, 4.4, 0], [12, 3, .008], W_D, mode="seam", blend=.018, repeat=lin(1, 1, 6, 0, 0, .34))]),
            grp("door_front", [box("frame", [0, 4.35, Z2], [1.12, 1.36, .14], GR), box("leaf", [0, 4.35, Z2+.04], [.94, 1.20, .14], W), box("lattice", [0, 4.55, Z2+.115], [.07, .62, .03], GR_D, repeat=lin(6, 1, 1, .145)), box("mid", [0, 4.35, Z2+.06], [.025, 1.2, .14], W_D)], at=[0, 0, 0], mirror="z")]
    floor_ = box("floor", [0, HB+.16, 0], [2*X1+.5, .14, 2*Z1+.5], ST_D)
    stone.append(floor_)
    pil = [cyl(f"pillar{i}", [x, 4.45, z], .165, 1.75, W, round=.04, mirror="xz") for i, (x, z) in enumerate(((X1, Z1), (1.16, Z1)))]+[cyl("pillar_side", [X1, 4.45, 0], .165, 1.75, W, mirror="x")]
    foot_ = [cyl(f"base{i}", [x, HB+.26, z], .24, .16, ST, round=.3, mirror="xz") for i, (x, z) in enumerate(((X1, Z1), (1.16, Z1)))]+[cyl("base_side", [X1, HB+.26, 0], .24, .16, ST, round=.3, mirror="x")]; stone += foot_
    def beams(Xh, Zh, y, nb):          # painted beam, stripes, a row of brackets
        s = 2*Xh/nb
        return [box("beam", [0, y, Zh], [2*Xh+.30, .24, .20], GR, bevel=.1), box("stripe_w", [0, y, Zh], [.05, .252, .214], CRM, repeat=lin(nb, 1, 1, s)), box("stripe_r", [0, y, Zh], [.26, .15, .216], RED, repeat=lin(nb+1, 1, 1, s)), box("plate", [0, y+.17, Zh], [2*Xh+.44, .08, .30], RED),
                box("arm_low", [0, y+.27, Zh+.12], [.12, .13, .52], BLU, repeat=lin(2*nb+1, 1, 1, s/2), bevel=.2), box("arm_high", [0, y+.41, Zh+.20], [.12, .13, .84], GR, repeat=lin(2*nb+1, 1, 1, s/2), bevel=.2), box("arm_tip", [0, y+.41, Zh+.63], [.13, .10, .05], YL, repeat=lin(2*nb+1, 1, 1, s/2)), box("wall_arm", [0, y+.34, Zh+.03], [s*.36, .12, .12], RED, repeat=lin(2*nb+1, 1, 1, s/2))]
    b1 = both("beams1", beams, (X1, Z1, yb, 6), (Z1, X1, yb, 3)); b2 = both("beams2", beams, (X2, Z2, 6.62, 5), (Z2, X2, 6.62, 2))
    up2 = [cyl("pillar_up", [x, 6.45, Z2], .135, 1.1, W, mirror="xz") for x in (X2, 1.02)]+[box("rail_up", [0, 6.36, Z2+.05], [2*X2, .10, .12], GR, mirror="z"), box("rail_up_side", [X2+.05, 6.36, 0], [.12, .10, 2*Z2], GR, mirror="x")]
    plaque = [box("plaque_frame", [0, 6.74, Z2+.52], [1.02, .62, .10], W_D, rotate=[12, 0, 0], bevel=.3), box("plaque", [0, 6.735, Z2+.56], [.80, .42, .08], CRM, rotate=[12, 0, 0]), box("plaque_arm", [.36, 6.80, Z2+.28], [.08, .10, .56], W_D, mirror="x")]
    wood += [*core, *pil, *b1, *b2, *up2, *plaque]
    # leaves on pins inside the passage, standing open
    pv = (1.20, .40); ang = 72; lw, lh = 1.12, 2.55
    def leaf(s):
        turn = [0, -s*ang if 0 else s*(-ang), 0]; g = lambda n, kids: grp(n, [grp("t", kids, rotate=[0, -s*ang, 0])], at=[s*pv[0], 0, pv[1]]); x = -s*lw/2
        w = [box("leaf", [x, .06+lh/2, 0], [lw, lh, .10], W), box("boards", [x, 1.3, 0], [.008, 4, 1], W_D, mode="seam", blend=.018, repeat=lin(4, 1, 1, .24)), *[box(f"ledge{i}", [x, y, -.075], [lw-.08, .16, .07], W_D, bevel=.2) for i, y in enumerate((.45, 1.35, 2.2))], cyl("pin", [0, 1.40, 0], .075, 2.80, W_D)]
        m = [*[box(f"strap{i}", [x, y, .055], [lw-.10, .11, .03], "#4a4d50") for i, y in enumerate((.45, 1.35, 2.2))], *[ball(f"stud{i}", [x, y, .075], [.075, .075, .05], "#5f6367", repeat=lin(5, 1, 1, .21)) for i, y in enumerate((.45, 1.35, 2.2))], box("pull_plate", [-s*(lw-.16), 1.12, .055], [.15, .20, .03], "#4a4d50")]
        return [g("Leaf", [grp("wood", w[:2]), *w[2:]])], [g("Iron", m)]
    (wl, ml), (wr, mr) = leaf(-1), leaf(1); pin = {"material": "pine", "finish": ["painted"]}; iron = {"material": "iron", "hollow": True}
    about = ("Mass: a battered stone block with an arched passage, two storeys of painted timber on it, two hipped roofs whose slopes are shells of huge ellipsoids, so that every eave lifts and swings out to the corners; stubs of the palace wall left and right. Cut: arch, wider passage behind it, parapet and its side doors, notches. "
             "Repeats: tile rolls (one slab), eave discs and rafters (rings in a tilted plane), brackets, bricks. Joints: stone courses, arch stones and boards are seams. Symmetry: x and z. Added: plastered ridges with tile caps, small guardians, ridge-end beasts, blank name board, stone spouts. The gate leaves stand open and swing on their pins.")
    return about, T("gate", ["palace gate", "city gate", "gatehouse", "gate tower", "korean gate", "gwanghwamun"], {"Stone": {"material": "granite"}, "Brick": {"material": "brick"}, "Wood": {**pin, "hollow": True}, "Tile": {"material": "roof_tile", "hollow": True}, "Plaster": {"material": "plaster", "hollow": True}, "Wood_left": pin, "Metal_left": iron, "Wood_right": pin, "Metal_right": iron}, setting=["palace", "castle"],
                    parts={f"{q}_leaf": {"layers": [f"Wood_{q}", f"Metal_{q}"], "joint": "hinge", "pivot": [s*pv[0]*GS, 0, pv[1]*GS], "axis": [0, 1, 0]} for q, s in (("left", -1), ("right", 1))}, sockets={"left": {"joins": "wall", "at": [-XE*GS, 0, 0], "dir": [-1, 0, 0]}, "right": {"joins": "wall", "at": [XE*GS, 0, 0], "dir": [1, 0, 0]}}), \
        [L(n, [grp("Gate", x, size=GS)], r, m) for n, x, r, m in (("Stone", stone, .9, 0), ("Brick", brick, .9, 0), ("Wood", wood, .7, 0), ("Tile", tile, .7, 0), ("Plaster", plaster, .9, 0), ("Wood_left", wl, .7, 0), ("Metal_left", ml, .5, 1), ("Wood_right", wr, .7, 0), ("Metal_right", mr, .5, 1))]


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
