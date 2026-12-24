"""Art Deco architecture building pieces, batch ad_a1. Reusable: stepped mouldings (CROWN), chevrons, ridged (creased) blades,
sunburst fans, stylised leaves, flutes. Usage: python tools/designs/ad_a1.py [name ...]   one candidate per type, rewritten only when changed."""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools/designs"))
from sdfkit import S, box, cyl, ball, grp, lin, rad, L, almond_ring
from ro_p1 import turned as lathed
from ad_p1 import poly, frustum, disc, zring, T, M, GOLD
from ad_p4 import bar, slab, stone_frame, LIME, LIME_D, GRANITE, GRAN_D, BRZ, BRZ_D, ABRASS, ABRASS_D, TERRA, TERRA_D
from classical_kit import run, square, turned, scroll, rosette

D, MARK = {}, " (ad_a1)"


def design(path):
    def reg(f):
        D[path.split("/")[-1]] = (path, f); return f
    return reg


def r5(v):
    return [round(q, 5) for q in v]


def done(about, is_, aka, layers, mount="wall", setting=("town", "palace"), style=("streamline",), **k):
    """layers: (name, shapes) pairs; material and roughness follow the name."""
    mats = {"Limestone": (M("limestone", "carved"), .85, 0), "Granite": (M("granite", "polished"), .3, 0), "Bronze": (M("bronze", hollow=True), .4, .8),
            "Brass": (M("brass", "gilded", hollow=True), .3, .9), "Terracotta": (M("terracotta"), .8, 0)}
    return about, T(is_, aka, {n: mats[n][0] for n, _ in layers}, mount=mount, setting=setting, style=list(style), **k), [L(n, s, mats[n][1], mats[n][2]) for n, s in layers]


# ---------------------------------------------------------------- shared ornament
# the pack's crown moulding, used by the cornice and its corner block
CROWN = [("f", .04, .03), ("h", .09, .04, .12), ("f", .025, .14), ("f", .035, .12), ("f", .1, .17)]
PBASE = [("f", .08, .035), ("f", .035, .015)]     # foot moulding shared by the parapet pieces
END_H = .6                                        # height of the parapet where two pieces meet


def clip(n, w, y0, y1, c, d=1.0):
    return box(n, r5([0, (y0+y1)/2, 0]), r5([w, y1-y0, d]), c, mode="intersect")


def chevrons(n, W, y0, period, amp, tw, z0, z1, c, rows=1, dy=0, down=False, ylim=None, **k):
    """Zigzag band over -W/2..W/2 (W a whole number of periods, so copies continue): `rows` stripes, clipped to ylim.
    down: V at the middle of each period instead of a peak (both together make a lattice)."""
    cnt = round(W/period); h = period/2
    a, b = ((0, 0), (h, amp)) if down else ((0, amp), (h, 0))
    bars = [grp(f"v{i}", [bar("s", (a[0], a[1]+i*dy), (b[0], b[1]+i*dy), tw, z1-z0, c, z=(z0+z1)/2, ext=tw)], mirror="x") for i in range(rows)]
    lo, hi = ylim or (-tw, amp+(rows-1)*dy+tw)
    return grp(n, [grp("unit", bars, repeat=lin(cnt+2, sx=period)), clip("cut", W, lo, hi, c)], at=[0, y0, 0], **k)


def ridged(n, pts, z0, zt, hw, drop, c, **k):
    """Creased blade: a convex outline whose face falls from a midrib at x = 0 (height zt) by `drop` at x = +-hw."""
    th = math.atan(drop/hw); ys = [p[1] for p in pts]; ym, ln = (min(ys)+max(ys))/2, max(ys)-min(ys); bt = drop*3
    cut = [box(f"crease{s}", r5([s*math.sin(th)*bt/2, ym, zt+math.cos(th)*bt/2]), r5([hw*2.8, ln*1.15, bt]), c, mode="sub", rotate=[0, round(s*math.degrees(th), 3), 0]) for s in (1, -1)]
    return grp(n, [poly("out", pts, z0, zt, c), *cut], **k)


def sunburst(n, at, rays, z0, zt, c):
    """Fan of creased pointed rays round `at`: rays are (angle from upright, inner radius, outer radius, half width)."""
    return grp(n, [ridged(f"ray{i}", [(-w*.3, r0), (w*.3, r0), (w, r0+(r1-r0)*.68), (0, r1), (-w, r0+(r1-r0)*.68)], z0, zt, w, (zt-z0)*.55, c, rotate=[0, 0, round(-a, 3)])
                   for i, (a, r0, r1, w) in enumerate(rays)], at=at)


def leaf(n, base, ang, ln, w, z, c, d=.06, rib=True):
    """Full rounded pointed leaf from `base`, leaning `ang` degrees clockwise from upright, with a sunk midrib."""
    kids = [ball("blade", [0, ln*.52, 0], [w, ln*.96, d], c), ball("point", [0, ln*.8, 0], [w*.42, ln*.44, d*.7], c, blend=ln*.08)]
    if rib:
        kids.append(ball("rib", [0, ln*.55, d*.55], [w*.16, ln*.7, d*.5], c, mode="sub"))
    return grp(n, kids, at=r5([base[0], base[1], z]), rotate=[0, 0, round(-ang, 3)])


def fan(n, base, ang, leaves, z, c, **k):
    """Fanned leaf head: leaves are (angle, length, width), mirrored about the head's own axis."""
    out = []
    for i, (a, ln, w) in enumerate(leaves):
        for s in ((0,) if not a else (1, -1)):
            out.append(leaf(f"l{i}{s}", (.008*s, 0), a*s, ln, w, -.004*i, c))
    return grp(n, out, at=r5([base[0], base[1], z]), rotate=[0, 0, round(-ang, 3)], **k)


def stem(n, pts, z, c):
    return {"name": n, "points": [r5([x, y, z, r]) for x, y, r in pts], "color": c, "blend": 0, "curvature": 1}


def flutes(n, xs, y0, y1, z, r, c, mode="sub"):
    """Upright round-ended grooves in a face at depth z."""
    return [cyl(f"{n}{i}", r5([x, (y0+y1)/2, z]), r, y1-y0, c, round=1, mode=mode) for i, x in enumerate(xs)]


def four(n, kids, **k):
    """The same face dressing on all four sides of a square pier."""
    return [grp(f"{n}{a}", kids, rotate=[0, a, 0], **k) for a in (0, 90, 180, 270)]


