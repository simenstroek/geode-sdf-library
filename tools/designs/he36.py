"""HE36 Maori showpieces with standing ancestors: wall panel, slim post, double post, grand doorway, bargeboard with fingers, gabled gate.
Usage: python tools/designs/he36.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)
On top of the kit in he35.py: `man`, a rounded human head 1 wide with the chin at y 0 (open, closed or smiling mouth, almond or round
shell eyes), `foot` with toes, `hand` with fingers, `skin_spiral`, a double spiral cut into a rounded limb."""
from he35 import *
from he35 import r4
TW = tags


def man(eye=(.225, .785, .118, 8), round_eye=False, slim=.54, mouth="open", skull=None, brow=((.03, .820), (.12, .872), (.25, .905), (.37, .865), (.45, .765)), br=.058, nose=(.092, .545), moko="fan", c=RED, cl=RL, cheeklines=0, lift=.0):
    """(wood, shell) in head units: chin at y 0, crown at 1.42, front of the brow about z .42."""
    ex, ey, ea, tilt = eye; nw, ny = nose
    sk = skull or [ball("skull", [0, .93, 0], [1.0, .98, .86], c), ball("jaw", [0, .52, .02], [.86, 1.04, .78], c, blend=.10), ball("chin", [0, .13, .22], [.36, .24, .30], c, blend=.08)]
    F0 = Skin2(sk)
    base = [*sk, ball("cheek", [.27, .555, .235], [.30, .28, .24], c, blend=.06, **M), ball("socket", [ex, ey+.005, .47], [.36, .22, .22], c, mode="sub", blend=.05, rotate=[0, 18, tilt], **M)]
    bp = sm(list(brow), 2); F1 = Skin2(base)
    base += [lay("brow", F0, front, bp, [br*(1-.5*i/(len(bp)-1)) for i in range(len(bp))], .004, cl, .020, **M)]
    fz = float(on(F0, front, (0, ny+.05))[0][2])
    base += [box("nose_bridge", [0, ny+.155, fz+.010], [.105, .38, .15], c, round=.5, blend=.035, rotate=[-11, 0, 0]), ball("nose_tip", [0, ny+.010, fz+.075], [.125, .115, .150], c, blend=.030), ball("nose_wing", [nw*.80, ny-.004, fz+.030], [.098, .095, .130], c, blend=.012, **M)]
    F2 = Skin2(base[:5]); my = .285; K = [ball("nostril", [nw*.55, ny-.052, fz+.070], [.065, .045, .10], RD, mode="sub", blend=.004, **M)]
    if mouth == "open":                                   # squared lips round a hole, a row of teeth above
        lp = sm([(0, my+.072), (.075, my+.096), (.165, my+.074), (.205, my-.005), (.165, my-.070), (.07, my-.084), (0, my-.082)], 2); mz = float(on(F2, front, (0, my))[0][2])
        base += [ball("muzzle", [0, my, mz-.08], [.54, .34, .20], c, blend=.06)]; Fm = Skin2(base[:5]+base[-1:])
        base += [lay("lips", Fm, front, lp, .024, .006, cl, .012, **M)]; mz = float(on(Fm, front, (0, my))[0][2])
        K += [box("gape", [0, my, mz], [.335, .122, .26], RD, round=.45, mode="sub")]
        base += []; tail = [grp("teeth", [box("row", [0, my+.040, mz-.050], [.30, .046, .07], "#c9a58a", round=.2), box("slots", [0, my+.02, mz], [.011, .2, .3], RD, repeat=lin(5, 1, 1, .050), mode="sub")])]
    elif mouth == "closed":                               # firm full lips, corners down
        mz = float(on(F2, front, (0, my))[0][2]); base += [ball("muzzle", [0, my, mz-.10], [.56, .36, .28], c, blend=.05)]; Fm = Skin2(base[:5]+base[-1:])
        base += [lay("upper_lip", Fm, front, [(0, my+.036), (.06, my+.050), (.14, my+.034), (.21, my-.004)], [.024, .028, .024, .014], .004, cl, .008, **M), lay("lower_lip", Fm, front, [(0, my-.040), (.08, my-.040), (.15, my-.036), (.20, my-.032)], [.028, .027, .021, .012], .002, cl, .008, **M)]
        K += [cutline("mouth_line", Skin2(base[:5]+base[-3:]), front, [(0, my), (.08, my+.004), (.16, my-.004), (.235, my-.022)], .017, RD, .026, **M)]; tail = []
    else:                                                 # smile: thin lips, a crescent between them
        mz = float(on(F2, front, (0, my))[0][2]); base += [ball("muzzle", [0, my-.01, mz-.09], [.52, .34, .26], c, blend=.05)]; Fm = Skin2(base[:5]+base[-1:])
        base += [lay("upper_lip", Fm, front, [(0, my+.012), (.07, my+.022), (.15, my+.042), (.215, my+.085)], [.030, .032, .026, .015], .006, cl, .006, **M), lay("lower_lip", Fm, front, [(0, my-.076), (.08, my-.066), (.155, my-.018), (.215, my+.055)], [.040, .036, .026, .014], .004, cl, .006, **M)]
        K += [lay("smile", Skin2(base[:5]+base[-3:]), front, [(0, my-.030), (.08, my-.020), (.15, my+.014), (.205, my+.068)], [.026, .024, .018, .012], -.004, RD, mode="sub", **M)]; tail = []
    FF = Skin2(base[:9]); g = .0165
    K += [cutline("wing_line", FF, front, [(nw*.80, ny+.115), (nw*1.60, ny+.060), (nw*1.90, ny-.030), (nw*2.10, ny-.120)], g*.95, RD, .018, **M)]
    if moko == "fan":                                     # lines that rise from the brow's root and sweep out over the forehead
        K += [cutline("fan0", FF, front, [(0, .90), (0, 1.05), (0, 1.25)], [.013, .022, .014], RD, .024)]
        for i, p in enumerate(([(.040, .945), (.085, 1.09), (.165, 1.225)], [(.065, .930), (.160, 1.055), (.285, 1.140)], [(.095, .930), (.215, 1.015), (.365, 1.045)], [(.150, .945), (.270, .985), (.410, .960)])): K.append(cutline(f"fan{i+1}", FF, front, sm(p, 2), [.012, .018, .020, .018, .012], RD, .024, **M))
    elif moko == "bands":
        for i in range(4): K.append(cutline(f"band{i}", FF, front, sm([(0, .955+.082*i), (.12, 1.000+.080*i), (.26, 1.005+.072*i), (.40-.03*i, .930+.066*i)], 2), g*1.1, RD, .024, **M))
    for i in range(cheeklines): K.append(cutline(f"whisker{i}", FF, front, sm([(.225+.008*i, .420-.070*i), (.31, .440-.074*i), (.395-.012*i, .505-.080*i)], 2), g*1.1, RD, .022, **M))
    if mouth == "open":                                   # spirals on the cheeks, upright lines on the chin, a notched brow
        K += [skin_spiral("cheek_spiral", FF, front, .335, .500, .092, 1.15, 70, 1, .0165, **M), *[cutline(f"chin{i}", FF, front, [(x, .165-.02*i), (x*1.05, .110-.01*i), (x*.95, .055)], .0150, RD, .020, **({} if not i else M)) for i, x in enumerate((0, .060, .120))]]
        bn = lay("brow_notch", Skin2(base[:6]), front, meander([q for q in bp if .04 < q[0] < .42], br*.55, .062, .6), .0125, .001, RD, mode="sub", **M); bn["curvature"] = 0; K.append(bn)
    q, nn = on(F1, front, (ex, ey)); yaw = r4(math.degrees(math.atan2(nn[0], nn[2]))*.7); a = ea; at = dict(at=R(A(q)+nn*.012), rotate=[0, yaw, tilt], **M)
    if round_eye:
        lids = [cyl("lid", [0, 0, 0], a, .10, cl, axis="z", round=.3), cyl("bed", [0, 0, .05], a*.78, .07, RD, axis="z", mode="sub")]
        shell = [cyl("shell", [0, 0, .012], a*.72, .07, PA, axis="z", round=.35), grp("ring", [cyl("o", [0, 0, .05], a*.50, .035, PB, axis="z"), cyl("i", [0, 0, .05], a*.40, .05, PB, axis="z", mode="sub")], mode="sub"), cyl("pupil", [0, 0, .016], a*.28, .075, PK, axis="z", round=.2)]
    else:
        lids = [almond("lid", [0, 0, 0], a*slim*1.10, a*1.22, .10, cl, rotate=[0, 0, 90], round=.12), almond("bed", [0, 0, .05], a*slim*.80, a*.98, .08, RD, rotate=[0, 0, 90], mode="sub")]
        shell = [almond("shell", [0, 0, .010], a*slim*.76, a*.94, .07, PA, rotate=[0, 0, 90]), grp("ring", [cyl("o", [0, 0, .045], a*.42, .03, PB, axis="z"), cyl("i", [0, 0, .045], a*.33, .05, PB, axis="z", mode="sub")], mode="sub"), cyl("pupil", [0, 0, .014], a*.22, .075, PK, axis="z", round=.2)]
    return base+K+tail+[grp("lids", lids, **at)], [grp("eye", shell, **at)]


