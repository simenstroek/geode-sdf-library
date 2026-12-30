"""ev2 batch b34: church and bridge. python tools/designs/ev2_b34b.py [church] [bridge]  (writes candidates/c01.json)"""
import math, sys
from ev2_b01 import Bag, tags, write
from sdfkit import box, cyl, ball, grp, lin

AR = "everyday/architecture/buildings/"
def r4(v): return [round(float(x), 4) for x in v]
M = dict(mirror="x")

# ---------------------------------------------------------------- church
ST, ST2, STONE, STONE2, SL, SL2, WD, WD2, GL, GLT, BR, DK = "#e9e2cf", "#d8cfb8", "#a89478", "#8d7a60", "#66717f", "#4f5966", "#8a5530", "#5c3418", "#4c6e86", "#a9c8d8", "#c8a03c", "#4a3d32"

def pointed(n, w, h, d, c, at=(0, 0, 0), **k):
    "pointed-arch prism: foot at `at`, w wide, straight up to h, apex at h + .866 w"
    return grp(n, [box(n+"_r", [0, h/2, 0], [w, h, d], c),
                   grp(n+"_a", [cyl("c1", [w/2, h, 0], w, d, c, axis="z"), cyl("c2", [-w/2, h, 0], w, d, c, axis="z", mode="intersect"),
                                box("up", [0, h+w/2, 0], [2*w, w, d+.2], c, mode="intersect")])], at=list(at), **k)

def frame(n, w, h, mull=True):
    "stone surround, glazing and bars of a pointed window; local z 0 = wall face"
    trim = [grp(n+"_ring", [pointed("o", w+.36, h, .24, STONE, at=(0, 0, 0)), pointed("i", w, h, 1.0, STONE, mode="sub")]),
            box("sill", [0, -.1, .06], [w+.55, .22, .34], STONE)]
    bars = [box("mull", [0, (h+w*.8)/2, -.19], [.09, h+w*.8, .08], WD), box("bar", [0, h*.55, -.19], [w, .08, .08], WD)] if mull else []
    pane = [pointed("pane", w+.06, h, .08, GL, at=(0, 0, -.27)), box("glint", [-w*.22, h*.55, -.228], [w*.11, h*.6, .012], GLT, rotate=[0, 0, -24])]
    return trim, bars, pane

