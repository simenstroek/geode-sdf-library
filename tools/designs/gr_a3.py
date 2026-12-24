"""Greek buildings and street pieces (stoas, theatre, towers, walls, water, caryatid, bracket) and the Roman equestrian statue redone.
python tools/designs/gr_a3.py [id ...]   Writes candidates/cNN.json (keeps the number in _scratch/gr_a3/nums.json)."""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
import classical_kit as ck
import gr_a1 as a1
import gr_h1 as h1
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from classical_kit import shaft, run, dark, _bond
from people import spl

GM, GM_D, BLUE, BLUE_D, RED, CREAM, STONE, STONE_D = a1.GM, a1.GM_D, a1.BLUE, a1.BLUE_D, a1.RED, a1.CREAM, a1.STONE, a1.STONE_D
CLAY, CLAY_L, CLAY_D, PLASTER = a1.CLAY, a1.CLAY_L, a1.CLAY_D, a1.PLASTER
WOOD, WOOD_D, WOOD_L, BRONZE = "#7a4a2c", "#4a2f20", "#9a6a44", "#8a6d3a"
ck.DARK.update({WOOD: WOOD_D, WOOD_L: WOOD})
G, DESIGNS = "greek/architecture/", {}
NUMS = ROOT / "_scratch/gr_a3/nums.json"
MATS = {"Marble": {"material": "marble", "finish": ["carved"]}, "Stone": {"material": "limestone"}, "Terracotta": {"material": "roof_tile"},
        "Wood": {"material": "lumber"}, "Bronze": {"material": "bronze", "condition": ["tarnished"]}, "Clay": {"material": "terracotta", "hollow": True}}


def number(path):
    d = ROOT / path; nums = json.loads(NUMS.read_text()) if NUMS.exists() else {}; (d / "candidates").mkdir(exist_ok=True)
    if path not in nums:
        nums[path] = "c%02d" % (max([0]+[int(p.stem[1:]) for p in (d / "candidates").glob("c*.json")])+1); NUMS.parent.mkdir(parents=True, exist_ok=True); NUMS.write_text(json.dumps(nums, indent=1))
    return d / "candidates" / f"{nums[path]}.json"
def save(path, about, is_, aka, layers, mount="ground", setting=("town",), mats=None, **extra):
    """layers: [(name, shapes)] , material from the name before the first _."""
    ls = [L(n, s, {"Marble": .5, "Stone": .85, "Bronze": .4}.get(n.split("_")[0], .75), .8 if n.startswith("Bronze") else 0) for n, s in layers]
    ms = {n: (mats or {}).get(n, MATS.get(n.split("_")[0])) for n, _ in layers}
    tags = {"schema": 1, "is": is_, "aka": aka, "style": ["classical"], "setting": list(setting), "mount": mount, "layers": ms, **extra}
    p = number(path); p.write_text(json.dumps({"about": about, "tags": tags, "layers": ls}, indent=1), encoding="utf-8"); print(path+":"+p.stem)
def design(path):
    def f(fn): DESIGNS[path.split("/")[-1]] = lambda: save(G+path, **fn()); return fn
    return f


# ---------------------------------------------------------------- shared parts
def B(n, x0, x1, y0, y1, z0, z1, c, **k): return box(n, [(x0+x1)/2, (y0+y1)/2, (z0+z1)/2], [x1-x0, y1-y0, z1-z0], c, **k)
def cut(n, x0, x1, y0, y1, z0, z1, c, **k): return B(n, x0, x1, y0, y1, z0, z1, dark(c), mode="sub", **k)
def dcol(n, H, r0=a1.R0, r1=a1.R1, c=GM, at=(0, 0, 0), flutes=20, **k):
    """Greek Doric column of height H."""
    hc = 1.25*r1
    return grp(n, [shaft("shaft", H-hc+.005, r0, r1, c, flutes=flutes, sharp=True, plain=(-.1, -.1)), a1.doric_cap("capital", r1, c, at=[0, H-hc, 0])], at=at, **k)
def icol(n, H, r, c=GM, at=(0, 0, 0), **k):
    """Small slender Ionic column: two base rolls, smooth shaft, two scrolls under a slab."""
    return grp(n, [cyl("roll", [0, r*.25, 0], r*1.4, r*.5, c, round=1), cyl("roll2", [0, r*.7, 0], r*1.18, r*.4, c, round=1),
                   lathe("shaft", [0, H/2, 0], [[r, -H/2+r*.6], [r*.97, 0], [r*.85, H/2-r]], c),
                   grp("scrolls", [a1.volute("v", r*.62, r*2.0, c, dark(c), at=[r*.9, H-r*.95, 0], back=True)], mirror="x"),
                   box("web", [0, H-r*.75, 0], [r*1.8, r*.7, r*1.9], c), box("abacus", [0, H-r*.22, 0], [r*3.3, r*.45, r*2.4], c)], at=at, **k)
def half_at(n, x, kid, **k):
    """A part on a bay's axis line x = +-x, cut flat there so that two bays make a whole one."""
    return grp(n, [grp("whole", [kid], at=[x, 0, 0]), B("clip", 0, x, -1, 20, -20, 20, GM, mode="intersect")], mirror="x", **k)
def entab(n, W, y, z, d, c=GM, s=1.0, **k):
    """Doric entablature W long on top of columns: front face at z+d, triglyphs .75 apart with halves at the ends. .98*s high."""
    a, t, f = .34*s, .05*s, .42*s; y1, y2 = a+t, a+t+f; nt = round(W/.75); p = W/nt
    tri = grp("tri", [box("face", [0, (y1+y2)/2, d], [.34*s, f, .07], BLUE), box("groove", [0, (y1+y2)/2-.03, d+.035], [.045*s, f*.8, .045], BLUE_D, rotate=[0, 45, 0], mode="sub", repeat=lin(2, sx=.11*s)),
                      box("edge", [.17*s, (y1+y2)/2-.03, d+.035], [.045*s, f*.8, .045], BLUE_D, rotate=[0, 45, 0], mode="sub", mirror="x"), box("reg", [0, a-.03*s, d+.012], [.34*s, .05*s, .04], BLUE)])
    return grp(n, [B("architrave", -W/2, W/2, 0, a+.005, -d, d, c), B("taenia", -W/2, W/2, a, y1, -d, d+.035, RED), B("frieze", -W/2, W/2, y1-.005, y2+.005, -d, d-.015, c),
                   grp("triglyphs", [grp("row", [tri], repeat=lin(nt+1, sx=p)), B("clip", -W/2, W/2, 0, 3, -2, 2, c, mode="intersect")]),
                   B("bed", -W/2, W/2, y2, y2+.05*s, -d, d+.04, RED), B("geison", -W/2, W/2, y2+.05*s, y2+.14*s, -d-.04, d+.18, c), B("lip", -W/2, W/2, y2+.135*s, y2+.17*s, -d-.06, d+.21, c)], at=[0, y, z], **k)
def walls(n, W, H, t, c=STONE, y=0, course=.45, length=1.0, sides=False, at=(0, 0, 0), extra=(), **k):
    """Coursed squared blocks W x H x t standing on y; extra: cuts made in them."""
    return grp(n, [*ck.brickwork(W, H, t, c, y=y, course=course, length=length, joint=.018, depth=.02, sides=sides, proud=0), *extra], at=at, **k)
def slope(n, W, D, H, pitch=.5, row=.46, antefix=False, **k):
    """One tiled slope facing +z: ridge at (y H, z 0), eave at (y 0, z D). Pans, cover rolls, course joints, one repeated shape each."""
    l = math.hypot(D, H); nx = max(1, round(W/pitch)); p = W/nx; m = max(2, round(l/row)); sl = l/m
    kids = [grp("tiles", [box("pans", [0, l/2, .03], [W, l, .06], CLAY), box("cover", [0, l/2, .07], [p*.34, l, .09], CLAY_L, round=.6, repeat=lin(nx, sx=p)),
                          box("collar", [0, l/2, .085], [p*.42, .05, .1], CLAY_L, round=.3, repeat=lin(nx, m, 1, p, sl, 0)),
                          box("course", [0, l/2, .065], [W+.1, .022, .03], CLAY_D, mode="seam", blend=.022, repeat=lin(ny=max(1, m-1), sy=sl))],
                at=[0, 0, D], rotate=[math.degrees(math.atan2(H, D))-90, 0, 0])]
    if antefix: kids.append(ball("antefix", [0, .14, D+.02], [p*.46, .26, .08], CLAY_L, repeat=lin(nx, sx=p)))
    return grp(n, kids, **k)
def roof2(n, W, D, H, y, z0=0, at=(0, 0, 0), ridge=True, antefix=False, pitch=.5, turn=0, **k):
    """Two tiled slopes, ridge along x at height y+H over z = z0, eaves at y, D out each way. turn=90: ridge along z."""
    kids = [slope("slopes", W, D, H, pitch=pitch, antefix=antefix, mirror="z")]
    if ridge: kids.append(ck.ridge_tiles("ridge", W, .11, CLAY_L, pitch=pitch, at=[0, H+.04, 0]))
    return grp(n, kids, at=[at[0], y, z0], **({"rotate": [0, turn, 0]} if turn else {}), **k)
def gable(n, th, hz, rise, c, at=(0, 0, 0), axis="z", **k):
    """Triangular gable wall: thickness th, half foot hz, foot on `at`. axis="z": it lies across z (faces +-x); "x": across x (faces +-z)."""
    a = math.degrees(math.atan2(rise, hz)); l = math.hypot(rise, hz)
    half = box("half", [0, 1.5*hz/l+rise/2, 1.5*rise/l+hz/2], [th+1, 3, 3*l], c, rotate=[a, 0, 0])
    g = grp("g", [box("mass", [0, rise/2, 0], [th, rise, 2*hz], c), grp("cuts", [half], mirror="z", mode="sub")])
    return grp(n, [g], at=at, **({"rotate": [0, 90, 0]} if axis == "x" else {}), **k)
def wedge(n, x0, x1, ha, hb, z0, z1, c, y=0, **k):
    """Block from x0 to x1 whose top slopes from height ha to hb above y."""
    a = math.atan2(hb-ha, x1-x0); l = math.hypot(x1-x0, hb-ha); H = max(ha, hb); zc = (z0+z1)/2
    return grp(n, [B("mass", x0, x1, y, y+H, z0, z1, c), box("over", [(x0+x1)/2-2*math.sin(a), y+(ha+hb)/2+2*math.cos(a), zc], [l*3, 4, z1-z0+1], dark(c), rotate=[0, 0, math.degrees(a)], mode="sub")], **k)
