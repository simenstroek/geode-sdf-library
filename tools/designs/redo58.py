"""REDO 58: penguin, rooster, peacock, flamingo, ostrich, canary, hummingbird, platypus.
Usage: python tools/designs/redo58.py [name ...]   (writes the candidate; no name: all)
`sickle` is a curved flat tail feather cut from two discs; the peacock's fan is one feather per row, repeated round a circle and cut open below."""
import math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, rad, lathe, horn, L
from people import rod, basis, spl, unit, V, T, put
from he01 import rot, euler, R
import beasts as B
from he04 import inflate
from animal_kit import patches
from redo07 import animal_out, flat, soft
from redo13 import plate, plume, leg_bird
from redo18 import eye_pair
from redo30 import head_spot, facing, line
from redo45 import edged, two, alt, web_foot, talons
from redo48 import wing_rows, rows_on, sn, cs, FLESH
m_ = dict(mirror="x")
side, front, back, over, look, wrap, tone, shade = B.side, B.front, B.back, B.over, B.look, B.wrap, B.tone, B.shade
AN = "everyday/props/animals/"
FE = {"material": "feather", "hollow": True}
def aim(t, ro):
    """A head that looks well up or down: the hat stands square on it."""
    import json
    f = ROOT/AN/t/"candidates/c02.json"; j = json.loads(f.read_text(encoding="utf8")); M = rot(ro); j["tags"]["sockets"]["head"].update(up=R(M[:, 1]), front=R(M[:, 2])); f.write_text(json.dumps(j, indent=1), encoding="utf8")
def lids(ec, c):
    for g in ec: g["children"][0]["color"] = c
    return ec


# ================================================================ penguin (1 unit = 50 cm)
def penguin():
    SL, BK, W, YE, PY, OR = "#56627a", "#2f333d", "#f3f1ea", "#f6b52c", "#f8dc7c", "#ee8436"
    core = [ball("body", [0, .62, -.02], [.80, 1.12, .76], SL, rotate=[-4, 0, 0]), ball("breast", [0, .98, .03], [.66, .84, .60], SL, blend=.16), ball("paunch", [0, .42, .06], [.80, .72, .74], SL, blend=.14)]
    neck = [spl("neck", [(0, 1.18, .01, .255), (0, 1.38, .015, .180), (0, 1.53, .03, .150)], SL, .14)]
    th = [ball(f"thigh{q}", [sg*.185, .22, .07], [.34, .34, .40], SL, blend=.08) for q, sg in (("L", 1), ("R", -1))]
    rear = [spl("rump", [(0, .36, -.24, .20), (0, .22, -.36, .115), (0, .15, -.43, .070)], SL, .10)]
    at, ro = (0, 1.625, .055), (-4, 24, 0); HD = lambda p: V(at)+rot(ro)@V(p)
    skull = [ball("skull", [0, 0, 0], [.290, .285, .345], SL), ball("face", [0, -.016, .090], [.200, .190, .230], SL, blend=.05)]
    body = [*core, *neck, *rear, *th]; sk = flat(skull, at, ro, 1); sk[0]["blend"] = .06; H = lambda n, k: grp(n, k, at=R(at), rotate=list(ro))
    under = [*core, neck[0], *th]; R1, R2, R3 = .010, .020, .030
    # colours are steps of the body's own surface: a dark rim, the white front inside it, the hood, the yellow patches on top
    fr = lambda g: [ball("belly", [0, .70, .43], [.68+g, 1.16+g, .74+g], W), ball("chest", [0, 1.12, .34], [.42+g, .56+g, .60+g], W), ball("lap", [.185, .27, .28], [.36+g, .50+g, .56+g], W, **m_)]
    spur = [ball("spur", [.330, 1.050, .235], [.185, .250, .26], W, mode="sub", rotate=[0, 0, 24], **m_)]
    rim = patches("rim", under, fr(.085), BK, R1, blend=.05); white = patches("white", under, [*fr(0), *spur], W, R2, blend=.05)
    pts = [ball(f"p{i}", R([.20*sn(a), 1.345+.055*cs(a)*-1, .03+.20*cs(a)]), [.10, .20, .10], BK) for i, a in enumerate((0, 32, -32, 64, -64, 100, -100, 140, -140, 180))]
    hood = patches("hood", [neck[0], *sk], [ball("top", [0, 1.62, .05], [.60, .50, .72], BK), *pts], BK, R3-.004, blend=.03)
    glow = patches("glow", [core[0], core[1], neck[0]], [ball("bib", [0, 1.275, .25], [.360, .330, .36], PY), *[ball(f"g{i}", [x, 1.13-.02*(1-abs(x)/.12), .28], [.075, .17, .22], PY) for i, x in enumerate((0, .075, -.075, .145, -.145))]], PY, R2+.006, blend=.02)
    ear = []
    for q, sg in (("L", 1), ("R", -1)):
        top = HD((sg*.140, -.020, -.050)); mid = HD((sg*.150, -.120, -.040)); sp = [spl("comma", [(*top, .066), (*mid, .060), (sg*.172, 1.395, .070, .050), (sg*.150, 1.300, .165, .052), (sg*.135, 1.275, .200, .040)], YE)]
        ear.append(patches("ear"+q, [neck[0], core[1], *sk], sp, YE, R3+.010, blend=.05))
    F = B.Hide([*body, *sk])
    # back: low rows of short stiff feathers
    bk = rows_on("back", F, [(back, 1.21, (-.14, 0, .14)), (back, 1.09, (-.21, -.07, .07, .21)), (back, .97, (-.27, -.14, 0, .14, .27)), (back, .84, (-.22, -.075, .075, .22)), (back, .71, (-.29, -.145, 0, .145, .29)), (back, .58, (-.22, -.075, .075, .22)), (back, .46, (-.27, -.14, 0, .14, .27)), (back, .35, (-.18, -.06, .06, .18))], lambda x: (x*.05, -1, -.1), .160, .185, .024, SL, None, 4.0, .50, (1.14, .94))
    # flippers: long flat blades held a little away, dark outside, white inside
    fw = lambda n, c, dx, g: [spl(n+"_arm", [(.300, 1.170, -.02, .085+g), (.385, 1.075, -.03, .080+g)], c), {**ball(n+"_blade", [.476+dx, .820, -.065], [.075+g, .70+g, .235+g*2], c, rotate=[8, 0, 13], blend=.05)}, ball(n+"_tip", [.560+dx, .545, -.125], [.060+g, .26+g, .150+g*2], c, rotate=[16, 0, 17], blend=.06)]
    wing = fw("wing", SL, 0, 0); lining = [ball("lining", [.455, .820, -.060], [.070, .66, .200], W, rotate=[8, 0, 13]), ball("lining_tip", [.545, .545, -.120], [.055, .23, .125], W, rotate=[16, 0, 17], blend=.05)]
    Fw = B.Hide([*wing]); s1 = side(1); fl = []
    for j, (y, zs, l) in enumerate(((1.10, (-.075, .005), .16), (.995, (-.120, -.045, .030), .16), (.885, (-.135, -.060, .015), .16), (.775, (-.150, -.075, .000), .16), (.665, (-.155, -.085, -.015), .15), (.565, (-.155, -.095), .14))):
        fl += plume(f"quill{j}_", Fw, [s1(z, y) for z in zs], (.2, -1, -.16), .085, l, .020, alt(SL, len(zs), (1.05, .94)[j % 2], (.94, 1.05)[j % 2]), 2.5, .55)
    tl = [plate(f"tail{i}", (x, .235-y, -.36), (sx, -.62, -1), (nx, 1, -.62), .105, l, .034, shade(BK, (1.25, 1.0)[i % 2]), **({} if i == 0 else m_)) for i, (x, y, sx, nx, l) in enumerate(((0, 0, 0, 0, .330), (.045, .008, .14, .2, .315), (.085, .022, .28, .42, .285)))]
    # head
    hF = B.Hide(inflate(skull, R3-.004, BK)); ec, ey = eye_pair(hF, (.09, .032, .070), 68, 6, .036, .032, .029, 0, "#8a5a30", BK, "#8d95a3", (.70, .70), .003, face=.25); lids(ec, "#454b58")
    bill = [spl("upper", [(0, .008, .150, .062), (0, .008, .245, .040), (0, .000, .345, .029), (0, -.026, .435, .020), (0, -.050, .475, .012)], "#3a3d46"), spl("lower", [(0, -.036, .165, .046), (0, -.036, .260, .034), (0, -.040, .345, .024), (0, -.052, .412, .012)], "#3a3d46"),
            {**spl("stripe", [(.032, -.034, .195, .020), (.024, -.036, .265, .020), (.014, -.040, .335, .015), (.006, -.046, .375, .010)], OR), **m_}, ball("nostril", [.032, .018, .265], [.014, .012, .046], "#17181c", mode="sub", **m_)]
    feet = []
    for q, sg in (("L", 1), ("R", -1)):
        a, b = web_foot("foot"+q, (sg*.185, .190, .13), (sg*.190, .085, .165), .058, .275, 30, "#4d4f58", "#41434b", "#25262b", sg*9); feet += a+b
    animal_out(AN+"penguin", "c02", "Emperor penguin standing upright, its head turned a little. Drawn in units of 50 cm inside a shrunk group. Mass: plump bottle-shaped body, short neck, small head. Coat: steps of the body's own surface: slate back, dark rim, white front with a dark spur at each shoulder, black hood with a pointed border, orange-yellow ear patches that run down into a pale yellow bib. Added: flippers as long flat blades with rows of small stiff feathers and a white lining, low feather rows on the back, short prop tail, slim curved bill with an orange stripe, webbed dark feet flat on the ground. Cut: lids, nostrils. Mirror: flippers, tail, face.",
               "penguin", ["emperor penguin"], ["harbour"], [("Meat", inflate(core, -.055, FLESH), .6), ("Feather_black", [*body, *sk, rim, *bk, *two(wing), *two(fl), *tl, hood, H("Lids", ec)], .8), ("Feather_white", [grp("Front", [white]), *two(lining), glow, *ear], .8), ("Horn_beak_feet", [*feet, H("Bill", bill)], .45), ("Obsidian_eyes", [H("Eyes", ey)], .10)],
               {"Meat": "meat", "Feather_black": FE, "Feather_white": FE, "Horn_beak_feet": "horn", "Obsidian_eyes": "obsidian"}, .5)
    head_spot(AN+"penguin", "c02", HD((0, .085, -.010)), .30, .5, facing(ro))