def foot(n, x, y, z0, z1, w, turn=0, c=RL, toes=4, h=.09):
    """A bare foot, heel at z0, toes at z1, with a high instep. Mirrored in x."""
    l = z1-z0; t = w/toes
    return grp(n, [ball("instep", [0, h*.62, l*.30], [w*.86, h*1.5, l*.80], c), box("sole", [0, h*.30, l*.44], [w*.92, h*.60, l*.86], c, round=.6, blend=.02),
                   *[spl(f"toe{i}", [((i-(toes-1)/2)*t*.90, h*.42, l*.66, t*.44), ((i-(toes-1)/2)*t*1.02, h*.40, l*(.95-.05*abs(i-.6)), t*.47)], c, .003) for i in range(toes)]], at=R([x, y, z0]), rotate=[0, turn, 0], mirror="x")
def hand(n, p, ang, s, c=RL, m=4, thumb=1, bend=-.55, mirror="x"):
    """Palm at p, fingers along `ang` (degrees in the xy plane), s wide, lying on a body in front of z. The tips bend back by `bend`."""
    k = [ball("palm", [0, 0, 0], [s*1.15, s*1.05, s*.62], c)]
    for i in range(m):
        v = (i-(m-1)/2)*s/m*1.02; l = s*(1.02-.10*abs(i-1.2)); k.append(spl(f"finger{i}", [(s*.25, v, s*.12, s*.125), (s*.40+l*.45, v*1.10, s*.17, s*.128), (s*.40+l, v*1.18, s*(.14+bend*.4), s*.105)], c, .002))
    if thumb: k.append(spl("thumb", [(-s*.10, s*.40*thumb, s*.10, s*.13), (s*.25, s*.72*thumb, s*.15, s*.13), (s*.58, s*.78*thumb, s*.06, s*.10)], c, .006))
    return grp(n, k, at=R(p), rotate=[0, 0, ang], **({"mirror": mirror} if mirror else {}))
def skin_spiral(n, F, v, x, y, r, turns, a0, hand_, w=.0115, off=.0, **k): return lay(n, F, v, [p[:2] for p in double(x, y, r, turns, a0, hand_, w, per=10)], w, off, RD, mode="sub", **k)
def wall_ends(e): return {"left": {"joins": "wall", "at": [-e, 0, 0], "dir": [-1, 0, 0]}, "right": {"joins": "wall", "at": [e, 0, 0], "dir": [1, 0, 0]}}
def maro(x, y0, y1, z, w0, w1, c=RED, d=.05, lean=0, n="maro"):
    """A hanging loincloth: a tapering flap with a notched hem line and two upright grooves."""
    h = y1-y0; return grp(n, [box("flap", [0, 0, 0], [w0, h, d], c, round=.2), box("taper", [w0*.5+.02, 0, 0], [.04+(w0-w1)*.5, h*1.3, .3], c, mode="sub", rotate=[0, 0, -r4(math.degrees(math.atan2((w0-w1)/2, h)))], mirror="x"),
                              box("line", [w1*.20, 0, d/2], [.014, h*.72, .02], RD, mode="sub", mirror="x"), box("hem", [0, -h*.34, d/2], [w0, .014, .02], RD, mode="sub")], at=R([x, (y0+y1)/2, z]), rotate=[lean, 0, 0])


