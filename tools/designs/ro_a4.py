"""RO_A4, the last twenty types of the Roman pack.  python tools/designs/ro_a4.py [id ...]
Writes candidates/cNN.json (keeps the number it used before, in _scratch/ro_a4/nums.json)."""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from classical_kit import *
from classical_kit import _bond
from ro_h2 import B, bound, course, ent, hole, arch, joints, side_joints, col, spread, doors
import beasts as bs
from he22 import horse_head, leg, hleg, gather

NUMS = ROOT / "_scratch/ro_a4/nums.json"
WOOD, WOOD_D, BRONZE, PATINA, PATINA_D = "#7a5233", "#4f3322", "#a07f45", "#63887a", "#48655a"
AWNING, BLUE, BLUE_L = "#a63a2b", "#3b6f9a", "#5b93b5"
MAT = {"Travertine": "travertine", "Marble": {"material": "marble", "finish": ["carved"]}, "Brick": "brick", "Terracotta": "roof_tile", "Bronze": "bronze",
       "Wood": "oak", "Mosaic": "ceramic", "Cloth": "linen", "Concrete": "concrete", "Jars": "terracotta"}
ROUGH = {"Marble": .45, "Bronze": .4}
DESIGNS = {}


def save(path, about, is_, aka, layers, mats=None, mount="ground", setting=("town",), **extra):
    d = ROOT / "roman" / path; nums = json.loads(NUMS.read_text()) if NUMS.exists() else {}; (d / "candidates").mkdir(exist_ok=True)
    if path not in nums:
        nums[path] = "c%02d" % (max([0]+[int(p.stem[1:]) for p in (d / "candidates").glob("c*.json")])+1); NUMS.write_text(json.dumps(nums, indent=1))
    ls = [l if isinstance(l, dict) else L(l[0], l[1], ROUGH.get(l[0].split("_")[0], .8), 1 if l[0].startswith("Bronze") else 0) for l in layers]
    ms = {l["name"]: (mats or {}).get(l["name"], MAT.get(l["name"].split("_")[0])) for l in ls}
    tags = {"schema": 1, "is": is_, "aka": aka, "style": ["classical"], "setting": list(setting), "mount": mount, "layers": {k: v if isinstance(v, dict) else {"material": v} for k, v in ms.items()}, **extra}
    (d / "candidates" / f"{nums[path]}.json").write_text(json.dumps({"about": about, "tags": tags, "layers": ls}, indent=1), encoding="utf-8"); print(path+":"+nums[path])
def design(path):
    def f(fn): DESIGNS[path.split("/")[-1]] = lambda: save("architecture/"+path if not path.startswith("props") else path, **fn()); return fn
    return f
def ends(x): return {"left": {"joins": "wall", "at": [-x, 0, 0], "dir": [-1, 0, 0]}, "right": {"joins": "wall", "at": [x, 0, 0], "dir": [1, 0, 0]}}
def U(x): return {k: v for k, v in x.items() if k != "mode"}
def halfround(n, w, y, d, c, z):
    """Half round cutter standing on y."""
    return grp(n, [cyl("round", [0, y, z], w, d, c, axis="z"), B("up", -w-.1, w+.1, y, y+w+.1, z-d, z+d, c, mode="intersect")], mode="sub")
def water(at, size, **k): return {"for": "water", "at": at, "size": size, **k}


# ---------------------------------------------------------------- shared parts
def doorpair(w, h, y, z, t=.08):
    ls, ms, ps = doors(w, h, t, y, z, studs=False); return ls, ms, ps
def cone(n, R, H, y, c, c2, ribs=36, row=.45, at=(0, 0, 0)):
    """Tiled cone roof: eave radius R at y, apex H higher; cover tiles as ribs, rows as grooves."""
    rib = spl("rib", [(0, .02, R*.995, .065), (0, H*.5, R*.5, .055), (0, H*.93, R*.07, .03)], c2)
    return grp(n, [lathe("cone", [0, H/2, 0], [[R, -H/2], [R*.5, 0], [.02, H/2]], c), grp("ribs", [rib], repeat=rad(ribs, 0)),
                   box("courses", [0, H/2, 0], [2*R+1, row, 2*R+1], dark(c), mode="seam", blend=.03, repeat=lin(1, int(H/(2*row)), 1, 0, 2*row, 0)),
                   cyl("eave", [0, .03, 0], R+.04, .09, c2)], at=[at[0], y+at[1], at[2]])
def pyramid(n, hx, hz, h, c, m=None, **k):
    """Hipped roof solid on y 0: half sizes hx, hz, rise h."""
    m = m or min(hx, hz); a = math.atan2(h, m); ca, sa = math.cos(a), math.sin(a); S_ = 2*(hx+hz)+4
    cut = lambda nm, d, turn: grp(nm, [grp("tilt", [box("half", [0, S_/2, 0], [3*S_, S_, 3*S_], c)], at=[0, h/2, m/2], rotate=[math.degrees(a), 0, 0])], at=[0, 0, 0], rotate=[0, turn, 0], mode="sub")
    def face(nm, turn, d):
        return grp(nm, [grp("shift", [grp("tilt", [box("half", [0, S_/2, 0], [3*S_, S_, 3*S_], c)], at=[0, h/2, m/2], rotate=[math.degrees(a), 0, 0])], at=[0, 0, d-m])], rotate=[0, turn, 0], mode="sub")
    return grp(n, [box("mass", [0, h/2, 0], [2*hx, h, 2*hz], c), face("front", 0, hz), face("back", 180, hz), face("east", 90, hx), face("west", 270, hx)], **k)
def hip_roof(n, hx, hz, h, y, c, c2, pitch=.5, at=(0, 0, 0)):
    m = min(hx, hz); l = math.hypot(m, h); a = math.degrees(math.atan2(h, m)); parts = [pyramid("roof", hx, hz, h, c)]
    for nm, turn, half, d in (("front", 0, hx, hz), ("back", 180, hx, hz), ("east", 90, hz, hx), ("west", 270, hz, hx)):
        nx = int(2*half/pitch)
        ribs = grp("rib_row", [grp("tilt", [cyl("rib", [0, 0, 0], .065, l, c2, axis="z", repeat=lin(nx, sx=pitch))], at=[0, h/2, d-m/2], rotate=[a, 0, 0])], rotate=[0, turn, 0])
        parts.append(grp(nm, [ribs, pyramid("clip", hx+.09, hz+.09, h*(m+.09)/m, c, mode="intersect")]))
    parts.append(box("courses", [0, h/2, 0], [3*hx, .4, 3*hz], dark(c), mode="seam", blend=.028, repeat=lin(1, max(1, int(h/.8)), 1, 0, .8, 0)))
    if abs(hx-hz) > .2: parts.append(cyl("ridge", [0, h, 0], .12, 2*abs(hx-hz), c2, axis="x" if hx > hz else "z", round=.5))
    else: parts.append(ball("knob", [0, h+.06, 0], .34, c2))
    return grp(n, parts, at=[at[0], y, at[2]])
def gable(n, x0, x1, hz, y, rise, c, at=(0, 0, 0)):
    """Triangular wall from x0 to x1 (the gable's thickness), its foot 2 hz wide at y."""
    a = math.atan2(rise, hz); l = math.hypot(rise, hz)
    cut = grp("slope", [box("half", [0, 3, 0], [x1-x0+1, 6, 3*l], c)], at=[(x0+x1)/2, y+rise/2, hz/2], rotate=[math.degrees(a), 0, 0], mode="sub", mirror="z")
    return grp(n, [B("mass", x0, x1, y, y+rise, -hz, hz, c), cut], at=at)
def slopes(n, W, D, rise, y, z, c, c2, both=True, pitch=.55, row=.6, **k):
    """One or two tiled slopes, ridge along x at (y+rise, z)."""
    r = tile_roof("tiles", W, D, rise, c, c2, pitch=pitch, row=row, t=.06, antefix=False, **({"mirror": "z"} if both else {}))
    return grp(n, [r, *([ridge_tiles("ridge", W, .13, c2, pitch=pitch, at=[0, rise+.06, 0])] if both else [])], at=[0, y, z], **k)
def arched(n, w, y0, sp, d, c, at=(0, 0, 0), **k): return hole(n, w, y0, sp, d, c, at=at, **k)
def bars(n, w, y0, sp, z, pitch=.3, t=.05, c=BRONZE, at=(0, 0, 0)):
    """Bronze window grille filling a round-headed opening of half width w."""
    nx = max(1, int(2*w/pitch)); ny = max(1, int((sp+w-y0)/pitch))
    return grp(n, [box("upright", [0, (y0+sp+w)/2, z], [t, sp+w-y0, t], c, repeat=lin(nx, sx=2*w/(nx+.4))), box("rail", [0, (y0+sp+w)/2, z], [2*w+.2, t, t], c, repeat=lin(1, ny, 1, 0, (sp+w-y0)/(ny+.3), 0)),
                   grp("clip", [B("low", -w-.03, w+.03, y0-.03, sp, z-1, z+1, c), cyl("head", [0, sp, z], w+.03, 2, c, axis="z")], mode="intersect")], at=at)


# ---------------------------------------------------------------- 1 mausoleum
@design("buildings/mausoleum_drum")
def _():
    c, m = TRAV, MARBLE; a = 3.2; yb = 2.5; R = 2.75; yd = yb+3.0; w, hd = .55, 1.95
    base = grp("Base", [course("block", a, a, [("f", .24, .14), ("o", .1, .12, .02), ("f", 1.86, 0), ("o", .12, .0, .1), ("f", .18, .15)], c),
                        joints("joints", 2*a-.1, 1.86, .34, .62, 1.4, a, c, .02, .024), side_joints("ends", 2*a-.1, 1.86, .34, .62, 1.4, a, c, .02, .024),
                        B("passage", -w, w, .24, .24+hd, a-1.3, a+.6, c, mode="sub")])
    frame = grp("Door_frame", [B("o", -w-.2, w+.2, 0, hd+.44, a-.15, a+.16, c), B("lintel", -w-.34, w+.34, hd+.44, hd+.6, a-.1, a+.24, c), B("i", -w, w, -.1, hd+.24, a-1.3, a+1, c, mode="sub"), B("sill", -w-.3, w+.3, 0, .24, a-.3, a+.36, c)])
    drum = grp("Drum", [cyl("drum", [0, (yb+yd)/2, 0], R, yd-yb+.02, c), cyl("foot", [0, yb+.14, 0], R+.14, .28, c), cyl("foot2", [0, yb+.34, 0], R+.07, .14, c, round=1),
                        cyl("beds", [0, yb+1.15, 0], R+.3, .02, dark(c), mode="seam", blend=.02, repeat=lin(1, 3, 1, 0, .55, 0)),
                        box("heads", [0, yb+1.15, 0], [.02, 1.65, 2*R+.4], dark(c), mode="seam", blend=.02, repeat=rad(14, 0))])
    fr = grp("Frieze", [cyl("band", [0, yd-.45, 0], R+.04, .9, m), cyl("low", [0, yd-.92, 0], R+.13, .1, m, round=.4),
                        grp("skulls", [bucr(R+.03, yd-.52, m)], repeat=rad(12, 0)),
                        grp("garlands", [spl("garland", [(math.sin(t)*(R+.09), yd-.32-.27*math.sin(math.pi*k/4), math.cos(t)*(R+.09), .045+.045*math.sin(math.pi*k/4)) for k in range(5) for t in [math.radians(3+24*k/4)]], m)], repeat=rad(12, 0))])
    cor = grp("Cornice", [turned("cornice", [("f", .08, R+.12), ("o", .09, R+.12, R+.24), ("f", .14, R+.40), ("o", .07, R+.40, R+.46)], m, at=[0, yd, 0]),
                          box("modillions", [0, yd+.12, 0], [.13, .1, .3], m, repeat=rad(32, R+.22))])
    roof = [cone("cone", R+.42, 1.9, yd+.36, TERRA, TERRA_L, ribs=34, row=.33), grp("Finial", [cyl("neck", [0, 0, 0], .26, .3, m), ball("cap", [0, .28, 0], [.62, .36, .62], m), ball("cone_", [0, .62, 0], [.3, .52, .3], m)], at=[0, yd+2.22, 0])]
    ls, ms, ps = doorpair(w, hd, .24, a-.12)
    return dict(about="Mass: a square travertine base 6.4 m with plinth and cornice, a round drum on it, a tiled cone roof with a marble finial. Cut: the doorway passage into the base, block joints. Repeats: twelve ox skulls with garlands on the marble frieze, modillions, cover tiles round the cone. Two oak door leaves are parts.",
        is_="tomb", aka=["mausoleum", "round tomb", "monument", "sepulchre", "rotunda tomb"], layers=[("Travertine", [base, frame, drum]), ("Marble", [fr, cor, roof[1]]), ("Terracotta", [roof[0]]), *ls], mats=ms, parts=ps, setting=("town", "graveyard"))
def bucr(z, y, c):
    """Ox skull, simple, facing +z on a drum."""
    return grp("skull", [ball("brow", [0, .08, .02], [.30, .24, .16], c), spl("nose", [(0, .08, .05, .085), (0, -.14, .06, .050), (0, -.26, .06, .038)], c, blend=.04), spl("horn", [(.10, .14, .03, .045), (.23, .18, .05, .034), (.26, .30, .05, .012)], c, mirror="x"),
                         ball("eye", [.072, .06, .10], [.075, .065, .08], deep(c), mode="sub", mirror="x")], at=[0, y, z])


