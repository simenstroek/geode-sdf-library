"""Batch SK43: ship weapons (fictional, outer shape only). Long axis z, front +z. Run: python tools/designs/sk_43.py [type ...]"""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from scifi_kit import *
from panel_lines import follow
from sk_41 import octo

PARTS = pathlib.Path(__file__).resolve().parents[2] / "scifi_kitbash/parts/weapons"
PALE = "#bfe3f2"

def zc(n, z0, z1, r, c, x=0, y=0, **k): return cyl(n, [x, y, (z0+z1)/2], r, z1-z0, c, axis="z", **k)
def zb(n, w, h, z0, z1, c, x=0, y=0, **k): return box(n, [x, y, (z0+z1)/2], [w, h, z1-z0], c, **k)
def lines(n, kids, d=.018): return grp(n, kids, mode="seam", blend=d, chamfer=True)
def girth(n, z0, z1, c=FRAME, **k): return zb(n, 3, 3, z0, z1, c, **k)
def side(n, x, y0, y1, z0, z1, margin, cy=0, **k):
    """Outline following a side face x = const; mirrored to both sides."""
    return follow(n, [(x, y0, z0), (x, y0, z1), (x, y1, z1), (x, y1, z0)], margin, t=.05, c=FRAME, inside=(0, cy, (z0+z1)/2), mirror="x", **k)

def slab(n, x0, x1, y0, y1, z0, z1, corners, c, **k):
    """Box whose side outline (y, z) has 45 degree corners; corners = legs for (bottom rear, bottom front, top rear, top front)."""
    x = (x0+x1)/2
    cuts = [box(f"c{i}", [x, yy, zz], [x1-x0+.1, l*2**.5, l*2**.5], c, mode="sub", rotate=[45, 0, 0])
            for i, (l, (yy, zz)) in enumerate(zip(corners, [(y0, z0), (y0, z1), (y1, z0), (y1, z1)]))]
    return grp(n, [box("plate", [x, (y0+y1)/2, (z0+z1)/2], [x1-x0, y1-y0, z1-z0], c), *cuts], **k)

def mount(at, rot=(0, 0, 0)):
    """Kit tool disc (back face at `at`, reaching along local +z) and its eight nuts."""
    pts = [(.145*math.sin(i*math.pi/4), .145*math.cos(i*math.pi/4)) for i in range(8)]
    disc = grp("mount_disc", [zc("disc", 0, .04, .18, HULL_D, round=.08),
                              *[zc(f"hole{i}", -.03, .07, .015, DARK, x, y, mode="sub") for i, (x, y) in enumerate(pts)]], at=at, rotate=list(rot))
    nuts = grp("mount_nuts", [zc(f"nut{i}", .034, .052, .014, STEEL, x, y, round=.25) for i, (x, y) in enumerate(pts)], at=at, rotate=list(rot))
    return disc, nuts

def saddle(z, top, c=FRAME, length=.44, w=.22):
    """Neck and saddle from the undermount disc (y = 0) up to a body whose underside is at `top`."""
    return grp("saddle", [cyl("neck", [0, .08, z], .09, .11, c, round=.06),
                          box("block", [0, (top+.11)/2, z], [w, top-.09, length], c, round=.12, blend=.012),
                          box("rake", [0, .11, z+length/2], [1, .09, .09], c, mode="sub", rotate=[45, 0, 0])])


