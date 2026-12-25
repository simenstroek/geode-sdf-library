"""Buildings, street things, vehicles. python tools/designs/ev_36.py [id ...] [cNN]. Also writes each type.json; ev_37 uses run()/D()."""
import json, math, pathlib, sys
from ev_33 import *
from ev_10 import road as carbody, wheels, wheel
from ev_31 import xcyl, zcyl, lamps

TYRE = "#2b2d31"
MATS = sorted(json.load(open(ROOT/"vocab.json"))["materials"], key=len, reverse=True)
for _k, _p, _c, _u, _b in (("garden", "everyday/props/garden", "props/garden", "everyday", "14 Buildings and odds"), ("vehicle", "vehicles/props/vehicles", "props/vehicles", "vehicles", "1 Vehicles"),
                           ("lighting", "everyday/props/lighting", "props/lighting", "everyday", "9 Home")):
    PACKS[_k] = (_p, _c, _u, _b)

def D(aka, about, layers, **o):
    """layers: {name: shapes}; the material is the material id the name starts with."""
    return (aka, about, [(n, next(m for m in MATS if n.lower() == m or n.lower().startswith(m+"_")), s) for n, s in layers.items() if s], o)

def run(table, is_=()):
    """table: {id: (pack kind, real largest size, function(t, d))}; is_: {id: noun} where the noun is not the id."""
    emit(table); is_ = dict(is_)
    cand = next((a for a in sys.argv[1:] if a[0] == "c" and a[1:].isdigit()), "c01")
    for t, noun in is_.items():
        p = ROOT/PACKS[table[t][0]][0]/t/"candidates"/f"{cand}.json"
        if p.exists():
            j = json.load(open(p)); j["tags"]["is"] = noun; json.dump(j, open(p, "w"), indent=1)

TOWN, STREET = ("town",), ("street",)
STONE, DARK, WHITE = "#c9c2b4", "#2b3038", "#f6f4ee"

# ---------------------------------------------------------------- buildings
def shop(W, H, Dp, wall, trim, win_y=1.5, door="#2f6d55"):
    """A shopfront block: door in the middle, a big window each side. -> layers."""
    hz = Dp/2
    walls = [span("block", -W/2, W/2, 0, H, -hz, hz, wall), span("doorhole", -.65, .65, 0, 2.3, hz-.3, hz+.5, DARK, mode="sub"),
             *[span(f"w{s}", s*1.0 if s > 0 else -W/2+.45, W/2-.45 if s > 0 else -1.0, .7, 2.3, hz-.25, hz+.5, DARK, mode="sub") for s in (-1, 1)]]
    gl = [grp("panes", [span("g", 1.0, W/2-.45, .7, 2.3, hz-.24, hz-.14, GLASS)], mirror="x")]
    fr = [grp("frames", [span("sill", .92, W/2-.37, .58, .72, hz-.1, hz+.16, trim), span("head", .92, W/2-.37, 2.28, 2.42, hz-.1, hz+.12, trim),
                         span("mull", (W/2+.55)/2-.05, (W/2+.55)/2+.05, .7, 2.3, hz-.16, hz-.04, trim), span("jamb", .66, .8, 0, 2.45, hz-.1, hz+.1, trim)], mirror="x"),
          span("cornice", -W/2-.2, W/2+.2, H-.1, H+.3, -hz-.2, hz+.2, trim), span("step", -.95, .95, 0, .14, hz-.1, hz+.6, STONE)]
    dr = [span("leaf", -.62, .62, .12, 2.28, hz-.16, hz-.04, door), ball("knob", [.4, 1.15, hz], .13, YEL)]
    glass_d = [span("pane", -.36, .36, 1.35, 2.0, hz-.05, hz-.01, "#9fd4f0")]
    return {"Brick": walls, "Lumber": fr, "Clear_glass": gl+glass_d, "Wood_door": dr}, {"door": part(["Wood_door"], "slide", [0, 1.2, hz-.1], [1, 0, 0])}

def awning(W, z, y, a, b, n=10):
    out = []; p = W/n
    for i in range(n):
        x = -W/2+p*(i+.5); c = a if i % 2 else b
        out += [box(f"a{i}", [x, y, z+.42], [p+.01, .1, .95], c, rotate=[24, 0, 0]), cyl(f"s{i}", [x, y-.23, z+.87], .13, p+.01, c, axis="x")]
    return out

def bakery(t, d):
    ly, pt = shop(6.4, 3.6, 4.2, "#f2c879", "#8a4a2a")
    loaf = [rod("loaf", [-1.05, 4.55, 1.9], [1.05, 4.55, 1.9], .62, "#d98a32", round=1),
            *[box(f"slash{i}", [x, 4.95, 2.3], [.22, .9, .7], "#f8dc9a", mode="sub", rotate=[0, 0, -35]) for i, x in enumerate((-.75, 0, .75))]]
    ly.update({"Cloth": awning(6.2, 2.1, 2.85, RED, WHITE), "Bread": loaf, "Brick_chimney": [span("ch", 1.9, 2.6, 3.6, 5.3, -1.6, -.9, "#b8583a"), span("cap", 1.8, 2.7, 5.2, 5.4, -1.7, -.8, "#7a3a2a")]})
    ly["Lumber"] += [span("rest", -.9, .9, 3.8, 4.05, 1.6, 2.2, "#8a4a2a")]
    return D(["bread shop", "baker's shop", "pastry shop"], "Little bakery with a striped awning, big windows and a giant loaf of bread over the door.", ly, parts=pt, hollow=("Brick",), setting=TOWN)

def bookstore(t, d):
    ly, pt = shop(6.4, 3.6, 4.2, "#6fb7a8", "#2f4a6a", door="#c8453c")
    books = []
    for i, (x, w, h, c) in enumerate(((-1.05, .55, 1.6, RED), (-.45, .55, 1.95, BLUE), (.12, .5, 1.45, YEL), (.68, .55, 1.8, GRN))):
        books += [grp(f"b{i}", [box("cover", [0, h/2, 0], [w, h, .7], c), box("band1", [0, h*.82, .35], [w*.96, .12, .06], WHITE), box("band2", [0, h*.16, .35], [w*.96, .12, .06], WHITE)], at=[x, 3.85, 1.75])]
    books += [grp("lean", [box("cover", [0, .85, 0], [.45, 1.7, .7], PUR), box("band", [0, 1.4, .35], [.43, .12, .06], WHITE)], at=[1.5, 3.9, 1.75], rotate=[0, 0, 16])]
    ly["Cardboard"] = books
    ly["Clear_glass"] += []
    ly["Lumber"] += [span("shelf", -1.6, 1.9, 3.75, 3.95, 1.2, 2.3, "#2f4a6a")]
    ly["Paper"] = [grp("shown", [box(f"bk{i}", [x, .98, 2.02], [.24, .52-.06*(i % 2), .2], c) for i, (x, c) in enumerate(((1.4, RED), (1.68, YEL), (1.96, BLUE), (2.24, GRN)))], mirror="x")]
    return D(["book shop", "book store"], "Little bookstore with a row of big coloured books standing over the door and books in the windows.", ly, parts=pt, hollow=("Brick",), setting=TOWN)

def police_station(t, d):
    ly, pt = shop(7.0, 3.8, 4.4, "#dfe6ee", "#2f4f8a", door="#2f4f8a")
    shield = lambda n, w, z, dp, c: grp(n, [box("top", [0, .3, 0], [w, w*.6, dp], c), tri("pt", w, w*.62, dp, c, at=(0, .31-w*.3, 0), rotate=[0, 0, 180])], at=[0, 4.95, z])
    ly["Steel_sign"] = [shield("out", 1.7, 1.9, .28, "#2f62c8"), shield("in", 1.15, 2.02, .16, YEL), ball("boss", [0, 5.2, 2.12], [.45, .45, .16], "#2f62c8")]
    ly["Steel_post"] = [cyl("stand", [2.6, 4.3, 1.5], .12, .5, DARK), cyl("base", [2.6, 4.52, 1.5], .34, .14, DARK)]
    ly["Clear_glass_lamp"] = [cyl("dome", [2.6, 4.82, 1.5], .28, .5, "#2a6cff"), ball("top", [2.6, 5.07, 1.5], .56, "#2a6cff")]
    ly["Lumber"] += [span("plate", -.5, .5, 4.0, 4.25, 1.6, 2.15, "#2f4f8a"), span("stripe", -3.56, 3.56, 2.7, 3.05, -2.26, 2.26, "#2f4f8a")]
    return D(["police", "cop station", "police office"], "White police station with a blue band, a big blue and gold shield over the door and a blue lamp on the roof.", ly, parts=pt, hollow=("Brick",), setting=TOWN)

def town_hall(t, d): raise NotImplementedError

def gas_station(t, d):
    pad = [span("apron", -5.5, 5.5, 0, .16, -3.6, 3.6, "#8a9098"), grp("island", [span("i", 1.5, 2.6, .1, .34, -1.6, 1.6, "#d8d4c8", round=.2)], mirror="x")]
    pumps = [grp(f"pump{s}", [span("body", -.38, .38, .3, 1.75, -.28, .28, RED, round=.12), span("head", -.44, .44, 1.7, 2.1, -.34, .34, WHITE, round=.15),
                              span("screen", -.24, .24, 1.25, 1.55, .25, .31, "#2b3a4a"), ball("dot", [0, 1.9, .34], .2, YEL),
                              rod("h1", [.36, 1.35, 0], [.58, 1.35, 0], .06, DARK), rod("h2", [.58, 1.35, 0], [.62, .7, .1], .05, DARK), rod("h3", [.62, .7, .1], [.36, .55, 0], .05, DARK), span("noz", .46, .66, 1.3, 1.5, -.08, .12, DARK)], at=[s*2.05, 0, 0]) for s in (-1, 1)]
    canopy = [span("roof", -4.4, 4.4, 4.0, 4.55, -2.4, 2.4, WHITE), span("band", -4.45, 4.45, 4.12, 4.38, -2.45, 2.45, RED), *[cyl(f"col{s}", [s*2.05, 2.1, -.9], .17, 3.9, WHITE) for s in (-1, 1)]]
    # sign: a big yellow drop on a post
    sign = [rod("post", [4.9, 0, 2.6], [4.9, 3.4, 2.6], .13, "#70757d"), cyl("disc", [4.9, 4.0, 2.6], .72, .22, BLUE, axis="z"), ball("drop", [4.9, 3.85, 2.74], [.58, .58, .16], YEL),
            tri("tip", .52, .5, .14, YEL, at=(4.9, 3.96, 2.74))]
    return D(["petrol station", "filling station", "fuel station"], "Gas station with a white canopy with a red band over two fuel pumps, and a sign with a yellow drop.",
             {"Concrete": pad, "Plastic": pumps, "Steel": canopy, "Steel_sign": sign}, setting=STREET)

