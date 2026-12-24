"""HE28 carved showpieces: dragon beam head, roof guardian, wooden phoenix, stone lion, clay storyteller, three watchmen.
Usage: python tools/designs/he28.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)
Each stands in one material and is modelled larger, in a group of size < 1. `volute`, `plates` and `ground_y` are the shared parts."""
import json
from beasts import *
from sdfkit import S, almond
from he08 import tags
from he01 import curl
from he04 import paint, inflate, ovoid
from he27 import Skin2, on, around, cutline, eye as carved_eye
M = dict(mirror="x")
Fr = view = front
def volute(n, F, v, p, r, C, G, d=.06, turns=1.35, w=.014, start=0, hand=1, sink=.004, up_=(0, 1, 0), **k):
    """A snail curl lying on the surface."""
    q, nn = on(F, v, p, -sink); return curl(n, q, frame(nn, up_), r, d, C, G, turns=turns, w=w, start=start, hand=hand, **k)
def plates(n, F, rays, ups, w, h, t, c, tilt=13, lift=.004, blend=0, **k):
    """Scales or body feathers: tilted cushions whose lower edge stands free. ups: the direction towards the root of each."""
    P, N = F.hits(rays); return [ball(f"{n}{i}", R(p+q*lift), R([w, h, t]), c, blend=blend, rotate=frame(q, u, tilt), **k) for i, (p, q, u) in enumerate(zip(P, N, ups))]
def flat(c, y=0): return box("ground", [0, y-5, 0], [20, 10, 20], c, mode="sub")
def beast_paw(n, x, z, w, l, h, C, E, turn=0, toes=4):
    a, b = paw_(n, (x, 0, z), dict(w=w, l=l, h=h, toes=toes, claw=.02, turn=turn, horn=E), C); return a+b


# ---------------------------------------------------------------- dragon beam head: back on z 0, looks along +z
def dragon_head_beam():
    C, G, E = "#94643c", "#432a18", "#ab7b4e"
    neck_p = [(0, .34, -.10, .195), (0, .36, .15, .195), (0, .42, .36, .185), (0, .48, .54, .165)]
    neck = [spl("neck", neck_p, C)]
    skull = [ball("cranium", [0, .575, .58], [.40, .30, .42], C, blend=.05), spl("snout", [(0, .575, .64, .125), (0, .555, .82, .105), (0, .55, .99, .092)], C, .05), box("upper_jaw", [0, .515, .86], [.285, .12, .44], C, round=.6, blend=.04),
             ball("cheek", [.125, .42, .52], [.20, .34, .28], C, blend=.04, **M), spl("jawbone", [(.135, .36, .50, .080), (.128, .270, .67, .066), (.10, .215, .87, .058), (.055, .205, 1.03, .055)], C, .03, **M),
             box("jaw_floor", [0, .225, .82], [.22, .08, .44], C, round=.5, blend=.03, rotate=[6, 0, 0]), box("maw", [0, .37, .80], [.245, .30, .44], C, round=.5, blend=.03)]
    nose = [ball("nose", [0, .632, 1.02], [.215, .155, .17], C, blend=.025), ball("wing", [.080, .612, 1.015], [.125, .125, .155], C, blend=.018, **M)]
    F = Skin2(neck+skull); Fn = Skin2(neck+skull+nose); ar = around(.78); sd = side()
    mouth = grp("mouth", [cyl("corner", [0, .405, .625], .050, 1.4, G, axis="x"), box("roof", [0, .410, .95], [1.4, .10, .66], G, rotate=[-9, 0, 0]), box("mid", [0, .37, .98], [1.4, .12, .60], G, rotate=[2, 0, 0]), box("floor", [0, .335, .95], [1.4, .10, .66], G, rotate=[12, 0, 0])], mode="sub", blend=.012)
    # the lip runs round the corner of the mouth, doubled by a second fold
    up_l = [(0, .505, 1.105), (.075, .500, 1.085), (.128, .505, 1.00), (.140, .485, .90), (.150, .475, .80), (.165, .465, .70), (.190, .425, .605), (.190, .365, .585), (.170, .300, .66), (.150, .262, .78), (.125, .245, .92), (.080, .252, 1.05), (0, .255, 1.085)]
    lip = [spl("lip", [(*p, r) for p, r in zip(up_l, (.026, .026, .025, .023, .024, .026, .030, .030, .027, .024, .023, .022, .022))], E, .010, **M)]
    fold = [lay("cheek_fold", F, sd, [(.80, .545), (.68, .530), (.56, .480), (.515, .395), (.55, .300), (.66, .225), (.80, .195)], [.012, .022, .027, .030, .027, .022, .010], .004, C, .008, **M)]
    fang = lambda n, p: spl(n, p, E, 0, **M)
    teeth = [fang("fang_up", [(.098, .520, 1.055, .036), (.102, .435, 1.075, .029), (.100, .355, 1.060, .010)]), fang("fang_up2", [(.128, .505, .945, .028), (.132, .440, .955, .022), (.130, .385, .945, .010)]),
             fang("fang_low", [(.088, .230, 1.01, .036), (.092, .325, 1.035, .028), (.090, .400, 1.020, .010)]), fang("incisor", [(.030, .51, 1.085, .023), (.030, .45, 1.095, .018), (.030, .425, 1.09, .010)]), fang("incisor_low", [(.030, .25, 1.055, .021), (.030, .305, 1.06, .017), (.030, .33, 1.055, .010)]),
             *[ball(f"molar_up{i}", [.142+.004*i, .452-.008*i, .868-.068*i], [.045, .085, .060], E, **M) for i in range(4)], *[ball(f"molar_low{i}", [.128+.010*i, .283+.010*i, .915-.072*i], [.045, .085, .062], E, **M) for i in range(4)]]
    tongue = [spl("tongue", [(0, .315, .60, .060), (0, .300, .78, .062), (0, .315, .92, .050), (0, .370, 1.00, .034), (0, .425, 1.01, .018)], C), box("tongue_line", [0, .37, .82], [.012, .10, .30], G, mode="sub")]
    # eyes under a heavy double brow
    ec = A([.165, .608, .745]); ang = frame(unit(A([.80, .12, .58])), (0, 1, 0))
    eyes = [ball("socket", R(ec+A([.02, .0, .02])), [.19, .15, .17], G, mode="sub", blend=.015, **M), ball("eyeball", R(ec), [.125]*3, E, **M), grp("pupil", [cyl("ring", [0, 0, .06], .032, .05, G, axis="z")], at=R(ec), rotate=ang, mode="seam", blend=.008, **M),
            spl("lid_low", [(.085, .585, .835, .012), (.135, .552, .815, .018), (.190, .548, .755, .020), (.218, .575, .680, .014)], C, .006, **M),
            spl("brow", [(.045, .650, .865, .020), (.105, .690, .835, .036), (.175, .705, .765, .044), (.222, .680, .665, .040), (.235, .625, .590, .022)], C, .012, **M),
            *[ball(f"brow_curl{i}", p, [.095, .080, .095], C, blend=.006, **M) for i, p in enumerate(([.070, .725, .800], [.125, .752, .735], [.170, .748, .655]))]]
    bridge = [ball(f"bridge{i}", [0, .682-.012*i, .800+.072*i], [.13-.012*i, .075, .080], C, blend=.008) for i in range(3)]
    face = [*[groove(f"snarl{i}", Fn, look((.12, .56, .92), 72, 12), [(-.09-.0*i, .045-.040*i), (-.02, .030-.042*i), (.055, .052-.040*i)], .010, G, .010, **M) for i in range(2)], ball("nostril", [.088, .622, 1.082], [.072, .066, .09], G, mode="sub", blend=.008, **M)]
    ear = grp("ear", [spl("shell", [(0, -.04, 0, .040), (0, .06, 0, .055), (0, .16, -.01, .040), (0, .25, 0, .011)], C), spl("cup", [(0, .03, .055, .026), (0, .10, .055, .036), (0, .19, .035, .016)], G, .006, mode="sub")], at=[.205, .650, .500], rotate=[-52, 38, -30], **M)
    antler = [spl("beam", [(.085, .690, .60, .046), (.120, .790, .49, .042), (.165, .885, .33, .037), (.200, .955, .175, .029), (.215, 1.035, .055, .014)], E, .015, **M), spl("tine", [(.155, .865, .37, .032), (.170, .960, .325, .026), (.168, 1.050, .245, .012)], E, .010, **M),
              spl("tine_front", [(.110, .760, .52, .032), (.120, .860, .515, .026), (.122, .950, .455, .012)], E, .010, **M), *[lay(f"burr{i}", Skin2([ball("b", [.085, .690, .60], [.1]*3, C)]), sd, [(.6, .69)], .02, 0, C) for i in range(0)]]
    # mane: flames swept back in two rows, each with its parting
    mane = []
    def flame(n, a, m_, b, r, tip_up=.03):
        a, m_, b = A(a), A(m_), A(b); p = [(*a, r*.85), (*mix(a, m_, .55), r*1.12), (*m_, r*.95), (*mix(m_, b, .55), r*.62), (*(b+A([0, tip_up, 0])), .011)]
        o = lambda q, w: (*(A(q[:3])+A([w, 0, 0])), .011)
        return [spl(n, p, C, .004, **M), spl(n+"_line", [o(p[0], r*1.02), o(p[1], r*1.16), o(p[2], r*1.0), o(p[3], r*.68)], G, .002, mode="sub", **M)]
    for i, (a, m_, b, r) in enumerate((((.17, .640, .46), (.225, .735, .33), (.275, .755, .155), .044), ((.19, .555, .43), (.262, .620, .28), (.310, .620, .085), .047), ((.20, .460, .42), (.268, .490, .27), (.310, .470, .080), .047), ((.19, .365, .43), (.255, .365, .29), (.295, .325, .110), .045), ((.17, .275, .46), (.225, .250, .34), (.260, .190, .185), .040))): mane += flame(f"mane{i}", a, m_, b, r)
    for i, (a, m_, b, r) in enumerate((((.19, .600, .53), (.262, .675, .42), (.315, .700, .285), .040), ((.21, .510, .50), (.290, .550, .385), (.345, .545, .240), .043), ((.21, .420, .50), (.288, .425, .385), (.340, .395, .245), .042), ((.20, .325, .52), (.262, .300, .41), (.310, .245, .285), .038))): mane += flame(f"front_mane{i}", a, m_, b, r)
    beard = [spl(f"beard{i}", [(x, y, z, .034), (x*1.04, y-.052, z-.030, .029), (x*1.02, y-.105, z-.085, .011)], C, .006, **M) for i, (x, y, z) in enumerate(((.165, .270, .60), (.160, .228, .69), (.145, .200, .78), (.122, .180, .87), (.088, .168, .95), (.040, .162, 1.02)))]
    feeler = [spl("feeler", [(.110, .575, .985, .024), (.185, .560, .960, .022), (.225, .500, .905, .019), (.262, .490, .835, .016), (.268, .545, .800, .013), (.248, .560, .835, .011)], E, .006, **M)]
    crest = [spl("crest", [(0, .725, .70, .030), (0, .770, .58, .040), (0, .745, .40, .040), (0, .715, .23, .012)], C, .01), *[spl(f"crest_tuft{i}", [(0, y, z, .034), (0, y+.055, z-.075, .026), (0, y+.075, z-.150, .011)], C, .008) for i, (y, z) in enumerate(((.760, .60), (.735, .45), (.670, .32)))]]
    # scales on the neck in staggered rings, broad plates below
    Nk = Skin2(neck); w = wrap([p[:3] for p in neck_p]); rays, ups = [], []
    for j in range(5):
        t = .150+.125*j
        for a in ((0, 40, 80, 120) if j % 2 else (20, 60, 100)): rays.append(w(t, a)); ups.append([0, .22, 1])
    scales = plates("scale", Nk, rays, ups, .168, .190, .046, C, 13, .002, **M)
    belly = plates("belly", Nk, [w(.19+.125*j, 180) for j in range(4)], [[0, .22, 1]]*4, .30, .18, .045, C, 12, .002)
    solid = [*neck, *skull, *nose, *fold, mouth, *lip, *eyes, *bridge, *face, *teeth, *tongue, ear, *antler, *scales, *belly, *mane, *beard, *feeler, *crest, box("flat_back", [0, .5, -1], [4, 4, 2], C, mode="sub")]
    about = ("The carved end of a roof beam, flat behind where it meets the post. Mass: round neck, cranium, long snout, cheek and jawbones blended as one timber, mirrored. Cut: open mouth as one wedge with a round corner, eye sockets, nostrils, snarl lines, a parting in every lock. "
             "Added: lip that runs round the corner of the mouth and a second fold behind it, fangs, molars, curled tongue, ball eyes under a lumpy brow, branched antlers, two rows of flame locks, beard fringe, feelers, staggered tilted scales on the neck.")
    return about, tags("carving", ["dragon head", "dragon beam", "wooden dragon", "temple dragon", "beam end", "dragon carving"], "wall", {"Wood": {"material": "lumber", "finish": ["carved"]}}, depicts="dragon", setting=["temple", "palace"]), [L("Wood", [grp("Dragon", solid, at=[0, -.064, 0])], .6)]


