"""REDO 45: goose, turkey, pigeon, eagle, chick, seal, camel, butterfly.
Usage: python tools/designs/redo45.py [name ...]   (writes the candidate; no name: all)
Birds: feathers from redo13 (`plume`, `plate`); `edged` gives each a pale or dark border that shows past its tip, `fan` lays feathers side by side from one root."""
import math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, lin, rad, lathe, L
from people import rod, basis, spl, unit, V, SDF, save, T, put, bigger, Coat, Tube, lens, skirt
from he01 import rot, euler, R, curve
import beasts as B
from he16 import fine
from he04 import inflate
from animal_kit import patches, patch
from redo07 import animal_out, flat, flip, soft
from redo13 import plate, plume, leg_bird
from redo18 import eye_pair
from redo30 import head_spot, line, cuts, facing, locks, fin
m_ = dict(mirror="x")
side, front, back, over, look, wrap, tone, shade = B.side, B.front, B.back, B.over, B.look, B.wrap, B.tone, B.shade
AN = "everyday/props/animals/"
FE = {"material": "feather", "hollow": True}
def edged(n, F, rays, flow, w, l, t, c, edge, tilt=7, sink=.5, by=.10, **k):
    """Feathers with a border: a wider, longer one of colour `edge` under each."""
    g = lambda q, f: [x*f for x in q] if isinstance(q, list) else q*f
    return plume(n+"_edge", F, rays, flow, g(w, 1+by), g(l, 1+by*.7), t*.8, edge, tilt, sink+.10, **k)+plume(n, F, rays, flow, g(w, 1-by*.4), l, t, c, tilt, sink, **k)
def two(shapes): return [{**x, **m_} for x in shapes]
def alt(c, m, a=1.0, b=.90): return [shade(c, (a, b)[i % 2]) for i in range(m)]


# ================================================================ goose (1 unit = 40 cm)
def web_foot(n, hock, ankle, r, ln, spread, c, cw, claw, turn=0):
    """Shank with scales, three toes with a web between them whose front edge is hollow, a small hind toe."""
    k, h = leg_bird(n, hock, ankle, r, [(ln*.93, spread+turn), (ln, turn), (ln*.93, turn-spread)], c, claw, 7, .30, .74, 0, .70); o = R([ankle[0], 0, ankle[2]]); q = math.radians(spread/2)
    web = [box("sheet", [0, .030, ln*.47], [ln*1.02, .036, ln*.94], cw), cyl("front", [0, .03, 0], ln*.93, .2, cw, mode="intersect"), *[box(f"edge{i}", R([.5*math.cos(math.radians(a)), .03, -.5*math.sin(math.radians(a))]), [1, .2, 1], cw, rotate=[0, a, 0], mode="intersect") for i, a in enumerate((180+spread, -spread))]]
    web += [cyl(f"scallop{i}", R([ln*1.12*math.sin(s*q), 0, ln*1.12*math.cos(s*q)]), ln*.27, .2, cw, mode="sub", blend=.02) for i, s in enumerate((1, -1))]
    return [grp(n+"_web", web, at=o, rotate=[0, turn, 0])]+k, h
def goose():
    W, G, GD, PALE, OR, ORD = "#eeebe3", "#8b8880", "#68655f", "#d9d5ca", "#ee8424", "#d96f18"
    core = [ball("body", [0, .86, -.08], [.76, .74, 1.36], W, rotate=[4, 0, 0]), ball("breast", [0, .88, .30], [.66, .66, .68], W, blend=.12), ball("paunch", [0, .73, -.20], [.60, .52, .84], W, blend=.12)]
    neck = [spl("neck", [(0, .98, .38, .285), (0, 1.20, .575, .190), (0, 1.50, .625, .132), (0, 1.78, .575, .108), (0, 1.95, .585, .104)], W, .14)]
    rear = [spl("rump", [(0, .93, -.46, .27), (0, .97, -.74, .170), (0, 1.00, -.92, .090)], W, .12)]
    th = [spl(f"thigh{q}", [(sg*.19, .70, -.06+dz*.4, .20), (sg*.18, .50, -.04+dz*.7, .115), (sg*.175, .395, -.03+dz, .066)], W, .07) for q, sg, dz in (("L", 1, .06), ("R", -1, -.06))]
    at, ro = (0, 1.995, .640), (6, 14, 0)
    skull = [ball("skull", [0, .005, .0], [.205, .215, .290], W, rotate=[8, 0, 0]), ball("cheek", [0, -.030, .045], [.190, .160, .220], W, blend=.03)]
    body = [*core, *neck, *rear, *th]; sk = flat(skull, at, ro, 1); sk[0]["blend"] = .05; F = B.Hide([*body, *sk])
    path = [(0, .98, .38), (0, 1.20, .575), (0, 1.50, .625), (0, 1.78, .575), (0, 1.95, .585)]; nw = wrap(path, up=(0, 0, 1))
    # hood: grey head and upper neck, its border in points; furrows run down the neck and lean a little
    RISE = .014; hood = patches("hood", [neck[0], *sk], [ball("top", [0, 1.955, .625], [.44, .64, .62], G), *[ball(f"p{i}", R([.112*math.sin(a), 1.60-.03*(i % 2), .605+.112*math.cos(a)]), [.075, .34, .075], G, blend=.02) for i, a in enumerate(2*math.pi*j/9 for j in range(9))]], G, RISE, blend=.03)
    FH = B.Hide(inflate([neck[0], *sk], RISE, G)); fur = lambda n, f, t0, t1, m, c, sh, w: [B.groove(f"{n}{i}", f, nw, [(t0+.02*(i % 3), a), (t0*.65+t1*.35, a+9), (t0*.3+t1*.7, a+16), (t1-.025*((i+1) % 3), a+20)], [w*.6, w, w, w*.5], c, w*.62, blend=.010) for i, a in enumerate(sh+360*j/m for j in range(m))]
    hood = grp("Hood", [hood, *fur("furrow", FH, .60, .87, 11, shade(G, .80), 8, .0125)]); white_f = fur("furrow", F, .20, .56, 13, shade(W, .82), 0, .015)
    # wing: folded along the flank, tips crossing over the rump
    wing = [ball("wing", [.300, .945, -.14], [.20, .46, 1.02], G, rotate=[3, -6, 10], blend=.03)]; Fw = B.Hide([*body, *two(wing)]); s1 = side(1); fl = lambda up, x=-.10: V(x, up, -1); fw = []
    fw += plume("primary", Fw, [s1(-.42, y) for y in (.930, .975, 1.020)], [fl(.10, -.20), fl(.12, -.20), fl(.13, -.20)], .130, [.74, .70, .64], .036, [shade(GD, .72), shade(GD, .84), shade(GD, .72)], 0, .05)
    fw += edged("secondary", Fw, [s1(-.36, y) for y in (.815, .885, .955, 1.025)], [fl(.16), fl(.14), fl(.11), fl(.08)], .125, [.42, .45, .45, .42], .036, alt(GD, 4), PALE, 2, .1)
    fw += edged("greater", Fw, [s1(z, y) for z, y in ((-.10, .770), (-.12, .865), (-.13, .960), (-.13, 1.055))], fl(.12), .145, .34, .034, alt(G, 4, .92, .84), PALE, 5, .4)
    fw += edged("median", Fw, [s1(z, y) for z, y in ((.10, .800), (.09, .900), (.08, 1.000))], fl(.10), .150, .27, .032, alt(G, 3, 1.02, .94), PALE, 7, .5)
    fw += edged("lesser", Fw, [s1(z, y) for z, y in ((.255, .850), (.250, .950))], fl(.06), .145, .23, .030, alt(G, 2, 1.08, 1.0), PALE, 8, .55)
    # saddle, flanks, rump, tail
    pad = patches("saddle", [*core, rear[0]], [ball("back", [0, 1.20, -.22], [.74, .42, .86], G), *[ball(f"p{i}", R([x, 1.17, z]), [.14, .30, .16], G, blend=.03) for i, (x, z) in enumerate(((0, .21), (.15, .17), (-.15, .17), (.27, .06), (-.27, .06), (.10, -.64), (-.10, -.64), (0, -.68)))]], G, .010, blend=.03)
    sd = edged("mantle", F, [over(x, z) for x, z in ((0, .06), (.13, -.02), (-.13, -.02), (0, -.16), (.14, -.24), (-.14, -.24), (0, -.38))], [(x*.4, 0, -1) for x in (0, 1, -1, 0, .6, -.6, 0)], .17, .30, .030, alt(G, 7, 1.02, .94), PALE, 5, .40)
    fw += edged("scapular", Fw, [over(x, z) for x, z in ((.245, .17), (.27, .02), (.255, -.15), (.235, -.33))], [V(.05, 0, -1), V(0, 0, -1), V(-.08, 0, -1), V(-.12, 0, -1)], .18, .30, .030, alt(G, 4, .98, 1.06), PALE, 5, .40)
    fw += [ball("bend", [.300, .880, .200], [.150, .330, .280], G, rotate=[12, 14, 8], blend=.03)]
    fk = [x for sg in (1, -1) for x in edged(f"flank{sg}_", F, [side(sg)(z, y) for z, y in ((.13, .725), (-.03, .700), (-.20, .695), (-.37, .715))], (0, .06, -1), .15, .25, .030, alt(G, 4, 1.04, .96), PALE, 2.5, .7)]
    tl = [plate(f"tail{i}", (x, .985+y, -.76), (sx, .16, -1), (nx, 1, .16), .135, ln, .032, c, **({} if i == 0 else m_)) for i, (x, y, sx, nx, ln, c) in enumerate(((0, .020, 0, 0, .46, GD), (.045, .004, .10, .12, .45, shade(GD, .88)), (.085, -.016, .20, .26, .42, GD), (.115, -.042, .31, .42, .37, W)))]
    tl += [plate("cover", (0, 1.050, -.62), (0, .02, -1), (0, 1, .02), .19, .34, .032, W), plate("cover_side", (.095, 1.025, -.60), (.10, .02, -1), (.45, 1, 0), .16, .33, .032, W, **m_)]
    # head
    hF = B.Hide(inflate(skull, RISE, G)); ec, ey = eye_pair(hF, (.08, .030, .045), 72, 6, .034, .029, .027, 0, "#3a2414", G, OR, (.80, .80), .003, face=.25); H = lambda n, k: grp(n, k, at=R(at), rotate=list(ro))
    for g in ec: g["children"][0]["color"] = shade(G, 1.1)
    bill = [grp("upper", [spl("ridge", [(0, .016, .100, .074), (0, .006, .185, .058), (0, -.016, .270, .046), (0, -.026, .315, .044)], OR), box("gape", [0, -.200, .20], [1, .30, 1], OR, mode="sub", rotate=[7, 0, 0])]),
            grp("lower", [spl("jaw", [(0, -.024, .100, .056), (0, -.034, .190, .048), (0, -.052, .272, .038)], ORD), box("gape", [0, .104, .20], [1, .30, 1], ORD, mode="sub", rotate=[7, 0, 0])]),
            ball("nail", [0, -.012, .342], [.058, .054, .050], "#f3ddb4"), ball("nostril", [.056, .030, .190], [.030, .018, .050], "#8a4310", mode="sub", rotate=[12, 0, 0], **m_), ball("tongue_line", [0, -.044, .185], [.082, .024, .20], "#8a4310", rotate=[7, 0, 0])]
    legs, claws = [], []
    for q, sg, dz in (("L", 1, .06), ("R", -1, -.06)):
        a, b = web_foot("leg"+q, (sg*.175, .390, -.03+dz), (sg*.180, .095, .04+dz), .042, .30, 31, OR, shade(OR, .90), "#8a4f1e", sg*8); legs += a; claws += b
    animal_out(AN+"goose", "c02", "Farm goose with a grey hood and saddle standing upright and alert, its head a little turned. Drawn in units of 40 cm inside a shrunk group. Mass: heavy boat-shaped body with a deep breast and paunch, long neck in one curve, wedge head. Cut: furrows down the neck, the gape between the two halves of the bill, nostrils, lids, the hollow front edge of the webs. Added: grey hood as a proud patch with a pointed border; feathers with pale borders laid like roof tiles (saddle, flanks, three rows of coverts, secondaries), long dark primaries over the rump, a short fanned tail; scaled orange shanks and webbed feet. Mirror: wings, tail, face.",
               "goose", ["gander", "gosling"], ["farm"], [("Poultry", inflate(core, -.055, "#e2a894"), .6), ("Feather_white", [grp("Body", [*body, *sk, *white_f]), *[x for x in tl if x["color"][1] in "ed"]], .85), ("Feather_grey", [hood, pad, *two(wing), *two(fw), *sd, *fk, *[x for x in tl if x["color"][1] not in "ed"], H("Lids", ec)], .85), ("Horn", [*legs, *claws, H("Bill", bill)], .45), ("Eyes", [H("Eyes", ey)], .10)],
               {"Poultry": "poultry", "Feather_white": FE, "Feather_grey": FE, "Horn": "horn", "Eyes": "obsidian"}, .4)
    head_spot(AN+"goose", "c02", V(at)+rot(ro)@V(0, .058, -.045), .225, .4, facing(ro))


