"""Fantasy batch FA29: anvil, forge and hand bellows, spinning wheel, loom, tongs, hammer.  python tools/designs/fa_29.py [id ...]"""
import json, math, random, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT/"tools"))
from sdfkit import *
from fantasy_kit import *

STEEL, STEEL_L, HOLE, WOOL, WOOL_D = "#60656b", "#878d93", "#2b2a29", "#d9cfb4", "#b9ab8a"


def M(n, s): return L(n, s, .45, 1)
def W(n, s): return L(n, s, .85)

def turn(a, b):
    """Rotation taking local Y onto a->b, with the midpoint and length."""
    d = [q-p for p, q in zip(a, b)]; l = math.sqrt(sum(x*x for x in d)); u = [x/l for x in d]
    return [(p+q)/2 for p, q in zip(a, b)], l, [math.degrees(math.asin(u[2])), 0, math.degrees(math.atan2(-u[0], u[1]))]

def turned(n, a, b, r, c=OAK):
    """Lathe-turned leg or post from a to b: foot, bead, swelling belly, neck, collar."""
    at, l, rot = turn(a, b); h = l/2
    prof = [[.8, -1], [1, -.9], [.7, -.78], [1.05, -.68], [.75, -.56], [1.25, -.1], [.8, .42], [.65, .62], [1.1, .72], [.75, .82], [.9, 1]]
    return lathe(n, at, [[r*p, h*q] for p, q in prof], c, rotate=rot)

def bar(n, a, b, r, c, **k): return {"name": n, "brush": "cylinder", "from": list(a), "to": list(b), "radius": r, "color": c, "round": .3, "blend": 0, **k}

def beam(n, a, b, w, d, c=OAK, **k):
    dx, dy = b[0]-a[0], b[1]-a[1]
    return box(n, [(a[0]+b[0])/2, (a[1]+b[1])/2, a[2]], [math.hypot(dx, dy), w, d], c, rotate=[0, 0, math.degrees(math.atan2(dy, dx))], round=.08, **k)


# ---- anvil ----
def stump(h, Rr):
    """The chopping block's stump (fa_26): flared trunk, bark ribs, roots, sawn top with ring seams and two splits."""
    r = random.Random(7)
    s = [lathe("trunk", [0, h/2, 0], [[Rr+.06, -h/2], [Rr+.015, -h/2+.1], [Rr-.01, -.03], [Rr, h/2]], OAK_D)]
    for i in range(15):
        a = 2*math.pi*(i+r.uniform(-.25, .25))/15; t = r.uniform(.035, .055); c, q = math.cos(a), math.sin(a)
        s.append(bar(f"bark{i}", [(Rr+.02)*c, .03, (Rr+.02)*q], [(Rr-.03)*c, h-r.uniform(.035, .11), (Rr-.03)*q], t*.7, OAK, blend=.035))
    for i, a in enumerate((20, 100, 165, 250, 320)):
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
        s.append({"name": f"root{i}", "points": [[(Rr-.08)*c, .24, (Rr-.08)*q, .075], [(Rr)*c, .1, (Rr)*q, .08], [(Rr+.07)*c, .02, (Rr+.07)*q, .055], [(Rr+.12)*c, -.02, (Rr+.12)*q, .04]], "color": OAK, "blend": .05})
    s += [box("floor_cut", [0, -.2, 0], [1.4, .4, 1.4], OAK_D, mode="sub"), box("saw_top", [0, h+.2, 0], [1.2, .4, 1.2], PLANK, mode="sub"),
          cyl("heart", [0, h-.008, 0], Rr-.035, .024, PLANK, round=.05)]
    s += [grp(f"ring{i}", [cyl("o", [0, h, 0], q, .2, OAK_L), cyl("i", [0, h, 0], q-.008, .3, OAK_L, mode="sub")], at=[.02*(1-i), 0, .012*i], mode="seam", blend=.006) for i, q in enumerate((.1, .19))]
    s += [box("split", [-.04, h-.12, Rr], [.022, .42, .2], "#2e2118", mode="sub", rotate=[0, -8, 6]), box("split2", [Rr, h-.08, -.06], [.2, .34, .018], "#2e2118", mode="sub", rotate=[-7, 12, 0])]
    return s