# ---------------------------------------------------------------- 2 wall tower
@design("buildings/wall_tower")
def _():
    c, m = BRICK, TRAV; a = 2.2; t = .5; H = 7.7; w, hd = .6, 2.0; ws = (3.55, 5.9)
    slit = lambda y: [B("slit_f", sx-.11, sx+.11, y, y+.9, -a-.3, a+.3, c, mode="sub") for sx in (-.85, .85)]+[B("slit_s", -a-.3, a+.3, y, y+.9, sz-.11, sz+.11, c, mode="sub") for sz in (-.85, .85)]
    body = grp("Body", [box("block", [0, H/2, 0], [2*a, H, 2*a], c), joints("joints", 2*a-.04, H-.8, .8, .23, .6, a, c, .016, .016), side_joints("ends", 2*a-.04, H-.8, .8, .23, .6, a, c, .016, .016),
                        B("hollow", -a+t, a-t, .15, H-.3, -a+t, a-t, c, mode="sub"), B("door", -w, w, .15, .15+hd-w, a-1, a+1, c, mode="sub"), cyl("door_head", [0, .15+hd-w, a], w, 2, c, axis="z", mode="sub"), *slit(ws[0]), *slit(ws[1])])
    st = [course("Base", a, a, [("f", .55, .16), ("o", .12, .14, .03), ("f", .13, .03)], m), B("door_cut", -w, w, .15, .8, a-.3, a+.4, m, mode="sub")]
    base = grp("Base_course", st)
    bands = [course(f"String{i}", a, a, [("f", .08, .05), ("o", .08, .05, .13), ("f", .1, .14)], m, at=[0, y, 0]) for i, y in enumerate((2.85, 5.2, H-.3))]
    top = grp("Parapet", [B("walk", -a-.14, a+.14, H-.05, H+.12, -a-.14, a+.14, m), B("wall", -a-.08, a+.08, H+.1, H+.65, -a-.08, a+.08, m), B("in", -a+.3, a-.3, H+.12, H+2, -a+.3, a-.3, m, mode="sub"),
                          grp("front", [B("merlon", -.35, .35, H+.6, H+1.2, a-.3, a+.08, m), B("cap", -.41, .41, H+1.2, H+1.32, a-.34, a+.14, m)], repeat=lin(4, sx=1.253), mirror="z"),
                          grp("sides", [box("merlon", [a-.11, H+.9, 0], [.38, .6, .7], m, mirror="x", repeat=lin(1, 1, 2, 0, 0, 1.253)), box("cap", [a-.1, H+1.26, 0], [.48, .12, .82], m, mirror="x", repeat=lin(1, 1, 2, 0, 0, 1.253))])])
    dframe = grp("Door_arch", [arch("arch", w, w+.32, .2, m, [0, .15+hd-w, a], stones=9, out=.04), grp("jambs", [B("jamb", w, w+.3, 0, .15+hd-w, a-.1, a+.14, m)], mirror="x"), B("sill", -w-.3, w+.3, 0, .15, a-.2, a+.4, m)])
    sills = grp("Slit_stones", [grp(f"level{i}", [grp("front", [B("sill", -.22, .22, y-.12, y, a-.05, a+.12, m), B("head", -.24, .24, y+.9, y+1.04, a-.05, a+.08, m)], repeat=lin(2, sx=1.7), mirror="z"),
                                                 grp("side", [box("sill", [a+.035, y-.06, 0], [.17, .12, .44], m, mirror="x", repeat=lin(1, 1, 2, 0, 0, 1.7)), box("head", [a+.015, y+.97, 0], [.13, .14, .48], m, mirror="x", repeat=lin(1, 1, 2, 0, 0, 1.7))])]) for i, y in enumerate(ws)])
    zd = a-.14; yh = .15+hd-w
    leaf = [grp("Leaf", [B("boards", -w, w, .15, yh, zd-.05, zd+.05, WOOD), cyl("head", [0, yh, zd], w, .1, WOOD, axis="z"), box("grooves", [0, 1.2, zd+.05], [.02, 2.4, .03], WOOD_D, mode="sub", repeat=lin(5, sx=.22))])]
    iron = [box("straps", [0, .95, zd+.055], [2*w-.1, .09, .03], BRONZE, repeat=lin(1, 2, 1, 0, .8, 0)), {"name": "ring", "preset": "torus", "at": [.28, 1.15, zd+.09], "major": .09, "minor": .02, "axis": "z", "color": BRONZE}]
    return dict(about="Mass: a square brick tower 4.4 m, hollow, walls .5. Cut: an arched door, two floors of slit windows right through on all sides, brick joints. Travertine plinth, three string courses, window stones, parapet with merlons. The oak door with its bronze straps is a part.",
        is_="tower", aka=["watchtower", "wall tower", "defence tower", "turret", "city wall tower"], layers=[("Brick", [body]), ("Travertine", [base, *bands, top, dframe, sills]), ("Wood", leaf), ("Bronze", iron)], setting=("town", "castle"),
        parts={"door": {"layers": ["Wood", "Bronze"], "joint": "hinge", "pivot": [-w, .15, zd], "axis": [0, 1, 0]}})


# ---------------------------------------------------------------- 3 altar platform
@design("temple/altar_platform")
def _():
    c = MARBLE; X, Z, h = 2.8, 2.2, 1.2; sw = 1.0; n = 6; st = h/n
    plat = [course("Platform", X-.1, Z-.1, [("f", .2, .14), ("o", .09, .12, .02), ("f", .66, 0), ("o", .1, .0, .09), ("f", .15, .12)], c),
            box("panels", [0, .62, Z-.1], [.62, .40, .1], deep(c), mode="sub", repeat=lin(6, sx=.9)), box("side_panels", [X-.1, .62, 0], [.1, .40, .62], deep(c), mode="sub", mirror="x", repeat=lin(1, 1, 4, 0, 0, .95)),
            B("stair_gap", -sw, sw, 0, 2, Z-.6, Z+1, c, mode="sub")]
    steps = grp("Steps", [grp("flight", [B(f"step{i}", -sw, sw, 0, h-st*i, Z-.7, Z-.6+.27*(i+1), c, round=.02) for i in range(n)]), grp("cheeks", [B("cheek", sw, sw+.24, 0, .42, Z-.1, Z+1.05, c, round=.02), B("cap", sw-.02, sw+.28, .42, .52, Z-.1, Z+1.09, c, round=.04)], mirror="x")])
    post = lambda x, z: grp("post", [B("post", -.11, .11, 0, .82, -.11, .11, c, round=.03), B("cap", -.14, .14, .82, .9, -.14, .14, c, round=.04), ball("knob", [0, .98, 0], .18, c)], at=[x, h, z])
    bx, bz = X-.14, Z-.14
    bal = lambda nm, x0, x1, z: grp(nm, [baluster("baluster", .58, .075, c, at=[0, 0, 0])], at=[(x0+x1)/2, h+.08, z], repeat=lin(int((x1-x0)/.25), sx=(x1-x0)/int((x1-x0)/.25)))
    rail = lambda nm, x0, x1, z0, z1: grp(nm, [B("sill", x0, x1, h, h+.09, z0-.1, z1+.1, c), B("rail", x0, x1, h+.66, h+.78, z0-.11, z1+.11, c, round=.1)])
    balus = grp("Balustrade", [bal("back", -bx, bx, -bz), grp("front", [bal("f", sw+.14, bx, bz), rail("fr", sw+.14, bx, bz, bz), post(sw+.14, bz)], mirror="x"), rail("back_rail", -bx, bx, -bz, -bz),
                               grp("sides", [grp("turn", [baluster("baluster", .58, .075, c)], at=[bx, h+.08, 0], repeat=lin(1, 1, 16, 0, 0, .25)), B("sill", bx-.1, bx+.1, h, h+.09, -bz, bz, c), B("rail", bx-.11, bx+.11, h+.66, h+.78, -bz, bz, c, round=.1)], mirror="x"),
                               grp("corners", [post(bx, bz), post(bx, -bz), post(bx, 0)], mirror="x")])
    ax, az = .72, .55; zc = -.5
    altar = grp("Altar", [B("dais", -1.3, 1.3, h, h+.22, zc-1.0, zc+1.0, c, round=.02), course("die", ax, az, [("f", .18, .16), ("o", .09, .14, .02), ("f", .9, 0), ("o", .1, .0, .13), ("f", .16, .17)], c, at=[0, h+.22, zc]),
                          B("table", -ax+.06, ax-.06, h+1.63, h+1.76, zc-az+.06, zc+az-.06, c, round=.05), grp("bolsters", [cyl("roll", [ax-.02, h+1.76, zc], .13, 2*az+.16, c, axis="z", round=.3)], mirror="x"),
                          grp("roundel", [{"name": "wreath", "preset": "torus", "at": [0, h+.94, zc+az], "major": .26, "minor": .055, "axis": "z", "color": c}, rosette("flower", .17, .08, c, at=[0, h+.94, zc+az-.01])])])
    return dict(about="Mass: a moulded marble platform 5.6 x 4.4 x 1.2 m. Cut: sunk panels round it, the gap for the steps. Six steps between two cheek blocks in front; a balustrade of turned balusters and knobbed posts round the top; on a low dais the altar with a moulded die, a wreath and rosette, a table with two bolster rolls. Mirror in x. No fire: a socket on the table.",
        is_="altar", aka=["altar platform", "sacrificial altar", "shrine", "ara", "temple altar"], layers=[("Marble", [grp("Stage", plat), steps, balus, altar])], setting=("temple",), sockets={"flame": {"for": "fire", "at": [0, round(h+1.76, 3), zc], "size": .5}})


# ---------------------------------------------------------------- 4 caldarium apse
@design("baths/caldarium_apse")
def _():
    c = BRICK; X, H = 3.8, 6.0; zf, zb = 1.4, -2.2; R = 2.3; za = .2; sp = 3.5; t = .45
    mass = grp("Mass", [B("block", -X, X, 0, H-.55, zb, zf, c), cyl("vault_back", [0, sp, (za+zf)/2-.7], R+.4, zf-za+1.4, c, axis="z"),
                        joints("joints_front", 2*X, H-.9, .35, .24, .62, zf, c, .016, .016),
                        grp("apse", [cyl("apse", [0, sp/2+.15, za], R, sp-.3+.02, c), B("front", -R, R, .3, sp, za, zf+1, c)], mode="sub"),
                        grp("vault", [cyl("barrel", [0, sp, (za+zf+1)/2], R, zf+1-za, c, axis="z")], mode="sub"),
                        halfround("big_window", 1.75, sp+.25, 3.4, c, za-1.6),
                        grp("win", [arched("w", .34, 1.0, 2.55, 2.6, c, at=[0, 0, za-R+.3])], mode="sub"),
                        grp("win_side", [grp("turn", [arched("w", .34, 1.0, 2.55, 2.2, c, at=[0, 0, -R])], at=[0, 0, za], rotate=[0, -42, 0])], mirror="x", mode="sub"),
                        grp("niches", [U(arched("niche", .5, .3, 2.6, 1.3, c, at=[3.05, 0, zf])), U(arched("top_niche", .3, 3.6, 4.1, .6, c, at=[3.05, 0, zf]))], mirror="x", mode="sub")])
    brick_arch = grp("Arches", [arch("vault_arch", R, R+.42, .3, c, [0, sp, zf-.12], stones=21, key=0), grp("niche_arches", [arch("a", .5, .72, .2, c, [3.05, 2.6, zf-.04], stones=9, key=0, out=.03)], mirror="x"),
                                arch("window_arch", 1.75, 2.0, .2, c, [0, sp+.25, za+.0], stones=17, key=0, out=.03)])
    stone = grp("Stone", [B("floor", -X, X, 0, .3, zb, zf+.25, TRAV), B("sill", -1.9, 1.9, sp+.12, sp+.28, za-.5, za+.2, TRAV),
                          grp("caps", [B("cap", R-.05, R+.55, sp-.14, sp+.1, zf-.3, zf+.14, TRAV), B("pier", R, R+.42, .3, sp-.1, zf-.2, zf+.08, TRAV), B("base", R-.05, R+.5, .3, .55, zf-.3, zf+.14, TRAV), B("eave", 2.75, X+.14, H-.6, H-.45, zb-.1, zf+.12, TRAV)], mirror="x"),
                          grp("ledge", [cyl("o", [0, sp-.02, za], R+.02, .18, TRAV), cyl("i", [0, sp, za], R-.14, 1, TRAV, mode="sub"), B("back", -3, 3, sp-.3, sp+.3, za-3, za+.0, TRAV, mode="intersect")])])
    roof = grp("Roofs", [grp("side", [grp("turn", [tile_roof("tiles", zf-zb+.2, 1.35, .55, pitch=.45, row=.45, antefix=False)], rotate=[0, 90, 0], at=[0, 0, (zf+zb)/2]), ], at=[2.6, H-.52, 0]),
                         ], mirror="x")
    fill = grp("Roof_beds", [gable_x(2.6, X+.05, H-.57, H-.02, zb, zf-.02, c)], mirror="x")
    vault_top = grp("Vault_cover", [cyl("o", [0, sp, (za+zf)/2-.7], R+.55, zf-za+1.3, TERRA, axis="z"), cyl("i", [0, sp, 0], R+.38, 9, TERRA, axis="z", mode="sub"), B("up", -3, 3, H-.7, 8, -3, 3, TERRA, mode="intersect"),
                                    box("ribs", [0, H, 0], [9, 1.6, .035], TERRA_D, mode="seam", blend=.03, repeat=lin(1, 1, 8, 0, 0, .42))])
    wins = [grp("big_clip", [bars("big", 1.75, sp+.25-1.75, sp+.25, za-.22, pitch=.42, t=.055), B("up", -2, 2, sp+.22, 8, za-1, za+1, BRONZE, mode="intersect")]), bars("mid", .34, 1.0, 2.55, za-R-.2, pitch=.22, t=.04),
            grp("sides", [grp("turn", [bars("bars", .34, 1.0, 2.55, -R-.2, pitch=.22, t=.04)], at=[0, 0, za], rotate=[0, -42, 0])], mirror="x")]
    return dict(about="The end of a bath hall seen from inside, cut away. Mass: a brick block 7.6 m wide and 6 m high with a barrel vault over the middle. Cut: a half round apse open to the front, a half round window over three tall arched ones, all with bronze bars, a niche with a little one above in each pier, brick joints. Travertine floor, ledge, pilaster caps; tiled shoulders and vault cover. Mirror in x.",
        is_="apse", aka=["bath hall", "caldarium", "thermae", "roman baths", "bath apse"], layers=[("Brick", [bound("Walls", [mass, brick_arch, fill], X+.1, 0, H+.6, zb-.1, zf+.3, c)]), ("Travertine", [stone]), ("Terracotta", [roof, vault_top]), ("Bronze", wins)], setting=("bath",))