# ---------------------------------------------------------------- reliefs redone
@design("architecture/reliefs/panel_flowers")
def panel_flowers():
    W, c = 1.0, LIME
    st = stone_frame(W)
    st.append(fan("crown", (0, .63), 0, [(0, .31, .11), (24, .28, .095), (48, .235, .085), (74, .18, .07)], .095, c))
    side = [fan("head", (.27, .69), 40, [(0, .24, .09), (30, .21, .08), (62, .165, .065), (100, .12, .05)], .085, c),
            stem("s_top", [(.02, .12, .026), (.05, .34, .022), (.12, .54, .022), (.27, .7, .02)], .075, c),
            stem("s_mid", [(.035, .1, .025), (.09, .3, .022), (.18, .43, .02), (.3, .48, .018)], .08, c),
            stem("s_low", [(.05, .09, .025), (.12, .21, .022), (.23, .3, .02), (.38, .33, .012)], .072, c),
            stem("s_in", [(.0, .2, .022), (.025, .42, .019), (.06, .58, .018), (.09, .66, .016)], .07, c),
            ball("knot", [.27, .69, .09], [.075, .075, .085], c),
            rosette("flower", .135, .085, c, at=(.305, .475, .055), petals=8),
            scroll("volute", .135, .09, c, at=(.29, .21, .09), turns=1.8, rim=.14, eye=.2, back=False, lead=[(-.26, -.11), (-.21, .03), (-.11, .12)]),
            leaf("wing", (.06, .29), 66, .2, .075, .095, c),
            leaf("drop", (.34, .345), 118, .11, .06, .08, c),
            leaf("corner", (.33, .1), 112, .12, .06, .08, c),
            leaf("by_crown", (.1, .57), 32, .12, .055, .08, c)]
    st.append(grp("sides", side, mirror="x"))
    st.append(fan("bud", (0, .07), 0, [(0, .3, .115), (20, .24, .095), (44, .18, .08), (78, .15, .065)], .115, c))
    st += [slab("tie", .15, .595, .645, .04, .13, c, round=.3), slab("ground", .62, .05, .095, .04, .11, c, round=.15)]
    return done("Mass: a square limestone panel with a raised flat frame on a sunk field. Added, deeply carved and mirrored: a tall fan of leaves at the head and one toward each corner, curved stems from a layered bud at the foot, two eight-petalled flowers, two true scrolls.",
                "relief", ["flower relief", "carved panel", "wall panel", "floral plaque", "stone panel"], [("Limestone", st)], style=("ornate",))


@design("architecture/reliefs/rosette_sunflower")
def sunflower():
    R = .45
    def row(n, inner, tip, hw, zt, c, turn):
        rm = inner+(tip-inner)*.55
        petal = ridged("petal", [(-.012, inner-rm), (.012, inner-rm), (hw, .025), (0, tip-rm), (-hw, .025)], .03, zt, hw, .014, c)
        petal["children"].append(box("crease", r5([0, (tip+inner)/2-rm, zt]), r5([.008, (tip-inner)*.8, .024]), TERRA_D, mode="sub"))
        return grp(n, [grp("ring", [petal], repeat=rad(16, round(rm, 4), "z"))], rotate=[0, 0, turn])
    tc = [disc("disc", [0, 0, .022], R, .044, TERRA_D, round=.1), zring("rim", [0, 0, .045], R-.022, .022, TERRA, blend=.006),
          row("back", .16, .418, .042, .068, TERRA, 11.25), row("front", .13, .392, .058, .11, TERRA, 0),
          disc("boss", [0, 0, .07], .17, .08, TERRA, round=.25), zring("boss_ring", [0, 0, .11], .152, .018, TERRA, blend=.008),
          disc("moat", [0, 0, .128], .125, .05, TERRA_D, mode="sub"),
          grp("beads", [ball("b", [0, 0, 0], .034, TERRA)], at=[0, 0, .108], repeat=rad(18, .105, "z")),
          ball("dome", [0, 0, .095], [.165, .165, .12], TERRA, blend=.008), zring("collar", [0, 0, .112], .076, .011, TERRA, blend=.004),
          box("joint", [0, 0, .07], [.006, .05, .09], TERRA_D, mode="sub", repeat=rad(8, R-.02, "z"))]
    return done("Mass: a round terracotta tile with a rim. Added: sixteen broad creased pointed petals that touch, sixteen more showing between them, a boss with a beaded ring and a domed heart. Cut: rim joints, a moat round the heart.",
                "rosette", ["sunflower", "medallion", "roundel", "wall flower", "terracotta relief"], [("Terracotta", [grp("tile", tc, at=[0, R, 0])])], style=("ornate",))


# ---------------------------------------------------------------- roofs
@design("architecture/roofs/parapet_stepped")
def parapet_stepped():
    W, c = 2.4, LIME
    st = [run("foot", W, PBASE, c, d=.2, mirror="z")]
    # (inner x, outer x, height, half depth): ribs climbing to the middle, alternately proud and set back
    cols = [(0, .11, 1.9, .24), (.11, .22, 1.74, .18), (.22, .36, 1.57, .22), (.36, .5, 1.4, .17), (.5, .68, 1.22, .21), (.68, .84, 1.02, .17), (.84, 1.02, .82, .21), (1.02, 1.2, END_H, .18)]
    for i, (a, b, h, d) in enumerate(cols):
        if a == 0:
            st.append(box("rib0", [0, h/2, 0], [2*b, h, 2*d], c))
        else:
            st.append(box(f"rib{i}", r5([(a+b)/2, h/2, 0]), r5([b-a+.002, h, 2*d]), c, mirror="x"))
    st += [box("front_mid", [0, .6, 0], [.22, 1.2, .54], c), box("front_side", [.17, .46, 0], [.09, .92, .51], c, mirror="x"),
           box("end_block", [1.11, .28, 0], [.18, .56, .46], c, mirror="x"),
           box("joint", [0, .6, 0], [W+.1, .008, .7], LIME_D, mode="seam", blend=.008), box("joint_hi", [0, 1.22, 0], [W+.1, .008, .7], LIME_D, mode="seam", blend=.008)]
    return done("Mass: a stepped pyramid of upright limestone ribs, alternately proud and set back, on a foot moulding shared with the corner piece; flat square ends at 2.4 m, both faces alike. Added: climbing blocks in the middle and at the ends, coursing joints.",
                "parapet", ["stepped parapet", "roof edge", "stepped gable", "skyscraper crown"], [("Limestone", st)], mount="roof", setting=("town",))


