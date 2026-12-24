# SH33 part 2 (exec'd by sh33.py)

def circ3(p1, p2, p3):
    (ax, ay), (bx, by), (cx, cy) = p1, p2, p3
    d = 2*(ax*(by-cy)+bx*(cy-ay)+cx*(ay-by))
    ux = ((ax*ax+ay*ay)*(by-cy)+(bx*bx+by*by)*(cy-ay)+(cx*cx+cy*cy)*(ay-by))/d
    uy = ((ax*ax+ay*ay)*(cx-bx)+(bx*bx+by*by)*(ax-cx)+(cx*cx+cy*cy)*(bx-ax))/d
    return ux, uy, math.hypot(ax-ux, ay-uy)

@design("arms/dagger_curved_indian")
def dagger_curved():
    gy = .165; tip = (.12, .485)
    ax_, ay_, Ro = circ3((-.042, gy), (-.022, gy+.17), tip)
    bx_, by_, Ri = circ3((.034, gy), (.034, gy+.13), tip)
    t, b = .012, .022
    def turned_z(n, x, y, prof, col, **k): return grp(n, [lathe(n+"_l", [0, 0, 0], [P(*p) for p in prof], col)], at=[r4(x), r4(y), 0], rotate=[90, 0, 0], **k)
    steel = [turned_z("outer", ax_, ay_, [(Ro-2*b, -2*t), (Ro, -.0014), (Ro, .0014), (Ro-2*b, 2*t)], ST_L),
             turned_z("inner", bx_, by_, [(Ri+2*b, -2*t), (Ri, -.0014), (Ri, .0014), (Ri+2*b, 2*t)], ST_L, mode="sub"),
             box("slab", [.05, (gy+.475)/2, 0], [.3, .475-gy, 2*t*.8], ST_L, mode="intersect"),
             path("rib", [(-.004, gy+.01, 0, .012), (.004, gy+.12, 0, .0115), (.035, gy+.22, 0, .010), (.085, gy+.29, 0, .0065)], ST)]
    brass = [box("guard", [0, gy-.004, 0], [.112, .026, .042], BR_L, round=.3), ball("quillon", [.056, gy-.004, 0], [.03, .034, .034], BR, mirror="x"),
             box("sleeve", [-.003, gy+.032, 0], [.072, .05, .03], BR, round=.1), ball("tongue", [-.003, gy+.056, 0], [.038, .05, .028], BR),
             ball("gem", [-.003, gy+.028, .015], [.022, .03, .012], BR_D),
             path("cap", [(-.004, .028, 0, .03), (.022, .014, 0, .019), (.052, .022, 0, .014)], BR),
             cyl("cap_ring", [-.003, .037, 0], .031, .022, BR_L, round=.3),
             cyl("grip_ring", [0, gy-.024, 0], .027, .014, BR_L, round=.3)]
    for i, (x, y) in enumerate(((-.002, .07), (-.001, .10), (0, .13))):
        brass.append(ball(f"stud{i}", [x, y, .0215], [.018, .018, .012], BR_L))
    wood = [path("grip", [(-.004, .036, 0, .027), (-.003, .07, 0, .021), (0, .11, 0, .025), (0, .16, 0, .023)], "#6a2c1a")]
    about = "Mass: a khanjar standing hilt down: swelling wooden grip hooked into a brass beak pommel, short brass crossguard, a strongly curved two-edged blade with bevelled edges and a raised midrib. Added: brass blade sleeve and grip studs."
    return about, tags("dagger", ["khanjar", "curved dagger", "knife", "jambiya", "kard"], "held", {"Steel": M("steel", "polished"), "Brass": M("brass"), "Wood": M("teak", "polished")},
                       setting=["palace", "battlefield"]), [L("Steel", steel, .25, 1), L("Brass", brass, .35, 1), L("Wood", wood, .4)]

@design("arms/chakram")
def chakram():
    BLUE, BLUE_D, GOLD = "#27477c", "#1a325c", "#c29f52"
    H = .40
    rf = nspline([(.02, .112), (.08, .098), (.16, .077), (.24, .056), (.32, .036), (.39, .019)])
    cone = [lathe("cone", [0, 0, 0], [P(rf(y), y) for y in [.02+.37*i/12 for i in range(13)]], BLUE)]
    wraps = []
    for i in range(12):
        y = .045+.028*i
        wraps.append(tor(f"wrap{i}", (0, y, 0), rf(y)+.001, .0085, BLUE_D if i % 2 else "#335a98", rot=(90+(9 if i % 2 else -9), 0, 0), m=18))
    base = [turn("base", [(.12, 0), (.135, .008), (.128, .024), (.112, .032)], WD), cyl("finial_neck", [0, .39, 0], .014, .03, BR),
            ball("finial", [0, .418, 0], [.046, .044, .046], BR), ball("point", [0, .445, 0], [.018, .03, .018], BR_L)]
    steel, inl = [], []
    for i, (y, w) in enumerate(((.085, .060), (.185, .052), (.28, .044))):
        ri = rf(y)-.002; ro = ri+w
        steel.append(grp(f"ring{i}", [turn("r", [(ro-.012, y-.008), (ro, y-.0015), (ro, y+.0015), (ro-.012, y+.008)], ST_L), cyl("bore", [0, y, 0], ri, .05, ST_D, mode="sub")]))
        inl.append(ring(f"line{i}", y+.005, y+.011, ri+.02, ri+.008, GOLD))
        for k in range(10):
            a = 36*k
            inl.append(cyl(f"d{i}_{k}", [r4((ri+.0145)*sn(a)), y+.008, r4((ri+.0145)*cs(a))], .0075, .008, GOLD, round=.3))
    about = "Mass: a tall cloth-wound turban cone on a turned wooden base, three broad flat steel quoits with sharpened outer edges threaded over it. Added: crossed cloth wraps, gold inlay rings and dots, a brass finial."
    return about, tags("throwing_weapon", ["chakram", "quoit", "throwing ring", "chakkar", "war quoit"], "surface", {"Wood": M("lumber", "polished"), "Cloth": M("cloth", hollow=True), "Brass": M("brass"), "Steel": M("steel", "polished"), "Gold": M("gold")},
                       parts={"rings": {"layers": ["Steel", "Gold"], "joint": "loose"}}, setting=["battlefield", "temple"]), [L("Wood", base[:1], .45), L("Cloth", cone+wraps, .85), L("Brass", base[1:], .35, 1), L("Steel", steel, .25, 1), L("Gold", inl, .3, 1)]