# ================================================================ rooster (1 unit = 40 cm)
def sickle(n, root, Rr, a1, a0, w, t, c, lean=0, yaw=0, rib=None):
    """Curved tail feather in an upright plane: from `root` (x, y, z) up and back over a circle of radius Rr, from angle a1 (180: straight up) round to a0, tapering from w to a point.
    lean: tips outward (+x); yaw: swings its end outward."""
    o = [-Rr*cs(a1), -Rr*sn(a1), 0]; k = [horn("vane", o, Rr, .012, w, a0, a1, t, c)]
    if rib: k.append(horn("rib", o, Rr-w*.34, .010, w*.20, a0+14, a1, t*1.45, rib))
    return grp(n, [grp("turn", k, rotate=[0, 90-yaw, 0])], at=R(root), rotate=[0, 0, -lean])
def rooster():
    C, TE, TE2, GO, OR, RU, DG, RD, LG = "#2f5552", "#33665e", "#274a4c", "#eba235", "#d9702a", "#9c3a22", "#2c6153", "#d4302a", "#e3ad38"
    core = [ball("body", [0, .73, -.05], [.62, .62, .98], C, rotate=[-20, 0, 0]), ball("breast", [0, .84, .17], [.58, .64, .54], C, blend=.12)]
    neck = [spl("neck", [(0, .96, .15, .255), (0, 1.17, .265, .175), (0, 1.36, .325, .128), (0, 1.47, .350, .112)], GO, .13)]
    rear = [spl("saddle", [(0, .84, -.20, .235), (0, .88, -.42, .165), (0, .94, -.54, .100)], C, .12), ball("fluff", [0, .62, -.34], [.48, .44, .46], C, blend=.12)]
    th = [spl(f"thigh{q}", [(sg*.17, .62, .00+dz*.4, .175), (sg*.16, .44, -.02+dz*.7, .108), (sg*.155, .345, -.05+dz, .060)], C, .06) for q, sg, dz in (("L", 1, .06), ("R", -1, -.05))]
    at, ro = (0, 1.545, .385), (-30, 14, 0); HD = lambda p: V(at)+rot(ro)@V(p); H = lambda n, k: grp(n, k, at=R(at), rotate=list(ro))
    skull = [ball("skull", [0, 0, 0], [.205, .215, .270], GO), ball("cheek", [0, -.030, .035], [.185, .165, .200], GO, blend=.04)]
    body = [*core, *neck, *rear, *th]; sk = flat(skull, at, ro, 1); sk[0]["blend"] = .05; F = B.Hide([*body, *sk])
    # breast, flanks and thighs
    br = rows_on("breast", F, [(front, .865, (-.21, -.07, .07, .21)), (front, .76, (-.20, 0, .20)), (front, .65, (-.24, -.08, .08, .24)), (front, .54, (-.12, .12))], lambda x: (x*.6, -1, -.15), .185, .21, .028, TE, TE2, 6, .5, (1.10, .94))
    for sg in (1, -1):
        v = side(sg); br += edged(f"flank{sg}_", F, [v(z, y) for z, y in ((.24, .62), (.08, .575), (-.10, .55), (-.27, .555), (-.42, .62))], (0, -.5, -.85), .175, .21, .028, alt(TE, 5, 1.05, .92), TE2, 6, .5)
        br += plume(f"leg{sg}_", F, [v(z+.055*sg, y) for z, y in ((.08, .50), (-.07, .50), (.01, .41))], (0, -1, -.15), .12, .15, .024, alt(TE2, 3, 1.12, .96), 8, .6)
    # wing: rust shoulder, green bar, orange flight feathers
    wing = [ball("wing", [.275, .790, -.115], [.17, .40, .82], RU, rotate=[-10, -5, 8], blend=.03)]; Fw = B.Hide([*body, *two(wing)])
    fw = wing_rows(Fw, (.20, .86), 14, [("primary", .52, [-.045, .020, .085], .100, [.40, .40, .36], .028, [TE2, shade(TE2, 1.2), TE2], None, 0, .05, 0, 0, -.12),
        ("secondary", .40, [-.115, -.035, .045, .125], .110, [.36, .38, .37, .32], .030, alt(OR, 4, 1.04, .90), RU, 2, .15, .35),
        ("greater", .245, [-.145, -.055, .035, .125], .118, .23, .028, alt(DG, 4, 1.20, 1.0), TE2, 5, .35, .35), ("median", .105, [-.115, -.015, .085], .130, .21, .028, alt(RU, 3, 1.15, 1.0), "#6e2517", 7, .30, .35), ("lesser", -.005, [-.055, .045], .135, .19, .028, alt(RU, 2, 1.28, 1.14), "#6e2517", 8, .32, .3)])
    fw += [ball("bend", [.262, .800, .195], [.15, .31, .22], RU, rotate=[-14, 14, 6], blend=.03)]
    # the cape: long pointed feathers, golden at the head, deeper towards the shoulders
    nw = wrap([(0, .90, .11), (0, 1.17, .265), (0, 1.36, .325), (0, 1.50, .355)], up=(0, 0, 1)); hk = []
    for j, (t, m, ln, w, c, tl_) in enumerate(((.42, 17, .32, .096, OR, 2.5), (.54, 14, .37, .086, tone(OR, GO, .45), 3), (.71, 12, .27, .074, GO, 4), (.87, 10, .22, .064, shade(GO, 1.05), 5))):
        hk += plume(f"cape{j}_", F, [nw(t, 360*(i+.5*(j % 2))/m) for i in range(m)], (0, -1, -.06), w, [ln*(1, .88, 1.08)[i % 3] for i in range(m)], .024, [shade(c, (1, .88, 1.08)[(i+j) % 3]) for i in range(m)], tl_, .45, bevel=1)
    # saddle: slender feathers that hang over the wing tips and the root of the tail
    sd = rows_on("back", F, [(over, .00, (-.08, .08)), (over, -.10, (-.17, 0, .17))], lambda x: (x*.5, -.05, -1), .150, .22, .026, RU, "#6e2517", 5, .45, (1.18, 1.0))
    for j, (z, xs) in enumerate(((-.24, (.04, .13, .20)), (-.36, (.03, .10, .165)), (-.46, (.05, .115)))):
        for sg in (1, -1): sd += plume(f"saddle{j}{sg}_", F, [over(sg*x, z) for x in xs], [(sg*(.15+2.6*x), -.25-2.6*x, -1) for x in xs], .082, [.28+.35*x for x in xs], .024, [shade(tone(OR, GO, .3+.2*j), (1, .88, 1.08)[(i+j) % 3]) for i in range(len(xs))], 4, .45, bevel=1)
    # tail: stiff upright feathers inside, sickles arching over them on both sides
    tl = []
    for i, (el, ln, x, y, z) in enumerate(((74, .46, .022, .93, -.46), (60, .50, .036, .92, -.50), (46, .50, .050, .89, -.52), (32, .46, .062, .85, -.52))):
        yaw = 4+5*i; tl.append(plate(f"tail{i}", (x, y, z), (sn(yaw)*cs(el), sn(el), -cs(el)*cs(yaw)), (1, .1+.05*i, -.1), .135, ln, .030, shade(TE2, (1.0, 1.22)[i % 2]), **m_))
    for i, (x, y, z, r, a1, a0, w, le, ya, c) in enumerate(((.026, .95, -.40, .390, 198, 14, .275, 1, 2, DG), (.056, .94, -.43, .350, 190, 8, .260, 4, 6, "#3b8070"), (.084, .92, -.43, .310, 182, 2, .240, 8, 10, DG), (.106, .89, -.44, .275, 172, -4, .215, 13, 14, "#3b8070"), (.122, .85, -.43, .240, 160, -10, .185, 19, 19, DG), (.132, .80, -.42, .205, 148, -14, .150, 27, 23, "#3b8070"))):
        tl.append({**sickle(f"sickle{i}", (x, y, z), r, a1, a0, w, .032, c, le, ya, shade(c, 1.35)), **m_})
    # head: serrated comb, bare red face, wattles, gaping beak
    comb = [ball("base", [0, .105, .020], [.050, .100, .250], RD, rotate=[6, 0, 0])]
    for i, (z, y, h, w, a) in enumerate(((.125, .110, .105, .056, 30), (.082, .140, .150, .064, 16), (.028, .160, .180, .070, 2), (-.030, .155, .175, .070, -14), (-.082, .130, .150, .066, -32), (-.112, .092, .120, .060, -56))):
        d = V(0, cs(a), sn(a)); comb.append(spl(f"tooth{i}", [(*(V(0, y, z)-d*.030), w*.60), (*(V(0, y, z)+d*h*.40), w*.44), (*(V(0, y, z)+d*h*.84), .012)], RD, .018))
    comb = [grp("comb", [grp("blade", comb), box("flat", [0, .15, 0], [.050, .6, .8], RD, mode="intersect", blend=.012, round=.1)])]
    red = patches("red", skull, [ball("face", [.090, .012, .075], [.13, .150, .170], RD, **m_), ball("chin", [0, -.050, .130], [.16, .11, .13], RD)], RD, .008, blend=.03)
    hF = B.Hide(inflate(skull, .008, RD)); ec, ey = eye_pair(hF, (.07, .030, .050), 72, 6, .032, .028, .026, 0, "#e08a2a", RD, "#5c1512", (.62, .62), .003, face=.25); lids(ec, shade(RD, 1.12))
    lobe = [ball("lobe", [.092, -.050, -.020], [.036, .080, .056], "#f0dfcf", rotate=[10, 0, 8], **m_)]
    wat = [grp("wattle", [spl("drop", [(.030, -.062, .125, .026), (.040, -.128, .105, .040), (.044, -.190, .080, .046), (.042, -.235, .062, .030)], RD)], **m_)]
    beak = [grp("upper", [spl("ridge", [(0, .020, .100, .056), (0, .036, .165, .043), (0, .036, .225, .025), (0, .016, .258, .011)], LG), box("gape", [0, -.082, .20], [1, .20, .40], LG, mode="sub", rotate=[-10, 0, 0])]), grp("lower", [spl("jaw", [(0, -.045, .085, .046), (0, -.084, .150, .034), (0, -.112, .205, .013)], shade(LG, .86)), box("gape", [0, .035, .185], [1, .20, .40], shade(LG, .86), mode="sub", rotate=[28, 0, 0])]), {**ball("nostril", [.034, .042, .160], [.016, .013, .030], "#6a4712", mode="sub"), **m_}]
    tongue = [spl("tongue", [(0, -.030, .080, .024), (0, -.040, .140, .019), (0, -.040, .182, .011)], "#e88a86")]
    legs, claws = [], []
    for q, sg, dz in (("L", 1, .06), ("R", -1, -.05)):
        a, b = leg_bird("leg"+q, (sg*.155, .355, -.05+dz), (sg*.165, .085, .04+dz), .038, [(.255, sg*42), (.300, sg*4), (.255, sg*-36)], LG, "#7a6236", 7); legs += a; claws += b
        claws.append(spl("spur"+q, [(sg*.150, .195, .000+dz, .026), (sg*.142, .200, -.070+dz, .018), (sg*.138, .232, -.118+dz, .010)], "#8a7040"))
    animal_out(AN+"rooster", "c02", "Rooster crowing: breast out, neck stretched, beak wide open to the sky. Drawn in units of 40 cm inside a shrunk group. Mass: deep body raised in front, long tapering neck, strong thighs. Added: dark green breast feathers in rows with borders; wing in three colours; a cape of four rows of long pointed golden feathers; slender saddle feathers hanging over the wing tips; stiff upright tail feathers under six pairs of sickles, each a flat curved blade cut from two discs, with a raised rib; comb of six teeth pressed flat, red face, wattles, pale ear lobes; scaled yellow legs with spurs. Cut: gape, nostrils, lids. Mirror: wings, tail, face.",
               "rooster", ["cockerel", "cock-a-doodle"], ["farm"], [("Poultry", inflate(core, -.050, FLESH), .6), ("Feather_brown", [*body, *sk, *br, *two(wing), *two(fw), *hk, *sd], .8), ("Feather_green_tail", tl, .6), ("Skin_comb", [H("Head", [*comb, red, *lobe, *wat, *ec, *tongue])], .55), ("Horn_beak_legs", [*legs, *claws, H("Beak", beak)], .45), ("Obsidian_eyes", [H("Eyes", ey)], .10)],
               {"Poultry": "poultry", "Feather_brown": FE, "Feather_green_tail": {"material": "feather"}, "Skin_comb": "skin", "Horn_beak_legs": "horn", "Obsidian_eyes": "obsidian"}, .4)
    head_spot(AN+"rooster", "c02", HD((0, .070, .000)), .21, .4, facing(ro)); aim("rooster", ro)


