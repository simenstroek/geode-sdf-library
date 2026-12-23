"""Fantasy batch FA23: iron fence and gate, two balconies, lamp post, hanging sign, signpost.  python tools/designs/fa_23.py [id ...]"""
import json, math, random, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT/"tools"))
from sdfkit import *
from fantasy_kit import *

GLASS = "#f2c46a"
def M(s): return L("Metal", s, .4, 1)
def around(n, kids, count, turn=0, at=(0, 0, 0)):
    return grp(n, [grp(n+"_ring", kids, repeat=rad(count, 0))], at=at, rotate=[0, turn, 0])
def side(n, kids, at=(0, 0, 0), **k):
    """Draw in x-y (x = out from the wall); it lands in z-y."""
    return grp(n, kids, at=at, rotate=[0, -90, 0], **k)
def cscroll(n, at, R, t, turn, depth, c=IRON, flip=False):
    """Wrought C-scroll in x-y: three quarters of a ring with a ball on each end. turn rotates it; the gap starts in the first quadrant."""
    m = R-t/2
    return grp(n, [grp("ring", [cyl("o", [0, 0, 0], R, depth, c, axis="z", round=.15), cyl("i", [0, 0, 0], R-t, depth+.1, c, axis="z", mode="sub"),
                                box("gap", [R*.75, R*.75, 0], [R*1.5, R*1.5, depth+.1], c, mode="sub")]),
                   ball("end_a", [m, 0, 0], [t*1.7, t*1.7, depth*1.25], IRON_L), ball("end_b", [0, m, 0], [t*1.7, t*1.7, depth*1.25], IRON_L)],
               at=at, rotate=[0, 180 if flip else 0, turn])
def spear(n, at, r, h, c=IRON_L):
    """Spearhead finial standing on `at`: collar, leaf-shaped blade, point."""
    return lathe(n, [at[0], at[1]+h/2, at[2]], [[r*.7, -h/2], [r*.7, -h*.36], [r*.35, -h*.3], [r, -h*.1], [r*.55, h*.18], [0, h/2]], c)


# ---------------- fence and gate
def pier(n, x, h, w, seed, chip):
    """Block pier standing at x: footing, coursed shaft with cut joints and a few proud blocks, capstone with a low pyramid."""
    r = random.Random(seed); b = .24; m = round((h-b)/.25); s = (h-b)/m
    k = [box("shaft", [0, (b+h)/2, 0], [w-.05, h-b, w-.05], STONE)]
    for i in range(m):
        y = b+i*s+s/2; o = .08 if i % 2 else -.08
        # one block a course stands proud, so the corners are uneven
        k.append(box(f"block{i}", [r.choice([-1, 1])*w*.2, y, r.choice([-1, 1])*w*.2], [w*.62, s-.02, w*.62], r.choice([STONE, STONE_L, STONE_D]), round=.18))
        k.append(box(f"head{i}", [o, y, 0], [.016, s, w+.3], JOINT, mode="seam", blend=.016))
        k.append(box(f"head_s{i}", [0, y, -o], [w+.3, s, .016], JOINT, mode="seam", blend=.016))
    k.append(grp("beds", [box("bed", [0, 0, 0], [w+.3, .016, w+.3], JOINT)], at=[0, b+(h-b)/2, 0], repeat=lin(ny=m-1, sy=s), mode="seam", blend=.018))
    k += [box("footing", [0, b/2, 0], [w+.06, b, w+.06], STONE_D, round=.1),
          box("cap", [0, h+.06, 0], [w+.09, .12, w+.09], STONE_L, round=.12), box("cap_top", [0, h+.17, 0], [w-.03, .1, w-.03], STONE_L, cone=.55),
          box("chip", chip, [.09, .09, .09], STONE_L, rotate=[35, 45, 20], mode="sub")]
    return grp(n, k, at=[x, 0, 0])