@design("arms/helmet_indian")
def helmet():
    by = .185; R = .125
    bowl = [turn("dome", [(R, by), (R*1.0, by+.03), (R*.95, by+.065), (R*.82, by+.10), (R*.62, by+.127), (R*.38, by+.145), (R*.14, by+.155), (0, by+.158)], ST),
            turn("in", [(R-.012, by-.02), (R-.012, by+.03), (R*.95-.013, by+.065), (R*.82-.014, by+.095), (R*.55, by+.12), (0, by+.135)], ST_D, mode="sub")]
    for i in range(12):
        a = 30*i+15
        bowl.append(path(f"flute{i}", [(R*f*sn(a), y, R*f*cs(a), .0055) for f, y in ((.99, by+.045), (.94, by+.07), (.81, by+.103), (.60, by+.131), (.30, by+.152))], ST_L))
    brass = [ring("band", by-.004, by+.036, R+.008, R-.008, BR, round=.2), ring("band_lip", by+.032, by+.044, R+.012, R-.008, BR_L, round=.5),
             ball("dot", [0, by+.016, 0], [.016, .016, .016], BR_L, repeat=rad(22, R+.007)),
             turn("cup", [(.042, by+.146), (.036, by+.16), (.016, by+.17), (.012, by+.186), (.022, by+.196), (.01, by+.206)], BR_L),
             turn("spike", [(.013, by+.20), (.016, by+.215), (.009, by+.245), (0, by+.295)], ST_L)]
    brass[-1]["color"] = BR_L
    for s in (1, -1):
        x = s*.062; z = math.sqrt((R+.012)**2-x*x)
        brass.append(rod(f"plume_tube{s}", (x, by+.012, z), (x*1.18, by+.105, z*1.03), .012, BR_L, .2))
        brass.append(ball(f"tube_cap{s}", [r4(x*1.18), by+.108, r4(z*1.03)], [.032, .026, .032], BR))
    zn = R+.014
    nose = [rod("bar", (0, .095, zn), (0, by+.085, zn), .0085, ST_L, .3), box("leaf", [0, .09, zn], [.042, .042, .012], ST_L, rotate=[0, 0, 45]),
            ball("top", [0, by+.092, zn], [.036, .034, .016], ST_L)]
    keeper = [box("keeper", [0, by+.018, zn-.004], [.034, .05, .034], BR_D, round=.25)]
    mail = [turn("curtain", [(.160, .004), (.152, .05), (.140, .11), (.128, .16), (.122, by+.008)], "#7d838a"),
            turn("curtain_in", [(.144, -.02), (.134, .05), (.122, .11), (.112, .16), (.108, by+.03)], "#54585e", mode="sub"),
            box("face", [0, .08, .16], [.15, .20, .14], "#54585e", mode="sub", round=.5),
            box("dag", [0, -.002, 0], [.03, .03, .5], "#54585e", rotate=[0, 0, 45], mode="sub") ]
    mail.pop()
    rows = []
    for j in range(8):
        y = .016+.0215*j
        r = .160-(y-.004)*.21 if y < .11 else .140-(y-.11)*.22
        for k in range(36):
            a = 10*k+5*(j % 2)
            x, z = r*sn(a), r*cs(a)
            if z > .06 and abs(x) < .08 and y < .175: continue
            rows.append(a)
        rows_shape = ball(f"mail{j}", [0, y, 0], [.0235, .022, .0235], "#9aa0a7" if j % 2 else "#868c93", repeat=rad(38, r4(r-.002)))
        mail.append(grp(f"row{j}", [rows_shape, box("open", [0, y, .16], [.17, .1, .15], "#54585e", mode="sub")], rotate=[0, 0, 0]))
    hem = [ball("tooth", [0, .012, 0], [.032, .03, .022], BR, repeat=rad(26, .158)), box("open", [0, .012, .16], [.17, .1, .15], BR, mode="sub")]
    about = "Mass: a fluted round steel skull cap, hollow, with a brass brow band, two plume tubes and a tall spike on a brass cup. Added: a sliding nose guard in its keeper, a mail curtain built as a thick shell with rows of rings, open at the face, with a brass dagged hem."
    return about, tags("helmet", ["khula khud", "spiked helmet", "war helmet", "armour", "mail helmet"], "surface", {"Steel": M("steel", "polished", hollow=True), "Brass": M("brass", hollow=True), "Mail": M("mail", hollow=True), "Steel_nose": M("steel", "polished"), "Brass_trim": M("brass")},
                       parts={"nose_guard": {"layers": ["Steel_nose"], "joint": "slide", "pivot": [0, by+.018, zn], "axis": [0, 1, 0]}}, setting=["palace", "battlefield"]), \
        [L("Steel", bowl, .3, 1), L("Brass", brass+keeper, .32, 1), L("Mail", mail, .45, 1), L("Brass_trim", hem, .35, 1), L("Steel_nose", nose, .25, 1)]

# ---------------------------------------------------------------- vehicles
def cartwheel(x, R):
    """Wooden spoked wheel with iron tyre, axle along x."""
    w = .085
    wood = [grp("rim", [cyl("o", [0, 0, 0], R-.02, w, WD, axis="x"), cyl("i", [0, 0, 0], R*.80, .4, WDD, axis="x", mode="sub")])]
    for i in range(12):
        a = 30*i
        wood.append(grp(f"spoke{i}", [box("s", [0, R*.47, 0], [.055, R*.70, .055], WDL, round=.35), box("foot", [0, R*.23, 0], [.07, .08, .075], WD, round=.3)], rotate=[a, 0, 0]))
    wood += [cyl("hub", [0, 0, 0], .11, .22, WD, axis="x", round=.25), cyl("nose", [0, 0, 0], .07, .30, WDD, axis="x", round=.3)]
    iron = [grp("tyre", [cyl("o", [0, 0, 0], R, w*.9, "#4b4f54", axis="x", round=.1), cyl("i", [0, 0, 0], R-.035, .4, "#4b4f54", axis="x", mode="sub")])]
    for i in range(12):
        a = 30*i+15
        iron.append(cyl(f"nail{i}", [0, r4((R-.07)*cs(a)), r4((R-.07)*sn(a))], .022, w+.025, "#70757b", axis="x", round=.4))
    iron += [cyl("band", [.1, 0, 0], .116, .03, "#4b4f54", axis="x", round=.2), cyl("bandb", [-.1, 0, 0], .116, .03, "#4b4f54", axis="x", round=.2), ball("cap", [.155 if x > 0 else -.155, 0, 0], [.06, .09, .09], "#4b4f54")]
    return grp("wheel", wood, at=[x, R, 0]), grp("wheeli", iron, at=[x, R, 0])