def church():
    b = Bag()
    cuts, trims, bars, panes = [], [], [], []
    def window(n, at, turn, w, h, rep=None, mirror=None, mull=True, centre=(0, 0, 0)):
        k = dict(rotate=[0, turn, 0])
        t, br, p = frame(n, w, h, mull)
        for bag, kids in ((cuts, [pointed("hole", w, h, .7, DK)]), (trims, t), (bars, br), (panes, p)):
            if not kids: continue
            g = grp(f"{n}", kids, at=list(at), **k)
            if rep or mirror:
                g = grp(f"{n}_set", [g], at=list(centre), **({"repeat": rep} if rep else {}), **({"mirror": mirror} if mirror else {}))
            bag.append(g)
    window("side", (5.2, 2.3, 0), 90, 1.15, 2.1, rep=lin(1, 1, 4, 0, 0, 3.0), mirror="x", centre=(0, 0, -2.3))
    window("front", (3.85, 2.3, 6.0), 0, 1.0, 2.0, mirror="x")
    window("back", (2.4, 2.3, -9.0), 180, 1.3, 2.4, mirror="x")
    window("apse", (0, 7.0, -9.0), 180, 1.1, 1.4)
    window("belfry_f", (0, 12.7, 9.4), 0, 1.5, 1.8, mull=False)
    window("belfry_b", (0, 12.7, 4.4), 180, 1.5, 1.8, mull=False)
    window("belfry_s", (2.5, 12.7, 6.9), 90, 1.5, 1.8, mirror="x", mull=False)
    window("mid_f", (0, 7.3, 9.4), 0, 1.0, 1.4)
    window("tower_s", (2.5, 2.3, 7.7), 90, .8, 1.7, mirror="x")
    # belfry louvres
    lv = [box("slat", [0, 0, 0], [1.56, .1, .28], WD2, rotate=[35, 0, 0])]
    for n, at, turn, mr in (("lf", (0, 13.95, 9.2), 0, None), ("lb", (0, 13.95, 4.6), 180, None), ("ls", (2.3, 13.95, 6.9), 90, "x")):
        g = grp(n, [grp("s", [*lv], repeat=lin(1, 6, 1, 0, .48, 0))], at=list(at), rotate=[0, turn, 0])
        bars.append(grp(n+"_set", [g], mirror=mr) if mr else g)
    # ---- walls: nave with gables, tower, porch
    a = math.atan2(4.2, 5.2); n_ = (math.sin(a), math.cos(a))
    def gable(n, hw, eave, rise, depth, z, c):
        t = math.atan2(rise, hw); nx, ny = math.sin(t), math.cos(t); p = (hw/2, eave+rise/2)
        return grp(n, [box("block", [0, (eave+rise)/2, z], [2*hw, eave+rise, depth], c),
                       box("slope", [p[0]-nx*15, p[1]-ny*15, z], [30, 30, depth+1], c, rotate=[0, 0, -math.degrees(t)], mode="intersect", mirror="x")])
    walls = [gable("nave", 5.2, 7.0, 4.2, 15.0, -1.5, ST),
             box("tower", [0, 8.25, 6.9], [5.0, 16.5, 5.0], ST),
             gable("porch", 1.8, 3.9, 1.9, 1.7, 10.15, ST)]
    door_cut = pointed("doorway", 1.9, 2.25, 1.0, DK, at=(0, .6, 11.0))
    b.add("Limestone", grp("walls", [*walls, grp("openings", [*cuts, door_cut], mode="sub")]))
    # trim in brown stone: plinth, strings, corner strips
    def band(n, x, z, w, d, y, h, out=.18, c=STONE):
        return grp(n, [box("o", [x, y, z], [w+2*out, h, d+2*out], c), box("i", [x, y, z], [w-.5, h+1, d-.5], c, mode="sub")])
    plinth = grp("plinth", [band("nave_p", 0, -1.5, 10.4, 15.0, .5, 1.0), band("tower_p", 0, 6.9, 5.0, 5.0, .5, 1.0), box("porch_p", [0, .5, 10.3], [3.9, 1.0, 1.7], STONE),
                            box("door_gap", [0, 1.4, 11.0], [1.9, 1.6, 1.6], STONE, mode="sub"),
                            box("joint", [0, .5, -1.5], [10.9, .045, 15.5], STONE2, mode="seam", blend=.03)])
    b.add("Sandstone", plinth, band("string", 0, 6.9, 5.0, 5.0, 11.4, .3, .22, ST2), band("top", 0, 6.9, 5.0, 5.0, 16.45, .34, .3, ST2),
          box("eave", [5.28, 6.86, -1.5], [.26, .26, 15.0], ST2, **M),
          box("corner", [5.2, 3.9, -8.95], [.26, 5.9, .3], ST2, **M))
    b.add("Sandstone", *trims)
    b.add("Sandstone", box("step1", [0, .1, 12.05], [3.6, .2, .5], "#bcb4a4"), box("step2", [0, .2, 11.65], [3.1, .4, .5], "#cac2b2"), box("step3", [0, .3, 11.2], [2.6, .6, .6], "#bcb4a4"),
          grp("door_arch", [pointed("o", 2.4, 2.25, .3, STONE, at=(0, .6, 11.0)), pointed("i", 1.9, 2.3, 1.0, STONE, at=(0, .55, 11.0), mode="sub")]))
    # ---- slate roofs: two slopes each with course lines
    def roof(n, hw, eave, rise, z0, z1, over, courses, th=.34):
        t = math.atan2(rise, hw); L = math.hypot(hw, rise)+over; deg = math.degrees(t)
        # local u: down the slope from the ridge
        cx, cy = math.cos(t)*L/2+math.sin(t)*th*.4, eave+rise-math.sin(t)*L/2+math.cos(t)*th*.4
        g = grp(n, [box("slab", [0, 0, 0], [L, th, z1-z0], SL),
                    box("course", [0, th/2, 0], [.07, .09, z1-z0+.2], SL2, mode="seam", blend=.05, repeat=lin(courses, 1, 1, L/(courses+1), 0, 0))],
                at=[cx, cy, (z0+z1)/2], rotate=[0, 0, -deg])
        return grp(n+"_pair", [g], mirror="x")
    b.add("Slate", roof("nave_roof", 5.2, 7.0, 4.2, -9.45, 6.0, .55, 9), roof("porch_roof", 1.8, 3.9, 1.9, 9.3, 11.35, .35, 3, .24),
          box("ridge", [0, 11.42, -1.72], [.4, .26, 15.5], SL2, round=.3), box("porch_ridge", [0, 6.0, 10.35], [.3, .2, 2.0], SL2, round=.3))
    b.add("Slate", box("spire_skirt", [0, 17.15, 6.9], [6.2, 1.1, 6.2], SL, cone=.2), box("spire", [0, 21.0, 6.9], [5.1, 7.4, 5.1], SL, cone=.95),
          box("spire_course", [0, 21.0, 6.9], [6, .06, 6], SL2, mode="seam", blend=.05, repeat=lin(1, 8, 1, 0, .7, 0)))
    b.add("Brass", box("cross_post", [0, 25.2, 6.9], [.22, 1.7, .22], BR, round=.2), box("cross_arm", [0, 25.45, 6.9], [1.0, .22, .2], BR, round=.2), ball("cross_ball", [0, 24.55, 6.9], .55, BR),
          cyl("cross_foot", [0, 24.3, 6.9], .2, .4, BR))
    b.add("Lumber", *bars)
    b.add("Clear_glass", *panes)
    # ---- the two door leaves, hinged at the jambs
    parts = {}
    for side, sx in (("left", -1), ("right", 1)):
        leaf = grp("leaf", [pointed("shape", 1.86, 2.25, .12, WD, at=(0, .6, 10.66)), box("half", [sx*.56, 2.6, 10.66], [1.1, 4.6, .5], WD, mode="intersect"),
                            box("plank", [sx*.32, 2.6, 10.72], [.035, 4.6, .06], WD2, mode="seam", blend=.03), box("plank2", [sx*.63, 2.6, 10.72], [.035, 4.6, .06], WD2, mode="seam", blend=.03)])
        iron = [box("strap", [sx*.62, y, 10.73], [.62, .09, .05], "#3a3430") for y in (1.15, 2.75)]
        b.add("Lumber_door_"+side, grp("door", [leaf, *iron, ball("knob", [sx*.14, 2.0, 10.76], .15, BR)]))
        parts["door_"+side] = {"layers": ["Lumber_door_"+side], "joint": "hinge", "pivot": [sx*.93, 1.9, 10.66], "axis": [0, 1, 0]}
    mats = {"Limestone": "limestone", "Sandstone": "sandstone", "Slate": "slate", "Brass": "brass", "Lumber": "lumber", "Clear_glass": "clear_glass", "Lumber_door_left": "oak", "Lumber_door_right": "oak"}
    tg = tags("church", ["chapel", "parish church", "village church"], mats, parts=parts, hollow=("Limestone",), setting=("town", "village"))
    write(AR+"church", "c01", "Village church: cream stone nave with a slate gable roof and pointed windows, a square front tower with belfry openings, slate spire and brass cross, gabled porch with double oak doors up three steps, brown stone plinth.", tg, b.layers())