# ---------------------------------------------------------------- ancestor in deep relief on a framed panel, 2.2 m
def panel_ancestor():
    X, H = .52, 2.2; zf = .02
    board = [bx("board", -X, X, 0, H, -.11, .13, RED, .015), bx("field", -X+.060, X-.060, .070, H-.060, zf, .4, RM, mode="sub"), grp("frame_line", [bx("o", -X+.034, X-.034, .040, H-.034, .122, .3, RD), bx("i", -X+.046, X-.046, .052, H-.046, 0, .4, RD, mode="sub")], mode="sub")]
    # ground: crossing bands that make lozenges beside the head, leaf hooks at the waist, spirals below
    g = zf+.006; bk = [*band("cross_a", [(.440, 2.10, .024), (.300, 1.90, .026), (.425, 1.71, .026), (.310, 1.52, .026), (.445, 1.36, .022)], g), *band("cross_b", [(.300, 2.10, .024), (.435, 1.90, .026), (.300, 1.71, .026), (.435, 1.53, .026), (.350, 1.40, .022)], g+.010),
                       *band("hook", [(.445, .92, .014), (.435, .80, .026), (.375, .700, .030), (.300, .735, .024), (.330, .790, .015)], g, notch=(0, 3)), *whorl("low", .372, .505, .082, zf-.005, 1.2, 200, 1, RL, .040, .0115),
                       *band("stem", [(.445, .600, .012), (.442, .42, .024), (.385, .345, .028), (.300, .335, .022), (.262, .290, .012)], g), *whorl("foot_whorl", .398, .205, .062, zf-.005, 1.0, 20, -1, RL, .034, .0108, notch=False)]
    mid = [bx("tail", -.045, .045, .07, .62, 0, zf+.030, RED), box("tail_teeth", [0, .30, zf+.030], [.075, .016, .03], RD, repeat=lin(1, 8, 1, 0, .058, 0), mode="sub")]
    T_ = [ball("chest", [0, 1.215, .060], [.640, .440, .270], RL), ball("belly", [0, .945, .085], [.455, .520, .300], RL, blend=.05), ball("hips", [0, .755, .060], [.480, .250, .250], RL, blend=.04), ball("shoulder", [.262, 1.275, .075], [.250, .240, .235], RL, blend=.03, **M), ball("breast", [.120, 1.255, .130], [.25, .19, .15], RL, blend=.03, **M)]
    arm = [spl("upper_arm", [(.285, 1.290, .080, .100), (.352, 1.130, .075, .090), (.366, .985, .095, .076)], RL, .015, **M), spl("forearm", [(.366, .990, .095, .076), (.320, .890, .160, .070), (.235, .865, .215, .056)], RL, .010, **M)]
    leg = [spl("thigh", [(.125, .740, .070, .118), (.195, .580, .115, .112), (.215, .445, .140, .092)], RL, .015, **M), spl("shin", [(.215, .450, .135, .090), (.205, .320, .095, .084), (.185, .170, .075, .064)], RL, .012, **M), ball("knee", [.215, .445, .195], [.125, .135, .085], RL, blend=.02, **M)]
    F = Skin2(T_); Fa = Skin2(T_+arm); Fl = Skin2(leg)
    cuts = [*[cutline(f"rib{i}", F, front, sm([(0, 1.090-.062*i), (.09, 1.095-.062*i), (.17-.006*i, 1.118-.062*i)], 2), [.012, .014, .014, .013, .010], RD, .014, **M) for i in range(5)], cutline("middle", F, front, [(0, 1.32), (0, 1.15), (0, .95), (0, .82)], .011, RD, .012),
            cutline("breast_line", F, front, sm([(.03, 1.160), (.12, 1.150), (.21, 1.185)], 2), .012, RD, .012, **M), skin_spiral("shoulder_spiral", Fa, front, .278, 1.262, .082, 1.35, 70, 1, **M), skin_spiral("thigh_spiral", Fl, front, .180, .600, .066, 1.15, 250, -1, **M),
            *[cutline(f"shin_ring{i}", Fl, front, [(.112, .345-.05*i), (.16, .332-.05*i), (.21, .328-.05*i), (.262, .336-.05*i), (.292, .350-.05*i)], .0115, RD, .012, **M) for i in range(2)], *[cutline(f"arm_ring{i}", Fa, front, [(.270, 1.085-.05*i), (.33, 1.100-.05*i), (.40, 1.105-.05*i), (.440, 1.100-.05*i)], .0115, RD, .012, **M) for i in range(2)]]
    belt = lay("belt", F, front, [(.0, .775), (.10, .782), (.19, .805), (.25, .835)], .028, .004, RED, **M); bl = lay("belt_line", F, front, [(0, .775), (.10, .782), (.19, .805), (.25, .835)], .010, .034, RD, mode="sub", **M)
    body = grp("Body", [*T_, *arm, *leg, foot("foot", .185, .070, .010, .235, .165, 10), *cuts, belt, bl, maro(0, .530, .785, .205, .190, .120, lean=-8), hand("hand", [.180, .872, .238], 176, .098, thumb=-1)])
    head, eyes = man(eye=(.225, .775, .120, 13), brow=((.02, .775), (.11, .850), (.25, .925), (.38, .910), (.46, .820))); hp = dict(at=[0, 1.355, .040], f=.535)
    rear = [bx("rear_field", -X+.060, X-.060, .070, H-.060, -.4, -.085, RM, mode="sub"), box("batten", [0, 1.1, -.075], [2*X-.10, .11, .065], RED, round=.1, repeat=lin(1, 3, 1, 0, .72, 0)), grp("Rear", [grp("turn", [grp("w", whorl("rear_whorl", 0, 1.46, .20, .085, 1.6, 90, 1, RL, .022, .015)+whorl("rear_low", 0, .74, .20, .085, 1.6, 270, -1, RL, .022, .015))], rotate=[0, 180, 0])])]
    about = "Mass: one thick upright plank. Cut: a deep field inside a plain square border. In it stands an ancestor in high relief: large oval head with a fan of forehead lines, shell eyes, broad nose, open lips with teeth; chest, belly and bent legs blended, fists on the belly, toes on the lower border. Cut into the body: spirals on shoulders and thighs, rib lines, rings on arms and shins. Added: belt and loincloth. The ground has crossing bands that form lozenges, hooks and spirals. Flat square ends, wall sockets."
    return about, tags("wall", ["ancestor panel", "carved wall panel", "poupou", "maori carving", "tiki panel"], "ground", {"Wood": CARVED, "Shell": SHELL}, setting=["town"], depicts="ancestor", sockets=wall_ends(X)), \
        [L("Wood", [*board, grp("Ground", bk, mirror="x"), *mid, body, grp("Head_half", [put("Head", head, **hp), bx("clip", -1, 1, 0, 3, -.08, 1, RED, mode="intersect")]), *rear], .62), L("Shell", [put("Eyes", eyes, **hp)], .25)]