# ================================================================ peacock (1 unit = 50 cm)
def fan_row(n, m, r0, kids, keep, half, z, tilt=0):
    """m copies of one feather round a circle (its length along y, its middle r0 from the centre), those further than `keep` degrees from upright cut away. half: turned by half a step."""
    a = 180-keep; c = kids[0]["color"]; h = 1.75; wedge = S("prism", "open", [0, -h/2, 0], [2*h*math.tan(math.radians(a)), h, 1], c, mode="sub")
    return grp(n, [grp("ring", [grp("feather", kids, at=[0, 0, 0], repeat=rad(m, r0, "z"))], rotate=[0, 0, 180/m if half else 0]), wedge], at=[0, 0, z])
def peacock():
    BL, BL2, TE, GN, GN2, GOL, BR, CR, RU, LG = "#2458c4", "#1b459f", "#1f8a92", "#3f9a52", "#2f7f49", "#c9b04a", "#8a6a4a", "#e5d3ab", "#b9682f", "#b39a82"
    core = [ball("body", [0, .87, -.06], [.50, .52, .92], BL, rotate=[-14, 0, 0]), ball("breast", [0, .94, .16], [.48, .56, .46], BL, blend=.12)]
    neck = [spl("neck", [(0, 1.04, .19, .205), (0, 1.27, .345, .130), (0, 1.50, .385, .090), (0, 1.69, .390, .076)], BL, .12)]
    rear = [spl("rump", [(0, .92, -.24, .20), (0, .98, -.40, .14)], BL, .10), ball("vent", [0, .74, -.24], [.40, .36, .44], BL, blend=.10)]
    th = [spl(f"thigh{q}", [(sg*.135, .76, .00+dz*.4, .150), (sg*.130, .56, -.02+dz*.7, .088), (sg*.125, .45, -.04+dz, .050)], BR, .05) for q, sg, dz in (("L", 1, .05), ("R", -1, -.05))]
    at, ro = (0, 1.765, .420), (6, 16, 0); HD = lambda p: V(at)+rot(ro)@V(p); H = lambda n, k: grp(n, k, at=R(at), rotate=list(ro))
    skull = [ball("skull", [0, 0, 0], [.158, .160, .215], BL), ball("face", [0, -.014, .055], [.120, .115, .140], BL, blend=.03)]
    body = [*core, *neck, *rear]; sk = flat(skull, at, ro, 1); sk[0]["blend"] = .04; F = B.Hide([*body, *th, *sk])
    nw = wrap([(0, .98, .15), (0, 1.27, .345), (0, 1.50, .385), (0, 1.72, .395)], up=(0, 0, 1)); nk = []
    for j, (t, m, l, w, c) in enumerate(((.30, 13, .20, .135, tone(BL, TE, .55)), (.44, 12, .18, .115, tone(BL, TE, .25)), (.57, 11, .155, .092, BL), (.69, 10, .135, .080, BL), (.80, 9, .115, .070, shade(BL, 1.12)))):
        nk += plume(f"neck{j}_", F, [nw(t, 360*(i+.5*(j % 2))/m) for i in range(m)], (0, -1, -.05), w, l, .020, alt(c, m, 1.08, .92), 4, .5)
    br = rows_on("breast", F, [(front, .97, (-.14, 0, .14)), (front, .86, (-.20, -.067, .067, .20)), (front, .75, (-.13, 0, .13))], lambda x: (x*.6, -1, -.12), .150, .18, .024, tone(BL, TE, .7), BL2, 5, .5, (1.1, .94))
    for sg in (1, -1):
        v = side(sg); br += edged(f"flank{sg}_", F, [v(z, y) for z, y in ((.20, .76), (.05, .71), (-.11, .69), (-.27, .70))], (0, -.45, -.9), .150, .19, .024, alt(shade(TE, .86), 4, 1.08, .94), BL2, 5, .5)
        br += plume(f"leg{sg}_", F, [v(z+.05*sg, y) for z, y in ((.06, .63), (-.07, .63), (.0, .54))], (0, -1, -.1), .10, .13, .022, alt(BR, 3, 1.08, .94), 7, .6)
    br += rows_on("vent", F, [(back, .80, (-.12, 0, .12)), (back, .68, (-.17, -.06, .06, .17)), (back, .57, (-.07, .07))], lambda x: (x*.8, -1, -.35), .14, .19, .026, shade(BR, 1.25), "#5d4a37", 7, .5)
    # wings: barred shield, rust flight feathers, held a little low
    wing = [ball("wing", [.235, .915, -.095], [.15, .36, .72], CR, rotate=[4, -6, 8], blend=.03)]; Fw = B.Hide([*body, *two(wing)])
    fw = wing_rows(Fw, (.20, .925), 6, [("primary", .46, [.000, .055, .110], .085, [.38, .38, .34], .024, [RU, shade(RU, .86), RU], None, 0, .05, 0, 0, .02),
        ("secondary", .355, [-.085, -.015, .055, .115], .092, [.32, .34, .33, .28], .026, alt("#33476e", 4, 1.15, .95), "#22304c", 2, .15, .3, 0, .02), ("greater", .215, [-.125, -.050, .030, .105], .100, .20, .024, alt(CR, 4, 1, .92), "#5d4a37", 5, .35, .3, .14),
        ("median", .095, [-.105, -.020, .065], .112, .185, .024, alt(CR, 3, .94, 1.02), "#5d4a37", 7, .30, .3, .14), ("lesser", -.01, [-.055, .035], .115, .17, .024, alt(CR, 2, 1.02, .94), "#5d4a37", 8, .32, .3, .14)])
    fw += [ball("bend", [.222, .915, .160], [.13, .27, .20], CR, rotate=[4, 14, 6], blend=.03)]
    bk = rows_on("back", F, [(over, .06, (-.13, 0, .13)), (over, -.06, (-.07, .07)), (over, -.17, (-.13, 0, .13)), (over, -.28, (-.06, .06))], lambda x: (x*.2, .1, -1), .130, .18, .024, GOL, GN2, 5, .5, (1, .90))
    # the fan
    def eye_feather(r, r1, w, L0, cs_):
        """r: where its eye sits, r1: where the feather's middle is; w: width of the eye; L0: length of the stem below the eye; cs_: greens."""
        y = r-r1; k = [ball("rim", [0, y, 0], [w, w*1.24, .040], cs_[0]), box("stem", [0, y-L0/2, 0], [.020, L0, .034], shade(GOL, .86), round=.4)]
        for i, (d, l, a) in enumerate(((.16, .34, 22), (.36, .32, 24), (.56, .30, 24))):
            if d < L0: k.append(box(f"barb{i}", R([w*.21, y-d*1.0, 0]), [w*.40, l, .022], (cs_[1], cs_[2])[i % 2], rotate=[0, 0, -a], round=.6, bevel=1, **m_))
        k += [cyl("gold", [0, y-w*.02, 0], w*.375, .052, GOL, axis="z", round=.3), cyl("teal", [0, y-w*.05, 0], w*.275, .064, "#2fb0b8", axis="z", round=.3), ball("heart", [0, y-w*.10, 0], [w*.32, w*.30, .092], "#1d2a74")]
        return k
    G1, G2, G3 = "#58ab4c", GN, GN2; st = 360/32
    leaf = lambda r0, r1, w, t, c, tip: [plate("vane", (0, -(r1-r0)/2, 0), (0, 1, 0), (0, 0, 1), w, r1-r0, t, c), box("rib", [0, -.03, 0], [.018, (r1-r0)*.8, t*1.5], tip, round=.4)]
    fan = [fan_row("long", 32, 1.05, eye_feather(1.42, 1.05, .262, .85, (G1, G2, G3)), 9.5*st, False, 0), fan_row("middle", 32, .85, eye_feather(1.135, .85, .215, .62, (G1, G3, G2)), 9*st, True, .050), fan_row("short", 32, .70, eye_feather(.885, .70, .168, .42, (G1, G2, G3)), 9.5*st, False, .098),
           fan_row("scales", 32, .53, leaf(.34, .72, .122, .030, "#7da044", GN2), 9*st, True, .142), fan_row("small", 24, .36, leaf(.16, .55, .125, .032, GOL, GN2), 7.5*15, False, .178),
           fan_row("behind", 24, .52, leaf(.12, .90, .200, .034, BR, "#5d4a37"), 7.5*15, False, -.040), fan_row("behind_short", 24, .32, leaf(.10, .56, .130, .036, shade(BR, 1.18), "#5d4a37"), 7*15, True, -.078)]
    fan = grp("Fan", fan, at=[0, 1.04, -.44], rotate=[-5, 0, 0])
    # head: white bars above and below the eye, a small fan of a crest
    wh = patches("white", skull, [ball("above", [.072, .036, .060], [.060, .028, .120], "#f2efe6", rotate=[-8, 0, 0], **m_), ball("below", [.074, -.034, .040], [.060, .036, .100], "#f2efe6", rotate=[10, 0, 0], **m_)], "#f2efe6", .007, blend=.01)
    ec, ey = eye_pair(B.Hide(skull), (.06, .002, .040), 74, 2, .023, .020, .019, 0, "#6a4426", BL, "#16264f", (.72, .72), .003, face=.2); lids(ec, shade(BL, .80))
    crest = []
    for i, a in enumerate((34, 17, 0, -17, -34, -51)):
        d = V(0, cs(a), sn(a)); o = V(0, .055, -.005); crest += [spl(f"stem{i}", [(*o, .012), (*(o+d*.10), .0100), (*(o+d*.185), .0100)], "#2b3f63"), ball(f"tip{i}", R(o+d*.205), [.030, .080, .056], (TE, shade(TE, 1.2))[i % 2], rotate=[a, 0, 0])]
    bill = [spl("upper", [(0, -.012, .098, .032), (0, -.014, .150, .023), (0, -.028, .192, .013)], "#cdbfa8"), spl("lower", [(0, -.038, .094, .024), (0, -.040, .142, .016), (0, -.042, .172, .010)], "#a8997f", .003), ball("nostril", [.020, -.004, .140], [.012, .010, .024], "#4d4234", mode="sub", **m_)]
    legs, claws = [], []
    for q, sg, dz in (("L", 1, .05), ("R", -1, -.05)):
        a, b = leg_bird("leg"+q, (sg*.125, .460, -.04+dz), (sg*.135, .080, .045+dz), .034, [(.215, sg*42), (.260, sg*4), (.215, sg*-36)], LG, "#5d5046", 8, .5); legs += a; claws += b
    animal_out(AN+"peacock", "c02", "Peacock displaying, its fan open behind it. Drawn in units of 50 cm inside a shrunk group. Mass: slim raised body, long upright neck, small head. Added: the fan in seven rows, each one feather repeated round a circle and cut open below: three staggered rows of eye feathers (stem, slanting barbs, a green lens with gold, turquoise and dark blue discs, finished on both faces), two rows of golden-green scales at the root, two rows of plain brown supporting feathers behind; blue neck scales that turn teal on the breast; barred wings with rust flight feathers; a crest of six stems with teal tips; white bars at the eyes; scaled legs. Cut: lids, nostrils. Mirror: wings, barbs, face.",
               "peacock", ["peafowl"], ["garden"], [("Poultry", inflate(core, -.045, FLESH), .6), ("Feather", [*body, *sk, *th, *nk, *br, *bk, *two(wing), *two(fw), H("Face", [wh, *ec, *crest])], .75), ("Feather_fan", [fan], .7), ("Horn", [*legs, *claws, H("Bill", bill)], .45), ("Eyes", [H("Eyes", ey)], .10)],
               {"Poultry": "poultry", "Feather": FE, "Feather_fan": {"material": "feather"}, "Horn": "horn", "Eyes": "obsidian"}, .5)
    head_spot(AN+"peacock", "c02", HD((0, .030, -.005)), .160, .5, facing(ro))


