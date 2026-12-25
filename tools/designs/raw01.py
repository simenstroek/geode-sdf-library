"""Raw and basic materials, for making things from what lies about. python tools/designs/raw01.py [id ...] writes type.json and c01 of each.
All at real size. `stone` is a lump cut flat by many planes; `studs` sets smaller lumps in its skin."""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/"tools"))
from sdfkit import S, box, cyl, ball, grp, lin, rad, lathe, L
R = lambda p: [round(float(x), 5) for x in p]
def shade(c, f): return "#"+"".join(f"{min(255, round(int(c[i:i+2], 16)*f)):02x}" for i in (1, 3, 5))
def stone(n, at, d, c, seed=1, flats=4, **k):
    """A lump of size d (x, y, z), its base cut at y 0: a few turned boxes that all have to agree make worn facets."""
    g = np.random.default_rng(seed); d = np.array(d, float)
    kids = [box("a", [0, 0, 0], R(d), c, round=.10)]
    for i in range(flats):
        kids.append(box(f"facet{i}", [0, 0, 0], R(d*g.uniform(.98, 1.16, 3)), c, round=.06, rotate=R(g.uniform(-42, 42, 3)), mode="intersect"))
    return grp(n, kids, at=R(at), **k)
def ground(w): return box("ground", [0, -w, 0], [4*w, 2*w, 4*w], "#000000", mode="sub")
def studs(n, spots, r, cs, seed=2):
    g = np.random.default_rng(seed)
    return [stone(f"{n}{i}", p, np.array([1, .8, .9])*r*g.uniform(.8, 1.25), cs[i % len(cs)], seed+i, 3, rotate=R(g.uniform(-60, 60, 3))) for i, p in enumerate(spots)]
def tags(is_, aka, layers, setting, mount="ground", **k): return {"schema": 1, "is": is_, "aka": aka, "mount": mount, "layers": {n: {"material": m} for n, m in layers.items()}, "setting": setting, **k}

T = {}
def add(id_, folder, size, brief, aka, setting, layers, mount="ground", about=None):
    """layers: [(name, material, shapes, roughness, metallic)]; size: the largest side."""
    T[id_] = (folder, size, brief, aka, setting, layers, mount, about or brief)

def ore(id_, brief, aka, material, cs, rough, metal, rock="#77716c", seed=1):
    spots = [(-.17, .25, .16), (.02, .34, .13), (.17, .20, .19), (-.05, .12, .23), (.24, .30, -.02), (-.24, .13, .02), (.08, .37, -.10), (-.14, .33, -.07), (.26, .10, .08), (-.17, .20, -.19), (.12, .22, -.21)]
    body = grp("Lump", [stone("big", [0, .17, 0], [.56, .46, .50], rock, seed), stone("side", [.19, .09, .08], [.32, .24, .34], shade(rock, .88), seed+5), ground(1)])
    add(id_, "nature", .62, brief, aka, ["mountain"], [("Rock", "granite", [body], .9, 0), ("Ore", material, [grp("Veins", [*studs("vein", spots, .13, cs, seed+20), ground(1)])], rough, metal)])
ore("iron_ore", "Grey rock with rusty red-brown lumps of iron ore in it.", ["iron rock", "hematite"], "iron", ["#a4512f", "#8a3f27", "#bd6a40"], .7, .2, "#6f6c6b", 1)
ore("copper_ore", "Brown rock with green and orange lumps of copper ore in it.", ["copper rock", "malachite"], "copper", ["#2f9c7b", "#d07a45", "#3fb48f"], .6, .2, "#7d6c5e", 3)
ore("gold_ore", "Pale rock with shining nuggets of gold in it.", ["gold nugget", "gold rock", "gold vein"], "gold", ["#f0bd3c", "#ffd35c", "#dca42c"], .3, 1, "#8d8a86", 4)