def mask(x, y, z, c, happy, tilt):
    eye = lambda s: ball(f"eye{s}", [s*.27, .2, .2], [.3, .17, .5], DARK, mode="sub", rotate=[0, 0, s*(18 if happy else -18)])
    mouth = grp("mouth", [cyl("o", [0, 0, 0], .42, .9, DARK, axis="z"), box("half", [0, .42 if happy else -.42, 0], [1.2, .84, 1.2], DARK, mode="sub")], at=[0, -.22 if happy else -.55, .2], mode="sub")
    return grp(f"mask{int(happy)}", [ball("face", [0, 0, 0], [1.3, 1.7, .5], c), eye(-1), eye(1), mouth], at=[x, y, z], rotate=[0, 0, tilt])

def theater(t, d):
    wall = "#a8384a"
    walls = [span("block", -4, 4, 0, 5, -3, 2.4, wall), span("fly", -2.6, 2.6, 4.9, 7.6, -.2, 2.4, wall), span("doorhole", -1.3, 1.3, .2, 2.6, 2.0, 3, DARK, mode="sub")]
    trim = [span("cornice", -4.2, 4.2, 4.8, 5.2, -3.2, 2.6, "#f3e2b0"), span("steps", -2.4, 2.4, 0, .2, 2.3, 3.8, STONE), tri("pediment", 5.6, 1.1, .9, "#f3e2b0", at=(0, 7.55, 2.05)),
            span("marquee", -2.1, 2.1, 2.85, 3.4, 2.3, 3.5, "#f3e2b0")]
    cols = columns((-3.3, -2.0, 2.0, 3.3), .15, 4.85, 2.7, .25, "#f3e2b0")
    bulbs = [ball(f"l{i}", [-1.9+i*.475, 3.12, 3.5], .2, "#fff2a0") for i in range(9)]
    door = [span("leaf", .03, 1.25, .2, 2.55, 2.1, 2.25, "#5a2a2a", mirror="x"), ball("knob", [.2, 1.35, 2.3], .15, YEL, mirror="x")]
    masks = [mask(-.75, 6.2, 2.6, "#ffd23c", True, 12), mask(.75, 6.0, 2.6, "#f6f4ee", False, -12)]
    return D(["playhouse", "theatre", "opera house"], "Red theater with cream columns, a lit marquee and two big masks, one laughing and one sad.",
             {"Brick": walls, "Marble": trim+cols, "Lamp": bulbs, "Plaster_masks": masks, "Wood_door": door}, hollow=("Brick",), setting=("town", "theatre"), parts={"door": part(["Wood_door"], "slide", [0, 1.4, 2.2], [1, 0, 0])})

def greenhouse(t, d):
    W, L_, H, R = 2.0, 3.0, 2.0, 1.2   # half width, half length, eave, roof rise
    f = "#f4f6f2"; a = math.degrees(math.atan2(R, W)); s = math.hypot(W, R)
    base = [span("wall", -W-.05, W+.05, 0, .55, -L_-.05, L_+.05, "#b8603e"), span("in", -W+.15, W-.15, .2, 1, -L_+.15, L_-.15, "#7a4a30", mode="sub"), span("gap", -.6, .6, .1, 1, L_-.3, L_+.3, DARK, mode="sub")]
    soil = [span(f"bed{s_}", s_*1.15-.45, s_*1.15+.45, .15, .4, -2.6, 2.6, "#6a4228") for s_ in (-1, 1)]
    glass = [grp("walls", [span("o", -W+.04, W-.04, .5, H, -L_+.04, L_-.04, "#bfe6f2"), span("i", -W+.11, W-.11, .3, H+.2, -L_+.11, L_-.11, "#bfe6f2", mode="sub"), span("gap", -.6, .6, .3, 2.2, L_-.3, L_+.3, "#bfe6f2", mode="sub")]),
             grp("gables", [tri("g", 2*W-.1, R-.03, .07, "#bfe6f2", at=(0, H, L_-.08))]), grp("gableb", [tri("g", 2*W-.1, R-.03, .07, "#bfe6f2", at=(0, H, -L_+.08))]),
             grp("roof", [box("pane", [W/2, H+R/2, 0], [s, .06, 2*L_], "#cdeef8", rotate=[0, 0, -a])], mirror="x")]
    fr = []
    for z in (-L_, -L_/3, L_/3, L_):
        fr += [grp(f"rib{int(z*10)}", [rod("post", [W, .5, z], [W, H, z], .07, f), rod("rafter", [W, H, z], [0, H+R, z], .07, f)], mirror="x")]
    fr += [rod("ridge", [0, H+R, -L_-.1], [0, H+R, L_+.1], .09, f), grp("eaves", [rod("e", [W, H, -L_], [W, H, L_], .07, f)], mirror="x"), grp("mids", [rod("m", [W, 1.25, -L_], [W, 1.25, L_], .045, f)], mirror="x"),
           rod("backm", [-W, 1.25, -L_], [W, 1.25, -L_], .045, f), grp("jambs", [rod("j", [.66, .1, L_], [.66, 2.25, L_], .06, f)], mirror="x"), rod("head", [-.66, 2.25, L_], [.66, 2.25, L_], .06, f)]
    door = [span("leaf", -.56, .56, .12, 2.18, L_-.04, L_+.04, f), span("hole", -.45, .45, .7, 2.05, L_-.5, L_+.5, f, mode="sub")]
    dg = [span("pane", -.46, .46, .69, 2.06, L_-.02, L_+.02, "#bfe6f2")]
    plants = [ball(f"p{i}", [s_*1.15, .66, z], [.7, .62, .7], c) for i, (s_, z, c) in enumerate(((1, -1.8, GRN), (1, 0, "#2f8f3f"), (1, 1.8, GRN), (-1, -1.6, "#2f8f3f"), (-1, .2, GRN), (-1, 1.8, "#2f8f3f")))]
    blooms = [ball(f"f{i}", [s_*1.15+.08, .97, z+.1], .18, c) for i, (s_, z, c) in enumerate(((1, -1.8, RED), (1, 1.8, PINK), (-1, .2, YEL), (-1, 1.8, ORG)))]
    return D(["glasshouse", "hothouse", "conservatory"], "Glass greenhouse with a white frame, a pitched glass roof, a brick base and green plants inside.",
             {"Brick": base, "Soil": soil, "Clear_glass": glass, "Lumber": fr, "Lumber_door": door, "Clear_glass_door": dg, "Leaf": plants, "Flower": blooms},
             setting=("garden", "farm"), parts={"door": part(["Lumber_door", "Clear_glass_door"], "hinge", [-.56, 1.2, L_], [0, 1, 0])})

def bunker(t, d):
    c, dk = "#9a9a8c", "#77776a"
    dome = [S("cylinder", "drum", [0, .8, 0], [7.0, 1.6, 5.6], c), ball("cap", [0, 1.55, 0], [7.0, 2.2, 5.6], c), span("floor", -4, 4, -3, 0, -3, 3, c, mode="sub"),
            span("porch", -1.1, 1.1, 0, 2.2, 2.0, 3.4, c, round=.08), span("doorhole", -.6, .6, 0, 1.7, 2.6, 4, DARK, mode="sub"),
            grp("slits", [box("s", [2.0, 1.45, 2.3], [1.3, .28, 1.4], DARK, mode="sub", rotate=[0, 32, 0])], mode="sub", mirror="x"), span("back_slit", -.9, .9, 1.3, 1.58, -3.2, -2.2, DARK, mode="sub")]
    lip = [grp("lips", [box("l", [2.05, 1.68, 2.3], [1.55, .18, .7], dk, rotate=[0, 32, 0])], mirror="x"), span("lintel", -.85, .85, 1.75, 2.0, 3.3, 3.55, dk),
           cyl("vent", [-1.2, 2.8, -.6], .22, .9, dk), cyl("hat", [-1.2, 3.3, -.6], .38, .14, dk)]
    hatch = [cyl("lid", [1.0, 2.62, -.3], .6, .22, "#4f6a3a", round=.2), rod("grip", [.75, 2.82, -.3], [1.25, 2.82, -.3], .06, DARK), rod("g1", [.75, 2.7, -.3], [.75, 2.82, -.3], .05, DARK), rod("g2", [1.25, 2.7, -.3], [1.25, 2.82, -.3], .05, DARK)]
    door = [span("leaf", -.58, .58, .02, 1.68, 2.85, 3.0, "#4f6a3a"), ring("wheel", -.03, .03, .26, .18, DARK)]
    door[1] = grp("wheel", [ring("r", -.03, .03, .26, .18, DARK), box("s", [0, 0, 0], [.5, .05, .07], DARK)], at=[0, .9, 3.03], rotate=[90, 0, 0])
    grass = [ball(f"tuft{i}", [x, .12, z], [.9, .45, .7], GRN) for i, (x, z) in enumerate(((-3.3, 1.2), (3.3, 1.1), (-2.4, -2.3), (2.6, -2.2), (0, -2.9)))]
    return D(["shelter", "pillbox", "underground shelter"], "Squat concrete bunker with a domed roof, narrow slits, a heavy steel door and a round hatch on top.",
             {"Concrete": dome+lip, "Steel_hatch": hatch, "Steel_door": door, "Grass": grass}, setting=("battlefield",),
             parts={"door": part(["Steel_door"], "hinge", [-.58, .9, 2.95], [0, 1, 0]), "hatch": part(["Steel_hatch"], "hinge", [1.0, 2.6, -.9], [1, 0, 0])})