def cannon_beam():
    y = .38
    W, H = .34, .36
    rear = grp("receiver", [
        octo(.08)("shell", W, H, -1.0, .22, WHITE, at=[0, y, 0]),
        {**saddle(-.30, y-H/2+.02, HULL, w=.16), "blend": .025},
        box("tail_rake", [0, y+H/2, -1.0], [1, .2, .2], WHITE, mode="sub", rotate=[45, 0, 0], blend=.012),
        box("neck_rake", [0, y+H/2, .22], [1, .14, .14], WHITE, mode="sub", rotate=[45, 0, 0], blend=.012),
        *[zb(f"vent{i}", .06, .13, z, z+.04, FRAME, x=W/2, y=y, mode="sub", mirror="x", blend=.006) for i, z in enumerate((-.86, -.78, -.70))],
        lines("girth", [girth("rear", -2, -.62), girth("front", .08, 2)]),
        grp("cheek", [slab("outline", W/2-.05, W/2+.05, y-.078, y+.072, -.58, .16, (.035, .035, .07, .095), DARK, mirror="x"),
                      box("over", [.155, y+.165, -.33], [.20, .19, .002], DARK, mirror="x")], mode="seam", blend=.018),
        lines("spine", [box("cover", [0, y+H/2, -.20], [.11, .08, .66], FRAME)]),
    ])
    shroud = grp("shroud", [
        octo(.06)("shell", .27, .28, .18, .92, WHITE, at=[0, y, 0]),
        box("chin", [0, y-.14, .92], [1, .17, .17], WHITE, mode="sub", rotate=[45, 0, 0], blend=.012),
        zb("channel", 1, .056, .34, .76, FRAME, y=y, mode="sub", blend=.014),
        zb("top_slot", .09, .14, .32, .72, FRAME, y=y+.14, mode="sub", blend=.012),
        lines("girth", [girth("j", .835, 2)]),
        lines("panel", [side("flank", .135, y-.08, y+.08, .20, .84, .022, cy=y, open=[3])]),
    ])
    core = grp("core", [zc("rod", .2, .95, .036, STEEL, y=y),
                        grp("rings", [zc("ring", .38, .405, .056, FRAME, y=y, round=.2)], repeat=lin(nz=5, sz=.082))])
    fins = grp("fins", [zb("fin", .10, .05, .36, .385, FRAME, y=y+.085, round=.2)], repeat=lin(nz=5, sz=.076))
    muzzle = grp("muzzle", [zc("throat", .86, 1.06, .085, FRAME, y=y, round=.06),
                            zc("barrel", 1.02, 1.17, .07, FRAME, y=y, blend=.008),
                            zc("crown", 1.13, 1.22, .10, HULL_D, y=y, round=.1, blend=.004),
                            zc("bore", 1.12, 1.4, .058, DARK, y=y, mode="sub", blend=.004),
                            lines("turn", [girth("t", .935, .965, DARK)], .008)])
    lens = L("Light", [ball("lens", [0, y, 1.135], [.09, .09, .04], PALE)], .3, 0)
    under = grp("capacitor", [zc("tube", .16, .80, .055, FRAME, y=y-.175, round=.15),
                              zc("cap", .76, .84, .068, HULL_D, y=y-.175, round=.12, blend=.004),
                              zb("strap", .14, .10, .36, .42, HULL_D, y=y-.14, round=.2, repeat=lin(nz=2, sz=.24))])
    sight = grp("sight", [zb("body", .15, .11, -.50, -.10, HULL, y=y+H/2+.075, round=.18),
                          zb("hood", .17, .13, -.16, -.06, FRAME, y=y+H/2+.075, round=.2, blend=.006),
                          zb("feet", .10, .07, -.47, -.41, FRAME, y=y+H/2+.012, repeat=lin(nz=2, sz=.27)),
                          zc("eye", -.07, -.04, .042, DARK, y=y+H/2+.075, mode="sub"),
                          zc("eyepiece", -.55, -.47, .038, FRAME, y=y+H/2+.075, round=.2)])
    glass = L("Glass", [zc("glass", -.085, -.065, .044, GLASS, y=y+H/2+.075)], .08, 0)
    cap = grp("butt", [octo(.07)("plate", .30, .31, -1.05, -.98, HULL_D, at=[0, y-.01, 0]),
                       zb("boss", .18, .16, -1.085, -1.03, FRAME, y=y-.02, round=.15),
                       zb("slot", .12, .03, -1.12, -1.06, DARK, y=y-.02, mode="sub")])
    disc, nuts = mount([0, 0, -.30], (-90, 0, 0))
    bolts = [grp("cheek_bolts", [cyl("nut", [W/2, y+.10, -.90], .014, .016, STEEL, axis="x", round=.25)], mirror="x"), nuts]
    return ("Beam cannon. A long white faceted receiver and barrel shroud with an open side channel showing the ringed core, a finned top slot, a muzzle "
            "crown with a pale emitter, an underslung capacitor tube and a hooded top sight. Mounts underneath by the kit tool disc (base y=0).",
            [L("Hull", [rear, shroud], .4, .4), L("Frame", [disc, muzzle, under, sight, cap, fins], .55, .7),
             L("Metal", [core, *bolts], .35, 1), lens, glass])