# ================================================================ flamingo (1 unit = 50 cm; the stone's top is y 0 until all is lifted by UP)
def shank(n, a, b, r, c, rings):
    """The scaled shank of leg_bird between any two points."""
    a, b = V(a), V(b); l = np.linalg.norm(b-a); pr = []
    for i in range(rings): y = -l/2+l*i/rings; f = 1+.16*abs(2*i/rings-1)**2; pr += [[r*.96*f, y+.0004], [r*1.06*f, y+l/rings*.80]]
    return put(n, basis(a-b, (0, 0, 1) if abs((a-b)[2]) < .8*l else (0, 1, 0)), (a+b)/2, [lathe("scales", [0, 0, 0], [R(p) for p in pr], c)])
def flamingo():
    C, C2, CO, HEM, PA, BK, LG, UP = "#f59a94", "#ee837f", "#f0685e", "#fbc4bb", "#f7ddcf", "#2f2b2e", "#e98389", .17
    core = [ball("body", [0, 1.40, -.10], [.56, .54, .98], C, rotate=[-2, 0, 0]), ball("breast", [0, 1.42, .18], [.46, .48, .46], C, blend=.14)]
    neck = [spl("neck", [(0, 1.44, .22, .205), (0, 1.43, .44, .125), (0, 1.58, .605, .088), (0, 1.80, .600, .077), (0, 2.00, .480, .071), (0, 2.19, .385, .069), (0, 2.345, .430, .071), (0, 2.39, .54, .074)], C, .12)]
    rear = [spl("rump", [(0, 1.38, -.42, .19), (0, 1.35, -.60, .110)], C, .12)]
    th = [spl("thighR", [(-.115, 1.26, -.06, .150), (-.095, 1.06, -.05, .085), (-.085, .93, -.060, .056), (-.080, .82, -.073, .046)], C, .06), spl("thighL", [(.125, 1.28, -.06, .150), (.125, 1.12, -.19, .085), (.120, 1.03, -.30, .052)], C, .06)]
    at, ro = (0, 2.385, .585), (34, 14, 0); HD = lambda p: V(at)+rot(ro)@V(p); H = lambda n, k: grp(n, k, at=R(at), rotate=list(ro))
    skull = [ball("skull", [0, 0, 0], [.172, .180, .250], C), ball("face", [0, -.010, .070], [.140, .140, .160], C, blend=.04)]
    body = [*core, *neck, *rear, *th]; sk = flat(skull, at, ro, 1); sk[0]["blend"] = .05; F = B.Hide([*body, *sk])
    wing = [ball("wing", [.240, 1.43, -.17], [.17, .44, .92], C, rotate=[-7, -5, 8], blend=.03)]; Fw = B.Hide([*body, *two(wing)])
    fw = wing_rows(Fw, (.20, 1.47), 11, [("primary", .60, [-.045, .020, .085], .105, [.42, .42, .38], .028, [BK, shade(BK, 1.35), BK], None, 0, .05, 0, 0, -.16),
        ("secondary", .475, [-.125, -.045, .035, .115], .108, [.36, .38, .37, .32], .030, alt(CO, 4, 1.04, .92), HEM, 2, .15, .35), ("greater", .300, [-.165, -.070, .025, .120], .118, .26, .028, alt(C2, 4, 1.02, .94), HEM, 5, .35, .35),
        ("median", .145, [-.130, -.025, .080], .130, .235, .028, alt(C, 3, 1.0, .94), HEM, 7, .30, .35), ("lesser", .010, [-.065, .045], .135, .21, .028, alt(C, 2, 1.04, .97), HEM, 8, .32, .3)])
    fw += [ball("bend", [.235, 1.42, .165], [.15, .32, .24], C, rotate=[-7, 14, 6], blend=.03)]
    bk = rows_on("back", F, [(over, .10, (-.09, .09)), (over, -.03, (-.16, 0, .16)), (over, -.17, (-.08, .08)), (over, -.30, (-.15, 0, .15)), (over, -.44, (-.07, .07))], lambda x: (x*.2, -.05, -1), .160, .23, .026, C, HEM, 5, .45, (1, .93))
    # long loose feathers that droop over the wing tips
    dr = two([y for i, (x, z, sx, l) in enumerate(((.05, -.38, .06, .42), (.13, -.34, .22, .42))) for y in edged(f"droop{i}", Fw, [over(x, z)], (sx, -.45, -1), .110, l, .026, [(CO, C2, CO)[i]], HEM, 1.5, .30)])
    br = rows_on("breast", F, [(front, 1.30, (-.13, 0, .13)), (front, 1.20, (-.07, .07))], lambda x: (x*.5, -1, -.5), .15, .19, .024, C, HEM, 4, .5, (1, .94))
    for sg in (1, -1): br += edged(f"flank{sg}_", F, [side(sg)(z, y) for z, y in ((.20, 1.27), (.05, 1.215), (-.12, 1.20), (-.30, 1.22), (-.46, 1.26))], (0, -.25, -1), .150, .21, .026, alt(C, 5, 1, .94), HEM, 4, .5)
    tl = [plate(f"tail{i}", (x, 1.37-y, -.58), (sx, -.32, -1), (nx, 1, -.32), .115, l, .030, (C2, C)[i % 2], **({} if i == 0 else m_)) for i, (x, y, sx, nx, l) in enumerate(((0, 0, 0, 0, .30), (.045, .010, .12, .2, .29), (.082, .028, .25, .4, .25)))]
    # head: pale eye, thick bill with a sharp bend and a black end
    ec, ey = eye_pair(B.Hide(skull), (.075, .022, .040), 72, 4, .030, .027, .026, 0, "#f3cf52", C, "#b0484a", (.50, .50), .003, face=.2); lids(ec, shade(C, 1.06))
    U = [(0, -.004, .110, .066), (0, -.004, .185, .060), (0, -.030, .255, .055), (0, -.090, .300, .048), (0, -.155, .305, .036), (0, -.200, .290, .018)]
    bill = [grp("bill", [spl("pale", U[:4], PA), spl("dark", [(0, -.054, .278, .0565), (0, -.098, .303, .052), (0, -.157, .307, .039), (0, -.206, .289, .020)], BK), {**spl("gape", [(.063, -.024, .095, .011), (.057, -.028, .178, .011), (.050, -.052, .238, .011), (.043, -.100, .280, .011), (.031, -.156, .288, .010)], "#a8605c", mode="sub"), **m_}]), ball("nostril", [.040, .032, .180], [.018, .014, .050], "#a8605c", mode="sub", **m_)]
    # legs: the right one carries, the left is drawn up, its toes hanging
    a, claws = web_foot("legR", (-.080, .800, -.075), (-.045, .090, .02), .044, .27, 33, LG, "#de747c", "#5a3a3c", -4); legs = [*a, ball("legR_joint", [-.080, .800, -.078], [.135, .130, .135], LG, blend=.02)]
    k0, k1 = V(.120, 1.000, -.340), V(.085, .640, .115); legs += [shank("legL_shank", k0, k1, .040, LG, 9), ball("legL_hock", R(k0), [.108, .115, .118], LG), ball("legL_ankle", R(k1), [.095, .095, .095], LG)]
    for i, (x, z, l) in enumerate(((.045, .05, .185), (.0, .10, .215), (-.045, .05, .185))):
        e = k1+V(x, -l, z*.55); m = k1+V(x*.8, -l*.45, z*.75); legs += [spl(f"legL_toe{i}", [(*k1, .034), (*m, .031), (*e, .024)], LG, .02), ball(f"legL_joint{i}", R(m), [.072]*3, LG, blend=.010)]; claws.append(spl(f"legL_claw{i}", [(*(e+V(0, .01, 0)), .017), (*(e+V(x*.1, -.045, -.004)), .010)], "#5a3a3c"))
    legs.append(put("legL_web", basis(V(0, 1, -.30), (0, .3, 1)), k1+V(0, -.085, .045), [ball("web", [0, 0, 0], [.105, .185, .026], "#de747c")])); legs.append(spl("legL_hind", [(*k1, .026), (*(k1+V(0, -.055, -.065)), .017)], LG, .01))
    st = [S("cylinder", "slab", [0, -.10, .02], [.90, .20, .84], "#8f8a84")]
    for i, (az, d, ti) in enumerate(((10, .395, 24), (68, .40, 34), (118, .385, 20), (172, .37, 30), (228, .395, 22), (292, .40, 32), (335, .41, 38))): st.append(grp(f"face{i}", [box("cut", [0, 0, .5], [2, 2, 1], shade("#8f8a84", (1, .92, 1.07)[i % 3]))], at=R([d*sn(az), -.07, .02+d*cs(az)]), rotate=[-ti, az, 0], mode="sub"))
    st += [box("crack", [.21, .0, -.13], [.42, .05, .016], "#5f5b57", rotate=[0, 28, 0], mode="sub"), box("crack2", [-.25, .0, .22], [.26, .05, .014], "#5f5b57", rotate=[0, -40, 0], mode="sub"), box("chip", [.30, .02, .26], [.3, .06, .3], "#a09b94", rotate=[10, 40, -12], mode="sub")]
    up = lambda k: [grp("Bird", k, at=[0, UP, 0])]
    animal_out(AN+"flamingo", "c02", "Flamingo standing on one leg on a low flat stone, the other leg drawn up, its neck in an S. Drawn in units of 50 cm inside a shrunk group. Mass: egg-shaped level body, long even neck in one S-curve, small head bent down. Added: wings in rows with pale hems, coral flight feathers and dark tips; loose feathers drooping over them; short tail; thick bill in two pieces with a sharp bend and a black end; scaled pink legs with a real ankle joint half way, webbed foot flat on the stone, the lifted foot folded with hanging toes. Cut: gape, nostrils, lids, the stone's broken faces and cracks. Mirror: wings, face; the legs differ.",
               "flamingo", ["pink bird"], ["garden"], [("Meat", up(inflate(core, -.050, FLESH)), .6), ("Feather_pink", up([*body, *sk, *two(wing), *two(fw), *bk, *dr, *br, *tl, H("Lids", ec)]), .8), ("Horn_beak", up([H("Bill", bill)]), .4), ("Skin_legs", up([*legs, *claws]), .55), ("Obsidian_eyes", up([H("Eyes", ey)]), .10), ("Stone_base", [grp("Stone", st, at=[0, UP, 0])], .9)],
               {"Meat": "meat", "Feather_pink": FE, "Horn_beak": "horn", "Skin_legs": "skin", "Obsidian_eyes": "obsidian", "Stone_base": "stone"}, .5)
    head_spot(AN+"flamingo", "c02", HD((0, .040, -.020))+V(0, UP, 0), .172, .5, facing(ro))