def cafeteria(t, d):
    W, H, hz = 4.2, 3.4, 2.4
    walls = [span("block", -W, W, 0, H, -hz, hz, "#ffd9a0"), span("doorhole", 2.3, 3.5, 0, 2.4, hz-.4, hz+1, DARK, mode="sub"), span("front", -3.8, 1.9, .9, 2.6, hz-.5, hz+1, "#c87a4a", mode="sub")]
    gl = [span("g", -3.8, 1.9, .9, 2.6, hz-.49, hz-.42, "#bfe6f2"), span("dg", 2.4, 3.4, .2, 2.3, hz-.2, hz-.1, "#bfe6f2")]
    fr = [*[span(f"m{i}", x-.06, x+.06, .9, 2.6, hz-.45, hz-.3, "#2f9e9a") for i, x in enumerate((-1.9, .0))], span("sill", -3.95, 2.05, .75, .92, hz-.3, hz+.15, "#2f9e9a"),
          span("roof", -W-.2, W+.2, H-.05, H+.35, -hz-.2, hz+.2, "#2f9e9a"), span("jamb", 2.2, 2.35, 0, 2.5, hz-.2, hz+.1, "#2f9e9a"), span("jamb2", 3.45, 3.6, 0, 2.5, hz-.2, hz+.1, "#2f9e9a"), span("head", 2.2, 3.6, 2.35, 2.55, hz-.2, hz+.1, "#2f9e9a")]
    # inside, seen through the window: counter, trays of food
    counter = [span("counter", -3.4, 1.4, 0, 1.15, 1.0, 1.6, "#d8dee4")]
    food = [ball(f"f{i}", [x, 1.22, 1.3], [.55, .3, .42], c) for i, (x, c) in enumerate(((-2.9, RED), (-2.0, YEL), (-1.0, GRN), (0, ORG), (.9, "#c8843c")))]
    # roof sign: a tray with a bowl, a cup and a fork
    sign = [span("tray", -2.0, 2.0, H+.35, H+.55, 1.3, 2.3, "#3b78c8", round=.2), lathe("bowl", [-.7, H+1.0, 1.8], [[.35, -.45], [.8, .0], [.95, .45]], WHITE),
            ball("soup", [-.7, H+1.42, 1.8], [1.6, .55, 1.3], "#ff9a2e"), lathe("cup", [.95, H+1.1, 1.8], [[.32, -.55], [.45, .55]], RED), rod("straw", [.95, H+1.5, 1.8], [1.35, H+2.3, 1.8], .08, BLUE),
            rod("fk", [1.75, H+.5, 1.8], [1.75, H+1.3, 1.8], .09, STEEL), span("fkh", 1.55, 1.95, H+1.25, H+1.45, 1.72, 1.88, STEEL), *[span(f"tine{i}", x-.05, x+.05, H+1.4, H+1.9, 1.74, 1.86, STEEL) for i, x in enumerate((1.6, 1.75, 1.9))]]
    door = [span("leaf", 2.35, 3.45, .02, 2.36, hz-.16, hz-.02, "#e8603c"), span("hole", 2.55, 3.25, 1.0, 2.1, 0, hz+1, "#e8603c", mode="sub")]
    return D(["canteen", "lunch room", "dining hall"], "Cafeteria with a wide window showing the food counter and a roof sign of a tray with a bowl, a cup and a fork.",
             {"Brick": walls, "Clear_glass": gl, "Lumber": fr, "Steel": counter, "Food": food, "Plastic_sign": sign, "Wood_door": door}, hollow=("Brick",), setting=("school", "town"),
             parts={"door": part(["Wood_door"], "slide", [2.9, 1.2, hz-.1], [1, 0, 0])})

def subway_station(t, d):
    # an entrance: a raised curb box with a stairwell cut into it, steps going down towards -z, railing on three sides, canopy and a train sign
    slabm = [span("block", -2.2, 2.2, 0, 1.6, -3.0, 2.6, STONE), span("well", -1.4, 1.4, .2, 3, -2.2, 2.7, "#4a5058", mode="sub")]
    steps = [span(f"s{i}", -1.4, 1.4, .1, 1.6-i*.22, 2.35-i*.55, 2.9-i*.55, "#d8d4cc" if i % 2 else "#b9b4aa") for i in range(7)]
    tunnel = [span("mouth", -1.1, 1.1, .25, 1.5, -2.45, -2.19, "#14171c")]
    rail = []
    for x in (-1.75, 1.75): rail += [*[rod(f"p{x}{i}", [x, 1.55, z], [x, 2.55, z], .06, "#2a7a4a") for i, z in enumerate((-2.6, -1.55, -.5, .55, 1.6, 2.4))], rod(f"r{x}", [x, 2.55, -2.6], [x, 2.55, 2.4], .09, "#2a7a4a")]
    rail += [rod("back", [-1.75, 2.55, -2.6], [1.75, 2.55, -2.6], .09, "#2a7a4a"), *[rod(f"bp{i}", [x, 1.55, -2.6], [x, 2.55, -2.6], .06, "#2a7a4a") for i, x in enumerate((-.85, 0, .85))],
             grp("hand", [rod("h", [1.25, 2.45, 2.5], [1.25, 1.0, -1.2], .06, YEL)], mirror="x"), grp("hp", [rod("a", [1.25, 1.5, 2.5], [1.25, 2.45, 2.5], .05, YEL), rod("b", [1.25, .2, -1.2], [1.25, 1.0, -1.2], .05, YEL)], mirror="x")]
    # sign: round blue plate with a little train
    sx, sy, sz = -1.9, 3.9, 2.4
    pole = [rod("pole", [sx, 1.5, sz], [sx, 3.4, sz], .1, "#2a7a4a"), cyl("disc", [sx, sy, sz], .8, .2, BLUE, axis="z")]
    train = [grp("t", [box("car", [0, .06, .14], [.8, .82, .1], WHITE, round=.2), box("w1", [-.19, .2, .2], [.26, .26, .06], "#2b3a4a"), box("w2", [.19, .2, .2], [.26, .26, .06], "#2b3a4a"),
                        ball("l1", [-.2, -.16, .2], [.13, .13, .07], YEL), ball("l2", [.2, -.16, .2], [.13, .13, .07], YEL), box("r1", [-.24, -.47, .14], [.1, .26, .08], WHITE, rotate=[0, 0, -30]), box("r2", [.24, -.47, .14], [.1, .26, .08], WHITE, rotate=[0, 0, 30])], at=[sx, sy, sz])]
    return D(["subway", "metro station", "underground station"], "Subway entrance with stairs going down into a dark tunnel, a green railing and a blue sign with a train.",
             {"Concrete": slabm+steps+tunnel, "Steel": rail+pole, "Plastic_sign": train}, setting=STREET)

# ---------------------------------------------------------------- street and park
def dumpster(t, d):
    g, dk = "#2f8f5a", "#1f6a42"
    body = [span("tub", -1.0, 1.0, .22, 1.25, -.6, .6, g), box("slant", [0, .2, .72], [2.4, .55, .5], g, mode="sub", rotate=[-40, 0, 0]), span("in", -.93, .93, .3, 2, -.53, .53, dk, mode="sub"),
            span("rim", -1.04, 1.04, 1.17, 1.28, -.64, .64, dk), span("rimin", -.93, .93, 1, 2, -.53, .53, dk, mode="sub"),
            grp("ribs", [box("r", [0, .75, .61], [.09, .8, .06], dk)], at=[0, 0, 0], repeat=lin(3, 1, 1, .6, 0, 0)), grp("pockets", [box("p", [1.04, .9, 0], [.12, .22, .7], dk)], mirror="x")]
    lids = [grp(f"l{s}", [box("flap", [s*.5, 1.33, 0], [.98, .08, 1.3], "#3a4048", rotate=[7, 0, 0]), box("grip", [s*.5, 1.34, .66], [.4, .07, .09], DARK)]) for s in (-1, 1)]
    wh = [grp("w", [cyl("wheel", [.78, .12, .42], .12, .1, TYRE, axis="x"), box("fork", [.78, .2, .42], [.14, .1, .12], "#70757d")], mirror="x"), grp("wb", [cyl("wheel", [.78, .12, -.42], .12, .1, TYRE, axis="x"), box("fork", [.78, .2, -.42], [.14, .1, .12], "#70757d")], mirror="x")]
    return D(["skip", "trash bin", "garbage bin"], "Big green steel dumpster on little wheels with two dark lids.", {"Steel": body, "Plastic_lid": lids, "Rubber": wh},
             setting=STREET, hollow=("Steel",), parts={"lid": part(["Plastic_lid"], "hinge", [0, 1.3, -.64], [1, 0, 0])})

def birdbath(t, d):
    st = "#cfc8b8"
    body = [lathe("foot", [0, .08, 0], [[.27, -.08], [.24, .02], [.13, .08]], st), lathe("stem", [0, .42, 0], [[.12, -.3], [.075, -.1], [.07, .12], [.14, .3]], st),
            lathe("bowl", [0, .8, 0], [[.14, -.1], [.33, -.02], [.42, .08]], st), lathe("hollow", [0, .86, 0], [[.12, -.08], [.30, .0], [.37, .08]], st, mode="sub"), ring("rim", .85, .9, .435, .36, st)]
    water = [lathe("water", [0, .82, 0], [[.20, -.035], [.335, .025], [.355, .045]], "#3fa8e8")]
    bird = [ball("b", [.36, .97, .12], [.11, .11, .17], "#e8453c"), ball("h", [.37, 1.04, .19], .09, "#e8453c"), tri("beak", .035, .06, .03, YEL, at=(.375, 1.035, .235), rotate=[90, 0, 0]),
            box("tail", [.35, .99, .0], [.05, .02, .14], "#b02a22", rotate=[35, 0, 0]), grp("eyes", [ball("e", [.035, 0, 0], .022, DARK)], at=[.37, 1.06, .225]), rod("leg", [.36, .88, .12], [.36, .94, .12], .014, DARK)]
    return D(["bird bath", "bird fountain"], "Stone birdbath with a round basin of blue water and a little red bird on the rim.", {"Stone": body, "Clear_glass": water, "Feather": bird}, setting=("garden",))

def swimming_pool(t, d):
    edge = "#f1ede2"
    shell = [span("wall", -3, 3, 0, 1.0, -2, 2, "#57b7d8", round=.12), span("in", -2.7, 2.7, .15, 2, -1.7, 1.7, "#8fd4ea", mode="sub")]
    cop = [span("cop", -3.15, 3.15, .95, 1.12, -2.15, 2.15, edge, round=.2), span("hole", -2.7, 2.7, .5, 2, -1.7, 1.7, edge, mode="sub")]
    water = [span("water", -2.72, 2.72, .14, .88, -1.72, 1.72, "#2f9fe8")]
    lad = [grp("rails", [rod("up", [.3, .5, 1.62], [.3, 1.6, 1.62], .06, CHROME), rod("over", [.3, 1.6, 1.62], [.3, 1.6, 2.3], .06, CHROME), rod("down", [.3, 1.6, 2.3], [.3, .05, 2.3], .06, CHROME)], at=[1.4, 0, 0]),
           grp("rails2", [rod("up", [-.3, .5, 1.62], [-.3, 1.6, 1.62], .06, CHROME), rod("over", [-.3, 1.6, 1.62], [-.3, 1.6, 2.3], .06, CHROME), rod("down", [-.3, 1.6, 2.3], [-.3, .05, 2.3], .06, CHROME)], at=[1.4, 0, 0]),
           *[rod(f"rung{i}", [1.1, y, 2.3], [1.7, y, 2.3], .045, CHROME) for i, y in enumerate((.3, .65))]]
    ball_ = [ball("ball", [-1.2, 1.0, -.3], .6, RED), *[ball(f"p{i}", [-1.2+.2*math.cos(a), 1.12, -.3+.2*math.sin(a)], .24, c) for i, (a, c) in enumerate(((0, WHITE), (2.1, YEL), (4.2, BLUE)))]]
    return D(["pool", "paddling pool"], "Small swimming pool full of blue water with a white rim, a ladder and a beach ball floating.",
             {"Ceramic": shell, "Concrete": cop, "Clear_glass": water, "Steel": lad, "Plastic": ball_}, setting=("garden",))