def anvil_stump():
    h, Rr = .55, .27
    body = [box("foot", [.02, h+.03, 0], [.4, .07, .25], STEEL, round=.12),
            box("waist", [.02, h+.12, 0], [.27, .16, .14], STEEL, round=.06, blend=.035),
            grp("waist_hollow", [cyl("side", [.21, h+.135, 0], .09, .5, STEEL, axis="z")], mode="sub"),
            cyl("waist_hollow_l", [-.17, h+.135, 0], .09, .5, STEEL, axis="z", mode="sub"),
            cyl("arch_long", [.02, h-.075, 0], .11, .5, STEEL, axis="z", mode="sub"),
            cyl("arch_end", [.02, h-.055, 0], .08, .6, STEEL, axis="x", mode="sub"),
            box("table", [.07, h+.235, 0], [.45, .095, .17], STEEL, round=.05, blend=.03),
            lathe("horn", [-.3, h+.218, 0], [[0, -.175], [.016, -.145], [.038, -.07], [.056, .04], [.062, .12], [.06, .175]], STEEL_L, axis="x", blend=.012),
            box("face", [.085, h+.285, 0], [.43, .03, .17], STEEL_L, round=.06),
            box("hardy", [.245, h+.29, 0], [.045, .1, .045], HOLE, mode="sub"),
            cyl("pritchel", [.17, h+.29, .025], .014, .1, HOLE, mode="sub")]
    spikes = grp("spikes", [box("strap", [.2, h+.022, .085], [.05, .045, .035], IRON, round=.2),
                            ball("head", [.225, h+.012, .09], [.045, .035, .045], IRON)], at=[.02, 0, 0])
    spikes = grp("spikes_x", [grp("spikes_z", [spikes], mirror="z")])
    both = [spikes, grp("spikes_back", [box("strap", [-.19, h+.022, .085], [.05, .045, .035], IRON, round=.2), ball("head", [-.215, h+.012, .09], [.045, .035, .045], IRON)], mirror="z")]
    about = "Mass: one forged anvil body (foot, waist and table filleted, tapered horn) on a flared stump. Cut: hollow waist, arched foot, hardy and pritchel holes, two splits and growth rings. Added: four spikes holding the feet."
    tags = {"is": "anvil", "aka": ["blacksmith anvil", "forge"], "setting": ["workshop"], "mount": "ground",
            "layers": {"Wood": {"material": "log", "condition": ["cracked"]}, "Metal": {"material": "steel", "condition": ["worn"]}}}
    return about, tags, [W("Wood", stump(h, Rr)), M("Metal", body+both)]


# ---- bellows ----
def tangent(R, xc, hn):
    d = -xc; return math.asin(R/math.hypot(d, hn))-math.atan2(hn, d)

def pear(n, R, xc, hn, t, c, y=0, **k):
    """Pear-shaped plate in x-z: round back at xc, straight sides running to half width hn at the nose (x = 0)."""
    th = tangent(R, xc, hn)
    return grp(n, [box("neck", [xc/2, 0, 0], [-xc, t, 2*R], c),
                   box("side", [xc+math.sin(th)*(R+.5), 0, math.cos(th)*(R+.5)], [4, t+1, 1], c, mode="sub", rotate=[0, math.degrees(th), 0], mirror="z"),
                   cyl("back", [xc, 0, 0], R, t, c, round=.06)], at=[0, y, 0], **k)

def nails(n, R, xc, hn, y, count, r, c):
    """A row of nail heads along each straight edge of a pear plate."""
    th = tangent(R, xc, hn); end = (xc+R*math.sin(th), R*math.cos(th))
    dx, dz = end[0], end[1]-hn; l = math.hypot(dx, dz)
    return grp(n, [grp("row", [grp("nail", [ball("head", [0, 0, 0], 2*r, c)], repeat=lin(count, 1, 1, l*.86/(count-1), 0, 0))],
                       at=[end[0]*.52, y, hn+dz*.52], rotate=[0, math.degrees(math.atan2(-dz, dx)), 0])], mirror="z")