@design("vehicles/cart_bullock")
def cart():
    R = .66; BY = .80
    wl, il = cartwheel(-.80, R); wr, ir = cartwheel(.80, R)
    bed, iron = [], []
    bed += [box("axle", [0, R, 0], [1.82, .09, .11], WDD, round=.2), box("block", [.55, R+.07, 0], [.12, .09, .42], WD, round=.15, mirror="x")]
    bed += [box("beam", [.62, BY, -.05], [.09, .11, 2.05], WD, round=.15, mirror="x"), box("end_f", [0, BY, .93], [1.36, .10, .09], WD, round=.15), box("end_b", [0, BY, -1.03], [1.36, .10, .09], WD, round=.15)]
    for i in range(10):
        bed.append(box(f"plank{i}", [0, BY+.055, -.955+.198*i], [1.30, .045, .18], WDL if i % 3 else "#8a4a28", round=.1))
    for s in (-1, 1):
        for i, z in enumerate((-.98, -.50, -.02, .46, .90)):
            bed.append(cyl(f"post{s}_{i}", [s*.66, BY+.23, z], .032, .46, WD, round=.2))
            bed.append(ball(f"knob{s}_{i}", [s*.66, BY+.47, z], [.085, .08, .085], WDL))
        bed += [box(f"rail{s}", [s*.66, BY+.38, -.04], [.055, .06, 1.95], WDL, round=.3), box(f"rail2{s}", [s*.66, BY+.21, -.04], [.04, .045, 1.95], WD, round=.3)]
    for i, x in enumerate((-.44, -.22, 0, .22, .44)):
        bed.append(cyl(f"back{i}", [x, BY+.21, -1.03], .028, .34, WDL, round=.2))
    bed.append(box("back_rail", [0, BY+.38, -1.03], [1.36, .06, .055], WD, round=.3))
    # pole: two shafts from the bed joining under the yoke
    bed += [rod("shaft_l", (-.45, BY-.02, .55), (-.035, .90, 2.0), .05, WD, .3), rod("shaft_r", (.45, BY-.02, .55), (.035, .90, 2.0), .05, WD, .3),
            rod("pole", (0, .895, 1.9), (0, .93, 2.22), .058, WD, .3), rod("cross", (-.26, .845, 1.25), (.26, .845, 1.25), .035, WDL, .3),
            rod("prop", (0, .02, 1.62), (0, .87, 1.62), .04, WDD, .2), box("prop_foot", [0, .025, 1.62], [.2, .05, .12], WDD, round=.3)]
    yoke = [path("yoke", [(-.72, .97, 2.12, .045), (-.45, 1.02, 2.12, .055), (-.18, .975, 2.12, .065), (0, .99, 2.12, .072), (.18, .975, 2.12, .065), (.45, 1.02, 2.12, .055), (.72, .97, 2.12, .045)], WDL)]
    for i, x in enumerate((-.66, -.24, .24, .66)):
        yoke += [cyl(f"peg{i}", [x, .86, 2.12], .024, .32, WD, round=.3), ball(f"pegtop{i}", [x, 1.04, 2.12], [.07, .06, .07], WD)]
    rope = [tor(f"lash{i}", (0, .945, 2.12+i*.055), .078, .022, "#c3a264", m=14) for i in (-1, 0, 1)]
    iron += [box("strap", [.66, BY, -.05], [.03, .13, .07], "#4b4f54", mirror="x", repeat=lin(1, 1, 3, 0, 0, .8))]
    iron += [box("strapb", [.69, BY, -.05], [.03, .06, .06], "#4b4f54", mirror="x", repeat=lin(1, 1, 5, 0, 0, .45))]
    about = "Mass: a long planked wooden bed on a heavy axle, two large spoked wheels with iron tyres, post-and-rail sides and tailboard. Added: two shafts meeting in a pole, a shaped yoke with pegs and rope lashing, a prop that holds it level."
    wheels = {f"wheel_{n}": {"layers": [f"Wood_wheel_{n}", f"Iron_wheel_{n}"], "joint": "spin", "pivot": [x, R, 0], "axis": [1, 0, 0]} for n, x in (("left", -.8), ("right", .8))}
    ly = {"Wood": M("teak"), "Iron": M("iron"), "Rope": M("rope")}
    for n in ("left", "right"): ly[f"Wood_wheel_{n}"] = M("teak", "painted"); ly[f"Iron_wheel_{n}"] = M("iron")
    return about, tags("cart", ["bullock cart", "ox cart", "wagon", "farm cart", "bail gadi"], "ground", ly, parts=wheels, setting=["village", "farm", "road", "market"]), \
        [L("Wood", bed+yoke, .65), L("Iron", iron, .5, 1), L("Rope", rope, .9), L("Wood_wheel_left", [wl], .6), L("Iron_wheel_left", [il], .45, 1), L("Wood_wheel_right", [wr], .6), L("Iron_wheel_right", [ir], .45, 1)]

def bikewheel(n, at, R):
    x, y, z = at
    tyre = [tor("t", (0, 0, 0), R-.038, .038, "#26262a", rot=(0, 90, 0), m=21)]
    steel = [tor("rim", (0, 0, 0), R-.088, .022, "#aeb3b8", rot=(0, 90, 0), m=21), cyl("hub", [0, 0, 0], .06, .15, "#8c9196", axis="x", round=.3), cyl("pin", [0, 0, 0], .028, .21, "#6c7076", axis="x", round=.3)]
    for i in range(10):
        a = 36*i
        steel.append(rod(f"sp{i}", ((.045 if i % 2 else -.045), .03*cs(a), .03*sn(a)), (0, (R-.09)*cs(a), (R-.09)*sn(a)), .016, "#c3c8cc", .2))
    return grp(n, tyre, at=list(at)), grp(n+"_s", steel, at=list(at))

