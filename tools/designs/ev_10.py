"""Vehicles. python tools/designs/ev_10.py [id ...] [cNN]. Facing +Z, on y = 0.
Road vehicles share road(): body masses, wheel arches, inlaid glass, door panels cut from the body, wheels."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parents[1])]
from animal_kit import *

GLASS, DARK, BLACK, SILVER, TYRE = "#35566f", "#3a4047", "#25282d", "#cfd5da", "#2b2d31"
MAT = ("Aluminium", "Brass", "Cast_iron", "Clear_glass", "Leather", "Plastic", "Rubber", "Steel")

def veh(is_, aka, about, layers, hollow=(), parts=None, mount="ground", painted=()):
    """layers: {name: shapes}; the material is the name's start."""
    lt = {}; out = []
    for n, s in layers.items():
        m = next(x for x in MAT if n.startswith(x)).lower(); lt[n] = {"material": m}
        if m == "rubber" and "wheel" in n or n == "Rubber" or n in hollow or n.startswith("Steel_door"): lt[n]["hollow"] = True
        if n in painted: lt[n]["finish"] = ["painted"]
        r, me = {"clear_glass": (.08, .1), "rubber": (.85, 0), "leather": (.7, 0), "plastic": (.3, 0), "brass": (.3, .8)}.get(m, (.35, .25))
        out.append(L(n, s, r, me))
    return about, tags(is_, list(aka), mount, lt, setting=["street"], **({"parts": parts} if parts else {})), out

def rod(n, a, b, r, c, **k): return {"name": n, "brush": "cylinder", "from": [round(v, 4) for v in a], "to": [round(v, 4) for v in b], "radius": r, "color": c, "blend": 0, "round": k.pop("round", .3), **k}
def xcyl(n, at, r, w, c, **k): return cyl(n, at, r, w, c, axis="x", **k)
def zcyl(n, at, r, w, c, **k): return cyl(n, at, r, w, c, axis="z", **k)
def span(n, x0, x1, y0, y1, z0, z1, c, **k): return box(n, [(x0+x1)/2, (y0+y1)/2, (z0+z1)/2], [x1-x0, y1-y0, z1-z0], c, **k)

def slant(n, p0, p1, out, c, off=0, w=4):
    """Cutter beyond the line p0-p1 given as (z, y); `out` (z, y) points to the side removed; off moves the plane inward."""
    dz, dy = p1[0]-p0[0], p1[1]-p0[1]; l = math.hypot(dz, dy); nz, ny = -dy/l, dz/l
    if nz*out[0]+ny*out[1] < 0: nz, ny = -nz, -ny
    k = 1-off
    return box(n, [0, (p0[1]+p1[1])/2+ny*k, (p0[0]+p1[0])/2+nz*k], [w, 2, l+1.2], c, mode="sub", rotate=[-math.degrees(math.atan2(dy, dz)), 0, 0])
def tumble(hw, y0, y1, tu, c):
    """Both cabin sides leaning in by tu between y0 and y1."""
    t = math.atan2(tu, y1-y0); return box("lean", [hw-tu/2+math.cos(t), (y0+y1)/2+math.sin(t), 0], [2, y1-y0+1, 12], c, mode="sub", rotate=[0, 0, math.degrees(t)], mirror="x")

def wheel(x, y, z, R, W, rim=SILVER, holes=5):
    """(tyre, rim) shapes of one wheel, axle along x."""
    tyre = [xcyl("tyre", [x, y, z], R, W, TYRE, round=.32), xcyl("bore", [x, y, z], R*.66, W+.1, "#1c1e21", mode="sub")]
    tyre += [grp(f"tread{i}", [xcyl("o", [0, 0, 0], R+.05, R*.05, "#17181b"), xcyl("i", [0, 0, 0], R*.955, R, "#17181b", mode="sub")], at=[x+dx*W, y, z], mode="sub") for i, dx in enumerate((-.16, .16))]
    s = [xcyl("rim", [x, y, z], R*.69, W*.82, rim, round=.08)]
    s += [xcyl(f"dish{i}", [x+d*W*.45, y, z], R*.55, W*.24, "#8d959d", mode="sub") for i, d in enumerate((-1, 1))]
    s += [grp("holes", [xcyl("hole", [0, 0, 0], R*.115, W*2, DARK)], at=[x, y, z], mode="sub", repeat=rad(holes, R*.37, "x")),
          xcyl("hub", [x, y, z], R*.19, W*.92, rim, round=.3), xcyl("cap", [x, y, z], R*.08, W*.99, "#8d959d", round=.5)]
    return tyre, s

def wheels(layers, parts, list_, R, W, rim=SILVER):
    for i, (x, z) in enumerate(list_, 1):
        t, s = wheel(x, R, z, R, W, rim)
        layers[f"Rubber_wheel_{i}"], layers[f"Steel_wheel_{i}"] = t, s
        parts[f"wheel_{i}"] = {"layers": [f"Rubber_wheel_{i}", f"Steel_wheel_{i}"], "joint": "spin", "pivot": [x, R, z], "axis": [1, 0, 0]}

def road(mass, wins, axles, R, W, track, hw, body, doors=(), rim=SILVER, trim=DARK, trim_layer="Rubber_bumper", flares=None):
    """mass: body shapes; wins: window outlines (cutters through the skin); axles: z of each; doors: (layer, hinge_z, [boxes x0,x1,y0,y1,z0,z1], joint).
    Returns (layers, parts) with Steel = body."""
    layers, parts = {}, {}
    cuts = [grp(f"arch{i}", [xcyl("a", [hw, R, z], R+.07, 2*(hw-track)+W+.14, BLACK)], mode="sub", mirror="x") for i, z in enumerate(axles)]
    steel = [grp("mass", [*mass, *cuts])]
    core = inflate(mass, -.05, DARK)
    steel.append(grp("openings", [grp("outlines", wins), grp("core", core, mode="sub")], mode="sub"))
    for name, hz, boxes, joint in doors:
        panel = []
        for j, (x0, x1, y0, y1, z0, z1) in enumerate(boxes):
            steel.append(span(f"gap_{name}{j}", x0, x1, y0, y1, z0, z1, "#1c2026", mode="sub"))
            if joint in ("rear", "lid"): panel.append(span(f"leaf{j}", x0+.014, x1-.014, y0+.014, y1-.014, z0-(.012 if z0 > 0 else 0), z1+.012, body))
            else: panel.append(span(f"leaf{j}", x0-.012, x1+.012, y0+.014, y1-.014, z0+.014, z1-.014, body))
        layers[name] = [grp("panel", inflate(mass, .004, body)), grp("clip", panel, mode="intersect")]
    for z in axles:
        steel.append(rod(f"axle{z}", [-track, R, z], [track, R, z], .055, BLACK))
    layers = {"Steel": steel, **layers}
    if wins:
        layers["Clear_glass"] = [grp("pane", inflate(mass, -.022, GLASS)), grp("outlines", inflate(wins, .006, GLASS), mode="intersect")]
    xs = [(s*track, z) for z in axles for s in (1, -1)]
    wheels(layers, parts, xs, R, W, rim)
    fl = axles if flares is None else flares
    if fl:
        layers.setdefault(trim_layer, []).extend(grp(f"flare{i}", [xcyl("o", [0, 0, 0], R+.14, .09, trim), xcyl("i", [0, 0, 0], R+.065, .3, trim, mode="sub"),
                                                              span("low", -1, 1, -1, -.06, -1, 1, trim, mode="sub")], at=[hw-.03, R, z], mirror="x") for i, z in enumerate(fl))
    return layers, parts

def door_parts(parts, doors, hw):
    for name, hz, boxes, joint in doors:
        n = name.replace("Steel_", ""); x0, x1, y0, y1, z0, z1 = boxes[0]; sx = 1 if x0+x1 > 0 else -1
        if joint == "slide": parts[n] = {"layers": [name], "joint": "slide", "pivot": [sx*hw, (y0+y1)/2, hz], "axis": [0, 0, -1]}
        elif joint == "rear": parts[n] = {"layers": [name], "joint": "hinge", "pivot": [x1 if x0+x1 >= 0 else x0, (y0+y1)/2, hz], "axis": [0, 1, 0]}
        else: parts[n] = {"layers": [name], "joint": "hinge", "pivot": [sx*hw, (y0+y1)/2, hz], "axis": [0, sx, 0]}

def side(sx, x0, x1, y0, y1, z0, z1): return (x0, x1, y0, y1, z0, z1) if sx > 0 else (-x1, -x0, y0, y1, z0, z1)

