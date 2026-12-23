"""Form-rule rework of batch 18 (sk_18.py): die-cast shells, grown fins and brackets, stepped bezels with reflectors, no colour marks. Lit surfaces are the lightest colour, framed by a dark reflector. Run: python tools/designs/sk_r18.py [id ...]"""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from scifi_kit import HULL, HULL_L, HULL_D, FRAME, DARK, RUBBER, STEEL, ACCENT, bolt
from sk_07 import pivot, clip_box
from sk_r07 import foot, shell

ROOT = pathlib.Path(__file__).resolve().parents[2] / "scifi_kitbash/parts/lights"
HOT, CORE = "#fff0c0", "#fffbe6"                       # ring round the emitter, the emitter itself                       # lit face and filament: the renderer darkens front faces, LIGHT alone reads tan
RED, RED_D = "#c23a2c", "#8a2a24"                      # red lens and its grooves

def new(): return {k: [] for k in ("Hull", "Frame", "Metal", "Rubber", "Glass", "Light", "Accent")}

def gland(P, n, at, axis, r=.022):
    """Cable gland: threaded collar and hex nut, pointing along `axis` out of the face at `at`."""
    i = "xyz".index(axis[-1]); s = -1 if axis[0] == "-" else 1
    def p(d): q = list(at); q[i] += s*d; return q
    P["Metal"].append(cyl(n+"_collar", p(.012), r*1.25, .026, STEEL, axis=axis[-1], round=.15))
    P["Frame"].append(S("polygon", n+"_nut", p(.035), [2*r, .03, 2*r], FRAME, points=6, axis=axis[-1]))

def cable(P, n, pts, r=.016):
    P["Rubber"].append({"name": n, "points": [[*p, r] for p in pts], "color": RUBBER, "blend": 0, "curvature": .7})


def zlathe(n, at, prof, c, **k): return lathe(n, at, prof, c, rotate=[90, 0, 0], **k)
def tube(n, y0, y1, ro, ri, c, **k):
    """Ring round the y axis."""
    return grp(n, [cyl("o", [0, (y0+y1)/2, 0], ro, y1-y0, c, round=.2), cyl("i", [0, (y0+y1)/2, 0], ri, y1-y0+.05, c, mode="sub")], **k)

def base_casting(n, flange_t, nfin, r, prof_y, prof, fin, boss_y, boss_x):
    """Finned die-cast lamp base on y = 0: flat flange, turned body, radial fins and the gland boss grown out of it."""
    fx, fy, fw, fh, ft = fin
    return grp(n, [cyl("flange", [0, flange_t/2, 0], r, flange_t, HULL, round=.12),
                   lathe("body", [0, prof_y, 0], prof, HULL) | {"blend": .012},
                   grp("fins", [box("fin", [fx, fy, 0], [fw, fh, ft], HULL, round=.45)], repeat=rad(nfin, 0, "y"), blend=.006),
                   cyl("gland_boss", [-boss_x+.03, boss_y, 0], .036, .06, HULL, axis="x", round=.15, blend=.008)])


