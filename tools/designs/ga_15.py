"""New models, batch ga_15: tools and gear asked for after a playtest, and chess pieces that can be moved.
python tools/designs/ga_15.py [<type> ...]  writes type.json and candidates/c01.json; no name: all."""
import json, math, sys
from ga_12 import convex_parts
from ga_01 import ROOT, S, box, cyl, ball, lathe as _lathe, grp, lin, rad, L, rod, spl, ext, lz as _lz, write
from ga_14 import ell, zell
from ga_05 import smooth

E, V, J = "everyday/props/", "vehicles/props/vehicles/", "japanese/props/arms/"
cos, sin, rd = math.cos, math.sin, math.radians
BATCH = "14 Asked for after a playtest"


def rising(prof):
    """Heights have to rise: a flat step rises a hair."""
    P = [list(prof[0])]
    for r, y in prof[1:]: P.append([r, round(max(y, P[-1][1]+.0001), 5)])
    return P
def lathe(n, at, prof, c, **k): return _lathe(n, at, rising(prof), c, **k)
def lz(n, x, y, prof, c, **k): return _lz(n, x, y, rising(prof), c, **k)


def make(D, about, name, brief, aka, layers, mats, size, hollow=(), mount="surface", is_=None, **k):
    d = ROOT/D; (d/"candidates").mkdir(parents=True, exist_ok=True)
    pack, props, cat, id_ = D.split("/")
    (d/"type.json").write_text(json.dumps({"id": id_, "category": f"props/{cat}", "culture": pack, "name": name, "brief": brief,
                                           "max_dim_m": [round(.8*size, 4), round(1.25*size, 4)], "batch": BATCH, "aka": aka}, indent=1)+"\n", encoding="utf8", newline="\n")
    t = {"schema": 1, "is": is_ or id_, "aka": aka, "mount": mount, **k,
         "layers": {l["name"]: {"material": mats[l["name"]], **({"hollow": True} if l["name"] in hollow else {})} for l in layers}}
    write(D, "c01", about, t, layers)


def tube(n, pts, r, c, k=3, **kw):
    """A bent pipe through (x, y, z) points."""
    p = smooth(pts, k)
    return [rod(f"{n}{i}", a, b, r, c, **kw) for i, (a, b) in enumerate(zip(p, p[1:]))]


# ================================================================= feather duster
def feather_duster():
    WD, WD2, BR, F1, F2, F3 = "#8a4f26", "#5f3417", "#c79a3e", "#6d4630", "#a67850", "#e4cfa9"
    handle = lathe("handle", [0, 0, 0], [[0, 0], [.009, .001], [.0135, .008], [.0135, .016], [.009, .024], [.0085, .030], [.0125, .050], [.0135, .085], [.0115, .125], [.0095, .150], [.0125, .160], [.0125, .170], [0, .170]], WD)
    grooves = [cyl(f"groove{i}", [0, y, 0], .03, .0025, WD2, mode="sub") for i, y in enumerate((.074, .080, .086))]
    core = [cyl(f"groove_floor", [0, .080, 0], .0120, .020, WD2)]
    ferrule = lathe("ferrule", [0, 0, 0], [[0, .164], [.0145, .164], [.0155, .168], [.0145, .172], [.0165, .196], [.0185, .200], [.0165, .204], [0, .204]], BR)
    # a feather: a flat vane with its quill on the upper face
    def ring(n, count, y, lean, long, wide, c, off=0):
        f = [ball("vane", [0, long*.46, 0], [wide, long, .018], c), rod("quill", [0, .010, .0055], [0, long*.66, .0060], .0036, F3)]
        return grp(n, [grp("lean", f, at=[0, y, .006], rotate=[lean, 0, 0])], repeat=rad(count, 0), rotate=[0, off, 0])
    fe = [ell("knot", [0, .222, 0], .024, .024, .06, F1, round=.7),
          ring("skirt", 9, .208, 70, .150, .056, F1), ring("low", 9, .212, 50, .178, .056, F2, 20), ring("mid", 8, .218, 32, .195, .054, F1, 6), ring("high", 6, .226, 14, .205, .052, F2, 20)]
    make(E+"household/feather_duster", "Feather duster: turned handle, brass ferrule and four rings of long flat feathers, each with a pale quill.",
         "Feather duster", "Feather duster with a turned wooden handle and a full head of brown feathers.", ["duster", "dusting brush"],
         [L("Wood", [grp("turned", [handle, *grooves]), *core], .45), L("Brass", [ferrule], .3, .9), L("Feather", fe, .85)],
         {"Wood": "wood", "Brass": "brass", "Feather": "feather"}, .44, setting=["home"])


# ================================================================= katana
def katana():
    ST, ED, BL, BR, SK, IR = "#aeb7bf", "#e9eef1", "#20232b", "#c79a3e", "#e9e2cf", "#33302e"
    R, H0, H = 1.9, .285, .72   # the back's curve, where the blade starts, how long it is
    # the blade: back on -x, edge on +x, bending back towards the tip
    cx = lambda y: -(y*y)/(2*R)
    n, body, edge = 9, [], []
    for i in range(n):
        y0, y1 = H*i/n, H*(i+1)/n
        w0, w1 = .031-.008*i/n, .031-.008*(i+1)/n
        a, b = cx(y0), cx(y1); e = .0004
        if i < n-1:
            body.append(ext(f"blade{i}", [(a-w0/2, H0+y0-e), (a+w0/2-.009, H0+y0-e), (b+w1/2-.009, H0+y1+e), (b-w1/2, H0+y1+e)], -.0048, .0048, ST, axis="z"))
            edge.append(ext(f"edge{i}", [(a+w0/2-.012, H0+y0-e), (a+w0/2, H0+y0-e), (b+w1/2, H0+y1+e), (b+w1/2-.012, H0+y1+e)], -.0030, .0030, ED, axis="z"))
        else:
            body.append(ext("point", [(a-w0/2, H0+y0-e), (a+w0/2-.009, H0+y0-e), (b-w1/2+.017, H0+y1-.028), (b-w1/2, H0+y1)], -.0048, .0048, ST, axis="z"))
            edge.append(ext("point_edge", [(a+w0/2-.012, H0+y0-e), (a+w0/2, H0+y0-e), (a+w0/2-.014, H0+y0+.045), (b-w1/2, H0+y1)], -.0030, .0030, ED, axis="z"))
    groove = [ball(f"groove{s}", [cx(.2)-.006, H0+.22, s*.0056], [.0055, .40, .0050], ST, mode="sub", rotate=[0, 0, 4]) for s in (1, -1)]
    collar = [box("habaki", [0, H0+.012, 0], [.035, .030, .0135], BR, round=.15), box("washer", [0, H0-.001, 0], [.046, .004, .026], BR, round=.2)]
    guard = [grp("tsuba", [cyl("disc", [0, H0-.008, 0], .040, .0085, IR, round=.35), *[ball(f"window{i}", [.025*cos(rd(a)), H0-.008, .025*sin(rd(a))], [.017, .05, .017], IR, mode="sub") for i, a in enumerate((45, 135, 225, 315))]]),
             cyl("seat", [0, H0-.008, 0], .017, .010, IR)]
    # the grip: pale skin under a black wrap that leaves diamonds open
    grip = ell("skin", [0, .147, 0], .0155, .0115, .25, SK)
    wrap = grp("wrap", [ell("band", [0, .147, 0], .0185, .0145, .252, BL, round=.05),
                        *[box(f"open{i}", [0, .036+.0203*i, 0], [.0118, .0118, .08], BL, rotate=[0, 0, 45], mode="sub") for i in range(12)],
                        *[box(f"side{i}", [0, .046+.0203*i, 0], [.08, .0050, .0050], BL, rotate=[45, 0, 0], mode="sub") for i in range(11)]])
    caps = [ell("pommel", [0, .012, 0], .0200, .0158, .024, IR, round=.45), ell("collar", [0, .269, 0], .0200, .0158, .013, IR, round=.3), ball("peg", [0, .235, 0], [.006, .006, .030], BR)]
    make(J+"katana", "Katana upright on its pommel: curved single-edged blade in nine short lengths with a bright edge and a groove, brass collar, pierced round guard, wrapped grip with open diamonds.",
         "Katana", "Japanese long sword without its sheath: slightly curved, single-edged, round guard, black wrapped grip.", ["samurai sword", "japanese sword", "ninja sword"],
         [L("Steel", [grp("blade", [*body, *groove]), *edge], .22, .95), L("Brass", collar, .3, .9), L("Iron", guard+caps, .5, .7), L("Skin", [grip], .8), L("Silk", [wrap], .85)],
         {"Steel": "steel", "Brass": "brass", "Iron": "iron", "Skin": "leather", "Silk": "silk"}, 1.0, setting=["castle"])