# ================================================================ ostrich (1 unit = 50 cm)
def petal(n, F, rays, flow, w, l, t, c, tilt=14, sink=.35, lobes=1, droop=0):
    """Soft plume: a flat lens that tapers to both ends, with one or two shorter side lobes; `droop` bends its outer half down."""
    m = len(rays); P, N = F.hits(rays); fl = flow if isinstance(flow, list) else [flow]*m; ev = lambda q: q if isinstance(q, list) else [q]*m; out = []; a = math.radians(tilt)
    for i, (p, q, f, wi, li, ci) in enumerate(zip(P, N, fl, ev(w), ev(l), ev(c))):
        f = unit(V(f)-q*(V(f)@q)); d = f*math.cos(a)+q*math.sin(a); nn = q*math.cos(a)-f*math.sin(a); o = p-q*t*sink-f*li*.12
        def lobe(k, ang, lk, wk, col, off=0):
            e = d*math.cos(ang)+np.cross(nn, d)*math.sin(ang); M = np.column_stack([np.cross(nn, e), nn, e]); out.append(ball(f"{n}{i}{k}", R(o+e*li*lk*.5+nn*off), R([wi*wk, t, li*lk]), col, rotate=euler(M)))
        lobe("", 0, 1, 1, ci); sg = (-1)**i
        if lobes > 0: lobe("a", sg*.34, .84, .70, shade(ci, .90), -t*.12)
        if lobes > 1: lobe("b", -sg*.36, .78, .66, shade(ci, .95), -t*.18)
        if droop: e = unit(d-V(0, droop, 0)); M = basis(nn-e*(nn@e), e); tip = o+d*li*.80; out.append(ball(f"{n}{i}t", R(tip+e*li*.22), R([wi*.86, t*.95, li*.58]), ci, rotate=euler(np.column_stack([np.cross(unit(nn-e*(nn@e)), e), unit(nn-e*(nn@e)), e])), blend=.02))
    return out
def ostrich():
    BK, BK2, W, W2, SK, SK2, HN = "#45444f", "#363540", "#f1ede3", "#ddd6c8", "#dba898", "#c98f80", "#8f7a6c"
    core = [ball("body", [0, 2.28, -.10], [1.08, 1.04, 1.76], BK, rotate=[-4, 0, 0]), ball("breast", [0, 2.28, .42], [.88, .94, .84], BK, blend=.20)]
    root = [spl("root", [(0, 2.38, .60, .34), (0, 2.52, .84, .215), (0, 2.66, .955, .165)], BK, .16)]; rear = [ball("rump", [0, 2.34, -.80], [.72, .72, .60], BK, blend=.18)]
    coat = [*core, *root, *rear]; F = B.Hide(coat)
    # bare parts: neck, head, legs
    path = [(0, 2.56, .88, .165), (0, 2.80, 1.010, .125), (0, 3.16, 1.030, .102), (0, 3.56, .960, .090), (0, 3.92, .930, .084), (0, 4.12, .965, .090)]
    at, ro = (0, 4.205, 1.045), (5, 20, 0); HD = lambda p: V(at)+rot(ro)@V(p); H = lambda n, k: grp(n, k, at=R(at), rotate=list(ro))
    skull = [ball("skull", [0, .015, -.02], [.250, .235, .340], SK), ball("cheek", [0, -.030, .065], [.215, .155, .260], SK, blend=.05), ball("brow", [.070, .055, .060], [.095, .070, .190], SK, blend=.04, **m_)]
    neck = [spl("neck", path, SK)]; sk = flat(skull, at, ro, 1); sk[0]["blend"] = .07; FN = B.Hide([*neck, *sk]); nw = wrap([q[:3] for q in path], up=(0, 0, 1))
    folds = [B.groove(f"fold{i}", FN, nw, [(t, a), (t+.012, a+50), (t-.006, a+100)], [.010, .015, .009], SK2, .010, blend=.008) for i, (t, a) in enumerate(((.20, 40), (.27, 200), (.35, -60), (.44, 60), (.52, 190), (.62, -40), (.71, 50), (.80, 170)))]
    th, legs, claws = [], [], []
    for q, sg, dz in (("L", 1, .16), ("R", -1, -.10)):
        hk, an = V(sg*.255, .98, -.20+dz*.8), V(sg*.265, .150, .02+dz)
        th += [spl("drum"+q, [(sg*.30, 2.10, .02+dz*.2, .30), (sg*.30, 1.70, .05+dz*.4, .225), (sg*.275, 1.32, -.07+dz*.6, .130), (*hk, .092)], SK, .02), B.muscle("calf"+q, (sg*.350, 1.92, -.02+dz*.2), (sg*.300, 1.42, -.10+dz*.5), .125, .20, SK, .07)]
        legs += [shank("shank"+q, hk, an, .078, SK2, 11), ball("hock"+q, R(hk), [.215, .250, .240], SK2, blend=.03), ball("ankle"+q, R(an), [.200, .190, .220], SK2, blend=.03)]
        for i, (x, ln, rr, a) in enumerate(((-sg*.020, .50, .098, -sg*2), (sg*.075, .30, .066, sg*30))):      # two toes: the big inner one with its heavy nail, the small outer one
            o = V(an[0]+x, 0, an[2]); d = V(sn(a), 0, cs(a)); P = lambda s_, y: R(o+d*ln*s_+V(0, y, 0)); legs += [spl(f"toe{q}{i}", [(*P(-.10, rr*1.15), rr*.95), (*P(.30, rr*1.05), rr), (*P(.66, rr*.88), rr*.92), (*P(.95, rr*.72), rr*.74)], SK2, .03), *[ball(f"pad{q}{i}{j}", P(s_, rr*.86), R([rr*2.12, rr*1.75, rr*1.35]), SK2, rotate=[0, a, 0], blend=.02) for j, s_ in enumerate((.36, .74))]]
            claws.append(spl(f"nail{q}{i}", [(*P(.90, rr*.95), rr*.62), (*P(1.08, rr*.90), rr*.54), (*P(1.26, rr*.42), rr*.22)], HN))
            legs += [grp(f"scutes{q}{i}", [box(f"line{j}", P(s_, rr*1.95), [rr*1.5, rr*.40, .014], shade(SK2, .72), rotate=[0, a, 0]) for j, s_ in enumerate((.10, .22, .50, .60, .88))], mode="sub")]
    # black plumes: loose overlapping rows, longer and lower to the back
    pl = petal("collar", F, [wrap([(0, 2.38, .60), (0, 2.52, .84), (0, 2.66, .955)], up=(0, 0, 1))(.72, 360*i/11) for i in range(11)], (0, -1, -.25), .19, .34, .080, [shade(BK, (1.12, .96, 1.24)[i % 3]) for i in range(11)], 4, .45, 0)
    for j, (y, xs) in enumerate(((2.40, (-.24, 0, .24)), (2.18, (-.34, -.11, .11, .34)), (1.98, (-.22, 0, .22)))): pl += petal(f"breast{j}", F, [front(x, y) for x in xs], [(x*.8, -1, -.25) for x in xs], .34, .48, .13, alt(BK, len(xs), 1.08, .92), 13, .45, 1)
    for j, (z, xs) in enumerate(((.42, (-.16, .16)), (.16, (-.30, 0, .30)), (-.14, (-.17, .17)), (-.44, (-.30, 0, .30)))): pl += petal(f"back{j}", F, [over(x, z) for x in xs], [(x*1.1, 0, -1) for x in xs], .38, .58, .14, alt(BK, len(xs), 1.10, .94), 14, .45, 1)
    for sg in (1, -1): pl += petal(f"flank{sg}", F, [side(sg)(z, y) for z, y in ((.52, 2.06), (.24, 1.98), (-.06, 1.94), (-.36, 1.96), (-.66, 2.06))], (0, -.55, -.9), .36, .55, .13, alt(BK2, 5, 1.12, .98), 15, .45, 1)
    # small wings held loosely, white plumes hanging from their ends
    wing = [ball("wing", [.500, 2.36, -.06], [.28, .66, 1.06], BK, rotate=[-12, -8, 12], blend=.05)]; Fw = B.Hide([*coat, *two(wing)]); s1 = side(1)
    wg = petal("cover", Fw, [s1(z, y) for z, y in ((.30, 2.42), (.26, 2.22), (.04, 2.52), (.02, 2.32), (.00, 2.12))], [V(.05, k, -1) for k in (-.25, -.45, -.15, -.35, -.55)], .34, .50, .13, alt(BK, 5, 1.12, .96), 12, .4, 1)
    wh = petal("plume", Fw, [s1(z, y) for z, y in ((-.24, 2.48), (-.26, 2.30), (-.22, 2.12), (-.06, 2.00))], [V(.10, k, -1) for k in (-.35, -.60, -.95, -1.5)], .36, .64, .15, [W, W2, W, W2], 14, .3, 2, .9)
    tl = []
    for i, (x, y, el, yaw, l, c) in enumerate(((0, 2.60, 58, 0, .68, W2), (.13, 2.56, 48, 18, .70, W), (.24, 2.46, 32, 32, .66, W2), (0, 2.50, 34, 4, .74, W), (.13, 2.40, 18, 14, .72, W2), (.25, 2.30, 4, 30, .64, W), (0, 2.32, 8, 0, .68, W2), (.12, 2.20, -14, 14, .62, W), (.0, 2.10, -34, 0, .54, W2))):
        d = V(sn(yaw)*cs(el), sn(el), -cs(el)*cs(yaw)); n_ = unit(V(0, 1, 0)-d*d[1]); g = m_ if x else {}; M = lambda e, u: euler(np.column_stack([np.cross(u, e), u, e])); o = V(x, y, -.80)
        for k, a_, lk, wk in (("", 0, 1, 1), ("a", .32, .82, .68), ("b", -.32, .82, .68)): e = d*math.cos(a_)+np.cross(n_, d)*math.sin(a_); tl.append(ball(f"tail{i}{k}", R(o+e*l*lk*.5-n_*(.01 if k else 0)), R([.34*wk, .17, l*lk]), shade(c, 1 if not k else .94), rotate=M(e, n_), **g))
        e = unit(d*.75+V(0, -.75, 0)); u = unit(n_-e*(n_@e)); tl.append(ball(f"curl{i}", R(o+d*l*.82+e*.10), [.28, .15, .34], c, rotate=M(e, u), blend=.02, **g))
    # head: big eyes with lashes, broad flat beak, thin crest of down
    ec, ey = eye_pair(B.Hide(skull), (.09, .028, .050), 66, 5, .056, .050, .044, 0, "#8a5a34", SK, "#4a3530", (.66, .66), .006, face=.25); lids(ec, shade(SK, 1.06))
    beak = [grp("upper", [ball("board", [0, -.012, .240], [.205, .098, .360], "#c9a488"), spl("ridge", [(0, .022, .120, .036), (0, .014, .250, .030), (0, -.004, .385, .024)], "#c9a488", .03), box("gape", [0, -.240, .30], [1, .40, 1], "#c9a488", mode="sub", rotate=[3, 0, 0])]), grp("lower", [ball("jaw", [0, -.052, .215], [.180, .085, .340], "#b08a70"), box("gape", [0, .148, .30], [1, .40, 1], "#b08a70", mode="sub", rotate=[3, 0, 0])]), {**ball("nostril", [.040, .034, .230], [.022, .024, .070], "#6b4c3c", mode="sub"), **m_}]
    c0 = HD((0, 0, 0)); down = soft("down", FN, over, [(c0[0]+x, c0[2]+z, x*.2, -.10) for x, z in ((0, .075), (.050, .045), (-.050, .045), (.026, .0), (-.028, .0), (.070, -.01), (-.070, -.01))], .032, "#77706e", .20, .5)
    animal_out(AN+"ostrich", "c02", "Ostrich striding slowly, its head up and a little turned. Drawn in units of 50 cm inside a shrunk group. Mass: big oval body carried high, long bare neck, heavy bare thighs, thin shanks with the ankle half way up. Added: loose soft plumes, each a flat lens with a side lobe, in rows over breast, back and flanks; short wings with white three-lobed plumes drooping from their ends; a bush of white curled tail plumes; grey down where the neck begins and on the crown; broad flat beak, very large eyes; feet with two toes, the inner one large with a heavy nail. Cut: neck folds, toe scutes, gape, nostrils, lids. Mirror: wings, tail, face; the legs stand apart.",
               "ostrich", ["emu"], ["forest"], [("Poultry", inflate(core, -.09, FLESH), .6), ("Feather", [*coat, *pl, *two(wing), *two(wg)], .85), ("Feather_white", [grp("White", [*two(wh), *tl])], .85), ("Skin", [grp("Bare", [*neck, *sk, *folds]), *th, *legs, H("Lids", ec), *down], .6), ("Horn", [*claws, H("Beak", beak)], .45), ("Eyes", [H("Eyes", ey)], .10)],
               {"Poultry": "poultry", "Feather": FE, "Feather_white": {"material": "feather"}, "Skin": "skin", "Horn": "horn", "Eyes": "obsidian"}, .5)
    head_spot(AN+"ostrich", "c02", HD((0, .088, -.015)), .245, .5, facing(ro))


