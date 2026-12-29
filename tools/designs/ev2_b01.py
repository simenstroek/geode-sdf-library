"""EV2 b01: ten buildings and shops. Also the shared shop helpers (batch b02 imports them).
Usage: python tools/designs/ev2_b01.py [type ...]   (writes candidates/c01.json)

Shared helpers (front wall face is z = zf, facing +Z; all sizes in metres):
  Bag()                     collects shapes per layer: bag.add(layer, shape, ...), bag.layers()
  shell(bag, ...)           hollow building body with roof well, returns the list of cuts (append windows to it)
  window(bag, cuts, ...)    framed window set into any wall (turn 0 front, 90 right, 180 back, -90 left)
  display(bag, cuts, ...)   deep shop window: dark recess, pane at the back, goods go in front of it
  door(bag, cuts, ...)      recessed glazed door in its own layers, returns the hinge part
  shopfront(bag, ...)       pilasters, blank sign fascia, cornice, riser panels
  awning_on(bag, ...)       striped scalloped canvas awning
  side_back(bag, cuts, ...) windows and a back door for the other three sides
  tags(...), write(...)
"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from redo10 import face, awning, plane, rod, poly, P, r4

GLASS, GLINT, DARKIN = "#5b8298", "#a8cadb", "#4a3a30"


# ---------------------------------------------------------------- shared helpers
class Bag:
    def __init__(self):
        self.d = {}
    def add(self, layer, *shapes):
        self.d.setdefault(layer, []).extend(shapes)
    def layers(self, rough=None):
        r = {"Clear_glass": (.08, .1), "Clear_glass_door": (.08, .1), "Steel": (.35, .6), "Gold": (.25, .9), "Gemstone": (.1, .1)}
        return [L(n, s, *r.get(n, (.75, 0))) for n, s in self.d.items() if s]


def tags(is_, aka, mats, parts=None, hollow=(), sockets=None, setting=("street", "town")):
    """mats: layer name -> material id (or a dict)."""
    lay = {}
    for n, m in mats.items():
        lay[n] = dict(m) if isinstance(m, dict) else {"material": m}
        if n in hollow: lay[n]["hollow"] = True
    t = {"schema": 1, "is": is_, "aka": aka, "mount": "ground", "setting": list(setting), "layers": lay}
    if parts: t["parts"] = parts
    if sockets: t["sockets"] = sockets
    return t


def write(d, cand, about, tg, layers):
    p = ROOT / d / "candidates"; p.mkdir(parents=True, exist_ok=True)
    tg["layers"] = {n: tg["layers"][n] for n in [l["name"] for l in layers]}
    clean = lambda x: {k: ([clean(q) for q in v] if k == "children" else v) for k, v in x.items() if v is not None}
    layers = [{**l, "shapes": [clean(x) for x in l["shapes"]]} for l in layers]
    json.dump({"about": about, "tags": tg, "layers": layers}, open(p / f"{cand}.json", "w"), indent=1)
    print(d.split("/")[-1], cand, "written")


def shell(bag, x0, x1, z0, z1, y0, y1, color, layer="Plaster", well=True, roof="#8f9296", coping=None, trim_layer="Concrete", cuts=None):
    """A block of walls from x0..x1, z0..z1, y0..y1 with a flat roof sunk behind a parapet. Returns the cut list."""
    cx, cz, w, d = (x0+x1)/2, (z0+z1)/2, x1-x0, z1-z0
    cuts = [] if cuts is None else cuts
    kids = [box("block", P(cx, (y0+y1)/2, cz), P(w, y1-y0, d), color)]
    if well:
        kids.append(box("roof_well", P(cx, y1, cz), P(w-.36, .7, d-.36), roof, mode="sub"))
    kids.append(grp("openings", cuts, mode="sub"))
    bag.add(layer, grp(f"walls_{len(bag.d.get(layer, []))}", kids))
    if coping:
        bag.add(trim_layer, grp(f"coping_{len(bag.d.get(trim_layer, []))}", [box("o", P(cx, y1+.02, cz), P(w+.16, .14, d+.16), coping), box("i", P(cx, y1, cz), P(w-.36, .5, d-.36), coping, mode="sub")]))
    return cuts


def window(bag, cuts, turn, x, y, z, w, h, frame="#f4efe2", sill="#e6ded0", bars=2, transom=True, glass=GLASS, depth=.34,
           frame_layer="Lumber", sill_layer="Concrete", name=None, lintel=True):
    """Window in a wall face at (x, y, z) facing `turn`."""
    n = name or f"w{len(bag.d.get('Clear_glass', []))}"
    put = lambda kids, **k: face(n, x, y, z, turn, kids, **k)
    cuts.append(put([box("hole", [0, 0, 0], [w, h, depth], DARKIN)]))
    k = [grp("ring", [box("o", [0, 0, -.045], [w+.02, h+.02, .10], frame), box("i", [0, 0, -.045], [w-.14, h-.14, .5], frame, mode="sub")])]
    for i in range(1, bars):
        k.append(box(f"mullion{i}", P(-w/2+w*i/bars, 0, -.05), [.055, r4(h-.10), .07], frame))
    if transom: k.append(box("transom", P(0, h*.2, -.052), [r4(w-.10), .055, .072], frame))
    bag.add(frame_layer, put(k))
    bag.add("Clear_glass", put([box("pane", [0, 0, -.11], [r4(w-.04), r4(h-.04), .03], glass), box("glint", P(-w*.2, 0, -.092), [r4(w*.09), r4(h*.55), .008], GLINT, rotate=[0, 0, -28])]))
    if sill:
        kids = [box("sill", P(0, -h/2-.04, .05), [r4(w+.16), .09, .16], sill)]
        if lintel: kids.append(box("lintel", P(0, h/2+.06, .025), [r4(w+.14), .12, .09], sill))
        bag.add(sill_layer, put(kids))


def display(bag, cuts, x, y, z, w, h, frame, back="#5d4a3c", depth=.8, mullions=1, transom=None, name="display", frame_layer="Lumber"):
    """A deep shop window at (x, y) in the front face z. The recess floor is at y-h/2, goods stand there, from z-depth+.1 to z-.1.
    The pane is at the back so the goods stay seen; only slim bars cross the front."""
    put = lambda kids, **k: face(name, x, y, z, 0, kids, **k)
    cuts.append(put([box("hole", [0, 0, 0], P(w, h, 2*depth), back)]))
    k = [grp("ring", [box("o", [0, 0, -.02], P(w+.08, h+.08, .12), frame), box("i", [0, 0, 0], P(w-.10, h-.10, .5), frame, mode="sub")])]
    for i in range(1, mullions+1):
        k.append(box(f"mullion{i}", P(-w/2+w*i/(mullions+1), 0, -.02), [.05, r4(h-.06), .05], frame))
    if transom: k.append(box("transom", P(0, h*transom, -.02), [r4(w-.06), .05, .052], frame))
    bag.add(frame_layer, put(k))
    bag.add("Clear_glass", put([box("pane", P(0, 0, -depth+.02), P(w+.02, h+.02, .06), "#7fa3b3"),
                                box("glint", P(-w*.28, h*.05, -depth+.055), P(w*.07, h*.62, .01), "#bdd8e2", rotate=[0, 0, -30]),
                                box("glint2", P(-w*.28+w*.12, h*.03, -depth+.055), P(w*.025, h*.45, .01), "#bdd8e2", rotate=[0, 0, -30])]))


def door(bag, cuts, x, z, w, h, color, dark, y0=.14, knob="#d9b451", trim=True, glazed=True, name="door", transom_h=0):
    """A recessed door (hinged on its left) in the front face z, foot at y0. Returns the part entry."""
    cy = y0+h/2
    cuts.append(box(name+"_hole", P(x, cy+transom_h/2, z), P(w+.04, h+transom_h+.02, .50), DARKIN, mode="add"))
    leaf = [box("slab", P(x, cy, z-.12), P(w, h, .08), color),
            box("panel_cut", P(x, y0+h*.20, z-.075), P(w-.34, h*.22, .03), dark, mode="sub")]
    if glazed: leaf.append(box("glazing", P(x, y0+h*.64, z-.12), P(w-.26, h*.54, .4), dark, mode="sub"))
    kids = [grp("leaf", leaf), box("raised", P(x, y0+h*.20, z-.085), P(w-.48, h*.14, .03), color),
            box("plate", P(x+w/2-.14, y0+h*.44, z-.075), [.07, .22, .03], knob), ball("knob", P(x+w/2-.14, y0+h*.45, z-.03), .09, knob)]
    bag.add("Wood_door", grp(name, kids))
    if glazed:
        bag.add("Clear_glass_door", grp(name+"_glass", [box("pane", P(x, y0+h*.64, z-.13), P(w-.22, h*.56, .03), "#6f95a8"),
                                                       box("glint", P(x-w*.1, y0+h*.64, z-.11), P(w*.07, h*.4, .01), GLINT, rotate=[0, 0, -28])]))
    if transom_h:
        bag.add("Clear_glass", box(name+"_fanlight", P(x, y0+h+transom_h/2+.02, z-.12), P(w, transom_h-.04, .03), "#6f95a8"))
        bag.add("Lumber", box(name+"_bar", P(x, y0+h+.035, z-.06), P(w+.1, .09, .14), dark))
    if trim:
        th = h+transom_h
        bag.add("Lumber", grp(name+"_frame", [box("o", P(x, y0+th/2+.03, z), P(w+.22, th+.12, .12), color), box("i", P(x, y0+th/2-.05, z), P(w+.02, th+.1, .6), dark, mode="sub")]))
    part = {"layers": ["Wood_door"]+(["Clear_glass_door"] if glazed else []), "joint": "hinge", "pivot": P(x-w/2, cy, z-.12), "axis": [0, 1, 0]}
    return part


def pilaster(bag, x, z, h, w, color, light, layer="Lumber", name="pil"):
    bag.add(layer, grp(name, [box("base", P(0, .22, .03), P(w+.12, .44, .24), color), box("shaft", P(0, h/2, 0), P(w, h, .18), color),
                              box("sunk", P(0, h*.45, .09), P(w*.5, h*.52, .05), light, mode="sub"), box("top", P(0, h*.84, .09), P(w*.5, w*.7, .05), light, mode="sub"),
                              box("neck", P(0, h-.30, .03), P(w+.08, .07, .24), light), box("cap", P(0, h-.07, .04), P(w+.14, .14, .28), color)], at=P(x, .1, z)))


def shopfront(bag, width, zf, h, color, light, dark, sign="#efe4c8", pil=.36, layer="Lumber", cornice=True, fascia_y=None, fascia_h=.62):
    """Pilasters at both ends, a blank sign board under a stepped cornice. h = top of the pilasters above the pavement (.1)."""
    for s in (-1, 1):
        pilaster(bag, s*(width/2-pil/2), zf+.05, h, pil, color, light, layer, f"pil{int(s > 0)}")
    fy = fascia_y or h+.1-fascia_h/2-.34
    inner = width-2*pil
    bag.add(layer, grp("fascia", [box("back", P(0, fy, zf+.05), P(inner, fascia_h+.14, .10), color),
                                  box("sunk", P(0, fy, zf+.11), P(inner-.24, fascia_h-.08, .08), dark, mode="sub")]),
            box("sign_board", P(0, fy, zf+.075), P(inner-.34, fascia_h-.18, .05), sign))
    if cornice:
        y = h+.1
        bag.add(layer, grp("cornice", [box("bed", P(0, y+.04, zf+.07), P(width+.10, .10, .24), light), box("main", P(0, y+.17, zf+.13), P(width+.30, .18, .36), color),
                                       box("cap", P(0, y+.30, zf+.15), P(width+.42, .09, .44), light)]))


def riser(bag, x, zf, w, y0, y1, color, dark, layer="Lumber", name="riser"):
    """The panelled base under a shop window, with its sill."""
    bag.add(layer, grp(name, [box("body", P(0, (y0+y1)/2, .04), P(w, y1-y0, .12), color),
                              box("sunk", P(0, (y0+y1)/2, .11), P(w-.30, (y1-y0)-.24, .06), dark, mode="sub"),
                              box("field", P(0, (y0+y1)/2, .085), P(w-.52, (y1-y0)-.44, .03), color),
                              box("sill", P(0, y1+.02, .09), P(w+.10, .09, .26), color)], at=P(x, 0, zf)))


def awning_on(bag, x0, x1, yt, zf, ca, cb, depth=.85, drop=.5, layer="Canvas", name="awn", valance=.16, w=.30):
    bag.add(layer, face(name, 0, 0, zf, 0, awning(name, x0, x1, yt, depth, drop, ca, cb, w=w, valance=valance)))
    for x in (x0+.04, x1-.04):
        bag.add("Steel", rod(f"{name}_arm{int(x > 0)}{round(x*10)}", (x, yt-drop-.42, zf-.14), (x, yt-drop+.02, zf+depth-.05), .028, "#3b4046"))


def steps(bag, x, zf, w, y1=.14, color="#c4bfb3"):
    bag.add("Concrete", box("step", P(x, y1/2+.02, zf+.20), P(w, y1, .40), color))


def side_back(bag, cuts, x0, x1, z0, h, frame="#f4efe2", sill="#e6ded0", zs=(-.9, -3.0), y=1.9, ww=.9, wh=1.1, door_x=None, door_color="#6e4a34", back=True):
    """Windows on both sides, windows and a plain back door at the back."""
    for i, z in enumerate(zs):
        window(bag, cuts, 90, x1, y, z, ww, wh, frame, sill, name=f"wr{i}{round(y*10)}")
        window(bag, cuts, -90, x0, y, z, ww, wh, frame, sill, name=f"wl{i}{round(y*10)}")
    if back:
        cx = (x0+x1)/2
        dx = cx+(x1-x0)*.22 if door_x is None else door_x
        cuts.append(box("back_hole", P(dx, 1.18, z0), [1.0, 2.12, .24], DARKIN))
        bag.add("Lumber", grp("back_door", [box("leaf", P(dx, 1.16, z0+.07), [.98, 2.10, .08], door_color), box("p1", P(dx, 1.65, z0+.015), [.62, .76, .03], door_color),
                                            box("p2", P(dx, .66, z0+.015), [.62, .76, .03], door_color), ball("knob", P(dx-.34, 1.1, z0), .09, "#d9b451")]))
        window(bag, cuts, 180, cx-(x1-x0)*.20, y, z0, ww*1.2, wh, frame, sill, name=f"wb{round(y*10)}")


def roof_units(bag, y, spots, metal="#b9c0c6", dark="#6a7077"):
    for i, (x, z, w, d) in enumerate(spots):
        bag.add("Steel_roof", grp(f"unit{i}", [box("skid", [0, .04, 0], P(w+.1, .08, d+.1), dark), box("case", [0, .32, 0], P(w, .50, d), metal),
                                               box("lid", [0, .60, 0], P(w+.08, .08, d+.08), dark),
                                               box("louvre", P(0, .30, d/2), P(w*.7, .05, .06), dark, mode="sub", repeat=lin(1, 3, 1, 0, .11, 0))], at=P(x, y, z)))


def pot(bag, name, x, y, z, color, r=.22, h=.38, layer="Terracotta"):
    bag.add(layer, grp(name, [lathe("pot", [0, h/2, 0], [[r*.68, -h/2], [r*.95, h*.32], [r*1.1, h*.34], [r*1.1, h/2], [0, h/2+.004]], color),
                              cyl("hole", [0, h-.02, 0], r*.85, .12, "#4a3326", mode="sub")], at=P(x, y, z)))


def pavement(bag, w, z0, z1, x=0, color="#b4b0a8", joint="#8d8980", h=.14):
    n = max(2, round(w/1.4))
    bag.add("Concrete", grp("pavement", [box("slab", P(x, h/2, (z0+z1)/2), P(w, h, z1-z0), color),
                                         box("joints", P(x, h, (z0+z1)/2), P(.025, .05, z1-z0+.1), joint, mode="sub", repeat=lin(n-1, 1, 1, w/n, 0, 0))]))


# ================================================================= 1 barber shop
def barber_shop():
    D = "everyday/architecture/buildings/barber_shop"
    WO, WOL, WOD, BRICK, MORTAR, GOLD = "#7a4a2b", "#a8724a", "#4a2a18", "#a9563d", "#cfae94", "#d9b451"
    b = Bag()
    HW, ZF, ZB, H = 3.75, 1.3, -3.4, 4.55
    cuts = shell(b, -HW+.06, HW-.06, ZB, ZF, .08, H, BRICK, "Brick", coping="#8a6a55")
    b.add("Brick", box("courses", P(0, H/2, (ZF+ZB)/2), P(2*HW+.2, .02, ZF-ZB+.2), MORTAR, mode="seam", blend=.014, repeat=lin(1, 14, 1, 0, .30, 0)))
    display(b, cuts, 1.13, 1.93, ZF, 4.0, 2.22, WOD, back="#8a6a4c", depth=1.0, mullions=0)
    part = door(b, cuts, -2.20, ZF, 1.10, 2.35, WO, WOD, transom_h=.55)
    shopfront(b, 2*HW+.06, ZF, 4.28, WO, WOL, WOD, sign="#34404d", pil=.46, fascia_h=.72)
    riser(b, 1.13, ZF, 4.0, .14, .80, WO, WOD)
    # posts between door and window
    b.add("Lumber", box("mid_post", P(-1.23, 1.75, ZF+.06), [.22, 3.2, .14], WO), box("head_rail", P(.14, 3.19, ZF+.07), [6.5, .12, .16], WOL),
          box("over_window", P(1.13, 3.31, ZF+.05), [4.3, .14, .1], WOD))
    # inside the window: mirror on the back, counter, barber chair
    back = ZF-1.0
    b.add("Lumber", grp("counter", [box("top", [0, 1.28, back+.22], [1.9, .09, .38], WOL), box("legs", [-.85, 1.05, back+.22], [.10, .45, .3], WO, mirror="x"),
                                    box("mframe", [0, 1.98, back+.08], [1.55, 1.12, .08], WOD)], at=[.45, 0, 0]))
    b.add("Clear_glass", box("mirror", P(.45, 1.98, back+.125), [1.36, .94, .03], "#cfe3ea"), box("mirror_glint", P(.2, 2.0, back+.145), [.09, .72, .008], "#f2fbff", rotate=[0, 0, -30]))
    for i, (x, c, h) in enumerate(((-.2, "#4ba3c7", .24), (0, "#e8e3d4", .18), (.95, "#c9553f", .28), (1.14, "#4f9e6b", .20))):
        b.add("Plastic", cyl(f"tonic{i}", P(x, 1.32+h/2, back+.24), .065, h, c, round=.3), cyl(f"tcap{i}", P(x, 1.32+h+.03, back+.24), .03, .07, "#3b4046"))
    CH = grp("barber_chair", [cyl("foot", [0, .05, 0], .32, .10, "#c3cbd2", round=.3), cyl("post", [0, .25, 0], .09, .36, "#c3cbd2"),
                              box("seat", [0, .50, .02], [.70, .18, .60], "#8c3a2c", round=.3), box("back", [-.02, .98, -.28], [.66, .80, .18], "#8c3a2c", round=.3, rotate=[-9, 0, 0]),
                              box("head", [-.02, 1.52, -.37], [.36, .24, .16], "#8c3a2c", round=.5), box("arm", [.40, .72, .02], [.13, .09, .56], "#3b2a22", round=.3, mirror="x"),
                              box("armpost", [.40, .60, .14], [.07, .22, .07], "#c3cbd2", mirror="x"), box("footrest", [0, .22, .48], [.42, .06, .22], "#c3cbd2", rotate=[25, 0, 0])],
             at=[1.85, .82, back+.55], rotate=[0, -28, 0])
    b.add("Leather", CH)
    # ---- barber poles: white with slanting red and blue bands
    def pole(n, x, z, y0, y1, r):
        h, m = y1-y0, (y0+y1)/2
        def stripes(nm, col, off):
            return grp(nm, [cyl("core", [0, m, 0], r+.006, h, col),
                            grp("slabs", [grp("s", [box("slab", [0, 0, 0], [r*3, .075, r*4], col, rotate=[0, 0, 32])], at=[0, m+off-.07, 0], repeat=lin(1, int((h+.2)/.30)+1, 1, 0, .30, 0))], mode="intersect")])
        return grp(n, [cyl("white", [0, m, 0], r, h, "#f6f3ea"), stripes("red", "#c4382f", 0), stripes("blue", "#2f5f9e", .15),
                       cyl("cap_lo", [0, y0-.04, 0], r+.035, .10, "#c3cbd2", round=.3), cyl("cap_hi", [0, y1+.04, 0], r+.035, .10, "#c3cbd2", round=.3),
                       ball("knob_hi", [0, y1+.11, 0], r*1.5, "#c3cbd2"), ball("knob_lo", [0, y0-.11, 0], r*1.2, "#c3cbd2")], at=P(x, 0, z))
    b.add("Plastic", pole("pole_door", -HW+.08, ZF+.52, 1.65, 2.80, .17),
          pole("pole_win_l", -.72, ZF-.14, .98, 2.90, .085), pole("pole_win_r", 2.98, ZF-.14, .98, 2.90, .085))
    b.add("Steel", rod("bracket_hi", (-HW+.2, 2.90, ZF+.1), (-HW+.08, 2.90, ZF+.52), .035, "#3b4046"), rod("bracket_lo", (-HW+.2, 1.55, ZF+.1), (-HW+.08, 1.55, ZF+.52), .035, "#3b4046"))
    side_back(b, cuts, -HW+.06, HW-.06, ZB, H, frame=WOL, zs=(-.3, -2.1))
    pavement(b, 2*HW+.5, ZF-.4, ZF+.75)
    pavement(b, 2*HW+.3, ZB-.2, ZF-.4)
    b.d["Concrete"][-1]["name"] = "pavement_back"
    roof_units(b, H-.34, [(-1.6, -1.9, 1.0, .8), (1.4, -.5, .7, .6)])
    mats = {"Brick": "brick", "Concrete": "concrete", "Lumber": {"material": "lumber", "finish": ["painted"]}, "Wood_door": "wood", "Clear_glass_door": "clear_glass",
            "Clear_glass": "clear_glass", "Plastic": "plastic", "Leather": "leather", "Steel": "steel", "Steel_roof": "steel"}
    tg = tags("barber_shop", ["barber shop", "barbershop", "barber", "hairdresser"], mats, parts={"door": part}, hollow=("Brick", "Concrete", "Steel_roof"))
    write(D, "c01", "Barber shop: brown wood shopfront on a brick box, blank slate sign under a cornice, deep window with mirror, tonic bottles and a red barber chair, striped poles beside window and door.", tg, b.layers())


# ================================================================= 2 beach hut
def beach_hut():
    D = "everyday/architecture/buildings/beach_hut"
    COLS = ["#d8d36a", "#8fc0d6", "#eceee4", "#e38a6c", "#9fd0c3", "#ecd27a"]
    SALMON, BLUE, BLUE_D, WOOD, WOOD_D = "#d9685a", "#5b9fc4", "#3f7fa3", "#c49a63", "#9a7445"
    b = Bag()
    HW, ZB, ZF, ZP, FL, WH = 1.10, -1.25, .35, 1.15, .72, 1.95
    top = FL+WH
    n = 9; bh = WH/n
    cuts = []
    def boards(nm, at, size, shift):
        for i in range(n):
            s = list(size); s[1] = bh-.012
            cuts_ = []
            b.add("Lumber", box(f"{nm}{i}", P(at[0], FL+bh*(i+.5), at[2]), P(*s), COLS[(i+shift) % len(COLS)]))
    boards("left", (-HW+.04, 0, (ZB+ZF)/2), (.08, 0, ZF-ZB), 0)
    boards("right", (HW-.04, 0, (ZB+ZF)/2), (.08, 0, ZF-ZB), 0)
    boards("backwall", (0, 0, ZB+.04), (2*HW-.02, 0, .08), 0)
    b.add("Lumber", grp("front_boards", [grp("rows", [box(f"f{i}", P(0, FL+bh*(i+.5), ZF-.04), P(2*HW-.02, bh-.012, .08), COLS[(i+2) % len(COLS)]) for i in range(n)]),
                                         box("door_hole", P(0, FL+.82, ZF), [.82, 1.66, .4], WOOD_D, mode="sub")]))
    b.add("Lumber", box("inner_core", P(0, FL+WH/2, (ZB+ZF)/2), P(2*HW-.10, WH-.02, ZF-ZB-.10), "#b9a78a"),
          box("corner", P(HW, FL+WH/2, ZF), [.10, WH, .10], "#eceee4", mirror="x"), box("corner_b", P(HW, FL+WH/2, ZB), [.10, WH, .10], "#eceee4", mirror="x"))
    # ---- door
    b.add("Wood_door", box("leaf", P(0, FL+.82, ZF-.035), [.78, 1.62, .07], SALMON), box("v_grooves", P(0, FL+.82, ZF+.005), [.018, 1.5, .03], "#b34e43", mode="sub", repeat=lin(2, 1, 1, .26, 0, 0)),
          ball("knob", P(.27, FL+.8, ZF+.02), .08, "#e6c060"))
    b.add("Lumber", grp("door_frame", [box("o", P(0, FL+.87, ZF+.01), [.96, 1.74, .07], BLUE), box("i", P(0, FL+.80, ZF), [.80, 1.66, .4], BLUE_D, mode="sub")]))
    # ---- gable ends: horizontal boards cut to the roof slope
    rise = .72
    half = HW+.02
    for nm, z, sh in (("gable_f", ZF-.04, 3), ("gable_b", ZB+.04, 3)):
        kids = []
        m = 4; gh = rise/m
        for i in range(m):
            lo, hi = half*(1-i/m), max(.02, half*(1-(i+1)/m))
            y0_, y1_ = top+gh*i, top+gh*(i+1)-.012
            kids.append(poly(f"g{i}", [(-lo, y0_), (lo, y0_), (hi, y1_), (-hi, y1_)], z-.04, z+.04, COLS[(i+sh) % len(COLS)]))
        b.add("Lumber", grp(nm, kids))
    # ---- roof: striped planks running down both slopes
    ex, ey = HW+.28, top-.19     # eave
    ry = top+rise+.10            # ridge
    ang = math.degrees(math.atan2(ry-ey, ex)); sl = math.hypot(ex, ry-ey)
    z0, z1 = ZB-.18, ZP+.14
    m = 11; pw = (z1-z0)/m
    for s in (-1, 1):
        kids = [box(f"p{i}", P(0, 0, z0+pw*(i+.5)), P(sl, .07, pw-.012), ["#8fc0d6", "#eceee4", "#ecd27a", "#8fc0d6"][i % 4]) for i in range(m)]
        kids += [box("barge_f", P(0, .035, z1+.02), P(sl+.10, .17, .09), SALMON), box("barge_b", P(0, .035, z0-.02), P(sl+.10, .17, .09), SALMON),
                 box("eave", P(s*(sl/2), 0, (z0+z1)/2), P(.09, .12, z1-z0), SALMON)]
        b.add("Lumber_roof", grp(f"slope{int(s > 0)}", kids, at=P(s*ex/2, (ry+ey)/2, 0), rotate=[0, 0, r4(-s*ang)]))
    b.add("Lumber_roof", box("ridge", P(0, ry+.04, (z0+z1)/2), P(.16, .12, z1-z0+.08), SALMON),
          grp("finial", [box("post", [0, .10, 0], [.09, .24, .09], SALMON), ball("knob", [0, .25, 0], .13, SALMON)], at=P(0, ry+.02, z1+.02)))
    # ---- porch: deck, posts, beam, railing
    deck = [box("deck", P(0, FL-.06, (ZB+ZP)/2), P(2*HW+.14, .12, ZP-ZB+.06), WOOD),
            box("gaps", P(0, FL, ZP-.4), [2.6, .03, .014], WOOD_D, mode="sub", repeat=lin(1, 1, 5, 0, 0, .18))]
    b.add("Wood", grp("floor", deck), box("skirt", P(0, FL-.17, (ZB+ZP)/2), P(2*HW+.02, .12, ZP-ZB-.08), WOOD_D))
    for i, (x, z) in enumerate(((-1.02, ZB+.14), (1.02, ZB+.14), (-1.02, ZP-.12), (1.02, ZP-.12), (-1.02, -.05), (1.02, -.05))):
        b.add("Wood", box(f"stilt{i}", P(x, (FL-.1)/2, z), P(.15, FL-.1, .15), WOOD_D))
    for s in (-1, 1):
        x = s*(HW-.06)
        b.add("Lumber", box(f"porch_post{int(s > 0)}", P(x, FL+.96, ZP-.06), [.11, 1.94, .11], BLUE),
              grp(f"rail_side{int(s > 0)}", [box("top", P(x, FL+.72, (ZF+ZP)/2-.03), P(.08, .07, ZP-ZF), BLUE), box("low", P(x, FL+.12, (ZF+ZP)/2-.03), P(.06, .06, ZP-ZF), BLUE),
                                             box("bal", P(x, FL+.42, (ZF+ZP)/2-.03), [.05, .56, .05], BLUE, repeat=lin(1, 1, 4, 0, 0, .17))]),
              grp(f"rail_front{int(s > 0)}", [box("top", P(s*.74, FL+.72, ZP-.06), [.62, .07, .08], BLUE), box("low", P(s*.74, FL+.12, ZP-.06), [.62, .06, .06], BLUE),
                                              box("bal", P(s*.72, FL+.42, ZP-.06), [.05, .56, .05], BLUE, repeat=lin(3, 1, 1, s*.14, 0, 0)),
                                              box("newel", P(s*.44, FL+.42, ZP-.06), [.09, .80, .09], BLUE)]))
    b.add("Lumber", box("beam", P(0, top-.05, ZP-.06), [2*HW, .13, .11], BLUE), box("beam_side", P(HW-.06, top-.05, (ZF+ZP)/2-.03), P(.09, .11, ZP-ZF), BLUE, mirror="x"))
    # ---- steps
    for i in range(4):
        y = FL-.17*(i+1)
        b.add("Wood", box(f"tread{i}", P(0, y, ZP+.10+.19*i), [.80, .07, .25], WOOD))
    for s in (-1, 1):
        b.add("Wood", rod(f"stringer{int(s > 0)}", (s*.43, FL-.10, ZP-.02), (s*.43, .06, ZP+.76), .06, WOOD_D))
    # windows at the sides
    for s in (-1, 1):
        x = s*(HW+.005)
        b.add("Lumber", grp(f"wframe{int(s > 0)}", [box("o", P(x, FL+1.15, -.55), [.08, .62, .62], "#eceee4"), box("i", P(x, FL+1.15, -.55), [.3, .48, .48], BLUE_D, mode="sub"),
                                                   box("barv", P(x, FL+1.15, -.55), [.06, .50, .04], "#eceee4"), box("barh", P(x, FL+1.15, -.55), [.062, .04, .50], "#eceee4")]))
        b.add("Clear_glass", box(f"pane{int(s > 0)}", P(s*(HW-.012), FL+1.15, -.55), [.03, .52, .52], GLASS))
    mats = {"Lumber": {"material": "lumber", "finish": ["painted"]}, "Lumber_roof": {"material": "lumber", "finish": ["painted"]}, "Wood": "wood", "Wood_door": {"material": "wood", "finish": ["painted"]}, "Clear_glass": "clear_glass"}
    part = {"layers": ["Wood_door"], "joint": "hinge", "pivot": [-.39, FL+.82, ZF-.035], "axis": [0, 1, 0]}
    tg = tags("beach_hut", ["beach hut", "beach cabin", "bathing hut", "changing hut"], mats, parts={"door": part}, hollow=("Lumber",), setting=("harbour",))
    write(D, "c01", "Beach hut: striped board walls on stilts, striped plank gable roof with salmon barge boards, blue porch railing and posts, salmon door, wooden steps.", tg, b.layers())


# ================================================================= 3 butcher
def butcher():
    D = "everyday/architecture/buildings/butcher"
    RED, REDL, REDD, BRICK, MORTAR, CREAM = "#9e3430", "#b84a40", "#6e201f", "#c9866a", "#e8cdb6", "#f2e8d2"
    b = Bag()
    HW, ZF, ZB, H = 3.7, 1.3, -3.3, 6.5
    cuts = shell(b, -HW+.06, HW-.06, ZB, ZF, .08, H, BRICK, "Brick", well=False)
    b.add("Brick", box("courses", P(0, 3.3, (ZF+ZB)/2), P(2*HW+.2, .02, ZF-ZB+.2), MORTAR, mode="seam", blend=.014, repeat=lin(1, 20, 1, 0, .29, 0)))
    part = door(b, cuts, -2.28, ZF, 1.10, 2.30, RED, REDD, transom_h=.55)
    display(b, cuts, 1.05, 1.98, ZF, 3.95, 2.18, REDD, back="#d9c3a5", depth=1.0, mullions=0)
    shopfront(b, 2*HW+.04, ZF, 4.05, RED, REDL, REDD, sign=CREAM, pil=.46, fascia_h=.66)
    riser(b, 1.05, ZF, 3.95, .14, .86, RED, REDD)
    b.add("Lumber", box("mid_post", P(-1.29, 1.7, ZF+.06), [.24, 3.1, .14], RED), box("head_rail", P(.14, 3.16, ZF+.07), [6.4, .12, .16], REDL))
    awning_on(b, -.98, 3.08, 3.18, ZF+.12, "#c63d34", "#f6efdd", depth=.75, drop=.42)
    # ---- upper storey: two sash windows, stone band, gabled parapet
    for x in (-1.9, 0, 1.9):
        window(b, cuts, 0, x, 5.35, ZF, .85, 1.20, CREAM, "#e6ded0", bars=2, name=f"up{round(x)+3}")
    b.add("Concrete", box("cornice_top", P(0, H+.05, (ZF+ZB)/2), P(2*HW+.14, .20, ZF-ZB+.14), "#d8cfbd"),
          grp("gable_cap", [box("s", P(1.05, H+.62, ZF-.14), [2.42, .17, .46], "#d8cfbd", rotate=[0, 0, -24.5])], mirror="x"),
          box("gable_apex", P(0, H+1.17, ZF-.14), [.34, .34, .5], "#d8cfbd"), ball("apex_ball", P(0, H+1.46, ZF-.14), .32, "#d8cfbd"))
    b.add("Brick", poly("gable", [(-2.15, H+.05), (2.15, H+.05), (0, H+1.03)], ZF-.30, ZF, BRICK),
          box("chimney", P(2.5, H+.55, ZB+.9), [.6, 1.1, .6], "#a9563d"), box("chimney_cap", P(2.5, H+1.12, ZB+.9), [.76, .14, .76], "#8a4632"))
    b.add("Brick", cyl("bull_eye_ring", P(0, H+.38, ZF), .30, .10, MORTAR, axis="z"))
    b.add("Clear_glass", cyl("bull_eye", P(0, H+.38, ZF+.055), .21, .04, GLASS, axis="z"))
    # ---- the window: two shelves, trays of cuts, sausages and hams on a rail
    back = ZF-1.0
    b.add("Steel", box("shelf", P(1.05, 1.66, ZF-.62), [3.95, .06, .52], "#c3cbd2"), box("counter", P(1.05, .98, ZF-.45), [3.95, .10, .80], "#e9edf0"),
          rod("rail", (-.93, 2.67, ZF-.45), (3.03, 2.67, ZF-.45), .03, "#c3cbd2"))
    for i, x in enumerate((-.45, .55, 1.55, 2.55)):
        t = grp(f"tray{i}", [cyl("dish", [0, .04, 0], .43, .08, "#c3cbd2", round=.3), cyl("well", [0, .09, 0], .36, .06, "#9aa3ab", mode="sub")], at=P(x, 1.02, ZF-.30))
        b.add("Steel", t)
        if i % 2 == 0:
            b.add("Beef", grp(f"steaks{i}", [ball("a", [-.12, .10, -.02], [.40, .12, .34], "#b8403c"), ball("fa", [-.13, .135, -.02], [.26, .06, .08], "#f0d9cc"),
                                             ball("c", [.13, .13, .07], [.36, .12, .30], "#c2473f"), ball("fc", [.13, .165, .06], [.20, .06, .06], "#f0d9cc")], at=P(x, 1.02, ZF-.30)))
        else:
            b.add("Pork", grp(f"chops{i}", [ball("a", [-.13, .10, 0], [.36, .13, .30], "#dd8b86"), ball("c", [.12, .12, .05], [.36, .13, .30], "#e39a92"),
                                            rod("bone", (.10, .16, .08), (.30, .17, .20), .035, "#f2e6d4")], at=P(x, 1.02, ZF-.30)))
        b.add("Pork", grp(f"roast{i}", [ball("r", [0, .14, 0], [.46, .26, .28], "#c96a5c"), grp("strings", [cyl("s", [0, .14, 0], .145, .022, "#efe3c8", axis="x")], mode="add", repeat=lin(3, 1, 1, .11, 0, 0), at=[0, 0, 0])], at=P(x, 1.69, ZF-.62)))
    for i, x in enumerate((-.55, -.1, 1.9, 2.55)):
        pts = []
        for j in range(4):
            pts.append(ball(f"s{j}", [.04*(j % 2), -.14-.19*j, 0], [.14, .23, .14], "#a8443a"))
        b.add("Pork", grp(f"links{i}", pts+[rod("string", (0, 0, 0), (0, -.1, 0), .02, "#efe3c8")], at=P(x, 2.68, ZF-.45)))
    for i, x in enumerate((.55, 1.2)):
        b.add("Pork", grp(f"ham{i}", [lathe("meat", [0, -.55, 0], [[0, -.30], [.20, -.24], [.25, -.08], [.17, .12], [.06, .25], [0, .26]], "#b8664a"),
                                      cyl("shank", [0, -.24, 0], .045, .18, "#f2e6d4"), ball("knuckle", [0, -.17, 0], .12, "#f2e6d4"), rod("hook", (0, 0, 0), (0, -.14, 0), .022, "#c3cbd2")], at=P(x, 2.68, ZF-.45)))
    side_back(b, cuts, -HW+.06, HW-.06, ZB, H, frame=CREAM, zs=(-.3, -2.0))
    for i, z in enumerate((-.3, -2.0)):
        window(b, cuts, 90, HW-.06, 5.35, z, .85, 1.2, CREAM, "#e6ded0", name=f"ur{i}")
        window(b, cuts, -90, -HW+.06, 5.35, z, .85, 1.2, CREAM, "#e6ded0", name=f"ul{i}")
    window(b, cuts, 180, -1.3, 5.35, ZB, .85, 1.2, CREAM, "#e6ded0", name="ub0")
    window(b, cuts, 180, 1.3, 5.35, ZB, .85, 1.2, CREAM, "#e6ded0", name="ub1")
    pavement(b, 2*HW+.4, ZB-.2, ZF+.8)
    b.add("Steel_roof", box("roof_felt", P(0, H+.17, (ZF+ZB)/2-.2), P(2*HW-.5, .06, ZF-ZB-.8), "#7b7f84"))
    mats = {"Brick": "brick", "Concrete": "concrete", "Lumber": {"material": "lumber", "finish": ["painted"]}, "Wood_door": "wood", "Clear_glass_door": "clear_glass",
            "Clear_glass": "clear_glass", "Canvas": "canvas", "Steel": "stainless_steel", "Beef": "beef", "Pork": "pork", "Steel_roof": "steel"}
    tg = tags("butcher", ["butcher shop", "butcher's", "meat shop", "butchery"], mats, parts={"door": part}, hollow=("Brick", "Concrete"))
    write(D, "c01", "Butcher shop: red shopfront with striped awning and blank cream sign, window with steak and chop trays, roasts, hanging sausages and hams, brick upper floor under a gabled parapet.", tg, b.layers())


# ================================================================= 4 car wash
def car_wash():
    D = "everyday/architecture/buildings/car_wash"
    WH, WH2, RED, BLUE, BLUE_D, ASPH, CONC, YEL = "#e8e8e4", "#c9cbc8", "#d5483a", "#2f7fc4", "#235f95", "#6b6f74", "#c4c1b8", "#f2c230"
    b = Bag()
    HW, ZB, ZF, H = 3.4, -4.4, 3.2, 4.2
    # ground: asphalt lane between two kerbs, running out in front and behind
    b.add("Concrete", box("floor", [0, .05, 0], [2*HW+.9, .10, 10.0], CONC), box("kerb_l", [-HW-.1, .17, .4], [.95, .16, 10.6], CONC), box("kerb_r", [HW+.1, .17, .4], [.95, .16, 10.6], CONC))
    b.add("Asphalt", grp("lane", [box("a", [0, .12, .45], [3.6, .06, 10.5], ASPH)]), box("guide_l", [-1.2, .155, .45], [.13, .03, 10.4], YEL), box("guide_r", [1.2, .155, .45], [.13, .03, 10.4], YEL),
          box("drain", [0, .15, 1.0], [2.0, .04, .4], "#3b4046"))
    # walls: piers, and low side walls with big side windows
    for s in (-1, 1):
        x = s*(HW-.25)
        for i, z in enumerate((ZF-.3, 0.2, ZB+.3)):
            b.add("Concrete", box(f"pier{int(s > 0)}{i}", P(x, (H-.9)/2+.2, z), P(.55, H-.9, .6), WH), box(f"pfoot{int(s > 0)}{i}", P(x, .40, z), P(.68, .46, .74), WH2))
        # the back bay is glazed over a low wall, the front bay is open with a guard rail
        z0, z1 = ZB+.55, -.1
        zc, d = (z0+z1)/2, z1-z0
        b.add("Concrete", grp(f"side{int(s > 0)}", [box("low", P(x, .72, zc), P(.24, 1.15, d+.3), WH), box("band", P(x, 1.32, zc), P(.30, .10, d+.3), WH2)]))
        b.add("Steel", grp(f"sframe{int(s > 0)}", [box("o", P(x, 2.30, zc), P(.14, 1.95, d+.06), BLUE), box("i", P(x, 2.30, zc), P(.6, 1.78, d-.12), BLUE_D, mode="sub"),
                                                  box("mull", P(x, 2.30, zc), [.10, 1.85, .07], BLUE)]),
              rod(f"guard{int(s > 0)}", (x, .85, .4), (x, .85, ZF-.5), .06, YEL), rod(f"guard_post{int(s > 0)}", (x, .1, 1.5), (x, .85, 1.5), .06, YEL))
        b.add("Clear_glass", box(f"spane{int(s > 0)}", P(x, 2.30, zc), P(.035, 1.86, d-.06), "#8cc4da"))
    # back and front portal headers
    b.add("Steel", box("head_f", P(0, H-1.05, ZF-.3), [2*HW-.9, .40, .24], BLUE), box("head_b", P(0, H-1.05, ZB+.3), [2*HW-.9, .40, .24], BLUE),
          grp("flaps", [box("flap", [0, 0, 0], [.42, .34, .07], "#2a6fae")], at=[0, H-1.38, ZF-.3], repeat=lin(11, 1, 1, .46, 0, 0)))
    # roof with red band
    b.add("Concrete", grp("roof", [box("slab", P(0, H-.36, (ZF+ZB)/2), P(2*HW+.3, 1.05, ZF-ZB+.3), WH), box("well", P(0, H+.2, (ZF+ZB)/2), P(2*HW-.2, .3, ZF-ZB-.2), "#7d8287", mode="sub"),
                                  box("under", P(0, H-1.0, (ZF+ZB)/2), P(2*HW-1.0, .9, ZF-ZB-1.0), WH2, mode="sub")]))
    b.add("Steel_sign", box("band_f", P(0, H-.34, ZF+.16), [5.9, .52, .08], RED), box("band_b", P(0, H-.34, ZB-.16), [5.9, .52, .08], RED),
          box("band_s", P(HW+.16, H-.34, (ZF+ZB)/2), P(.08, .52, ZF-ZB-.6), RED, mirror="x"))
    roof_units(b, H+.05, [(-1.6, -2.4, 1.3, .9), (.9, -2.8, .8, .7), (1.8, -.9, .7, .6)])
    # brushes: two tall ones and one across the top, each its own spinning part
    def brush(n, at, h, r, col, col2, axis=None):
        fins = [grp("fins", [box("fin", [r*.62, 0, 0], P(r*.76, h, .09), col)], repeat=rad(7, 0)),
                grp("fins2", [box("fin", [r*.58, 0, 0], P(r*.66, h*.97, .09), col2)], rotate=[0, 25.7, 0])]
        fins[1]["children"][0]["repeat"] = rad(7, 0)
        core = [cyl("core", [0, 0, 0], r*.42, h, col2), cyl("axle", [0, 0, 0], .08, h+.3, "#c3cbd2"), cyl("cap", [0, h/2+.03, 0], r*.5, .08, "#c3cbd2"), cyl("cap2", [0, -h/2-.03, 0], r*.5, .08, "#c3cbd2")]
        return grp(n, core+fins, at=at, **({"rotate": [0, 0, 90]} if axis else {}))
    b.add("Plastic_brush_left", brush("bl", [-2.05, 1.75, 1.5], 2.6, .66, BLUE, "#e8772e"))
    b.add("Plastic_brush_right", brush("br", [2.05, 1.75, 1.5], 2.6, .66, BLUE, "#e8772e"))
    b.add("Plastic_brush_top", brush("bt", [0, 2.55, -1.6], 4.4, .42, BLUE, "#eef2f4", axis="x"))
    for s in (-1, 1):
        b.add("Steel", rod(f"top_arm{int(s > 0)}", (s*2.45, 2.55, -1.6), (s*2.95, 2.55, -1.6), .08, "#c3cbd2"),
              box(f"top_rail{int(s > 0)}", P(s*2.9, 1.7, -1.6), [.14, 2.4, .2], "#c3cbd2"),
              rod(f"brush_arm{int(s > 0)}", (s*2.05, 3.15, 1.5), (s*2.95, 3.2, 1.5), .07, "#c3cbd2"),
              rod(f"brush_foot{int(s > 0)}", (s*2.05, .42, 1.5), (s*2.95, .42, 1.5), .07, "#c3cbd2"))
    # spray arch at the back and dryer
    b.add("Steel", rod("arch_l", (-2.2, .15, -3.3), (-2.2, 3.0, -3.3), .09, BLUE), rod("arch_r", (2.2, .15, -3.3), (2.2, 3.0, -3.3), .09, BLUE),
          box("dryer", [0, 3.02, -3.3], [4.6, .42, .5], BLUE), grp("nozzles", [cyl("n", [0, 0, 0], .11, .16, "#c3cbd2")], at=[0, 2.76, -3.3], repeat=lin(6, 1, 1, .66, 0, 0)))
    # drums by the entrance, as in the picture
    for i, s in enumerate((-1, 1)):
        b.add("Plastic", grp(f"drum{i}", [cyl("body", [0, 0, 0], .30, .95, "#2f7fc4", round=.3), cyl("band", [0, -.05, 0], .315, .34, "#e8772e"), cyl("lid", [0, .52, 0], .23, .10, "#c3cbd2", round=.3),
                                          cyl("neck", [0, .62, 0], .10, .14, "#c3cbd2"), box("mount", [0, 0, -.32], [.16, .5, .14], "#6a7077")], at=P(s*(HW-.2), 2.0, ZF+.32)))
    mats = {"Concrete": "concrete", "Asphalt": "asphalt", "Steel": {"material": "steel", "finish": ["painted"]}, "Clear_glass": "clear_glass", "Steel_sign": {"material": "steel", "finish": ["painted"]},
            "Steel_roof": "steel", "Plastic_brush_left": "plastic", "Plastic_brush_right": "plastic", "Plastic_brush_top": "plastic", "Plastic": "plastic"}
    parts = {"brush_left": {"layers": ["Plastic_brush_left"], "joint": "spin", "pivot": [-2.05, 1.75, 1.5], "axis": [0, 1, 0]},
             "brush_right": {"layers": ["Plastic_brush_right"], "joint": "spin", "pivot": [2.05, 1.75, 1.5], "axis": [0, 1, 0]},
             "brush_top": {"layers": ["Plastic_brush_top"], "joint": "spin", "pivot": [0, 2.55, -1.6], "axis": [1, 0, 0]}}
    tg = tags("car_wash", ["car wash", "carwash", "vehicle wash"], mats, parts=parts, hollow=("Concrete", "Steel", "Steel_roof", "Plastic"), setting=("road", "street"))
    write(D, "c01", "Car wash: white drive-through hall with a red roof band, glazed side walls, blue portal with hanging flaps, two tall brushes and a top brush, drying arch, lane with yellow guides.", tg, b.layers())


# ================================================================= 5 florist
def florist():
    D = "everyday/architecture/buildings/florist"
    SG, SGL, SGD, CREAM, WALL, SLATE, SLATE_D = "#9bb08c", "#b9caa9", "#728a66", "#f4ead0", "#e8d9b4", "#5f7488", "#47596b"
    b = Bag()
    HW, ZF, ZB, H = 3.7, 1.2, -3.2, 4.5
    cuts = shell(b, -HW+.06, HW-.06, ZB, ZF, .08, H, WALL, "Plaster", well=False)
    part = door(b, cuts, 0, ZF, 1.10, 2.45, "#8a5a36", "#5a371f")
    for s in (-1, 1):
        display(b, cuts, s*1.95, 1.93, ZF, 2.20, 2.20, SGD, back="#6f8a72", depth=.9, mullions=0, name=f"bay{int(s > 0)}")
        riser(b, s*1.95, ZF, 2.2, .14, .80, SG, SGD, name=f"riser{int(s > 0)}")
    shopfront(b, 2*HW+.04, ZF, 4.30, SG, SGL, SGD, sign=CREAM, pil=.46, fascia_h=.72)
    b.add("Lumber", box("post", P(.74, 1.7, ZF+.06), [.22, 3.1, .14], SG, mirror="x"))
    awning_on(b, -3.05, 3.05, 3.38, ZF+.12, "#6d9a62", "#f4ecd2", depth=.85, drop=.46)
    # ---- roof: hipped slate mansard with a round dormer
    cz = (ZF+ZB)/2
    b.add("Slate", grp("mansard", [box("body", P(0, H+.75, cz-.05), P(2*HW-.2, 1.5, ZF-ZB-.3), SLATE, cone=.34),
                                   box("courses", P(0, H+.75, cz), P(2*HW+.2, .03, ZF-ZB+.2), SLATE_D, mode="seam", blend=.016, repeat=lin(1, 5, 1, 0, .27, 0))]))
    b.add("Lumber", box("ridge", P(0, H+1.5, cz-.05), P((2*HW-.2)*.66+.12, .10, (ZF-ZB-.3)*.66+.12), SGD), box("eave", P(0, H+.02, cz), P(2*HW+.14, .12, ZF-ZB+.14), SGL))
    b.add("Plaster", box("dormer", P(0, H+.66, ZF-.50), [1.1, 1.05, .9], CREAM), cyl("dormer_arch", P(0, H+1.18, ZF-.50), .55, .9, CREAM, axis="z"))
    b.add("Lumber", cyl("dormer_rim", P(0, H+1.02, ZF-.03), .42, .10, SG, axis="z"))
    b.add("Clear_glass", cyl("dormer_pane", P(0, H+1.02, ZF+.03), .31, .03, GLASS, axis="z"))
    b.add("Lumber", box("bar_v", P(0, H+1.02, ZF+.055), [.045, .62, .03], SG), box("bar_h", P(0, H+1.02, ZF+.056), [.62, .045, .03], SG))
    b.add("Brick", box("chimney", P(-2.3, H+1.35, cz-.5), [.5, 1.1, .5], "#b0664c"), box("chimney_cap", P(-2.3, H+1.94, cz-.5), [.66, .14, .66], "#8a4a37"))
    # ---- flowers
    PET = ["#e0607a", "#f2b33d", "#d94a3f", "#a66cc4", "#f4efe4", "#e78ab0", "#5f8fd0"]
    rng = random.Random(5)
    def bunch(n, x, y, z, col, r=.19):
        leaves = [ball("mound", [0, .06, 0], [r*2.1, r*1.3, r*1.7], "#4f8a44")]
        heads = [ball(f"h{i}", P(r*dx, r*dy, r*dz), r4(r*s), col) for i, (dx, dy, dz, s) in enumerate(((-.66, .64, .30, .80), (.04, .98, .10, .86), (.68, .62, .26, .78), (.0, .48, .76, .74), (-.30, .72, -.45, .72)))]
        eyes = [ball(f"e{i}", P(r*dx, r*dy, r*dz), r4(r*.24), "#f7d860" if col != "#f2b33d" else "#8a5a28") for i, (dx, dy, dz) in enumerate(((-.70, .66, .70), (.04, 1.02, .55), (.70, .64, .65), (0, .50, 1.13)))]
        b.add("Leaf", grp(n+"_l", leaves, at=P(x, y, z)))
        b.add("Flower", grp(n+"_h", heads+eyes, at=P(x, y, z)))
    back = ZF-.9
    k = 0
    for s in (-1, 1):
        for row, y in enumerate((.92, 1.62, 2.30)):
            if row:
                b.add("Lumber", box(f"shelf{int(s > 0)}{row}", P(s*1.95, y-.05, ZF-.62), [2.2, .06, .46], "#c99a63"))
            for i, dx in enumerate((-.68, 0, .68)):
                pot(b, f"wp{k}", s*1.95+dx, y-.03 if row else y-.11, ZF-.55 if row else ZF-.42, "#c4764c" if (i+row) % 2 else "#d9d2c0", r=.17, h=.24)
                bunch(f"wb{k}", s*1.95+dx, (y+.20) if row else (y+.12), ZF-.55 if row else ZF-.42, PET[(k*3+row) % len(PET)], r=.19)
                k += 1
    # pots out on the pavement
    for i, (x, z, pc, r, h) in enumerate(((-3.45, ZF+.62, "#e9eef2", .27, .50), (-2.55, ZF+.72, "#c4764c", .23, .40), (-1.85, ZF+.62, "#a9c4d8", .22, .38), (-1.18, ZF+.74, "#c4764c", .21, .34),
                                          (1.18, ZF+.74, "#c4764c", .22, .40), (1.90, ZF+.62, "#e9eef2", .20, .34), (2.60, ZF+.72, "#c4764c", .24, .42), (3.40, ZF+.60, "#c4764c", .30, .56))):
        pot(b, f"sp{i}", x, .12, z, pc, r=r, h=h)
        if i == 0:
            b.add("Leaf", grp("spikes", [ball(f"b{j}", P(.14*math.cos(j*1.05), .30+.05*(j % 2), .14*math.sin(j*1.05)), [.14, .64, .14], "#4f9440" if j % 2 else "#66a84c",
                                              rotate=P(26*math.sin(j*1.05), 0, -26*math.cos(j*1.05))) for j in range(6)], at=P(x, .12+h, z)))
        else:
            bunch(f"sb{i}", x, .12+h+.04, z, PET[(i*2+1) % len(PET)], r=r*.95)
    # wreath on the door
    b.add("Leaf", grp("wreath", [cyl("o", [0, 0, 0], .28, .09, "#4f8a44", axis="z", round=.4), cyl("i", [0, 0, 0], .15, .5, "#4f8a44", axis="z", mode="sub")], at=P(0, 1.76, ZF-.04)))
    b.add("Flower", grp("wreath_heads", [ball("h", [0, .22, 0], .13, "#e0607a")], at=P(0, 1.76, ZF+.01), repeat=rad(5, 0, "z")))
    part["layers"] = ["Wood_door", "Clear_glass_door"]
    side_back(b, cuts, -HW+.06, HW-.06, ZB, H, frame=SG, zs=(-.3, -2.1))
    pavement(b, 2*HW+.5, ZB-.2, ZF+1.15)
    mats = {"Plaster": "plaster", "Concrete": "concrete", "Lumber": {"material": "lumber", "finish": ["painted"]}, "Wood_door": "wood", "Clear_glass_door": "clear_glass", "Clear_glass": "clear_glass",
            "Canvas": "canvas", "Steel": "steel", "Slate": "slate", "Brick": "brick", "Terracotta": "terracotta", "Leaf": "leaf", "Flower": "flower"}
    tg = tags("florist", ["flower shop", "florist shop", "flower store"], mats, parts={"door": part}, hollow=("Plaster", "Concrete", "Slate"))
    write(D, "c01", "Flower shop: sage green shopfront with striped awning, two windows with shelves of potted bouquets, wooden door with a wreath, pots on the pavement, slate mansard with a round dormer.", tg, b.layers())


# ================================================================= 6 jewelry store
def jewelry_store():
    D = "everyday/architecture/buildings/jewelry_store"
    CR, CRL, CRD, WALL, GOLD, VEL = "#e6dcc6", "#f4eddb", "#c3b69a", "#d9ccae", "#e2b446", "#34406e"
    b = Bag()
    HW, ZF, ZB, H = 3.65, 1.2, -3.1, 4.75
    cuts = shell(b, -HW+.06, HW-.06, ZB, ZF, .08, H, WALL, "Limestone", coping=CRL)
    b.add("Limestone", box("blocks", P(0, 2.4, (ZF+ZB)/2), P(2*HW+.2, .025, ZF-ZB+.2), CRD, mode="seam", blend=.016, repeat=lin(1, 10, 1, 0, .46, 0)))
    part = door(b, cuts, -2.18, ZF, 1.10, 2.35, CR, CRD, transom_h=.55, knob=GOLD)
    display(b, cuts, 1.08, 2.02, ZF, 3.90, 2.30, CRD, back=VEL, depth=1.0, mullions=0)
    shopfront(b, 2*HW+.04, ZF, 4.34, CR, CRL, CRD, sign=CRL, pil=.50, fascia_h=.74)
    riser(b, 1.08, ZF, 3.9, .14, .86, CR, CRD)
    b.add("Lumber", box("mid_post", P(-1.22, 1.8, ZF+.06), [.24, 3.3, .14], CR), box("head_rail", P(.14, 3.33, ZF+.07), [6.4, .13, .16], CRL))
    pane = [x for x in b.d["Clear_glass"] if x["name"] == "display"][0]["children"]
    pane[0]["color"] = "#3f4a78"
    for x in pane[1:]: x["color"] = "#6d79a8"
    # ---- arched crest above the cornice with a big gem
    b.add("Limestone", box("crest_base", P(0, H+.22, ZF-.12), [3.4, .36, .34], CR),
          grp("crest_arch", [cyl("o", [0, -.55, 0], 1.45, .30, CRL, axis="z"), box("clip", [0, .65, 0], [3.2, .7, .6], CRL, mode="intersect")], at=P(0, H+.08, ZF-.13)),
          ball("urn_l", P(-1.9, H+.42, ZF-.1), .34, CRL, mirror="x"), box("urnfoot", P(-1.9, H+.17, ZF-.1), [.26, .20, .26], CR, mirror="x"))
    b.add("Gold", grp("crest_ring", [cyl("o", [0, 0, 0], .34, .12, GOLD, axis="z", round=.4), cyl("i", [0, 0, 0], .23, .5, GOLD, axis="z", mode="sub")], at=P(0, H+.62, ZF+.04)))
    def gem(n, at, r, col):
        return grp(n, [S("polygon", "girdle", [0, 0, 0], P(2*r, r*.35, 2*r), col, points=8),
                       box("crown", [0, r*.40, 0], P(r*1.6, r*.48, r*1.6), col, cone=.45), box("pavil", [0, -r*.55, 0], P(r*1.6, r*.8, r*1.6), col, cone=.9, rotate=[180, 0, 0])], at=at)
    b.add("Gemstone", grp("crest_gem", [gem("g", [0, 0, 0], .28, "#8fd4ee")], at=P(0, H+1.13, ZF+.02)))
    # ---- the window: shelf, velvet bust with necklaces, stands with rings, gems; lamps
    zi = ZF-.55
    b.add("Lumber", box("floor_stand", P(1.08, 1.02, zi), [3.9, .18, .85], CRD), box("plinth_mid", P(1.08, 1.21, zi-.1), [1.05, .22, .50], CRL))
    b.add("Plaster", grp("bust", [lathe("torso", [0, .62, 0], [[0, -.42], [.34, -.40], [.44, -.10], [.47, .10], [.30, .28], [.14, .36], [.13, .55], [0, .57]], "#f2e9d8")],
                         at=P(1.08, 1.32, zi-.10)))
    b.d["Plaster"][-1]["children"][0]["name"] = "torso"
    # necklaces: bead chains lying on the bust front
    def chain(n, cx, cy, cz, w, drop, col, m, r, layer):
        kids = []
        for i in range(m):
            t = i/(m-1)*2-1
            kids.append(ball(f"b{i}", P(t*w, -drop*(1-t*t), .10*(1-t*t)), r4(r), col))
        b.add(layer, grp(n, kids, at=P(cx, cy, cz)))
    chain("neck1", 1.08, 2.32, zi+.11, .25, .34, GOLD, 13, .09, "Gold")
    chain("neck2", 1.08, 2.27, zi+.25, .36, .55, "#f4f0e6", 15, .09, "Gemstone")
    b.add("Gemstone", gem("pendant", P(1.08, 1.62, zi+.44), .10, "#e0405a"))
    for i, (x, h, col) in enumerate(((-.45, .40, "#e0405a"), (.10, .64, "#35b97a"), (2.10, .64, "#4a86e0"), (2.65, .40, "#b065d8"))):
        b.add("Lumber", cyl(f"stand{i}", P(x, 1.11+h/2, zi), .10, h, CRL), cyl(f"cushion{i}", P(x, 1.11+h+.05, zi), .21, .12, "#8c2f52", round=.5))
        b.add("Gold", grp(f"ring{i}", [cyl("o", [0, 0, 0], .17, .08, GOLD, axis="z", round=.4), cyl("i", [0, 0, 0], .11, .5, GOLD, axis="z", mode="sub")], at=P(x, 1.11+h+.24, zi)))
        b.add("Gemstone", gem(f"stone{i}", P(x, 1.11+h+.46, zi), .11, col))
    for i, x in enumerate((.0, 2.16)):
        b.add("Steel", grp(f"lamp{i}", [rod("stem", (0, 0, 0), (0, -.14, 0), .025, "#c3cbd2"), lathe("hood", [0, -.24, 0], [[0, -.11], [.19, -.10], [.18, -.08], [.07, .11], [0, .13]], GOLD)], at=P(x, 3.14, zi+.1)))
        b.add("Lamp", ball(f"bulb{i}", P(x, 2.79, zi+.1), [.18, .10, .18], "#fff2bf"))
    # a ring on the door panel, a boxwood pot either side
    for s in (-1, 1):
        pot(b, f"urn{int(s > 0)}", s*3.3-(.0 if s > 0 else 0), .12, ZF+.55, CRL, r=.24, h=.45, layer="Limestone_pots")
        b.add("Leaf", ball(f"box{int(s > 0)}", P(s*3.3, .80, ZF+.55), [.52, .56, .52], "#47753a"))
    side_back(b, cuts, -HW+.06, HW-.06, ZB, H, frame=CRL, zs=(-.3, -1.9))
    pavement(b, 2*HW+.5, ZB-.2, ZF+.95, color="#c9c5bb")
    roof_units(b, H-.34, [(-1.5, -1.8, 1.0, .8)])
    mats = {"Limestone": "limestone", "Limestone_pots": "limestone", "Concrete": "concrete", "Lumber": {"material": "lumber", "finish": ["painted"]}, "Wood_door": "wood", "Clear_glass_door": "clear_glass",
            "Clear_glass": "clear_glass", "Gold": "gold", "Gemstone": "gemstone", "Plaster": "plaster", "Steel": "steel", "Lamp": "lamp", "Leaf": "leaf", "Steel_roof": "steel"}
    tg = tags("jewelry_store", ["jewelry store", "jewellery shop", "jeweller", "jeweler", "jewelry shop"], mats, parts={"door": part}, hollow=("Limestone", "Concrete", "Steel_roof", "Limestone_pots"))
    write(D, "c01", "Jewelry store: cream stone shopfront with fluted pilasters and an arched crest with a gem, navy window with a bust wearing gold and pearl necklaces, rings on stands under lamps.", tg, b.layers())


# ================================================================= 7 chateau
def chateau():
    D = "everyday/architecture/buildings/chateau"
    ST, STL, STD, SL, SL2, SLD, WHITE, WOOD, LEAD = "#dccfae", "#ece2c8", "#bfb08c", "#66788e", "#55667c", "#3f4d61", "#f3f1ea", "#8a5a36", "#4a505c"
    b = Bag()
    # masses: centre body, a projecting middle bay, two end pavilions
    CW, CZ0, CZ1, CH = 12.0, -5.0, 3.6, 10.0
    PW0, PW1, PZ0, PZ1, PH = 12.0, 18.6, -5.8, 4.8, 10.6
    MW, MZ1, MH = 3.1, 4.5, 11.4
    cuts = []
    walls = [box("centre", P(0, CH/2, (CZ0+CZ1)/2), P(2*CW+.4, CH, CZ1-CZ0), ST),
             box("middle", P(0, MH/2, (CZ1-1+MZ1)/2), P(2*MW, MH, MZ1-CZ1+1), ST),
             box("pavilion", P((PW0+PW1)/2, PH/2, (PZ0+PZ1)/2), P(PW1-PW0, PH, PZ1-PZ0), ST, mirror="x"),
             grp("openings", cuts, mode="sub")]
    b.add("Limestone", grp("walls", walls))
    def win(name, turn, x, y, z, w, h, cnt=1, step=0.0, mirror=None):
        def put(kids, **k):
            if cnt > 1: kids = [grp("row", kids, repeat=lin(cnt, 1, 1, step, 0, 0))]
            if mirror: k["mirror"] = mirror
            return face(name, x, y, z, turn, kids, **k)
        def wrap(kids, **k):
            # mirror and turn do not go together: mirror an outer group
            if mirror:
                inner = face(name, x, y, z, turn, [grp("row", kids, repeat=lin(cnt, 1, 1, step, 0, 0))] if cnt > 1 else kids)
                return grp(name+"_m", [inner], mirror=mirror, **k)
            return face(name, x, y, z, turn, [grp("row", kids, repeat=lin(cnt, 1, 1, step, 0, 0))] if cnt > 1 else kids, **k)
        cuts.append(wrap([box("hole", [0, 0, 0], P(w, h, .5), "#3a3f4a")]))
        b.add("Lumber", wrap([box("v", [0, 0, -.12], P(.09, h, .08), WHITE), box("h", [0, h*.18, -.12], P(w, .08, .082), WHITE),
                              box("sl", P(w/2-.04, 0, -.12), P(.09, h, .08), WHITE, mirror="x"), box("tb", P(0, h/2-.04, -.121), P(w, .09, .08), WHITE, mirror="y")]))
        b.add("Clear_glass", wrap([box("pane", [0, 0, -.19], P(w, h, .06), "#56708a")]))
        b.add("Limestone_trim", wrap([box("lintel", P(0, h/2+.13, .05), P(w+.36, .24, .22), STL), box("sill", P(0, -h/2-.09, .06), P(w+.30, .17, .24), STL),
                                      box("jamb", P(w/2+.09, 0, .02), P(.17, h, .10), STL, mirror="x")]))
    # front: ground and first floor
    for y, h, tag in ((2.75, 2.5, "g"), (7.15, 2.4, "f")):
        win("c"+tag, 0, 7.375, y, CZ1, 1.25, h, cnt=4, step=2.05, mirror="x")
        win("p"+tag, 0, 15.3, y, PZ1, 1.3, h, cnt=2, step=2.6, mirror="x")
        win("s"+tag, 90, PW1, y, -.5, 1.3, h, cnt=3, step=3.0, mirror="x")
        win("b"+tag, 180, 0, y, CZ0, 1.3, h, cnt=9, step=2.4)
        win("pb"+tag, 180, -15.3, y, PZ0, 1.3, h, cnt=2, step=2.6)
        win("pc"+tag, 180, 15.3, y, PZ0, 1.3, h, cnt=2, step=2.6)
    win("mf", 0, 0, 7.3, MZ1, 1.05, 2.4, cnt=3, step=1.6)
    # plinth, floor bands, cornices, quoins
    def around(n, x0, x1, z0, z1, y, h, out, col, **k):
        return grp(n, [box("o", P((x0+x1)/2, y, (z0+z1)/2), P(x1-x0+2*out, h, z1-z0+2*out), col), box("i", P((x0+x1)/2, y, (z0+z1)/2), P(x1-x0-.3, h+.2, z1-z0-.3), col, mode="sub")], **k)
    trim = []
    for tag, x0, x1, z0, z1, top in (("c", -CW, CW, CZ0, CZ1, CH), ("m", -MW, MW, 1.0, MZ1, MH), ("pr", PW0, PW1, PZ0, PZ1, PH), ("pl", -PW1, -PW0, PZ0, PZ1, PH)):
        trim += [around("plinth_"+tag, x0, x1, z0, z1, .55, 1.1, .16, STD), around("band_"+tag, x0, x1, z0, z1, 5.0, .30, .14, STL), around("cornice_"+tag, x0, x1, z0, z1, top-.1, .42, .34, STL),
                 around("bed_"+tag, x0, x1, z0, z1, top-.46, .20, .15, STD)]
    b.add("Limestone_trim", *trim)
    quoins = []
    for i, (x, z) in enumerate(((PW0+.25, PZ1), (PW1-.25, PZ1), (MW-.25, MZ1))):
        quoins.append(grp(f"quoin{i}", [box("q", P(x, 5.15, z), [.66, .40, .16], STL, repeat=lin(1, 11, 1, 0, .76, 0))], mirror="x"))
    b.add("Limestone_trim", *quoins)
    # door, arch and steps
    cuts.append(grp("doorway", [box("hole", P(0, 1.95, MZ1), [2.3, 3.0, .8], "#3a3f4a"), cyl("arch", P(0, 3.45, MZ1), 1.15, .8, "#3a3f4a", axis="z")]))
    b.add("Wood_door", grp("leaves", [box("body", P(0, 2.2, MZ1-.28), [2.3, 2.5, .14], WOOD), cyl("top", P(0, 3.45, MZ1-.28), 1.15, .14, WOOD, axis="z"),
                                      box("split", P(0, 2.6, MZ1-.2), [.05, 4.2, .08], "#5c3a22", mode="sub"), box("panels", P(-.55, 1.6, MZ1-.2), [.72, .95, .08], "#6d4529", mode="sub", repeat=lin(2, 2, 1, 1.10, 1.25, 0))]),
          ball("knob", P(.16, 2.2, MZ1-.15), .17, "#e2b446", mirror="x"))
    b.add("Limestone_trim", grp("door_arch", [cyl("o", [0, 3.45, 0], 1.55, .34, STL, axis="z"), cyl("i", [0, 3.45, 0], 1.15, 1, STL, axis="z", mode="sub"),
                                              box("cut", [0, 2.45, 0], [3.4, 2.0, 1], STL, mode="sub")], at=[0, 0, MZ1]),
          box("door_col", P(1.38, 1.9, MZ1+.08), [.40, 3.2, .34], STL, mirror="x"), box("door_cap", P(1.38, 3.5, MZ1+.1), [.56, .24, .46], STL, mirror="x"),
          box("keystone", P(0, 4.9, MZ1+.14), [.42, .66, .34], STL), box("over_door", P(0, 5.35, MZ1+.15), [4.0, .26, .6], STL))
    b.add("Limestone_steps", *[box(f"step{i}", P(0, .10+.20*i, MZ1+1.55-.34*i), P(6.2-.7*i, .22, 1.9-.66*i+.9), STL if i % 2 == 0 else STD) for i in range(3)])
    # ---- roofs
    def seams(y0, n, step, col=SLD): return box("courses", P(0, y0, 0), [60, .05, 30], col, mode="seam", blend=.03, repeat=lin(1, n, 1, 0, step, 0))
    b.add("Slate", grp("roof_centre", [box("m", P(0, CH+2.6, (CZ0+CZ1)/2), P(2*CW+.5, 5.2, CZ1-CZ0+.1), SL, cone=0),
                                       plane("front", (0, .55, 1), (0, CH, CZ1+.15), SL, 70), plane("back", (0, .55, -1), (0, CH, CZ0-.15), SL, 70),
                                       grp("lines", [box("c", P(0, 0, (CZ0+CZ1)/2), P(30, .06, CZ1-CZ0+1), SLD, repeat=lin(1, 11, 1, 0, .46, 0))], at=[0, CH+2.75, 0], mode="seam", blend=.03)]))
    mz = (1.2+MZ1)/2
    b.add("Slate", grp("roof_middle", [box("m", P(0, MH+2.5, mz), P(2*MW+.3, 5.0, MZ1-1.2+.3), SL2, cone=.62),
                                       grp("lines", [box("c", P(0, 0, mz), [9, .06, 6], SLD, repeat=lin(1, 10, 1, 0, .46, 0))], at=[0, MH+2.52, 0], mode="seam", blend=.03)]))
    pz = (PZ0+PZ1)/2
    for s in (-1, 1):
        px = s*(PW0+PW1)/2
        b.add("Slate", grp(f"roof_pav{int(s > 0)}", [box("m", P(px, PH+3.9, pz), P(PW1-PW0+.6, 7.8, 8.0), SL, cone=.93),
                                                     grp("lines", [box("c", P(px, 0, pz), [8, .06, 10], SLD, repeat=lin(1, 15, 1, 0, .48, 0))], at=[0, PH+3.81, 0], mode="seam", blend=.03)]))
    # lead ridges and finials
    b.add("Lead", box("ridge_m", P(0, MH+5.02, mz), [2.6, .22, 1.5], LEAD), box("ridge_c", P(0, CH+5.2, (CZ0+CZ1)/2-0), [2*CW, .2, .3], LEAD) if False else box("ridge_c", P(0, CH+4.72, (CZ0+CZ1)/2), [2*CW, .24, .9], LEAD),
          grp("finials_m", [cyl("rod", [0, .7, 0], .07, 1.4, LEAD), ball("orb", [0, .55, 0], .34, LEAD), ball("tip", [0, 1.4, 0], .2, LEAD)], at=P(1.2, MH+5.05, mz), mirror=None),
          grp("finials_m2", [cyl("rod", [0, .7, 0], .07, 1.4, LEAD), ball("orb", [0, .55, 0], .34, LEAD), ball("tip", [0, 1.4, 0], .2, LEAD)], at=P(-1.2, MH+5.05, mz)),
          grp("crest", [cyl("s", [0, .3, 0], .06, .6, LEAD), ball("b", [0, .65, 0], .2, LEAD)], at=P(0, CH+4.8, (CZ0+CZ1)/2), repeat=lin(9, 1, 1, 2.0, 0, 0)))
    for s in (-1, 1):
        b.add("Lead", grp(f"finial_p{int(s > 0)}", [box("cap", [0, -.15, 0], [.62, .5, .66], LEAD), cyl("rod", [0, .8, 0], .08, 1.6, LEAD), ball("orb", [0, .5, 0], .42, LEAD), ball("tip", [0, 1.6, 0], .24, LEAD)],
                          at=P(s*(PW0+PW1)/2, PH+7.7, pz)))
    # ---- dormers: stone face with a pediment
    def dormer(n, x, y, z, big=1.0):
        w, h = 1.7*big, 2.1*big
        b.add("Limestone_trim", grp(n, [box("body", [0, h/2, -.8], P(w, h, 1.9), STL), box("hole", [0, h/2, .2], P(w*.56, h*.62, .4), "#3a3f4a", mode="sub"),
                                        poly("pediment", [(-w/2-.22, h), (w/2+.22, h), (0, h+.95*big)], -1.5, .26, STL),
                                        box("sill", [0, h*.14, .16], P(w+.2, .18, .2), STL), ball("knob", [0, h+1.05*big, .0], .3*big, STL)], at=P(x, y, z)))
        b.add("Clear_glass", box(n+"_pane", P(x, y+h/2, z+.02), P(w*.6, h*.66, .06), "#56708a"))
        b.add("Lumber", grp(n+"_bars", [box("v", [0, 0, 0], P(.08, h*.62, .06), WHITE), box("h", [0, .1, 0], P(w*.56, .08, .062), WHITE)], at=P(x, y+h/2, z+.08)))
        b.add("Slate", poly(n+"_roof", [(-w/2-.28, h+.05), (w/2+.28, h+.05), (0, h+1.08*big)], -2.0, .08, SL2, ) if False else grp(n+"_roof", [poly("p", [(-w/2-.18, h+.14), (w/2+.18, h+.14), (0, h+1.12*big)], -2.1, -.1, SL2)], at=P(x, y, z)))
    for i, x in enumerate((-8.2, -4.9, 4.9, 8.2)):
        dormer(f"dc{i}", x, CH+.1, CZ1-.1, .95)
    dormer("dm", 0, MH+.1, MZ1-.05, 1.3)
    for i, x in enumerate((-15.3, 15.3)):
        dormer(f"dp{i}", x, PH+.1, PZ1-.1, 1.1)
    for i, x in enumerate((-6.5, 0, 6.5)):
        b.add("Limestone_trim", grp(f"bdormer{i}", [box("body", [0, .9, 0], [1.4, 1.8, 1.8], STL), poly("ped", [(-.9, 1.8), (.9, 1.8), (0, 2.6)], -.9, .9, STL), box("hole", [0, .95, -.9], [.8, 1.1, .3], "#3a3f4a", mode="sub")], at=P(x, CH+.1, CZ0+1.0)))
        b.add("Clear_glass", box(f"bdpane{i}", P(x, CH+1.05, CZ0+.20), [.82, 1.12, .06], "#56708a"))
    # ---- chimneys
    for i, (x, z, top) in enumerate(((-11.4, -2.2, 18.0), (11.4, -2.2, 18.0), (-19.0 + 1.1, -.5, 19.2), (19.0-1.1, -.5, 19.2), (-4.2, -.9, 17.2), (4.2, -.9, 17.2))):
        b.add("Limestone", grp(f"chimney{i}", [box("shaft", [0, -3.0, 0], [.90, 6.0, 1.2], ST), box("neck", [0, -.55, 0], [1.02, .22, 1.34], STL), box("cap", [0, .04, 0], [1.14, .26, 1.46], STL),
                                              cyl("pot", [0, .40, .3], .22, .5, "#b0664c", mirror="z")], at=P(x, top, z)))
    # ---- shrubs along the front
    for i, x in enumerate((-17.2, -15.0, -10.0, -5.0, 5.0, 10.0, 15.0, 17.2)):
        z = PZ1+1.0 if abs(x) > 12 else (CZ1+1.1 if abs(x) > 4 else MZ1+.9)
        b.add("Leaf", grp(f"shrub{i}", [ball("a", [0, .55, 0], [1.5, 1.25, 1.1], "#4a7a3a"), ball("b", [.75, .4, .1], [.95, .85, .8], "#5c8c42"), ball("c", [-.75, .38, .05], [.9, .8, .8], "#3f6b33")], at=P(x, 0, z)))
    b.add("Concrete", box("terrace", P(0, .03, -.4), [39.6, .06, 13.4], "#b9b3a4"))
    mats = {"Limestone": "limestone", "Limestone_trim": "limestone", "Limestone_steps": "limestone", "Lumber": {"material": "lumber", "finish": ["painted"]}, "Clear_glass": "clear_glass",
            "Wood_door": "oak", "Slate": "slate", "Lead": "lead", "Leaf": "leaf", "Concrete": "concrete"}
    part = {"layers": ["Wood_door"], "joint": "slide", "pivot": [0, 2.5, round(MZ1-.28, 3)], "axis": [1, 0, 0]}
    tg = tags("chateau", ["french chateau", "manor", "palace", "country house"], mats, parts={"door": part}, hollow=("Limestone", "Slate", "Limestone_trim", "Concrete"), setting=("palace", "garden"))
    write(D, "c01", "French chateau: cream stone centre with a tall middle bay and two end pavilions, steep slate roofs, pedimented dormers, tall chimneys, finials, rows of white casements, arched door with steps, shrubs.", tg, b.layers())


# ================================================================= 8 ferris wheel
def ferris_wheel():
    D = "everyday/architecture/buildings/ferris_wheel"
    WHITE, GREY, DK, CONC = "#e8ecee", "#aeb6bd", "#59616b", "#b4b0a8"
    b = Bag()
    R, CY, ZW = 12.6, 15.6, 1.5
    def hoop(n, z, r, t, col, d=None):
        return grp(n, [cyl("o", [0, CY, z], r+t, d or 2*t, col, axis="z"), cyl("i", [0, CY, z], r-t, 2, col, axis="z", mode="sub")])
    N = 18
    for s, nm in ((1, "f"), (-1, "b")):
        z = s*ZW
        b.add("Steel_wheel", hoop("rim_"+nm, z, R, .24, WHITE, .46), hoop("mid_"+nm, z, 7.6, .14, GREY, .26))
        b.add("Steel_wheel", grp("spokes_"+nm, [grp("one", [box("s", [R/2, 0, 0], [R, .32, .28], WHITE)], at=[0, CY, z], repeat=rad(N, 0, "z"))]))
        b.add("Steel_wheel", cyl("hubplate_"+nm, [0, CY, s*(ZW+.05)], 1.35, .35, WHITE, axis="z", round=.2), cyl("hubboss_"+nm, [0, CY, s*(ZW+.28)], .55, .3, GREY, axis="z", round=.3))
    b.add("Steel_wheel", cyl("axle", [0, CY, 0], .42, 2*ZW+1.6, GREY, axis="z"))
    cols = ["#d5483a", "#e8972e", "#f0c93c", "#3f86c4", "#5fae6a"]
    for i in range(N):
        a = 2*math.pi*i/N
        x, y = R*math.cos(a), CY+R*math.sin(a)
        b.add("Steel_wheel", cyl(f"pin{i}", P(x, y, 0), .14, 2*ZW+.2, GREY, axis="z"))
        col = cols[i % 5]
        g = [rod("hang_f", (0, 0, .5), (0, -.85, .85), .09, DK), rod("hang_b", (0, 0, -.5), (0, -.85, -.85), .09, DK),
             box("roof", [0, -.95, 0], [2.0, .24, 2.1], col, cone=.3), box("tub", [0, -2.20, 0], [1.80, .85, 1.90], col, round=.25),
             box("hollow", [0, -1.80, 0], [1.50, .9, 1.60], "#f3efe4", mode="sub"), box("trim", [0, -1.78, 0], [1.90, .14, 2.0], WHITE),
             box("trim_in", [0, -1.78, 0], [1.60, .5, 1.70], WHITE, mode="sub")]
        posts = box("post", [.80, -1.40, .84], [.14, .92, .14], WHITE, mirror="xz")
        cab = [grp("tubg", [g[3], g[4]]), grp("rail", [g[5], g[6]]), g[2], posts, g[0], g[1], box("seat", [0, -2.05, -.45], [1.4, .16, .5], DK, mirror="z")]
        b.add("Plastic_cabins", grp(f"cabin{i}", cab, at=P(x, y, 0)))
    # ---- A-frame supports, both sides, ties and platform
    for s, nm in ((1, "f"), (-1, "b")):
        z = s*(ZW+1.35)
        b.add("Steel", rod("leg_l_"+nm, (-7.0, .75, z+s*.9), (0, CY, s*(ZW+.55)), .42, WHITE), rod("leg_r_"+nm, (7.0, .75, z+s*.9), (0, CY, s*(ZW+.55)), .42, WHITE),
              rod("tie_"+nm, (-4.4, 6.0, z+s*.45), (4.4, 6.0, z+s*.45), .2, GREY), rod("tie2_"+nm, (-2.4, 10.4, s*(ZW+1.1)), (2.4, 10.4, s*(ZW+1.1)), .16, GREY),
              cyl("bearing_"+nm, [0, CY, s*(ZW+.62)], .85, .6, DK, axis="z", round=.3))
        for x in (-7.0, 7.0):
            b.add("Concrete", box(f"foot_{nm}{int(x > 0)}", P(x, .45, z+s*.9), [1.6, .6, 1.3], CONC))
    b.add("Concrete", box("base", [0, .12, 0], [18.5, .24, 8.4], "#9a968f"), box("deck", [0, .55, 0], [6.4, .65, 3.6], "#c4c0b6"),
          box("step1", [0, .42, 2.1], [2.6, .4, .7], "#c4c0b6"), box("step2", [0, .30, 2.7], [2.6, .24, .7], "#c4c0b6"))
    rail = []
    for s in (-1, 1):
        rail += [box(f"post{int(s > 0)}", P(s*3.1, 1.35, 0), [.14, 1.0, .14], "#d5483a", repeat=lin(1, 1, 3, 0, 0, 1.7)),
                 box(f"top{int(s > 0)}", P(s*3.1, 1.85, 0), [.14, .14, 3.54], "#d5483a")]
    b.add("Steel", *rail)
    mats = {"Steel_wheel": {"material": "steel", "finish": ["painted"]}, "Plastic_cabins": "plastic", "Steel": {"material": "steel", "finish": ["painted"]}, "Concrete": "concrete"}
    parts = {"wheel": {"layers": ["Steel_wheel", "Plastic_cabins"], "joint": "spin", "pivot": [0, CY, 0], "axis": [0, 0, 1]}}
    tg = tags("ferris_wheel", ["ferris wheel", "big wheel", "observation wheel", "funfair ride"], mats, parts=parts, hollow=("Steel_wheel", "Plastic_cabins", "Steel"), setting=("festival",))
    write(D, "c01", "Ferris wheel: two white rims joined by cross pins, eighteen spokes a side, eighteen gondolas in five colours with roofs, A-frame legs on both sides, loading deck with steps and rails.", tg, b.layers())


# ================================================================= 9 fire station
def fire_station():
    D = "everyday/architecture/buildings/fire_station"
    BR, BR2, MORTAR, ST, ST2, RED, REDD, SL, WHITE = "#b4553d", "#a44a36", "#cf9e86", "#ded5bf", "#bdb39c", "#d23b2e", "#9c2a22", "#545d6e", "#f0ede4"
    b = Bag()
    X0, X1, ZB, ZF, H = -6.6, 3.0, -4.4, 3.2, 6.7
    TX0, TX1, TZ0, TZ1, TH = 2.9, 6.2, -.3, 3.4, 10.2
    cuts = shell(b, X0, X1, ZB, ZF, .1, H, BR, "Brick", coping=None)
    tcuts = shell(b, TX0, TX1, TZ0, TZ1, .1, TH, BR, "Brick", well=False)
    b.add("Brick", box("courses", P(-1.0, 3.4, -.5), P(16, .025, 9), MORTAR, mode="seam", blend=.016, repeat=lin(1, 17, 1, 0, .36, 0)) if False else
          box("courses", P(-1.8, 3.35, -.6), P(9.8, .025, 7.8), MORTAR, mode="seam", blend=.016, repeat=lin(1, 18, 1, 0, .35, 0)),
          box("tcourses", P(4.55, 5.15, 1.55), P(3.5, .025, 3.9), MORTAR, mode="seam", blend=.016, repeat=lin(1, 27, 1, 0, .35, 0)))
    def around(n, x0, x1, z0, z1, y, h, out, col):
        return grp(n, [box("o", P((x0+x1)/2, y, (z0+z1)/2), P(x1-x0+2*out, h, z1-z0+2*out), col), box("i", P((x0+x1)/2, y, (z0+z1)/2), P(x1-x0-.36, h+.2, z1-z0-.36), col, mode="sub")])
    b.add("Concrete", around("plinth", X0, X1, ZB, ZF, .38, .56, .07, ST2), around("coping", X0, X1, ZB, ZF, H+.02, .34, .16, ST),
          around("tplinth", TX0, TX1, TZ0, TZ1, .38, .56, .07, ST2), around("tband", TX0, TX1, TZ0, TZ1, 6.7, .24, .10, ST), around("tcornice", TX0, TX1, TZ0, TZ1, TH, .42, .22, ST))
    b.add("Steel_roof", box("roof", P((X0+X1)/2, H-.33, (ZB+ZF)/2), P(X1-X0-.4, .08, ZF-ZB-.4), "#6c7077"))
    roof_units(b, H-.3, [(-4.2, -2.3, 1.2, 1.0), (-1.2, -.6, 1.3, .9)])
    # ---- two bays: arched red doors
    def bay(n, x, w=3.3, h=2.75):
        r = (w/2)**2/(2*.55)+.55/2
        def shape(nm, g, z0, z1, col, **k):
            return grp(nm, [box("lo", P(x, .1+h/2, (z0+z1)/2), P(w+2*g, h, z1-z0), col),
                            grp("top", [cyl("c", P(x, .1+h+.55-r, (z0+z1)/2), r+g, z1-z0, col, axis="z"), box("clip", P(x, .1+h+.6, (z0+z1)/2), P(w+2*g, 1.2, z1-z0+.4), col, mode="intersect")])], **k)
        cuts.append(shape(n+"_hole", 0, ZF-.35, ZF+.35, "#2f2a28", mode="add"))
        b.add("Concrete", grp(n+"_arch", [shape("o", .28, ZF-.02, ZF+.14, ST), shape("i", 0, ZF-.6, ZF+.6, ST, mode="sub"), box("foot", P(x, -.3, ZF), P(w+1, .8, 1), ST, mode="sub")]),
              box(n+"_key", P(x, .1+h+.72, ZF+.12), [.34, .48, .16], ST2))
        leaf = [shape("slab", -.02, ZF-.24, ZF-.12, RED),
                box("rows", P(x, 1.43, ZF-.12), P(w-.05, .035, .06), REDD, mode="sub", repeat=lin(1, 4, 1, 0, .52, 0)),
                box("win_hole", P(x, 2.55, ZF-.12), [.50, .48, .10], REDD, mode="sub", repeat=lin(4, 1, 1, .74, 0, 0))]
        b.add("Steel_door_"+n, grp(n+"_leaf", leaf), box(n+"_bar", P(x, .1+h-.02, ZF-.1), P(w-.1, .12, .06), REDD), box(n+"_handle", P(x, .55, ZF-.1), [.5, .07, .07], "#2b2d31"))
        b.add("Clear_glass_"+n, box(n+"_panes", P(x, 2.55, ZF-.20), [.52, .50, .05], "#3d5a74", repeat=lin(4, 1, 1, .74, 0, 0)))
        return {"layers": ["Steel_door_"+n, "Clear_glass_"+n], "joint": "slide", "pivot": P(x, 1.6, ZF-.18), "axis": [0, 1, 0]}
    parts = {"door_left": bay("left", -4.4), "door_right": bay("right", -.35)}
    # ---- upper windows with stone arches
    def awin(cl, turn, x, y, z, w=.72, h=1.35, name="a"):
        window(b, cl, turn, x, y, z, w, h, WHITE, ST, bars=2, lintel=False, name=name)
        b.add("Concrete", face(name+"_hood", x, y, z, turn, [grp("h", [cyl("o", [0, h/2-.28, .03], w/2+.20, .12, ST, axis="z"), cyl("i", [0, h/2-.36, .03], w/2+.04, .5, ST, axis="z", mode="sub"),
                                                                box("clip", [0, h/2+.3, .03], [w+.5, .56, .4], ST, mode="intersect")])]))
    for i, x in enumerate((-5.7, -4.7, -3.7, -2.0, -1.0, 0.0, 1.0, 2.0)):
        awin(cuts, 0, x, 4.95, ZF, .58, 1.35, name=f"fw{i}")
    for i, z in enumerate((-2.7, -.6, 1.5)):
        awin(cuts, -90, X0, 4.95, z, name=f"lw{i}")
        awin(cuts, -90, X0, 2.0, z, name=f"lg{i}")
        awin(cuts, 90, X1, 4.95, z-1.8 if z > 1 else z-.4, name=f"rw{i}")
    for i, x in enumerate((-4.9, -2.3, .4)):
        awin(cuts, 180, x, 4.95, ZB, name=f"bw{i}")
        awin(cuts, 180, x, 2.0, ZB, name=f"bg{i}")
    awin(tcuts, 0, (TX0+TX1)/2, 5.0, TZ1, name="tw0"); awin(tcuts, 90, TX1, 5.0, 1.55, name="tw1"); awin(tcuts, 90, TX1, 2.2, 1.55, name="tw2"); awin(tcuts, 180, 4.55, 5.0, TZ0, name="tw3")
    # tower door
    cx = (TX0+TX1)/2
    parts["door_tower"] = door(b, tcuts, cx, TZ1, 1.2, 2.3, RED, REDD, y0=.12, name="tdoor")
    # clock on the tower, hands but no numbers
    for n, at, turn in (("clk_f", (cx, 8.35, TZ1), 0), ("clk_r", (TX1, 8.35, 1.55), 90), ("clk_l", (TX0, 8.35, 1.55), -90)):
        b.add("Concrete", face(n, *at, turn, [cyl("rim", [0, 0, .02], .68, .14, ST, axis="z"), cyl("face", [0, 0, .06], .54, .12, "#f6f3ea", axis="z")]))
        b.add("Steel", face(n+"_hands", *at, turn, [box("hour", [.10, .10, .13], [.07, .36, .03], "#2b2d31", rotate=[0, 0, -45]), box("min", [-.0, .18, .14], [.055, .44, .03], "#2b2d31"), cyl("pin", [0, 0, .14], .07, .05, "#2b2d31", axis="z"),
                                              box("tick", [0, .43, .125], [.06, .12, .02], "#2b2d31", mirror="y"), box("tick2", [.43, 0, .125], [.12, .06, .02], "#2b2d31", mirror="x")]))
    # ---- lantern on top: white frame with arched openings, bell, pyramid roof, weathervane
    tz = (TZ0+TZ1)/2
    b.add("Lumber", grp("lantern", [box("body", [0, TH+1.15, 0], [2.9, 1.9, 3.0], WHITE),
                                   box("hollow", [0, TH+1.1, 0], [2.4, 1.7, 2.5], ST2, mode="sub"),
                                   grp("open_f", [box("lo", [-.55, TH+1.0, 0], [.78, 1.1, 4], ST2), cyl("hi", [-.55, TH+1.55, 0], .39, 4, ST2, axis="z")], mode="sub"),
                                   grp("open_f2", [box("lo", [.55, TH+1.0, 0], [.78, 1.1, 4], ST2), cyl("hi", [.55, TH+1.55, 0], .39, 4, ST2, axis="z")], mode="sub"),
                                   grp("open_s", [box("lo", [0, TH+1.0, -.57], [4, 1.1, .80], ST2), cyl("hi", [0, TH+1.55, -.57], .40, 4, ST2, axis="x")], mode="sub"),
                                   grp("open_s2", [box("lo", [0, TH+1.0, .57], [4, 1.1, .80], ST2), cyl("hi", [0, TH+1.55, .57], .40, 4, ST2, axis="x")], mode="sub")], at=P(cx, 0, tz)),
          box("lantern_cornice", P(cx, TH+2.18, tz), [3.2, .22, 3.3], ST))
    b.add("Brass", lathe("bell", P(cx, TH+1.45, tz), [[0, -.41], [.48, -.40], [.46, -.30], [.30, .0], [.22, .34], [0, .40]], "#c99b3c"))
    b.add("Steel", cyl("bell_bar", P(cx, TH+1.95, tz), .07, 2.6, "#2b2d31", axis="x"))
    b.add("Slate", box("tower_roof", P(cx, TH+3.05, tz), [4.0, 1.55, 4.1], SL, cone=.82), box("roof_lip", P(cx, TH+2.33, tz), [4.1, .16, 4.2], "#434b5a"),
          box("roof_cap", P(cx, TH+3.95, tz), [.82, .36, .84], "#434b5a"))
    b.add("Steel", grp("vane", [cyl("rod", [0, .62, 0], .06, 1.3, "#2b2d31"), ball("knob", [0, .30, 0], .30, "#c9403a"), box("arrow", [0, .95, 0], [1.3, .09, .09], "#2b2d31"),
                                poly("tail", [(-.72, .83), (-.50, .95), (-.72, 1.07)], -.03, .03, "#2b2d31"), poly("head", [(.60, .80), (.92, .95), (.60, 1.10)], -.03, .03, "#2b2d31"),
                                ball("tip", [0, 1.3, 0], .16, "#2b2d31")], at=P(cx, TH+4.05, tz)))
    b.add("Concrete", box("apron", P(-2.4, .06, ZF+1.0), [8.4, .12, 2.1], "#aba79f"), box("apron_tower", P(cx, .07, TZ1+.5), [2.6, .14, 1.1], "#c4bfb3"))
    mats = {"Brick": "brick", "Concrete": "concrete", "Lumber": {"material": "lumber", "finish": ["painted"]}, "Steel_roof": "steel", "Clear_glass": "clear_glass", "Wood_door": "wood",
            "Clear_glass_door": "clear_glass", "Steel_door_left": {"material": "steel", "finish": ["painted"]}, "Steel_door_right": {"material": "steel", "finish": ["painted"]},
            "Clear_glass_left": "clear_glass", "Clear_glass_right": "clear_glass", "Steel": "steel", "Brass": "brass", "Slate": "slate"}
    tg = tags("fire_station", ["fire station", "firehouse", "fire hall", "fire brigade"], mats, parts=parts,
              hollow=("Brick", "Concrete", "Steel_roof", "Slate", "Lumber", "Steel_door_left", "Steel_door_right"))
    write(D, "c01", "Fire station: two floors of red brick with two arched red bay doors, stone trim and arched windows, corner tower with clock faces, open bell lantern, slate pyramid roof and weathervane.", tg, b.layers())


# ================================================================= 10 haunted house
def haunted_house():
    D = "everyday/architecture/buildings/haunted_house"
    WD, WD2, WD3, RF, RF2, IRON, TRIM, GLOW = "#8c8274", "#6f665b", "#544c44", "#3e4857", "#2f3743", "#2a2c31", "#a59a88", "#59636a"
    b = Bag()
    cuts, tcuts, wcuts = [], [], []
    FL = .9
    # masses: left gabled wing, centre, tall tower, right bay
    def mass(n, x0, x1, z0, z1, y1, cl):
        b.add("Lumber", grp(n, [box("block", P((x0+x1)/2, y1/2+.02, (z0+z1)/2), P(x1-x0, y1, z1-z0), WD), grp("openings", cl, mode="sub")]))
        b.add("Lumber", box(n+"_boards", P((x0+x1)/2, y1/2, (z0+z1)/2), P(.035, y1-.1, z1-z0+.04), WD2, repeat=lin(int((x1-x0)/.55), 1, 1, .55, 0, 0)) if False else
              grp(n+"_boards", [box("f", P((x0+x1)/2, y1/2+.02, (z0+z1)/2), P(.045, y1-.1, z1-z0+.05), WD2, repeat=lin(int((x1-x0-.3)/.6)+1, 1, 1, .6, 0, 0)),
                                box("s", P((x0+x1)/2, y1/2+.02, (z0+z1)/2), P(x1-x0+.05, y1-.1, .045), WD2, repeat=lin(1, 1, int((z1-z0-.3)/.6)+1, 0, 0, .6)),
                                grp("keep", cl, mode="sub")]))
        for i, (x, z) in enumerate(((x0, z0), (x1, z0), (x0, z1), (x1, z1))):
            b.add("Lumber", box(f"{n}_corner{i}", P(x, y1/2+.02, z), P(.22, y1, .22), WD3))
    LX0, LX1, LZ1 = -6.2, -2.2, 1.9
    CX0, CX1, CZ1 = -2.3, 2.1, 1.2
    RX0, RX1, RZ1 = 2.0, 5.6, 1.7
    ZB = -3.6
    mass("left", LX0, LX1, ZB, LZ1, 6.6, cuts)
    mass("right", RX0, RX1, ZB, RZ1, 6.2, wcuts)
    mass("tower", -1.9, 1.7, -1.6, 2.3, 9.6, tcuts)
    mass("back", CX0, CX1, ZB, CZ1-1.0, 6.4, [])
    b.d["Lumber"] = [x for x in b.d["Lumber"]]
    # ---- gabled roofs (ridge front to back)
    def gable(n, x0, x1, z0, z1, ye, rise, over=.45):
        cx, hw = (x0+x1)/2, (x1-x0)/2
        b.add("Lumber", poly(n+"_gable", [(cx-hw, ye-.05), (cx+hw, ye-.05), (cx, ye+rise-.05)], z0+.05, z1, WD))
        ex = hw+over; ry = ye+rise+.12; ey = ye-rise*over/hw+.12
        ang = math.degrees(math.atan2(ry-ey, ex)); sl = math.hypot(ex, ry-ey)
        for s in (-1, 1):
            b.add("Slate", grp(f"{n}_slope{int(s > 0)}", [box("s", [0, 0, 0], P(sl+.12, .20, z1-z0+.55), RF),
                                                          box("courses", [0, .11, 0], P(.05, .05, z1-z0+.7), RF2, mode="sub", repeat=lin(int(sl/.46), 1, 1, .46, 0, 0))],
                              at=P(cx+s*ex/2, (ry+ey)/2, (z0+z1)/2+.1), rotate=[0, 0, r4(-s*ang)]))
            b.add("Lumber_trim", box(f"{n}_barge{int(s > 0)}", P(cx+s*ex/2, (ry+ey)/2-.12, z1+.36), P(sl+.1, .24, .14), TRIM, rotate=[0, 0, r4(-s*ang)]))
        b.add("Iron", box(n+"_ridge", P(cx, ry+.10, (z0+z1)/2+.1), P(.14, .14, z1-z0+.6), IRON),
              box(n+"_spikes", P(cx, ry+.42, (z0+z1)/2+.1), [.09, .62, .09], IRON, cone=.7, repeat=lin(1, 1, int((z1-z0)/.55)+1, 0, 0, .55)),
              grp(n+"_finial", [cyl("rod", [0, .55, 0], .07, 1.1, IRON), ball("orb", [0, .5, 0], .26, IRON), box("tip", [0, 1.22, 0], [.2, .4, .2], IRON, cone=.95)], at=P(cx, ry, z1+.36)))
    gable("lg", LX0, LX1, ZB, LZ1, 6.6, 2.9)
    gable("rg", RX0, RX1, ZB, RZ1, 6.2, 2.6)
    b.add("Slate", box("back_roof", P((CX0+CX1)/2, 7.0, -2.2), P(CX1-CX0+.6, 1.3, 3.2), RF, cone=.6))
    # ---- tower roof: steep mansard with a flat top and iron cresting
    tcx, tcz = -.1, .35
    b.add("Lumber_trim", box("tower_cornice", P(tcx, 9.65, tcz), [4.15, .28, 4.45], TRIM), box("tower_band", P(tcx, 6.75, tcz), [3.85, .22, 4.15], TRIM))
    b.add("Slate", grp("mansard", [box("body", [0, 11.55, 0], [4.0, 3.6, 4.3], RF, cone=.56),
                                   grp("courses", [box("c", [0, 0, 0], [6, .05, 6], RF2, repeat=lin(1, 7, 1, 0, .48, 0))], at=[0, 11.54, 0], mode="seam", blend=.03)], at=P(tcx, 0, tcz)))
    b.add("Iron", grp("cresting", [box("rail", [0, 13.42, 0], [1.9, .14, 2.0], IRON), box("hole", [0, 13.42, 0], [1.6, .5, 1.7], IRON, mode="sub")], at=P(tcx, 0, tcz)),
          grp("crest_front", [box("p", [0, 0, 0], [.09, .72, .09], IRON, cone=.6, repeat=lin(5, 1, 1, .43, 0, 0))], at=P(tcx, 13.75, tcz+.93)),
          grp("crest_back", [box("p", [0, 0, 0], [.09, .72, .09], IRON, cone=.6, repeat=lin(5, 1, 1, .43, 0, 0))], at=P(tcx, 13.75, tcz-.93)),
          grp("crest_sides", [box("p", [0, 0, 0], [.09, .72, .09], IRON, cone=.6, repeat=lin(1, 1, 3, 0, 0, .46))], at=P(tcx-.86, 13.75, tcz)),
          grp("crest_sides2", [box("p", [0, 0, 0], [.09, .72, .09], IRON, cone=.6, repeat=lin(1, 1, 3, 0, 0, .46))], at=P(tcx+.86, 13.75, tcz)),
          grp("spire", [cyl("rod", [0, .7, 0], .09, 1.5, IRON), ball("orb", [0, .6, 0], .36, IRON), box("tip", [0, 1.7, 0], [.3, .6, .3], IRON, cone=.95)], at=P(tcx-.86, 13.6, tcz+.93), mirror=None),
          grp("spire2", [cyl("rod", [0, .7, 0], .09, 1.5, IRON), ball("orb", [0, .6, 0], .36, IRON), box("tip", [0, 1.7, 0], [.3, .6, .3], IRON, cone=.95)], at=P(tcx+.86, 13.6, tcz+.93)))
    # round-topped dormer window on the mansard
    b.add("Lumber_trim", grp("dormer", [box("body", [0, 0, 0], [1.0, 1.1, 1.0], WD), cyl("top", [0, .55, 0], .5, 1.0, WD, axis="z"),
                                        grp("hole", [box("h", [0, .05, .5], [.62, .8, .4], WD3), cyl("a", [0, .45, .5], .31, .4, WD3, axis="z")], mode="sub")], at=P(tcx, 11.0, tcz+1.65)),
          poly("dormer_hat", [(tcx-.75, 11.9), (tcx+.75, 11.9), (tcx, 12.65)], tcz+1.0, tcz+2.25, TRIM))
    b.add("Clear_glass", box("dormer_pane", P(tcx, 11.15, tcz+1.98), [.64, .9, .05], GLOW), box("dormer_bar", P(tcx, 11.15, tcz+2.02), [.05, .9, .03], "#3a332c"))
    # ---- arched crooked windows
    def awin(name, cl, turn, x, y, z, w=.9, h=1.5, tilt=0, shutter=False):
        put = lambda kids: face(name, x, y, z, turn, kids)
        cl.append(put([box("h", [0, -.1, 0], [w, h-.2, .34], "#22252b"), cyl("a", [0, h/2-.2, 0], w/2, .34, "#22252b", axis="z")]))
        b.add("Lumber_trim", put([grp("frame", [box("lo", [0, -.1, .02], [w+.24, h-.2, .12], TRIM), cyl("hi", [0, h/2-.2, .02], w/2+.12, .12, TRIM, axis="z"),
                                                grp("in", [box("lo", [0, -.1, .02], [w-.04, h-.24, .5], TRIM), cyl("hi", [0, h/2-.2, .02], w/2-.02, .5, TRIM, axis="z")], mode="sub")]),
                                  box("bar_v", [0, .02, -.07], [.07, h-.05, .06], WD3), box("bar_h", [0, -.05, -.07], [w, .07, .062], WD3, rotate=[0, 0, tilt]),
                                  box("sill", [0, -h/2-.04, .08], [w+.36, .13, .24], TRIM, rotate=[0, 0, tilt*.5])]))
        b.add("Clear_glass", put([box("pane", [0, .02, -.13], [w, h, .05], GLOW)]))
        if shutter:
            b.add("Lumber_trim", put([box("shut", [-w/2-.34, -.18, .09], [.46, h*.85, .08], WD3, rotate=[0, 0, 9])]))
    awin("t_up", tcuts, 0, tcx, 8.4, 2.3, .95, 1.6, tilt=2)
    awin("t_mid", tcuts, 0, tcx-.62, 5.45, 2.3, .72, 1.5)
    awin("t_mid2", tcuts, 0, tcx+.62, 5.45, 2.3, .72, 1.5, tilt=-4)
    awin("t_l", tcuts, -90, -1.9, 8.35, .35, .85, 1.45)
    awin("t_r", tcuts, 90, 1.7, 8.35, .35, .85, 1.45, tilt=3)
    awin("t_b", tcuts, 180, tcx, 8.35, -1.6, .85, 1.45)
    for s_, x, z, cl in (("l", -4.2, LZ1, cuts), ("r", 3.8, RZ1, wcuts)):
        awin(s_+"_up", cl, 0, x, 4.9, z, 1.15, 1.7, tilt=3 if s_ == "l" else -3, shutter=(s_ == "l"))
        awin(s_+"_attic", cl, 0, x, 7.35, z, .62, .95)
        b.d["Lumber"].append(grp(s_+"_attic_cut", [box("h", P(x, 7.25, z), [.62, .75, .34], "#22252b"), cyl("a", P(x, 7.62, z), .31, .34, "#22252b", axis="z")], mode="sub")) if False else None
    awin("r_low", wcuts, 0, 3.8, 2.3, RZ1, 1.1, 1.7)
    for i, z in enumerate((-2.2, .3)):
        awin(f"ls{i}", cuts, -90, LX0, 4.9, z, .9, 1.6, tilt=4*(1-2*i)); awin(f"lsg{i}", cuts, -90, LX0, 2.4, z, .9, 1.6)
        awin(f"rs{i}", wcuts, 90, RX1, 4.6, z, .9, 1.6); awin(f"rsg{i}", wcuts, 90, RX1, 2.3, z, .9, 1.6, tilt=-4*i)
    for i, x in enumerate((-4.2, 3.8)):
        awin(f"bk{i}", cuts if i == 0 else wcuts, 180, x, 4.6, ZB, .95, 1.6)
        awin(f"bkg{i}", cuts if i == 0 else wcuts, 180, x, 2.3, ZB, .95, 1.6)
    # ---- porch across the front: deck, posts, slate lean-to roof, railing, steps, door
    PZ = 3.7
    b.add("Lumber_deck", box("deck", P(-2.3, FL-.1, 2.3), [8.2, .2, 2.9], WD2), box("skirt", P(-2.3, (FL-.2)/2, 2.3), [8.0, FL-.2, 2.6], WD3),
          box("skirt_slats", P(-2.3, (FL-.2)/2, 3.62), [.09, FL-.24, .08], "#3b352f", repeat=lin(17, 1, 1, .47, 0, 0)))
    for i, x in enumerate((-6.25, -4.6, -2.9, -1.35, .9, 1.65)):
        b.add("Lumber_trim", grp(f"post{i}", [box("shaft", [0, FL+1.25, 0], [.17, 2.5, .17], TRIM), box("foot", [0, FL+.2, 0], [.27, .4, .27], TRIM), box("cap", [0, FL+2.32, 0], [.28, .2, .28], TRIM),
                                             box("brace", [.24, FL+2.18, 0], [.5, .09, .07], TRIM, rotate=[0, 0, 38]), box("brace2", [-.24, FL+2.18, 0], [.5, .09, .07], TRIM, rotate=[0, 0, -38])], at=P(x, 0, PZ-.15)))
    b.add("Lumber_trim", box("porch_beam", P(-2.3, FL+2.55, PZ-.15), [8.25, .2, .2], TRIM))
    b.add("Slate", grp("porch_roof", [box("s", [0, 0, 0], [8.6, .18, 2.45], RF, rotate=[17, 0, 0]),
                                      box("courses", [-4.0, .0, 0], [.05, .5, 2.6], RF2, mode="sub", rotate=[17, 0, 0]) if False else grp("c", [box("c", [0, .10, 0], [9, .05, .05], RF2, mode="sub", repeat=lin(1, 1, 5, 0, 0, .46))], at=[0, 0, -.9], mode="sub") if False else
                                      box("seam_l", [0, .09, -.35], [9, .04, .05], RF2, mode="sub"), box("seam_m", [0, -.05, .1], [9, .04, .05], RF2, mode="sub"), box("seam_h", [0, -.19, .55], [9, .04, .05], RF2, mode="sub")],
                      at=P(-2.3, FL+2.98, 2.85)))
    for x0, x1 in ((-6.25, -2.9), (.9, 1.65)):
        w = x1-x0; n = max(2, int(w/.32))
        b.add("Lumber_trim", box(f"rail{round(x0*10)}", P((x0+x1)/2, FL+.82, PZ-.15), P(w, .09, .1), TRIM),
              box(f"bal{round(x0*10)}", P((x0+x1)/2, FL+.42, PZ-.15), [.07, .82, .07], TRIM, repeat=lin(n-1, 1, 1, w/n, 0, 0)))
    b.add("Lumber_trim", box("rail_end", P(-6.25, FL+.82, 2.75), [.1, .09, 1.5], TRIM), box("bal_end", P(-6.25, FL+.42, 2.75), [.07, .82, .07], TRIM, repeat=lin(1, 1, 4, 0, 0, .34)))
    for i in range(4):
        h = FL*(4-i)/4
        b.add("Stone_steps", box(f"step{i}", P(-.9, h/2, PZ+.1+.34*i), P(2.3+.12*i, h, .38), "#7d7a73" if i % 2 else "#8d8a82"))
    # doorway: arched, crooked door
    dx = tcx-.8
    tcuts.append(grp("doorway", [box("h", P(dx, FL+1.0, 2.3), [1.25, 2.0, .5], "#1e2025"), cyl("a", P(dx, FL+2.0, 2.3), .625, .5, "#1e2025", axis="z")]))
    b.add("Wood_door", grp("leaf", [box("slab", [dx, FL+1.0, 2.15], [1.2, 1.98, .1], "#4a352a"), cyl("top", [dx, FL+1.98, 2.15], .6, .1, "#4a352a", axis="z"),
                                    box("planks", [dx, FL+1.3, 2.21], [.03, 2.6, .05], "#2e2019", mode="sub", repeat=lin(3, 1, 1, .3, 0, 0))]),
          ball("knob", P(dx+.4, FL+1.0, 2.23), .11, "#b08d46"), box("strap", P(dx-.3, FL+1.55, 2.215), [.62, .09, .03], IRON), box("strap2", P(dx-.3, FL+.5, 2.215), [.62, .09, .03], IRON))
    b.add("Lumber_trim", grp("door_surround", [box("lo", [0, 1.0, 0], [1.55, 2.0, .16], TRIM), cyl("hi", [0, 2.0, 0], .775, .16, TRIM, axis="z"),
                                               grp("in", [box("lo", [0, .9, 0], [1.25, 2.2, .6], TRIM), cyl("hi", [0, 2.0, 0], .625, .6, TRIM, axis="z")], mode="sub")], at=P(dx, FL, 2.33)))
    b.add("Lumber_trim", awin and box("left_porch_frame", P(-4.2, 2.2, LZ1+.05), [1.5, 1.7, .1], TRIM) or box("x", [0, 0, 0], [1, 1, 1], TRIM))
    b.add("Clear_glass", box("left_porch_pane", P(-4.2, 2.2, LZ1+.11), [1.2, 1.42, .05], GLOW))
    b.add("Lumber_trim", box("lp_v", P(-4.2, 2.2, LZ1+.15), [.08, 1.45, .05], WD3), box("lp_h", P(-4.2, 2.25, LZ1+.15), [1.22, .08, .05], WD3, rotate=[0, 0, 3]))
    # boards nailed over a window, chimneys, weeds
    b.add("Lumber_deck", box("nailed1", P(3.8, 2.45, RZ1+.14), [1.5, .2, .07], "#7a5c40", rotate=[0, 0, 24]), box("nailed2", P(3.8, 2.15, RZ1+.17), [1.45, .2, .07], "#6d5138", rotate=[0, 0, -18]))
    for i, (x, z, y) in enumerate(((-5.2, -1.6, 9.9), (4.6, -2.2, 9.3))):
        b.add("Brick", box(f"chim{i}", P(x, y-1.6, z), [.66, 3.2, .66], "#6e4a42"), box(f"chimcap{i}", P(x, y+.05, z), [.86, .2, .86], "#54362f"), cyl(f"chimpot{i}", P(x, y+.35, z), .2, .5, "#3b2a26"))
    for i, (x, z, s) in enumerate(((-6.6, 3.9, 1.0), (-5.5, 4.05, .7), (2.4, 2.0, 1.1), (3.6, 1.95, .8), (5.5, 1.9, 1.0), (1.0, 4.4, .6))):
        b.add("Leaf", grp(f"weed{i}", [ball("a", [0, .22*s, 0], P(.8*s, .5*s, .6*s), "#6d7a3c"), ball("b", [.34*s, .16*s, .08], P(.5*s, .34*s, .4*s), "#7f8a47"), ball("c", [-.3*s, .14*s, .1], P(.45*s, .3*s, .4*s), "#5b6832")], at=P(x, 0, z)))
    mats = {"Lumber": {"material": "lumber", "condition": ["weathered"]}, "Lumber_trim": {"material": "lumber", "condition": ["weathered"]}, "Lumber_deck": "lumber", "Slate": "slate", "Iron": "iron",
            "Clear_glass": "clear_glass", "Stone_steps": "stone", "Wood_door": "wood", "Brick": "brick", "Leaf": "leaf"}
    part = {"layers": ["Wood_door"], "joint": "hinge", "pivot": [round(dx-.6, 3), FL+1.0, 2.15], "axis": [0, 1, 0]}
    tg = tags("haunted_house", ["haunted house", "spooky house", "ghost house", "creepy mansion"], mats, parts={"door": part}, hollow=("Lumber", "Slate"), setting=("graveyard", "village"))
    write(D, "c01", "Haunted house: weathered grey Victorian with a tall mansard tower and iron cresting, two steep gabled wings, crooked arched windows, sagging porch with posts and rail, stone steps, weeds.", tg, b.layers())


FUN = {f.__name__: f for f in (barber_shop, beach_hut, butcher, car_wash, florist, jewelry_store, chateau, ferris_wheel, fire_station, haunted_house)}
if __name__ == "__main__":
    for n in (sys.argv[1:] or list(FUN)):
        FUN[n]()