@design("vehicles/rickshaw_cycle")
def rickshaw():
    GR, GRD, RD, CR = "#2f7563", "#1f5246", "#b23a2c", "#e0b84a"
    R = .36; zf, zr, xr = 1.02, -.62, .56
    tf, sf = bikewheel("wf", (0, R, zf), R); tl, sl = bikewheel("wl", (-xr, R, zr), R); tr, sr = bikewheel("wr", (xr, R, zr), R)
    T = .033
    def tube(n, a, b, r=T, c=GR): return [rod(n, a, b, r, c, .5), ball(n+"_j", P(*b), 2*r*1.05, c)]
    fr = []
    fr += tube("fork_l", (-.085, R, zf), (-.06, .76, .93), .026) + tube("fork_r", (.085, R, zf), (.06, .76, .93), .026)
    fr += [box("crown", [0, .76, .93], [.17, .06, .07], GR, round=.3)]
    fr += tube("head", (0, .74, .935), (0, 1.02, .85), .042) + tube("stem", (0, 1.0, .856), (0, 1.14, .815), .028)
    BBz, BBy = .40, .32; seat = (0, .86, .20)
    fr += tube("down", (0, .83, .91), (0, BBy, BBz)) + tube("top", (0, .93, .88), (0, .76, .215)) + tube("seat_tube", (0, BBy, BBz), seat)
    fr += tube("chainstay", (0, BBy, BBz), (0, .39, -.30), .032) + tube("seatstay", (0, .76, .215), (0, .60, -.30), .028)
    fr += [rod("axle", (-xr, R, zr), (xr, R, zr), .028, "#6c7076", .2)]
    fr += [box("sub", [0, .50, -.56], [.86, .07, .66], GR, round=.15), rod("spring_l", (-.36, R, zr), (-.36, .50, zr), .035, GRD, .2), rod("spring_r", (.36, R, zr), (.36, .50, zr), .035, GRD, .2),
           rod("drop", (0, .39, -.30), (0, R, zr), .032, GR), rod("riser", (0, .39, -.30), (0, .50, -.30), .04, GR)]
    body = [box("foot", [0, .515, -.14], [.86, .04, .36], GRD, round=.2), box("foot_lip", [0, .54, .035], [.90, .05, .04], CR, round=.3),
            box("box", [0, .66, -.62], [.88, .26, .46], GR, round=.08), box("panel", [.445, .66, -.62], [.02, .16, .34], CR, mirror="x", round=.1), box("panel_b", [0, .66, -.853], [.66, .16, .02], CR, round=.1),
            box("back", [0, 1.06, -.83], [.90, .56, .055], GR, round=.15, rotate=[-7, 0, 0]), box("back_panel", [0, 1.08, -.868], [.62, .34, .02], CR, round=.15, rotate=[-7, 0, 0]),
            ball("motif", [0, 1.085, -.882], [.22, .22, .03], RD)]
    for s in (-1, 1):
        body += [path(f"arm{s}", [(s*.45, .78, -.40, .028), (s*.46, .97, -.43, .028), (s*.46, .99, -.62, .028), (s*.45, .98, -.80, .028)], CR),
                 box(f"side{s}", [s*.43, .86, -.63], [.035, .18, .40], GR, round=.2)]
        # mudguards
        body.append(grp(f"guard{s}", [cyl("o", [0, 0, 0], R+.075, .14, RD, axis="x"), cyl("i", [0, 0, 0], R+.035, .4, RD, axis="x", mode="sub"), box("clip", [0, R+.0, -.05], [.3, .46, .75], RD, mode="intersect")], at=[s*xr, R, zr]))
    body.append(grp("guard_f", [cyl("o", [0, 0, 0], R+.065, .12, RD, axis="x"), cyl("i", [0, 0, 0], R+.028, .4, RD, axis="x", mode="sub"), box("clip", [0, R, -.08], [.3, .42, .62], RD, mode="intersect")], at=[0, R, zf]))
    cush = [box("cushion", [0, .845, -.60], [.82, .12, .42], RD, round=.55), box("backrest", [0, 1.09, -.775], [.74, .42, .09], RD, round=.55, rotate=[-7, 0, 0]),
            box("tuft", [0, .905, -.60], [.02, .03, .4], "#7c2219", mode="seam", blend=.016, repeat=lin(3, 1, 1, .2, 0, 0))]
    cush[-1]["at"] = [0, .90, -.60]
    saddle = [ball("saddle", [0, .895, .17], [.17, .085, .26], "#4a2516"), ball("nose", [0, .89, .29], [.07, .06, .14], "#4a2516", blend=.03)]
    bar = [rod("bar", (-.24, 1.15, .81), (.24, 1.15, .81), .025, "#aeb3b8"), path("end_l", [(-.22, 1.15, .81, .025), (-.31, 1.155, .76, .025), (-.33, 1.14, .66, .025)], "#aeb3b8"),
           path("end_r", [(.22, 1.15, .81, .025), (.31, 1.155, .76, .025), (.33, 1.14, .66, .025)], "#aeb3b8"), ball("bell", [.14, 1.19, .81], [.08, .07, .08], "#c3c8cc")]
    grips = [rod("grip", (.328, 1.142, .68), (.332, 1.138, .58), .037, "#26262a", .5, mirror="x")]
    crank = [grp("ring", [cyl("o", [0, 0, 0], .13, .026, "#8c9196", axis="x", round=.1), cyl("h", [0, .07, 0], .032, .1, "#8c9196", axis="x", mode="sub", repeat=None) if False else cyl("h", [0, .07, 0], .032, .1, "#8c9196", axis="x", mode="sub"),
                          cyl("h2", [0, -.035, .06], .032, .1, "#8c9196", axis="x", mode="sub"), cyl("h3", [0, -.035, -.06], .032, .1, "#8c9196", axis="x", mode="sub")], at=[.055, BBy, BBz]),
             rod("spindle", (-.11, BBy, BBz), (.11, BBy, BBz), .03, "#6c7076"),
             rod("crank_r", (.10, BBy, BBz), (.10, BBy-.14, BBz+.09), .025, "#aeb3b8"), rod("crank_l", (-.10, BBy, BBz), (-.10, BBy+.14, BBz-.09), .025, "#aeb3b8"),
             box("pedal_r", [.17, BBy-.14, BBz+.09], [.13, .04, .09], "#26262a", round=.3), box("pedal_l", [-.17, BBy+.14, BBz-.09], [.13, .04, .09], "#26262a", round=.3)]
    chain = [rod("chain_t", (.055, BBy+.12, BBz), (.055, .435, -.30), .014, "#55585d"), rod("chain_b", (.055, BBy-.12, BBz), (.055, .345, -.30), .014, "#55585d"),
             cyl("sprocket", [.04, .39, -.30], .065, .05, "#55585d", axis="x", round=.1)]
    py, pz = 1.02, -.80
    def arc(a, r): return (py+r*sn(a), pz+r*cs(a))
    hood_w, hood_c = [], []
    rr = .60
    angs = (52, 78, 104, 130)
    for i, a in enumerate(angs):
        y, z = arc(a, rr)
        hood_w += [path(f"bow{i}", [(-.47, py, pz, .02), (-.47, r4(py+rr*.75*sn(a)), r4(pz+rr*.75*cs(a)), .02), (-.40, y, z, .02), (0, r4(y+.025*sn(a)), r4(z+.025*cs(a)), .02), (.40, y, z, .02), (.47, r4(py+rr*.75*sn(a)), r4(pz+rr*.75*cs(a)), .02), (.47, py, pz, .02)], "#8c9196")]
    cloth = [grp("shell", [cyl("o", [0, py, pz], rr+.018, .90, "#27477c", axis="x", round=.08), cyl("i", [0, py, pz], rr-.02, 1.2, "#1a325c", axis="x", mode="sub"),
                           box("half", [0, py+1, pz], [2, 2, 2], "#27477c", mode="intersect", rotate=[0, 0, 0])])]
    # keep the sector 48..134 degrees
    for n, a, sg in (("front", 48, 1), ("rear", 136, -1)):
        cloth[0]["children"].append(grp("cut_"+n, [box("half", [0, -sg*1.0, 0], [2, 2, 3], "#1a325c")], at=[0, py, pz], rotate=[-a, 0, 0], mode="sub"))
    for i, a in enumerate((78, 104)):
        y, z = arc(a, rr+.016)
        cloth.append(rod(f"seam{i}", (-.45, y, z), (.45, y, z), .016, "#e0b84a", .5))
    y, z = arc(50, rr)
    cloth.append(box("valance", [0, r4(y-.03), r4(z+.0)], [.90, .10, .03], "#e0b84a", round=.2))
    hood_w.append(cyl("pivot", [0, py, pz], .04, 1.0, "#6c7076", axis="x", round=.3))
    ly = {"Steel_frame": M("steel", "painted"), "Cloth_seat": M("leather"), "Leather_saddle": M("leather"), "Steel_bar": M("steel", "polished"), "Rubber_grip": M("rubber"), "Steel_crank": M("steel"), "Iron_chain": M("iron"),
          "Steel_hood": M("steel"), "Canvas_hood": M("canvas", "painted")}
    ws = [("front", (0, R, zf), tf, sf), ("left", (-xr, R, zr), tl, sl), ("right", (xr, R, zr), tr, sr)]
    parts = {"hood": {"layers": ["Steel_hood", "Canvas_hood"], "joint": "hinge", "pivot": [0, py, pz], "axis": [1, 0, 0]},
             "crank": {"layers": ["Steel_crank"], "joint": "spin", "pivot": [0, BBy, BBz], "axis": [1, 0, 0]}}
    layers = [L("Steel_frame", fr+body, .35, .3), L("Cloth_seat", cush, .6), L("Leather_saddle", saddle, .5), L("Steel_bar", bar, .3, 1), L("Rubber_grip", grips, .8), L("Steel_crank", crank, .35, 1), L("Iron_chain", chain, .5, 1),
              L("Steel_hood", hood_w, .35, 1), L("Canvas_hood", cloth, .85)]
    for n, p, t, s in ws:
        parts["wheel_"+n] = {"layers": [f"Rubber_wheel_{n}", f"Steel_wheel_{n}"], "joint": "spin", "pivot": P(*p), "axis": [1, 0, 0]}
        ly[f"Rubber_wheel_{n}"] = M("rubber"); ly[f"Steel_wheel_{n}"] = M("steel")
        layers += [L(f"Rubber_wheel_{n}", [t], .85), L(f"Steel_wheel_{n}", [s], .3, 1)]
    about = "Mass: a pedal tricycle: diamond frame with fork and handlebar in front, a painted two-seat passenger body over the rear axle, three spoked wheels. Added: cushions, mudguards, pedals and chain, a folding hood of blue canvas on four hoops."
    return about, tags("rickshaw", ["cycle rickshaw", "pedicab", "tricycle", "trishaw", "bicycle taxi"], "ground", ly, parts=parts, setting=["street", "market", "town"]), layers