# ---------------------------------------------------------------- horned roof guardian, modelled 1.75 high
def statue_roof_guardian():
    C, G, E = "#595c5b", "#2b2d2d", "#6b6f6d"
    y0 = .16
    body = [ball("rump", [0, .44, -.30], [.54, .54, .50], C), spl("torso", [(0, .50, -.26, .235), (0, .68, -.08, .225), (0, .88, .08, .200), (0, 1.08, .13, .165)], C, .06), ball("chest", [0, .74, .15], [.48, .50, .36], C, blend=.06),
            ball("shoulder", [.175, .74, .11], [.23, .42, .30], C, blend=.04, **M), ball("haunch", [.225, .40, -.17], [.25, .50, .50], C, blend=.02, **M), spl("shank", [(.255, .33, .02, .085), (.262, .235, -.10, .070), (.262, .215, .04, .062)], C, .02, **M),
            spl("foreleg", [(.180, .74, .17, .118), (.195, .52, .245, .094), (.200, .30, .275, .084), (.200, .22, .285, .084)], C, .04, **M)]
    paws = [grp("Paws", [*beast_paw("fore", .200, .345, .25, .30, .125, C, E, 4), *beast_paw("hind", .272, .120, .22, .30, .115, C, E, 8)], at=[0, y0-.005, 0], mirror="x")]
    B = Skin2(body); sd = side(); ch = around(.05)
    # broad collar with a scalloped, bossed hem
    hem = [(0, .800), (18, .855), (36, .835), (54, .905), (74, .900), (96, .965), (120, .985), (150, 1.00), (180, 1.00)]
    collar = [lay("collar_edge", B, ch, hem, .024, .006, C, .004, **M), lay("collar_top", B, ch, [(a, y+.120-.0002*a) for a, y in hem], .017, .004, C, .004, **M), *[lay(f"bead{i}", B, ch, [(a, y), (a+.5, y-.001)], .034, .012, E, **M) for i, (a, y) in enumerate(((9, .895), (27, .915), (46, .945), (66, .975)))],
              volute("collar_scroll", B, look((.17, .84, .15), 50, 0), (0, .035), .088, C, G, .06, 1.4, .016, 90, **M)]
    legs = [grp(f"cuff{i}", [cyl("ring", [0, 0, 0], .100-.002*i, .034, C, round=.5)], at=[.199, .335+.052*i, .271-.004*i], rotate=[-6, 0, 0], **M) for i in range(2)]
    marks = [volute("haunch_whorl", B, sd, (-.17, .455), .125, C, G, .07, 1.7, .018, 200, **M), *[lock(f"haunch_flame{i}", B, sd, p, .036, C, .5, .01, **M) for i, p in enumerate((((-.29, .52), (-.33, .62), (-.31, .72)), ((-.15, .60), (-.17, .69), (-.12, .78)), ((-.04, .54), (-.01, .62), (.04, .68))))],
             *[lock(f"elbow_flame{i}", B, sd, p, .032, C, .5, .02, **M) for i, p in enumerate((((.12, .62), (.045, .60), (-.03, .64)), ((.14, .53), (.07, .50), (.0, .53))))]]
    tail = [spl("tail_mid", [(0, .30, -.50, .070), (0, .52, -.60, .105), (0, .76, -.61, .085), (0, .98, -.55, .013)], C, .02), spl("tail_side", [(.06, .30, -.49, .055), (.130, .46, -.575, .072), (.150, .64, -.585, .052), (.120, .79, -.55, .012)], C, .006, **M), spl("tail_low", [(.10, .27, -.46, .050), (.200, .37, -.51, .052), (.245, .49, -.51, .036), (.235, .59, -.48, .011)], C, .006, **M)]
    tail += [groove("tail_line", Skin2(tail[:1]), back, [(0, .40), (0, .60), (0, .78), (0, .90)], .014, G, .014), groove("tail_line2", Skin2(tail[:1]), look((0, .6, -.6), 140, 0), [(-.01, -.16), (.0, 0), (.0, .16)], .013, G, .013, **M)]
    # head in its own frame: chin about -.22, crown .28; turned a little to its left
    H = [ball("skull", [0, .06, -.02], [.54, .50, .50], C), box("muzzle", [0, -.045, .235], [.40, .185, .30], C, round=.55, blend=.05), ball("cheek", [.185, -.07, .06], [.22, .32, .30], C, blend=.04, **M), spl("jawbone", [(.195, -.13, .02, .080), (.175, -.215, .16, .068), (.115, -.235, .305, .062), (0, -.235, .355, .060)], C, .03, **M), box("jaw_floor", [0, -.225, .16], [.32, .12, .36], C, round=.5, blend=.03), box("maw", [0, -.14, .17], [.35, .20, .34], C, round=.4, blend=.03)]
    F = Skin2(H); fr, hz = front, around(.10)
    mouth = grp("mouth", [cyl("corner", [0, -.140, .075], .036, 1.2, G, axis="x"), box("roof", [0, -.138, .33], [1.2, .066, .52], G, rotate=[-4, 0, 0]), box("floor", [0, -.152, .33], [1.2, .066, .52], G, rotate=[5, 0, 0])], mode="sub", blend=.008)
    lip = [lay("lip", F, hz, [(0, -.072), (28, -.072), (55, -.075), (78, -.085), (97, -.110), (104, -.145), (96, -.180), (76, -.205), (52, -.212), (26, -.212), (0, -.212)], .024, .002, E, .008, **M)]
    nose = [ball("nose", [0, .045, .375], [.20, .12, .13], C, blend=.02), ball("wing", [.080, .030, .365], [.12, .11, .13], C, blend=.012, **M), ball("nostril", [.074, .028, .435], [.058, .050, .07], G, mode="sub", blend=.006, **M), ball("bridge", [0, .115, .275], [.15, .10, .17], C, blend=.03)]
    pads = [volute("whisker_pad", F, look((.14, -.03, .30), 45, 0), (.015, .010), .058, C, G, .06, 1.2, .012, 180, **M)]
    ec = A([.140, .128, .195]); en = unit(A([.42, .05, .90]))
    eyes = [grp("lid", [cyl("o", [0, 0, 0], .090, .10, C, axis="z", round=.5), cyl("i", [0, 0, .05], .064, .2, G, axis="z", mode="sub", blend=.006)], at=R(ec), rotate=frame(en, (0, 1, 0)), blend=.008, **M), ball("eyeball", R(ec+en*.004), [.128]*3, E, **M), grp("iris", [cyl("ring", [0, 0, .06], .030, .05, G, axis="z")], at=R(ec), rotate=frame(en, (0, 1, 0)), mode="seam", blend=.010, **M),
            ball("pupil", R(ec+en*.066), [.026]*3, G, mode="sub", **M)]
    brow = [spl("brow", [(.030, .135, .325, .030), (.090, .205, .290, .044), (.170, .262, .215, .044), (.240, .285, .120, .032), (.290, .325, .04, .012)], C, .012, **M), *[spl(f"brow_flame{i}", [p, tuple(A(p[:3])+A([.012, .062, -.045]))+(.022,), tuple(A(p[:3])+A([.030, .100, -.100]))+(.011,)], C, .006, **M) for i, p in enumerate(((.045, .180, .280, .032), (.105, .235, .245, .034), (.170, .275, .180, .032)))]]
    tooth = lambda n, p, s: ball(n, R(p), s, E, **M)
    teeth = [*[tooth(f"tooth_up{i}", p, [.056, .070, .05]) for i, p in enumerate(((.030, -.105, .365), (.088, -.105, .352), (.172, -.108, .250), (.180, -.112, .185)))], *[tooth(f"tooth_low{i}", p, [.052, .062, .05]) for i, p in enumerate(((.028, -.178, .355), (.082, -.178, .342), (.158, -.174, .245), (.168, -.170, .180)))],
             spl("fang", [(.142, -.085, .320, .031), (.146, -.135, .335, .025), (.146, -.185, .328, .010)], E, **M), spl("fang_low", [(.118, -.205, .325, .026), (.120, -.160, .338, .020), (.120, -.115, .332, .010)], E, **M)]
    horn = [spl("horn", [(.120, .235, -.01, .074), (.150, .340, -.035, .060), (.170, .430, -.045, .040), (.165, .520, -.020, .011)], E, .015, **M), *[grp(f"horn_ring{i}", [cyl("r", [0, 0, 0], r, .024, C, round=.5)], at=R(p), rotate=[-12, 0, -14], **M) for i, (p, r) in enumerate((((.139, .300, -.028), .072), ((.152, .347, -.037), .064)))]]
    ear = grp("ear", [spl("shell", [(0, -.04, 0, .058), (0, .06, 0, .078), (0, .16, 0, .050), (0, .245, .01, .012)], C), spl("cup", [(0, .02, .075, .034), (0, .08, .078, .050), (0, .17, .050, .020)], G, .006, mode="sub")], at=[.245, .130, -.045], rotate=[-18, 30, -62], blend=.01, **M)
    beard = [spl("beard_mid", [(0, -.235, .325, .050), (0, -.300, .335, .038), (0, -.350, .365, .012)], C, .01), spl("beard_side", [(.085, -.235, .300, .046), (.090, -.295, .305, .034), (.070, -.340, .335, .012)], C, .008, **M)]
    ruff = [lock(f"ruff{i}", F, sd, p, .046, C, .4, .035, **M) for i, p in enumerate((((-.02, .06), (-.09, .07), (-.19, .11)), ((-.02, -.03), (-.09, -.05), (-.20, -.04)), ((.0, -.12), (-.07, -.15), (-.17, -.17)), ((.05, -.20), (-.02, -.235), (-.11, -.275))))]
    cheekline = [cutline("smile", F, sd, [(.19, .035), (.10, .020), (.02, -.03), (-.015, -.11)], .014, G, .012, **M)]
    head = grp("Head", [*H, *nose, mouth, *lip, *cheekline, *pads, *eyes, *brow, *teeth, ball("tongue", [0, -.165, .22], [.20, .05, .26], C), *horn, ear, *beard, *ruff], at=[0, 1.250, .175], rotate=[4, 16, 0], blend=.02)
    # comb down the nape
    comb = [spl(f"comb{i}", [(0, y, z, .052), (0, y+.035, z-.085, .036), (0, y+.095, z-.150, .012)], C, .006) for i, (y, z) in enumerate(((1.52, .02), (1.40, -.075), (1.26, -.085), (1.11, -.10), (.96, -.165), (.82, -.27)))]
    # slab that rides on the ridge: hollowed below like a tile
    slab = grp("Slab", [box("slab", [0, y0/2, -.09], [.80, y0, 1.12], C, round=.10), box("slab_line", [0, y0*.62, -.09], [3, .012, 3], G, mode="seam", blend=.010), cyl("saddle", [0, -.30, 0], .385, 4, G, axis="z", mode="sub"), plane_("chip1", (.37, .13, .44), (1, .7, .9), G), plane_("chip2", (-.385, .10, .10), (-1, .5, .1), G), plane_("chip3", (.38, .05, -.60), (1, -.3, -1), G)])
    about = ("Fired grey clay. Mass: rump, upright torso, chest and column legs blended, on a slab hollowed below so that it rides on a ridge tile. The head has a frame of its own and looks a little aside. Cut: grinning mouth as one wedge, nostrils, drilled eyes, ear cups, whorls. "
             "Added: ringed horns, flaming brows, teeth, ruff and beard locks, a comb down the nape, scalloped collar with beads, cuffs, flames at haunch and elbow, a flame tail.")
    return about, tags("statue", ["roof guardian", "roof beast", "ridge beast", "guardian beast", "horned beast", "gargoyle", "clay beast"], "roof", {"Clay": {"material": "roof_tile", "finish": ["carved"], "condition": ["chipped"], "hollow": True}}, depicts="guardian_beast", setting=["palace", "temple"]), [L("Clay", [grp("Beast", [slab, grp("Body", [*body, *paws, *collar, *legs, *marks, *tail, *comb]), head], size=.46, at=[0, 0, .03])], .85)]