def ingot(n, at, c, w=.20, h=.055, d=.085, turn=0):
    # `cone` narrows a cube to the top: how much of its width is lost
    return grp(n, [box("bar", [0, h/2, 0], [w, h, d], c, cone=.24, round=.04), box("dish", [0, h+.002, 0], [w*.52, .012, d*.36], shade(c, .82), round=.2, mode="sub")], at=at, rotate=[0, turn, 0])
def pile(id_, name, aka, material, c, rough):
    b = shade(c, .93)
    add(id_, "tools", .23, f"Three cast {name}s in a small stack.", aka, ["workshop"], [(name.split()[0].capitalize(), material, [ingot("left", [0, 0, -.050], c), ingot("right", [.006, 0, .050], b, turn=2), ingot("top", [0, .054, 0], shade(c, 1.06), turn=13)], rough, 1)], "surface")
pile("iron_ingot", "iron ingot", ["ingot", "iron bar", "metal bar", "iron", "metal", "steel"], "iron", "#8b9098", .45)
pile("copper_ingot", "copper ingot", ["copper bar", "copper"], "copper", "#cf7d4e", .35)
pile("gold_bar", "gold bar", ["gold ingot", "bullion", "gold"], "gold", "#f2c040", .25)

add("clay", "nature", .36, "Soft rounded lump of reddish clay with thumb prints.", ["lump of clay", "potter's clay", "modelling clay"], ["workshop"],
    [("Clay", "clay", [grp("Lump", [ball("big", [0, .10, 0], [.34, .25, .30], "#b3704d"), ball("side", [.09, .06, .05], [.20, .16, .20], "#b3704d", blend=.03), ball("knob", [-.07, .17, .02], [.16, .13, .15], "#bd7a56", blend=.03),
                                    *[ball(f"thumb{i}", p, [.055, .05, .055], "#9d5f40", mode="sub", blend=.012) for i, p in enumerate([(-.03, .225, .07), (.07, .195, .09), (.12, .16, -.01), (-.12, .15, .10), (.02, .225, -.03)])], ground(1)])], .85, 0)])
add("brick", "tools", .23, "Red clay brick with three holes.", ["red brick", "bricks", "building brick"], ["workshop"],
    [("Brick", "brick", [box("block", [0, .0325, 0], [.215, .065, .1025], "#b5523a", round=.06), cyl("hole", [0, .0325, 0], .017, .2, "#8e3d2b", mode="sub", repeat=lin(3, 1, 1, .062, 0, 0)),
                         *[ball(f"chip{i}", p, [.03, .016, .02], "#9c4531", mode="sub") for i, p in enumerate([(-.08, .066, .051), (.107, .02, .045), (.04, .066, -.051)])]], .9, 0)], "surface")
def plank(n, at, c, turn=0, l=1.6, w=.18, t=.035):
    return grp(n, [box("board", [0, t/2, 0], [l, t, w], c, round=.05), *[box(f"grain{i}", [x, t, z], [ln, .006, .006], shade(c, .72), mode="sub") for i, (x, z, ln) in enumerate([(-.2, .05, .9), (.25, .015, 1.0), (-.1, -.03, 1.1), (.3, -.06, .7)])],
                   cyl("knot", [.42, t, -.02], .022, .008, shade(c, .6)), cyl("knot2", [-.5, t, .03], .016, .008, shade(c, .6))], at=at, rotate=[0, turn, 0])
add("plank", "tools", 1.65, "Four sawn wooden planks in a loose stack.", ["planks", "board", "boards", "lumber", "timber", "wood"], ["workshop"],
    [("Wood", "pine", [plank("a", [0, 0, -.10], "#d3a467"), plank("b", [.03, 0, .10], "#c6955a", 1), plank("c", [-.02, .034, -.06], "#dcb277", -3), plank("d", [.02, .068, .03], "#cd9d62", 6)], .8, 0)])