def pyramid_roof(n, a, h, y, pitch=.42, at=(0, 0, 0)):
    """Four tiled slopes over a square of half width a (eave at y, apex y+h): cover rows, hip rolls and a knob."""
    phi = math.degrees(math.atan2(h, a)); l = math.hypot(a, h); nx = int(2*a/pitch); p = 2*a/nx; s = 2*a
    over = grp("face_cut", [box("over", [0, l/2, 1.5], [6*a, 4*l, 3], CLAY_D)], at=[0, 0, a], rotate=[phi-90, 0, 0])
    rib = grp("slope", [cyl("cover", [0, l/2, .0], .065, l, CLAY_L, repeat=lin(nx, sx=p))], at=[0, 0, a], rotate=[phi-90, 0, 0])
    face = grp("face", [rib, box("mitre", [0, h/2, s*.7071], [s, h+1, s], CLAY_L, rotate=[0, 45, 0], mode="intersect")])
    hips = [{"name": f"hip{i}", "brush": "cylinder", "from": [sx*a, .02, sz*a], "to": [0, h+.02, 0], "radius": .1, "color": CLAY_L, "round": 1, "blend": 0} for i, (sx, sz) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1)))]
    return grp(n, [B("body", -a, a, 0, h, -a, a, CLAY), grp("cuts", [over], repeat=rad(4, 0), mode="sub"), grp("courses", [box("course", [0, h/2, 0], [3*a, .03, 3*a], CLAY_D, repeat=lin(ny=3, sy=h/4))], mode="seam", blend=.03),
                   grp("faces", [face], repeat=rad(4, 0)), *hips, ball("knob", [0, h+.1, 0], [.3, .34, .3], CLAY_L)], at=[at[0], y, at[2]])
def leaf(n, x0, x1, y0, y1, z, hinge=-1):
    """A plank door leaf with bronze straps and a ring: (wood shapes, bronze shapes, part)."""
    w, h, x = x1-x0, y1-y0, (x0+x1)/2
    wood = [grp(n, [B("boards", x0, x1, y0, y1, z-.035, z+.035, WOOD), box("joint", [x, (y0+y1)/2, z+.035], [.012, h+.1, .025], WOOD_D, mode="sub", repeat=lin(max(2, int(w/.24)-1), sx=.24)),
                    grp("battens", [box("batten", [x, y0+h*.5, z+.045], [w*.92, .1, .03], WOOD_L, repeat=lin(ny=3, sy=h*.34))])])]
    metal = [grp(n+"_metal", [ball("stud", [x, y0+h*.5, z+.062], .045, BRONZE, repeat=lin(3, 3, 1, w*.28, h*.34, 0)),
                              {"name": "ring", "preset": "torus", "at": [x-hinge*w*.28, y0+h*.43, z+.05], "major": .065, "minor": .015, "axis": "z", "color": BRONZE},
                              box("boss", [x-hinge*w*.28, y0+h*.43+.065, z+.045], [.05, .06, .04], BRONZE)])]
    return wood, metal, {"joint": "hinge", "pivot": [x0 if hinge < 0 else x1, y0, z], "axis": [0, 1, 0]}
def doors(*specs):
    """specs: (name, x0, x1, y0, y1, z) -> layers, parts"""
    ls, ps = [], {}
    for nm, *a in specs:
        w, m, p = leaf(nm, *a); ls += [("Wood_"+nm, w), ("Bronze_"+nm, m)]; ps[nm] = {"layers": ["Wood_"+nm, "Bronze_"+nm], **p}
    return ls, ps
def frame(n, w, h, y, z, c=GM, t=.14):
    """Marble door frame standing on a wall face at z."""
    return grp(n, [box("jamb", [w/2+t/2, y+h/2, z], [t, h, .14], c, mirror="x"), box("lintel", [0, y+h+t/2, z], [w+2*t+.08, t, .16], c), box("crown", [0, y+h+t+.04, z+.02], [w+2*t+.24, .08, .2], c)])
def sill(n, x, y, z, w, h, c=GM):
    return grp(n, [box("sill", [x, y-.05, z], [w+.24, .1, .14], c), box("lintel", [x, y+h+.07, z], [w+.24, .14, .1], c)])


# ---------------------------------------------------------------- stoas and temple porch
@design("town/stoa_bay")
def _():
    f, H, zc, zw = .32, 4.4, 1.7, -1.85; yr = f+H+.95
    floor = grp("Floor", [B("low", -1.5, 1.5, 0, .16, -2.35, 2.4, GM), B("top", -1.5, 1.5, .155, f, -2.25, 2.15, GM),
                          box("joint_x", [0, f, 0], [.014, .06, 5], GM_D, mode="seam", blend=.014, repeat=lin(3, sx=1.0)), box("joint_z", [0, f, -.1], [3.2, .06, .014], GM_D, mode="seam", blend=.014, repeat=lin(nz=4, sz=1.0))])
    wall = walls("Wall", 3, yr-f, .5, GM, y=f, course=.55, length=1.5, at=[0, 0, zw], extra=[cut("door", -.6, .6, f, f+2.5, -1, 1, GM)])
    cols = half_at("Columns", 1.5, dcol("column", H, at=[0, f, zc]))
    fr = frame("Door_frame", 1.2, 2.5, f, zw+.27)
    beams = [B("tie", x-.09, x+.09, f+H+.05, f+H+.25, zw, zc, WOOD) for x in (-.75, .75)]
    ridge = [B("ridge_beam", -1.5, 1.5, yr+.62, yr+.8, -.25, -.05, WOOD), *[B(f"post{i}", x-.07, x+.07, f+H+.2, yr+.7, -.22, -.08, WOOD) for i, x in enumerate((-.75, .75))]]
    ls, ps = doors(("door", -.6, .6, f, f+2.5, zw))
    return dict(about="One bay of a stoa: a two-step floor, a marble back wall of long blocks with a framed door, two half Doric columns at x = +-1.5, a painted entablature, timber ties and ridge beam, a tiled gable roof with palmette antefixes. Ends are flat at +-1.5: repeats every 3 m.",
                is_="stoa", aka=["colonnade", "portico", "covered walk", "market hall", "arcade"], layers=[("Marble", [floor, wall, cols, fr, entab("Entablature", 3, f+H, zc, .3)]), ("Wood", [*beams, *ridge]),
                ("Terracotta", [roof2("Roof", 3, 2.45, .85, yr, -.12, antefix=True)]), *ls], parts=ps, setting=("town", "temple"))

@design("buildings/stoa_two_storey")
def _():
    X, f, H1, H2 = 6.0, .32, 4.0, 2.9; y2 = f+H1+.75; yr = y2+H2+.6; zc, zw, zb = 1.9, -2.0, -2.25
    floor = grp("Floor", [B("low", -X-.6, X+.6, 0, .16, -2.6, 2.6, GM), B("top", -X-.45, X+.45, .155, f, -2.45, 2.4, GM), box("joints", [0, f, 0], [.016, .06, 6], GM_D, mode="seam", blend=.014, repeat=lin(9, sx=1.5))])
    wins = [grp("upper_openings", [box("w", [0, y2+1.15, 0], [1.0, 1.9, 1], GM_D, repeat=lin(4, sx=3.0))], mode="sub")]
    back = walls("Back", 2*X+.3, yr-f, .5, GM, y=f, course=.55, length=1.4, at=[0, 0, zw], extra=[cut("door", -3.55, -2.45, f, f+2.3, -1, 1, GM), cut("door2", 2.45, 3.55, f, f+2.3, -1, 1, GM), *wins])
    end = walls("Ends", 4.3, yr-f, .4, GM, y=f, course=.55, length=1.4, rotate=[0, 90, 0], extra=[cut("win", -.9, .1, y2+.9, y2+2.0, -1, 1, GM)])
    ends = grp("End_walls", [grp("end", [end], at=[X-.02, 0, -.1])], mirror="x")
    low = grp("Lower_columns", [dcol("column", H1, .28, .22, at=[0, f, zc], flutes=16)], repeat=lin(5, sx=3.0))
    high = grp("Upper_columns", [icol("column", H2, .17, at=[0, y2, zc])], repeat=lin(5, sx=3.0))
    mid = grp("Upper_floor", [B("slab", -X-.25, X+.25, y2-.12, y2, zw, zc+.34, GM)])
    rail = grp("Railing", [B("foot", -X, X, y2, y2+.1, zc-.07, zc+.07, GM), B("top", -X, X, y2+.82, y2+.94, zc-.09, zc+.09, GM),
                           box("baluster", [0, y2+.46, zc], [.09, .76, .07], GM, repeat=lin(31, sx=.39))])
    ent1 = entab("Lower_entablature", 2*X+.5, f+H1-.0, zc, .26, s=.78)
    ent2 = entab("Upper_entablature", 2*X+.5, y2+H2, zc, .24, s=.6)
    gab = grp("Gables", [gable("g", .3, 2.3, .95, GM, at=[X, yr, -.05])], mirror="x")
    top_beam = B("eave_beam", -X-.25, X+.25, y2+H2+.55, yr+.05, zw, zc+.2, GM)
    ls, ps = doors(("door_left", -3.55, -2.45, f, f+2.3, zw), ("door_right", 2.45, 3.55, f, f+2.3, zw))
    fr = grp("Door_frames", [grp("f", [frame("frame", 1.1, 2.3, f, zw+.27)], at=[3.0, 0, 0])], mirror="x")
    return dict(about="A two-storey stoa 12.6 m long: a two-step floor, five fluted Doric columns below and five slender Ionic ones above a railed gallery, painted entablatures on both storeys, a block back wall with two doors and upper openings, end walls with a window, gables and a tiled roof. Open to the front.",
                is_="stoa", aka=["two-storey colonnade", "portico", "market hall", "greek arcade", "long hall"], layers=[("Marble", [floor, back, ends, low, high, mid, rail, ent1, ent2, gab, fr]), ("Terracotta", [roof2("Roof", 2*X+1.0, 2.75, 1.15, yr-.05, -.05, pitch=.55)]), *ls], parts=ps, setting=("town", "temple"))