# ================================================================ canary (1 unit = 10 cm)
def canary():
    Y, Y2, HEM, DP, PK = "#f7cf33", "#f3c325", "#fbe58a", "#d99e1c", "#e8a68f"
    core = [ball("body", [0, .570, -.050], [.600, .580, .960], Y, rotate=[-36, 0, 0]), ball("breast", [0, .640, .125], [.590, .600, .520], Y, blend=.12)]
    neck = [spl("neck", [(0, .74, .120, .270), (0, .90, .185, .205), (0, .99, .215, .185)], Y, .12)]
    rear = [spl("rump", [(0, .46, -.300, .185), (0, .36, -.480, .110), (0, .32, -.560, .070)], Y, .10)]
    th = [spl(f"thigh{q}", [(sg*.140, .42, .02+dz*.4, .125), (sg*.140, .315, .00+dz*.7, .072), (sg*.135, .265, -.015+dz, .040)], Y, .05) for q, sg, dz in (("L", 1, .035), ("R", -1, -.03))]
    at, ro = (0, 1.050, .250), (0, -20, 0); HD = lambda p: V(at)+rot(ro)@V(p); H = lambda n, k: grp(n, k, at=R(at), rotate=list(ro))
    skull = [ball("skull", [0, 0, 0], [.390, .370, .430], Y), ball("face", [0, -.025, .090], [.300, .270, .290], Y, blend=.06)]
    body = [*core, *neck, *rear, *th]; sk = flat(skull, at, ro, 1); sk[0]["blend"] = .08; F = B.Hide([*body, *sk])
    wing = [ball("wing", [.240, .630, -.110], [.180, .420, .800], Y, rotate=[-34, -7, 12], blend=.05)]; Fw = B.Hide([*body, *two(wing)])
    fw = wing_rows(Fw, (.215, .860), 37, [("primary", .485, [-.060, .000, .060], .100, [.44, .43, .38], .030, [Y2, shade(Y2, .90), Y2], HEM, 0, .05, 0, .10, -.20), ("secondary", .370, [-.125, -.040, .045, .125], .115, [.33, .35, .33, .28], .032, alt(Y2, 4, 1, .90), HEM, 2, .15, .35),
        ("greater", .215, [-.140, -.045, .050, .140], .125, .235, .032, alt(Y, 4, 1, .93), DP, 5, .35, .35), ("median", .075, [-.095, .005, .105], .135, .205, .030, alt(Y, 3, .97, 1.03), DP, 7, .32, .35)])
    fw += [ball("bend", [.245, .740, .090], [.150, .300, .220], Y, rotate=[-26, 16, 8], blend=.05)]
    bk = rows_on("back", F, [(back, .93, (-.09, .09)), (back, .84, (-.17, 0, .17)), (back, .74, (-.085, .085)), (back, .64, (-.16, 0, .16)), (back, .54, (-.075, .075))], lambda x: (x*.1, -1, -.75), .165, .215, .026, Y, DP, 5, .5, (1, .94))
    br = []
    for sg in (1, -1): br += plume(f"flank{sg}_", F, [side(sg)(z, y) for z, y in ((.16, .47), (-.02, .40), (-.20, .36), (-.36, .335))], (0, -.55, -1), .150, .20, .026, alt(Y, 4, .95, 1.0), 5, .5)
    # tail: a notched fan, the outer feathers the longest
    tl = [y for i, (x, dy, sx, nx, l) in enumerate(((.026, .016, .00, .06, .400), (.052, .004, .055, .18, .440), (.076, -.012, .115, .34, .470), (.096, -.032, .180, .52, .480))) for y in (plate(f"tail_edge{i}", (x, .345+dy, -.440), (sx, -.50, -1), (nx, 1, -.5), .092, l+.012, .022, HEM, **m_), plate(f"tail{i}", (x, .345+dy, -.440), (sx, -.50, -1), (nx, 1, -.5), .082, l, .032, shade(Y2, (1, .90)[i % 2]), **m_))]
    tl += [plate("cover", (0, .455, -.360), (0, -.55, -1), (0, 1, -.55), .165, .250, .030, Y), plate("cover_side", (.075, .425, -.345), (.05, -.55, -1), (.5, 1, -.5), .140, .240, .030, shade(Y, .94), **m_)]
    ec, ey = eye_pair(B.Hide(skull), (.12, .040, .085), 66, 4, .046, .043, .041, 0, "#4a2e1c", Y, "#7a5a18", (.80, .80), .004, face=.25); lids(ec, shade(Y, 1.02))
    beak = [grp("upper", [spl("cone", [(0, .000, .180, .080), (0, -.006, .255, .058), (0, -.024, .325, .030), (0, -.036, .355, .012)], "#efb39c"), box("gape", [0, -.236, .28], [1, .40, 1], "#efb39c", mode="sub", rotate=[7, 0, 0])]), grp("lower", [spl("jaw", [(0, -.026, .170, .066), (0, -.036, .245, .046), (0, -.044, .315, .018)], "#d9927c"), box("gape", [0, .164, .28], [1, .40, 1], "#d9927c", mode="sub", rotate=[7, 0, 0])]), ball("nostril", [.040, .028, .232], [.020, .016, .024], "#9a5f50", mode="sub", **m_)]
    legs, claws = [], []
    for q, sg, dz in (("L", 1, .035), ("R", -1, -.03)):
        a, b = leg_bird("leg"+q, (sg*.135, .275, -.015+dz), (sg*.145, .062, .050+dz), .028, [(.185, sg*34), (.225, sg*2), (.185, sg*-28)], PK, "#a8705f", 6, .72, .82, 0, .95); legs += a; claws += b
    animal_out(AN+"canary", "c03", "Yellow canary standing at a slant, its round head a little turned. Drawn in units of 10 cm inside a shrunk group. Mass: small egg-shaped body, full breast, large round head almost without a neck. Added: folded wing in four rows, the long feathers with pale hems, the coverts with deeper ones; staggered rows on the back and low on the flanks, the breast smooth; long tail with a notch, its outer feathers longest; short cone of a beak in two halves; thin scaled pink legs, jointed toes, long hind toe. Cut: gape, nostrils, lids. Mirror: wings, tail, face. True size.",
               "canary", ["songbird", "budgie"], ["garden"], [("Meat", inflate(core, -.045, FLESH), .6), ("Feather_yellow", [*body, *sk, *two(wing), *two(fw), *bk, *br, *tl, H("Lids", ec)], .8), ("Horn_beak_legs", [*legs, *claws, H("Beak", beak)], .45), ("Obsidian_eyes", [H("Eyes", ey)], .10)],
               {"Meat": "meat", "Feather_yellow": FE, "Horn_beak_legs": "horn", "Obsidian_eyes": "obsidian"}, .1)
    head_spot(AN+"canary", "c03", HD((0, .098, -.010)), .36, .1, facing(ro))


