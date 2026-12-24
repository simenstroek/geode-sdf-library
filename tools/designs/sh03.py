"""SH03: Korean buildings, terraces, pond, bridge, pagoda and Norse roof pieces.
Usage: python tools/designs/sh03.py [type ...]"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L, slope, hip_roof, _arc
from he12 import poly
import sdfkit


def fast_slope(n, W, D, H, c, c2=None, sag=None, t=.07, pitch=.24, roll=.05, course=.30, tiles=True, clip=None, mirror="z", discs=True, **k):
    """sdfkit.slope with the tile rows as one repeated slab cut to a shell (builds many times faster)."""
    sag = sag or .06*math.hypot(D, H); zc, yc, Rr = _arc(D, H, sag); c2 = c2 or c
    nx = max(1, round(W/pitch)); p = W/nx
    ring_ = lambda nm, ro, ri, col: [cyl(nm+"o", [0, yc, zc], ro, W+.02, col, axis="x", mode="intersect"), cyl(nm+"i", [0, yc, zc], ri, W+1, col, axis="x", mode="sub")]
    rolls = grp("rolls", [box("slab", [0, H/2, D/2], [p*.46, H+1.2, D+.1], c2, repeat=lin(nx, 1, 1, p)), *ring_("r", Rr+.02, Rr-roll, c2)])
    shell = grp("shell", [cyl("o", [0, yc, zc], Rr+t, W, c, axis="x"), cyl("i", [0, yc, zc], Rr, W+1, c, axis="x", mode="sub"),
                          box("courses", [0, H/2, D/2], [W+1, H+2, .012], c2, mode="seam", blend=.03, repeat=lin(1, 1, int(D/course), 0, 0, course))])
    kids = [shell, rolls, box("extent", [0, H/2, D/2], [W+.2, H+4, D], c, mode="intersect"), *(clip or [])]
    if tiles and discs:
        kids.append(grp("eave_discs", [cyl("disc", [0, .0, D+.01], p*.34, .09, T_L, axis="z", round=.1, repeat=lin(nx, 1, 1, p)), *(clip or [])]))
    return grp(n, kids, mirror=mirror, **k)
slope = sdfkit.slope = fast_slope

ST, ST_D, ST_L = "#a5a298", "#6f6c65", "#bab7ad"
W, W_D, W_L = "#7d4a2c", "#563220", "#985f3c"
RW, RW_D = "#8e3f2c", "#612a1f"
T, T_D, T_L = "#565b60", "#3c4044", "#737a7f"
PL, PAPER, IR, EARTH, DARK = "#ddd3bc", "#e6dcc0", "#33363a", "#5a4230", "#2c2622"


def tags(is_, aka, layers, mount="ground", **k): return {"schema": 1, "is": is_, "aka": aka, "mount": mount, "layers": layers, **k}
def M(**k): return {n: ({"material": v} if isinstance(v, str) else v) for n, v in k.items()}
def R(v): return [round(float(x), 4) for x in v]
def spl(n, pts, c, blend=0, **k): return {"name": n, "points": [R(p) for p in pts], "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": blend, **k}
def rod(n, a, b, r, c, **k): return {"name": n, "brush": "cylinder", "from": R(a), "to": R(b), "radius": r, "color": c, "blend": 0, "round": k.pop("round", 0), **k}
def turn(n, shapes, ang, at=(0, 0, 0), **k): return grp(n, shapes, at=at, rotate=[0, ang, 0], **k)
def seam(n, at, size, c, e=.012, **k): return box(n, at, size, c, mode="seam", blend=e, **k)


# ---------------------------------------------------------------- stone helpers
def joints(n, w, d, y0, y1, h, brick, c=ST_D, e=.02, cx=0, cz=0):
    """Ashlar joints on all four faces of a block w x d from y0 to y1: beds as one repeated seam, heads per course."""
    m = max(1, round((y1-y0)/h)); h = (y1-y0)/m; out = []
    if m > 1: out.append(seam(n+"_beds", [cx, (y0+y1)/2, cz], [w+1, .012, d+1], c, e, repeat=lin(1, m-1, 1, 0, h, 0)))
    for i in range(m):
        y = y0+h*(i+.5); off = brick/4 if i % 2 else -brick/4
        out += [seam(f"{n}_hx{i}", [cx+off, y, cz], [.012, h, d+1], c, e, repeat=lin(max(1, int(w/brick)), 1, 1, brick)),
                seam(f"{n}_hz{i}", [cx, y, cz+off], [w+1, h, .012], c, e, repeat=lin(1, 1, max(1, int(d/brick)), 0, 0, brick))]
    return out


def balustrade(n, length, y, h=.62, bay=.9, t=.14):
    """Stone railing along x, centred, standing on y: posts with knob caps, a round rail on little vase blocks, a pierced panel."""
    m = max(1, round(length/bay)); s = length/m
    return grp(n, [box("post", [0, y+h*.56, 0], [t*1.25, h*1.12, t*1.25], ST_L, round=.08, repeat=lin(m+1, 1, 1, s)),
                   box("cap", [0, y+h*1.17, 0], [t*1.55, t*.45, t*1.55], ST, round=.15, repeat=lin(m+1, 1, 1, s)),
                   ball("knob", [0, y+h*1.31, 0], [t*1.05, t*1.25, t*1.05], ST_L, repeat=lin(m+1, 1, 1, s)),
                   box("rail", [0, y+h*.86, 0], [length, t*.7, t*.85], ST_L, round=.45),
                   box("vase", [0, y+h*.66, 0], [t*1.3, h*.26, t*.6], ST, round=.55, repeat=lin(m, 1, 1, s)),
                   box("mid", [0, y+h*.50, 0], [length, t*.55, t*.75], ST_L, round=.15),
                   grp("panel", [box("slab", [0, y+h*.25, 0], [length, h*.46, t*.5], ST),
                                 box("hole", [0, y+h*.24, 0], [s*.52, h*.22, 1], ST_D, mode="sub", round=.9, repeat=lin(m, 1, 1, s))]),
                   box("foot", [0, y+.04, 0], [length, .08, t*.95], ST_D)])


def stairs(n, w, H, run, steps=None):
    """Stone flight rising toward -z: foot at z = run, top at z = 0, with sloping side slabs."""
    m = steps or max(3, round(H/.18)); r = H/m; g = run/m
    kids = [box(f"step{i}", [0, r*(i+1)/2, run-g*i-(run-g*i)/2], [w, r*(i+1), run-g*i], ST_L if i % 2 else ST, round=.04) for i in range(m)]
    a = math.degrees(math.atan2(H, run)); sl = math.hypot(H, run)
    side = grp("cheek", [box("slab", [w/2+.09, H/2+.06, run/2], [.18, .24, sl+.12], ST_L, rotate=[a, 0, 0], round=.15),
                         box("fill", [w/2+.09, H/2-.06, run/2], [.14, .24, sl], ST, rotate=[a, 0, 0]),
                         box("foot", [w/2+.09, .12, run+.02], [.22, .24, .26], ST, round=.25),
                         box("floor", [0, -1, 0], [20, 2, 20], ST, mode="sub")], mirror="x")
    return grp(n, kids+[side])


# ---------------------------------------------------------------- hanok roof
def roof_y(D, H, sag, z):
    zc, yc, Rr = _arc(D, H, sag); return yc-math.sqrt(Rr*Rr-(z-zc)**2)


def hanok_roof(X, D, H, y0, gx=None, pitch=.30, nwave=1.0):
    """Gabled giwa roof: half length X, half depth D, rise H, eaves at y0. gx: half length of the walls below (gable walls, rafters).
    Returns (tile, wood, plaster)."""
    sag = .085*math.hypot(D, H); gx = gx or X-.55
    ys = lambda z: y0+roof_y(D, H, sag, z)
    tile = [slope("slopes", 2*X, D, H, T_D, T, sag=sag, t=.09, pitch=pitch, roll=.075, course=.34, at=[0, y0, 0])]
    top = y0+H
    ridge = lambda dy, r, ext=0: [(x*(X+ext), top+dy+.30*nwave*abs(x)**3.2, 0, r) for x in (-1, -.8, -.55, -.25, 0, .25, .55, .8, 1)]
    tile += [spl("ridge_base", ridge(.06, .13), T_D), spl("ridge_band", ridge(.22, .095), T_L, .02), spl("ridge_cap", ridge(.33, .08, .06), T),
             box("ridge_end", [X+.06, top+.30*nwave+.20, 0], [.14, .34, .28], T_L, round=.35, mirror="x", rotate=[0, 0, 14])]
    zs = [D*k/6 for k in range(7)]
    verge = [(X-.04, ys(z)+.10+.10*(z/D)**4, z, .095) for z in zs]
    tile += [grp("verge", [spl("roll", verge, T), spl("bed", [(X-.20, y+.01, z, .06) for _, y, z, _ in verge], T_L),
                           cyl("end", [X-.04, ys(D)+.20, D+.04], .11, .10, T_L, axis="z", round=.2)], mirror="xz")]
    barge = [(X-.10, ys(z)-.12, z, .085) for z in zs[:-1]]
    wood = [grp("barge", [spl("board", barge, W)], mirror="xz"),
            box("eave_beam", [0, ys(D-.55)-.17, D-.55], [2*gx+.2, .17, .17], W, mirror="z"),
            grp("rafters", [cyl("pole", [0, ys(D-.18)-.15, D-.35], .065, .62, W_L, axis="z", round=.1)], mirror="z",
                repeat=lin(max(2, round(2*gx/.42)), 1, 1, 2*gx/max(2, round(2*gx/.42)))),
            cyl("purlin", [0, top-.22, 0], .12, 2*X-.2, W, axis="x")]
    tri = [(-D+.55, 0)]+[(z, roof_y(D, H, sag, abs(z))-.05) for z in (-D*.6, -D*.3, -D*.1, 0, D*.1, D*.3, D*.6)]+[(D-.55, 0)]
    half = [(-(D-.6), 0), (D-.6, 0), (0, H*.92)]
    y_wall = y0-.02
    plaster = [grp("gables", [turn("g", [poly("tri", half, .16, PL, at=[0, 0, 0])], 90, at=[gx-.02, y_wall, 0])], mirror="x")]
    wood += [grp("gable_frame", [box("tie", [gx, y0+.02, 0], [.20, .18, 2*D-1.1], W), box("king", [gx, y0+H*.42, 0], [.18, H*.82, .16], W),
                                 box("collar", [gx, y0+H*.40, 0], [.18, .12, (D-.6)*1.05], W)], mirror="x")]
    return tile, wood, plaster


def stone_base(w, d, h, block=.6, c=ST):
    """Platform of squared blocks with a cap course."""
    return [grp("base", [box("body", [0, (h-.12)/2, 0], [w-.08, h-.12, d-.08], c, round=0), *joints("bj", w-.08, d-.08, 0, h-.12, h-.12, block*1.1)]),
            grp("cap", [box("slab", [0, h-.06, 0], [w, .12, d], ST_L, round=0),
                        seam("cj", [.11, h-.06, 0], [.012, .4, d-.5], ST_D, .018, repeat=lin(int(w/block), 1, 1, block)),
                        seam("cj2", [0, h-.06, .07], [w-.5, .4, .012], ST_D, .018, repeat=lin(1, 1, int(d/block), 0, 0, block)),
                        seam("ring", [0, h, 0], [w-.55, .3, d-.55], ST_D, .018)])]


def leaf(tag, x, y, z, w, h, side, layers, parts, mats):
    """One plank door leaf facing +z; its hinge on the outer edge. side -1 left, +1 right."""
    wood = [box("boards", [x, y+h/2, z], [w-.012, h, .07], W_L),
            seam("s", [x, y+h/2, z], [.008, h*.98, .4], W_D, .012, repeat=lin(2, 1, 1, w/3)),
            box("battens", [x, y+h/2, z+.04], [w-.08, .07, .025], W, repeat=lin(1, 3, 1, 0, h*.38))]
    iron = [cyl("ring", [x-side*(w/2-.11), y+h*.52, z+.062], .065, .028, IR, axis="z", round=.3),
            cyl("eye", [x-side*(w/2-.11), y+h*.52, z+.062], .038, .2, IR, axis="z", mode="sub"),
            ball("boss", [x-side*(w/2-.11), y+h*.52+.065, z+.055], .05, IR),
            box("strap", [x+side*.06, y+h*.31, z+.055], [w-.18, .05, .02], IR, repeat=lin(1, 2, 1, 0, h*.38))] if False else \
           [grp("ring", [cyl("o", [0, 0, 0], .07, .03, IR, axis="z", round=.3), cyl("i", [0, 0, 0], .042, .2, IR, axis="z", mode="sub")], at=[x-side*(w/2-.11), y+h*.52, z+.062]),
            ball("boss", [x-side*(w/2-.11), y+h*.52+.065, z+.055], .06, IR)]
    layers += [L(f"Wood_{tag}", wood, .75), L(f"Metal_{tag}", iron, .5, 1)]
    mats.update({f"Wood_{tag}": {"material": "pine"}, f"Metal_{tag}": {"material": "iron"}})
    parts[tag] = {"layers": [f"Wood_{tag}", f"Metal_{tag}"], "joint": "hinge", "pivot": R([x+side*w/2, y, z]), "axis": [0, 1, 0]}


def lattice(n, x, y, z, w, h, paper=PAPER, bars=(5, 3)):
    """Fixed lattice window facing +z, centred at x,y; returns (wood, paper)."""
    wood = [grp(n, [grp("frame", [box("o", [x, y, z], [w, h, .10], W_D), box("i", [x, y, z], [w-.14, h-.14, .5], W_D, mode="sub")]),
                    box("v", [x, y, z+.01], [.04, h-.1, .05], W_L, repeat=lin(bars[0], 1, 1, (w-.14)/(bars[0]+1))),
                    box("h", [x, y, z+.012], [w-.1, .04, .046], W_L, repeat=lin(1, bars[1], 1, 0, (h-.14)/(bars[1]+1))),
                    box("mull", [x, y, z+.015], [.075, h-.1, .07], W)])]
    return wood, [box(n+"_paper", [x, y, z-.03], [w-.1, h-.1, .03], paper)]


def hanok_house(front, back=None, X=2.75, D=2.0, bx=2.1, bz=1.25, fy=.34, wh=2.15, xs=(-2.0, -.67, .67, 2.0), stilts=False):
    """Frame, plaster body and roof; returns dict of layers' shape lists."""
    stone = stone_base(2*bx+.9, 2*bz+.9, .22)
    top = fy+wh
    wood = [grp("posts", [box("p", [x, (fy+top)/2, bz], [.19, wh, .19], W, round=.06, mirror="z") for x in xs]),
            box("side_post", [bx, (fy+top)/2, 0], [.17, wh, .17], W, mirror="x"),
            box("plate_f", [0, top, bz], [2*bx+.32, .20, .22], W, mirror="z"), box("plate_s", [bx, top-.005, 0], [.22, .19, 2*bz+.30], W, mirror="x"),
            box("sill_f", [0, fy+.08, bz], [2*bx+.2, .17, .22], W_D, mirror="z"), box("sill_s", [bx, fy+.078, 0], [.21, .165, 2*bz+.2], W_D, mirror="x")]
    if not stilts: stone.append(box("post_foot", [0, fy-.07, bz], [.30, .16, .30], ST_L, round=.2, mirror="z", repeat=lin(4, 1, 1, (xs[-1]-xs[0])/3)))
    plaster = []
    tile, rw, rp = hanok_roof(X, D, 1.15, top+.30, gx=bx, pitch=.305)
    wood += rw+[box("head_block", [0, top+.14, bz], [.14, .16, .34], W_D, mirror="z", repeat=lin(4, 1, 1, (xs[-1]-xs[0])/3)),
                box("wall_top", [0, top+.20, bz-.02], [2*bx, .24, .10], W_L, mirror="z"), box("side_top", [bx-.02, top+.20, 0], [.10, .24, 2*bz], W_L, mirror="x")]
    plaster += rp
    return {"Stone": stone, "Wood": wood, "Plaster": plaster, "Tile": tile}