def gable_x(x0, x1, y0, y1, z0, z1, c):
    """Wedge from x0 (high, y1) to x1 (low, y0) under a lean-to roof, z0..z1."""
    a = math.atan2(y1-y0, x1-x0)
    return grp("wedge", [B("mass", x0, x1, y0, y1, z0, z1, c), grp("cut", [box("half", [0, 2, 0], [6, 4, z1-z0+1], c)], at=[(x0+x1)/2, (y0+y1)/2, (z0+z1)/2], rotate=[0, 0, -math.degrees(a)], mode="sub")])


# ---------------------------------------------------------------- 5 temple bay
@design("temple/temple_bay")
def _():
    c = MARBLE; X = 1.5; ys = .36; hc = 3.6; r = .27; ye = ys+hc
    steps = grp("Steps", [B("s0", -X, X, 0, .12, -.72, .72, c), B("s1", -X, X, .12, .24, -.6, .6, c), B("s2", -X, X, .24, ys, -.48, .48, c),
                          box("joints", [0, .18, 0], [.012, .45, 1.6], dark(c), mode="seam", blend=.01, repeat=lin(3, sx=1.0))])
    one = column("column", "greek_doric", hc, c, r0=r, r1=r*.8, flutes=20, at=[.75, ys, 0])
    cols = grp("Columns", [one], mirror="x")
    y1, y2, y3 = ye+.34, ye+.82, ye+1.06
    beam = grp("Architrave", [B("beam", -X, X, ye, y1-.06, -.27, .27, c), B("taenia", -X, X, y1-.06, y1, -.31, .31, c), B("frieze", -X, X, y1, y2, -.25, .25, c),
                              B("cap", -X, X, y2, y2+.07, -.31, .31, c), B("bed", -X, X, y2+.07, y2+.12, -.36, .36, c), B("corona", -X, X, y2+.12, y3-.04, -.50, .50, c), B("lip", -X, X, y3-.04, y3, -.53, .53, c)])
    tri = grp("tri", [B("plate", -.17, .17, y1, y2-.005, 0, .29, c), box("groove", [0, (y1+y2)/2-.03, .29], [.05, y2-y1-.08, .07], dark(c), mode="sub", repeat=lin(2, sx=.11)), box("edge", [.17, (y1+y2)/2-.03, .29], [.05, y2-y1-.08, .07], dark(c), mode="sub", mirror="x"),
                      B("regula", -.17, .17, y1-.11, y1-.06, 0, .30, c), box("drops", [0, y1-.14, .28], [.045, .06, .045], c, repeat=lin(5, sx=.068)), B("mutule", -.17, .17, y2+.08, y2+.13, .3, .47, c)])
    tris = grp("Triglyphs", [grp("row", [tri], repeat=lin(5, sx=.75)), B("clip", -X, X, 0, 9, -1, 1, c, mode="intersect")], mirror="z")
    return dict(about="One bay of a Doric front. Mass: three steps, two fluted columns without bases at x = -.75 and .75, architrave, triglyph frieze with drops, cornice. Ends flat and square at x = -1.5 and 1.5: set copies 3 m apart and the columns stand every 1.5 m; the triglyph cut in half at each end is completed.",
        is_="colonnade", aka=["temple front", "doric bay", "columns", "portico", "temple columns"], layers=[("Marble", [steps, cols, beam, tris])], setting=("temple",), sockets=ends(X))


# ---------------------------------------------------------------- 6 nymphaeum
@design("town/nymphaeum_niche")
def _():
    c, m = MARBLE, TRAV; X = 1.15; zb = -.56; zf = .2; R = .68; y0, sp = .7, 2.0
    wall = grp("Wall", [B("wall", -X, X, 0, 2.95, zb, zf, m), joints("joints", 2*X, 2.9, 0, .29, .72, (zf-zb)/2, m, .01, .012),
                        grp("niche", [cyl("low", [0, (y0+sp)/2, zf], R, sp-y0, m), ball("head", [0, sp, zf], 2*R, m), B("floor", -R, R, sp-.02, sp+.02, zf-R+.05, zf+R, m)], mode="sub")])
    wall["children"][1]["at"] = [0, 0, (zf+zb)/2]
    lining = grp("Lining", [grp("drum", [cyl("o", [0, (y0+sp)/2, zf], R+.02, sp-y0, BLUE), cyl("i", [0, (y0+sp)/2, zf], R-.04, sp, BLUE, mode="sub"), B("back", -1, 1, 0, 3, zf-1, zf-.03, BLUE, mode="intersect")]),
                            grp("dome", [ball("o", [0, sp, zf], 2*R+.04, BLUE), ball("i", [0, sp, zf], 2*R-.08, BLUE, mode="sub"), B("back", -1, 1, sp, 3, zf-1, zf-.03, BLUE, mode="intersect"),
                                         grp("shell_rays", [cyl("ray", [0, .36, 0], .03, .72, BLUE_L, round=.5, repeat=rad(11, .0, "z"))], at=[0, sp, zf-R+.04], mode="seam", blend=.012)]),
                            box("courses", [0, 1.35, zf-R/2], [2*R+.2, .012, R+.1], BLUE_L, mode="seam", blend=.012, repeat=lin(1, 5, 1, 0, .24, 0)), box("tesserae", [0, 1.35, zf], [.012, 1.3, 2*R+.3], BLUE_L, mode="seam", blend=.012, repeat=rad(16, 0))])
    trim = grp("Aedicula", [grp("colonnettes", [column("column", "corinthian", 1.45, c, r0=.085, r1=.075, detail=False, at=[.86, .58, zf+.14]), B("plinth", .72, 1.0, 0, .58, zf-.02, zf+.30, c, round=.02)], mirror="x"),
                            arch("Arch", R, R+.14, .1, c, [0, sp, zf+.02], stones=11, out=.025), B("beam", -1.05, 1.05, 2.72, 2.9, zf-.1, zf+.30, c), B("cornice", -1.18, 1.18, 2.9, 2.99, zb, zf+.38, c, round=.05),
                            grp("impost", [B("imp", R, .98, 1.97, 2.09, zf-.05, zf+.3, c)], mirror="x")])
    ped = grp("Pediment", [grp("half", [B("mass", 0, 1.1, 2.98, 3.4, zf-.2, zf+.18, c), grp("slope", [box("cut", [0, 1, 0], [3, 2, 1], c)], at=[.55, 3.16, zf], rotate=[0, 0, -18.5], mode="sub")], mirror="x"),
                           grp("rake", [grp("r", [box("bar", [0, 0, 0], [1.22, .09, .5], c, round=.1)], at=[.56, 3.2, zf+.08], rotate=[0, 0, -19.5])], mirror="x"), rosette("flower", .14, .07, c, at=[0, 3.14, zf+.17])])
    basin = grp("Basin", [B("block", -.72, .72, 0, .55, zf-.05, zf+.75, c, round=.02), B("rim", -.78, .78, .55, .68, zf-.05, zf+.81, c, round=.1), B("trough", -.62, .62, .28, 1, zf+.08, zf+.66, c, mode="sub"),
                          grp("cascade", [B("step_low", -.28, .28, .7, .82, zf-R+.0, zf-.05, c, round=.03), B("step_mid", -.22, .22, .82, .94, zf-R, zf-.25, c, round=.03), B("step_top", -.16, .16, .94, 1.06, zf-R, zf-.45, c, round=.03), B("sill", -R, R, .62, .72, zf-R, zf+.05, c, round=.03)]),
                          B("panel", -.5, .5, .12, .44, zf+.74, zf+.9, deep(c), mode="sub")])
    spout = [cyl("spout", [0, 1.2, zf-R+.09], .045, .18, BRONZE, axis="z"), {"name": "mouth", "preset": "torus", "at": [0, 1.2, zf-R+.19], "major": .048, "minor": .014, "axis": "z", "color": BRONZE}, cyl("plate", [0, 1.2, zf-R+.045], .1, .04, BRONZE, axis="z", round=.5)]
    return dict(about="Mass: a travertine wall 2.3 m wide with a marble aedicula. Cut: a half round niche with a half dome, lined with blue mosaic (its own layer, with a shell drawn in the dome). Two colonnettes on plinths, an arch, a cornice and a pediment. Three little steps in the niche for the water to run down into a marble trough; bronze spout. No water: sockets.",
        is_="fountain", aka=["nymphaeum", "wall fountain", "garden niche", "mosaic fountain", "water niche"], layers=[("Travertine", [wall]), ("Mosaic", [lining]), ("Marble", [trim, ped, basin]), ("Bronze", spout)], setting=("town", "garden"),
        sockets={"spout": water([0, 1.2, round(zf-R+.2, 3)], .06, dir=[0, -.3, 1]), "basin": water([0, .52, round(zf+.37, 3)], .9)})


# ---------------------------------------------------------------- 7 insula wall
def win(n, x, y, w, h, z, c):
    """Framed window: stone sill and head, wooden frame with a cross bar."""
    return [grp(n+"_stone", [B("sill", x-w-.1, x+w+.1, y-.1, y, z-.05, z+.14, TRAV), arch("head", w, w+.18, .12, c, [x, y+h-w*.4, z-.01], stones=7, key=0, out=.03)])]
def woodwin(n, w, y, sp, z, at=(0, 0, 0)):
    return grp(n, [arched("o", w, y, sp, .1, WOOD), arched("i", w-.07, y+.07, sp, .3, WOOD), B("mid", -.03, .03, y, sp+w, -.04, .04, WOOD), B("bar", -w, w, sp-.04, sp+.03, -.04, .04, WOOD)], at=[at[0], at[1], z])
def balcony(n, w, y, z, d=.55, at=0):
    stone = grp(n+"_slab", [B("slab", -w, w, y, y+.13, z-.1, z+d, TRAV, round=.05), box("brackets", [0, y-.12, z+d*.33], [.14, .25, d*.66], TRAV, round=.1, repeat=lin(3, sx=w*.85))], at=[at, 0, 0])
    nx = int(2*w/.17)
    wood = grp(n+"_rail", [box("post", [0, y+.55, z+d-.07], [.055, .85, .055], WOOD, repeat=lin(nx, sx=2*(w-.05)/(nx-1))), B("top", -w, w, y+.95, y+1.03, z+d-.12, z+d-.02, WOOD),
                           grp("sides", [B("top", w-.1, w-.02, y+.95, y+1.03, z, z+d-.05, WOOD), box("posts", [w-.06, y+.55, z+d*.45], [.055, .85, .055], WOOD)], mirror="x")], at=[at, 0, 0])
    return stone, wood
@design("town/insula_wall")
def _():
    c = BRICK; X = 2.0; t = .25; H = 8.5; z = t
    wins = [(x, y) for x in (-.9, .9) for y in (4.0, 6.6)]
    body = grp("Wall", [B("wall", -X, X, 0, H, -t, t, c), joints("joints", 2*X, H-.3, .3, .2, .5, t, c, .012, .014),
                        arched("shop", 1.05, -.1, 1.75, 2, c, at=[-.7, 0, 0]), B("door", .9, 1.75, -.1, 2.35, -1, 1, c, mode="sub"),
                        *[arched(f"w{i}", .36, y, y+1.05, 2, c, at=[x, 0, 0]) for i, (x, y) in enumerate(wins)]])
    st = [B("plinth_l", -X, -1.75, 0, .35, -t-.06, t+.06, TRAV), B("plinth_m", .35, .9, 0, .35, -t-.06, t+.06, TRAV), B("plinth_r", 1.75, X, 0, .35, -t-.06, t+.06, TRAV),
          course("string1", X, t, [("f", .07, .03), ("o", .06, .03, .1), ("f", .09, .11)], TRAV, at=[0, 3.15, 0], flat=True), course("string2", X, t, [("f", .06, .03), ("f", .09, .08)], TRAV, at=[0, 5.85, 0], flat=True),
          course("cornice", X, t, [("f", .1, .04), ("o", .08, .04, .16), ("f", .12, .2)], TRAV, at=[0, H-.15, 0], flat=True),
          arch("shop_arch", 1.05, 1.36, 2*t, BRICK_L, [-.7, 1.75, 0], stones=15, out=.03), B("lintel", .75, 1.9, 2.35, 2.55, -t-.04, t+.04, TRAV), B("step", .85, 1.8, 0, .08, -t-.05, t+.25, TRAV),
          *[x for i, (x_, y) in enumerate(wins) for x in win(f"w{i}", x_, y, .36, 1.41, z, BRICK_L)]]
    bal, rail = balcony("balcony", 1.55, 3.78, z, at=0)
    wd = [woodwin(f"frame{i}", .36, y, y+1.05, -.02, at=[x, 0, 0]) for i, (x, y) in enumerate(wins)]
    wd += [grp("shop_beam", [B("beam", -1.78, .38, 1.72, 1.86, -.1, .1, WOOD), B("transom", -.73, -.67, 1.8, 2.8, -.05, .05, WOOD)]), rail]
    lf = [B("boards", .9, 1.75, .08, 2.35, -.06, .02, WOOD), box("grooves", [1.325, 1.2, .02], [.02, 2.4, .03], WOOD_D, mode="sub", repeat=lin(3, sx=.21))]
    iron = [box("straps", [1.325, 1.2, .03], [.75, .08, .025], BRONZE, repeat=lin(1, 3, 1, 0, .8, 0)), ball("knob", [1.6, 1.15, .07], .1, BRONZE)]
    eave = slopes("Eave", 2*X, .75, .32, H+.05, t-.2, TERRA, TERRA_L, both=False, pitch=.5, row=.4)
    cap = B("eave_bed", -X, X, H+.05, H+.4, -t, t-.15, TERRA_D)
    return dict(about="One bay, 4 m, of an apartment house front. Mass: a brick wall .5 thick, 8.9 m. Cut: a wide arched shop opening, a house door, two storeys of arched windows, brick joints. Travertine plinth, string courses and cornice, a balcony on brackets with an oak rail at the first floor, a short tiled eave. The door leaf is a part. Ends flat and square at x = -2 and 2: copies set 4 m apart continue every line.",
        is_="wall", aka=["apartment front", "insula", "shop house front", "facade", "tenement wall"], layers=[("Brick", [body, *[x for x in st if x["name"] == "shop_arch" or x["name"].endswith("_stone")]]), ("Travertine", [x for x in st if x["name"] != "shop_arch" and not x["name"].endswith("_stone")]+[bal]),
        ("Terracotta", [eave, cap]), ("Wood", wd), ("Wood_door", lf), ("Bronze_door", iron)], sockets=ends(X), parts={"door": {"layers": ["Wood_door", "Bronze_door"], "joint": "hinge", "pivot": [1.75, .08, 0], "axis": [0, 1, 0]}})