ASPH, LINE = "#4a4f57", "#f4f4ee"
def crosswalk(t, d):
    base = [span("asphalt", -2, 2, 0, .14, -2, 2, ASPH)]
    paint = [span(f"z{i}", -1.75+i*.78, -1.75+i*.78+.4, .1, .17, -1.4, 1.4, LINE) for i in range(5)]+[span("stop", -2, 2, .1, .17, 1.65, 1.8, LINE), span("stop2", -2, 2, .1, .17, -1.8, -1.65, LINE)]
    return D(["zebra crossing", "pedestrian crossing", "crossing"], "Flat square of road with wide white zebra stripes.", {"Asphalt": base, "Plaster": paint}, setting=("street", "road"))

def road(t, d):
    base = [span("asphalt", -3, 3, 0, .14, -4, 4, ASPH)]
    paint = [*[span(f"dash{i}", -.1, .1, .1, .17, -3.55+i*2, -2.45+i*2, YEL) for i in range(4)], grp("edges", [span("e", 2.5, 2.68, .1, .17, -4, 4, LINE)], mirror="x")]
    return D(["highway", "street", "driveway", "road piece"], "Straight piece of dark road with white edge lines and a dashed yellow centre line.", {"Asphalt": base, "Plaster": paint}, setting=("street", "road"))

def sidewalk(t, d):
    base = [span("slab", -1, 1, 0, .16, -2, 2, "#c4c4bc"), span("j0", -.02, .02, .11, .3, -3, 3, "#8a8a84", mode="sub"),
            *[span(f"j{i}", -2, 2, .11, .3, z-.02, z+.02, "#8a8a84", mode="sub") for i, z in enumerate((-1, 0, 1))]]
    curb = [span("curb", 1.0, 1.25, 0, .22, -2, 2, "#8f9096", round=.15), span("joint", .9, 1.4, .1, .3, -.015, .015, "#66676c", mode="sub")]
    return D(["pavement", "footpath", "walkway"], "Straight piece of paved sidewalk with a kerb along one side.", {"Concrete": base, "Stone": curb}, setting=STREET)

def billboard(t, d):
    post = [grp("p", [rod("post", [1.7, 0, -.1], [1.7, 2.4, -.1], .16, "#70757d"), cyl("foot", [1.7, .08, -.1], .36, .16, "#8d9298")], mirror="x"), span("cross", -1.7, 1.7, 1.3, 1.45, -.14, -.02, "#70757d")]
    board = [span("board", -2.9, 2.9, 2.2, 5.2, -.14, .06, WHITE), span("walk", -3.0, 3.0, 2.0, 2.2, -.2, .5, "#70757d")]
    sky = [span("sky", -2.7, 2.7, 2.4, 5.0, .05, .09, "#7fccf4")]
    hill = lambda n, x, r, c, z: grp(n, [cyl("h", [x, 2.4-r*.45, 0], r, .05, c, axis="z"), box("clip", [0, 3.7, 0], [5.4, 2.6, 1], c, mode="intersect")], at=[0, 0, z])
    pic = [hill("far", 1.0, 2.0, "#3fae5a", .11), hill("near", -1.3, 1.75, "#7fc43c", .14), cyl("sun", [1.5, 4.25, .12], .5, .08, YEL, axis="z"),
           *[rod(f"ray{i}", [1.5+.62*math.cos(a), 4.25+.62*math.sin(a), .11], [1.5+.85*math.cos(a), 4.25+.85*math.sin(a), .11], .06, ORG) for i, a in enumerate(np.arange(8)*math.tau/8)],
           *[ball(f"cl{i}", [x, y, .11], [.7, .4, .08], WHITE) for i, (x, y) in enumerate(((-1.7, 4.45), (-1.2, 4.55), (-.75, 4.45)))]]
    lamps_ = [grp("lamp", [rod("arm", [1.6, 5.2, -.05], [1.6, 5.5, .45], .05, DARK), box("head", [1.6, 5.48, .5], [.4, .16, .2], DARK)], mirror="x")]
    return D(["hoarding", "advertising sign", "big sign"], "Billboard on two steel posts showing a picture of a yellow sun over green hills.", {"Steel": post+lamps_, "Lumber": board, "Paper": sky+pic}, setting=STREET)

def scoreboard(t, d):
    post = [grp("p", [rod("post", [1.4, 0, 0], [1.4, 1.7, 0], .15, "#70757d"), cyl("foot", [1.4, .07, 0], .32, .14, "#8d9298")], mirror="x")]
    board = [span("board", -2.2, 2.2, 1.6, 4.0, -.2, .15, "#1f4a8a", round=.04), span("panel", -2.0, -.15, 1.8, 3.8, .1, .3, "#14171c", mode="sub"), span("panel2", .15, 2.0, 1.8, 3.8, .1, .3, "#14171c", mode="sub"),
             span("cap", -2.35, 2.35, 3.95, 4.2, -.25, .25, RED)]
    def dot(n, x, y, c): return ball(n, [x, y, .12], [.36, .36, .16], c)
    dots = [dot(f"l{i}{j}", -1.66+i*.45, 2.2+j*.55, "#ffcf2a" if (i+j*4) < 9 else "#3a3f48") for i in range(4) for j in range(3)] + [dot(f"r{i}{j}", .31+i*.45, 2.2+j*.55, "#4fe06a" if (i+j*4) < 6 else "#3a3f48") for i in range(4) for j in range(3)]
    dots += [dot("red", -1.07, 3.6, RED), dot("blue", 1.07, 3.6, "#3fc0ff"), ball("clock", [0, 4.55, 0], [.7, .7, .3], "#ffcf2a")]
    return D(["score board", "scores"], "Stadium scoreboard on two posts with rows of coloured dots for the two teams.", {"Steel": post+board, "Lamp": dots}, setting=("arena", "school"))

def maze(t, d):
    g = "#3f9a3a"
    base = [span("lawn", -4, 4, 0, .15, -4, 4, "#d8c48a")]
    # wall runs (x0, x1, z0, z1) on a unit grid
    runs = [(-4, -.6, 3.5, 4), (.6, 4, 3.5, 4), (-4, 4, -4, -3.5), (-4, -3.5, -4, 4), (3.5, 4, -4, 4),
            (-2.5, 1.5, 2.0, 2.5), (-2.5, -2.0, -1.0, 2.5), (2.4, 2.9, -1.0, 2.5), (2.4, 4, -1.6, -1.0), (-2.5, -.4, -1.0, -.5), (.6, 1.4, -1.0, -.5), (-1.0, 1.4, .6, 1.1), (.9, 1.4, -1.0, 1.1),
            (-4, -1.2, -2.5, -2.0), (0, 2.9, -2.5, -2.0), (0, .5, -3.6, -2.0)]
    hedge = [span(f"h{i}", x0, x1, .1, 1.3, z0, z1, g, round=.25) for i, (x0, x1, z0, z1) in enumerate(runs)]
    flag = [rod("pole", [0, .1, 0], [0, 2.0, 0], .08, "#8a5a32"), tri("flag", .8, .7, .08, RED, at=(.05, 1.62, 0), rotate=[0, 0, -90])]
    return D(["hedge maze", "labyrinth"], "Small square hedge maze with one way in and a red flag in the middle.", {"Gravel": base, "Leaf": hedge, "Wood": flag}, setting=("garden",))

def escalator(t, d):
    n, rise, run_ = 10, .3, .45
    a = math.degrees(math.atan2(rise, run_)); L_ = math.hypot(n*rise, n*run_)
    def y_of(z): return .35+(2.25-z)*rise/run_
    steps = [span(f"s{i}", -.7, .7, .05, .35+(i+1)*rise*1.0, 2.25-(i+1)*run_, 2.25-i*run_, "#8d949c" if i % 2 else "#a8b0b8") for i in range(n)]
    lips = [span(f"l{i}", -.7, .7, .31+(i+1)*rise, .37+(i+1)*rise, 2.25-i*run_-.1, 2.25-i*run_+.01, YEL) for i in range(n)]
    land = [span("low", -.95, .95, 0, .35, 2.2, 3.3, "#70757d"), span("high", -.95, .95, 0, .35+n*rise, -3.3, 2.25-n*run_+.01, "#70757d")]
    side = []
    zt, yt = 2.25-n*run_, .35+n*rise
    for s in (-1, 1):
        x = s*.82
        side += [box(f"panel{s}", [x, (.9+yt+.55)/2, (2.25+zt)/2], [.14, .9, L_+.2], "#d3dbe2", rotate=[a, 0, 0]),
                 span(f"lowp{s}", x-.07, x+.07, .3, 1.3, 2.2, 2.9, "#d3dbe2"), span(f"highp{s}", x-.07, x+.07, yt-.1, yt+1.05, zt-.7, zt+.05, "#d3dbe2")]
    hand = [grp("h", [rod("lo", [.82, 1.35, 3.0], [.82, 1.35, 2.3], .11, DARK), rod("up", [.82, 1.35, 2.3], [.82, yt+1.1, zt], .11, DARK), rod("top", [.82, yt+1.1, zt], [.82, yt+1.1, zt-.75], .11, DARK)], mirror="x")]
    return D(["moving stairs", "moving staircase"], "Escalator with grey steps edged in yellow, silver sides and black moving handrails.",
             {"Steel": steps+land+side, "Plastic": lips, "Rubber": hand}, setting=("town",))