# ================================================================ turkey (1 unit = 40 cm)
def turkey():
    C, B1, B2, DK, CR, RED, BL, LG = "#8a663e", "#b38142", "#9c874c", "#3d2f26", "#e6cfa6", "#cf2b22", "#8fa9bd", "#c98f74"
    core = [ball("body", [0, 1.02, -.04], [.94, .94, 1.20], C, rotate=[-14, 0, 0]), ball("breast", [0, 1.06, .26], [.86, .88, .80], C, blend=.14)]
    neck = [spl("neck", [(0, 1.20, .36, .33), (0, 1.42, .52, .190), (0, 1.55, .575, .118)], C, .14)]
    rear = [ball("rump", [0, 1.08, -.46], [.62, .66, .52], C, blend=.14), ball("fluff", [0, .74, -.30], [.62, .50, .66], C, blend=.14)]
    th = [spl(f"thigh{q}", [(sg*.24, .84, .00+dz*.4, .24), (sg*.215, .62, -.02+dz*.7, .140), (sg*.205, .47, -.05+dz, .072)], C, .08) for q, sg, dz in (("L", 1, .06), ("R", -1, -.06))]
    body = [*core, *neck, *rear, *th]; F = B.Hide(body)
    # breast and flanks: broad round feathers with dark borders
    br = []
    for j, (y, xs) in enumerate(((1.36, (-.13, .13)), (1.24, (-.27, 0, .27)), (1.09, (-.33, -.115, .115, .33)), (.93, (-.26, 0, .26)), (.78, (-.14, .14)))):
        br += edged(f"breast{j}_", F, [front(x, y) for x in xs], [(x*.75, -1, -.1) for x in xs], .275, .29, .032, [(B1, B2)[(i+j) % 2] for i in range(len(xs))], DK, 7, .5, by=.13)
    for sg in (1, -1):
        v = side(sg); br += edged(f"flank{sg}_", F, [v(z, y) for z, y in ((.26, .80), (.06, .735), (-.16, .72), (-.36, .76))], (0, -.45, -.9), .25, .30, .032, [B2, B1, B2, B1], DK, 6, .5, by=.13)
        br += plume(f"leg{sg}_", F, [v(z+.06*sg, y) for z, y in ((.10, .62), (-.07, .62))], (0, -1, -.15), .17, .19, .030, [C, shade(C, .88)], 7, .6)
        br += edged(f"side{sg}_", F, [v(z, y) for z, y in ((.30, 1.02), (.33, 1.19), (.20, 1.30))], [(0, -.75, -.66), (0, -.65, -.75), (0, -.45, -.9)], .25, .30, .032, [B1, B2, B1], DK, 6, .5, by=.13)
    br += [x for j, (y, xs) in enumerate(((.92, (-.12, .12)), (.76, (-.2, 0, .2)), (.62, (-.1, .1)))) for x in plume(f"vent{j}_", F, [back(x, y) for x in xs], [(x*.8, -1, -.2) for x in xs], .22, .24, .030, alt(shade(C, 1.05), len(xs)), 6, .6)]
    # wings: three rows of coverts over barred flight feathers that hang low
    wing = [ball("wing", [.415, 1.08, -.13], [.22, .60, .94], C, rotate=[-16, -5, 8], blend=.03)]; Fw = B.Hide([*body, *two(wing)]); s1 = side(1); fl = lambda dn, x=-.06: V(x, -dn, -1)
    P, N = Fw.hits([s1(-.26, y) for y in (.815, .875, .935, .995)]); dirs = [fl(.62), fl(.54), fl(.46), fl(.38)]; ln = (.66, .66, .62, .56); quill = lambda c, w, t, l0=0: [plate(f"primary{i}", p-n*.01, d, n, w, l+l0, t, c) for i, (p, n, d, l) in enumerate(zip(P, N, dirs, ln))]
    m = unit(fl(.50, 0)); bars = grp("bars", [*quill(DK, .142, .058, .006), grp("cut", [box("bar", [0, 0, 0], [1.2, 1.2, .042], DK, repeat=lin(1, 1, 7, 0, 0, .098))], at=R(V(.45, .90, -.26)+m*.36), rotate=euler(basis((0, 1, 0)-m*m[1], m)), mode="intersect")])
    fw = [*quill("#ddd2bd", .150, .040), bars]
    fw += edged("secondary", Fw, [s1(-.24, y) for y in (1.05, 1.13, 1.21)], [fl(.30), fl(.22), fl(.14)], .165, [.44, .42, .38], .036, [shade(B1, .80), shade(B1, .92), shade(B1, .80)], CR, 3, .2)
    fw += edged("greater", Fw, [s1(z, y) for z, y in ((-.02, .85), (-.04, .97), (-.06, 1.09), (-.09, 1.21))], [fl(.42), fl(.36), fl(.30), fl(.2)], .185, .33, .034, [B1, shade(B1, .88)]*2, DK, 6, .5, by=.12)
    fw += edged("lesser", Fw, [s1(z, y) for z, y in ((.17, .93), (.17, 1.06), (.14, 1.19))], [fl(.40), fl(.32), fl(.24)], .195, .29, .032, [B2, shade(B2, 1.12), B2], DK, 7, .5, by=.12)
    fw += [ball("bend", [.375, 1.10, .245], [.17, .40, .30], C, rotate=[-10, 16, 6], blend=.03)]
    mn = edged("mantle", F, [over(x, z) for x, z in ((0, .26), (.18, .17), (-.18, .17), (0, .02), (.19, -.10), (-.19, -.10), (0, -.22))], [(x, 0, -1) for x in (0, .3, -.3, 0, .15, -.15, 0)], .25, .32, .032, [B2, B1, B1, B2, B1, B1, B2], DK, 6, .45, by=.12)
    mn += two(edged("scapular", Fw, [over(x, z) for x, z in ((.34, .10), (.36, -.10), (.33, -.30))], [V(.25, 0, -1), V(.05, 0, -1), V(-.05, 0, -1)], .26, .33, .034, [B2, B1, B2], DK, 5, .45, by=.12))
    # the fan: two rows of banded feathers, short dark ones before and behind
    fan = []; Q = lambda n, a, yaw, z, kids: grp(n, kids, at=[0, 0, z], rotate=[0, yaw, a])
    pl = lambda n, r0, r1, w, t, c: plate(n, (0, r0, 0), (0, 1, 0), (0, 0, 1), w, r1-r0, t, c); bd = lambda n, r0, r1, w, t, c: box(n, [0, (r0+r1)/2, 0], [w, r1-r0, t], c, round=.2)
    for i in range(15):
        a = -98+14*i; c = ("#94663c", "#a57446")[i % 2]; k = 1.10+.03*math.cos(math.radians(a))
        fan.append(Q(f"tail{i}", -a, 5, 0, [pl("tip", .55, k+.055, .278, .030, CR), pl("vane", .10, k, .262, .040, c), bd("band", k-.32, k-.155, .268, .050, DK), box("shaft", [0, k*.52, 0], [.020, k*.86, .056], shade(c, .72), round=.5)]))
    for i in range(12):
        a = -88+16*i; c = ("#7a5230", "#8a6038")[i % 2]; fan.append(Q(f"covert{i}", -a, 5, .055, [pl("tip", .30, .700, .235, .030, CR), pl("vane", .10, .655, .222, .042, c), bd("band", .42, .530, .228, .052, DK)]))
    for i in range(9): a = -84+21*i; fan.append(Q(f"front{i}", -a, 5, .100, [pl("vane", .05, .46, .20, .044, (DK, shade(DK, 1.35))[i % 2])]))
    for i in range(9): a = -84+21*i; fan.append(Q(f"behind{i}", -a, 5, -.050, [pl("vane", .05, .50, .22, .042, (C, shade(C, .86))[i % 2])]))
    fan = grp("Fan", fan, at=[0, 1.17, -.60], rotate=[-13, 0, 0])
    # bare neck and head, red wattles, a long snood beside the beak, the beard on the breast
    at, ro = (.0, 1.925, .665), (8, 16, 0); H = lambda n, k, **w: grp(n, k, at=R(at), rotate=list(ro), **w)
    skull = [ball("skull", [0, 0, 0], [.185, .195, .265], BL, rotate=[8, 0, 0]), ball("cheek", [0, -.035, .040], [.168, .145, .190], BL, blend=.03), ball("brow", [.045, .040, .060], [.080, .060, .130], BL, blend=.03, **m_)]
    bare = [spl("bare", [(0, 1.47, .555, .128), (0, 1.64, .615, .098), (0, 1.79, .625, .082), (0, 1.89, .650, .078)], BL)]; sk = flat(skull, at, ro, 1); sk[0]["blend"] = .04; FN = B.Hide([*bare, *sk])
    fv = lambda x, y: front(x, y); wat = [ball(f"wattle{i}", R(p), R(d), RED, rotate=list(r), blend=.022) for i, (p, d, r) in enumerate((((-.050, 1.520, .690), (.130, .150, .120), (10, 0, 14)), ((.058, 1.505, .688), (.125, .170, .125), (6, 0, -10)), ((.004, 1.445, .720), (.120, .150, .110), (0, 0, 4)), ((.098, 1.575, .625), (.095, .120, .125), (0, 20, -8)), ((-.096, 1.585, .628), (.090, .125, .120), (0, -20, 10)), ((.030, 1.612, .690), (.090, .105, .080), (12, 0, 20)), ((-.036, 1.645, .688), (.080, .095, .075), (12, 0, -18))))]
    wat += [B.muscle("dewlap", (.012, 1.86, .765), (.0, 1.665, .700), .040, .115, RED, .025)]
    folds = [B.groove(f"fold{i}", FN, wrap([(0, 1.47, .555), (0, 1.64, .615), (0, 1.79, .625), (0, 1.89, .650)], up=(0, 0, 1)), [(t, a), (t+.02, a+45), (t-.01, a+95)], [.010, .014, .009], shade(BL, .80), .010, blend=.008) for i, (t, a) in enumerate(((.46, 70), (.60, 95), (.73, 80), (.52, 205), (.66, 190), (.79, 215)))]
    ec, ey = eye_pair(B.Hide(skull), (.07, .028, .040), 72, 6, .031, .027, .025, 0, "#4a2c16", BL, "#3a4650", (.80, .80), .003, face=.25)
    for g in ec: g["children"][0]["color"] = shade(BL, 1.12)
    snood = [spl("snood", [(0, .070, .110, .030), (.018, .066, .165, .031), (.058, .010, .190, .028), (.066, -.075, .180, .026), (.064, -.150, .172, .017)], RED, .02)]
    beak = [spl("upper", [(0, .002, .105, .052), (0, -.002, .165, .037), (0, -.022, .215, .020), (0, -.045, .234, .011)], "#d9b98a"), spl("lower", [(0, -.040, .100, .036), (0, -.046, .150, .026), (0, -.050, .192, .012)], "#b8966a", .004), ball("nostril", [.032, .012, .158], [.016, .013, .028], "#5b4428", mode="sub", **m_)]
    beard = [spl(f"beard{i}", [(x*.4, 1.16, .660, .030), (x, 1.03, .735, .026), (x*1.7, .88, .745-.02*i, .020), (x*2.0, .78-.03*i, .735, .011)], ("#2e2722", "#443a32")[i % 2], .004) for i, x in enumerate((0, .030, -.030))]
    legs, claws = [], []
    for q, sg, dz in (("L", 1, .06), ("R", -1, -.06)):
        a, b = leg_bird("leg"+q, (sg*.205, .47, -.05+dz), (sg*.215, .10, .05+dz), .047, [(.31, sg*46), (.37, sg*6), (.31, sg*-34)], LG, "#6b4a3a", 8); legs += a; claws += b; claws.append(spl("spur"+q, [(sg*.20, .235, .0+dz, .026), (sg*.19, .245, -.075+dz, .017), (sg*.185, .275, -.115+dz, .010)], "#6b4a3a"))
    animal_out(AN+"turkey", "c02", "Bronze tom turkey standing with its tail fanned, the bare head turned a little. Drawn in units of 40 cm inside a shrunk group. Mass: deep round body with a high breast, tapering neck, folded wings hanging low. Added: broad bronze feathers with dark borders on breast, flanks and back; wing coverts over pale barred flight feathers; the fan of 15 long and 12 short feathers, each a board with a dark band and a pale tip, dark feathers at its root before and behind; bare blue-grey head and neck, lumpy red wattles, dewlap, a snood hanging beside the beak, a beard on the breast; scaled legs with spurs. Cut: folds of the neck, lids, nostrils. The bars are the flight feathers a second time, clipped by one repeated board. Mirror: wings.",
               "turkey", ["gobbler", "guajolote"], ["farm"], [("Poultry", inflate(core, -.060, "#e2a894"), .6), ("Feather", [*body, *two(wing), *two(fw), *br, *mn, *beard], .85), ("Feather_bronze_tail", [fan], .8), ("Skin", [grp("Bare", [*bare, *sk, *folds]), *wat, H("Face", [*ec, *snood])], .55), ("Horn", [*legs, *claws, H("Beak", beak)], .45), ("Eyes", [H("Eyes", ey)], .10)],
               {"Poultry": "poultry", "Feather": FE, "Feather_bronze_tail": {"material": "feather"}, "Skin": "skin", "Horn": "horn", "Eyes": "obsidian"}, .4)
    head_spot(AN+"turkey", "c02", V(at)+rot(ro)@V(0, .062, -.045), .19, .4, facing(ro))


