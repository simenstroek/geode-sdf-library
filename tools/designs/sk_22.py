"""Batch 22, scifi_kitbash hatches: latch cover and the access panel family. Usage: python tools/designs/sk_22.py [type ...]

ACCESS PANEL STANDARD: 0.98 x 0.735 (the size gate reads about 6 cm over; as the batch 20 grilles) frame plate (HULL), corners clipped .06, edge bevel .012, four corner bolts on (+-.437, +-.314),
a dark gap round a lighter door (HULL_L), a stepped line running off the frame edge. Each panel differs by how it opens.
Frame, door and cover are each one cast piece: every cut carries a blend; only fittings meet hard."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import box, cyl, grp, lin, rad, L
from scifi_kit import *
from sk_02 import zc
from sk_16 import clean
from sk_21 import rrect

DIR = pathlib.Path(__file__).resolve().parents[2] / "scifi_kitbash/parts/hatches"


def slab(n, w, h, z0, z1, ch, c, bev=.014, k=.005, extra=(), **kw):
    """One cast plate: clipped corners and front bevel, every cut blended; `extra` shapes work on the same piece."""
    z, d = (z0+z1)/2, z1-z0
    s, b = ch*2**.5, bev*2**.5
    kids = [box("plate", [0, 0, z], [w, h, d], c), box("clip", [w/2, h/2, z], [s, s, .5], c, mode="sub", rotate=[0, 0, 45], mirror="xy", blend=k)]
    if bev:
        kids += [box("bev_x", [w/2, 0, z1], [b, h*2, b], c, mode="sub", rotate=[0, 45, 0], mirror="x", blend=k*.7),
                 box("bev_y", [0, h/2, z1], [w*2, b, b], c, mode="sub", rotate=[45, 0, 0], mirror="y", blend=k*.7)]
    return grp(n, kids + list(extra), **kw)


def cut(n, w, h, z0, ch, c=DARK, k=.002, **kw):
    """Opening with soft corners and a rounded rim."""
    return slab(n, w, h, z0, .2, ch, c, bev=0, k=.004, mode="sub", blend=k, **kw)


def line(n, kids, **kw):
    """Panel line: the outline of the union of `kids`."""
    return grp(n, kids, mode="seam", blend=.007, **kw)


def notch(across="y"):
    """The family frame line: a stepped tab running off two opposite edges."""
    if across == "y":
        kids = [rrect("wide", .46, .12, .02, .03, .2, DARK, at=[0, .41, 0]), rrect("deep", .30, .16, .025, .03, .2, DARK, at=[0, .40, 0])]
    else:
        kids = [rrect("wide", .12, .36, .02, .03, .2, DARK, at=[.53, 0, 0]), rrect("deep", .16, .22, .025, .03, .2, DARK, at=[.52, 0, 0])]
    return line("frame_line", [grp("tab", kids)], **({"mirror": "y"} if across == "y" else {"mirror": "x"}))


def frame(ow, oh, ch, floor=.028, across="y", extra=()):
    return slab("frame", .98, .735, 0, .06, .06, HULL, bev=.018, extra=[cut("opening", ow, oh, floor, ch), *([notch(across)] if across else []), *extra])


def corner_bolts(z=.06):
    return bolt("corner_bolts", [.437, .314, z], r=.019, mirror="xy")


def layers(hull, frame_=(), metal=(), accent=()):
    ls = [L("Hull", list(hull), .45, .7), L("Frame", list(frame_), .55, .7), L("Metal", list(metal), .35, 1), L("Accent", list(accent), .55, .2)]
    return [l for l in ls if l["shapes"]]


def cap(n, x, y, z0, z1, r, c, **k):
    return zc(n, z0, z1, r, c, **k) | {"at": [x, y, (z0+z1)/2]}


def latch_hatch_small():
    # base plate, its seat, the hinge lugs and the keeper are one casting
    base = slab("base", .34, .56, 0, .04, .055, HULL, bev=.012, extra=[
        cut("seat", .25, .44, .03, .045, HULL_D, k=.005),
        box("lug", [-.112, .115, .048], [.05, .05, .08], HULL, round=.3, mirror="y", blend=.004),
        box("keeper", [.116, 0, .044], [.045, .15, .055], HULL, round=.3, blend=.004)])
    lid = grp("lid", [box("body", [0, 0, .07], [.20, .40, .08], HULL_L, round=.12),
                      box("chamfer_ends", [0, .20, .11], [.3, .08, .08], HULL_L, mode="sub", rotate=[45, 0, 0], mirror="y", blend=.006),
                      box("chamfer_sides", [.10, 0, .11], [.045, .5, .045], HULL_L, mode="sub", rotate=[0, 45, 0], mirror="x", blend=.004),
                      rrect("window", .12, .05, .018, .082, .15, DARK, at=[0, .11, 0], mode="sub", blend=.003),
                      rrect("window_low", .12, .05, .018, .082, .15, DARK, at=[0, -.11, 0], mode="sub", blend=.003),
                      line("parting", [box("half", [0, 0, -.05], [.5, .7, .2], DARK)])])
    bars = [box("window_bar", [0, .11, .09], [.125, .016, .012], STEEL, round=.2, mirror="y")]
    rod = [cyl("rod", [-.122, 0, .078], .015, .33, STEEL, round=.3)]
    latch = [cyl("latch_pin", [.124, 0, .08], .013, .17, STEEL, round=.3)]
    pull = [grp("pull", [box("tongue", [.097, 0, .116], [.08, .05, .018], ACCENT, round=.2),
                         cyl("roll", [.128, 0, .104], .018, .066, ACCENT, round=.3, blend=.003)])]
    bolts = [bolt("bolts", [.12, .235, .04], r=.019, mirror="xy")]
    return ("Latch cover, mounts flat on a hull or machine (back z=0). One cast base plate with seat, hinge lugs and keeper, bolted at four corners; "
            "a moulded lid with soft chamfers and two barred sight slots, on a rod hinge at the left, latched by a pull tongue over a pin at the right.",
            layers([base, lid], [], rod + latch + bars + bolts, pull))


def panel_access_flush():
    door = slab("door", .78, .53, .024, .061, .05, HULL_L, bev=.008, k=.005, extra=[
        rrect("cup", .11, .18, .035, .042, .1, HULL_D, at=[.29, 0, 0], mode="sub", blend=.003),
        line("door_line", [rrect("low", .50, .30, .04, 0, .2, DARK, at=[-.09, -.30, 0]), rrect("step", .30, .34, .04, 0, .2, DARK, at=[-.19, -.29, 0])])])
    hinge = grp("hinge", [grp("fixed", [box("strap", [-.045, 0, .06], [.07, .14, .022], HULL_D, round=.2),
                                        cyl("knuckle", [0, .045, .07], .029, .05, HULL_D, round=.2, mirror="y", blend=.003)]),
                          grp("swing", [box("strap", [.06, 0, .062], [.12, .07, .022], HULL_L, round=.2),
                                        cyl("knuckle", [0, 0, .07], .029, .034, HULL_L, round=.2, blend=.003),
                                        cap("screw", .09, 0, .065, .08, .015, STEEL, round=.3)]),
                          cyl("pin", [0, 0, .07], .016, .16, STEEL, round=.3)], at=[-.397, .15, 0])
    latch = [box("latch_bridge", [.29, 0, .048], [.075, .045, .022], FRAME, round=.3), cap("latch_boss", .29, .035, .035, .068, .022, STEEL, round=.3)]
    handle = [box("paddle", [.29, -.012, .062], [.042, .12, .018], ACCENT, round=.2)]
    return ("Flush access door, mounts flat on a hull (back z=0). Family frame, the cast door flush inside a dark gap, swung on two forged pin "
            "hinges on the left, opened by a paddle latch in a soft sunk cup on the right.",
            layers([frame(.80, .55, .056), door, grp("hinges", [hinge], mirror="y")], latch, [corner_bolts()], handle))


def panel_access_hinged():
    cover = slab("cover", .70, .55, .025, .12, .095, HULL_L, bev=.04, k=.012, at=(.015, 0, 0), extra=[
        box("flap_seat", [.20, 0, .129], [.19, .29, .05], HULL_D, round=.3, mode="sub", blend=.004),
        line("cover_line", [rrect("top", .50, .34, .05, 0, .2, DARK, at=[-.20, .34, 0]), rrect("step", .24, .40, .05, 0, .2, DARK, at=[-.33, .33, 0])], mirror="y")])
    flap = slab("flap", .17, .27, .10, .122, .03, HULL_L, bev=.007, k=.005, at=(.22, 0, 0),
                extra=[box("finger", [.02, 0, .131], [.05, .17, .05], DARK, round=.2, mode="sub", blend=.003)])
    hinge = grp("hinge", [grp("seat", [box("leaf", [-.042, 0, .066], [.07, .125, .024], HULL_D, round=.2),
                                       box("stand", [0, 0, .075], [.055, .08, .06], HULL_D, round=.3, blend=.006)]),
                          grp("strap", [cyl("barrel", [0, 0, .112], .034, .14, FRAME, round=.2),
                                        box("arm", [.09, 0, .131], [.17, .078, .028], FRAME, round=.3, blend=.006),
                                        cyl("boss", [.15, 0, .135], .045, .032, FRAME, axis="z", round=.3, blend=.006)]),
                          cap("strap_screw", .15, 0, .14, .162, .019, STEEL, round=.3),
                          cyl("pin", [0, 0, .112], .015, .165, STEEL, round=.3)], at=[-.378, .155, 0])
    pull = [box("flap_pull", [.245, 0, .112], [.022, .12, .026], ACCENT, round=.2)]
    screws = [bolt("cover_bolts", [.285, .205, .12], r=.017, mirror="y")]
    return ("Raised hinged cover, mounts flat on a hull (back z=0). Family frame carrying a tall moulded cover with soft bevels on two forged strap "
            "hinges on the left, with a small latch flap and its pull on the right.",
            layers([frame(.73, .575, .10), cover, flap, grp("hinges", [hinge], mirror="y")], [], [corner_bolts(), *screws], pull))


def panel_access_clamped():
    cover = slab("cover", .80, .51, .025, .10, .10, HULL_L, bev=.026, k=.008, extra=[
        rrect("grip_pocket", .10, .25, .04, .05, .2, HULL_D, at=[.345, 0, 0], mode="sub", blend=.006),
        rrect("grip_pocket_l", .10, .25, .04, .05, .2, HULL_D, at=[-.345, 0, 0], mode="sub", blend=.006),
        line("cover_line", [rrect("mid", .40, .22, .05, 0, .2, DARK), rrect("waist", .54, .10, .03, 0, .2, DARK)])])
    grips = [cyl("grip_bar", [.345, 0, .085], .018, .27, STEEL, round=.3, mirror="x")]
    # the clamp seats are cast on the frame
    seats = [grp("seats", [box("seat", [.22, .318, .062], [.12, .07, .04], HULL, round=.3, mirror="x")], mirror="y", blend=.006)]
    clamp = grp("clamp", [cyl("pivot", [0, .308, .098], .022, .13, STEEL, axis="x", round=.3),
                          grp("lever", [box("arm", [0, .255, .112], [.085, .12, .028], FRAME, round=.2),
                                        cyl("eye", [0, .308, .10], .033, .08, FRAME, axis="x", round=.2, blend=.006),
                                        box("hook", [0, .192, .104], [.085, .04, .04], FRAME, round=.2, blend=.006)]),
                          cyl("grip", [0, .245, .132], .019, .10, ACCENT, axis="x", round=.2)], at=[.22, 0, 0])
    clamps = grp("clamps", [grp("pair", [clamp], mirror="x")], mirror="y")
    return ("Clamped access panel, mounts flat on a hull (back z=0). Family frame with cast clamp seats and a thick moulded cover held down by four "
            "over-centre levers (two top, two bottom), and a grip bar in a sunk well at each side to lift it off.",
            layers([frame(.82, .53, .108, across="x", extra=seats), cover], [clamps], grips + [corner_bolts()]))


def panel_access_handles():
    boss = [grp("bosses", [cyl("boss", [.165, .215, .097], .036, .02, HULL_L, axis="z", round=.25, mirror="xy")], blend=.004)]
    cover = slab("cover", .76, .53, .025, .10, .075, HULL_L, bev=.022, k=.005, extra=[
        rrect("hand_well", .125, .35, .045, .075, .2, HULL_D, at=[.27, 0, 0], mode="sub", blend=.006),
        rrect("hand_well_l", .125, .35, .045, .075, .2, HULL_D, at=[-.27, 0, 0], mode="sub", blend=.006),
        *boss,
        line("cover_line", [rrect("mid", .22, .60, .04, 0, .2, DARK), rrect("belt", .30, .22, .05, 0, .2, DARK)])])
    handle = grp("handle", [cyl("bar", [.27, 0, .168], .026, .31, ACCENT, round=.6),
                            cyl("post", [.27, .128, .125], .023, .095, ACCENT, axis="z", mirror="y", blend=.009),
                            box("foot", [.27, .128, .083], [.07, .065, .024], STEEL, round=.2, mirror="y")])
    screws = [bolt("captive", [.165, .215, .105], r=.02, mirror="xy")]
    return ("Lift-out access cover, mounts flat on a hull (back z=0). No hinges: a moulded cover with four screw bosses, pulled straight out "
            "by two bent bar handles standing over sunk hand wells.",
            layers([frame(.785, .555, .08), cover], [], [corner_bolts(), *screws], [grp("handles", [handle], mirror="x")]))


def panel_access_quarter_turn():
    door = slab("door", .78, .51, .024, .061, .04, HULL_L, bev=.009, k=.005, extra=[
        rrect("pressed", .36, .24, .06, .05, .074, HULL_L, blend=.006),
        line("door_line", [rrect("end", .24, .30, .05, 0, .2, DARK, at=[.39, 0, 0]), rrect("step", .30, .16, .03, 0, .2, DARK, at=[.39, 0, 0])], mirror="x")])
    tab = grp("tab", [rrect("strip", .10, .17, .04, .056, .075, HULL_D),
                      cyl("dimple", [0, -.022, .072], .045, .016, HULL_D, axis="z", round=.3, blend=.004),
                      cap("screw", 0, .048, .07, .084, .015, STEEL, round=.3)])
    head = grp("head", [cap("knob", 0, -.022, .076, .104, .029, ACCENT, round=.3), box("slot", [0, -.022, .106], [.07, .013, .024], DARK, mode="sub", rotate=[0, 0, 35], blend=.003)])
    top = lambda n, kids: grp(n, [grp("pair", [grp("t", [kids], at=[.215, .255, 0], rotate=[0, 0, 180])], mirror="x")], mirror="y")
    return ("Quarter-turn access panel, mounts flat on a hull (back z=0). Family frame, a flush door with a pressed centre swell, held by four "
            "pressed tabs across the top and bottom gap, each with a slotted quarter-turn knob; turn them and the door comes off.",
            layers([frame(.80, .53, .044, across="x"), door, top("tabs", tab)], [], [corner_bolts()], [top("heads", head)]))


def panel_access_recessed():
    def step(n, w, h, z0, c):
        return grp(n, [slab("wide", w, h-.09, z0, .2, .06, c, bev=0, k=.005),
                       slab("tall", w-.30, h, z0, .2, .05, c, bev=0, k=.004)], mode="sub", blend=.003)
    fr = slab("frame", .98, .735, 0, .10, .06, HULL, bev=.024, k=.005, extra=[step("step_one", .84, .62, .066, HULL_D), step("step_two", .76, .54, .028, DARK), notch("y")])
    door = slab("door", .72, .42, .022, .052, .045, HULL_L, bev=.008, k=.005, extra=[
        rrect("grip_well", .24, .085, .035, .038, .1, HULL_D, at=[0, .09, 0], mode="sub", blend=.003),
        line("door_line", [box("low", [0, -.21, .1], [.28, .20, .2], DARK, round=.2), box("step", [0, -.22, .1], [.40, .12, .2], DARK, round=.25)])])
    latch = grp("latch", [box("case", [0, -.155, .062], [.085, .095, .03], FRAME, round=.2),
                          box("tongue", [0, -.228, .064], [.04, .09, .018], STEEL, round=.2),
                          cap("catch", 0, -.14, .07, .096, .019, ACCENT, round=.2)], at=[.24, 0, 0])
    low = grp("low", [grp("pair", [latch], mirror="x")])
    high = grp("high", [grp("flip", [low], rotate=[0, 0, 180])])
    return ("Recessed access panel, mounts flat on a hull (back z=0). Thick cast family frame with a two-step recess of stepped outline, the door "
            "deep inside it, held by four sliding latches that shoot into the step, a finger well in the door.",
            layers([fr, door], [low, high], [bolt("corner_bolts", [.437, .314, .10], r=.019, mirror="xy")]))


def panel_access_slots():
    at = [("top", 0, .17, .25, .08), ("low", 0, -.17, .25, .08), ("left", -.285, 0, .08, .20), ("right", .285, 0, .08, .20)]
    wells = [rrect("slot_"+n, w, h, .036, .03, .1, DARK, at=[x, y, 0], mode="sub", blend=.003) for n, x, y, w, h in at]
    # a cast grip lip reaches over the outer half of each slot
    lips = [box("lip_top", [0, .197, .057], [.25, .03, .018], HULL_L, round=.2, blend=.003, mirror="x"),
            box("lip_low", [0, -.197, .057], [.25, .03, .018], HULL_L, round=.2, blend=.003),
            box("lip_side", [.312, 0, .057], [.03, .20, .018], HULL_L, round=.2, blend=.003, mirror="x")]
    lips[0].pop("mirror")
    door = slab("door", .72, .49, .024, .062, .09, HULL_L, bev=.01, k=.005, extra=[*wells, *lips,
        line("door_line", [rrect("mid", .30, .15, .045, 0, .2, DARK), rrect("waist", .40, .07, .025, 0, .2, DARK)])])
    ring = slab("surround", .84, .59, .025, .06, .12, HULL, bev=.008, k=.005, extra=[cut("band_cut", .74, .51, 0, .097, k=.005)])
    return ("Finger-slot access panel, mounts flat on a hull (back z=0). Family frame with a double gap ring round a flush eight-sided door "
            "that is pulled out by four finger slots, each with a rounded grip lip cast over its outer edge.",
            layers([frame(.855, .605, .127, across=None), ring, door], [], [corner_bolts()]))


def panel_access_split():
    doors = [("tall", .205, 0, .37, .57), ("small_top", -.205, .147, .39, .276), ("small_low", -.205, -.147, .39, .276)]
    fr = slab("frame", .98, .735, 0, .06, .06, HULL, bev=.018, extra=[cut("open_"+n, w+.018, h+.018, .028, .04, at=(x, y, 0)) for n, x, y, w, h in doors])
    tall = slab("door_tall", .37, .57, .024, .061, .035, HULL_L, bev=.008, k=.005, at=(.205, 0, 0), extra=[
        box("pull_well", [-.11, 0, .07], [.09, .20, .05], HULL_D, round=.3, mode="sub", blend=.003),
        line("tall_line", [box("low", [.13, -.30, .1], [.24, .28, .2], DARK, round=.2), box("step", [.17, -.30, .1], [.16, .34, .2], DARK, round=.25)])])
    small = [slab("door_"+n, w, h, .024, .061, .035, HULL_L, bev=.008, k=.005, at=(x, y, 0),
                  extra=[cyl("lock_dish", [.12, 0, .075], .043, .05, HULL_D, axis="z", mode="sub", blend=.003)]) for n, x, y, w, h in doors[1:]]
    screws = [grp("screws_tall", [bolt("s", [.13, .23, .061], r=.015, mirror="xy")], at=[.205, 0, 0])]
    fit = [grp(f"fittings_{i}", [cyl("knuckle", [-.198, .065, .064], .016, .055, STEEL, round=.3),
                                 cyl("knuckle_b", [-.198, -.065, .064], .016, .055, STEEL, round=.3),
                                 cap("lock", .12, 0, .045, .068, .027, STEEL, round=.25),
                                 box("lock_slot", [.12, 0, .07], [.012, .042, .016], DARK, mode="sub", blend=.003)], at=[-.205, y, 0]) for i, y in enumerate((.147, -.147))]
    bar = [box("pull", [.095, 0, .066], [.03, .16, .026], ACCENT, round=.2)]
    return ("Three-door service panel, mounts flat on a hull (back z=0). One cast family frame with three openings: a tall door on the right with "
            "four screws and a pull in a sunk well, two small doors on the left, each on two hinge knuckles with its own slotted lock.",
            layers([fr, tall, *small], [], fit + screws + [corner_bolts()], bar))


if __name__ == "__main__":
    types = {f.__name__: f for f in (latch_hatch_small, panel_access_clamped, panel_access_flush, panel_access_handles, panel_access_hinged,
                                     panel_access_quarter_turn, panel_access_recessed, panel_access_slots, panel_access_split)}
    for t in sys.argv[1:] or types:
        d = DIR / t / "candidates"
        num = max([int(p.stem[1:]) for p in d.glob("c*.json")], default=0) + 1
        about, ls = types[t]()
        json.dump(clean({"about": about, "layers": ls}), open(d / f"c{num:02}.json", "w"), indent=1)
        print(t, f"c{num:02}")