def elevator(t, d):
    fr = "#d8b060"
    shaft = [span("box", -1.4, 1.4, 0, 3.6, -1.6, .2, "#8fa0b4"), span("cab", -1.0, 1.0, .12, 2.6, -1.3, 1, "#c8743c", mode="sub"), span("ind", -.6, .6, 3.0, 3.4, .1, 1, "#2b3038", mode="sub")]
    trim = [span("jl", -1.15, -.98, 0, 2.7, .15, .3, fr), span("jr", .98, 1.15, 0, 2.7, .15, .3, fr), span("hd", -1.15, 1.15, 2.58, 2.78, .15, .3, fr), span("sill", -1.1, 1.1, 0, .14, -.1, .4, "#70757d"), span("top", -1.55, 1.55, 3.55, 3.75, -1.75, .35, "#5a6478")]
    rail = [rod("rail", [-.95, 1.1, -1.2], [.95, 1.1, -1.2], .05, CHROME), *[rod(f"rb{s}", [s*.7, 1.1, -1.32], [s*.7, 1.1, -1.2], .04, CHROME) for s in (-1, 1)]]
    lights = [tri("up", .3, .28, .1, "#4fe06a", at=(-.25, 3.06, .14)), tri("dn", .3, .28, .1, "#ff5040", at=(.25, 3.34, .14), rotate=[0, 0, 180])]
    btn = [span("plate", 1.18, 1.36, 1.0, 1.55, .18, .26, CHROME), ball("b1", [1.27, 1.4, .27], .11, YEL), ball("b2", [1.27, 1.16, .27], .11, YEL)]
    doors = {f"Steel_door_{n}": [span("leaf", x0, x1, .12, 2.6, .0, .12, "#d3dbe2"), span("line", (x0+x1)/2-.015, (x0+x1)/2+.015, .3, 2.45, .09, .2, "#8a949c", mode="sub")] for n, x0, x1 in (("l", -1.0, -.45), ("r", .45, 1.0))}
    return D(["lift"], "Elevator with its sliding silver doors half open, showing the wooden cab, with arrows above and buttons beside.",
             {"Concrete": shaft, "Brass": trim, "Steel_rail": rail+btn, "Lamp": lights, **doors}, setting=("town",), hollow=("Concrete",),
             parts={"left_door": part(["Steel_door_l"], "slide", [-.72, 1.3, .06], [-1, 0, 0]), "right_door": part(["Steel_door_r"], "slide", [.72, 1.3, .06], [1, 0, 0])})

# ---------------------------------------------------------------- vehicles
def veh(aka, about, layers, parts=None, **o):
    o.setdefault("setting", STREET); return D(aka, about, layers, parts=parts, **o)

def bumpers(hw, L2, y=.4, c=CHROME): return [span("bf", -hw-.02, hw+.02, y-.08, y+.08, L2-.12, L2+.08, c, round=.5), span("bb", -hw-.02, hw+.02, y-.08, y+.08, -L2-.08, -L2+.12, c, round=.5)]

def convertible(t, d):
    c, seat, hw, L2 = "#e8362c", "#f0d8a8", .9, 2.1
    mass = [grp("low", [span("tub", -hw, hw, .25, .95, -L2, L2, c, round=.32), box("hood", [0, 1.22, 1.55], [2.2, .55, 1.6], c, mode="sub", rotate=[7, 0, 0]), box("boot", [0, 1.24, -1.75], [2.2, .55, 1.2], c, mode="sub", rotate=[-5, 0, 0])])]
    layers, parts = carbody(mass, [], (1.35, -1.32), .37, .27, .8, hw, c, rim=CHROME, trim=CHROME, trim_layer="Aluminium_trim")
    layers["Steel"] += [span("cockpit", -.74, .74, .6, 1.6, -1.15, .5, "#7a5a40", mode="sub")]
    layers["Leather"] = [span("floor", -.74, .74, .55, .66, -1.14, .49, "#8a5a34"), *[grp(f"s{i}", [span("base", -.3, .3, .62, .82, -.2, .28, seat, round=.3), box("back", [0, 1.05, -.26], [.6, .62, .18], seat, rotate=[-10, 0, 0], round=.3)], at=[x, 0, z]) for i, (x, z) in enumerate(((-.38, -.05), (.38, -.05), (-.38, -.75), (.38, -.75)))]]
    layers["Aluminium_trim"] += [*bumpers(hw, L2), rod("wsl", [.74, .92, .62], [.7, 1.42, .36], .045, CHROME, mirror="x"), rod("wst", [-.7, 1.42, .36], [.7, 1.42, .36], .045, CHROME),
                                 grp("steer", [ring("o", -.025, .025, .2, .14, DARK), box("sp", [0, 0, 0], [.34, .035, .05], DARK)], at=[-.38, 1.08, .28], rotate=[-55, 0, 0]), rod("col", [-.38, .7, .55], [-.38, 1.08, .28], .035, DARK),
                                 span("stripe", hw-.02, hw+.012, .66, .72, -.55, .65, CHROME, mirror="x")]
    layers["Clear_glass"] = [box("screen", [0, 1.17, .49], [1.42, .52, .035], "#9fd4f0", rotate=[-28, 0, 0])]
    layers["Plastic_lights"] = lamps(.6, .66, L2-.02, -L2+.02, .13)
    return veh(["cabriolet", "open top car"], "Red convertible car with its top down, cream seats and a slanted windscreen.", layers, parts, hollow=("Steel",))

def station_wagon(t, d):
    c, wood, hw, L2 = "#7fc4d8", "#a86a32", .9, 2.2
    mass = [grp("low", [span("tub", -hw, hw, .25, .98, -L2, L2, c, round=.25), box("hood", [0, 1.24, 1.6], [2.2, .55, 1.5], c, mode="sub", rotate=[6, 0, 0])]),
            grp("cab", [span("house", -.83, .83, .9, 1.66, -L2+.03, .9, c, round=.14), box("screen", [0, 1.75, 1.06], [2.2, 1.4, .6], c, mode="sub", rotate=[-36, 0, 0])])]
    wins = [grp("side", [span("w", .5, 1.2, 1.1, 1.48, a, b, c, round=.15) for a, b in ((-.02, .55), (-.92, -.12), (-1.95, -1.02))], mirror="x"), span("front", -.68, .68, 1.1, 1.5, .5, 1.3, c), span("rear", -.66, .66, 1.1, 1.48, -2.6, -2.0, c)]
    layers, parts = carbody(mass, wins, (1.42, -1.38), .36, .25, .8, hw, c, rim=CHROME, trim=CHROME, trim_layer="Aluminium_trim")
    layers["Lumber"] = [span("panel", hw-.04, hw+.025, .56, .84, -.85, .85, wood, mirror="x"), span("back", -.62, .62, .56, .84, -L2-.025, -L2+.04, wood)]
    layers["Aluminium_trim"] += [*bumpers(hw, L2), grp("rack", [rod("rail", [.62, 1.76, -1.9], [.62, 1.76, .2], .035, CHROME), *[rod(f"f{i}", [.62, 1.62, z], [.62, 1.76, z], .03, CHROME) for i, z in enumerate((-1.8, -.8, .1))]], mirror="x"),
                                 *[rod(f"x{i}", [-.62, 1.76, z], [.62, 1.76, z], .03, CHROME) for i, z in enumerate((-1.8, -.8, .1))], span("grille", -.3, .3, .55, .74, L2-.08, L2+.012, CHROME, round=.2)]
    layers["Plastic_lights"] = lamps(.62, .7, L2-.02, -L2+.02, .12)
    return veh(["estate car", "wagon car", "family car"], "Long pale blue station wagon with wood side panels, a roof rack and a big boot with windows.", layers, parts, hollow=("Steel",))

def race_car(t, d):
    c, w2 = "#2f6fe0", WHITE
    body = [span("tub", -.42, .42, .22, .72, -1.5, .8, c, round=.4), grp("nose", [lathe("n", [0, 0, 0], [[.36, -.85], [.27, 0], [.1, .85]], c, rotate=[90, 0, 0])], at=[0, .43, 1.5]),
            grp("pods", [span("p", .38, .76, .2, .56, -.95, .35, c, round=.4)], mirror="x"), span("cockpit", -.27, .27, .5, 1.0, -.45, .35, DARK, mode="sub"), ball("hump", [0, .72, -.85], [.52, .62, 1.1], c)]
    wing = [span("front", -.95, .95, .16, .24, 2.1, 2.55, w2), grp("fe", [span("e", .9, 1.0, .14, .42, 2.05, 2.55, RED)], mirror="x"),
            span("rear", -.8, .8, 1.02, 1.12, -1.95, -1.5, w2), grp("re", [span("e", .76, .86, .82, 1.2, -1.98, -1.46, RED)], mirror="x"), grp("st", [rod("s", [.3, .5, -1.55], [.3, 1.05, -1.75], .05, DARK)], mirror="x"),
            span("stripe", -.1, .1, .5, .735, .42, .82, w2)]
    driver = [ball("helmet", [0, .93, -.12], .44, YEL), span("visor", -.16, .16, .9, 1.02, .02, .14, DARK)]
    arms = [rod(f"ax{i}", [-.85, y, z], [.85, y, z], .045, DARK) for i, (y, z) in enumerate(((.33, 1.45), (.38, -1.2)))]+[grp("ex", [rod("e", [.2, .5, -1.5], [.2, .5, -1.85], .08, "#9aa4ad")], mirror="x")]
    layers = {"Plastic": body, "Plastic_wings": wing, "Plastic_helmet": driver, "Steel": arms}; parts = {}
    for i, (x, z, R, W) in enumerate(((.86, 1.45, .33, .34), (-.86, 1.45, .33, .34), (.86, -1.2, .38, .46), (-.86, -1.2, .38, .46)), 1):
        ty, rim = wheel(x, R, z, R, W, "#d3dbe2"); layers[f"Rubber_wheel_{i}"], layers[f"Steel_wheel_{i}"] = ty, rim
        parts[f"wheel_{i}"] = part([f"Rubber_wheel_{i}", f"Steel_wheel_{i}"], "spin", [x, R, z], [1, 0, 0])
    return veh(["racing car", "formula car", "speed car"], "Low blue racing car with a pointed nose, wide front and rear wings, fat open wheels and a driver's helmet.", layers, parts, setting=("arena",))