# ================================================================ pigeon (1 unit = 20 cm)
def pigeon():
    C, HD, PA, DK, GR, PU, PK = "#8d99ab", "#66738b", "#b9c2ce", "#2f343d", "#36936f", "#8c5a9e", "#dc7480"
    core = [ball("body", [0, .70, -.06], [.74, .72, 1.12], C, rotate=[-27, 0, 0]), ball("breast", [0, .76, .17], [.72, .72, .64], C, blend=.12)]
    neck = [spl("neck", [(0, .92, .20, .285), (0, 1.09, .305, .205), (0, 1.22, .345, .160), (0, 1.31, .365, .145)], C, .13)]
    rear = [spl("rump", [(0, .64, -.34, .25), (0, .54, -.62, .150), (0, .50, -.76, .085)], C, .12), ball("vent", [0, .46, -.20], [.44, .32, .60], C, rotate=[-14, 0, 0], blend=.10)]
    th = [spl(f"thigh{q}", [(sg*.16, .50, .02+dz*.4, .150), (sg*.155, .36, -.02+dz*.7, .085), (sg*.15, .29, -.035+dz, .046)], C, .06) for q, sg, dz in (("L", 1, .04), ("R", -1, -.04))]
    at, ro = (0, 1.365, .395), (2, 15, 0)
    skull = [ball("skull", [0, 0, 0], [.268, .272, .320], C, rotate=[6, 0, 0]), ball("face", [0, -.020, .080], [.205, .200, .220], C, blend=.04)]
    body = [*core, *neck, *rear, *th]; sk = flat(skull, at, ro, 1); sk[0]["blend"] = .05; F = B.Hide([*body, *sk])
    # head and neck: a dark hood, then a green and a purple band; the feather ends make the borders
    ax = unit(V(0, 1.22, .345)-V(0, .92, .20)); M = basis(ax, (0, 0, 1)); under = [*core, *neck]
    def band(n, y0, r, h, c, rise, m, w, l, skin):
        """A band round the neck: a disc `h` high from y0 up along the neck, with m round feather ends hanging from it."""
        o = V(0, .92, .20)+ax*y0; k = [cyl("disc", [0, h/2, 0], r+.10, h, c)]
        k += [ball(f"end{i}", R([r*math.sin(a), .012*(-1)**i, r*math.cos(a)]), [w, l, w*1.3], c, blend=.012, rotate=[0, math.degrees(a), 0]) for i, a in enumerate(2*math.pi*(j+.5)/m for j in range(m))]
        return grp(n, [grp("spots", k, at=R(o), rotate=euler(M)), grp("skin", inflate(skin, rise, c), mode="intersect")])
    purple = band("purple", .040, .300, .18, PU, .010, 11, .180, .160, under); green = band("green", .175, .220, .15, GR, .018, 10, .140, .130, under)
    hood = band("hood", .315, .160, .34, HD, .026, 9, .110, .110, [neck[0], *sk]); FH = B.Hide(inflate([neck[0], *sk], .026, HD))
    # wings: pale shield, two dark bars, dark long flight feathers crossed over the rump
    wing = [ball("wing", [.285, .765, -.120], [.20, .47, .88], PA, rotate=[-25, -8, 14], blend=.06)]; Fw = B.Hide([*body, *two(wing)]); s1 = side(1); dn = lambda k, x=-.14: V(x, -k, -1); fw = []
    fw += plume("primary", Fw, [s1(-.36, y) for y in (.545, .590, .635)], [dn(.24, -.22), dn(.29, -.22), dn(.34, -.22)], .105, [.62, .60, .55], .028, [shade(DK, 1.5), DK, shade(DK, 1.5)], -1, .1)
    fw += plume("secondary", Fw, [s1(-.32, y) for y in (.665, .720, .775)], [dn(.40), dn(.46), dn(.50)], .120, [.40, .36, .32], .030, alt(shade(C, .82), 3), 2, .1)
    def tipped(n, rays, k, w, l, bar, c, tilt, sk): return plume(n+"_bar", Fw, rays, dn(k), w*1.02, l+bar, .026, DK, tilt, sk+.10)+plume(n, Fw, rays, dn(k), w, l, .030, c, tilt, sk)
    fw += tipped("greater", [s1(z, y) for z, y in ((-.075, .545), (-.095, .635), (-.120, .725), (-.155, .810))], .44, .125, .27, .062, [PA, shade(PA, .93)]*2, 3.5, .40)
    fw += tipped("median", [s1(z, y) for z, y in ((.090, .600), (.070, .695), (.045, .790), (.005, .880))], .44, .130, .25, .058, [shade(PA, .95), PA]*2, 7.5, .15)
    fw += plume("lesser", Fw, [s1(z, y) for z, y in ((.215, .690), (.195, .790), (.160, .885))], dn(.44), .140, .22, .030, [PA, shade(PA, .94), PA], 9, .2)
    fw += plume("scapular", Fw, [back(x, y) for x, y in ((.235, .985), (.225, .895), (.235, .800), (.235, .705))], [V(-.05, -.7, -.7)]*4, .165, .25, .030, [shade(PA, .96), PA, shade(PA, .93), PA], 5, .35)
    fw += [ball("bend", [.300, .800, .170], [.150, .330, .220], PA, rotate=[-22, 16, 10], blend=.03)]
    mn = plume("mantle", F, [back(x, y) for x, y in ((0, 1.00), (-.115, .955), (.115, .955), (0, .89), (-.115, .82), (.115, .82), (0, .755))], (0, -.75, -.66), .180, .25, .026, alt(shade(PA, .96), 7, 1, .93), 6, .5)
    # tail: a closed fan with a dark end
    tl = []
    for i, (x, y, sx, nx, ln) in enumerate(((0, .020, 0, 0, .50), (.034, .004, .045, .12, .50), (.064, -.014, .095, .26, .48), (.090, -.036, .15, .40, .45))):
        p, d, n = (x, .560+y, -.54), (sx, -.22, -1), (nx, 1, -.22); g = {} if i == 0 else m_; tl += [plate(f"tail_end{i}", p, d, n, .132, ln+.085, .024, DK, **g), plate(f"tail{i}", p, d, n, .128, ln, .034, shade(C, (.90, .80)[i % 2]), **g)]
    tl += [plate("cover", (0, .640, -.44), (0, -.30, -1), (0, 1, -.3), .17, .32, .030, C), plate("cover_side", (.075, .610, -.44), (.06, -.30, -1), (.5, 1, -.3), .15, .29, .030, shade(C, .92), **m_)]
    # head
    hF = B.Hide(inflate(skull, .026, HD)); ec, ey = eye_pair(hF, (.09, .035, .060), 74, 5, .040, .035, .033, 0, "#e8742a", HD, "#c9b9b4", (.56, .56), .002, face=.25); H = lambda n, k: grp(n, k, at=R(at), rotate=list(ro))
    bill = [spl("upper", [(0, -.022, .165, .042), (0, -.026, .245, .032), (0, -.042, .305, .022), (0, -.066, .330, .010)], "#4a4648"), spl("lower", [(0, -.060, .165, .032), (0, -.066, .235, .023), (0, -.070, .292, .011)], "#5a5557", .003), ball("nostril", [.030, -.016, .235], [.014, .014, .034], "#15100d", mode="sub", **m_)]
    cere = [B.muscle("cere", (.017, .018, .180), (.015, -.002, .242), .034, .036, "#e9e6e1", .006, **m_)]
    legs, claws = [], []
    for q, sg, dz in (("L", 1, .04), ("R", -1, -.04)):
        a, b = leg_bird("leg"+q, (sg*.15, .290, -.035+dz), (sg*.155, .068, .035+dz), .032, [(.205, sg*42), (.245, sg*4), (.205, sg*-34)], PK, "#4a3a3c", 6, .62, .82, 0, .85); legs += a; claws += b
    animal_out(AN+"pigeon", "c02", "Town pigeon standing, its small head a little turned. Drawn in units of 20 cm inside a shrunk group. Mass: plump body leaning back with a full breast, short tapering neck, small round head. Added: dark hood, green band and purple band as three proud steps of the body's own surface with feather ends as borders; folded wings of pale feathers in rows, two of them with a dark end so that two bars cross the wing; dark long flight feathers over the rump, tail with a dark end; short bill with a white cere; scaled pink legs, jointed toes with claws. Cut: lids, nostrils. Mirror: wings, tail, face.",
               "pigeon", ["dove"], ["town"], [("Poultry", inflate(core, -.050, "#e2a894"), .6), ("Feather", [*body, *sk, *two(wing), *two(fw), *mn, *tl], .85), ("Feather_neck", [purple, green, hood, H("Lids", ec)], .6), ("Horn", [*legs, *claws, H("Bill", [*bill, *cere])], .45), ("Eyes", [H("Eyes", ey)], .10)],
               {"Poultry": "poultry", "Feather": FE, "Feather_neck": FE, "Horn": "horn", "Eyes": "obsidian"}, .2)
    head_spot(AN+"pigeon", "c02", V(at)+rot(ro)@V(0, .082, -.010), .31, .2, facing(ro))