# ================================================================= shuriken
def shuriken():
    ST, ED, DK = "#5d646c", "#c9d0d5", "#3a3f45"
    pt = grp("blade", [ext("kite", [(-.0165, .012), (0, .058), (.0165, .012), (0, -.004)], 0, .0060, ST, axis="y"),
                       box("bevel_r", [.0132, .0065, .038], [.012, .006, .060], ED, rotate=[0, -20, 24], mode="sub"), box("bevel_l", [-.0132, .0065, .038], [.012, .006, .060], ED, rotate=[0, 20, -24], mode="sub")])
    rib = ext("rib", [(-.0045, .012), (0, .050), (.0045, .012)], .001, .0070, ED, axis="y")
    body = [grp("star", [grp("arms", [pt, rib], repeat=rad(4, 0)), cyl("hub", [0, .0035, 0], .0170, .0070, ST, round=.15), cyl("hole", [0, .003, 0], .0070, .05, DK, mode="sub")]),
            grp("ring", [cyl("o", [0, .0040, 0], .0105, .0080, ED, round=.2), cyl("i", [0, .004, 0], .0070, .05, ED, mode="sub")])]
    make(J+"shuriken", "Shuriken lying flat: four bevelled points with a raised rib each, a hub and a hole with a bright rim.",
         "Shuriken", "Four-pointed throwing star of dark steel with bright bevelled edges and a hole in the middle.", ["throwing star", "ninja star"],
         [L("Steel", body, .3, .9)], {"Steel": "steel"}, .116, setting=["castle"])


# ================================================================= blow torch
def blow_torch():
    BL, BL2, BR, ST, BK, RD = "#2f6fb5", "#e8edf0", "#c8983a", "#b8bec4", "#23262b", "#c8382c"
    can = [lathe("can", [0, 0, 0], [[0, 0], [.035, 0], [.037, .003], [.037, .012], [.0360, .016], [.0360, .150], [.0350, .160], [.030, .172], [.021, .180], [.014, .184], [0, .184]], BL)]
    band = [grp("band", [cyl("o", [0, .100, 0], .0366, .034, BL2), cyl("i", [0, .1, 0], .030, .05, BL2, mode="sub")]), grp("line", [cyl("o", [0, .124, 0], .0366, .005, BL2), cyl("i", [0, .124, 0], .030, .05, BL2, mode="sub")])]
    brass = [lathe("valve", [0, 0, 0], [[0, .180], [.013, .180], [.016, .185], [.016, .196], [.012, .200], [.012, .214], [.010, .218], [0, .218]], BR),
             S("polygon", "nut", [0, .205, 0], [.030, .009, .030], BR, points=6), rod("stem", [0, .206, 0], [.0, .206, -.030], .0045, BR)]
    knob = [grp("knob", [cyl("wheel", [0, .206, -.032], .013, .012, BK, axis="z", round=.25), grp("ribs", [box("rib", [0, 0, 0], [.004, .004, .014], BK, mode="sub")], at=[0, .206, -.032], repeat=rad(10, .0135, "z"))])]
    pipe = tube("pipe", [(0, .212, 0), (0, .236, .002), (0, .254, .014), (0, .268, .034)], .0062, BR)
    d = (0, sin(rd(35)), cos(rd(35))); at = lambda t: [0, .268+d[1]*t, .034+d[2]*t]
    noz = [grp("burner", [lathe("tube", [0, 0, 0], [[0, 0], [.0085, 0], [.0085, .012], [.0125, .020], [.0125, .066], [.0145, .070], [.0145, .076], [0, .076]], ST), cyl("bore", [0, .070, 0], .0108, .040, BK, mode="sub"),
                          grp("holes", [ball("hole", [0, .028, 0], [.0055, .009, .0055], BK)], repeat=rad(6, .0125), mode="sub")], at=at(-.004), rotate=[55, 0, 0]),
           grp("inside", [cyl("glow", [0, .050, 0], .0100, .006, BK)], at=at(-.004), rotate=[55, 0, 0])]
    trig = [box("trigger", [0, .232, -.012], [.012, .010, .030], RD, round=.4, rotate=[-20, 0, 0]), box("lock", [0, .222, .012], [.010, .012, .008], RD, round=.4)]
    make(E+"tools/blow_torch", "Blow torch: a gas can with a rolled foot and a white band, brass valve with a ribbed knob, a bent pipe and a flared steel burner with air holes, a red trigger.",
         "Blow torch", "Hand-held blow torch: a blue gas can with a brass valve and an angled steel burner on top. No flame.", ["blowtorch", "gas torch", "welding torch", "soldering torch"],
         [L("Painted_steel", can, .35, .3), L("Label", band, .6), L("Brass", brass+pipe, .3, .9), L("Steel", noz, .35, .9), L("Plastic", knob+trig, .5)],
         {"Painted_steel": "steel", "Label": "enamel", "Brass": "brass", "Steel": "steel", "Plastic": "plastic"}, .32, hollow=("Painted_steel",), setting=["workshop"])


