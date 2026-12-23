"""Fantasy batch FA17: three beds, camp cot, washstand, folding screen, cheval mirror.  python tools/designs/fa_17.py [id ...]"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT/"tools"))
from fantasy_kit import *
from sdfkit import almond

LINEN, LINEN_D, HIDE, HIDE_L, CERAMIC, HOLE = "#d8cdb2", "#c2b497", "#765437", "#b4946a", "#e8e5da", "#24211e"


def spl(n, pts, c, blend=0, **k): return {"name": n, "points": [[round(v, 4) for v in p] for p in pts], "color": c, "blend": blend, "curvature": 1, **k}
def rod(n, a, b, r, c, round=1): return {"name": n, "brush": "cylinder", "from": a, "to": b, "radius": r, "color": c, "round": round, "blend": 0}
def torus(n, at, R, r, c, axis="y", **k):
    return grp(n, [cyl("o", [0, 0, 0], R+r, 2*r, c, axis=axis, round=1), cyl("i", [0, 0, 0], R-r, 6*r, c, axis=axis, mode="sub", blend=r*.6)], at=at, **k)


# ---------------------------------------------------------------- bedding
def mattress(w, L_, zc, y0, th, sag=.04):
    """Swollen rounded tick with a hollow where people lie and a piped seam."""
    top = y0+th
    return grp("Mattress", [box("body", [0, y0+th/2, zc], [w, th, L_], LINEN, round=.55),
                            box("swell", [0, y0+th/2, zc], [w+.02, th*.55, L_-.08], LINEN, round=.9, blend=.04),
                            ball("sag", [0, top+.16-sag, zc-.05], [w*.85, .32, L_*.6], LINEN, mode="sub", blend=.06),
                            box("piping", [0, y0+th*.5, zc], [w+.03, .012, L_+.01], LINEN_D, mode="seam", blend=.012)])


def pillow(n, at, w, h, d, turn=0, tilt=0):
    """Puffed middle over a thin flange, sides drawn in so the corners stand out as points."""
    k = [box("flange", [0, -h*.08, 0], [w, h*.16, d], LINEN, round=.2),
         ball("puff", [0, 0, 0], [w*.95, h, d*.95], LINEN, blend=h*.3),
         cyl("side_z", [0, 0, d/2+w*1.2-.035], w*1.2, h*3, LINEN, mode="sub", blend=.015, mirror="z"),
         cyl("side_x", [w/2+d*1.2-.025, 0, 0], d*1.2, h*3, LINEN, mode="sub", blend=.015, mirror="x"),
         cyl("dent", [.03, h*.75, 0], .045, d*.6, LINEN, mode="sub", blend=.05, rotate=[90, 20, 0])]
    return grp(n, k, at=at, rotate=[tilt, turn, 0])


def blanket(w, z0, z1, top, hem, c, c_turn, seed=3):
    """Shell over a mattress of width w and top `top`, from z0 (head, turned down) to z1; sides hang to `hem` with broad folds."""
    r = random.Random(seed); zc, l = (z0+z1)/2, z1-z0; W = w+.13
    H = top+.028-hem; yc = hem+H/2
    def sag(dy): return ball("sag", [0, top+.16-.04+dy, -.05], [w*.85, .32, 1.25], c, mode="sub", blend=.06)
    inner = lambda: grp("inner", [box("in", [0, top+.004-.4, zc], [w+.035, .8, l+.3], c, round=.12), sag(-.026)], mode="sub")
    kids = [box("over", [0, yc, zc], [W, H, l], c, round=.28)]
    for s, tag in ((1, "r"), (-1, "l")):
        z = z0+.17
        for i in range(5):
            if z > z1-.08: break
            h = H*r.uniform(.7, .95); zz = min(z, z1-.1)
            kids.append(ball(f"rib_{tag}{i}", [s*(W/2-.012), hem+h*.52, zz], [r.uniform(.07, .1), h, r.uniform(.14, .22)], c, blend=.045,
                             rotate=[r.uniform(-9, 9), 0, 0]))
            z += l/5*r.uniform(.85, 1.15)
    kids += [sag(0), inner()]
    for s, tag in ((1, "r"), (-1, "l")):
        for i in range(4):
            zz = z0+l*(i+.95)/4.9+r.uniform(-.05, .05)
            kids.append(ball(f"valley_{tag}{i}", [s*(W/2+.058), hem+H*.18, zz], [.11, H*r.uniform(.9, 1.3), .12], c, mode="sub", blend=.035, rotate=[r.uniform(-14, 14), 0, 0]))
            kids.append(ball(f"hemcut_{tag}{i}", [s*W/2, hem-.015, zz+.02], [.3, r.uniform(.05, .08), .24], c, mode="sub", blend=.02))
    turn = grp("Turned_down", [grp("fold", [box("band", [0, yc+.04, z0+.11], [W+.035, H-.05, .2], c_turn, round=.3), sag(.014), inner(),
                                           box("roll_line", [0, top+.03, z0+.2], [W+.2, .03, .012], c_turn, mode="seam", blend=.008)])])
    return grp("Blanket", kids), turn


# ---------------------------------------------------------------- beds
def bed_plain():
    px, pz = .6, 1.0; wood = []
    for i, (z, h) in enumerate(((-pz, 1.2), (pz, .76))):
        wood += [box(f"post{i}", [px, h/2, z], [.13, h, .13], OAK, round=.12, mirror="x"),
                 box(f"cap{i}", [px, h-.035, z], [.15, .02, .15], OAK_D, mode="seam", blend=.01, mirror="x"),
                 box(f"chip{i}", [px+.06, h, z+.06], [.06, .06, .06], OAK_L, mode="sub", rotate=[45, 30, 45], mirror="x")]
    wood += [grp("Head", [box("planks", [0, .72, -pz], [1.1, .62, .045], OAK_L, round=.05),
                          box("joint", [0, .72, -pz], [.012, .7, .05], OAK_D, mode="seam", blend=.012, repeat=lin(nx=6, sx=.165)),
                          box("rail_low", [0, .5, -pz], [1.1, .13, .08], OAK, round=.1),
                          box("bar", [0, 1.01, -pz], [1.1, .1, .08], OAK, round=.1),
                          grp("top_rail", [                                           cyl("crown", [0, .42, -pz], .7, .08, OAK, axis="z"),
                                           box("crown_clip", [0, 1.1, -pz], [.7, .16, .2], OAK, mode="intersect")])]),
             box("foot_rail", [0, .55, pz], [1.1, .15, .08], OAK, round=.12),
             box("foot_rail_low", [0, .34, pz], [1.1, .16, .065], OAK_L, round=.1),
             box("side_rail", [.525, .33, 0], [.06, .18, 2*pz-.08], OAK, round=.08, mirror="x"),
             box("peg", [px+.064, .33, pz], [.025, .045, .045], OAK_D, round=.4, mirror="x"),
             box("slats", [0, .34, 0], [2*px, .04, 2*pz-.1], OAK_D)]
    bl, turn = blanket(1.08, -.36, .93, .6, .24, "#8d7a57", LINEN)
    return ("Plain bed: square oak posts, plank headboard with a crowned top rail, two-rail footboard, sagging mattress, pinched pillow, turned-down wool blanket.",
            [L("Wood", wood), L("Linen", [mattress(1.08, 1.9, 0, .36, .24), pillow("Pillow", [0, .65, -.68], .7, .2, .42, turn=4, tilt=4), turn], .9), L("Cloth", [bl], .95)])


def bed_curtained():
    px, pz = .76, 1.07; H = 2.18
    prof = [[.055, -1.09], [.055, -.6], [.072, -.55], [.045, -.5], [.062, -.3], [.04, -.02], [.05, .28], [.036, .55], [.056, .62], [.034, .68], [.042, .95], [.056, 1.09]]
    wood = []
    for i, z in enumerate((-pz, pz)):
        wood += [lathe(f"post{i}", [px, 1.09, z], prof, OAK, mirror="x"),
                 box(f"block{i}", [px, .38, z], [.15, .34, .15], OAK, round=.12, mirror="x"),
                 box(f"foot{i}", [px, .04, z], [.14, .08, .14], OAK_D, round=.3, mirror="x"),
                 lathe(f"finial{i}", [px, H+.1, z], [[.03, -.04], [.06, .0], [.025, .04], [.045, .08], [0, .14]], OAK_L, mirror="x"),
                 box(f"head_block{i}", [px, H, z], [.12, .14, .12], OAK, round=.1, mirror="x")]
    wood += [box("frame_x", [0, H, pz], [2*px, .1, .08], OAK, round=.12, mirror="z"),
             box("frame_z", [px, H, 0], [.08, .1, 2*pz], OAK, round=.12, mirror="x"),
             box("side_rail", [.645, .34, 0], [.08, .24, 2*pz], OAK, round=.08, mirror="x"),
             box("side_line", [.685, .34, 0], [.03, .1, 1.7], OAK_D, mode="seam", blend=.012, mirror="x"),
             box("slats", [0, .36, 0], [2*px, .05, 2*pz], OAK_D),
             grp("Head", [box("board", [0, .65, -pz], [1.44, .72, .06], OAK, round=.05),
                          grp("arch_g", [cyl("arch", [0, .68, -pz], .56, .06, OAK, axis="z"), box("arch_clip", [0, 1.14, -pz], [1.3, .36, .2], OAK, mode="intersect")]),
                          torus("medal", [0, .98, -pz+.035], .14, .025, OAK_L, axis="z"),
                          box("panel", [.36, .76, -pz+.04], [.46, .3, .03], OAK_D, mode="sub", round=.1, mirror="x")]),
             grp("Foot", [box("board", [0, .42, pz], [1.44, .4, .07], OAK, round=.1),
                          cyl("crest", [0, .48, pz], .27, .07, OAK, axis="z"),
                          box("panel", [.46, .42, pz+.04], [.38, .2, .03], OAK_D, mode="sub", round=.2, mirror="x"),
                          torus("ring", [0, .52, pz+.04], .14, .024, OAK_L, axis="z"),
                          almond("leaf", [0, .52, pz+.038], .045, .11, .03, OAK_L),
                          almond("petal", [.07, .5, pz+.035], .03, .075, .03, OAK_L, mirror="x", rotate=[0, 0, -40]),
                          almond("scroll", [.46, .42, pz+.025], .12, .045, .03, OAK_L, mirror="x")])]
    bl, turn = blanket(1.34, -.34, 1.0, .66, .27, VELVET, LINEN)
    linen = [mattress(1.34, 2.0, 0, .4, .26), pillow("Pillow_r", [.3, .71, -.73], .58, .2, .4, turn=-6, tilt=5), pillow("Pillow_l", [-.31, .71, -.74], .56, .19, .4, turn=8, tilt=5), turn]
    # curtains: four lobes from the rail, drawn in at the tie, spreading again to the floor
    r = random.Random(7); curt, metal = [], []
    cx = px+.035
    for n, z, s in (("hr", -pz, 1), ("fr", pz, -1), ("hl", -pz, 1), ("fl", pz, -1)):
        sx = -1 if n.endswith("l") else 1
        off, lobes = .07, []
        for i in range(5):
            w = r.uniform(.04, .062); ztop = z+s*off; off += w*1.75
            zt = z+s*(.05+i*.028); zb = z+s*(.04+i*.085+r.uniform(-.02, .02)); xi = sx*(cx+(i % 2)*.035)
            lobes.append(spl(f"lobe{i}", [[sx*px+sx*(i % 2)*.02, 2.02, ztop, w*.8], [xi, 1.6, (ztop*2+zt)/3, w], [sx*(cx+(i % 2)*.018), 1.02, zt, w*.55],
                                          [xi, .55, (zt+zb)/2, w*.95], [xi+sx*.012*(i % 2), .09, zb, w*1.15]], VELVET, blend=.025))
        curt.append(grp(f"Curtain_{n}", lobes))
        zt = z+s*.105
        metal.append(torus(f"tie_{n}", [sx*(cx+.005), 1.02, zt], .095, .022, BRASS))
    metal += [cyl("rod", [px, 2.04, 0], .016, 2*pz, IRON, axis="z", mirror="x")]
    for z, s, sx in ((-pz, 1, 1), (pz, -1, 1), (-pz, 1, -1), (pz, -1, -1)):
        metal.append(grp(f"rings_{s}_{sx}", [torus("ring", [0, 0, 0], .028, .011, BRASS, axis="z")], at=[sx*px, 2.035, z+s*.27], repeat=lin(nz=4, sz=.11)))
    # canopy and scalloped valance
    cloth = curt + [grp("Canopy", [box("top", [0, H+.085, 0], [1.54, .07, 2.16], VELVET, round=.6),
                                   ball("sag", [0, H+.2, 0], [1.2, .2, 1.7], VELVET, mode="sub", blend=.05),
                                   box("tuft", [0, H+.11, 0], [1.6, .012, .012], VELVET, mode="seam", blend=.02, repeat=lin(nz=3, sz=.55))]),
                    box("val_x", [0, H-.07, pz+.055], [2*px-.08, .14, .03], VELVET, round=.3, mirror="z"),
                    box("val_z", [px+.055, H-.07, 0], [.03, .14, 2*pz-.08], VELVET, round=.3, mirror="x"),
                    grp("scallop_x", [cyl("s", [0, 0, pz+.06], .115, .035, VELVET, axis="z", round=.4, mirror="z")], at=[0, H-.11, 0], repeat=lin(nx=6, sx=.226)),
                    grp("scallop_z", [cyl("s", [px+.06, 0, 0], .112, .035, VELVET, axis="x", round=.4, mirror="x")], at=[0, H-.11, 0], repeat=lin(nz=9, sz=.222))]
    gold = [box("trim_x", [0, H-.02, pz+.07], [2*px-.08, .025, .02], BRASS, round=.5, mirror="z"),
            box("trim_z", [px+.07, H-.02, 0], [.02, .025, 2*pz-.08], BRASS, round=.5, mirror="x")]
    return ("Curtained bed: four turned posts, beamed canopy with a scalloped velvet valance, four tied curtains on ringed rods, arched headboard, carved footboard, pillows and turned-down velvet cover.",
            [L("Wood", wood), L("Linen", linen, .9), L("Cloth", [bl]+cloth, .95), L("Metal", metal+gold, .45, .75)])


def bed_straw():
    r = random.Random(11); STRAWS = ("#d8bc6c", "#c4a557", "#a98a45")
    wood = [box("beam", [.5, .16, 0], [.11, .1, 2.02], OAK_D, round=.1, mirror="x"),
            box("block_end", [.5, .06, .86], [.15, .12, .2], OAK, round=.12, mirror="xz"),
            box("block_mid", [.5, .06, 0], [.14, .12, .18], OAK, round=.12, mirror="x"),
            grp("slats_a", [box("slat", [0, 0, 0], [1.22, .05, .15], OAK, round=.12)], at=[.008, .235, 0], repeat=lin(nz=5, sz=.414)),
            grp("slats_b", [box("slat", [0, 0, 0], [1.18, .05, .15], OAK_L, round=.12, rotate=[0, 1.2, 0])], at=[-.012, .237, 0], repeat=lin(nz=4, sz=.414))]

    def bundle(n, at, length, yaw, c, tilt=0, pair=0):
        """A flat bound sheaf along z: grooved pill with three stalks fanning out of each end. pair > 0: a second one that far along x."""
        w = r.uniform(.14, .18); e = length/2
        k = [box("sheaf", [0, 0, 0], [w, .056, length], c, round=1),
             grp("grooves", [box("g", [0, .028, 0], [.008, .022, length*.92], "#8c7238")], repeat=lin(nx=4, sx=w*.2), mode="sub")]
        for j, (x, a) in enumerate(((-.3, -.32), (0, .04), (.3, .3))):
            d = r.uniform(.06, .11); q = a+r.uniform(-.08, .08)
            k.append(rod(f"end{j}", [round(x*w, 3), 0, round(e-.07, 3)], [round(x*w+d*math.sin(q), 3), round(r.uniform(-.008, .012), 3), round(e-.02+d*math.cos(q), 3)], .011, STRAWS[(j+int(at[2]*10)) % 3]))
        k += [{**x, "name": "tail"+x["name"], "from": [x["from"][0], x["from"][1], -x["from"][2]], "to": [-x["to"][0]*.9, x["to"][1], -x["to"][2]]} for x in k[2:]]
        g = grp("one", k)
        return grp(n, [g], at=at, rotate=[tilt, yaw, 0], **({"repeat": lin(nx=2, sx=pair)} if pair else {}))
    # (x, y, z, length, yaw, pair spacing, tilt): three layers, highest in the middle
    heap = []
    for i, (x, y, z, l, yaw, pr, tilt) in enumerate((
            (0, .285, -.6, .52, 5, .5, 0), (-.02, .283, -.14, .56, -9, .62, 0), (.02, .287, .3, .55, 11, .56, 0), (0, .284, .68, .48, -6, .48, 0),
            (.01, .29, .02, .58, 3, .3, 0), (-.04, .322, -.42, .5, -24, .36, 0), (.05, .326, .06, .57, 20, .38, 0), (-.02, .318, .5, .46, -17, .32, 3),
            (0, .34, -.62, .44, 62, 0, 0), (-.2, .326, .16, .42, -64, 0, 0), (.02, .357, -.2, .52, 13, .2, 0), (.01, .358, .27, .5, -12, .18, 0),
            (.03, .383, .03, .46, 38, 0, 0), (.24, .325, .62, .36, 55, 0, 0), (-.27, .325, -.2, .4, 4, 0, -4))):
        heap.append(bundle(f"bundle{i}", [x, y, z], l, yaw, STRAWS[i % 3], tilt, pr))
    loose = []
    for i in range(12):       # stalks working out from under the edges
        s_ = 1 if i % 2 else -1; z = -.75+i*.14+r.uniform(-.04, .04); y = .27
        loose.append(rod(f"edge{i}", [s_*.33, .29, round(z, 3)], [round(s_*r.uniform(.56, .66), 3), y, round(z+r.uniform(-.12, .12), 3)], .01, STRAWS[i % 3]))
    for i, (s_, z) in enumerate(((1, .86), (-1, 0), (-1, -.86))):
        loose.append(rod(f"floor{i}", [s_*.565, .011, z], [s_*.73, .011, round(z+r.uniform(-.14, .14), 3)], .01, STRAWS[i]))
    C, C2 = "#76644c", "#8a775a"
    cover = grp("Thrown", [box("body", [0, .31, .65], [1.14, .22, .6], C, round=.3),
                           ball("fold_a", [.2, .395, .62], [.16, .07, .55], C2, blend=.05, rotate=[0, 28, 0]),
                           ball("fold_b", [-.22, .39, .7], [.14, .065, .5], C, blend=.05, rotate=[0, -38, 0]),
                           ball("fold_c", [.02, .4, .42], [.7, .06, .1], C2, blend=.04, rotate=[0, 8, 0]),
                           box("inner", [0, .185, .65], [1.075, .39, .8], C, round=.2, mode="sub"),
                           ball("crease", [-.02, .435, .72], [.1, .06, .5], C, mode="sub", blend=.04, rotate=[0, 47, 0]),
                           *[ball(f"hem{i}", [x, .2, z], [sx, sy, sz], C, mode="sub", blend=.02) for i, (x, z, sx, sy, sz) in
                             enumerate(((.57, .45, .3, .14, .2), (.57, .77, .3, .09, .22), (-.57, .6, .3, .16, .24), (-.57, .88, .3, .08, .16)))]],
                 rotate=[0, 0, 0])
    ticking = [pillow("Pillow", [-.02, .43, -.7], .66, .19, .4, turn=-7)]
    return ("Straw bed: low slatted pallet on two beams and six blocks, a thatched heap of grooved straw sheaves with splayed ends and loose stalks, a rough blanket thrown over the foot, a pinched pillow.",
            [L("Wood", wood), L("Plaster", heap+loose, 1), L("Cloth", [cover], .95), L("Linen", ticking, .9)])


def cot_hide():
    wood = []
    for x in (.76,):
        wood += [grp("End", [rod("leg_a", [x+.027, .025, -.36], [x+.027, .47, .36], .027, OAK_L, .4),
                             rod("leg_b", [x-.027, .025, .36], [x-.027, .47, -.36], .027, OAK, .4),
                             cyl("pin", [x, .248, 0], .018, .15, IRON, axis="x", round=.3)], mirror="x"),
                 cyl("end_bar", [x+.17, .475, 0], .024, .8, OAK, axis="z", round=.3, mirror="x"),
                 cyl("stretch", [x+.027, .07, 0], .018, .62, OAK_D, axis="z", mirror="x")]
    wood += [cyl("pole", [0, .47, .37], .033, 2.04, OAK_L, axis="x", round=.3, mirror="z"),
             cyl("low_bar", [0, .248, 0], .018, 1.52, OAK_D, axis="x")]
    YC, R0 = 1.429, 1.0       # cross-section circle of the sagging canvas: its top is y .50 over the poles, .43 in the middle
    def sag(n, r_out, r_in, lx, c, zmax):
        return grp(n, [cyl("o", [0, YC, 0], r_out, lx, c, axis="x"), cyl("i", [0, YC, 0], r_in, lx+1, c, axis="x", mode="sub"),
                       box("clip", [0, .4, 0], [lx+1, .34, 2*zmax], c, mode="intersect")])
    canvas = sag("Canvas", R0+.02, R0, 1.56, CANVAS, .31)
    lace = [grp(f"lace{j}", [rod("zig", [-.06 if j else .06, .473, .298], [0, .478, .378], .01, ROPE)], at=[0, 0, 0], repeat=lin(nx=12, sx=.125), mirror="z") for j in (0, 1)]

    r = random.Random(8); H, H2 = "#a98a62", "#5d432d"
    def blob(n, x, z, sx, sz, a=0, **k): return S("cylinder", n, [x, .45, z], [sx, .5, sz], H, rotate=[0, a, 0], **k)
    outline = [blob("belly", -.06, 0, .98, .74), blob("rump", -.45, 0, .46, .56, blend=.09), blob("shoulder", .3, 0, .42, .66, blend=.09),
               blob("neck", .52, .01, .36, .3, 6, blend=.08), blob("head", .68, .03, .2, .19, blend=.05), blob("tail", -.71, -.02, .24, .08, -8, blend=.04),
               *[blob(f"root{i}", x, z, .27, .34, a, blend=.08) for i, (x, z, a) in enumerate(((.4, .28, 30), (.37, -.28, -28), (-.43, .27, -32), (-.46, -.28, 30)))]]
    notches = []
    for i in range(24):
        a = 2*math.pi*(i+r.uniform(-.3, .3))/24; q = r.choice([.035, .05, .07, .1])
        x, z = .66*math.cos(a)-.02, .37*math.sin(a)
        if abs(z) > .3 and .2 < abs(x) < .55: continue        # leg roots stay whole
        notches.append(S("cylinder", f"notch{i}", [x*(1+q*.15), .45, z*1.06], [q, .6, q*r.uniform(.7, 1.3)], H, mode="sub", blend=.012))
    back = grp("Back", [sag("skin", R0+.003, R0-.025, 1.7, H, .385), grp("outline", outline, mode="intersect"), *notches])
    def legs(sign):
        # wraps the pole in a quarter ellipse and hangs down outside it
        wrap = [cyl("o", [0, .32, sign*.37], 1, 1.7, H, axis="x") | {"size": [.2, 1.7, .41]},
                cyl("i", [0, .32, sign*.37], 1, 2, H, axis="x", mode="sub") | {"size": [.15, 2, .36]},
                box("quarter", [0, .45, sign*.47], [2, .3, .2], H, mode="intersect")]
        tongues, cuts = [], []
        for i, (x, a) in enumerate(((.42, 16), (-.45, -14))):
            x += sign*.02
            tongues.append({"name": f"tongue{i}", "brush": "cylinder", "at": [x, .5, sign*.45], "size": [.23, .4, .43], "color": H, "round": 0, "blend": .03, "rotate": [90, 0, a*sign]})
            for j, (dx, y, q) in enumerate(((-.1, .37, .025), (.08, .31, .018), (.11, .42, .018), (-.02, .29, .014))):
                cuts.append(cyl(f"nick{i}{j}", [x+dx+r.uniform(-.015, .015), y, sign*.45], q, .4, H, axis="z", mode="sub", blend=.008))
        return grp(f"Legs{'f' if sign > 0 else 'b'}", [*wrap, grp("shape", tongues, mode="intersect"), *cuts])
    ridge = ball("ridge", [-.06, .449, 0], [1.16, .044, .085], H2, blend=.022)
    hide = grp("Hide", [back, legs(1), legs(-1), ridge])
    return ("Camp cot: two long poles on crossed legs, a canvas sagging between them and laced to the poles, one ragged animal hide with a raised dark spine and leg flaps hanging over the sides.",
            [L("Wood", wood), L("Cloth", [canvas], .95), L("Leather", [hide], .9), L("Accent", lace, .9)])


def washstand():
    W, D = .92, .5
    wood = [box("leg", [W/2-.04, .42, D/2-.04], [.08, .84, .08], OAK_D, round=.12, mirror="xz"),
            box("case", [0, .48, 0], [W-.06, .66, D-.06], OAK, round=.03),
            box("apron", [0, .13, D/2-.04], [W-.5, .07, .12], OAK, mode="sub", round=.9),
            box("drawer", [0, .7, D/2-.02], [W-.19, .14, .035], OAK_L, round=.08),
            box("drawer_gap", [0, .7, D/2-.02], [W-.17, .16, .08], OAK_D, mode="seam", blend=.012),
            box("door", [.19, .38, D/2-.022], [.35, .4, .032], OAK_L, round=.05, mirror="x"),
            box("door_sink", [.19, .38, D/2], [.24, .29, .03], OAK_D, mode="sub", mirror="x"),
            box("door_field", [.19, .38, D/2-.014], [.18, .23, .03], OAK, round=.2, mirror="x"),
            box("end_sink", [W/2-.03, .48, 0], [.03, .48, D-.2], OAK_D, mode="sub", mirror="x"),
            box("end_field", [W/2-.05, .48, 0], [.03, .4, D-.28], OAK_L, round=.2, mirror="x"),
            box("top", [0, .835, .01], [W+.07, .055, D+.06], OAK_L, round=.2),
            box("chip", [-.48, .865, .28], [.06, .06, .06], OAK_L, mode="sub", rotate=[30, 45, 40]),
            grp("Back", [box("board", [0, .95, -.225], [W-.04, .2, .035], OAK),
                         cyl("crest", [0, .9, -.225], .2, .035, OAK, axis="z"),
                         cyl("shoulder", [.32, 1.0, -.225], .1, .035, OAK, axis="z", mirror="x"),
                         cyl("bite", [.2, 1.12, -.225], .06, .1, OAK, axis="z", mode="sub", mirror="x"),
                         box("joint", [0, .96, -.205], [.01, .4, .02], OAK_D, mode="seam", blend=.008, repeat=lin(nx=4, sx=.2))]),
            grp("Cheek", [box("b", [W/2-.035, .93, -.14], [.035, .15, .17], OAK),
                          cyl("scoop", [W/2-.035, 1.04, -.05], .105, .1, OAK, axis="x", mode="sub")], mirror="x"),
            cyl("towel_bar", [W/2+.06, .72, 0], .018, .42, OAK_L, axis="z", round=.4),
            box("towel_arm", [W/2+.02, .72, .17], [.11, .045, .04], OAK_D, round=.3, mirror="z")]
    ceramic = [lathe("basin", [0, .94, .04], [[.09, -.082], [.14, -.07], [.19, -.02], [.215, .055], [.232, .075], [.22, .085]], CERAMIC),
               ball("bowl", [0, 1.04, .04], [.39, .2, .39], CERAMIC, mode="sub", blend=.008)]
    metal = [ball("knob", [.055, .42, D/2+.012], .04, IRON, mirror="x"), ball("pull", [.24, .7, D/2+.012], .045, IRON, mirror="x"),
             cyl("base", [0, .875, -.17], .045, .03, IRON, round=.2), cyl("pipe", [0, 1.0, -.17], .022, .27, IRON_L),
             cyl("collar", [0, 1.08, -.17], .033, .035, IRON, round=.3), ball("cap", [0, 1.15, -.17], .06, IRON),
             spl("spout", [[0, 1.09, -.17, .019], [0, 1.16, -.11, .017], [0, 1.15, -.04, .016], [0, 1.1, -.02, .019]], IRON_L),
             rod("lever", [0, 1.14, -.17], [.11, 1.2, -.17], .013, IRON),
             ball("lever_knob", [.11, 1.2, -.17], .04, BRASS),
             box("hinge", [.368, .48, D/2-.005], [.02, .06, .014], IRON, round=.3, mirror="x")]
    return ("Washstand: panelled two-door cupboard with a drawer on square legs, shaped backboard and cheeks, sunk white basin, small pump tap, towel bar.",
            [L("Wood", wood), L("Marble", ceramic, .25), L("Metal", metal, .45, .75)])


def screen_folding():
    a = 26; w = .47; t = .042; hw = w/2; c_, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
    wood, metal = [], []
    for i in range(4):
        sg = -1 if i % 2 == 0 else 1
        top = 1.64 + (.05 if i in (1, 3) else 0)
        k = [box("frame", [0, top/2, 0], [w-.008, top, t], OAK, round=.08),
             grp("Arch", [cyl("o", [0, top-.14, 0], .26, t, OAK, axis="z"), box("clip", [0, top+.14, 0], [w-.008, .28, .2], OAK, mode="intersect")]),
             cyl("shoulder", [hw-.075, top, 0], .045, t, OAK, axis="z", mirror="x"),
             # both faces: tall plank field, carved head panel, low drawer panel
             box("field", [0, .9, t/2], [w-.13, .92, .022], OAK_D, mode="sub", mirror="z"),
             box("plank_line", [0, .9, t/2-.01], [.008, .92, .02], OAK_D, mode="seam", blend=.008, repeat=lin(nx=3, sx=.11)),
             box("head_sink", [0, top-.11, t/2], [w-.13, .2, .022], OAK_D, mode="sub", round=.35, mirror="z"),
             box("low_sink", [0, .28, t/2], [w-.13, .17, .022], OAK_D, mode="sub", round=.1, mirror="z"),
             box("low_field", [0, .28, t/2-.012], [w-.21, .09, .02], OAK_L, round=.3, mirror="z"),
             grp("Carving", [almond("fan_mid", [0, top-.105, t/2-.008], .028, .08, .02, OAK_L),
                             almond("fan_a", [.055, top-.12, t/2-.008], .022, .068, .02, OAK_L, rotate=[0, 0, -38], mirror="x"),
                             almond("fan_b", [.098, top-.148, t/2-.008], .018, .052, .02, OAK_L, rotate=[0, 0, -72], mirror="x"),
                             ball("boss", [0, top-.172, t/2-.008], [.06, .045, .035], OAK_L)], mirror="z"),
             cyl("foot_cut", [0, -.025, 0], .115, .2, OAK, axis="z", mode="sub"),
             box("foot_notch", [0, .03, 0], [.17, .09, .2], OAK, mode="sub", round=.8)]
        x = (i-1.5)*w*c_
        wood.append(grp(f"Panel{i}", k, at=[x, 0, 0], rotate=[0, sg*a, 0]))
        metal.append(grp(f"pull{i}", [ball("p", [0, .28, t/2+.004], .036, IRON, mirror="z")], at=[x, 0, 0], rotate=[0, sg*a, 0]))
    for j, x in enumerate((-w*c_, 0, w*c_)):
        z = (1 if j != 1 else -1)*hw*s_
        metal.append(grp(f"Hinge{j}", [cyl("knuckle", [0, 0, 0], .019, .11, BRASS, round=.2), ball("pin", [0, .06, 0], .028, BRASS)], at=[x, .98, z], repeat=lin(ny=2, sy=.98)))
    return ("Folding screen: four oak panels hinged in a zigzag, crowned tops with a carved fan in a sunk field, plank centres, low panels with iron pulls, arched feet.",
            [L("Wood", wood), L("Metal", metal, .45, .75)])


def mirror_cheval():
    px = .4
    post = [[.035, -.55], [.05, -.5], [.032, -.44], [.042, -.12], [.03, .2], [.047, .25], [.03, .3], [.035, .42], [.05, .47], [.022, .52], [.036, .56], [0, .62]]
    wood = [grp("Side", [lathe("post", [px, .68, 0], post, OAK),
                         box("plinth", [px, .14, 0], [.1, .12, .13], OAK, round=.2),
                         spl("foot_f", [[px, .16, .03, .045], [px, .11, .15, .035], [px, .045, .25, .032], [px, .04, .31, .04]], OAK, blend=.025),
                         spl("foot_b", [[px, .16, -.03, .045], [px, .11, -.15, .035], [px, .045, -.25, .032], [px, .04, -.31, .04]], OAK, blend=.025),
                         torus("scroll", [px, .05, .31], .03, .017, OAK_L, axis="x"), torus("scroll_b", [px, .05, -.31], .03, .017, OAK_L, axis="x"),
                         box("flat", [px, -.5, 0], [.4, 1, 1], OAK, mode="sub")], mirror="x"),
            cyl("stretcher", [0, .17, 0], .026, 2*px, OAK_D, axis="x"),
            ball("stretch_bead", [0, .17, 0], [.16, .08, .08], OAK)]
    tilt = -9; a, b = .31, .64
    oval = lambda n, ga, gb, d, c, **k: S("cylinder", n, [0, 0, k.pop("z", 0)], [2*ga, d, 2*gb], c, axis="z", **k)
    frame = grp("Frame", [oval("outer", a, b, .065, OAK, round=.3), oval("bore", a-.065, b-.065, .3, OAK_D, mode="sub"),
                          oval("bead", a-.028, b-.028, .09, OAK_D, mode="seam", blend=.012),
                          oval("back", a-.05, b-.05, .02, OAK_D, z=-.022),
                          grp("Crest", [almond("shell", [0, b+.035, 0], .035, .085, .04, OAK_L),
                                        almond("wing", [.065, b+.015, 0], .028, .07, .035, OAK_L, rotate=[0, 0, -48], mirror="x"),
                                        torus("curl", [.14, b-.025, 0], .035, .017, OAK_L, axis="z", mirror="x"),
                                        ball("bud", [0, b-.005, .02], [.08, .06, .05], OAK_L)])], at=[0, 1.04, 0], rotate=[tilt, 0, 0])
    glass = grp("Mirror", [oval("glass", a-.055, b-.055, .016, "#aebfc6", z=.004)], at=[0, 1.04, 0], rotate=[tilt, 0, 0])
    wood.append(frame)
    metal = [cyl("pivot", [.335, 1.04, 0], .018, .12, BRASS, axis="x", mirror="x"),
             cyl("knob", [px+.052, 1.04, 0], .036, .035, BRASS, axis="x", round=.4, mirror="x")]
    return ("Cheval mirror: tall oval frame with a carved shell crest, tilting on brass pivots between two turned posts on swept scroll feet with a stretcher.",
            [L("Wood", wood), L("Glass", [glass], .08, .8), L("Metal", metal, .4, .85)])


ALL = {"bed_curtained": "furniture", "bed_plain": "furniture", "bed_straw": "furniture", "cot_hide": "furniture", "washstand": "furniture",
       "screen_folding": "furniture", "mirror_cheval": "decor"}
if __name__ == "__main__":
    for i, cat in ALL.items():
        if len(sys.argv) > 1 and i not in sys.argv[1:]: continue
        about, layers = globals()[i]()
        d = ROOT/"fantasy/props"/cat/i/"candidates"; d.mkdir(exist_ok=True)
        json.dump({"about": about, "layers": layers}, open(d/("c02.json" if i in ("bed_straw", "cot_hide") else "c01.json"), "w"))