def pleats(R, xc, hn, A, n, t, inset):
    """Leather between a flat board and one opened A degrees about the nose: a sunk core and n folds fanned from the hinge."""
    core = grp("core", [pear("plan", R-inset, xc, hn-.012, 1.4, LEATHER_D),
                        box("above", [xc, .6, 0], [-4*xc, 1.2, 4*R], LEATHER_D, mode="intersect"),
                        grp("below", [box("half", [xc, -.6, 0], [-4*xc, 1.2, 4*R], LEATHER_D)], rotate=[0, 0, -A], mode="intersect")])
    return [core]+[grp(f"fold{i}", [pear("leaf", R-.008-(.006 if i % 2 else 0), xc, hn, t, LEATHER if i % 2 else "#7a4830")], rotate=[0, 0, -A*(i+.5)/n]) for i in range(n)]

def bellows_forge():
    R, xc, hn, A, y0, nx = .36, -.8, .095, 22, .5, .45
    ta = math.tan(math.radians(A))
    low = [grp("board", [pear("plate", R, xc, hn, .05, OAK, y=-.025),
                         box("plank", [-.55, -.02, .12], [1.5, .1, .012], OAK_D, mode="seam", blend=.008, mirror="z")], at=[nx, y0, 0])]
    low += [box("nose", [nx+.035, y0, 0], [.17, .17, .22], OAK_D, round=.1)]
    frame = [grp("side", [box("post", [-.3, .72, .46], [.11, 1.3, .09], OAK, round=.06),
                          box("foot", [-.3, .05, .46], [.66, .1, .12], OAK_D, round=.12),
                          beam("brace_f", [-.06, .08, .46], [-.27, .4, .46], .08, .06, OAK_D), beam("brace_b", [-.54, .08, .46], [-.33, .4, .46], .08, .06, OAK_D),
                          box("cap", [-.3, 1.4, .46], [.13, .07, .11], OAK_L, cone=.4),
                          cyl("peg", [-.3, .42, .52], .025, .05, OAK_L, axis="z", round=.3)], mirror="z"),
             box("bearer", [-.3, .41, 0], [.11, .09, .9], OAK_D, round=.08),
             cyl("axle", [-.3, 1.25, 0], .045, 1.14, OAK_L, axis="z", round=.15),
             grp("trestle", [bar("leg", [nx+.06, .0, .2], [nx+.04, y0-.04, .08], .036, OAK)], mirror="z"),
             box("tie", [nx+.052, .2, 0], [.04, .06, .33], OAK_D, round=.1),
             box("floor_cut", [nx, -.2, 0], [.5, .4, .7], OAK_D, mode="sub")]
    top = [grp("board", [pear("plate", R, xc, hn, .05, OAK_L, y=.025),
                         box("plank", [-.55, .03, .12], [1.5, .1, .012], OAK_D, mode="seam", blend=.008, mirror="z"),
                         box("cleat", [-.86, .065, 0], [.09, .045, .44], OAK, round=.15),
                         cyl("flap", [-.6, .055, 0], .04, .24, LEATHER_D, axis="z", round=.5)], at=[nx, y0, 0], rotate=[0, 0, -A])]
    flap = top[0]["children"].pop()
    leather = [grp("bag", pleats(R, xc, hn, A, 5, .03, .06), at=[nx, y0, 0]), grp("valve", [flap], at=[nx, y0, 0], rotate=[0, 0, -A])]
    iron = [grp("low", [nails("edge", R, xc, hn, -.025, 8, .016, IRON_L)], at=[nx, y0, 0]),
            box("band", [nx-.03, y0, 0], [.06, .19, .24], IRON, round=.08),
            grp("band_nails", [ball("n", [nx-.03, y0+.095, .06], .032, IRON_L), ball("n2", [nx-.03, y0, .12], .032, IRON_L)], mirror="z"),
            lathe("nozzle", [nx+.24, y0, 0], [[.07, -.14], [.072, -.09], [.05, -.07], [.032, .09], [.046, .11], [.046, .14]], IRON, axis="x"),
            cyl("bore", [nx+.37, y0, 0], .024, .12, HOLE, axis="x", mode="sub")]
    topiron = [grp("top", [nails("edge", R, xc, hn, .025, 8, .016, IRON_L)], at=[nx, y0, 0], rotate=[0, 0, -A])]
    xr = .05; yr = y0+(nx-xr)*ta+.03
    lever = [box("lever", [-.45, 1.31, 0], [1.1, .085, .09], OAK_L, round=.1), cyl("grip", [-1.02, 1.31, 0], .036, .34, OAK, axis="z", round=.4),
             box("saddle", [-.3, 1.27, 0], [.14, .09, .13], OAK_D, round=.15)]
    link = [bar("rod", [xr, yr, 0], [xr, 1.32, 0], .018, IRON_L), box("strap", [xr, 1.31, 0], [.06, .11, .115], IRON, round=.15),
            box("shoe", [xr, yr+.01, 0], [.09, .04, .1], IRON, round=.2, rotate=[0, 0, -A])]
    about = "Mass: two pear boards opened 22 degrees about a nose block with five fanned leather folds round a sunk core. Frame: two braced posts, bearer and axle, front trestle. Added: nailed edges, nose band, iron nozzle, pump lever linked to the top board by a rod."
    tags = {"is": "bellows", "aka": ["forge bellows", "blacksmith bellows"], "setting": ["workshop"], "mount": "ground",
            "layers": {"Wood": {"material": "oak"}, "Wood_top": {"material": "oak"}, "Leather": {"material": "leather", "hollow": True},
                       "Metal": {"material": "wrought_iron"}, "Metal_top": {"material": "wrought_iron"}, "Wood_lever": {"material": "oak"}, "Metal_lever": {"material": "wrought_iron"}},
            "parts": {"board": {"layers": ["Wood_top", "Metal_top"], "joint": "hinge", "pivot": [nx, y0, 0], "axis": [0, 0, 1]},
                      "lever": {"layers": ["Wood_lever", "Metal_lever"], "joint": "hinge", "pivot": [-.3, 1.25, 0], "axis": [0, 0, 1]}}}
    return about, tags, [W("Wood", low+frame), W("Wood_top", top), L("Leather", leather, .7), M("Metal", iron), M("Metal_top", topiron),
                         W("Wood_lever", lever), M("Metal_lever", link)]