def fence_iron_stone():
    w, h = .45, 1.5
    half = pier("pier", 1.5, h, w, 3, [-.24, h+.11, .25])
    stone = [grp("Piers", [half, box("module_end", [.75, 1.5, 0], [1.5, 4, 1], STONE, mode="intersect")], mirror="x"),
             grp("Wall", [box("body", [0, .15, 0], [2.6, .3, .28], STONE), box("coping", [0, .36, 0], [2.6, .12, .36], STONE_L, round=.2),
                          grp("heads", [box("j", [0, .14, 0], [.016, .26, .5], JOINT)], repeat=lin(nx=5, sx=.5), mode="seam", blend=.016),
                          grp("cop_heads", [box("j", [0, .37, 0], [.016, .16, .6], JOINT)], at=[.2, 0, 0], repeat=lin(nx=3, sx=.8), mode="seam", blend=.016),
                          box("chip", [.55, .42, .18], [.09, .09, .09], STONE_L, rotate=[35, 45, 20], mode="sub")])]
    n, s = 13, .19
    iron = [grp("bars", [box("bar", [0, .97, 0], [.03, 1.12, .03], IRON, round=.2), spear("spear", [0, 1.52, 0], .038, .17)], repeat=lin(nx=n, sx=s)),
            box("rail_low", [0, .56, 0], [2.58, .045, .045], IRON), box("rail_high", [0, 1.36, 0], [2.58, .045, .045], IRON), box("rail_mid", [0, 1.22, 0], [2.58, .03, .036], IRON),
            grp("knots", [box("knot", [0, 1.36, 0], [.05, .066, .062], IRON_L, round=.3), box("knot_low", [0, .56, 0], [.05, .066, .062], IRON_L, round=.3)], repeat=lin(nx=n, sx=s)),
            grp("finials", [lathe("finial", [1.5, h+.36, 0], [[.07, -.15], [.075, -.12], [.035, -.09], [.04, -.04], [.095, -.01], [0, .19]], IRON_L),
                            box("finial_end", [.75, h+.4, 0], [1.5, 1, 1], IRON, mode="intersect")], mirror="x")]
    return ("Mass: two half block piers (whole where modules meet) and a low coped wall. Cut: seam joints, chipped corners. Repeats: bar with spearhead, rail knots. Mirror: pier. Tiles at 3.0.",
            [L("Stone", stone, .9), M(iron)])