@design("vehicles/boat_ganges")
def boat():
    W1, W2, W3 = "#8a4a28", "#6a3620", "#a8683a"
    a, b = 3.5, .82
    HA, HC, HD, CY = 4.1, 2.0, 1.05, 1.3; HB = CY/math.sqrt(1-(HD/HC)**2)
    a = 3.5; rise = .50; gy = .66; Rs = (a*a+rise*rise)/(2*rise)
    def lens(n, g, c, **k): return grp(n, [ball(n+"_side", [0, CY, -HD], [2*(HA+g*1.6), 2*(HB+g), 2*(HC+g)], c)], mirror="z", **k)
    def hull(n, g, c, lift=0.0):
        return grp(n, [lens(n+"_l", g, c), cyl(n+"_sheer", [0, gy+Rs+(0 if lift == 0 else .4), 0], Rs, 4, c, axis="z", mode="sub")])
    inner = hull("in", -.075, W2, .10); inner["mode"] = "sub"
    shell = [hull("out", 0, W1), inner]
    for i, d in enumerate((.17, .34)):
        shell.append(cyl(f"strake{i}", [0, gy+Rs, 0], Rs+d, 4, W2, axis="z", mode="seam", blend=.022))
    def band(n, g, y0, y1, c, gi):
        return grp(n, [lens(n+"_o", g, c), lens(n+"_i", gi, c, mode="sub"), cyl("low", [0, gy+Rs-y0, 0], Rs, 4, c, axis="z", mode="intersect"), cyl("high", [0, gy+Rs-y1, 0], Rs, 4, c, axis="z", mode="sub")])
    trim = [band("gunwale", .035, .035, -.055, W3, -.11)]
    red = [band("paint", .006, -.04, -.14, "#b23a2c", -.02)]
    ends = []
    for s in (1, -1):
        ends.append(grp(f"post{s}", [path("stem", [(s*3.14, .86, 0, .085), (s*3.40, 1.12, 0, .065), (s*3.50, 1.40, 0, .045)], W2), ball("knob", [s*3.50, 1.45, 0], [.14, .16, .14], W3)]))
        deck = grp(f"deck{s}", [lens("d", -.04, W3), box("y", [s*3.0, .87, 0], [1.2, .07, 3], W3, mode="intersect")])
        ends.append(deck)
    ribs = [grp("ribs", [lens("f", -.05, W2), lens("h", -.15, W2, mode="sub"), box("rib", [0, .4, 0], [.09, .7, 2], W2, mode="intersect", repeat=lin(9, 1, 1, .6, 0, 0))])]
    seats = []
    for i, x in enumerate((-2.2, -1.45, 1.45, 2.2)):
        seats.append(grp(f"thwart{i}", [lens("fit", -.04, W3), box("t", [x, .56, 0], [.24, .06, 3], W3, mode="intersect")]))
    seats.append(grp("floor", [lens("fit", -.06, W3), box("f", [0, .21, 0], [3.8, .055, 2], W3, mode="intersect"), box("floorline", [0, .24, 0], [4, .05, .022], W2, mode="sub", repeat=lin(1, 1, 3, 0, 0, .22))]))
    posts, cloth, hoops = [], [], []
    for x in (-1.1, 0, 1.1):
        for s in (1, -1):
            posts.append(rod(f"post{x}_{s}", (x, .42, s*.67), (x, 1.62, s*.67), .04, W2, .2))
        hoops.append(path(f"hoop{x}", [(x, 1.58, -.72, .035), (x, 1.90, -.50, .035), (x, 2.02, 0, .035), (x, 1.90, .50, .035), (x, 1.58, .72, .035)], W2))
    posts += [rod("eave", (-1.18, 1.60, .71), (1.18, 1.60, .71), .04, W2), rod("eave2", (-1.18, 1.60, -.71), (1.18, 1.60, -.71), .04, W2)]
    Rc = (.77**2+.46**2)/(2*.46)
    def vault(n, x0, x1, c, d=0.0):
        return grp(n, [cyl("o", [(x0+x1)/2, 2.08+d-Rc, 0], Rc, x1-x0, c, axis="x"), cyl("i", [(x0+x1)/2, 2.08+d-Rc, 0], Rc-.05, x1-x0+.2, c, axis="x", mode="sub"), box("cut", [(x0+x1)/2, 2.0, 0], [3, .8, 1.7], c, mode="intersect")])
    cloth = [vault("roof", -1.28, 1.28, "#e2cf9e")]
    stripes = [vault(f"stripe{i}", x-.09, x+.09, "#c8702c", .012) for i, x in enumerate((-.94, -.47, 0, .47, .94))]
    for s in (1, -1):
        cloth.append(box(f"valance{s}", [0, 1.57, s*.77], [2.56, .11, .035], "#e2cf9e", round=.1))
        cloth.append(box(f"scallop{s}", [0, 1.515, s*.77], [.11, .11, .035], "#c8702c", rotate=[0, 0, 45], repeat=None) if False else grp(f"teeth{s}", [box("t", [0, 0, 0], [.12, .12, .032], "#c8702c", rotate=[0, 0, 45])], at=[0, 1.52, s*.77], repeat=lin(10, 1, 1, .256, 0, 0)))
    oars, locks = [], []
    for s, x in ((1, 1.45), (-1, -1.45)):
        p0 = (x-.30*s, .84, s*.10); p1 = (x+.40*s, .50, s*1.75)
        mid = tuple(p+(q-p)*.35 for p, q in zip(p0, p1))
        oars.append(rod(f"loom{s}", p0, p1, .042, "#b98d5a", .4))
        d = [q-p for p, q in zip(p0, p1)]; ln = math.sqrt(sum(v*v for v in d))
        q = tuple(p+v/ln*.55 for p, v in zip(p1, d))
        oars.append(path(f"blade{s}", [(*p1, .04), (*tuple((u+v)/2 for u, v in zip(p1, q)), .085), (*q, .07)], "#b98d5a"))
        locks.append(rod(f"lock{s}", (mid[0]-.09, .45, mid[2]), (mid[0]-.09, mid[1]+.10, mid[2]), .04, W2, .3))
        locks.append(box(f"lockb{s}", [r4(mid[0]-.02), r4(mid[1]-.075), r4(mid[2])], [.20, .08, .12], W2, round=.3))
    about = "Mass: a long double-ended wooden river boat, round-bilged with rising sheer and stem posts, hollow. Cut: the open inside, strake seams. Added: gunwale and red sheer paint, end decks, ribs, thwarts, floor, a striped vaulted canopy on six posts, two oars resting in their crutches."
    return about, tags("boat", ["river boat", "rowing boat", "ganges boat", "canoe", "ferry"], "water", {"Wood": M("teak"), "Wood_trim": M("teak", "carved"), "Wood_paint": M("lumber", "painted"), "Cloth": M("canvas"), "Cloth_stripe": M("canvas", "painted"), "Wood_oar": M("lumber")},
                       parts={"oars": {"layers": ["Wood_oar"], "joint": "loose"}}, setting=["harbour", "town", "temple"]), \
        [L("Wood", shell+ribs+seats+posts+hoops+locks, .7), L("Wood_trim", trim+ends, .55), L("Wood_paint", red, .55), L("Cloth", cloth[:1]+cloth[1:], .9), L("Cloth_stripe", stripes, .85), L("Wood_oar", oars, .6)]