# ---- the car family ----
def saloon(body, hw=.88, L2=2.07, belt=.93, roof=1.50, f0=.80, f1=.22, r0=-1.38, r1=-.92, axles=(1.32, -1.30), R=.355, door_c=None, trunk=True, rear_doors=True):
    cw, tu = hw-.05, .13
    low = grp("lower", [span("tub", -hw, hw, .25, belt, -L2, L2, body, round=.32),
                        slant("hood", (f0, belt+.01), (L2, belt-.17), (0, 1), body), slant("deck", (r0, belt+.01), (-L2, belt-.07), (0, 1), body),
                        slant("chin", (L2-.22, .25), (L2+.02, .46), (1, -1), BLACK), slant("tail", (-L2+.2, .25), (-L2-.02, .46), (-1, -1), BLACK)])
    cab = grp("cabin", [span("house", -cw, cw, belt-.12, roof, r0-.02, f0+.02, body, round=.14),
                        slant("screen", (f0, belt), (f1, roof), (1, 1), body), slant("back", (r0, belt), (r1, roof), (-1, 1), body), tumble(cw, belt, roof, tu, body)])
    for c in cab["children"][1:]: c["blend"] = .07
    wy0, wy1 = belt+.055, roof-.085
    side_w = grp("sides", [span("w", cw-.3, cw+.3, wy0, wy1, r0-.2, f0+.2, body),
                           slant("a", (f0, belt), (f1, roof), (1, 1), body, off=.10), slant("c", (r0, belt), (r1, roof), (-1, 1), body, off=.13),
                           span("bpillar", 0, 2, 0, 3, -.33, -.23, body, mode="sub")], mirror="x")
    wins = [side_w, span("windscreen", -(cw-tu-.05), cw-tu-.05, wy0, wy1+.01, (f0+f1)/2-.45, f0+.5, body), span("rearscreen", -(cw-tu-.07), cw-tu-.07, wy0+.02, wy1, r0-.5, (r0+r1)/2+.4, body)]
    dz0, dz1 = -.29, f0+.04
    doors = [(f"Steel_door_{n}", dz1, [side(sx, hw-.05, hw+.2, .36, belt+.005, dz0, dz1)], "hinge") for n, sx in (("l", 1), ("r", -1))]
    mass = [low, cab]
    layers, parts = road(mass, wins, axles, R, .23, hw-.115, hw, door_c or body, doors, rim=SILVER)
    door_parts(parts, doors, hw)
    st = layers["Steel"]
    if rear_doors: st.append(span("rear_door_line", hw-.1, hw+.1, .36, belt-.01, r0+.22, dz0-.02, DARK, mode="seam", blend=.016, mirror="x"))
    st.append(span("hood_line", -(hw-.2), hw-.2, .6, 1.3, f0+.07, L2-.13, DARK, mode="seam", blend=.016))
    if trunk:
        tb = (-(hw-.2), hw-.2, belt-.14, 1.3, -L2+.08, r0-.06)
        st.append(span("gap_trunk", *tb[:2], belt-.09, 1.3, *tb[4:], "#1c2026", mode="sub"))
        layers["Steel_trunk"] = [grp("lid", inflate(mass, .004, body)), grp("clip", [span("c", tb[0]+.014, tb[1]-.014, belt-.102, 1.3, tb[4]+.014, tb[5]-.014, body)], mode="intersect")]
        parts["trunk"] = {"layers": ["Steel_trunk"], "joint": "hinge", "pivot": [0, belt, r0-.06], "axis": [1, 0, 0]}
    for (name, *_), sx in zip(doors, (1, -1)):
        layers[name] += [span("handle", *sorted((sx*(hw-.02), sx*(hw+.028))), belt-.14, belt-.09, -.20, -.02, SILVER, round=.6),
                         rod("mirror_arm", [sx*(hw-.06), belt-.02, f0-.16], [sx*(hw+.09), belt+.07, f0-.16], .025, door_c or body),
                         span("mirror", *sorted((sx*(hw+.05), sx*(hw+.17))), belt+.03, belt+.17, f0-.22, f0-.11, door_c or body, round=.6)]
    bump = layers.setdefault("Rubber_bumper", [])
    bump += [span("front", -hw-.01, hw+.01, .33, .53, L2-.14, L2+.07, DARK, round=.55), span("rear", -hw-.01, hw+.01, .33, .53, -L2-.07, -L2+.14, DARK, round=.55),
             span("grille", -.34, .34, .56, .69, L2-.08, L2+.012, BLACK, round=.3), span("sill", hw-.09, hw+.012, .25, .35, axles[1]+R+.1, axles[0]-R-.1, DARK, round=.4, mirror="x")]
    lights = [grp("head", [zcyl("rim", [hw-.25, .67, L2-.02], .125, .08, SILVER, round=.2), zcyl("lens", [hw-.25, .67, L2+.012], .095, .06, "#fffbe0", round=.5)], mirror="x"),
              span("blinker", hw-.13, hw-.04, .55, .62, L2-.07, L2+.012, "#ff9d1f", round=.5, mirror="x"),
              span("tail", hw-.36, hw-.09, .62, .77, -L2-.018, -L2+.08, "#d9221f", round=.45, mirror="x"),
              span("reverse", hw-.50, hw-.39, .64, .75, -L2-.012, -L2+.08, "#f3f5f7", round=.45, mirror="x")]
    layers["Plastic_lights"] = lights
    st += [span("plate_f", -.22, .22, .36, .48, L2+.03, L2+.085, "#f4f4ee", round=.2), span("plate_r", -.22, .22, .37, .49, -L2-.085, -L2-.03, "#f4f4ee", round=.2),
           span("floorpan", -.5, .5, .2, .3, -1.6, 1.6, BLACK, round=.3),
           rod("exhaust", [-.38, .23, -.9], [-.38, .27, -L2-.11], .045, "#9aa1a8", round=.1), rod("exhaust_bore", [-.38, .2693, -L2-.06], [-.38, .272, -L2-.2], .027, BLACK, mode="sub"),
           rod("muffler", [-.38, .235, -1.0], [-.38, .245, -1.5], .085, "#6c737b")]
    return layers, parts

PAINT = ("Steel", "Steel_door_l", "Steel_door_r", "Steel_trunk", "Steel_door_slide", "Steel_door_rear", "Steel_door", "Steel_door_rear_l", "Steel_door_rear_r", "Steel_bed", "Steel_tailgate")

def car():
    l, p = saloon("#e0382f")
    return veh("car", ["automobile", "auto", "sedan", "saloon"], "Red three-box saloon: rounded body with cut wheel arches, inlaid tinted glass, round headlamps, grey bumpers, blank plates. Front doors and boot lid open.", l, parts=p, hollow=("Steel",), painted=PAINT)

def car_wheel():
    t, s = wheel(0, .325, 0, .325, .22)
    return veh("car_wheel", ["wheel", "tyre", "tire"], "One road wheel, axle along x: black tyre with two tread grooves and a silver five-hole rim with hub cap.", {"Rubber": t, "Steel_rim": s}, hollow=("Rubber",))

def decal(n, mass, c, x0, x1, y0, y1, z0, z1, rise=.008):
    """A colour band: the mass's own skin, `rise` proud, inside a box."""
    return grp(n, [grp("skin", inflate(mass, rise, c)), span("band", x0, x1, y0, y1, z0, z1, c, mode="intersect")])
def block(n, hw, y0, y1, z0, z1, c, r=.15, cuts=()):
    return grp(n, [span("stock", -hw, hw, y0, y1, z0, z1, c, round=r), *cuts])
def pair(n, x0, x1, y0, y1, z0, z1, c, **k): return span(n, x0, x1, y0, y1, z0, z1, c, mirror="x", **k)
def lamps(x, yf, zf, yr, zr, r=.12):
    return [grp("head", [zcyl("rim", [x, yf, zf-.02], r*1.25, .08, SILVER, round=.2), zcyl("lens", [x, yf, zf+.012], r*.95, .06, "#fffbe0", round=.5)], mirror="x"),
            pair("blinker", x-.06, x+.1, yf-r*2.1, yf-r*1.45, zf-.05, zf+.025, "#ff9d1f", round=.5),
            pair("tail", x-.08, x+.08, yr-.15, yr+.15, zr-.02, zr+.07, "#d9221f", round=.4)]
def mirrors(x, y, z, c, s=1):
    return [rod("arm", [x-.08, y, z], [x+.12*s, y+.08*s, z], .032*s, DARK, mirror="x"), pair("mirror", x+.07*s, x+.2*s, y-.02*s, y+.3*s, z-.07*s, z+.05*s, c, round=.5)]