def plane_(n, p, nn, c, blend=.008):
    from he13 import plane
    return plane(n, p, nn, c, blend=blend)


# ---------------------------------------------------------------- stone lion on a plinth, the lion modelled 1.35 high
def statue_lion_stone():
    C, G, E, P_ = "#a9a99d", "#66665c", "#bcbcb0", "#9c9c90"
    body = [ball("rump", [0, .36, -.34], [.60, .56, .54], C), spl("torso", [(0, .42, -.32, .250), (0, .54, -.12, .255), (0, .66, .08, .240), (0, .82, .18, .20)], C, .06), ball("chest", [0, .60, .20], [.56, .52, .38], C, blend=.06),
            ball("shoulder", [.205, .56, .15], [.27, .44, .34], C, blend=.03, **M), ball("haunch", [.255, .315, -.20], [.29, .52, .54], C, blend=.015, **M), spl("shank", [(.290, .17, .05, .080), (.295, .10, -.08, .075), (.295, .09, .06, .070)], C, .02, **M),
            spl("foreleg", [(.205, .56, .21, .130), (.215, .36, .275, .110), (.218, .16, .300, .102), (.218, .10, .305, .10)], C, .035, **M)]
    paws = [grp("Paws", [*beast_paw("fore", .218, .375, .29, .32, .145, C, C, 3), *beast_paw("hind", .300, .190, .25, .30, .130, C, C, 8)], mirror="x")]
    B = Skin2(body); sd = side()
    H = [ball("skull", [0, .06, -.02], [.60, .54, .54], C), ball("muzzle", [0, -.085, .205], [.42, .27, .30], C, blend=.06), ball("pad", [.085, -.065, .305], [.20, .155, .15], C, blend=.025, **M), ball("cheek", [.185, -.09, .10], [.24, .28, .28], C, blend=.05, **M), ball("chin", [0, -.195, .245], [.28, .14, .20], C, blend=.035), box("brow", [0, .125, .195], [.42, .10, .14], C, round=.7, blend=.05), ball("eyebed", [.130, .055, .285], [.19, .13, .12], C, mode="sub", blend=.03, **M)]
    nose = [spl("bridge", [(0, .13, .235, .045), (0, .06, .290, .050), (0, .01, .335, .055)], C, .03), ball("nose", [0, .012, .365], [.17, .10, .10], C, blend=.02), ball("wing", [.065, .002, .350], [.095, .085, .09], C, blend=.01, **M), ball("nostril", [.052, -.012, .400], [.040, .032, .05], G, mode="sub", blend=.004, **M)]
    F = Skin2(H); hz = around(.06); Fn = Skin2(H+nose)
    smile = [groove("smile", F, hz, [(0, -.152), (14, -.158), (30, -.148), (48, -.118), (64, -.075), (74, -.035)], [.017, .020, .021, .020, .017, .010], G, .024, **M), lay("lower_lip", F, hz, [(0, -.192), (18, -.196), (36, -.180), (54, -.145)], [.023, .023, .020, .012], .004, C, .008, **M), groove("philtrum", F, front, [(0, -.03), (0, -.09), (0, -.150)], .013, G, .014),
             *[groove(f"whisker{i}", F, look((.10, -.06, .33), 40, 0), [(-.02, .025-.034*i), (.035, .032-.036*i), (.085, .048-.036*i)], .009, G, .009, **M) for i in range(2)]]
    ey = [carved_eye("eye", F, front, (.132, .058), .082, C, E, G, 6, 1.25, .02, 1.25, **M), lay("eyebrow", F, front, [(.035, .115), (.08, .165), (.15, .185), (.215, .155), (.250, .10)], [.020, .030, .034, .030, .018], .008, C, .008, **M), groove("frown", Fn, front, [(.022, .20), (.026, .16), (.020, .12)], .010, G, .010, **M)]
    ear = grp("ear", [ball("shell", [0, 0, 0], [.17, .19, .08], C), ball("cup", [0, -.01, .045], [.10, .12, .07], G, mode="sub", blend=.008)], at=[.262, .185, .035], rotate=[-10, 48, -34], blend=.01, **M)
    # mane: snail curls framing the face, then rows down neck and nape
    curls = []; k = 0
    vcrown = look((0, .1, 0), 0, 62)
    for v, p, r in ((look((0, .1, 0), 0, 48), (.075, .075), .076), (look((0, .1, 0), 0, 48), (.205, .040), .072), (sd, (-.005, -.030), .084), (sd, (.020, -.180), .078), (sd, (-.115, .135), .086), (sd, (-.150, -.060), .086), (sd, (-.115, -.215), .080), (look((0, .1, 0), 0, 82), (.085, .010), .080), (look((0, .1, 0), 180, 40), (.085, .02), .084), (look((0, .1, 0), 180, 5), (.100, -.02), .086), (look((0, .1, 0), 180, -20), (.10, -.10), .080)):
        q, nn = on(F, v, p, -.006); q = A([abs(q[0]), q[1], q[2]]); nn = A([abs(nn[0]), nn[1], nn[2]]); curls.append(curl(f"curl{k}", q, frame(nn, (0, 1, 0) if abs(nn[1]) < .9 else (0, 0, -1)), r, .085, C, G, turns=1.3, w=.015, start=70*k, hand=1 if k % 2 else -1, mirror="x", blend=.004)); k += 1
    head = grp("Head", [*H, *nose, *smile, *ey, ear, *curls], at=[0, 1.005, .235], rotate=[3, 18, 0], blend=.02)
    low = []
    for v, p, r in ((sd, (.10, .800), .085), (sd, (-.04, .845), .085), (sd, (.02, .690), .082), (sd, (-.115, .725), .080), (back, (.085, .90), .084), (back, (.090, .74), .080)):
        low.append(volute(f"mane{k}", B, v, p, r, C, G, .08, 1.3, .015, 70*k, 1 if k % 2 else -1, mirror="x", blend=.004)); k += 1
    fr = around(.1)
    chest = [lock(f"chest_lock{i}", B, fr, p, .052, C, .35, .015, **({} if i == 0 else M)) for i, p in enumerate((((0, .80), (0, .70), (0, .56)), ((20, .82), (17, .72), (12, .60)), ((40, .84), (38, .75), (30, .64))))]
    bodycuts = [groove("shoulder_line", B, sd, [(-.05, .62), (-.045, .48), (.02, .36), (.10, .30)], .016, G, .014, **M), groove("rib1", B, sd, [(-.13, .58), (-.12, .49), (-.085, .42)], .013, G, .012, **M), groove("haunch_line", B, sd, [(-.10, .53), (.015, .44), (.055, .30), (.03, .19)], .015, G, .013, **M),
                volute("haunch_whorl", B, sd, (-.215, .36), .105, C, G, .06, 1.5, .016, 200, **M), grp("spine", [ball("knob", [0, 0, 0], [.10, .08, .12], C)], at=[0, 0, 0])]
    bodycuts = bodycuts[:-1]
    tail = [spl("tail", [(0, .25, -.58, .080), (0, .42, -.655, .075), (0, .58, -.62, .070)], C, .02), *[grp(f"tail_curl{i}", [ball("b", [0, 0, 0], [.20, .20, .16], C)], at=p, **m) for i, (p, m) in enumerate((((0, .74, -.60), {}), ((.095, .62, -.625), M)))], curl("tail_whorl", [.095, .625, -.700], [0, 170, 0], .092, .08, C, G, turns=1.4, w=.015, mirror="x"), curl("tail_top", [0, .770, -.665], [-20, 180, 0], .090, .08, C, G, turns=1.4, w=.015),
            spl("tail_tip", [(0, .78, -.58, .070), (0, .90, -.56, .042), (0, .985, -.505, .012)], C, .01)]
    lion = grp("Lion", [grp("Body", [*body, *paws, *low, *chest, *bodycuts, *tail]), head], at=[0, .985, .105], rotate=[0, 0, 0], size=1)
    # plinth: base, ogee, die, cavetto, top slab
    sq_ = lambda n, y0, y1, w, **k: box(n, [0, (y0+y1)/2, 0], [w, y1-y0, w*1.28], P_, **k)
    scot = lambda n, y, r, w: grp(n, [cyl("cx", [0, y, w*.64], r, 4, P_, axis="x", mirror="z"), cyl("cz", [w*.5, y, 0], r, 4, P_, axis="z", mirror="x")], mode="sub")
    plinth_ = [grp("Foot", [sq_("base", 0, .20, 1.10, round=.05)]), grp("Ogee", [sq_("ogee", .19, .33, 1.02), scot("hollow", .345, .105, 1.02)]), sq_("die", .30, .74, .84, round=.02), grp("Cavetto", [sq_("cav", .70, .82, 1.02), scot("hollow", .695, .100, 1.02)]), grp("Top", [sq_("slab", .815, .985, 1.12, round=.05)]),
               *[grp(f"panel{i}", [box("frame", [0, .52, 0], s, G)], mode="seam", blend=.012) for i, s in enumerate(([.62, .25, 3], [3, .25, .84]))]]
    chips = [plane_("chip1", (.545, .16, .69), (1, .6, 1), G), plane_("chip2", (-.55, .95, .70), (-1, .8, .8), G), plane_("chip3", (.55, .97, -.69), (1, .7, -1), G)]
    about = ("Lion and plinth of one granite. Mass: heavy rump, deep chest and column legs blended; the head has a frame of its own, turned aside. Cut: smile, nostrils, philtrum, whisker lines, eye openings, shoulder and haunch lines, a spiral in every curl of the mane. Added: broad nose, muzzle pads, lidded eyes, brows, snail curls round the face and down the neck, chest locks, curled tail. "
             "Plinth: base, ogee, panelled die, cavetto and slab; the hollows are cylinders cut along all four sides.")
    return about, tags("statue", ["stone lion", "lion statue", "guardian lion", "temple lion", "lion on a pedestal", "foo dog"], "ground", {"Stone": {"material": "granite", "finish": ["carved"], "condition": ["weathered", "chipped"]}}, depicts="lion", setting=["temple", "palace"]), [L("Stone", [grp("Statue", [grp("Plinth", plinth_+chips), lion], size=.52)], .88)]