@design("temple/temple_cutaway_porch")
def _():
    f, H = .32, 3.6; ye = f+H+.82; zf = 1.45; X = 2.85
    floor = grp("Floor", [B("low", -3.4, 3.4, 0, .16, -1.95, 2.25, GM), B("top", -3.2, 3.2, .155, f, -1.85, 2.05, GM), box("joint_x", [0, f, 0], [.014, .06, 5], GM_D, mode="seam", blend=.014, repeat=lin(6, sx=1.0)),
                          box("joint_z", [0, f, 0], [7, .06, .014], GM_D, mode="seam", blend=.014, repeat=lin(nz=3, sz=1.1))])
    back = walls("Back", 2*X+.2, ye-f, .5, GM, y=f, course=.5, length=1.2, at=[0, 0, -1.45], extra=[cut("door", -.65, .65, f, f+2.6, -1, 1, GM)])
    side = walls("Sides", 3.1, f+H-f, .45, GM, y=f, course=.5, length=1.2, rotate=[0, 90, 0])
    sides = grp("Side_walls", [grp("s", [side], at=[X, 0, .05])], mirror="x")
    anta = grp("Antae", [B("pier", X-.29, X+.29, f, f+H, zf-.05, zf+.3, GM), B("base", X-.34, X+.34, f, f+.25, zf-.1, zf+.35, GM), B("cap", X-.36, X+.36, f+H-.25, f+H, zf-.1, zf+.38, GM)], mirror="x")
    cols = grp("Columns", [dcol("column", H, .3, .23, at=[1.15, f, zf])], mirror="x")
    fr = frame("Door_frame", 1.3, 2.6, f, -1.18)
    timber = [B("tie_front", -3.1, 3.1, ye-.02, ye+.16, zf-.3, zf-.12, WOOD), B("tie_back", -3.1, 3.1, ye-.02, ye+.16, -1.2, -1.0, WOOD)]
    a = math.degrees(math.atan2(1.2, 3.3)); l = math.hypot(1.2, 3.3)
    truss = grp("truss", [grp("raft", [box("rafter", [0, 0, 0], [l, .18, .16], WOOD)], at=[1.65, ye+.6-.06, 0], rotate=[0, 0, -a], mirror="x"),
                          B("king", -.09, .09, ye, ye+1.2, -.08, .08, WOOD), grp("struts", [box("strut", [.62, ye+.47, 0], [1.25, .12, .12], WOOD, rotate=[0, 0, 34])], mirror="x"),
                          B("hang", 1.55, 1.69, ye, ye+.66, -.07, .07, WOOD, mirror="x")])
    trusses = grp("Trusses", [grp("t", [truss], at=[0, 0, -1.1]), grp("t2", [truss], at=[0, 0, .15]), grp("t3", [truss], at=[0, 0, 1.55]), B("ridge_beam", -.09, .09, ye+1.02, ye+1.2, -1.7, 1.75, WOOD)])
    roof = roof2("Roof", 3.6, 3.5, 1.27, ye-.02, 0, turn=90, pitch=.45)
    acro = grp("Acroteria", [a1.acro_palmette("apex", .6, at=[0, ye+1.3, 1.72], scrolls=False), B("apex_foot", -.14, .14, ye+1.16, ye+1.32, 1.6, 1.82, GM)])
    ls, ps = doors(("door", -.65, .65, f, f+2.6, -1.45))
    return dict(about="The porch of a small temple in antis, cut open: a two-step floor, side walls ending in anta piers, two fluted Doric columns between them, a painted entablature, a back wall with a framed door, and above it the roof with no pediment wall, its timber trusses showing under two tiled slopes.",
                is_="porch", aka=["temple front", "portico", "temple entrance", "columns in antis", "pronaos"], layers=[("Marble", [floor, back, sides, anta, cols, fr, entab("Entablature", 2*X+.75, f+H, zf, .28, s=.84), acro]), ("Wood", [*timber, trusses]), ("Terracotta", [roof]), *ls], parts=ps, setting=("temple",))


# ---------------------------------------------------------------- theatre
SEAT, SEAT_D = "#d3c7ac", "#a2967c"; ck.DARK[SEAT] = SEAT_D
@design("theatre/theatron_wedge")
def _():
    R0, tr, rise, n = 2.6, .7, .4, 8; Ro = R0+n*tr; Ht = n*rise; half = 31
    def ann(nm, ro, ri, y0, y1, **k): return grp(nm, [cyl("o", [0, (y0+y1)/2, 0], ro, y1-y0, SEAT), cyl("i", [0, (y0+y1)/2, 0], ri, y1-y0+.3, SEAT_D, mode="sub")], **k)
    rows = [cyl("mass", [0, Ht/2, 0], Ro, Ht, SEAT)]
    for i in range(n):
        r = R0+i*tr
        rows.append(cyl(f"tread{i}", [0, (i*rise+Ht+1)/2, 0], r, Ht+1-i*rise, SEAT_D, mode="sub"))
        rows.append(ann(f"hollow{i}", r+.09, r-.3, i*rise+.07, i*rise+.29, mode="sub"))
    rows.append(box("joints", [0, Ht/2, -5.4], [.016, Ht+.2, 7], SEAT_D, mode="seam", blend=.016, repeat=rad(7, 0)))
    sides = [grp(f"side{sg}", [box("out", [sg*7, Ht, -5], [14, 3*Ht, 30], SEAT_D)], rotate=[0, -sg*half, 0], mode="sub") for sg in (1, -1)]
    rows += [*sides, B("back_only", -12, 12, -1, Ht+1, -12, -1, SEAT, mode="intersect")]
    steps = grp("Aisle", [box(f"half_step{i}", [0, i*rise+rise/4, -(R0+i*tr-.17)], [.75, rise/2+.01, .36], GM) for i in range(n)])
    def endwall(sg):
        w = grp("wall", [wedge("slope", R0-.35, Ro+.1, .85, Ht+.45, -.22, .22, STONE), box("beds", [(R0+Ro)/2, Ht/2, 0], [Ro, .018, .6], STONE_D, mode="seam", blend=.016, repeat=lin(ny=5, sy=.62)),
                         box("heads", [(R0+Ro)/2, Ht/2, 0], [.018, Ht+2, .6], STONE_D, mode="seam", blend=.014, repeat=lin(4, sx=1.35))], rotate=[0, 90, 0])
        return grp(f"end{sg}", [grp("place", [w], at=[-sg*.16, 0, 0])], rotate=[0, -sg*half, 0])
    outer = grp("Outer", [ann("shell", Ro+.3, Ro-.12, 0, Ht+.3), box("beds", [0, Ht/2+.1, -Ro], [12, .018, 4], STONE_D, mode="seam", blend=.016, repeat=lin(ny=5, sy=.6)),
                          box("heads", [0, Ht/2, 0], [.018, Ht+2, 2*Ro+2], STONE_D, mode="seam", blend=.014, repeat=rad(16, 0)),
                          *[grp(f"clip{sg}", [box("out", [sg*7, Ht, -5], [14, 3*Ht, 30], STONE_D)], rotate=[0, -sg*half, 0], mode="sub") for sg in (1, -1)], B("back_only", -12, 12, -1, Ht+1, -12, -1, STONE, mode="intersect")])
    ang, r = 17, R0-.32
    chair = [grp("Chair", [B("seat", -.36, .36, .36, .5, -.22, .3, GM), B("foot", -.42, .42, 0, .08, -.3, .38, GM), B("front", -.28, .28, .08, .38, -.2, .2, GM),
                           cut("panel", -.2, .2, .14, .32, .17, .4, GM), grp("back", [box("slab", [0, .86, -.24], [.68, .82, .13], GM, round=.2), cyl("head", [0, 1.24, -.24], .34, .13, GM, axis="z"),
                                                                                       cyl("sink", [0, 1.22, -.15], .2, .06, GM_D, axis="z", mode="sub"), ball("boss", [0, 1.22, -.18], [.17, .17, .07], GM)]),
                           grp("arms", [B("side", .3, .44, .08, .68, -.26, .2, GM), cyl("roll", [.37, .68, -.02], .085, .48, GM, axis="z"), ball("paw", [.37, .13, .28], [.15, .2, .18], GM), cyl("leg", [.37, .28, .24], .06, .4, GM)], mirror="x")],
                 at=[round(r*math.sin(math.radians(ang)), 3), 0, round(-r*math.cos(math.radians(ang)), 3)], rotate=[0, -ang, 0])]
    return dict(about="A wedge of theatre seating: eight curved rows of stone benches round a centre, each front hollowed under its lip, a middle stair of half steps, block end walls whose tops follow the slope, a jointed curved back, and a carved marble seat of honour with a round back and lion-paw arms at the foot.",
                is_="seating", aka=["theatre seats", "amphitheatre wedge", "stone benches", "theatron", "tiered seating"], layers=[("Stone", [grp("Rows", rows), steps, endwall(1), endwall(-1), outer]), ("Marble", chair)], setting=("theatre", "town"))

@design("theatre/skene")
def _():
    X, hs, zb = 5.0, 1.15, -.25
    stage = grp("Stage", [B("core", -X, X, 0, hs-.1, -.3, 1.9, GM), B("floor", -X, X, hs-.12, hs, -.3, 2.28, GM), B("sill", -X, X, 0, .1, 1.8, 2.28, GM),
                          grp("panels", [box("panel", [0, .57, 1.9], [.8, .72, .12], BLUE, repeat=lin(8, sx=1.2))], mode="sub"),
                          box("boards", [0, hs, 1.0], [.016, .06, 3], GM_D, mode="seam", blend=.014, repeat=lin(9, sx=1.1))])
    low = grp("Stage_columns", [icol("column", hs-.22, .09, at=[0, .1, 2.12])], repeat=lin(9, sx=1.2))
    dz = [cut("mid", -.7, .7, hs, hs+2.55, -3, 1, GM), cut("l", -2.3, -1.4, hs, hs+2.1, -3, 1, GM), cut("r", 1.4, 2.3, hs, hs+2.1, -3, 1, GM)]
    back = walls("Back", 2*X, 4.5, .5, GM, course=.5, length=1.25, at=[0, 0, zb-.25], extra=dz)
    para = [walls("End_returns", .5, 4.5, 1.1, GM, course=.5, length=.5, at=[X-.25, 0, zb-.6], mirror="x")]
    cols = grp("Columns", [grp("pair", [dcol("column", 2.75, .2, .155, at=[x, hs, .12], flutes=16)], mirror="x") for x in (.98, 2.75, 4.55)])
    ent = entab("Entablature", 2*X+.2, hs+2.75, -.05, .34, s=.6)
    attic = grp("Attic", [B("wall", -X, X, 4.45, 5.0, zb-.5, zb, GM), B("cap", -X-.12, X+.12, 4.95, 5.1, zb-.62, zb+.12, GM), grp("sunk", [box("p", [0, 4.72, zb], [1.5, .3, .12], BLUE, repeat=lin(5, sx=2.0))], mode="sub")])
    frs = grp("Door_frames", [frame("mid", 1.4, 2.55, hs, zb+.03, t=.1), grp("sides", [frame("f", .9, 2.1, hs, zb+.03, t=.09)], at=[1.85, 0, 0], mirror="x")])
    ramp = grp("Ramps", [wedge("ramp", X, X+1.9, hs, .06, .3, 1.9, GM), box("joints", [X+.95, .6, 1.1], [.016, 2, 2], GM_D, mode="seam", blend=.016, repeat=lin(3, sx=.45))], mirror="x")
    ls, ps = doors(("door_mid", -.7, .7, hs, hs+2.55, zb-.22), ("door_left", -2.3, -1.4, hs, hs+2.1, zb-.22), ("door_right", 1.4, 2.3, hs, hs+2.1, zb-.22))
    return dict(about="A theatre stage building: a low stage faced with nine small Ionic columns and blue panels, a ramp at each end, behind it a block wall with three framed doors, six fluted Doric columns carrying a painted entablature, a low attic with sunk panels.",
                is_="stage", aka=["skene", "theatre stage", "stage building", "proscenium", "scaena"], layers=[("Marble", [stage, low, back, *para, cols, ent, attic, frs, ramp]), *ls], parts=ps, setting=("theatre", "town"))