def lightbar(y, z, hw, c2="#2462e0"):
    return [span("base", -hw, hw, y-.03, y+.05, z-.15, z+.15, DARK, round=.3), span("red", .07, hw-.02, y+.03, y+.18, z-.12, z+.12, "#e42320", round=.45),
            span("blue", -hw+.02, -.07, y+.03, y+.18, z-.12, z+.12, c2, round=.45), span("mid", -.1, .1, y+.03, y+.14, z-.1, z+.1, "#f2f4f6", round=.3)]

def taxi():
    yellow = "#ffc31a"
    l, p = saloon(yellow, belt=.95, roof=1.72, f0=.95, f1=.50, r0=-1.78, r1=-1.50, trunk=False, axles=(1.33, -1.32))
    for i in range(30):
        z = -1.7+i*.095+.04; row = .80 if i % 2 else .71
        if -.93 < z < -.55 or z > 1.0: pass
        for sx, lay in ((1, "Steel_door_l"), (-1, "Steel_door_r")):
            if -.27 < z < .80: l[lay].append(span(f"check{i}", *sorted((sx*.86, sx*.895)), row, row+.09, z-.048, z+.048, BLACK))
        if not -.36 < z < .9 and abs(z+1.32) > .1: l["Steel"].append(pair(f"check{i}", .85, .888, row, row+.09, z-.048, z+.048, BLACK))
    l["Plastic_roof_light"] = [span("foot", -.3, .3, 1.69, 1.76, -.28, .04, BLACK, round=.3), span("sign", -.27, .27, 1.74, 1.93, -.23, -.01, "#fff6b8", round=.35)]
    return veh("taxi", ["cab", "taxicab"], "Yellow taxi: tall roomy cabin, black checker band, blank lit roof sign. Front doors open.", l, parts=p, hollow=("Steel",), painted=PAINT)

def police_car():
    black, white = "#2c3038", "#f4f5f2"
    l, p = saloon(black, hw=.92, L2=2.15, belt=.98, roof=1.55, f0=.78, f1=.20, r0=-1.45, r1=-.98, axles=(1.38, -1.35), R=.37, door_c=white, trunk=False)
    l["Steel"].append(span("white_roof", -.66, .66, 1.52, 1.562, -.9, .14, white, round=.3))
    l["Steel"].append(rod("bull", [-.45, .62, 2.27], [.45, .62, 2.27], .035, "#aab1b8"))
    l["Steel"].append(rod("bull_post", [.34, .35, 2.2], [.34, .75, 2.27], .035, "#aab1b8", mirror="x"))
    l["Plastic_lightbar"] = lightbar(1.57, -.35, .55)
    return veh("police_car", ["cop car", "patrol car"], "Black and white police saloon: white doors and roof, red and blue light bar, push bar. No lettering.", l, parts=p, hollow=("Steel",), painted=PAINT)

def cab_windows(hw, y0, y1, zb, f0, yf0, f1, yf1, c, rear=None):
    """Side window each side (from zb to the slanted screen) and the windscreen on the plane (f0,yf0)-(f1,yf1)."""
    w = [grp("sides", [span("w", hw-.3, hw+.3, y0, y1, zb, f0+.3, c), slant("a", (f0, yf0), (f1, yf1), (1, 1), c, off=.14)], mirror="x"),
         span("windscreen", -(hw-.14), hw-.14, y0, y1+.06, f1-.3, f0+.6, c)]
    if rear is not None: w.append(pair("rear_w", .09, hw-.3, y0+.1, y1-.05, rear-.3, rear+.2, c))
    return w

def van_body(c, hw=1.0, roof=2.2, back=-2.5, front=2.5, c_dark=BLACK):
    m = block("van", hw, .34, roof, back, front, c, .14, [slant("screen", (front-.25, 1.3), (front-.95, roof), (1, 1), c), slant("nose", (front+.02, .98), (front-.27, 1.32), (1, 1), c),
                                                          slant("chin", (front-.15, .34), (front+.01, .55), (1, -1), c_dark)])
    for x in m["children"][1:3]: x["blend"] = .14
    return m

def van():
    c = "#1fa39a"
    mass = [van_body(c)]
    wins = cab_windows(1.0, 1.38, 1.96, .55, 2.25, 1.3, 1.55, 2.2, c, rear=-2.5)
    doors = [("Steel_door_slide", -.55, [(.95, 1.2, .48, 2.02, -.62, .45)], "slide"), ("Steel_door_rear", -2.5, [(-.82, .82, .5, 1.34, -2.6, -2.44)], "rear")]
    l, p = road(mass, wins, (1.65, -1.6), .38, .26, .87, 1.0, c, doors)
    door_parts(p, doors, 1.0)
    st = l["Steel"]
    st += [pair("cab_door", .9, 1.1, .5, 2.02, .55, 1.78, DARK, mode="seam", blend=.016), span("rail", .99, 1.012, 1.17, 1.23, -1.7, -.6, DARK, round=.4),
           *mirrors(1.02, 1.36, 1.95, c), span("floorpan", -.6, .6, .28, .4, -1.9, 1.9, BLACK), rod("exhaust", [-.5, .3, -1.9], [-.5, .32, -2.62], .05, "#9aa1a8")]
    l["Steel_door_slide"].append(span("handle", .99, 1.03, 1.2, 1.26, .2, .38, BLACK, round=.5))
    l["Steel_door_rear"].append(span("handle", .5, .7, 1.05, 1.11, -2.53, -2.49, BLACK, round=.5))
    l["Rubber_trim"] = [span("front", -1.02, 1.02, .4, .66, 2.38, 2.58, DARK, round=.5), span("back", -1.02, 1.02, .4, .62, -2.58, -2.38, DARK, round=.5),
                        span("grille", -.42, .42, .76, .94, 2.42, 2.515, BLACK, round=.3), pair("rub", .96, 1.02, .72, .84, -1.15, 1.2, DARK, round=.4)]
    l["Plastic_lights"] = lamps(.7, .9, 2.5, 1.05, -2.5, .12)
    for x in l["Plastic_lights"][2:]: x["at"][0] = .9
    return veh("van", ["minivan", "delivery van"], "Teal van with a rounded sloping nose, sliding side door and rear door, dark bumpers.", l, parts=p, hollow=("Steel",), painted=PAINT)

def ambulance():
    c, stripe, green = "#f5f6f3", "#ff7a1a", "#1d9e55"
    cab = van_body(c, hw=1.0, roof=2.15, back=.2, front=2.75)
    box_ = block("box", 1.1, .48, 2.45, -2.75, .65, c, .1)
    mass = [cab, box_]
    wins = [*cab_windows(1.0, 1.36, 1.93, .85, 2.5, 1.3, 1.8, 2.15, c), pair("box_window", .9, 1.3, 1.6, 2.05, -1.0, -.25, c)]
    doors = [(f"Steel_door_rear_{n}", -2.75, [(*sorted((sx*.007, sx*.86)), .62, 2.25, -2.85, -2.69)], "rear") for n, sx in (("l", 1), ("r", -1))]
    l, p = road(mass, wins, (1.85, -1.65), .39, .27, .92, 1.08, c, doors)
    door_parts(p, doors, 1.1)
    st = l["Steel"]
    st.append(decal("stripe", mass, stripe, -2, 2, 1.04, 1.28, -2.66, 3))
    st.append(decal("stripe_lo", mass, green, -2, 2, .93, 1.0, -2.66, 3))
    cross = lambda n, z, y, x0, x1: [pair(n+"v", x0, x1, y-.27, y+.27, z-.09, z+.09, green), pair(n+"h", x0, x1, y-.09, y+.09, z-.27, z+.27, green)]
    st += cross("cross", -1.75, 1.75, 1.08, 1.112)
    st += [pair("cab_door", .9, 1.08, .55, 2.0, .8, 2.0, DARK, mode="seam", blend=.016), *mirrors(1.02, 1.36, 2.2, c),
           span("floorpan", -.6, .6, .3, .55, -2.0, 2.1, BLACK), pair("side_step", .8, 1.06, .3, .46, -1.1, 1.3, DARK, round=.3)]
    for name, sx in (("Steel_door_rear_l", 1), ("Steel_door_rear_r", -1)):
        l[name] += [span("cv", *sorted((sx*.36, sx*.5)), 1.45, 1.95, -2.77, -2.73, green), span("ch", *sorted((sx*.18, sx*.68)), 1.63, 1.77, -2.772, -2.73, green),
                    span("handle", *sorted((sx*.06, sx*.2)), 1.14, 1.2, -2.79, -2.74, BLACK, round=.5), span("st", *sorted((sx*.02, sx*.85)), .76, .96, -2.766, -2.73, stripe)]
    l["Plastic_lightbar"] = lightbar(2.17, 1.35, .7)+[pair("beacon_b", .78, 1.0, 2.42, 2.57, -2.68, -2.48, "#2462e0", round=.5), pair("beacon_f", .78, 1.0, 2.42, 2.57, .36, .56, "#2462e0", round=.5)]
    l["Rubber_bumper"] += [span("front", -1.02, 1.02, .4, .68, 2.62, 2.84, DARK, round=.5), span("back", -1.12, 1.12, .34, .56, -2.86, -2.62, DARK, round=.5), span("grille", -.42, .42, .76, .94, 2.67, 2.765, BLACK, round=.3)]
    l["Plastic_lights"] = lamps(.7, .9, 2.75, .9, -2.75, .12)
    for x in l["Plastic_lights"][2:]: x["at"][0] = .97
    return veh("ambulance", ["emergency van"], "White ambulance: van cab and tall box body, orange and green stripes, plain green cross, light bar and beacons, two rear doors.", l, parts=p, hollow=("Steel",), painted=PAINT)