def shift_layers(layers, names, mats):
    return [L(n, s, .7 if n != "Plaster" else .92) for n, s in layers.items() if s]


BM = {"Stone": {"material": "granite"}, "Wood": {"material": "pine", "hollow": True}, "Plaster": {"material": "plaster"}, "Tile": {"material": "roof_tile", "hollow": True}, "Paper": {"material": "paper"}, "Metal": {"material": "iron"}}


def finish(about, is_, aka, d, extra_layers=(), mats=None, **k):
    layers = [L(n, s, .92 if n in ("Plaster", "Paper", "Stone") else .75) for n, s in d.items() if s]+list(extra_layers)
    mm = {l["name"]: (mats or {}).get(l["name"]) or BM[l["name"]] for l in layers}
    return about, tags(is_, aka, mm, **k), layers


# ================================================================ Korean buildings
def storehouse_hanok():
    fy, wh, bz = .34, 2.15, 1.25
    d = hanok_house(None)
    wood, plaster = d["Wood"], d["Plaster"]
    plaster.append(grp("walls", [box("body", [0, fy+wh/2, 0], [4.2, wh, 2.42], PL), box("door_l", [-1.33, fy+1.0, 1.22], [1.06, 1.7, .3], PL, mode="sub"), box("door_r", [.67+.66, fy+1.0, 1.22], [1.06, 1.7, .3], PL, mode="sub")]))
    wood += [box("mid_f", [0, fy+1.28, -bz], [4.1, .12, .14], W), box("mid_c", [0, fy+1.28, bz], [1.3, .12, .14], W), box("stud_c", [0, fy+wh/2, bz], [.13, wh, .15], W),
             box("mid_s", [2.1, fy+1.28, 0], [.14, .12, 2.4], W, mirror="x"), box("stud_b", [0, fy+wh/2, -bz], [.13, wh, .15], W, repeat=lin(3, 1, 1, 1.34))]
    layers, parts, mats = [], {}, {}
    for i, cx in enumerate((-1.33, 1.33)):
        wood += [grp(f"case{i}", [box("jamb", [.54, fy+1.0, bz], [.11, 1.8, .2], W), box("jamb2", [-.54, fy+1.0, bz], [.11, 1.8, .2], W), box("lintel", [0, fy+1.91, bz], [1.3, .13, .21], W), box("sill", [0, fy+.19, bz], [1.2, .10, .24], W_L),
                                  box("dark", [0, fy+1.0, bz-.20], [1.08, 1.72, .05], DARK)], at=[cx, 0, 0])]
        for j, s in enumerate((-1, 1)): leaf(f"door_{'abcd'[2*i+j]}", cx+s*.245, fy+.245, bz+.02, .49, 1.60, s, layers, parts, mats)
    return finish("Mass: a stone platform, a plaster body in a timber frame under a tiled gable roof with a sweeping ridge. Cut: two doorways. Added: two pairs of plank doors, each leaf its own layers with a ring pull. Repeats: tile rows, rafters.",
                  "storehouse", ["korean storehouse", "shed", "gotgan", "warehouse", "hanok storehouse"], d, layers, mats={**BM, **mats}, parts=parts, setting=["home", "town", "farm"])


def granary_plank():
    fy, wh, bz = .72, 1.85, 1.25
    d = hanok_house(None, fy=fy, wh=wh, stilts=True)
    wood, stone = d["Wood"], d["Stone"]
    d["Plaster"] = []
    stone += [box("pier_foot", [0, .34, bz-.02], [.40, .26, .40], ST_D, round=.18, mirror="z", repeat=lin(4, 1, 1, 4.0/3)),
              box("pier_head", [0, .56, bz-.02], [.30, .22, .30], ST_L, round=.15, mirror="z", repeat=lin(4, 1, 1, 4.0/3))]
    body = grp("planks", [box("body", [0, fy+wh/2+.08, 0], [4.16, wh-.1, 2.40], W_L), box("door", [0, fy+.85, 1.2], [1.04, 1.5, .3], W_D, mode="sub"),
                          seam("v", [0, fy+wh/2, 0], [.01, 4, 6], W_D, .026, repeat=lin(17, 1, 1, .245)), seam("vz", [0, fy+wh/2, 0], [6, 4, .01], W_D, .026, repeat=lin(9, 1, 1, 0, 0, .27) if False else lin(1, 1, 9, 0, 0, .27))])
    wood += [body, box("rail_f", [0, fy+1.12, bz], [1.55, .13, .16], W, mirror="x", ) if False else box("rail", [1.37, fy+1.12, bz], [1.45, .13, .16], W, mirror="xz"),
             box("rail_s", [2.1, fy+1.12, 0], [.16, .13, 2.4], W, mirror="x"), box("floor_beam", [0, fy-.02, 0], [4.45, .18, 2.62], W_D)]
    for x in (-1.34, 1.34):
        wood += [grp(f"win{'l' if x < 0 else 'r'}", [box("back", [x, fy+1.5, bz-.02], [.78, .56, .04], DARK), box("bar", [x, fy+1.5, bz+.02], [.055, .58, .06], W_D, repeat=lin(5, 1, 1, .14)),
                                                     box("top", [x, fy+1.80, bz+.01], [.92, .08, .10], W_D), box("bot", [x, fy+1.20, bz+.01], [.92, .08, .10], W_D),
                                                     box("j", [x+.44, fy+1.5, bz+.01], [.07, .6, .09], W_D), box("j2", [x-.44, fy+1.5, bz+.01], [.07, .6, .09], W_D)])]
    wood += [box("jamb", [.57, fy+.88, bz], [.12, 1.6, .19], W, mirror="x"), box("lintel", [0, fy+1.68, bz], [1.28, .14, .2], W), box("dark", [0, fy+.85, bz-.19], [1.06, 1.52, .05], DARK)]
    layers, parts, mats = [], {}, {}
    for j, s in enumerate((-1, 1)): leaf(f"door_{'ab'[j]}", s*.245, fy+.10, bz+.02, .49, 1.50, s, layers, parts, mats)
    return finish("Mass: a plank box lifted on stone piers under a tiled gable roof. Joints: plank seams. Cut: the doorway. Added: barred vent windows, two door leaves in layers of their own. Repeats: piers, bars, tiles.",
                  "granary", ["rice store", "korean granary", "raised storehouse", "corn crib"], d, layers, mats={**BM, **mats}, parts=parts, setting=["farm", "town", "home"])