def gun_rotary():
    W, H = .42, .42
    block = grp("breech", [
        octo(.09)("shell", W, H, .11, .60, HULL, at=[0, 0, 0]),
        box("tail_rake", [0, H/2, .11], [1, .14, .14], HULL, mode="sub", rotate=[45, 0, 0], blend=.012),
        zb("lid_bed", .22, .05, .20, .50, HULL_D, y=H/2, mode="sub", blend=.008),
        lines("girth", [girth("j", .175, .535)]),
        lines("cheek", [side("cheek_l", W/2, -.12, .12, .175, .535, .035, cut=[1], tabs=[(0, .5, .12, .026)])]),
    ])
    lid = [zb("lid", .19, .04, .215, .485, HULL_L, y=H/2-.018, round=.2),
           zb("latch", .07, .025, .45, .50, FRAME, y=H/2+.004, round=.2)]
    neck = zc("neck", .03, .14, .09, FRAME, round=.06)
    drum = grp("drum", [zc("case", .56, .78, .235, FRAME, round=.08),
                        zc("band", .63, .71, .252, HULL_D, round=.1, blend=.004),
                        zc("face", .74, .83, .17, HULL_D, round=.08, blend=.006),
                        lines("turn", [girth("t", .60, .745, DARK)], .008)])
    motor = grp("motor", [zc("can", .17, .66, .10, HULL_D, x=.27, y=-.04, round=.15),
                          zc("cap", .12, .20, .08, FRAME, x=.27, y=-.04, round=.2, blend=.004),
                          zb("web", .12, .10, .28, .56, HULL_D, x=.20, y=-.04, blend=.018),
                          lines("turn", [girth("t", .26, .56, DARK)], .008)])
    box_ = grp("feed_box", [zb("box", .12, .26, .20, .52, HULL_D, x=-.26, y=-.05, round=.15),
                            lines("cover", [follow("c", [(-.32, -.18, .20), (-.32, -.18, .52), (-.32, .08, .52), (-.32, .08, .20)], .03, t=.05, c=DARK, inside=(0, 0, .3))], .008)])
    pts = [(.115*math.sin(i*math.pi/3), .115*math.cos(i*math.pi/3)) for i in range(6)]
    barrels = [grp("barrel", [zc("tube", .80, 1.60, .036, STEEL, x, p),
                              zc("tip", 1.54, 1.63, .044, FRAME, x, p, round=.15),
                              zc("bore", 1.50, 1.7, .022, DARK, x, p, mode="sub")]) for x, p in pts]
    def clamp(n, z0, z1, r, c):
        return grp(n, [zc("disc", z0, z1, r, c, round=.12),
                       *[ball(f"scallop{i}", [(r+.035)*math.sin((i+.5)*math.pi/3), (r+.035)*math.cos((i+.5)*math.pi/3), (z0+z1)/2], .13, c, mode="sub", blend=.008) for i in range(6)]])
    clamps = [clamp("clamp_mid", 1.08, 1.15, .175, HULL), clamp("clamp_front", 1.40, 1.48, .175, HULL), zc("spindle", .80, 1.50, .045, FRAME),
              zc("spindle_cap", 1.47, 1.52, .032, HULL_D, round=.3)]
    def hose(n, pts_): return {"name": n, "points": [[*p, .026] for p in pts_], "color": RUBBER, "blend": 0}
    hoses = [hose("hose_a", [[.11, .18, .34], [.17, .27, .44], [.11, .29, .60], [.08, .21, .68]]),
             hose("hose_b", [[-.11, .18, .34], [-.17, .27, .44], [-.11, .29, .60], [-.08, .21, .68]])]
    glands = [grp("glands", [cyl("a", [.11, .18, .34], .038, .06, STEEL, rotate=[0, 0, -40], round=.2),
                             cyl("b", [.08, .215, .68], .038, .06, STEEL, round=.2)], mirror="x")]
    disc, nuts = mount([0, 0, 0])
    drum_bolts = grp("drum_bolts", [zc("nut", .775, .795, .014, STEEL, 0, .205, round=.25)], repeat=rad(8, 0, "z"))
    return ("Rotary cannon. Six barrels on a spindle through two scalloped clamp discs, driven from a banded drum, with a side motor, a feed box, a "
            "latched top lid and two armoured hoses on a clipped breech block. Mounts by the kit tool disc at the rear (back z=0).",
            [L("Hull", [block, *lid, motor, box_, *clamps[:2]], .45, .55), L("Frame", [neck, drum, disc, *clamps[2:]], .55, .75),
             L("Metal", [*barrels, nuts, drum_bolts, *glands], .35, 1), L("Rubber", hoses, .9, 0)])