@design("theatre/bleachers_stadium")
def _():
    W, n, tr, ri, y0, zf = 3.0, 6, .64, .4, .6, 1.9
    rows = [B("base", -1.5, 1.5, 0, y0, -n*tr+zf-.62, zf+.6, SEAT), box("base_bed", [0, .3, 0], [4, .016, 12], SEAT_D, mode="seam", blend=.016),
            box("base_heads", [0, .45, zf+.6], [.016, .3, .1], SEAT_D, mode="seam", blend=.012, repeat=lin(3, sx=1.0)), box("base_heads2", [0, .15, zf+.6], [.016, .3, .1], SEAT_D, mode="seam", blend=.012, repeat=lin(2, sx=1.0))]
    seats = []
    for i in range(n):
        z = zf-i*tr; y = y0+(i+1)*ri
        seats += [B(f"row{i}", -1.5, 1.5, y0-.02, y-.09, z-tr-.02, z-.06, STONE), B(f"seat{i}", -1.5, 1.5, y-.1, y, z-tr, z+.02, SEAT),
                  box(f"joint{i}", [0, y-.05, z-tr/2], [.016, .14, tr+.1], SEAT_D, mode="seam", blend=.012, repeat=lin(2+i % 2, sx=1.0 if not i % 2 else .9))]
    zk = zf-n*tr
    back = walls("Back", 3, y0+n*ri+.45, .5, STONE, course=.43, length=1.0, at=[0, 0, zk-.22])
    cope = B("coping", -1.5, 1.5, y0+n*ri+.44, y0+n*ri+.56, zk-.52, zk+.08, SEAT)
    stair = grp("Stair", [B(f"step{i}", -.6, .6, 0, y0-(i+1)*.2+.001, zf+.58, zf+.6+(i+1)*.3, SEAT) for i in range(2)])
    return dict(about="A straight flight of stadium seating: a stone podium with a little stair in the middle, six benches with seat slabs that overhang their fronts, a back wall with a coping. Both ends are cut flat at +-1.5 m so that it repeats sideways.",
                is_="seating", aka=["bleachers", "stadium seats", "stone benches", "grandstand", "tiered seats"], layers=[("Stone", [grp("Rows", rows), *seats, back, cope, stair])], setting=("arena",))

@design("theatre/orchestra_altar")
def _():
    R = 3.85
    floor = grp("Floor", [cyl("disc", [0, .1, 0], R, .2, SEAT), box("rays", [0, .2, 0], [.016, .08, 2*R], SEAT_D, mode="seam", blend=.016, repeat=rad(12, 0)),
                          *[grp(f"ring{i}", [cyl("o", [0, .2, 0], r+.011, .08, SEAT_D), cyl("i", [0, .2, 0], r-.011, .2, SEAT_D, mode="sub")], mode="seam", blend=.016) for i, r in enumerate((1.1, 2.0, 2.95))]])
    rim = grp("Rim", [cyl("o", [0, .2, 0], R+.3, .4, GM), cyl("i", [0, .2, 0], R-.05, 1, GM_D, mode="sub"), box("joints", [0, .3, 0], [.016, .4, 2*R+1], GM_D, mode="seam", blend=.016, repeat=rad(14, 0))])
    lip = grp("Lip", [{"name": "ring", "preset": "torus", "at": [0, .39, 0], "major": R+.28, "minor": .06, "color": GM}])
    steps = [cyl("step", [0, .27, 0], .95, .16, GM, round=.02), cyl("step2", [0, .4, 0], .72, .14, GM, round=.02)]
    altar = [ck.turned("altar", [("r", .1, .52), ("f", .05, .48), ("h", .09, .47, .41), ("f", .52, .41), ("o", .08, .41, .5), ("f", .09, .53), ("r", .05, .52)], GM, at=[0, .46, 0]),
             cyl("hollow", [0, 1.45, 0], .3, .14, GM_D, mode="sub")]
    swag = grp("Garland", [grp("swag", [spl("g", [(-.19, 1.16, .375, .026), (-.11, 1.06, .41, .05), (0, 1.02, .425, .062), (.11, 1.06, .41, .05), (.19, 1.16, .375, .026)], GM),
                                        ball("knot", [.2, 1.17, .37], .085, RED), spl("ribbon", [(.2, 1.16, .38, .018), (.215, .98, .41, .014)], RED)])], repeat=rad(6, 0))
    return dict(about="A round orchestra floor: a paved circle 7.7 m across with ring and ray joints, a raised stone kerb, and in the middle a round moulded altar on two steps, hung with six garlands tied with red bands, its top dished for offerings.",
                is_="altar", aka=["orchestra", "theatre floor", "thymele", "dance floor", "round altar"], layers=[("Stone", [floor]), ("Marble", [rim, lip, grp("Altar", [*steps, *altar, swag])])],
                sockets={"flame": {"for": "fire", "at": [0, 1.4, 0], "size": .4}}, setting=("theatre", "temple"))


# ---------------------------------------------------------------- house, walls, towers
def openings(n, holes, c=STONE):
    """holes: (x, y, z, w, h, along) cut through a wall; along "z" faces +-z."""
    return [cut(f"{n}{i}", x-(w/2 if a == "z" else .7), x+(w/2 if a == "z" else .7), y, y+h, z-(.7 if a == "z" else w/2), z+(.7 if a == "z" else w/2), c) for i, (x, y, z, w, h, a) in enumerate(holes)]
def shell(n, x0, x1, z0, z1, h, holes, c=STONE, t=.45, course=.42, length=.9, y=0):
    """Hollow block of coursed stone with openings."""
    w, d = x1-x0, z1-z0; at = [(x0+x1)/2, 0, (z0+z1)/2]
    body = ck.brickwork(w, h, d, c, y=y, course=course, length=length, joint=.022, depth=.022, sides=True, proud=0)
    rel = [(x-at[0], yy, z-at[2], ww, hh, a) for x, yy, z, ww, hh, a in holes]
    return grp(n, [*body, B("hollow", -w/2+t, w/2-t, y+.12, h+1, -d/2+t, d/2-t, c, mode="sub"), *openings("o", rel, c)], at=at)

@design("buildings/farm_tower")
def _():
    hh = 5.0
    hol = [(-3.6, .1, 0, 1.1, 2.1, "z"), (-5.0, 1.2, 0, .6, .8, "z"), (-1.6, 1.2, 0, .7, .8, "z"), *[(x, 3.3, 0, .6, .8, "z") for x in (-5.0, -3.3, -1.6, 0)], *[(x, 3.3, -3.6, .6, .8, "z") for x in (-4.4, -1.6)], (-6, 3.3, -1.8, .7, .8, "x"), (-6, 1.3, -1.8, .6, .7, "x")]
    house = shell("House", -6, 1.05, -3.6, 0, hh, hol)
    tw = shell("Tower", 1.0, 4.4, -3.8, -.4, 9.0, [*[(x, 7.6, -.4, .55, .75, "z") for x in (1.95, 3.45)], *[(x, 7.6, -3.8, .55, .75, "z") for x in (1.95, 3.45)], *[(4.4, 7.6, z, .55, .75, "x") for z in (-2.85, -1.35)], *[(1.0, 7.6, z, .55, .75, "x") for z in (-2.85, -1.35)], (2.7, 5.6, -.4, .3, .85, "z"), (4.4, 4.0, -2.1, .3, .85, "x")])
    string = grp("String", [B("band", .9, 4.5, 6.95, 7.15, -3.9, -.3, STONE), B("in", 1.45, 3.95, 6, 8, -3.35, -.85, STONE, mode="sub")])
    wing = shell("Wing", 2.6, 6.4, -.45, 3.0, 2.9, [(6.4, 1.2, 1.5, .6, .7, "x"), (2.6, .1, 1.2, .9, 2.0, "x"), (4.5, 1.2, 3.0, .6, .7, "z")])
    yard = grp("Yard_wall", [walls("front", 8.6, 1.9, .4, STONE, course=.38, length=.8, at=[-1.7, 0, 3.0], extra=[cut("gate", -.5, .7, 0, 1.75, -1, 1, STONE)]),
                             walls("left", 3.0, 1.9, .4, STONE, course=.38, length=.8, rotate=[0, 90, 0], at=[-5.8, 0, 1.45]),
                             B("cap", -6.05, -2.2, 1.88, 2.02, 2.73, 3.27, STONE), B("cap2", -.95, 2.65, 1.88, 2.02, 2.73, 3.27, STONE), B("cap3", -6.07, -5.53, 1.88, 2.02, -.05, 2.8, STONE)])
    gatehood = grp("Gate_hood", [B("lintel", -2.4, -.8, 1.95, 2.2, 2.72, 3.28, WOOD), grp("tiles", [slope("t", 2.0, .45, .28, pitch=.4, row=.27, mirror="z")], at=[-1.6, 2.2, 3.0])])
    sills = grp("Sills", [*[sill(f"s{i}", x, 3.3, .03, .6, .8) for i, x in enumerate((-5.0, -3.3, -1.6, 0))], sill("door", -3.6, .15, .03, 1.1, 2.1)])
    g1 = grp("Gables", [gable("g", .45, 1.8, 1.25, STONE, at=[-5.78, hh-.05, -1.8])])
    g2 = grp("Wing_gables", [gable("g", .45, 1.9, .9, STONE, at=[4.5, 2.85, 2.78], axis="x")])
    r1 = grp("House_roof", [roof2("r", 7.45, 2.25, 1.5, hh-.12, -1.8, at=[-2.68, 0, 0], pitch=.5)])
    r2 = grp("Wing_roof", [roof2("r", 3.75, 2.2, 1.04, 2.77, 1.42, at=[4.5, 0, 0], turn=90, pitch=.47)])
    r3 = pyramid_roof("Tower_roof", 2.05, 1.5, 8.98, at=[2.7, 0, -2.1])
    chimney = grp("Chimney", [B("stack", -5.2, -4.65, 5.3, 7.0, -2.75, -2.2, STONE), cut("flue", -5.07, -4.78, 6.6, 7.2, -2.62, -2.33, STONE), B("cap", -5.28, -4.57, 6.82, 6.94, -2.83, -2.12, STONE)])
    l1, p1 = doors(("door", -4.15, -3.05, .12, 2.2, -.22))
    l2, p2 = doors(("gate", -2.2, -1.0, .02, 1.75, 3.0))
    return dict(about="A fortified Greek farmhouse: a two-storey stone house with a tiled gable roof and chimney, a square watch tower with windows under a pyramid roof, a low wing, and a walled yard with a roofed gate. Hollow, with real openings; the house door and the gate open.",
                is_="farmhouse", aka=["farm", "tower house", "country house", "villa", "homestead"], layers=[("Stone", [house, tw, string, wing, yard, sills, g1, g2, chimney]), ("Wood_hood", [gatehood["children"][0]]), ("Terracotta", [r1, r2, r3, gatehood["children"][1]]), *l1, *l2], parts={**p1, **p2},
                mats={"Wood_hood": {"material": "lumber"}}, setting=("home", "farm"))