# ---------------------------------------------------------------- bridge
def bridge():
    S1, S2, S3, DECK, DJ, IR, IR2 = "#d6c29d", "#b7a17e", "#8f7b5e", "#c9b898", "#8a7a60", "#7b8a96", "#5f6c77"
    b = Bag()
    def circ(a, ye, ym):
        s = ym-ye; R = (a*a+s*s)/(2*s); return R, ym-R
    Rd, yd = circ(8.8, 3.7, 5.0)      # deck top
    Rt, yt = circ(9.9, 4.75, 7.2)     # top chord of the railing truss
    Ra, ya = circ(8.9, .9, 4.35)      # lower arch
    clipx = lambda h, c: box("clip_x", [0, 8, 0], [2*h, 20, 20], c, mode="intersect")
    def arcband(n, R, yc, th, z, depth, c, half):
        return grp(n, [cyl("o", [0, yc, z], R, depth, c, axis="z"), cyl("i", [0, yc, z], R-th, depth+1, c, axis="z", mode="sub"), clipx(half, c)])
    # ---- deck: stone slab following a gentle arc, flat on the abutments, with paving joints
    b.add("Limestone_deck", grp("deck", [arcband("span", Rd, yd, .55, 0, 6.5, DECK, 8.85),
                                        box("end", [10.35, 3.4, 0], [3.1, .6, 6.5], DECK, mirror="x"),
                                        box("joint", [0, 4.4, 0], [.06, 2.6, 7], DJ, mode="seam", blend=.09, repeat=lin(29, 1, 1, .8, 0, 0)),
                                        box("joint_z", [0, 4.4, 0], [25, 2.6, .06], DJ, mode="seam", blend=.09, repeat=lin(1, 1, 4, 0, 0, 1.4))]))
    # ---- abutments and pillars
    ab = grp("abutment", [box("body", [10.45, 1.6, 0], [3.1, 3.2, 7.0], S1),
                          box("top", [10.45, 3.12, 0], [3.3, .26, 7.2], S2),
                          box("base", [10.45, .35, 0], [3.4, .7, 7.3], S3),
                          box("bed", [10.45, 1.6, 0], [3.6, .05, 7.6], S3, mode="seam", blend=.08, repeat=lin(1, 4, 1, 0, .48, 0)),
                          box("head", [10.45, 1.45, 0], [.05, .48, 7.6], S3, mode="seam", blend=.08, repeat=lin(3, 1, 1, .9, 0, 0))])
    b.add("Limestone", grp("abutments", [ab], mirror="x"))
    pil = grp("pillar", [box("base", [0, .45, 0], [1.75, .9, 1.75], S3), box("shaft", [0, 3.0, 0], [1.4, 5.8, 1.4], S1),
                         box("collar", [0, 3.55, 0], [1.6, .26, 1.6], S2), box("neck", [0, 5.85, 0], [1.58, .2, 1.58], S2),
                         box("cap", [0, 6.1, 0], [1.8, .32, 1.8], "#d9c7a5", round=.1), box("crown", [0, 6.42, 0], [1.4, .36, 1.4], "#d9c7a5", cone=.45),
                         box("bed", [0, 3.0, 0], [1.6, .05, 1.6], S3, mode="seam", blend=.08, repeat=lin(1, 9, 1, 0, .48, 0))],
              at=[11.05, 0, 3.75])
    b.add("Limestone", grp("pillars", [pil], mirror="xz"))
    # ---- steelwork, one side built and mirrored in z
    def web(n, x0, step, count, lo, hi, z, c, lean, w):
        "posts and diagonals between two arcs: lo = (R, yc) removed below, hi = (R, yc) kept above"
        kids = [box("post", [x0, 3.5, z], [w, 9, .22], c, repeat=lin(count, 1, 1, step, 0, 0))]
        kids += [grp("diag", [grp("d", [box("bar", [0, 0, 0], [w*.85, 4.2, .18], c, rotate=[0, 0, lean])], at=[x0+step/2, 0, 0], repeat=lin(count-1, 1, 1, step, 0, 0))], at=[0, 0, z])]
        return kids
    def lattice(n, x0, step, count, lo, hi, z, c, w, mid):
        kids = [box("post", [0, 4.0, z], [w, 9, .2], c, repeat=lin(count, 1, 1, step, 0, 0))]
        for i in range(count-1):
            x = x0+step*(i+.5)
            yl = lo[1]+math.sqrt(lo[0]**2-x*x); yh = hi[1]+math.sqrt(hi[0]**2-x*x)
            h = yh-yl; ang = math.degrees(math.atan2(step, max(h, .3)))
            sg = 1 if (x < 0) == mid else -1
            kids.append(box(f"diag{i}", [x, (yl+yh)/2, z], [w*.9, math.hypot(step, h), .16], c, rotate=[0, 0, sg*ang]))
        kids += [cyl("keep", [0, hi[1], z], hi[0]-.1, 1.0, c, axis="z", mode="intersect"), cyl("cut", [0, lo[1], z], lo[0]-.1, 2.0, c, axis="z", mode="sub")]
        return grp(n, kids)
    side = [arcband("arch", Ra, ya, .55, 3.2, .5, IR2, 8.95),
            arcband("arch_lip", Ra+.07, ya, .14, 3.2, .72, IR, 8.95),
            arcband("girder", Rd-.3, yd, .42, 3.33, .3, IR, 8.85),
            lattice("spandrel", -8.5, 1.0, 18, (Ra, ya), (Rd-.4, yd), 3.2, IR, .17, True),
            arcband("top_chord", Rt, yt, .36, 3.45, .42, IR, 10.45),
            arcband("top_lip", Rt+.09, yt, .12, 3.45, .56, IR2, 10.45),
            arcband("bottom_chord", Rd+.22, yd, .26, 3.45, .34, IR2, 10.4),
            lattice("rail_web", -9.9, 1.1, 19, (Rd+.1, yd), (Rt-.2, yt), 3.45, IR, .16, False),
            box("shoe", [8.85, .95, 3.2], [.5, .9, .9], IR2, mirror="x")]
    b.add("Steel", grp("sides", side, mirror="z") if False else grp("side_a", side), grp("side_b", [grp("turn", side)], rotate=[0, 180, 0]))
    ties = []
    for i, x in enumerate((-8.5, -5.6, -2.8, 0, 2.8, 5.6, 8.5)):
        ties.append(box(f"tie{i}", [x, ya+math.sqrt((Ra-.3)**2-x*x), 0], [.3, .34, 6.5], IR2))
        ties.append(box(f"joist{i}", [x, yd+math.sqrt((Rd-.62)**2-x*x), 0], [.26, .3, 6.7], IR))
    b.add("Steel", *ties)
    mats = {"Limestone": "limestone", "Limestone_deck": "limestone", "Steel": "steel"}
    tg = tags("bridge", ["arch bridge", "river bridge", "steel bridge", "crossing"], mats, setting=("town",))
    layers = [{**l, "shapes": [grp(l["name"]+"_all", l["shapes"], size=.98)]} for l in b.layers()]
    write(AR+"bridge", "c01", "Arched bridge: a gently humped stone deck on two steel lattice arches, bowed truss railings on both sides, stone abutments and four capped stone pillars.", tg, layers)

ALL = [church, bridge]
if __name__ == "__main__":
    for f in ALL:
        if len(sys.argv) == 1 or f.__name__ in sys.argv[1:]: f()