add("glass_pane", "tools", .55, "Square pane of clear greenish glass in a wooden foot.", ["glass", "pane of glass", "window pane", "sheet of glass"], ["workshop"],
    [("Glass", "clear_glass", [box("pane", [0, .29, 0], [.5, .5, .012], "#bfe6df", round=.1)], .05, 0),
     ("Wood", "pine", [box("bar", [0, .035, 0], [.54, .07, .05], "#b98a52", round=.1), grp("feet", [box("foot", [.20, .015, 0], [.05, .03, .22], "#a67a46", round=.1)], mirror="x")], .8, 0)])
hide = "#a9683a"
add("leather", "household", .95, "A tanned brown hide, lying flat, with four leg flaps.", ["hide", "leather hide", "animal hide", "pelt"], ["workshop"],
    [("Leather", "leather", [grp("Hide", [box("middle", [0, .012, 0], [.46, .024, .62], hide, round=.12), grp("legs", [S("cylinder", "leg", [.24, .012, .31], [.20, .024, .26], hide, rotate=[0, 34, 0], blend=.06)], mirror="xz"), box("neck", [0, .012, .36], [.17, .024, .16], hide, round=.2, blend=.06),
                                          box("tail", [0, .012, -.36], [.05, .024, .16], hide, round=.2, blend=.05), S("cylinder", "waist", [.31, .012, 0], [.20, .1, .36], hide, mode="sub", mirror="x", blend=.02), box("patch", [0, .0235, -.01], [.24, .005, .40], "#bd7b49", round=.3)])], .75, 0)])
def sheet(n, y, turn, c, x=0): return box(n, [x, y, 0], [.21, .003, .297], c, rotate=[0, turn, 0])
add("paper", "household", .31, "Small stack of blank white sheets of paper.", ["sheet of paper", "papers", "sheets"], ["home", "school"],
    [("Paper", "paper", [box("stack", [0, .008, 0], [.21, .016, .297], "#eee9dc"), sheet("s1", .0175, 4, "#f7f3e8"), sheet("s2", .0205, -6, "#fffdf5", .004), sheet("s3", .0235, 9, "#f7f3e8", -.004), *[box(f"edge{i}", [0, .004*i, .1485], [.2, .001, .002], "#cfc8b6") for i in (1, 2, 3)]], .9, 0)], "surface")
add("rubber", "tools", .30, "Three dark rounded balls of raw rubber.", ["raw rubber", "latex", "rubber ball lump"], ["workshop"],
    [("Rubber", "rubber", [grp("Lumps", [ball("a", [-.07, .065, .03], [.16, .14, .16], "#33302f"), ball("b", [.075, .06, .035], [.15, .13, .15], "#3f3b39", blend=.012), ball("c", [0, .06, -.075], [.15, .13, .15], "#2b2928", blend=.012), ball("d", [.0, .15, 0], [.14, .13, .14], "#47423f", blend=.012), ground(1)])], .7, 0)], "surface")
add("plastic", "tools", .24, "Heap of bright toy-like plastic blocks and beads.", ["plastic pellets", "plastics", "polymer"], ["workshop"],
    [("Plastic", "plastic", [grp("Heap", [lathe("tray", [0, .02, 0], [[.10, -.02], [.115, -.01], [.12, .02]], "#e8eaee"),
        *[(box(f"b{i}", R([.075*math.cos(i*2.4)*(i/14)**.5, .042+.050*(1-(i/14)), .075*math.sin(i*2.4)*(i/14)**.5]), [.036]*3, ["#e4433c", "#f6c52f", "#2f8fe0", "#45b45a"][i % 4], round=.25, rotate=[i*37, i*53, i*19])) for i in range(15)]])], .35, 0)], "surface")