@design("walls/wall_city_greek")
def _():
    c = STONE; t = 1.4
    body = walls("Body", 3, 3.72, t, c, course=.45, length=1.0)
    plinth = grp("Plinth", [B("foot", -1.5, 1.5, 0, .42, -t/2-.12, t/2+.12, c), box("joint", [0, .21, 0], [.018, .5, 2], STONE_D, mode="seam", blend=.016, repeat=lin(2, sx=1.0)), box("top", [0, .42, 0], [4, .02, 2], STONE_D, mode="seam", blend=.016)])
    corbels = grp("Corbels", [box("corbel", [0, 3.56, t/2+.08], [.22, .28, .2], c, repeat=lin(6, sx=.5))], mirror="z")
    deck = grp("Walkway", [B("slab", -1.5, 1.5, 3.68, 4.0, -t/2-.24, t/2+.24, c), box("flags", [0, 4.0, 0], [.018, .06, 1.7], STONE_D, mode="seam", blend=.016, repeat=lin(3, sx=1.0)), box("kerb", [0, 3.82, .94], [4, .018, .05], STONE_D, mode="seam", blend=.014, mirror="z")])
    para = grp("Parapet", [B("low", -1.5, 1.5, 3.98, 4.42, t/2-.06, t/2+.24, c), box("merlon", [0, 4.64, t/2+.09], [.56, .48, .3], c, repeat=lin(3, sx=1.0)), box("cap", [0, 4.89, t/2+.09], [.64, .1, .38], c, repeat=lin(3, sx=1.0))], mirror="z")
    return dict(about="A length of city wall 3 m long and 4 m to its walkway: squared blocks on a projecting plinth, a row of stone corbels carrying a wider walkway, a parapet with three merlons on each side, spaced so that copies keep the rhythm. Ends flat at +-1.5 m.",
                is_="wall", aka=["city wall", "rampart", "battlements", "fortification", "defensive wall"], layers=[("Stone", [body, plinth, corbels, deck, para])], sockets=a1.ENDS, setting=("town", "castle"))

@design("buildings/tower_square_greek")
def _():
    c = STONE; a, H = 2.1, 8.3
    hol = []
    for u in (-1.1, 0, 1.1):
        hol += [(u, 6.55, a, .55, .85, "z"), (u, 6.55, -a, .55, .85, "z"), (a, 6.55, u, .55, .85, "x"), (-a, 6.55, u, .55, .85, "x")]
    hol += [(0, .15, a, 1.0, 2.05, "z"), (0, 4.0, a, .2, .8, "z"), (a, 2.6, 0, .2, .8, "x"), (-a, 4.0, 0, .2, .8, "x"), (0, 3.0, -a, .2, .8, "z")]
    body = shell("Body", -a, a, -a, a, H, hol, t=.55, course=.46, length=1.05)
    def band(n, y0, y1, o): return grp(n, [B("band", -a-o, a+o, y0, y1, -a-o, a+o, c), B("in", -a+.5, a-.5, y0-1, y1+1, -a+.5, a-.5, c, mode="sub"), *([cut("door", -.5, .5, 0, 2, 0, a+1, c)] if y0 == 0 else [])])
    bands = [band("Plinth", 0, .45, .16), band("String", 5.75, 5.98, .12), band("Eave", H-.14, H+.08, .2)]
    sills = grp("Sills", [grp(f"face{q}", [box("sill", [0, 6.49, a], [.75, .12, .1], c, repeat=lin(3, sx=1.1)), box("lintel", [0, 7.49, a-.01], [.75, .16, .1], c, repeat=lin(3, sx=1.1))], rotate=[0, q, 0]) for q in (0, 90, 180, 270)])
    fr = grp("Door_frame", [B("jamb", .5, .68, .1, 2.2, a-.05, a+.12, c, mirror="x"), B("lintel", -.85, .85, 2.2, 2.45, a-.05, a+.16, c), B("step", -.75, .75, 0, .16, a, a+.45, c)])
    ls, ps = doors(("door", -.5, .5, .15, 2.2, a-.3))
    return dict(about="A square watch tower: coursed stone on a plinth, hollow, a plank door, slit windows low down, a string course, three windows on each face of the top storey, and a tiled pyramid roof with hip rolls.",
                is_="tower", aka=["watchtower", "guard tower", "square tower", "defence tower", "keep"], layers=[("Stone", [body, *bands, sills, fr]), ("Terracotta", [pyramid_roof("Roof", a+.5, 1.75, H+.06)]), *ls], parts=ps, setting=("town", "castle"))

@design("buildings/tower_round_greek")
def _():
    c = STONE; H = 7.3; R = lambda y: 2.75-.38*y/H
    wall = [lathe("shaft", [0, H/2, 0], [[round(R(y), 3), round(y-H/2, 3)] for y in (0, H*.25, H*.5, H*.75, H)], c)]
    wall.append(cyl("beds", [0, 3.9, 0], 3.2, .022, STONE_D, mode="seam", blend=.022, repeat=lin(ny=14, sy=.46)))
    for k in range(15):
        wall.append(grp(f"heads{k}", [box("head", [0, .45+.46*k+.22, 0], [.022, .46, 5.9], STONE_D, repeat=rad(9, 0))], rotate=[0, (k % 2)*10+3, 0], mode="seam", blend=.018))
    wall += [cyl("hollow", [0, H/2+.4, 0], 1.85, H, STONE_D, mode="sub"), cut("door", -.5, .5, .1, 2.15, .5, 3.5, c),
             *[grp(f"slit{i}", [box("slit", [0, y, 2.2], [.2, .8, 1.4], STONE_D)], rotate=[0, a, 0], mode="sub") for i, (a, y) in enumerate(((-45, 3.0), (45, 4.6), (135, 3.4), (-135, 5.4), (0, 5.6), (90, 2.2)))]]
    plinth = grp("Plinth", [ck.turned("foot", [("f", .4, 2.95), ("o", .12, 2.9, 2.76)], c), cyl("in", [0, .5, 0], 1.85, 2, c, mode="sub"), cut("door", -.5, .5, .1, 2, .5, 3.5, c)])
    top = grp("Parapet", [ck.turned("corbel", [("o", .28, 2.36, 2.72), ("f", .12, 2.76)], c, at=[0, H-.3, 0]), cyl("ring", [0, H+.42, 0], 2.7, .65, c), cyl("in", [0, H+.75, 0], 2.3, 1.3, STONE_D, mode="sub"),
                          grp("crenels", [box("gap", [0, H+.75, 2.5], [.6, .65, 1.0], STONE_D)], repeat=rad(11, 0), mode="sub"), box("joints", [0, H+.3, 0], [.02, .35, 6], STONE_D, mode="seam", blend=.016, repeat=rad(14, 0))])
    deck = cyl("deck", [0, H+.02, 0], 2.35, .2, c)
    fr = grp("Door_frame", [B("jamb", .5, .68, .1, 2.15, 2.45, 2.82, c, mirror="x"), B("lintel", -.8, .8, 2.15, 2.42, 2.3, 2.83, c), B("step", -.7, .7, 0, .14, 2.6, 3.15, c)])
    ls, ps = doors(("door", -.5, .5, .1, 2.15, 2.5))
    return dict(about="A round watch tower: a battered drum of coursed stone on a spreading foot, hollow, a plank door, slit windows at different heights, a corbelled top with a walkway and eleven merlons.",
                is_="tower", aka=["watchtower", "round tower", "turret", "bastion", "guard tower"], layers=[("Stone", [grp("Wall", wall), plinth, top, deck, fr]), *ls], parts=ps, setting=("town", "castle"))


# ---------------------------------------------------------------- bridge, ship shed, water, quay
@design("bridges/bridge_greek")
def _():
    c = STONE; X, he, hc, xf = 4.5, 1.05, 2.55, 1.1
    def mirrored(n, z0, z1, up, col):     # the mirror keeps +x, so build the rising side there
        return grp(n, [wedge("slope", xf-.01, X, hc+up, he+up, z0, z1, col), B("flat", 0, xf, 0, hc+up, z0, z1, col)], mirror="x")
    arch = [B(f"corbel{k}", -w, w, -.2 if not k else k*.21, (k+1)*.21, -3, 3, STONE_D, mode="sub") for k, w in ((k, 2.35*(1-(k/10)**1.9)) for k in range(10))]
    k_, h_, s_ = _bond("face", 2*X, hc+.6, 0, .42, .95, 1.4, .018, .022, STONE_D, "z")
    sides = mirrored("Walls", 1.1, 1.4, .55, c)
    sides = grp("Side", [sides, grp("joints", k_, mode="sub"), *arch], )
    side2 = grp("Other_side", [mirrored("Walls", -1.4, -1.1, .55, c), grp("joints", k_, mode="sub"), *arch])
    deck = grp("Deck", [mirrored("body", -1.12, 1.12, 0, SEAT), box("paving", [0, 2.0, 0], [.022, 2.4, 2.4], SEAT_D, mode="seam", blend=.022, repeat=lin(19, sx=.46)), box("mid", [0, 2.0, 0], [10, 2.4, .018], SEAT_D, mode="seam", blend=.016), *arch])
    cope = grp("Coping", [grp("run", [box("slope", [(X+xf)/2, (hc+he)/2+.6, 1.25], [math.hypot(X-xf, hc-he)+.05, .13, .4], SEAT, rotate=[0, 0, -math.degrees(math.atan2(hc-he, X-xf))]), B("flat", 0, xf, hc+.54, hc+.67, 1.05, 1.45, SEAT)], mirror="xz")])
    posts = grp("Posts", [B("post", X-.34, X+.04, 0, he+.95, 1.04, 1.46, c), B("cap", X-.39, X+.09, he+.93, he+1.07, .99, 1.51, SEAT)], mirror="xz")
    return dict(about="A humped stone bridge: a corbelled pointed arch, each course stepping further in, block side walls rising as parapets with a coping, a paved deck that climbs to a level crown, and four end posts.",
                is_="bridge", aka=["stone bridge", "arch bridge", "humpback bridge", "footbridge", "crossing"], layers=[("Stone", [sides, side2, deck, cope, posts])], setting=("town",))