# ---------------------------------------------------------------- slim post, one standing figure under a great square face, 2.4 m
def post_ancestor_slim():
    X = .225; yh, f = 1.700, .45; zb = -.045
    post = [bx("plinth", -.25, .25, 0, .27, -.20, .22, RED, .03), bx("plinth_line", -1, 1, .222, .236, -1, 1, RD, mode="seam", blend=.008), bx("slab", -X, X, .20, 1.80, -.18, zb, RM, .03), bx("pit", -.060, .060, .285, .73, -.10, .3, RD, mode="sub", round=.2)]
    post = [post[0], *post[2:], grp("plinth_line", [bx("o", -1, 1, .218, .234, -1, 1, RD), bx("i", -.240, .240, 0, 1, -.190, .210, RD, mode="sub")], mode="sub")]
    head, eyes = face([bx("block", -.5, .5, 0, 1.555, -.72, 0, RED, .05)], h=1.555, eye=(.275, .775, .112, 14), round_eye=True, brow=((0, .775), (.10, .860), (.25, .985), (.40, 1.045), (.53, 1.02)), br=.074, tongue=(.25, .44, 0), teeth=False, crown=3, cheek=2,
                      lip=((0, .420), (.12, .470), (.27, .520), (.385, .455), (.415, .325), (.360, .215), (.24, .165), (.12, .150), (0, .145)), gape=((.215, .335, .150, .070, -24), (0, .300, .22, .068, 0)))
    hp = dict(at=[0, yh, .145], f=f)
    # collar: a small face between two scrolls
    small, se = face([ball("dome", [0, .52, -.10], [.94, 1.10, .40], RL)], h=1.05, c=RL, cl=RL, tongue=(.34, .40, 0), teeth=False, crown=0, fan=False, cheek=0, notch=False, clip=None, eye=(.255, .700, .118, 10), brow=((0, .72), (.12, .78), (.26, .855), (.40, .83)))
    cp = dict(at=[0, 1.435, .105], f=.255); collar = [bx("collar", -X, X, 1.395, 1.72, -.17, .060, RED, .08), grp("Scrolls", whorl("scroll", .165, 1.590, .062, .055, 1.0, 40, 1, RL, .030, .0110, notch=False)+whorl("scroll_low", .180, 1.462, .044, .055, .8, 200, -1, RL, .026, .0105, notch=False), mirror="x")]
    T_ = [ball("chest", [0, 1.255, .020], [.350, .330, .300], RL), ball("belly", [0, 1.045, .035], [.285, .360, .285], RL, blend=.05), ball("hips", [0, .890, .020], [.345, .220, .270], RL, blend=.04), ball("breast", [.082, 1.285, .115], [.175, .130, .130], RL, blend=.025, **M)]
    arm = [spl("upper_arm", [(.165, 1.345, .035, .060), (.186, 1.225, .035, .056), (.184, 1.105, .055, .049)], RL, .012, **M), spl("forearm", [(.184, 1.110, .055, .049), (.176, 1.040, .110, .044), (.140, 1.010, .165, .037)], RL, .008, **M)]
    leg = [spl("thigh", [(.085, .885, .040, .084), (.128, .770, .085, .079), (.142, .665, .115, .066)], RL, .012, **M), spl("shin", [(.142, .670, .110, .064), (.136, .530, .055, .062), (.122, .365, .035, .046)], RL, .010, **M), ball("knee", [.143, .665, .155], [.100, .105, .070], RL, blend=.015, **M)]
    F = Skin2(T_); Fa = Skin2(T_+arm); Fl = Skin2(leg); teeth_ = [(.108, .815), (.135, .755), (.148, .695)]
    d = grp("Thigh_cuts", [cutline(f"slant{i}", Fl, front, [(.050+.012*i, .842-.048*i), (.090+.012*i, .806-.048*i), (.150+.010*i, .800-.048*i)], .0108, RD, .012, **M) for i in range(3)])
    d = d["children"]
    cuts = [cutline("breast_line", F, front, sm([(.022, 1.232), (.085, 1.212), (.150, 1.240)], 2), .0115, RD, .012, **M), cutline("middle", F, front, [(0, 1.36), (0, 1.25), (0, 1.13)], .011, RD, .012), *[cutline(f"abdomen{i}", F, front, sm([(0, 1.150-.052*i), (.05, 1.146-.052*i), (.105, 1.160-.052*i)], 2), .0112, RD, .011, **M) for i in range(4)],
            skin_spiral("shoulder_spiral", Fa, front, .160, 1.325, .046, .9, 60, 1, .0108, **M), *d, *[cutline(f"shin_ring{i}", Fl, front, [(.082, .520-.042*i), (.12, .508-.042*i), (.16, .508-.042*i), (.195, .520-.042*i)], .0108, RD, .011, **M) for i in range(3)]]
    belt = lay("belt", F, front, [(0, .925), (.08, .930), (.150, .945)], .022, .004, RED, **M)
    body = grp("Body", [*T_, *arm, *leg, foot("foot", .122, .268, -.02, .195, .125, 6, h=.075), *cuts, belt, maro(0, .690, .930, .165, .125, .080, lean=-9), hand("hand", [.112, 1.008, .185], 172, .068, thumb=-1, m=3)])
    back = grp("Back", [grp("turn", whorl("back_whorl", 0, 1.98, .150, .172, 1.4, 90, 1, RL, .024, .013)+whorl("back_low", 0, 1.10, .125, .172, 1.3, 270, -1, RL, .024, .0125)+band("back_band", [(0, 1.80, .014), (.05, 1.66, .026), (-.05, 1.48, .026), (0, 1.27, .014)], .176), rotate=[0, 180, 0])])
    about = "Mass: a square post on a plinth. The upper third is a great square face: steep notched brows, round shell eyes, wide open mouth with a long tongue, four rows of brow lines. Under it a collar with a small face between scrolls. Below stands the ancestor, freed from a backing slab: square chest, belly lines, hands on the belly, long bent legs with a deep pit between them. Cut: spirals on the shoulders, notches on the thighs, rings on the shins. Double spirals on the back."
    return about, tags("post", ["ancestor post", "carved post", "tiki pole", "poupou", "pou", "totem pole"], "ground", {"Wood": CARVED, "Shell": SHELL}, setting=["town"], depicts="ancestor"), \
        [L("Wood", [*post, *collar, back, body, put("Collar_face", small, **cp), put("Head", head, **hp)], .62), L("Shell", [put("Small_eyes", se, **cp), put("Eyes", eyes, **hp)], .25)]


# ---------------------------------------------------------------- two figures, one over the other, 2.6 m
def post_ancestor_double():
    X = .220; zb = -.035; f = .44
    post = [bx("plinth", -.245, .245, 0, .25, -.18, .24, RED, .03), bx("slab", -X, X, .20, 2.60, -.165, zb, RED, .04), box("plinth_cut", [0, .125, .24], [.014, .4, .03], RD, mode="sub", repeat=lin(2, 1, 1, .19))]
    head, eyes = face([bx("block", -.5, .5, .06, 1.62, -.62, 0, RED, .07)], h=1.62, eye=(.270, .800, .118, 28), brow=((0, .775), (.10, .860), (.24, 1.000), (.39, 1.095), (.54, 1.13)), br=.080, tongue=(.24, .40, 0), teeth=False, crown=2, cheek=1, nose=(.150, .575),
                      lip=((0, .455), (.12, .455), (.26, .520), (.370, .530), (.420, .430), (.380, .310), (.26, .225), (.13, .190), (0, .180)), gape=((.250, .400, .135, .062, 34), (0, .315, .215, .075, 0)))
    head += [grp("Chin_lobes", [ball("lobe", [.315, .075, .060], [.30, .33, .20], RL), spl("lobe_curl", [(px, py, .155, .018) for px, py, _ in double(.325, .080, .085, .8, 100, 1, .018, per=9)], RD, mode="sub")], mirror="x")]
    hp = dict(at=[0, 1.885, .135], f=f)
    # the upper figure's arms come down past the chin and hold the lower head
    grip = [spl("upper_arm", [(.185, 1.90, .02, .040), (.196, 1.80, .06, .040), (.188, 1.735, .10, .036)], RL, .004, **M), hand("grip", [.172, 1.700, .118], -112, .070, thumb=-1, m=3, bend=-.7)]
    low, le = man(eye=(.225, .800, .150, 26), slim=.56, mouth="closed", moko="bands", cheeklines=3, c=RL, brow=((.02, .760), (.10, .875), (.22, .985), (.36, 1.000), (.45, .900)), br=.046,
                  skull=[ball("skull", [0, .93, 0], [1.02, .98, .84], RL), box("jaw", [0, .46, .06], [.78, .84, .66], RL, blend=.10, round=.6), ball("chin", [0, .12, .24], [.44, .24, .30], RL, blend=.08)])
    lp = dict(at=[0, 1.255, .045], f=.345)
    T_ = [ball("chest", [0, 1.090, .020], [.300, .320, .270], RL), ball("belly", [0, .905, .050], [.300, .320, .300], RL, blend=.05), ball("hips", [0, .770, .020], [.340, .200, .240], RL, blend=.04), ball("shoulder", [.135, 1.170, .030], [.180, .170, .190], RL, blend=.03, **M)]
    arm = [spl("upper_arm", [(.150, 1.180, .040, .066), (.183, 1.060, .070, .046), (.180, .950, .095, .044)], RL, .010, **M), spl("forearm", [(.180, .955, .095, .044), (.150, .875, .150, .042), (.100, .855, .195, .036)], RL, .008, **M)]
    leg = [spl("thigh", [(.080, .775, .040, .078), (.138, .705, .115, .076), (.152, .640, .140, .064)], RL, .012, **M), spl("shin", [(.152, .645, .130, .064), (.142, .500, .055, .062), (.125, .340, .035, .046)], RL, .010, **M), ball("knee", [.152, .640, .180], [.115, .125, .080], RL, blend=.015, **M)]
    F = Skin2(T_); Fa = Skin2(T_+arm); Fl = Skin2(leg)
    cuts = [ball("arm_pit", [.118, 1.035, .140], [.052, .165, .170], RD, mode="sub", **M), cutline("collar", Fa, front, sm([(.02, 1.205), (.08, 1.195), (.145, 1.120), (.150, 1.060)][:3], 2), .0112, RD, .011, **M), cutline("collar2", Fa, front, sm([(.02, 1.165), (.055, 1.150), (.088, 1.095)], 2), .0112, RD, .011, **M),
            skin_spiral("shoulder_spiral", Fa, front, .160, 1.175, .046, .9, 200, 1, .0108, **M), *[cutline(f"knee_ring{i}", Fl, front, [(.090, .585-.040*i), (.125, .568-.040*i), (.165, .568-.040*i), (.205, .588-.040*i)], .0110, RD, .011, **M) for i in range(2)], skin_spiral("thigh_spiral", Fl, front, .140, .738, .034, .75, 30, -1, .0105, **M)]
    navel = [cyl("navel", [0, .960, .195], .030, .05, RL, axis="z", round=.3), cyl("navel_in", [0, .960, .215], .014, .05, RD, axis="z", mode="sub")]
    body = grp("Body", [*T_, *arm, *leg, foot("foot", .125, .248, -.02, .215, .130, 8, h=.075, toes=3), *cuts, *navel, maro(0, .600, .810, .170, .150, .100, lean=-10), hand("hand", [.072, .850, .208], 178, .070, thumb=-1, m=3)])
    back = grp("Back", [grp("turn", [grp(f"f{i}", whorl("w", 0, y, .135, .158, 1.35, a, h, RL, .024, .0125)) for i, (y, a, h) in enumerate(((2.25, 90, 1), (1.45, 270, -1), (.65, 90, 1)))], rotate=[0, 180, 0])]); rungs = grp("Rungs", [grp("five", [box("rung", [0, 0, 0], [.24, .018, .03], RD, repeat=lin(1, 5, 1, 0, .05, 0))], at=[0, y, -.165]) for y in (1.85, 1.05)], mode="sub")
    about = "Mass: a tall slab post on a square plinth. Upper figure: a square face with steep brows, slanted shell eyes, crescent mouth, chin lobes and a short tongue; its arms come down on both sides and its three-fingered hands hold the head below. Lower figure: a rounder head with ringed slanted eyes, closed lips and cheek lines, broad shoulders, looped arms with deep pits between arm and chest, hands meeting on the belly, squat legs with big knees. Double spirals and rungs on the back."
    return about, tags("post", ["ancestor post", "double figure post", "carved post", "tiki pole", "totem pole", "pou"], "ground", {"Wood": CARVED, "Shell": SHELL}, setting=["town"], depicts="ancestor"), \
        [L("Wood", [*post, rungs, back, body, put("Low_head", low, **lp), put("Head", head, **hp), *grip], .62), L("Shell", [put("Low_eyes", le, **lp), put("Eyes", eyes, **hp)], .25)]