def kitchen_house():
    fy, wh, bz = .34, 2.15, 1.25
    d = hanok_house(None)
    wood, plaster, stone, tile = d["Wood"], d["Plaster"], d["Stone"], d["Tile"]
    plaster.append(grp("walls", [box("body", [0, fy+wh/2, 0], [4.2, wh, 2.42], PL), box("door", [-1.33, fy+.9, 1.22], [.9, 1.75, .3], PL, mode="sub")]))
    stone.append(grp("dado", [box("s", [0, fy+.55, 0], [4.26, .76, 2.48], ST), box("door", [-1.33, fy+.9, 1.2], [.96, 1.75, .5], ST, mode="sub"), *joints("dj", 4.26, 2.48, fy+.17, fy+.93, .25, .42)]))
    wood += [box("rail", [0, fy+.99, -bz], [4.2, .12, .17], W), box("rail_r", [1.2, fy+.99, bz], [1.8, .12, .17], W), box("rail_s", [2.1, fy+.99, 0], [.17, .12, 2.4], W, mirror="x"),
             box("stud", [0, fy+wh/2, -bz], [.13, wh, .15], W, repeat=lin(2, 1, 1, 1.34))]
    paper = []
    for n, x in (("w1", 0.0), ("w2", 1.33)):
        wood.append(grp(n, [box("back", [x, fy+1.52, bz-.02], [.74, .50, .06], DARK), box("bar", [x, fy+1.52, bz+.02], [.05, .52, .06], W_D, repeat=lin(5, 1, 1, .13)),
                            box("t", [x, fy+1.80, bz+.02], [.90, .09, .11], W), box("b", [x, fy+1.24, bz+.02], [.90, .09, .11], W),
                            box("j", [x+.41, fy+1.52, bz+.02], [.08, .58, .10], W), box("j2", [x-.41, fy+1.52, bz+.02], [.08, .58, .10], W)]))
    wood.append(grp("case", [box("jamb", [.50, fy+.93, bz], [.11, 1.82, .2], W), box("jamb2", [-.50, fy+.93, bz], [.11, 1.82, .2], W), box("lintel", [0, fy+1.84, bz], [1.12, .13, .21], W), box("dark", [0, fy+.9, bz-.2], [.92, 1.75, .05], DARK)], at=[-1.33, 0, 0]))
    layers, parts, mats = [], {}, {}
    leaf("door", -1.33, fy+.06, bz+.02, .88, 1.72, -1, layers, parts, mats)
    # stone chimney standing against the right gable, rising over the ridge
    cx, cz = 2.95, .25
    stone += [grp("chimney", [box("foot", [cx, .55, cz], [.95, 1.1, .95], ST, cone=.16), box("shaft", [cx, 2.55, cz], [.62, 3.1, .62], ST),
                              box("bore", [cx, 4.2, cz], [.28, .7, .28], DARK, mode="sub"), *joints("chj", .66, .66, 1.1, 4.1, .22, .32, cx=cx, cz=cz), *joints("chf", .9, .9, 0, 1.1, .25, .34, cx=cx, cz=cz)]),
              box("flue", [2.35, .55, cz], [.5, .5, .5], ST_D, round=.1),
              box("lip", [cx, 4.14, cz], [.78, .12, .78], ST_L, round=.1),
              grp("vent", [box("o", [cx, 4.32, cz], [.54, .26, .54], ST_D), box("a", [cx, 4.32, cz], [.24, .2, 1], DARK, mode="sub"), box("b", [cx, 4.32, cz], [1, .2, .24], DARK, mode="sub")])]
    tile += [box("chim_cap", [cx, 4.52, cz], [.84, .14, .84], T, cone=.35, round=.08), box("chim_knob", [cx, 4.66, cz], [.30, .14, .30], T_L, round=.3)]
    return finish("Mass: a plaster and timber kitchen house with a stone lower wall under a tiled gable roof; a tapered stone chimney against the gable end. Cut: coursed stones, doorway, flue bore. Smoke socket on the chimney.",
                  "kitchen", ["kitchen house", "cookhouse", "house with chimney", "bueok", "korean kitchen"], d, layers, mats={**BM, **mats}, parts=parts, setting=["home", "farm", "town"],
                  sockets={"smoke": {"for": "smoke", "at": [cx, 4.4, cz], "size": .3}})


def house_two_storey():
    stone = stone_base(6.4, 4.8, .5, .7)+[grp("front", [stairs("s", 1.5, .5, .6, 3)], at=[0, 0, 2.38])]
    X, Z = 2.5, 1.65
    y1, y2 = .5, 3.0
    xs = 4; px = [-2.5, -.84, .84, 2.5]
    wood = [grp("posts_low", [cyl("p", [x, (y1+y2)/2, Z], .13, y2-y1, RW, mirror="z") for x in px]), cyl("post_side", [X, (y1+y2)/2, 0], .13, y2-y1, RW, mirror="x"),
            grp("posts_up", [cyl("p", [x, 4.05, Z], .12, 1.95, RW, mirror="z") for x in px]), cyl("post_up_side", [X, 4.05, 0], .12, 1.95, RW, mirror="x"),
            box("beam_low", [0, 2.72, Z], [5.2, .18, .2], RW_D, mirror="z"), box("beam_low_s", [X, 2.715, 0], [.2, .17, 3.4], RW_D, mirror="x"),
            box("deck", [0, 2.95, 0], [6.1, .14, 4.4], W), box("deck_edge", [0, 2.86, 2.16], [6.14, .14, .12], RW_D, mirror="z"), box("deck_edge_s", [3.01, 2.86, 0], [.12, .14, 4.4], RW_D, mirror="x"),
            box("joist_end", [0, 2.82, 1.95], [.14, .13, .5], RW, mirror="z", repeat=lin(9, 1, 1, .68)),
            box("joist_end_s", [2.75, 2.82, 0], [.5, .13, .14], RW, mirror="x", repeat=lin(1, 1, 6, 0, 0, .66)),
            box("plate", [0, 4.98, Z], [5.3, .22, .24], RW_D, mirror="z"), box("plate_s", [X, 4.975, 0], [.24, .21, 3.45], RW_D, mirror="x"),
            box("painted", [0, 5.16, Z+.02], [5.5, .16, .22], "#3d7560", mirror="z"), box("painted_s", [X+.02, 5.155, 0], [.22, .15, 3.6], "#3d7560", mirror="x"),
            box("bracket", [0, 5.20, Z+.16], [.16, .20, .34], RW, mirror="z", repeat=lin(9, 1, 1, .625)),
            # balcony railing
            box("hand", [0, 3.72, 2.14], [6.14, .11, .11], RW, mirror="z", round=.3), box("hand_s", [3.0, 3.715, 0], [.11, .10, 4.3], RW, mirror="x", round=.3),
            box("kick", [0, 3.14, 2.14], [6.0, .28, .06], RW_D, mirror="z"), box("kick_s", [3.0, 3.14, 0], [.06, .275, 4.28], RW_D, mirror="x"),
            box("mid", [0, 3.34, 2.14], [6.0, .06, .08], RW, mirror="z"), box("mid_s", [3.0, 3.338, 0], [.08, .056, 4.28], RW, mirror="x"),
            box("bal", [0, 3.45, 2.14], [.075, .55, .075], RW, mirror="z", repeat=lin(19, 1, 1, .333)),
            box("bal_s", [3.0, 3.45, 0], [.075, .55, .075], RW, mirror="x", repeat=lin(1, 1, 13, 0, 0, .333))]
    plaster = [grp("low", [box("b", [0, 1.62, 0], [4.96, 2.24, 3.26], PL), box("door", [0, 1.5, 1.6], [1.4, 1.9, .3], PL, mode="sub")]),
               box("up", [0, 3.98, 0], [4.96, 1.95, 3.26], PL)]
    wood += [box("low_rail", [0, 1.15, -Z+.02], [5.0, .11, .08], RW), box("low_rail_s", [X-.02, 1.15, 0], [.08, .11, 3.3], RW, mirror="x"),
             box("low_rail_f", [1.67, 1.15, Z-.02], [1.66, .11, .08], RW, mirror="x"),
             box("sill", [0, .57, Z-.01], [1.6, .14, .14], RW_D), box("low_sill", [0, .56, -Z+.01], [5.0, .14, .1], RW_D), box("low_sill_s", [X-.01, .56, 0], [.1, .135, 3.3], RW_D, mirror="x"),
             box("jamb", [.75, 1.54, Z], [.12, 1.95, .14], RW_D, mirror="x"), box("lintel", [0, 2.50, Z], [1.62, .12, .14], RW_D), box("dark", [0, 1.5, 1.44], [1.42, 1.92, .05], DARK)]
    paper = []
    def win(n, x, y, z, w, h, ang=0, at=(0, 0, 0)):
        a, b = lattice(n, x, y, z, w, h, bars=(3, 3))
        wood.extend([turn(n+"_t", a, ang, at=at)] if ang else a); paper.extend([turn(n+"_tp", b, ang, at=at)] if ang else b)
    def pair(n, x, y, z, w, h, zside=False):
        a, b = lattice(n, x, y, z, w, h, bars=(3, 3))
        if zside: a, b = [turn(n+"_t", a, 90)], [turn(n+"_tp", b, 90)]
        wood.append(grp(n+"_m", a, mirror="x")); paper.append(grp(n+"_mp", b, mirror="x"))
    pair("lf", 1.67, 1.82, 1.66, 1.1, 1.15); pair("uf", 1.67, 4.0, 1.66, 1.15, 1.45)
    for n, x, y, w, h, m in (("ub", 1.67, 4.0, 1.1, 1.3, "xz"), ("lb", 1.67, 1.82, 1.0, 1.0, "xz")):
        a, b = lattice(n, x, y, 1.66, w, h, bars=(3, 3))
        wood.append(grp(n+"_m", [turn(n+"_t", a, 180)], mirror="x")); paper.append(grp(n+"_mp", [turn(n+"_tp", b, 180)], mirror="x"))
    a, b = lattice("um", 0, 4.0, 1.66, 1.2, 1.6, bars=(3, 3)); wood += a; paper += b
    for n, y, w, h in (("s1", 4.0, 1.2, 1.3), ("s3", 1.82, 1.0, 1.0)):
        a, b = lattice(n, 0, y, 2.51, w, h, bars=(3, 3))
        wood.append(grp(n+"_m", [turn(n+"_t", a, 90)], mirror="x")); paper.append(grp(n+"_mp", [turn(n+"_tp", b, 90)], mirror="x"))
    layers, parts, mats = [], {}, {}
    for j, s in enumerate((-1, 1)): leaf(f"door_{'ab'[j]}", s*.345, .60, 1.64, .69, 1.84, s, layers, parts, mats)
    # hip-and-gable roof
    ye, A, B, H, top = 5.28, 3.55, 2.75, 1.75, .46
    tile = [hip_roof("skirt", A, B, H, T_D, T, at=[0, ye, 0], top=top, hip=.11, pitch=.36, roll=.085, course=.45, t=.09)]
    cut_y = ye+H*(1-top)
    gt, gw, gp = hanok_roof(2.05, 1.45, .95, cut_y-.06, gx=1.75, pitch=.34, nwave=.7)
    gw = [s for s in gw if s["name"] != "rafters" and s["name"] != "eave_beam"]
    tile.append(grp("tips", [spl("tip", [(A-.55, ye+.30, B-.55, .12), (A-.12, ye+.14, B-.12, .115), (A+.20, ye+.36, B+.20, .07)], T)], mirror="xz"))
    tile += gt; wood += gw; plaster += gp
    wood += [box("soffit", [0, 5.34, 0], [6.3, .08, 4.6], W_D), box("rafter", [0, 5.25, 2.2], [.12, .12, .9], W_L, mirror="z", repeat=lin(15, 1, 1, .43)),
             box("rafter_s", [2.95, 5.25, 0], [.9, .12, .12], W_L, mirror="x", repeat=lin(1, 1, 10, 0, 0, .43))]
    d = {"Stone": stone, "Wood": wood, "Plaster": plaster, "Paper": paper, "Tile": tile}
    return finish("Mass: a stone platform with front steps, two timber storeys with red round posts, a balcony all round on joist ends, a tiled hip-and-gable roof with upturned corners. Repeats: balusters, joists, rafters, tiles. Lattice windows; front door leaves in layers of their own.",
                  "house", ["two storey hall", "korean hall", "nugak", "tall house", "tavern", "inn"], d, layers, mats={**BM, **mats}, parts=parts, setting=["palace", "town", "home"], style=None)