# ================================================================ hummingbird (1 unit = 5 cm)
def hummingbird():
    G, G2, GH, W, RB, RB2, DK, PI, PI2, GR = "#3f9f56", "#2f8148", "#9bd06a", "#eeebe1", "#e8284a", "#bf1a3c", "#6b6470", "#f08cb4", "#e0608f", "#5f9a45"
    core = [ball("body", [0, 1.250, -.020], [.420, .430, .800], G, rotate=[-54, 0, 0]), ball("breast", [0, 1.370, .085], [.400, .440, .360], G, blend=.10)]
    neck = [spl("neck", [(0, 1.44, .070, .185), (0, 1.60, .130, .145), (0, 1.68, .165, .140)], G, .09)]
    rear = [spl("rump", [(0, 1.08, -.150, .135), (0, .97, -.270, .085)], G, .08)]
    at, ro = (0, 1.735, .205), (-8, -18, 0); HD = lambda p: V(at)+rot(ro)@V(p); H = lambda n, k: grp(n, k, at=R(at), rotate=list(ro))
    skull = [ball("skull", [0, 0, 0], [.320, .310, .385], G), ball("face", [0, -.022, .110], [.200, .190, .230], G, blend=.06)]
    body = [*core, *neck, *rear]; sk = flat(skull, at, ro, 1); sk[0]["blend"] = .06; F = B.Hide([*body, *sk])
    white = patches("white", [*core, neck[0]], [ball("belly", [0, 1.20, .27], [.300, .62, .42], W), ball("bib", [0, 1.46, .27], [.40, .20, .32], W)], W, .009, blend=.05)
    # ruby throat: a patch with small scales that shine in two tones
    TH = [*core, neck[0], *sk]; throat = patches("throat", TH, [ball("chin", R(HD((0, -.125, .115))), [.300, .230, .300], RB2), ball("gorget", [0, 1.545, .245], [.330, .190, .300], RB2), *[ball(f"p{i}", R([x, 1.475-.012*(i < 1), .24]), [.080, .125, .22], RB2) for i, x in enumerate((0, .072, -.072, .140, -.140))]], RB2, .016, blend=.02)
    FT = B.Hide(inflate(TH, .014, RB2)); rub = []
    for j, (y, xs) in enumerate(((1.690, (-.040, .040)), (1.645, (-.075, 0, .075)), (1.595, (-.10, -.034, .034, .10)), (1.540, (-.13, -.066, 0, .066, .13)), (1.490, (-.10, -.034, .034, .10)))): rub += plume(f"ruby{j}_", FT, [front(x-(1.66-y)*-.0-.045*(y-1.48)/.16, y) for x in xs], [(x*.6, -1, -.1) for x in xs], .072, .074, .024, [(RB, "#fb5a70", RB)[(i+j) % 3] for i in range(len(xs))], 9, .05)
    bk = rows_on("back", F, [(back, 1.54, (-.09, 0, .09)), (back, 1.45, (-.13, -.045, .045, .13)), (back, 1.35, (-.09, 0, .09)), (back, 1.25, (-.13, -.045, .045, .13)), (back, 1.15, (-.085, 0, .085)), (back, 1.06, (-.045, .045))], lambda x: (x*.1, -1, -.6), .105, .135, .020, G, G2, 5, .45, (1.12, .94))
    cap = rows_on("cap", F, [(back, 1.80, (-.075, 0, .075)), (back, 1.71, (-.11, -.037, .037, .11)), (back, 1.63, (-.075, 0, .075))], lambda x: (x*.2, -1, -.4), .085, .110, .016, G, G2, 3.5, .5, (1.12, .96))
    for sg in (1, -1): bk += plume(f"flank{sg}_", F, [side(sg)(z, y) for z, y in ((.12, 1.32), (.10, 1.20), (.02, 1.10), (-.08, 1.02), (-.02, 1.22), (-.10, 1.13))], (0, -1, -.55), .105, .140, .020, alt(G, 6, 1.06, .92), 5, .5)
    # wings held up: a fan of long narrow feathers in one plane, green coverts over their roots on both faces
    e, q = unit(V(.62, 1, -.30)), V(.05, -.35, -1); q = unit(q-e*(q@e)); n = unit(np.cross(e, q)); o = V(.150, 1.430, -.045); D = lambda a: e*cs(a)+q*sn(a); wg = []
    for i, (a, l, w) in enumerate(((0, 1.10, .130), (7, 1.08, .145), (15, 1.00, .150), (25, .89, .150), (36, .78, .150), (48, .68, .145), (62, .59, .140), (77, .51, .125))):
        k = n*(.010*(-1)**i); wg += [plate(f"quill{i}", o+q*.012*i+k, D(a), n, w, l, .030, (DK, shade(DK, 1.20))[i % 2]), plate(f"shaft{i}", o+q*.012*i+k+D(a)*.2, D(a), n, .014, l*.72, .042, shade(DK, .66))]
    wg += [spl("arm", [(*(V(.120, 1.415, -.030)), .060), (*(o+D(-3)*.18), .044), (*(o+D(-3)*.42), .026)], G)]
    for j, (a0, st, m, l, w, t) in enumerate(((2, 17, 5, .40, .120, .060), (0, 20, 4, .26, .125, .076))): wg += [plate(f"covert{j}{i}", o+q*.02*i, D(a0+st*i), n, w, l*(1-.05*i), t, ((shade(G, 1.12), G) if j else (G2, shade(G2, 1.15)))[i % 2]) for i in range(m)]
    # tail: a short notched fan whose tips rest on the petal behind
    tl = []
    for i, (x, dy, sx, nx, l) in enumerate(((.020, .010, .03, .05, .400), (.050, .000, .13, .20, .425), (.078, -.014, .24, .38, .425))):
        tl.append(plate(f"tail{i}", (x, 1.000+dy, -.235), (sx, -.72, -1), (nx, 1, -.72), .092, l, .028, (G2, DK, shade(DK, .85))[i], **m_))
        if i: tl.append(plate(f"tail_tip{i}", V(x, 1.000+dy, -.235)+unit(V(sx, -.72, -1))*(l-.085), (sx, -.72, -1), (nx, 1, -.72), .084, .092, .036, W, **m_))
    tl.append(plate("cover", (0, 1.075, -.195), (0, -.72, -1), (0, 1, -.72), .150, .200, .030, G))
    ec, ey = eye_pair(B.Hide(skull), (.10, .030, .070), 68, 4, .042, .040, .038, 0, "#3a2418", G, "#e8e4d8", (.84, .84), .004, face=.25); lids(ec, shade(G, .82))
    bill = [spl("upper", [(0, -.012, .200, .036), (0, -.014, .400, .027), (0, -.026, .660, .023), (0, -.046, .880, .015)], "#4a4650"), {**ball("root", [0, -.014, .205], [.090, .082, .100], "#4a4650"), "blend": .02}]
    feet = []
    for q_, sg in (("L", 1), ("R", -1)):
        a = V(sg*.085, .905, .070); feet += [spl("leg"+q_, [(sg*.085, 1.060, .060, .046), (sg*.087, .980, .062, .030), (*a, .027)], "#57505a"), *[spl(f"toe{q_}{i}", [(*a, .026), (*(a+V(.075*sn(t), -.006, .075*cs(t))), .024), (*(a+V(.135*sn(t), -.052, .135*cs(t))), .015)], "#57505a", .008) for i, t in enumerate((-28, 4, 34, 180))]]
    # flower: six broad petals in two whorls round a yellow cushion, on a stem that stands on its leaves
    fl = []
    for i in range(6):
        up_ = 9 if i == 3 else 26 if i % 2 else 17; c = (PI, shade(PI, 1.07))[i % 2]; y = .635+.018*(i % 2)
        fl.append(grp(f"petal{i}", [grp("blade", [ball("body", [0, 0, .430], [.560, .100, .880], c), ball("tip", [0, .0, .700], [.430, .080, .360], c, blend=.05), ball("notch", [0, 0, .930], [.110, .3, .190], c, mode="sub", blend=.03), ball("dish", [0, .118, .470], [.440, .150, .780], shade(c, .97), mode="sub", blend=.03),
            *[spl(f"vein{j}", [(x*.4, .040, .12, .012), (x, .038, .38, .014), (x*1.7, .040, .66, .010)], PI2) for j, x in enumerate((0, .080, -.080))]]), ball("heart", [0, .036, .190], [.200, .070, .340], PI2)], at=[0, y, 0], rotate=[-up_, 60*i, 0]))
    fl += [ball("cushion", [0, .775, .010], [.360, .250, .360], "#f5c93c"), *[ball(f"stamen{i}", R([.150*sn(a), .840, .010+.150*cs(a)]), [.066, .080, .066], "#e8a62c") for i, a in enumerate(range(20, 380, 40))]]
    pl = [spl("stem", [(0, .010, -.02, .085), (0, .20, .015, .064), (0, .42, .010, .062), (0, .57, 0, .095)], GR), ball("calyx", [0, .600, 0], [.300, .200, .300], shade(GR, .92), blend=.03)]
    for i, (a, l) in enumerate(((35, .78), (125, .70), (215, .80), (305, .68))): pl.append(grp(f"leaf{i}", [ball("blade", [0, .050, l*.52], [.360, .110, l], (GR, shade(GR, 1.10))[i % 2]), ball("tip", [0, .040, l*.90], [.150, .085, l*.40], (GR, shade(GR, 1.10))[i % 2], blend=.05), spl("rib", [(0, .090, .10, .022), (0, .108, l*.5, .020), (0, .072, l*.98, .012)], shade(GR, 1.35)), *[spl(f"vein{j}", [(sg*.02, .108, l*z, .012), (sg*.12, .088, l*(z+.16), .010)], shade(GR, .72), mode="sub") for j, (sg, z) in enumerate(((1, .30), (-1, .30), (1, .50), (-1, .50)))]], rotate=[0, a, 0]))
    pl.append(box("ground", [0, -1, 0], [6, 2, 6], GR, mode="sub"))
    animal_out(AN+"hummingbird", "c02", "Ruby-throated hummingbird at true size, perched on an open pink flower with its wings raised. Drawn in units of 5 cm inside a shrunk group. Mass: tiny upright body, round head, long fine bill. Added: green scale feathers on back, crown and flanks, a white front, the throat as a proud ruby patch with rows of small scales; each wing a fan of eight narrow feathers with shafts under two rows of green coverts, finished on both faces; short notched tail with white corners resting on the petal behind; small dark feet that grip the flower's yellow cushion; six dished petals with notched ends and veins; a stem standing on four leaves. Cut: petals, leaf veins, lids. Mirror: wings, tail, face.",
               "hummingbird", ["humming bird"], ["garden"], [("Poultry", inflate(core, -.045, FLESH), .6), ("Feather", [grp("Bird", [*body, *sk, white, throat]), *rub, *bk, *cap, *two(wg), *tl, H("Lids", ec)], .6), ("Horn", [*feet, H("Bill", bill)], .45), ("Eyes", [H("Eyes", ey)], .10), ("Plant", pl, .7), ("Flower", fl, .7)],
               {"Poultry": "poultry", "Feather": FE, "Horn": "horn", "Eyes": "obsidian", "Plant": "plant", "Flower": "flower"}, .05)
    head_spot(AN+"hummingbird", "c02", HD((0, .086, -.010)), .29, .05, facing(ro))