def bellows_hand():
    R, xc, hn, A, y0 = .13, -.23, .045, 14, .036
    plate = lambda c: pear("plate", R, xc, hn, .022, c)
    def handle(c, hole):
        h = [box("stem", [xc-R-.035, 0, 0], [.13, .022, .05], c, round=.2, blend=.02), cyl("knob", [xc-R-.1, 0, 0], .036, .022, c, round=.15, blend=.02)]
        return h+([cyl("hole", [xc-R-.105, 0, 0], .012, .1, OAK_D, mode="sub")] if hole else [])
    low = [grp("board", [plate(OAK)]+handle(OAK, False), at=[0, -.011, 0]), box("nose", [.022, 0, 0], [.085, .068, .1], OAK_D, round=.15)]
    top = [grp("board", [plate(OAK_L)]+handle(OAK_L, True), at=[0, .011, 0])]
    wood_top = [grp("hinged", top, rotate=[0, 0, -A])]
    leather = pleats(R, xc, hn, A, 4, .012, .025)
    leather += [box("collar", [.028, 0, 0], [.05, .078, .11], LEATHER_D, round=.2)]
    brass = [grp("low", [nails("edge", R, xc, hn, -.011, 5, .009, BRASS)]),
             grp("collar_tacks", [ball("t", [.028, .038, .025], .024, BRASS)], mirror="z")]
    brasstop = [grp("hinged", [nails("edge", R, xc, hn, .011, 5, .009, BRASS),
                               cyl("boss", [xc, .024, 0], .036, .012, BRASS, round=.3),
                               cyl("eye", [xc, .034, 0], .018, .03, IRON, mode="sub"),
                               ball("pin", [xc, .022, 0], .016, BRASS)], rotate=[0, 0, -A])]
    iron = [lathe("nozzle", [.13, 0, 0], [[.032, -.075], [.033, -.04], [.022, -.025], [.012, .065], [.018, .072], [.018, .08]], PEWTER, axis="x"),
            cyl("bore", [.2, 0, 0], .008, .06, HOLE, axis="x", mode="sub")]
    lift = lambda s: [grp("at", s, at=[0, y0, 0])]
    about = "Mass: two pear boards with handles, opened 14 degrees about a nose block, four fanned leather folds. Added: leather collar, pewter-grey iron nozzle, brass tacks along the edges, a brass valve boss; a hang hole in the top handle."
    tags = {"is": "bellows", "aka": ["hand bellows", "fireplace bellows"], "setting": ["home", "workshop"], "mount": "held",
            "layers": {"Wood": {"material": "oak"}, "Wood_top": {"material": "oak"}, "Leather": {"material": "leather", "hollow": True},
                       "Brass": {"material": "brass"}, "Brass_top": {"material": "brass"}, "Metal": {"material": "iron"}},
            "parts": {"board": {"layers": ["Wood_top", "Brass_top"], "joint": "hinge", "pivot": [0, y0, 0], "axis": [0, 0, 1]}}}
    return about, tags, [W("Wood", lift(low)), W("Wood_top", lift(wood_top)), L("Leather", lift(leather), .7), M("Brass", lift(brass)),
                         M("Brass_top", lift(brasstop)), M("Metal", lift(iron))]