# ---------------------------------------------------------------- wooden phoenix, modelled 1.9 high
def statue_phoenix_wood():
    C, G, E, D = "#8d5836", "#3d2416", "#a56c43", "#7c4b2d"
    body = [ball("belly", [0, .62, -.06], [.62, .66, .88], C, rotate=[-14, 0, 0]), ball("breast", [0, .74, .20], [.54, .66, .52], C, blend=.08), spl("neck", [(0, .86, .22, .235), (0, 1.08, .215, .175), (0, 1.28, .225, .140), (0, 1.44, .29, .130)], C, .06), spl("rump", [(0, .60, -.36, .19), (0, .56, -.56, .12)], C, .06)]
    head = [ball("skull", [0, 1.505, .345], [.27, .27, .36], C, blend=.03), ball("cheek", [.075, 1.465, .37], [.15, .17, .20], C, blend=.02, **M)]
    beak = [spl("beak_up", [(0, 1.520, .46, .088), (0, 1.520, .58, .072), (0, 1.485, .68, .050), (0, 1.420, .735, .028), (0, 1.365, .738, .011)], E, .015), spl("beak_low", [(0, 1.425, .43, .066), (0, 1.375, .55, .046), (0, 1.350, .645, .013)], E, .015), box("gape", [0, 1.415, .66], [1, .036, .40], G, rotate=[12, 0, 0], mode="sub", blend=.006)]
    B = Skin2(body); HF = Skin2(body+head); sd = side()
    HB = Skin2(head+beak[:1])
    face = [ball("nostril", [.050, 1.545, .600], [.040, .034, .06], G, mode="sub", **M), carved_eye("eye", HF, sd, (.405, 1.535), .074, C, E, G, 8, 1.35, -.02, 1.3, **M), lay("brow", HB, sd, [(.52, 1.570), (.44, 1.610), (.35, 1.605), (.26, 1.560)], [.018, .030, .030, .016], .008, C, .006, **M),
            *[spl(f"wattle{i}", [(x, 1.375, z, .032), (x*1.1, 1.300, z+.02, .036), (x*1.1, 1.225, z+.005, .026), (x, 1.170, z+.045, .011)], E, .006, **M) for i, (x, z) in enumerate(((.030, .520),))], *[lock(f"cheek_lock{i}", HF, sd, p, .036, C, .4, .03, **M) for i, p in enumerate((((.32, 1.50), (.22, 1.50), (.12, 1.55)), ((.31, 1.43), (.21, 1.41), (.10, 1.42)), ((.33, 1.36), (.24, 1.32), (.13, 1.31))))]]
    crest = [spl("crest_mid", [(0, 1.60, .36, .050), (0, 1.74, .30, .050), (0, 1.86, .18, .046), (0, 1.965, .085, .046), (0, 2.03, .135, .036), (0, 1.995, .185, .020)], E, .01), spl("crest_side", [(.040, 1.59, .30, .042), (.080, 1.70, .20, .042), (.115, 1.79, .06, .038), (.135, 1.875, -.03, .036), (.130, 1.915, .025, .024)], E, .008, **M), spl("crest_front", [(.02, 1.61, .43, .034), (.030, 1.71, .43, .034), (.034, 1.79, .38, .026), (.034, 1.80, .435, .016)], E, .008, **M)]
    ear = grp("ear", [spl("shell", [(0, -.02, 0, .036), (0, .06, 0, .046), (0, .14, 0, .030), (0, .20, 0, .011)], C), spl("cup", [(0, .03, .046, .022), (0, .08, .046, .028), (0, .14, .032, .012)], G, .004, mode="sub")], at=[.105, 1.555, .235], rotate=[-42, 35, -48], **M)
    # neck hackles over breast feathers: from the lowest row up, each lying over the next
    rays, ups = [], []; fr = around(-.02)
    for j, (y, az) in enumerate(((.42, (18, 54)), (.53, (0, 36, 72)), (.64, (18, 54, 88)), (.75, (0, 36, 70)), (.86, (18, 52)))):
        for a in az: rays.append(fr(a, y)); ups.append([0, 1, 0])
    chest = plates("feather", B, rays, ups, .185, .215, .058, C, 13, .004, **M)
    nk = around(.20); hack = []
    for j, (y, az, l) in enumerate(((1.02, (0, 32, 64, 98, 135), .20), (1.21, (16, 50, 86, 122, 160), .19), (1.36, (30, 70, 110, 150), .17))):
        for i, a in enumerate(az): hack.append(lock(f"hackle{j}_{i}", B, nk, [(a, y), (a+1, y-l*.5), (a+(4 if a else 0), y-l)], .046, C, .35, .022, **(M if a else {})))
    # wing: built flat (x back, y up, z out), every feather a flat blade with its shaft line, three rows deep
    lead = curve([(-.10, -.16, 0, 0), (-.06, .10, 0, 0), (.08, .40, 0, 0), (.30, .72, 0, 0), (.56, 1.02, 0, 0)], 12); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(lead[:, :2], axis=0), axis=1))]; s /= s[-1]
    at_ = lambda t: A([np.interp(t, s, lead[:, 0]), np.interp(t, s, lead[:, 1])])
    def blade(n, t, a, l, w, z, c, th=.050, roll=10):
        p = at_(t); d = A([math.cos(math.radians(a)), math.sin(math.radians(a))]); m = p+d*l*.46
        return grp(n, [ball("vane", [0, 0, 0], [w, l*1.02, th], c), box("shaft", [0, .02*l, 0], [.006, l*.74, 1], G, mode="seam", blend=.010)], at=R([*m, z]), rotate=R([0, 0, a-90]) if not roll else euler(rot([0, 0, a-90]) @ rot([0, roll, 0])))
    N = 9; wing = [blade(f"primary{i}", .10+.86*i/(N-1), -30+88*(i/(N-1))**.95, (.52, .60, .67, .73, .78, .80, .78, .70, .56)[i], .150, -.010+.004*i, C) for i in range(N)]
    wing += [blade(f"secondary{i}", .06+.80*i/6, -22+80*i/6, (.36, .41, .45, .47, .47, .43, .36)[i], .150, .036, E if 0 else C, .052) for i in range(7)]
    wing += [blade(f"covert{i}", .04+.74*i/5, -10+66*i/5, (.22, .25, .27, .27, .25, .22)[i], .150, .074, C, .052) for i in range(6)]
    wing += [spl("arm", [(-.12, -.22, .02, .060), (-.075, .08, .045, .088), (.07, .39, .045, .078), (.29, .71, .035, .062), (.55, 1.01, .02, .046), (.72, 1.20, .0, .022)], C, .012), spl("arm_line", [(-.04, .0, .125, .013), (.03, .22, .132, .014), (.16, .46, .114, .013), (.36, .74, .090, .011)], G, .003, mode="sub")]
    be, ga = math.radians(36), math.radians(16)
    ex = A([math.sin(be), 0, -math.cos(be)]); nrm = unit(A([math.cos(be), 0, math.sin(be)])); ey = unit(A([0, 1, 0])*math.cos(ga)+nrm*math.sin(ga)); 
    ez = np.cross(ex, ey); T_ = np.column_stack([ex, ey, ez]); wing = grp("Wing", wing, at=[.255, .80, .10], rotate=euler(T_), **M)
    tail = [spl(f"tail{i}", p, C, .006, **m) for i, (p, m) in enumerate((([(0, .60, -.42, .10), (0, .52, -.64, .085), (0, .53, -.84, .062), (0, .66, -.985, .046), (0, .76, -.94, .030)], {}), ([(.07, .57, -.42, .085), (.13, .46, -.62, .078), (.17, .45, -.80, .058), (.19, .56, -.93, .040), (.18, .64, -.89, .025)], M), ([(.11, .52, -.38, .080), (.22, .38, -.55, .074), (.30, .33, -.71, .056), (.35, .40, -.83, .036), (.34, .47, -.80, .022)], M), ([(.06, .46, -.40, .080), (.09, .32, -.58, .075), (.10, .235, -.76, .058), (.105, .195, -.92, .018)], M)))]
    tail += [spl(f"tail_line{i}", [tuple(A(q[:3])+A(o)*q[3])+(.012,) for q in p[:4]], G, .003, mode="sub", **m) for i, (p, m, o) in enumerate((([(0, .60, -.42, .10), (0, .52, -.64, .085), (0, .53, -.84, .062), (0, .66, -.985, .046)], {}, (0, .9, .45)), ([(.07, .57, -.42, .085), (.13, .46, -.62, .078), (.17, .45, -.80, .058), (.19, .56, -.93, .040)], M, (.75, .6, .2)), ([(.11, .52, -.38, .080), (.22, .38, -.55, .074), (.30, .33, -.71, .056), (.35, .40, -.83, .036)], M, (.75, .6, .2))))]
    feet = [spl("shank", [(.13, .40, .10, .075), (.14, .28, .20, .055)], E, .01, **M), *[spl(f"toe{i}", [(.14, .285, .20, .046), (.14+dx*.6, .285, .28, .044), (.14+dx, .225, .36-abs(dx)*.6, .034), (.14+dx*1.05, .165, .385-abs(dx)*.6, .013)], E, .006, **M) for i, dx in enumerate((-.085, 0, .085))]]
    base = grp("Block", [box("block", [0, .15, -.18], [.56, .30, 1.26], D), cyl("arch", [0, -1.02, -.18], 1.285, 4, D, axis="x", mode="intersect"), *[box(f"check{i}", [x, .14, z], [.014, h, .10], G, mode="sub", rotate=[0, 0, 3]) for i, (x, z, h) in enumerate(((-.12, .46, .30), (.17, .46, .16), (.05, -.82, .3)))], box("line", [0, .075, 0], [3, .012, 4], G, mode="seam", blend=.010)])
    about = ("Carved from one timber with its block. Mass: egg-shaped body, breast, S-curved neck and head blended, mirrored. Each wing is one flat group (nine primaries, seven secondaries, six coverts, a thick leading arm), turned out and back as a whole; every feather is a flat blade with a seam for its shaft. "
             "Cut: open hooked beak, eyes, nostrils, drying checks. Added: three-part curled crest, ears, wattle, hackles, staggered breast feathers, curling tail plumes, talons that grip the arched block.")
    return about, tags("statue", ["phoenix", "wooden phoenix", "firebird", "bird statue", "phoenix carving", "bonghwang"], "surface", {"Wood": {"material": "wood", "finish": ["carved", "polished"]}}, depicts="phoenix", setting=["palace", "home"]), [L("Wood", [grp("Phoenix", [base, grp("Body", [*body, *head, *beak, *face, *crest, ear, *chest, *hack, *tail, *feet]), wing], size=.5, at=[0, 0, .12])], .5)]