# ---------------------------------------------------------------- games, decor, hardware
def elephant(n, c, at, turn_):
    k = [cyl("base", [0, .008, 0], .034, .016, c, round=.2),
         ball("body", [0, .053, -.008], [.052, .05, .066], c),
         cyl("leg", [.016, .028, .012], .0115, .034, c, mirror="x"), cyl("leg2", [.016, .028, -.027], .012, .034, c, mirror="x"),
         ball("head", [0, .068, .028], [.038, .042, .038], c, blend=.006),
         path("trunk", [(0, .066, .042, .011), (0, .048, .055, .0085), (0, .028, .052, .0075), (0, .022, .062, .0065)], c),
         cyl("ear", [.022, .066, .022], .0175, .008, c, axis="z", mirror="x", round=.3),
         path("tusk", [(.010, .056, .04, .0055), (.016, .042, .058, .005), (.015, .05, .07, .0035)], c, mirror="x"),
         box("cloth", [0, .074, -.012], [.055, .012, .042], c, round=.3),
         box("howdah", [0, .086, -.012], [.036, .022, .032], c, round=.15),
         ball("dome", [0, .097, -.012], [.036, .022, .032], c), ball("tip", [0, .11, -.012], [.011, .016, .011], c)]
    return grp(n, k, at=list(at), rotate=[0, turn_, 0])
def camel(n, c, at, turn_):
    k = [cyl("base", [0, .008, 0], .032, .016, c, round=.2),
         ball("body", [0, .06, -.01], [.036, .038, .062], c), ball("hump", [0, .08, -.012], [.028, .034, .036], c, blend=.008),
         rod("leg", (.011, .012, .016), (.010, .056, .012), .007, c, .3, mirror="x"), rod("leg2", (.011, .012, -.032), (.010, .056, -.028), .0075, c, .3, mirror="x"),
         path("neck", [(0, .058, .016, .011), (0, .056, .040, .0095), (0, .085, .047, .0085), (0, .108, .040, .008)], c),
         path("face", [(0, .11, .038, .012), (0, .105, .062, .0075)], c), rod("ear", (.006, .112, .036), (.011, .128, .030), .0045, c, mirror="x"),
         box("saddle", [0, .072, .006], [.046, .012, .018], c, round=.3), path("tail", [(0, .065, -.04, .006), (0, .035, -.048, .006)], c)]
    return grp(n, k, at=list(at), rotate=[0, turn_, 0])
def pawn(n, c, at, big=False):
    s = 1.0
    prof = [(.022, 0), (.024, .008), (.014, .016), (.0095, .032), (.016, .042), (.007, .046), (.0135, .058), (0, .072)]
    if big: prof = [(.030, 0), (.033, .012), (.019, .024), (.015, .06), (.028, .075), (.020, .082), (.022, .098), (.012, .112), (.006, .116), (.010, .126), (0, .138)]
    return grp(n, [lathe("p", [0, 0, 0], [P(*p) for p in prof], c)], at=list(at))