stl, dk = "#9aa0a8", "#4a4f57"
add("engine", "tools", .70, "Car engine: grey block, red valve cover, belt wheels, fan and pipes.", ["motor", "car engine", "petrol engine"], ["workshop", "factory"],
    [("Steel", "steel", [box("block", [0, .24, 0], [.34, .28, .50], stl, round=.06), box("sump", [0, .06, 0], [.26, .12, .42], dk, round=.10), box("ribs", [.171, .24, 0], [.012, .22, .02], dk, mirror="x", repeat=lin(1, 1, 6, 0, 0, .075)),
                         cyl("wheel_low", [0, .17, .275], .085, .05, dk, axis="z"), cyl("wheel_up", [-.09, .36, .275], .055, .05, dk, axis="z"), cyl("hub", [0, .17, .30], .03, .03, stl, axis="z"),
                         *[cyl(f"pipe{i}", [.21, .33, z], .024, .12, "#b98a5a", axis="x") for i, z in enumerate((-.17, -.06, .05, .16))], cyl("manifold", [.26, .32, 0], .034, .44, "#a97a4c", axis="z", round=.2)], .45, 1),
     ("Painted_cover", "steel", [box("cover", [0, .42, 0], [.20, .10, .46], "#c8342c", round=.18), *[box(f"fin{i}", [x, .475, 0], [.014, .02, .36], "#e0574c") for i, x in enumerate((-.05, 0, .05))], cyl("cap", [0, .49, .17], .032, .05, "#e9e4d6", round=.2)], .4, 0),
     ("Rubber_belt", "rubber", [grp("belt", [grp("loop", [cyl("o", [0, .17, .275], .094, .03, "#26282c", axis="z"), cyl("o2", [-.09, .36, .275], .064, .03, "#26282c", axis="z"), box("strap", [-.045, .265, .275], [.11, .21, .03], "#26282c", rotate=[0, 0, 25])]),
                                                  cyl("i", [0, .17, .275], .086, .1, "#26282c", axis="z", mode="sub"), cyl("i2", [-.09, .36, .275], .056, .1, "#26282c", axis="z", mode="sub")])], .8, 0)])
def cog(n, at, r, t, m, c, axis_rot):
    return grp(n, [cyl("disc", [0, 0, 0], r*.84, t, c, round=.04), box("tooth", [0, 0, 0], [r*.24, t*.96, r*.20], c, round=.1, repeat=rad(m, r*.88)), cyl("dish", [0, t/2, 0], r*.62, t*.45, shade(c, .8), mode="sub"), cyl("under", [0, -t/2, 0], r*.62, t*.45, shade(c, .8), mode="sub"),
                   cyl("hub", [0, 0, 0], r*.28, t*1.15, c, round=.05), cyl("bore", [0, 0, 0], r*.13, t*2, shade(c, .6), mode="sub")], at=at, rotate=axis_rot)
add("gear", "tools", .30, "Two brass-coloured cog wheels lying one on the other.", ["cog", "cogwheel", "gears", "cogs"], ["workshop", "factory"],
    [("Brass", "brass", [cog("big", [0, .02, 0], .13, .036, 16, "#d3a13e", [0, 0, 0]), cog("small", [.045, .052, .035], .075, .030, 11, "#b9853a", [0, 8, 0])], .35, 1)], "surface")
add("flint", "nature", .20, "Two sharp dark flint stones with pale skins.", ["flint stone", "flintstone", "firestone"], ["mountain", "camp"],
    [("Flint", "flint", [grp("Stones", [stone("a", [-.035, .035, 0], [.12, .085, .15], "#4a4c55", 7, 6), stone("b", [.06, .028, .02], [.085, .065, .10], "#5b5a5e", 12, 6, rotate=[0, 35, 0]), stone("skin", [-.075, .03, -.01], [.045, .07, .10], "#cfc6b2", 9, 4), ground(1)])], .35, 0)], "surface")