# ================================================================ fortress
def bastion_square():
    cn = .16; H = 3.2; w0 = 6.0
    wat = lambda y: w0*(1-cn*y/H)
    wt = wat(H)
    stone = [grp("body", [box("block", [0, H/2, 0], [w0, H, w0], ST, cone=cn),
                          seam("beds", [0, H/2, 0], [8, .012, 8], ST_D, .03, repeat=lin(1, 7, 1, 0, .4)),
                          *[seam(f"hx{i}", [.19 if i % 2 else -.19, .2+.4*i, 0], [.012, .4, 8], ST_D, .03, repeat=lin(8, 1, 1, .76)) for i in range(8)],
                          *[seam(f"hz{i}", [0, .2+.4*i, .19 if i % 2 else -.19], [8, .4, .012], ST_D, .03, repeat=lin(1, 1, 8, 0, 0, .76)) for i in range(8)]]),
             grp("string", [box("o", [0, H+.06, 0], [wt+.2, .16, wt+.2], ST_L, round=.05), seam("sj", [0, H+.06, 0], [.012, .4, 8], ST_D, .02, repeat=lin(7, 1, 1, .72)), seam("sk", [0, H+.06, 0], [8, .4, .012], ST_D, .02, repeat=lin(1, 1, 7, 0, 0, .72))])]
    p = wt; th = .45
    stone.append(grp("parapet", [box("o", [0, H+.55, 0], [p, .85, p], ST), box("i", [0, H+.6, 0], [p-2*th, 1.2, p-2*th], ST, mode="sub"),
                                 box("gap_x", [0, H+1.0, 0], [.36, .52, 8], ST_D, mode="sub", repeat=lin(4, 1, 1, 1.12)),
                                 box("gap_z", [0, H+1.0, 0], [8, .52, .36], ST_D, mode="sub", repeat=lin(1, 1, 4, 0, 0, 1.12)),
                                 box("loop_x", [0, H+.48, 0], [.10, .30, 8], DARK, mode="sub", repeat=lin(5, 1, 1, 1.12)),
                                 box("loop_z", [0, H+.48, 0], [8, .30, .10], DARK, mode="sub", repeat=lin(1, 1, 5, 0, 0, 1.12)),
                                 seam("pb", [0, H+.34, 0], [8, .012, 8], ST_D, .022)]))
    stone.append(grp("coping", [box("o", [0, H+1.02, 0], [p+.10, .12, p+.10], ST_L, round=.1), box("i", [0, H+1.02, 0], [p-2*th-.1, .5, p-2*th-.1], ST_L, mode="sub"),
                                box("gap_x", [0, H+1.02, 0], [.40, .5, 8], ST_D, mode="sub", repeat=lin(4, 1, 1, 1.12)), box("gap_z", [0, H+1.02, 0], [8, .5, .40], ST_D, mode="sub", repeat=lin(1, 1, 4, 0, 0, 1.12))]))
    stone.append(grp("slits", [box("a", [0, 2.45, 0], [.12, .42, 8], DARK, mode="add") if False else box("a", [1.0, 2.45, wat(2.45)/2-.02], [.13, .42, .06], DARK, mirror="x"),
                               box("b", [wat(2.45)/2-.02, 2.45, 1.0], [.06, .42, .13], DARK, mirror="x")]))
    deck = [grp("deck", [box("floor", [0, H+.17, 0], [p-2*th+.05, .12, p-2*th+.05], ST_D), seam("a", [0, H+.2, 0], [.012, .4, 8], "#565450", .016, repeat=lin(8, 1, 1, .55)), seam("b", [0, H+.2, 0], [8, .4, .012], "#565450", .016, repeat=lin(1, 1, 8, 0, 0, .55))])]
    stone += deck
    return ("Mass: a battered square block of coursed stone with a string course, a crenellated parapet and a paved deck. Cut: ashlar joints, crenels, loopholes, arrow slits. Repeats: courses, merlons.",
            tags("bastion", ["square bastion", "fortress tower", "wall tower", "rampart", "castle tower"], M(Stone="granite"), setting=["castle", "town"]),
            [L("Stone", stone, .92)])


def bastion_round():
    H = 2.9; r0, r1 = 3.4, 3.05; th = .45
    rat = lambda y: r0+(r1-r0)*y/H
    body = [lathe("drum", [0, 0, 0], [[r0, 0], [(r0+r1)/2+.03, H/2], [r1, H]], ST),
            seam("beds", [0, H/2, 0], [9, .012, 9], ST_D, .03, repeat=lin(1, 6, 1, 0, H/7))]
    for i in range(7):
        rr = rat(H/7*(i+.5)); n = round(2*math.pi*rr/.70)
        body.append(grp(f"heads{i}", [box("h", [0, 0, 0], [.014, H/7, .16], ST_D, mode="add", repeat=rad(n, rr))], at=[0, H/7*(i+.5), 0], rotate=[0, (i % 2)*180/n, 0], mode="seam", blend=.03))
    body.append(box("front", [0, 3, 2.5], [10, 8, 5], ST, mode="intersect"))
    par = r1
    ang = [15+25*k for k in range(7)]
    cutters = []
    for k, a in enumerate(ang):
        x, z = math.cos(math.radians(a)), math.sin(math.radians(a))
        cutters.append(box(f"gap{k}", [x*(par-.2), H+1.02, z*(par-.2)], [.36, .55, .9], ST_D, mode="sub", rotate=[0, 90-a, 0]))
    loops = [box(f"loop{k}", [math.cos(math.radians(a))*(par-.2), H+.48, math.sin(math.radians(a))*(par-.2)], [.10, .30, .9], DARK, mode="sub", rotate=[0, 90-a, 0]) for k, a in enumerate(2.5+25*k for k in range(8)) if 5 < a < 176]
    def ringwall(n, y0, y1, ro, ri, c, extra=()):
        return grp(n, [cyl("o", [0, (y0+y1)/2, 0], ro, y1-y0, c), cyl("i", [0, (y0+y1)/2, 0], ri, y1-y0+1, c, axis="y", mode="sub"), box("front", [0, (y0+y1)/2, 2.5], [10, y1-y0+1, 5], c, mode="intersect"), *extra])
    stone = [grp("body", body),
             ringwall("string", H-.04, H+.12, par+.12, par-th, ST_L),
             ringwall("parapet", H+.1, H+.98, par, par-th, ST, [*cutters, *loops, seam("pb", [0, H+.36, 0], [9, .012, 9], ST_D, .022)]),
             ringwall("coping", H+.96, H+1.09, par+.07, par-th-.07, ST_L, [dict(c, name=c["name"]+"c", size=[.40, .6, 1.1]) for c in cutters]),
             cyl("deck", [0, H+.04, 0], par-th+.02, .12, ST_D) ]
    stone[-1] = grp("deck", [cyl("d", [0, H+.04, 0], par-th+.02, .12, ST_D), box("front", [0, H, 2.5], [10, 1, 5], ST_D, mode="intersect"),
                             seam("a", [0, H+.1, 0], [.012, .4, 9], "#565450", .016, repeat=lin(9, 1, 1, .6)), seam("b", [0, H+.1, 1.6], [9, .4, .012], "#565450", .016, repeat=lin(1, 1, 5, 0, 0, .6))])
    # the wall it stands against: two stubs and a parapet behind the court
    W2 = 8.6
    stone += [grp("curtain", [box("b", [0, H/2+.05, -.28], [W2, H+.1, .6], ST), *joints("cw", W2, .6, 0, H, H/7, .74, cz=-.28, e=.03)]),
              box("curtain_cope", [0, H+.11, -.28], [W2+.08, .14, .72], ST_L, round=.08),
              grp("curtain_par", [box("b", [0, H+.90, -.34], [W2, 1.5, .42], ST), box("gap", [0, H+1.7, -.34], [.36, .56, 1], ST_D, mode="sub", repeat=lin(6, 1, 1, 1.18)),
                                  box("loop", [0, H+1.05, -.34], [.10, .30, 1], DARK, mode="sub", repeat=lin(7, 1, 1, 1.05)), seam("pb", [0, H+.9, -.34], [9, .012, 1], ST_D, .022)]),
              grp("curtain_top", [box("b", [0, H+1.70, -.34], [W2+.06, .11, .52], ST_L, round=.1), box("gap", [0, H+1.7, -.34], [.40, .6, 1], ST_D, mode="sub", repeat=lin(6, 1, 1, 1.18))])]
    return ("Mass: a battered half drum of coursed stone standing out from a straight stretch of rampart, crenellated parapet round the curve and along the back, a paved court. Cut: joints, crenels, loopholes.",
            tags("bastion", ["round bastion", "half round bastion", "fortress tower", "barbican", "rampart"], M(Stone="granite"), setting=["castle", "town"]),
            [L("Stone", stone, .92)])