def beacon_caged():
    P = new(); H, F, M, Li = P["Hull"], P["Frame"], P["Metal"], P["Light"]
    H.append(base_casting("base_casting", .05, 12, .2, .1, [[.168, -.06], [.152, -.02], [.148, .02], [.155, .06]], (.165, .09, .06, .092, .022), .1, .19))
    M.append(grp("flange_bolts", [cyl("nut", [0, .056, 0], .014, .022, STEEL, round=.3)], repeat=rad(6, .178, "y"), rotate=[0, 15, 0]))
    F.append(grp("collar", [cyl("lower", [0, .175, 0], .165, .04, FRAME, round=.15), cyl("step", [0, .205, 0], .15, .03, FRAME, round=.15),
                            cyl("well", [0, .24, 0], .122, .07, DARK, mode="sub")]))
    F.append(grp("reflector", [cyl("floor", [0, .195, 0], .125, .025, DARK), lathe("dish", [0, .215, 0], [[.108, -.015], [.116, 0], [.124, .012]], STEEL),
                               cyl("seat", [0, .23, 0], .109, .08, STEEL, mode="sub")]))
    Li.append(lathe("lens", [0, .325, 0], [[.104, -.125], [.108, .02], [.098, .065], [.068, .1], [0, .12]], CORE))
    Li.append(grp("lens_ribs", [cyl("rib", [0, 0, 0], .114, .012, HOT, round=.5)], at=[0, .285, 0], repeat=lin(ny=4, sy=.032)))
    # cage: one welded wire piece, posts and crown running into their rings
    arch = grp("arch_shell", [ball("o", [0, .34, 0], .29, STEEL), ball("i", [0, .34, 0], .254, STEEL, mode="sub"),
                              box("top_half", [0, .44, 0], [.4, .2, .4], STEEL, mode="intersect")])
    keep = grp("keep", [box("blade", [0, .42, 0], [.4, .24, .018], STEEL, repeat=rad(3, 0, "y"))], mode="intersect")
    M.append(grp("cage", [tube("foot_ring", .212, .236, .154, .126, STEEL),
                          grp("posts", [box("post", [.136, .285, 0], [.018, .12, .018], STEEL, round=.4)], repeat=rad(6, 0, "y"), blend=.007),
                          tube("hoop_low", .264, .282, .145, .127, STEEL, blend=.007),
                          tube("hoop_top", .336, .354, .145, .127, STEEL, blend=.007),
                          grp("crown", [arch, keep], blend=.007),
                          cyl("crown_boss", [0, .48, 0], .046, .028, STEEL, round=.2, blend=.008)]))
    M.append(cyl("crown_cap", [0, .5, 0], .028, .018, STEEL, round=.3))
    M.append(grp("cage_screws", [cyl("nut", [.14, .238, 0], .008, .012, DARK, round=.3)], repeat=rad(6, 0, "y"), rotate=[0, 30, 0]))
    gland(P, "gland", [-.19, .1, 0], "-x")
    cable(P, "lead", [[-.23, .1, 0], [-.265, .08, 0], [-.255, .016, .02]])
    return P


def beacon_red():
    P = new(); H, F, M, Li, Gl = P["Hull"], P["Frame"], P["Metal"], P["Light"], P["Glass"]
    H.append(base_casting("base_casting", .045, 8, .2, .085, [[.182, -.048], [.168, -.02], [.163, .015], [.168, .04]], (.175, .072, .04, .08, .034), .082, .205))
    M.append(grp("flange_bolts", [cyl("nut", [0, .05, 0], .015, .022, STEEL, round=.3)], repeat=rad(8, .183, "y"), rotate=[0, 22.5, 0]))
    F.append(grp("bezel", [cyl("lower", [0, .137, 0], .163, .03, FRAME, round=.15), cyl("step", [0, .158, 0], .15, .024, FRAME, round=.15),
                           cyl("well", [0, .19, 0], .124, .07, DARK, mode="sub")]))
    Gl.append(grp("lens", [lathe("dome", [0, .29, 0], [[.12, -.14], [.12, .04], [.108, .09], [.072, .125], [0, .14]], RED),
                           box("grooves", [0, .2475, 0], [.5, .011, .5], RED_D, mode="seam", blend=.008, repeat=lin(ny=4, sy=.045))]))
    wires = []
    for i, a in enumerate((65, 155)):
        u, w = math.cos(math.radians(a)), math.sin(math.radians(a))
        pts = [(-.14, .176), (-.142, .31), (-.11, .41), (0, .452), (.11, .41), (.142, .31), (.14, .176)]
        wires.append({"name": f"hoop{i}", "points": [[x*u, y, x*w, .009] for x, y in pts], "color": STEEL, "blend": .008, "curvature": .8})
    M.append(grp("cage", [tube("foot_ring", .166, .192, .154, .128, STEEL), *wires, cyl("crown_boss", [0, .45, 0], .03, .026, STEEL, round=.3, blend=.008)]))
    M.append(grp("cage_screws", [cyl("nut", [.141, .194, 0], .008, .012, DARK, round=.3)], repeat=rad(4, 0, "y"), rotate=[0, -20, 0]))
    gland(P, "gland", [-.205, .082, 0], "-x")
    cable(P, "lead", [[-.245, .082, 0], [-.28, .068, .02], [-.27, .016, .05]])
    return P


