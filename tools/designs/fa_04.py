"""Fantasy batch FA04: containers and the barrel rack.  python tools/designs/fa_04.py [id ...]"""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from fantasy_kit import *

ROOT = pathlib.Path(__file__).parent.parent.parent / "fantasy/props"


def spin(n, kids, y, count, r, turn=0, axis="y", **k):
    """`kids` repeated `count` times round the y axis at radius r (local +z outward)."""
    op = {x: k.pop(x) for x in ("mode", "blend") if x in k}     # must sit on the outermost group, or a cut adds instead
    g = grp(n, kids, at=[0, y, 0], repeat=rad(count, r, axis), **k)
    return grp(n + "_turn", [g], rotate=[0, turn, 0], **op) if turn else {**g, **op}


def barrel(h=1.0, rm=.40, re=.32, staves=18, rivets=8, foot=True):
    """A barrel centred on the origin, axis y: (wood, iron) shape lists. Put each in a group to place or lay it down."""
    R = lambda y: re + (rm - re) * (1 - (2 * y / h) ** 2)
    prof = lambda y0, y1, m, d=0: [[R(y0 + (y1 - y0) * i / m) + d, y0 + (y1 - y0) * i / m] for i in range(m + 1)]
    k = h
    body = grp("cask", [lathe("body", [0, 0, 0], prof(-h/2, h/2, 6), OAK_L),
                        spin("staves", [box("joint", [0, 0, 0], [.011*k, h+.1, .16*k], OAK_D)], 0, staves, rm-.02*k, mode="seam", blend=.009*k),
                        cyl("sink_top", [0, h/2, 0], re-.035*k, .09*k, OAK, mode="sub"), cyl("sink_foot", [0, -h/2, 0], re-.035*k, .09*k, OAK, mode="sub")])
    head = lambda n, s: grp(n, [cyl("head", [0, s*(h/2-.05*k), 0], re-.028*k, .028*k, PLANK),
                               grp("boards", [box("j", [0, s*(h/2-.036*k), 0], [.009*k, .02*k, 2*(re-.06*k)], OAK_D)], repeat=lin(nx=3, sx=re*.48), mode="seam", blend=.007*k)])
    bung = grp("bung", [cyl("collar", [0, 0, rm+.002], .045*k, .024*k, OAK_D, axis="z", round=.2), cyl("plug", [0, 0, rm+.016*k], .025*k, .03*k, PLANK, axis="z", round=.3)], rotate=[0, 10, 0])
    wood = [body, head("head_top", 1), *([head("head_foot", -1)] if foot else []), bung]
    if not foot: body["children"] = [c for c in body["children"] if c["name"] != "sink_foot"]
    iron = []
    for i, t in enumerate((-.435, -.25, .25, .435)):
        y, w = t*h, .058*k
        iron.append(grp(f"hoop{i}", [lathe("band", [0, y, 0], [[r, q - y] for r, q in prof(y-w/2, y+w/2, 2, .011*k)], IRON),
                                    cyl("bore", [0, y, 0], R(abs(y)+w/2)-.02*k, w+.02, IRON, mode="sub")]))
        if rivets: iron.append(spin(f"rivets{i}", [ball("rivet", [0, 0, 0], [.022*k]*3, IRON_L)], y, rivets, R(y)+.011*k, turn=12+i*7))
    return wood, iron


def placed(i, parts, at, turn=0, rot=None):
    """One barrel(): upright, turned by `turn`, or with `rot`."""
    r = rot or [0, turn, 0]
    return grp(f"barrel{i}_w", parts[0], at=at, rotate=r), grp(f"barrel{i}_i", parts[1], at=at, rotate=r)


def c_barrel():
    w, i = placed(0, barrel(), [0, .5, 0])
    return ("Mass: one bulging lathe. Cut: sunk heads, radial stave seams, board seams. Repeats: rivets round four hoops that follow the bulge. Added: bung.",
            [L("Wood", [w]), L("Metal", [i], .45, .8)])


