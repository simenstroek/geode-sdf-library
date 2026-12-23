"""Batch 01: cockpit_fighter, cockpit_open_two, cockpit_shuttle, nose_wedge (scifi_kitbash/parts/hull).
Faceted bodies are convex solids cut by planes, so plates, window shells and glass can be offsets of the same planes."""
import itertools, json, math, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from sdfkit import S, box, cyl, grp, lin, L
from scifi_kit import *

def unit(v):
    l = math.sqrt(sum(a*a for a in v)); return [a/l for a in v]
def cut(name, p, n, c, mirror=False):
    """Removes everything beyond the plane through p with outward normal n."""
    n = unit(n)
    k = {"mirror": "x"} if mirror else {}
    return box(name, [p[i]+n[i]*4 for i in range(3)], [8, 8, 8], c, mode="sub",
               rotate=[round(-math.degrees(math.asin(n[1])), 3), round(math.degrees(math.atan2(n[0], n[2])), 3), 0], **k)
# plane makers: (point, normal, mirrored)
def X(x): return ((x, 0, 0), (1, 0, 0), True)
def top(z1, y1, z2, y2): return ((0, y1, z1), (0, z2-z1, y1-y2), False)
def bot(z1, y1, z2, y2): return ((0, y1, z1), (0, z1-z2, y2-y1), False)
def plan(x1, z1, x2, z2): return ((x1, 0, z1), (z2-z1, 0, x1-x2), True)
def lean(x1, y1, x2, y2): return ((x1, y1, 0), (y2-y1, x1-x2, 0), True)
def rear(z): return ((0, 0, z), (0, 0, -1), False)
def front(z): return ((0, 0, z), (0, 0, 1), False)

def conv(name, lo, hi, planes, c, d=0.0, clip=None, **k):
    """Convex solid: box lo..hi cut by planes, every face moved inward by d (negative grows it), optionally limited to the box `clip`.
    Planes that cut nothing off that box are left out."""
    a = [v+d for v in lo]; b = [v-d for v in hi]
    if clip: a = [max(x, y) for x, y in zip(a, clip[0])]; b = [min(x, y) for x, y in zip(b, clip[1])]
    kids = [box("core", [(x+y)/2 for x, y in zip(a, b)], [y-x for x, y in zip(a, b)], c)]
    for i, (p, n, m) in enumerate(planes):
        u = unit(n); q = [p[j]-u[j]*d for j in range(3)]
        far = max(sum(u[j]*((abs(v[j]) if m and j == 0 else v[j])-q[j]) for j in range(3)) for v in itertools.product(*zip(a, b)))
        if far > 1e-6:
            kids.append(cut(f"f{i}", q, n, c, m))
    return grp(name, kids, **k)
def span(n, x0, x1, y0, y1, z0, z1, c, **k):
    return box(n, [(x0+x1)/2, (y0+y1)/2, (z0+z1)/2], [x1-x0, y1-y0, z1-z0], c, **k)

def octa(w=.8, h=.7, ch=.35):   # the standard mating section: side, top, bottom, two corners
    return [X(w), top(0, h, 1, h), bot(0, -h, 1, -h), lean(w, h-ch, w-ch, h), ((w, -h+ch, 0), (1, -1, 0), True)]

def mating(name="Mating_recess"):
    """Shallow octagonal socket in the rear face with a frame ring of bolts."""
    return conv(name, [-.62, -.52, -.1], [.62, .52, .06], [X(.62), lean(.62, .27, .37, .52), ((.62, -.27, 0), (1, -1, 0), True)], DARK, mode="sub")
def rear_fit():
    return [span("boss", -.34, .34, -.24, .24, .02, .09, FRAME, round=.05),
            cyl("port", [0, 0, .04], .12, .06, DARK, axis="z"), cyl("port_ring", [0, 0, .045], .15, .04, STEEL, axis="z"),
            bolt("rear_bolts", [.27, .18, -.0], .02, mirror="xy", rotate=[0, 0, 0]) if False else
            grp("rear_bolts", [cyl("head", [.27, .17, .02], .028, .03, STEEL, axis="z", round=.3)], mirror="xy")]