# ---------------------------------------------------------------- 8 shopfront
@design("town/shopfront")
def _():
    c = TRAV; X = 1.7; zf, zb = .3, -1.5; H = 4.45; wl = 1.25
    shell = grp("Walls", [B("block", -X, X, 0, H-.2, zb, zf, c), joints("joints", 2*X, H-.4, .2, .42, 1.0, zf, c, .012, .016),
                          grp("room", [B("low", -wl, wl, .12, 2.15, zb+.3, zf+1, c), B("up", -wl, wl, 2.65, 3.9, zb+.3, zf-.3, c)], mode="sub"),
                          grp("shop_arch", [cyl("head", [0, 1.45, 0], wl, 2*zf+1.0, c, axis="z")], mode="sub"),
                          arched("upper", wl-.15, 2.75, 2.95, 1.6, c, at=[0, 0, zf])])
    fl = [B("floor", -X, X, 0, .12, zb, zf+.45, c, round=.02), B("cornice", -X-.1, X+.1, H-.2, H-.08, zb-.05, zf+.1, c, round=.05), B("cornice2", -X-.16, X+.16, H-.08, H, zb-.08, zf+.16, c, round=.05),
          B("mid", -X-.04, X+.04, 2.55, 2.75, zf-.35, zf+.14, c, round=.04),
          grp("pilasters", [B("shaft", wl+.08, X-.06, .12, H-.2, zf-.05, zf+.08, c), B("base", wl+.03, X-.01, .12, .42, zf-.05, zf+.13, c), B("cap", wl+.03, X-.01, H-.42, H-.2, zf-.05, zf+.13, c), B("imp", wl-.02, X-.01, 1.38, 1.52, zf-.3, zf+.15, c)], mirror="x")]
    br = grp("Relieving_arch", [arch("arch", wl, wl+.32, .2, BRICK, [0, 1.45, zf-.04], stones=19, key=0, out=.04), grp("upper_arch", [arch("a", wl-.15, wl+.06, .14, BRICK, [0, 2.95, zf-.02], stones=15, key=0, out=.02)])])
    br["children"][0]["children"].append(B("trim", -X, X, 1.45, 2.55, -1, 1, BRICK, mode="intersect"))
    counter = grp("Counter", [B("front", -.95, .5, .12, .98, zf-.32, zf+.14, MARBLE), B("leg", -.95, -.45, .12, .98, zf-.9, zf-.3, MARBLE),
                              B("top", -1.02, .57, .98, 1.08, zf-.4, zf+.22, MARBLE, round=.2), B("top_leg", -1.02, -.38, .98, 1.08, zf-.95, zf-.3, MARBLE, round=.2),
                              grp("jars", [cyl("mouth", [0, 1.0, 0], .15, .5, MARBLE_D)], at=[-.14, 0, zf-.09], repeat=lin(3, sx=.44), mode="sub"), cyl("jar4", [-.7, 1.0, zf-.66], .15, .5, MARBLE_D, mode="sub"),
                              box("inlay", [-.22, .55, zf+.14], [.34, .5, .04], deep(MARBLE), mode="sub", repeat=lin(3, sx=.44))])
    jar = lambda n, x, z: grp(n, [{"name": "rim", "preset": "torus", "at": [0, 1.08, 0], "major": .155, "minor": .035, "color": "#a95f3c"}, ball("belly", [0, .75, 0], [.36, .6, .36], "#a95f3c"), cyl("neck", [0, .98, 0], .15, .22, "#a95f3c"), cyl("bore", [0, 1.0, 0], .11, .5, "#6f3b25", mode="sub"), ball("hollow", [0, .76, 0], [.28, .5, .28], "#6f3b25", mode="sub")], at=[x, 0, z])
    jars = [jar(f"jar{i}", x, zf-.09) for i, x in enumerate((-.58, -.14, .30))]+[jar("jar3", -.7, zf-.66)]
    wood = [grp("Mezzanine", [B("floor", -wl-.05, wl+.05, 2.2, 2.32, zb+.25, zf-.25, WOOD), box("joists", [0, 2.14, -.55], [.12, .14, 1.55], WOOD_D, repeat=lin(6, sx=.45))]),
            grp("Rail", [box("post", [0, 3.0, zf-.12], [.06, .55, .06], WOOD, repeat=lin(13, sx=.18)), B("top", -wl+.1, wl-.1, 3.26, 3.34, zf-.17, zf-.07, WOOD), B("low", -wl+.1, wl-.1, 2.75, 2.8, zf-.17, zf-.07, WOOD)]),
            grp("Shelves", [B("shelf", -.1, 1.2, 1.1, 1.16, zb+.28, zb+.62, WOOD), B("shelf2", -.1, 1.2, 1.55, 1.61, zb+.28, zb+.62, WOOD), box("ups", [.55, 1.0, zb+.45], [.06, 1.8, .34], WOOD, repeat=lin(2, sx=1.2))]),
            grp("Back_door_frame", [B("o", -.42, .42, 2.65, 3.85, zb+.28, zb+.38, WOOD_D), B("i", -.34, .34, 2.6, 3.77, zb+.2, zb+.5, WOOD_D, mode="sub")])]
    lf = [B("boards", -.34, .34, 2.66, 3.77, zb+.3, zb+.36, WOOD), box("grooves", [0, 3.2, zb+.36], [.015, 1.2, .02], WOOD_D, mode="sub", repeat=lin(3, sx=.17))]
    return dict(about="Mass: a travertine front 3.4 m wide with a shallow hollow room behind. Cut: a wide arched shop opening, an arched mezzanine opening above, block joints. Brick relieving arches, pilasters, two cornices. An L shaped marble counter with four sunk clay jars, mouths open. Oak mezzanine floor, rail, bare shelves; the little back door is a part.",
        is_="shop", aka=["taberna", "shop front", "market shop", "tavern counter", "thermopolium"], layers=[("Travertine", [shell, *fl]), ("Brick", [br]), ("Marble", [counter]), ("Jars", jars), ("Wood", wood), ("Wood_door", lf)],
        parts={"door": {"layers": ["Wood_door"], "joint": "hinge", "pivot": [-.34, 2.66, zb+.33], "axis": [0, 1, 0]}})


# ---------------------------------------------------------------- 9 tunnel vault
@design("town/tunnel_vault")
def _():
    c = TRAV; L2 = 3.0; X = 1.75; sp = 1.75; ri = 1.2; ro = 1.62
    zs = (-1.35, 1.35)
    body = grp("Tunnel", [B("walls", -X, X, 0, sp+.05, -L2, L2, c), cyl("vault", [0, sp, 0], ro, 2*L2, c, axis="z"),
                          grp("dormers", [B("box", 0, 1.5, sp+.2, sp+1.45, -.48, .48, c), B("cap", 0, 1.58, sp+1.45, sp+1.57, -.56, .56, c)], at=[0, 0, 0]),
                          B("floor_keep", -X, X, 0, .22, -L2, L2, c)])
    body["children"][2] = grp("dormers", [body["children"][2]], repeat=lin(1, 1, 2, 0, 0, 2.7))
    body["children"] += [box("beds", [0, .98, 0], [2*X+.4, .022, 2*L2+.2], dark(c), mode="seam", blend=.016, repeat=lin(1, 4, 1, 0, .44, 0)),
                         box("heads", [0, .9, 0], [2*X+.4, 1.7, .022], dark(c), mode="seam", blend=.026, repeat=lin(1, 1, 7, 0, 0, .86)),
                         grp("rings", [cyl("ring", [0, sp, 0], ro+.06, .016, dark(c), axis="z")], mode="seam", blend=.018, repeat=lin(1, 1, 7, 0, 0, .86)),
                         grp("voids", [B("way", -ri, ri, .22, sp, -L2-1, L2+1, c), cyl("arch", [0, sp, 0], ri, 2*L2+2, c, axis="z")], mode="sub"),
                         grp("shafts", [B("shaft", 0, 2.2, sp+.45, sp+1.15, -.28, .28, c)], repeat=lin(1, 1, 2, 0, 0, 2.7), mode="sub")]
    front = grp("Faces", [arch("arch", ri, ro, .1, c, [0, sp, L2-.07], stones=13, key=0, out=.02)], mirror="z")
    return dict(about="Mass: a stone box 3.5 m wide with a barrel roof, 6 m long. Cut: the tunnel with a round vault right through, two square light shafts through the upper side at z = -1.35 and 1.35, block joints. Each shaft has a little raised housing. Wedge stones round both mouths. Ends flat: set copies 6 m apart along z and the tunnel runs on.",
        is_="tunnel", aka=["vaulted tunnel", "passage", "vomitorium", "cryptoporticus", "barrel vault"], layers=[("Travertine", [body, front])], setting=("town", "arena"))


# ---------------------------------------------------------------- 10 rostral column
def ram(y, r):
    """Ship's ram and prow ornament sticking out towards +x from a shaft of radius r."""
    c = PATINA; x = r
    return grp("ram", [spl("hull", [(x-.1, y, 0, .2), (x+.3, y-.03, 0, .16), (x+.6, y-.05, 0, .1)], c, blend=.03), box("keel", [x+.34, y-.14, 0], [.75, .09, .1], c, round=.3),
                       box("blade_top", [x+.72, y+.05, 0], [.36, .055, .09], c, round=.3), box("blade_mid", [x+.78, y-.05, 0], [.42, .06, .11], c, round=.3), box("blade_low", [x+.74, y-.15, 0], [.38, .055, .09], c, round=.3),
                       spl("curl", [(x+.15, y+.1, 0, .06), (x+.42, y+.24, 0, .05), (x+.45, y+.45, 0, .04), (x+.32, y+.48, 0, .03), (x+.3, y+.39, 0, .028)], c),
                       cyl("collar", [x+.03, y, 0], .24, .1, c, axis="x"), ball("eye", [x+.3, y+.03, .14], [.09, .09, .06], PATINA_D), ball("eye2", [x+.3, y+.03, -.14], [.09, .09, .06], PATINA_D)])
@design("monuments/column_rostral")
def _():
    c = MARBLE; r = .42; yp = 1.85; hs = 6.0; yc = yp+hs
    ped = [course("Pedestal", .78, .78, [("f", .24, .26), ("f", .18, .14), ("o", .1, .12, .02), ("f", 1.05, 0), ("o", .1, .0, .1), ("f", .18, .14)], c),
           grp("panels", [box("panel", [0, 1.04, .80], [1.0, .72, .08], deep(c), mode="sub")], repeat=rad(4, 0))]
    ped = grp("Plinth", ped)
    base = attic_base("base", r, c, a=.62, at=[0, yp, 0])
    sh = shaft("shaft", hs-.4, r, r*.82, c, at=[0, yp+.38, 0])
    cap = grp("capital", [doric_capital("cap", r*.82, c, h=.55, a=.62, eggs=16, at=[0, yc-.02, 0])])
    topb = grp("Top", [course("die", .36, .36, [("f", .1, .08), ("f", .28, 0), ("f", .1, .09)], c, at=[0, yc+.52, 0])])
    yt = yc+1.0
    rams = [grp(f"level{i}", [ram(y, r*(1-.035*i)-.02)], rotate=[0, 90*(i % 2)*.25, 0], mirror="x") for i, y in enumerate((3.6, 5.1, 6.6))]
    wing = [spl("wing_arm", [(.1, yt+.62, 0, .09), (.38, yt+.92, -.02, .07), (.6, yt+1.3, -.04, .035)], BRONZE, mirror="x")]
    wing += [spl(f"feather{i}", [(.14+.1*i, yt+.66+.09*i, -.02, .055), (.34+.11*i, yt+.55+.17*i, -.05, .05), (.45+.13*i, yt+.42+.24*i, -.06, .016)], BRONZE, mirror="x") for i in range(4)]
    eagle = [ball("globe", [0, yt+.16, 0], .34, BRONZE), spl("body", [(0, yt+.4, -.06, .08), (0, yt+.56, 0, .17), (0, yt+.78, .08, .13)], BRONZE, blend=.04), spl("neck", [(0, yt+.75, .08, .1), (0, yt+.95, .13, .065)], BRONZE, blend=.03),
             ball("head", [0, yt+.99, .15], [.13, .13, .18], BRONZE, blend=.02), spl("beak", [(0, yt+.99, .22, .04), (0, yt+.97, .29, .022), (0, yt+.92, .30, .012)], BRONZE),
             spl("tail", [(0, yt+.48, -.08, .09), (0, yt+.3, -.24, .07), (0, yt+.2, -.3, .03)], BRONZE), spl("legs", [(.08, yt+.5, .02, .055), (.1, yt+.31, .06, .035)], BRONZE, mirror="x"), *wing]
    return dict(about="Mass: a moulded marble pedestal, an attic base, a plain tapering column of 6 m, a Doric capital and a die. Three pairs of bronze ship's rams with three blades and a curled stern ornament stick out to both sides. A bronze eagle with raised wings stands on a globe on top. Mirror in x.",
        is_="column", aka=["rostral column", "columna rostrata", "victory column", "naval monument", "monument"], layers=[("Marble", [ped, base, sh, cap, topb]), ("Bronze", [*rams, *eagle])], mats={"Bronze": {"material": "bronze", "condition": ["tarnished"]}}, depicts="eagle")


