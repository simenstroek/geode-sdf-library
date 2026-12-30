"""Sheet 14, rows 5-6: costumes, the princess dress, wings, head bands, clown things, badge, uniforms, doctor coat."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1]), str(pathlib.Path(__file__).resolve().parent)]
from grow_kit import *
import numpy as np
import grow_kit
from redo18 import over_, ovals
from redo43 import U, wall
from gr_10a import Top, Legs, point_collar, lapels, pair, pocket, shade, Cloth, bigger
grow_kit.OUT.clear()   # the imported pieces are not mine

m_ = dict(mirror="x")
PARTY = {"setting": ["home", "shop"]}


def cloth(name, material, shapes, **k): return layer(name, material, shapes, hollow=True, **k)


def disc(n, at, w, h, d, c, **k):
    """Oval plate facing z."""
    return S("cylinder", n, at, [w, d, h], c, axis="z", **k)   # a turned cylinder: size is width, length along the axis, height


# ================================================================ costumes
def body_suit(C, D):
    """The empty onesie of a child: legs, trunk, hanging arms. Metres."""
    trunk = [spl("trunk", [(0, .48, 0, .17), (0, .62, .01, .205), (0, .76, .005, .175), (0, .90, 0, .125)], C, .05)]
    legs = [spl("leg", [(.09, .54, 0, .115), (.13, .34, 0, .098), (.145, .11, 0, .088)], C, .045, **m_)]
    arms = [spl("arm", [(.11, .85, 0, .085), (.23, .74, 0, .074), (.30, .60, .02, .066), (.33, .49, .05, .060)], C, .035, **m_)]
    cuffs = [torus("ankle", [.146, .115, 0], .082, .017, D, **m_)]
    return trunk, legs, arms, cuffs


@piece("bear_costume")
def bear_costume():
    # child's bear onesie 1.28 m: hood with ears, open face, pale belly and muzzle, paws
    C, D, L_, IN = "#8a5a36", "#6b4228", "#d9b184", "#3a2416"
    trunk, legs, arms, cuffs = body_suit(C, D)
    feet = [ball("foot", [.155, .072, .045], [.19, .145, .27], C, blend=.035, **m_)]
    paws = [ball("paw", [.338, .455, .06], [.13, .15, .12], C, blend=.02, **m_)]
    hood = [ball("hood", [0, 1.045, -.005], [.40, .39, .36], C, blend=.035), ball("neck", [0, .90, 0], [.24, .14, .21], C, blend=.04)]
    ears = [grp("ear", [ball("e", [0, 0, 0], [.135, .135, .075], C), ball("in", [0, -.005, .048], [.08, .08, .05], L_, mode="sub")], at=[.145, 1.215, 0], rotate=[0, 0, -25], blend=.015, **m_)]
    opening = [disc("face_rim", [0, 1.005, .2], .245, .245, .30, D, mode="sub", blend=.012), ball("inside", [0, 1.005, .02], [.27, .27, .28], IN, mode="sub")]
    belly = over_("belly", trunk, [disc("where", [0, .66, .2], .26, .34, .4, L_)], .008, L_, .006)
    muzzle = grp("muzzle", [ball("m", [0, 1.185, .145], [.15, .105, .11], L_), ball("nose", [0, 1.205, .198], [.062, .042, .032], IN)])
    eyes = [ball("eye", [.075, 1.228, .138], .030, IN, **m_)]
    seam = [bx("zip", -.008, .008, .46, .84, 0, .4, D, mode="seam", blend=.006)]
    suit = [grp("suit", [*trunk, *legs, *arms, *feet, *paws, *hood, *ears, *opening], blend=.02), belly, muzzle, *eyes, *cuffs]
    pads = [ball("pad", [.155, .045, .165], [.09, .06, .045], L_, **m_)]
    return "Child's bear costume 1.3 m: hooded onesie with round ears, open face under a muzzle, pale belly, paws and feet", [cloth("Fur", "fur", suit + pads)], PARTY


@piece("dinosaur_costume")
def dinosaur_costume():
    # child's dinosaur onesie 1.35 m: the head is the hood, the face looks out of the open jaws, tail on the floor
    C, D, L_, W, IN, SP = "#5c9a3f", "#47802f", "#b9d66a", "#f4f0e0", "#26351c", "#e0b640"
    trunk, legs, arms, cuffs = body_suit(C, D)
    feet = [ball("foot", [.155, .068, .05], [.20, .135, .29], C, blend=.035, **m_)]
    toes = [spl(f"toe{i}", [(.155+x, .040, .165, .026), (.155+x*1.35, .026, .235, .012)], W, .006, **m_) for i, x in enumerate((-.055, 0, .055))]
    hands = [ball("hand", [.338, .455, .065], [.11, .12, .11], C, blend=.02, **m_)]
    claws = [spl(f"claw{i}", [(.338+x, .425, .100, .018), (.338+x*1.3, .375, .132, .010)], W, .004, **m_) for i, x in enumerate((-.030, 0, .030))]
    # head: skull behind, long upper jaw, lower jaw dropped; the mouth is a wedge seen from the side
    UP, LO = [(1.180, .02, .140), (1.180, .16, .105), (1.172, .29, .085)], [(.915, .02, .105), (.882, .15, .084), (.878, .27, .064)]
    head = [ball("skull", [0, 1.11, -.04], [.36, .36, .34], C), spl("upper", [(0, y, z, r) for y, z, r in UP], C, .05),
            spl("lower", [(0, y, z, r) for y, z, r in LO], C, .03), spl("lower_side", [(.052, y, z, r*.85) for y, z, r in LO], C, .03, **m_), spl("upper_side", [(.040, y, z, r*.85) for y, z, r in UP], C, .03, **m_), ball("cheek", [.11, 1.00, -.04], [.15, .25, .20], C, blend=.05, **m_),
            ball("brow", [.092, 1.29, .08], [.13, .11, .12], C, blend=.03, **m_), ball("neck", [0, .90, -.02], [.25, .15, .22], C, blend=.05)]
    wedge = {**poly("mouth", [(.02, 1.005), (.50, .895), (.50, 1.165)], -.3, .3, "#9c3b36"), "mode": "sub", "blend": .01, "rotate": [0, -90, 0]}
    mouth = [wedge, ball("face_hole", [0, 1.01, .02], [.22, .20, .22], IN, mode="sub")]
    teeth = []
    for up_, J, zs in ((1, UP, ((.19, .098), (.27, .082), (.35, .028))), (0, LO, ((.19, .085), (.27, .072), (.325, .022)))):
        for i, (z, x) in enumerate(zs):
            zz = [q[1] for q in J]; y = float(np.interp(z, zz, [q[0] for q in J])); r = float(np.interp(z, zz, [q[2] for q in J]))
            r = max(r if z <= zz[-1] else math.sqrt(max(0, r*r-(z-zz[-1])**2)), x+.005, .05)
            h = math.sqrt(r*r-x*x)
            if up_:
                e = max(y-h, 1.005+(z-.02)*.333); a, b = e+.016, e-.046
            else:
                e = min(y+h, 1.005-(z-.02)*.229); a, b = e-.016, e+.042
            teeth.append(spl(f"tooth{up_}_{i}", [(x, a, z, .021), (x, b, z, .010)], W, **m_))
    eyes = [ball("white", [.100, 1.292, .122], .062, W, **m_), ball("iris", [.104, 1.292, .150], .032, "#2a1c10", **m_)]
    nostrils = [ball("nostril", [.038, 1.240, .335], [.030, .022, .030], IN, **m_)]
    belly = over_("belly", trunk, [disc("where", [0, .66, .2], .25, .40, .4, L_)], .010, L_, .006, cuts=[grp("plates", [bx(f"l{i}", -.2, .2, y, y+.009, -.3, .4, L_) for i, y in enumerate((.56, .65, .74))], mode="sub", blend=.006)])
    tail = [spl("tail", [(0, .56, -.14, .105), (.03, .30, -.29, .085), (.14, .13, -.43, .066), (.33, .065, -.46, .046), (.50, .085, -.36, .020)], C, .04)]
    def spike(n, p, ang, h=.085, r=.034):
        return lathe(n, list(p), [[r, -.02], [r*.55, h*.55], [.008, h]], SP, rotate=[ang, 0, 0])
    spikes = [spike("s0", (0, 1.288, -.04), 0), spike("s1", (0, 1.240, -.140), -40), spike("s2", (0, 1.11, -.200), -88), spike("s3", (0, .80, -.160), -80, .075), spike("s4", (0, .66, -.200), -90, .075),
              spike("s5", (.015, .415, -.285), -55, .07, .03), spike("s6", (.085, .255, -.385), -35, .062, .028), spike("s7", (.23, .145, -.47), -20, .055, .025)]
    suit = [grp("suit", [*trunk, *legs, *arms, *feet, *hands, *head, *tail, *mouth], blend=.02), belly, *teeth, *eyes, *nostrils, *toes, *claws, *spikes, *cuffs]
    return "Child's dinosaur costume 1.35 m: onesie whose hood is a toothed dinosaur head, pale plated belly, clawed hands and feet, spikes and tail", [cloth("Fur", "fur", suit)], PARTY


@piece("ghost_costume")
def ghost_costume():
    # sheet ghost 1.4 m: a white sheet over an invisible child, two eye holes, arms out under it
    C, SH, IN = "#eef0f2", "#c9ced6", "#1c1c22"
    body = [lathe("drape", [0, 0, 0], [[.335, .06], [.300, .22], [.235, .55], [.195, .85], [.185, 1.02], [.165, 1.10]], C, blend=.05), ball("head", [0, 1.19, 0], [.38, .44, .37], C, blend=.07)]
    arms = [spl("arm", [(.08, 1.02, 0, .115), (.27, .92, 0, .085), (.42, .80, .02, .055), (.50, .70, .03, .022)], C, .09, **m_),
            spl("web", [(.15, .90, 0, .085), (.30, .76, 0, .060), (.45, .73, .02, .030)], C, .09, **m_), spl("hang", [(.30, .86, 0, .070), (.34, .66, .0, .045), (.345, .50, 0, .016)], C, .06, **m_)]
    folds = []
    for i, (a, low, top, r) in enumerate(((8, .02, .80, .060), (52, .10, .90, .055), (92, .01, .72, .058), (138, .09, .86, .055), (180, .03, .95, .065), (226, .10, .84, .055), (268, .02, .70, .058), (315, .08, .92, .055))):
        s, c = sn(a), cs(a)
        folds.append(spl(f"fold{i}", [(.14*s, top, .14*c, .030), (.22*s, (top+low)*.5, .22*c, r*.85), (.325*s, low+.09, .325*c, r), (.355*s, low+.01, .355*c, .022)], C, .05))
    dents = [spl(f"dent{i}", [(.255*sn(a), .72, .255*cs(a), .012), (.33*sn(a), .42, .33*cs(a), .036), (.385*sn(a), .10, .385*cs(a), .048)], C, .06, mode="sub") for i, a in enumerate((30, 74, 115, 160, 204, 247, 292, 340))]
    under = [lathe("under", [0, 0, 0], [[.285, -.1], [.245, .25], [.17, .65], [.09, .95]], SH, mode="sub")]
    eyes = [ball("eye", [.068, 1.21, .19], [.074, .112, .09], IN, mode="sub", blend=.006, **m_)]
    return "Sheet ghost costume 1.4 m: white sheet with a round head, two dark eye holes, outstretched arms and a wavy folded hem", [cloth("Cotton", "cotton", [grp("sheet", [*body, *arms, *folds, *dents, *under, *eyes])])], {**PARTY, "aka": ["sheet ghost"]}


@piece("pumpkin_costume")
def pumpkin_costume():
    # pumpkin tunic 70 cm: a padded ribbed ball, open at neck, arms and legs, carved face, leaf collar
    C, G, GD, IN = "#ee7d20", "#4c8b35", "#3b7029", "#2a170c"
    lobes = [ball(f"lobe{i}", [.105*sn(a), .325, .085*cs(a)], [.46, .66, .42], C, blend=.012, rotate=[0, a, 0]) for i, a in enumerate(range(0, 360, 36))]
    core = ball("core", [0, .325, 0], [.56, .62, .46], C, blend=.02)
    holes = [cyl("neck", [0, .70, 0], .135, .30, "#b9540f", mode="sub", blend=.015), bx("hem", -.5, .5, -.2, .055, -.5, .5, "#b9540f", mode="sub", blend=.02),
             ball("inside", [0, .325, 0], [.55, .57, .43], IN, mode="sub"), cyl("legs", [0, .03, 0], .17, .12, IN, mode="sub"),
             disc("arm_holes", [0, 0, 0], .1, .1, .1, C) if False else S("cylinder", "arms", [0, .43, 0], [.15, 1.2, .17], "#b9540f", axis="x", mode="sub", blend=.012)]
    ribs = [bx(f"rib{a}", -.006, .006, -.1, .75, -.6, .6, "#c45f10", rotate=[0, a, 0], mode="seam", blend=.022) for a in (18, 54, 90, 126, 162)]
    for r_ in ribs: r_["at"] = [0, .325, 0]
    cut = lambda n, pts: {**poly(n, pts, .05, .6, IN), "mode": "sub"}
    face = [cut("eye_l", [(-.165, .385), (-.045, .385), (-.095, .485)]), cut("eye_r", [(.045, .385), (.165, .385), (.095, .485)]), cut("nose", [(-.042, .300), (.042, .300), (0, .365)]),
            cut("mouth_m", [(-.09, .150), (.09, .150), (.09, .230), (-.09, .230)]), cut("mouth_l", [(-.195, .275), (-.085, .150), (-.085, .230)]), cut("mouth_r", [(.085, .150), (.195, .275), (.085, .230)])]
    teeth = [bx("tooth_t", -.065, -.015, .195, .232, .165, .232, C), bx("tooth_b", .020, .070, .148, .185, .165, .228, C)]
    leaves = []
    for i, a in enumerate(range(0, 360, 45)):
        L = .23 if i % 2 == 0 else .17
        leaves.append(grp(f"leaf{i}", [grp("tip", [almond("blade", [0, L*.5, 0], .052, L*.55, .022, G if i % 2 == 0 else GD, round=.004)], at=[0, .640, .120], rotate=[124 if i % 2 == 0 else 112, 0, 0])], rotate=[0, a, 0]))
    collar = torus("collar", [0, .628, 0], .142, .015, GD)
    return "Pumpkin costume 70 cm: padded ribbed orange body with a cut jack-o-lantern face, arm holes and a collar of green leaves", [cloth("Cloth", "cotton", [grp("pumpkin", [*lobes, core, *ribs, *holes, *face]), *teeth, collar, *leaves])], PARTY


@piece("hot_dog_costume")
def hot_dog_costume():
    # hot dog suit 1.45 m: sausage with a face hole between two bun halves, mustard zigzag, sleeves
    SA, B_, BI, MU, SL, IN = "#c4532f", "#d8963f", "#f0cf85", "#f3c318", "#6b3a2c", "#3a1a12"
    saus = [spl("sausage", [(0, .135, .05, .135), (0, .45, .075, .145), (0, 1.00, .075, .145), (0, 1.31, .05, .135)], SA)]
    hole = [disc("face", [0, 1.155, .22], .165, .215, .30, IN, mode="sub", blend=.015)]
    bun = [spl("bun", [(.155, .30, 0, .105), (.19, .50, .005, .135), (.195, .95, .005, .135), (.160, 1.16, 0, .100)], B_, **m_)]
    crumb = over_("crumb", bun, [bx("where", -.32, .32, .1, 1.35, .065, .4, BI)], .008, BI, .012)
    ys = (.29, .39, .49, .59, .69, .79, .89, .99)
    mus = spl("mustard", [(.062*(1 if i % 2 else -1), y, .222, .026) for i, y in enumerate(ys)], MU, .004)
    arms = [spl("sleeve", [(.22, .93, -.04, .065), (.33, .74, -.02, .055), (.385, .50, 0, .050)], SL, .02, **m_), torus("cuff", [.386, .50, 0], .040, .016, shade(SL, .75), **m_)]
    return "Hot dog costume 1.45 m: a tall sausage with a face opening between two bun halves, a mustard zigzag down the front and brown sleeves", [cloth("Foam", "foam", [grp("body", [*saus, *hole]), *bun, crumb, mus]), cloth("Cloth", "cotton", arms)], PARTY


@piece("princess_dress")
def princess_dress():
    # child's ball gown 1.15 m: full skirt in folds, looped overskirt, laced bodice, puff sleeves
    P_, PD, PL, IN = "#f2a7c0", "#e287a8", "#fbd3e0", "#b8607f"
    sk = [lathe("skirt", [0, 0, 0], [[.445, 0], [.425, .045], [.320, .30], [.225, .56], [.135, .74], [.100, .81]], P_)]
    for i, a in enumerate(range(0, 360, 30)):
        s, c = sn(a+8), cs(a+8)
        sk.append(spl(f"fold{i}", [(.115*s, .72, .115*c, .012), (.245*s, .46, .245*c, .028), (.350*s, .24, .350*c, .042), (.428*s, .045, .428*c, .045)], P_, .035))
    under = [lathe("under", [0, 0, 0], [[.40, -.05], [.29, .28], [.17, .58], [.07, .76]], IN, mode="sub"), bx("floor", -.6, .6, -.3, .004, -.6, .6, P_, mode="sub")]
    over = [grp("overskirt", [lathe("drape", [0, 0, 0], [[.268, .48], [.245, .58], [.150, .75], [.108, .815]], PD),
                              *[ball(f"scoop{i}", [.30*sn(a), .43, .30*cs(a)], [.26, .25, .26], PD, mode="sub") for i, a in enumerate((0, 72, 144, 216, 288))],
                              lathe("hollow", [0, 0, 0], [[.22, .35], [.19, .58], [.09, .76]], IN, mode="sub")])]
    swags = [spl(f"swag{i}", [(.262*sn(a), .550, .262*cs(a), .012), (.280*sn(a+36), .505, .280*cs(a+36), .022), (.262*sn(a+72), .550, .262*cs(a+72), .012)], PL, .02) for i, a in enumerate((0, 72, 144, 216, 288))]
    rows = [(.79, .105, .085, 0), (.86, .100, .080, 0), (.96, .135, .098, .004), (1.02, .158, .090, 0), (1.07, .150, .060, -.006)]
    bod = ovals("bodice", rows, P_, .02)
    neck = [disc("scoop_f", [0, 1.10, .11], .17, .14, .16, IN, mode="sub", blend=.008), disc("scoop_b", [0, 1.11, -.11], .15, .10, .16, IN, mode="sub", blend=.008), cyl("neck_in", [0, 1.09, -.005], .052, .12, IN, mode="sub")]
    puffs = [ball("puff", [.182, 1.035, -.005], [.155, .135, .140], P_, blend=.03, **m_)]
    armh = [ball("arm_hole", [.24, .985, 0], [.085, .075, .075], IN, mode="sub", **m_)]
    cuffs = [torus("cuff", [.226, .992, 0], .040, .011, PL, **m_)]
    waist = spl("waist", [(-.108, .825, .0, .015), (-.075, .805, .066, .015), (0, .775, .098, .015), (.075, .805, .066, .015), (.108, .825, 0, .015), (.075, .815, -.068, .015), (0, .81, -.092, .015), (-.075, .815, -.068, .015), (-.108, .825, 0, .015)], PL, .004)
    panel = over_("stomacher", bod, [poly("v", [(-.016, .785), (.016, .785), (.060, .99), (-.060, .99)], 0, .4, PL)], .007, PL, .004)
    lace = []
    for i, y in enumerate((.825, .870, .915, .960)):
        w = .022+.085*(y-.80)
        z = .100 if y < .84 else .095 if y < .9 else .106 if y < .94 else .114
        lace += [rod(f"lace_a{i}", [-w, y-.016, z], [w, y+.022, z], .006, PD, round_=1), rod(f"lace_b{i}", [w, y-.016, z], [-w, y+.022, z], .006, PD, round_=1)]
    return "Princess dress 1.15 m: full pink skirt in soft folds, looped overskirt with swags, laced bodice with a pointed waist and puffed sleeves", [cloth("Silk", "silk", [grp("gown", [*sk, *under]), *over, *swags, grp("top", [*bod, *puffs, *neck, *armh]), panel, *lace, waist, *cuffs])], PARTY


# ================================================================ wings
def scaled(pts, f, o): return [(o[0]+(x-o[0])*f, o[1]+(y-o[1])*f) for x, y in pts]


@piece("fairy_wings")
def fairy_wings():
    # dress-up fairy wings 70 cm wide, 56 cm high: four rounded wings with coloured panels and veins, pink knot
    RIM, BL, PK, YE, W, KN = "#b9a4dd", "#a3cdee", "#f0b6d6", "#f7e6a6", "#f6f3ff", "#ee8fbb"
    Y = .255
    up_ = [(.015, Y+.010), (.110, Y+.010), (.270, Y+.075), (.350, Y+.220), (.340, Y+.285), (.265, Y+.300), (.150, Y+.230), (.045, Y+.095)]
    low = [(.015, Y-.010), (.030, Y-.150), (.075, Y-.240), (.160, Y-.250), (.228, Y-.195), (.232, Y-.110), (.130, Y-.025)]
    half = []
    for n, pts, o, hub, cols, veins in (("u", up_, (.20, Y+.165), (.02, Y+.01), (PK, BL), [(.315, Y+.265), (.335, Y+.205), (.265, Y+.110), (.230, Y+.262), (.135, Y+.195)]),
                                        ("l", low, (.135, Y-.130), (.02, Y-.01), (BL, PK), [(.205, Y-.115), (.190, Y-.200), (.125, Y-.235), (.065, Y-.185)])):
        half += [poly(n+"rim", pts, -.0055, .0055, RIM, soft=.02), poly(n+"panel", scaled(pts, .88, o), -.0068, .0068, cols[0], soft=.025), poly(n+"heart", scaled(pts, .52, o), -.0080, .0080, cols[1], soft=.03),
                 poly(n+"eye", scaled(pts, .22, o), -.0090, .0090, YE, soft=.03)]
        for i, v in enumerate(veins):
            mid = ((hub[0]+v[0])/2, (hub[1]+v[1])/2+(.02 if n == "u" else -.012)*(1 if i % 2 else -.3))
            for side, z in (("f", .0085), ("b", -.0085)):
                half += [rod(f"{n}v{side}{i}", [*hub, z], [*mid, z], .0028, W, round_=1), rod(f"{n}w{side}{i}", [*mid, z], [*v, z], .0028, W, round_=1)]
    wings = grp("wings", half, mirror="x")
    knot_ = [ball("knot", [0, Y, 0], [.075, .095, .045], KN), ball("tie", [.028, Y+.035, .008], [.05, .032, .025], PK, **m_),
             grp("loop", [torus("ring", [0, 0, 0], .060, .0065, KN, axis="x")], at=[.028, Y-.01, -.068], **m_)]
    return "Fairy wings 70 cm wide: two large upper and two small lower wings in pastel panels with white veins, a pink knot and two elastic loops", [layer("Plastic", "plastic", [wings]), layer("Cloth", "cotton", knot_)], PARTY


@piece("angel_wings")
def angel_wings():
    # angel wings 1.15 m wide, 90 cm high: arched top, three layers of broad feathers
    C, C2, C3, ST = "#f7f7f4", "#ebecea", "#fdfdfb", "#d8d8d4"
    arch = [(.035, .655), (.12, .815), (.27, .895), (.40, .850), (.465, .720)]
    def feather(n, x, y, ang, L, w, z, c, d=.018):
        return grp(n, [disc("f", [0, -L*.45, 0], 2*w, L*1.10, d, c, round=.006)], at=[x, y, z], rotate=[0, 0, ang])
    # flight feathers, from the body out: (root x, root y, lean outwards, length, half width)
    long_ = [(.050, .640, -8, .26, .038), (.085, .655, -1, .34, .042), (.130, .680, 3, .43, .046), (.185, .710, 6, .54, .048), (.245, .735, 9, .65, .050), (.305, .755, 12, .71, .050),
             (.360, .760, 16, .70, .048), (.410, .750, 21, .62, .045), (.445, .730, 29, .47, .040)]
    half = [feather(f"long{i}", x, y, a, L, w, (i % 2)*.006-.003, C if i % 2 else C2) for i, (x, y, a, L, w) in enumerate(long_)]
    for side, sg in (("f", 1), ("b", -1)):
        for i, (x, y, a, L, w) in enumerate(long_):
            half.append(feather(f"mid{side}{i}", x, y+.030, a+3, L*.52, w*.95, sg*(.015+(i % 2)*.004), C3 if i % 2 else C))
        for i, (x, y, a, L) in enumerate(((.065, .710, 5, .16), (.130, .775, 15, .19), (.205, .830, 25, .22), (.290, .855, 34, .24), (.370, .845, 38, .24), (.430, .795, 30, .23))):
            half.append(feather(f"top{side}{i}", x, y, a, L, .042, sg*(.029+(i % 2)*.004), C3 if i % 2 else C2))
    half.append(spl("bone", [(x, y, 0, r) for (x, y), r in zip(arch, (.040, .052, .054, .046, .024))], C3, .02))
    wings = grp("wings", half, mirror="x")
    mid_ = [ball("harness", [0, .655, 0], [.11, .11, .065], C3, blend=.02), grp("loop", [torus("ring", [0, 0, 0], .085, .010, ST, axis="x")], at=[.040, .61, -.095], **m_)]
    return "Angel wings 1.15 m wide: a pair of arched white wings in three layers of broad pointed feathers, joined in the middle with two shoulder loops", [layer("Feather", "feather", [wings, *mid_])], PARTY


# ================================================================ head bands and clown things
def band(r, c, a=.066, b=.135):
    """Head band standing on its two ends: half width a, top at about b."""
    cy = b-a*1.02
    pts = [(-a*.66, .006, 0), (-a*.93, cy*.55, 0)] + [(a*math.sin(t), cy+a*1.02*math.cos(t), 0) for t in np.radians(np.linspace(-90, 90, 9))] + [(a*.93, cy*.55, 0), (a*.66, .006, 0)]
    return bent("band", pts, r, c, f=.012)


@piece("devil_horns")
def devil_horns():
    # head band 13 cm wide with two 8 cm horns
    R_, RD = "#d3202c", "#a5141f"
    horns = fine("horns", [spl("horn", [(.040, .119, 0, .0165), (.067, .143, 0, .0150), (.078, .170, 0, .0095), (.068, .202, 0, .0022)], R_, **m_),
                           spl("foot", [(.036, .126, 0, .0062), (.048, .121, 0, .0062)], RD, .002, **m_)], 10)
    return "Devil horns: a thin red head band with two curved pointed horns", [layer("Plastic", "plastic", [band(.0047, R_), horns])], {**PARTY, "mount": "surface", "sockets": {"worn": {"fits": "head", "at": [0, .06, 0], "size": .14}}}


@piece("bunny_ears")
def bunny_ears():
    # head band 13 cm wide with two 17 cm plush ears
    W, PK = "#f4f2ee", "#f3a9bd"
    ears = [grp("ear", [grp("shell", [ball("e", [0, .085, 0], [.070, .185, .032], W), ball("dish", [0, .086, .026], [.047, .145, .030], PK, mode="sub")]),
                        ball("lining", [0, .086, .0045], [.043, .137, .015], PK)], at=[sg*.042, .122, 0], rotate=[0, 0, -sg*(14 if sg > 0 else 17)]) for sg in (1, -1)]
    base = [ball("base", [.044, .128, 0], [.040, .040, .032], W, blend=.008, **m_)]
    return "Bunny ears: a plush white head band with two tall ears lined in pink", [layer("Fur", "fur", [band(.0095, W), *ears, *base])], {**PARTY, "mount": "surface", "sockets": {"worn": {"fits": "head", "at": [0, .06, 0], "size": .13}}}


@piece("clown_nose")
def clown_nose():
    # red foam ball 5 cm, slit and hollow at the back
    C, D = "#dd2730", "#9c1620"
    nose = [ball("nose", [0, .025, 0], .05, C), ball("hole", [0, .025, -.027], .026, D, mode="sub", blend=.002), bx("slit", -.0028, .0028, .010, .040, -.04, -.010, D, mode="sub", round=.2)]
    return "Clown nose 5 cm: red foam ball with a slit hollow at the back to pinch onto the nose", [layer("Foam", "foam", nose, rough=.9)], {"mount": "surface", "setting": ["home", "shop"], "aka": ["red nose"]}


@piece("clown_wig")
def clown_wig():
    # rainbow curly wig 34 cm: a cap of round curls, the face side open
    COLS = ["#e8352e", "#f5871f", "#f8d21c", "#4cb648", "#2b8fe0", "#8a4fc0"]
    cy, R_ = .165, .135
    curls, N = [], 190
    for i in range(N):
        y = 1-2*(i+.5)/N; q = math.sqrt(1-y*y); a = i*2.39996
        x, z = q*math.sin(a), q*math.cos(a)
        if y < -.78 or (z > .34 and y < .46 and abs(x) < .80): continue
        v = y + .22*x
        col = COLS[0 if v > .68 else 1 if v > .40 else 2 if v > .10 else 3 if v > -.20 else 4 if v > -.50 else 5]
        d = .066 + .008*((i*7) % 3)/2
        k = 1+.085*(((i*5) % 7)/3-1)
        curls.append(ball(f"curl{i}", [R_*x*1.05*k, cy+R_*y*k, R_*z*k], d*.94, col, blend=0))
    low = min(c["at"][1]-c["size"][1]/2 for c in curls)
    for c in curls: c["at"][1] = round(c["at"][1]-low, 5)
    I = "#5a3550"
    lining = grp("lining", [ball("cap", [0, cy-low, 0], [.27, .255, .255], I), ball("in", [0, cy-low, 0], [.232, .218, .218], I, mode="sub"),
                            S("cylinder", "face", [0, cy-low-.065, .12], [.20, .23, .2], I, axis="z", mode="sub"), bx("neck", -.09, .09, -.05, cy-low-.075, -.08, .2, I, mode="sub")])
    return "Clown wig 34 cm: big round mop of curls in rainbow colours, open at the face", [layer("Synthetic", "synthetic", [*curls, lining], rough=.9)], {**PARTY, "mount": "surface", "sockets": {"worn": {"fits": "head", "at": [0, round(cy-low-.05, 4), .02], "size": .19}}}


# ================================================================ badge
def shield(n, f, z0, z1, c, **k):
    """The outline of a police shield at f times its size, about (0, .042)."""
    s = lambda pts: [(x*f, .042+(y-.042)*f) for x, y in pts]
    low = poly("low", s([(0, 0), (.015, .0055), (.0255, .014), (.0315, .026), (.033, .042), (-.033, .042), (-.0315, .026), (-.0255, .014), (-.015, .0055)]), z0, z1, c)
    mid = poly("mid", s([(-.033, .040), (.033, .040), (.028, .060), (-.028, .060)]), z0, z1, c)
    top = poly("top", s([(-.028, .058), (.028, .058), (.036, .078), (-.036, .078)]), z0, z1, c)
    scoops = [disc(f"scoop{i}", [sg*.0175*f, .042+(.0385)*f, (z0+z1)/2], .032*f, .013*f, z1-z0+.004, c, mode="sub") for i, sg in enumerate((1, -1))]
    return grp(n, [low, mid, top, *scoops], **k)


@piece("police_badge")
def police_badge():
    # metal shield badge 7 x 8.4 cm: raised rim, star in a ring, two blank ribbons, pin behind
    S1, S2, S3 = "#c9ced4", "#a7aeb8", "#e4e7ea"
    plate = [shield("plate", 1.0, -.004, .003, S1), shield("field", .84, .0012, .02, S2, mode="sub")]
    star = []
    for i in range(5):
        a = math.radians(72*i); u = (math.sin(a), math.cos(a)); v = (u[1], -u[0]); O = (0, .040)
        p = lambda r, s: (O[0]+u[0]*r+v[0]*s, O[1]+u[1]*r+v[1]*s)
        star.append(poly(f"ray{i}", [p(-.001, 0), p(.0048, .0048), p(.0145, 0), p(.0048, -.0048)], .0008, .0048, S3))
    ringo = torus("ring", [0, .040, .0018], .0168, .0014, S3, axis="z")
    def rib(n, y, w, lift):
        # a flat blank scroll, arched, with notched ends
        mid = poly(n, [(-w*.55, y-.0042+lift), (w*.55, y-.0042+lift), (w*.55, y+.0042+lift), (-w*.55, y+.0042+lift)], -.001, .0042, S3)
        ends = grp(n+"_ends", [poly("e", [(w*.5, y-.0042+lift), (w+.004, y-.0062-lift), (w+.004, y+.0022-lift), (w*.5, y+.0042+lift)], -.001, .0034, S3),
                               bx("notch", w+.001, w+.01, y-.0035-lift, y-.0005-lift, -.01, .01, S3, mode="sub")], mirror="x")
        return [mid, ends]
    fine_ = [*rib("upper", .0635, .019, .0012), *rib("lower", .0185, .0145, -.0012)]
    pin = [bx("clasp", -.012, .012, .046, .056, -.007, -.003, S2, round=.3)]
    return "Police badge 8 cm: silver shield with a raised rim, a five pointed star in a ring and two blank ribbons", [layer("Steel", "steel", [grp("shield", plate), ringo, *star, *fine_, *pin], rough=.3, metal=.7)], {"mount": "surface", "aka": ["badge", "sheriff badge"]}


# ================================================================ uniforms and the doctor coat
def placed(n, shapes, y): return U(n, shapes, .1, (0, y/10, 0))


@piece("police_uniform")
def police_uniform():
    # navy uniform 1.55 m without the wearer: short sleeved shirt, belted trousers, shoes, the peaked cap at the feet
    C, CL, BK, SI, GO = "#41599a", "#5069ab", "#22242b", "#cdd2d8", "#d9b04a"
    Lg = Legs(C, [(8.2, .93, -.03, .94), (6.6, 1.02, .02, .80), (4.6, 1.10, .06, .66), (2.6, 1.17, .04, .60), (.8, 1.22, .04, .55), (-.4, 1.23, .04, .55)], hip=.94)
    creases = [Lg.line(f"crease{sg}", [(sg*1.0, 7.0), (sg*1.12, 4.0), (sg*1.22, .7)], shade(C, 1.5), .06) for sg in (1, -1)]
    trousers = Lg.done([*creases, Lg.line("fly", [(0, 9.3), (0, 7.6)], w=.06)], [])
    T = Top(C, S=5.7, hw=1.55, ww=1.56, cw=1.95, d=.92, slv="short", r=(.55, .38), end=2.9, out=2.85)
    col, neck = point_collar(T, CL, w=.66, drop=.7, reach=1.15, rise=.08)
    pk = [pair(T, "pockets", .95, 3.0, .95, .95, CL, .06), pair(T, "flaps", .95, 3.62, 1.05, .32, shade(C, 1.45), .11)]
    ep = [T.strap(f"epaulette{sg}", [(sg*.95, T.S-.02), (sg*1.35, T.S-.2), (sg*1.70, T.S-.45)], .2, shade(C, 1.45)) for sg in (1, -1)]
    plk = [T.vline(f"plk{sg}", sg*.2, 0, T.S-.8) for sg in (1, -1)]
    shirt = T.done([*pk, *ep, *plk, *T.seams()], [], col, neck)
    cuffs = grp("cuffs", [*T.cuffs(CL, .3), *T.ends(shade(C, .6))])
    zf = lambda x, y, up_=0: float(T.F.at(T.fr, [(x, y)])[0][0, 2])+up_
    bt = [T.button(f"b{i}", 0, y, SI, .11, .05) for i, y in enumerate((4.6, 3.7, 2.8, 1.9, 1.0))]
    z = zf(.95, 4.25, .1)
    badge = [poly("badge", [(.95, 3.90), (1.22, 4.18), (1.23, 4.55), (.67, 4.55), (.68, 4.18)], z-.12, z+.02, SI, soft=.04), ball("boss", [.95, 4.28, z+.02], [.22, .22, .1], GO)]
    patches_ = [grp(f"patch{sg}", [disc("p", [0, 0, 0], .58, .68, .16, GO), disc("q", [0, 0, .06], .34, .42, .12, C)], at=[float(v) for v in T.TU[q].on(.42, sg*78, .0)[0]], rotate=[0, sg*78, 0]) for q, sg in (("L", 1), ("R", -1))]
    hipz = 1.04
    belt = Lg.band("belt", 9.25, 9.95, BK, .17)
    gear = [box(f"pouch{i}", [x, 9.25, z_], [.62, .95, .50], BK, round=.25) for i, (x, z_) in enumerate(((1.35, .95), (-.95, 1.08)))]
    gear += [box("holster", [-1.98, 8.75, .15], [.50, 1.45, .75], BK, round=.3), box("grip", [-2.02, 9.65, .0], [.34, .55, .42], "#3a3c44", round=.3, rotate=[12, 0, 0])]
    bz = float(Cloth(bigger(Lg.hip, .17)).at(Cloth.fr, [(0, 9.6)])[0][0, 2])
    buckle = grp("buckle", [box("frame", [0, 9.6, bz], [.80, .62, .18], SI, round=.3), box("hole", [0, 9.6, bz+.1], [.46, .32, .16], BK, mode="sub")])
    shoes = [spl("shoe", [(1.23, .42, -.25, .50), (1.27, .34, .55, .44), (1.30, .30, 1.05, .34)], BK, .1, **m_), bx("sole", .75, 1.80, 0, .16, -.72, 1.36, "#101115", round=.5, **m_)]
    cap = grp("cap", [lathe("crown", [0, 0, 0], [[.92, .34], [.95, .70], [1.30, 1.05], [1.28, 1.20], [.80, 1.36]], C),
                      lathe("band", [0, 0, 0], [[.98, .26], [1.00, .66]], BK), lathe("foot", [0, 0, 0], [[.90, 0], [.94, .30]], BK),
                      S("cylinder", "peak", [0, .14, .72], [1.75, .16, 1.30], BK, round=.3), lathe("badge", [0, .78, 1.04], [[.20, -.06], [.24, .06], [.12, .14]], SI, rotate=[75, 0, 0])], at=[2.90, 0, .75], rotate=[0, 8, 0])
    cl = [*U("legs", [trousers]), *placed("shirt", [*shirt, cuffs, *patches_], 9.25), *U("cap", [cap])]
    return "Police uniform 1.55 m with nobody in it: navy short sleeved shirt with badge and shoulder patches, duty belt, creased trousers, black shoes, the peaked cap by the feet", [cloth("Cotton", "cotton", cl),
            layer("Leather", "leather", [*U("belt", [belt, *gear]), *U("shoes", shoes)]), layer("Steel", "steel", [*placed("metal", [*bt, *badge], 9.25), *U("buckle", [buckle])], rough=.3, metal=.7)], PARTY


@piece("firefighter_uniform")
def firefighter_uniform():
    # turnout gear 1.7 m: tan coat and trousers with reflective bands, knee patches, gloves, boots, helmet at the feet
    C, CD, YE, SI, BK, RD, GO = "#bd8c4c", "#94682f", "#d8e83a", "#cfd5d8", "#2a2a2e", "#d2342a", "#e0b54a"
    Lg = Legs(C, [(8.2, .98, -.03, 1.02), (6.6, 1.10, .02, .92), (4.6, 1.20, .08, .82), (2.6, 1.28, .05, .80), (1.4, 1.30, .06, .76), (.3, 1.30, .06, .76)], wall_=.15)
    knees = [over_(f"knee{i}", [Lg.legs[i]], [box("r", [sg*1.2, 3.55, 1.0], [1.15, 1.55, 1.9], BK, round=.3)], .10, BK, .05) for i, sg in enumerate((1, -1))]
    lb = lambda n, y0, y1, c, rise: Lg.band(n, y0, y1, c, rise, Lg.legs)
    pk = [over_(f"cargo{i}", [Lg.legs[i]], [box("r", [sg*2.3, 5.4, .1], [2.2, 1.5, 1.5], C, round=.1)], .18, CD, .07) for i, sg in enumerate((1, -1))]
    trousers = Lg.done([*knees, *pk, lb("tape", 1.45, 2.15, YE, .09), lb("tape_s", 1.68, 1.92, SI, .13)], [], hem=1.0)
    T = Top(C, S=7.6, hw=2.12, ww=1.98, cw=2.18, d=1.18, r=(.76, .54), end=1.5, out=3.15, wall_=.17)
    y_ = 1.0
    both = lambda n, rows, c, g: T.patch(n, [box(f"b{i}", [0, (p_+q_)/2, 0], [18, q_-p_, 9], c) for i, (p_, q_) in enumerate(rows)], c, g)
    tape = [both("tape", ((.75, 1.55), (4.15, 4.85)), YE, .095), both("tape_s", ((1.02, 1.28), (4.38, 4.62)), SI, .135)]
    arms_ = list(T.sleeves)
    for i, (n, a, b, c, g) in enumerate((("sl", 2.2, 2.9, YE, .08), ("sl_s", 2.43, 2.67, SI, .12))):
        tape.append(over_(n, arms_, [box(f"b{sg}", [sg*3.3, (a+b)/2, 0], [2.6, b-a, 6], c) for sg in (1, -1)], g, c, .02))
    pk2 = [pair(T, "pockets", 1.20, 2.55, 1.30, 1.40, C, .14), pair(T, "flaps", 1.20, 3.35, 1.45, .40, CD, .22)]
    front = [T.band("placket", .1, T.S-.3, CD, .17, x=.28)]
    collar = [spl("collar", [(x, T.S+y, z, .30) for x, y, z in ((.14, .10, .62), (.66, .42, .34), (.68, .50, -.40), (0, .55, -.68), (-.68, .50, -.40), (-.66, .42, .34), (-.14, .10, .62))], CD, .08)]
    coat = T.done([*tape, *pk2, *front], [], collar, T.neck(.66)[1])
    cuffs = grp("cuffs", [*T.cuffs(BK, .35, .03), *T.ends("#4a3418")])
    gloves = [grp("glove"+q, [spl("palm", [(sg*3.12, 1.75, .28, .30), (sg*3.18, 1.10, .34, .40), (sg*3.20, .55, .36, .30)], BK), spl("thumb", [(sg*2.98, 1.20, .50, .18), (sg*2.80, .75, .66, .15)], BK, .1)]) for q, sg in (("L", 1), ("R", -1))]
    bt = [T.button(f"clip{i}", .02, y, BK, .18, .2) for i, y in enumerate((6.2, 5.4, 3.3, 2.2))]
    boots = [spl("foot", [(1.30, .60, -.15, .62), (1.34, .50, .60, .60), (1.38, .42, 1.10, .46)], BK, .1, **m_), cyl("shaft", [1.30, 1.0, .05], .62, 1.3, BK, round=.15, **m_), bx("sole", .66, 2.02, 0, .24, -.72, 1.62, "#d0a53a", round=.5, **m_)]
    helmet = grp("helmet", [ball("dome", [0, .55, 0], [2.0, 2.3, 2.25], RD), bx("under", -2, 2, -2, .55, -2, 2, RD, mode="sub"),
                            S("cylinder", "brim", [0, .55, -.15], [2.55, .22, 3.0], RD, round=.4), spl("comb", [(0, 1.05, 1.02, .16), (0, 1.72, .35, .18), (0, 1.66, -.55, .18), (0, 1.00, -1.08, .16)], RD, .06),
                            poly("front", [(-.34, .80), (0, .62), (.34, .80), (.30, 1.45), (-.30, 1.45)], .92, 1.20, GO, soft=.06), ball("boss", [0, 1.10, 1.18], [.32, .32, .12], SI)], at=[3.3, -.25, 1.05], rotate=[0, 10, 0], size=1.2)
    cl = [*U("legs", [trousers]), *placed("coat", [*coat, cuffs], 8.1)]
    return "Firefighter turnout gear 1.75 m with nobody in it: tan coat and trousers with yellow reflective bands, pockets and knee patches, black gloves and boots, red helmet by the feet", [cloth("Cloth", "cotton", cl),
            layer("Leather", "leather", [*placed("gloves", gloves, 8.1), *U("boots", boots)]), layer("Plastic", "plastic", U("helmet", [helmet])), layer("Steel", "steel", placed("clips", bt, 8.1), rough=.35, metal=.6)], PARTY


@piece("doctor_coat")
def doctor_coat():
    # white doctor's coat 1.03 m: notched lapels, three buttons, breast and hip pockets, stethoscope round the neck
    C, TU_, BK, SI = "#f1f4f6", "#c9d2da", "#3c4048", "#c5cad0"
    T = Top(C, S=9.6, hw=2.20, ww=1.82, cw=2.02, d=.90, r=(.60, .42), end=3.1, out=3.0, wall_=.13)
    y0 = 6.5
    col = lapels(T, "#fbfcfd", y0, w=1.30, rise=.10, top_w=1.10)
    pk = [pair(T, "pockets", 1.22, 2.55, 1.35, 1.75, C, .09), pocket(T, "breast", 1.08, 6.25, 7.30, .95, C, .07)]
    hems = [T.hline(f"pk{sg}", sg*1.22, 3.30, 1.38, TU_, w=.07) for sg in (1, -1)]
    sm = [T.vline("front", -.22, 0, y0, TU_, w=.05), T.hline("breast_hem", 1.08, 7.12, .97, TU_, w=.05), T.vline("vent", 0, 0, 3.0, TU_, back=True, w=.06)]
    body = T.done([*pk, *hems, *sm, *T.seams(TU_)], T.folds([("f", [(-1.2, 4.6), (-1.45, 4.2), (-1.7, 4.15)], .12)]), col, T.neck(.68, 9.0)[1], vee=[vee_(T, y0, .68, TU_)], inside=TU_)
    cuffs = grp("cuffs", [*T.cuffs("#e6ebee", .45, .025), *T.ends(TU_)])
    bt = [T.button(f"b{i}", .06, y, "#d5dbe0", .16, .05) for i, y in enumerate((5.9, 4.6, 3.3))]
    zf = lambda x, y, up_=.0: float(T.F.at(T.fr, [(x, y)])[0][0, 2])+up_
    def run_(pts, up_=.14): return [(x, y, zf(x, y, up_), .11) for x, y in pts]
    steth = [spl("tube_l", [(0, 9.95, -.80, .11), (-.62, 9.85, -.42, .11), *run_([(-.88, 9.0), (-1.05, 8.0), (-1.08, 7.0), (-.98, 6.35)])], BK, .02),
             spl("tube_r", [(0, 9.95, -.80, .11), (.62, 9.85, -.42, .11), *run_([(.90, 9.0), (1.12, 8.2), (1.25, 7.6)])], BK, .02)]
    ears_ = [spl("yoke", [(-.98, 6.40, zf(-.98, 6.35, .16), .08), (-1.30, 5.85, zf(-1.3, 5.85, .16), .08), (-1.20, 5.35, zf(-1.2, 5.35, .17), .10)], SI, .02),
             spl("yoke2", [(-.98, 6.40, zf(-.98, 6.35, .16), .08), (-.68, 5.85, zf(-.68, 5.85, .16), .08), (-.74, 5.35, zf(-.74, 5.35, .17), .10)], SI, .02)]
    z = zf(1.25, 7.45, .18)
    head = [lathe("chestpiece", [1.25, 7.42, z], [[.26, -.12], [.34, .0], [.30, .08], [.14, .12]], SI, rotate=[90, 0, 0]), disc("skin", [1.25, 7.42, z+.13], .32, .32, .05, BK)]
    return "Doctor's white coat 1 m: notched lapels, three buttons, breast and two hip pockets, long sleeves, a stethoscope round the neck", [cloth("Cotton", "cotton", U("coat", [*body, cuffs])),
            layer("Plastic_buttons", "plastic", U("buttons", bt)), layer("Rubber", "rubber", U("tube", steth), rough=.6), layer("Steel", "steel", U("metal", [*ears_, *head]), rough=.3, metal=.7)], {"setting": ["hospital"]}


def vee_(T, y0, w, c):
    y1 = T.S+.55
    return {**poly("vee", [(-.04, y0), (.04, y0), (w, y1), (-w, y1)], .0, 4, c), "mode": "sub", "blend": .02}


run(__file__)