def write(ident, about, layers):
    d = ROOT / "scifi_kitbash/parts/hull" / ident / "candidates"
    nums = [int(p.stem[1:]) for p in d.glob("c*.json")]
    n = int(sys.argv[2]) if len(sys.argv) > 2 else max(nums, default=0)+1
    (d / f"c{n:02d}.json").write_text(json.dumps({"about": about, "layers": layers}, indent=1))
    print(ident, f"c{n:02d}")


def cockpit_fighter():
    lo, hi = [-.8, -.7, 0], [.8, .1, 3.6]
    hull = [X(.8), plan(.8, 1.35, .27, 3.6), top(0, .1, 2.2, .1), top(2.2, .1, 3.6, -.16), bot(0, -.7, 1.5, -.7), bot(1.5, -.7, 3.6, -.42),
            ((.8, -.35, 0), (1, -1, 0), True), ((.8, -.1, 1.35), (2.25, 2.25, .53), True), rear(0), front(3.6),
            ((.27, 0, 3.6), (1, 0, 1), True)]
    can = [top(0, .7, 1.5, .7), top(1.5, .7, 2.8, .08), lean(.63, .1, .4, .7), ((.45, .58, 0), (1, 1, 0), True),
           plan(.63, 1.6, .27, 2.85), rear(.45), bot(0, .02, 1, .02)]
    clo, chi = [-.63, .02, .45], [.63, .7, 2.82]
    hous = octa() + [rear(0), top(.4, .7, .62, .58), front(.62)]
    skin = lambda nm, c, d, a, b, **k: conv(nm, lo, hi, hull, c, d=d, clip=(a, b), **k)
    Hull = [conv("Lower", lo, hi, hull, HULL),
            conv("Housing", [-.8, -.7, 0], [.8, .7, .62], hous, HULL),
            grp("Cheek", [skin("skin", HULL_L, -.022, [-1, -.42, .62], [1, -.03, 2.35]),
                          box("slant", [0, -.42, 2.35], [3, .3, .3], HULL_L, mode="sub", rotate=[45, 0, 0])]),
            skin("Nose_plate", HULL_L, -.018, [-.2, -.2, 2.86], [.2, .3, 3.44]),
            skin("Hatch", HULL, -.036, [-1, -.36, 1.56], [1, -.14, 1.96]),
            conv("Well", [-.5, -.45, .55], [.5, .4, 2.15], [plan(.5, 1.5, .3, 2.15)], DARK, mode="sub"), mating(),
            grp("long_line", [span("aft", .35, 1.2, -.5, -.02, .66, 1.48, DARK), span("fwd", .35, 1.2, -.26, -.02, 1.48, 2.52, DARK)], mode="seam", blend=.014, mirror="x"),
            grp("fine_line", [span("nose", .15, 1.2, -.34, -.13, 2.5, 3.2, DARK), span("tail", .5, 1.2, -.52, -.14, .08, .52, DARK)], mode="seam", blend=.007, mirror="x"),
            seam("hatch_line", [0, -.25, 1.76], [3, .22, .4], .008),
            seam("nose_line", [0, 0, 3.0], [3, 2, .9], .008),
            seam("gear_door", [0, -.68, 2.0], [.42, .3, 1.1], .012),
            seam("house_line", [0, .42, .3], [3, .36, .3], .008),
            grp("intake", [span("slot", .66, .9, -.36, -.2, .75, 1.2, DARK)], mode="sub", mirror="x"),
            grp("house_slot", [span("slot", .7, .9, .06, .3, .14, .46, DARK)], mode="sub", mirror="x")]
    Frame = [grp("Canopy", [conv("shell", clo, chi, can, FRAME), conv("inside", clo, chi, can, FRAME, d=.065, mode="sub"),
                            span("floor_cut", -.5, .5, -.2, .13, .55, 2.1, FRAME, mode="sub"),
                            span("roof_win", -.27, .27, .45, 1, .66, 1.45, FRAME, mode="sub", round=.04),
                            span("screen", -.25, .25, .2, 1, 1.62, 2.6, FRAME, mode="sub", round=.04),
                            grp("side_rear", [span("o", .3, .9, .19, .52, .64, 1.3, FRAME),
                                              box("c", [.6, .52, .64], [.8, .22, .22], FRAME, mode="sub", rotate=[45, 0, 0])], mode="sub", mirror="x"),
                            grp("side_front", [span("o", .2, .9, .19, .56, 1.42, 2.5, FRAME),
                                               cut("slope", [0, .59, 1.5], (0, 1.3, .62), FRAME)], mode="sub", mirror="x")]),
             grp("sill_rail", [span("rail", .56, .68, .04, .13, .5, 1.62, FRAME, round=.3)], mirror="x"),
             grp("louvres", [louvres("blades", .42, .15, 3, c=FRAME)], at=[.69, -.28, .975], rotate=[0, 90, 0], mirror="x"),
             grp("house_vent", [louvres("blades", .3, .22, 4, c=FRAME)], at=[.72, .18, .3], rotate=[0, 90, 0], mirror="x"),
             span("floor", -.47, .47, -.47, -.4, .58, 2.0, FRAME),
             grp("seat", [span("base", -.22, .22, -.42, -.24, .92, 1.46, HULL_L, round=.15),
                          box("back", [0, .05, .9], [.44, .74, .11], HULL_L, rotate=[-14, 0, 0], round=.2),
                          box("headrest", [0, .43, .81], [.26, .18, .13], HULL_L, rotate=[-14, 0, 0], round=.3),
                          span("pad", -.15, .15, -.26, -.19, 1.0, 1.44, BRONZE, round=.4),
                          box("back_pad", [0, .04, .97], [.28, .54, .07], BRONZE, rotate=[-14, 0, 0], round=.4),
                          box("head_pad", [0, .43, .885], [.18, .12, .05], BRONZE, rotate=[-14, 0, 0], round=.4)]),
             grp("dash", [span("block", -.4, .4, -.45, .14, 1.82, 2.1, FRAME, round=.05),
                          span("hood", -.33, .33, .11, .2, 1.74, 1.92, HULL_L, round=.2)]),
             grp("side_console", [span("c", .3, .48, -.45, -.08, .8, 1.7, FRAME, round=.04)], mirror="x")]
    Rubber = [cyl("stick", [0, -.22, 1.6], .03, .42, RUBBER), cyl("grip", [0, .0, 1.6], .045, .1, RUBBER, round=.5)]
    Metal = rear_fit() + [grp("latch", [span("l", .655, .7, .06, .11, 1.3, 1.45, STEEL, round=.3)], mirror="x"),
                          grp("hatch_latches", [box("a", [.764, -.17, 1.66], [.03, .035, .08], STEEL, rotate=[0, -13.3, 0], round=.2),
                                                box("b", [.717, -.17, 1.86], [.03, .035, .08], STEEL, rotate=[0, -13.3, 0], round=.2)], mirror="x"),
                          cyl("blister_ring", [0, -.515, 2.9], .12, .06, STEEL, round=.2),
                          ball("blister", [0, -.545, 2.9], [.17, .12, .17], DARK),
                          cyl("probe_base", [0, -.29, 3.6], .06, .06, STEEL, axis="z", round=.2),
                          cyl("probe_rod", [0, -.29, 3.68], .022, .16, STEEL, axis="z", round=.3)]
    Accent = [grp("stripe", [span("s", .665, .692, .06, .11, .55, 1.05, ACCENT)], mirror="x")]
    Light = [span("dash_screen", -.24, .24, .01, .1, 1.805, 1.83, LIGHT)]
    write("cockpit_fighter", "Single-seat fighter cockpit and forward fuselage. A long faceted wedge: standard 1.6 x 1.4 octagon mating face on z=0, raised rear housing, "
          "sill-height hull tapering to a blunt nose with a probe, armoured cheek plates, stepped panel lines, a latched service hatch, intake louvres, a sensor blister and gear door "
          "under the nose, and an open framed canopy over the pilot seat, stick, consoles and dash. Mounts by its rear face to a fuselage.",
          [L("Hull", Hull, .6, .4), L("Frame", Frame, .5, .5), L("Metal", Metal, .35, .9), L("Rubber", Rubber, .9), L("Accent", Accent), L("Light", Light, .4)])