# ---------------------------------------------------------------- clay storyteller, modelled 1.3 high
def figurine_storyteller():
    C, K, T, D, IN = "#dccdaa", "#33302d", "#a8583a", "#8d7a5a", "#5a3123"
    seat = [ball("hips", [0, .20, -.10], [.92, .50, .72], C), ball("lap", [0, .20, .20], [.74, .38, .62], C, blend=.10), spl("shin", [(.165, .17, .28, .165), (.170, .14, .50, .130), (.170, .125, .62, .115)], C, .05, **M)]
    torso = [spl("torso", [(0, .30, -.12, .285), (0, .52, -.12, .265), (0, .70, -.12, .225)], C, .08), ball("shoulders", [0, .745, -.12], [.68, .27, .34], C, blend=.08)]
    B = Skin2(seat+torso)
    feet = [ball("shoe", [.170, .125, .705], [.21, .27, .19], T, blend=.012, **M), box("sole", [.170, .12, .775], [.26, .30, .05], K, round=.3, **M)]; feet = feet[:1]
    skirt = [*seat, torso[0]]
    hem = paint("hem", seat, [box("band", [0, .2, .545], [2, 2, .075], K)], K, .012); hem2 = paint("hem_red", seat, [box("band", [0, .2, .435], [2, 2, .075], T)], T, .012)
    steps = paint("skirt_steps", seat, [grp("step", [box("s", [0, .15, -.18], [3, .13, .13], K, rotate=[45, 0, 0]), box("s2", [0, .15, .02], [3, .13, .13], K, rotate=[45, 0, 0]), box("s3", [0, .15, -.38], [3, .13, .13], K, rotate=[45, 0, 0])])], K, .012)
    diamonds = paint("skirt_diamonds", seat, [box(f"d{i}", [0, .15, z], [3, .055, .055], T, rotate=[45, 0, 0]) for i, z in enumerate((-.18, .02, -.38))], T, .019)
    sash = lay("sash", Skin2(skirt), around(-.12), [(a, .40) for a in range(0, 400, 30)], .042, .004, T)
    arm = [spl("arm", [(.285, .765, -.12, .110), (.405, .62, -.07, .105), (.430, .465, .06, .098), (.325, .375, .22, .085), (.215, .365, .30, .070)], C, .02, **M), ball("hand", [.180, .365, .325], [.15, .10, .11], C, blend=.015, **M)]
    cuff = [paint("sleeve", [arm[0]], [box("above", [.4, 1.03, 0], [1.2, .92, 2], T, rotate=[0, 0, 0])], T, .010, mirror="x"), paint("sleeve_edge", [arm[0]], [box("ring", [.4, .555, 0], [1.2, .045, 2], K)], K, .016, mirror="x")]
    A_ = Skin2([*seat, *torso]); beads = [lay("beads", A_, around(-.12), [(0, .655), (22, .695), (45, .76), (62, .84)], .024, .008, K, **M), lay("pendant", A_, around(-.12), [(0, .62), (0, .575)], .034, .008, T)]
    # head tilted back, singing
    H = [ball("skull", [0, .03, 0], [.52, .55, .52], C), ball("cheeks", [0, -.075, .05], [.44, .34, .42], C, blend=.06)]; F = Skin2(H)
    nose = [spl("nose", [(0, .085, .245, .018), (0, .025, .272, .026), (0, -.012, .278, .036)], C, .02)]
    q, nn = on(F, front, (0, -.125)); mouth = [grp("mouth", [cyl("lips", [0, 0, 0], .076, .07, T, axis="z", round=.6), ball("open", [0, 0, .035], [.095, .100, .13], IN, mode="sub", blend=.006)], at=R(q), rotate=frame(nn, (0, 1, 0)), blend=.006)]
    lids = [lay("lash", F, front, [(.050, .040), (.080, .018), (.120, .010), (.160, .022), (.190, .048)], [.010, .015, .017, .015, .010], .001, K, **M), lay("brow", F, front, [(.045, .105), (.11, .135), (.185, .110)], [.010, .014, .010], .001, K, **M)]
    v_ = front; ch, cn = on(F, look((0, -.05, 0), 38, 0), (.03, -.045)); cheek = [paint("cheek", H, [grp("dot", [cyl("d", [0, 0, 0], .048, .3, T, axis="z")], at=R(ch), rotate=frame(cn, (0, 1, 0)), mirror="x")], T, .009)]
    hair = [grp("hair", [ball("cap", [0, .045, -.015], [.585, .60, .585], K), box("face_cut", [0, -.22, .30], [.40, .68, .5], K, mode="sub", round=.25), box("below", [0, -1.19, 0], [3, 2, 3], K, mode="sub")]), ball("bun", [0, -.02, -.335], [.30, .20, .17], K, blend=.01), cyl("tie", [0, -.02, -.335], .055, .24, T, axis="y", round=.3)]
    head = grp("Head", [*H, *nose, *mouth, *lids, *cheek, *hair], at=[0, 1.085, -.115], rotate=[-13, 0, 0]); neck = cyl("neck", [0, .86, -.12], .135, .20, C, blend=.03)
    # little ones: a pear body, a round singing head, two arms
    def kid(n, at, rotate, s, c1, c2, arms, tilt=0, legs=()):
        h = [ball("face", [0, 0, 0], [.25, .25, .24], C)]; Fh = Skin2(h); qk, nk_ = on(Fh, front, (0, -.055))
        hd = grp("head", [*h, grp("hair", [ball("cap", [0, .012, -.012], [.280, .285, .275], K), box("face_cut", [0, -.10, .14], [.200, .30, .24], K, round=.3, mode="sub"), box("below", [0, -1.06, 0], [2, 2, 2], K, mode="sub")]), lay("lash", Fh, front, [(.028, .022), (.052, .006), (.080, .020)], .0125, .000, K, **M),
                          ball("mouth", R(qk), [.055, .058, .06], IN, mode="sub"), ball("nose", [0, -.008, .122], [.032, .038, .03], C)], at=[0, .335, .01], rotate=[-10, 0, tilt])
        bd = [ball("body", [0, .12, 0], [.28, .36, .25], c1), cyl("neck", [0, .23, 0], .06, .10, c1)]
        return grp(n, [*bd, paint("belt", bd[:1], [box("b", [0, .075, 0], [1, .045, 1], c2)], c2, .010), *[spl(f"arm{i}", [(*p, .042) for p in a[:2]]+[(*a[2], .036)], c1, .012) for i, a in enumerate(arms)], *[spl(f"leg{i}", [(*p, .048) for p in a], C, .01) for i, a in enumerate(legs)], hd], at=R(at), rotate=list(rotate), size=s)
    hug = lambda g=1: [(g*.10, .20, .02), (g*.17, .13, .08), (g*.12, .09, .15)]; reach = lambda g=1: [(g*.10, .20, .02), (g*.18, .26, .06), (g*.17, .36, .09)]
    leg2 = [[(g*.07, .02, .05), (g*.085, .03, .17), (g*.085, -.03, .25)] for g in (1, -1)]
    kids = [kid("Lap_left", (.150, .355, .235), (-6, 16, -6), 1.0, T, K, [hug(1), hug(-1)], 6, leg2), kid("Lap_right", (-.150, .350, .245), (-6, -14, 7), .95, C, T, [hug(1), hug(-1)], -5, leg2),
            kid("Shoulder_left", (.385, .800, -.060), (0, 20, -10), .92, C, K, [hug(1), [(-.10, .20, .02), (-.17, .26, .05), (-.20, .34, .03)]], 8, [[(g*.07, .02, .05), (g*.075, .02, .15), (g*.075, -.10, .18)] for g in (1, -1)]), kid("Back_right", (-.405, .640, -.13), (0, -30, 14), .90, T, K, [[(.10, .20, .02), (.17, .25, .05), (.20, .32, .02)], hug(-1)], -6, [[(g*.07, .02, .05), (g*.075, .0, .14), (g*.075, -.11, .17)] for g in (1, -1)])]
    about = ("One hollow fired clay figure under cream slip. Mass: broad hips, lap and straight legs blended, a tapering torso, arms that curve round the lap; the head leans back. Cut: the round singing mouth, the face opening in the hair, flat underside. "
             "Four little ones, each a pear, a ball and bent limbs, sit on lap, shoulder and arm, all turned differently. Painted shapes are thin relief clipped by the swollen body: diamonds, hem bands, sleeves, cheeks; hair is a clipped cap with a bun.")
    sf = .255
    return about, tags("figurine", ["storyteller", "clay figure", "storyteller doll", "pueblo figurine", "singing mother", "pottery figure"], "surface", {"Clay": {"material": "terracotta", "finish": ["painted"], "hollow": True}}, depicts="human", setting=["home", "market"]), [L("Clay", [grp("Figure", [*seat, *torso, neck, hem, hem2, steps, diamonds, *feet, sash, *arm, *cuff, *beads, head, *kids, flat(C)], size=sf, at=[0, 0, -.045])], .75)]