# ---------------------------------------------------------------- 11 warehouse
@design("buildings/warehouse")
def _():
    c = BRICK; X, Z, H = 4.7, 2.7, 5.6; t = .45; ax = (-2.95, 0, 2.95); rise = 1.45; nwin = 9
    body = grp("Walls", [B("block", -X, X, 0, H, -Z, Z, c), joints("joints", 2*X-.04, H-.4, .4, .22, .6, Z, c, .014, .016), side_joints("ends", 2*Z-.04, H-.4, .4, .22, .6, X, c, .014, .016),
                         B("hollow", -X+t, X-t, .15, H+1, -Z+t, Z-t, c, mode="sub"), B("floor2_gap", -X+t, X-t, H-.3, H+1, -Z+t, Z-t, c, mode="sub"),
                         grp("loading", [arched("door", .9, .15, 1.75, 1.4, c, at=[0, 0, Z])], repeat=lin(3, sx=2.95), mode="sub"),
                         box("small", [0, 4.55, 0], [.34, .6, 2*Z+1], c, mode="sub", repeat=lin(nwin, sx=.96)), grp("heads", [cyl("head", [0, 4.85, 0], .17, 2*Z+1, c, axis="z")], mode="sub", repeat=lin(nwin, sx=.96)),
                         grp("mid", [arched("w", .28, 2.95, 3.45, 2*Z+1, c)], repeat=lin(3, sx=2.95), mode="sub"),
                         box("side_small", [0, 4.6, 0], [2*X+1, .7, .34], c, mode="sub", repeat=lin(1, 1, 4, 0, 0, 1.1)),
                         gable("gable_l", -X, -X+t, Z, H, rise, c), gable("gable_r", X-t, X, Z, H, rise, c)])
    g = [body["children"].pop() for _ in range(2)]
    pil = grp("Pilasters", [box("pil", [0, H/2, Z], [.34, H, .2], c, repeat=lin(4, sx=2.95)), box("pil_back", [0, H/2, -Z], [.34, H, .2], c, repeat=lin(4, sx=2.95))])
    arches = grp("Arches", [grp("row", [arch("arch", .9, 1.2, .14, BRICK_L, [0, 1.75, Z+.0], stones=11, key=0, out=.03)], repeat=lin(3, sx=2.95))])
    st = [course("plinth", X, Z, [("f", .3, .14), ("o", .07, .13, .05)], TRAV), grp("plinth_cut", [arched("door", .9, .1, 1.75, 1.6, TRAV, at=[0, 0, Z])], repeat=lin(3, sx=2.95), mode="sub")]
    stone = [grp("Plinth", st), *[course(f"string{i}", X, Z, [("f", .07, .1), ("f", .08, .15)], TRAV, at=[0, y, 0]) for i, y in enumerate((2.6, 4.02))], course("eave", X, Z, [("f", .08, .1), ("o", .08, .1, .22)], TRAV, at=[0, H-.12, 0]),
             box("sills", [0, 4.2, 0], [.46, .09, 2*Z+.3], TRAV, repeat=lin(nwin, sx=.96)), B("floor", -X+.2, X-.2, 0, .15, -Z+.2, Z+.1, TRAV)]
    stone[2]["children"].append(B("in", -X+.1, X-.1, 0, 9, -Z+.1, Z-.1, TRAV, mode="sub")); stone[1]["children"].append(B("in", -X+.1, X-.1, 0, 9, -Z+.1, Z-.1, TRAV, mode="sub")); stone[3]["children"].append(B("in", -X+.1, X-.1, 0, 9, -Z+.1, Z-.1, TRAV, mode="sub"))
    D = Z+.35; roof = slopes("Roof", 2*X+.5, D, rise*D/Z+.02, H+rise-rise*D/Z+.03, 0, TERRA, TERRA_L, pitch=.52, row=.62)
    return dict(about="Mass: a brick hall 9.4 x 5.4 m, walls .45, hollow, with a gabled tiled roof. Cut: three arched loading doors, three middle windows, a row of small arched windows high up, brick joints. Pilasters between the bays, travertine plinth, string courses, sills and eave. The inside is empty. No doors in the arches.",
        is_="warehouse", aka=["horreum", "granary", "storehouse", "depot", "market warehouse"], layers=[("Brick", [body, *g, pil, arches]), ("Travertine", stone), ("Terracotta", [roof])], setting=("town", "harbour"))


# ---------------------------------------------------------------- 12 wall with shell niche
@design("walls/wall_niche")
def _():
    c = TRAV; X, T, H = 1.5, .25, 3.0; R = .68; y0, sp = .36, 1.95; zn = T+.04
    wall = grp("Wall", [B("wall", -X, X, 0, H, -T, T, c), box("beds", [0, 1.5, 0], [2*X+.2, .01, 2*T+.06], dark(c), mode="seam", blend=.012, repeat=lin(1, 3, 1, 0, .75, 0)),
                        box("heads", [1.2, 1.12, 0], [.01, .75, 2*T+.06], dark(c), mode="seam", blend=.012, mirror="x"), box("heads2", [.99, 2.62, 0], [.01, .75, 2*T+.06], dark(c), mode="seam", blend=.012, mirror="x"),
                        grp("niche", [cyl("low", [0, (y0+sp)/2, T+.22], R, sp-y0, c), ball("head", [0, sp, T+.22], 2*R, c)], mode="sub")])
    def on(th, ph, q):
        t, f = math.radians(th), math.radians(ph); rr = R-.012
        return (rr*math.sin(f)*math.cos(t), sp+rr*math.sin(f)*math.sin(t), T+.22-rr*math.cos(f), q)
    shell = grp("Shell", [spl(f"rib{i}", [on(th, 3, .02), on(th, 28, .032), on(th, 50, .048), on(th, 68, .062)], c) for i, th in enumerate(range(10, 171, 20))])
    hinge = grp("Hinge", [ball("boss", [0, sp+.02, T+.22-R+.05], [.26, .18, .16], c)])
    frame = grp("Frame", [grp("pilaster", [B("shaft", R+.02, R+.22, .36, sp-.16, T-.05, T+.07, c), B("sunk", R+.07, R+.17, .5, sp-.3, T+.04, T+.2, deep(c), mode="sub"), B("base", R-.01, R+.25, .2, .36, T-.05, T+.11, c, round=.05),
                                            B("neck", R+.0, R+.24, sp-.16, sp-.1, T-.05, T+.09, c), B("cap", R-.02, R+.26, sp-.1, sp+.04, T-.05, T+.12, c, round=.05)], mirror="x"),
                          arch("Arch", R, R+.24, .12, c, [0, sp, T-.0], stones=1 if False else 13, key=0, out=.03),
                          B("sill", -R-.3, R+.3, .2, .36, T-.02, T+.14, c, round=.05), B("plinth", -X, X, 0, .2, -T-.04, T+.04, c)])
    return dict(about="Mass: a travertine wall 3 x 3 x .5 m. Cut: a half round niche .7 deep-set with a quarter sphere head, block joints. In the head a fluted shell of eleven ribs from a boss at the springing. Pilasters with bases and capitals, a moulded arch, a sill. Ends flat and square with wall sockets; plinth runs through.",
        is_="wall", aka=["niche wall", "shell niche", "statue niche", "wall with niche", "alcove wall"], layers=[("Travertine", [wall, shell, hinge, frame])], sockets=ends(X))


# ---------------------------------------------------------------- 13 seating wedge
@design("amphitheatre/seating_wedge")
def _():
    c = TRAV; A = 15.0; Ri = 8.0; d = .7; h = .42; n = 6; Rw = Ri+n*d; Ro = Rw+1.4; zc = (Ro+Ri*math.cos(math.radians(A)))/2
    top = n*h
    kids = [cyl("bank", [0, top/2, 0], Rw+.02, top, c), cyl("back", [0, (top+1.3)/2, 0], Ro, top+1.3, c)]
    kids += [cyl(f"row{i}", [0, h*i+(top+1)/2, 0], Ri+d*i, top+1, c, mode="sub") for i in range(1, n)]
    kids[0] = cyl("bank", [0, top/2, 0], Ro, top, c); kids[1] = grp("parapet", [cyl("o", [0, top+.55, 0], Ro, 1.1, c), cyl("i", [0, top+.55, 0], Ro-.5, 2, c, mode="sub"), cyl("cap", [0, top+1.12, 0], Ro+.0, .14, c)])
    kids[1]["children"] = [cyl("o", [0, top+.55, 0], Ro, 1.1, c), cyl("cap", [0, top+1.14, 0], Ro, .14, c), cyl("i", [0, top+.6, 0], Ro-.5, 3, c, mode="sub")]
    kids[2:2] = [cyl("row0", [0, top/2+.02, 0], Ri, top+1, c, mode="sub")]
    lips = [grp(f"lip{i}", [cyl("o", [0, h*(i+1)-.04, 0], Ri+d*i+.02, .09, c), cyl("i", [0, h*(i+1), 0], Ri+d*i-.06, .3, c, mode="sub")]) for i in range(n)]
    lips = [grp(f"lip{i}", [cyl("o", [0, h*(i+1)-.045, 0], Ri+d*i+.09, .09, c), cyl("i", [0, h*(i+1)-.045, 0], Ri+d*i-.001, .3, c, mode="sub")]) for i in range(n)]
    stair = [grp(f"notch{i}", [cyl("o", [0, h*i+h/2+1.0, 0], Ri+d*i+d*.5, 2.0, c), cyl("i", [0, h*i+h/2+1.0, 0], Ri+d*i-.12, 3, c, mode="sub"), B("strip", -.55, .55, 0, 9, -Ro-1, 0, c, mode="intersect")], mode="sub") for i in range(n)]
    wj = grp("block_joints", [grp(f"j{i}", [box("cut", [0, h*i+h/2, -(Ri+d*i+d/2)], [.02, h+.02, d+.1], dark(c))], rotate=[0, A*(-.6+.4*(i % 2)), 0], mirror="x") for i in range(n)]
                             +[grp(f"k{i}", [box("cut", [0, h*i+h/2, -(Ri+d*i+d/2)], [.02, h+.02, d+.1], dark(c))], rotate=[0, A*(-.28-.3*(i % 2)), 0], mirror="x") for i in range(n)], mode="sub")
    back = grp("back_joints", [cyl("bed", [0, top+.55, 0], Ro+.1, .015, dark(c)), box("head", [0, top+.55, -Ro+.25], [.015, 1.1, .8], dark(c), repeat=None)] if False else [cyl("bed", [0, top+.52, 0], Ro+.1, .015, dark(c)), grp("heads", [box("head", [0, top+.5, -Ro+.25], [.02, 1.1, .7], dark(c))], rotate=[0, 6, 0], mirror="x"), box("head0", [0, top+.5, -Ro+.25], [.02, 1.1, .7], dark(c))], mode="seam", blend=.016)
    side = lambda i, sg: grp(f"edge{i}", [box("half", [sg*10, 5, 0], [20, 12, 40], c)], rotate=[0, -sg*A, 0], mode="sub")
    whole = grp("Ring", [*kids, *lips, *stair, wj, back, side(0, 1), side(1, -1), B("front", -5, 5, -.1, 9, -Ro-.3, 0, c, mode="intersect")], at=[0, 0, zc])
    hx = Ro*math.sin(math.radians(A))+.05; hz = (Ro-Ri*math.cos(math.radians(A)))/2+.05
    whole = bound("Wedge", [whole], hx, 0, top+1.25, -hz, hz, c)
    return dict(about="A thirty degree wedge of an amphitheatre's seating, its centre of curve in front. Mass: a ring segment. Cut: six curved seating rows with a lip on each, a stair in the middle with two steps to a row, block joints. Behind the rows a walkway with a parapet wall. Both sides are cut on radii: turn copies 30 degrees about the point x = 0, z = %.2f and twelve make a ring." % zc,
        is_="seating", aka=["amphitheatre seats", "cavea", "theatre seating", "stone seats", "arena seating"], layers=[("Travertine", [whole])], setting=("arena", "theatre"))


# ---------------------------------------------------------------- coffers
def coffers(R, rings, c, name="coffers", out=False, front=0):
    """Sunk square coffers on a sphere of radius R round the origin, one group per ring (elevation, count, depth)."""
    g = []
    for i, (e, n, d) in enumerate(rings):
        w = 2*math.pi*R*math.cos(math.radians(e))/n*.70; s = -1 if out else 1
        g.append(grp(f"ring{i}", [grp("turn", [box("step1", [0, 0, -R+s*front/2], [w, w, d+front], c), box("step2", [0, 0, -R-s*d*.45], [w*.66, w*.66, d*.9], deep(c))], rotate=[e, 0, 0])], repeat=rad(n, 0)))
    return grp(name, g, mode="sub")