def bus():
    y, hw = "#ffbe14", 1.22
    main = block("body", hw, .55, 3.0, -5.0, 3.85, y, .1)
    hood = block("hood", .9, .55, 1.72, 3.6, 5.0, y, .28)
    mass = [main, hood]
    slots = [span(f"slot{i}", hw-.2, hw+.2, 1.0, 2.55, z0, z0+.3, y) for i, z0 in enumerate((2.82, 3.24))]
    wins = [span("row", hw-.3, hw+.3, 1.72, 2.55, -.4, .4, y, repeat=lin(1, 1, 8, 0, 0, .93), mirror="x"),
            span("windscreen", -1.04, 1.04, 1.85, 2.65, 3.5, 4.2, y), span("rear_w", -.9, .9, 1.85, 2.55, -5.2, -4.8, y), *slots]
    wins[0]["at"][2] = -1.05
    wins.append(span("driver", -hw-.2, -hw+.2, 1.72, 2.55, 2.8, 3.55, y))
    doors = [("Steel_door", 3.62, [(hw-.05, hw+.2, .68, 2.7, 2.72, 3.62)], "hinge")]
    l, p = road(mass, wins, (3.75, -3.0), .58, .36, 1.06, hw, y, doors, flares=(3.75, -3.0), trim=BLACK, trim_layer="Rubber_trim")
    door_parts(p, doors, hw)
    l["Steel_door"] += [grp("glazing_cut", slots, mode="sub")]
    st = l["Steel"]
    st += [span("center", -.03, .03, 1.85, 2.66, 3.78, 3.87, y), span("floorpan", -.7, .7, .45, .65, -4.5, 4.5, BLACK),
           *mirrors(1.16, 1.75, 3.95, DARK, 1.2), rod("mirror_stay", [.8, 1.6, 3.8], [1.2, 1.76, 3.95], .04, DARK, mirror="x"),
           span("rear_door", -.45, .45, .75, 2.65, -5.2, -4.9, DARK, mode="seam", blend=.02), rod("exhaust", [-.6, .5, -4.4], [-.6, .5, -5.12], .07, "#9aa1a8")]
    l["Rubber_trim"] += [pair(f"rail{i}", hw-.04, hw+.018, yy, yy+.1, -4.9, 2.66, BLACK) for i, yy in enumerate((1.12, 1.48))]
    l["Rubber_trim"] += [span("front", -1.1, 1.1, .5, .82, 4.85, 5.12, BLACK, round=.4), span("back", -1.25, 1.25, .5, .82, -5.12, -4.88, BLACK, round=.4),
                         span("grille", -.45, .45, .92, 1.45, 4.9, 5.015, BLACK, round=.25), span("brow", -1.1, 1.1, 2.72, 2.84, 3.74, 3.875, BLACK, round=.3)]
    l["Plastic_lights"] = lamps(.66, 1.3, 5.0, 1.25, -5.0, .13)+[pair(f"warn{i}", x, x+.2, 2.82, 2.98, z0, z0+.08, c, round=.5) for i, (x, z0, c) in enumerate(((.55, 3.8, "#ff9d1f"), (.85, 3.8, "#e42320"), (.85, -5.03, "#e42320")))]
    for x in l["Plastic_lights"][2:3]: x["at"][0] = 1.0
    return veh("bus", ["coach", "school bus", "autobus"], "Yellow school bus: long body with a short front hood, row of windows, black rails, folding front door.", l, parts=p, hollow=("Steel",), painted=PAINT)

def truck():
    c, bed, hw = "#2b6fd0", "#aab2ba", 1.15
    cab = block("cab", hw, .72, 2.95, .95, 3.25, c, .14, [slant("screen", (3.27, 1.85), (2.85, 2.97), (1, 1), c), slant("chin", (3.1, .72), (3.27, .95), (1, -1), BLACK)])
    cab["children"][1]["blend"] = .12
    mass = [cab]
    wins = cab_windows(hw, 1.9, 2.55, 1.55, 3.27, 1.85, 2.85, 2.97, c, rear=.95)
    doors = [(f"Steel_door_{n}", 2.78, [side(sx, hw-.05, hw+.2, .9, 1.82, 1.5, 2.8)], "hinge") for n, sx in (("l", 1), ("r", -1))]
    l, p = road(mass, wins, (2.3, -1.15, -2.4), .55, .34, 1.02, hw, c, doors, flares=(2.3,))
    door_parts(p, doors, hw)
    for (name, *_), sx in zip(doors, (1, -1)): l[name].append(span("handle", *sorted((sx*(hw-.02), sx*(hw+.03))), 1.64, 1.72, 1.66, 1.92, SILVER, round=.5))
    st = l["Steel"]
    st += [pair("chassis", .35, .62, .55, 1.16, -3.0, 3.0, BLACK), span("cross", -.6, .6, .7, .95, -3.0, 1.2, BLACK), pair("tank", .55, 1.1, .55, .95, -.3, .65, "#7d858d", round=.6),
           pair("door_window_line", hw-.1, hw+.1, 1.82, 2.66, 1.5, 2.55, DARK, mode="seam", blend=.016), *mirrors(1.17, 1.95, 2.9, DARK, 1.2),
           rod("stack", [-.85, .7, .8], [-.85, 3.05, .8], .09, "#9aa1a8"), rod("stack_bore", [-.85, 2.95, .8], [-.85, 3.1, .8], .055, BLACK, mode="sub")]
    l["Steel_bed"] = [span("tray", -1.25, 1.25, 1.12, 1.95, -3.2, .72, bed, round=.04), span("hollow", -1.14, 1.14, 1.24, 2.2, -3.35, .6, "#8b939b", mode="sub"),
                      pair("slats", 1.22, 1.3, 1.3, 1.8, -1.23, -1.17, "#8b939b", mode="sub", repeat=lin(1, 1, 5, 0, 0, .7)), pair("rail", 1.12, 1.29, 1.9, 2.0, -3.2, .72, c, round=.3)]
    l["Steel_tailgate"] = [span("gate", -1.13, 1.13, 1.16, 1.93, -3.21, -3.09, bed, round=.2), span("latch", -.2, .2, 1.72, 1.8, -3.24, -3.19, DARK, round=.3)]
    p["tailgate"] = {"layers": ["Steel_tailgate"], "joint": "hinge", "pivot": [0, 1.18, -3.15], "axis": [1, 0, 0]}
    l["Rubber_trim"] = [span("front", -1.2, 1.2, .58, .98, 3.1, 3.4, DARK, round=.4), span("grille", -.6, .6, 1.12, 1.68, 3.18, 3.265, BLACK, round=.2),
                        pair("bars", -.6, .6, 1.24, 1.3, 3.24, 3.29, SILVER, repeat=lin(1, 3, 1, 0, .15, 0)), pair("flap", .85, 1.2, .35, 1.14, -3.14, -3.07, BLACK),
                        pair("step", .9, 1.17, .5, .62, 1.3, 1.75, BLACK, round=.3)]
    l["Rubber_trim"][2].pop("mirror")
    l["Plastic_lights"] = lamps(.85, 1.15, 3.25, .95, -3.05, .13)[:2]+[pair("tail", .7, 1.1, .82, 1.06, -3.1, -2.95, "#d9221f", round=.4), pair("marker", .5, .68, 2.9, 3.0, 2.6, 2.8, "#ff9d1f", round=.5)]
    return veh("truck", ["lorry", "pickup truck"], "Blue lorry: tall cab, exhaust stack, separate empty grey cargo bed with tailgate, six wheels.", l, parts=p, hollow=("Steel",), painted=PAINT)