def staved(h, r0, r1, t, staves, hoops, joint=.008):
    """Open tapered vessel standing on y = 0: wood body and floor, iron hoops with rivets."""
    R = lambda y: r0 + (r1-r0)*y/h
    wood = grp("vessel", [lathe("wall", [0, h/2, 0], [[r0, -h/2], [r1, h/2]], OAK_L),
                          lathe("hollow", [0, h/2+.06, 0], [[r0-t, -h/2], [r1-t+.006, h/2]], OAK, mode="sub"),
                          spin("staves", [box("j", [0, 0, 0], [joint, h+.2, .12], OAK_D)], h/2, staves, (r0+r1)/2, mode="seam", blend=joint*.9),
                          box("worn", [r1*.3, h, r1*.93], [.07, .035, .1], PLANK, mode="sub", rotate=[0, 18, 8]),
                          box("worn2", [-r1*.8, h, -r1*.55], [.09, .03, .1], PLANK, mode="sub", rotate=[0, -55, -10])])
    iron = []
    for i, y in enumerate(hoops):
        w = h*.11
        iron.append(grp(f"hoop{i}", [lathe("band", [0, y, 0], [[R(y-w/2)+.008, -w/2], [R(y+w/2)+.008, w/2]], IRON),
                                    cyl("bore", [0, y, 0], R(y)-t*.6, w+.02, IRON, mode="sub")]))
        iron.append(spin(f"rivets{i}", [ball("rivet", [0, 0, 0], [w*.34]*3, IRON_L)], y, 9, R(y)+.008, turn=14+i*9))
    return wood, iron


def c_bucket_wood():
    h, r0, r1 = .33, .15, .198
    wood, iron = staved(h, r0, r1, .028, 16, (.07, .248))
    ears = grp("ears", [box("ear", [r1-.014, h+.025, 0], [.032, .13, .085], OAK_L, round=.25),
                        cyl("eye", [r1-.014, h+.055, 0], .016, .1, OAK_D, axis="x", mode="sub")], mirror="x")
    y, a = h+.055, r1+.012
    bail = grp("bail", [cyl("o", [0, y, 0], a+.009, .018, IRON_L, axis="z"), cyl("i", [0, y, 0], a-.009, .1, IRON_L, axis="z", mode="sub"),
                        box("upper", [0, y+a/2+.02, 0], [a*2+.1, a+.04, .1], IRON_L, mode="intersect")])
    ends = grp("hooks", [cyl("pin", [a-.015, y, 0], .011, .06, IRON_L, axis="x", round=.3), ball("knob", [a+.014, y, 0], [.028]*3, IRON_L)], mirror="x")
    grip = grp("grip", [lathe("turned", [0, y+a, 0], [[.022, -.07], [.031, -.04], [.027, 0], [.031, .04], [.022, .07]], OAK_L, axis="x")])
    return ("Mass: tapered staved drum. Cut: hollow, stave seams, worn rim notches, ear holes. Mirrored ears and pins. Added: bent iron bail with turned grip, two riveted hoops.",
            [L("Wood", [wood, ears, grip]), L("Metal", [*iron, bail, ends], .45, .8)])


def c_tub_wood():
    h, r0, r1 = .42, .42, .48
    wood, iron = staved(h, r0, r1, .045, 26, (.085, .31), .012)
    ears = grp("handles", [box("stave", [r1-.028, h+.02, 0], [.056, .26, .14], OAK_L, round=.2),
                           cyl("hole", [r1-.028, h+.08, 0], .033, .2, OAK_D, axis="x", mode="sub")], mirror="x")
    return ("Mass: wide tapered staved drum. Cut: hollow, stave seams, worn rim, hand holes. Two tall handle staves mirrored, two riveted hoops.",
            [L("Wood", [wood, ears]), L("Metal", iron, .45, .8)])