def gate_graveyard():
    h = 1.95; px = 1.45
    stone = [pier("Pier_left", -px, h, .46, 5, [.25, h+.11, .25]), pier("Pier_right", px, h, .46, 9, [-.08, 1.0, .25])]
    R, yc = 1.69, .72                                    # top rail: arc rising to the middle
    arc = lambda x, Rr=R: yc+math.sqrt(Rr*Rr-x*x)
    xs = [.17+.165*i for i in range(6)]
    band = lambda nm, ro, ri, c: grp(nm, [cyl("o", [0, yc, 0], ro, .05, c, axis="z"), cyl("i", [0, yc, 0], ri, .2, c, axis="z", mode="sub"), box("clip", [.62, 2.1, 0], [1.2, 1.2, .3], c, mode="intersect")])
    under = lambda nm, kids, rr: grp(nm, kids+[cyl("under", [0, yc, 0], rr, .5, IRON, axis="z", mode="intersect")])
    leaf = [under("bars", [grp("row", [box("bar", [0, 1.32, 0], [.03, 2.44, .03], IRON, round=.2)], at=[(xs[0]+xs[-1])/2, 0, 0], repeat=lin(nx=6, sx=.165))], R),
            box("stile", [.04, 1.26, 0], [.05, 2.34, .055], IRON, round=.1), box("hinge_stile", [1.205, 1.04, 0], [.055, 1.96, .055], IRON, round=.1),
            band("arch", R+.025, R-.035, IRON), band("arch_low", R-.19, R-.225, IRON),
            *[box(f"rail{i}", [.62, y, 0], [1.19, t, .045], IRON) for i, (y, t) in enumerate([(.16, .06), (.34, .035), (.95, .045), (1.2, .045)])],
            grp("rings", [cyl("o", [0, 0, 0], .085, .026, IRON_L, axis="z"), cyl("i", [0, 0, 0], .055, .1, IRON_L, axis="z", mode="sub")], at=[0, 1.075, 0]),
            ]
    ringrow = leaf.pop(); ringrow["at"] = [0, 0, 0]
    leaf.append(grp("ring_row", [ringrow], at=[.62, 1.075, 0], repeat=lin(nx=6, sx=.185)))
    leaf += [spear(f"spike{i}", [x, arc(x)-.01, 0], .04, .2 if i % 2 else .25) for i, x in enumerate(xs)]
    leaf += [cscroll("scroll_in", [.19, 1.99, 0], .09, .026, 180, .026), cscroll("scroll_out", [.98, 1.62, 0], .09, .026, 0, .026, flip=True),
             grp("hinges", [box("strap", [1.225, 0, 0], [.09, .08, .085], IRON_L, round=.2)], at=[0, 1.05, 0], repeat=lin(ny=2, sy=1.3))]
    iron = [grp("Leaves", leaf, mirror="x"),
            box("lock", [.045, 1.075, 0], [.17, .22, .075], IRON_L, round=.2), grp("pull", [cyl("o", [0, 0, 0], .06, .02, BRASS, axis="z"), cyl("i", [0, 0, 0], .042, .1, BRASS, axis="z", mode="sub")], at=[.06, 1.0, .048]),
            spear("crown", [0, arc(0)-.03, 0], .075, .4), ball("crown_knop", [0, arc(0), 0], [.12, .09, .1], IRON_L)]
    return ("Mass: two block piers, two arched iron leaves. Cut: stone joints, arch bands as cut rings. Repeats: bars clipped under the arc, ring frieze. Mirror: leaf. Added: spears, C-scrolls, lock, central spike.",
            [L("Stone", stone, .9), M(iron)])


# ---------------- balconies
def lancet_panel(n, length, bays):
    """Railing side in x-y, centred on x, floor at y = 0: rails, bars with feet, a pierced frieze of pointed arches."""
    s = length/bays; a = s/2-.014; R = a*2.1; ys = .68
    hole = grp("hole", [cyl("l", [a-R, ys, 0], R, .2, IRON, axis="z"), cyl("r", [R-a, ys, 0], R, .2, IRON, axis="z", mode="intersect"), box("up", [0, ys+.2, 0], [s, .4, .3], IRON, mode="intersect")])
    return grp(n, [grp("frieze", [box("plate", [0, (ys+.9)/2, 0], [length, .9-ys, .026], IRON),
                                  grp("holes", [hole], repeat=lin(nx=bays, sx=s), mode="sub"),
                                  grp("eyes", [cyl("eye", [0, .835, 0], .032, .2, IRON, axis="z")], repeat=lin(nx=bays-1, sx=s), mode="sub")]),
                   grp("bars", [box("bar", [0, .36, 0], [.028, .66, .028], IRON, round=.2), box("foot", [0, .085, 0], [.05, .05, .044], IRON_L, cone=.6), ball("bead", [0, .66, 0], [.048, .034, .044], IRON_L)], repeat=lin(nx=bays+1, sx=s)),
                   box("bottom", [0, .04, 0], [length, .045, .045], IRON), box("top", [0, .91, 0], [length, .04, .045], IRON), box("handrail", [0, .95, 0], [length+.03, .045, .075], IRON_L, round=.4)])