# ================================================================= lighter
def lighter():
    CH, DK, BR, WK = "#c3c8cd", "#71777d", "#c8983a", "#efe6d2"
    W, D, H = .038, .0135, .037
    case = [box("case", [0, H/2, 0], [W, H, D], CH, round=.16), box("foot", [0, .0012, 0], [W-.006, .0025, D-.004], DK, round=.2),
            *[box(f"line{s}", [0, .0085, s*D/2], [W*.86, .0010, .0012], DK, mode="sub") for s in (1, -1)]]
    lid = [grp("lid", [box("shell", [0, .009, 0], [W, .018, D], CH, round=.22), box("room", [0, .0005, 0], [W-.005, .020, D-.005], DK, mode="sub")], at=[W/2+.0015, H+.0015, 0], rotate=[0, 0, -118], )]
    # it turns about the hinge at its corner
    lid[0]["children"] = [grp("off", lid[0]["children"], at=[-W/2, 0, 0])]
    hinge = [rod("hinge", [W/2+.001, H+.001, -D*.32], [W/2+.001, H+.001, D*.32], .0017, DK)]
    chim = [grp("chimney", [box("wall", [-.002, H+.007, 0], [.021, .015, .0098], CH, round=.12), box("inside", [-.002, H+.012, 0], [.017, .020, .0062], DK, mode="sub"),
                            grp("holes", [ball("hole", [0, 0, 0], [.0034, .0034, .05], DK, mode="add")], at=[-.0055, H+.0045, 0], repeat=lin(2, 2, 1, .0065, .0060, 0), mode="sub")]),
            box("insert", [0, H-.001, 0], [W-.003, .004, D-.0025], CH, round=.1)]
    wheel = [grp("wheel", [cyl("disc", [0, 0, 0], .0042, .0052, DK, axis="z"), box("tooth", [0, 0, 0], [.0011, .0011, .02], DK, mode="sub", repeat=rad(12, .0043, "z"))], at=[.0118, H+.0098, 0]), box("fork", [.0118, H+.005, 0], [.006, .010, .0082], CH, round=.1)]
    wick = [rod("wick", [-.004, H, 0], [-.004, H+.0125, 0], .0018, WK)]
    make(E+"household/lighter", "Flip-top metal lighter standing open: brushed case with a hinge line, the lid swung aside on its hinge, a pierced wind guard with the wick inside, a toothed spark wheel.",
         "Lighter", "Flip-top metal pocket lighter with its lid open, wick and spark wheel to be seen. No flame, no engraving.", ["cigarette lighter", "pocket lighter", "flip lighter"],
         [L("Steel", case+chim+hinge+wheel, .28, .95), L("Lid", lid, .28, .95), L("Wick", wick, .9)], {"Steel": "steel", "Lid": "steel", "Wick": "cotton"}, .066, hollow=("Steel", "Lid"), setting=["home"])


# ================================================================= flamethrower
def flamethrower():
    OR, OR2, DK, ST, BK, BR, RD = "#d9731c", "#a9520f", "#33373d", "#a9b0b6", "#1e2024", "#c8983a", "#c8382c"
    Y = .20   # height of the barrel
    tank = [lz("tank", 0, .088, [[0, -.115], [.020, -.112], [.040, -.098], [.046, -.080], [.046, .090], [.040, .108], [.020, .122], [0, .125]], OR),
            *[grp(f"strap{i}", [cyl("o", [0, .088, z], .0485, .016, DK, axis="z", round=.2), cyl("i", [0, .088, z], .042, .05, DK, axis="z", mode="sub")]) for i, z in enumerate((-.060, .070))]]
    valve = [lz("neck", 0, .088, [[0, .118], [.013, .118], [.013, .136], [.017, .138], [.017, .148], [0, .148]], BR)]
    hose = tube("hose", [(0, .088, .146), (0, .090, .170), (.0, .118, .190), (.0, .160, .185), (0, .182, .170)], .0085, BK)
    body = [box("receiver", [0, Y, -.045], [.058, .072, .260], OR, round=.22), box("deck", [0, Y+.038, -.045], [.034, .012, .230], DK, round=.3), box("belly", [0, Y-.045, .005], [.034, .040, .140], DK, round=.2),
            *[box(f"vent{i}", [0, Y+.006, -.010+.022*i], [.08, .026, .008], DK, mode="sub") for i in range(4)]]
    inner = [box("vents_floor", [0, Y+.004, .02], [.046, .034, .10], BK)]
    barrel = [grp("shroud", [cyl("o", [0, Y, .245], .0300, .330, ST, axis="z", round=.08), cyl("i", [0, Y, .245], .0245, .4, DK, axis="z", mode="sub"),
                             *[grp(f"slots{i}", [ball("slot", [0, 0, 0], [.014, .05, .036], DK)], at=[0, Y, .130+.052*i], repeat=rad(6, .030, "z"), mode="sub") for i in range(5)]]),
              cyl("pipe", [0, Y, .24], .0140, .36, DK, axis="z")]
    nozzle = [grp("muzzle", [lz("cone", 0, Y, [[0, .395], [.032, .395], [.034, .402], [.034, .412], [.028, .420], [.034, .452], [.037, .458], [.037, .466], [0, .466]], ST), cyl("bore", [0, Y, .46], .026, .06, BK, axis="z", mode="sub")]),
              cyl("throat", [0, Y, .432], .0265, .012, BK, axis="z")]
    pilot = [rod("pilot", [0, Y-.040, .18], [0, Y-.040, .400], .0070, BR), *tube("pilot_tip", [(0, Y-.040, .400), (0, Y-.040, .440), (0, Y-.030, .462)], .0070, BR), box("bracket", [0, Y-.032, .36], [.012, .026, .012], DK), box("bracket2", [0, Y-.032, .20], [.012, .026, .012], DK)]
    grip = [box("grip", [0, .118, -.140], [.034, .115, .048], BK, round=.45, rotate=[14, 0, 0]), box("fore", [0, .112, .292], [.034, .105, .040], BK, round=.5, rotate=[-6, 0, 0]), box("fore_clamp", [0, Y-.032, .292], [.050, .020, .050], DK, round=.25),
            *[box(f"grip_line{i}", [0, .090+.014*i, -.146+.0035*i], [.05, .004, .06], BK, mode="sub") for i in range(4)]]
    guard = [grp("guard", [box("o", [0, .150, -.085], [.012, .050, .070], DK, round=.5), box("i", [0, .152, -.085], [.05, .036, .056], DK, round=.5, mode="sub")]), box("trigger", [0, .155, -.092], [.010, .032, .009], RD, round=.5, rotate=[-14, 0, 0])]
    stock = [grp("stock", [ext("frame", [(-.170, Y+.022), (-.170, Y-.022), (-.395, Y-.075), (-.395, Y+.022)], -.018, .018, DK, axis="x"), ext("open", [(-.205, Y+.004), (-.205, Y-.012), (-.360, Y-.048), (-.360, Y+.004)], -.05, .05, DK, axis="x", mode="sub")]),
             box("butt", [0, Y-.026, -.402], [.042, .116, .022], BK, round=.4)]
    gauge = [cyl("gauge", [.034, Y+.004, -.110], .017, .014, BR, axis="x", round=.2), cyl("dial", [.0415, Y+.004, -.110], .0135, .003, "#eef0ea", axis="x"), box("needle", [.0432, Y+.008, -.107], [.0016, .012, .0022], RD, rotate=[40, 0, 0])]
    make(E+"tools/flamethrower", "Flamethrower as a hand tool, lying along +Z: orange housing with vents, a fuel bottle in straps under it with a hose, a slotted heat shield round the barrel, flared muzzle, brass pilot pipe, two grips, an open stock and a gauge.",
         "Flamethrower", "Hand-held flamethrower like a big garden burner: orange body, fuel bottle below, slotted barrel, small pilot pipe. No flame, no marks.", ["flame thrower", "flame gun", "weed burner"],
         [L("Painted_steel", tank[:1]+[grp("housing", body[:1]+body[3:])], .4, .3), L("Dark_steel", tank[1:]+body[1:3]+inner+stock[:1]+guard[:1]+[grip[2]], .55, .6), L("Steel", barrel+nozzle, .35, .9), L("Brass", valve+pilot+gauge, .3, .85),
          L("Rubber", hose+[grp("grip_ribbed", [grip[0], *grip[3:]]), grip[1], stock[1]], .8), L("Trigger", guard[1:], .4)],
         {"Painted_steel": "steel", "Dark_steel": "steel", "Steel": "steel", "Brass": "brass", "Rubber": "rubber", "Trigger": "plastic"}, .88, hollow=("Painted_steel", "Dark_steel"), mount="ground", setting=["workshop"])