def c_crate_braced():
    A, H = .80, .80
    core = grp("panels", [box("core", [0, H/2, 0], [A-.08, H-.04, A-.08], OAK_L),
                          box("plank_lines", [0, H/2, 0], [A+.2, .125, A+.2], OAK_D, mode="seam", blend=.009, repeat=lin(ny=3, sy=.25))])
    posts = box("post", [A/2-.045, H/2-.015, A/2-.045], [.09, H-.03, .09], PLANK, round=.08, mirror="xz")
    span = H-.22
    side = [box("rail_low", [0, -H/2+.06, 0], [A-.16, .10, .05], PLANK, round=.1), box("rail_top", [0, H/2-.10, 0], [A-.16, .10, .05], PLANK, round=.1),
            grp("brace", [box("diag", [0, 0, -.006], [.095, 1.0, .042], PLANK, rotate=[0, 0, -43]), box("clip", [0, -.02, 0], [A-.17, span, .2], PLANK, mode="intersect")])]
    sides = grp("sides", side, at=[0, H/2, 0], repeat=rad(4, A/2-.03))
    lid = grp("lid", [box("boards", [0, H-.02, 0], [A-.06, .05, A-.06], OAK_L),
                      box("board_lines", [0, H, 0], [.13, .1, A-.1], OAK_D, mode="seam", blend=.009, repeat=lin(nx=3, sx=.26))])
    rim = [box("lid_rail_z", [0, H, A/2-.045], [A-.01, .056, .09], PLANK, round=.1, mirror="z"),
           box("lid_rail_x", [A/2-.045, H, 0], [.09, .052, A-.18], PLANK, round=.1, mirror="x")]
    nails = [grp("post_nails", [ball("n", [A/2-.045, y, A/2+.001], [.028, .028, .018], IRON_L, mirror="xz") for y in (.07, H-.11)]),
             ball("lid_nail", [A/2-.045, H+.028, A/2-.045], [.03, .018, .03], IRON_L, mirror="xz")]
    return ("Mass: plank box. Repeats: one face frame (two rails, diagonal brace clipped) turned four times. Corner posts mirrored, framed boarded lid, nail heads.",
            [L("Wood", [core, posts, sides, lid, *rim]), L("Metal", nails, .45, .8)])


def c_barrels_pallet():
    T = .20; W, D = 1.62, 1.36
    pallet = [box("top_slat", [0, T-.025, 0], [W, .05, .17], PLANK, round=.08, repeat=lin(nz=6, sz=(D-.17)/5)),
              box("chip", [W/2, T-.025, .48], [.1, .1, .07], OAK_D, mode="sub", rotate=[0, 35, 0]),
              box("stringer", [0, T-.07, 0], [.15, .044, D], OAK, repeat=lin(nx=3, sx=(W-.15)/2)),
              box("block", [0, .072, 0], [.15, .075, .17], OAK_L, round=.08, repeat=lin(nx=3, nz=3, sx=(W-.15)/2, sz=(D-.17)/2)),
              box("foot_slat", [0, .022, 0], [W, .044, .17], OAK, round=.1, repeat=lin(nz=3, sz=(D-.17)/2))]
    nails = [ball("nail", [0, T, 0], [.026, .014, .026], IRON_L, repeat=lin(nx=3, nz=6, sx=(W-.15)/2, sz=(D-.17)/5))]
    b = barrel(.80, .275, .225, 16, 0, foot=False); lying = barrel(.80, .275, .225, 16, 0); wood, iron = list(pallet), list(nails)
    for n, (x, z, turn) in enumerate([(-.48, -.02, 25), (.0, -.36, -40), (-.08, .28, -5)]):
        w, i = placed(n, b, [x, T+.40, z], turn); wood.append(w); iron.append(i)
    w, i = placed(3, lying, [.47, T+.282, .12], rot=[90, 0, 0]); wood.append(w); iron.append(i)
    wood.append(grp("chocks", [box("chock", [.19, T+.035, .2], [.12, .09, .12], OAK_D, cone=.6, mirror="x")], at=[.47, 0, .12]))
    return ("Mass: slatted pallet (slats, stringers, blocks as repeats) and one barrel() used four times: three standing, one lying with its head to the front, chocked.",
            [L("Wood", wood), L("Metal", iron, .45, .8)])