@design("architecture/roofs/parapet_corner")
def parapet_corner():
    c, A = LIME, 1.3
    def arm(n, s, **k):
        """One arm running from the corner along -x; s = +-1 picks the side of the mitre."""
        base = [("f", .11, .02), ("f", .03, .045), ("f", .035, .07), ("f", .075, .095)]
        kids = [run("cornice", A+.32, base, c, d=.2, at=((.32-A)/2, 0, 0), mirror="z"),
                slab("wall", A+.3, .24, END_H-.07, -.17, .17, c, x=(.3-A)/2), slab("coping", A+.3, END_H-.07, END_H, -.2, .2, c, x=(.3-A)/2),
                grp("steps", [box("s1", [-.265, .76, 0], [.13, 1.04, .38], c), box("s2", [-.395, .66, 0], [.13, .84, .34], c), box("s3", [-.545, .55, 0], [.17, .62, .38], c),
                              box("s4", [-.7, .48, 0], [.14, .4, .34], c)]),
                grp("fret", [box("o", [-.545, .57, .19], [.13, .2, .035], c), box("i", [-.545, .57, .2], [.08, .15, .06], c, mode="sub"), box("key", [-.545, .555, .19], [.035, .07, .03], c)], mirror="z"),
                box("block_joint", [-.62, .055, 0], [.01, .12, .7], LIME_D, mode="seam", blend=.008), box("block_joint2", [-1.02, .055, 0], [.01, .12, .7], LIME_D, mode="seam", blend=.008)]
        nx, nz = 1/math.sqrt(2), -s/math.sqrt(2); B = 2.6
        kids.append(box("mitre", r5([-nx*B/2, .8, -nz*B/2]), [B, 1.8, B], c, mode="intersect", rotate=[0, 45*s, 0]))
        return grp(n, kids, **k)
    st = [arm("front", 1), grp("flank", [arm("a", -1)], rotate=[0, -90, 0]),
          box("pier", [0, .8, 0], [.4, 1.12, .4], c), frustum("tip", 4, .15, .012, 1.56, 1.66, c),
          box("neck", [0, 1.46, 0], [.3, .22, .3], c)]
    st += four("face", [box("strip", [0, .84, .2], [.17, 1.2, .05], c)])
    return done("Mass: an L of parapet on a stepped cornice, mitred at the corner: low wall with coping at the height parapet_stepped ends at, stepped blocks climbing to a square corner pinnacle with a pyramid tip. Cut: joints. Added: a square fret on each arm.",
                "parapet", ["parapet corner", "roof corner", "stepped corner", "roof edge"], [("Limestone", st)], mount="roof", setting=("town",))


@design("architecture/roofs/finial_bud")
def finial_bud():
    c = LIME
    st = [frustum("plinth", 8, .19, .19, 0, .09, c), frustum("plinth_top", 8, .18, .155, .09, .125, c),
          lathed("foot", [(.145, .115), (.15, .14), (.13, .17), (.1, .195), (.095, .24), (.115, .255), (.12, .275), (.095, .29)], c),
          lathed("cup", [(.085, .28), (.12, .31), (.132, .36), (.132, .44), (.125, .5), (.11, .52)], c)]
    st.append(grp("petals", [leaf("p", (0, .315), 0, .225, .11, .138, c, d=.055),
                             {"name": "lip", "points": [r5([0, .5, .145, .024]), r5([0, .53, .17, .018]), r5([0, .545, .2, .01])], "color": c, "blend": .012, "curvature": 1}],
                  repeat=rad(9, .0001)))
    prof = [(.115, .48), (.142, .56), (.15, .66), (.138, .76), (.112, .85), (.076, .92), (.038, .97), (.004, 1.0)]
    st.append(lathed("bud", prof, c))
    for i in range(12):
        a = 2*math.pi*i/12
        st.append({"name": f"flute{i}", "points": [r5([(r+.004)*math.sin(a), y, (r+.004)*math.cos(a), max(.01, r*.11)]) for r, y in prof[:-1]], "color": LIME_D, "blend": .006, "curvature": 1, "mode": "sub"})
    return done("Mass: an eight-sided plinth, a turned foot with a neck, a cup of ten upright petals with curled lips, and a pointed bud with twelve upright flutes.",
                "finial", ["bud finial", "roof ornament", "stone bud", "pinnacle", "post topper"], [("Limestone", st)], mount="roof", setting=("town", "garden"), style=("ornate",))


@design("architecture/roofs/cresting_bronze")
def cresting_bronze():
    W, c = 1.5, BRZ
    st = [slab("sill", W, 0, .07, -.2, .2, c), slab("sill_step", W, .065, .1, -.15, .15, BRZ_D), slab("rail", W, .1, .15, -.06, .06, c),
          chevrons("up", W, .17, .375, .25, .034, -.022, .026, c, rows=2, dy=.095, ylim=(-.04, .345)),
          chevrons("down", W, .17, .375, .25, .034, -.026, .022, c, rows=2, dy=.095, down=True, ylim=(-.04, .345)),
          grp("ends", [slab("post", .03, .12, .5, -.035, .035, c, x=W/2-.015)], mirror="x")]
    for i, (x, w, top, d) in enumerate(((0, .09, .93, .1), (.078, .064, .82, .08), (.135, .05, .72, .064))):
        g = poly(f"fin{i}", [(-w/2, .24-i*.01), (0, .2-i*.01+(.02 if i else 0)), (w/2, .24-i*.01), (w/2, top-w*.7), (0, top), (-w/2, top-w*.7)] if not i else
                 [(x-w/2, .24), (x+w/2, .24), (x+w/2, top-w*.6), (x, top), (x-w/2, top-w*.6)], -d/2, d/2, c)
        g["children"].append(box("groove", [x, (.3+top)/2, d/2], [.012, top-.42, .02], BRZ_D, mode="sub", mirror="z"))
        if i:
            st.append(grp(f"side{i}", [g], mirror="x"))
        else:
            st.append(g)
    st += [grp("chevron_foot", [bar("s", (0, .17), (.2, .34), .045, .12, c, ext=.03)], mirror="x"),
           grp("chevron_in", [bar("s", (0, .25), (.17, .39), .025, .1, ABRASS, ext=.02)], mirror="x"), slab("heart", .05, .1, .25, -.05, .05, c)]
    return done("Mass: bronze roof cresting: a stepped sill the depth of the walls and a rail, an open lattice of crossed double zigzags cut square at 1.5 m, a ribbed middle of five pointed fins over a V. Cut: a groove in each fin.",
                "cresting", ["roof cresting", "bronze crest", "roof ornament", "railing top", "zigzag crest"], [("Bronze", st)], mount="roof", setting=("town",))