def vane(sx): return grp("vane", [S("sphere", "leaf", [0, .012, .03], [.075, .010, .27], "#f3f1ea"), box("half", [-.5*sx, 0, 0], [1, 1, 1], "#f3f1ea", mode="sub")])
add("feather", "nature", .36, "One long white feather with grey bands and a curved quill.", ["plume", "quill feather", "feathers"], ["forest"],
    [("Feather", "feather", [grp("Feather", [S("sphere", "leaf", [0, .012, .03], [.078, .010, .28], "#f6f4ec"), *[box(f"band{i}", [0, .017, z], [.09, .008, .022], "#9aa2ad", mode="sub", rotate=[0, 0, 0]) for i, z in enumerate((-.02, .045, .105))],
                                           *[box(f"slit{i}", [sx*.036, .012, z], [.036, .05, .004], "#d9d7cf", mode="sub", rotate=[0, sx*48, 0]) for i, (sx, z) in enumerate([(1, -.03), (-1, .0), (1, .06), (-1, .09)])]]),
                             cyl("quill", [0, .013, -.02], .0035, .31, "#e4d3a6", axis="z")], .85, 0)], "surface")
shell_c = ("#f2c6a0", "#e59c78", "#f7ddc4")
add("seashell", "nature", .25, "Fan-shaped scallop shell with ribs, peach and cream.", ["sea shell", "shell", "scallop shell", "conch"], ["harbour"],
    [("Shell", "shell", [grp("Fan", [*[grp(f"rib{i}", [S("sphere", "rib", [0, .012, .062], [.024, .030, .128], shell_c[i % 2])], rotate=[0, a, 0]) for i, a in enumerate(range(-64, 65, 16))], S("sphere", "dome", [0, .008, .055], [.12, .034, .115], shell_c[2], blend=.004),
                                      grp("hinge", [box("ear", [.018, .010, -.004], [.036, .016, .020], shell_c[1], round=.2)], mirror="x"), ground(1)])], .4, 0)], "surface")
add("cotton", "nature", .75, "Cotton plant: brown stalks with green leaves and white fluffy bolls.", ["cotton plant", "cotton boll", "cotton bush"], ["farm"],
    [("Plant_stalks", "plant", [cyl("stem", [0, .28, 0], .017, .58, "#7a5a3a"), *[grp(f"twig{i}", [grp("tilt", [cyl("twig", [0, .115, 0], .012, .25, "#7a5a3a"), S("sphere", "leaf", [.05, .07, 0], [.13, .022, .10], "#5f9440", rotate=[0, 0, 22])], rotate=[0, 0, -48])], at=[0, y, 0], rotate=[0, a, 0]) for i, (y, a) in enumerate([(.12, 0), (.18, 130), (.25, 250), (.32, 60), (.38, 190), (.44, 310)])]], .85, 0),
     ("Cotton_bolls", "cotton", [grp(f"boll{i}", [ball("a", [0, 0, 0], .075, "#fbfaf5"), ball("b", [.030, .012, .012], .062, "#f1efe6", blend=.006), ball("c", [-.028, .010, .016], .062, "#ffffff", blend=.006), ball("d", [0, .030, -.012], .064, "#f7f5ee", blend=.006)],
                                     at=R([.18*math.cos(math.radians(a))*1.0, y+.16, -.18*math.sin(math.radians(a))])) for i, (y, a) in enumerate([(.12, 0), (.18, 130), (.25, 250), (.32, 60), (.38, 190), (.44, 310)])]+[grp("boll_top", [ball("a", [0, .58, 0], .085, "#ffffff"), ball("b", [.03, .60, .01], .066, "#f3f1e9", blend=.006), ball("c", [-.03, .595, -.01], .066, "#fbfaf5", blend=.006)])], .95, 0)])