# ================================================================ eagle (1 unit = 40 cm, the rock's top is y 0 until all is lifted by UP)
def talons(n, ankle, toes, r, tr, c, back=.62):
    """Strong hooked claws at the ends of leg_bird's toes."""
    o = V(ankle[0], 0, ankle[2]); out = []; q = r*tr
    for i, (ln, an) in enumerate([*toes, (toes[1][0]*back, 180)]):
        d = V(math.sin(math.radians(an)), 0, math.cos(math.radians(an))); P = lambda s_, y: R([*(o+d*(ln+s_)+V(0, y, 0))]); l = .115*(1 if i != 3 else 1.15)
        out.append(spl(f"{n}{i}", [(*P(-.035, q*.95), q*.80), (*P(l*.30, q*1.45), q*.74), (*P(l*.78, q*1.05), q*.52), (*P(l*1.02, q*.25), q*.22)], c, 0))
    return out
def eagle():
    C, B1, B2, DK, LT, W, YE, UP = "#73502f", "#83603a", "#74502f", "#4d3623", "#a98457", "#f0ede5", "#f0b32a", .44
    core = [ball("body", [0, .84, -.10], [.70, .72, 1.12], C, rotate=[-60, 0, 0]), ball("breast", [0, .97, .08], [.70, .72, .58], C, blend=.12)]
    neck = [spl("neck", [(0, 1.14, .02, .32), (0, 1.34, .13, .235), (0, 1.48, .185, .195)], C, .12)]
    rear = [spl("rump", [(0, .62, -.24, .25), (0, .46, -.44, .155), (0, .39, -.54, .095)], C, .12)]
    th = [spl(f"thigh{q}", [(sg*.19, .72, .04+dz*.4, .225), (sg*.195, .46, .07+dz*.7, .165), (sg*.19, .25, .03+dz, .092)], C, .07) for q, sg, dz in (("L", 1, .05), ("R", -1, -.05))]
    at, ro = (0, 1.590, .235), (3, 18, 0)
    skull = [ball("skull", [0, 0, -.010], [.285, .275, .370], C), ball("face", [0, -.020, .095], [.215, .215, .230], C, blend=.04), ball("nape", [0, -.075, -.095], [.300, .300, .300], C, blend=.06)]
    body = [*core, *neck, *rear, *th]; sk = flat(skull, at, ro, 1); sk[0]["blend"] = .06; F = B.Hide([*body, *sk]); RISE = .014
    hood = patches("hood", [*core, neck[0], *sk], [ball("top", [0, 1.52, .17], [.90, .74, .92], W)], W, RISE); FH = B.Hide(inflate([*core, neck[0], *sk], RISE, W))
    nw = wrap([(0, 1.14, .02), (0, 1.34, .13), (0, 1.48, .185), (0, 1.60, .22)], up=(0, 0, 1)); hk = []
    for j, (t, m, ln, w) in enumerate(((.35, 16, .215, .135), (.50, 14, .23, .118), (.67, 12, .19, .100))):
        hk += plume(f"hackle{j}_", FH, [nw(t, 360*(i+.5*(j % 2))/m) for i in range(m)], (0, -1, -.04), w, [ln*(1, .86, 1.10)[i % 3] for i in range(m)], .026, [shade(W, (1, .93, .97)[(i+j) % 3]) for i in range(m)], (5, 4, 6)[j], .45, bevel=1)
    # wings: long, hanging down the sides; s runs from the shoulder to the tip, t to the front edge
    al, pe = V(-.53, -.85), V(.85, -.53); wp = lambda s_, t: tuple(V(.02, 1.20)+al*s_+pe*t); s1 = side(1); fd = lambda k=0, x=-.05: V(x, *(al+pe*k)[::-1])
    wing = [ball("wing", [.325, .775, -.245], [.22, .48, 1.14], C, rotate=[-58, 0, 0], blend=.03)]; Fw = B.Hide([*body, *two(wing)]); fw = []
    fw += plume("primary", Fw, [s1(*wp(.58, t)) for t in (.09, .03, -.03, -.09)], [fd(k, -.22) for k in (-.10, -.07, -.04, -.01)], .125, [.66, .66, .62, .56], .034, [DK, shade(DK, .80), DK, shade(DK, .80)], 0, .05)
    fw += edged("secondary", Fw, [s1(*wp(.48, t)) for t in (.13, .045, -.04, -.125)], [fd(k) for k in (-.10, -.06, -.02, .02)], .125, [.40, .42, .42, .38], .034, [shade(B2, .82), shade(B2, .72)]*2, LT, 2, .15)
    fw += edged("greater", Fw, [s1(*wp(.27, t)) for t in (.155, .055, -.045, -.145)], [fd(k) for k in (-.12, -.05, 0, .05)], .145, .32, .032, [B2, shade(B2, .88)]*2, LT, 5, .35)
    fw += edged("median", Fw, [s1(*wp(.115, t)) for t in (.150, .035, -.080)], [fd(k) for k in (-.12, -.05, .02)], .155, .27, .032, [B1, shade(B1, .90), B1], LT, 7, .30)
    fw += edged("lesser", Fw, [s1(*wp(-.01, t)) for t in (.090, -.030)], [fd(k) for k in (-.10, 0)], .160, .24, .030, [shade(B1, 1.08), B1], LT, 8, .35)
    fw += [ball("bend", [.320, 1.075, .080], [.18, .34, .28], C, rotate=[-30, 14, 4], blend=.04)]
    bk = []
    for j, (y, xs) in enumerate(((1.22, (-.17, 0, .17)), (1.12, (-.11, .11)), (1.02, (-.23, 0, .23)), (.90, (-.12, .12)), (.78, (-.22, 0, .22)), (.65, (-.10, .10)))):
        bk += edged(f"back{j}_", F, [back(x, y) for x in xs], [(x*.1, -1, -.45) for x in xs], .200, .27, .030, alt(B1, len(xs), 1, .88), LT, 6, .4)
    bk += two(edged("scapular", Fw, [back(x, y) for x, y in ((.28, 1.13), (.315, 1.00), (.32, .86), (.315, .72), (.30, .58))], [V(0, -1, -.45)]*5, .17, .27, .030, [B2, B1, shade(B1, .88), B1, B2], LT, 5, .4))
    # breast and trousers in quiet broad feathers
    br = []
    for j, (y, xs) in enumerate(((.98, (-.28, -.10, .10, .28)), (.86, (-.20, 0, .20)), (.73, (-.10, .10)), (.62, (0,)))):
        br += plume(f"breast{j}_", F, [front(x, y) for x in xs], [(x*.5, -1, -.1) for x in xs], .195, .25, .028, alt(shade(B1, 1.08), len(xs), 1, .86), 7, .55)
    for sg, dz in ((1, .05), (-1, -.05)):
        br += plume(f"trouser{sg}_", F, [front(sg*x, y) for x, y in ((.12, .54), (.27, .54), (.195, .44))], (0, -1, -.08), .155, .21, .028, alt(B1, 3, 1.04, .88), 6, .6)
        br += plume(f"trouser_side{sg}_", F, [side(sg)(z+dz*.6, y) for z, y in ((.13, .56), (-.04, .56), (.05, .44))], (0, -1, -.10), .155, .21, .028, alt(B2, 3, 1.04, .90), 6, .6)
    br += [x for j, (y, xs) in enumerate(((.50, (-.18, .18)), (.42, (-.08, .08)))) for x in plume(f"vent{j}_", F, [back(x, y) for x in xs], (0, -1, -.6), .17, .20, .028, alt(B2, 2), 5, .6)]
    # tail: white, a closed wedge
    tl = []
    for i, (x, y, sx, nx, ln) in enumerate(((0, .015, 0, 0, .58), (.045, -.002, .09, .12, .57), (.085, -.022, .19, .26, .54), (.115, -.048, .30, .42, .48))):
        tl.append(plate(f"tail{i}", (x, .440+y, -.42), (sx, -.52, -1), (nx, 1, -.52), .150, ln, .036, shade(W, (1, .90)[i % 2]), **({} if i == 0 else m_)))
    cov = [plate("cover", (0, .520, -.36), (0, -.60, -1), (0, 1, -.6), .20, .30, .034, B1), plate("cover_side", (.10, .490, -.36), (.08, -.60, -1), (.45, 1, -.6), .17, .28, .034, B2, **m_)]
    # head: ridge of the brow, deep hooked beak
    hF = B.Hide(inflate(skull, RISE, W)); ec, ey = eye_pair(hF, (.10, .030, .080), 66, 4, .046, .034, .034, -6, "#f0c83e", W, "#4a3a28", (.60, .60), .004, face=.35); H = lambda n, k: grp(n, k, at=R(at), rotate=list(ro))
    brow = [spl("brow", [(.058, .046, .196, .018), (.088, .074, .152, .029), (.112, .092, .090, .028), (.126, .096, .030, .014)], W, .040, **m_)]
    hood = grp("Hood", [hood, *flat(brow, at, ro, 1)])
    beak = [grp("upper", [ball("root", [0, -.012, .170], [.140, .180, .190], YE), spl("hook", [(0, .006, .180, .074), (0, .004, .260, .066), (0, -.030, .335, .046), (0, -.090, .362, .026), (0, -.135, .352, .011)], YE, .03), box("gape", [0, -.180, .150], [1, .23, .330], YE, mode="sub", rotate=[5, 0, 0], blend=.004)]),
            spl("lower", [(0, -.074, .140, .044), (0, -.080, .225, .036), (0, -.088, .300, .016)], shade(YE, .86)), B.muscle("gape_edge", (.056, -.066, .120), (.046, -.066, .215), .020, .022, shade(YE, 1.05), .004, **m_), ball("nostril", [.062, .018, .232], [.024, .018, .036], "#7a5412", mode="sub", rotate=[20, 0, 0], **m_)]
    legs, claws = [], []
    for q, sg, dz in (("L", 1, .05), ("R", -1, -.05)):
        an, ts = (sg*.195, .085, .075+dz), [(.25, sg*46), (.30, sg*6), (.25, sg*-36)]
        a, _ = leg_bird("leg"+q, (sg*.19, .26, .03+dz), an, .056, ts, YE, YE, 4, .62, .84, .006, 1.0); legs += a; claws += talons("talon"+q, an, ts, .056, .84, "#2c2826")
    rock = B.boulder("Rock", (0, 0, 0), (1.22, .60, 1.06), "#8b8982", 14, 7, None, .012, "#9a978f"); rock["children"].insert(-1, box("stand", [0, UP+1-.006, 0], [4, 2, 4], "#a19e95", mode="sub", blend=.012)); rock["children"] += [box(f"crack{i}", p, d, "#6f6d67", mode="sub", rotate=a, blend=.006) for i, (p, d, a) in enumerate((([.30, .30, .46], [.018, .62, .16], [0, 14, 24]), ([-.36, .24, .40], [.018, .50, .16], [8, -30, -34])))]; rock["at"] = [0, 0, .02]
    up = lambda k: [grp("Bird", k, at=[0, UP, 0])]
    animal_out(AN+"eagle", "c02", "Bald eagle standing upright on a grey rock, its head turned a little, calm. Drawn in units of 40 cm inside a shrunk group. Mass: strong body leaning back, feathered legs like trousers, long wings hanging folded. Added: white hood as a proud patch, three rows of slender hackles whose ends hang over the brown breast; wing coverts with light borders in three rows, secondaries, long dark flight feathers; a white wedge tail; a heavy brow over pale yellow eyes, deep hooked beak; short scaled yellow legs, toes with hooked black talons. Cut: gape, nostrils, lids; the rock is a block cut by tilted planes, level on top, with two cracks. Mirror: wings, tail, face.",
               "eagle", ["bald eagle"], ["forest"], [("Poultry", up(inflate(core, -.055, "#e2a894")), .6), ("Feather", up([*body, *sk, *two(wing), *two(fw), *bk, *br, *cov]), .85), ("Feather_white", up([hood, *hk, *tl, H("Lids", ec)]), .85), ("Horn", up([*legs, *claws, H("Beak", beak)]), .4), ("Eyes", up([H("Eyes", ey)]), .10), ("Stone", [rock], .9)],
               {"Poultry": "poultry", "Feather": FE, "Feather_white": FE, "Horn": "horn", "Eyes": "obsidian", "Stone": "stone"}, .4)
    head_spot(AN+"eagle", "c02", V(at)+V(0, UP, 0)+rot(ro)@V(0, .085, -.055), .30, .4, facing(ro))