@design("buildings/shipshed")
def _():
    X, Z = 2.25, 4.0; zs = (-3.7, -1.25, 1.25, 3.7); yt = 3.3
    slope = math.degrees(math.atan2(.75, 8))
    slip = grp("Slipway", [grp("floor", [wedge("f", -Z, Z, .95, .2, -X, X, STONE)], rotate=[0, -90, 0]), box("joints", [0, .6, 0], [6, 1.6, .02], STONE_D, mode="seam", blend=.018, repeat=lin(nz=9, sz=.85))])
    plinth = half_at("Plinths", X, walls("w", .7, 1.15, 2*Z, STONE, course=.38, length=.35, sides=True, extra=[]))
    piers = half_at("Piers", X, grp("row", [grp("pier", [B("shaft", -.25, .25, 1.1, yt, -.25, .25, STONE), B("cap", -.32, .32, yt-.2, yt, -.32, .32, STONE), box("bed", [0, 2.2, 0], [1, .02, 1], STONE_D, mode="seam", blend=.016)], at=[0, 0, z]) for z in zs]))
    keel = grp("Runners", [box("runner", [.75, .62, 0], [.24, .2, 8.0], WOOD_D, rotate=[slope, 0, 0], mirror="x"),
                           grp("sleepers", [box("sleeper", [0, .58, 0], [2.3, .14, .22], WOOD, repeat=lin(nz=7, sz=1.15))], rotate=[slope, 0, 0])])
    plates = half_at("Wall_plates", X, B("plate", -.16, .16, yt, yt+.22, -Z, Z, WOOD))
    a = math.degrees(math.atan2(1.15, X)); l = math.hypot(1.15, X)
    truss = grp("truss", [B("tie", -X, X, yt+.02, yt+.2, -.1, .1, WOOD), grp("raft", [box("r", [0, 0, 0], [l, .18, .16], WOOD)], at=[X/2, yt+.2+.575-.05, 0], rotate=[0, 0, -a], mirror="x"),
                          B("king", -.09, .09, yt+.1, yt+1.32, -.09, .09, WOOD), grp("struts", [box("s", [.55, yt+.55, 0], [1.15, .12, .12], WOOD, rotate=[0, 0, 36])], mirror="x")])
    trusses = grp("Trusses", [*[grp(f"t{i}", [truss], at=[0, 0, z]) for i, z in enumerate(zs)], B("ridge_beam", -.09, .09, yt+1.2, yt+1.4, -Z, Z, WOOD),
                              box("purlin", [X/2, yt+.82, 0], [.14, .14, 2*Z], WOOD, mirror="x")])
    roof = roof2("Roof", 2*Z, X, 1.15, yt+.27, 0, turn=90, pitch=.5)
    return dict(about="One bay of a ship shed: a stone slipway sloping down to the front with timber runners and sleepers, low block walls and stone piers cut down the middle at both sides, timber wall plates and king-post trusses, and an open-sided tiled roof. Repeats sideways every 4.5 m.",
                is_="shed", aka=["ship shed", "boathouse", "slipway", "dockyard shed", "neosoikos"], layers=[("Stone", [slip, plinth, piers]), ("Wood", [keel, plates, trusses]), ("Terracotta", [roof])], setting=("harbour",))

@design("town/cistern")
def _():
    c = STONE; X, Z, H = 3.0, 1.9, 2.4
    tank = grp("Tank", [*ck.brickwork(2*X, H, 2*Z, c, course=.48, length=1.0, joint=.022, depth=.022, sides=True, proud=0), B("hollow", -X+.55, X-.55, .3, H+1, -Z+.55, Z-.55, STONE_D, mode="sub")])
    cope = grp("Coping", [B("o", -X-.08, X+.08, H-.02, H+.2, -Z-.08, Z+.08, SEAT), B("i", -X+.5, X-.5, 0, 4, -Z+.5, Z-.5, SEAT_D, mode="sub"),
                          box("joints", [0, H+.2, 0], [.018, .1, 5], SEAT_D, mode="seam", blend=.016, repeat=lin(6, sx=1.0)), box("joints_z", [0, H+.2, 0], [7, .1, .018], SEAT_D, mode="seam", blend=.016, repeat=lin(nz=3, sz=1.0))])
    n = 11; rise = (H+.2)/n; tr = .34
    stair = grp("Stair", [*[B(f"step{i}", -2.1+i*tr, -2.1+(i+1)*tr+.01, 0, (i+1)*rise, Z-.02, Z+.75, SEAT if i % 2 else GM) for i in range(n)], B("landing", -2.1+n*tr, X+.08, 0, H+.2, Z-.02, Z+.75, SEAT), B("foot", -2.9, -2.09, 0, .14, Z, Z+.95, SEAT)])
    inner = grp("Inner_stair", [B(f"step{i}", -X+.53, -X+.53+.32*(7-i), .3, .3+.28*(i+1), -Z+.53, -Z+1.2, STONE) for i in range(7)])
    spout = grp("Inlet", [B("block", X-.6, X+.05, H+.18, H+.55, -.35, .35, SEAT), cut("channel", X-1, X+1, H+.34, H+.7, -.13, .13, SEAT), B("lip", X-.95, X-.55, H+.2, H+.34, -.16, .16, SEAT), cut("groove", X-1.1, X-.5, H+.28, H+.4, -.08, .08, SEAT)])
    return dict(about="An open cistern: a thick-walled stone tank with a jointed coping, a stair climbing its front face to a landing, a second stair going down inside, and a stone inlet channel on one end. Empty; water sockets for the pool and the inlet.",
                is_="cistern", aka=["water tank", "reservoir", "pool", "water basin", "tank with stairs"], layers=[("Stone", [tank, cope, stair, inner, spout])],
                sockets={"pool": {"for": "water", "at": [0, 1.9, 0], "size": 2.6}, "inlet": {"for": "water", "at": [X-.95, H+.3, 0], "dir": [-1, 0, 0], "size": .16}}, setting=("town",))

@design("town/quay")
def _():
    c = STONE
    body = walls("Body", 6, 1.3, 2.9, c, course=.43, length=1.2)
    top = grp("Paving", [B("slab", -3, 3, 1.28, 1.5, -1.5, 1.5, SEAT), box("x", [0, 1.5, 0], [.022, .08, 4], SEAT_D, mode="seam", blend=.022, repeat=lin(5, sx=1.0)), box("z", [0, 1.5, -.05], [7, .08, .022], SEAT_D, mode="seam", blend=.022, repeat=lin(nz=3, sz=.95)),
                         box("kerb_line", [0, 1.5, 1.05], [7, .08, .03], SEAT_D, mode="seam", blend=.03)])
    lip = B("lip", -3, 3, 1.26, 1.42, 1.4, 1.58, SEAT)
    foot = B("foot", -3, 3, 0, .2, -1.55, 1.6, c)
    post = grp("post", [lathe("bollard", [0, 1.85, 0], [[.17, -.42], [.15, -.1], [.13, .2], [.19, .28], [.18, .36], [.08, .42]], WOOD), cyl("wear", [0, 1.93, 0], .136, .1, WOOD_D, mode="seam", blend=.02)], at=[0, 0, 1.0])
    posts = grp("Posts", [grp("p", [post], at=[1.5, 0, 0])], mirror="x")
    return dict(about="A length of stone quay 6 m long: coursed blocks on a footing, big paving slabs with a projecting edge to the water at the front, and two turned timber mooring posts. Ends cut flat at +-3 m so that it repeats.",
                is_="quay", aka=["dock", "wharf", "pier", "harbor wall", "jetty"], layers=[("Stone", [body, top, lip, foot]), ("Wood", [posts])], setting=("harbour",))

@design("town/aqueduct_greek")
def _():
    c = STONE; H = 2.75
    pil = grp("pillar", [walls("shaft", .7, H-.25, .75, c, course=.5, length=.7, sides=True), B("foot", -.45, .45, 0, .25, -.48, .48, c), B("cap", -.5, .5, H-.27, H, -.5, .5, SEAT)])
    pillars = half_at("Pillars", 1.5, pil)
    lintel = grp("Lintel", [B("beam", -1.5, 1.5, H-.005, H+.34, -.4, .4, SEAT), box("fascia", [0, H+.22, 0], [4, .022, 1.2], SEAT_D, mode="seam", blend=.018), box("joint", [0, H+.17, 0], [.018, .5, 1.2], SEAT_D, mode="seam", blend=.016)])
    bed = grp("Channel", [B("trough", -1.5, 1.5, H+.33, H+.6, -.36, .36, c), cyl("seat", [0, H+.66, 0], .2, 3.2, STONE_D, axis="x", mode="sub"), box("joints", [0, H+.46, 0], [.018, .4, 1], STONE_D, mode="seam", blend=.016, repeat=lin(2, sx=1.0))])
    y = H+.66
    pipe = grp("Pipe", [cyl("barrel", [0, y, 0], .18, 3, CLAY, axis="x"), grp("collars", [cyl("collar", [0, y, 0], .225, .13, CLAY_L, axis="x", round=.2, repeat=lin(4, sx=.75))]),
                        cyl("bore", [0, y, 0], .125, 3.4, CLAY_D, axis="x", mode="sub")])
    return dict(about="One bay of a low aqueduct: two stone pillars, each cut down the middle at the bay's ends, a stone lintel from one to the other, a bedding trough and on it a clay water pipe in socketed lengths. Repeats every 3 m.",
                is_="aqueduct", aka=["water channel", "water pipe", "conduit", "pipeline", "water bridge"], layers=[("Stone", [pillars, lintel, bed]), ("Clay", [pipe])],
                sockets={"outflow": {"for": "water", "at": [1.5, y, 0], "dir": [1, 0, 0], "size": .25}}, setting=("town",))