@design("games/chess_elephants")
def chess():
    sq = .05; TOP = .062; W = 8*sq
    wood = [box("slab", [0, .034, 0], [W+.07, .044, W+.07], "#6a3620", round=.05), box("lip", [0, .056, 0], [W+.08, .014, W+.08], "#8a4a28", round=.2),
            box("well", [0, .07, 0], [W+.004, .03, W+.004], "#6a3620", mode="sub"), box("groove", [0, .032, 0], [W+.012, .009, W+.2], "#3f1d10", mode="sub"),
            ]
    wood.pop()
    wood += [box("line", [0, .034, (W+.07)/2], [W+.02, .012, .012], "#3f1d10", mode="sub", mirror="z"), box("line2", [(W+.07)/2, .034, 0], [.012, .012, W+.02], "#3f1d10", mode="sub", mirror="x")]
    wood += [ball(f"foot{i}", [x*.215, .012, z*.215], [.05, .026, .05], "#4a2516") for i, (x, z) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1)))]
    light = [box("field", [0, TOP-.008, 0], [W+.012, .012, W+.012], "#dcc9a0")]
    dark = []
    for j in range(8):
        dark.append(box(f"row{j}", [r4(-W/2+sq*(.5+(j % 2))+3*sq), TOP-.002, r4(-W/2+sq*(j+.5))], [sq, .006, sq], "#7a3f24", repeat=lin(4, 1, 1, 2*sq, 0, 0)))
    brass = [cyl("dot", [x*.228, .062, z*.228], .011, .008, "#c29f52", round=.3) for x, z in ((1, 1), (1, -1), (-1, 1), (-1, -1))]
    def pos(f, r): return (r4(-W/2+sq*(f+.5)), TOP, r4(-W/2+sq*(r+.5)))
    IV, EB = "#eadfc2", "#452518"
    iv = [elephant("el", IV, pos(1, 6), 165), camel("ca", IV, pos(5, 6), 195), pawn("k", IV, pos(3, 7), True), pawn("p1", IV, pos(2, 4)), pawn("p2", IV, pos(6, 5))]
    eb = [elephant("el", EB, pos(5, 1), -20), camel("ca", EB, pos(2, 1), 25), pawn("k", EB, pos(4, 0), True), pawn("p1", EB, pos(4, 3)), pawn("p2", EB, pos(0, 2))]
    about = "Mass: a thick footed wooden chessboard with a raised frame and a chequered field. Added: ten carved pieces set out on it: on each side an elephant with howdah, a camel, a king and two pawns. Cut: a line round the frame."
    return about, tags("chess_set", ["chess", "chess board", "board game", "shatranj", "chaturanga"], "surface", {"Wood": M("teak", "carved", "polished"), "Ivory_field": M("bone"), "Wood_field": M("teak", "polished"), "Brass": M("brass"), "Ivory": M("bone", "carved"), "Ebony": M("ebony", "carved")},
                       parts={"light_pieces": {"layers": ["Ivory"], "joint": "loose"}, "dark_pieces": {"layers": ["Ebony"], "joint": "loose"}}, setting=["home", "palace"]), \
        [L("Wood", wood, .45), L("Ivory_field", light, .4), L("Wood_field", dark, .35), L("Brass", brass, .35, 1), L("Ivory", iv, .35), L("Ebony", eb, .3)]

@design("decor/hookah")
def hookah():
    f = nspline([(.035, .085), (.075, .135), (.125, .152), (.18, .132), (.23, .075), (.27, .045), (.30, .052)])
    base = [turn("foot", [(.10, 0), (.115, .012), (.095, .028), (.08, .045)], BR), turn("belly", [(f(y), y) for y in [.035+.265*i/15 for i in range(16)]], BR),
            tor("girdle", (0, .128, 0), .152, .009, BR_L, rot=(90, 0, 0)), tor("shoulder", (0, .21, 0), .10, .008, BR_L, rot=(90, 0, 0)), tor("collar", (0, .30, 0), .05, .012, BR_L, rot=(90, 0, 0)),
            ball("boss", [0, .128, 0], [.036, .036, .02], BR_D, repeat=rad(14, .151)),
            turn("stem", [(.03, .29), (.022, .33), (.040, .36), (.026, .39), (.019, .43), (.019, .50), (.034, .525), (.019, .55), (.016, .60), (.03, .625), (.017, .65)], BR_L),
            turn("tray", [(.02, .64), (.075, .662), (.092, .678), (.09, .686), (.06, .690)], BR),
            rod("port", (.02, .375, 0), (.085, .40, 0), .016, BR), ball("port_end", [.085, .40, 0], [.046, .046, .046], BR_L)]
    clay = [turn("chilam", [(.018, .672), (.028, .70), (.024, .715), (.052, .745), (.062, .775), (.056, .79)], "#a65431"), turn("bowl", [(.02, .74), (.045, .775), (.048, .82)], "#7f3a22", mode="sub")]
    crown = [turn("lid", [(.058, .782), (.064, .792), (.05, .815), (.024, .832), (.01, .836), (.018, .852), (0, .872)], BR_L),
             ball("vent", [0, .808, 0], [.018, .024, .018], "#4a3618", mode="sub", repeat=rad(8, .05))]
    pts = [(.085, .40, 0), (.17, .41, 0), (.235, .33, .01), (.24, .16, .02), (.21, .045, .09), (.09, .022, .20), (-.08, .022, .19), (-.20, .024, .06), (-.18, .03, -.12), (-.03, .038, -.205),
           (.14, .045, -.16), (.225, .055, -.02), (.19, .065, .13), (.05, .075, .205), (-.075, .12, .20), (-.12, .20, .17), (-.135, .26, .15)]
    hose = [path("hose", [(*p, .018) for p in pts], "#8e2f26")]
    mouth = [path("neck", [(-.135, .26, .15, .02), (-.148, .30, .14, .02)], BR_L), rod("tip", (-.148, .30, .14), (-.175, .40, .118), .0125, "#dccfae", .4), ball("knob", [-.158, .334, .131], [.046, .04, .046], BR_L),
             rod("rest", (-.148, .30, .14), (-.09, .27, .09), .010, BR)]
    for i in (1, 3, 6, 9, 12, 15):
        mouth.append(ball(f"cuff{i}", P(*pts[i]), [.047, .047, .047], BR))
    about = "Mass: a round-bellied brass water vessel on a foot, a tall turned stem with knops, a tray and a clay tobacco bowl under a pierced brass crown. Added: a long cloth-bound hose coiled twice round the base, ending in a bone mouthpiece."
    return about, tags("hookah", ["water pipe", "shisha", "narghile", "hubble bubble", "smoking pipe"], "surface", {"Brass": M("brass", "polished", hollow=True), "Terracotta": M("terracotta"), "Brass_lid": M("brass", hollow=True), "Cloth": M("velvet"), "Brass_hose": M("brass")},
                       parts={"crown": {"layers": ["Brass_lid"], "joint": "loose"}}, sockets={"smoke": sock("smoke", [0, .86, 0], .06)}, setting=["home", "palace", "tavern"]), \
        [L("Brass", base, .3, 1), L("Terracotta", clay, .85), L("Brass_lid", crown, .3, 1), L("Cloth", hose, .85), L("Brass_hose", mouth, .3, 1)]