def fire_truck():
    c, hw, white = "#d8231f", 1.22, "#f4f4ef"
    cab = block("cab", hw, .7, 2.82, 1.9, 4.0, c, .14, [slant("screen", (4.02, 1.75), (3.65, 2.84), (1, 1), c)])
    cab["children"][1]["blend"] = .12
    body = block("body", hw, .7, 2.3, -3.95, 1.75, c, .06)
    mass = [cab, body]
    wins = [*cab_windows(hw, 1.75, 2.45, 2.05, 4.02, 1.75, 3.65, 2.84, c)]
    l, p = road(mass, wins, (3.0, -1.55, -2.85), .54, .36, 1.07, hw, c)
    st = l["Steel"]
    st.append(decal("stripe", mass, white, -2, 2, 1.45, 1.62, -3.9, 4.2))
    st += [pair(f"shutter{i}", hw-.04, hw+.02, 1.68, 2.14, z0, z0+.95, "#c9ced3", round=.1) for i, z0 in enumerate((-3.75, -2.68, .6))]
    st += [pair("slat", hw, hw+.04, 1.77, 1.8, z0+.06, z0+.89, "#8b939b", repeat=lin(1, 4, 1, 0, .09, 0)) for z0 in (-3.75, -2.68, .6)]
    for x in st[-3:]: x["at"][1] = 1.91
    st += [pair("chassis", .35, .65, .55, .85, -3.6, 3.8, BLACK), span("joint", -.8, .8, .8, 2.0, 1.6, 2.0, BLACK),
           pair("cab_door", hw-.1, hw+.1, .85, 2.6, 2.15, 3.45, DARK, mode="seam", blend=.018), *mirrors(1.24, 1.8, 3.8, DARK, 1.2),
           pair("post_f", .34, .46, 2.26, 2.72, .9, 1.05, "#9aa1a8"), pair("post_r", .34, .46, 2.26, 2.72, -3.55, -3.4, "#9aa1a8"),
           span("pump", -.9, .9, .9, 2.05, -3.99, -3.9, "#c9ced3", round=.15), zcyl("gauge", [.5, 1.7, -3.99], .15, .06, white, mirror="x")]
    l["Aluminium_ladder"] = [pair("rail", .36, .46, 2.68, 2.82, -3.8, 1.75, SILVER, round=.3), pair("rail_top", .36, .46, 2.98, 3.1, -3.8, 1.75, SILVER, round=.3),
                             span("rung", -.4, .4, 2.71, 2.79, -1.05, -.97, SILVER, repeat=lin(1, 1, 15, 0, 0, .37)),
                             pair("strut", .37, .45, 2.75, 3.04, -1.06, -.96, SILVER, repeat=lin(1, 1, 8, 0, 0, .75))]
    p["ladder"] = {"layers": ["Aluminium_ladder"], "joint": "hinge", "pivot": [0, 2.72, -3.47], "axis": [1, 0, 0]}
    reel = lambda n, ro, ri, col, x: grp(n, [xcyl("o", [0, 0, 0], ro, .12, col, round=.4), xcyl("i", [0, 0, 0], ri, .4, col, mode="sub")], at=[x, 1.55, -.3], mirror="x")
    l["Rubber_hose"] = [reel(f"coil{i}", r, r-.1, col, hw+.04) for i, (r, col) in enumerate(((.5, "#e9d9a8"), (.39, "#cdb877"), (.28, "#e9d9a8")))]
    st.append(xcyl("reel_hub", [hw+.02, 1.55, -.3], .19, .16, "#9aa1a8", mirror="x", round=.2))
    l["Plastic_lightbar"] = lightbar(2.84, 2.95, .85)
    l["Rubber_bumper"] += [span("front", -1.26, 1.26, .55, .92, 3.9, 4.18, "#c9ced3", round=.4), span("back", -1.24, 1.24, .55, .85, -4.1, -3.85, DARK, round=.4), span("grille", -.55, .55, 1.0, 1.35, 3.92, 4.015, BLACK, round=.25)]
    l["Plastic_lights"] = lamps(.88, 1.2, 4.0, 1.0, -3.95, .13)
    return veh("fire_truck", ["fire engine", "fire lorry"], "Red fire engine: cab with light bar, locker shutters, white stripe, coiled hoses, roof ladder that lifts.", l, parts=p, hollow=("Steel",), painted=PAINT)

def ringx(n, at, ro, ri, w, c, **k): return grp(n, [xcyl("o", [0, 0, 0], ro, w, c, round=.4), xcyl("i", [0, 0, 0], ri, w+.3, c, mode="sub")], at=list(at), **k)
def spin(layers, at, axis): return {"layers": layers, "joint": "spin", "pivot": at, "axis": axis}

def bicycle():
    c, dk = "#19a65a", "#33373d"
    R = .34; F, Rr, B, S, H, H2 = (0, R, .52), (0, R, -.52), (0, .31, -.09), (0, .80, -.22), (0, .85, .30), (0, .68, .355)
    off = lambda p, x: (x, p[1], p[2])
    st = [rod("seat_tube", B, S, .028, c), rod("top_tube", (0, .76, -.21), (0, .80, .315), .026, c), rod("down_tube", B, (0, .70, .35), .03, c), rod("head", H2, H, .038, c),
          rod("seat_post", S, (0, .88, -.245), .018, SILVER), xcyl("bracket", list(B), .05, .11, c, round=.2), xcyl("chainring", [.062, B[1], B[2]], .095, .018, SILVER, round=.2), xcyl("sprocket", [.062, R, -.52], .05, .018, SILVER),
          rod("chain_top", (.062, .405, -.09), (.062, .39, -.52), .01, dk), rod("chain_low", (.062, .215, -.09), (.062, .29, -.52), .01, dk), xcyl("rear_axle", list(Rr), .022, .16, SILVER)]
    for sx in (-1, 1):
        st += [rod(f"chain_stay{sx}", off(Rr, sx*.055), off(B, sx*.035), .018, c), rod(f"seat_stay{sx}", off(Rr, sx*.055), (sx*.02, .76, -.212), .018, c)]
    bar = [rod(f"blade{sx}", (sx*.055, .68, .355), off(F, sx*.055), .019, c) for sx in (-1, 1)]
    bar += [xcyl("crown", [0, .68, .355], .025, .15, c), xcyl("front_axle", list(F), .022, .16, SILVER), rod("stem", H, (0, 1.0, .27), .022, SILVER),
            xcyl("bar", [0, 1.0, .27], .02, .46, SILVER), cyl("bell", [.09, 1.025, .27], .032, .035, "#e6b422", round=.6)]
    grips = [xcyl("grip", [.255, 1.0, .27], .032, .13, dk, mirror="x", round=.4)]
    seat = [ball("seat_back", [0, .905, -.28], [.17, .075, .17], "#8a4b24"), ball("seat_nose", [0, .902, -.17], [.075, .055, .19], "#8a4b24", blend=.04)]
    ped = [xcyl("axle", list(B), .018, .2, dk)]
    for sx, dz in ((1, .12), (-1, -.12)):
        e = (sx*.11, B[1]-dz*.6, B[2]+dz)
        ped += [rod(f"crank{sx}", (sx*.1, B[1], B[2]), e, .018, dk), span(f"pedal{sx}", *sorted((sx*.1, sx*.22)), e[1]-.022, e[1]+.022, e[2]-.045, e[2]+.045, "#f2a21b", round=.3)]
    l = {"Steel": st, "Leather_seat": seat, "Rubber_grips": grips, "Plastic_pedals": ped, "Steel_handlebar": bar}
    parts = {"pedals": spin(["Plastic_pedals"], list(B), [1, 0, 0]), "handlebar": {"layers": ["Steel_handlebar", "Rubber_grips"], "joint": "hinge", "pivot": list(H2), "axis": [0, .95, -.31]}}
    for i, z in ((1, .52), (2, -.52)):
        l[f"Rubber_wheel_{i}"] = [ringx("tyre", (0, R, z), R, R-.05, .05, TYRE)]
        l[f"Steel_wheel_{i}"] = [ringx("rim", (0, R, z), R-.045, R-.075, .034, SILVER), xcyl("hub", [0, R, z], .04, .09, SILVER, round=.3),
                                 *[box(f"spoke{a}", [0, R, z], [.016, 2*(R-.06), .02], SILVER, rotate=[a, 0, 0], round=.3) for a in (15, 75, 135)]]
        parts[f"wheel_{i}"] = spin([f"Rubber_wheel_{i}", f"Steel_wheel_{i}"], [0, R, z], [1, 0, 0])
    return veh("bicycle", ["bike", "push bike", "cycle"], "Green bicycle: diamond frame, spoked wheels, brown saddle, chain, orange pedals and a brass bell.", l, parts=parts, painted=("Steel",))