@design("town/fountain_house")
def _():
    f, H = .3, 3.3; zf = 1.35
    floor = grp("Floor", [B("low", -3.35, 3.35, 0, .15, -1.9, 2.1, GM), B("top", -3.2, 3.2, .145, f, -1.8, 1.9, GM), box("joints", [0, f, .4], [.014, .06, 3], GM_D, mode="seam", blend=.014, repeat=lin(6, sx=1.0))])
    back = walls("Back", 6.0, H+.8, .5, GM, y=f, course=.5, length=1.2, at=[0, 0, -1.45])
    side = walls("Sides", 2.95, H, .45, GM, y=f, course=.5, length=1.0, rotate=[0, 90, 0])
    sides = grp("Side_walls", [grp("s", [side], at=[2.775, 0, -.05])], mirror="x")
    anta = grp("Antae", [B("pier", 2.49, 3.06, f, f+H, zf-.05, zf+.25, GM), B("cap", 2.44, 3.11, f+H-.22, f+H, zf-.1, zf+.32, GM)], mirror="x")
    cols = grp("Columns", [dcol("column", H, .25, .19, at=[.95, f, zf])], mirror="x")
    trough = grp("Trough", [B("basin", -2.55, 2.55, f, f+.8, -1.25, -.35, GM), B("rim", -2.55, 2.55, f+.72, f+.86, -1.25, -.28, GM), cut("hollow", -2.4, 2.4, f+.2, f+1.2, -1.15, -.46, GM),
                            grp("panels", [box("p", [0, f+.4, -.35], [1.4, .42, .1], BLUE, repeat=lin(3, sx=1.7))], mode="sub")])
    lions = grp("Lion_spouts", [grp(f"spout{i}", [box("plaque", [0, 0, .02], [.56, .56, .06], RED), a1.lion_head("lion", GM, at=[0, 0, .04], s=1.45)], at=[x, f+1.6, -1.2]) for i, x in enumerate((-1.6, 0, 1.6))])
    gab = gable("Pediment", .4, 3.12, .9, GM, at=[0, f+H+.82, zf], axis="x")
    tymp = B("tympanum_sink", -.6, .6, f+H+.98, f+H+1.3, zf+.15, zf+.4, BLUE, mode="sub")
    back_gab = gable("Back_gable", .4, 3.12, .9, GM, at=[0, f+H+.77, -1.45], axis="x")
    roof = roof2("Roof", 3.75, 3.4, 1.02, f+H+.8, .0, turn=90, pitch=.47, antefix=True)
    acro = a1.acro_palmette("Acroterion", .55, at=[0, f+H+1.9, 1.75], scrolls=False)
    sockets = {f"spout_{i+1}": {"for": "water", "at": [x, round(f+1.6-.08*1.45, 3), round(-1.16+.2*1.45, 3)], "dir": [0, -.6, .8], "size": .09} for i, x in enumerate((-1.6, 0, 1.6))}
    sockets["trough"] = {"for": "water", "at": [0, f+.62, -.8], "size": .65}
    return dict(about="A fountain house: a two-step floor, a block back wall with three carved lion-head spouts on red panels over a long stone trough, side walls ending in antae, two fluted Doric columns, a painted entablature, a pediment and a tiled roof. Dry: water sockets at the spouts and in the trough.",
                is_="fountain", aka=["fountain house", "spring house", "well house", "lion fountain", "water house"], layers=[("Marble", [floor, back, sides, anta, cols, trough, lions, entab("Entablature", 6.2, f+H, zf, .27, s=.83), grp("Gable_front", [gab, tymp]), back_gab, acro]), ("Terracotta", [roof])], sockets=sockets, setting=("town", "temple"))


# ---------------------------------------------------------------- caryatid
@design("orders/caryatid")
def _():
    from people import Person
    c, d = "#ded8ca", "#a39d8d"; yp = .16
    P = Person(H=2.25, sex="f", build=1.12, head_size=1.04, pelvis=dict(at=(.03, 0), drop=.008, rot=(0, 0, 4)), chest=(-1, 0, -3), head=(0, 0, 0),
               feet=dict(L=dict(at=(.115, 0), yaw=4), R=dict(at=(-.16, .15), yaw=-14, heel=6)), knees=dict(R=(-.1, 0, 1), L=(0, 0, 1)),
               hands=dict(L=dict(at=(.335, 1.04, .03), fwd=(.04, -1, .08), palm=(-1, 0, 0), pose="rest"), R=dict(at=(-.325, 1.05, .08), fwd=(.04, -1, .14), palm=(1, 0, 0), pose="rest")),
               elbows=dict(L=(.5, 0, -1), R=(-.5, 0, -1)))
    P.report(); k = P.k; w = P.J["waist"]
    dress = h1.gown(P, c, d, hem=.0, a=.215, b=.18, ease=.3, folds=22, x=.015, z=.01, neck=3, r=(.010, .024), waist=(.146, .115), press=True, seed=2)
    arms = [P.arm_tube(s).shape("arm"+s, c, .02) for s in "LR"]
    face = h1.stone_face(P, c, d)
    hair = h1.woman_hair(P, c, d)
    locks = P.headgrp("Locks", [spl(f"lock{i}", [(.27-.03*i, .42, -.16+.06*i, .075), (.33-.02*i, .14, -.14+.07*i, .085), (.38-.03*i, -.12, -.06+.08*i, .08), (.42-.05*i, -.34, .06+.08*i, .045)], c, .02, mirror="x") for i in range(2)] +
                              [spl("fall", [(0, .45, -.55, .2), (0, .05, -.46, .22), (0, -.35, -.34, .16)], c, .06)])
    top = P.on("head", (0, .93, -.07)); ty = float(top[1])
    cap = grp("Capital", [cyl("pad", [0, .02, 0], .175, .07, c, round=.8),
                          ck.turned("basket", [("r", .04, .19), ("h", .06, .185, .17), ("o", .1, .17, .245), ("r", .03, .265)], c, at=[0, .045, 0]),
                          grp("eggs", [ball("egg", [0, .175, 0], [.06, .1, .06], c, repeat=rad(18, .215))]),
                          box("abacus", [0, .32, 0], [.56, .09, .56], c, round=.04), box("abacus_top", [0, .385, 0], [.62, .05, .62], c)], at=[float(top[0]), ty+yp-.03, float(top[2])])
    feet = [*P.foot("L", c), *P.foot("R", c)]
    fig = grp("Figure", [grp("Body", [*P.neck(c), *arms, *P.hand("L", c), *P.hand("R", c)]), *feet, *dress, *face, hair, locks], at=[0, yp-.004, 0])
    pl = grp("Plinth", [B("block", -.4, .4, 0, yp, -.32, .34, c), box("line", [0, yp*.55, 0], [1, .014, 1], d, mode="seam", blend=.008)])
    return dict(about="A caryatid: a calm woman carved as a column, facing front, weight on her left leg and the right knee forward under a long belted chiton whose straight folds fall like flutes; waved hair with thick locks on the shoulders to strengthen the neck, and on her head a cushion, a basket capital with a ring of eggs and a square abacus. On a low plinth.",
                is_="caryatid", aka=["column figure", "woman column", "statue column", "pillar statue", "maiden"], layers=[("Marble", [pl, fig, cap])], depicts="woman", setting=("temple",))