# ================================================================ terraces, pond, bridge, pagoda
def terrace_stone():
    X, Z, H = 3.0, 2.3, 1.0
    stone = [grp("body", [box("b", [0, (H-.16)/2, 0], [2*X, H-.16, 2*Z], ST), *joints("j", 2*X, 2*Z, 0, H-.16, .42, .9)]),
             box("foot", [0, .07, 0], [2*X+.14, .14, 2*Z+.14], ST_D, round=.05),
             grp("cap", [box("s", [0, H-.08, 0], [2*X+.20, .17, 2*Z+.20], ST_L, round=.08),
                         seam("a", [0, H, 0], [.012, .5, 2*Z-.5], ST_D, .016, repeat=lin(7, 1, 1, .72)), seam("b", [0, H, 0], [2*X-.5, .5, .012], ST_D, .016, repeat=lin(1, 1, 5, 0, 0, .72)),
                         seam("ring", [0, H, 0], [2*X-.4, .4, 2*Z-.4], ST_D, .02)])]
    sw = 1.5
    def side(n, length, x, z, ang=0): return grp(n, [turn("r", [balustrade("bal", length, 0)], ang)], at=[x, H-.01, z])
    fx = (X+sw/2+.12)/2; fl = X-(sw/2+.12)
    zz = (Z+sw/2+.12)/2; zl = Z-(sw/2+.12)
    stone += [side("back", 2*X, 0, -Z), side("left", 2*Z, -X, 0, 90),
              side("fl", fl, -fx, Z), side("fr", fl, fx, Z), side("rb", zl, X, -zz, 90), side("rf", zl, X, zz, 90),
              grp("stair_f", [stairs("s", sw, H, 1.15)], at=[0, 0, Z+.02]),
              turn("stair_r", [stairs("s", sw, H, 1.15)], 90, at=[X+.02, 0, 0])]
    return ("Mass: a rectangular platform of coursed ashlar with a moulded cap, a stone balustrade round it and flights of steps on two sides. Cut: joints, paving, pierced panels. Repeats: balustrade bays, steps.",
            tags("terrace", ["stone terrace", "platform", "balustrade terrace", "woldae", "palace platform"], M(Stone="granite"), setting=["palace", "temple"]),
            [L("Stone", stone, .9)])


def terrace_flower():
    stone, earth = [], []
    X = 2.5
    levels = [(.55, 1.6, .5), (1.05, .5, -.5), (1.55, -.5, -1.6)]   # top y, front z, back z
    sw = 1.1
    for i, (h, zf, zb) in enumerate(levels):
        d = zf-zb; cz = (zf+zb)/2
        stone.append(grp(f"tier{i}", [box("b", [0, (h-.1)/2, cz], [2*X, h-.1, d], ST), *joints(f"t{i}", 2*X, d, h-.5 if i else 0, h-.1, .22 if i else .23, .55, cz=cz)]))
        stone.append(grp(f"pave{i}", [box("s", [0, h-.05, cz], [2*X+.06, .11, d+.06], ST_L, round=.08), seam("a", [0, h, cz], [.012, .3, d], ST_D, .014, repeat=lin(11, 1, 1, .46)), seam("b", [0, h, cz], [2*X, .3, .012], ST_D, .014)]))
        bw = X-sw/2-.22; bx = sw/2+.12+bw/2; bd = d-.14
        stone.append(grp(f"bed{i}", [box("o", [bx, h+.14, cz-.02], [bw, .30, bd], ST, round=.04), box("i", [bx, h+.24, cz-.02], [bw-.24, .34, bd-.24], ST_D, mode="sub"),
                                     seam("j", [bx, h+.14, cz], [.012, .5, 3], ST_D, .014, repeat=lin(3, 1, 1, bw/3))], mirror="x"))
        stone.append(grp(f"rim{i}", [box("o", [bx, h+.31, cz-.02], [bw+.06, .08, bd+.06], ST_L, round=.2), box("i", [bx, h+.31, cz-.02], [bw-.24, .3, bd-.24], ST_L, mode="sub")], mirror="x"))
        earth.append(box(f"soil{i}", [bx, h+.12, cz-.02], [bw-.22, .22, bd-.22], EARTH, round=.15, mirror="x"))
    stone.append(grp("s0", [stairs("s", sw, .55, .62, 3)], at=[0, 0, 1.6]))
    for i in (1, 2):
        stone.append(grp(f"s{i}", [stairs("s", sw, .5, .55, 3)], at=[0, levels[i-1][0]-.01, levels[i][1]]))
    return ("Mass: three stone terraces stepping up to the back, each with two curbed beds of bare earth either side of a middle stair. Cut: joints and paving. Repeats: tiers, steps. Symmetry: x.",
            tags("terrace", ["flower terrace", "stepped garden", "planter terrace", "hwagye", "raised beds"], M(Stone="granite", Earth="soil"), setting=["palace", "garden"]),
            [L("Stone", stone, .9), L("Earth", earth, .98)])


def pond_square():
    A = 2.6; ih = 2.05
    def frame(n, o, i, y0, y1, c, extra=()):
        return grp(n, [box("o", [0, (y0+y1)/2, 0], [2*o, y1-y0, 2*o], c), box("i", [0, (y0+y1)/2, 0], [2*i, 2, 2*i], c, mode="sub"), *extra])
    stone = [frame("apron", A, ih+.3, 0, .16, ST_D, [seam("a", [0, .1, 0], [.012, .5, 9], "#4f4c47", .02, repeat=lin(7, 1, 1, .74)), seam("b", [0, .1, 0], [9, .5, .012], "#4f4c47", .02, repeat=lin(1, 1, 7, 0, 0, .74))]),
             frame("wall", ih+.34, ih, 0, .50, ST, joints("j", 2*ih+.68, 2*ih+.68, 0, .50, .25, .66)+joints("k", 2*ih, 2*ih, 0, .50, .25, .66)[1:]),
             frame("rim", ih+.42, ih-.07, .48, .60, ST_L, [seam("a", [.3, .55, 0], [.012, .5, 9], ST_D, .018, repeat=lin(5, 1, 1, .95)), seam("b", [0, .55, .3], [9, .5, .012], ST_D, .018, repeat=lin(1, 1, 5, 0, 0, .95))]),
             grp("bed", [box("s", [0, .05, 0], [2*ih+.1, .10, 2*ih+.1], "#55564c"), seam("a", [0, .1, 0], [.012, .3, 2*ih-.1], "#3c3d36", .016, repeat=lin(6, 1, 1, .66)), seam("b", [0, .1, 0], [2*ih-.1, .3, .012], "#3c3d36", .016, repeat=lin(1, 1, 6, 0, 0, .66))])]
    q = ih+.18; ln = 2*q
    stone += [grp("fb", [balustrade("b", ln, .59, h=.55, bay=.98, t=.15)], at=[0, 0, q], mirror="z"),
              grp("lr", [turn("t", [balustrade("b", ln, .59, h=.55, bay=.98, t=.15)], 90)], at=[q, 0, 0], mirror="x")]
    return ("Mass: a square stone-lined basin, a coursed wall and coping round a paved bed, a low apron outside and a stone balustrade on the coping. Hollow and dry: water socket. Repeats: balustrade bays, joints.",
            tags("pond", ["lotus pond", "square pond", "stone pool", "garden pond", "basin"], M(Stone="granite"), setting=["palace", "garden", "temple"],
                 sockets={"water": {"for": "water", "at": [0, .38, 0], "size": 2*ih}}),
            [L("Stone", stone, .9)])


def bridge_beam_stone():
    X = 3.2; Z = 1.15; H = 1.55
    stone = []
    piers = (-2.6, -.87, .87, 2.6)
    stone.append(grp("piers", [box("pier", [x, .60, .78], [.46, 1.2, .46], ST, cone=.14, mirror="z") for x in piers]))
    stone.append(grp("feet", [box("foot", [x, .07, .78], [.58, .14, .58], ST_D, round=.2, mirror="z") for x in piers]))
    stone.append(grp("caps", [box("cap", [x, H-.33, 0], [.52, .30, 2*Z+.14], ST_L, round=.08) for x in piers]))
    stone.append(grp("deck", [box("s", [0, H-.09, 0], [2*X, .24, 2*Z+.1], ST), seam("a", [0, H, 0], [.012, .6, 9], ST_D, .022, repeat=lin(10, 1, 1, .64)), seam("b", [0, H, 0], [9, .6, .012], ST_D, .016, repeat=lin(1, 1, 3, 0, 0, .55)),
                              box("lip", [0, H-.02, Z+.04], [2*X+.06, .12, .12], ST_L, mode="add", round=.2, mirror="z")]))
    stone.append(grp("rails", [balustrade("b", 2*X-.2, H+.02, h=.62, bay=1.05, t=.17)], at=[0, 0, Z-.07], mirror="z"))
    for i, x in enumerate((-.87, .87)):
        head = [box("neck", [x, H-.30, Z+.22], [.30, .28, .34], ST, round=.3),
                ball("skull", [x, H-.27, Z+.47], [.38, .34, .38], ST_L), box("snout", [x, H-.34, Z+.68], [.26, .20, .30], ST_L, round=.45, blend=.05),
                box("mouth", [x, H-.385, Z+.80], [.34, .05, .26], ST_D, mode="sub"),
                ball("eye", [x+.11, H-.20, Z+.62], .09, ST_D), ball("eye2", [x-.11, H-.20, Z+.62], .09, ST_D),
                ball("brow", [x+.11, H-.15, Z+.58], [.14, .08, .14], ST), ball("brow2", [x-.11, H-.15, Z+.58], [.14, .08, .14], ST),
                box("horn", [x+.13, H-.10, Z+.42], [.07, .09, .26], ST, round=.4, rotate=[20, 12, 0]), box("horn2", [x-.13, H-.10, Z+.42], [.07, .09, .26], ST, round=.4, rotate=[20, -12, 0]),
                ball("nose", [x, H-.26, Z+.81], [.14, .09, .09], ST)]
        stone.append(grp(f"beast{i}", [grp("big", head, at=[-x*1.25, -(H-.27)*1.25, -(Z+.22)*1.25])], at=[x, H-.27, Z+.22], size=1.25) if False else grp(f"beast{i}", [grp("off", head, at=[-x, -(H-.27), -(Z+.22)])], at=[x, H-.27, Z+.22], size=1.25))
    return ("Mass: a flat slab deck on cap beams over pairs of tapering square piers, a stone balustrade on each side, two carved beast heads under the front edge. Cut: slab joints, pierced panels. Repeats: piers, rail bays.",
            tags("bridge", ["stone bridge", "beam bridge", "slab bridge", "korean bridge", "footbridge"], M(Stone="granite"), setting=["palace", "garden", "town"]),
            [L("Stone", stone, .9)])