# ================================================================ chick (1 unit = 6 cm)
def chick():
    C, C2, OR, OD = "#f8d352", "#eab93a", "#f0913a", "#d9742a"
    core = [ball("body", [0, .76, -.10], [.92, .84, 1.02], C, rotate=[-14, 0, 0]), ball("breast", [0, .74, .16], [.80, .76, .66], C, blend=.14)]
    rest = [ball("nape", [0, 1.08, .06], [.62, .52, .60], C, blend=.14), ball("rump", [0, .74, -.46], [.52, .50, .44], C, blend=.14)]
    th = [spl(f"thigh{q}", [(sg*.21, .58, .00+dz*.4, .19), (sg*.20, .42, .00+dz*.7, .125), (sg*.195, .33, -.01+dz, .070)], C, .08) for q, sg, dz in (("L", 1, .04), ("R", -1, -.04))]
    at, ro = (.012, 1.330, .180), (2, 16, 4)
    skull = [ball("skull", [0, 0, 0], [.640, .600, .640], C), ball("cheek", [.110, -.085, .100], [.340, .330, .380], C, blend=.08, **m_), ball("brow", [0, .080, .150], [.420, .280, .300], C, blend=.08)]
    body = [*core, *rest, *th]; sk = flat(skull, at, ro, 1); sk[0]["blend"] = .09; F = B.Hide([*body, *sk])
    # down: low soft clumps of uneven size that overlap; only at the lower edge, the tail and the crown do they stand off
    g = np.random.default_rng(5); j = lambda k: float(g.uniform(-k, k)); tf = []
    def down(n, v, items, r, c, tip=.42, blend=.50):
        T_ = (0, .30, .58, .82, 1); out = []
        for i, (a_, b_, da, db) in enumerate(items):
            q = r*(1, .84, 1.12)[i % 3]; w = .10*(1 if i % 2 else -1)
            out.append(B.lay(f"{n}{i}", F, v, [(a_+da*t+w*db*math.sin(math.pi*t), b_+db*t-w*da*math.sin(math.pi*t)) for t in T_], [q*x for x in (.60, 1, .96, .72, .34)], [q*x for x in (-1.0, -.72, -.50, -.25+tip*.4, tip)], c, q*blend))
        return out
    tf += down("bib", front, [(x+j(.02), y+j(.02), x*.12+j(.03), -.20+j(.03)) for y, xs in ((.94, (-.24, -.02, .20)), (.80, (-.33, -.13, .09, .31)), (.64, (-.24, -.02, .21))) for x in xs], .120, C)
    tf += down("skirt", front, [(x+j(.01), .50+j(.01), x*.1, -.13+j(.02)) for x in (-.30, -.10, .09, .29)], .095, C, .60)
    tf += down("back", back, [(x+j(.02), y+j(.02), x*.12+j(.03), -.20+j(.03)) for y, xs in ((1.06, (-.20, .02, .21)), (.92, (-.30, -.10, .11, .31)), (.62, (-.24, .0, .23))) for x in xs], .120, C)
    tf += down("tail", back, [(-.15, .84, -.03, -.14), (.01, .88, .01, -.15), (.16, .83, .03, -.13), (-.07, .74, -.01, -.13), (.08, .73, .02, -.13)], .100, C, .85, .7)
    for sg in (1, -1):
        v = side(sg)
        tf += down(f"fluff{sg}_", v, [(z+j(.02)+.03*sg, y+j(.02), -.06+j(.03), -.16+j(.02)) for z, y in ((.17, .53), (.00, .50), (-.18, .53), (-.36, .60))], .100, C, .50, .8)
        tf += down(f"nape{sg}_", v, [(z, y+.012*sg, -.15+j(.02), -.09+j(.03)) for z, y in ((.10, 1.10), (-.02, 1.20), (-.04, 1.36))], .092, C)
        tf += down(f"chest{sg}_", v, [(z, y+.012*sg, -.13+j(.02), -.11+j(.03)) for z, y in ((.30, .92), (.26, .74))], .105, C)
    tf += [spl(f"tuft{i}", [(x, 1.57, z, .058), (x*1.5, 1.640, z-.025, .042), (x*2.1+.01, 1.690+h, z-.080, .020)], C, .045) for i, (x, z, h) in enumerate(((.015, .16, .015), (-.045, .10, -.010), (.055, .09, -.015)))]
    # tiny wings
    wing = [B.muscle("wing", (.450, .950, .130), (.480, .745, -.250), .120, .300, C2, .012, long=1.12)]
    wt = [B.muscle(f"quill{i}", p, q, t, w, (shade(C2, .90), C2)[i > 2], .004, long=1.25) for i, (p, q, t, w) in enumerate((((.470, .905, -.10), (.480, .800, -.41), .085, .150), ((.482, .830, -.10), (.492, .705, -.37), .085, .150), ((.482, .765, -.07), (.482, .640, -.27), .080, .140), ((.500, .900, .07), (.510, .800, -.17), .085, .165), ((.505, .815, .05), (.510, .705, -.15), .080, .155)))]
    hF = B.Hide(skull); ec, ey = eye_pair(hF, (.20, .040, .120), 58, 4, .062, .058, .056, 0, "#2a1c14", C, "#7a5420", (.90, .90), -.004, face=.15); H = lambda n, k: grp(n, k, at=R(at), rotate=list(ro))
    bill = [spl("upper", [(0, -.030, .275, .076), (0, -.036, .355, .056), (0, -.060, .425, .032), (0, -.082, .450, .014)], OR), spl("lower", [(0, -.092, .270, .054), (0, -.096, .345, .038), (0, -.096, .405, .016)], OD, .003), ball("nostril", [.040, -.006, .345], [.016, .016, .036], "#8a4312", mode="sub", **m_)]
    legs, claws = [], []
    for q, sg, dz in (("L", 1, .04), ("R", -1, -.04)):
        a, b = leg_bird("leg"+q, (sg*.195, .330, -.01+dz), (sg*.205, .075, .045+dz), .040, [(.24, sg*46), (.29, sg*4), (.24, sg*-38)], OR, "#a8642c", 6, .55, .76, .006, .85); legs += a; claws += b
    animal_out(AN+"chick", "c02", "Day-old chick standing, its big round head a little turned and tilted. True size, drawn in units of 6 cm inside a shrunk group. Mass: round body and head blended into one ball of down, fluffy thighs. Added: low soft clumps of down of uneven size all over, standing off at the lower edge, three tufts on the crown and a stub of a tail; tiny wings of five quills; short orange bill; thin scaled legs with jointed toes and claws. Cut: lids, nostrils. Mirror: wings, face.",
               "chick", ["baby chicken", "chickie"], ["farm"], [("Poultry", inflate(core, -.065, "#e2a894"), .6), ("Feather_yellow", [*body, *sk, *tf, *two(wing), *two(wt), H("Lids", ec)], .9), ("Horn", [*legs, *claws, H("Bill", bill)], .45), ("Eyes", [H("Eyes", ey)], .10)],
               {"Poultry": "poultry", "Feather_yellow": FE, "Horn": "horn", "Eyes": "obsidian"}, .06)
    head_spot(AN+"chick", "c02", V(at)+rot(ro)@V(0, .130, 0), .58, .06, facing(ro))