# ---------------------------------------------------------------- scroll bracket
def along(pts):
    """A curve in (y, z): t 0..1 -> point and outward normal (toward +z)."""
    import numpy as np
    p = np.array(pts, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; s /= s[-1]
    def f(t):
        g = lambda u: np.array([np.interp(u, s, p[:, 0]), np.interp(u, s, p[:, 1])]); d = g(min(1, t+.03))-g(max(0, t-.03)); d /= np.linalg.norm(d)
        n = np.array([d[1], -d[0]]); n = n if n[1] >= 0 else -n; q = g(t); return q, n
    return f

@design("carvings/bracket_scroll")
def _():
    c, d = GM, GM_D; w = .26
    body = grp("body", [box("web", [0, .35, .085], [w, .46, .17], c), cyl("belly", [0, .53, .175], .145, w, c, axis="x"), cyl("toe", [0, .125, .125], .088, w, c, axis="x"),
                        cyl("hollow", [0, .275, .345], .215, 1, c, axis="x", mode="sub"), box("block", [0, .62, .11], [w, .10, .22], c)])
    def coil(n_, cy, cz, R, turns): return spl(n_, [(w/2, cy+y, cz+x, R*.11*(1-.45*i/20)) for i, (x, y) in enumerate(ck.spiral(R*.84, R*.14, turns, step=30))], c, mirror="x")
    edge = spl("edge", [(w/2, y, z, .014) for z, y in ((.175, .655), (.265, .615), (.300, .53), (.265, .45), (.175, .40), (.135, .30), (.150, .22), (.205, .15), (.19, .075), (.125, .045))], c, mirror="x")
    F = along([(.655, .235), (.62, .29), (.55, .318), (.48, .305), (.42, .23), (.36, .165), (.29, .14), (.22, .15), (.17, .19), (.14, .218), (.115, .215)])
    def P(t, x, lift, r): q, n = F(min(1, max(0, t))); return (x, float(q[0]+n[0]*lift), float(q[1]+n[1]*lift), r)
    wid = lambda t: float(.118*min(1, .55+2.2*t)*(1 if t < .55 else 1-.62*(t-.55)/.45))
    ts = [i/10 for i in range(11)]
    kids = [spl(f"web{i}", [P(t, wid(t)*u, -.004, .026) for t in ts], c, mirror="x", blend=.025) for i, u in enumerate((.15, .48, .76))]
    # scalloped edge: fat lobes that leave the midrib low and sweep up and out, a narrow curved vein cut into each
    for i, t in enumerate((.06, .19, .32, .45, .58, .71, .83)):
        W = wid(t)+.008; path = [(t+.15, .012, .012, .020), (t+.09, W*.50, .018, .030), (t+.02, W*.90, .020, .032), (t-.035, W*1.08, .024, .012)]
        kids.append(spl(f"lobe{i}", [P(u, x, l, r) for u, x, l, r in path], c, mirror="x", blend=.010))
        kids.append(spl(f"vein{i}", [P(u, x, l+r*1.0, .0105) for u, x, l, r in path[:3]], d, mirror="x", mode="sub", blend=.004))
    kids.append(spl("tip", [P(.86, 0, .008, .040), P(.95, 0, .020, .036), P(1.0, 0, .042, .024), P(.965, 0, .064, .011)], c, blend=.012))
    kids.append(spl("midrib", [P(t, 0, .028, .016-.008*t) for t in ts[:-1]], c, blend=.004))
    s = [box("slab", [0, .345, .022], [.34, .69, .044], c), body, edge, coil("coil_up", .53, .175, .12, 2.1), coil("coil_low", .125, .125, .07, 1.7),
         cyl("eye_up", [0, .53, .175], .020, w+.035, c, axis="x", round=.4), cyl("eye_low", [0, .125, .125], .014, w+.03, c, axis="x", round=.4),
         ck.square("cap", .17, [("f", .018, 0), ("o", .035, .004, .028), ("f", .032, .032)], c, b=.16, at=[0, .668, .178]), grp("Leaf", kids)]
    return dict(about="A scroll bracket: a thin back slab, an S-shaped console with a large coil above and a small one below on both cheeks, one full acanthus leaf lying along the whole S down its front, six pairs of grooved lobes and a curled tip, a moulded cap. Back flat on z = 0.",
                is_="bracket", aka=["ancon", "corbel", "console", "scroll bracket", "shelf support"], layers=[("Marble", [grp("Bracket", s)])], mount="wall", setting=("temple", "town"))


# ---------------------------------------------------------------- the Roman rider
def make_rider(c, d):
    """The seated man, in the horse's coordinates (the back is near y 1.40 at z .05)."""
    import numpy as np
    from people import Person, Coat, hair_cap, V
    seat = 1.55
    kw = dict(H=1.70, sex="m", build=1.08, head_size=1.08, chest=(3, -6, 0), head=(3, 14, 0))
    probe = Person(**kw); drop = float(probe.J["hipL"][1])-seat
    P = Person(**kw, pelvis=dict(at=(0, .02), drop=drop),
               feet=dict(L=dict(ankle=(.385, .84, .24), yaw=12, heel=-6), R=dict(ankle=(-.385, .84, .24), yaw=-12, heel=-6)), knees=dict(L=(.9, .35, 1), R=(-.9, .35, 1)),
               hands=dict(R=dict(at=(-.50, 2.08, .52), fwd=(-.15, .12, 1), palm=(.1, -1, 0), pose="flat"), L=dict(at=(.10, 1.66, .40), fwd=(-.5, -.1, .85), palm=(-1, 0, 0), pose="fist")),
               elbows=dict(R=(-1, -.6, -.2), L=(1, -.3, -.6)))
    P.report(); k = P.k; o, Mc = P.chest_
    torso = grp("Cuirass", P.torso(c, grow=.012))
    legs = [P.leg(s, c) for s in "LR"]; arms = [P.arm(s, c) for s in "LR"]
    flat = lambda xs: [y for x in xs for y in (x if isinstance(x, list) else [x])]
    shoes = [*P.foot("L", c), *P.foot("R", c)]
    boots = [P.leg_tube(s).ring("boot"+s, u, .016, c, lift=.004) for s in "LR" for u in (.80, .86)]
    sleeves = [spl("sleeve"+s, [(*P.arm_tube(s).at(u)[:3], P.arm_tube(s).at(u)[3]+e) for u, e in ((.0, .022), (.18, .024), (.33, .022))], c) for s in "LR"]
    hems = [P.arm_tube(s).ring("hem"+s, .34, .012, c, lift=.02, m=8) for s in "LR"]
    w = P.J["waist"]; C = Coat([torso["children"][0]] if "children" in torso else torso, (w[0], w[2]))
    belt = [spl("belt", [(float(w[0]+.162*k*math.sin(math.radians(a))), float(w[1]+.01), float(w[2]+.135*k*math.cos(math.radians(a))), .024) for a in range(0, 361, 30)], c)]
    lappets = [spl(f"lappet{i}", [(float(w[0]+.155*math.sin(a)), float(w[1]), float(w[2]+.13*math.cos(a)), .030), (float(w[0]+.24*math.sin(a)), float(w[1]-.10), float(w[2]+.21*math.cos(a)), .034), (float(w[0]+.29*math.sin(a)), float(w[1]-.20), float(w[2]+.25*math.cos(a)), .022)], c)
               for i, a in enumerate(np.radians(np.arange(-105, 106, 26)))]
    ridge = [spl("pec"+s, [(*P.on("chest", (x*m, y, z)), .013) for x, y, z in ((.012, .20, .128), (.085, .18, .128), (.145, .235, .095))], c, .012) for s, m in (("L", 1), ("R", -1))] + \
            [spl("midline", [(*P.on("chest", (0, y, z)), .007) for y, z in ((.19, .13), (.08, .122), (-.0, .112))], d, mode="sub", blend=.008)]
    edge = [spl("collar", [(*P.on("chest", (.075*math.sin(math.radians(q)), .352-.03*max(0, math.cos(math.radians(q))), .005+.085*math.cos(math.radians(q)))), .018) for q in range(0, 361, 40)], c)]
    for s_, m in (("L", 1), ("R", -1)):
        edge.append(spl("shoulder_strap"+s_, [(*P.on("chest", (x*m, y, z)), .022) for x, y, z in ((.085, .375, -.075), (.10, .385, .01), (.092, .29, .125), (.095, .22, .128))], c))
        edge += [P.arm_tube(s_).ring("armhole"+s_, .07, .017, c, lift=.028, m=9)]
        edge += [spl(f"flap{s_}{i}", [(*P.arm_tube(s_).on(u, az, .03)[0], .017) for u in (.07, .16, .25)], c) for i, az in enumerate((-60, -20, 20, 60))]
    face = P.face(c, lip=c, eye=c, dark=d, white=c, lips=1, brow=1, age=.35)
    hair = P.headgrp("Hair", hair_cap(c, d, grow=.05, strands=6, part=0, line=.80, back=.30), blend=.004)
    wreath = P.headgrp("Wreath", [spl("band", [(float(.355*math.sin(math.radians(a))), .76+.07*math.cos(math.radians(a)), float(-.075+.44*math.cos(math.radians(a))), .032) for a in range(0, 361, 30)], c)] +
                       [ball(f"leaf{i}", [float(.37*math.sin(math.radians(a))), .775+.07*math.cos(math.radians(a)), float(-.075+.45*math.cos(math.radians(a)))], [.085, .12, .085], c, rotate=[0, a, 35]) for i, a in enumerate((-105, -78, -52, -26, 26, 52, 78, 105))])
    A = lambda x, y, z: (*P.on("chest", (x, y, z)), )
    clasp = [ball("brooch", [float(v) for v in P.on("chest", (.135, .33, .095))], .062, c)]
    drape = [spl("over_shoulder", [(*A(.14, .32, .085), .03), (*A(.17, .39, .0), .045), (*A(.10, .37, -.10), .05), (*A(-.08, .36, -.10), .045), (*A(-.14, .37, -.01), .028)], c, .02)]
    folds = []
    for i, x in enumerate((-.16, -.08, 0, .08, .16)):
        s = A(x*.75, .33, -.11)
        pts = [(*s, .045), (*A(x, .10, -.17), .060), (x*1.35, seat+.12, -.27-.02*abs(i-2), .066), (x*1.55, seat-.04, -.46, .055), (x*1.75, seat-.20+.03*(i % 2), -.56, .024)]
        folds.append(spl(f"cloak{i}", pts, c, .05))
    cloak = grp("Cloak", [*folds, *drape], blend=.03)
    return [grp("Rider", [torso, *flat(legs), *flat(arms), *P.hand("L", c), *P.hand("R", c), *shoes, *boots, *sleeves, *hems, *belt, *lappets, *ridge, *edge, *face, hair, wreath, cloak, *clasp, *P.neck(c)])], P

def rider_design():
    import ro_a4, beasts as bs
    got = {}
    ro_a4.rider = lambda c, d: make_rider(c, d)[0]
    ro_a4.save = lambda path, **k: got.update(k)
    ro_a4.DESIGNS["statue_equestrian"]()
    (_, bronze), (_, ped) = got["layers"]
    group = bronze[0]["children"]; horse = group[0]; D = ro_a4.PATINA_D; C = ro_a4.PATINA
    body = bs.trunk([(1.10, .55, .20), (1.12, .30, .27), (1.10, .0, .295), (1.12, -.28, .285), (1.19, -.52, .25), (1.17, -.68, .16)], [(1.34, .42, .10), (1.30, .20, .085), (1.28, -.08, .09), (1.37, -.42, .115), (1.31, -.68, .08)], C, [(.90, .42, .10), (.87, .10, .12), (.92, -.22, .12)])
    chest = [x for x in horse["children"] if x.get("name") in ("neck", "throat", "breast")]
    F = bs.Hide(body); ax = bs.wrap([(0, 1.12, -.6), (0, 1.12, .7)])
    girth = bs.lay("girth", F, ax, [((.17+.6)/1.3, a) for a in range(0, 361, 15)], .030, .012, D)
    G2 = bs.Hide(body+chest)
    ray = lambda az, y: ((0, y, .25), (math.sin(math.radians(az)), 0, math.cos(math.radians(az))), 1)
    strap = bs.lay("breast_band", G2, ray, [(az, 1.13+.05*(1-math.cos(math.radians(az)))) for az in range(-105, 106, 15)], .028, .012, D)
    cloth = [x for x in group if x.get("name") == "Saddle_cloth"]
    reins = [x for x in group if x.get("name") in ("Head", "rein")]
    group[:] = [horse, *cloth, girth, strap, *reins, *make_rider(C, D)[0]]
    got["about"] = ("A bronze emperor on a walking horse on a moulded marble plinth. The horse is one blended body, a foreleg raised, with saddle cloth, a girth and a breast strap lying on its body, and reins. The rider sits astride, knees bent and legs down the flanks, "
                    "in a muscle cuirass with a belt and hanging lappets, a short-sleeved tunic, a cloak pinned at the shoulder and lying over the horse's back, a laurel on short hair, the right arm stretched forward, the left hand on the rein.")
    p = number("roman/props/statues/statue_equestrian")
    mats = got["mats"]; ls = [L(n, s, .4 if n in ("Bronze",) else .45, 1 if n == "Bronze" else 0) for n, s in got["layers"]]
    tags = {"schema": 1, "is": "statue", "aka": got["aka"], "style": ["classical"], "setting": ["town"], "mount": "ground", "depicts": "horse", "layers": {"Bronze": mats["Bronze"], "Marble": {"material": "marble", "finish": ["carved"]}}}
    p.write_text(json.dumps({"about": got["about"], "tags": tags, "layers": ls}, indent=1), encoding="utf-8"); print("roman/props/statues/statue_equestrian:"+p.stem)
DESIGNS["statue_equestrian"] = rider_design

if __name__ == "__main__":
    for k in sys.argv[1:] or DESIGNS: DESIGNS[k]()