def pagoda_stone():
    st = []
    def block(n, y0, h, w, c=ST, **k): st.append(box(n, [0, y0+h/2, 0], [w, h, w], c, **k)); return y0+h
    def body(n, y0, h, w, panels=True):
        g = [box("core", [0, y0+h/2, 0], [w, h, w], ST)]
        st.append(grp(n, g))
        for ang in (0, 90, 180, 270):
            parts = [box("pil", [w/2-w*.07, y0+h/2, w/2], [w*.13, h, .09], ST_L, mirror="x"), box("top", [0, y0+h-.04, w/2], [w, .08, .08], ST_L), box("bot", [0, y0+.04, w/2], [w, .08, .08], ST_L)]
            if panels:
                parts += [box("mid", [0, y0+h/2, w/2], [w*.08, h, .08], ST_L),
                          grp("relief", [ball("halo", [0, y0+h*.62, w/2], [w*.17, w*.17, .06], ST_D), ball("head", [0, y0+h*.62, w/2+.025], [w*.08, w*.09, .09], ST_L),
                                         ball("body", [0, y0+h*.39, w/2], [w*.17, h*.38, .12], ST_L), ball("lap", [0, y0+h*.24, w/2], [w*.27, h*.15, .12], ST_L)], at=[w*.21, 0, 0], mirror="x")]
            st.append(turn(f"{n}_f{ang}", parts, ang))
        return y0+h
    y = block("ground", 0, .22, 3.3, ST_D)
    y = block("ground2", y, .20, 2.95, ST_L)
    y = body("plinth1", y, .34, 2.6, panels=False)
    y = block("cap1", y, .14, 2.78, ST_L, round=.06)
    y = body("plinth2", y, 1.0, 2.0)
    y = block("lip", y, .08, 2.18, ST_D)
    y = block("cap2", y, .17, 2.4, ST_L, round=.06)
    def eave(n, y, w):
        for i, f in enumerate((.60, .72, .84)): y = block(f"{n}_c{i}", y, .085, w*f, ST_L if i % 2 else ST)
        y0 = y
        y = block(n+"_lip", y, .11, w, ST_L)
        st.append(box(n+"_roof", [0, y+.14, 0], [w, .28, w], ST, cone=.52))
        for sx in (-1, 1):
            for sz in (-1, 1):
                st.append(spl(f"{n}_tip{sx}{sz}", [(sx*(w/2-.34), y+.04, sz*(w/2-.34), .045), (sx*(w/2-.12), y+.02, sz*(w/2-.12), .06), (sx*(w/2+.02), y+.11, sz*(w/2+.02), .035)], ST_L))
        y += .27
        return block(n+"_seat", y, .08, w*.46, ST_D)
    for i, (bw, bh, ew) in enumerate(((1.30, .95, 2.30), (1.05, .52, 1.95), (.88, .46, 1.65))):
        y = body(f"body{i}", y, bh, bw, panels=False)
        y = eave(f"eave{i}", y, ew)
    y = block("base_dew", y, .18, .48, ST_L, round=.08)
    prof = [[0, y], [.19, y], [.22, y+.08], [.20, y+.16], [.08, y+.20], [.07, y+.26]]
    yy = y+.26
    for k, r in enumerate((.22, .205, .19, .175, .16, .14)):
        prof += [[r*.95, yy+.02], [r, yy+.06], [r*.95, yy+.10], [.065, yy+.12], [.065, yy+.17]]; yy += .17
    prof += [[.14, yy+.04], [.06, yy+.10], [.05, yy+.16], [.11, yy+.22], [.08, yy+.29], [.02, yy+.40], [0, yy+.40]]
    for k in range(1, len(prof)):
        if prof[k][1] <= prof[k-1][1]: prof[k][1] = prof[k-1][1]+.004
    for i in range(0, len(prof)-1, 16): st.append(lathe(f"finial{i}", [0, 0, 0], prof[i:i+17], ST_L))
    return ("Mass: a two-step ground sill, a two-tier base with pilasters and carved seated figures, three storeys each with corner pilasters and a roof stone (stepped corbels below, sloping top, upturned corners), a tall ringed finial (lathe). Symmetry: four sided.",
            tags("pagoda", ["stone pagoda", "three storey pagoda", "seoktap", "temple tower", "stupa"], M(Stone="granite"), setting=["temple"]),
            [L("Stone", st, .9)])


# ================================================================ Norse roof pieces
from he14 import braid
NW, NL, ND, NG = "#8a5a36", "#a9764a", "#5e3c24", "#3a2517"


def pine(*n): return {k: {"material": "pine", "finish": ["carved"]} for k in n}
def norse(about, is_, aka, layers, mount="roof", **k):
    k.setdefault("setting", ["town", "home"])
    return about, tags(is_, aka, pine(*[l["name"] for l in layers]), mount=mount, **k), layers
def strip(n, a, b, w, t, c, z=0, **k):
    """Flat board in the xy plane from a to b, width w, thickness t."""
    dx, dy = b[0]-a[0], b[1]-a[1]
    return box(n, [(a[0]+b[0])/2, (a[1]+b[1])/2, z], [math.hypot(dx, dy), w, t], c, rotate=[0, 0, round(math.degrees(math.atan2(dy, dx)), 3)], **k)


def gable_foot():
    """Two bargeboards meeting in an inverted V, a ridge log running back and a little shingled roof behind."""
    top = (0, .66)
    half = [strip("board", (0, .60), (.66, -.06), .16, .10, NW), strip("field", (.06, .54), (.60, .0), .035, .04, ND, z=.055, mode="sub")]
    wood = [grp("boards", half, mirror="x"),
            grp("gable", [box("planks", [0, .26, -.08], [1.0, .56, .06], ND), seam("s", [.06, .26, -.08], [.01, 2, 1], NG, .016, repeat=lin(7, 1, 1, .14)),
                          strip("l", (-.64, -.06), (.02, .60), 2, 1, ND, mode="sub", z=0) if False else box("cl", [-.55, .66, 0], [1.6, .9, 1], ND, mode="sub", rotate=[0, 0, 45]),
                          box("cr", [.55, .66, 0], [1.6, .9, 1], ND, mode="sub", rotate=[0, 0, -45])]),
            box("ridge", [0, .60, -.29], [.13, .12, .46], NL, round=.25),
            grp("slopes", [box("under", [.30, .30, -.30], [.86, .06, .40], ND, rotate=[0, 0, -45]),
                           grp("rows", [cyl("sh", [0, 0, 0], .075, .035, NW, repeat=lin(1, 1, 4, 0, 0, .10))], at=[.14, .50, -.30], rotate=[0, 0, -45]),
                           grp("rows2", [cyl("sh", [0, 0, 0], .075, .035, NL, repeat=lin(1, 1, 3, 0, 0, .10))], at=[.27, .37, -.30], rotate=[0, 0, -45]),
                           grp("rows3", [cyl("sh", [0, 0, 0], .075, .035, NW, repeat=lin(1, 1, 4, 0, 0, .10))], at=[.40, .24, -.30], rotate=[0, 0, -45]),
                           grp("rows4", [cyl("sh", [0, 0, 0], .075, .035, NL, repeat=lin(1, 1, 3, 0, 0, .10))], at=[.52, .12, -.30], rotate=[0, 0, -45])], mirror="x")]
    return wood


def finial_spiral():
    wood = gable_foot()
    neck = [(.02, .50, 0, .115), (-.01, .72, 0, .10), (-.14, .92, 0, .085), (-.17, 1.12, 0, .09), (-.07, 1.29, 0, .11), (.10, 1.36, 0, .12)]
    def flat(n, shapes, t, c): return grp(n, shapes+[box("slab", [0, 1, 0], [3, 3, t], c, mode="intersect")])
    head = [spl("neck", neck, NW), spl("snout", [(.08, 1.37, 0, .12), (.22, 1.32, 0, .085), (.31, 1.23, 0, .07), (.31, 1.12, 0, .06), (.23, 1.09, 0, .048), (.19, 1.15, 0, .035)], NW, .04),
            spl("crest", [(.05, 1.43, 0, .08), (.20, 1.52, 0, .065), (.32, 1.50, 0, .055), (.33, 1.41, 0, .045), (.25, 1.40, 0, .032)], NW, .02),
            spl("jaw", [(-.02, 1.24, 0, .08), (.10, 1.14, 0, .05), (.16, 1.03, 0, .04), (.11, .97, 0, .032)], NW, .02)]
    wood.append(flat("dragon", head, .13, NW))
    wood.append(grp("carving", [spl("line_a", [(.02, .56, .066, .016), (.03, .72, .066, .016), (-.11, .86, .066, .016), (-.12, 1.00, .066, .016), (-.20, 1.14, .066, .016), (-.08, 1.24, .066, .016), (-.02, 1.33, .066, .016)], NL),
                                 spl("line_b", [(.01, .56, .072, .016), (-.08, .72, .072, .016), (.0, .86, .072, .016), (-.20, 1.00, .072, .016), (-.11, 1.14, .072, .016), (-.14, 1.26, .072, .016), (.02, 1.33, .072, .016)], NL),
                                 spl("brow", [(.0, 1.39, .07, .022), (.09, 1.45, .075, .022), (.18, 1.40, .07, .014)], NL),
                                 cyl("eyering", [.09, 1.36, .062], .055, .03, ND, axis="z", round=.3), ball("eye", [.09, 1.36, .085], .06, NL),
                                 spl("lip", [(.15, 1.30, .066, .014), (.25, 1.24, .066, .014), (.28, 1.15, .066, .012), (.24, 1.13, .066, .01)], NL)], mirror="z"))
    return norse("Mass: a small gable end (crossed bargeboards, ridge log, shingles) carrying a slim S-necked serpent head, flat cut from a plank, its snout, crest and jaw coiled. Carving: two crossing strands up the neck, eye ring, brow and lip ridges. Symmetry: z and boards in x.",
                 "finial", ["gable finial", "serpent finial", "dragon finial", "roof ornament", "viking finial"], [L("Wood", wood, .72)], style=["dragon"])