def motorcycle():
    c, chrome, R = "#e0342c", "#cfd5da", .34
    F, Rr = (0, R, .72), (0, R, -.70)
    tank = [ball("tank", [0, .80, .13], [.36, .30, .60], c), ball("tail", [0, .72, -.55], [.26, .22, .50], c)]
    fender = lambda n, z, a0, a1: grp(n, [ringx("ring", (0, R, z), R+.075, R+.03, .2, c), slant("a", (z, R), (z+a0[0], R+a0[1]), (1, -1) if a0[0] > 0 else (-1, -1), c, w=1),
                                        slant("b", (z, R), (z+a1[0], R+a1[1]), (-1, -1), c, w=1)])
    st = [*tank, fender("rear_fender", Rr[2], (1, .25), (-1, .35)),
          rod("frame_down", (0, .84, .40), (0, .34, .12), .04, BLACK), rod("frame_back", (0, .34, -.18), (0, .70, -.45), .04, BLACK), rod("frame_low", (0, .34, -.18), (0, .34, .14), .04, BLACK),
          rod("neck", (0, .72, .47), (0, .90, .40), .055, BLACK), xcyl("rear_axle", list(Rr), .04, .3, chrome)]
    st += [rod(f"swing{sx}", (sx*.12, R, -.70), (sx*.09, .42, -.16), .032, BLACK) for sx in (-1, 1)]
    st += [rod("shock", (.12, .37, -.66), (.11, .70, -.50), .03, chrome), rod("shock2", (-.12, .37, -.66), (-.11, .70, -.50), .03, chrome),
           rod("stand", (-.08, .34, -.1), (-.3, .02, -.16), .028, BLACK), cyl("stand_foot", [-.3, .018, -.16], .05, .036, BLACK)]
    ch = [box("engine", [0, .43, .0], [.26, .27, .36], "#8a939c", round=.25), xcyl("case", [0, .39, -.04], .12, .34, chrome, round=.35),
          span("fins", -.16, .16, .50, .525, -.1, .16, chrome, repeat=lin(1, 3, 1, 0, .05, 0)),
          cyl("cap", [0, .955, .2], .045, .035, chrome, round=.3)]
    for i, y in enumerate((.30, .42)):
        ch += [rod(f"pipe{i}", (.15, .45-i*.02, .18), (.17, y, .02), .033, chrome), rod(f"muffler{i}", (.17, y, .02), (.19, y+.04, -.85), .045, chrome),
               xcyl(f"joint{i}", [.17, y, .02], .04, .07, chrome)]
    ch[-1]["name"] = "joint_b"
    bar = [fender("front_fender", F[2], (1, .35), (-1, .55))]
    bar += [rod(f"fork{sx}", (sx*.115, R, .72), (sx*.09, .98, .38), .033, chrome) for sx in (-1, 1)]
    bar += [xcyl("front_axle", list(F), .035, .28, chrome), xcyl("yoke", [0, .88, .435], .03, .24, BLACK), xcyl("bar", [0, 1.04, .33], .026, .56, chrome),
            rod("riser", (0, .9, .42), (0, 1.04, .33), .03, chrome), ball("lamp_shell", [0, .86, .52], [.21, .2, .18], c), zcyl("lens", [0, .86, .60], .075, .05, "#fffbe0", round=.5),
            rod("mirror_arm", (.2, 1.04, .33), (.28, 1.18, .31), .016, chrome), ball("mirror", [.28, 1.19, .31], [.11, .075, .04], BLACK)]
    bar.append(rod("mirror_arm2", (-.2, 1.04, .33), (-.28, 1.18, .31), .016, chrome)); bar.append(ball("mirror2", [-.28, 1.19, .31], [.11, .075, .04], BLACK))
    for sx in (-1, 1): bar.append(rod(f"fender_stay{sx}", (sx*.11, .72, .53), (sx*.06, .72, .66), .02, chrome))
    grips = [xcyl("grip", [.32, 1.04, .33], .036, .14, BLACK, mirror="x", round=.4)]
    seat = [ball("saddle", [0, .76, -.24], [.27, .13, .56], "#33241c"), ball("pillion", [0, .79, -.44], [.23, .11, .24], "#33241c", blend=.05)]
    st += [span("tail_lamp", -.06, .06, .70, .78, -.83, -.77, "#d9221f", round=.5)]
    l = {"Steel": st, "Steel_chrome": ch, "Leather_seat": seat, "Rubber_grips": grips, "Steel_handlebar": bar}
    parts = {"handlebar": {"layers": ["Steel_handlebar", "Rubber_grips"], "joint": "hinge", "pivot": [0, .81, .45], "axis": [0, .9, -.44]}}
    for i, z in ((1, .72), (2, -.70)):
        l[f"Rubber_wheel_{i}"], l[f"Steel_wheel_{i}"] = wheel(0, R, z, R, .15)
        parts[f"wheel_{i}"] = spin([f"Rubber_wheel_{i}", f"Steel_wheel_{i}"], [0, R, z], [1, 0, 0])
    return veh("motorcycle", ["motorbike", "moto"], "Red motorcycle: round tank, long saddle, chrome engine and twin exhausts, fork with headlamp, side stand.", l, parts=parts, painted=("Steel", "Steel_handlebar"))

def train():
    black, red, brass, green = "#343b45", "#d7332b", "#e8b53a", "#1f8a57"
    boiler = [zcyl("barrel", [0, 2.45, .75], .98, 5.9, green, round=.03), zcyl("smokebox", [0, 2.45, 3.95], 1.03, .9, black, round=.08),
              zcyl("front_door", [0, 2.45, 4.45], .72, .16, black, round=.3), zcyl("boss", [0, 2.45, 4.56], .14, .14, brass, round=.4),
              span("strap", -.5, .5, 2.42, 2.49, 4.5, 4.56, "#9aa1a8"),
              lathe("funnel", [0, 4.0, 3.75], [[.34, -.7], [.27, -.35], [.3, .15], [.5, .45], [.52, .62]], black), cyl("funnel_hole", [0, 4.65, 3.75], .38, .3, "#111215", mode="sub"),
              lathe("dome", [0, 3.55, 1.7], [[.46, -.2], [.42, .15], [.28, .33], [0, .4]], brass), lathe("dome2", [0, 3.5, -.6], [[.36, -.15], [.32, .12], [.2, .26], [0, .3]], brass),
              zcyl("lamp", [0, 3.55, 4.3], .2, .26, black, round=.2), zcyl("lamp_lens", [0, 3.55, 4.45], .15, .06, "#fff3b0", round=.4), box("lamp_foot", [0, 3.42, 4.2], [.2, .2, .2], black)]
    boiler += [grp(f"band{i}", [zcyl("o", [0, 0, 0], 1.02, .13, brass), zcyl("i", [0, 0, 0], .93, .5, brass, mode="sub")], at=[0, 2.45, z]) for i, z in enumerate((-1.2, .55, 2.3))]
    cabm = [block("cab", 1.4, 1.45, 3.75, -4.75, -2.05, red, .04)]
    winsy = [pair("side_w", 1.0, 1.7, 2.65, 3.45, -3.0, -2.35, red), pair("front_w", 1.04, 1.28, 2.7, 3.45, -2.3, -1.8, red), pair("back_w", .25, 1.05, 2.65, 3.45, -5.0, -4.5, red)]
    st = [*cabm, grp("openings", [grp("o", winsy), grp("core", inflate(cabm, -.08, BLACK), mode="sub")], mode="sub"),
          span("gap_door", 1.3, 1.6, 1.55, 3.55, -4.3, -3.25, "#1c2026", mode="sub"),
          grp("roof", [zcyl("o", [0, 1.75, -3.4], 2.35, 3.2, black), zcyl("i", [0, 1.55, -3.4], 2.35, 4, black, mode="sub"), span("clip", -1.55, 1.55, 3.2, 5, -5.2, -1.6, black, mode="intersect")]),
          span("deck", -1.02, 1.02, 1.3, 1.55, -4.95, 4.35, red, round=.15), span("frame", -.75, .75, .75, 1.35, -4.6, 4.3, black),
          box("saddle", [0, 1.65, 3.8], [1.2, .5, .7], black), box("saddle2", [0, 1.65, .5], [1.0, .5, .5], black),
          span("buffer_beam", -1.3, 1.3, .95, 1.4, 4.2, 4.5, red), zcyl("buffer", [.95, 1.18, 4.6], .17, .3, "#9aa1a8", mirror="x"),
          grp("catcher", [span("wedge", -1.3, 1.3, .15, 1.05, 4.2, 5.2, red), slant("s", (5.2, .15), (4.45, 1.05), (1, 1), red),
                          pair("slot", .12, .26, 0, .98, 4.3, 5.4, "#7d1c18", mode="sub", repeat=lin(3, 1, 1, .36, 0, 0))]),
          xcyl("cylinder", [1.08, 1.0, 3.35], .36, .9, black, mirror="x"), rod("piston", (1.25, 1.0, 2.9), (1.25, .95, .9), .07, SILVER), rod("piston2", (-1.25, 1.0, 2.9), (-1.25, .95, .9), .07, SILVER),
          rod("handrail", (1.12, 2.75, -1.95), (1.12, 2.75, 3.9), .045, brass), rod("handrail2", (-1.12, 2.75, -1.95), (-1.12, 2.75, 3.9), .045, brass),
          box("rail_post", [1.02, 2.75, 1.4], [.22, .08, .08], brass, mirror="x", repeat=lin(1, 1, 3, 0, 0, 2.2)), span("coupler", -.15, .15, .95, 1.25, -5.1, -4.8, BLACK)]
    bell = [lathe("bell", [0, 3.75, .55], [[.28, -.25], [.22, -.15], [.19, .12], [.1, .22], [0, .25]], brass)]
    st += [rod("bell_post", (sx*.34, 3.3, .55), (sx*.34, 4.05, .55), .05, black) for sx in (-1, 1)]+[xcyl("bell_yoke", [0, 4.02, .55], .05, .76, black)]
    door = [span("leaf", 1.33, 1.42, 1.57, 3.53, -4.28, -3.27, red), span("window", 1.2, 1.5, 2.65, 3.4, -4.1, -3.45, red, mode="sub"), span("knob", 1.4, 1.48, 2.3, 2.4, -3.45, -3.35, brass, round=.6)]
    glass = [grp("pane", inflate(cabm, -.04, GLASS)), grp("outlines", inflate(winsy, .01, GLASS), mode="intersect")]
    l = {"Steel": st, "Cast_iron_boiler": boiler, "Clear_glass": glass, "Brass_bell": bell, "Steel_door": door}
    parts = {"door": {"layers": ["Steel_door"], "joint": "hinge", "pivot": [1.4, 2.5, -3.25], "axis": [0, 1, 0]}}
    i = 0
    for z, R in ((3.35, .52), (.95, .85), (-1.0, .85)):
        st.append(xcyl(f"axle{i}", [0, R, z], .12, 2.3, black))
        for sx in (1, -1):
            i += 1; x = sx*1.14
            w = [xcyl("tread", [x, R, z], R, .22, red, round=.1), xcyl("flange", [x-sx*.12, R, z], R+.0, .08, "#9aa1a8", round=.3)]
            w[0] = xcyl("tread", [x, R, z], R-.07, .24, "#9aa1a8", round=.1)
            w += [xcyl("face", [x+sx*.11, R, z], R-.14, .06, red), xcyl("holes", [x, R, z], R*.17, .8, BLACK, mode="sub", repeat=rad(6, R*.52, "x")), xcyl("hub", [x+sx*.13, R, z], R*.2, .12, brass, round=.3)]
            w[1]["size"] = [2*R, .08, 2*R]
            l[f"Steel_wheel_{i}"] = w
            parts[f"wheel_{i}"] = spin([f"Steel_wheel_{i}"], [x, R, z], [1, 0, 0])
    st += [rod(f"coupling{sx}", (sx*1.25, .68, .95), (sx*1.25, .68, -1.0), .07, SILVER) for sx in (1, -1)]
    return veh("train", ["locomotive", "railway engine", "choo choo"], "Toy-like steam engine: green boiler with brass bands, flared funnel, domes and bell, red cab with a door, cowcatcher, flanged wheels.", l, hollow=("Steel",), parts=parts, painted=("Steel", "Steel_door", "Cast_iron_boiler"))