def floodlight_flat():
    P = new(); H, F, M, Li = P["Hull"], P["Frame"], P["Metal"], P["Light"]
    w, h, y = .56, .34, .36
    H.append(grp("housing", [
        shell("body", [0, y, -.01], [w-.03, h-.02, .21], .055, HULL, soft=.018, extra=[
            box("slope_top", [0, h/2+.03, -.1], [1, .16, .3], HULL, mode="sub", rotate=[-28, 0, 0], blend=.018),
            box("slope_bot", [0, -h/2-.03, -.1], [1, .16, .3], HULL, mode="sub", rotate=[28, 0, 0], blend=.018)]),
        box("fin", [0, y, -.128], [.022, .21, .095], HULL, round=.4, repeat=lin(nx=8, sx=.056), blend=.006),
        box("gland_boss", [.14, .232, -.11], [.075, .065, .09], HULL, round=.3, blend=.01),
        cyl("pin_boss", [w/2-.015, y, -.03], .066, .05, HULL, axis="x", round=.15, mirror="x", blend=.008),
        box("well", [0, y, .11], [w-.11, h-.11, .1], DARK, mode="sub")]))
    # stepped bezel, bolted to the casting
    H.append(grp("bezel", [clip_box("flange", [0, 0, .1], [w, h, .04], .045, HULL_L), clip_box("lip", [0, 0, .128], [w-.06, h-.06, .032], .035, HULL_L),
                           box("window", [0, 0, .14], [w-.115, h-.105, .14], DARK, mode="sub", round=.08)], at=[0, y, 0]))
    F.append(grp("reflector", [box("block", [0, y, .08], [w-.105, h-.1, .05], DARK),
                               grp("troughs", [cyl("trough", [0, 0, 0], .036, .41, STEEL, axis="x")], at=[0, y, .128], repeat=lin(ny=3, sy=.072), mode="sub")]))
    Li.append(box("strip_rings", [0, y, .095], [.4, .036, .012], HOT, round=.3, repeat=lin(ny=3, sy=.072)))
    Li.append(box("strips", [0, y, .102], [.38, .022, .012], CORE, round=.4, repeat=lin(ny=3, sy=.072)))
    M.append(grp("bezel_screws", [bolt("s", [w/2-.017, h/2-.075, .12], .01, mirror="xy")], at=[0, y, 0]))
    # U bracket and its foot: one welded piece
    H.append(grp("bracket", [box("arm", [.305, .235, -.09], [.035, .32, .06], HULL, round=.3, rotate=[26, 0, 0]),
                             cyl("eye", [.305, y, -.03], .05, .037, HULL, axis="x", round=.15, blend=.008),
                             grp("tilt_arc", [cyl("disc", [.305, y, -.03], .095, .03, HULL, axis="x", round=.15),
                                              box("sector", [.305, y-.05, -.09], [.2, .19, .12], HULL, mode="intersect")], blend=.01),
                             grp("slot", [cyl("o", [.305, y, -.03], .075, .2, DARK, axis="x"), cyl("i", [.305, y, -.03], .058, .3, DARK, axis="x", mode="sub"),
                                          box("span", [.305, y, -.11], [.3, .07, .11], DARK, mode="intersect")], mode="sub"),
                             box("crossbar", [0, .1, -.155], [.645, .055, .055], HULL, round=.35, blend=.012),
                             box("stem", [0, .062, -.152], [.12, .07, .065], HULL, round=.2, blend=.016)], mirror="x"))
    H.append(box("foot", [0, .02, -.13], [.3, .04, .2], HULL_D, round=.15))
    M.append(grp("foot_bolts", [cyl("nut", [.11, .045, -.07], .018, .022, STEEL, round=.3)], mirror="x"))
    P["Accent"].append(cyl("lock_knob", [.33, y-.01, -.097], .019, .03, ACCENT, axis="x", round=.3, mirror="x"))
    pivot("tilt_pin", [.318, y, -.03], .032, .02, F, M)
    gland(P, "gland", [.14, .232, -.155], "-z")
    cable(P, "lead", [[.14, .232, -.19], [.16, .17, -.24], [.12, .05, -.25], [.08, .025, -.2]])
    return P