# ---------------------------------------------------------------- friezes and cornices
def frieze_frame(W, H, c, lo=.1, hi=.11, face=.19):
    """Ground slab of the wall depth with a stepped band at foot and head, both faces."""
    return [slab("ground", W, 0, H, -face, face, LIME_D),
            run("foot", W, [("f", lo*.55, .055), ("f", lo*.45, .035)], c, d=face, mirror="z"),
            run("head", W, [("f", hi*.22, .03), ("f", hi*.2, .045), ("f", hi*.58, .065)], c, d=face, at=(0, H-hi, 0), mirror="z")]


def two_faced(n, kids, W, y0, y1, c):
    """Carving on the front, clipped to the field and mirrored to the back."""
    return grp(n, [*kids, clip("field", W, y0, y1, c)], mirror="z")


@design("architecture/walls/frieze_chevron")
def frieze_chevron():
    W, H, c = 1.5, .72, LIME
    st = frieze_frame(W, H, c)
    st.append(chevrons("zig", W, .03, .375, .17, .072, .18, .25, c, rows=6, dy=.125, ylim=(.07, .58), mirror="z"))
    st.append(box("joint", [.25, H-.045, 0], [.008, .09, .7], LIME_D, mode="seam", blend=.008, mirror="x"))
    return done("Mass: a limestone band the depth of the walls with stepped fillets at foot and head. Added, both faces: bold raised zigzag stripes, four periods, cut square at 1.5 m.",
                "frieze", ["zigzag frieze", "chevron band", "wall band", "stone trim"], [("Limestone", st)])


@design("architecture/walls/frieze_wave")
def frieze_wave():
    W, H, c, P = 1.5, .66, LIME, .375
    st = frieze_frame(W, H, c, lo=.11, hi=.11)
    unit = [scroll("curl", .15, .09, c, at=(.045, .325, .215), turns=1.5, rim=.18, eye=.2, back=False,
                   lead=[(-.33, -.15), (-.24, -.12), (-.175, -.01), (-.12, .11)]),
            stem("under", [(-.25, .14, .014), (-.12, .17, .028), (.02, .135, .028), (.16, .175, .014)], .2, c),
            leaf("tongue", (-.11, .46), 118, .11, .05, .2, c, d=.07)]
    st.append(two_faced("waves", [grp("run", unit, repeat=lin(round(W/P)+2, sx=P))], W, .1, .55, c))
    st.append(box("joint", [.25, H-.045, 0], [.008, .09, .7], LIME_D, mode="seam", blend=.008, mirror="x"))
    return done("Mass: a limestone band the depth of the walls with stepped fillets. Added, both faces: a running wave of four true scrolls, each rising out of the one before, with a small wave under it and a tongue leaf above; cut square at 1.5 m.",
                "frieze", ["wave frieze", "scroll frieze", "running dog", "wall band", "stone trim"], [("Limestone", st)], style=("ornate",))


@design("architecture/walls/frieze_fan")
def frieze_fan():
    W, H, c, y0, y1 = 1.5, .8, LIME, .1, .68
    st = frieze_frame(W, H, c, lo=.1, hi=.12)
    def arc(n, ro, ri, z):
        return grp(n, [disc("o", [W/2, y0, z/2+.09], ro, z-.18, c), disc("i", [W/2, y0, .2], ri, .3, c, mode="sub")])
    ends = [arc("arc_out", .6, .53, .265), arc("arc_in", .475, .42, .245), arc("arc_core", .2, .15, .25),
            sunburst("small_fan", [W/2, y0, 0], [(-a, .21, .4, .045) for a in (12, 37, 62, 85)], .18, .235, c),
            ball("boss", [W/2, y0, .19], [.2, .2, .1], c), ball("stud", [.23, .615, .19], [.085, .085, .1], c), zring("stud_ring", [.23, .615, .195], .058, .009, c)]
    kids = [grp("ends", ends, mirror="x"),
            sunburst("fan", [0, y0, 0], [(0, .16, .54, .075), (-24, .16, .47, .06), (24, .16, .47, .06), (-48, .14, .4, .052), (48, .14, .4, .052), (-72, .12, .33, .045), (72, .12, .33, .045)], .18, .25, c),
            ridged("gem", [(0, -.005), (.13, .13), (0, .3), (-.13, .13)], .18, .285, .13, .06, c, at=[0, y0, 0])]
    st.append(two_faced("fans", kids, W, y0, y1, c))
    return done("Mass: a limestone band the depth of the walls with stepped fillets. Added, both faces: a sunburst of creased rays over a pointed gem in the middle, concentric arcs with small fans at both ends that make whole half circles beside the next piece, two studs.",
                "frieze", ["fan frieze", "sunburst frieze", "wall band", "stone trim"], [("Limestone", st)], style=("ornate",))