def balcony_iron():
    W, D, y = 2.2, 1.0, .68                              # slab underside at y
    top = y+.16
    stone = [box("bed_course", [0, y+.035, D/2-.03], [W-.1, .07, D-.06], STONE, round=.05),
             box("slab", [0, y+.115, D/2], [W, .09, D], STONE_L, round=.12),
             grp("joints", [box("j", [0, y+.14, D/2], [.014, .1, D+.2], JOINT)], repeat=lin(nx=4, sx=.45), mode="seam", blend=.012),
             box("joint_long", [0, y+.14, .52], [W+.2, .1, .014], JOINT, mode="seam", blend=.012),
             box("chip", [.8, top, D], [.09, .09, .09], STONE_L, rotate=[35, 45, 20], mode="sub")]
    brace = horn("brace", [.66, .1, 0], .59, .05, .04, 90, 180, .05, IRON, round=.2)
    bracket = [box("wall_bar", [.025, .37, 0], [.05, .7, .08], IRON, round=.1), box("arm", [.4, y-.025, 0], [.8, .05, .08], IRON, round=.1), brace,
               cscroll("scroll_big", [.205, .475, 0], .165, .042, 180, .05), cscroll("scroll_small", [.445, .575, 0], .075, .03, 90, .044),
               ball("tip", [.8, y-.03, 0], .085, IRON_L), ball("foot", [.05, .04, 0], [.1, .08, .09], IRON_L)]
    rail = [grp("front", [lancet_panel("panel", 2.08, 14)], at=[0, top, D-.06]),
            grp("sides", [side("turned", [lancet_panel("panel", .9, 6)], at=[1.04, top, .49])], mirror="x"),
            grp("corners", [box("post", [1.04, top+.5, D-.06], [.06, 1.0, .06], IRON, round=.15), ball("knob", [1.04, top+1.04, D-.06], .1, IRON_L),
                            box("wall_post", [1.04, top+.5, .03], [.06, 1.0, .06], IRON, round=.15), ball("wall_knob", [1.04, top+1.04, .04], .08, IRON_L)], mirror="x")]
    iron = rail + [grp("brackets", [side("bracket", bracket, at=[.78, 0, 0])], mirror="x")]
    return ("Mass: stone slab on a bed course. Added: two wrought brackets (quarter brace, two C-scrolls), railing on three sides. Cut: paving joints, pierced frieze of pointed arches. Mirror: brackets, sides.",
            [L("Stone", stone, .9), M(iron)])