def steamroller(t, d):
    c, dk = "#ffc21c", "#3a4048"
    layers = {"Steel": [span("frame", -.7, .7, .75, 1.3, -1.5, .5, c, round=.15), span("engine", -.62, .62, 1.25, 1.85, -.35, .55, c, round=.3), span("neck", -.2, .2, 1.1, 1.45, .4, 1.3, c),
                        grp("yoke", [span("y", .86, 1.0, .65, 1.45, 1.08, 1.32, c, round=.3), span("top", 0, 1.0, 1.35, 1.5, 1.08, 1.32, c)], mirror="x"),
                        grp("fender", [span("f", .7, 1.0, 1.35, 1.5, -1.5, -.5, c, round=.3)], mirror="x"), cyl("pipe", [.35, 2.2, .25], .09, .8, dk), cyl("cap", [.35, 2.62, .25], .13, .1, dk)],
              "Steel_cab": [grp("p", [rod("post", [.62, 1.25, -.45], [.62, 2.55, -.45], .055, dk), rod("post2", [.62, 1.25, -1.4], [.62, 2.55, -1.4], .055, dk)], mirror="x"), span("roof", -.82, .82, 2.5, 2.66, -1.65, -.2, c, round=.3)],
              "Leather": [span("seat", -.28, .28, 1.28, 1.45, -1.25, -.85, dk, round=.3), span("back", -.28, .28, 1.4, 1.95, -1.4, -1.22, dk, round=.3)],
              "Plastic": [ball("beacon", [0, 2.72, -.9], .24, ORG), zcyl("head", [.4, 1.65, .55], .11, .08, "#fffbe0", mirror="x")],
              "Steel_drum": [xcyl("drum", [0, .65, 1.2], .65, 1.68, "#aab2ba", round=.06), xcyl("face", [0, .65, 1.2], .42, 1.72, "#8a949c"), xcyl("hub", [0, .65, 1.2], .12, 1.95, dk)],
              "Steel_roller": [xcyl("drum", [s*.62, .65, -1.0], .65, .55, "#aab2ba", round=.08) for s in (-1, 1)]+[xcyl("face", [s*.66, .65, -1.0], .4, .52, "#8a949c") for s in (-1, 1)]+[xcyl("axle", [0, .65, -1.0], .12, 1.9, dk)]}
    layers["Steel"] += [rod("col", [-.25, 1.25, -.4], [-.25, 1.8, -.65], .04, dk)]
    layers["Steel_cab"] += [grp("steer", [ring("o", -.025, .025, .2, .14, dk), box("sp", [0, 0, 0], [.34, .04, .05], dk)], at=[-.25, 1.82, -.66], rotate=[-35, 0, 0])]
    layers["Steel_cab"] += [rod("stem", [-.25, 1.7, -.6], [-.25, 1.82, -.66], .04, dk)]
    parts = {"front_drum": part(["Steel_drum"], "spin", [0, .65, 1.2], [1, 0, 0]), "rear_drum": part(["Steel_roller"], "spin", [0, .65, -1.0], [1, 0, 0])}
    return veh(["road roller", "roller"], "Yellow steamroller with a huge smooth steel drum in front, a canopy over the seat and an exhaust pipe.", layers, parts)

def snowplow(t, d):
    c, dk = "#ff8a1f", "#3a4048"
    steel = [span("cab", -.95, .95, .85, 2.6, -.4, 1.1, c, round=.14), span("hood", -.75, .75, .85, 1.6, 1.0, 1.95, c, round=.2), span("bed", -1.0, 1.0, .85, 1.55, -2.3, -.45, "#c8641a"), span("bedin", -.88, .88, 1.0, 2, -2.18, -.58, "#8a4a1a", mode="sub"),
             span("chassis", -.55, .55, .55, .9, -2.2, 2.0, dk), span("wfront", -.8, .8, 1.75, 2.35, .9, 1.3, DARK, mode="sub"), span("wside", -1.2, 1.2, 1.75, 2.35, -.15, .8, DARK, mode="sub"), span("wback", -.7, .7, 1.75, 2.3, -.6, -.3, DARK, mode="sub")]
    glass = [span("gf", -.8, .8, 1.75, 2.35, .98, 1.04, "#9fd4f0"), grp("gs", [span("g", .86, .91, 1.75, 2.35, -.15, .8, "#9fd4f0")], mirror="x"), span("gb", -.7, .7, 1.75, 2.3, -.34, -.3, "#9fd4f0")]
    blade = [grp("blade", [grp("curve", [xcyl("o", [0, 0, 0], .8, 3.0, YEL), xcyl("i", [0, .0, .22], .74, 3.2, "#e0a010", mode="sub"), box("back", [0, 0, .7], [3.4, 2, 1.4], YEL, mode="sub")], at=[0, 0, .4]),
                           box("edge", [0, -.72, .1], [3.02, .12, .22], dk), *[box(f"stripe{i}", [x, 0, -.4], [.3, 1.3, .1], RED) for i, x in enumerate((-1.1, 0, 1.1))]], at=[0, .84, 2.55], rotate=[0, 12, 0])]
    arms = [grp("arm", [rod("a", [.45, .72, 1.8], [.45, .72, 2.5], .09, dk)], mirror="x")]
    snow = [ball(f"sn{i}", [x, 1.45, z], [.9, .6, .8], WHITE) for i, (x, z) in enumerate(((-.35, -1.0), (.3, -1.35), (-.1, -1.75)))]
    lights = [ball("beacon", [0, 2.72, .3], .3, YEL), *lamps(.5, 1.25, 1.94, -2.3)]
    layers = {"Steel": steel+arms, "Clear_glass": glass, "Steel_blade": blade, "Snow": snow, "Plastic_lights": lights}; parts = {}
    wheels(layers, parts, [(1.0, 1.25), (-1.0, 1.25), (1.0, -1.45), (-1.0, -1.45)], .55, .4)
    layers["Steel"] += [rod(f"axle{i}", [-1.0, .55, z], [1.0, .55, z], .09, dk) for i, z in enumerate((1.25, -1.45))]
    return veh(["snow plow", "snow plough", "plow truck"], "Orange snow plow truck with a wide curved yellow blade in front and a flashing lamp on the cab.", layers, parts)

def bobsled(t, d):
    c = "#e8362c"
    hull = [span("hull", -.42, .42, .2, .72, -1.3, .7, c, round=.5), grp("nose", [lathe("n", [0, 0, 0], [[.42, -.55], [.32, .1], [.08, .6]], c, rotate=[90, 0, 0])], at=[0, .44, 1.1]),
            span("cockpit", -.3, .3, .45, 1.2, -1.15, .35, "#7a1f1a", mode="sub"), grp("stripe", [span("s", .405, .432, .42, .52, -1.1, .65, WHITE)], mirror="x")]
    run_ = [grp("runner", [rod("r", [.42, .06, -1.35], [.42, .06, 1.25], .055, CHROME), rod("tip", [.42, .06, 1.25], [.42, .25, 1.55], .055, CHROME), rod("s1", [.42, .06, .7], [.3, .3, .7], .05, CHROME), rod("s2", [.42, .06, -.9], [.3, .3, -.9], .05, CHROME)], mirror="x")]
    seats = [span("s1", -.26, .26, .45, .56, -.3, .1, DARK), span("s2", -.26, .26, .45, .56, -1.05, -.65, DARK)]
    push = [grp("push", [rod("u", [.32, .55, -1.2], [.32, .95, -1.45], .045, CHROME)], mirror="x"), rod("bar", [-.32, .95, -1.45], [.32, .95, -1.45], .05, CHROME), rod("yoke", [-.26, .68, .42], [.26, .68, .42], .035, CHROME), rod("yk", [0, .5, .46], [0, .68, .42], .035, CHROME)]
    return veh(["bobsleigh", "bob sled"], "Red bobsled with a pointed nose, a two-seat cockpit, silver runners and a push bar.", {"Plastic": hull, "Steel": run_+push, "Rubber": seats}, setting=("mountain", "arena"))

def hovercraft(t, d):
    c = "#f2b01c"
    oval = lambda n, y0, y1, a, b, col, **k: S("cylinder", n, [0, (y0+y1)/2, 0], [a, y1-y0, b], col, **k)
    skirt = [oval("lo", .0, .3, 2.5, 4.1, "#2b2d31", round=.4), oval("hi", .22, .62, 2.85, 4.45, "#2b2d31", round=.5)]
    deck = [oval("deck", .55, .88, 2.5, 4.1, c, round=.3), span("well", -.7, .7, .72, 1.4, -.3, 1.2, "#8a6a20", mode="sub"), span("bow", -.6, .6, .75, 1.0, 1.25, 1.75, c, round=.4)]
    cab = [span("seat", -.5, .5, .72, 1.0, -.2, .25, RED, round=.3), span("back", -.5, .5, .9, 1.4, -.32, -.14, RED, round=.3)]
    glass = [box("screen", [0, 1.12, 1.22], [1.42, .55, .06], "#9fd4f0", rotate=[-28, 0, 0])]
    fan = [grp("duct", [zcyl("o", [0, 0, 0], .82, .42, WHITE), zcyl("i", [0, 0, 0], .68, .8, "#c9d2da", mode="sub")], at=[0, 1.72, -1.45]), grp("st", [rod("s", [.4, .8, -1.45], [.5, 1.1, -1.45], .09, WHITE)], mirror="x"),
           grp("rud", [box("r", [.34, 1.72, -1.82], [.07, 1.35, .3], RED)], mirror="x")]
    blades = [zcyl("hub", [0, 1.72, -1.45], .15, .24, DARK), *[box(f"b{i}", [0, 1.72, -1.45], [.19, 1.4, .06], DARK, rotate=[0, 0, i*60]) for i in range(3)], rod("sh", [-.7, 1.72, -1.54], [.7, 1.72, -1.54], .045, DARK)]
    return veh(["hover craft", "hover boat"], "Hovercraft with a black rubber air skirt, a yellow deck, a windscreen and a big fan at the back.",
               {"Rubber": skirt, "Plastic": deck+fan, "Leather": cab, "Clear_glass": glass, "Steel_fan": blades}, {"fan": part(["Steel_fan"], "spin", [0, 1.72, -1.45], [0, 0, 1])}, mount="water", setting=("harbour",))

def airboat(t, d):
    hull = [span("hull", -1.0, 1.0, 0, .55, -2.0, 1.6, "#3f8a5a", round=.15), tri("bow", 2.0, 1.0, .5, "#3f8a5a", at=(0, .28, 1.55), rotate=[90, 0, 0]),
            span("in", -.86, .86, .22, 1, -1.85, 1.55, "#d8c090", mode="sub")]
    seat = [span("post", -.1, .1, .2, 1.35, -.45, -.25, DARK), span("seat", -.35, .35, 1.3, 1.45, -.55, -.1, RED, round=.3), span("back", -.35, .35, 1.4, 1.95, -.62, -.48, RED, round=.3),
            span("bench", -.7, .7, .2, .55, .5, .9, RED, round=.2)]
    cy, cz = 1.55, -1.5
    cage = [grp("ring", [zcyl("o", [0, 0, 0], 1.12, .14, CHROME), zcyl("i", [0, 0, 0], 1.02, .4, CHROME, mode="sub")], at=[0, cy, z]) for z in (cz-.25, cz+.3)]
    cage[0]["name"], cage[1]["name"] = "ringb", "ringf"
    for i in range(8):
        a = i*math.tau/8; x, y = 1.07*math.cos(a), cy+1.07*math.sin(a)
        cage += [rod(f"bar{i}", [x, y, cz-.25], [x, y, cz+.3], .04, CHROME), rod(f"sp{i}", [0, cy, cz+.3], [x, y, cz+.3], .03, CHROME)]
    cage += [grp("legs", [rod("l", [.62, .25, cz], [.62, .72, cz], .08, CHROME)], mirror="x"), rod("eng", [0, cy, cz+.25], [0, cy, cz+.55], .24, "#5a626c"), rod("es", [0, .3, cz+.45], [0, cy, cz+.45], .09, "#5a626c")]
    prop = [zcyl("hub", [0, cy, cz], .16, .3, DARK), *[box(f"b{i}", [0, cy, cz], [.24, 1.9, .07], "#a86a32", rotate=[0, 0, i*90+20]) for i in range(2)], rod("shaft", [0, cy, cz], [0, cy, cz+.3], .07, DARK)]
    stick = [rod("stick", [.45, .25, -.2], [.45, 1.6, -.05], .04, DARK), ball("knob", [.45, 1.6, -.05], .15, YEL)]
    return veh(["air boat", "swamp boat", "fan boat"], "Flat green airboat with a high seat and a huge caged propeller at the back.",
               {"Aluminium": hull, "Leather": seat, "Steel": cage+stick, "Wood_prop": prop}, {"propeller": part(["Wood_prop"], "spin", [0, cy, cz], [0, 0, 1])}, mount="water", setting=("harbour",))