# ---------------------------------------------------------------- three watchmen
def statue_watchmen():
    W, WD, WL, BL, RD = "#94694a", "#4a3125", "#ac8159", "#2d2a28", "#8b3a2c"
    def man(n, x, turn, rings, crest, s=1.0):
        """Seat at y 0, knees up, hands on the knees."""
        body = [box("trunk", [0, .235, -.045], [.345, .50, .27], W, round=.45), box("shoulders", [0, .425, -.045], [.42, .15, .25], W, round=.6, blend=.04)]
        limbs = [spl("thigh", [(.105, .075, .02, .078), (.140, .245, .165, .074)], W, .02, **M), spl("shin", [(.140, .245, .172, .073), (.135, .12, .190, .058), (.130, .035, .195, .054)], W, .010, **M), box("foot", [.130, .030, .245], [.105, .062, .17], W, round=.4, blend=.01, **M), box("toes", [.130, .03, .325], [.013, .10, .07], WD, mode="sub", repeat=lin(1, 1, 1), **M),
                 spl("arm", [(.190, .425, -.045, .062), (.232, .305, .02, .058), (.215, .275, .11, .050)], W, .012, **M), box("hand", [.155, .305, .185], [.125, .060, .125], W, round=.5, rotate=[24, -12, 0], **M), *[box(f"finger{i}", [.155+.030*(i-1), .300, .235], [.010, .09, .085], WD, mode="sub", rotate=[24, -12, 0], **M) for i in range(3)]]
        cloth = [box("apron", [0, .115, .155], [.150, .24, .07], RD, round=.2, rotate=[-8, 0, 0]), box("apron_line", [0, .115, .16], [.095, .18, .2], BL, mode="seam", blend=.008, rotate=[-8, 0, 0])]
        # head: a squared log with the planes of a crest figure
        hm = [box("head", [0, .665, .015], [.385, .385, .33], W, round=.42), ball("socket", [.095, .710, .185], [.205, .130, .115], W, mode="sub", blend=.012, **M), ball("cheek", [.108, .615, .110], [.165, .15, .15], W, blend=.03, **M), ball("mouth_mound", [0, .548, .135], [.27, .125, .13], W, blend=.03), box("chin_cut", [0, .455, .20], [.8, .07, .2], W, mode="sub", blend=.02)]
        F = Skin2(hm); fr = front
        nose = [spl("nose", [(0, .765, .165, .025), (0, .700, .185, .030), (0, .640, .205, .038)], W, .012), ball("wing", [.040, .628, .185], [.062, .055, .07], W, blend=.012, **M), ball("nostril", [.030, .606, .212], [.026, .022, .04], WD, mode="sub", **M)]
        q, nn = on(F, fr, (.097, .702)); nn = unit(nn*.4+A([.25, -.05, .95])*.6); f_ = frame(nn, (0, 1, 0))
        ey = [grp("eye", [ball("lid", [0, 0, -.012], [.150, .098, .070], W), almond("line", [0, 0, .02], .031, .062, .06, BL, rotate=[0, 0, 90], mode="seam", blend=.0065), ball("iris", [0, 0, .014], [.052, .050, .034], BL)], at=R(q), rotate=f_, **M)]
        br = paint("brows", hm, [lay("brow", F, fr, [(.018, .775), (.060, .797), (.115, .800), (.165, .772), (.190, .722)], [.016, .021, .022, .018, .010], 0, BL, **M)], BL, .009)
        lips = [lay("upper_lip", F, fr, [(0, .567), (.045, .572), (.095, .562), (.122, .549)], [.015, .016, .014, .010], .004, RD, .002, **M), lay("lower_lip", F, fr, [(0, .527), (.045, .526), (.095, .534), (.120, .546)], [.016, .016, .014, .010], .004, RD, .002, **M)]; lips.append(cutline("mouth", Skin2(hm+lips), fr, [(-.128, .547), (-.06, .547), (0, .547), (.06, .547), (.128, .547)], .0105, WD, .014))
        ears = grp("ear", [box("shell", [.198, .690, -.005], [.045, .150, .10], W, round=.5), box("bowl", [.224, .695, .0], [.03, .090, .05], WD, mode="sub", round=.6)], **M)
        # hat: flared woven brim, then the stack of rings
        hat = [lathe("brim", [0, .885, -.005], [[.262, -.062], [.268, -.040], [.225, .000], [.180, .042], [.150, .085], [.135, .115]], WL), lathe("under", [0, .825, -.005], [[.235, -.03], [.215, .012]], WD, mode="sub"), cyl("brim_band", [0, .838, -.005], .275, .022, BL, round=.3)]
        for i in range(rings): hat.append(cyl(f"ring{i}", [0, 1.030+.078*i, -.005], .118-.004*i, .070, WL if i % 2 else W, round=.25))
        hat += [cyl("ring_core", [0, .99+.039*rings, -.005], .100-.004*rings, .078*rings+.04, BL), cyl("top", [0, 1.030+.078*rings-.022, -.005], .085, .030, RD, round=.4)]
        brim = [hat[0]]; ov = lambda nm, az, w, h, c, d: grp(nm, [ovoid("o", [0, 0, .20], w, h, c, .4)], at=[0, .888, -.005], rotate=[-38, az, 0])
        cr = [paint("crest_black", brim, [ov(f"b{i}", az, .125, .078, BL, 0) for i, az in enumerate((-40, 40))], BL, .006), paint("crest_red", brim, [ov(f"r{i}", az, .068, .036, RD, 0) for i, az in enumerate((-40, 40))], RD, .011)] if crest else [paint("crest_red", brim, [ov(f"r{i}", az, .115, .060, RD, 0) for i, az in enumerate((-45, 0, 45))], RD, .006)]
        head = grp("Head", [*hm, *nose, *ey, br, *lips, ears, *hat, *cr], rotate=[0, turn, 0])
        return grp(n, [*body, *limbs, *cloth, cyl("neck", [0, .49, -.03], .13, .10, W), head], at=[x, .30, .0], size=s)
    lim = 1.52
    log = [box("log", [0, .165, .035], [lim, .33, .56], W, round=.12), cyl("round_front", [0, .11, .02], .325, 4, W, axis="x", mode="intersect", blend=.02)]
    log = [box("log", [0, .155, .04], [lim, .31, .58], W, round=.10)]
    sk = [log[0]]
    o = lambda x, w, h, c, dz=0: ovoid("ov", [x, .160, .32], w, h, c, .2)
    crest = [paint("log_black", sk, [grp("eye", [o(.27, .30, .200, BL)], **M), grp("u", [box("bar", [.565, .16, .32], [.25, .200, .2], BL, round=.0, bevel=.0) if 0 else ovoid("ov", [.590, .160, .32], .21, .200, BL, .2)], **M), box("mid", [0, .160, .32], [.10, .200, .2], BL)], BL, .010),
             paint("log_wood", sk, [grp("eye", [o(.27, .215, .135, WL)], **M), grp("u", [ovoid("ov", [.590, .160, .32], .135, .130, WL, .2)], **M), box("mid", [0, .160, .32], [.045, .135, .2], WL)], WL, .017),
             paint("log_red", sk, [grp("eye", [o(.27, .125, .070, RD)], **M), grp("u", [ovoid("ov", [.590, .160, .32], .070, .060, RD, .2)], **M)], RD, .024)]
    ends = [grp("year_rings", [cyl(f"r{i}", [0, .155, .04], .055+.055*i, 4, WD, axis="x") for i in (0,)], mode="seam", blend=.007), grp("year_ring2", [cyl("r", [0, .155, .04], .115, 4, WD, axis="x")], mode="seam", blend=.007),
            *[box(f"check{i}", [x, .2, -.26], [l, .012, .10], WD, mode="sub", rotate=[0, 0, 1]) for i, (x, l) in enumerate(((-.3, .7), (.4, .5)))]]
    ends[0]["children"][0]["size"][1] = 4
    men = [man("Man_left", -.475, -24, 4, False), man("Man_mid", 0, 0, 5, True, 1.06), man("Man_right", .475, 24, 4, False)]
    about = ("Three men carved in one with the squared cedar log they sit on, knees drawn up, hands on their knees. Each: a trunk and squared head log, blended limbs, mirrored; the outer two look outwards, the middle one is larger and wears one ring more. Cut: eye beds, chin, fingers, toes, mouth line, the hollow under the brim. "
             "Added: heavy brows, broad nose, wide lips, lidded eyes; hats are a flared lathe brim with a stack of separate rings. Ovoids on log and brims are thin relief in black and red clipped by the wood.")
    return about, tags("statue", ["watchmen", "three watchmen", "totem figures", "cedar carving", "carved men", "totem"], "ground", {"Wood": {"material": "cedar", "finish": ["carved", "painted"], "condition": ["weathered"]}}, depicts="human", setting=["village", "forest"]), [L("Wood", [grp("Log", log+crest+ends), *men], .8)]


TYPES = {"dragon_head_beam": "korean/architecture/carvings", "statue_roof_guardian": "korean/props/statues", "statue_phoenix_wood": "korean/props/statues", "statue_lion_stone": "korean/props/statues", "figurine_storyteller": "native_american/props/ceramics", "statue_watchmen": "first_nations/props/statues"}
if __name__ == "__main__":
    TMP = ROOT / "_scratch/he28"; memo = TMP / "numbers.json"; TMP.mkdir(parents=True, exist_ok=True); nums = json.load(open(memo)) if memo.exists() else {}
    count = lambda x: sum(count(q) for q in x["children"]) if "children" in x else 1
    for t in sys.argv[1:] or TYPES:
        d = ROOT / TYPES[t] / t / "candidates"; d.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        about, tg, layers = globals()[t](); json.dump({"about": about, "tags": tg, "layers": layers}, open(d / f"{nums[t]}.json", "w"), indent=1, default=float)
        print(t, nums[t], sum(count(x) for l in layers for x in l["shapes"]))
    json.dump(nums, open(memo, "w"))