def floodlight_led():
    P = new(); H, F, M, Li = P["Hull"], P["Frame"], P["Metal"], P["Light"]
    w, h, y = .52, .38, .42
    H.append(grp("housing", [
        shell("body", [0, y, .01], [w-.02, h-.01, .13], .08, HULL, soft=.018),
        shell("back", [0, y, -.065], [w-.1, h-.09, .07], .05, HULL, soft=.012, blend=.016),
        box("fin", [0, y, -.122], [.02, h-.11, .075], HULL, round=.45, repeat=lin(nx=8, sx=.05), blend=.006),
        cyl("gland_boss", [.12, y-h/2+.012, -.02], .037, .04, HULL, round=.2, blend=.008),
        box("well", [0, y, .1], [w-.08, h-.08, .08], DARK, mode="sub", round=.1)]))
    H.append(grp("bezel", [clip_box("frame", [0, 0, .088], [w-.02, h-.02, .034], .055, HULL_L),
                           box("window", [0, 0, .1], [w-.09, h-.09, .1], DARK, mode="sub", round=.12)], at=[0, y, 0]))
    def grid(n, kids, z): return grp(n, [grp("row", kids, repeat=lin(nx=3, sx=.14))], at=[0, y, z], repeat=lin(ny=2, sy=.135))
    F.append(grid("cups", [cyl("o", [0, 0, 0], .065, .048, FRAME, axis="z", round=.1), zlathe("cone", [0, 0, .006], [[.026, -.022], [.04, 0], [.056, .024]], STEEL, mode="sub")], .074))
    Li.append(grid("emitters", [cyl("ring", [0, 0, 0], .034, .012, HOT, axis="z", round=.3), cyl("led", [0, 0, .007], .024, .012, CORE, axis="z", round=.5)], .063))
    M.append(grp("face_screws", [bolt("s", [w/2-.028, .07, .105], .011, mirror="xy")], at=[0, y, 0]))
    # U yoke and its block foot: two castings
    F.append(grp("yoke", [box("cheek", [.29, .29, -.02], [.035, .27, .07], FRAME, round=.3),
                          cyl("eye", [.29, y, -.02], .057, .039, FRAME, axis="x", round=.15, blend=.008),
                          box("knee", [.25, .165, -.02], [.11, .037, .07], FRAME, round=.25, rotate=[0, 0, 40], blend=.012),
                          box("bar", [0, .135, -.02], [.45, .04, .07], FRAME, round=.25, blend=.012),
                          cyl("boss", [.262, y, -.02], .045, .03, FRAME, axis="x", round=.1, blend=.006)], mirror="x"))
    pivot("tilt_pin", [.306, y, -.02], .032, .02, F, M)
    H.append(grp("base", [box("plate", [0, .022, -.02], [.26, .044, .17], HULL_D, round=.15),
                          box("block", [0, .078, -.02], [.11, .08, .1], HULL_D, round=.2, blend=.016)]))
    M.append(cyl("block_pin", [0, .082, .032], .022, .02, STEEL, axis="z", round=.3))
    M.append(grp("foot_bolts", [cyl("nut", [.095, .049, .03], .016, .022, STEEL, round=.3)], mirror="x"))
    gland(P, "gland", [.12, y-h/2-.008, -.02], "-y")
    cable(P, "lead", [[.12, .175, -.02], [.14, .1, -.08], [.08, .08, -.075], [.03, .08, -.05]])
    return P