# ================================================================= shovel
def shovel():
    WD, WD2, ST, ST2, BK = "#b98549", "#93642f", "#8c949b", "#c9d0d4", "#2b2d31"
    outline = [(0, 0), (.040, .030), (.075, .085), (.094, .150), (.098, .290), (-.098, .290), (-.094, .150), (-.075, .085), (-.040, .030)]
    R = .20
    def dish(n, pts, r0, r1, c): return grp(n, [ext("outline", pts, -.09, .09, c, axis="z"), cyl("out", [0, .15, -R+.030], R+r1, .7, c, mode="intersect"), cyl("in", [0, .15, -R+.030], R+r0, .8, c, mode="sub")])
    blade = [dish("blade", outline, 0, .0062, ST), dish("bright", [(x*1.0, y) if y < .1 else (x, y) for x, y in [(0, -.0015), (.041, .029), (.052, .046), (0, .020)]], -.0006, .0070, ST2), dish("bright_l", [(0, -.0015), (-.041, .029), (-.052, .046), (0, .020)], -.0006, .0070, ST2),
             box("step", [.066, .291, .012], [.056, .009, .032], ST, round=.4, mirror="x", rotate=[6, 0, 0])]
    # the socket runs down into the blade as a ridge
    sock = [rod("ridge", [0, .150, .0335], [0, .290, .032], .014, ST, blend=.012), rod("socket", [0, .285, .030], [0, .425, .014], .0215, ST, round=.1),
            grp("rivets", [ball("rivet", [0, .385, .040], [.012, .012, .008], ST2), ball("rivet2", [0, .330, .046], [.012, .012, .008], ST2)])]
    shaft = [rod("shaft", [0, .400, .017], [0, .945, -.004], .0170, WD, round=.05), *[rod(f"grain{i}", [.0145*cos(rd(a)), .45, .015+.0145*sin(rd(a))], [.0145*cos(rd(a)), .92, -.003+.0145*sin(rd(a))], .0034, WD2) for i, a in enumerate((20, 140, 265))]]
    grip = [grp("d_grip", [box("yoke", [0, .995, -.006], [.128, .118, .030], BK, round=.55), box("open", [0, 1.000, -.006], [.084, .058, .09], BK, round=.6, mode="sub")]), rod("bar", [-.050, 1.040, -.006], [.050, 1.040, -.006], .0165, WD), rod("neck", [0, .920, -.003], [0, .965, -.005], .0215, BK, round=.3)]
    make(E+"tools/shovel", "Digging shovel standing on its point: a dished pointed blade with folded foot treads, a riveted socket, ash shaft and a D grip.",
         "Shovel", "Round-point digging shovel: steel blade, wooden shaft, D-shaped grip. Standing blade down.", ["digging shovel", "garden spade"],
         [L("Steel", blade+sock, .42, .85), L("Wood", shaft+[grip[1]], .55), L("Plastic", [grip[0], grip[2]], .5)], {"Steel": "steel", "Wood": "wood", "Plastic": "plastic"}, 1.055, setting=["garden"])


# ================================================================= tamping rammer
def tamping_rammer():
    YE, YE2, DK, BK, ST, RD = "#e8b21c", "#b98508", "#34383d", "#1d1f22", "#a7aeb4", "#c8382c"
    shoe = [grp("shoe", [ext("sole", [(-.150, .012), (-.140, 0), (.150, 0), (.195, .030), (.190, .040), (-.150, .040)], -.140, .140, ST, axis="x"), ]), ext("wood", [(-.146, .038), (.180, .038), (.150, .070), (-.140, .070)], -.130, .130, "#a8763e", axis="x"),
            box("mount", [0, .090, .0], [.170, .050, .190], DK, round=.2), grp("bolts", [cyl("bolt", [0, .118, 0], .012, .014, ST)], repeat=lin(2, 1, 2, .124, 0, .140))]
    lean = 8   # the leg leans forward a little
    leg = [cyl("leg_foot", [0, .135, 0], .080, .060, DK, round=.2),
           *[S("sphere", f"bellow{i}", [0, .185+.034*i, .003*i], [.215, .046, .215], BK) for i in range(7)], cyl("bellow_core", [0, .29, .01], .086, .25, BK), cyl("clamp", [0, .418, .022], .094, .022, ST, round=.2)]
    house = [box("crank", [0, .500, .030], [.200, .150, .220], YE, round=.25), cyl("gear", [.105, .500, .030], .068, .030, YE2, axis="x", round=.2), grp("gear_bolts", [cyl("b", [0, 0, 0], .008, .016, ST, axis="x")], at=[.120, .500, .030], repeat=rad(6, .054, "x"))]
    engine = [box("block", [-.010, .640, .045], [.150, .130, .150], DK, round=.12), grp("fins", [box("fin", [0, 0, 0], [.180, .007, .180], ST, round=.2)], at=[-.010, .592, .045], repeat=lin(1, 7, 1, 0, .0165, 0)),
              box("muffler", [.118, .640, .060], [.070, .100, .120], DK, round=.25), grp("muffler_slots", [box("slot", [0, 0, 0], [.006, .006, .090], BK, round=.4)], at=[.152, .612, .060], repeat=lin(1, 4, 1, 0, .018, 0)),
              cyl("filter", [-.125, .640, .040], .050, .070, BK, axis="x", round=.25), cyl("starter", [-.010, .640, -.050], .060, .040, YE, axis="z", round=.25), box("pull", [-.010, .700, -.066], [.050, .014, .014], BK, round=.6)]
    tank = [box("tank", [0, .800, .040], [.200, .130, .180], YE, round=.4), cyl("cap", [.040, .872, .060], .030, .024, BK, round=.3)]
    # one bent frame from the house around the engine to the handle at the back
    pts = [(.150, .500, .090), (.170, .660, .130), (.170, .880, .110), (.170, .935, .020), (.170, .930, -.200), (.150, .925, -.360), (.080, .925, -.415), (0, .925, -.420)]
    frame = [grp("frame", tube("bar", pts, .0170, YE, 3), mirror="x"), grp("legs", [rod("arm", [.150, .500, .090], [.100, .490, .060], .022, DK), rod("brace", [.170, .930, -.030], [.105, .560, -.050], .0150, YE)], mirror="x"), rod("cross", [-.170, .935, .015], [.170, .935, .015], .0150, YE)]
    grips = [grp("grips", [rod("grip", [.0, .925, -.420], [.090, .925, -.413], .0235, BK, round=.4)], mirror="x"), box("throttle", [.120, .952, -.375], [.026, .030, .050], RD, round=.5)]
    make(E+"tools/tamping_rammer", "Tamping rammer: a steel shoe with a wooden packer, seven-fold rubber bellows, yellow gear house, finned engine with muffler, filter and pull starter, a fuel tank and a bent tube frame that ends in the handle.",
         "Tamping rammer", "Upright soil compactor for one person: flat shoe, black bellows, small engine, yellow frame with a handle.", ["soil compactor", "jumping jack", "tamper", "rammer", "earth rammer", "compactor"],
         [L("Painted_steel", [house[0], house[1], tank[0], engine[5], *frame[:1], frame[2], frame[1]["children"][1] | {"mirror": "x"}], .4, .3), L("Steel", [shoe[0], shoe[3], leg[-1], house[2], engine[1]], .4, .9), L("Dark_steel", [shoe[2], leg[0], engine[0], engine[2], engine[3], frame[1]["children"][0] | {"mirror": "x"}], .6, .5),
          L("Rubber", leg[1:-1]+[engine[4], engine[6], tank[1], *grips[:1]], .85), L("Wood", [shoe[1]], .7), L("Plastic", grips[1:], .4)],
         {"Painted_steel": "steel", "Steel": "steel", "Dark_steel": "steel", "Rubber": "rubber", "Wood": "wood", "Plastic": "plastic"}, .97, hollow=("Painted_steel", "Dark_steel", "Rubber", "Steel"), mount="ground", setting=["street"])