# ---------------------------------------------------------------- 14 apse
@design("temple/basilica_apse")
def _():
    c = BRICK; R = 2.3; T = .5; Ro = R+T; sp = 3.9; fl = .36
    half = lambda nm, col_, y0, y1: B(nm, -4, 4, y0, y1, -4, 0, col_, mode="intersect")
    outer = grp("Shell", [cyl("drum", [0, sp/2, 0], Ro, sp, c), ball("dome", [0, sp, 0], 2*Ro, c),
                          cyl("beds", [0, 2.0, 0], Ro+.2, .014, dark(c), mode="seam", blend=.016, repeat=lin(1, 11, 1, 0, .34, 0)), box("heads", [0, sp/2, 0], [.014, sp, 2*Ro+.4], dark(c), mode="seam", blend=.014, repeat=rad(18, 0)),
                          grp("string", [cyl("band", [0, sp, 0], Ro+.12, .2, c)]),
                          cyl("room", [0, sp/2+fl/2, 0], R, sp-fl+.02, c, mode="sub"), ball("void", [0, sp, 0], 2*R+.46, c, mode="sub"), half("half", c, -.1, 9),
                          B("front_clean", -R, R, fl, sp, -.2, 1, c, mode="sub")])
    inner = grp("Lining", [cyl("o", [0, sp+(R-.0)/2+.1, 0], 0.01, .01, TRAV)]) if False else None
    dome = grp("Coffer_shell", [ball("o", [0, sp, 0], 2*R+.5, TRAV), ball("i", [0, sp, 0], 2*R-.16, TRAV, mode="sub"), half("half", TRAV, sp, 9), coffers(R-.08, ((13, 18, .15), (33, 18, .14), (52, 14, .13), (69, 9, .12)), TRAV, front=.16) | {"at": [0, sp, 0]}])
    wain = grp("Wainscot", [cyl("o", [0, (fl+sp)/2, 0], R+.02, sp-fl, TRAV_L), cyl("i", [0, (fl+sp)/2, 0], R-.06, sp+1, TRAV_L, mode="sub"), half("half", TRAV_L, fl, sp),
                            box("panels", [0, (fl+sp)/2, 0], [.014, sp, 2*R+.4], TRAV_D, mode="seam", blend=.012, repeat=rad(18, 0)), cyl("rows", [0, 2.3, 0], R+.1, .014, TRAV_D, mode="seam", blend=.012, repeat=lin(1, 3, 1, 0, .8, 0))])
    trim = grp("Cornices", [grp("springing", [cyl("o", [0, sp, 0], R+.04, .22, MARBLE), cyl("i", [0, sp, 0], R-.2, 1, MARBLE, mode="sub"), half("half", MARBLE, sp-.3, sp+.3)]),
                            grp("dado", [cyl("o", [0, fl+.55, 0], R, 1.1, MARBLE), cyl("i", [0, fl+.55, 0], R-.14, 2, MARBLE, mode="sub"), half("half", MARBLE, 0, 3)]),
                            arch("front_arch", R-.14, Ro+.08, .34, MARBLE, [0, sp, -.12], stones=21, key=1.1, out=.04),
                            grp("antae", [B("shaft", R-.1, Ro+.06, fl, sp-.1, -.3, .08, MARBLE), B("sunk", R+.06, Ro-.1, fl+.5, sp-.5, .03, .3, deep(MARBLE), mode="sub"), B("base", R-.18, Ro+.12, fl, fl+.3, -.34, .13, MARBLE), B("cap", R-.2, Ro+.14, sp-.2, sp+.12, -.34, .15, MARBLE)], mirror="x")])
    floor = grp("Floor", [cyl("disc", [0, fl/2, 0], Ro+.1, fl, MARBLE_L), half("half", MARBLE_L, 0, fl), B("apron", -Ro-.14, Ro+.14, 0, fl, -.05, .5, MARBLE_L), B("step", -R+.2, R-.2, 0, fl/2, .4, .85, MARBLE_L),
                          box("tiles", [0, fl, -1], [.012, .06, 4], MARBLE_D, mode="seam", blend=.012, repeat=lin(9, sx=.6)), box("tiles2", [0, fl, -1], [6, .06, .012], MARBLE_D, mode="seam", blend=.012, repeat=lin(1, 1, 6, 0, 0, .6))])
    return dict(about="Mass: a brick half drum 5.6 m across under a half dome, open to the front. Cut: the room, four rows of stepped coffers in the dome, brick joints outside. Stone panelling inside, a marble dado and springing cornice, a marble arch of wedge stones on two pilasters, a marble floor with a step in front.",
        is_="apse", aka=["niche", "half dome", "tribune", "basilica apse", "conch"], layers=[("Brick", [outer]), ("Travertine", [dome, wain]), ("Marble", [trim, floor])], setting=("temple",))


# ---------------------------------------------------------------- 15 coffered dome
@design("arches/dome_oculus")
def _():
    c = "#cdc4ae"; R = 4.6; Ri = 4.1; o = .95
    rings = ((15, 26, .34), (30, 26, .3), (45, 22, .26), (59, 18, .22))
    shell = grp("Shell", [ball("outer", [0, 0, 0], 2*R, c), ball("inner", [0, 0, 0], 2*Ri, c, mode="sub"), B("half", -6, 6, 0, 6, -6, 6, c, mode="intersect"),
                          coffers(R, tuple((e, n, d*.45) for e, n, d in rings), c, "coffers_out", out=True), coffers(Ri, tuple((e, n, d*.45) for e, n, d in rings), c, "coffers_in"),
                          cyl("oculus", [0, R, 0], o, 2.5, c, mode="sub")])
    foot = grp("Steps", [grp(f"step{i}", [cyl("o", [0, .14+.28*i, 0], R+.55-.22*i, .28, c), cyl("i", [0, .14+.28*i, 0], Ri, 1, c, mode="sub")]) for i in range(3)])
    ym = math.sqrt(R*R-o*o)
    rim = grp("Oculus_rim", [{"name": "ring", "preset": "torus", "at": [0, ym-.02, 0], "major": o+.1, "minor": .15, "color": BRONZE}, grp("collar", [cyl("o", [0, ym-.25, 0], o+.07, .4, BRONZE), cyl("i", [0, ym-.25, 0], o-.07, 1, BRONZE, mode="sub")])])
    return dict(about="Mass: a half sphere shell, 9.2 m across and .5 thick, hollow below. Cut: four rows of stepped coffers outside and inside, the round oculus at the crown. Three stepped rings round the foot; a bronze ring lines the oculus. Set it on a drum.",
        is_="dome", aka=["coffered dome", "pantheon dome", "cupola", "oculus dome", "rotunda roof"], layers=[("Concrete", [shell, foot]), ("Bronze", [rim])], mount="surface", setting=("temple", "bath"))


# ---------------------------------------------------------------- 16 basilica
def leaf1(n, x0, x1, y0, h, z):
    w = x1-x0; cx = (x0+x1)/2
    return [B("boards", x0, x1, y0, y0+h, z-.05, z+.03, WOOD), box("panels", [cx, y0+h/2, z+.03], [w*.62, h*.2, .05], WOOD_D, mode="sub", repeat=lin(1, 3, 1, 0, h*.3, 0))]
@design("buildings/basilica")
def _():
    c = BRICK; nx, ax = 2.4, 4.9; z0, z1 = -5.6, 5.6; hn, ha = 7.4, 4.3; rn, ra = 1.5, 1.35; t = .4
    zm = 0; D = z1-z0
    nave = grp("Nave", [B("block", -nx, nx, 0, hn, z0, z1, c), gable_z("front", nx, z1-t, z1, hn, rn, c), gable_z("back", nx, z0, z0+t, hn, rn, c),
                        joints("joints", 2*nx-.04, hn-.4, .4, .23, .6, D/2, c, .012, .014),
                        B("hollow", -nx+t, nx-t, .2, hn+.5, z0+t, z1-t, c, mode="sub"),
                        box("clere", [0, 6.25, 0], [2*nx+1, .8, .5], c, mode="sub", repeat=lin(1, 1, 7, 0, 0, 1.45)), grp("clere_heads", [cyl("head", [0, 6.65, 0], .25, 2*nx+1, c, axis="x")], mode="sub", repeat=lin(1, 1, 7, 0, 0, 1.45)),
                        grp("trio", [arched("w", .27, 5.6, 6.45, 1.4, c, at=[0, 0, z1])], repeat=lin(3, sx=.85), mode="sub"),
                        arched("door", .8, .2, 2.5, 1.4, c, at=[0, 0, z1])])
    nave["children"][3]["at"] = [0, 0, 0]
    aisles = grp("Aisles", [B("block", nx-.05, ax, 0, ha, z0, z1, c), gable_x(nx, ax, ha-.02, ha+ra, z1-t, z1, c), gable_x(nx, ax, ha-.02, ha+ra, z0, z0+t, c),
                            joints("joints", 2*ax-.04, ha-.4, .4, .23, .6, D/2, c, .012, .014),
                            B("hollow", nx, ax-t, .2, ha+.3, z0+t, z1-t, c, mode="sub"),
                            box("win", [ax, 2.45, 0], [1.2, 1.2, .6], c, mode="sub", repeat=lin(1, 1, 6, 0, 0, 1.75)), grp("heads", [cyl("head", [ax, 3.05, 0], .3, 1.2, c, axis="x")], mode="sub", repeat=lin(1, 1, 6, 0, 0, 1.75)),
                            B("door", 3.15, 4.15, .2, 2.3, z1-1, z1+1, c, mode="sub"), cyl("oculus", [3.65, 3.75, z1], .32, 1.4, c, axis="z", mode="sub")], mirror="x")
    pil = lambda x, y0, y1: grp(f"pil{x}{y0}", [B("shaft", x-.17, x+.17, y0, y1, z1-.05, z1+.13, MARBLE), B("base", x-.23, x+.23, y0, y0+.24, z1-.05, z1+.19, MARBLE), B("cap", x-.24, x+.24, y1-.24, y1, z1-.05, z1+.2, MARBLE)])
    trim = grp("Front_trim", [grp("pils", [pil(1.2, .4, 3.7), pil(2.2, .4, 3.7), pil(2.75, .4, 3.7), pil(4.65, .4, 3.7)], mirror="x"), grp("upper", [pil(1.45, 4.3, 7.0), pil(2.2, 4.3, 7.0)], mirror="x"),
                              B("band", -ax-.14, ax+.14, 3.7, 3.95, z1-.1, z1+.24, MARBLE), B("band2", -ax-.18, ax+.18, 3.95, 4.05, z1-.1, z1+.3, MARBLE), B("band3", -nx-.14, nx+.14, 7.0, 7.2, z1-.1, z1+.24, MARBLE),
                              arch("door_arch", .8, 1.08, .2, MARBLE, [0, 2.5, z1-.01], stones=11, out=.04), B("jamb_l", -1.02, -.8, .2, 2.5, z1-.1, z1+.11, MARBLE), B("jamb_r", .8, 1.02, .2, 2.5, z1-.1, z1+.11, MARBLE),
                              grp("side_doors", [B("o", 3.0, 4.3, .2, 2.5, z1-.1, z1+.11, MARBLE), B("i", 3.15, 4.15, .1, 2.3, z1-1, z1+1, MARBLE, mode="sub"), pediment(3.65, 2.5, .8, .42, z1)], mirror="x"),
                              grp("trio_frames", [arch("a", .27, .4, .1, MARBLE, [0, 6.45, z1], stones=7, key=0, out=.03), B("sill", -.4, .4, 5.48, 5.6, z1-.05, z1+.13, MARBLE)], repeat=lin(3, sx=.85)),
                              grp("oculus_rims", [{"name": "ring", "preset": "torus", "at": [3.65, 3.75, z1+.02], "major": .38, "minor": .08, "axis": "z", "color": MARBLE}], mirror="x"),
                              grp("pediment", [pediment(0, 7.2, nx+.2, rn+.12, z1)])])
    base = grp("Plinth", [B("sides", -ax-.14, ax+.14, 0, .4, z0-.14, z1+.14, TRAV), B("in", -ax+.2, ax-.2, .2, 1, z0+.2, z1-.2, TRAV, mode="sub"), B("d", -.8, .8, .2, 1, z1-1, z1+1, TRAV, mode="sub"), grp("sd", [B("d", 3.15, 4.15, .2, 1, z1-1, z1+1, TRAV)], mirror="x", mode="sub"), B("steps", -ax-.1, ax+.1, 0, .2, z1, z1+.55, TRAV)])
    k = (nx+.35)/nx
    roof_n = grp("Nave_roof", [grp("turn", [tile_roof("tiles", D+.4, nx+.35, rn*k, pitch=.56, row=.66, t=.06, antefix=False)], rotate=[0, 90, 0])], at=[0, hn+rn-rn*k+.05, 0], mirror="x")
    ridge = grp("Ridge", [ridge_tiles("ridge", D+.4, .14, pitch=.56)], at=[0, hn+rn+.1, 0], rotate=[0, 90, 0])
    w = ax-nx; roof_a = grp("Aisle_roofs", [grp("turn", [tile_roof("tiles", D+.4, w+.35, ra*(w+.35)/w, pitch=.56, row=.66, t=.06, antefix=False)], rotate=[0, 90, 0])], at=[nx, ha-ra*.35/w+.04, 0], mirror="x")
    ls, ms, ps = doorpair(.8, 2.3, .2, z1-.2)
    for nm, x0_, x1_, px in (("Wood_west", -4.15, -3.15, -4.15), ("Wood_east", 3.15, 4.15, 4.15)):
        ls.append(L(nm, leaf1(nm, x0_, x1_, .2, 2.1, z1-.2), .7)); ms[nm] = "oak"; ps["door_"+nm[5:]] = {"layers": [nm], "joint": "hinge", "pivot": [px, .2, z1-.2], "axis": [0, 1, 0]}
    return dict(about="Mass: a high brick nave with a gable roof between two lower aisles with lean-to roofs, all hollow. Cut: clerestory windows, three windows and a great arched door in the front, aisle windows, two side doors with round windows above, brick joints. Marble pilasters in two orders, bands, door and window frames, pediments. Tiled roofs. Mirror in x. All four door leaves are parts.",
        is_="basilica", aka=["church hall", "law court", "great hall", "roman basilica", "temple hall"], layers=[("Brick", [nave, aisles]), ("Marble", [trim]), ("Travertine", [base]), ("Terracotta", [roof_n, ridge, roof_a]), *ls], mats=ms, parts=ps, setting=("town", "temple"))
def gable_z(n, hx, z0, z1, y, rise, c):
    """Gable wall across x (facing z), foot 2 hx wide at y."""
    a = math.degrees(math.atan2(rise, hx)); l = math.hypot(rise, hx)
    return grp(n, [B("mass", -hx, hx, y, y+rise, z0, z1, c), grp("cut", [box("half", [0, 3, 0], [3*l, 6, z1-z0+1], c)], at=[hx/2, y+rise/2, (z0+z1)/2], rotate=[0, 0, -a], mode="sub", mirror="x")])