# ---------------------------------------------------------------- grand doorway: great face on the lintel, figure posts, 2.75 m
def doorway_carved_grand():
    PX, hw = .945, .205; y0, y1, XL, rc = 1.93, 2.56, 1.40, .17; zl, zp = .19, .17; zg = zl-.045; ym = (y0+y1)/2
    lint = [bx("beam", 0, XL-rc, y0, y1, -zl, zl, RED), bx("beam_end", XL-rc-.01, XL, y0+rc, y1-rc, -zl, zl, RED), cyl("corner_top", [XL-rc, y1-rc, 0], rc, 2*zl, RED, axis="z"), cyl("corner_low", [XL-rc, y0+rc, 0], rc, 2*zl, RED, axis="z"),
            grp("step", [cyl("notch", [.935, y1+.045, 0], .085, 1, RED, axis="z")], mode="sub"), bx("field", .30, .905, y0+.045, y1-.045, zg, .5, RM, mode="sub", round=.08)]
    # the great ring with a shell boss, a fan of teeth round it
    cx, cy = .640, ym
    ring_ = [cyl("ring_boss", [cx, cy, zg+.030], .238, .10, RL, axis="z", round=.12), *rings("ring", cx, cy, zg+.085, [.205, .150], .020), cyl("dish", [cx, cy, zg+.085], .118, .05, RD, axis="z", mode="sub", round=.2), cyl("dish_rim", [cx, cy, zg+.045], .106, .10, RL, axis="z", round=.2), cyl("seat", [cx, cy, zg+.10], .082, .07, RD, axis="z", mode="sub"),
             None]
    n = spl("ring_teeth", [(x, y, zg+.084, .0115) for x, y in meander([(cx+.178*math.cos(math.radians(a)), cy+.178*math.sin(math.radians(a))) for a in range(0, 361, 10)], .017, .052, .5)], RD, mode="sub"); n["curvature"] = 0; ring_[-1] = n
    # the scroll at the end: one broad arm that rolls up, knobs along its outside
    kx, ky = 1.165, 2.275; kp = koru_(kx, ky, .172, 1.55, 250, 1)
    end = [grp("end_sink", [cyl("s", [kx, ky, zl], .205, .07, RM, axis="z")], mode="sub"), spl("koru", [(.930, 1.990, zl-.030, .024), (1.02, 2.010, zl-.020, .036), *[(x, y, zl-.012+.018*i/len(kp), .046-.012*i/len(kp)) for i, (x, y) in enumerate(kp)]], RL),
           *[ball(f"knob{i}", R([kx+.222*math.cos(math.radians(a)), ky+.222*math.sin(math.radians(a)), zl]), [.066, .066, .050], RL) for i, a in enumerate((-78, -52, -26, 0, 26, 52, 78, 104))]]
    links = band("link", [(.885, 2.47, .012), (.895, 2.36, .026), (.925, 2.22, .030), (.905, 2.08, .024), (.840, 2.005, .012)], zl-.010, notch=(1, 4))+band("leaf_up", [(.36, 2.49, .012), (.42, 2.50, .024), (.500, 2.475, .012)], zg+.004, line=False)+band("leaf_low", [(.36, 2.00, .012), (.42, 1.99, .024), (.500, 2.015, .012)], zg+.004, line=False)
    great, ge = face([bx("block", -.5, .5, .04, 1.42, -.72, 0, RED, .07)], h=1.42, tongue=(.32, .44, 0), eye=(.265, .745, .128, 20), brow=((0, .740), (.10, .815), (.25, .925), (.40, 1.000), (.54, 1.02)), br=.074, crown=2, cheek=2)
    gp = dict(at=[0, 1.880, .235], f=.60)
    # post: smiling face, a twisting body with one hand up and one on the belly, a mask with spiral eyes at the foot
    post = [bx("post", PX-hw, PX+hw, 0, y0+.05, -zp, zp, RED, .03), bx("panel", PX-hw+.030, PX+hw-.030, .135, 1.40, zp-.050, .4, RM, mode="sub", round=.05), bx("foot_line", PX-.4, PX+.4, .094, .108, zp-.012, .4, RD, mode="sub")]
    sf, se = face([bx("block", -.5, .5, 0, 1.36, -.50, 0, RED, .04)], h=1.36, eye=(.265, .765, .112, 20), brow=((0, .755), (.10, .840), (.25, .960), (.40, 1.020), (.53, 1.02)), br=.062, crown=2, cheek=0, teeth=False, nose=(.150, .555), tongue=(.27, .33, 0), notch=False,
                  lip=((0, .375), (.13, .378), (.28, .415), (.395, .480), (.435, .415), (.390, .310), (.28, .225), (.14, .170), (0, .160)), gape=((.255, .330, .135, .048, 24), (0, .275, .20, .066, 0)))
    sp = dict(at=[PX, 1.375, zp+.012], f=2*hw)
    z = zp-.030; P = lambda *q: [(PX+x, y, z+w, r) for x, y, w, r in q]
    T_ = [spl("trunk", P((.030, 1.325, .010, .070), (.045, 1.215, .030, .098), (-.010, 1.070, .045, .098), (-.045, .940, .035, .092), (.005, .820, .015, .070)), RL)]
    limbs = [spl("arm_up", P((.115, 1.265, .025, .042), (.150, 1.150, .040, .038), (.110, 1.080, .090, .034), (.055, 1.130, .122, .030)), RL, .008), spl("arm_low", P((-.060, 1.270, .020, .044), (-.142, 1.180, .040, .040), (-.140, 1.060, .070, .036), (-.075, .990, .125, .031)), RL, .008),
             spl("leg_in", P((-.060, .905, .035, .066), (-.130, .820, .060, .056), (-.115, .745, .045, .042), (-.065, .720, .040, .034)), RL, .010), spl("leg_out", P((.030, .870, .030, .066), (.120, .850, .055, .056), (.142, .760, .045, .042), (.100, .720, .040, .034)), RL, .010)]
    Ft = Skin2(T_); Fb = Skin2(T_+limbs); fx = lambda q: [(PX+a, b) for a, b in q]
    cuts = [skin_spiral("hip_spiral", Fb, front, PX-.052, .925, .058, 1.1, 60, 1, .0110), skin_spiral("breast_spiral", Fb, front, PX+.052, 1.225, .046, .9, 240, -1, .0108), *[cutline(f"rib{i}", Ft, front, fx([(-.075, 1.115-.040*i), (-.01, 1.095-.040*i), (.060, 1.105-.040*i)]), .0108, RD, .011) for i in range(2)]]
    hands = [hand("hand_up", [PX+.040, 1.145, z+.138], 118, .056, m=3, thumb=0, mirror=None), hand("hand_low", [PX-.058, .982, z+.140], 8, .056, m=3, thumb=0, mirror=None)]
    zz = zp-.052; mask = [ball("mask", [PX, .390, zz], [.345, .52, .12], RED), grp("Mask_at", [grp("Mask_half", [*whorl("eye", .088, .510, .076, zz+.028, 1.0, 100, 1, RL, .040, .0110, notch=False), *band("lid", [(.018, .615, .014), (.070, .640, .024), (.140, .615, .024), (.168, .520, .013)], zz+.030, line=False), *band("jowl", [(.030, .395, .014), (.085, .375, .028), (.128, .290, .030), (.090, .205, .028), (.030, .215, .014)], zz+.045)], mirror="x")], at=[PX, 0, 0]),
                          box("mask_nose", [PX, .485, zz+.075], [.050, .230, .070], RL, round=.5), ball("mask_nose_tip", [PX, .385, zz+.085], [.095, .060, .085], RL, blend=.01), ball("mask_mouth", [PX, .305, zz+.075], [.080, .110, .14], RD, mode="sub"), ball("mask_chin", [PX, .195, zz+.050], [.125, .110, .085], RL)]
    wood = [grp("Lintel", [*lint, *ring_, *end, *links], mirror="x"), grp("Posts", [*post, *T_, *limbs, *cuts, *hands, *mask, put("Small", sf, **sp)], mirror="x"), put("Great", great, **gp)]
    backs = [grp("Back", [grp("bs", whorl("b_ring", cx, cy, .215, zl-.008, 1.6, 90, 1, RL, .030, .015)+whorl("b_end", kx, ky, .170, zl-.008, 1.4, 270, 1, RL, .030, .0145, notch=False), mirror="x")], rotate=[0, 180, 0])]
    wood.append(grp("Back_cuts", [box("b_rungs", [PX, 1.0, -zp], [.26, .018, .03], RD, repeat=lin(1, 15, 1, 0, .10, 0), mirror="x")], mode="sub"))
    disc = [cyl("disc", [cx, cy, zg+.085], .076, .075, PB, axis="z", round=.25), grp("disc_ring", [cyl("o", [cx, cy, zg+.125], .056, .035, PA, axis="z"), cyl("i", [cx, cy, zg+.125], .042, .06, PA, axis="z", mode="sub")], mode="sub"), cyl("pupil", [cx, cy, zg+.092], .021, .075, PK, axis="z", round=.2)]
    about = "Mass: a long lintel with rounded ends on two square posts. In the middle of the lintel a great face block that stands taller and prouder, tongue over the edge. Cut: sunk fields. On each side a ringed shell boss in a wheel of notches, a leaf band and an end scroll with knobs. Each post: a smiling face, a twisting body with one hand raised and one on the belly, and a mask with spiral eyes at the foot. Mirror x. Spirals and rungs on the back. The wall's hole runs behind the posts and lintel."
    return about, tags("doorway", ["carved doorway", "door frame", "maori doorway", "whatitoka", "carved lintel", "pare"], "opening", {"Wood": CARVED, "Shell": SHELL}, setting=["town"], depicts="ancestor", cut={"shape": "rect", "at": [0, 0, 0], "size": [2*PX, 2.20]}), \
        [L("Wood", wood+backs, .62), L("Shell", [grp("Discs", disc, mirror="x"), grp("Small_eyes", [put("e", se, **sp)], mirror="x"), put("Eyes", ge, **gp)], .25)]