# ---- spinning wheel ----
def spinning_wheel():
    wx, wy, R = .27, .84, .34
    by = lambda x: .5-(x+.1)*.16                                  # top of the sloped bench
    a = math.degrees(math.atan(.16))
    wood = [box("bench", [-.1, by(-.1)-.04, 0], [.86, .075, .18], OAK, round=.1, rotate=[0, 0, -a]),
            turned("leg_l", [-.54, 0, 0], [-.4, by(-.4)-.04, 0], .034),
            grp("legs_r", [turned("leg", [.42, 0, .2], [.21, by(.21)-.04, .045], .034)], mirror="z"),
            bar("stretch_r", [.34, .1, -.14], [.34, .1, .14], .02, OAK_D), bar("stretch", [-.5, .1, 0], [.34, .1, 0], .02, OAK_D),
            grp("uprights", [turned("post", [wx, by(wx)-.06, .09], [wx, wy+.07, .09], .03),
                             box("bearing", [wx, wy, .09], [.07, .06, .04], OAK_D, round=.3)], mirror="z"),
            box("mother", [-.4, by(-.4)+.02, 0], [.12, .06, .26], OAK_D, round=.15, rotate=[0, 0, -a]),
            grp("maidens", [turned("maiden", [-.4, by(-.4), .1], [-.4, .9, .1], .03, OAK_L),
                            ball("finial", [-.4, .915, .1], .04, OAK_L)], mirror="z"),
            bar("tension", [-.55, by(-.4)+.02, 0], [-.44, by(-.4)+.02, 0], .022, OAK_L)]
    wh, _ = wheel("Wheel", [wx, wy, 0], R, w=.06, spokes=10, axis_x=False, c=OAK, tyre=IRON)
    rim = wh["children"][0]["children"]
    rim[1]["size"] = [2*R*.84, .2, 2*R*.84]
    rim.append(grp("groove", [cyl("o", [0, 0, 0], R, .018, OAK_D, axis="z"), cyl("i", [0, 0, 0], R*.915, .1, OAK_D, axis="z", mode="sub")], mode="sub"))
    axle = [cyl("axle", [wx, wy, .01], .019, .25, IRON, axis="z", round=.3), box("crank", [wx, wy-.03, .132], [.03, .09, .022], IRON, round=.4),
            cyl("pin", [wx, wy-.065, .14], .013, .05, IRON_L, axis="z", round=.4)]
    spindle = [cyl("spindle", [-.4, .81, 0], .012, .22, IRON_L, axis="z"),
               lathe("bobbin", [-.4, .81, .0], [[.045, -.055], [.045, -.042], [.024, -.035], [.024, .035], [.045, .042], [.045, .055]], PLANK, axis="z"),
               lathe("whorl", [-.4, .81, -.07], [[.02, -.014], [.035, -.006], [.035, .006], [.02, .014]], OAK_D, axis="z")]
    flyer = [grp("arm", [bar("side", [-.4, .875, .045], [-.4, .865, -.055], .013, OAK_L), bar("root", [-.4, .81, .05], [-.4, .875, .045], .013, OAK_L)])]
    mir = [grp("flyer", [flyer[0], grp("other", [bar("side", [-.4, .745, .045], [-.4, .755, -.055], .013, OAK_L), bar("root", [-.4, .81, .05], [-.4, .745, .045], .013, OAK_L)])])]
    cord = [bar("top", [wx-.04, wy+R*.925, 0], [-.4, .845, -.07], .0105, ROPE), bar("bottom", [wx-.04, wy-R*.925, 0], [-.4, .777, -.07], .0105, ROPE)]
    treadle = [box("pedal", [.02, .128, .035], [.24, .028, .24], OAK_L, round=.2, rotate=[6, 0, 0]),
               box("lip", [.02, .133, .15], [.26, .035, .035], OAK, round=.3),
               bar("footman", [.12, .125, .14], [wx, wy-.065, .15], .016, OAK)]
    about = "Mass: a sloped bench on three turned legs with stretchers. A grooved ten-spoke wheel between two turned uprights, two maidens holding spindle, bobbin, whorl and flyer, drive cord, treadle with footman rod to the axle crank."
    tags = {"is": "spinning_wheel", "aka": ["spinning machine", "wheel"], "setting": ["home", "workshop"], "mount": "ground",
            "layers": {"Wood": {"material": "oak"}, "Wood_wheel": {"material": "oak"}, "Metal_wheel": {"material": "wrought_iron"},
                       "Wood_treadle": {"material": "oak"}, "Metal": {"material": "iron"}, "Rope": {"material": "rope"}},
            "parts": {"wheel": {"layers": ["Wood_wheel", "Metal_wheel"], "joint": "spin", "pivot": [wx, wy, 0], "axis": [0, 0, 1]},
                      "treadle": {"layers": ["Wood_treadle"], "joint": "hinge", "pivot": [.02, .1, 0], "axis": [1, 0, 0]}}}
    return about, tags, [W("Wood", wood+spindle[1:]+mir), W("Wood_wheel", [wh]), M("Metal_wheel", axle), W("Wood_treadle", treadle),
                         M("Metal", spindle[:1]), L("Rope", cord, .95)]