def launcher_pod():
    y, x0, W, H, z0, z1 = .56, .29, .40, .56, -.58, .58
    cells = [(dx, dy) for dx in (-.09, .09) for dy in (-.165, 0, .165)]
    shell = grp("shell", [
        octo(.09)("body", W, H, z0, z1, HULL),
        *[octo(.09)(n, W, H, a, b, HULL, grow=.018, blend=.004) for n, a, b in (("nose_band", .47, .62), ("tail_band", -.62, -.47))],
        *[zc(f"tube{i}", .46, .8, .072, DARK, dx, dy, mode="sub", blend=.006) for i, (dx, dy) in enumerate(cells)],
        *[zc(f"vent{i}", -.8, -.55, .055, DARK, dx, dy, mode="sub", blend=.006) for i, (dx, dy) in enumerate(cells)],
        slab("side_panel", W/2-.015, W/2+.05, -.14, .14, -.39, .39, (.055,)*4, HULL, mode="sub", blend=.005),
        grp("joint", [box("over", [.17, .23, -.20], [.20, .19, .002], FRAME)], mode="seam", blend=.018),
        lines("top", [box("hatch", [0, H/2, 0], [.14, .08, .42], FRAME)]),
    ], at=[x0, y, 0])
    collars = grp("collars", [grp(f"c{i}", [zc("o", .60, .645, .083, FRAME, dx, dy, round=.2), zc("i", .5, .7, .066, DARK, dx, dy, mode="sub")]) for i, (dx, dy) in enumerate(cells)], at=[x0, y, 0])
    noses = grp("rockets", [lathe(f"r{i}", [dx, dy, .55], [[.052, -.09], [.052, -.01], [.038, .045], [0, .085]], STEEL, rotate=[90, 0, 0]) for i, (dx, dy) in enumerate(cells)], at=[x0, y, 0])
    lugs = grp("lugs", [box("lug", [x0, y+H/2+.012, .36], [.11, .04, .07], FRAME, round=.25),
                        box("lug2", [x0, y+H/2+.012, -.36], [.11, .04, .07], FRAME, round=.25)], mirror="x")
    pods = grp("pods", [shell], mirror="x")
    swivel = grp("swivel", [cyl("table", [0, .075, 0], .125, .08, FRAME, round=.1),
                            cyl("ring", [0, .10, 0], .14, .035, HULL_D, round=.15, blend=.004),
                            box("post", [0, .34, 0], [.13, .46, .26], FRAME, round=.2, blend=.014),
                            box("rake", [0, .57, .13], [1, .12, .12], FRAME, mode="sub", rotate=[45, 0, 0]),
                            cyl("boss", [0, y-.04, 0], .12, .16, HULL_D, axis="x", round=.1, blend=.01),
                            cyl("axle", [0, y-.04, 0], .065, .22, STEEL, axis="x")])
    disc, nuts = mount([0, 0, 0], (-90, 0, 0))
    bolts = grp("lug_pins", [cyl("pin", [x0, y+H/2+.02, .36], .012, .13, STEEL, axis="x"), cyl("pin2", [x0, y+H/2+.02, -.36], .012, .13, STEEL, axis="x")], mirror="x")
    return ("Rocket pod launcher. Two faceted pods with banded ends, six collared tubes each with rocket noses, exhaust ports behind, lifting lugs on top, "
            "carried on a trunnion post and swivel ring. Mounts by the kit tool disc underneath (base y=0).",
            [L("Hull", [pods], .45, .55), L("Frame", [swivel, disc, lugs, grp("collar_pair", [collars], mirror="x")], .55, .75),
             L("Metal", [grp("noses", [noses], mirror="x"), nuts, bolts], .35, 1)])