# ================================================================ seal (life size)
def seal():
    C, D, P_, SP, SL, NO = "#a3abb3", "#818a94", "#d8d5ca", "#646c76", "#8f97a0", "#24262a"
    core = [spl("body", [(0, .150, -.78, .070), (0, .165, -.62, .125), (0, .215, -.38, .200), (0, .265, -.10, .258), (0, .300, .16, .280), (0, .385, .36, .250), (0, .510, .475, .205), (0, .625, .525, .172)], C), ball("belly", [0, .195, .06], [.50, .37, .86], C, blend=.08), ball("chest", [0, .30, .36], [.46, .46, .36], C, rotate=[-22, 0, 0], blend=.10)]
    at, ro = (.004, .725, .575), (4, 15, 0)
    skull = [ball("skull", [0, .010, -.030], [.310, .295, .350], C), ball("cheek", [.060, -.050, .040], [.190, .190, .230], C, blend=.06, **m_), ball("snout", [0, -.032, .150], [.165, .150, .190], C, blend=.05), ball("chin", [0, -.092, .130], [.130, .085, .150], C, blend=.03), ball("brow", [.066, .072, .085], [.090, .070, .100], C, blend=.04, **m_)]
    pads = [ball("whisker_pad", [.042, -.044, .205], [.100, .092, .092], C, blend=.016, **m_)]
    sk = flat([*skull, *pads], at, ro, 1); sk[0]["blend"] = .09
    # front flippers: short arms, the hand bent out and flat on the floor, five fingers in one web
    arms, claws = [], []
    for sg, tw in ((1, 4), (-1, -7)):
        E, W_ = (sg*.285, .215, .315), (sg*.335, .070, .345); arms += [spl(f"arm{sg}", [(sg*.17, .36, .27, .120), (*E, .088), (*W_, .058)], C, .06)]; kids = []
        for i, (a, l) in enumerate(((-34, .250), (-17, .275), (0, .270), (17, .240), (34, .200))):
            b = math.radians(sg*(48+tw)+sg*-a*1.0); d = V(math.sin(b), 0, math.cos(b)); o = V(W_[0], 0, W_[2]); p, q = o+d*.02+V(0, .050, 0), o+d*l+V(0, .021, 0)
            kids.append(B.muscle(f"finger{i}", p, q, .046, .082, SL, .009 if i else 0, out=(0, 1, 0), long=1.10)); claws.append(spl(f"claw{sg}{i}", [(*(o+d*(l-.018)+V(0, .034, 0)), .0115), (*(o+d*(l+.018)+V(0, .024, 0)), .0100)], NO))
        arms.append(grp(f"hand{sg}", kids, blend=.030))
    # hind flippers: held together behind, each a fan of five toes standing on edge
    hind = []
    for sg in (1, -1):
        kids = [spl("foot", [(sg*.035, .150, -.74, .062), (sg*.052, .150, -.86, .044)], SL)]
        for i, (a, l) in enumerate(((30, .27), (14, .235), (0, .215), (-14, .225), (-29, .245))):
            r_ = math.radians(a+6); o = V(sg*.050, .150, -.80); kids.append(B.muscle(f"toe{i}", o, o+V(sg*.012, math.sin(r_)*l, -math.cos(r_)*l), .040, .074, SL, .018, out=(1, 0, 0), long=1.10))
            kids[-1]["blend"] = .008
        hind.append(grp(f"hind{sg}", kids, blend=.03))
    tail = [spl("tail", [(0, .185, -.72, .040), (0, .190, -.835, .024)], C, .03)]
    body = [*core, *sk, *[x for x in arms if "arm" in x["name"]]]; F = B.Hide(body)
    folds = [line(f"fold{i}", F, wrap([(0, .30, .16), (0, .385, .36), (0, .510, .475), (0, .625, .525)], up=(0, 0, -1)), [(t, -a), (t+.02, 0), (t, a)], .020, C, .012, blend=.022) for i, (t, a) in enumerate(((.60, 95), (.78, 80)))]
    # dark back and pale front: flush patches with a wavy border
    W2 = [ball("front", [0, .30, .50], [.44, .62, .44], P_, rotate=[-14, 0, 0]), ball("throat", [0, .490, .66], [.26, .20, .26], P_), spl("under", [(0, .07, .34, .20), (0, .035, .02, .215), (0, .05, -.30, .165), (0, .09, -.56, .080)], P_), *[ball(f"edge{i}", R(p), R(d), P_, rotate=[r_, 0, 0]) for i, (p, d, r_) in enumerate((((.21, .33, .47), (.13, .22, .20), 20), ((-.21, .36, .46), (.13, .20, .20), 0), ((.24, .11, .04), (.14, .13, .30), 0), ((-.24, .11, -.08), (.14, .13, .34), 0), ((.18, .09, -.32), (.12, .13, .30), 0), ((-.18, .12, .14), (.16, .16, .16), 0)))]]
    pale = patches("pale_front", body, W2, P_, .0045, blend=.03)
    BK = [spl("over", [(0, .58, .12, .12), (0, .53, -.14, .14), (0, .435, -.42, .105), (0, .315, -.64, .055)], D), *[ball(f"edge{i}", R(p), R(d), D, rotate=[0, 0, r_]) for i, (p, d, r_) in enumerate((((.19, .49, .02), (.13, .13, .24), 0), ((-.19, .50, -.04), (.13, .13, .28), 0), ((.17, .42, -.25), (.12, .12, .22), 0), ((-.16, .44, -.32), (.11, .11, .18), 0)))]]
    dark = patches("dark_back", core, BK, D, .0045, blend=.03)
    FP = B.Hide([*inflate(body, .0045, P_)]); g = np.random.default_rng(11); spots = []
    pts = [(front, x, y, c, w) for x, y, c, w in ((-.10, .36, SP, .030), (.06, .30, SP, .036), (.13, .40, SP, .028), (-.02, .47, SP, .026), (-.15, .25, SP, .032), (.02, .20, SP, .028), (.15, .22, SP, .026))]
    for sg in (1, -1):
        pts += [(side(sg), z+.02*sg, y, c, w) for z, y, c, w in ((.10, .40, SP, .040), (-.04, .30, SP, .050), (-.02, .45, SP, .032), (-.18, .38, SP, .044), (-.22, .24, SP, .040), (-.36, .29, SP, .036), (-.45, .19, SP, .034), (.06, .18, SP, .034), (-.13, .17, SP, .026), (-.33, .19, SP, .022), (.02, .53, SP, .024), (-.28, .44, SP, .026), (-.10, .23, SP, .020), (.18, .29, SP, .026), (-.50, .27, SP, .022), (-.57, .20, SP, .026))]
    pts += [(back, x, y, "#666e79", w) for x, y, w in ((-.08, .50, .040), (.07, .46, .046), (.0, .56, .034), (-.06, .38, .036))]
    for i, (v, a, b, c, w) in enumerate(pts): spots.append(B.spot(f"spot{i}", FP, v, (a, b), (w*1.35*g.uniform(.80, 1.35), w*1.35*g.uniform(.65, 1.0)), c, .0035, turn=float(g.uniform(-60, 60))))
    # head
    SF = B.Hide([*skull, *pads]); ec, ey = eye_pair(SF, (.092, .036, .100), 40, 6, .036, .035, .033, 0, "#1d1512", C, "#2b2a2c", (.96, .96), .010, face=.22); H = lambda n, k, **w: grp(n, k, at=R(at), rotate=list(ro), **w)
    cutf = [B.groove("mouth", SF, front, [(0, -.088), (.034, -.098), (.070, -.086), (.092, -.066)], [.006, .007, .007, .005], NO, .010, **m_), B.groove("philtrum", SF, front, [(0, -.022), (0, -.055), (0, -.090)], .006, NO, .009), ball("ear", [.150, .010, -.040], [.022, .018, .030], "#4a5058", mode="sub", blend=.008, **m_)]
    hole = [(x, y) for x, y in ((.040, -.030), (.066, -.034), (.034, -.052), (.060, -.058), (.082, -.052))]; P, N = SF.hits([front(x, y) for x, y in hole])
    dots = [ball(f"root{i}", R(p), [.011]*3, SP, **m_) for i, p in enumerate(P)]
    hair = [spl(f"whisker{i}", [(*(p-n*.006), .0060), (*(p+V(.036, .004-.005*i, .008)), .0056), (*(p+V(.068+.010*(i % 3), -.006-.008*i, -.004)), .0044)], "#ece7da", **m_) for i, (p, n) in enumerate(zip(P, N))]
    nose = [grp("nose", [ball("pad", [0, .006, .238], [.066, .046, .046], NO), ball("nostril", [.015, .004, .262], [.008, .024, .020], "#0a0a0b", mode="sub", rotate=[0, 0, 28], **m_)])]
    floor = lambda k: [grp("all", k), box("ground", [0, -1, 0], [4, 2, 4], SL, mode="sub")]
    animal_out(AN+"seal", "c02", "Grey seal resting on its belly, propped on its front flippers, head up and a little turned. Mass: one plump spindle from the neck to the tail, round head with a short muzzle. Added: arms and flat hands of five joined fingers with claws, hind flippers held together as two upright fans of toes, a small tail between them; dark back, pale front and dark spots as nearly flush patches of the coat; two whisker pads with sturdy whiskers. Cut: soft folds of the neck, mouth, nostrils, ear holes, lids. Mirror: face.",
               "seal", ["sea lion"], ["harbour"], [("Meat", inflate(core, -.030, "#a8443c"), .6), ("Fur_grey", floor([grp("coat", [*body, H("Cuts", [fine("fine", cuts(cutf), 4)], mode="sub"), *folds]), *[x for x in arms if "hand" in x["name"]], *hind, *tail, pale, dark, *spots, H("Head", [*ec, *dots])]), .55), ("Skin_nose", [H("Nose", nose)], .3), ("Hair_whiskers", [H("Whiskers", [fine("whiskers", hair, 8)])], .5), ("Horn_claws", claws, .45), ("Obsidian_eyes", [H("Eyes", ey)], .08)],
               {"Meat": "meat", "Fur_grey": {"material": "fur", "hollow": True}, "Skin_nose": "skin", "Hair_whiskers": "hair", "Horn_claws": "horn", "Obsidian_eyes": "obsidian"})
    head_spot(AN+"seal", "c02", V(at)+rot(ro)@V(0, .080, -.02), .29, 1, facing(ro))