def cockpit_open_two():
    lo, hi = [-.9, -.7, 0], [.9, .7, 2.4]
    body = [X(.9), top(0, .02, 2.4, .02), bot(0, -.7, 1.7, -.7), bot(1.7, -.7, 2.4, -.36),
            lean(.9, .28, .68, .7), ((.9, -.35, 0), (1, -1, 0), True), plan(.9, 1.6, .76, 2.4), rear(0), front(2.4)]
    hlo, hhi = [-.9, -.1, 0], [.9, .7, 1.55]
    hood = [X(.9), lean(.9, .28, .68, .7), top(0, .7, .7, .7), top(.7, .7, 1.55, .02), rear(0)]
    collar = octa() + [rear(0), front(.12)]
    face = lambda nm, kids: grp(nm, kids, at=[.79, .49, .55], rotate=[0, 0, 27.65])    # local x = out of the hood's side facet
    Hull = [conv("Body", lo, hi, body, HULL), conv("Hood", hlo, hhi, hood, HULL),
            grp("Flank", [conv("skin", lo, hi, body, HULL_L, d=-.024, clip=([-1, -.34, .5], [1, -.04, 1.9])),
                          box("slant", [0, -.34, 1.9], [3, .3, .3], HULL_L, mode="sub", rotate=[45, 0, 0])]),
            grp("Side_armour", [face("plate", [box("slab", [.01, 0, 0], [.08, .34, .8], HULL_L),
                                               box("bev_y", [.05, .17, 0], [.09, .09, 1.2], HULL_L, mode="sub", rotate=[0, 0, 45]),
                                               box("bev_y2", [.05, -.17, 0], [.09, .09, 1.2], HULL_L, mode="sub", rotate=[0, 0, 45]),
                                               box("bev_z", [.05, 0, .4], [.09, .6, .09], HULL_L, mode="sub", rotate=[0, 45, 0]),
                                               box("bev_z2", [.05, 0, -.4], [.09, .6, .09], HULL_L, mode="sub", rotate=[0, 45, 0]),
                                               box("vent", [.05, -.02, -.1], [.1, .15, .34], DARK, mode="sub")]),
                                cut("slope", (0, .64, .7), (0, .85, .68), HULL_L)], mirror="x"),
            mating(),
            grp("Tub", [span("well", -.62, .62, -.46, 1.2, .3, 1.92, DARK, round=.04), span("foot", -.3, .3, -.46, -.2, 1.8, 2.12, DARK)], mode="sub"),
            grp("front_gap", [span("g", -.2, .2, -.12, .3, 1.8, 2.6, DARK, round=.05)], mode="sub"),
            grp("side_recess", [span("r", .84, 1.0, -.02, .26, .2, .72, HULL_D, round=.05)], mode="sub", mirror="x"),
            grp("Pod", [span("block", .22, .72, -.1, .2, 1.86, 2.42, HULL, round=.06),
                        box("chamf", [.47, .2, 2.42], [.8, .16, .16], HULL, mode="sub", rotate=[45, 0, 0]),
                        span("inlay", .3, .64, .17, .3, 1.96, 2.2, HULL_D, mode="sub")], mirror="x"),
            grp("hood_line", [span("aft", .5, 1.2, .03, .24, .1, .8, DARK), span("fwd", .5, 1.2, .03, .12, .8, 1.25, DARK)], mode="seam", blend=.01, mirror="x"),
            seam("flank_break", [0, -.2, 1.05], [3, 1, .5], .008),
            seam("back_line", [0, .5, 0], [.8, .24, .6], .008),
            seam("belly", [0, -.7, 1.2], [1.0, .5, 1.5], .008),
            seam("roof_line", [0, .7, .38], [.8, .6, .42], .008),
            grp("front_grille", [span("g", .36, .62, -.42, -.2, 2.22, 2.6, DARK)], mode="sub", mirror="x")]
    Frame = [conv("Collar", [-.8, -.7, 0], [.8, .7, .12], collar, FRAME), mating("collar_socket"),
             span("floor", -.62, .62, -.49, -.44, .3, 1.92, FRAME),
             span("bulkhead_pad", -.6, .6, -.4, .48, .28, .34, FRAME, round=.02),
             grp("tunnel", [span("t", -.09, .09, -.46, -.12, .45, 1.9, FRAME, round=.1)]),
             grp("dash", [span("body", -.63, .63, -.2, .15, 1.74, 1.9, FRAME, round=.08),
                          box("top", [0, .16, 1.8], [1.22, .05, .18], FRAME, rotate=[-20, 0, 0], round=.1)]),
             grp("Seat", [span("base", .14, .56, -.46, -.32, .55, 1.14, HULL_L, round=.2),
                          box("back", [.35, .0, .52], [.44, .76, .11], HULL_L, rotate=[-12, 0, 0], round=.2),
                          box("headrest", [.35, .45, .43], [.26, .18, .13], HULL_L, rotate=[-12, 0, 0], round=.3),
                          span("pad", .2, .5, -.34, -.27, .64, 1.12, BRONZE, round=.4),
                          box("back_pad", [.35, -.03, .6], [.28, .56, .07], BRONZE, rotate=[-12, 0, 0], round=.4),
                          box("head_pad", [.35, .45, .5], [.18, .12, .05], BRONZE, rotate=[-12, 0, 0], round=.4)], mirror="x"),
             grp("vent_slats", [face("frame", [grp("row", [box("slat", [.01, 0, 0], [.035, .022, .34], FRAME)], at=[0, -.02, -.1], repeat=lin(ny=3, sy=.048))])], mirror="x"),
             grp("grille_bars", [span("bar", .34, .64, -.01, .012, 2.18, 2.3, FRAME, repeat=lin(ny=4, sy=.055))], at=[0, -.31, 0], mirror="x"),
             grp("side_box", [span("housing", .82, .9, .0, .24, .26, .66, FRAME, round=.1)], mirror="x"),
             cyl("roll_grip", [0, .52, .38], .03, 1.32, FRAME, axis="x")]
    Rubber = [grp("rim", [box("slope", [.65, .36, 1.125], [.09, .09, 1.1], RUBBER, rotate=[38.66, 0, 0], round=.8),
                          span("top", .6, .69, .66, .74, .08, .72, RUBBER, round=.8),
                          span("sill", .6, .72, -.02, .065, 1.5, 1.9, RUBBER, round=.6)], mirror="x"),
              grp("yoke", [cyl("column", [.35, -.06, 1.66], .024, .34, RUBBER, axis="z"),
                           cyl("bar", [.35, -.06, 1.5], .024, .26, RUBBER, axis="x"),
                           cyl("grip_in", [.23, -.02, 1.5], .03, .11, RUBBER, round=.5),
                           cyl("grip_out", [.47, -.02, 1.5], .03, .11, RUBBER, round=.5)], mirror="x")]
    Metal = rear_fit() + [grp("pod_cap", [cyl("cap", [.47, .2, 2.08], .07, .06, STEEL, round=.2), cyl("hub", [.47, .23, 2.08], .032, .05, DARK)], mirror="x"),
                          grp("side_latch", [span("l", .89, .93, .05, .19, .4, .52, STEEL, round=.2)], mirror="x"),
                          grp("seat_rail", [span("r", .2, .24, -.48, -.43, .5, 1.3, STEEL)], mirror="x")]
    Accent = [grp("pod_mark", [span("m", .64, .73, .0, .1, 2.05, 2.25, ACCENT, round=.1)], mirror="x"),
              grp("belts", [box("strap_in", [.28, -.022, .642], [.045, .5, .02], ACCENT, rotate=[-12, 0, 0]),
                            box("strap_out", [.42, -.022, .642], [.045, .5, .02], ACCENT, rotate=[-12, 0, 0]),
                            span("lap", .19, .51, -.28, -.255, .9, .96, ACCENT)], mirror="x")]
    Light = [grp("screens", [box("s", [.3, .188, 1.8], [.26, .014, .12], LIGHT, rotate=[-20, 0, 0])], mirror="x"),
             grp("head_lamps", [span("l", .66, .76, -.02, .06, 2.38, 2.43, LIGHT, round=.2)], mirror="x")]
    write("cockpit_open_two", "Open two-seat cab: a cut-open armoured tub on the 1.6 x 1.4 mating octagon (z=0), widening to 1.8 at the flanks. Tall rear hood with grab bar, bevelled "
          "armour plates and vents, padded rim falling to a low sill, two cushioned belted seats with headrests, a dash with two screens and yokes, and two front equipment blocks "
          "with grilles and lamps. Mounts by its rear face.",
          [L("Hull", Hull, .6, .4), L("Frame", Frame, .5, .5), L("Metal", Metal, .35, .9), L("Rubber", Rubber, .9), L("Accent", Accent), L("Light", Light, .4)])