# ================================================================= sandbag
def sandbag():
    J1, J2, ST = "#bfa06a", "#a08250", "#ece0c2"
    bag = [ball("fill", [0, .078, 0], [.60, .175, .37], J1), box("belly", [-.01, .070, 0], [.500, .138, .320], J1, round=.85, blend=.05), ball("sag", [-.14, .070, .02], [.27, .165, .35], J1, blend=.05), ball("sag2", [.13, .072, -.015], [.28, .168, .345], J1, blend=.05)]
    # the neck: gathered in, tied, and flaring out in pleats
    prof = [[.075, .225], [.052, .262], [.030, .290], [.0255, .306], [.031, .322], [.052, .348], [.058, .362], [.050, .366], [0, .358]]
    neck = [grp("gather", [_lathe("turned", [0, 0, 0], [[r, y] for r, y in rising(prof)], J1, blend=.004), grp("pleats", [rod("pleat", [0, .235, .072], [0, .306, .030], .0050, J2), rod("pleat2", [0, .310, .031], [0, .37, .064], .0062, J2)], repeat=rad(11, 0), mode="sub", blend=.004)], at=[0, .070, 0], rotate=[0, 0, -90], blend=.012)]
    tie = [grp("tie", [cyl("cord", [.302, .070, 0], .0315, .009, ST, axis="x", round=.4), cyl("cord2", [.311, .070, 0], .0320, .009, ST, axis="x", round=.4)]), rod("end", [.306, .100, .004], [.316, .070, .070], .0055, ST), rod("end2", [.306, .100, 0], [.290, .112, .046], .0055, ST)]
    folds = [grp("hem", [box("line", [-.02, .1, .045], [.47, .4, .010], J2)], mode="seam", blend=.0014)]
    seam = [spl("seam", [(-.294, .080, -.070, .010), (-.303, .082, 0, .010), (-.294, .080, .070, .010)], J2, blend=.006)]
    flat = [box("flat", [0, -.05, 0], [1, .1, 1], J2, mode="sub")]
    make(E+"tools/sandbag", "Sandbag lying on its side: a slumped jute sack, a sewn seam along the top, the neck gathered in pleats, tied with cord and flaring out, a seam across the other end.",
         "Sandbag", "Full jute sandbag lying flat, its neck tied with cord.", ["sand bag", "bag of sand", "sack of sand"],
         [L("Sand", [ball("sand", [0, .074, 0], [.52, .130, .30], "#d8bd84")], .95), L("Jute", [grp("sack", [*bag, *folds, *neck, *seam, *flat])], .95), L("Cord", tie, .9)], {"Sand": "sand", "Jute": "jute", "Cord": "rope"}, .66, hollow=("Jute",), mount="ground", setting=["street"])


# ================================================================= cement bag
def cement_bag():
    PA, PA2, GY, ST, CE = "#cdb48c", "#b29468", "#7f868b", "#f0ece2", "#8d9092"
    W, H, D = .42, .58, .150
    bag = [box("sack", [0, H/2, 0], [W, H, D], PA, round=.42), ball("bulge", [0, .20, .010], [W*1.02, .40, D*1.25], PA, blend=.04), box("foot", [0, .025, 0], [W*.97, .05, D*1.02], PA, round=.35, blend=.02), box("crown", [0, H-.020, 0], [W*.96, .05, D*.42], PA, round=.4, blend=.05)]
    dent = [ball("dent", [.12, .42, .092], [.20, .10, .030], PA, mode="sub", blend=.02), ball("dent2", [-.15, .33, .100], [.10, .20, .026], PA, mode="sub", blend=.02), spl("crease", [(-.17, .505, .080, .005), (-.05, .485, .082, .008), (.09, .510, .080, .005)], PA2, mode="sub", blend=.008)]
    clip = lambda n, y, h, c, g: grp(n, [box("sack", [0, H/2, 0], [W+g, H, D+g], c, round=.42), ball("bulge", [0, .20, .010], [W*1.02+g, .40, D*1.25+g], c, blend=.04), box("cut", [0, y, 0], [1, h, 1], c, mode="intersect")])
    band = [clip("band", .215, .130, GY, .0035), clip("line", .300, .014, GY, .0035), clip("line2", .130, .014, GY, .0035)]
    top = [box("flap", [0, H+.014, 0], [W*.93, .052, .016], PA2, round=.3), box("tape", [0, H+.014, 0], [W*.94, .026, .021], ST, round=.2)]
    stitch = [grp("stitches", [box("stitch", [0, 0, 0], [.013, .0045, .026], GY, round=.4)], at=[0, H+.014, 0], repeat=lin(16, 1, 1, .0235, 0, 0))]
    spill = [ball("spill", [.155, .0, .108], [.110, .030, .075], CE), ball("spill2", [.105, .0, .118], [.070, .018, .050], CE, blend=.01), box("flat", [0, -.05, 0], [1, .1, 1], CE, mode="sub")]
    make(E+"tools/cement_bag", "Cement bag standing up: a heavy paper sack, wide at the foot, with dents and a crease, plain grey bands, a taped and stitched top and a little spilled powder.",
         "Cement bag", "Paper sack of cement standing upright, sewn shut at the top, with plain grey bands and no writing.", ["cement", "bag of cement", "concrete mix", "mortar bag"],
         [L("Cement", [box("fill", [0, .26, 0], [W*.88, .48, D*.86], CE, round=.4), grp("spilled", spill)], .95), L("Paper", [grp("bag", [*bag, *dent]), top[0]], .85), L("Print", band, .8), L("Tape", [top[1]]+stitch, .8)],
         {"Cement": "concrete", "Paper": "paper", "Print": "paper", "Tape": "paper"}, .62, hollow=("Paper", "Print"), mount="ground", setting=["workshop"])