def balcony_wood():
    W, D, y = 2.2, 1.0, .72                              # joist underside at y
    top = y+.2
    def baluster(x=0):
        return [box("foot_block", [x, .09, 0], [.095, .1, .095], OAK_L, round=.08), box("head_block", [x, .68, 0], [.09, .1, .09], OAK_L, round=.08),
                lathe("turned", [x, .385, 0], [[.028, -.25], [.042, -.22], [.026, -.19], [.052, -.09], [.043, 0], [.024, .12], [.022, .18], [.04, .21], [.03, .25]], OAK_L)]
    def run(n, length, count):
        return grp(n, [grp("balusters", baluster(), repeat=lin(nx=count, sx=length/(count+1))),
                       box("sill", [0, .025, 0], [length, .05, .11], OAK), box("handrail", [0, .765, 0], [length, .08, .13], OAK_L, round=.25)])
    wood = [box("deck", [0, top-.03, D/2], [W-.04, .06, D-.02], PLANK),
            grp("plank_gaps", [box("j", [0, top, D/2], [.014, .05, D+.1], OAK_D)], repeat=lin(nx=10, sx=.2), mode="seam", blend=.012),
            box("front_beam", [0, y+.08, D-.07], [W+.02, .15, .15], OAK, round=.1),
            grp("side_beams", [box("beam", [1.03, y+.08, D/2-.02], [.15, .15, D-.04], OAK, round=.1)], mirror="x"),
            box("back_beam", [0, y+.08, .05], [W-.1, .15, .1], OAK_D),
            grp("joist_ends", [box("end", [0, y+.045, D], [.09, .09, .09], OAK_D, round=.15)], repeat=lin(nx=5, sx=.4)),
            box("front_lip", [0, top-.02, D-.02], [W+.08, .045, .1], OAK_L, round=.2),
            grp("front", [run("rail", 1.96, 9)], at=[0, top, D-.085]),
            grp("sides", [side("turned", [run("rail", .84, 3)], at=[1.035, top, .5])], mirror="x"),
            grp("posts", [box("post", [1.035, top+.45, D-.085], [.13, .9, .13], OAK, round=.08), box("cap", [1.035, top+.93, D-.085], [.17, .07, .17], OAK_L, round=.15),
                          box("cap_top", [1.035, top+.99, D-.085], [.12, .06, .12], OAK_L, cone=.5),
                          box("back_post", [1.035, top+.45, .055], [.11, .9, .11], OAK, round=.08), box("back_cap", [1.035, top+.93, .08], [.15, .07, .16], OAK_L, round=.15),
                          box("check", [1.035, top+.5, D-.02], [.012, .4, .04], OAK_D, mode="sub")], mirror="x")]
    brk = [box("wall_post", [.065, .4, 0], [.13, .8, .13], OAK, round=.08), box("arm", [.39, y-.05, 0], [.68, .11, .11], OAK, round=.08),
           horn("brace", [.64, .09, 0], .57, .12, .09, 90, 180, .09, OAK_L, round=.15),
           cyl("eye", [.2, .53, 0], .075, .08, OAK_L, axis="z", round=.2), cyl("eye_cut", [.2, .53, 0], .035, .2, OAK_D, axis="z", mode="sub"),
           box("foot_cut", [.14, -.01, 0], [.09, .09, .3], OAK_D, rotate=[0, 0, 45], mode="sub")]
    wood.append(grp("brackets", [side("bracket", brk, at=[.86, 0, 0])], mirror="x"))
    iron = [studs("bolts", [0, y+.11, D+.006], 5, .46, r=.022)]
    return ("Mass: framed plank floor on beams. Added: square posts with caps, turned balusters between sill and handrail on three sides, two curved-braced brackets. Cut: plank seams, bracket eye. Mirror: sides.",
            [L("Wood", wood, .75), M(iron)])