def zlathe(n, y, prof, c, **k):
    """A body of revolution along z: profile [radius, z]."""
    return lathe(n, [0, y, 0], prof, c, rotate=[90, 0, 0], **k)

def airplane():
    c, red, Y = "#f4f5f2", "#e0342c", 1.7
    prof = [[.14, -5.0], [.3, -4.0], [.62, -2.2], [.85, -.4], [.88, 1.6], [.78, 2.8], [.56, 3.7], [.4, 4.0]]
    body = zlathe("fuselage", Y, prof, c)
    core = zlathe("core", Y, [[max(.05, r-.07), z] for r, z in prof], DARK)
    wins = [span("windscreen", -1, 1, Y+.12, Y+.72, 1.85, 3.15, c), xcyl("port", [0, Y+.2, -.5], .24, 2.4, c, repeat=lin(1, 1, 3, 0, 0, .68))]
    doorbox = (.4, 1.2, Y-.55, Y+.5, .85, 1.6)
    fin = grp("fin", [span("f", -.11, .11, Y, 3.8, -5.0, -3.3, red), slant("lead", (-3.2, Y+.3), (-4.3, 3.8), (1, 1), red), slant("trail", (-4.9, Y), (-5.15, 3.8), (-1, 0), red)])
    wing = [span("wing", -5.7, 5.7, Y+.78, Y+1.02, .0, 1.7, c, round=.5), pair("tip", 5.0, 6.0, Y+.775, Y+1.025, .02, 1.68, red, round=.5),
            span("wing_root", -.62, .62, Y+.55, Y+.95, .1, 1.6, c, round=.3), span("tailplane", -2.0, 2.0, Y+.12, Y+.34, -5.0, -4.0, c, round=.5), pair("tail_tip", 1.55, 2.1, Y+.115, Y+.345, -4.98, -4.02, red, round=.5)]
    st = [body, grp("openings", [grp("o", wins), core | {"mode": "sub"}], mode="sub"), span("gap_door", *doorbox, "#1c2026", mode="sub"), *wing, fin,
          grp("stripe", [zlathe("s", Y, [[r+.008, z] for r, z in prof], red), span("band", -2, 2, Y-.2, Y-.04, -4.6, 3.8, red, mode="intersect")]),
          rod("strut", (.75, Y-.4, .7), (2.8, Y+.82, .8), .085, "#9aa1a8", mirror="x"), rod("leg", (.5, Y-.55, .35), (1.25, .36, .35), .09, "#9aa1a8", mirror="x"),
          rod("nose_leg", (0, Y-.45, 2.9), (0, .34, 2.9), .08, "#9aa1a8"), xcyl("nose_axle", [0, .34, 2.9], .05, .36, DARK), pair("nose_fork", .13, .18, .3, .75, 2.82, 2.98, "#9aa1a8"),
          xcyl("nose_yoke", [0, .72, 2.9], .07, .36, "#9aa1a8"), zcyl("cowl", [0, Y, 3.98], .42, .12, red, round=.3)]
    st[3 + 0 - 1]["name"] = "gap_door"
    door = [grp("skin", [zlathe("d", Y, [[r+.006, z] for r, z in prof], c), span("clip", .4, 1.2, Y-.536, Y+.486, .864, 1.586, c, mode="intersect")]),
            grp("door_stripe", [zlathe("s", Y, [[r+.014, z] for r, z in prof], red), span("band", .4, 1.2, Y-.2, Y-.04, .87, 1.58, red, mode="intersect")]),
            span("handle", .84, .9, Y+.05, Y+.11, .95, 1.15, DARK, round=.5)]
    door[0]["children"].insert(1, core | {"mode": "sub"})
    glass = [grp("pane", [zlathe("g", Y, [[r-.025, z] for r, z in prof], GLASS)]), grp("outlines", inflate(wins, .006, GLASS), mode="intersect")]
    prop = [zlathe("spinner", Y, [[.24, 4.0], [.22, 4.2], [.12, 4.42], [0, 4.5]], red), span("blade", -.14, .14, Y-1.15, Y+1.15, 4.08, 4.18, DARK, round=.7),
            pair("noop", .0, .01, Y-.01, Y+.01, 4.1, 4.11, DARK)]
    prop.pop(); prop += [span(f"tip{i}", -.145, .145, y, y+.22, 4.075, 4.185, "#ffc31a", round=.5) for i, y in enumerate((Y-1.14, Y+.92))]
    l = {"Aluminium": st, "Clear_glass": glass, "Steel_propeller": prop, "Aluminium_door": door}
    parts = {"propeller": spin(["Steel_propeller"], [0, Y, 4.12], [0, 0, 1]), "door": {"layers": ["Aluminium_door"], "joint": "hinge", "pivot": [.87, Y, 1.6], "axis": [0, 1, 0]}}
    for i, (x, z, R) in enumerate(((0, 2.9, .34), (1.33, .35, .4), (-1.33, .35, .4)), 1):
        l[f"Rubber_wheel_{i}"], l[f"Steel_wheel_{i}"] = wheel(x, R, z, R, .22, holes=4)
        parts[f"wheel_{i}"] = spin([f"Rubber_wheel_{i}", f"Steel_wheel_{i}"], [x, R, z], [1, 0, 0])
    return veh("airplane", ["plane", "aeroplane", "aircraft"], "Friendly high-wing propeller plane: white with red trim, round windows, struts, three wheels.", l, parts=parts, hollow=("Aluminium", "Aluminium_door"))