def c_rack_barrels():
    W, D, H = 1.62, .66, 1.46; px, pz = W/2-.045, D/2-.045
    frame = [box("post", [px, H/2, pz], [.09, H, .09], OAK, round=.1, mirror="xz"),
             box("post_cap", [px, H, pz], [.12, .04, .12], OAK_D, round=.2, mirror="xz")]
    levels = (.19, .66, .98)
    for i, y in enumerate(levels):
        frame += [box(f"rail{i}", [0, y, pz], [W-.1, .085, .06], OAK_L, round=.1, mirror="z"),
                  box(f"side{i}", [px, y, 0], [.06, .07, D-.12], OAK, mirror="x")]
    # bottle slots: notched battens on the middle shelf
    frame.append(grp("slots", [box("batten", [0, .725, 0], [.05, .055, D-.04], OAK_L, round=.15),
                               box("stop", [0, .76, -.20], [.11, .045, .05], OAK_D, round=.2)], repeat=lin(nx=6, sx=.25)))
    b = barrel(.60, .205, .172, 14, 6)
    tap = grp("tap", [cyl("spout", [0, -.095, .29], .022, .09, BRASS, axis="z", round=.2), cyl("nose", [0, -.12, .325], .017, .06, BRASS, round=.3),
                      cyl("stem", [0, -.06, .315], .008, .05, BRASS), box("key", [0, -.033, .315], [.07, .022, .022], BRASS, round=.4)])
    yc = (.232 + 1.022)/2 + .19     # rail tops + cask radius
    steps = lin(nx=3, ny=2, sx=.47, sy=1.022-.232)
    wood = grp("casks", b[0], at=[0, yc, 0], rotate=[90, 0, 0])
    iron = grp("hoops", b[1], at=[0, yc, 0], rotate=[90, 0, 0])
    return ("Mass: four posts and three shelf frames (mirrored). Repeats: one barrel() laid down, 3 x 2; notched battens make the bottle shelf; brass tap on each head.",
            [L("Wood", [*frame, grp("cask_rows", [wood], repeat=steps)]),
             L("Metal", [grp("hoop_rows", [iron], repeat=steps), grp("taps", [tap], at=[0, yc, 0], repeat=steps),
                         grp("bolts", [ball("bolt", [px, y, D/2], [.034, .034, .02], IRON_L, mirror="x") for y in levels])], .45, .8)])


def c_basket_lidded():
    H = .42; r0, r1 = .23, .29; R = lambda y: r0 + (r1-r0)*y/H
    wick, dark, pale = "#b08a52", "#6e5230", "#c4a066"
    n = 26; m = 15; y0 = .045; step = (H-.075)/m
    def row(nm, y, r, size, count, c, turn=0):     # radial repeat on the single shape: cheap to render
        return ball(nm, [0, y, 0], size, c, repeat=rad(count, r), **({"rotate": [0, turn, 0]} if turn else {}))
    core = lathe("core", [0, H/2, 0], [[r0-.03, -H/2], [r1-.03, H/2]], dark)
    rows = [row(f"row{i}", y0+step*(i+.5), R(y0+step*(i+.5))-.011, [2*math.pi*R(y0+step*(i+.5))/n*1.04, step*1.08, .022], n,
                wick if i % 4 else pale, (i % 2)*180/n) for i in range(m)]
    # a repeat on a shape costs two copies per sample, a group repeat costs every copy: so no groups here (stakes in steps up the taper)
    stakes = [row(f"stake{i}", .02+seg*(i+.5), R(.02+seg*(i+.5))-.009, [.017, seg+.02, .017], n, "#8a6a3c", 180/n) for seg in [(H-.04)/5] for i in range(5)]
    def braid(nm, y, r, t, count, c, c2):     # long strands leaning into each other, up then down: a plait
        l = 2*math.pi*r/count
        return [grp(f"{nm}{i}", [ball("strand", [0, 0, 0], [l*2.0, t*1.05, t*1.0], (c, c2)[i], rotate=[0, 0, (24, -24)[i]])], at=[0, y, 0],
                    rotate=[0, i*180/count, 0], repeat=rad(count, r+(i-.5)*t*.25)) for i in (0, 1)]
    foot = braid("foot_braid", .034, r0-.006, .032, 22, wick, dark)
    rim = braid("rim_braid", H-.008, r1-.004, .038, 24, pale, wick)
    top = H+.058
    lid = [lathe("lid_disc", [0, H+.04, 0], [[r1-.01, -.03], [r1-.03, .012], [.12, .02], [0, .022]], dark),
           *braid("lid_edge", H+.047, r1-.008, .028, 30, wick, pale),
           box("spoke", [0, top+.005, 0], [.014, .014, .23], "#8a6a3c", repeat=rad(13, .135))]
    for i, r in enumerate((.228, .184, .140, .096, .052)):
        k = 26 if r > .12 else 13
        lid.append(row(f"ring{i}", top, r, [2*math.pi*r/k*1.02, .022, .043], k, wick if i % 2 else pale, (i % 2)*180/k))
    lid.append(ball("button", [0, top+.006, 0], [.06, .024, .06], pale))
    a = .085
    loop = grp("loop", [spin("twist", [ball("lobe", [0, 0, 0], [.034, .05, .042], pale, rotate=[0, 0, 40])], 0, 20, a, axis="z"),
                        box("upper", [0, .1, 0], [.3, .2, .2], pale, mode="intersect")], at=[0, top, 0])
    return ("Mass: dark tapered drum. Repeats: fifteen rows of thin flat strands (radial repeats), shifted half a step so they pass over and under the stakes; "
            "thick braided foot, rim and lid edge; flat woven lid on radial stakes; twisted loop.",
            [L("Wood", [core, *stakes, *rows, *foot, *rim, *lid, loop], .85)])