# ---- loom ----
def loom():
    X, Z, H = .62, .6, 1.62
    peg = lambda n, at, ax="x": cyl(n, at, .025, .06, OAK_L, axis=ax, round=.3)
    side = [box("sill", [X, .06, 0], [.13, .12, 2*Z+.36], OAK_D, round=.08),
            box("post_f", [X, .56, Z], [.11, .9, .11], OAK, round=.06), box("post_m", [X, .86, .06], [.11, 1.56, .11], OAK, round=.06),
            box("post_b", [X, .86, -Z], [.11, 1.56, .11], OAK, round=.06),
            box("rail_low", [X, .46, 0], [.08, .1, 2*Z+.2], OAK, round=.08), box("rail_top", [X, H, -.27], [.09, .1, 2*Z-.36+.34], OAK, round=.08),
            box("arm", [X, .9, .41], [.085, .095, .62], OAK_L, round=.1),
            peg("peg1", [X+.065, .46, Z]), peg("peg2", [X+.065, .46, -Z]), peg("peg3", [X+.065, H, .06]), peg("peg4", [X+.065, H, -Z]),
            peg("peg5", [X+.065, .9, Z])]
    wood = [grp("side", side, mirror="x"),
            box("tie_back", [0, .25, -Z], [2*X, .11, .07], OAK_D, round=.08), box("tie_front", [0, .25, Z], [2*X, .11, .07], OAK_D, round=.08),
            box("top_mid", [0, H, .06], [2*X+.24, .09, .09], OAK, round=.1), box("top_back", [0, H, -Z], [2*X+.24, .09, .09], OAK, round=.1),
            box("bench_rail", [0, .9, .72], [2*X+.2, .07, .07], OAK_L, round=.2),
            cyl("cloth_beam", [0, .76, .52], .065, 2*X+.18, OAK_L, axis="x", round=.1), cyl("warp_beam", [0, .98, -Z], .075, 2*X+.18, OAK, axis="x", round=.1),
            grp("ratchet", [cyl("disc", [0, 0, 0], .11, .04, OAK_D, axis="x", round=.1), grp("teeth", [box("t", [0, 0, 0], [.04, .04, .04], OAK_D)], repeat=rad(10, .11, "x"))], at=[X+.085, .98, -Z]),
            grp("treadle_rod", [cyl("rod", [0, .1, -.42], .025, 2*X, OAK_L, axis="x")])]
    heddle = [grp("harness", [box("top", [0, 1.42, 0], [1.08, .06, .04], OAK_L, round=.2), box("bottom", [0, .84, 0], [1.08, .06, .04], OAK_L, round=.2),
                              grp("ends", [box("end", [.53, 1.13, 0], [.04, .62, .04], OAK_L, round=.2)], mirror="x")], at=[0, 0, -.08]),
              grp("batten", [grp("arms", [box("arm", [.5, 1.25, .2], [.045, .8, .045], OAK, round=.15)], mirror="x"),
                             box("reed_top", [0, 1.01, .2], [1.05, .05, .055], OAK, round=.2), box("reed_low", [0, .875, .2], [1.05, .07, .08], OAK, round=.2),
                             cyl("hang", [0, 1.63, .2], .025, 1.07, OAK_D, axis="x")])]
    heddle.append(box("hang_bearer", [0, 1.63, .13], [1.24, .04, .06], OAK_D, round=.2))
    heddle.append(grp("cords", [box("cord", [.4, 1.52, -.08], [.03, .2, .03], OAK_D)], mirror="x"))
    heddle.append(bar("harness_roller", [-X, 1.61, -.08], [X, 1.61, -.08], .03, OAK))
    n, p = 13, .07
    warp = [grp("warp", [bar("thread", [0, 1.05, -Z], [0, .915, .2], .014, WOOL_D)], repeat=lin(nx=n, sx=p)),
            grp("heddles", [box("cord", [0, 1.13, -.08], [.016, .6, .016], WOOL_D)], repeat=lin(nx=n-1, sx=p)),
            box("fell", [0, .915, .19], [n*p, .022, .04], WOOL)]
    cloth = [beam_z("web", (.915, .18), (.83, .52), n*p, .026, WOOL), cyl("roll", [0, .76, .52], .085, n*p, WOOL, axis="x", round=.04),
             grp("stripes", [box("s", [0, .83, .5], [.03, .4, .4], WOOL_D)], repeat=lin(nx=n, sx=p), mode="seam", blend=.006),
             box("apron", [0, .62, .598], [n*p, .3, .022], WOOL, round=.2)]
    tr = lambda x: [box("board", [x, .09, .05], [.11, .035, .98], OAK_L, round=.2), box("toe", [x, .12, .45], [.13, .03, .14], OAK, round=.3)]
    about = "Mass: pegged frame of two mirrored sides (sill, three posts, rails) tied across. Warp and cloth beams with a ratchet; one repeated warp thread and heddle cord; harness, hanging batten, web rolling onto the front beam with an apron; two treadles on a rod."
    tags = {"is": "loom", "aka": ["weaving loom", "floor loom"], "setting": ["home", "workshop"], "mount": "ground",
            "layers": {"Wood": {"material": "oak"}, "Wood_batten": {"material": "oak"}, "Wool": {"material": "wool"}, "Cloth": {"material": "wool"},
                       "Wood_treadle_left": {"material": "oak"}, "Wood_treadle_right": {"material": "oak"}},
            "parts": {"batten": {"layers": ["Wood_batten"], "joint": "hinge", "pivot": [0, 1.63, .2], "axis": [1, 0, 0]},
                      "treadle_left": {"layers": ["Wood_treadle_left"], "joint": "hinge", "pivot": [-.16, .1, -.42], "axis": [1, 0, 0]},
                      "treadle_right": {"layers": ["Wood_treadle_right"], "joint": "hinge", "pivot": [.16, .1, -.42], "axis": [1, 0, 0]}}}
    batten = heddle.pop(1)
    return about, tags, [W("Wood", wood+heddle), W("Wood_batten", [batten]), L("Wool", warp, .95), L("Cloth", cloth, .95),
                         W("Wood_treadle_left", tr(-.16)), W("Wood_treadle_right", tr(.16))]