@design("hardware/bolt_brass")
def bolt():
    cy = .15
    plates, staples = [], []
    for i, x in enumerate((-.135, -.03, .155)):
        plates += [box(f"plate{i}", [x, cy, -.026], [.048, .155, .016], BR, round=.12),
                   ball(f"rivet_t{i}", [x, cy+.054, -.017], [.027, .027, .018], BR_L), ball(f"rivet_b{i}", [x, cy-.054, -.017], [.027, .027, .018], BR_L),
                   grp(f"staple{i}", [cyl("o", [0, 0, 0], .033, .046, BR_L, axis="x", round=.15), box("leg", [0, 0, -.015], [.046, .066, .03], BR_L, round=.1), cyl("bore", [0, 0, 0], .0185, .2, BR_D, axis="x", mode="sub")], at=[x, cy, .0])]
    rodp = [cyl("rod", [.012, cy, 0], .02, .39, BR, axis="x", round=.15), cyl("end_l", [-.19, cy, 0], .0235, .018, BR_L, axis="x", round=.3), cyl("end_r", [.21, cy, 0], .0235, .018, BR_L, axis="x", round=.3),
            cyl("boss", [.03, cy, 0], .027, .052, BR_L, axis="x", round=.15)]
    tx = .03
    tongue = [box("neck", [tx, cy-.035, .022], [.05, .06, .022], BR_L, round=.2), ball("eye_t", [tx, cy-.066, .022], [.056, .05, .022], BR_L),
              ball("belly", [tx, cy-.10, .022], [.074, .08, .022], BR_L, blend=.008), box("point", [tx, cy-.128, .022], [.04, .04, .019], BR_L, rotate=[0, 0, 45]),
              ball("slot", [tx, cy-.092, .022], [.022, .066, .08], BR_D, mode="sub"), box("web", [tx, cy-.012, .016], [.04, .036, .02], BR_L, round=.3)]
    about = "Mass: a round brass bolt rod running through three staples on riveted back plates, fixed to a wall or door. Added: end buttons and a pierced hanging tongue handle that slides with the bolt."
    return about, tags("bolt", ["latch", "door bolt", "sliding bolt", "lock", "barrel bolt"], "wall", {"Brass": M("brass", hollow=True), "Brass_bolt": M("brass", "polished")},
                       parts={"bolt": {"layers": ["Brass_bolt"], "joint": "slide", "pivot": [0, cy, 0], "axis": [1, 0, 0]}}, setting=["home", "temple", "palace"]), [L("Brass", plates, .4, 1), L("Brass_bolt", rodp+tongue, .3, 1)]

@design("hardware/bell_bracket")
def bell():
    zb = -.17
    br = [box("plate", [0, .36, zb], [.07, .25, .022], BR_D, round=.15), box("rib", [0, .36, zb+.012], [.028, .22, .012], BR, round=.3),
          ball("rivet", [0, .42, zb+.014], [.028, .028, .018], BR_L), ball("rivet2", [0, .29, zb+.014], [.028, .028, .018], BR_L)]
    for i, (y, s) in enumerate(((.49, 1), (.23, -1))):
        br += [ball(f"fin{i}", [0, y+s*.012, zb], [.085, .045, .024], BR_D), ball(f"fint{i}", [0, y+s*.045, zb], [.035, .05, .022], BR_D), ball(f"fins{i}", [.034, y, zb], [.034, .034, .022], BR, mirror="x")]
    ay = .455
    br += [rod("arm", (0, ay, zb), (0, ay, .145), .015, BR, .2), ball("arm_end", [0, ay, .158], [.044, .044, .044], BR_L), turn("crest", [(.02, ay+.008), (.012, ay+.026), (.018, ay+.038), (0, ay+.062)], BR_L),
           ]
    br[-1]["at"] = [0, 0, .10]
    br += [path("scroll", [(0, .255, zb+.01, .011), (0, .30, zb+.04, .011), (0, .32, zb+.10, .011), (0, .37, zb+.155, .011), (0, .42, zb+.18, .011), (0, .448, zb+.19, .011)], BR),
           tor("curl", (0, .392, zb+.075), .040, .0095, BR, rot=(0, 90, 0)), tor("curl2", (0, .295, zb+.038), .024, .0085, BR, rot=(0, 90, 0)),
           tor("curl3", (0, .43, zb+.135), .019, .0085, BR, rot=(0, 90, 0))]
    cz = .10
    chain = [tor("hook", (0, ay-.022, cz), .02, .008, BR_D, rot=(0, 0, 0)), tor("link1", (0, ay-.055, cz), .019, .008, BR, rot=(0, 90, 0), sq=1.25), tor("link2", (0, ay-.092, cz), .019, .008, BR, sq=1.25),
             tor("loop", (0, .325, cz), .022, .011, BR_L)]
    f = nspline([(.10, .118), (.115, .102), (.14, .082), (.18, .071), (.23, .064), (.265, .052), (.29, .032), (.305, .018)])
    ys = [.10+.205*i/15 for i in range(16)]
    bellb = [turn("bell", [(f(y), y) for y in ys], BR), turn("hollow", [(f(.10)-.016, .08)]+[(max(.001, f(y)-.015), y) for y in (.11, .14, .18, .23, .26, .28)], BR_D, mode="sub"),
             tor("lip", (0, .105, 0), .112, .0095, BR_L, rot=(90, 0, 0)), tor("band1", (0, .132, 0), f(.132), .006, BR_D, rot=(90, 0, 0)), tor("band2", (0, .245, 0), f(.245), .007, BR_L, rot=(90, 0, 0)),
             cyl("crown", [0, .305, 0], .026, .014, BR_L, round=.3), rod("clapper_rod", (0, .29, 0), (0, .06, 0), .009, BR_D), ball("clapper", [0, .062, 0], [.052, .056, .052], BR), ball("drop", [0, .028, 0], [.022, .04, .022], BR_L)]
    bellg = grp("bellg", bellb, at=[0, 0, cz])
    about = "Mass: a brass door bell hanging by three chain links from a wall bracket. The bracket is a finialled back plate, a turned arm and a scrolled brace. The bell is a turned hollow skirt with mouldings and a hanging clapper."
    return about, tags("bell", ["door bell", "temple bell", "hanging bell", "ghanti", "wall bell"], "wall", {"Brass": M("brass"), "Brass_bell": M("brass", "polished", hollow=True)},
                       parts={"bell": {"layers": ["Brass_bell"], "joint": "hinge", "pivot": [0, ay-.022, cz], "axis": [1, 0, 0]}}, setting=["home", "temple"]), [L("Brass", br, .42, 1), L("Brass_bell", chain+[bellg], .28, 1)]