add("circuit_board", "tech", .20, "Green circuit board with black chips and copper lines.", ["circuit", "chip", "microchip", "computer chip", "electronics", "motherboard"], ["workshop", "laboratory"],
    [("Plastic", "plastic", [box("board", [0, .004, 0], [.18, .006, .13], "#1f8a4c", round=.05), box("chip", [-.03, .011, .012], [.045, .010, .045], "#23262b", round=.05), box("chip2", [.045, .010, .035], [.040, .008, .018], "#2b2e34", round=.05), box("chip3", [.045, .010, .008], [.040, .008, .018], "#2b2e34", round=.05),
                             *[cyl(f"can{i}", [.03+.022*i, .015, -.040], .008, .020, ["#2f6fd0", "#e0a82e", "#2f6fd0"][i], round=.1) for i in range(3)]], .5, 0),
     ("Copper", "copper", [*[box(f"line{i}", [-.055+.0*i, .0075, -.030-.010*i], [.055, .0014, .003], "#e09a55") for i in range(3)], box("pins", [-.03, .008, .012], [.056, .0025, .003], "#e3b06a", repeat=lin(1, 1, 5, 0, 0, .009)), box("teeth", [0, .0075, .062], [.007, .0016, .010], "#e8b45c", repeat=lin(12, 1, 1, .013, 0, 0))], .3, 1)], "surface")
add("cloth", "household", .42, "Folded stack of plain cloth: blue, cream and red.", ["fabric", "textile", "folded cloth", "material"], ["home", "market"],
    [("Cloth", "cloth", [*[grp(f"fold{i}", [box("slab", [0, 0, 0], [.38, .052, .27], c, round=.35), box("crease", [0, 0, .135], [.5, .006, .035], shade(c, .75), mode="sub"), box("side", [.19, 0, 0], [.03, .005, .22], shade(c, .75), mode="sub", mirror="x")], at=[.006*(-1)**i, .027+.051*i, 0], rotate=[0, (3, -4, 2)[i], 0]) for i, c in enumerate(("#3f76b5", "#efe3c8", "#c8483f"))]], .95, 0)], "surface")
add("dough", "food", .26, "Ball of pale bread dough on a dusting of flour.", ["bread dough", "pastry", "cookie dough"], ["kitchen"],
    [("Dough", "dough", [grp("Ball", [ball("big", [0, .065, 0], [.23, .15, .21], "#f0dcb2"), ball("side", [.045, .045, .035], [.15, .10, .15], "#f3e2bd", blend=.02), box("fold", [-.02, .135, .01], [.12, .02, .008], "#d9c08e", mode="sub", rotate=[0, 25, 8], blend=.008), ball("dent", [.05, .125, .03], [.05, .04, .05], "#e6cf9f", mode="sub", blend=.012), ground(1)]), S("cylinder", "flour", [0, .002, 0], [.26, .005, .24], "#fbf7ee")], .9, 0)], "surface")

def clean(x):
    return {k: clean(v) for k, v in x.items() if v is not None} if isinstance(x, dict) else [clean(v) for v in x] if isinstance(x, (list, tuple)) else x
if __name__ == "__main__":
    for t in sys.argv[1:] or T:
        folder, size, brief, aka, setting, layers, mount, about = T[t]
        d = ROOT/("food/props/food" if folder == "food" else f"everyday/props/{folder}")/t; (d/"candidates").mkdir(parents=True, exist_ok=True)
        culture = d.relative_to(ROOT).parts[0]
        json.dump({"id": t, "category": f"props/{folder}", "culture": culture, "name": t.replace("_", " ").capitalize(), "brief": brief, "max_dim_m": [round(size*.75, 3), round(size*1.3, 3)], "batch": "raw materials", "aka": aka}, open(d/"type.json", "w"), indent=1)
        spec = {"about": about, "tags": tags(t, aka, {n: m for n, m, *_ in layers}, setting, mount), "layers": [L(n, s, r, m) for n, _, s, r, m in layers]}
        json.dump(clean(spec), open(d/"candidates/c01.json", "w"), indent=1, default=float); print(d.relative_to(ROOT).as_posix())