def dirt_bike(t, d):
    c, dk, R = "#4fc43c", "#2f343a", .42
    layers, parts = {}, {}
    for i, z in enumerate((.85, -.75), 1):
        ty = [xcyl("t", [0, R, z], R, .2, TYRE, round=.3), xcyl("b", [0, R, z], R-.11, .5, TYRE, mode="sub"),
              grp("knobs", [box("k", [0, 0, 0], [.3, .05, .06], "#17181b", mode="sub")], at=[0, R, z], mode="sub", repeat=rad(18, R, "x"))]
        rim = [xcyl("r", [0, R, z], R-.1, .1, CHROME), xcyl("ri", [0, R, z], R-.16, .4, CHROME, mode="sub"), *[box(f"s{j}", [0, R, z], [.025, 2*(R-.13), .035], CHROME, rotate=[j*45, 0, 0]) for j in range(4)], xcyl("hub", [0, R, z], .09, .24, dk)]
        layers[f"Rubber_wheel_{i}"], layers[f"Steel_wheel_{i}"] = ty, rim
        parts[f"wheel_{i}"] = part([f"Rubber_wheel_{i}", f"Steel_wheel_{i}"], "spin", [0, R, z], [1, 0, 0])
    layers["Steel"] = [grp("fork", [rod("f", [.14, R, .85], [.14, 1.18, .53], .045, CHROME), rod("sw", [.14, R, -.75], [.14, .55, -.05], .045, dk)], mirror="x"), rod("axf", [-.15, R, .85], [.15, R, .85], .035, dk), rod("axr", [-.15, R, -.75], [.15, R, -.75], .035, dk),
                       rod("clamp", [-.14, 1.12, .555], [.14, 1.12, .555], .05, dk), rod("stem", [0, 1.1, .56], [0, 1.3, .48], .045, dk), rod("bar", [-.45, 1.3, .48], [.45, 1.3, .48], .035, dk),
                       rod("down", [0, 1.0, .55], [0, .42, .25], .06, dk), rod("low", [0, .42, .25], [0, .5, -.15], .06, dk), rod("top", [0, 1.0, .55], [0, .85, -.2], .06, dk), rod("rear", [0, .85, -.6], [0, .5, -.1], .05, dk),
                       span("engine", -.17, .17, .38, .72, -.18, .26, "#8d949c", round=.3), rod("peg", [-.28, .45, -.05], [.28, .45, -.05], .035, CHROME), rod("pipe", [.17, .5, .2], [.2, .6, -.45], .055, CHROME), rod("muffler", [.2, .6, -.45], [.2, .78, -1.0], .09, CHROME)]
    layers["Rubber_grips"] = [rod("g", [.33, 1.3, .48], [.5, 1.3, .48], .055, DARK, mirror="x"), span("seat", -.14, .14, .9, 1.02, -.72, .12, DARK, round=.4)]
    layers["Plastic"] = [ball("tank", [0, .9, .2], [.38, .34, .62], c), box("tail", [0, .93, -.85], [.3, .1, .6], c, rotate=[14, 0, 0]), box("ffender", [0, .97, .93], [.26, .07, .62], c, rotate=[-8, 0, 0]), rod("fm", [0, .97, .7], [0, 1.05, .6], .06, c),
                         box("plate", [0, 1.14, .66], [.3, .3, .08], WHITE, rotate=[-22, 0, 0]), grp("side", [box("s", [.16, .76, -.25], [.07, .3, .45], c, rotate=[18, 0, 0])], mirror="x")]
    return veh(["dirtbike", "motocross bike", "trail bike"], "Green dirt bike with knobbly tyres, high mudguards, a long flat seat and raised exhaust.", layers, parts, setting=("forest", "road"))

def cable_car(t, d):
    c, dk = "#e8453c", "#3a4048"
    body = [span("cabin", -1.0, 1.0, 0, 1.9, -1.3, 1.3, c, round=.22), span("wx", -2, 2, .8, 1.55, -1.05, -.08, DARK, mode="sub"), span("wx2", -2, 2, .8, 1.55, .08, 1.05, DARK, mode="sub"), span("wz", -.78, .78, .8, 1.55, -2, 2, DARK, mode="sub"),
            span("in", -.9, .9, .12, 1.78, -1.2, 1.2, "#f0c890", mode="sub"), span("band", -1.015, 1.015, .5, .62, -1.315, 1.315, WHITE), span("bandin", -.9, .9, .4, .7, -1.2, 1.2, WHITE, mode="sub")]
    glass = [span("g", -.95, .95, .8, 1.55, -1.25, 1.25, "#bfe6f2"), span("gi", -.92, .92, .5, 1.8, -1.22, 1.22, "#bfe6f2", mode="sub"), span("px", -2, 2, .8, 1.55, -.08, .08, "#bfe6f2", mode="sub")]
    roof = [span("roof", -1.05, 1.05, 1.85, 2.05, -1.35, 1.35, WHITE, round=.4)]
    hang = [rod("arm", [0, 2.0, 0], [0, 3.1, 0], .09, dk), span("yoke", -.1, .1, 3.0, 3.18, -.5, .5, dk), grp("wh", [xcyl("w", [0, 3.3, .35], .17, .12, "#8d949c"), rod("st", [0, 3.1, .35], [0, 3.3, .35], .05, dk)]), grp("wh2", [xcyl("w", [0, 3.3, -.35], .17, .12, "#8d949c"), rod("st", [0, 3.1, -.35], [0, 3.3, -.35], .05, dk)])]
    cable = [rod("cable", [0, 3.5, -2.1], [0, 3.5, 2.1], .06, DARK)]
    seats = [grp("bench", [span("s", .5, .9, .1, .5, -1.1, 1.1, "#a86a32")], mirror="x")]
    return veh(["gondola", "ropeway", "aerial tram"], "Red cable car cabin with big windows hanging by an arm and two pulley wheels from a piece of cable.",
               {"Steel": body, "Clear_glass": glass, "Aluminium": roof, "Steel_hanger": hang+cable, "Wood": seats}, hollow=("Steel",), mount="ceiling", setting=("mountain",))

def tugboat(t, d):
    hull = lambda n, y0, y1, grow, c: grp(n, [span("m", -1.2-grow, 1.2+grow, y0, y1, -1.9-grow, 1.0, c, round=.1), S("cylinder", "bow", [0, (y0+y1)/2, 1.0], [2.4+2*grow, y1-y0, 2.6+2*grow], c), S("cylinder", "stern", [0, (y0+y1)/2, -1.9], [2.4+2*grow, y1-y0, 1.2+2*grow], c)])
    red = [hull("bottom", 0, .42, -.05, "#b8322a")]
    black = [hull("side", .4, 1.15, 0, "#2b3a5a"), grp("inner", [hull("h", .85, 2, -.14, "#c89860")], mode="sub")]
    rail = [hull("rail", 1.08, 1.24, .08, DARK), grp("ri", [hull("h", .5, 2, -.14, DARK)], mode="sub")]
    house = [span("house", -.75, .75, .8, 1.9, -1.0, .85, WHITE, round=.08), span("wheelhouse", -.58, .58, 1.85, 2.75, -.1, .75, WHITE, round=.1), span("roof", -.72, .72, 2.72, 2.88, -.25, .92, RED, round=.3), span("roof1", -.85, .85, 1.86, 1.98, -1.1, .95, RED)]
    glass = [span("wf", -.46, .46, 2.15, 2.55, .72, .79, "#4f8fc0"), grp("ws", [span("w", .56, .61, 2.15, 2.55, .05, .62, "#4f8fc0"), ball("port", [.74, 1.4, .35], [.09, .34, .34], "#4f8fc0"), ball("port2", [.74, 1.4, -.45], [.09, .34, .34], "#4f8fc0")], mirror="x")]
    funnel_ = [cyl("stack", [0, 2.45, -.6], .3, 1.1, "#ffb01c"), ring("top", 2.95, 3.2, .34, .2, DARK, at=(0, 0, -.6)), rod("mast", [0, 2.85, .2], [0, 3.6, .2], .05, DARK), ball("lamp", [0, 3.6, .2], .16, YEL)]
    tyres = [grp("tyres", [grp(f"t{i}", [xcyl("o", [0, 0, 0], .28, .2, TYRE, round=.3), xcyl("i", [0, 0, 0], .13, .5, TYRE, mode="sub")], at=[1.3, .8, z]) for i, z in enumerate((-1.5, -.6, .3, 1.1))], mirror="x"),
             S("cylinder", "nosefender", [0, .9, 2.32], [.9, .4, .35], TYRE, round=.4)]
    return veh(["tug boat", "tug"], "Chunky little tugboat with a red bottom, a white wheelhouse, a yellow funnel and tyre fenders.",
               {"Steel_bottom": red, "Steel": black, "Wood": rail, "Plastic": house, "Clear_glass": glass, "Steel_funnel": funnel_, "Rubber": tyres}, hollow=("Steel",), mount="water", setting=("harbour",))