def helicopter():
    c, yellow, grey = "#e0342c", "#ffc31a", "#9aa1a8"
    cab = ball("cab", [0, 1.65, 1.3], [2.3, 2.15, 2.9], c)
    low = lambda rise: grp("low", [inflate([cab], rise, c)[0], span("clip", -2, 2, 0, 1.5, -1, 4, c, mode="intersect")])
    rib = lambda n, box_: grp(n, [inflate([cab], .012, c)[0], box_ | {"mode": "intersect"}])
    body = [low(0), ball("engine", [0, 1.95, -.15], [1.7, 1.55, 2.2], c), rod("boom", (0, 2.0, -.8), (0, 2.15, -3.0), .27, c), rod("boom_end", (0, 2.13, -2.7), (0, 2.25, -5.0), .17, c),
            grp("fin", [span("f", -.09, .09, 1.7, 3.15, -5.35, -4.5, c), slant("a", (-4.4, 2.2), (-5.0, 3.15), (1, 1), c)]),
            span("tailplane", -.8, .8, 2.08, 2.2, -4.2, -3.75, yellow, round=.5),
            rib("frame_mid", span("b", -.055, .055, 1.4, 3, 1.3, 4, c)), rib("frame_belt", span("b", -2, 2, 1.45, 1.55, -1, 4, c)), rib("frame_back", span("b", -2, 2, 1.45, 3, .75, .9, c)),
            grp("band", [inflate([cab], .016, yellow)[0], span("b", -2, 2, 1.12, 1.3, -1, 4, yellow, mode="intersect")]),
            cyl("mast", [0, 2.85, .2], .13, .6, grey), cyl("collar", [0, 2.68, .2], .34, .16, DARK, round=.3), xcyl("exhaust", [0, 2.3, -.9], .14, 1.5, DARK),
            span("gap_door", .5, 1.5, .85, 1.47, .85, 1.85, "#1c2026", mode="sub")]
    door = [grp("skin", [inflate([cab], .008, c)[0], span("clip", .5, 1.5, .864, 1.46, .864, 1.836, c, mode="intersect")]),
            grp("stripe", [inflate([cab], .02, yellow)[0], span("b", .5, 1.5, 1.12, 1.3, .87, 1.83, yellow, mode="intersect")]),
            span("handle", 1.08, 1.17, 1.33, 1.39, .95, 1.2, DARK, round=.5)]
    glass = [grp("bubble", [inflate([cab], -.02, "#5d8fb5")[0], span("clip", -2, 2, 1.45, 3.2, .8, 4, "#5d8fb5", mode="intersect")]),
             ball("seat_hint", [0, 1.5, 1.0], [.1, .1, .1], DARK)]
    glass.pop()
    skids = [rod("skid", (.95, .11, -.9), (.95, .11, 2.4), .11, grey, mirror="x"), rod("toe", (.95, .11, 2.35), (.95, .36, 2.75), .1, grey, mirror="x"),
             rod("leg_f", (.45, .85, 1.55), (.95, .12, 1.7), .085, grey, mirror="x"), rod("leg_b", (.45, .95, -.1), (.95, .12, -.2), .085, grey, mirror="x")]
    rotor = [cyl("hub", [0, 3.14, .2], .24, .18, DARK, round=.3), span("blade", -.22, .22, 3.12, 3.22, -3.9, 4.3, DARK, round=.4),
             span("tip_f", -.225, .225, 3.115, 3.225, 3.8, 4.31, yellow, round=.4), span("tip_b", -.225, .225, 3.115, 3.225, -3.91, -3.4, yellow, round=.4), cyl("cap", [0, 3.26, .2], .12, .12, grey, round=.5)]
    tail = [xcyl("hub", [.2, 2.3, -5.0], .13, .24, DARK, round=.3), span("blade", .2, .29, 1.45, 3.15, -5.08, -4.92, DARK, round=.4),
            span("tip_t", .195, .295, 2.85, 3.16, -5.085, -4.915, yellow, round=.4), span("tip_bt", .195, .295, 1.44, 1.75, -5.085, -4.915, yellow, round=.4)]
    l = {"Aluminium": body, "Clear_glass": glass, "Steel_skids": skids, "Steel_rotor": rotor, "Steel_tail_rotor": tail, "Aluminium_door": door}
    parts = {"main_rotor": spin(["Steel_rotor"], [0, 3.14, .2], [0, 1, 0]), "tail_rotor": spin(["Steel_tail_rotor"], [.2, 2.3, -5.0], [1, 0, 0]),
             "door": {"layers": ["Aluminium_door"], "joint": "hinge", "pivot": [1.1, 1.2, 1.85], "axis": [0, 1, 0]}}
    return veh("helicopter", ["chopper", "whirlybird"], "Red helicopter: big glass bubble cockpit, tail boom with fin and tail rotor, two-blade main rotor, skids.", l, parts=parts, hollow=("Aluminium", "Aluminium_door"))

def rocket():
    white, red, grey, yellow = "#f2f4f6", "#e0342c", "#8b939b", "#ffc31a"
    prof = [[.45, .75], [.68, 1.5], [.76, 2.6], [.73, 3.6], [.58, 4.6], [.33, 5.45], [.0, 6.0]]
    body = lathe("hull", [0, 0, 0], prof, white)
    skin = lambda n, y0, y1, c, rise=.012: grp(n, [lathe("s", [0, 0, 0], [[r+rise if r else 0, y] for r, y in prof], c), span("band", -2, 2, y0, y1, -2, 2, c, mode="intersect")])
    st = [body, skin("nose", 4.65, 6.1, red), skin("ring_lo", 1.45, 1.65, red), skin("ring_hi", 4.45, 4.55, yellow),
          lathe("nozzle", [0, .68, 0], [[.52, -.32], [.34, .12]], grey), cyl("throat", [0, .38, 0], .38, .34, "#22252a", mode="sub"),
          zcyl("port_cut", [0, 3.55, .75], .34, .3, grey, mode="sub"), grp("port_ring", [zcyl("o", [0, 0, 0], .44, .14, grey, round=.3), zcyl("i", [0, 0, 0], .32, .5, grey, mode="sub")], at=[0, 3.55, .72]),
          span("gap_hatch", -.3, .3, 1.85, 2.8, .45, 1, "#1c2026", mode="sub"),
          xcyl("rivet", [0, 3.0, 0], .05, 1.5, grey, round=.5)]
    st.pop(); st += [ball(f"rivet{i}", [.438*math.cos(math.radians(i*45+22.5)), 3.55+.438*math.sin(math.radians(i*45+22.5))*0+.385*math.sin(math.radians(i*45+22.5)), .785], .07, SILVER) for i in range(8)]
    glass = [zcyl("glass", [0, 3.55, .66], .335, .14, "#4f9fd0", round=.2)]
    hatch = [grp("leaf", [lathe("s", [0, 0, 0], [[r+.008 if r else 0, y] for r, y in prof], white), span("clip", -.286, .286, 1.864, 2.786, .45, 1, white, mode="intersect")]),
             span("handle", .1, .2, 2.28, 2.38, .74, .81, grey, round=.5)]
    fin = lambda i, a: grp(f"fin{i}", [grp("shape", [span("plate", -.09, .09, 0, 2.5, -1.15, -.4, red), slant("top", (-.55, 2.5), (-1.15, 1.2), (-1, 1), red),
                                                    slant("under", (-.45, .8), (-.95, 0), (1, -1), red)])], rotate=[0, a, 0])
    fins = [fin(i, a) for i, a in enumerate((0, 120, 240))]
    l = {"Steel": st, "Clear_glass_porthole": glass, "Steel_fins": fins, "Steel_hatch": hatch}
    parts = {"hatch": {"layers": ["Steel_hatch"], "joint": "hinge", "pivot": [-.3, 2.32, .72], "axis": [0, 1, 0]}}
    return veh("rocket", ["rocket ship", "space rocket"], "Cartoon rocket: white hull, red nose cone and three fins it stands on, round porthole, side hatch.", l, parts=parts, hollow=("Steel",), painted=("Steel", "Steel_fins", "Steel_hatch"))

TYPES = {f.__name__: f for f in (car, car_wheel, taxi, police_car, van, ambulance, truck, fire_truck, bus, bicycle, motorcycle, train, airplane, helicopter, rocket)}
if __name__ == "__main__": write(TYPES, sys.argv[1:], pack="vehicles/props/vehicles")