# ================================================================ camel (life size)
def camel():
    from he22 import leg, hleg, gather
    C, C2, H_, SK, NL = "#d6ad74", "#cba067", "#a87846", "#a37e59", "#5b4836"
    body = B.trunk([(1.26, .54, .235), (1.27, .32, .315), (1.30, .02, .335), (1.36, -.28, .275), (1.43, -.54, .195), (1.42, -.70, .125)], [(1.60, .44, .115), (1.63, .10, .125), (1.61, -.30, .115), (1.55, -.60, .100)], C, [(1.10, .46, .19), (1.06, .18, .20), (1.14, -.16, .17), (1.27, -.44, .11)], blend=.09)
    hump = [ball("hump", [0, 1.73, -.10], [.46, .72, .86], C, blend=.17), ball("hump_top", [0, 1.94, -.13], [.30, .42, .46], C, rotate=[-14, 0, 0], blend=.10)]
    neck = [spl("neck", [(0, 1.32, .52, .235), (0, 1.21, .83, .172), (0, 1.29, 1.10, .140), (.008, 1.56, 1.26, .122), (.016, 1.84, 1.315, .112)], C, .11), spl("throat", [(0, 1.12, .66, .110), (0, 1.09, .90, .095), (0, 1.17, 1.16, .080)], C, .08)]
    t = .094; hf = dict(r=.08, h=.10, horn=NL)
    fl, fr = (B.foreleg("f"+q, leg((sg*.14, 1.55, .36), (sg*.225, 1.22, .60), (sg*.225, 1.03, .40), (sg*.185, .600, .450+dz), (sg*.180, .160, .445+dz), (sg*.185, 0, .500+dz)), t, C, C, hf) for q, sg, dz in (("l", 1, .07), ("r", -1, -.06)))
    hl, hr = (B.hindleg("h"+q, hleg((sg*.15, 1.48, -.42), (sg*.12, 1.32, -.72), (sg*.215, 1.08, -.38+dz*.3), (sg*.175, .700, -.700+dz), (sg*.170, .170, -.640+dz), (sg*.175, 0, -.585+dz)), .098, C, C, hf) for q, sg, dz in (("l", 1, -.09), ("r", -1, .08)))
    legs, _ = gather(fl, fr, hl, hr); legs = [x for x in legs if "dewclaws" not in x["name"]]
    # feet: broad soft pads with two toes and a nail on each
    feet, nails, pads = [], [], []
    for q, sg, z in (("fl", 1, .500+.07), ("fr", -1, .500-.06), ("hl", 1, -.585-.09), ("hr", -1, -.585+.08)):
        w = 1.0 if q[0] == "f" else .92; x = sg*(.185 if q[0] == "f" else .175); K = dict(at=R([x, 0, z]), rotate=[0, sg*6, 0], size=w)
        feet.append(grp(q+"_foot", [ball("pad", [0, .042, -.035], [.205, .115, .235], C2), ball("wrist", [0, .105, -.050], [.130, .150, .150], C2, blend=.05), ball("toe", [.056, .046, .070], [.112, .108, .185], C2, rotate=[8, 9, 0], blend=.022, **m_), box("cleft", [0, .06, .165], [.012, .20, .19], shade(C2, .6), mode="sub", blend=.012), box("ground", [0, -.5, 0], [2, 1, 2], SK, mode="sub")], **K))
        nails.append(grp(q+"_nails", [ball("nail", [.064, .036, .146], [.064, .050, .058], NL, rotate=[-18, 14, 0], **m_), box("ground", [0, -.5, 0], [2, 1, 2], NL, mode="sub")], **K))
    # bare callused pads where it kneels
    for q, sg, dz in (("fl", 1, .07), ("fr", -1, -.06)): pads += [ball(q+"_knee", R([sg*.185, .600, .450+dz+.030]), [.094, .150, .078], SK), ball(q+"_elbow", R([sg*.232, 1.015, .36+dz*.2-.055]), [.120, .110, .100], SK)]
    for q, sg, dz in (("hl", 1, -.09), ("hr", -1, .08)): pads += [ball(q+"_stifle", R([sg*.215, 1.055, -.38+dz*.3+.078]), [.110, .150, .085], SK)]
    pads.append(ball("chest_pad", [0, .930, .42], [.200, .110, .240], SK))
    # head
    h = B.Head(C)
    h.mass(ball("skull", [0, .060, .17], [.40, .39, .46], C), spl("topline", [(0, .13, .02, .125), (0, .150, .24, .110), (0, .100, .48, .082), (0, .060, .72, .072), (0, .035, .90, .062)], C, .05), ball("jowl", [.085, -.090, .200], [.190, .300, .340], C, blend=.05, **m_),
           spl("jaw", [(0, -.130, .24, .105), (0, -.150, .50, .078), (0, -.150, .78, .066)], C, .05), spl("middle", [(0, -.02, .30, .150), (0, -.030, .58, .112), (0, -.040, .84, .100)], C, .05), spl("orbit", [(.135, .150, .16, .036), (.160, .170, .25, .038), (.148, .155, .37, .026)], C, .075, **m_),
           ball("upper_lip", [.052, -.052, .930], [.125, .165, .170], C, blend=.022, **m_), ball("lower_lip", [0, -.168, .865], [.150, .085, .190], C, blend=.025))
    mass = list(h.coat); ec, ey = eye_pair(h.F, (.15, .080, .27), 62, 2, .062, .040, .044, -4, "#2b1a10", C, "#4a3424", (.95, .90), .012, face=.32)
    h.coat += [*ec, B.groove("split", h.F, front, [(0, .030), (0, -.03), (0, -.075), (0, -.115)], [.008, .013, .015, .013], shade(C, .5), .026), B.groove("mouth", h.F, side(), [(.98, -.118), (.90, -.128), (.80, -.118), (.70, -.096)], [.010, .013, .013, .011], "#4a3222", .020, **m_), B.groove("nostril", h.F, side(), [(.955, .022), (.915, .045), (.865, .050)], [.012, .019, .012], "#33241a", .022, **m_),
               B.groove("under_eye", h.F, side(), [(.20, .005), (.30, .000), (.42, .040)], [.010, .014, .009], C, .009, blend=.018, **m_)]
    ear = grp("ear", [spl("shell", [(0, -.03, 0, .046), (0, .06, 0, .062), (0, .135, -.006, .050), (0, .195, -.008, .022)], C), spl("cup", [(0, .03, .054, .030), (0, .08, .054, .044), (0, .14, .040, .030)], "#8d6a45", .008, mode="sub")], at=[.150, .165, .010], rotate=[-14, 34, -38], blend=.025, **m_); h.coat.append(ear)
    # thick lashes on the upper lid
    P, N = h.F.hits([look((.15, .080, .27), 62, 2)(u, .054) for u in (-.046, -.012, .022, .052)]); lash = [spl(f"lash{i}", [(*(p+n*.012), .0120), (*(p+n*.040+V(0, .016, 0)), .0100), (*(p+n*.064+V(0, .024, -.014+.008*i)), .0060)], "#3a2819", **m_) for i, (p, n) in enumerate(zip(P, N))]
    at, ro, ln = (.020, 1.930, 1.250), (9, 14, 0), .50; H = lambda n, k, **w: grp(n, k, at=R(at), rotate=list(ro), size=ln, **w); hd = h.place(at, ro, ln, .05)
    tail = [spl("tail", [(0, 1.48, -.76, .052), (0, 1.40, -.850, .040), (.012, 1.20, -.880, .030), (.022, 1.02, -.865, .027)], C, .03)]
    coat = [*body, *hump, *neck, *legs]; F = B.Hide(coat+[grp("m", mass, at=R(at), rotate=list(ro), size=ln, blend=.05)]); cutl = []
    for n, v, d in (("l", side(1), -.09), ("r", side(-1), .08)):
        g = lambda nm, pts, w, dp: B.groove(n+nm, F, v, pts, [w*.7, *[w]*(len(pts)-2), w*.6], C, dp, blend=w*1.3)
        cutl += [g("_shoulder", [(.36, 1.56), (.53, 1.42), (.66, 1.24), (.64, 1.08)], .026, .017), g("_blade", [(.18, 1.46), (.13, 1.30), (.17, 1.14), (.28, 1.02)], .030, .019), g("_flank", [(-.18, 1.42), (-.13, 1.28), (-.17, 1.14)], .026, .016), g("_thigh", [(-.36, 1.46), (-.30, 1.32), (-.24, 1.18)], .024, .015), g("_ham", [(-.62, 1.40), (-.60, 1.24), (-.56, 1.10)], .022, .015)]
    # shaggy hair: the top of the hump, the throat, the crown, the upper arms, the end of the tail
    hair = [patches("hump_hair", [body[0], body[1], *hump], [ball("cap", [0, 2.02, -.13], [.44, .44, .56], H_, rotate=[-10, 0, 0]), *[ball(f"p{i}", R([.19*math.sin(a), 1.825-.05*(i*5 % 3)/2, -.12+.23*math.cos(a)]), [.075, .26, .075], H_, blend=.012) for i, a in enumerate(2*math.pi*(j+.3)/14 for j in range(14))]], H_, .010, blend=.03)]
    FH = B.Hide(inflate([body[0], body[1], *hump], .010, H_)); g = np.random.default_rng(3); j = lambda k: float(g.uniform(-k, k))
    for k in range(4):
        v = look((0, 1.90, -.12), 90*k+25, 20); T_ = (0, .3, .65, 1)
        for i, (u, w) in enumerate(((-.150, .00), (-.052, -.015), (.048, .00), (.146, -.012), (-.10, .095), (.00, .105), (.10, .09))):
            l = .205*(1, .78, 1.14)[(i+k) % 3]; q = .048*(1.08, .92)[i % 2]; dx = u*.30+j(.025); hair.append(B.lay(f"hump_lock{k}_{i}", FH, v, [(u+dx*t+.010*math.sin(math.pi*t)*(-1)**i, w-l*t) for t in T_], [q*.60, q, q*.74, q*.24], [-.95*q, -.66*q, -.34*q, .02*q], H_, .012))
    TH = [body[0], body[2], *neck]; hair += [patches("throat_hair", TH, [spl("band", [(0, 1.02, .66, .070), (0, .98, .90, .085), (0, 1.09, 1.18, .085), (.008, 1.38, 1.375, .080), (.016, 1.68, 1.44, .055)], H_), *[ball(f"p{i}", R(p), [.09, .10, .17], H_, blend=.02) for i, p in enumerate(((.08, 1.05, .80), (-.08, 1.05, .74), (.085, 1.10, 1.04), (-.085, 1.12, 1.09)))]], H_, .010, blend=.03)]
    FT = B.Hide(inflate(TH, .010, H_)); hair += soft("beard", FT, look((0, 1.20, 1.0), 0, -38), [(u+j(.01), v+j(.01), u*.1, -.15+j(.02)) for v, us in ((.30, (-.04, .045)), (.16, (-.07, .0, .07)), (.02, (-.075, .01, .08)), (-.12, (-.06, .06)), (-.24, (-.05, .05))) for u in us], .040, H_, .9, .4)
    for i, (x, z, l, q) in enumerate(((0, .012, .74, .034), (.024, -.010, .70, .030), (-.022, .0, .72, .030), (.006, -.026, .78, .028))): hair.append(spl(f"tassel{i}", [(.022+x*.3, 1.06, -.865, .024), (.024+x, .95, -.862+z, q), (.026+x*1.4, .84, -.860+z*1.4, q*.85), (.026+x, l, -.855+z, q*.30)], (H_, shade(H_, .82))[i % 2], .004))
    crown = [patches("crown", mass, [ball("c", [0, .30, .05], [.26, .26, .34], H_)], H_, .020, blend=.02), *soft("lockc", B.Hide(mass), look((0, .10, .10), 0, 45), [(-.07, .10, -.02, -.13), (.0, .12, .01, -.16), (.07, .10, .03, -.13), (-.03, .18, -.01, -.13), (.045, .19, .01, -.13)], .048, H_, .6, .4)]
    animal_out(AN+"camel", "c03", "One-humped camel standing square, the head high and a little turned. Mass: deep chest that rises to a narrow waist, one high soft hump, long neck that dips and climbs, long legs with true elbow, knee, stifle and hock. Added: broad soft feet of two toes with nails, bare callused pads at knees, elbows, stifles and chest, darker shaggy hair on the hump, throat and crown as proud patches with tufts, tail with a tassel, thick lashes. Cut: lids, split upper lip, mouth, slanting nostrils, ear cups, soft folds between the big muscles, clefts of the feet. Mirror: head; the legs stride.",
               "camel", ["dromedary"], ["desert"], [("Meat", inflate(body, -.05, "#a8443c"), .6), ("Fur_tan", [grp("coat", [*coat, *hd["coat"], *cutl, *tail]), *feet], .85), ("Hair_dark_tufts", [*hair, H("Crown", crown), H("Lashes", lash)], .9), ("Skin_pads", pads, .7), ("Horn_hooves", nails, .5), ("Obsidian_eyes", [H("Eyes", ey)], .10)],
               {"Meat": "meat", "Fur_tan": {"material": "fur", "hollow": True}, "Hair_dark_tufts": "hair", "Skin_pads": "skin", "Horn_hooves": "horn", "Obsidian_eyes": "obsidian"})
    head_spot(AN+"camel", "c03", V(at)+rot(ro)@(V(0, .175, .20)*ln), .38*ln, 1, facing(ro))