def pediment(x, y, hw, rise, z):
    a = math.degrees(math.atan2(rise, hw)); l = math.hypot(rise, hw)
    return grp("ped", [grp("field", [gable_z("g", hw, -.08, .08, 0, rise, MARBLE)]), grp("rake", [box("bar", [0, 0, 0], [l+.06, .11, .3], MARBLE, round=.1)], at=[hw/2, rise/2+.03, .05], rotate=[0, 0, -a], mirror="x"), B("base", -hw-.08, hw+.08, -.05, .07, -.12, .22, MARBLE)], at=[x, y, z+.02])


# ---------------------------------------------------------------- 17 exedra
@design("temple/exedra_wall")
def _():
    c = TRAV; R = 3.0; Ro = 3.55; H = 3.9; fl = .3
    half = lambda nm, col_, y0, y1, z1=0: B(nm, -5, 5, y0, y1, -5, z1, col_, mode="intersect")
    def ring_(n, ro, ri, y0, y1, col_, z1=0, **k): return grp(n, [cyl("o", [0, (y0+y1)/2, 0], ro, y1-y0, col_, **k), cyl("i", [0, (y0+y1)/2, 0], ri, y1-y0+1, col_, mode="sub"), half("half", col_, y0, y1, z1)])
    niche = lambda a: grp(f"niche{a}", [B("low", -.4, .4, 1.15, 2.45, -R-.34, -R+.6, c), cyl("head", [0, 2.45, -R+.13], .4, .94, c, axis="z")], rotate=[0, a, 0], mode="sub")
    wall = ring_("Wall", Ro, R, 0, H, c)
    wall["children"] += [box("heads", [0, H/2, 0], [.014, H, 2*Ro+.4], dark(c), mode="seam", blend=.014, repeat=rad(24, 0)), cyl("beds", [0, 1.95, 0], Ro+.2, .014, dark(c), mode="seam", blend=.016, repeat=lin(1, 5, 1, 0, .62, 0)),
                         *[niche(a) for a in (-60, -30, 0, 30, 60)]]
    frames = grp("Niche_frames", [grp(f"f{a}", [arch("arch", .4, .54, .14, MARBLE, [0, 2.45, -R+.02], stones=7, key=0, out=.02), B("sill", -.56, .56, 1.03, 1.15, -R-.05, -R+.16, MARBLE)], rotate=[0, a, 0]) for a in (-60, -30, 0, 30, 60)])
    one = lambda a: grp(f"col{a}", [col("column", 2.85, .16, MARBLE, at=[0, fl+.2, -R+.27]), B("pedestal", -.25, .25, fl, fl+.2, -R+.0, -R+.52, MARBLE)], rotate=[0, a, 0])
    cols = grp("Columns", [one(a) for a in (-75, -45, -15, 15, 45, 75)])
    top = grp("Entablature", [ring_("architrave", R+.5, R-.02, fl+3.05, fl+3.3, MARBLE), ring_("frieze", R+.45, R+.03, fl+3.3, fl+3.5, MARBLE), ring_("cornice", Ro+.14, R-.18, fl+3.5, H+.0, MARBLE), ring_("cap", Ro+.2, R-.24, H, H+.12, MARBLE),
                              box("dentils", [0, fl+3.45, 0], [.11, .1, .16], MARBLE, repeat=rad(72, R+.0))])
    top["children"][-1] = grp("dentil_row", [top["children"][-1], half("half", MARBLE, 3, 5)])
    ante = grp("Ends", [B("anta", R-.06, Ro+.06, fl, H-.4, -.1, .24, MARBLE), B("sunk", R+.1, Ro-.1, fl+.5, H-.9, .2, .4, deep(MARBLE), mode="sub"), B("base", R-.14, Ro+.14, fl, fl+.28, -.15, .3, MARBLE), B("cap", R-.14, Ro+.14, H-.55, H-.38, -.15, .3, MARBLE), B("block", R-.2, Ro+.14, H-.4, H+.12, -.1, .26, MARBLE)], mirror="x")
    floor = grp("Floor", [cyl("disc", [0, fl/2, 0], Ro+.2, fl, MARBLE_L), half("half", MARBLE_L, 0, fl), B("apron", -Ro-.2, Ro+.2, 0, fl, -.05, .4, MARBLE_L), B("step", -Ro+.3, Ro-.3, 0, fl/2, .3, .72, MARBLE_L),
                          cyl("ring1", [0, fl, -.9], 1.1, .08, MARBLE_D, mode="seam", blend=.022), cyl("ring2", [0, fl, -.9], .75, .08, MARBLE_D, mode="seam", blend=.022), box("spokes", [0, fl, -.9], [.016, .08, 2.2], MARBLE_D, mode="seam", blend=.016, repeat=rad(8, 0))])
    return dict(about="Mass: a half round wall 7.1 m across, open to the front. Cut: five round headed niches with marble frames and sills (empty, for statues), block joints. Six marble Corinthian columns on blocks between and beside them carry a ring entablature with dentils; pilasters close the two ends. Marble floor with an inlaid circle and a step.",
        is_="wall", aka=["exedra", "curved wall", "statue niches", "hemicycle", "apsidal colonnade"], layers=[("Travertine", [wall]), ("Marble", [frames, cols, top, ante, floor])], setting=("temple", "town"))


# ---------------------------------------------------------------- 18 corner insula
@design("buildings/insula")
def _():
    c, s = "#d9cbae", BRICK; X = 4.0; t = .4; st = (0, 3.3, 6.1, 8.8, 11.4); H = st[-1]
    xs = (-2.6, -.85, .9, 2.65)
    BAL = ((0, 1.775, st[2]), (90, -1.72, st[2]), (0, -1.725, st[3]), (90, 1.775, st[3]))
    def face(turn, fn): return grp(f"face{turn}", fn, rotate=[0, turn, 0])
    wins = lambda: [grp(f"row{i}", [B("w", -.36, .36, y+.85, y+1.95, X-1, X+1, c)], repeat=lin(4, sx=1.75)) for i, y in enumerate(st[1:4])]
    upper = grp("Upper", [B("block", -X, X, st[1], H, -X, X, c), B("hollow", -X+t, X-t, st[1]+.15, H+.5, -X+t, X-t, c, mode="sub"),
                          *[face(a, wins()) | {"mode": "sub"} for a in (0, 90, 180, 270)],
                          *[grp(f"bdoor{k}", [grp("d", [B("d", -.36, .36, y+.15, y+.9, X-.3, X+1, c)], at=[at, 0, 0], repeat=lin(2, sx=1.75))], rotate=[0, a, 0], mode="sub") for k, (a, at, y) in enumerate(BAL)]])
    shops = lambda: [grp("shop", [arched("s", .9, -.1, 1.7, 1.4, s, at=[0, 0, X])], repeat=lin(3, sx=2.6), mode="sub")]
    ground = grp("Ground", [B("block", -X-.05, X+.05, 0, st[1], -X-.05, X+.05, s), joints("joints", 2*X-.04, st[1]-.3, .3, .21, .55, X+.05, s, .012, .014), side_joints("ends", 2*X-.04, st[1]-.3, .3, .21, .55, X+.05, s, .012, .014),
                            B("hollow", -X+t, X-t, .15, st[1]+.5, -X+t, X-t, s, mode="sub"),
                            face(0, shops()) | {"mode": "sub"}, face(90, shops()) | {"mode": "sub"}])
    arches = grp("Shop_arches", [grp(f"a{a}", [grp("row", [arch("arch", .9, 1.14, .14, BRICK_L, [0, 1.7, X+.03], stones=11, key=0, out=.02)], repeat=lin(3, sx=2.6))], rotate=[0, a, 0]) for a in (0, 90)])
    stone = grp("Stone", [*[grp(f"band{i}", [B("o", -X-d, X+d, y-.08, y+h, -X-d, X+d, TRAV), B("i", -X+.15, X-.15, y-1, y+1, -X+.15, X-.15, TRAV, mode="sub")]) for i, (y, d, h) in enumerate(((st[1], .18, .14), (st[2], .08, .08), (st[3], .08, .08), (H, .24, .14)))],
                          grp("plinth", [B("o", -X-.14, X+.14, 0, .3, -X-.14, X+.14, TRAV), B("i", -X+.15, X-.15, -1, 1, -X+.15, X-.15, TRAV, mode="sub"), grp("doors0", [B("d", -.9, .9, 0, 1, X-1, X+1, TRAV)], repeat=lin(3, sx=2.6), mode="sub"),
                                        grp("doors90", [B("d", X-1, X+1, 0, 1, -.9, .9, TRAV)], repeat=lin(1, 1, 3, 0, 0, 2.6), mode="sub")]),
                          *[grp(f"sills{a}{i}", [grp("row", [B("sill", -.48, .48, y+.73, y+.85, X-.05, X+.13, TRAV), B("lintel", -.5, .5, y+1.95, y+2.1, X-.05, X+.09, TRAV)], repeat=lin(4, sx=1.75))], rotate=[0, a, 0]) for a in (0, 90) for i, y in enumerate(st[1:4])]])
    wood = []
    for a in (0, 90, 180, 270):
        wood.append(grp(f"frames{a}", [grp(f"row{i}", [grp("row", [B("jamb_l", -.36, -.3, y+.85, y+1.95, X-.25, X-.17, WOOD), B("jamb_r", .3, .36, y+.85, y+1.95, X-.25, X-.17, WOOD), B("mid", -.03, .03, y+.85, y+1.95, X-.25, X-.19, WOOD), B("head", -.36, .36, y+1.55, y+1.61, X-.25, X-.19, WOOD)], repeat=lin(4, sx=1.75))]) for i, y in enumerate(st[1:4])], rotate=[0, a, 0]))
    bals = []
    for k, (a, at, y) in enumerate(BAL):
        wood.append(grp(f"bleaf{k}", [grp("d", [B("leaf", -.35, .35, y+.15, y+1.55, X-.3, X-.26, WOOD_D)], at=[at, 0, 0], repeat=lin(2, sx=1.75))], rotate=[0, a, 0]))
        sl, rl = balcony(f"bal{k}", 1.3, y+.05, X, .6, at=at); bals.append((grp(f"slab{k}", [sl], rotate=[0, a, 0]), grp(f"rail{k}", [rl], rotate=[0, a, 0])))
    awn = lambda x, a: grp(f"awn{a}{x}", [grp("cloth", [box("sheet", [0, 0, 0], [2.0, .06, 1.0], AWNING), box("stripes", [0, 0, 0], [.14, .2, 1.1], "#e2d6b8", mode="seam", blend=.012, repeat=lin(5, sx=.4))], at=[x, 2.45, X+.5], rotate=[24, 0, 0]),
                                          box("valance", [x, 2.17, X+.95], [2.0, .2, .04], AWNING)], rotate=[0, a, 0])
    awnings = [awn(0, 0), awn(2.6, 90), awn(-2.6, 90)]
    roof = bound("Roof_clip", [hip_roof("Roof", X+.4, X+.4, 2.0, H+.12, TERRA, TERRA_L, pitch=.55)], X+.6, H, H+2.5, -X-.6, X+.6, TERRA)
    return dict(about="A corner block of flats. Mass: a brick ground floor and three plastered storeys over it, hollow, under a tiled hip roof. Cut: three arched shops on each of the two street fronts, rows of windows on all four sides. Travertine plinth, bands, sills and eave; oak window frames; four balconies with rails; striped awnings over three shops. Shops are empty.",
        is_="house", aka=["insula", "apartment house", "tenement", "corner building", "shop house"], layers=[("Brick", [ground, arches]), L("Plaster", [upper], .9), ("Travertine", [stone, *[b[0] for b in bals]]), ("Wood", [*wood, *[b[1] for b in bals]]), ("Cloth", awnings), ("Terracotta", [roof])], mats={"Plaster": "plaster"})


# ---------------------------------------------------------------- 19 market rotunda
@design("buildings/market_rotunda")
def _():
    c = MARBLE; ys = .6; Rc = 3.55; hc = 3.6; N = 14; ye = ys+hc
    steps = grp("Steps", [cyl(f"step{i}", [0, ys*(i+.5)/3, 0], 4.55-.3*i, ys/3+.002, c, round=.01) for i in range(3)]+[cyl("ring", [0, ys, 0], 3.0, .1, MARBLE_D, mode="seam", blend=.016), box("joints", [0, ys/2, 0], [.012, ys+.1, 1.6], MARBLE_D, mode="seam", blend=.012, repeat=rad(28, 3.85)), box("floor_rays", [0, ys, 0], [.012, .1, 6.0], MARBLE_D, mode="seam", blend=.012, repeat=rad(8, 0))])
    cols = spread("Columns", col("column", hc, .2, c), rad(N, Rc), at=[0, ys, 0])
    ent_ = grp("Entablature", [turned("mould", [("f", .2, Rc+.24), ("f", .05, Rc+.28), ("f", .18, Rc+.23), ("o", .08, Rc+.26, Rc+.44), ("f", .09, Rc+.5)], c, at=[0, ye, 0]), cyl("in", [0, ye+.3, 0], Rc-.24, 1.2, c, mode="sub"),
                               box("dentils", [0, ye+.45, 0], [.12, .09, .14], c, repeat=rad(80, Rc+.29))])
    yr = ye+.6; R2 = 2.0
    lower = cone("Lower_roof", Rc+.75, 2.05, yr, TERRA, TERRA_L, ribs=48, row=.3)
    lower["children"].append(cyl("drum_void", [0, 1.5, 0], R2-.1, 4, TERRA, mode="sub"))
    yd = yr+.75
    drum = grp("Drum", [cyl("wall", [0, yd+.55, 0], R2, 1.1, c), cyl("in", [0, yd+.55, 0], R2-.3, 1.4, c, mode="sub"), grp("win", [cyl("o", [0, yd+.68, R2], .22, 1.0, c, axis="z")], mode="sub", repeat=rad(10, 0)),
                        turned("cornice", [("f", .08, R2+.06), ("o", .07, R2+.06, R2+.18), ("f", .09, R2+.2)], c, at=[0, yd+1.0, 0]), cyl("top_void", [0, yd+1.0, 0], R2-.3, .8, c, mode="sub"),
                        grp("rims", [{"name": "ring", "preset": "torus", "at": [0, yd+.68, R2], "major": .25, "minor": .05, "axis": "z", "color": c}], repeat=rad(10, 0))])
    upper = cone("Upper_roof", R2+.45, 1.2, yd+1.22, TERRA, TERRA_L, ribs=30, row=.24)
    fin = grp("Finial", [cyl("neck", [0, 0, 0], .2, .3, c), ball("knob", [0, .25, 0], [.44, .3, .44], c), ball("bud", [0, .5, 0], [.2, .36, .2], c)], at=[0, yd+2.42, 0])
    mid = grp("Pedestal", [turned("foot", [("f", .18, .95), ("o", .1, .9, .7), ("f", .55, .62), ("o", .1, .62, .8), ("f", .14, .85)], c, at=[0, ys, 0])])
    return dict(about="Mass: three round steps, a ring of fourteen Corinthian columns carrying a moulded entablature with dentils, a tiled cone roof, on it a drum with ten round windows and a second tiled cone with a finial. A moulded stone pedestal stands in the middle. Open all round.",
        is_="market", aka=["macellum", "round market hall", "rotunda", "tholos", "pavilion"], layers=[("Marble", [steps, cols, ent_, drum, fin, mid]), ("Terracotta", [lower, upper])])