@design("architecture/walls/wall_frieze_panel")
def wall_frieze_panel():
    W, H, c, P, y0, y1 = 1.5, .66, TERRA, .375, .09, .57
    st = [slab("ground", W, 0, H, -.19, .19, TERRA_D),
          run("foot", W, [("f", .065, .05), ("f", .025, .03)], c, d=.19, mirror="z"),
          run("head", W, [("f", .025, .03), ("f", .065, .05)], c, d=.19, at=(0, y1, 0), mirror="z")]
    plant = [leaf("mid", (0, .2), 0, .25, .07, .21, c)]
    for s in (1, -1):
        plant += [leaf(f"up{s}", (.012*s, .17), 27*s, .2, .058, .207, c), leaf(f"out{s}", (.014*s, .14), 62*s, .14, .052, .204, c),
                  leaf(f"curl{s}", (.075*s, .2), 140*s, .09, .04, .21, c, rib=False)]
    side = [leaf("tall", (P/2, .3), 0, .26, .085, .205, c), leaf("flank_a", (P/2-.015, .31), -28, .17, .048, .2, c), leaf("flank_b", (P/2+.015, .31), 28, .17, .048, .2, c),
            leaf("low_a", (P/2, .1), -55, .13, .055, .21, c), leaf("low_b", (P/2, .1), 55, .13, .055, .21, c), ball("bud", [P/2, .14, .215], [.06, .1, .07], c)]
    unit = [almond_ring("arch", [0, y0, .21], .165, .45, .022, .07, c), *plant,
            stem("stalk", [(0, .08, .016), (0, .2, .014)], .21, c), ball("seed", [0, .13, .215], [.075, .05, .065], c), *side]
    st.append(two_faced("leaves", [grp("run", unit, repeat=lin(round(W/P)+2, sx=P))], W, y0, y1, c))
    st.append(box("joint", [.25, 0, 0], [.008, 2*H+.1, .7], TERRA_D, mode="seam", blend=.008, mirror="x"))
    return done("Mass: a terracotta band the depth of the walls with plain courses at foot and head. Added, both faces: four pointed arches, a fanned palm leaf plant in each and a tall leaf between each two; block joints; cut square at 1.5 m.",
                "frieze", ["leaf frieze", "terracotta frieze", "wall band", "arcade frieze"], [("Terracotta", st)], style=("ornate",))


@design("architecture/walls/cornice_zigzag")
def cornice_zigzag():
    W, c = 3.0, LIME
    st = [slab("ground", W, 0, .56, -.19, .19, LIME_D),
          run("foot", W, [("f", .05, .02), ("f", .03, .035)], c, d=.19, mirror="z"),
          chevrons("zig", W, .24, .5, .24, .11, .18, .27, c, mirror="z", ylim=(-.12, .32)),
          chevrons("low", W, .085, .5, .24, .032, .18, .225, c, mirror="z", ylim=(-.01, .29)),
          run("crown", W, CROWN, c, d=.19, at=(0, .56, 0), mirror="z"),
          box("joint", [.5, .8, 0], [.008, .12, .8], LIME_D, mode="seam", blend=.008, repeat=lin(2, sx=1.0), mirror="x")]
    br = [chevrons("gilt", W, .145, .5, .24, .055, .185, .25, ABRASS, mirror="z", ylim=(-.07, .34))]
    return done("Mass: a limestone cornice the depth of the walls, stepped crown with a cove over a sunk band. Added, both faces: a raised stone zigzag, a bronze one under it and a fine stone one below; six periods, cut square at 3 m.",
                "cornice", ["zigzag cornice", "chevron cornice", "wall top", "stone moulding"], [("Limestone", st), ("Bronze", br)])


@design("architecture/walls/cornice_stepped_corner")
def cornice_stepped_corner():
    c, a = LIME, .425
    prof = [("f", .13, 0), ("f", .035, .025), ("f", .11, .03), ("f", .03, .05)]+CROWN
    hs = sum(m[1] for m in prof)
    st = [square("steps", a, prof, c)]
    st += four("joints", [box("j1", [.12, .065, a], [.008, .128, .03], LIME_D), box("j2", [-.18, .22, a+.03], [.008, .108, .03], LIME_D),
                          box("j3", [.2, hs-.05, a+.17], [.008, .098, .03], LIME_D)], mode="sub")
    return done("Mass: a square corner block the width of the corner post, stepping outward upward to the same crown moulding as cornice_zigzag, mitred on all four sides. Cut: staggered block joints.",
                "cornice", ["corner cornice", "stepped cornice", "cornice block", "post cap"], [("Limestone", st)])


# ---------------------------------------------------------------- posts, doors, orders
@design("architecture/posts/post_corner_fluted")
def post_corner():
    c = LIME
    gr = [box("foot", [0, .17, 0], [.96, .34, .96], GRANITE), box("foot_step", [0, .36, 0], [.9, .06, .9], GRANITE, chamfer=True, round=.15)]
    st = [box("shaft", [0, 1.81, 0], [.82, 2.86, .82], c),
          square("cap", .425, [("f", .045, 0), ("f", .04, .025), ("f", .045, .05), ("f", .03, .035), ("f", .2, .085)], c, at=(0, 3.24, 0))]
    face = [box("strip", [0, 1.82, .4], [.36, 2.86, .08], c), *flutes("flute", (-.12, -.04, .04, .12), .56, 3.08, .445, .024, c),
            grp("courses", [box("bed", [.31, y, .41], [.24, .016, .04], LIME_D) for y in (.88, 1.37, 1.86, 2.35, 2.84)], mirror="x", mode="sub")]
    st += four("face", face)
    st.append(box("cap_joint", [.18, 3.5, 0], [.008, .22, 1.2], LIME_D, mode="seam", blend=.008, mirror="x"))
    return done("Mass: a square limestone pier 3.6 m high on a dark granite foot, coursed flanks, on each face a proud strip with four upright flutes, a stepped moulded cap.",
                "post", ["corner post", "fluted pier", "stone pillar", "wall corner"], [("Limestone", st), ("Granite", gr)], mount="ground", setting=("town",),
                sockets={"post": {"joins": "wall", "at": [0, 0, 0]}})


@design("architecture/doors/lintel_stepped")
def lintel_stepped():
    c = LIME
    def open_(n, hw, top):
        return box(n, r5([0, top/2-.05, 0]), r5([2*hw, top+.1, .8]), LIME_D, mode="sub")
    st = [run("cap", 2.4, [("f", .04, .015), ("f", .035, .045), ("f", .11, .075)], c, d=.19, at=(0, .76, 0), mirror="z"),
          slab("head", 2.3, .5, .77, -.19, .19, c), slab("mid", 2.02, .22, .52, -.18, .18, c), slab("low", 1.82, 0, .3, -.17, .17, c)]
    # nested stepped ribs round the opening, the innermost set deepest
    for i, (hw, top, z) in enumerate(((.66, .46, .21), (.73, .53, .23), (.8, .6, .25))):
        st.append(grp(f"rib{i}", [slab("o", 2*(hw+.045), 0, top+.045, -z, z, c), slab("i", 2*hw, -.1, top, -.4, .4, LIME_D, mode="sub")]))
    st += [open_("opening", .66, .46),
           grp("ears", [box("flat", [.985, .66, 0], [.29, .05, .48], c), box("drop", [1.105, .57, 0], [.05, .23, .48], c), box("jog", [.915, .4, 0], [.06, .05, .46], c)], mirror="x"),
           box("joint", [0, .7, 0], [.01, .55, .8], LIME_D, mode="seam", blend=.01)]
    return done("Mass: a limestone lintel 2.4 m wide with a moulded cap, its underside stepping down in three blocks to the sides of a 1.32 m opening. Added: three nested stepped ribs round the opening, a raised stepped ear at each end, a middle joint.",
                "lintel", ["stepped lintel", "door head", "window head", "overdoor"], [("Limestone", st)], setting=("town", "home"))