# ================================================================ butterfly (true size, drawn in centimetres; wings drawn flat in (x, z), root at 0)
def arc_edge(a, b, sag, inside):
    """Circle through a and b that bulges by `sag` away from `inside` (sag < 0: hollow). -> centre, radius"""
    a, b = V(*a), V(*b); e = b-a; l = np.linalg.norm(e); n = V(-e[1], e[0])/l; n = n if n@(V(*inside)-(a+b)/2) > 0 else -n; q = abs(sag); r_ = (l*l/4+q*q)/(2*q); return (a+b)/2+n*(r_-q)*(1 if sag > 0 else -1), r_
def wing_plate(n, edges, inside, insets, t, c, frame_, soft_=.45, extra=()):
    """A flat sheet bounded by arcs: edges [(a, b, sag)], each moved in by its inset."""
    x0, x1, z0, z1 = frame_; k = [box("sheet", R([(x0+x1)/2, 0, (z0+z1)/2]), [x1-x0, 2.4, z1-z0], c)]
    for i, ((a, b, sg), d) in enumerate(zip(edges, insets)):
        o, r_ = arc_edge(a, b, sg, inside); k.append(cyl(f"edge{i}", R([o[0], 0, o[1]]), r_-d if sg > 0 else r_+d, 6, c, mode="intersect" if sg > 0 else "sub", blend=soft_))
    return grp(n, [*k, *extra, box("slab", [0, 0, 0], [20, t, 20], c, mode="intersect", blend=.05)])
def vein(n, a, b, w, t, c): return box(n, R([(a[0]+b[0])/2, 0, (a[1]+b[1])/2]), R([w, t, math.dist(a, b)+w*.6]), c, mode="sub", rotate=[0, math.degrees(math.atan2(b[0]-a[0], b[1]-a[1])), 0])
def edge_dots(n, edge, inside, d, u, r, t, c):
    """Round dots along an edge, d inside it; u: places 0..1 from a to b."""
    a, b, sg = edge; o, r_ = arc_edge(a, b, sg, inside); q = [math.atan2(*(V(*p)-o)[::-1]) for p in (a, b)]; dq = (q[1]-q[0]+math.pi) % (2*math.pi)-math.pi; r1 = r_-d if sg > 0 else r_+d
    return [cyl(f"{n}{i}", R([o[0]+r1*math.cos(q[0]+dq*x), 0, o[1]+r1*math.sin(q[0]+dq*x)]), round(r*(1, .82, 1.12)[i % 3], 4), t, c) for i, x in enumerate(u)]
def butterfly():
    K, K2, O, O2, W, ST = "#332e30", "#564e50", "#f08a24", "#f6a648", "#f3efe6", "#9c988e"
    FE_ = [((0, .45), (6.0, 4.1), .42), ((6.0, 4.1), (4.9, -.25), -.26), ((4.9, -.25), (0, -.55), .22)]; FI = (3.2, 1.0); FB = (-.1, 6.3, -.9, 4.4)
    HE = [((0, .30), (4.7, -.15), .35), ((4.7, -.15), (1.5, -4.7), 1.25), ((1.5, -4.7), (0, .30), .48)]; HI = (1.9, -1.7); HB = (-.1, 5.0, -5.2, .7)
    t, to, td = .27, .34, .37
    fore_k = wing_plate("fore", FE_, FI, (0, 0, 0), t, K, FB); hind_k = wing_plate("hind", HE, HI, (0, 0, 0), t, K, HB)
    V_f = [((0, .16), (3.15, 1.95)), ((0, -.06), (3.05, .62)), ((3.15, 1.95), (3.32, 1.30)), ((3.32, 1.30), (3.05, .62)), ((1.35, .24), (3.9, -.75)), ((2.35, .46), (5.1, .12)), ((3.05, .62), (5.4, 1.05)), ((3.32, 1.30), (5.6, 2.0)), ((3.15, 1.95), (5.8, 3.0))]
    V_h = [((0, .02), (2.45, -.95)), ((0, -.10), (1.30, -2.05)), ((2.45, -.95), (2.15, -1.65)), ((2.15, -1.65), (1.30, -2.05)), ((1.35, -.52), (4.8, -.68)), ((2.45, -.95), (4.9, -1.85)), ((2.32, -1.30), (4.5, -3.0)), ((2.15, -1.65), (3.4, -4.1)), ((1.62, -1.93), (2.3, -4.6)), ((.95, -1.50), (1.15, -4.5))]
    fore_o = wing_plate("fore", FE_, FI, (.30, .95, .20), to, O, FB, .25, [cyl("tip", [5.55, 0, 3.75], 1.95, 6, O, mode="sub", blend=.1), *[vein(f"vein{i}", a, b, .15 if i < 4 else .125, 6, O) for i, (a, b) in enumerate(V_f)]])
    hind_o = wing_plate("hind", HE, HI, (.22, .92, .20), to, O2, HB, .25, [vein(f"vein{i}", a, b, .145 if i < 4 else .12, 6, O2) for i, (a, b) in enumerate(V_h)])
    pt = lambda n, x, z, l, w, a, c: S("cylinder", n, [x, 0, z], [w, to, l], c, rotate=[0, a, 0])
    tips = [pt("tip0", 4.24, 3.00, .56, .27, 60, O2), pt("tip1", 4.50, 2.64, .56, .27, 45, O2), pt("tip2", 4.82, 2.38, .46, .25, 30, O2)]
    fd = [*edge_dots("dot", FE_[1], FI, .24, np.linspace(.15, .92, 8), .125, td, W), *edge_dots("dotb", FE_[1], FI, .58, (.55, .66, .77, .88), .105, td, W), *edge_dots("dotc", FE_[0], FI, .26, (.79, .88), .115, td, W)]
    hd = [*edge_dots("dot", HE[1], HI, .23, np.linspace(.09, .93, 11), .125, td, W), *edge_dots("dotb", HE[1], HI, .56, np.linspace(.13, .89, 10), .105, td, W)]
    fw_ = lambda n, k: grp(n, k, at=[.16, 1.20, .42], rotate=[-3, 0, 15], **m_); hw_ = lambda n, k: grp(n, k, at=[.14, 1.06, -.10], rotate=[2, 0, 10], **m_)
    # body: thorax with fur, ringed abdomen, head with knobbed feelers, six legs
    m = 7; pr = []; rr = lambda u: .36*(1-.10*u)*math.sqrt(max(.10, 1-max(0, u-.45)**2/.36))
    for i in range(m): u0, u1 = i/m, (i+.72)/m; pr += [[rr(u0)*.86, -u0], [rr(u1)*1.05, -u1]]
    pr = [[round(a, 4), round(b*2.75, 4)] for a, b in [*pr, [.07, -1.0]]][::-1]
    abdomen = grp("abdomen", [lathe("rings", [0, 0, 0], pr, K2)], at=[0, 1.10, -.18], rotate=[86, 0, 0])
    trunk_ = [ball("thorax", [0, 1.14, .40], [.90, .86, 1.45], K, rotate=[-3, 0, 0]), ball("neck", [0, 1.14, 1.02], [.50, .50, .50], K, blend=.10)]
    F = B.Hide(trunk_); v = wrap([(0, 1.14, -.25), (0, 1.14, .40), (0, 1.14, 1.10)]); T_ = (0, .3, .65, 1); fur = []; g = np.random.default_rng(4)
    for j, (t0, m1, q) in enumerate(((.92, 9, .105), (.70, 10, .120), (.48, 10, .120), (.28, 9, .110))):
        for i in range(m1):
            a = 360*(i+.5*(j % 2))/m1; l = .24*float(g.uniform(.8, 1.2)); da = float(g.uniform(-9, 9))
            if 150 < a < 210: continue
            fur.append(B.lay(f"fur{j}_{i}", F, v, [(max(.02, t0-l*x), a+da*x) for x in T_], [q*.6, q, q*.72, q*.28], [-.8*q, -.40*q, -.05*q, .45*q], (K2, K)[(i+j) % 2], .02))
    head = [ball("head", [0, 1.17, 1.33], [.58, .54, .50], K), ball("face", [0, 1.06, 1.50], [.32, .32, .28], K2, blend=.04)]
    feel = [spl("feeler", [(.10, 1.34, 1.42, .095), (.30, 1.62, 1.95, .085), (.62, 1.86, 2.62, .085), (.95, 1.98, 3.22, .100), (1.10, 2.02, 3.48, .165), (1.17, 2.03, 3.62, .120)], K2, .03, **m_)]
    legs = [spl(f"leg{i}", [(.22, .98, z, .095), (.58, 1.02, z+dz*.5, .085), (.86, .66, z+dz, .080), (.98, .50, z+dz*1.25, .080)], K2, .02, **m_) for i, (z, dz) in enumerate(((.78, .40), (.42, .02), (.08, -.42)))]
    HF = B.Hide(head); P, N = HF.hits([look((.10, 1.18, 1.36), 62, 8)(0, 0)]); eyes = [ball("eye", R(P[0]-N[0]*.10), [.30, .36, .34], "#1a1210", **m_), ball("light", R(P[0]+N[0]*.060+V(-.02, .075, .02)), [.055]*3, "#f6f3ea", **m_)]
    P, N = B.Hide([*trunk_, *head]).hits([over(.13, 1.36), over(.20, .90), over(.17, .52)]); marks = [ball(f"mark{i}", R(p+q*.035), [.15, .13, .17], W, **m_) for i, (p, q) in enumerate(zip(P, N))]
    stone = [grp("pebble", [ball("stone", [0, .20, -.25], [2.80, 1.10, 3.90], ST, rotate=[0, 12, 0]), ball("swell", [.30, .22, -.80], [1.80, .98, 2.10], ST, blend=.4), box("ground", [0, -2, 0], [12, 4, 12], ST, mode="sub")])]
    animal_out(AN+"butterfly", "c02", "Painted toy butterfly in the pattern of a monarch, sitting on a pebble with its wings half raised. True size, 12 cm from tip to tip, drawn in centimetres inside a shrunk group. Mass: each wing a black sheet bounded by three arcs, the fore wing's outer edge hollow. Added: orange cells, the same outline drawn in and slightly proud on both sides; pale spots in the tip; two rows of white dots along the edges; thorax with tufts of fur, ringed abdomen, head with big eyes and sturdy knobbed feelers, six legs that grip the pebble. Cut: the veins, straight cuts through the orange that show the black sheet. Mirror: wings, legs, feelers, eyes.",
               "butterfly", ["monarch butterfly"], ["garden"], [("Enamel_orange", [fw_("Fore", [fore_o, *tips]), hw_("Hind", [hind_o])], .35), ("Enamel_black", [grp("Body", [*trunk_, *head, *fur]), abdomen, *feel, *legs, fw_("Fore", [fore_k]), hw_("Hind", [hind_k])], .4), ("Enamel_white", [fw_("Fore", fd), hw_("Hind", hd), *marks], .35), ("Obsidian_eyes", eyes, .10), ("Stone_base", stone, .85)],
               {"Enamel_orange": "enamel", "Enamel_black": "enamel", "Enamel_white": "enamel", "Obsidian_eyes": "obsidian", "Stone_base": "stone"}, .01)
    head_spot(AN+"butterfly", "c02", V(0, 1.32, 1.33), .50, .01)


FUN = {k: v for k, v in list(globals().items()) if k in ("goose", "turkey", "pigeon", "eagle", "chick", "seal", "camel", "butterfly")}
if __name__ == "__main__":
    for n in sys.argv[1:] or FUN: FUN[n]()
