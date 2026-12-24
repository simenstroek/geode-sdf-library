"""Art Deco props and architecture ornament, batch ad_p4.
Usage: python tools/designs/ad_p4.py [name ...]   writes candidates/cNN.json (one new candidate, then reuses it, only when changed)"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools/designs"))
from sdfkit import S, box, cyl, ball, grp, lin, rad, L
from ro_p1 import smooth, turned, body, bore, torus, spline
from ad_p1 import poly, rod, zring, disc, T, M, BRASS, BRASS_D, GOLD, BRONZE, STEEL, BLACK, CREAM, PAPER, DARK, FROST
from ad_p3 import CLEAR, CLEAR_D
from classical_kit import scroll, rosette

LIME, LIME_D, GRANITE, GRAN_D = "#cfc4b0", "#b3a893", "#4a4b4c", "#37383a"
BRZ, BRZ_D, ABRASS, ABRASS_D = "#8a6a3a", "#63492a", "#a88545", "#7e6232"
TERRA, TERRA_D, COPPER_G = "#b5644c", "#8c4a37", "#7fa08c"
IRON, IRON_D = "#3b4743", "#262e2c"
LEATHER, LEATHER_D, WOOD, WOOD_D = "#7a4527", "#54301b", "#b98d5a", "#7a5530"

D, MARK = {}, " (ad_p4)"


def design(path):
    def reg(f):
        D[path.split("/")[-1]] = (path, f); return f
    return reg


def r5(v):
    return [round(q, 5) for q in v]


def bar(n, a, b, w, d, c, z=0, ext=0, **k):
    """Square-section bar in the x-y plane from a to b, w wide, d deep, centred on z."""
    dx, dy = b[0]-a[0], b[1]-a[1]
    return box(n, r5([(a[0]+b[0])/2, (a[1]+b[1])/2, z]), r5([math.hypot(dx, dy)+ext, w, d]), c, rotate=[0, 0, round(math.degrees(math.atan2(dy, dx)), 3)], **k)


def slab(n, w, y0, y1, z0, z1, c, x=0, **k):
    """Box by its faces."""
    return box(n, r5([x, (y0+y1)/2, (z0+z1)/2]), r5([w, y1-y0, z1-z0]), c, **k)


def arch(n, w, y0, y1, z0, z1, c, rise=None, **k):
    """Upright tablet with a rounded head (elliptic, `rise` high; default half a circle)."""
    rise = rise or w/2; ys = y1-rise
    head = grp("head", [S("cylinder", "d", [0, ys, (z0+z1)/2], [w, z1-z0, 2*rise], c, axis="z"),
                        slab("up", w+.01, ys, y1+.01, z0-.01, z1+.01, c, mode="intersect")])
    return grp(n, [slab("shaft", w, y0, ys+.002, z0, z1, c), head], **k)


def screws(n, x, y0, y1, z, r, c, **k):
    mid, half = (y0+y1)/2, (y1-y0)/2
    return grp(n, [grp("s", [disc("head", [0, half, 0], r, r, c, round=.6), box("slot", [0, half, r*.6], [r*1.5, r*.3, r*.6], BRASS_D, mode="sub")], at=[x, 0, 0], mirror="x"),
                   grp("t", [disc("head", [0, -half, 0], r, r, c, round=.6), box("slot", [0, -half, r*.6], [r*1.5, r*.3, r*.6], BRASS_D, mode="sub")], at=[x, 0, 0], mirror="x")], at=[0, mid, z], **k)


BR = M("brass", "polished")
HW = dict(mount="wall", setting=("home", "shop"))


# ================================================================= glass
@design("props/decor/vase_glass_fluted")
def vase():
    f = smooth([(.044, .036), (.04, .05), (.066, .08), (.078, .11), (.066, .145), (.054, .175), (.057, .215), (.068, .26), (.083, .295), (.098, .325)])
    gl = [turned("foot", [(.066, 0), (.07, .006), (.068, .013), (.054, .022), (.042, .03), (.04, .042)], CLEAR),
          body("body", f, CLEAR, N=22), torus("collar", [0, .042, 0], .042, .0065, CLEAR, blend=.004)]
    n, S_ = 18, 4
    ys = [.064, .072, .084, .097, .11, .125, .14, .158, .178, .2, .225, .25, .275, .3, .318, .34]
    pts = []
    for y in ys:
        t = min(max(y, f.y0+.002), f.y1-.002)
        r, s = f(t) + max(0, y-f.y1)*.6, (f(t+.002)-f(t-.002))/.004
        rc = r*math.pi/n*.82; depth = min(.0048, rc*.55)
        nx, ny = 1/math.hypot(1, s), -s/math.hypot(1, s)
        pts.append((r+(rc-depth)*nx, y+(rc-depth)*ny, rc))
    fl = []
    for i in range(n):
        a = 2*math.pi*(i+.5)/n
        fl.append(spline(f"fl{i}", [(S_*r*math.sin(a), S_*y, S_*r*math.cos(a), S_*rc) for r, y, rc in pts], CLEAR_D))
    gl.append(grp("flutes", fl, size=1/S_, mode="sub", blend=.0012))
    gl.append(bore("inside", f, .0105, .055, CLEAR_D))
    return ("Mass: a clear glass vase on a plain round turned foot with a collar, a full low belly, a waist and a flaring mouth. Cut: eighteen straight even flutes that follow the profile, the hollow.",
            T("vase", ["glass vase", "crystal vase", "flower vase", "fluted vase"], {"Glass": M("clear_glass", hollow=True)}, setting=("home", "palace")),
            [L("Glass", gl, .06)])


# ================================================================= hardware, twice life size
@design("props/hardware/handle_lever")
def handle_lever():
    c = BRASS
    plate = [slab("mid", .125, .05, .45, 0, .022, c), slab("neck_lo", .102, .03, .06, 0, .022, c), slab("neck_hi", .102, .44, .47, 0, .022, c),
             arch("crown", .08, .45, .52, 0, .022, c), grp("tail", [arch("t", .08, .45, .52, 0, .022, c)], at=[0, .52, 0], rotate=[0, 0, 180]),
             box("line", [0, .25, .022], [.088, .37, .03], BRASS_D, mode="seam", blend=.0055),
             box("line_hi", [0, .45, .022], [.062, .05, .03], BRASS_D, mode="seam", blend=.0045),
             box("line_lo", [0, .05, .022], [.062, .05, .03], BRASS_D, mode="seam", blend=.0045),
             disc("rose", [0, .33, .026], .043, .016, c, round=.2), zring("rose_bead", [0, .33, .033], .033, .0055, GOLD, blend=.004),
             disc("hole", [0, .155, .02], .017, .03, DARK, mode="sub"), poly("slot", [(-.015, .11), (.015, .11), (.007, .155), (-.007, .155)], .005, .04, DARK, mode="sub"),
             disc("dome", [0, .487, .023], .016, .012, GOLD, round=.7)]
    z = .08
    lever = [disc("spindle", [0, .33, .055], .022, .07, c), disc("collar", [0, .33, .05], .028, .012, GOLD, round=.4, blend=.006),
             box("hub", [0, .33, z], [.056, .056, .042], c, round=.14, blend=.008),
             poly("blade", [(.02, .314), (.2, .308), (.2, .356), (.02, .344)], z-.015, z+.015, c, blend=.008),
             disc("tip", [.2, .332, z], .024, .03, c, round=.15, blend=.006),
             bar("flute_hi", (.05, .338), (.205, .344), .0065, .012, BRASS_D, z=z+.016, mode="sub"),
             bar("flute_lo", (.05, .322), (.205, .318), .0065, .012, BRASS_D, z=z+.016, mode="sub"),
             disc("boss", [0, .33, z+.025], .019, .014, GOLD, round=.45, blend=.003), disc("pin", [0, .33, z+.034], .007, .008, BRASS_D, round=.6)]
    return ("Mass: a tall plate with stepped rounded ends. Cut: a raised border line, the keyhole. Added: a rose, a ribbed tapered lever on a square hub (turns), two domed studs. Modelled twice life size.",
            T("door_handle", ["lever handle", "door lever", "handle", "latch handle", "door hardware"], {"Brass": BR, "Brass_lever": BR}, scale=2, style=["streamline"],
              parts={"lever": {"layers": ["Brass_lever"], "joint": "spin", "pivot": [0, .33, 0], "axis": [0, 0, 1]}}, **HW),
            [L("Brass", plate, .32, 1), L("Brass_lever", lever, .28, 1)])


@design("props/hardware/knob_plate")
def knob_plate():
    c = BRASS
    plate = [slab("spine", .095, 0, .5, 0, .042, c, round=.05),
             slab("wing", .03, .035, .465, 0, .028, c, x=.058, mirror="x"), slab("edge", .026, .075, .425, 0, .016, c, x=.082, mirror="x"),
             screws("screws", .033, .045, .455, .043, .0085, GOLD),
             disc("rose", [0, .25, .048], .05, .018, c, round=.2), zring("rose_bead", [0, .25, .056], .038, .006, GOLD, blend=.004)]
    knob = [{**turned("knob", [(.028, .04), (.024, .062), (.02, .08), (.024, .092), (.046, .103), (.056, .118), (.056, .134), (.046, .148), (.0, .158)], c), "at": [0, .25, .099], "rotate": [90, 0, 0]},
            zring("ring", [0, .25, .147], .036, .0045, GOLD, blend=.002),
            zring("groove", [0, .25, .126], .057, .0035, BRASS_D, mode="sub")]
    return ("Mass: a stepped plate: a raised spine and two thinner wings each side. Added: four slotted screws, a rose, a turned round knob with a ring (turns). Modelled twice life size.",
            T("door_knob", ["knob", "doorknob", "door handle", "door hardware"], {"Brass": BR, "Brass_knob": BR}, scale=2, style=["streamline"],
              parts={"knob": {"layers": ["Brass_knob"], "joint": "spin", "pivot": [0, .25, 0], "axis": [0, 0, 1]}}, **HW),
            [L("Brass", plate, .32, 1), L("Brass_knob", knob, .25, 1)])


@design("props/hardware/doorbell_grille")
def doorbell():
    c = BRASS
    br = [arch("back", .27, .03, .47, 0, .028, c, rise=.07), arch("mid", .23, .015, .49, 0, .048, c, rise=.07), arch("front", .185, 0, .505, 0, .068, c, rise=.075),
          slab("ribs", .006, .05, .42, .02, .05, BRASS_D, x=.104, mirror="x", mode="sub"),
          slab("ribs2", .006, .065, .405, .012, .034, BRASS_D, x=.125, mirror="x", mode="sub")]
    tops = [.355, .40, .43, .445, .45, .445, .43, .40, .355]
    slots = [slab(f"slot{i}", .0085, .19, t, .035, .09, "#2a2418", x=(i-4)*.0175, round=.5) for i, t in enumerate(tops)]
    br += [grp("slots", slots, mode="sub"),
           disc("seat", [0, .1, .068], .043, .014, c, round=.2), zring("bezel", [0, .1, .075], .033, .0065, GOLD, blend=.003),
           slab("sill", .15, .158, .174, .06, .076, c), slab("line", .008, .002, .05, .06, .09, BRASS_D, x=.03, mirror="x", mode="sub")]
    button = [disc("stem", [0, .1, .078], .022, .022, GOLD, round=.2), ball("cap", [0, .1, .086], [.038, .038, .022], GOLD, blend=.004)]
    return ("Mass: a round-headed speaker case in three stepped layers. Cut: nine slots of stepped length, side ribs. Added: a ringed bell button (slides in). Modelled twice life size.",
            T("doorbell", ["intercom", "door bell", "speaker grille", "buzzer"], {"Brass": M("brass", "polished", hollow=True), "Brass_button": BR}, scale=2, style=["streamline"],
              parts={"button": {"layers": ["Brass_button"], "joint": "slide", "pivot": [0, .1, .08], "axis": [0, 0, -1]}}, **HW),
            [L("Brass", br, .32, 1), L("Brass_button", button, .25, 1)])


@design("props/hardware/knocker_door")
def knocker():
    c = BRASS
    plate = [slab("p0", .2, .35, .42, 0, .02, c), slab("p1", .16, .32, .45, 0, .027, c), slab("p2", .115, .3, .48, 0, .034, c), slab("p3", .08, .46, .505, 0, .028, c),
             slab("p4", .045, .5, .52, 0, .022, c), slab("shank", .092, .075, .34, 0, .024, c), slab("low", .12, .085, .15, 0, .02, c), slab("low2", .07, .045, .09, 0, .024, c), slab("foot", .032, 0, .05, 0, .02, c),
             slab("rib", .058, .06, .46, 0, .046, c), slab("flute", .007, .1, .35, .04, .06, BRASS_D, x=.014, mirror="x", mode="sub"),
             slab("head", .09, .36, .42, 0, .062, c), slab("cap", .06, .418, .445, 0, .054, c), disc("stud", [0, .39, .064], .017, .012, GOLD, round=.5),
             slab("strike", .07, .085, .135, 0, .05, c), disc("anvil", [0, .11, .052], .022, .02, c, round=.25)]
    z, pts = .069, [(.066, .385), (.105, .23), (.045, .11)]
    bail = [disc("axle", [0, .385, .053], .009, .03, c)]                                    # short, hidden in the head block
    bail = []
    half = [bar("a", pts[0], pts[1], .03, .026, c, z=z, ext=.014), bar("b", pts[1], pts[2], .03, .026, c, z=z, ext=.014),
            box("ear", [.058, .385, .058], [.034, .036, .046], c, round=.08), bar("groove", pts[0], pts[1], .006, .01, BRASS_D, z=z+.015, mode="sub"),
            bar("groove2", pts[1], pts[2], .006, .01, BRASS_D, z=z+.015, mode="sub")]
    bail = [grp("side", half, mirror="x"), box("clapper", [0, .11, z], [.12, .034, .032], c, round=.1), box("face", [0, .11, .086], [.05, .046, .018], GOLD, round=.15)]
    return ("Mass: a stepped ziggurat back plate with a fluted centre rib and a head block. Added: a squared hexagonal bail hinged at the head, its bar resting on a strike boss. Modelled twice life size.",
            T("door_knocker", ["knocker", "door hardware", "stepped knocker"], {"Brass": BR, "Brass_bail": BR}, scale=2, style=["streamline"],
              parts={"bail": {"layers": ["Brass_bail"], "joint": "hinge", "pivot": [0, .385, .06], "axis": [1, 0, 0]}}, **HW),
            [L("Brass", plate, .32, 1), L("Brass_bail", bail, .28, 1)])


# ================================================================= dial
@design("props/tech/tech_elevator_dial")
def elevator_dial():
    cy, R = .06, .46
    def half_(n, r, z0, z1, c, y0=cy, **k):
        return grp(n, [disc("d", [0, cy, (z0+z1)/2], r, z1-z0, c), slab("up", 2*r+.02, y0, cy+r+.02, z0-.01, z1+.01, c, mode="intersect")], **k)
    br = [half_("case", R, 0, .05, BRASS), half_("well", R-.045, .028, .09, BRASS_D, y0=cy+.012, mode="sub"),
          slab("sill", 2*R+.02, 0, .075, 0, .075, BRASS, round=.06), slab("sill_step", 2*R-.04, .07, .088, 0, .062, BRASS),
          half_("fan_plate", .265, .02, .046, BRASS)]
    for i in range(13):
        a = math.radians(7.5+13.75*i)
        br.append(bar(f"ray{i}", (.06*math.cos(a), cy+.06*math.sin(a)), (.235*math.cos(a), cy+.235*math.sin(a)), .016, .012, GOLD, z=.047, cone=0))
    br += [half_("arc_rim", .278, .02, .06, BRASS), half_("arc_in", .248, .046, .09, BRASS, mode="sub"),
           disc("hub_seat", [0, cy+.035, .05], .062, .03, BRASS, round=.15)]
    # the rays and fan plate must survive the arc cut: cut the arc ring as its own group
    br = [b for b in br if b["name"] not in ("arc_rim", "arc_in")]
    br.insert(-1, grp("arc", [half_("o", .28, .02, .062, BRASS), half_("i", .25, 0, .09, BRASS, y0=cy-.05, mode="sub")]))
    face = [half_("enamel", R-.043, .012, .032, CREAM, y0=cy+.01)]
    marks = []
    for i in range(11):
        a = 15+15*i; big = i % 5 == 0
        marks.append(grp(f"t{i}", [slab("m", .022 if big else .012, .315 if big else .34, .39, .028, .04, DARK)], at=[0, cy, 0], rotate=[0, 0, a-90]))
    py = cy+.035
    ptr = [grp("arm", [poly("needle", [(-.016, 0), (.016, 0), (.004, .34), (-.004, .34)], .078, .092, BRZ_D),
                       poly("head", [(-.026, .28), (0, .262), (.026, .28), (0, .345)], .078, .092, BRZ_D),
                       box("tail", [0, -.02, .085], [.05, .04, .014], BRZ_D, round=.2)], at=[0, py, 0], rotate=[0, 0, -38]),
           disc("boss", [0, py, .08], .042, .032, GOLD, round=.35), disc("pin", [0, py, .098], .016, .014, BRZ_D, round=.6)]
    return ("Mass: a half-round brass case on a stepped sill. Cut: the dial well. Added: an enamel arc with plain ticks, a raised fan of thirteen rays inside a brass arch, a pointer on a hub (turns).",
            T("floor_indicator", ["lift dial", "elevator dial", "floor dial", "floor indicator", "half round gauge"], {"Brass": M("brass", "polished", hollow=True), "Porcelain": M("porcelain", "enamelled"), "Steel": M("steel", "painted"), "Bronze_pointer": M("bronze", "polished")},
              mount="wall", setting=("office", "theatre"), style=["streamline"], parts={"pointer": {"layers": ["Bronze_pointer"], "joint": "spin", "pivot": [0, py, .085], "axis": [0, 0, 1]}}),
            [L("Brass", br, .3, 1), L("Porcelain", face, .35), L("Steel", marks, .4, .6), L("Bronze_pointer", ptr, .3, 1)])


# ================================================================= cards
@design("props/games/cards_box")
def cards_box():
    W, H, DP = .29, .075, .21
    navy, navy_d, gold = "#232a3d", "#151a28", GOLD
    pa = [slab("box", W, 0, H, -DP/2, DP/2, navy, round=.05),
          box("glue", [0, H/2, 0], [W-.022, .006, DP+.06], navy_d, mode="seam", blend=.003),
          disc("thumb", [W/2, H, 0], .026, .02, navy_d, mode="sub")]
    flap = [slab("flap", .016, .004, H-.004, -DP/2+.008, DP/2-.008, navy, x=-W/2-.004, round=.12),
            slab("tuck", .05, H-.008, H+.002, -DP/2+.03, DP/2-.03, navy, x=-W/2+.022, round=.2)]
    def frame(n, w, d, t, h=.006):
        return grp(n, [box("o", [0, H+h/2-.001, 0], [w, h, d], gold), box("i", [0, H, 0], [w-2*t, .05, d-2*t], gold, mode="sub")])
    def diamond(n, s, t, h=.007):
        k = s/math.sqrt(2)
        return grp(n, [box("o", [0, 0, 0], [k, h, k], gold, rotate=[0, 45, 0]), box("i", [0, 0, 0], [k-2*t, .05, k-2*t], gold, mode="sub", rotate=[0, 45, 0])], at=[0, H+h/2-.001, 0])
    au = [frame("border", W-.012, DP-.012, .007), frame("border2", W-.045, DP-.045, .005),
          grp("corner", [box("sq", [W/2-.032, H+.003, DP/2-.032], [.02, .008, .02], gold)], mirror="xz"),
          diamond("d0", .165, .009), diamond("d1", .112, .008), diamond("d2", .06, .007),
          box("gem", [0, H+.004, 0], [.019, .009, .019], gold, rotate=[0, 45, 0]),
          grp("ray", [box("r", [.09, H+.002, 0], [.038, .006, .007], gold)], mirror="x")]
    for s, z in (("front", DP/2), ("back", -DP/2)):
        au.append(grp(s, [box("o", [0, H/2, 0], [W-.04, H-.02, .006], gold), box("i", [0, H/2, 0], [W-.054, H-.034, .05], gold, mode="sub"),
                          grp("z", [box("m", [.028, H/2, 0], [.02, .02, .006], gold, rotate=[0, 0, 45]), box("n", [.07, H/2, 0], [.034, .006, .006], gold)], mirror="x")], at=[0, 0, z+.001]))
    return ("Mass: a closed card box lying flat. Cut: a thumb notch and glue line. Added: raised gilt double border, corner squares, three nested diamonds on the lid, framed sides, and a tuck flap at one end (hinged). Modelled three times life size.",
            T("playing_cards", ["card box", "deck of cards", "pack of cards", "cards"], {"Paper": M("cardboard", "printed", hollow=True), "Paper_flap": M("cardboard", "printed"), "Gold": M("gold", "gilded")},
              scale=3, setting=("home", "tavern"), parts={"flap": {"layers": ["Paper_flap"], "joint": "hinge", "pivot": [-W/2, .004, 0], "axis": [0, 0, 1]}}),
            [L("Paper", pa, .5), L("Paper_flap", flap, .5), L("Gold", au, .3, 1)])


# ================================================================= containers
@design("props/containers/cont_deco_trunk")
def trunk():
    W, y0, y1, dp = .64, .05, 1.12, .29
    def half_(front):
        s = 1 if front else -1; g = .004 if front else 0
        z0, z1 = (-.002, dp+g) if front else (-dp, 0)
        le = [slab("shell", W+2*g, y0-g, y1+g, z0, z1, LEATHER, round=.05)]
        zc, zh = (z0+z1)/2, z1-z0
        wd = [grp("vert", [slab("v", .034, y0-.01, y1+.01, z0+.0, z1+.012 if front else z1, WOOD, x=.17, round=.25) if front else slab("v", .034, y0-.01, y1+.01, z0-.012, z1, WOOD, x=.17, round=.25)], mirror="x")]
        for i, y in enumerate((.36, .81)):
            wd.append(slab(f"h{i}", W+.024+2*g, y-.019, y+.019, zc-zh/2+(0 if front else -.012), zc+zh/2+(.012 if front else 0), WOOD_D, round=.2))
        zf = z1 if front else z0
        br = []
        for yy, sy in ((y0, 1), (y1, -1)):
            for sx in (1, -1):
                cx, cyy = sx*(W/2+g), yy - sy*g
                br.append(grp(f"cap{sy}{sx}", [box("c", [cx-sx*.04, cyy+sy*.04, zf-s*.04], [.1, .1, .1], BRASS, round=.22),
                                             box("face", [cx-sx*.09, cyy+sy*.09, zf], [.1, .1, .07], BRASS_D, rotate=[0, 0, 45], mode="sub"),
                                             ball("rivet", [cx-sx*.035, cyy+sy*.035, zf+s*.012], .022, GOLD)]))
        br.append(slab("edge", W+.012+2*g, y0-.006-g, y1+.006+g, s*.001 if front else -.03, .03 if front else -.001, BRASS))
        br.append(slab("edge_in", W-.02, y0+.012, y1-.012, -.05, .05, BRASS, mode="sub"))
        return le, wd, br
    le, wd, br = half_(False); lel, wdl, brl = half_(True)
    wd.append(slab("skid", .1, 0, .062, -dp+.02, -.03, WOOD_D, x=.22, mirror="x", round=.15))
    wdl.append(slab("skid", .1, 0, .062, .03, dp-.02, WOOD_D, x=.22, mirror="x", round=.15))
    for y in (.56, .97):
        brl.append(grp(f"clasp{int(y*100)}", [box("plate", [W/2+.008, y, .03], [.012, .05, .05], BRASS, round=.1)], mirror="x"))
        brl.append(grp(f"tongue{int(y*100)}", [box("t", [W/2+.015, y, .004], [.012, .034, .09], BRASS, round=.3), ball("knob", [W/2+.02, y, -.02], .024, GOLD)], mirror="x"))
    brl += [box("lock", [0, .585, dp+.012], [.11, .13, .024], BRASS, round=.12), disc("lock_boss", [0, .6, dp+.026], .03, .014, GOLD, round=.4),
            box("key", [0, .595, dp+.035], [.009, .03, .014], DARK, mode="sub"), box("hasp", [0, .66, dp+.02], [.05, .07, .014], BRASS_D, round=.3)]
    br.append(grp("hinges", [cyl("barrel", [-W/2-.008, .25, .0], .016, .11, BRASS_D, round=.15), cyl("barrel2", [-W/2-.008, .92, 0], .016, .11, BRASS_D, round=.15)]))
    le.append(grp("handle", [torus("loop", [0, 0, 0], .085, .017, LEATHER_D, rotate=[90, 0, 0]), slab("top_only", .25, .03, .12, -.03, .03, LEATHER_D, mode="intersect")], at=[0, y1-.02, -.13]))
    for x in (-.085, .085):
        br.append(box(f"ear{int(x>0)}", [x, y1+.012, -.13], [.04, .045, .05], BRASS, round=.2))
    return ("Mass: an upright wardrobe trunk split down the middle: the front half is the lid, hinged on the left. Added: wooden ribs all round, brass corners and seam bands, side clasps, a lock, a top handle, skids.",
            T("trunk", ["wardrobe trunk", "steamer trunk", "travel trunk", "luggage", "chest"],
              {"Leather": M("leather", hollow=True), "Wood": M("lumber", "varnished"), "Brass": BR, "Leather_lid": M("leather", hollow=True), "Wood_lid": M("lumber", "varnished"), "Brass_lid": BR},
              mount="ground", setting=("home", "ship"), parts={"lid": {"layers": ["Leather_lid", "Wood_lid", "Brass_lid"], "joint": "hinge", "pivot": [-W/2-.008, .58, 0], "axis": [0, 1, 0]}}),
            [L("Leather", le, .6), L("Wood", wd, .45), L("Brass", br, .3, 1), L("Leather_lid", lel, .6), L("Wood_lid", wdl, .45), L("Brass_lid", brl, .3, 1)])


@design("props/containers/cont_hat_box_stack")
def hat_box():
    cream, ink, band = "#e2d6b8", "#2b2b2f", "#2f6e5c"
    R, H = .34, .46
    ca = [cyl("drum", [0, H/2, 0], R, H, cream, round=.02)]
    ca.append(cyl("base1", [0, .022, 0], R+.016, .044, ink, round=.12)); ca.append(cyl("base2", [0, .062, 0], R+.008, .04, cream, round=.1))
    ca.append(grp("fan", [slab("a", .022, .082, .34, R-.012, R+.008, ink), slab("b", .018, .082, .27, R-.012, R+.008, ink, x=.036, mirror="x"),
                          slab("c", .016, .082, .2, R-.014, R+.006, ink, x=.068, mirror="x")], repeat=rad(8, 0)))
    lid = [cyl("rim", [0, H+.04, 0], R+.022, .11, ink, round=.1), cyl("step", [0, H+.102, 0], R-.015, .028, cream, round=.15), cyl("step2", [0, H+.122, 0], R-.08, .022, ink, round=.2),
           torus("piping", [0, H-.012, 0], R+.02, .009, cream), torus("piping2", [0, H+.092, 0], R+.016, .009, cream)]
    top = H+.132
    def loop_(n, x, tilt):
        return grp(n, [cyl("o", [0, 0, 0], .13, .06, band, axis="z"), cyl("i", [0, 0, 0], .11, .09, band, axis="z", mode="sub"), slab("up", .3, -.02, .2, -.05, .05, band, mode="intersect")], at=[x, top, 0])
    cloth = [loop_("handle", 0, 0), box("knot", [.118, top+.006, 0], [.06, .026, .075], band, round=.4), box("knot2", [-.118, top+.006, 0], [.06, .026, .075], band, round=.4),
             grp("tails", [box("t", [.17, top+.004, .02], [.09, .012, .045], band, rotate=[0, -28, 0], round=.3)], mirror="x")]
    return ("Mass: one round hat box. Cut: none. Added: a stepped foot, eight fans of raised stripes, a deep stepped lid with piping (lifts off), a ribbon loop handle with knots.",
            T("hat_box", ["hatbox", "round box", "milliner box", "luggage"], {"Paper": M("cardboard", "printed", hollow=True), "Paper_lid": M("cardboard", "printed", hollow=True), "Silk_lid": M("silk")},
              mount="ground", setting=("home", "shop", "bedroom"), parts={"lid": {"layers": ["Paper_lid", "Silk_lid"], "joint": "loose"}}),
            [L("Paper", ca, .55), L("Paper_lid", lid, .55), L("Silk_lid", cloth, .35)])


@design("props/containers/cont_safe_deposit")
def safe():
    st, st_d, dk = "#3f4a4c", "#2b3335", "#1d2224"
    W, H, DP = 1.04, 1.45, .74
    zf = DP/2
    body_ = [slab("carcass", W, .12, .12+H, -zf, zf, st, round=.04),
             slab("plinth", W+.1, 0, .08, -zf-.04, zf+.04, st_d, round=.05), slab("plinth2", W+.04, .07, .14, -zf-.015, zf+.015, st_d, round=.05),
             slab("crown", W+.06, .11+H, .17+H, -zf-.02, zf+.02, st_d, round=.08), slab("crown2", W-.14, .16+H, .21+H, -zf+.08, zf-.08, st_d, round=.08),
             slab("door_well", W-.16, .21, .12+H-.09, zf-.05, zf+.05, dk, mode="sub"),
             grp("panel", [slab("o", .02, .3, 1.4, -zf+.08, zf-.08, st_d, x=W/2+.004), slab("i", .08, .36, 1.34, -zf+.14, zf-.14, st_d, x=W/2, mode="sub")], mirror="x")]
    dw, y0, y1 = W-.168, .214, .12+H-.094
    cy = (y0+y1)/2
    door = [slab("leaf", dw, y0, y1, zf-.052, zf+.03, st), slab("step1", dw-.12, y0+.06, y1-.06, zf+.02, zf+.058, st), slab("step2", dw-.24, y0+.12, y1-.12, zf+.05, zf+.082, st),
            box("line", [0, cy, zf+.082], [dw-.32, y1-y0-.32, .06], st_d, mode="seam", blend=.01),
            cyl("hinge_hi", [-dw/2-.012, y1-.22, zf+.035], .033, .18, st_d, round=.12), cyl("hinge_lo", [-dw/2-.012, y0+.22, zf+.035], .033, .18, st_d, round=.12),
            slab("strap_hi", .16, y1-.27, y1-.17, zf+.02, zf+.05, st_d, x=-dw/2+.06), slab("strap_lo", .16, y0+.17, y0+.27, zf+.02, zf+.05, st_d, x=-dw/2+.06),
            disc("wheel_seat", [0, cy-.1, zf+.09], .09, .03, st_d, round=.2)]
    wc = [0, cy-.1, zf+.15]
    wheel = [disc("axle", [wc[0], wc[1], zf+.12], .032, .08, BRASS), disc("hub", wc, .062, .06, BRASS, round=.35, blend=.008),
             zring("rim", wc, .2, .022, BRASS, blend=.008)]
    for i in range(5):
        a = math.radians(90+72*i)
        wheel.append(rod(f"spoke{i}", wc, [wc[0]+.24*math.cos(a), wc[1]+.24*math.sin(a), wc[2]], .016, BRASS))
        wheel.append(ball(f"grip{i}", [wc[0]+.245*math.cos(a), wc[1]+.245*math.sin(a), wc[2]], .052, GOLD, blend=.006))
    dc = cy+.29
    dial_ = [disc("plate", [0, dc, zf+.09], .098, .026, BRASS, round=.2), disc("knob", [0, dc, zf+.118], .052, .04, GOLD, round=.3), box("grip", [0, dc, zf+.14], [.022, .09, .028], BRASS, round=.3)]
    for i in range(16):
        dial_.append(grp(f"tick{i}", [box("t", [0, .075, 0], [.008, .024, .012], dk)], at=[0, dc, zf+.104], rotate=[0, 0, 22.5*i]))
    crest = [box("crest", [0, y1-.02+.085, zf+.012], [.3, .03, .03], BRASS)]
    for i in range(-3, 4):
        h = .1-.018*abs(i)
        crest.append(slab(f"ray{i}", .022, .12+H-.09, .12+H-.09+h*.75, zf-.01, zf+.016, BRASS, x=i*.04))
    crest = crest[1:]
    return ("Mass: a heavy steel safe on a stepped plinth with a stepped crown. Cut: the door recess, side panels. Added: a thick three-step door on two barrel hinges, a five-spoke wheel and a combination dial (both turn), a small fan of bars over the door.",
            T("safe", ["bank safe", "strongbox", "vault", "money safe"], {"Steel": M("steel", "painted", hollow=True), "Brass": BR, "Steel_door": M("steel", "painted", hollow=True), "Brass_wheel": BR, "Brass_dial": BR},
              mount="ground", setting=("office", "shop"), parts={"door": {"layers": ["Steel_door"], "joint": "hinge", "pivot": [-dw/2-.012, cy, zf+.035], "axis": [0, 1, 0]},
                                                                 "wheel": {"layers": ["Brass_wheel"], "joint": "spin", "pivot": wc, "axis": [0, 0, 1]},
                                                                 "dial": {"layers": ["Brass_dial"], "joint": "spin", "pivot": [0, dc, zf+.1], "axis": [0, 0, 1]}}),
            [L("Steel", body_, .4, .8), L("Brass", crest, .3, 1), L("Steel_door", door, .35, .8), L("Brass_wheel", wheel, .25, 1), L("Brass_dial", dial_, .25, 1)])


# ================================================================= street
@design("props/street/street_litter_pedestal")
def litter():
    R = .25
    drum = [cyl("base", [0, .035, 0], R+.07, .07, IRON, round=.1), cyl("base2", [0, .1, 0], R+.035, .07, IRON, round=.2, blend=.015),
            cyl("drum", [0, .46, 0], R, .7, IRON, blend=.02),
            grp("flutes", [cyl("f", [0, .42, 0], .033, .5, IRON_D, round=1)], mode="sub", repeat=rad(14, R+.012), blend=.006),
            cyl("belt", [0, .73, 0], R+.022, .05, IRON, round=.25), cyl("hood", [0, .87, 0], R, .24, IRON),
            torus("lip", [0, .99, 0], R, .022, IRON, blend=.01), cyl("cap1", [0, 1.015, 0], R-.02, .045, IRON, round=.2),
            turned("dome", [(R-.07, 1.03), (R-.09, 1.06), (.1, 1.09), (.04, 1.105), (0, 1.108)], IRON),
            box("mouth", [0, .87, R], [.27, .15, .2], "#14181a", mode="sub", round=.08)]
    br = [ball("finial", [0, 1.12, 0], .07, BRZ), torus("band", [0, .73, 0], R+.024, .012, BRZ), torus("band2", [0, .14, 0], R+.02, .012, BRZ),
          grp("frame", [box("o", [0, .87, R-.002], [.31, .19, .05], BRZ, round=.12), box("i", [0, .87, R], [.268, .148, .2], BRZ_D, mode="sub")])]
    flap = [box("flap", [0, .868, R+.012], [.262, .14, .016], BRZ, round=.08), cyl("pin", [0, .938, R+.012], .012, .285, BRZ_D, axis="x"),
            box("grip", [0, .83, R+.026], [.12, .022, .018], ABRASS, round=.4), box("rib", [0, .9, R+.022], [.19, .012, .008], ABRASS)]
    return ("Mass: a round cast iron bin on a stepped foot with a domed cap. Cut: fourteen flutes, the mouth. Added: bronze bands, a mouth frame, a hinged bronze flap, a ball finial.",
            T("litter_bin", ["bin", "trash can", "rubbish bin", "waste bin", "garbage can"], {"Iron": M("cast_iron", "painted", hollow=True), "Bronze": M("bronze", hollow=False) if False else M("bronze"), "Bronze_flap": M("bronze", "polished")},
              mount="ground", setting=("street", "town"), parts={"flap": {"layers": ["Bronze_flap"], "joint": "hinge", "pivot": [0, .938, R+.012], "axis": [1, 0, 0]}}),
            [L("Iron", drum, .5, .7), L("Bronze", br, .35, 1), L("Bronze_flap", flap, .3, 1)])


@design("props/street/street_clock_column")
def street_clock():
    br = [slab("b1", .72, 0, .14, -.36, .36, BRZ, round=.06), slab("b2", .56, .13, .3, -.28, .28, BRZ, round=.06), slab("b3", .42, .29, .5, -.21, .21, BRZ, round=.08),
          turned("shaft", [(.17, .49), (.14, .7), (.12, 1.2), (.1, 2.9), (.1, 2.95)], BRZ),
          grp("flutes", [rod("f", [0, .72, .152], [0, 2.78, .108], .028, BRZ_D)], mode="sub", repeat=rad(10, 0), blend=.006),
          torus("t0", [0, .55, 0], .155, .035, BRZ), torus("t1", [0, 2.86, 0], .105, .025, BRZ),
          cyl("neck", [0, 3.0, 0], .13, .12, BRZ, round=.2), slab("s1", .42, 3.04, 3.11, -.21, .21, BRZ, round=.1), slab("s2", .6, 3.1, 3.18, -.3, .3, BRZ, round=.08),
          slab("head", .74, 3.17, 3.91, -.37, .37, BRZ, round=.03),
          grp("ears", [slab("e", .07, 3.22, 3.86, .33, .395, ABRASS, x=.36)], repeat=rad(4, 0)),
          slab("c1", .84, 3.9, 3.98, -.42, .42, BRZ, round=.08), slab("c2", .62, 3.97, 4.06, -.31, .31, BRZ, round=.08), slab("c3", .38, 4.05, 4.14, -.19, .19, BRZ, round=.1),
          turned("finial", [(.11, 4.13), (.05, 4.19), (.035, 4.24), (.075, 4.3), (.06, 4.36), (0, 4.42)], ABRASS)]
    cy, Z = 3.54, .37
    faces, marks, hands, parts, tags = [], [], [], {}, {}
    for k, side in enumerate("nesw"):
        ang = 90*k; a = math.radians(ang)
        br.append(grp(f"bezel{k}", [zring("z", [0, cy, Z+.015], .295, .028, ABRASS)], rotate=[0, ang, 0]))
        faces.append(grp(f"face{k}", [disc("f", [0, cy, Z+.006], .29, .022, CREAM)], rotate=[0, ang, 0]))
        m = [grp(f"m{i}", [box("m", [0, .225, 0], [.032 if i % 3 == 0 else .016, .085 if i % 3 == 0 else .05, .014], DARK)], at=[0, cy, Z+.02], rotate=[0, 0, 30*i]) for i in range(12)]
        marks.append(grp(f"marks{k}", m, rotate=[0, ang, 0]))
        for hn, turn, ln, w, z in (("hour", 58, .16, .036, Z+.035), ("minute", -52, .245, .026, Z+.052)):
            ly = f"Steel_{hn}_{k+1}"
            sh = [grp("arm", [box("h", [0, ln*.4, 0], [w, ln*1.1, .012], DARK, round=.2)], at=[0, cy, z], rotate=[0, 0, turn]),
                  disc("boss", [0, cy, (Z+.015+z)/2+.004], .022 if hn == "hour" else .017, z-Z-.005, DARK)]
            hands.append(L(ly, [grp("turn", sh, rotate=[0, ang, 0])], .4, .6))
            tags[ly] = M("steel", "painted")
            parts[f"{hn}_{k+1}"] = {"layers": [ly], "joint": "spin", "pivot": r5([z*math.sin(a), cy, z*math.cos(a)]), "axis": r5([math.sin(a), 0, math.cos(a)])}
    return ("Mass: a stepped square foot, a tapering fluted post and a stepped bronze head with four clock faces, a stepped crown and finial. Each face has bezel, batons and two hands that turn.",
            T("clock", ["street clock", "post clock", "town clock", "station clock", "clock tower"], {"Bronze": M("bronze", hollow=True), "Porcelain": M("porcelain", "enamelled"), "Steel": M("steel", "painted"), **tags},
              mount="ground", setting=("street", "town"), style=["streamline"], parts=parts),
            [L("Bronze", br, .35, 1), L("Porcelain", faces, .35), L("Steel", marks, .4, .6), *hands])


@design("props/street/util_letterbox_pillar")
def letterbox():
    W, DP = .5, .44; zf = DP/2
    br = [slab("b1", W+.14, 0, .09, -zf-.07, zf+.07, BRZ_D, round=.08), slab("b2", W+.07, .08, .17, -zf-.035, zf+.035, BRZ, round=.08),
          slab("body", W, .16, 1.42, -zf, zf, BRZ, round=.05),
          grp("corner", [slab("f", .07, .16, 1.42, zf-.052, zf+.018, BRZ, x=W/2-.017)], mirror="x"),
          grp("corner_b", [slab("f", .07, .16, 1.42, -zf-.018, -zf+.052, BRZ, x=W/2-.017)], mirror="x"),
          grp("flutes", [slab("g", .011, .24, 1.34, zf+.004, zf+.06, BRZ_D, x=W/2-.017)], mirror="x", mode="sub"),
          slab("s1", W+.09, 1.41, 1.49, -zf-.045, zf+.045, BRZ, round=.1), slab("s2", W-.01, 1.48, 1.56, -zf+.005, zf-.005, BRZ, round=.1),
          slab("s3", W-.13, 1.55, 1.63, -zf+.065, zf-.065, BRZ, round=.1), slab("s4", W-.27, 1.62, 1.7, -zf+.13, zf-.13, BRZ, round=.14),
          slab("hood", .35, 1.27, 1.31, zf-.02, zf+.065, ABRASS, round=.2), slab("plate", .33, 1.14, 1.275, zf-.02, zf+.022, ABRASS, round=.08),
          slab("slot", .26, 1.2, 1.235, zf-.09, zf+.08, "#181510", mode="sub"),
          slab("door_well", .34, .28, .98, zf-.022, zf+.05, BRZ_D, mode="sub")]
    for i in range(-3, 4):
        br.append(slab(f"fan{i}", .016, 1.02, 1.11-.014*abs(i), zf-.01, zf+.014, ABRASS, x=i*.032))
    br.append(slab("fanbar", .25, 1.005, 1.024, zf-.01, zf+.018, ABRASS))
    door = [slab("leaf", .332, .284, .976, zf-.024, zf+.012, BRZ), box("line", [0, .63, zf+.012], [.25, .6, .04], BRZ_D, mode="seam", blend=.008),
            box("dia", [0, .66, zf+.016], [.09, .09, .014], ABRASS, rotate=[0, 0, 45]), box("dia2", [0, .66, zf+.024], [.045, .045, .012], BRZ, rotate=[0, 0, 45]),
            disc("lock", [.11, .57, zf+.016], .022, .016, ABRASS, round=.4), box("key", [.11, .57, zf+.026], [.006, .022, .012], DARK, mode="sub"),
            grp("hinges", [cyl("h", [-.168, .42, zf+.008], .013, .09, BRZ_D), cyl("h2", [-.168, .84, zf+.008], .013, .09, BRZ_D)])]
    return ("Mass: a square bronze pillar on a stepped foot with a four-step top. Cut: corner flutes, the posting slot, the door recess. Added: corner fillets, a slot plate and hood, a fan of bars, a hinged collection door with lock.",
            T("post_box", ["letterbox", "mailbox", "pillar box", "letter box"], {"Bronze": M("bronze", hollow=True), "Bronze_door": M("bronze")},
              mount="ground", setting=("street", "town"), parts={"door": {"layers": ["Bronze_door"], "joint": "hinge", "pivot": [-.168, .63, zf+.008], "axis": [0, 1, 0]}}),
            [L("Bronze", br, .35, 1), L("Bronze_door", door, .3, 1)])


# ================================================================= lights
def octa(n, y0, y1, a0, a1, c, **k):
    from ad_p1 import frustum
    return frustum(n, 8, a0, a1, y0, y1, c, **k)


def sq_lantern(y0, y1, y2, a, c, cap=True):
    """Stepped square glass lantern standing on y0, glass up to y1, roof to y2, half width a: (metal, glass)."""
    h = y1-y0
    glass = [slab("core", 2*a, y0, y1, -a, a, FROST)]
    glass.append(slab("top_glass", 1.5*a, y1-.01, y1+(y2-y1)*.42, -.75*a, .75*a, FROST))
    met = [slab("floor", 2*a+.05, y0-.04, y0+.015, -a-.025, a+.025, c), slab("floor2", 1.3*a, y0-.09, y0-.03, -.65*a, .65*a, c),
           slab("eave", 2*a+.06, y1-.015, y1+.035, -a-.03, a+.03, c),
           grp("post", [slab("p", .035, y0, y1, a-.022, a+.013, c, x=a-.004)], mirror="xz"),
           grp("mid", [slab("m", .018, y0, y1, a-.008, a+.009, c)], mirror="z"), grp("mid_x", [slab("m", .019, y0, y1, -.009, .009, c, x=a)], mirror="x")]
    ym = y1+(y2-y1)*.42
    met += [slab("roof1", 1.62*a, ym-.015, ym+.035, -.81*a, .81*a, c), slab("roof2", 1.1*a, ym+.025, ym+(y2-ym)*.62, -.55*a, .55*a, c),
            slab("roof3", .6*a, ym+(y2-ym)*.55, y2, -.3*a, .3*a, c)]
    return met, glass


@design("props/lighting/light_lamp_post")
def lamp_post():
    c = IRON
    br = [cyl("b1", [0, .08, 0], .33, .16, c, round=.1), cyl("b2", [0, .24, 0], .27, .18, c, round=.2, blend=.02), turned("b3", [(.23, .3), (.2, .38), (.2, .72), (.16, .8), (.11, .92)], c, blend=.03),
          grp("base_fl", [cyl("f", [0, .52, 0], .032, .34, IRON_D, round=1)], mode="sub", repeat=rad(12, .212)),
          turned("shaft", [(.11, .9), (.085, 2.2), (.07, 3.9)], c),
          grp("flutes", [rod("f", [0, 1.05, .118], [0, 3.6, .083], .021, IRON_D)], mode="sub", repeat=rad(8, 0), blend=.005),
          torus("r0", [0, .94, 0], .11, .028, c), torus("r1", [0, 3.62, 0], .078, .022, c),
          cyl("top", [0, 3.92, 0], .095, .12, c, round=.2), turned("finial", [(.06, 3.97), (.03, 4.1), (.055, 4.2), (.02, 4.32), (0, 4.45)], c),
          slab("arm", 1.34, 3.72, 3.8, -.035, .035, c), slab("arm_lo", 1.0, 3.45, 3.5, -.025, .025, c),
          grp("brace", [slab("v1", .035, 3.45, 3.75, -.018, .018, c, x=.48), slab("v2", .035, 3.48, 3.75, -.018, .018, c, x=.25),
                        bar("d", (.06, 3.15), (.46, 3.47), .045, .04, c), slab("sq", .11, 3.57, 3.68, -.02, .02, c, x=.36)], mirror="x")]
    glass = []
    for sx in (1, -1):
        met, gl = sq_lantern(3.93, 4.28, 4.6, .17, c)
        br.append(grp(f"lamp{sx}", [*met, slab("seat", .1, 3.76, 3.86, -.05, .05, c)], at=[sx*.62, 0, 0]))
        glass.append(grp(f"glass{sx}", gl, at=[sx*.62, 0, 0]))
    return ("Mass: a fluted tapering cast iron post on a stepped round foot with two arms. Added: braces in squares, a spear finial, two stepped square glass lanterns, unlit.",
            T("street_lamp", ["lamp post", "streetlight", "lantern post", "street light"], {"Iron": M("cast_iron", "painted", hollow=True), "Glass": M("glass", hollow=True)},
              mount="ground", setting=("street", "town"), style=["streamline"]),
            [L("Iron", br, .45, .8), L("Glass", glass, .15)])


@design("props/lighting/lantern_bracket_deco")
def lantern_bracket():
    c = BRZ
    br = [slab("plate", .17, 0, .9, 0, .03, c, round=.05), slab("plate_step", .12, .03, .87, 0, .05, c), slab("plate_top", .21, .84, .9, 0, .04, c), slab("plate_foot", .13, -.0, .06, 0, .045, c),
          box("line", [0, .45, .05], [.07, .76, .04], BRZ_D, mode="seam", blend=.01),
          slab("arm", .065, .75, .81, .02, .66, c), slab("arm_top", .04, .805, .825, .04, .6, c),
          slab("knuckle", .11, .72, .85, .6, .71, c, round=.08), box("boss", [0, .785, .715], [.065, .065, .02], ABRASS), box("boss_s", [.058, .785, .655], [.014, .065, .065], ABRASS, mirror="x")]
    def bar_(n, z0, z1, y0, y1):
        return slab(n, .032, y0, y1, z0, z1, c)
    br += [bar_("h1", .03, .43, .66, .692), bar_("h2", .03, .33, .555, .587), bar_("h3", .03, .2, .44, .472),
           bar_("v1", .13, .162, .41, .77), bar_("v2", .24, .272, .53, .77), bar_("v3", .36, .392, .63, .77),
           bar_("drop", .03, .062, .18, .5), slab("strut", .04, .2, .24, .03, .09, c),
           {**bar("curve", (0, 0), (0, 0), .02, .02, c)}]
    br.pop()
    br.append(grp("swoop", [cyl("o", [0, .46, .24], .22, .032, c, axis="x"), cyl("i", [0, .46, .24], .188, .06, c, axis="x", mode="sub"), slab("q", .1, .2, .46, .0, .24, c, mode="intersect")]))
    br += [slab("hang", .03, .66, .76, .64, .67, c), cyl("cup", [0, .665, .655], .045, .035, ABRASS, round=.2), torus("bead", [0, .71, .655], .022, .012, ABRASS)]
    from ad_p1 import frustum, vert
    zc = .655
    met = [frustum("roof", 6, .15, .045, .55, .645, c), cyl("knob", [0, .655, 0], .035, .04, c, round=.3), frustum("eave", 6, .165, .165, .53, .556, c),
           frustum("floor", 6, .095, .1, .2, .23, c), frustum("drip", 6, .03, .085, .14, .205, c), ball("tip", [0, .13, 0], .045, ABRASS)]
    for i in range(6):
        met.append(rod(f"rib{i}", vert(.094, 6, i, .22), vert(.146, 6, i, .535), .011, c, round_=0))
    glass = [frustum("pane", 6, .089, .141, .22, .535, FROST)]
    br.append(grp("lantern", met, at=[0, 0, zc]))
    return ("Mass: a stepped wall plate and a square arm carried by a stepped lattice and a quarter-round brace. Added: a six-sided tapering frosted lantern with ribs, a pointed roof and drip, unlit.",
            T("wall_lantern", ["lantern", "street lantern", "bracket lamp", "wall lamp", "porch light"], {"Bronze": M("bronze"), "Glass": M("glass", hollow=True)},
              mount="wall", setting=("street", "town"), style=["streamline"]),
            [L("Bronze", br, .4, 1), L("Glass", [grp("g", glass, at=[0, 0, zc])], .2)])


@design("props/lighting/sconce_tube")
def sconce():
    c = BRASS; z = .135
    br = [slab("plate", .13, .07, .66, 0, .025, c, x=0), slab("plate2", .25, .14, .59, 0, .016, c), box("line", [0, .365, .025], [.07, .5, .03], BRASS_D, mode="seam", blend=.006),
          slab("arm_lo", .08, .16, .2, .01, .07, c), slab("arm_hi", .08, .53, .57, .01, .07, c)]
    def at(n, shapes): return grp(n, shapes, at=[0, 0, z])
    met = [octa("band_lo", .195, .235, .108, .108, c), octa("band_hi", .515, .555, .108, .108, c),
           octa("step_lo", .11, .13, .082, .082, c), octa("step_hi", .62, .64, .082, .082, c),
           octa("end_lo", .04, .065, .058, .058, c), octa("end_hi", .685, .71, .058, .058, c), octa("tip", .0, .045, .03, .045, c), octa("crown", .705, .75, .042, .036, c)]
    for i in range(8):
        a = math.radians(45*i+22.5); R = .098/math.cos(math.pi/8)
        met.append(rod(f"rib{i}", [R*math.sin(a), .22, R*math.cos(a)], [R*math.sin(a), .53, R*math.cos(a)], .0085, c, round_=0))
    br.append(at("cage", met))
    gl = at("tube", [octa("mid", .21, .54, .096, .096, FROST), octa("t1", .12, .215, .076, .076, FROST), octa("b1", .535, .63, .076, .076, FROST),
                     octa("t2", .055, .125, .052, .052, FROST), octa("b2", .625, .695, .052, .052, FROST)])
    return ("Mass: an eight-sided frosted tube stepping in twice at each end, in stepped brass caps and bands, on two arms from a narrow back plate. Unlit.",
            T("wall_light", ["sconce", "wall lamp", "tube light", "glass wall light"], {"Brass": BR, "Glass": M("glass", hollow=True)}, mount="wall", setting=("home", "theatre"), style=["streamline"]),
            [L("Brass", br, .3, 1), L("Glass", [gl], .25)])


# ================================================================= radiator
@design("props/interior/util_ornate_radiator")
def radiator():
    c, n = "#4b5553", 11
    fe = [grp("columns", [arch("col", .07, .12, .76, -.085, .085, c, rise=.035)], repeat=lin(n, sx=.088), blend=.006),
          grp("grooves", [slab("g", .012, .18, .68, -.12, .12, IRON_D, round=.5)], mode="sub", repeat=lin(n, sx=.088)),
          cyl("header_lo", [0, .17, 0], .04, .93, c, axis="x", blend=.012), cyl("header_hi", [0, .67, 0], .04, .93, c, axis="x", blend=.012),
          grp("feet", [slab("leg", .07, 0, .16, -.07, .07, c, x=.44, round=.1), slab("toe", .1, 0, .035, -.11, .11, c, x=.44, round=.15, blend=.02)], mirror="x"),
          cyl("union", [.475, .17, 0], .033, .06, c, axis="x"), rod("pipe", [.5, .17, 0], [.5, 0, 0], .02, c, round_=0)]
    br = []
    cy, zf = .3, .103
    def arc_(n_, r, t):
        return grp(n_, [disc("o", [0, cy, zf], r, .022, BRASS), disc("i", [0, cy, zf], r-t, .06, BRASS, mode="sub"), slab("up", 2*r+.02, cy, cy+r+.02, zf-.03, zf+.03, BRASS, mode="intersect")])
    br += [arc_("a0", .34, .028), arc_("a1", .22, .022), slab("sill", .72, cy-.04, cy+.008, zf-.014, zf+.016, BRASS), disc("sun", [0, cy, zf], .075, .034, BRASS, round=.2)]
    for i in range(9):
        a = math.radians(18*i+18)
        br.append(bar(f"ray{i}", (.06*math.cos(a), cy+.06*math.sin(a)), (.325*math.cos(a), cy+.325*math.sin(a)), .018, .018, BRASS, z=zf))
    br += [slab("tie", .025, cy-.03, cy+.01, .06, zf, BRASS, x=.308, mirror="x"), slab("tie2", .025, .63, .66, .06, zf, BRASS)]
    br.append(slab("shelf", 1.02, .755, .785, -.105, .11, BRASS, round=.2))
    br.append(slab("shelf_lip", .97, .735, .76, -.095, .1, BRASS))
    valve = [zring("x", [0, 0, 0], .042, .009, BRASS), rod("s1", [-.04, 0, 0], [.04, 0, 0], .007, BRASS), rod("s2", [0, -.04, 0], [0, .04, 0], .007, BRASS), disc("hub", [0, 0, -.01], .016, .04, BRASS, round=.3)]
    vx = [grp("v", [grp("w", valve, rotate=[0, 90, 0])], at=[.53, .17, 0])]
    return ("Mass: eleven cast iron column sections joined by two headers, on two feet. Cut: a groove down each section. Added: a brass fan grille of nine rays and two arches, a brass top shelf, a supply pipe with a valve wheel (turns).",
            T("radiator", ["heater", "room heater", "fan radiator", "cast iron radiator"], {"Iron": M("cast_iron", "painted", hollow=True), "Brass": BR, "Brass_valve": BR},
              mount="ground", setting=("home", "office"), parts={"valve": {"layers": ["Brass_valve"], "joint": "spin", "pivot": [.53, .17, 0], "axis": [1, 0, 0]}}),
            [L("Iron", fe, .5, .7), L("Brass", br, .3, 1), L("Brass_valve", vx, .3, 1)])


# ================================================================= architecture
@design("architecture/utilities/util_bronze_vent_grille")
def vent():
    c, S_, cy = BRZ, .8, .4
    def sqframe(n, out, t, d, z, col=c):
        return grp(n, [box("o", [0, cy, z], [out, out, d], col), box("i", [0, cy, z], [out-2*t, out-2*t, d+.05], col, mode="sub")])
    def cross(n, a, b, t, d, z, col=c):
        """Outline of a stepped cross: two crossing rectangles a x b, a bar t wide."""
        return grp(n, [box("h", [0, cy, z], [a, b, d], col), box("v", [0, cy, z], [b, a, d], col),
                       box("hi", [0, cy, z], [a-2*t, b-2*t, d+.05], col, mode="sub"), box("vi", [0, cy, z], [b-2*t, a-2*t, d+.05], col, mode="sub")])
    br = [sqframe("frame", S_, .055, .05, .025), sqframe("frame_step", S_-.1, .014, .036, .018, BRZ_D),
          cross("x0", .66, .4, .022, .028, .019), cross("x1", .55, .29, .022, .03, .022), cross("x2", .43, .2, .022, .032, .025),
          grp("corner", [grp("sq", [box("o", [.265, cy+.265, .018], [.13, .13, .028], c), box("i", [.265, cy+.265, .02], [.086, .086, .1], c, mode="sub")]),
                         box("dia", [.265, cy+.265, .018], [.05, .05, .028], c, rotate=[0, 0, 45])], mirror="x"),
          grp("corner_lo", [grp("sq", [box("o", [.265, cy-.265, .018], [.13, .13, .028], c), box("i", [.265, cy-.265, .02], [.086, .086, .1], c, mode="sub")]),
                            box("dia", [.265, cy-.265, .018], [.05, .05, .028], c, rotate=[0, 0, 45])], mirror="x")]
    for i in range(4):
        br.append(grp(f"spoke{i}", [slab("s", .022, .07, .36, .004, .03, c), slab("tie", .34, .262, .28, .004, .026, c),
                                    bar("diag", (.15, .15), (.3, .3), .022, .022, c, z=.016)], at=[0, cy, 0], rotate=[0, 0, 90*i]))
    br += [grp("star", [box("o", [0, cy, .028], [.19, .19, .03], c), box("i", [0, cy, .028], [.148, .148, .1], c, mode="sub")]),
           grp("star45", [box("o", [0, cy, .028], [.19, .19, .03], c, rotate=[0, 0, 45]), box("i", [0, cy, .028], [.148, .148, .1], c, rotate=[0, 0, 45], mode="sub")]),
           zring("eye", [0, cy, .03], .05, .014, ABRASS)]
    for i in range(4):
        br.append(grp(f"eyetie{i}", [slab("s", .018, .045, .1, .016, .038, c)], at=[0, cy, 0], rotate=[0, 0, 90*i]))
    br.append(grp("screws", [disc("s", [.372, .372, .05], .016, .012, ABRASS, round=.6)], at=[0, cy, 0], mirror="x"))
    br.append(grp("screws_lo", [disc("s", [.372, -.372, .05], .016, .012, ABRASS, round=.6)], at=[0, cy, 0], mirror="x"))
    return ("Mass: an open square bronze grille. Cut: all through: the pattern is bars with gaps. Added: a double frame, three nested stepped crosses, corner squares, spokes, an eight-point star with a ring, screws.",
            T("vent_grille", ["vent", "grate", "air vent", "grille", "screen panel"], {"Bronze": M("bronze")}, mount="wall", setting=("home", "office"), style=["streamline"]),
            [L("Bronze", br, .4, 1)])


@design("architecture/interior/shelf_bracketed")
def shelf():
    c, W, top = BRZ, 1.14, .8
    br = [slab("top", W+.08, top-.035, top, 0, .42, ABRASS_D, round=.08), slab("bed", W+.03, top-.06, top-.03, 0, .395, c),
          slab("frieze", W-.02, top-.17, top-.055, 0, .37, c), slab("lip", W+.02, top-.19, top-.165, 0, .385, c, round=.1),
          grp("flutes", [slab("f", .02, top-.152, top-.072, .358, .4, BRZ_D, round=.6)], mode="sub", repeat=lin(23, sx=.047)),
          grp("side_fl", [slab("f", .04, top-.152, top-.072, -.01, .01, BRZ_D, x=W/2-.01, round=.6)], mode="sub", mirror="x", repeat=lin(1, 1, 7, sz=.046), at=[0, 0, .2]),
          grp("drops", [slab("d", .022, top-.168, top-.15, .362, .378, ABRASS)], repeat=lin(22, sx=.047))]
    ytop = top-.185
    def sc(n, R, z, y, hand):
        return grp(n, [scroll("s", R, .1, c, hand=hand)], at=[0, y, z], rotate=[0, -90, 0])
    brk = [slab("leg", .1, .03, ytop, 0, .035, c), slab("head", .1, ytop-.035, ytop+.01, 0, .345, c),
           sc("big", .11, .29, ytop-.11, 1), sc("small", .065, .085, .12, -1),
           grp("swoop", [cyl("o", [0, .12, .34], .33, .07, c, axis="x"), cyl("i", [0, .12, .34], .275, .11, c, axis="x", mode="sub"),
                         slab("q", .14, .12, .5, .0, .34, c, mode="intersect")]),
           bar("x", (0, 0), (0, 0), .01, .01, c),
           grp("curl", [scroll("s", .075, .055, c, hand=1)], at=[0, ytop-.095, .105], rotate=[0, -90, 0]),
           slab("tail", .08, 0, .06, 0, .05, c, round=.15), slab("reed", .012, .0, .05, .04, .058, ABRASS, x=.022, mirror="x"),
           slab("groove", .014, .06, ytop-.04, .026, .05, BRZ_D)]
    brk.pop(5)
    brk[-1]["mode"] = "sub"
    br.append(grp("brackets", brk, at=[.4, 0, 0], mirror="x"))
    return ("Mass: a shelf with a stepped edge and fluted frieze on two brackets. Cut: the flutes, a groove up each bracket leg. Added: brackets of a wall leg, an arm, a quarter-round brace and two true scrolls. Bare: nothing on it.",
            T("shelf", ["wall shelf", "bracket shelf", "mantel shelf", "ledge"], {"Bronze": M("bronze")}, mount="wall", setting=("home", "shop"), style=["classical"]),
            [L("Bronze", br, .4, 1)])


def stone_frame(W, z=.11, t=.06):
    return [slab("back", W, 0, W, 0, .06, LIME_D), grp("frame", [slab("o", W, 0, W, .04, z, LIME, round=.02), slab("i", W-2*t, t, W-t, 0, .3, LIME, mode="sub")])]


@design("architecture/reliefs/panel_flowers")
def panel_flowers():
    W = 1.0
    st = stone_frame(W)
    def petal(n, base, ang, ln, w, z=.075, d=.06, dish=True):
        kids = [ball("p", [0, ln/2, 0], [w, ln, d], LIME), ball("root", [0, ln*.2, 0], [w*.45, ln*.45, d*.9], LIME, blend=.02)]
        if dish:
            kids.append(ball("d", [0, ln*.56, d*.62], [w*.22, ln*.62, d*.65], LIME, mode="sub"))
        return grp(n, kids, at=[base[0], base[1], z], rotate=[0, 0, ang])
    for i, (a, ln, w) in enumerate(((0, .35, .15), (28, .3, .125), (55, .24, .11), (84, .17, .095))):
        for s in ((0,) if not a else (1, -1)):
            st.append(petal(f"crown{i}{s}", (.01*s, .57+(.02 if not a else 0)), -a*s, ln, w))
    st += [box("tie", [0, .565, .08], [.13, .035, .07], LIME, round=.3), ball("tie_bead", [0, .535, .085], [.07, .05, .06], LIME)]
    stem = lambda n, pts, c=LIME: spline(n, [(x, y, .068, r*1.35) for x, y, r in pts], c)
    st.append(stem("stem_mid", [(0, .08, .024), (0, .3, .02), (0, .56, .018)]))
    side = [stem("stem_a", [(.025, .1, .022), (.055, .3, .019), (.12, .5, .017), (.23, .66, .016)]),
            stem("stem_b", [(.035, .09, .022), (.1, .25, .019), (.19, .34, .017), (.29, .42, .016)]),
            stem("stem_c", [(.05, .085, .022), (.13, .14, .019), (.23, .22, .017), (.32, .21, .015)])]
    st.append(grp("stems", side, mirror="x"))
    for i, (a, ln, w) in enumerate(((5, .16, .08), (38, .19, .09), (72, .15, .08))):
        st.append(grp(f"side_leaf{i}", [petal("l", (.245, .665), -a+8*0, ln, w)], mirror="x"))
    st.append(grp("flower", [rosette("r", .115, .06, LIME, at=(.3, .43, .055), petals=8)], mirror="x"))
    st.append(grp("vol", [scroll("s", .095, .06, LIME, at=(.3, .185, .075), back=False, hand=1)], mirror="x"))
    for i, (a, ln, w) in enumerate(((0, .26, .125), (25, .22, .11), (52, .16, .095))):
        for s in ((0,) if not a else (1, -1)):
            st.append(petal(f"bud{i}{s}", (.012*s, .065), -a*s, ln, w, z=.085, d=.07))
    st.append(slab("ground", .56, .05, .085, .04, .085, LIME, round=.2))
    return ("Mass: a square limestone panel with a raised flat frame on a sunk field. Added, carved in relief: a fan palm head, three pairs of stems, two daisies, two volutes and a sheaf of leaves at the foot, mirrored.",
            T("relief", ["flower relief", "carved panel", "wall panel", "floral plaque", "stone panel"], {"Limestone": M("limestone", "carved")}, mount="wall", setting=("home", "palace"), style=["ornate"]),
            [L("Limestone", st, .85)])


@design("architecture/reliefs/rosette_sunflower")
def sunflower():
    R = .45; cy = R
    tc = [disc("disc", [0, cy, .025], R, .05, TERRA_D, round=.1), zring("rim", [0, cy, .05], R-.022, .022, TERRA, blend=.008),
          zring("rim_in", [0, cy, .048], R-.064, .009, TERRA)]
    for i in range(16):
        ang = 22.5*i
        tc.append(grp(f"p{i}", [poly("p", [(0, .12), (.07, .25), (0, .385), (-.07, .25)], .03, .1, TERRA),
                                half_plane_cut("cl", .065, .25, -1), half_plane_cut("cr", .065, .25, 1)], at=[0, cy, 0], rotate=[0, 0, ang]))
        tc.append(grp(f"q{i}", [poly("p", [(0, .17), (.036, .29), (0, .38), (-.036, .29)], .03, .066, TERRA)], at=[0, cy, 0], rotate=[0, 0, ang+11.25]))
    tc += [disc("boss", [0, cy, .075], .17, .07, TERRA, round=.25), zring("boss_ring", [0, cy, .11], .155, .018, TERRA, blend=.01),
           disc("moat", [0, cy, .125], .122, .05, TERRA_D, mode="sub"),
           grp("beads", [ball("b", [0, 0, 0], .034, TERRA)], at=[0, cy, .108], repeat=rad(18, .104, "z")),
           ball("dome", [0, cy, .09], [.16, .16, .11], TERRA, blend=.008), zring("collar", [0, cy, .112], .072, .011, TERRA, blend=.005)]
    for i in range(8):
        tc.append(box(f"joint{i}", [(R-.02)*math.cos(math.radians(45*i+22.5)), cy+(R-.02)*math.sin(math.radians(45*i+22.5)), .07], [.07, .005, .08], TERRA_D, mode="sub", rotate=[0, 0, 45*i+22.5]))
    return ("Mass: a round terracotta tile with a double rim. Cut: joints round the rim, a moat round the heart. Added: sixteen ridged pointed petals with sixteen behind them, a beaded ring and a domed heart.",
            T("rosette", ["sunflower", "medallion", "roundel", "wall flower", "terracotta relief"], {"Terracotta": M("terracotta")}, mount="wall", setting=("home", "town"), style=["ornate"]),
            [L("Terracotta", tc, .8)])


def half_plane_cut(n, hw, ym, s):
    """Tilt one side of a petal so that it has a midrib: cuts above a plane falling from the ridge at x = 0 to the edge."""
    th = math.degrees(math.atan(.04/hw)); B = .3
    t = math.radians(th)
    return box(n, r5([s*(math.sin(t)*B/2), ym, .1+math.cos(t)*B/2]), [B, .5, B], TERRA, mode="sub", rotate=[0, round(s*th, 3), 0])


@design("architecture/reliefs/plaque_diamond")
def plaque():
    H = .56; cy = H
    def dia(n, half, z0, z1, c=LIME, x=0, y=0):
        k = half*math.sqrt(2)
        return box(n, r5([x, cy+y, (z0+z1)/2]), r5([k, k, z1-z0]), c, rotate=[0, 0, 45])
    def ring_(n, outer, inner, z0, z1, c=LIME):
        return grp(n, [dia("o", outer, z0, z1, c), dia("i", inner, z0-.05, z1+.05, c, )] )
    st = [disc("round", [0, cy, .02], .5, .04, LIME_D, round=.15), zring("round_rim", [0, cy, .038], .485, .013, LIME),
          box("square", [0, cy, .031], [.86, .86, .062], LIME, round=.02),
          box("square_in", [0, cy, .065], [.77, .77, .05], LIME_D, mode="sub"),
          box("square_rib", [0, cy, .05], [.72, .72, .022], LIME),
          box("square_rib_in", [0, cy, .08], [.65, .65, .06], LIME_D, mode="sub")]
    steps = [(.6, .085), (.52, .06), (.47, .1), (.39, .072), (.34, .112), (.26, .086), (.21, .124), (.13, .098)]
    st.append(dia("d0", .56, 0, .08))
    for i, (h, z) in enumerate(((.5, .056), (.43, .098), (.365, .066), (.3, .11), (.235, .082), (.17, .124), (.11, .098))):
        sinks = z < [.08, .056, .098, .066, .11, .082, .124][i]
        st.append(dia(f"cut{i}" if sinks else f"add{i}", h, z, .3, LIME_D) if sinks else dia(f"add{i}", h, .02, z))
        if sinks:
            st[-1]["mode"] = "sub"
    st.append(dia("heart", .055, .02, .14))
    st.append(grp("studs", [box("s", [.46, 0, .06], [.035, .035, .03], LIME, rotate=[0, 0, 45])], at=[0, cy, 0], mirror="x"))
    return ("Mass: a round slab with a square and a great diamond over it. Cut and added: stepped nested diamonds, raised and sunk in turn, to a small raised heart. Crisp edges.",
            T("relief", ["diamond plaque", "geometric panel", "wall plaque", "stone medallion", "ornament"], {"Limestone": M("limestone", "carved")}, mount="wall", setting=("home", "town"), style=["streamline"]),
            [L("Limestone", st, .85)])


def write(name):
    path, f = D[name]
    cdir = ROOT / "art_deco" / path / "candidates"; cdir.mkdir(exist_ok=True)
    about, tags, layers = f()
    mine = [p for p in sorted(cdir.glob("c*.json")) if MARK in p.read_text(encoding="utf-8")]
    out = mine[0] if mine else cdir / f"c{max([int(p.stem[1:]) for p in cdir.glob('c*.json')], default=0)+1:02d}.json"
    text = json.dumps({"about": about+MARK, "tags": tags, "layers": layers})
    if not out.exists() or out.read_text(encoding="utf-8") != text:
        out.write_text(text, encoding="utf-8")
    print(f"art_deco/{path}:{out.stem}")


if __name__ == "__main__":
    for n in sys.argv[1:] or D:
        write(n)