# ================================================================= jetpack
def jetpack():
    SI, SI2, RD, DK, BK, BR, OR = "#c6ccd1", "#8d959c", "#cf3b2e", "#363a40", "#1f2125", "#c8983a", "#e8842a"
    x = .125
    tank = [grp("tank", [lathe("shell", [x, 0, 0], [[0, .160], [.070, .160], [.086, .178], [.090, .200], [.090, .520], [.084, .560], [.070, .600], [.048, .634], [.022, .655], [0, .660]], SI)], mirror="x")]
    nose = [grp("nose", [lathe("cap", [x, 0, 0], [[0, .545], [.0885, .545], [.0885, .552], [.0730, .600], [.0510, .6365], [.0240, .659], [0, .664]], RD), ball("tip", [x, .668, 0], .024, BR)], mirror="x")]
    bands = [grp(f"band{i}", [cyl("o", [x, y, 0], .0940, .018, SI2, round=.25), cyl("i", [x, y, 0], .080, .05, SI2, mode="sub")], mirror="x") for i, y in enumerate((.235, .480))]
    jets = [grp("jet", [grp("bell", [lathe("o", [0, 0, 0], [[0, 0], [.074, 0], [.072, .010], [.058, .070], [.040, .120], [.036, .140], [.040, .165], [0, .165]], DK), lathe("i", [0, 0, 0], [[0, -.01], [.066, -.01], [.064, 0], [.052, .050], [.030, .106], [0, .107]], DK, mode="sub")], at=[x, 0, 0]), grp("ribs", [box("rib", [0, .060, 0], [.008, .110, .014], SI2, rotate=[-12, 0, 0])], at=[x, 0, 0], repeat=rad(10, .058)),
                    cyl("glow", [x, .104, 0], .028, .012, OR)], mirror="x")]
    fins = [grp("fin", [ext("fin", [(x+.080, .200), (x+.170, .130), (x+.175, .175), (x+.080, .330)], -.007, .007, RD, axis="z")], mirror="x")]
    mid = [box("spine", [0, .390, .010], [.090, .340, .100], DK, round=.25), box("panel", [0, .420, -.052], [.070, .200, .024], SI2, round=.3), cyl("dial", [0, .475, -.066], .024, .012, BR, axis="z", round=.2), cyl("dial_face", [0, .475, -.0725], .019, .003, "#eef0ea", axis="z"), box("dial_hand", [.004, .481, -.0745], [.0035, .018, .002], RD, rotate=[0, 0, -30]),
           ball("lamp", [-.018, .390, -.066], .015, RD), ball("lamp2", [.018, .390, -.066], .015, "#5fb760"), box("grille", [0, .355, -.064], [.052, .004, .008], BK, repeat=lin(1, 4, 1, 0, .009, 0))]
    pipes = [grp("pipe", tube("feed", [(.030, .240, -.030), (.040, .190, -.060), (.080, .165, -.070), (x, .150, -.045)], .0110, BR), mirror="x"), grp("pipe_top", tube("top", [(.028, .540, 0), (.030, .585, 0), (.052, .600, 0), (.075, .590, 0)], .0110, BR), mirror="x")]
    pad = [box("pad", [0, .390, .075], [.260, .330, .045], BK, round=.5), box("pad_seam", [0, .390, .099], [.008, .270, .012], BK, mode="sub")]
    # straps in front: down from the shoulders and back in at the hips
    straps = [grp("strap", [grp("s", [box(f"s{i}", [.085, (a[0]+b[0])/2, (a[1]+b[1])/2], [.040, math.dist(a, b)+.012, .012], "#7a4a26", round=.3, rotate=[math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])), 0, 0]) for i, (a, b) in enumerate(zip(P, P[1:]))]) for P in [smooth([(.535, .080), (.580, .130), (.570, .200), (.480, .250), (.360, .245), (.270, .180), (.245, .090)], 2)]], mirror="x"),
              box("chest", [0, .440, .2555], [.170, .030, .012], "#7a4a26", round=.3)]
    buckle = [box("buckle", [0, .440, .264], [.045, .042, .012], BR, round=.25), box("hip", [.085, .330, .240], [.048, .022, .022], BR, round=.3, mirror="x")]
    arms = [grp("arm", [*tube("arm", [(x+.060, .330, .060), (x+.075, .330, .150), (x+.075, .335, .280), (x+.075, .345, .330)], .0120, SI2), rod("grip", [x+.075, .335, .325], [x+.075, .415, .345], .0170, BK, round=.4), ball("button", [x+.075, .428, .348], .018, RD)], mirror="x")]
    make(V+"jetpack", "Jetpack standing on its two bells: silver tanks with red noses, banded, ribbed flared nozzles, a spine with a dial and lamps, brass fuel pipes, small red fins, a padded back, leather straps and two control arms.",
         "Jetpack", "Jetpack worn on the back: two silver tanks with red noses, flared nozzles, straps and two control grips. No flames.", ["jet pack", "rocket pack", "rocket backpack"],
         [L("Aluminium", tank+bands, .25, .9), L("Red_paint", nose[:1]+fins, .35, .2), L("Dark_steel", [grp("bells", jets), mid[0]], .45, .8), L("Panel", mid[1:2]+mid[2:], .4, .4), L("Brass", pipes+buckle, .3, .9), L("Rubber", [grp("back", pad)], .85), L("Leather", straps, .75), L("Arms", arms, .5, .3)],
         {"Aluminium": "aluminium", "Red_paint": "aluminium", "Dark_steel": "steel", "Panel": "aluminium", "Brass": "brass", "Rubber": "rubber", "Leather": "leather", "Arms": "aluminium"}, .69, hollow=("Aluminium", "Red_paint", "Dark_steel", "Panel", "Brass", "Arms"), mount="ground", setting=["street"])