def koru_(cx, cy, r, turns, a0, hd, r1=.030, per=11):
    from he02 import spiral
    return spiral(cx, cy, r, r1, turns, a0, hd, per)


# ---------------------------------------------------------------- bargeboard end with four open fingers, 1.6 m
def bargeboard_fingers():
    an = -32.; T = .055; ca, sa = math.cos(math.radians(an)), math.sin(math.radians(an)); ox, oy = -.80, 1.50
    W_ = lambda u, v: (ox+u*ca-v*sa, oy+u*sa+v*ca)       # u along the board from its top left corner, v across (down is negative)
    D = .60; U = 1.19
    c0 = W_(.45, -D/2); board = [box("board", R([*c0, 0]), R([1.32, D, 2*T]), RED, round=.03, rotate=[0, 0, an])]
    rd_ = [cyl("knuckle_a", R([*W_(1.03, -.175), 0]), .205, 2*T, RED, axis="z", round=.05), cyl("knuckle_b", R([*W_(.93, -.445), 0]), .205, 2*T, RED, axis="z", round=.05)]
    # fingers: thick strands clipped to the board's thickness, each ends in a coil
    tips = [(1.63, .145), (1.675, -.070), (1.64, -.290), (1.54, -.500)]; roots = [(1.02, -.075), (1.02, -.235), (.98, -.390), (.90, -.535)]
    fing = []; coil_ = []
    for i, ((tu, tv), (ru, rv)) in enumerate(zip(tips, roots)):
        r = .104; fing.append(spl(f"finger{i}", [(*W_(ru, rv), 0, .072), (*W_(ru+.20, rv-.012), 0, .064), (*W_(tu-.22, (rv+tv)/2-.065), 0, .060), (*W_(tu-.03, tv-.050), 0, .058)], RED)); fing.append(cyl(f"tip{i}", R([*W_(tu, tv), 0]), r, 2*T, RED, axis="z", round=.05))
    fg = grp("Fingers", [*fing, bx("slab", -3, 3, -3, 3, -.047, .047, RED, mode="intersect")])
    fg["children"] = [grp("strands", [q for q in fing if "points" in q]+[fg["children"][-1]]), *[q for q in fing if "points" not in q]]
    face_ = []; fz = T
    for i, (tu, tv) in enumerate(tips):
        x, y = W_(tu, tv); p = koru_(x, y, .074, 1.35, 180+an+20, 1, .008, 10); lead = []
        face_.append(spl(f"tip_coil{i}", [(a, b, fz+.004, .018-.005*j/len(p)) for j, (a, b) in enumerate(p)], RD, mode="sub")); face_.append({**face_[-1], "name": f"tip_back{i}", "points": [[q[0], q[1], -q[2], q[3]] for q in face_[-1]["points"]]})
        q = curve([w[:2] for w in fing[2*i]["points"]], 8); q = q[9:-3][::3]; face_.append(spl(f"strand_line{i}", [(*w, .052, .010 if j in (0, len(q)-1) else .015) for j, w in enumerate(q)], RD, mode="sub"))
    xa, ya = W_(1.03, -.175); xb, yb = W_(.93, -.445)
    sp = [cyl("wheel_a", R([xa, ya, fz]), .215, .055, RED, axis="z", round=.2), *rings("ring_a", xa, ya, fz+.030, [.190], .018), *whorl("spiral_a", xa, ya, .165, fz+.010, 1.45, 60, 1, RL, .040, .0175, notch=False), cyl("wheel_b", R([xb, yb, fz+.010]), .215, .055, RED, axis="z", round=.2), *rings("ring_b", xb, yb, fz+.040, [.190], .018), *whorl("spiral_b", xb, yb, .165, fz+.020, 1.45, 240, -1, RL, .040, .0175, notch=False)]
    # bands that run down from the upper end: two long ribs with a notched ground between, a lizard, slanted ridges
    b = lambda n, q, **k: band(n, [(*W_(u, v), r) for u, v, r in q], fz-.002, **k)
    top = [*b("rib_a", [(.02, -.055, .018), (.16, -.200, .030), (.34, -.335, .034), (.56, -.420, .032), (.735, -.440, .020)]), *b("rib_b", [(.20, -.040, .016), (.335, -.115, .028), (.50, -.225, .030), (.66, -.300, .022), (.76, -.330, .013)]),
           *b("rib_c", [(-.14, -.300, .020), (.05, -.420, .028), (.25, -.520, .028), (.50, -.560, .024), (.74, -.560, .014)], line=False)]
    d = grp("Ground_teeth", [grp("run", [box("tooth", [0, 0, 0], [.022, .070, .03], RD, rotate=[0, 0, -28])], repeat=lin(13, 1, 1, .049, 0, 0))], at=R([*W_(.415, -.270), fz]), rotate=[0, 0, an-27], mode="sub")
    ridg = [spl(f"flow{i}", [(*W_(u+.0, v), fz+.003, w) for u, v, w in q], RD, mode="sub") for i, q in enumerate(([(.05, -.500, .010), (.16, -.555, .014), (.30, -.572, .010)], [(-.02, -.250, .010), (.10, -.345, .014), (.24, -.430, .010)]))]
    kr = [W_(u, v) for u, v in koru_(.665, -.175, .082, 1.35, 215, 1, .012, 10)]; lead = [(*W_(.340, -.060), .014), (*W_(.430, -.130), .026), (*W_(.520, -.200), .032)]
    pts = [*lead, *[(x, y, .032-.012*j/len(kr)) for j, (x, y) in enumerate(kr)]]; liz = band("koru", pts, fz)[:1]+[ball("koru_leaf", R([*W_(.470, -.085), fz]), [.16, .050, .05], RL, rotate=[0, 0, an-24])]
    edge = [box("edge_line", R([*W_(.40, -.022), fz]), [1.0, .013, .02], RD, rotate=[0, 0, an], mode="sub")]
    cut = [bx("end_cut", -3, -.80, -3, 4, -1, 1, RED, mode="sub")]
    back_ = [grp("Back", [cyl("bw_a", R([xa, ya, -fz]), .200, .045, RL, axis="z", round=.2), cyl("bw_b", R([xb, yb, -fz]), .200, .045, RL, axis="z", round=.2), *[spl(f"bg_{i}", [(px, py, -fz-.026, .018) for px, py, _ in double(x, y, .165, 1.4, a, h, .018, per=10)], RD, mode="sub") for i, (x, y, a, h) in enumerate(((xa, ya, 60, 1), (xb, yb, 240, -1)))]]),
             *[spl(f"back_rib{i}", [(*W_(u, v), -fz-.003, .015) for u, v in q], RD, mode="sub") for i, q in enumerate(([(.05, -.10), (.30, -.24), (.70, -.30)], [(-.10, -.30), (.20, -.42), (.66, -.46)]))]]
    wood = [*board, *rd_, fg, *top, d, *ridg, *edge, *liz, *cut, *sp, *back_, *face_]
    ymin = min(W_(tu, tv)[1]-.108 for tu, tv in tips)
    about = "Mass: a thick bargeboard end lying at the slope of the roof, its upper end cut plumb to meet the next board. Its lower end opens into four fingers with open gaps between them, each a strand clipped to the board's thickness that ends in a coil. Added: two large spiral wheels at the knuckles, long ribs that run down the board with a notched ground between them, a curling frond. Cut: spirals, edge line, flowing grooves; plainer spirals on the back."
    return about, tags("bargeboard", ["raparapa", "carved bargeboard", "bargeboard end", "gable board", "maihi", "carved fingers"], "roof", {"Wood": CARVED}, setting=["town"]), [L("Wood", [grp("Board", wood, at=[0, r4(-ymin), 0])], .62)]