def light_recessed():
    P = new(); H, F, M, Li = P["Hull"], P["Frame"], P["Metal"], P["Light"]
    H.append(grp("plate", [box("slab", [0, 0, .025], [.56, .56, .05], HULL, round=.04),
                           box("clip", [.28, .28, .03], [.09, .09, .3], HULL, mode="sub", rotate=[0, 0, 45], mirror="xy"),
                           cyl("collar", [0, 0, .06], .252, .03, HULL, axis="z", round=.3, blend=.012),
                           grp("webs", [box("web", [0, .27, .056], [.04, .12, .022], HULL, round=.4)], repeat=rad(4, 0, "z"), rotate=[0, 0, 45], blend=.008),
                           cyl("bolt_boss", [.215, .215, .056], .042, .022, HULL, axis="z", round=.2, mirror="xy", blend=.008),
                           cyl("bore", [0, 0, .12], .19, .22, DARK, axis="z", mode="sub")]))
    H.append(grp("bezel", [cyl("flange", [0, 0, .085], .232, .026, HULL_L, axis="z", round=.2), cyl("lip", [0, 0, .106], .206, .024, HULL_L, axis="z", round=.25),
                           zlathe("mouth", [0, 0, .1], [[.168, -.035], [.188, .022]], HULL_L, mode="sub")]))
    M.append(grp("bezel_screws", [cyl("nut", [0, 0, .1], .01, .012, STEEL, axis="z", round=.3)], repeat=rad(8, .219, "z")))
    F.append(grp("cone", [cyl("fill", [0, 0, .048], .192, .08, FRAME, axis="z"),
                          zlathe("dish", [0, 0, .06], [[.09, -.038], [.135, -.022], [.162, .004], [.176, .042]], STEEL, mode="sub")]))
    M.append(grp("lamp_ring", [cyl("o", [0, 0, .03], .12, .022, STEEL, axis="z", round=.2), cyl("i", [0, 0, .03], .103, .1, STEEL, axis="z", mode="sub")]))
    Li.append(cyl("ring", [0, 0, .024], .105, .02, HOT, axis="z", round=.2))
    Li.append(ball("lamp", [0, 0, .03], [.15, .15, .05], CORE))
    M.append(grp("corner_bolts", [bolt("b", [.215, .215, .067], .022, mirror="xy")]))
    gland(P, "gland", [.1, -.278, .028], "-y", r=.018)
    cable(P, "lead", [[.1, -.3, .028], [.11, -.34, .028], [.15, -.34, .012]], .012)
    return P


def spotlight_round():
    P = new(); H, F, M, Li = P["Hull"], P["Frame"], P["Metal"], P["Light"]
    y = .45
    foot(.17, F, M, h=.05)
    def corner(x, y0, c): return box("mitre", [x, y0, -.02], [c*2**.5, c*2**.5, .3], FRAME, rotate=[0, 0, 45], mode="sub", mirror="x")
    F.append(grp("yoke_casting", [
        grp("yoke", [box("outer", [0, .32, -.02], [.515, .3, .07], FRAME, round=.2), corner(.2575, .17, .075),
                     grp("inside", [box("gap", [0, .415, -.02], [.445, .4, .2], FRAME), corner(.2225, .215, .058)], mode="sub", blend=.01)]),
        cyl("stem", [0, .157, -.01], .052, .07, FRAME, round=.1, blend=.016),
        cyl("eye", [.24, y, -.02], .057, .037, FRAME, axis="x", round=.15, mirror="x", blend=.008)]))
    F.append(grp("pin_boss", [cyl("boss", [.208, y, -.02], .05, .04, FRAME, axis="x", round=.1)], mirror="x"))
    pivot("tilt_pin", [.256, y, -.02], .032, .02, F, M)
    brow = grp("brow", [cyl("o", [0, 0, .195], .222, .09, HULL, axis="z", round=.1), cyl("i", [0, 0, .195], .204, .2, HULL, axis="z", mode="sub"),
                        box("top", [0, .24, .2], [.6, .24, .2], HULL, mode="intersect"),
                        box("rake", [0, .068, .323], [.6, .3, .3], HULL, mode="sub", rotate=[40, 0, 0])], blend=.008)
    H.append(grp("drum", [cyl("can", [0, 0, .02], .2, .17, HULL, axis="z", round=.2),
                          zlathe("tail", [0, 0, -.13], [[.12, -.085], [.155, -.06], [.17, -.02], [.175, .08]], HULL) | {"blend": .016},
                          cyl("fin", [0, 0, -.115], .2, .018, HULL, axis="z", round=.45, repeat=lin(nz=3, sz=.038), blend=.006),
                          box("lug", [0, .195, -.005], [.12, .06, .13], HULL, round=.3, blend=.014),
                          cyl("bore", [0, 0, .14], .182, .2, DARK, axis="z", mode="sub")], at=[0, y, 0]))
    H.append(grp("bezel", [cyl("flange", [0, 0, .117], .218, .032, HULL_L, axis="z", round=.2), cyl("lip", [0, 0, .142], .204, .03, HULL_L, axis="z", round=.25),
                           zlathe("mouth", [0, 0, .135], [[.168, -.035], [.186, .023]], HULL_L, mode="sub"),
                           cyl("throat", [0, 0, .08], .168, .1, HULL_L, axis="z", mode="sub"), brow], at=[0, y, 0]))
    F.append(grp("reflector", [cyl("o", [0, y, .08], .183, .09, FRAME, axis="z"),
                               zlathe("dish", [0, y, .09], [[.08, -.045], [.13, -.026], [.158, .002], [.172, .04]], STEEL, mode="sub")]))
    Li.append(cyl("ring", [0, y, .055], .098, .022, HOT, axis="z", round=.2))
    Li.append(ball("lamp", [0, y, .064], [.15, .15, .06], CORE))
    M.append(grp("lens_ring", [cyl("o", [0, y, .064], .11, .016, STEEL, axis="z", round=.2), cyl("i", [0, y, .064], .092, .1, STEEL, axis="z", mode="sub")]))
    M.append(grp("bezel_screws", [cyl("nut", [0, 0, 0], .008, .014, STEEL, axis="z", round=.3)], at=[0, y, .134], repeat=rad(8, .211, "z")))
    H.append(box("top_cover", [0, y+.228, -.01], [.09, .016, .09], HULL_L, round=.35))
    M.append(grp("cover_bolts", [cyl("nut", [.03, y+.238, .018], .007, .01, STEEL, round=.3)], mirror="x"))
    F.append(cyl("back_cap", [0, y, -.222], .09, .035, FRAME, axis="z", round=.25))
    M.append(grp("cap_bolts", [cyl("nut", [0, 0, 0], .009, .014, STEEL, axis="z", round=.3)], at=[0, y, -.242], repeat=rad(4, .068, "z"), rotate=[0, 0, 45]))
    gland(P, "gland", [0, y-.025, -.238], "-z")
    cable(P, "lead", [[0, y-.025, -.27], [0, .34, -.31], [0, .2, -.2], [0, .14, -.04]])
    return P