# ================================================================= hang glider
def hang_glider():
    S1, S2, S3, AL, BK = "#e3552b", "#f3b23a", "#f4efe2", "#b9c0c6", "#24272b"
    SP, Y = 4.2, 1.75  # half span, height of the keel
    # one half of the sail, flat, then tipped up at the wing; panels from the nose outwards. (x, z), nose towards +z
    nose, tip, tipb, root = (0, 1.55), (SP, -.95), (SP-.10, -1.30), (0, -1.05)
    lead = lambda t: (nose[0]+(tip[0]-nose[0])*t, nose[1]+(tip[1]-nose[1])*t)
    trail = lambda t: (root[0]+(tipb[0]-root[0])*t, root[1]+(tipb[1]-root[1])*t + .34*4*t*(1-t)*.5)
    ts = [0, .22, .42, .60, .76, .90, 1.0]
    cols = [S1, S2, S3, S1, S2, S3]
    sail = [ext(f"panel{i}", [lead(a), lead(b), trail(b), trail(a)], -.022, .022, cols[i], axis="y") for i, (a, b) in enumerate(zip(ts, ts[1:]))]
    batten = [rod(f"batten{i}", [lead(t)[0], .030, lead(t)[1]-.08], [trail(t)[0], .030, trail(t)[1]+.02], .022, S3) for i, t in enumerate(ts[1:-1])]
    edge = [rod("leading", [0, 0, nose[1]], [tip[0], 0, tip[1]], .050, AL), rod("tip_rod", [tip[0], 0, tip[1]], [tipb[0], 0, tipb[1]], .030, BK)]
    wing = lambda n, kids: grp(n, [grp("tilt", kids, rotate=[0, 0, 5])], at=[0, Y, 0], mirror="x")
    keel = [rod("keel", [0, Y-.03, 1.60], [0, Y-.03, -1.45], .045, AL), rod("cross", [-2.05, Y+.165, .33], [0, Y-.075, .34], .035, AL), rod("cross2", [2.05, Y+.165, .33], [0, Y-.075, .34], .035, AL), box("nose_plate", [0, Y, 1.50], [.24, .10, .20], BK, round=.4), rod("king", [0, Y, .10], [0, Y+.62, .06], .028, AL), ball("king_cap", [0, Y+.63, .06], .075, BK)]
    fr = [grp("side", [rod("upright", [.05, Y-.06, .18], [.62, .06, .30], .042, AL), rod("foot", [.62, .06, .30], [0, .045, .30], .040, AL), ball("corner", [.62, .06, .30], .100, BK), rod("grip", [.12, .045, .30], [.44, .045, .30], .044, BK, round=.3)], mirror="x")]
    wires = [grp("wires", [rod("front", [.60, .08, .30], [0, Y-.03, 1.45], .034, AL), rod("back", [.60, .08, .30], [0, Y-.03, -1.30], .034, AL), rod("wing_wire", [.62, .08, .30], [2.45, Y+.17, .10], .034, AL), rod("top_wire", [0, Y+.60, .06], [2.45, Y+.24, .10], .034, AL)], mirror="x"), rod("top_front", [0, Y+.60, .06], [0, Y, 1.42], .034, AL), rod("top_back", [0, Y+.60, .06], [0, Y, -1.35], .034, AL)]
    harness = [box("strap", [0, Y-.32, .10], [.06, .52, .03], BK, round=.4), box("seat", [0, Y-.62, .10], [.34, .10, .24], BK, round=.6)]
    make(V+"hang_glider", "Hang glider standing on its control frame: a swept sail in six coloured panels a side with battens, tipped up a little, tube keel, leading edges and cross bar, king post and wires, a triangle frame with grips, a hanging strap.",
         "Hang glider", "Hang glider with an orange, yellow and cream swept sail, aluminium tubes and a triangular control bar.", ["glider", "delta wing", "hangglider", "paraglider"],
         [L("Sail", [wing("sail", sail+batten)], .7), L("Aluminium", [wing("edges", edge[:1])]+keel[:3]+[keel[4]]+[grp("tubes", fr[0]["children"][:2], mirror="x")]+wires, .3, .9), L("Black", [wing("tips", edge[1:]), keel[3], keel[5], grp("grips", fr[0]["children"][2:], mirror="x")], .6), L("Harness", harness, .85)],
         {"Sail": "cloth", "Aluminium": "aluminium", "Black": "plastic", "Harness": "cloth"}, 8.4, hollow=("Aluminium", "Sail", "Black"), mount="ground", setting=["street"])


# ================================================================= gunpowder
def gunpowder():
    WD, WD2, IR, PO, PO2 = "#a9743a", "#7d5226", "#4a4642", "#26282b", "#3b3e42"
    H, prof = .230, [[.098, 0], [.107, .040], [.112, .090], [.112, .140], [.107, .190], [.099, .230]]
    n = 14
    keg = [grp("keg", [lathe("staves", [0, 0, 0], [[0, 0], *prof, [0, .230]], WD), cyl("room", [0, .150, 0], .088, .24, WD2, mode="sub"), grp("joints", [box("joint", [0, .115, 0], [.0045, .25, .012], WD2)], repeat=rad(n, .111), mode="sub")]), cyl("floor", [0, .016, 0], .094, .020, WD2)]
    hoops = [grp(f"hoop{i}", [cyl("o", [0, y, 0], r+.005, .020, IR, round=.15), cyl("i", [0, y, 0], r-.008, .05, IR, mode="sub")]) for i, (y, r) in enumerate([(.028, .1035), (.070, .1100), (.160, .1100), (.204, .1050)])]
    pow_ = [cyl("fill", [0, .108, 0], .0885, .170, PO), ball("heap", [.004, .194, -.004], [.172, .096, .172], PO, blend=.01), ball("heap2", [-.030, .200, .018], [.090, .050, .080], PO2, blend=.02),
            *[ball(f"grain{i}", [.074*cos(rd(a*137.5))*math.sqrt(a/24), .223-.030*(a/24), .074*sin(rd(a*137.5))*math.sqrt(a/24)], .0085, PO2 if a % 2 else "#55595e") for i, a in enumerate(range(2, 24))],
            ball("spill", [.128, .003, .070], [.090, .022, .070], PO), ball("spill2", [.158, .002, .046], [.050, .013, .044], PO2, blend=.008)]
    scoop = [grp("scoop", [rod("handle", [0, 0, 0], [0, .105, 0], .0085, WD, round=.5), grp("bowl", [cyl("o", [0, -.034, 0], .026, .070, "#b98a4c", round=.35), cyl("i", [0, -.050, .010], .020, .080, WD2, round=.2, mode="sub"), box("open", [0, -.050, .030], [.08, .060, .036], WD2, mode="sub")])], at=[.030, .238, .022], rotate=[24, 0, -28])]
    make(E+"tools/gunpowder", "Gunpowder: a small open keg with hoops, heaped with black grains, a wooden scoop stuck in it and a little spilled beside it.",
         "Gunpowder", "Small open wooden keg full of black gunpowder with a wooden scoop. No writing.", ["black powder", "powder keg", "gun powder", "blasting powder"],
         [L("Powder", [grp("powder", [*pow_, box("flat", [0, -.05, 0], [1, .1, 1], PO, mode="sub")])], .95), L("Wood", keg+scoop, .7), L("Iron", hoops, .55, .7)], {"Powder": "gunpowder", "Wood": "wood", "Iron": "iron"}, .33, mount="ground", setting=["workshop"])


# ================================================================= chess
LIGHT, DARK = ("#ecdcb8", "#cdb585"), ("#42281a", "#2a180f")
def lathed(prof, c): return lathe("turned", [0, 0, 0], prof, c)
def foot(r, c2):  # the same foot under all, r its radius
    return [[0, 0], [r, 0], [r, .0045], [r*.95, .0075], [r*.80, .0090], [r*.84, .0115], [r*.78, .0140]]