def beam_z(n, a, b, w, t, c):
    """Flat sheet of width w from a to b, each (y, z)."""
    dy, dz = b[0]-a[0], b[1]-a[1]
    return box(n, [0, (a[0]+b[0])/2, (a[1]+b[1])/2], [w, t, math.hypot(dy, dz)+.03], c, rotate=[math.degrees(math.atan2(-dy, dz)), 0, 0])


# ---- tongs ----
def tongs_smith():
    def half(s, z, c):
        pts = lambda l: [[x, s*y, 0, r] for x, y, r in l]
        rein = {"name": "rein", "points": pts([(-.43, -.105, .0125), (-.405, -.092, .011), (-.3, -.074, .012), (-.17, -.052, .0135), (-.09, -.033, .015), (-.04, -.016, .017), (0, 0, .019)]), "color": c, "blend": 0}
        jaw = {"name": "jaw", "points": pts([(0, 0, .019), (.032, .025, .019), (.055, .058, .018), (.095, .072, .017), (.132, .056, .016), (.15, .027, .015), (.172, .016, .014), (.21, .016, .012)]), "color": c, "blend": .008}
        return [grp("half", [rein, jaw, cyl("boss", [0, 0, 0], .034, .05, c, axis="z"),
                             box("flat", [-.1, 0, 0], [.9, .4, .018], c, mode="intersect")], at=[0, 0, z])]
    lay = lambda s: [grp("flat", s, at=[0, .016, 0], rotate=[-90, 0, 0])]
    rivet = [cyl("pin", [0, 0, 0], .012, .038, IRON_L, axis="z"), grp("heads", [ball("head", [0, 0, .016], [.034, .034, .016], IRON_L)]),
             ball("tail", [0, 0, -.013], [.03, .03, .006], IRON_L)]
    a = half(1, .007, STEEL)+rivet
    b = half(-1, -.007, "#565a5f")
    about = "Mass: two forged reins, each one tapering piece with a curved jaw, flattened by a clip, crossing at a domed rivet. Mirror images."
    tags = {"is": "tongs", "aka": ["smith tongs", "blacksmith tongs", "pliers"], "setting": ["workshop"], "mount": "held",
            "layers": {"Metal": {"material": "wrought_iron"}, "Metal_half": {"material": "wrought_iron"}},
            "parts": {"half": {"layers": ["Metal_half"], "joint": "hinge", "pivot": [0, .016, 0], "axis": [0, 1, 0]}}}
    return about, tags, [M("Metal", lay(a)), M("Metal_half", lay(b))]