# ---------------- street
def lamp_post():
    oct_ = lambda n, y, d, h, c: S("polygon", n, [0, y, 0], [d, h, d], c, points=8, round=.08)
    iron = [oct_("plinth", .06, .46, .12, IRON), oct_("plinth_step", .15, .37, .07, IRON_L),
            lathe("base", [0, .44, 0], [[.15, -.26], [.165, -.21], [.12, -.17], [.11, .02], [.09, .14], [.13, .19], [.09, .24], [.075, .26]], IRON),
            grp("panels", [around("four", [box("panel", [0, .34, .115], [.06, .24, .05], IRON_L, mode="add", round=.2)], 8)]),
            grp("shaft", [cyl("rod", [0, 1.62, 0], .065, 1.96, IRON), around("flutes", [cyl("flute", [0, 1.62, .072], .019, 1.7, IRON, mode="add")], 8)]),
            ]
    iron[-1] = grp("shaft", [cyl("rod", [0, 1.62, 0], .065, 1.96, IRON), grp("flutes", [around("eight", [cyl("flute", [0, 0, .068], .019, 1.7, IRON)], 8)], at=[0, 1.62, 0], mode="sub")])
    iron += [lathe("collar", [0, .73, 0], [[.08, -.05], [.1, -.02], [.07, .01], [.085, .05]], IRON_L),
             lathe("neck", [0, 2.66, 0], [[.065, -.07], [.095, -.04], [.055, -.01], [.052, .3], [.08, .33], [.05, .37]], IRON_L),
             cyl("upper", [0, 3.02, 0], .048, .2, IRON), spear("finial", [0, 3.1, 0], .075, .3),
             box("arm", [.36, 2.96, 0], [.72, .045, .045], IRON, round=.2), ball("arm_tip", [.73, 2.96, 0], .085, IRON_L),
             horn("brace", [.42, 2.54, 0], .41, .032, .026, 90, 180, .032, IRON, round=.2),
             cscroll("scroll", [.165, 2.815, 0], .122, .03, 180, .034), cscroll("scroll_tip", [.37, 2.885, 0], .056, .024, 90, .03),
             ball("brace_foot", [.04, 2.53, 0], .075, IRON_L)]
    # hexagonal lantern hanging at x = .56: tilted posts and panes, pitched six-sided cap
    lx, b, t, r0, r1 = .56, 2.3, 2.64, .11, .175
    H = t-b; rm = (r0+r1)/2; k = math.cos(math.radians(30)); lean = math.degrees(math.atan2(r1-r0, H)); plean = math.degrees(math.atan2((r1-r0)*k, H))
    posts = around("posts", [box("post", [0, (b+t)/2, rm], [.026, H/math.cos(math.radians(lean)), .026], IRON, rotate=[lean, 0, 0], round=.2)], 6)
    bars = around("bars", [box("glazing", [0, (b+t)/2, rm*k+.004], [.012, H, .012], IRON_L, rotate=[plean, 0, 0]), box("lintel", [0, t, r1*k], [r1+.02, .035, .032], IRON_L), box("sill", [0, b, r0*k], [r0+.02, .035, .032], IRON_L)], 6, 30)
    cap = grp("cap", [S("polygon", "hex", [0, t+.105, 0], [.44, .17, .44], IRON, points=6),
                      grp("slopes", [around("six", [box("cut", [0, t+.21, .19], [.5, .2, .34], IRON, rotate=[38, 0, 0])], 6, 30)], mode="sub")])
    lant = [posts, bars, cap, S("polygon", "eave", [0, t+.022, 0], [.47, .032, .47], IRON_L, points=6, round=.1),
            lathe("crown", [0, t+.21, 0], [[.075, -.035], [.04, 0], [.052, .025], [.02, .05]], IRON_L),
            S("polygon", "floor", [0, b-.02, 0], [2*r0+.04, .04, 2*r0+.04], IRON, points=6),
            lathe("drop", [0, b-.09, 0], [[0, -.06], [.025, -.035], [.015, -.01], [.08, .05]], IRON_L)]
    iron.append(grp("Lantern", lant, at=[lx, 0, 0]))
    iron += [grp("hang_ring", [cyl("o", [0, 0, 0], .05, .022, IRON_L, axis="z"), cyl("i", [0, 0, 0], .028, .1, IRON_L, axis="z", mode="sub")], at=[lx, 2.91, 0])]
    iron.append(cyl("hook", [lx, 2.875, 0], .014, .08, IRON))
    glass = around("panes", [box("pane", [0, (b+t)/2, rm*k-.008], [rm-.004, H, .014], GLASS, rotate=[plean, 0, 0])], 6, 30)
    return ("Mass: octagonal moulded foot and turned base. Cut: eight flutes, lantern cap slopes. Repeats: hex lantern posts, panes, rails. Added: scrolled bracket arm, spear finial, hanging ring.",
            [M(iron), L("Glass", [grp("Panes", [glass], at=[lx, 0, 0])], .1)])