def trolley(t, d):
    c, cream, dk = "#2f8f5a", "#f8ecc8", "#3a4048"
    hw, L2 = 1.1, 3.2
    low = [span("low", -hw, hw, .55, 1.5, -L2, L2, c, round=.25), span("chassis", -.8, .8, .3, .6, -L2+.4, L2-.4, dk)]
    up = [span("up", -hw+.03, hw-.03, 1.45, 2.75, -L2+.05, L2-.05, cream, round=.18), span("in", -hw+.15, hw-.15, 1.0, 2.6, -L2+.17, L2-.17, "#c8a070", mode="sub"),
          *[span(f"w{i}", -2, 2, 1.6, 2.4, z-.36, z+.36, DARK, mode="sub") for i, z in enumerate((-2.4, -1.45, -.5, .45, 1.4))], span("door", .5, 2, 1.0, 2.45, 2.05, 2.75, DARK, mode="sub"), span("front", -.85, .85, 1.6, 2.4, -4, 4, DARK, mode="sub")]
    glass = [span("g", -hw+.07, hw-.07, 1.6, 2.4, -L2+.09, L2-.09, "#9fd4f0"), span("gi", -hw+.11, hw-.11, 1.0, 2.55, -L2+.13, L2-.13, "#9fd4f0", mode="sub"), span("dg", .5, 2, 1.0, 2.45, 2.05, 2.75, "#9fd4f0", mode="sub")]
    roof = [span("roof", -hw-.08, hw+.08, 2.7, 2.95, -L2-.05, L2+.05, c, round=.4), span("clere", -.6, .6, 2.9, 3.2, -2.2, 2.2, cream, round=.2)]
    pole = [rod("base", [0, 3.15, -.4], [0, 3.4, -.4], .1, dk), rod("pole", [0, 3.35, -.4], [0, 4.1, -1.8], .045, dk), rod("shoe", [-.35, 4.1, -1.8], [.35, 4.1, -1.8], .05, dk), span("trim", -hw-.02, hw+.02, 1.38, 1.5, -L2-.02, L2+.02, "#ffc928")]
    layers = {"Steel": low+pole, "Aluminium": up, "Aluminium_roof": roof, "Clear_glass": glass, "Plastic_lights": lamps(.6, 1.05, L2, -L2, .14)}; parts = {}
    wheels(layers, parts, [(.85, 2.1), (-.85, 2.1), (.85, -2.1), (-.85, -2.1)], .4, .2)
    layers["Steel"] += [rod(f"axle{i}", [-.85, .4, z], [.85, .4, z], .07, dk) for i, z in enumerate((2.1, -2.1))]
    return veh(["tram", "streetcar", "tramcar"], "Green and cream trolley car with a row of windows, a raised roof and a pole up to the wire.", layers, parts, hollow=("Aluminium",))

def space_shuttle(t, d):
    w, k, gr = "#f4f5f7", "#33363d", "#b9c0c8"
    body = [rod("fus", [0, 1.3, -2.4], [0, 1.3, 1.9], .66, w, round=.15), grp("nose", [lathe("n", [0, 0, 0], [[.66, -.55], [.55, 0], [.34, .38], [.06, .55]], w, rotate=[90, 0, 0])], at=[0, 1.3, 2.4]),
            grp("omspod", [rod("p", [.42, 1.8, -2.5], [.42, 1.8, -1.4], .28, w, round=.8)], mirror="x")]
    wing = [grp("wing", [grp("delta", [tri("t", 4.4, 3.2, .16, w, at=(0, 0, 0))], at=[0, .92, -2.3], rotate=[90, 0, 0])]),
            grp("fin", [box("f", [0, .55, 0], [.14, 1.6, 1.1], w), box("cut", [0, .9, .85], [1, 2.4, 1.1], w, mode="sub", rotate=[-38, 0, 0])], at=[0, 1.9, -1.9])]
    dark = [grp("tiles", [grp("d", [tri("t", 4.36, 3.15, .1, k, at=(0, 0, 0))], at=[0, .84, -2.28], rotate=[90, 0, 0])]),
            ball("nosecap", [0, 1.3, 2.9], [.34, .34, .3], k), grp("win", [box("w", [.16, 1.92, 1.72], [.26, .12, .3], k, rotate=[30, 0, 0]), box("s", [.45, 1.78, 1.66], [.12, .14, .28], k, rotate=[25, 0, 28])], mirror="x"),
            grp("lead", [rod("l", [2.18, .93, -2.28], [.5, .93, .2], .07, k)], mirror="x")]
    noz = [lathe(f"nz{i}", [0, 0, 0], [[.34, -.25], [.2, .1], [.16, .25]], gr, rotate=[90, 0, 0]) for i in range(3)]
    nozz = [grp(f"e{i}", [noz[i], lathe("in", [0, 0, -.06], [[.27, -.22], [.14, .1]], k, mode="sub", rotate=[90, 0, 0])], at=[x, y, -2.62]) for i, (x, y) in enumerate(((0, 1.72), (-.36, 1.14), (.36, 1.14)))]
    gear = [grp("g", [rod("leg", [.7, .25, -1.4], [.7, .9, -1.4], .07, gr), xcyl("w", [.7, .24, -1.4], .24, .18, TYRE, round=.3)], mirror="x"), rod("nleg", [0, .2, 1.7], [0, .8, 1.7], .07, gr), xcyl("nw", [0, .2, 1.7], .2, .22, TYRE, round=.3)]
    flag = [grp("bay", [box("l", [.02, 1.95, -.4], [.03, .06, 2.2], gr)]), grp("stripe", [box("s", [.66, 1.3, .2], [.05, .12, 2.6], BLUE)], mirror="x")]
    return veh(["shuttle", "orbiter", "spaceplane"], "White space shuttle on its wheels with a black belly and nose, wide delta wings, a tail fin and three engines.",
               {"Ceramic": body+wing, "Ceramic_tiles": dark, "Steel": nozz+gear+flag}, setting=("space_station",))

def pirate_ship(t, d):
    wood, dk, sail = "#8a5128", "#5a321a", "#f4ecd8"
    def hull(n, y0, y1, g, c): return grp(n, [span("m", -1.05-g, 1.05+g, y0, y1, -2.2, 1.2, c, round=.15), S("cylinder", "bow", [0, (y0+y1)/2, 1.2], [2.1+2*g, y1-y0, 3.0+2*g], c)])
    body = [hull("low", 0, .6, -.2, dk), hull("mid", .5, 1.45, 0, wood), span("castle", -1.05, 1.05, 1.35, 2.25, -2.2, -.9, wood), span("fore", -.75, .75, 1.35, 1.75, 1.35, 2.1, wood), grp("inner", [hull("h", 1.2, 1.9, -.15, "#c89860")], mode="sub"),
            span("deck2", -.9, .9, 2.05, 2.6, -2.05, -1.0, "#c89860", mode="sub"), grp("ports", [box("p", [1.06, .95, 0], [.3, .3, .3], DARK, mode="sub")], at=[0, 0, -.35], mode="sub", repeat=lin(1, 1, 4, 0, 0, .65), mirror="x"),
            grp("sw", [box("w", [x, 1.8, -2.2], [.34, .36, .2], DARK, mode="sub") for x in (-.6, 0, .6)], mode="sub")]
    trim = [grp("wale", [box("w", [1.07, 1.3, -.45], [.08, .12, 3.4], YEL)], mirror="x"), span("sr", -1.12, 1.12, 2.2, 2.34, -2.28, -2.1, YEL), grp("sr2", [box("r", [1.06, 2.27, -1.55], [.12, .12, 1.35], YEL)], mirror="x"),
            grp("guns", [rod("g", [.8, .95, z], [1.35, .95, z], .1, "#2b2d31") for z in (-1.33, -.68, -.03, .62)], mirror="x"),
            rod("sprit", [0, 1.35, 2.1], [0, 2.3, 3.6], .08, dk), rod("mast1", [0, 1.1, .5], [0, 4.9, .5], .11, dk), rod("mast2", [0, 1.1, -1.35], [0, 4.0, -1.35], .09, dk), ring("nest", 4.15, 4.45, .28, .08, dk, at=(0, 0, .5))]
    yards = [rod(f"y{i}", [-w, y, z+.1], [w, y, z+.1], .06, dk) for i, (w, y, z) in enumerate(((1.35, 3.95, .5), (1.45, 2.35, .5), (1.05, 3.5, -1.35), (1.05, 2.6, -1.35)))]
    def cloth(n, w, y0, y1, z):  # the box comes first so that extent() sees the sail, not the whole cylinder
        cz, ym, h = z-1.45, (y0+y1)/2, y1-y0
        return grp(n, [box("clip", [0, ym, z-.15], [2*w, h, .7], sail), cyl("o", [0, ym, cz], 1.65, h+.3, sail, mode="intersect"), cyl("i", [0, ym, cz], 1.55, h+.3, sail, mode="sub")])
    sails = [cloth("s1", 1.25, 2.35, 3.95, .42), cloth("s2", .95, 2.6, 3.5, -1.43)]
    # black flag with a bone cross-free emblem: a white gold coin
    flag = [span("flag", .0, .9, 4.55, 5.1, .48, .53, "#1d1f24"), ball("coin", [.45, 4.83, .5], [.34, .34, .13], YEL)]
    return veh(["pirate boat", "galleon", "sailing ship"], "Wooden pirate ship with a raised stern, a row of cannons, two masts with cream sails and a black flag.",
               {"Oak": body, "Wood": trim+yards, "Canvas": sails, "Cloth_flag": flag}, hollow=("Oak",), mount="water", setting=("ship", "harbour"))

def train_track(t, d):
    ties = [span(f"t{i}", -1.25, 1.25, .08, .25, -2.85+i*.8, -2.45+i*.8, "#7a4a28") for i in range(8)]
    bed = [span("bed", -1.55, 1.55, 0, .12, -3.0, 3.0, "#9a948a")]
    rails = [grp("rail", [span("foot", .68, .92, .23, .29, -3, 3, "#70757d"), span("web", .76, .84, .27, .4, -3, 3, "#8d949c"), span("head", .72, .88, .38, .48, -3, 3, "#c9d2da", round=.25)], mirror="x")]
    return veh(["railroad", "track", "railway", "rails"], "Straight piece of train track with two steel rails on wooden sleepers over gravel.", {"Gravel": bed, "Lumber": ties, "Steel": rails}, setting=("road",))

def grid_(kind, dims): return {n: (kind, v, globals()[n]) for n, v in dims.items()}
TABLE = {**grid_("building", dict(bakery=7.5, bookstore=7.5, police_station=8.0, gas_station=12.0, theater=9.5, greenhouse=6.3, bunker=7.5, cafeteria=9.0, subway_station=6.0)),
         **grid_("garden", dict(dumpster=2.2, birdbath=.95, swimming_pool=6.3, crosswalk=4.0, road=8.0, sidewalk=4.0, billboard=6.0, scoreboard=4.8, maze=8.0, escalator=7.0, elevator=3.8)),
         **grid_("vehicle", dict(hovercraft=5.0, convertible=4.3, race_car=4.7, steamroller=3.6, snowplow=6.0, bobsled=3.0, airboat=4.6, dirt_bike=2.1, cable_car=4.2, station_wagon=4.6, tugboat=6.0, trolley=8.5, space_shuttle=6.5, pirate_ship=11.0, train_track=6.0))}

if __name__ == "__main__": run(TABLE)