def rack_missiles():
    mx, ys = .21, (-.27, -.56)
    def missile(n, y):
        prof = [(.062, -.75), (.092, -.66), (.092, .52), (.086, .64), (.06, .77), (0, .90)]
        mid = (prof[0][1]+prof[-1][1])/2
        body = grp("body", [lathe("skin", [0, 0, mid], [[r, z-mid] for r, z in prof], HULL, rotate=[90, 0, 0]),
                            zc("seeker_step", .50, .535, .097, HULL_D, round=.2, blend=.004),
                            zc("tail_band", -.66, -.60, .097, HULL_D, round=.15, blend=.004),
                            zc("nozzle_bore", -.9, -.70, .042, DARK, mode="sub"),
                            lines("joints", [girth("a", -.10, .22)], .008)])
        def fin(nm, turn, z, span, chord):
            return grp(nm, [zb("plate", span, .014, z-chord/2, z+chord/2, FRAME, round=.3),
                            box("sweep", [span/2, 0, z+chord/2], [.12, .1, .12*1.5], FRAME, mode="sub", rotate=[0, 40, 0], mirror="x")], rotate=[0, 0, turn])
        return grp(n, [body, fin("tail_a", 45, -.54, .34, .24), fin("tail_b", -45, -.54, .34, .24),
                       fin("canard_a", 45, .40, .26, .10), fin("canard_b", -45, .40, .26, .10)], at=[mx, y, 0])
    pair = grp("missiles", [missile("upper", ys[0]), missile("lower", ys[1])], mirror="x")
    spine = grp("spine", [
        zb("web", .07, .48, -.40, .40, FRAME, y=-.38),
        zb("top_rail", .17, .09, -.50, .50, FRAME, y=-.15, blend=.015),
        zb("low_rail", .11, .06, -.44, .44, FRAME, y=-.60, blend=.015),
        box("rake_f", [0, -.67, .44], [1, .16, .16], FRAME, mode="sub", rotate=[45, 0, 0], blend=.006),
        box("rake_b", [0, -.67, -.44], [1, .16, .16], FRAME, mode="sub", rotate=[45, 0, 0], blend=.006),
        *[zb(f"window{i}", 1, .15, z-.07, z+.07, FRAME, y=-.415, mode="sub", blend=.02) for i, z in enumerate((-.11, .11))],
        box("shoulder", [.085, -.105, 0], [.07, .07, 1.2], FRAME, mode="sub", rotate=[0, 0, 45], mirror="x", blend=.006),
        box("top_rake", [0, -.105, .50], [1, .09, .09], FRAME, mode="sub", rotate=[45, 0, 0], mirror="z", blend=.006),
        lines("joint", [girth("j", -.30, .30, DARK)], .012),
    ])
    cover = grp("cover", [zb("plate", .07, .022, .13, .27, HULL_D, y=-.103, round=.2),
                          zb("lug", .08, .05, .36, .42, HULL_D, y=-.10, round=.25)], mirror="z")
    shoes = grp("shoes", [zb(f"shoe{i}{j}", .11, .07, z-.07, z+.07, HULL_D, x=.085, y=y, round=.15) for i, y in enumerate(ys) for j, z in enumerate((-.27, .27))] +
                [zb(f"clip{i}{j}", .03, .11, z-.045, z+.045, HULL_L, x=.12, y=y, round=.2) for i, y in enumerate(ys) for j, z in enumerate((-.27, .27))], mirror="x")
    neck = grp("neck", [cyl("neck", [0, -.08, 0], .09, .10, FRAME, round=.06)])
    disc, nuts = mount([0, 0, 0], (90, 0, 0))
    pins = grp("pins", [cyl("pin", [.038, y, z], .016, .02, STEEL, axis="x", round=.2) for y in (-.415,) for z in (-.33, 0, .33)], mirror="x")
    return ("Missile rack. Four finned missiles (ogive noses, canards, swept tail fins, nozzles) held by clamp shoes on an I-section rack beam with two "
            "windows. Hangs under a wing or hull by the kit tool disc on top (face at y=0).",
            [L("Hull", [pair, shoes], .45, .5), L("Frame", [spine, neck, disc], .55, .75), L("Hull_fit", [cover], .45, .5), L("Metal", [nuts, pins], .35, 1)])