def finial_cross():
    wood = gable_foot()
    cy = 1.18
    wood.append(box("stem", [0, .66, .03], [.17, .42, .10], NW, round=.08))
    wood.append(grp("ring", [cyl("o", [0, cy, .0], .34, .09, NW, axis="z", round=.1), cyl("i", [0, cy, 0], .245, 1, ND, axis="z", mode="sub"), cyl("g", [0, cy, .05], .30, .03, ND, axis="z", mode="sub") if False else grp("groove", [cyl("go", [0, cy, .05], .302, .04, ND, axis="z"), cyl("gi", [0, cy, .05], .283, .1, ND, axis="z", mode="sub")], mode="sub")]))
    arm = [(.0, .065), (.46, .105)]
    for i, (ang, ln) in enumerate(((0, .45), (90, .45), (180, .45), (270, .52))):
        def put(u, v, h, a=ang): c_, s_ = math.cos(math.radians(a)), math.sin(math.radians(a)); return (u*c_-v*s_, cy+u*s_+v*c_, .072+h)
        kids = [poly("a", [(0, -.065), (ln, -.115), (ln, .115), (0, .065)], .13, NW, soft=.01),
                poly("f", [(.11, -.040), (ln-.04, -.075), (ln-.04, .075), (.11, .040)], .05, ND, soft=.004, at=[0, 0, .07], mode="sub")]
        wood.append(grp(f"arm{i}", kids, at=[0, cy, 0], rotate=[0, 0, ang]))
        wood.extend(braid(f"knot{i}", put, .13, ln-.06, .034, .016, 2, NL))
    wood += [cyl("boss", [0, cy, .03], .12, .13, NW, axis="z", round=.2), grp("boss_ring", [cyl("o", [0, cy, .10], .095, .03, NL, axis="z", round=.3), cyl("i", [0, cy, .10], .068, 1, NL, axis="z", mode="sub")]),
             box("gem", [0, cy, .10], [.065, .065, .05], NL, rotate=[0, 0, 45], round=.2)]
    return norse("Mass: a ring-headed cross standing on the crossed bargeboards of a small gable end. Cut: the ring's inside and groove, a sunk field in each flaring arm. Added: a two-strand plait in each arm, a ringed boss.",
                 "finial", ["gable cross", "ringed cross", "celtic cross finial", "church roof cross", "roof ornament"], [L("Wood", wood, .72)], setting=["church", "town"])


def bargeboard(carve):
    """A board 2.6 long rising at 42 degrees; carve(length, width) gives shapes in board coordinates (u along, v up, z face)."""
    A, ln, w = 42, 2.5, .34
    c, s = math.cos(math.radians(A)), math.sin(math.radians(A))
    y0 = ln/2*s+w/2*c+.02
    return grp("board", carve(ln, w), at=[0, y0, 0], rotate=[0, 0, A])


def bargeboard_stepped():
    def carve(ln, w):
        st = .36; m = 6
        kids = [box("plank", [0, -.02, 0], [ln, w, .09], NW),
                grp("steps", [box("tooth", [0, 0, 0], [st*.73, st*.73, .09], NL, rotate=[0, 0, 48])], at=[0, w/2-.06, 0], repeat=lin(m, 1, 1, st*1.09)),
                box("ends", [0, 0, 0], [ln, 2, 1], NW, mode="intersect")]
        kids = [grp("body", kids)]
        rails = [box("rail_t", [0, w/2-.075, .05], [ln-.02, .045, .035], NL, round=.2), box("rail_b", [0, -w/2+.015, .05], [ln-.02, .055, .035], NL, round=.2)]
        zz = []
        p = .30; k = int(ln/p)
        for j, (v, sz) in enumerate(((-.02, .17), (-.075, .09))):
            zz.append(grp(f"zig{j}", [box("up", [-p/4, v, 0], [p*.70*(1 if j == 0 else .6), .030, .035], NL, rotate=[0, 0, 45]), box("dn", [p/4, v, 0], [p*.70*(1 if j == 0 else .6), .030, .035], NL, rotate=[0, 0, -45])], at=[0, 0, .048], repeat=lin(k, 1, 1, p)))
        zz.append(box("diamond", [p/2, -.10, .048], [.055, .055, .035], NL, rotate=[0, 0, 45], repeat=None) if False else grp("dots", [box("d", [0, 0, 0], [.06, .06, .035], NL, rotate=[0, 0, 45])], at=[0, .075, .048], repeat=lin(k-1, 1, 1, p)))
        return kids+[grp("face", rails+zz, mirror="z")]
    return norse("Mass: a sloping plank whose upper edge is cut into level steps. Added: raised edge rails and a carved band of nested zigzags and diamonds on both faces. Repeats: steps, zigzags. Ends cut square.",
                 "bargeboard", ["stepped bargeboard", "gable board", "crow step board", "roof trim"], [L("Wood", [bargeboard(carve)], .75)])


def bargeboard_interlace():
    def carve(ln, w):
        kids = [grp("plank", [box("b", [0, 0, 0], [ln, w, .09], ND), box("sunk", [0, 0, .07], [ln-.14, w-.11, .08], ND, mode="sub", mirror=None), box("sunk2", [0, 0, -.07], [ln-.14, w-.11, .08], ND, mode="sub")]),
                box("rim", [0, w/2-.028, 0], [ln, .056, .11], NW, mirror="y", round=.15) if False else box("rim_t", [0, w/2-.028, 0], [ln, .056, .112], NW, round=.15),
                box("rim_b", [0, -w/2+.028, 0], [ln, .056, .112], NW, round=.15), box("rim_e", [ln/2-.035, 0, 0], [.07, w-.02, .108], NW, mirror="x")]
        for side, sg in (("f", 1), ("k", -1)):
            kids += braid(f"plait_{side}", lambda u, v, h, sg=sg: (u, v, sg*(.043+h)), -ln/2+.09, ln/2-.09, .072, .027, 7, NL)
        return kids
    return norse("Mass: a sloping plank with a raised rim and a sunk field on both faces. Added: an unbroken two-strand plait, over and under, running the length. Ends square.",
                 "bargeboard", ["interlace bargeboard", "knotwork board", "gable board", "roof trim", "carved plank"], [L("Wood", [bargeboard(carve)], .75)])


def shingle_panel(kind):
    Wd, n, p = 1.2, 6, .2
    rows = []
    ys = [1.10-.19*i for i in range(6)]
    for i, y in enumerate(ys):
        c = NW if i % 2 == 0 else NL; off = 0 if i % 2 == 0 else p/2; m = n if i % 2 == 0 else n+1
        body = [box("up", [0, .09, 0], [p-.012, .18 if i else .14, .034], c)]
        if kind == "diamond": body.append(grp("pt", [box("d", [0, 0, 0], [(p-.012)*.707, (p-.012)*.707, .034], c, rotate=[0, 0, 45])], at=[0, .002, 0]))
        else: body.append(cyl("pt", [0, .004, 0], (p-.012)/2, .034, c, axis="z"))
        rows.append(grp(f"row{i}", [grp("tilt", [grp("sh", body, repeat=lin(m, 1, 1, p))], rotate=[-4.5, 0, 0])], at=[0, y, .012]))
    rows.append(box("clip", [0, .65, 0], [Wd, 1.6, 1], NW, mode="intersect"))
    bottom = ys[-1]
    wood = [grp("courses", rows), box("backing", [0, (bottom+1.24)/2+.0, -.035], [Wd, 1.24-bottom+.0, .045], NG)]
    return wood


def shingles_diamond():
    return norse("Mass: a backing board hung with six courses of pointed shingles, each course half a shingle over from the last and tilted so its points stand proud. Repeats: shingles. Sides cut square so panels set side by side.",
                 "shingles", ["diamond shingles", "wooden shingles", "roof panel", "roof tiles", "pointed shingles"], [L("Wood", shingle_panel("diamond"), .8)])


def shingles_round():
    return norse("Mass: a backing board hung with six courses of round-tailed shingles, half a shingle over each course, tails proud. Repeats: shingles. Sides cut square so panels set side by side.",
                 "shingles", ["round shingles", "fish scale shingles", "wooden shingles", "roof panel", "scalloped shingles"], [L("Wood", shingle_panel("round"), .8)])


def hatch_smoke():
    A = 42; sl = 1.30; c_, s_ = math.cos(math.radians(A)), math.sin(math.radians(A))
    zf, zb = .50, .50-sl*c_; H = sl*s_
    P0 = lambda u, h=0: (0, u*s_+h*c_, zf-u*c_+h*s_)          # point u up the slope, h out from it
    def on(n, x, u, h, size, c, **k): q = P0(u, h); return box(n, [x, q[1], q[2]], size, c, rotate=[A, 0, 0], **k)
    hole_u, hole_l = .58, .46
    roof = grp("roof", [on("deck", 0, sl/2, -.03, [1.20, .06, sl], NW), on("hole", 0, hole_u, 0, [.54, .5, hole_l], NG, mode="sub"),
                        on("planks", 0, sl/2, -.02, [.01, .2, 3], NG, mode="seam", blend=.024, repeat=lin(7, 1, 1, .165))])
    frame = [on("fr_side", .30, hole_u, .025, [.07, .06, hole_l+.14], NL, mirror="x"), on("fr_low", 0, hole_u-hole_l/2-.035, .027, [.66, .064, .07], NL), on("fr_up", 0, hole_u+hole_l/2+.035, .027, [.66, .064, .07], NL),
             on("edge", .60, sl/2, -.02, [.09, .10, sl], ND, mirror="x"), on("ridge", 0, sl-.02, .03, [1.32, .09, .13], NL),
             box("back", [0, H/2-.03, zb+.02], [1.20, H-.04, .06], ND), seam("bs", [0, H/2, zb+.02], [.01, 2, 1], NG, .018, repeat=lin(7, 1, 1, .165))]
    side = [box("s", [.56, H/2, (zf+zb)/2], [.06, H, zf-zb], ND), seam("ss", [.56, H/2, (zf+zb)/2], [1, 2, .01], NG, .018, repeat=lin(1, 1, 6, 0, 0, .165)),
            box("cut", [.56, H/2, zf], [.5, 3, 2*math.hypot(zf, H)], ND, mode="sub") if False else on("cut", .56, sl/2, .5, [.5, 1.0, 3], ND, mode="sub")]
    frame.append(grp("sides", side, mirror="x"))
    # flap hinged on the upper frame, standing open
    B = 14                                                     # slope of the open flap: from the hinge down toward the front
    hu = hole_u+hole_l/2+.02; q = P0(hu, .08); fl = .58; cb, sb = math.cos(math.radians(B)), math.sin(math.radians(B))
    fp = lambda d, h=0: (q[1]-d*sb+h*cb, q[2]+d*cb+h*sb)
    def fbox(n, x, d, h, size, c, **k): y, z = fp(d, h); return box(n, [x, y, z], size, c, rotate=[B, 0, 0], **k)
    flap = [fbox("boards", 0, fl/2, 0, [.66, .045, fl], NL), fbox("fs", 0, fl/2, 0, [.009, .2, 1], ND, mode="seam", blend=.022, repeat=lin(5, 1, 1, .132)),
            fbox("batten_a", 0, .09, .035, [.66, .03, .07], NW), fbox("batten_b", 0, fl-.09, .035, [.66, .03, .07], NW)]
    y, z = fp(fl-.09, -.01); low = P0(hole_u-hole_l/2-.02, .0)
    flap.append(rod("prop", (.22, low[1], low[2]), (.22, y, z), .024, ND))
    wood = [roof, *frame]
    return norse("Mass: a plank roof slope on a back wall and two wedge sides. Cut: a square smoke hole and plank seams. Added: a frame, ridge board, and a plank flap hinged at the top of the hole, propped open with a stick (a part of its own). Smoke socket in the hole.",
                 "hatch", ["smoke hatch", "roof hatch", "skylight", "roof vent", "trapdoor"], [L("Wood", wood, .78), L("Wood_flap", flap, .78)],
                 sockets={"smoke": {"for": "smoke", "at": R(P0(hole_u, -.02)), "size": .4}},
                 parts={"flap": {"layers": ["Wood_flap"], "joint": "hinge", "pivot": R((0, q[1], q[2])), "axis": [1, 0, 0]}})


