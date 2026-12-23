"""Fantasy batch FA10: battlements, turret, hoarding, quatrefoil parapet.  python tools/designs/fa_10.py [id ...]"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT/"tools"))
from fantasy_kit import *
from sdfkit import horn

DARK = "#3a372f"


def wall(n, y0, y1, seed, t=.5, z=0, W=3.0, proud=6, extra=(), **k):
    """Kit coursed stone between y0 and y1, centred on z; extra: cutters."""
    return grp(n, stone_wall(W, y1-y0, t, seed=seed, plinth=0, coping=0, proud=proud, y0=y0)+list(extra), at=[0, 0, z], **k)


def slit(n, at, h, depth, foot=True, **k):
    """Arrow slit: a narrow through cut with a splayed (chamfered) rim and a flared foot."""
    kids = [box("slot", [0, 0, 0], [.05, h, depth], DARK)]
    if foot: kids.append(box("foot", [0, -h/2+.02, 0], [.085, .085, depth], DARK, rotate=[0, 0, 45]))
    return grp(n, kids, at=at, mode="sub", blend=.03, chamfer=True, **k)


def merlon(n, w, t, h, seed=1, slot=False, at=(0, 0, 0), **k):
    """Merlon standing on `at`: two courses of blocks with staggered joints under an overhanging cap sloped to both faces."""
    c = .15
    body = [box("block", [0, h/2, 0], [w, h, t], STONE, round=.04),
            box("bed", [0, h*.5, t/2], [w+.1, .022, .045], JOINT, mode="sub", mirror="z"),
            box("bed_end", [w/2, h*.5, 0], [.045, .022, t+.1], JOINT, mode="sub"), box("bed_end2", [-w/2, h*.5, 0], [.045, .022, t+.1], JOINT, mode="sub"),
            box("head_hi", [w*.14, h*.75, t/2], [.022, h*.5, .045], JOINT, mode="sub", mirror="z"),
            box("head_lo", [-w*.18, h*.25, t/2], [.022, h*.5, .045], JOINT, mode="sub", mirror="z")]
    if slot: body.append(slit("slit", [0, h*.36, 0], h*.9, t+.2, foot=False))
    cap = [box("cap", [0, h+c/2, 0], [w+.07, c, t+.1], STONE_L, round=.05),
           box("slope", [0, h+c+.01, t/2+.06], [w+.3, .13, .2], STONE_L, mode="sub", rotate=[30, 0, 0], mirror="z"),
           box("cap_joint", [w*.07, h+c/2, 0], [.02, c+.1, t+.3], JOINT, mode="seam", blend=.014)]
    return grp(n, [grp("Body", body), grp("Cap", cap)], at=at, **k)


def sill(n, at, w, t, **k):
    """Sloped cap stone on the floor of a crenel."""
    return grp(n, [box("stone", [0, .035, 0], [w-.01, .07, t+.08], STONE_L, round=.1),
                   box("slope", [0, .08, t/2+.05], [w+.2, .07, .16], STONE_L, mode="sub", rotate=[28, 0, 0], mirror="z")], at=at, **k)


def merlons(y, z, t, n, pitch, w, h, slot=False):
    """n merlons at `pitch` with the crenel sills between them; half a crenel at each end so copies tile."""
    g = pitch-w
    return [merlon("Merlons", w, t, h, slot=slot, at=[0, y, z], repeat=lin(nx=n, sx=pitch)),
            sill("Sills", [0, y, z], g, t, repeat=lin(nx=n-1, sx=pitch)),
            grp("End_sills", [sill("half", [1.5-g/4, 0, 0], g/2, t)], at=[0, y, z], mirror="x")]


def course(n, y, h, zf, proj, W=3.0):
    """Moulded string course: a fillet over a bevelled stone, standing `proj` out from the face at zf."""
    d = proj+.12; zc = zf+proj-d/2
    return grp(n, [box("stone", [0, y+h/2, zc], [W, h, d], STONE_L, round=.08),
                   box("bevel", [0, y, zf+proj], [W+.2, h*.7, h*.7], STONE_L, mode="sub", rotate=[45, 0, 0]),
                   grp("joints", [box("j", [.19, y+h/2, zf+proj], [.022, h+.1, .06], JOINT)], repeat=lin(nx=4, sx=.72), mode="sub")])


def corbel(y0, step, w, zf, out, c=STONE):
    """Long three-step corbel on the face zf, its top step reaching zf+out."""
    k = []
    for i, f in enumerate((.36, .68, 1.0)):
        d = out*f+.08
        k.append(box(f"step{i}", [0, y0+step*(i+.5), zf-.08+d/2], [w-.02*(2-i), step+.02, d], [c, STONE, STONE_L][i], round=.22))
        k.append(box(f"nose{i}", [0, y0+step*i, zf+out*f], [w+.1, step*.55, step*.55], c, mode="sub", rotate=[45, 0, 0]))
    return grp("corbel", k)


def arch_row(n, pitch, cw, y0, step, zf, out, band, **k):
    """Round arches on three-step corbels along 3.0 m: corbels at every pitch (halves at the ends), radial joints."""
    bays = round(3.0/pitch); ys = y0+3*step; r = (pitch-cw)/2; top = ys+r+band; d = out+.08
    arch = [cyl("hole", [0, ys, zf], r, 2*d+.2, STONE_D, axis="z")]
    arch += [box(f"joint{a}", [(r+.04)*math.cos(math.radians(a)), ys+(r+.04)*math.sin(math.radians(a)), zf+out], [.02, .09, .06], JOINT, rotate=[0, 0, a-90]) for a in (38, 90, 142)]
    kids = [grp("Band", [box("band", [0, (ys+top)/2, zf-.08+d/2], [3.0, top-ys, d], STONE, round=0),
                         grp("arches", arch, repeat=lin(nx=bays, sx=pitch), mode="sub")]),
            grp("Corbels", [corbel(y0, step, cw, zf, out)], repeat=lin(nx=bays+1, sx=pitch)),
            box("ends", [0, (y0+top)/2, zf], [3.0, top-y0+.2, 4*d], STONE, mode="intersect")]
    return grp(n, kids, **k), top


def chip(n, at, s, rot=(20, 40, 30)):
    return box(n, at, [s, s*.8, s], STONE_D, mode="sub", rotate=list(rot))


def battlement_corbels():
    zf, step = .12, .17
    k = [wall("Lower_wall", 0, .74, 3, t=.37, z=-.065)]
    k.append(grp("Corbels", [corbel(.2, step, .22, zf, .29)], repeat=lin(nx=6, sx=.5)))
    k.append(course("String", .71, .13, zf, .36))
    k.append(wall("Parapet", .83, 1.47, 8, z=.15))
    k += merlons(1.47, .15, .5, 4, .75, .46, .36)
    k += [chip("chip_a", [-1.37, 1.98, .44], .13), chip("chip_b", [.61, 1.97, .43], .1, (35, 20, 45)), chip("chip_c", [.75, .84, .5], .1)]
    return ("Mass: kit wall below, parapet brought forward on six stepped block corbels and a string course; four capped merlons, half crenels at the ends so copies tile. A few chipped corners.",
            [L("Stone", k, .9)])


def battlement_machicolated():
    zf = .12
    arches, top = arch_row("Machicolations", .5, .17, 0, .2, zf, .3, .1)
    k = [wall("Lower_wall", 0, top, 5, t=.37, z=-.065), arches, course("String", top-.01, .12, zf, .36)]
    y = top+.1; ym = y+.56
    k.append(wall("Parapet", y, ym, 12, z=.17, extra=[slit("slits", [0, ym-.13, 0], .3, .8, repeat=lin(nx=3, sx=1.0))]))
    k += merlons(ym, .17, .5, 3, 1.0, .62, .42, slot=True)
    k += [chip("chip_a", [1.33, ym+.55, .46], .13), chip("chip_b", [-.31, ym+.54, .45], .1, (35, 20, 45))]
    return ("Mass: kit wall, a row of six round arches on long three-step corbels with radial joints, string course, parapet; three wide capped merlons with through arrow slits running down into the wall.",
            [L("Stone", k, .9)])


def parapet_corbelled():
    zc, step = .4, .1
    core = [wall("Core", 0, .7, 21, t=.8, proud=4)]
    arches, top = arch_row("Arches", .375, .13, .05, step, zc, .24, .07)
    zp = .55
    side = [arches, course("String", top-.01, .1, zc, .31),
            wall("Parapet", top+.08, top+.42, 23, t=.24, z=zp, proud=3)]
    side += merlons(top+.42, zp, .24, 5, .6, .34, .27)
    k = core+[grp("Sides", side, mirror="z")]
    # walk: flagstones between the parapets
    y = top+.09
    deck = [box("deck", [0, (.6+y)/2, 0], [3.0, y-.6, .98], STONE_D),
            grp("long", [box("j", [0, y, .15], [3.2, .05, .018], JOINT, mirror="z")], mode="sub"),
            grp("cross", [box("j", [0, y, 0], [.018, .05, .3], JOINT)], repeat=lin(nx=5, sx=.6), mode="sub"),
            grp("cross_side", [box("j", [.27, y, .31], [.018, .05, .31], JOINT, mirror="z")], repeat=lin(nx=5, sx=.6), mode="sub")]
    k.append(grp("Walk", deck))
    k += [chip("chip_a", [-1.03, top+.83, .69], .09), chip("chip_b", [.77, top+.82, -.69], .09, (35, 20, 45))]
    return ("Mass: walk-top core with flagstone deck; one side (small arches on short corbels, string course, parapet with five merlons) mirrored to the other. Tiles along x.",
            [L("Stone", k, .9)])


def turret_corner():
    X, R = .62, .6
    stone = []
    # battlement piece running into the turret
    bw = [wall("Wall", 0, 1.62, 31, W=2.3, proud=8), course("String", 1.58, .13, .25, .12, W=2.3), wall("Parapet", 1.7, 2.12, 32, W=2.3, proud=3)]
    bw += [merlon("Merlons", .46, .5, .34, at=[-.17, 2.12, 0], repeat=lin(nx=2, sx=.78)), sill("Sill", [-.17, 2.12, 0], .32, .5),
           sill("Sill_end", [.62, 2.12, 0], .32, .5)]
    stone.append(grp("Battlement", bw, at=[-.75, 0, 0]))
    # conical corbel foot: moulded rings
    foot = [lathe("tip", [X, .5, 0], [[0, -.14], [.11, -.08], [.14, .02], [.09, .1], [.2, .14]], STONE_D)]
    y = .62
    for i, (r, h) in enumerate([(.24, .17), (.37, .19), (.5, .2), (.63, .22)]):
        foot.append(cyl(f"ring{i}", [X, y+h/2, 0], r, h+.01, [STONE, STONE_D, STONE, STONE_L][i], round=.3)); y += h
    foot.append(cyl("moulding", [X, y+.08, 0], .7, .17, STONE_L, round=.35))
    y0 = y+.16; y1 = 3.3
    stone.append(grp("Foot", foot))
    # round body: coursed, staggered head joints
    n = 7; h = (y1-y0)/n
    body = [cyl("drum", [X, (y0+y1)/2, 0], R, y1-y0, STONE)]
    body.append(grp("beds", [grp("groove", [cyl("o", [0, 0, 0], R+.1, .022, JOINT), cyl("i", [0, 0, 0], R-.022, .1, JOINT, mode="sub")])], at=[X, (y0+y1)/2, 0], repeat=lin(ny=n-1, sy=h), mode="sub"))
    for p in (0, 1):
        m = (n+1-p)//2
        body.append(grp(f"heads{p}", [box("head", [0, 0, 0], [.022, h, .05], JOINT, repeat=rad(9, R))], at=[X, y0+h*(p+.5+(m-1)), 0], rotate=[0, 8+p*20, 0], repeat=lin(ny=m, sy=2*h), mode="sub"))
    for i, a in enumerate((-8, 58, 190)):
        body.append(grp(f"window{i}", [box("frame", [0, 0, R-.04], [.3, .5, .13], STONE_L, round=.08), box("sill", [0, -.27, R-.01], [.36, .08, .15], STONE_L, round=.15),
                                       box("hole", [0, -.02, R], [.15, .33, .4], DARK, mode="sub"),
                                       box("joint", [0, .2, R+.02], [.018, .12, .06], JOINT, mode="sub")], at=[X, 2.72, 0], rotate=[0, a, 0]))
    body.append(cyl("eave_ring", [X, y1, 0], R+.07, .12, STONE_L, round=.25))
    stone.append(grp("Turret", body))
    # cone roof: slate rings
    e, a = y1+.04, 1.2
    rr = lambda y: .84*(e+a-y)/a
    def cone(nm, p, q, r0, r1, c): return lathe(nm, [X, (p+q)/2, 0], [[r0, (p-q)/2], [r1, (q-p)/2]], c)
    tiles = [cone("core", e+.02, e+a, rr(e)-.07, .02, SLATE_D)]
    y, i = e, 0
    while y < e+a-.22:
        hh = .16; top = y+hh*1.25; Rr = rr(y)
        d = max(3, round(math.pi*Rr/.2))
        tiles.append(grp(f"ring{i}", [cone("ring", y, top, Rr, max(.02, rr(top)-.02), SLATE if i % 2 else SLATE_D),
                                      grp("gaps", [box("gap", [0, 0, 0], [2.4, hh*1.4, .016], "#3f464c")], at=[X, (y+top)/2, 0], repeat=rad(d, 0), rotate=[0, (i % 2)*90/d+3*i, 0], mode="sub")])); y += hh; i += 1
    tiles.append(cone("cap", y, e+a+.04, rr(y)+.02, .025, SLATE_D))
    t = e+a
    iron = [lathe("cap_iron", [X, t, 0], [[.13, -.16], [.07, -.02], [.035, .08]], IRON), ball("knop", [X, t+.11, 0], .11, IRON_L),
            lathe("spike", [X, t+.29, 0], [[.03, -.16], [.022, 0], [0, .18]], IRON)]
    stone += [chip("chip_a", [-1.55, 2.6, .3], .12)]
    return ("Mass: short battlement running into a round turret. Turret: stacked corbel rings to a point, coursed drum with staggered joints and three framed windows, slate cone in rings, iron finial.",
            [L("Stone", stone, .9), L("Tile", tiles), L("Metal", iron, .4, 1)])


def hoarding_timber():
    ZF, ZB = .98, .08; DY = .86; RY, TOP = 1.66, 2.56
    xs = [-1.43, -.48, .48, 1.43]; bay = .953; pw = .13
    post = lambda n, z, c=OAK: grp(n, [box("post", [0, (DY+TOP)/2, z], [pw, TOP-DY, pw], c, round=.08)], repeat=lin(nx=4, sx=bay))
    wood = [post("Front_posts", ZF), post("Back_posts", ZB)]
    wood.append(box("back_top", [0, TOP+.4, .06], [3.0, .13, .12], OAK_D))
    wood.append(grp("back_stubs", [box("s", [0, TOP+.2, .06], [pw, .4, .11], OAK)], repeat=lin(nx=4, sx=bay)))
    # floor: planks on joists, front and back sill beams
    wood.append(grp("Floor", [box("boards", [0, DY+.02, .54], [3.0, .08, .98], PLANK),
                              grp("gaps", [box("g", [0, DY+.06, .54], [.014, .05, 1.1], OAK_D)], repeat=lin(nx=12, sx=.24), mode="sub")]))
    wood.append(box("sill_front", [0, DY-.02, ZF+.02], [3.0, .16, .17], OAK_D, round=.08))
    wood.append(box("sill_back", [0, DY-.02, .07], [3.0, .16, .14], OAK_D))
    # brackets: wall post, joist with a proud end, curved brace
    R = .70
    br = [box("wall_post", [0, .4, .065], [.14, .8, .13], OAK, round=.08), box("joist", [0, DY-.15, .6], [.14, .14, 1.2], OAK_L, round=.08),
          grp("brace", [horn("curve", [0, 0, 0], R, .12, .12, 92, 178, .1, OAK)], at=[0, DY-.2-R+.06, .1+R-.04], rotate=[0, -90, 0]),
          box("foot", [0, .05, .09], [.17, .1, .18], OAK_D, round=.1), cyl("peg", [.075, .74, .075], .025, .04, IRON, axis="x")]
    wood.append(grp("Brackets", br, repeat=lin(nx=4, sx=bay)))
    # front parapet frame: rail and X braces
    wood.append(box("rail", [0, RY, ZF+.01], [3.0, .11, .15], OAK_L, round=.1))
    ph = RY-DY-.1; pwid = bay-pw; ang = math.degrees(math.atan2(ph, pwid)); dl = math.hypot(ph, pwid)
    wood.append(grp("Crosses", [box("a", [0, (RY+DY)/2+.01, ZF+.005], [dl, .07, .07], OAK, rotate=[0, 0, ang]),
                                box("b", [0, (RY+DY)/2+.01, ZF+.015], [dl, .07, .07], OAK, rotate=[0, 0, -ang])], repeat=lin(nx=3, sx=bay)))
    # open arches: curved braces in every bay, one side mirrored
    a = .38; hx = bay/2-pw/2
    wood.append(grp("Arches", [grp("half", [horn("curve", [-hx+a, TOP-.1-a, ZF], a+.04, .09, .09, 90, 180, .08, OAK)])], repeat=lin(nx=3, sx=bay)))
    wood.append(grp("Arches_r", [horn("curve", [hx-a, TOP-.1-a, ZF], a+.04, .09, .09, 0, 90, .08, OAK)], repeat=lin(nx=3, sx=bay)))
    wood.append(box("head_beam", [0, TOP-.05, ZF], [3.0, .14, .16], OAK_D, round=.06))
    # end frames
    d = ZF-ZB-pw; ea = math.degrees(math.atan2(ph, d)); el = math.hypot(ph, d)
    end = [box("rail", [1.43, RY, .53], [.11, .1, .96], OAK_L), box("head", [1.43, TOP-.05, .53], [.12, .13, .96], OAK_D),
           box("a", [1.44, (RY+DY)/2+.01, .53], [.06, .07, el], OAK, rotate=[ea, 0, 0]), box("b", [1.45, (RY+DY)/2+.01, .53], [.06, .07, el], OAK, rotate=[-ea, 0, 0])]
    wood.append(grp("Ends", end, mirror="x"))
    # lean-to roof: rafters, wall plate, slates
    D, H = 1.25, .62; EY = TOP+.02-H*(D-ZF)/D; sa = math.degrees(math.atan2(H, D))
    wood.append(grp("Rafters", [box("r", [0, EY+H/2-.09, D/2], [.09, .1, math.hypot(D, H)-.04], OAK, rotate=[sa, 0, 0])], repeat=lin(nx=4, sx=bay)))
    wood.append(box("ridge_board", [0, EY+H+.03, .07], [3.0, .1, .14], OAK_L, round=.15))
    tiles = [tiled_slope("Roof", 3.0, D, H, row=.17, tile=.23, t=.035, seed=6, mirror=None, at=(0, EY, 0))]
    rows = tiles[0]["children"][0]["children"]; rows.pop(0)
    wood.append(grp("Roof_boards", [box("boards", [0, -.035, math.hypot(D, H)/2], [2.98, .04, math.hypot(D, H)-.03], OAK_D)], at=[0, EY+H, 0], rotate=[sa, 0, 0]))
    rows[4]["children"].append(box("missing", [.8, .025, 4.5*math.hypot(D, H)/8], [.21, .1, .17], OAK_D, mode="sub"))
    # infill panels behind the crosses
    plaster = [grp("Panels", [box("p", [0, (RY+DY)/2, ZF-.035], [pwid+.04, ph+.06, .04], PLASTER)], repeat=lin(nx=3, sx=bay)),
               grp("End_panels", [box("p", [1.4, (RY+DY)/2, .53], [.04, ph+.06, d+.04], PLASTER)], mirror="x")]
    return ("Wall-hung gallery, back on z=0: four brackets with curved braces, plank floor, framed posts, rail and crossed panels, curved-brace arches, lean-to kit slate roof.",
            [L("Wood", wood), L("Plaster", plaster), L("Tile", tiles)])


def parapet_quatrefoil():
    y0, y1 = .24, .96; yc = (y0+y1)/2; T = .16; px = .94; pitch = .54
    four = lambda nm, r, depth, c, o=.08, **k: grp(nm, [cyl("l", [-o, 0, 0], r, depth, c, axis="z"), cyl("r", [o, 0, 0], r, depth, c, axis="z"),
                                                      cyl("t", [0, o, 0], r, depth, c, axis="z"), cyl("b", [0, -o, 0], r, depth, c, axis="z")], **k)
    R = .265
    panel = [box("slab", [0, yc, 0], [1.66, y1-y0+.06, T], STONE),
             grp("sunk", [box("s", [0, yc, T/2], [.5, y1-y0-.1, .07], STONE_D, mirror="z")], repeat=lin(nx=3, sx=pitch), mode="sub"),
             grp("rings", [grp("ring", [cyl("o", [0, 0, 0], R, T+.04, STONE_L, axis="z", round=.1), cyl("i", [0, 0, 0], R-.04, T+.2, STONE_D, axis="z", mode="sub")]),
                           grp("web", [cyl("o", [0, 0, 0], R-.02, T-.07, STONE_D, axis="z")])], at=[0, yc, 0], repeat=lin(nx=3, sx=pitch)),
             four("lips", .118, T+.03, STONE_L, at=[0, yc, 0], repeat=lin(nx=3, sx=pitch)),
             four("holes", .086, T+.3, STONE_D, at=[0, yc, 0], repeat=lin(nx=3, sx=pitch), mode="sub")]
    panel.append(grp("cores", [cyl("core", [0, yc, 0], .05, T+.3, STONE_D, axis="z")], repeat=lin(nx=3, sx=pitch), mode="sub"))
    stone = [grp("Panel", panel)]
    post = [box("shaft", [0, .59, 0], [.27, 1.06, .27], STONE),
            box("front", [0, .6, .135], [.13, .66, .06], STONE_D, mode="sub", mirror="z"), box("side", [.135, .6, 0], [.06, .66, .13], STONE_D, mode="sub"),
            box("base", [0, .12, 0], [.34, .24, .34], STONE_D, round=.06),
            box("neck", [0, 1.07, 0], [.31, .05, .31], STONE_L, round=.2), box("cap", [0, 1.16, 0], [.36, .11, .36], STONE_L, round=.1),
            box("crown", [0, 1.23, 0], [.28, .05, .28], STONE_L, round=.3)]
    stone.append(grp("Posts", [grp("post", post, at=[px, 0, 0])], mirror="x"))
    stone.append(grp("Base", [box("rail", [0, .11, 0], [1.66, .22, .28], STONE_D, round=.06), box("step", [0, .24, 0], [1.66, .06, .22], STONE, round=.2),
                              box("j", [-.24, .1, 0], [.02, .26, .4], JOINT, mode="seam", blend=.014), box("j2", [.47, .1, 0], [.02, .26, .4], JOINT, mode="seam", blend=.014)]))
    stone.append(grp("Top", [box("bed", [0, y1+.02, 0], [1.66, .06, .21], STONE, round=.2), box("rail", [0, 1.07, 0], [1.66, .11, .27], STONE_L, round=.18),
                             grp("j", [box("j", [0, 1.07, 0], [.018, .2, .4], JOINT)], repeat=lin(nx=3, sx=.5), mode="seam", blend=.014)]))
    stone += [chip("chip_a", [-1.11, 1.22, .17], .09), chip("chip_b", [.98, .23, .18], .07, (35, 20, 45)), chip("chip_c", [.3, 1.12, .14], .06)]
    return ("Mass: pierced panel between two panelled, capped end posts, moulded base and top rail. Each bay: sunk field, raised ring, raised four-lobed lip and a four-cylinder hole.",
            [L("Stone", stone, .9)])


ALL = [battlement_corbels, battlement_machicolated, parapet_corbelled, turret_corner, hoarding_timber, parapet_quatrefoil]
for f in ALL:
    if sys.argv[1:] and f.__name__ not in sys.argv[1:]: continue
    d = next(ROOT.glob(f"fantasy/architecture/*/{f.__name__}"))/"candidates"
    n = sorted(d.glob("c*.json")); p = n[-1] if n else d/"c01.json"       # this batch owns these folders: rewrite its own candidate
    about, layers = f(); json.dump({"about": about, "layers": layers}, open(p, "w"), indent=1)
    print(f.__name__, p.stem)