def cockpit_shuttle():
    lo, hi = [-.98, -.82, .12], [.98, .9, 2.5]
    cab = [X(.98), top(0, .9, 1.35, .9), top(1.35, .9, 2.22, .16), top(2.22, .16, 2.5, -.12), bot(0, -.82, 1.95, -.82), bot(1.95, -.82, 2.5, -.48),
           lean(.98, .28, .66, .9), ((.98, -.52, 0), (1, -1, 0), True), plan(.98, 1.45, .7, 2.5), rear(.12), front(2.5),
           ((.98, 0, .3), (1, 0, -1.2), True)]
    collar = octa() + [rear(0), front(.22)]
    win = lambda c: grp("opening", [span("o", .5, 1.3, .14, .7, .8, 2.3, c, round=.05),
                                    cut("fe", [0, .57, 1.6], (0, .87, .74), c), cut("be", [0, .14, .96], (0, .45, -.9), c)], mode="sub", mirror="x")
    screens = lambda c: grp("screens", [span("pane", .05, .56, .26, 1.3, 1.44, 2.14, c, round=.05)], mode="sub", mirror="x")
    Hull = [conv("Cab", lo, hi, cab, HULL),
            conv("Skirt", lo, hi, cab, HULL_L, d=-.035, clip=([-1.1, -.74, .34], [1.1, -.48, 1.9])),
            conv("inside", lo, hi, cab, DARK, d=.09, mode="sub"),
            screens(FRAME), win(FRAME),
            grp("track", [span("slot", .94, 1.1, .0, .046, .36, 1.52, DARK)], mode="sub", mirror="x"),
            grp("Door", [span("leaf", .95, 1.006, -.46, -.025, .42, 1.14, HULL_L, round=.04),
                         span("inset", .995, 1.1, -.33, -.09, .56, 1.0, HULL_D, mode="sub", round=.08)], mirror="x"),
            grp("service", [span("plate", .95, .997, -.42, -.12, 1.21, 1.43, HULL_L, round=.04)], mirror="x"),
            grp("run", [span("aft", .5, 1.3, -.5, -.04, 1.5, 1.92, DARK), span("fwd", .5, 1.3, -.5, -.3, 1.92, 2.3, DARK)], mode="seam", blend=.01, mirror="x"),
            seam("roof_panel", [0, .9, .78], [.9, .5, .9], .01),
            seam("chin_line", [0, -.34, 2.4], [1.0, .24, .6], .01),
            seam("belly", [0, -.82, 1.1], [1.1, .5, 1.5], .01),
            grp("chin_slot", [span("s", -.32, .32, -.32, -.16, 2.34, 2.7, DARK, round=.1)], mode="sub")]
    Frame = [conv("Collar", [-.8, -.7, 0], [.8, .7, .22], collar, FRAME), mating(),
             grp("screen_frame", [conv("skin", lo, hi, cab, FRAME, d=-.03, clip=([-.66, .17, 1.34], [.66, 1.3, 2.24])),
                                  conv("hollow", lo, hi, cab, FRAME, d=.05, mode="sub"), screens(FRAME)]),
             grp("side_frame", [conv("skin", lo, hi, cab, FRAME, d=-.026, clip=([-1.1, .07, .7], [1.1, .8, 2.36])),
                                span("mid", -.62, .62, 0, 1.2, .5, 2.5, FRAME, mode="sub"),
                                cut("fe", [0, .65, 1.61], (0, .87, .74), FRAME), cut("be", [0, .07, .86], (0, .45, -.9), FRAME),
                                conv("hollow", lo, hi, cab, FRAME, d=.05, mode="sub"), win(FRAME)]),
             grp("louvres", [louvres("blades", .62, .15, 3, c=FRAME)], at=[0, -.24, 2.39]),
             grp("roof_rail", [span("rail", .46, .58, .87, .97, .3, 1.28, FRAME, round=.3),
                               span("lug", .44, .6, .88, 1.01, .34, .48, FRAME, round=.1),
                               span("lug_front", .44, .6, .88, 1.01, 1.08, 1.22, FRAME, round=.1)], mirror="x"),
             ball("sensor_dome", [0, .915, .62], [.34, .2, .34], FRAME),
             grp("rollers", [span("aft", .95, 1.02, -.07, .035, .5, .6, FRAME, round=.2), span("fwd", .95, 1.02, -.07, .035, .96, 1.06, FRAME, round=.2)], mirror="x"),
             span("floor", -.82, .82, -.72, -.62, .3, 2.0, FRAME),
             span("dash", -.75, .75, -.65, .24, 1.84, 2.1, FRAME, round=.05),
             span("console", -.11, .11, -.64, .02, .9, 1.86, FRAME, round=.1),
             grp("Seat", [span("base", .16, .58, -.63, -.33, .76, 1.32, HULL_L, round=.15),
                          box("back", [.37, .0, .76], [.44, .8, .12], HULL_L, rotate=[-10, 0, 0], round=.2),
                          box("headrest", [.37, .47, .69], [.26, .18, .14], HULL_L, rotate=[-10, 0, 0], round=.3),
                          span("pad", .22, .52, -.36, -.27, .86, 1.3, BRONZE, round=.4),
                          box("back_pad", [.37, -.02, .84], [.28, .58, .08], BRONZE, rotate=[-10, 0, 0], round=.4),
                          box("head_pad", [.37, .47, .765], [.18, .12, .05], BRONZE, rotate=[-10, 0, 0], round=.4)], mirror="x")]
    Rubber = [grp("bumper", [cyl("roll", [.55, -.5, 2.42], .075, .2, RUBBER, axis="x", round=.3)], mirror="x")]
    Metal = rear_fit() + [grp("bumper_bracket", [span("cheek", .42, .47, -.57, -.43, 2.3, 2.46, BRONZE, round=.2), span("cheek_out", .63, .68, -.57, -.43, 2.3, 2.46, BRONZE, round=.2),
                                                 cyl("pin", [.55, -.5, 2.42], .03, .3, STEEL, axis="x", round=.2)], mirror="x"),
                          grp("rail", [span("r", .935, .975, .012, .034, .36, 1.52, STEEL)], mirror="x"),
                          grp("handle", [span("h", .99, 1.028, -.25, -.19, 1.04, 1.1, STEEL, round=.3)], mirror="x"),
                          grp("service_bolts", [cyl("h", [.998, -.27, 1.32], .022, .03, STEEL, axis="x", round=.3, repeat=lin(ny=2, nz=2, sy=.22, sz=.14))], mirror="x"),
                          cyl("dome_ring", [0, .905, .62], .2, .045, STEEL, round=.2),
                          grp("headlamp_bezel", [span("b", .3, .56, -.02, .1, 2.32, 2.44, STEEL, round=.2), span("in", .33, .53, .0, .08, 2.4, 2.6, DARK, mode="sub")], mirror="x")]
    Accent = [grp("door_mark", [span("m", .99, 1.014, -.43, -.37, .56, .92, ACCENT)], mirror="x")]
    Light = [grp("lamps", [span("l", .34, .52, .01, .07, 2.37, 2.415, LIGHT, round=.3)], mirror="x"),
             grp("screens", [span("s", .26, .54, .23, .252, 1.86, 1.99, LIGHT)], mirror="x"),
             span("console_screen", -.08, .08, .01, .03, 1.55, 1.75, LIGHT)]
    write("cockpit_shuttle", "Shuttle cab: a bulky chamfered crew cab (2.0 w x 1.8 h x 2.5 l) behind a standard 1.6 x 1.4 octagon mating collar on z=0. Open two-pane windscreen and "
          "large side windows in raised frames over two seats, console and dash; sliding doors on recessed tracks, armour skirts, bolted service panels, roof rails and a sensor dome, "
          "chin vents, lamps and two rubber bumper rollers.",
          [L("Hull", Hull, .6, .4), L("Frame", Frame, .5, .5), L("Metal", Metal, .35, .9), L("Rubber", Rubber, .9), L("Accent", Accent), L("Light", Light, .4)])