def sign_hanging():
    px = -.62
    wood = [box("post", [px, 1.24, 0], [.17, 2.48, .17], OAK, round=.1), box("post_cap", [px, 2.53, 0], [.17, .1, .17], OAK_L, cone=.6),
            box("check", [px+.02, 1.0, .085], [.012, .7, .04], OAK_D, rotate=[0, 0, 1.5], mode="sub"), box("check2", [px-.03, 1.8, .085], [.012, .45, .03], OAK_D, rotate=[0, 0, -2], mode="sub"),
            box("chip", [px+.09, .9, .09], [.07, .12, .07], OAK_L, rotate=[20, 45, 0], mode="sub")]
    arm_y = 2.12
    bx, by = .17, 1.3                                    # board centre
    def shape(n, g, d, c):                               # board outline, grown by g
        return grp(n, [box("body", [0, 0, 0], [.82+2*g, .6+2*g, d], c), cyl("crown", [0, .2, 0], .2+g, d, c, axis="z"), cyl("belly", [0, -.17, 0], .22+g, d, c, axis="z"),
                       *[cyl(f"notch{i}", [.41, y, 0], .085-g, d+.2, c, axis="z", mode="sub", mirror="x") for i, y in enumerate((.3, -.3))]])
    board = grp("Board", [shape("slab", 0, .06, PLANK),
                          grp("plank_seams", [box("s", [0, 0, 0], [1.2, .012, .2], OAK_D)], repeat=lin(ny=5, sy=.135), mode="seam", blend=.009),
                          grp("rim", [shape("out", .008, .095, OAK), shape("in", -.05, .3, OAK) | {"mode": "sub"}])], at=[bx, by, 0])
    # tankard in relief, both faces
    mug = [lathe("body", [-.04, -.02, 0], [[.135, -.17], [.14, -.15], [.118, -.12], [.11, .06], [.118, .12]], OAK_L),
           grp("handle", [cyl("o", [0, 0, 0], .095, .12, OAK_L, axis="z", round=.3), cyl("i", [0, 0, 0], .052, .3, OAK_L, axis="z", mode="sub")], at=[.085, -.02, 0]),
           ball("foam_a", [-.11, .125, 0], [.11, .09, .12], WAX, blend=.02), ball("foam_b", [-.035, .16, 0], [.13, .11, .14], WAX, blend=.02), ball("foam_c", [.045, .13, 0], [.11, .09, .12], WAX, blend=.02),
           cyl("drip", [.04, .085, .055], .022, .09, WAX, round=1, blend=.02),
           cyl("hoop_top", [-.04, .055, 0], .12, .028, OAK_D), cyl("hoop_low", [-.04, -.12, 0], .128, .028, OAK_D)]
    wood += [board, grp("tankard", [grp("mug", mug), box("flatten", [0, 0, 0], [.6, .6, .12], OAK_L, mode="intersect")], at=[bx, by-.01, 0])]
    iron = [box("collar", [px, arm_y, 0], [.2, .14, .2], IRON, round=.08), box("collar_low", [px, 1.62, 0], [.2, .08, .2], IRON, round=.08),
            box("arm", [(px+.66)/2, arm_y, 0], [.66-px, .045, .045], IRON, round=.2),
            S("cube", "tip", [.70, arm_y, 0], [.09, .15, .045], IRON_L, cone=.95, rotate=[0, 0, -90]), ball("tip_knop", [.65, arm_y, 0], .065, IRON_L),
            cscroll("s_left", [px+.21, arm_y+.135, 0], .125, .028, 90, .03), cscroll("s_right", [.34, arm_y+.075, 0], .065, .024, 0, .03),
            box("s_bar", [-.05, arm_y+.155, 0], [.74, .028, .028], IRON, rotate=[0, 0, -10], round=.3),
            horn("brace", [px+.43, 1.66, 0], .35, .03, .024, 90, 180, .03, IRON, round=.2), cscroll("brace_scroll", [px+.19, 1.98, 0], .11, .028, 180, .032),
            ball("brace_foot", [px+.1, 1.65, 0], .075, IRON_L)]
    for s, x in (("l", bx-.27), ("r", bx+.27)):
        ch, ln = chain("chain_"+s, [x, arm_y-.005, 0], .46, link=.11)
        iron.append(ch)
        iron.append(grp("eye_"+s, [cyl("o", [0, 0, 0], .045, .02, IRON_L, axis="z"), cyl("i", [0, 0, 0], .025, .1, IRON_L, axis="z", mode="sub")], at=[x, by+.34, 0]))
    iron.append(studs("rim_nails", [bx, by-.27, .05], 2, .5, r=.022))
    return ("Mass: oak post with pointed cap, shaped plank board. Cut: notched corners, plank seams, post checks. Added: wrought arm with spear tip and scrolls, two chains, raised rim, tankard relief both faces.",
            [L("Wood", wood, .75), M(iron)])