# ---------------------------------------------------------------- 20 rider
def rider(c, d):
    m = dict(mirror="x"); b = .05
    legs = [bs.spl("thigh", [(.13, 1.50, .02, .115), (.30, 1.36, .22, .095), (.36, 1.24, .36, .068)], c, .03, **m), bs.spl("shin", [(.36, 1.24, .36, .065), (.385, 1.04, .33, .062), (.385, .80, .28, .040)], c, .02, **m),
            bs.spl("foot", [(.385, .79, .27, .048), (.39, .74, .34, .045), (.39, .72, .43, .03)], c, .02, **m), bs.spl("boot_top", [(.385, .98, .325, .066), (.385, .94, .315, .067)], c, **m), bs.spl("sole", [(.39, .74, .25, .02), (.395, .69, .44, .018)], c, **m)]
    body = [bs.spl("hips", [(0, 1.50, -.02, .165), (0, 1.62, .03, .15)], c, b), bs.spl("torso", [(0, 1.60, .03, .14), (0, 1.80, .06, .165), (0, 1.93, .06, .16)], c, b), bs.spl("shoulders", [(-.21, 1.98, .05, .075), (0, 2.01, .06, .09), (.21, 1.98, .05, .075)], c, b),
            bs.spl("neck", [(0, 2.0, .07, .065), (-.005, 2.14, .09, .055)], c, .03),
            ball("skull", [-.005, 2.24, .095], [.185, .225, .21], c, blend=.02), ball("jaw", [-.008, 2.185, .13], [.135, .12, .15], c, blend=.025), bs.spl("nose", [(-.008, 2.255, .20, .016), (-.01, 2.215, .222, .02)], c, .012), bs.spl("brow", [(-.065, 2.263, .175, .018), (-.008, 2.275, .197, .02), (.05, 2.263, .175, .018)], c, .015),
            ball("eye", [.036, 2.243, .19], [.04, .022, .03], d, mode="sub"), ball("eye2", [-.052, 2.243, .19], [.04, .022, .03], d, mode="sub"), bs.spl("mouth", [(-.04, 2.18, .20, .007), (-.008, 2.176, .208, .008), (.024, 2.18, .20, .007)], d, mode="sub"),
            ball("hair", [-.005, 2.29, .065], [.215, .165, .22], c, blend=.008), {"name": "laurel", "preset": "torus", "at": [-.005, 2.30, .085], "major": .098, "minor": .016, "color": c}]
    armor = [bs.spl("belt", [(-.14, 1.66, .08, .03), (0, 1.66, .19, .032), (.14, 1.66, .08, .03)], c), bs.spl("neckline", [(-.08, 2.04, .11, .022), (0, 1.99, .155, .022), (.08, 2.04, .11, .022)], c),
             *[bs.spl(f"lappet{i}", [(x, 1.64, z, .035), (x*1.35, 1.48, z+.05, .042), (x*1.5, 1.40, z+.08, .03)], c) for i, (x, z) in enumerate(((-.15, .09), (-.07, .15), (.02, .17), (.11, .13)))]]
    arms = [bs.spl("arm_up", [(-.22, 1.97, .05, .072), (-.40, 1.87, .22, .056), (-.45, 1.93, .42, .046), (-.47, 2.04, .62, .033)], c, .02), bs.spl("sleeve_r", [(-.22, 1.98, .05, .085), (-.33, 1.91, .15, .072)], c, .015),
            bs.spl("palm", [(-.47, 2.04, .62, .034), (-.475, 2.09, .68, .044)], c, .012), *[bs.spl(f"finger{i}", [(-.475+dx, 2.10, .685, .016), (-.475+dx*1.6, 2.15+dy, .745, .012)], c) for i, (dx, dy) in enumerate(((-.03, .0), (-.01, .015), (.012, .012), (.03, -.005)))], bs.spl("thumb", [(-.45, 2.06, .65, .018), (-.41, 2.09, .70, .013)], c),
            bs.spl("arm_rein", [(.22, 1.97, .05, .072), (.29, 1.76, .10, .055), (.20, 1.66, .28, .045), (.10, 1.66, .42, .035)], c, .02), bs.spl("sleeve_l", [(.22, 1.98, .05, .085), (.275, 1.83, .08, .072)], c, .015), ball("fist", [.085, 1.665, .45], [.085, .10, .095], c, blend=.01)]
    cloak = [bs.spl("clasp", [(.18, 2.03, .09, .045), (.0, 2.05, .02, .06), (-.16, 2.01, -.02, .05)], c, .02), ball("brooch", [.17, 2.01, .13], .06, c),
             *[bs.spl(f"cloak{i}", [(x*.6, 2.0, -.04, .05), (x, 1.75, -.14-.02*abs(i-2), .062), (x*1.3, 1.47, -.30, .065), (x*1.55, 1.33, -.52, .052), (x*1.8, 1.14+.03*(i % 2), -.62, .028)], c, .045) for i, x in enumerate((-.17, -.085, 0, .085, .17))],
             *[bs.spl(f"crease{i}", [(x*.75, 1.9, -.155, .012), (x*1.15, 1.64, -.27, .022), (x*1.5, 1.40, -.50, .02)], d, mode="sub", blend=.012) for i, x in enumerate((-.12, -.04, .045, .125))]]
    return [grp("Rider", [*legs, *body, *armor, *arms, grp("Cloak", cloak, blend=.02)])]
@design("props/statues/statue_equestrian")
def _():
    C, D = PATINA, PATINA_D; stone = MARBLE
    body = bs.trunk([(1.10, .55, .20), (1.12, .30, .27), (1.10, .0, .295), (1.12, -.28, .285), (1.19, -.52, .25), (1.17, -.68, .16)], [(1.34, .42, .10), (1.30, .20, .085), (1.28, -.08, .09), (1.37, -.42, .115), (1.31, -.68, .08)], C, [(.90, .42, .10), (.87, .10, .12), (.92, -.22, .12)])
    neck = [bs.spl("neck", [(0, 1.24, .42, .21), (0, 1.50, .66, .160), (0, 1.75, .80, .118), (0, 1.90, .90, .092)], C, .06), bs.spl("crest", [(0, 1.44, .36, .09), (0, 1.70, .56, .082), (0, 1.92, .76, .074), (0, 2.00, .91, .068)], C, .06),
            bs.spl("throat", [(0, 1.04, .58, .155), (0, 1.28, .76, .115), (0, 1.56, .90, .085), (0, 1.73, .95, .080)], C, .06), ball("breast", [.095, 1.04, .655], [.22, .29, .20], C, blend=.03, mirror="x")]
    hf = dict(r=.072, h=.09, horn=D); hh = dict(r=.068, h=.085, horn=D)
    legs, horn = gather(bs.foreleg("fl", leg((.11, 1.40, .36), (.165, 1.06, .60), (.160, .94, .50), (.145, .88, .92), (.14, .58, .86), (.14, .42, .76)), .082, C, D, {**hf, "pitch": 48}),
                        bs.foreleg("fr", leg((-.11, 1.40, .36), (-.165, 1.05, .59), (-.165, .87, .42), (-.145, .50, .46), (-.14, .185, .48), (-.14, 0, .57)), .082, C, D, hf),
                        bs.hindleg("hl", hleg((.14, 1.34, -.42), (.115, 1.18, -.70), (.180, .92, -.34), (.145, .56, -.64), (.14, .185, -.56), (.14, 0, -.47)), .092, C, D, hh),
                        bs.hindleg("hr", hleg((-.14, 1.34, -.42), (-.115, 1.18, -.70), (-.180, .91, -.38), (-.145, .57, -.76), (-.14, .185, -.78), (-.14, 0, -.69)), .092, C, D, hh))
    h = horse_head(C, C); at, ro = (0, 1.93, .94), (50, 0, 0); hd = h.place(at, ro, .60)
    coat = [*body, *neck, *legs]; F = bs.Hide(coat+hd["coat"]); hair = []
    nk = bs.wrap([(0, 1.36, .36), (0, 1.58, .62), (0, 1.80, .80), (0, 1.95, .91)])
    for sg in (1, -1):
        hair.append(bs.lay(f"mane_root{sg}", F, nk, [(t, sg*6) for t in (.1, .35, .6, .8, 1)], [.022, .032, .032, .030, .026], .008, C))
        for i in range(7):
            t = .12+.13*i; e = 46+8*math.sin(i*2.1)
            hair.append(bs.lock(f"mane{sg}_{i}", F, nk, [(t, sg*3), (t-.012, sg*18), (t-.05, sg*32), (t-.09, sg*e)], [.030, .038, .030, .011], (C, D)[i % 2], .3, .004, .004))
    tail = [bs.spl("dock", [(0, 1.34, -.68, .07), (0, 1.38, -.82, .065), (0, 1.22, -.93, .075)], C, .03)]
    for i, (x, z, l, r) in enumerate(((0, .02, .50, .085), (.055, .0, .60, .058), (-.055, .0, .56, .058), (.03, -.05, .68, .052), (-.03, -.05, .72, .052))):
        tail.append(bs.spl(f"tail{i}", [(x*.4, 1.33, -.83+z*.4, r*.7), (x, 1.12, -.95+z, r), (x*1.5, .86, -.98+z*1.4, r*1.0), (x*1.25, l+.1, -.95+z, r*.6), (x*.9, l-.05, -.88+z, r*.18)], (C, D)[i % 2], .006))
    cloth = [grp("Saddle_cloth", [*bs_inflate(body, .03, C), box("cut", [0, 1.45, .02], [1.2, .75, .68], C, bevel=.1, mode="intersect")]), grp("girth", [*bs_inflate(body, .022, D), box("strap", [0, 1, .16], [2, 3, .07], D, mode="intersect")]),
             grp("breast_band", [*bs_inflate(body, .022, D), box("strap", [0, 1.12, .55], [2, .07, .8], D, mode="intersect")])]
    q = h.world((0, -.17, .80), at, ro, .60)
    reins = [grp("Head", [bs.lay("noseband", h.F, bs.wrap([(0, -.07, 0), (0, -.07, .9)]), [(.80, a) for a in range(0, 400, 40)], .02, .010, D), bs.lay("browband", h.F, bs.wrap([(0, .0, 0), (0, .0, .9)]), [(.18, a) for a in range(0, 400, 40)], .018, .009, D)], at=bs.R(at), rotate=list(ro), size=.60),
             bs.spl("rein", [(q[0]+.09, q[1], q[2], .014), (.17, 1.62, .92, .014), (.11, 1.66, .50, .014)], D)]
    horse = grp("Horse", [*coat, *hd["coat"], *hd["eyes"], *horn, *hair, *tail])
    ytop = 1.95; plate = .12
    bronze = [grp("Group", [horse, *cloth, *reins, *rider(C, D)], at=[0, ytop+plate, 0]), B("base_plate", -.48, .48, ytop, ytop+plate+.005, -1.02, 1.05, C, round=.08)]
    prop = grp("prop", [bs.spl("rest", [(.14, ytop+.1, .74, .05), (.14, ytop+.52, .76, .035)], C)])
    bronze.append(prop)
    ped = grp("Plinth", [course("die", .58, 1.14, [("f", .2, .26), ("f", .14, .15), ("o", .1, .13, .03), ("f", 1.17, 0), ("o", .1, .0, .1), ("f", .12, .15), ("f", .12, .11)], stone),
                         box("front_panel", [0, 1.02, 1.14], [.78, .86, .08], deep(stone), mode="sub", mirror="z"), box("side_panel", [.58, 1.02, 0], [.08, .86, 1.82], deep(stone), mode="sub", mirror="x"),
                         box("front_field", [0, 1.02, 1.10], [.60, .68, .06], stone, mirror="z"), box("side_field", [.55, 1.02, 0], [.06, .68, 1.64], stone, mirror="x")])
    return dict(about="Mass: a bronze horse and rider on a moulded marble plinth. The horse is one blended body on real joints (shoulder blade, elbow, knee, backward hock), one foreleg raised on a slim support, deep chest, arched neck with a mane, long head, full tail. The rider sits astride in cuirass and cloak, laurel on the head, right arm raised in greeting, left hand on the rein. Saddle cloth, girth, breast band.",
        is_="statue", aka=["equestrian statue", "rider statue", "emperor on horseback", "horse statue", "monument"], layers=[("Bronze", bronze), ("Marble", [ped])], mats={"Bronze": {"material": "bronze", "condition": ["tarnished"]}}, depicts="horse", setting=("town",))
def bs_inflate(body, d, c):
    from he04 import inflate
    return inflate(body, d, c)


if __name__ == "__main__":
    for k in sys.argv[1:] or DESIGNS: DESIGNS[k]()
