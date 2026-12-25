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
    web = [cyl("sheet", [0, .030, 0], ln*.93, .036, cw, round=.4), *[grp(f"edge{i}", [box("half", [2, 0, 0], [4, 1, 4], cw)], rotate=[0, a, 0], mode="intersect") for i, a in enumerate((180+spread, -spread))]]
    web += [cyl(f"scallop{i}", R([ln*1.10*math.sin(s*q), 0, ln*1.10*math.cos(s*q)]), ln*.30, 1, cw, mode="sub", blend=.02) for i, s in enumerate((1, -1))]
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
    sd = edged("mantle", F, [over(x, z) for x, z in ((0, .06), (.13, -.02), (-.13, -.02), (0, -.16), (.14, -.24), (-.14, -.24), (0, -.38))], [(x*.4, 0, -1) for x in (0, 1, -1, 0, .6, -.6, 0)], .17, .30, .030, alt(G, 7, 1.02, .94), PALE, 3.5, .55)
    fw += edged("scapular", Fw, [over(x, z) for x, z in ((.245, .17), (.27, .02), (.255, -.15), (.235, -.33))], [V(.05, 0, -1), V(0, 0, -1), V(-.08, 0, -1), V(-.12, 0, -1)], .18, .30, .030, alt(G, 4, .98, 1.06), PALE, 3, .6)
    fw += [ball("bend", [.300, .880, .200], [.150, .330, .280], G, rotate=[12, 14, 8], blend=.03)]
    fk = [x for sg in (1, -1) for x in edged(f"flank{sg}_", F, [side(sg)(z, y) for z, y in ((.13, .725), (-.03, .700), (-.20, .695), (-.37, .715))], (0, .06, -1), .15, .25, .030, alt(G, 4, 1.04, .96), PALE, 2.5, .7)]
    tl = [plate(f"tail{i}", (x, .985+y, -.76), (sx, .16, -1), (nx, 1, .16), .135, ln, .032, c, **({} if i == 0 else m_)) for i, (x, y, sx, nx, ln, c) in enumerate(((0, .020, 0, 0, .46, GD), (.045, .004, .10, .12, .45, shade(GD, .88)), (.085, -.016, .20, .26, .42, GD), (.115, -.042, .31, .42, .37, W)))]
    tl += [plate("cover", (0, 1.050, -.62), (0, .02, -1), (0, 1, .02), .19, .34, .032, W), plate("cover_side", (.095, 1.025, -.60), (.10, .02, -1), (.45, 1, 0), .16, .33, .032, shade(W, .94), **m_)]
    # head
    hF = B.Hide(inflate(skull, RISE, G)); ec, ey = eye_pair(hF, (.08, .030, .045), 72, 6, .034, .029, .027, 0, "#3a2414", G, OR, (.80, .80), .003, face=.25); H = lambda n, k: grp(n, k, at=R(at), rotate=list(ro))
    for g in ec: g["children"][0]["color"] = shade(G, 1.1)
    bill = [grp("upper", [spl("ridge", [(0, .016, .100, .074), (0, .006, .185, .058), (0, -.016, .270, .046), (0, -.028, .315, .038)], OR), box("gape", [0, -.200, .20], [1, .30, 1], OR, mode="sub", rotate=[7, 0, 0])]),
            grp("lower", [spl("jaw", [(0, -.022, .100, .064), (0, -.034, .190, .048), (0, -.044, .285, .032)], ORD), box("gape", [0, .098, .20], [1, .30, 1], ORD, mode="sub", rotate=[7, 0, 0])]),
            ball("nail", [0, -.020, .338], [.050, .044, .044], "#f3ddb4"), ball("nostril", [.056, .030, .190], [.030, .018, .050], "#8a4310", mode="sub", rotate=[12, 0, 0], **m_), ball("tongue_line", [0, -.044, .185], [.082, .024, .20], "#8a4310", rotate=[7, 0, 0])]
    legs, claws = [], []
    for q, sg, dz in (("L", 1, .06), ("R", -1, -.06)):
        a, b = web_foot("leg"+q, (sg*.175, .390, -.03+dz), (sg*.180, .095, .04+dz), .042, .30, 31, OR, shade(OR, .90), "#8a4f1e", sg*8); legs += a; claws += b
    animal_out(AN+"goose", "c02", "Farm goose with a grey hood and saddle standing upright and alert, its head a little turned. Drawn in units of 40 cm inside a shrunk group. Mass: heavy boat-shaped body with a deep breast and paunch, long neck in one curve, wedge head. Cut: furrows down the neck, the gape between the two halves of the bill, nostrils, lids, the hollow front edge of the webs. Added: grey hood as a proud patch with a pointed border; feathers with pale borders laid like roof tiles (saddle, flanks, three rows of coverts, secondaries), long dark primaries over the rump, a short fanned tail; scaled orange shanks and webbed feet. Mirror: wings, tail, face.",
               "goose", ["gander", "gosling"], ["farm"], [("Poultry", inflate(core, -.055, "#e2a894"), .6), ("Feather_white", [grp("Body", [*body, *sk, *white_f]), *[x for x in tl if x["color"][1] in "ed"]], .85), ("Feather_grey", [hood, *two(wing), *two(fw), *sd, *fk, *[x for x in tl if x["color"][1] not in "ed"], H("Lids", ec)], .85), ("Horn", [*legs, *claws, H("Bill", bill)], .45), ("Eyes", [H("Eyes", ey)], .10)],
               {"Poultry": "poultry", "Feather_white": FE, "Feather_grey": FE, "Horn": "horn", "Eyes": "obsidian"}, .4)
    head_spot(AN+"goose", "c02", V(at)+rot(ro)@V(0, .055, 0), .20, .4, facing(ro))


FUN = {k: v for k, v in list(globals().items()) if k in ("goose", "turkey", "pigeon", "eagle", "chick", "seal", "camel", "butterfly")}
if __name__ == "__main__":
    for n in sys.argv[1:] or FUN: FUN[n]()