# ---------------------------------------------------------------- gate: two figure posts, crossing gable boards, a figure at the apex, 4.2 m
def gate_gable_figures():
    PX, hw, hd = 1.24, .20, .19; Hp = 3.16; an = 35.; ya = 3.44; bw = .40; zb = -.02
    def tiers(x, ys, n):                                  # stacked cups: each flares upward, its front lip cut to a V, dark pits under the corners
        s = .262; one = [box("cup", [0, 0, 0], [.42, .262, .40], RED, cone=.20, rotate=[180, 0, 0], round=.08), box("lip", [.105, .172, 0], [.30, .16, .60], RED, mode="sub", rotate=[0, 0, 22], mirror="x"), box("lip_side", [0, .172, .105], [.60, .16, .30], RED, mode="sub", rotate=[-22, 0, 0], mirror="z")]
        pits = [box("pit", [.105, -.020, hd-.020], [.085, .085, .13], RD, rotate=[0, 0, 28], mirror="xz")]
        return [grp("Cups", one, at=R([x, ys+s*(n-1)/2, 0]), repeat=lin(1, n, 1, 0, s, 0)), grp("Pits", pits, at=R([x, ys+s*(n-1)/2, 0]), repeat=lin(1, n, 1, 0, s, 0), mode="sub")]
    def fig(x, y, z, hands_up):                           # shoulders, chest, arms; y is the shoulder height
        T_ = [ball("chest", [0, y-.12, z-.02], [.40, .34, .30], RL), ball("belly", [0, y-.33, z-.01], [.34, .32, .30], RL, blend=.05), ball("breast", [.085, y-.09, z+.085], [.16, .13, .11], RL, blend=.02, **M)]
        if hands_up: a = [spl("upper_arm", [(.165, y-.05, z-.01, .058), (.182, y-.19, z+.02, .052), (.170, y-.30, z+.07, .046)], RL, .010, **M), spl("forearm", [(.170, y-.29, z+.07, .046), (.140, y-.245, z+.125, .040), (.105, y-.195, z+.150, .034)], RL, .008, **M)]; h = hand("hand", [.088, y-.182, z+.160], 160, .070, m=3, thumb=-1)
        else: a = [spl("upper_arm", [(.165, y-.05, z-.01, .058), (.184, y-.18, z+.02, .052), (.176, y-.29, z+.06, .046)], RL, .010, **M), spl("forearm", [(.176, y-.285, z+.06, .046), (.140, y-.35, z+.125, .041), (.095, y-.365, z+.155, .035)], RL, .008, **M)]; h = hand("hand", [.082, y-.366, z+.165], 176, .066, m=3, thumb=-1)
        Fa = Skin2(T_+a); F = Skin2(T_)
        return grp("Figure", [*T_, *a, skin_spiral("shoulder", Fa, front, .155, y-.075, .042, .85, 60, 1, .0108, **M), h, *[cutline(f"collar{i}", F, front, sm([(0, y-.095-.035*i), (.05, y-.085-.035*i), (.095, y-.050-.035*i)], 2), .0112, RD, .011, **M) for i in range(2)], *[cutline(f"belly{i}", F, front, sm([(0, y-.40-.035*i+.18*(not hands_up)), (.05, y-.392-.035*i+.18*(not hands_up)), (.10, y-.370-.035*i+.18*(not hands_up))], 2), .0112, RD, .011, **M) for i in range(2)]], at=R([x, 0, 0]))
    dome = [box("skull", [0, .69, -.42], [1.0, 1.34, .92], RED, round=.50)]
    ph, pe = face(dome, h=1.32, round_eye=True, eye=(.265, .765, .112, 0), brow=((0, .770), (.10, .830), (.25, .930), (.40, .975), (.52, .95)), br=.066, tongue=None, crown=3, cheek=1, fan=False)
    pp = dict(at=[PX, 2.545, .205], f=.43)
    post = [bx("plinth", PX-.215, PX+.215, 0, .20, -.205, .205, RED, .05), bx("core", PX-.150, PX+.150, .1, 2.70, -.140, .140, RED, .1), *tiers(PX, .330, 7), bx("shaft", PX-hw, PX+hw, 2.00, 2.68, -hd, .05, RED, .10), box("waist", [PX, 2.045, .02], [.43, .10, .40], RL, round=.3), box("waist_line", [PX, 2.045, .22], [.36, .014, .03], RD, mode="sub"), fig(PX, 2.56, .085, False)]
    # boards: a sunk field with spirals, lozenges and rungs
    L_ = 2.36; bd = [bx("board", -.12, L_, -bw/2, bw/2, zb-.095, zb+.095, RED, .03), grp("fields", [bx("field", .20, L_-.055, -bw/2+.055, bw/2-.055, zb+.070, .5, RM)], mode="sub"), grp("back_field", [bx("field", .20, L_-.055, -bw/2+.055, bw/2-.055, -.5, zb-.070, RM)], mode="sub")]
    zf = zb+.070; pat = []
    us = [.415, .755, 1.095, 1.885, 2.165]
    for i, u in enumerate(us): pat += [grp(f"Wheel{i}", whorl("w", u, 0, .125, zf-.012, 1.25, 90+50*i, 1 if i % 2 else -1, RL, .036, .0135, notch=i % 2 == 0))]
    pat += [grp("dividers", [box(f"d{i}", R([u, 0, zf+.004]), [.024, bw-.10, .036], RL) for i, u in enumerate((.585, .925, 1.265, 2.025))]), grp("corners", [cyl("c", [.170, .145, zf+.004], .040, .030, RL, axis="z"), ], at=[.755, 0, 0], repeat=lin(3, 1, 1, .34, 0, 0), mirror="y") if 0 else box("rail", [1.25, .130, zf], [2.1, .014, .02], RL)]
    pat[-1] = grp("Back_pattern", [cyl("lo", [0, 0, 0], .120, .036, RL, axis="z", round=.2), *rings("r", 0, 0, -.018, [.085, .045], .018)], at=R([1.095, 0, zb-.078]), repeat=lin(3, 1, 1, .34, 0, 0))
    board = grp("Board", [grp("turned", [*bd, *pat], at=[0, ya, 0], rotate=[0, 0, -an])], mirror="x")
    ah, ae = face(dome, h=1.32, eye=(.270, .750, .126, 24), brow=((0, .745), (.10, .825), (.25, .945), (.40, 1.015), (.52, 1.01)), br=.070, tongue=(.27, .38, 0), teeth=False, crown=1, cheek=1)
    ap = dict(at=[0, 3.700, .205], f=.44)
    apex = [bx("apex", -.205, .205, 3.00, 3.86, -.19, .07, RED, .10), fig(0, 3.72, .105, True), box("belt", [0, 3.215, .03], [.43, .075, .40], RL, round=.3), *[box(f"belt_line{i}", [0, 3.215, s*.23], [.36, .014, .03], RD, mode="sub") for i, s in enumerate((1, -1))],
            *[spl(f"tail{i}", [((i-1.5)*.100, 3.19, .03, .055), ((i-1.5)*.104, 3.04, .04, .054), ((i-1.5)*.100, 2.93+.030*abs(i-1.5), .035, .034)], RL) for i in range(4)], *[spl(f"tail_b{i}", [((i-1.5)*.100, 3.19, -.10, .055), ((i-1.5)*.104, 3.04, -.10, .054), ((i-1.5)*.100, 2.95+.030*abs(i-1.5), -.09, .034)], RL) for i in range(4)]]
    e = PX+.215
    about = "Mass: two square posts, two boards that cross their necks and meet at the apex, a third short post there. Every post carries a figure: rounded head with notched brows, shell eyes and open figure-eight mouth, chest, arms with hands on the belly (the apex figure lifts its hands to the chest and shows its tongue, the side figures have round eyes and teeth). Posts below the waist: one flaring cup with a V lip and dark pits, repeated seven times. Boards: sunk field with spirals between ribs. The apex post ends in four hanging fingers. Mirror x. The board ends run over the walls beside it."
    return about, tags("gateway", ["carved gate", "gabled gate", "maori gate", "waharoa", "village entrance", "tiki gate"], "ground", {"Wood": CARVED, "Shell": SHELL}, setting=["town"], depicts="ancestor", sockets=wall_ends(e)), \
        [L("Wood", [board, grp("Back_whorls", [grp("turn", [grp("pair", whorl("bw", PX, 2.36, .140, .180, 1.4, 90, 1, RL, .026, .0135), mirror="x"), *whorl("apex_back", 0, 3.46, .145, .180, 1.4, 90, 1, RL, .026, .0135)], rotate=[0, 180, 0])]), grp("Posts", [*post, put("Head", ph, **pp)], mirror="x"), grp("Apex", [*apex, put("Head", ah, **ap)])], .62), L("Shell", [grp("Post_eyes", [put("e", pe, **pp)], mirror="x"), put("Apex_eyes", ae, **ap)], .25)]


TYPES = {"panel_ancestor": "walls", "post_ancestor_slim": "posts", "post_ancestor_double": "posts", "doorway_carved_grand": "doors", "bargeboard_fingers": "roofs", "gate_gable_figures": "gates"}
if __name__ == "__main__":
    TMP = ROOT / "_scratch/he36"; TMP.mkdir(parents=True, exist_ok=True); memo = TMP / "numbers.json"; nums = json.load(open(memo)) if memo.exists() else {}
    for t in sys.argv[1:] or TYPES:
        d = ROOT / "maori/architecture" / TYPES[t] / t / "candidates"; d.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"; json.dump(nums, open(memo, "w"))
        about, tg, layers = globals()[t](); json.dump({"about": about, "tags": tg, "layers": layers}, open(d / f"{nums[t]}.json", "w"), indent=1, default=float)
        print(f"maori/architecture/{TYPES[t]}/{t}:{nums[t]}", sum(count(x) for l in layers for x in l["shapes"]))