def piece(name, side):
    c, c2 = LIGHT if side == "white" else DARK
    k = {}
    felt = lambda r: cyl("felt", [0, .0006, 0], r*.93, .0014, "#3f6b4a")
    if name == "pawn":
        r = .0140; H = .049
        sh = [lathed(foot(r, c2)+[[.0080, .0175], [.0058, .0240], [.0050, .0300], [.0082, .0315], [.0086, .0330], [.0058, .0345], [0, .0350]], c), ball("head", [0, .0405, 0], .0165, c)]
    elif name == "rook":
        r = .0165; H = .056
        sh = [grp("tower", [lathed(foot(r, c2)+[[.0108, .0180], [.0094, .0260], [.0092, .0380], [.0112, .0415], [.0132, .0430], [.0136, .0450], [.0136, .0560], [0, .0560]], c), cyl("top", [0, .0560, 0], .0090, .0090, c2, mode="sub"), grp("gaps", [box("gap", [0, .0555, 0], [.0048, .0080, .012], c2)], repeat=rad(6, .0125), mode="sub")])]
    elif name == "bishop":
        r = .0165; H = .072
        sh = [grp("mitre", [lathed(foot(r, c2)+[[.0092, .0190], [.0066, .0290], [.0056, .0410], [.0094, .0430], [.0098, .0445], [.0066, .0465], [.0060, .0480], [.0092, .0530], [.0098, .0575], [.0084, .0630], [.0045, .0680], [0, .0695]], c), box("slit", [.0065, .0615, 0], [.0125, .0022, .030], c2, mode="sub", rotate=[0, 0, 50])]), ball("bead", [0, .0705, 0], .0062, c)]
    elif name == "queen":
        r = .0185; H = .085
        sh = [grp("crown", [lathed(foot(r, c2)+[[.0104, .0200], [.0074, .0320], [.0062, .0520], [.0108, .0545], [.0112, .0562], [.0076, .0580], [.0072, .0600], [.0096, .0680], [.0128, .0780], [.0112, .0785], [.0060, .0770], [0, .0770]], c), grp("notches", [ball("notch", [0, .0795, 0], [.0052, .0085, .0070], c2)], repeat=rad(9, .0126), mode="sub")]), ball("orb", [0, .0810, 0], .0090, c)]
    elif name == "king":
        r = .0185; H = .097
        sh = [lathed(foot(r, c2)+[[.0106, .0200], [.0078, .0320], [.0068, .0560], [.0112, .0585], [.0116, .0602], [.0080, .0620], [.0076, .0640], [.0100, .0730], [.0124, .0805], [.0128, .0820], [.0104, .0840], [.0050, .0860], [0, .0865]], c), box("post", [0, .0910, 0], [.0044, .0130, .0040], c, round=.15), box("arm", [0, .0922, 0], [.0124, .0042, .0040], c, round=.15)]
    else:
        r = .0165; H = .063
        # the horse's head from the side: (z, y), looking along +z
        P = [(-.0080, .0150), (.0085, .0150), (.0092, .0200), (.0060, .0270), (.0050, .0320), (.0100, .0335), (.0155, .0330), (.0172, .0365), (.0160, .0410), (.0110, .0480), (.0070, .0545), (.0035, .0575), (.0012, .0625), (-.0020, .0575), (-.0075, .0535), (-.0112, .0460), (-.0120, .0380), (-.0105, .0280), (-.0092, .0210)]
        head = [ext(f"h{i}", [P[j] for j in q] if isinstance(q[0], int) else [tuple(p) for p in q], -.0062, .0062, c, axis="x") for i, q in enumerate(convex_parts(P))]
        sh = [lathed(foot(r, c2)+[[.0118, .0165], [.0112, .0185], [0, .0190]], c), *head, ball("cheek", [0, .0420, .0020], [.0152, .0150, .0150], c, blend=.002), ball("muzzle", [0, .0370, .0130], [.0128, .0088, .0090], c, blend=.002),
              ball("chest", [0, .0240, .0030], [.0165, .0190, .0150], c, blend=.003), grp("ears", [rod("ear", [.0036, .0555, .0010], [.0046, .0630, .0014], .0022, c)], mirror="x"), ball("eye", [.0066, .0465, .0072], [.0024, .0030, .0034], c2, mirror="x"), ball("nostril", [.0056, .0385, .0160], [.0020, .0018, .0022], c2, mirror="x"),
              *[box(f"mane{i}", [0, y, z+.0024], [.0136, .0022, .0062], c2, rotate=[a, 0, 0]) for i, (y, z, a) in enumerate([(.0530, -.0070, 40), (.0485, -.0096, 24), (.0435, -.0110, 10), (.0385, -.0112, 0), (.0335, -.0106, -8), (.0285, -.0098, -12)])]]
    make(E+f"toys/chess_{name}_{side}", f"Chess {name}, {side}: turned wood on a felt foot, all pieces of the set with the same foot rings.", f"{side.capitalize()} chess {name}",
         f"A single {side} wooden chess {name}, Staunton style.", [f"{side} {name}", f"chess {name}", *(["chess horse"] if name == "knight" else ["chess castle"] if name == "rook" else [])],
         [L("Wood", sh, .35), L("Felt", [felt(r)], .95)], {"Wood": "wood", "Felt": "felt"}, H, is_=f"chess_{name}", setting=["home"])

def chess_board():
    A, B, FR, FR2 = "#e7cf9f", "#7a4a28", "#5a3219", "#c79a55"
    s, t = .052, .022
    frame = [grp("frame", [box("slab", [0, t/2, 0], [8*s+.056, t, 8*s+.056], FR, round=.18), box("well", [0, t, 0], [8*s+.004, .008, 8*s+.004], FR, mode="sub"), box("foot_cut", [0, 0, 0], [8*s-.02, .010, 8*s-.02], FR, mode="sub")])]
    line = [grp("line", [box("o", [0, t-.0005, 0], [8*s+.018, .003, 8*s+.018], FR2), box("i", [0, t, 0], [8*s+.010, .02, 8*s+.010], FR2, mode="sub")])]
    dark = [box("dark", [0, t-.004, 0], [8*s+.002, .0075, 8*s+.002], B)]
    light = [grp(f"light{i}", [box("square", [0, 0, 0], [s-.0006, .0080, s-.0006], A)], at=[dx, t-.0036, dz], repeat=lin(4, 1, 4, 2*s, 0, 2*s)) for i, (dx, dz) in enumerate([(s/2, s/2), (-s/2, -s/2)])]
    make(E+"toys/chess_board", "Empty chess board: a moulded frame with an inlaid line, 64 squares in two woods, a light one at each player's right.",
         "Chess board", "Empty wooden chess board, eight by eight squares, without pieces.", ["chessboard", "checkerboard", "checkers board", "draughts board"],
         [L("Frame", frame, .4), L("Inlay", line+light, .4), L("Dark_wood", dark, .4)], {"Frame": "wood", "Inlay": "wood", "Dark_wood": "wood"}, .472, setting=["home"])

for side in ("white", "black"):
    for name in ("king", "queen", "rook", "bishop", "knight", "pawn"):
        globals()[f"chess_{name}_{side}"] = lambda name=name, side=side: piece(name, side)

DIRS = {"feather_duster": E+"household/", "katana": J, "shuriken": J, "blow_torch": E+"tools/", "lighter": E+"household/", "flamethrower": E+"tools/", "shovel": E+"tools/", "tamping_rammer": E+"tools/", "sandbag": E+"tools/",
        "cement_bag": E+"tools/", "jetpack": V, "hang_glider": V, "gunpowder": E+"tools/", "chess_board": E+"toys/", **{f"chess_{n}_{s}": E+"toys/" for s in ("white", "black") for n in ("king", "queen", "rook", "bishop", "knight", "pawn")}}
if __name__ == "__main__":
    for a in sys.argv[1:] or DIRS:
        globals()[a]()
        print(DIRS[a]+a, end=" ")