# ================================================================ platypus (1 unit = 22 cm)
def platypus():
    C, C2, LT, SK, SK2, HN = "#8e6646", "#765238", "#c39d72", "#5d5f68", "#7a6f6c", "#39332f"
    core = [ball("body", [0, .315, -.14], [.780, .540, 1.16], C, rotate=[-2, 0, 0]), ball("shoulders", [0, .295, .30], [.640, .460, .62], C, blend=.14), ball("hips", [0, .285, -.50], [.620, .440, .56], C, blend=.14)]
    at, ro = (0, .315, .640), (3, 15, 0); HD = lambda p: V(at)+rot(ro)@V(p); H = lambda n, k: grp(n, k, at=R(at), rotate=list(ro))
    skull = [ball("skull", [0, .010, -.02], [.440, .345, .480], C), ball("muzzle", [0, -.020, .150], [.330, .215, .260], C, blend=.07), ball("cheek", [.110, -.050, .020], [.200, .200, .300], C, blend=.06, **m_)]
    legs, feet, claws = [], [], []
    # feet: broad webs with five toes, the front ones turned out, the hind ones pointing back
    for n, sg, hip, wr, a, sz in (("fl", 1, (.24, .27, .34), (.44, .085, .42), 34, 1.0), ("fr", -1, (.24, .27, .30), (.43, .085, .34), 42, 1.0), ("hl", 1, (.24, .26, -.50), (.42, .080, -.58), 118, .88), ("hr", -1, (.24, .26, -.46), (.43, .080, -.50), 108, .88)):
        h, w = V(sg*hip[0], *hip[1:]), V(sg*wr[0], *wr[1:]); legs.append(spl("leg"+n, [(*h, .165), (*((h+w)/2+V(0, .035, 0)), .125), (*w, .078)], C, .07)); k = []; cl = []
        for i, t in enumerate((-52, -26, 0, 26, 52)):
            l = (.235, .285, .300, .280, .225)[i]*sz; P = lambda s_, y: (l*s_*sn(t), y, l*s_*cs(t)); k += [spl(f"toe{i}", [(*P(.10, .055), .044), (*P(.55, .046), .037), (*P(.92, .034), .030)], SK2, .012)]; cl.append(spl(f"claw{i}", [(*P(.90, .040), .024), (*P(1.10, .042), .020), (*P(1.30, .016), .010)], HN))
        k = [ball("palm", [0, .046, .030], [.190, .092, .190], SK2), grp("web", [cyl("sheet", [0, .026, 0], .272*sz, .040, shade(SK2, .86), round=.2), S("prism", "sector", [0, 0, .20], [1.10, .40, 1], shade(SK2, .86), rotate=[-90, 0, 0], mode="intersect"), *[ball(f"scallop{i}", R([.292*sz*sn(t), .03, .292*sz*cs(t)]), [.100, .2, .100], shade(SK2, .86), mode="sub", blend=.015) for i, t in enumerate((-39, -13, 13, 39))]]), *k]
        feet.append(grp("foot"+n, k, at=R([w[0], 0, w[2]]), rotate=[0, sg*a, 0])); claws.append(grp("claws"+n, cl, at=R([w[0], 0, w[2]]), rotate=[0, sg*a, 0]))
    # tail: a flat paddle, furrowed along its length
    TA = [spl("root", [(0, .300, -.66, .185), (0, .245, -.84, .115)], C, .10), ball("paddle", [0, .190, -1.080], [.440, .135, .720], C, rotate=[-7, 0, 0], blend=.07), ball("end", [0, .160, -1.270], [.360, .110, .300], C, rotate=[-7, 0, 0], blend=.05)]
    body = [*core, *TA, *legs]; sk = flat(skull, at, ro, 1); sk[0]["blend"] = .12; F = B.Hide([*body, *sk])
    fur_ = [line(f"furrow{i}", F, over, [(x*.55, -.86), (x, -1.08), (x*.80, -1.33)], .013, C2, .012, 7) for i, x in enumerate((0, .070, -.070, .140, -.140))]+[line(f"notch{i}", F, over, [(sg*.205, z), (sg*.150, z+.075)], .012, C2, .011, 5) for i, (sg, z) in enumerate(((1, -1.18), (-1, -1.14), (1, -1.02), (-1, -.99)))]
    tuft = []
    for sg, q in ((1, "L"), (-1, "R")):
        v = side(sg); tuft += soft("flank"+q, F, v, [(z, y, -.32, -.08) for z, y in ((.30, .40), (.06, .42), (-.20, .42), (-.44, .39), (.18, .27), (-.08, .26), (-.32, .25))], .066, C, .22, .9)
        tuft += soft("rump"+q, F, over, [(sg*x, z, sg*.02, -.33) for x, z in ((.11, .36), (.22, .14), (.09, .02), (.23, -.22), (.10, -.36), (.18, -.54))], .064, C, .22, .9)
    pale = patches("pale", [core[0], core[1], *sk], [ball("belly", [0, .06, -.02], [.80, .24, 1.2], LT), ball("chest", R(HD((0, -.17, -.02))), [.46, .20, .52], LT)], LT, .006, blend=.05)
    # bill: a leathery board, widest near its rounded end, with a flap that folds back over the brow
    bl = [grp("upper", [plate("board", (0, -.012, .150), (0, -.10, 1), (0, 1, .10), .400, .500, .090, SK, round=.8), ball("crown", [0, .010, .230], [.300, .130, .420], SK, blend=.05), *[ball(f"waist{i}", [sg*.300, -.02, .260], [.260, .4, .420], SK, mode="sub", blend=.04) for i, sg in enumerate((1, -1))]]),
          grp("lower", [plate("jaw", (0, -.072, .150), (0, -.10, 1), (0, 1, .10), .340, .440, .066, shade(SK, 1.28), round=.8), *[ball(f"waist{i}", [sg*.290, -.08, .260], [.280, .4, .420], shade(SK, 1.28), mode="sub", blend=.04) for i, sg in enumerate((1, -1))]]),
          ball("flap", [0, .050, .218], [.330, .190, .100], shade(SK, 1.12), rotate=[-40, 0, 0]), ball("nostril", [.036, .030, .525], [.024, .060, .034], "#2c2c31", mode="sub", rotate=[8, 20, 0], **m_)]
    ec, ey = eye_pair(B.Hide(skull), (.115, .092, .060), 58, 26, .036, .033, .030, 0, "#4a3020", C, "#2e2019", (.82, .82), .004, face=.2); lids(ec, shade(C, 1.10)); hs = B.Hide(skull)
    light = [B.spot(f"fleck{i}", hs, look((sg*.095, .060, .030), sg*76, 8), (0, -.030), (.075, .040), LT, .006) for i, sg in enumerate((1, -1))]
    animal_out(AN+"platypus", "c02", "Platypus standing low on its short legs, its head a little turned. Drawn in units of 22 cm inside a shrunk group. Mass: long flattened barrel of a body, broad head without a neck, thick short legs spread to the sides, flat paddle tail. Added: soft clumps of dense fur on flanks and back, a paler underside and fleck below the eye; leathery bill in two halves, narrow at its root and broad at its round end, with a flap folded back at the brow and two nostrils on top; webbed feet with five toes and claws, the front ones larger, the hind ones turned back. Cut: long furrows and notches of the tail, the webs' hollow edges, nostrils, lids. Mirror: face; the legs stand apart.",
               "platypus", ["duckbill"], ["forest"], [("Meat", inflate(core, -.050, FLESH), .6), ("Fur_brown", [*body, *sk, *fur_, *tuft, pale, H("Face", [*ec, *light])], .9), ("Skin_bill_feet", [H("Bill", bl), *feet], .5), ("Horn_claws", claws, .45), ("Eyes", [H("Eyes", ey)], .10)],
               {"Meat": "meat", "Fur_brown": {"material": "fur", "hollow": True}, "Skin_bill_feet": "skin", "Horn_claws": "horn", "Eyes": "obsidian"}, .22)
    head_spot(AN+"platypus", "c02", HD((0, .140, -.010)), .36, .22, facing(ro))


ALL = dict(penguin=penguin, rooster=rooster, peacock=peacock, flamingo=flamingo, ostrich=ostrich, canary=canary, hummingbird=hummingbird, platypus=platypus)
if __name__ == "__main__":
    for n in sys.argv[1:] or ALL: ALL[n](); print(n)