def nose_wedge():
    lo, hi = [-.8, -.7, 0], [.8, .7, 2.4]
    body = [X(.8), top(0, .7, .55, .7), top(.55, .7, 2.4, -.18), bot(0, -.7, 1.6, -.7), bot(1.6, -.7, 2.4, -.52),
            lean(.8, .35, .45, .7), ((.8, -.35, 0), (1, -1, 0), True), plan(.8, .75, .52, 2.4),
            ((.8, .05, .55), (.9, 1.1, .45), True), rear(0), front(2.4)]
    plate = lambda nm, a, b, c=HULL_L, d=-.026: conv(nm, lo, hi, body, c, d=d, clip=(a, b))
    bay = lambda nm, kids, **k: grp(nm, [grp("yawed", kids, at=[.757, -.2, 1.0], rotate=[0, -9.65, 0])], mirror="x", **k)   # on the tapering flank
    mouth = lambda c: span("intake_mouth", -.34, .34, -.64, -.43, 2.04, 2.7, c, mode="sub", round=.08)
    Hull = [conv("Body", lo, hi, body, HULL), mating(),
            plate("Top_plate", [-.3, -.2, .72], [.3, 1.0, 1.95]),
            plate("Side_top", [.36, .07, .14], [1.0, 1.0, 1.9]),
            plate("Side_top_other", [-1.0, .07, .14], [-.36, 1.0, 1.9]),
            bay("grille_bay", [box("hollow", [0, 0, 0], [.36, .36, .82], DARK)], mode="sub"),
            mouth(DARK),
            seam("tip_line", [0, 0, 2.3], [3, 2, .46], .008),
            seam("centre_line", [0, .5, 1.3], [.12, 1.4, 1.6], .006),
            seam("rear_line", [0, 0, .2], [3, 2, .26], .008),
            seam("belly", [0, -.7, 1.0], [.9, .5, 1.4], .008),
            grp("top_slot", [span("s", -.14, .14, .24, .9, 1.55, 1.64, DARK)], mode="sub")]
    Frame = [bay("grille_frame", [box("ring", [-.01, 0, 0], [.11, .48, .96], FRAME, round=.02),
                                  box("opening", [0, 0, 0], [.4, .36, .82], FRAME, mode="sub"),
                                  grp("louvres", [box("blade", [-.035, 0, 0], [.14, .034, .84], HULL_L, rotate=[0, 0, -35])], repeat=lin(ny=4, sy=.088))]),
             span("hatch", -.24, .24, .64, .75, .1, .46, FRAME, round=.1),
             grp("chin_intake", [span("pod", -.43, .43, -.71, -.36, 1.84, 2.45, FRAME, round=.03),
                                 box("rear_slope", [0, -.71, 1.84], [1.2, .3, .3], FRAME, mode="sub", rotate=[45, 0, 0]),
                                 box("corner", [.43, -.5, 2.45], [.14, .8, .14], FRAME, mode="sub", rotate=[0, 45, 0], mirror="x"),
                                 mouth(DARK)])]
    Metal = rear_fit() + [grp("hatch_bolts", [cyl("h", [.19, .75, .15], .022, .03, STEEL, round=.3), cyl("h2", [.19, .75, .41], .022, .03, STEEL, round=.3)], mirror="x"),
                          grp("struts", [span("s", .1, .15, -.66, -.41, 2.3, 2.4, STEEL, round=.2)], mirror="x")]
    Accent = [plate("mark_top", [-.08, -.2, .8], [.08, 1, .9], ACCENT, -.032)]
    write("nose_wedge", "Wedge nose cover: a broad faceted wedge from the 1.6 x 1.4 mating octagon (z=0) down to a blunt lip 2.4 m forward, one calm armour plate on each shoulder, "
          "a deep framed grille bay with four slanted louvres in each flank, a service hatch on top and a strutted chin intake. Mounts by its flat rear face on a hull front.",
          [L("Hull", Hull, .6, .4), L("Frame", Frame, .5, .5), L("Metal", Metal, .35, .9), L("Accent", Accent)])


if __name__ == "__main__":
    for f in (cockpit_fighter, cockpit_open_two, cockpit_shuttle, nose_wedge):
        if len(sys.argv) < 2 or sys.argv[1] in ("all", f.__name__):
            f()