def pyramid_face(n, X1, X0, y0, y1, c, t=.05, plank=.14):
    """One plank face of a pyramid roof, facing +z: eave half width X1 at y0, rising to half width X0 at y1 (both square)."""
    run, rise = X1-X0, y1-y0; A = math.degrees(math.atan2(rise, run)); sl = math.hypot(run, rise)
    mid = [0, (y0+y1)/2, (X1+X0)/2]
    return grp(n, [box("slab", mid, [2*X1+.1, t, sl], c, rotate=[A, 0, 0]),
                   box("planks", [plank/2, mid[1], mid[2]], [.009, 2*rise+1, 2*X1], NG, mode="seam", blend=.024, repeat=lin(int(2*X1/plank), 1, 1, plank)),
                   box("mitre", [0, mid[1], 0], [3, 3, 3], c, mode="intersect", rotate=[0, 45, 0]) if False else grp("mitre", [box("m", [0, 0, 1.5*math.sqrt(2)], [3, 4, 3], c, rotate=[0, 45, 0])], at=[0, mid[1], 0], mode="intersect")])


def louvre_roof():
    wood = []
    X1, X0, y0, y1 = .88, .36, .06, .56
    cap_y0, cap_y1, C1 = 1.13, 1.72, .57
    for i, ang in enumerate((0, 90, 180, 270)):
        wood.append(turn(f"skirt{i}", [pyramid_face("f", X1, X0, y0, y1, NW if i % 2 == 0 else ND)], ang))
        wood.append(turn(f"cap{i}", [pyramid_face("f", C1, .0, cap_y0, cap_y1, NW if i % 2 == 0 else ND, t=.05, plank=.12)], ang))
    wood += [grp("hips", [rod("h", (X1+.0, y0+.015, X1+.0), (X0, y1+.02, X0), .037, NL), rod("h2", (C1, cap_y0+.012, C1), (0, cap_y1+.02, 0), .032, NL)], mirror="xz"),
             grp("eave", [box("e", [0, y0-.0, X1-.02], [2*X1, .055, .05], NL)], mirror="z"), grp("eave_s", [box("e", [X1-.02, y0, 0], [.05, .054, 2*X1], NL)], mirror="x"),
             box("sill", [0, y1+.01, 0], [.86, .08, .86], NL), box("head", [0, 1.10, 0], [.82, .09, .82], NL),
             box("corner", [.33, .84, .33], [.10, .52, .10], NW, mirror="xz"), box("core", [0, .83, 0], [.46, .52, .46], NG),
             box("slat_f", [0, .84, .32], [.58, .028, .13], NL, rotate=[32, 0, 0], mirror="z") if False else grp("slats_f", [box("s", [0, 0, 0], [.58, .028, .14], NL, rotate=[35, 0, 0])], at=[0, .835, .31], repeat=lin(1, 4, 1, 0, .115)),
             grp("slats_b", [box("s", [0, 0, 0], [.58, .028, .14], NL, rotate=[-35, 0, 0])], at=[0, .835, -.31], repeat=lin(1, 4, 1, 0, .115)),
             grp("slats_r", [box("s", [0, 0, 0], [.14, .028, .58], NL, rotate=[0, 0, -35])], at=[.31, .835, 0], repeat=lin(1, 4, 1, 0, .115)),
             grp("slats_l", [box("s", [0, 0, 0], [.14, .028, .58], NL, rotate=[0, 0, 35])], at=[-.31, .835, 0], repeat=lin(1, 4, 1, 0, .115)),
             box("point", [0, cap_y1+.04, 0], [.09, .14, .09], NL, cone=.8)]
    return norse("Mass: a square plank skirt roof, a turret of corner posts and sloping louvre slats on it, and a plank pyramid cap. Joints: plank seams, mitred faces with hip battens. Repeats: slats, planks. Smoke socket between the slats.",
                 "louvre", ["smoke louvre", "roof louvre", "roof turret", "smoke vent", "cupola"], [L("Wood", wood, .78)], sockets={"smoke": {"for": "smoke", "at": [0, .9, 0], "size": .5}})


def beam_head_dragon():
    def flat(n, shapes, t, c, **k): return grp(n, shapes+[box("slab", [0, .3, 0], [4, 3, t], c, mode="intersect")], **k)
    # drawn in profile: x forward, y up; turned at the end so that the head points to +z
    beam = [box("butt", [-.56, .22, 0], [.24, .40, .22], NW), spl("neck", [(-.52, .20, 0, .21), (-.30, .28, 0, .17), (-.10, .40, 0, .145), (.08, .50, 0, .16)], NW)]
    body = [flat("neck_flat", beam, .22, NW),
            box("back_face", [-.70, .22, 0], [.08, .48, .28], NL),
            ball("skull", [.09, .53, 0], [.36, .33, .27], NW, blend=.06),
            spl("upper", [(.14, .55, 0, .125), (.30, .53, 0, .085), (.44, .52, 0, .068), (.52, .53, 0, .072)], NW, .05),
            spl("lower", [(.06, .42, 0, .09), (.18, .32, 0, .058), (.32, .27, 0, .042), (.45, .29, 0, .036)], NW, .04),
            box("mouth", [.33, .405, 0], [.44, .085, .4], ND, mode="sub", rotate=[0, 0, 6])]
    paired = [spl("brow", [(.02, .66, .10, .040), (.14, .69, .125, .038), (.23, .62, .115, .022)], NL),
              ball("socket", [.13, .595, .122], [.11, .095, .05], ND), ball("eye", [.135, .595, .135], .062, NL), ball("pupil", [.15, .597, .163], .026, NG),
              spl("ear", [(.02, .65, .085, .055), (-.06, .73, .11, .048), (-.14, .80, .12, .012)], NW),
              spl("ear_in", [(.0, .68, .128, .018), (-.08, .755, .145, .008)], ND),
              spl("nostril", [(.52, .57, .045, .030), (.47, .60, .055, .030), (.43, .565, .06, .022), (.47, .545, .065, .014)], NL),
              spl("lip_up", [(.52, .475, .05, .020), (.36, .465, .07, .022), (.20, .465, .10, .024), (.10, .43, .115, .018), (.09, .37, .11, .010)], NL),
              spl("lip_low", [(.46, .305, .03, .016), (.30, .29, .048, .018), (.17, .345, .07, .02)], NL),
              spl("cheek_curl", [(.10, .50, .135, .018), (.01, .48, .14, .018), (-.02, .55, .135, .018), (.04, .575, .135, .015), (.055, .535, .14, .012)], NL),
              box("fang_up", [.47, .435, .045], [.045, .095, .040], "#e2d6b8", cone=.85, rotate=[180, 0, 0]),
              box("tooth_up", [.37, .445, .055], [.036, .058, .034], "#e2d6b8", cone=.85, rotate=[180, 0, 0]), box("tooth_up2", [.28, .448, .065], [.036, .055, .034], "#e2d6b8", cone=.85, rotate=[180, 0, 0]),
              box("fang_low", [.42, .345, .025], [.038, .07, .034], "#e2d6b8", cone=.85), box("tooth_low", [.32, .33, .035], [.03, .048, .03], "#e2d6b8", cone=.85),
              # carved scrolls on the neck: two strands crossing, ending in curls
              spl("vine_a", [(-.62, .16, .115, .022), (-.48, .28, .122, .022), (-.34, .20, .122, .022), (-.20, .30, .122, .022), (-.08, .44, .122, .022), (-.02, .38, .12, .018), (-.07, .34, .12, .012)], NL),
              spl("vine_b", [(-.62, .30, .122, .022), (-.48, .16, .116, .022), (-.36, .30, .116, .022), (-.22, .42, .126, .022), (-.12, .32, .116, .022), (-.18, .26, .12, .018), (-.23, .30, .12, .012)], NL)]
    teeth = [x for x in paired if x["name"].startswith(("fang", "tooth"))]; carved = [x for x in paired if x not in teeth]
    k = 1.18
    wood = [grp("turned", [grp("head", [grp("body", body), grp("detail", carved, mirror="z")])], rotate=[0, -90, 0])]
    bone = [grp("turned", [grp("teeth", teeth, mirror="z")], rotate=[0, -90, 0])]
    return norse("Mass: a squared beam end curving up into a flat-sided neck and a long-jawed head. Cut: the open mouth. Added: brow, eyes, ears, curled nostrils, lips, cheek curl, teeth, and crossing carved scrolls on the neck. Symmetry: left and right.",
                 "beam_end", ["dragon head", "carved beam end", "dragon carving", "viking dragon head", "corbel"], [L("Wood", wood+bone, .72)], mount="wall", style=["dragon"], depicts="dragon")


P = "korean/architecture/"
TYPES = {**{t: P+"buildings" for t in "house_two_storey bastion_square bastion_round terrace_stone storehouse_hanok granary_plank kitchen_house pagoda_stone".split()},
         "terrace_flower": P+"garden", "pond_square": P+"garden", "bridge_beam_stone": P+"bridges",
         **{t: "norse/architecture/roofs" for t in "finial_spiral finial_cross bargeboard_stepped bargeboard_interlace shingles_diamond shingles_round hatch_smoke louvre_roof".split()},
         "beam_head_dragon": "norse/architecture/carvings"}


def clean(x):
    if isinstance(x, dict): return {k: clean(v) for k, v in x.items() if v is not None}
    return [clean(v) for v in x] if isinstance(x, (list, tuple)) else x


def main(args):
    memo = ROOT / "_scratch/sh03/numbers.json"
    nums = json.load(open(memo)) if memo.exists() else {}
    done = []
    for t in args or TYPES:
        d = ROOT / TYPES[t] / t / "candidates"; d.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        about, tg, layers = globals()[t]()
        json.dump(clean({"about": about, "tags": tg, "layers": layers}), open(d / f"{nums[t]}.json", "w"), indent=1, default=float)
        done.append(f"{TYPES[t]}/{t}:{nums[t]}")
    json.dump(nums, open(memo, "w"))
    print(" ".join(done))


if __name__ == "__main__":
    main(sys.argv[1:])