def railgun():
    y, W, H = .44, .46, .44
    breech = grp("breech", [
        octo(.11)("shell", W, H, -1.20, -.10, HULL, at=[0, y, 0]),
        box("tail_rake", [0, y+H/2, -1.20], [1, .24, .24], HULL, mode="sub", rotate=[45, 0, 0], blend=.012),
        box("nose_rake", [0, y+H/2, -.10], [1, .22, .22], HULL, mode="sub", rotate=[45, 0, 0], blend=.012),
        box("chin_rake", [0, y-H/2, -1.20], [1, .16, .16], HULL, mode="sub", rotate=[45, 0, 0], blend=.012),
        *[zb(f"vent{i}", .14, .06, z, z+.04, FRAME, y=y+H/2, mode="sub", blend=.006) for i, z in enumerate((-.99, -.91, -.83))],
        lines("girth", [girth("a", -.93, -.34)]),
        lines("top", [box("cover", [0, y+H/2, -.55], [.17, .08, .32], FRAME)]),
        grp("armour", [octo(.11)("skin", W, H, -1.15, -.15, HULL_L, grow=.018, at=[0, y, 0]),
                       slab("outline", -1, 1, y-.17, y+.17, -1.07, -.22, (.11, .05, .12, .13), HULL_L, mode="intersect")], blend=.004),
    ])
    yu, yl = y+.125, y-.125
    def rail(n, yy, s):
        return grp(n, [zb("beam", .22, .13, -.16, 1.74, HULL, y=yy, round=.08),
                       zb("mouth", .11, .065, 1.60, 1.9, DARK, y=yy, mode="sub", blend=.006),
                       box("tip_rake", [0, yy+s*.065, 1.74], [1, .08, .08], HULL, mode="sub", rotate=[45, 0, 0]),
                       zb("groove", 1, .028, .02, 1.50, FRAME, y=yy, mode="sub", blend=.006),
                       zb("core", .17, .05, .0, 1.52, FRAME, y=yy),
                       lines("joint", [girth("j", -1, 1.56)])])
    rails = [rail("rail_up", yu, 1), rail("rail_low", yl, -1),
             grp("strips", [zb("s", .09, .022, .0, 1.66, BRONZE, y=y+d) for d in (.058, -.058)])]
    coils = grp("coils", [grp("coil", [zb("ring", .29, .18, .17, .29, FRAME, y=yy, round=.18),
                                       zb("rib", .31, .20, .215, .245, HULL_D, y=yy, round=.25)]) for yy in (yu, yl)], repeat=lin(nz=3, sz=.42))
    ties = grp("ties", [box("tie", [.125, y, .23], [.05, .22, .09], FRAME, round=.2)], mirror="x", repeat=lin(nz=3, sz=.42))
    yoke = grp("yoke", [octo(.08)("block", .34, .42, -.16, .04, HULL_D, at=[0, y, 0]),
                        zb("front_tie", .28, .36, 1.44, 1.53, HULL_D, y=y, round=.12),
                        zb("front_gap", .12, .12, 1.3, 1.7, DARK, y=y, mode="sub")])
    drums = grp("capacitors", [cyl("can", [.25, y-.02, -.66], .13, .09, HULL_D, axis="x", round=.15),
                               cyl("hub", [.29, y-.02, -.66], .075, .05, FRAME, axis="x", round=.2, blend=.005),
                               cyl("pin", [.315, y-.02, -.66], .028, .02, STEEL, axis="x", round=.2)], mirror="x")
    sight = grp("sight", [zb("body", .14, .11, -.62, -.36, FRAME, y=y+H/2+.05, round=.18),
                          zb("hood", .16, .13, -.40, -.32, HULL_D, y=y+H/2+.05, round=.2, blend=.006),
                          zc("eye", -.33, -.30, .038, DARK, y=y+H/2+.05, mode="sub")])
    glass = L("Glass", [zc("glass", -.345, -.325, .04, GLASS, y=y+H/2+.05)], .08, 0)
    butt = grp("butt", [zb("plate", .26, .22, -1.26, -1.18, FRAME, y=y-.02, round=.1),
                        zb("slot", .16, .04, -1.3, -1.23, DARK, y=y-.02, mode="sub")])
    def hose(n, x): return {"name": n, "points": [[*p, .028] for p in ([x, y-.14, -.34], [x*1.45, y-.19, -.22], [x*1.3, y-.17, -.06], [x*.8, y-.14, .06])], "color": RUBBER, "blend": 0}
    disc, nuts = mount([0, 0, -.60], (-90, 0, 0))
    return ("Rail gun. Two long grooved rails with bronze conductor faces and square muzzles, banded coil blocks and side ties, a clipped yoke and an "
            "angular vented breech with side capacitor drums, cables and a top sight. Mounts underneath by the kit tool disc (base y=0).",
            [L("Hull", [breech, *rails[:2]], .45, .55), L("Frame", [saddle(-.60, y-H/2+.02, length=.5, w=.26), disc, yoke, coils, ties, drums, sight, butt], .55, .75),
             L("Metal", [rails[2], nuts], .35, 1), L("Rubber", [hose("hose_l", .16), hose("hose_r", -.16)], .9, 0), glass])


TYPES = {f.__name__: f for f in (cannon_beam, gun_rotary, launcher_pod, rack_missiles, railgun)}

if __name__ == "__main__":
    for t in sys.argv[1:] or TYPES:
        d = PARTS / t / "candidates"
        num = max([int(p.stem[1:]) for p in d.glob("c*.json")], default=0) + 1
        about, layers = TYPES[t]()
        json.dump({"about": about, "layers": layers}, open(d / f"c{num:02}.json", "w"), indent=1)
        print(t, f"c{num:02}")