ABOUT = {
    "beacon_caged": "Caged beacon. Die-cast finned base with bolted flange and gland boss; ribbed lit lens on a dished reflector inside a welded steel cage (ring, posts, two hoops, crown). Stands on its flange.",
    "beacon_red": "Warning beacon. Die-cast finned base with bolted flange, stepped bezel, red grooved dome in a welded two-wire cage screwed down by its ring. Cable gland on the side. Stands on its flange.",
    "floodlight_flat": "Floodlight. Die-cast wedge housing with grown-on fins, stepped bolted bezel, three lamp strips at the bottom of trough reflectors, welded U bracket with tilt lock knobs on a bolted foot.",
    "floodlight_led": "LED work light. Die-cast faceted housing with grown-on fins, stepped bezel, six emitters in coned reflectors, cast U yoke on pins over a cast block foot.",
    "light_recessed": "Recessed lamp. Cast plate, back flat on z=0, webbed to four bolt bosses, stepped bolted bezel, deep dished reflector with a domed lamp.",
    "spotlight_round": "Searchlight. Turned die-cast drum with cooling fins and cast brow, stepped screwed bezel, lamp in a deep dish, cast yoke on pins over a bolted swivel foot."
}
ROUGH = {"Hull": (.55, .6), "Frame": (.6, .7), "Metal": (.3, 1), "Rubber": (.9, 0), "Glass": (.1, .2), "Light": (.4, 0), "Accent": (.5, 0)}

if __name__ == "__main__":
    for i in sys.argv[1:] or ABOUT:
        d = ROOT / i / "candidates"
        nums = [int(p.stem[1:]) for p in d.glob("c*.json")]
        out = d / f"c{max(nums, default=0) + 1:02d}.json"
        json.dump({"about": ABOUT[i], "layers": [L(n, v, *ROUGH[n]) for n, v in globals()[i]().items() if v]}, open(out, "w"), indent=1)
        print(i, out.name)