@design("architecture/orders/pilaster_gilt")
def pilaster_gilt():
    c = LIME
    st = [square("base", .28, [("f", .17, .045), ("f", .04, .02), ("r", .06, .035), ("f", .02, .012)], c),
          box("shaft", [0, 1.41, 0], [.56, 2.28, .56], c),
          box("core", [0, 2.86, 0], [.52, .58, .52], c),
          square("abacus", .285, [("f", .045, .012), ("f", .04, .045), ("f", .03, .03), ("f", .13, .085)], c, at=(0, 3.14, 0))]
    st += four("flutes", flutes("f", (-.165, -.055, .055, .165), .42, 2.42, .29, .032, c, mode="add"), mode="sub")
    br = [square("astragal", .27, [("f", .02, .012), ("r", .065, .04), ("f", .02, .012)], GOLD, at=(0, 2.52, 0))]
    face = [leaf("mid", (0, 2.62), 0, .5, .15, .268, GOLD, d=.075), leaf("mid_in", (0, 2.62), 0, .28, .07, .298, GOLD, d=.045)]
    for s in (1, -1):
        face += [leaf(f"side{s}", (.13*s, 2.62), 4*s, .44, .12, .262, GOLD, d=.065), leaf(f"low{s}", (.07*s, 2.62), 16*s, .29, .095, .285, GOLD, d=.055),
                 leaf(f"tip{s}", (.2*s, 2.93), 36*s, .17, .065, .27, GOLD, d=.05),
                 leaf(f"edge{s}", (.245*s, 2.62), 0, .24, .07, .258, GOLD, d=.05)]
    face.append(box("collar", [0, 2.625, .25], [.54, .045, .05], GOLD, round=.3))
    br += four("leaves", face)
    return done("Mass: a square limestone pillar 3.4 m high: moulded plinth, shaft with four flutes a face, stepped abacus. Added in gilt: an astragal and a capital of upright leaves in two ranks on all four faces.",
                "pilaster", ["square column", "fluted pillar", "gilt column", "square pillar"], [("Limestone", st), ("Brass", br)], mount="ground", style=("ornate",))


R_COL = .26   # shaft radius shared by the capital and the column


@design("architecture/orders/capital_lotus")
def capital_lotus():
    c = LIME
    st = [cyl("neck", [0, .065, 0], R_COL, .13, c),
          lathed("bell", [(.255, .17), (.265, .3), (.28, .42), (.31, .54), (.36, .63), (.385, .68)], c),
          box("abacus_low", [0, .685, 0], [.84, .03, .84], c), box("abacus", [0, .745, 0], [.94, .095, .94], c, round=.01)]
    bell = [(.255, .17), (.265, .3), (.28, .42), (.31, .54), (.36, .63), (.385, .68)]
    line = lambda n, pts: {"name": n, "points": pts, "color": c, "blend": 0, "curvature": 1}
    def plate(n, outline, inner, y, z, lean, h):
        """One flat length of a petal from height y at radius z, leaning out: a slab with a raised rim and a midrib."""
        return grp(n, [poly("slab", outline, -.022, .018, c), poly("pocket", inner, .002, .08, c, mode="sub"),
                       box("rib", [0, h/2, .006], [.016, h, .018], c, round=.6)], at=[0, y, z], rotate=[lean, 0, 0])
    def petals(n, turn, parts, tip, curl):
        ty, tz = tip
        kids = [*parts, line("curl", [r5([0, ty-.012, tz, .02]), r5([0, ty+.012, tz+curl*.6, .017]), r5([0, ty-.02, tz+curl, .01])])]
        return grp(n, [grp("ring", kids, repeat=rad(8, .0001))], rotate=[0, turn, 0])
    def box_(w, h, t=.022):
        return [(-w, 0), (w, 0), (w, h), (-w, h)], [(-w+t, t), (w-t, t), (w-t, h+.05), (-w+t, h+.05)]
    def tip_(w, h, t=.026):
        return ([(-w, 0), (w, 0), (w*.92, h*.4), (w*.62, h*.72), (0, h), (-w*.62, h*.72), (-w*.92, h*.4)],
                [(-w+t, -.05), (w-t, -.05), (w*.92-t, h*.38), (w*.58-t*.6, h*.66), (0, h-t*1.8), (-w*.58+t*.6, h*.66), (-w*.92+t, h*.38)])
    st += [petals("tall", 0, [plate("lower", *box_(.108, .29), .19, .268, 6, .29), plate("upper", *tip_(.108, .23), .475, .298, 24, .2)], (.68, .385), .045),
           petals("low", 22.5, [plate("leaf", *tip_(.092, .25), .19, .292, 9, .22)], (.437, .332), .05)]
    br = [turned("astragal", [("f", .02, .275), ("r", .06, .31), ("f", .02, .28)], GOLD, at=(0, .12, 0))]
    return done("Mass: a round neck of the column's radius (.26), a flaring bell and a thick square abacus. Added: a gilt astragal, eight broad tall lotus petals with raised rims, midribs and curled tips, a low ring of eight more between them.",
                "capital", ["lotus capital", "column capital", "column top", "leaf capital"], [("Limestone", st), ("Brass", br)], mount="surface", style=("ornate",))


@design("architecture/orders/util_stepped_column_base")
def column_round():
    c = LIME
    st = [box("plinth", [0, .09, 0], [.82, .18, .82], c, round=.01),
          turned("base", [("r", .12, .385), ("f", .025, .33), ("h", .045, .33, .3), ("f", .02, .31), ("r", .08, .33), ("f", .03, .29)], c, at=(0, .18, 0)),
          cyl("shaft", [0, 1.81, 0], R_COL, 2.64, c),
          cyl("flute", [0, 1.82, 0], .03, 2.44, c, round=1, mode="sub", repeat=rad(20, .27)),
          box("drum_joint", [0, 1.85, 0], [.7, .007, .7], LIME_D, mode="seam", blend=.007),
          turned("cap", [("f", .03, .275), ("r", .05, .3), ("f", .02, .28), ("o", .08, .28, .34)], c, at=(0, 3.12, 0)),
          box("abacus", [0, 3.35, 0], [.74, .1, .74], c, round=.01)]
    return done("Mass: a complete round column 3.4 m high: square plinth, two rolls and a hollow, a straight shaft of radius .26 with twenty round-ended flutes, a drum joint, a plain moulded cap and square abacus.",
                "column", ["fluted column", "round column", "stone pillar", "pillar"], [("Limestone", st)], mount="ground", style=("classical",))