def signpost():
    wood = [box("post", [0, 1.1, 0], [.17, 2.2, .17], OAK, round=.1), box("post_cap", [0, 2.26, 0], [.17, .12, .17], OAK_L, cone=.65),
            box("cap_groove", [0, 2.14, 0], [.19, .018, .19], OAK_D, mode="seam", blend=.014),
            box("check", [.02, .65, .085], [.012, .8, .04], OAK_D, rotate=[0, 0, 1.5], mode="sub"), box("check_side", [.085, .9, -.01], [.04, .5, .012], OAK_D, mode="sub")]
    r = random.Random(4)
    for i, (y, yaw, ln, tilt) in enumerate([(1.97, 8, .72, 2), (1.75, 188, .76, -3), (1.53, -38, .68, -4), (1.31, 154, .62, 3)]):
        end = .02+ln; t = .2
        rows = []
        for row, dy in enumerate((.033, -.036)):
            x = .17
            j = 0
            while x < end-.14:
                w = r.uniform(.035, .085)
                rows.append(box(f"stroke{row}_{j}", [x+w/2, dy+r.uniform(-.006, .006), .028], [w, .017, .022], OAK_D, rotate=[0, 0, r.uniform(-22, 22)], mode="sub", mirror="z"))
                x += w+.028; j += 1
        wood.append(grp(f"arrow{i}", [box("plank", [(end-.2)/2, 0, 0], [end, t, .055], PLANK if i % 2 else OAK_L, round=.06),
                                      box("point", [end-.1, 0, 0], [t*.707, t*.707, .055], PLANK if i % 2 else OAK_L, rotate=[0, 0, 45]),
                                      box("tail_notch", [-.11, 0, 0], [.07, .07, .2], OAK_D, rotate=[0, 0, 45], mode="sub"),
                                      box("split", [end-.12, .012*(-1)**i, 0], [.16, .009, .2], OAK_D, mode="sub"),
                                      *rows], at=[0, y, 0], rotate=[0, yaw, tilt]))
    iron = [around("nails", [ball("n", [0, y, .09], .032, IRON_L) for y in (1.97, 1.75, 1.53, 1.31)], 4, 45 if False else 0)]
    stone = [box(f"rock{i}", [x, h*.35, z], [s, h, s*.8], c, rotate=[rx, ry, rz], round=.45) for i, (x, z, s, h, c, rx, ry, rz) in
             enumerate([(.13, .07, .2, .15, STONE, 8, 25, -10), (-.12, .09, .15, .11, STONE_D, -6, 50, 12), (-.07, -.13, .19, .13, STONE_L, 10, 10, 8)])]
    return ("Mass: square oak post with pointed cap. Added: four arrow boards at different heights and yaws, footing stones, nails. Cut: rows of carved strokes both faces, tail notches, splits, checks.",
            [L("Wood", wood, .8), M(iron), L("Stone", stone, .9)])


ALL = [(fence_iron_stone, "architecture/fences"), (gate_graveyard, "architecture/fences"), (balcony_iron, "architecture/balconies"), (balcony_wood, "architecture/balconies"),
       (lamp_post, "props/lighting"), (sign_hanging, "props/street"), (signpost, "props/street")]
if __name__ == "__main__":
    for f, cat in ALL:
        if sys.argv[1:] and f.__name__ not in sys.argv[1:]: continue
        about, layers = f()
        p = ROOT/"fantasy"/cat/f.__name__/"candidates/c01.json"
        p.write_text(json.dumps({"about": about, "layers": layers}, indent=1))
        print(f.__name__)