def c_sack_tied():
    cloth, fold = "#c2a878", "#a68d62"
    N = .60                     # height of the tie
    body = grp("bag", [lathe("mass", [0, .30, 0], [[.235, -.30], [.285, -.23], [.265, -.08], [.235, .06], [.185, .17], [.09, .26], [.055, .31]], cloth),
                       ball("slump", [.07, .14, .05], [.46, .30, .40], cloth, blend=.07),
                       ball("belly", [-.06, .25, -.03], [.44, .40, .40], cloth, blend=.08),
                       *[ball(f"corner{i}", [x, .045, z], [.17, .10, .15], cloth, blend=.06) for i, (x, z) in enumerate([(.24, .12), (-.26, .07), (.18, -.19), (-.17, -.18)])],
                       ball("crease_a", [.10, .27, .25], [.035, .28, .09], cloth, mode="sub", blend=.03, rotate=[-12, 0, 24]),
                       ball("crease_b", [-.17, .12, .235], [.22, .028, .09], cloth, mode="sub", blend=.025, rotate=[0, -34, -18]),
                       ball("crease_c", [-.26, .24, -.02], [.07, .24, .03], cloth, mode="sub", blend=.025, rotate=[0, 0, -16]),
                       spin("neck_folds", [ball("groove", [0, 0, 0], [.028, .20, .055], cloth, rotate=[-38, 0, 0])], N-.075, 9, .115, turn=11, mode="sub", blend=.022),
                       spin("short_folds", [ball("groove", [0, 0, 0], [.02, .10, .035], cloth, rotate=[-30, 0, 0])], N-.04, 9, .082, turn=31, mode="sub", blend=.012),
                       box("floor", [0, .5, 0], [1.2, 1.0, 1.2], cloth, mode="intersect"),
                       box("side_seam", [0, .3, -.5], [1.0, .8, 1.0], fold, mode="seam", blend=.007)])
    ruffle = grp("ruffle", [lathe("flare", [0, N+.075, 0], [[.052, -.09], [.062, -.04], [.105, .03], [.135, .085]], cloth),
                            lathe("mouth", [0, N+.115, 0], [[.02, -.08], [.07, -.02], [.118, .05]], fold, mode="sub"),
                            spin("pleats", [ball("pleat", [0, 0, 0], [.036, .19, .055], cloth, rotate=[34, 0, 0])], N+.085, 7, .13, turn=8, mode="sub", blend=.016),
                            spin("scallops", [ball("bite", [0, 0, 0], [.07, .06, .1], fold)], N+.175, 6, .12, turn=34, mode="sub", blend=.012)], rotate=[0, 0, 0])
    cord = [ring("turn_a", N-.022, N+.002, .074, .045, ROPE, round=.5), ring("turn_b", N+.004, N+.028, .072, .045, ROPE, round=.5),
            ball("knot", [.03, N, .07], [.04, .04, .035], ROPE),
            S("cylinder", "end_a", [.055, N-.065, .105], [.02, .145, .02], ROPE, rotate=[-30, 0, 22], round=.6),
            S("cylinder", "end_b", [.02, N-.05, .10], [.02, .11, .02], ROPE, rotate=[-34, 0, -10], round=.6)]
    return ("Mass: one slumped blended cloth mass with ground corners. Cut: radiating folds under the tie (two lengths), creases, side seam. Flared pleated mouth, two turns of cord with loose ends.",
            [L("Cloth", [body, ruffle], .95), L("Leather", cord, .9)])


TYPES = {"barrel": "containers", "bucket_wood": "containers", "tub_wood": "containers", "crate_braced": "containers",
         "barrels_pallet": "containers", "rack_barrels": "storage", "basket_lidded": "containers", "sack_tied": "containers"}

if __name__ == "__main__":
    for t in sys.argv[1:] or TYPES:
        d = ROOT / TYPES[t] / t / "candidates"
        num = max([int(p.stem[1:]) for p in d.glob("c*.json")], default=0) + 1
        about, layers = globals()["c_" + t]()
        json.dump({"about": about, "layers": layers}, open(d / f"c{num:02}.json", "w"), indent=1)
        print(t, f"c{num:02}")