@design("architecture/orders/column_octagon")
def column_octagon():
    c = GRANITE
    def oct_(n, a0, a1, y0, y1):
        return frustum(n, 8, a0, a1, y0, y1, c)
    st = [oct_("plinth", .47, .47, 0, .36), oct_("plinth_lip", .47, .44, .36, .385), oct_("fillet", .43, .43, .38, .41),
          oct_("swell", .43, .425, .41, .45), oct_("neck", .425, .36, .45, .51), oct_("shaft", .34, .34, .5, 3.08),
          oct_("necking", .365, .365, 3.04, 3.09), oct_("flare", .34, .41, 3.14, 3.23), oct_("cap", .43, .43, 3.22, 3.29), oct_("abacus", .47, .47, 3.29, 3.4),
          oct_("under", .34, .34, 3.07, 3.15)]
    return done("Mass: a complete eight-sided column of dark polished granite 3.4 m high: tall plinth, stepped splayed base, plain shaft, necking and a flaring cap with abacus. Crisp edges.",
                "column", ["octagonal column", "granite column", "eight sided pillar", "pillar"], [("Granite", st)], mount="ground")


# ---------------------------------------------------------------- arch and fanlight
@design("architecture/arches/arch_wedge_stones")
def arch_wedge():
    c, ri, ro, n = LIME, .9, 1.28, 13
    def ring_(nm, a, b, d):
        return grp(nm, [disc("o", [0, 0, 0], b, d, c), disc("i", [0, 0, 0], a, d+.2, LIME_D, mode="sub")])
    joints = lambda w: grp("joints", [box("j", [0, 0, 0], [w, .62, .7], LIME_D, repeat=rad(2*n, (ri+ro)/2, "z"))], rotate=[0, 0, 90/n], mode="sub")
    stones = grp("stones", [ring_("back", ri, ro, .36), ring_("face", ri+.04, ro-.1, .42), ring_("boss", ri+.1, ro-.14, .45), joints(.022),
                            box("upper", [0, ro/2, 0], [2*ro+.1, ro, .7], c, mode="intersect")])
    h = math.tan(math.radians(90/n))
    wedge = lambda nm, r0, r1, k, d: poly(nm, [(-r0*h*k, r0), (r0*h*k, r0), (r1*h*k, r1), (-r1*h*k, r1)], -d/2, d/2, c)
    st = [stones, wedge("gap", ri-.02, ro+.06, 1.1, .47), wedge("key", ri-.04, ro+.1, .92, .5), wedge("key_face", ri+.02, ro+.07, .5, .55)]
    st[1]["mode"] = "sub"
    return done("Mass: a half ring of thirteen separate wedge stones over a 1.8 m opening, each with two raised stepped faces, and a taller stepped keystone. Cut: open joints.",
                "arch", ["stone arch", "wedge stone arch", "door arch", "voussoirs"], [("Limestone", st)], setting=("town",))


@design("architecture/windows/fanlight_sunburst_stone")
def fanlight():
    c, R, y = LIME, .9, .12
    def half(nm, kids, **k):
        return grp(nm, [*kids, box("upper", [0, R/2, .1], [2*R+.1, R, .4], c, mode="intersect")], at=[0, y, 0], **k)
    st = [slab("sill", 2*R, 0, y, 0, .16, c), slab("sill_lip", 2*R-.04, y-.035, y, 0, .18, c),
          half("ground", [disc("g", [0, 0, .025], R-.05, .05, LIME_D)]),
          half("frame", [disc("o", [0, 0, .07], R, .14, c), disc("i", [0, 0, .07], R-.11, .3, c, mode="sub")]),
          half("bead", [zring("b", [0, 0, .11], R-.125, .022, c)]),
          half("hub", [disc("d", [0, 0, .07], .27, .14, c), disc("moat", [0, 0, .15], .22, .05, LIME_D, mode="sub"), disc("boss", [0, 0, .075], .17, .15, c, round=.12),
                       box("tick", [0, 0, .12], [.012, .05, .05], c, repeat=rad(28, .2, "z"))])]
    rays = [(a, .25, .745, .07) for a in (0, -28, 28, -56, 56)]+[(a, .25, .65, .058) for a in (-14, 14, -42, 42, -70, 70)]+[(-83, .25, .72, .05), (83, .25, .72, .05)]
    br = [grp("rays", [sunburst("fan", [0, y, 0], rays, .045, .12, GOLD), box("above_sill", [0, y+R/2, .08], [2*R, R, .2], GOLD, mode="intersect")])]
    return done("Mass: a blind half round stone fanlight 1.8 m wide: sill, moulded archivolt with a bead, sunk ground, a half round hub with a ring of ticks. Added in gilt: thirteen creased pointed rays, long and short.",
                "fanlight", ["sunburst fanlight", "overdoor", "half round relief", "sunburst relief"], [("Limestone", st), ("Brass", br)], style=("streamline",))


# ---------------------------------------------------------------- bronze panels
def bronze_plate(W, H):
    return [slab("back", W, 0, H, 0, .05, BRZ_D), grp("frame", [slab("o", W, 0, H, .03, .095, BRZ, round=.01), slab("i", W-.09, .045, H-.045, 0, .3, BRZ, mode="sub")]),
            grp("inner_line", [slab("o", W-.13, .065, H-.065, .03, .062, BRZ), slab("i", W-.16, .08, H-.08, 0, .3, BRZ, mode="sub")])]


def feather(n, base, ang, ln, w, z, c=BRZ, d=.055):
    """Flat rounded feather hanging from `base`, turned outward by `ang` degrees from straight down, with a quill groove."""
    return grp(n, [box("vane", [0, -ln/2, 0], [w, ln, d], c, round=.5), box("quill", [0, -ln*.52, d/2], [.008, ln*.72, .016], BRZ_D, mode="sub")],
               at=r5([base[0], base[1], z]), rotate=[0, 0, ang])