# ---- hammer ----
def hammer_smith():
    y = .036
    head = [box("face", [0, y, .058], [.068, .068, .05], STEEL, round=.08),
            box("neck", [0, y, .028], [.056, .056, .02], STEEL, round=.05),
            box("eye", [0, y, -.008], [.074, .072, .062], STEEL, round=.12),
            box("peen", [0, y, -.075], [.062, .062, .085], STEEL, round=.04),
            box("peen_slope", [.047, y, -.11], [.05, .1, .14], STEEL_L, rotate=[0, 22, 0], mode="sub"),
            box("peen_slope_l", [-.047, y, -.11], [.05, .1, .14], STEEL_L, rotate=[0, -22, 0], mode="sub"),
            box("facets", [0, y, 0], [.092, .092, .5], STEEL, rotate=[0, 0, 45], mode="intersect"),
            box("eye_hole", [0, y, -.008], [.1, .036, .028], HOLE, mode="sub")]
    haft = [grp("haft", [lathe("turned", [-.155, y, 0], [[.019, -.215], [.027, -.2], [.025, -.17], [.019, -.07], [.019, .03], [.023, .1], [.022, .14], [.017, .175], [.017, .2]], OAK_L, axis="x"),
                         box("oval", [-.155, y, 0], [.5, .046, .1], OAK_L, mode="intersect"),
                         box("tenon", [.03, y, -.008], [.04, .034, .026], OAK_L, round=.15)])]
    wedge = [box("wedge", [.048, y, -.008], [.012, .036, .009], IRON_L)]
    about = "Mass: a faceted forged head (square face, necked, swelling eye, cross peen) on an oval turned handle, its tenon through the eye with an iron wedge."
    tags = {"is": "hammer", "aka": ["smith hammer", "blacksmith hammer", "cross peen hammer"], "setting": ["workshop"], "mount": "held",
            "layers": {"Wood": {"material": "lumber"}, "Metal": {"material": "steel"}}}
    return about, tags, [W("Wood", haft), M("Metal", head+wedge)]


ALL = [anvil_stump, bellows_forge, spinning_wheel, loom, tongs_smith, hammer_smith, bellows_hand]

if __name__ == "__main__":
    for f in ALL:
        if sys.argv[1:] and f.__name__ not in sys.argv[1:]: continue
        about, tags, layers = f()
        p = ROOT/"fantasy/props/workshop"/f.__name__/"candidates/c01.json"
        p.write_text(json.dumps({"about": about, "tags": {"schema": 1, **tags}, "layers": layers}, indent=1))
        print(f.__name__)