@design("architecture/reliefs/panel_eagle")
def panel_eagle():
    W, H, c = 1.4, .82, BRZ
    st = bronze_plate(W, H)
    wing = []
    # primaries: stepped, turning from hanging to flying outward
    for i, (x, y, a, ln) in enumerate(((.22, .55, 18, .26), (.265, .57, 30, .28), (.31, .59, 41, .28), (.355, .605, 52, .27), (.4, .62, 62, .25), (.45, .63, 72, .21), (.5, .645, 83, .14))):
        wing.append(feather(f"long{i}", (x, y), a, ln, .07, .058+.003*i))
    for i, (x, y, a, ln) in enumerate(((.085, .53, 2, .2), (.13, .545, 8, .22), (.18, .55, 14, .23))):
        wing.append(feather(f"inner{i}", (x, y), a, ln, .056, .06+.003*i))
    for i in range(8):
        x = .11+.048*i
        wing.append(feather(f"cov{i}", (x, .555+.017*i), 8+9*i, .13-.004*i, .05, .082+.002*i))
    wing.append(stem("arm", [(.04, .52, .045), (.17, .6, .038), (.32, .635, .03), (.45, .665, .024), (.57, .705, .012)], .092, c))
    st.append(grp("wings", wing, mirror="x"))
    body = [ball("chest", [0, .43, .08], [.17, .3, .13], c), ball("belly", [0, .33, .075], [.12, .24, .1], c, blend=.04),
            ball("neck", [0, .57, .085], [.09, .18, .09], c, blend=.04), ball("head", [.012, .65, .095], [.09, .085, .09], c, blend=.025),
            rod_("beak", (.04, .66, .105), (.11, .645, .105), .022, c), rod_("hook", (.105, .647, .105), (.112, .612, .1), .012, c),
            ball("eye", [.03, .665, .14], [.02, .02, .02], BRZ_D, mode="sub"),
            chevrons("breast", .2, .27, .2, .07, .01, .12, .2, BRZ_D, rows=4, dy=.055, down=True, mode="sub", ylim=(-.02, .24))]
    st.append(grp("bird", body))
    st += [feather(f"tail{i}", (.014*i, .27), 13*i, .2-.018*abs(i), .055, .066-.004*abs(i)) for i in range(-3, 4)]
    st += [grp("talons", [rod_("leg", (.05, .3, .1), (.11, .22, .11), .024, c), rod_("toe_a", (.11, .22, .11), (.155, .2, .09), .012, c), rod_("toe_b", (.11, .22, .11), (.12, .17, .09), .012, c)], mirror="x"),
           box("rivet", [.59, .13, .055], [.035, .035, .03], c, round=.8, mirror="x")]
    return done("Mass: a framed bronze plate. Added in high relief: an eagle with spread wings in three stepped ranks of feathers on a curved wing bone, a full rounded body with chevron breast feathers, head in profile, fanned tail and talons; two rivets.",
                "relief", ["eagle panel", "eagle plaque", "bronze plaque", "wall panel", "bird relief"], [("Bronze", st)], setting=("town", "office"), depicts="eagle")


def rod_(n, a, b, r, c, **k):
    return {"name": n, "brush": "cylinder", "from": r5(a), "to": r5(b), "radius": r, "round": 1, "color": c, "blend": k.pop("blend", 0), **k}


@design("architecture/reliefs/panel_speed")
def panel_speed():
    W, H, c = 1.4, .8, BRZ
    st = bronze_plate(W, H)
    def arc(n, r, t, x, z):
        return grp(n, [disc("o", [x, .4, z/2+.02], r+t/2, z-.04, c), disc("i", [x, .4, .1], r-t/2, .3, c, mode="sub"), box("right", [x+.2, .4, .05], [.4, .7, .3], c, mode="intersect")])
    st += [arc("arc_out", .255, .034, .17, .095), arc("arc_in", .19, .028, .17, .082)]
    for i, (y, x0, x1, t) in enumerate(((.655, -.24, .175, .034), (.59, -.42, .175, .028), (.535, -.52, -.05, .02), (.455, -.6, -.1, .03), (.385, -.55, -.15, .02),
                                        (.335, -.62, -.12, .028), (.27, -.46, -.05, .02), (.21, -.5, .175, .028), (.145, -.4, .175, .034))):
        st.append(slab(f"line{i}", x1-x0, y-t/2, y+t/2, .03, .09 if t > .025 else .075, c, x=(x0+x1)/2, round=.3))
    bird = [ball("body", [.12, .385, .09], [.52, .14, .14], c), ball("breast", [.22, .39, .09], [.26, .15, .13], c, blend=.04),
            ball("head", [.38, .415, .1], [.14, .1, .11], c, blend=.04),
            ridged("beak", [(.42, .375), (.585, .395), (.42, .445)], .05, .13, .1, .001, c),
            ball("eye", [.4, .435, .16], [.025, .022, .03], BRZ_D, mode="sub"),
            box("cheek", [.335, .4, .16], [.012, .12, .05], BRZ_D, mode="sub", rotate=[0, 0, -30])]
    st.append(grp("bird", bird))
    st += [poly("wing", [(-.3, .5), (.2, .4), (.24, .47), (.1, .525)], .05, .15, c), poly("wing_mid", [(-.24, .44), (.18, .385), (.2, .42), (-.02, .47)], .05, .165, c),
           poly("wing_low", [(-.2, .25), (.16, .345), (.1, .395), (-.04, .36)], .05, .13, c), poly("tail", [(-.36, .34), (-.1, .36), (-.08, .405), (-.3, .395)], .05, .11, c)]
    st += [box("wing_line", [-.04, .475, .16], [.34, .01, .03], BRZ_D, mode="sub", rotate=[0, 0, -12]), box("low_line", [-.01, .33, .14], [.22, .009, .03], BRZ_D, mode="sub", rotate=[0, 0, 22])]
    return done("Mass: a framed bronze plate. Added: a streaking bird facing right with swept stepped wings and tail, long speed lines behind it, two half rings sweeping round its head and joining the top and bottom lines.",
                "relief", ["speed panel", "streamline plaque", "bronze plaque", "bird relief", "wall panel"], [("Bronze", st)], setting=("town", "office"), depicts="bird")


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
