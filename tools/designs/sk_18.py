"""scifi_kitbash lights, batch 18. Lit surfaces are the lightest colour, framed by a dark reflector. Run: python tools/designs/sk_18.py [id ...]"""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from scifi_kit import HULL, HULL_L, HULL_D, FRAME, DARK, RUBBER, STEEL, ACCENT, bolt
from sk_07 import foot, pivot, clip_box

ROOT = pathlib.Path(__file__).resolve().parents[2] / "scifi_kitbash/parts/lights"
HOT, CORE = "#fff0c0", "#fffbe6"                       # ring round the emitter, the emitter itself                       # lit face and filament: the renderer darkens front faces, LIGHT alone reads tan
RED, RED_D, PANEL = "#c23a2c", "#8a2a24", "#ee8a6e"    # red lens, its grooves, the reflector turning inside it

def new(): return {k: [] for k in ("Hull", "Frame", "Metal", "Rubber", "Glass", "Light", "Accent")}

def gland(P, n, at, axis, r=.022):
    """Cable gland: threaded collar and hex nut, pointing along `axis` out of the face at `at`."""
    i = "xyz".index(axis[-1]); s = -1 if axis[0] == "-" else 1
    def p(d): q = list(at); q[i] += s*d; return q
    P["Metal"].append(cyl(n+"_collar", p(.012), r*1.25, .026, STEEL, axis=axis[-1], round=.15))
    P["Frame"].append(S("polygon", n+"_nut", p(.035), [2*r, .03, 2*r], FRAME, points=6, axis=axis[-1]))

def cable(P, n, pts, r=.016):
    P["Rubber"].append({"name": n, "points": [[*p, r] for p in pts], "color": RUBBER, "blend": 0, "curvature": .7})


def beacon_caged():
    P = new(); H, F, M, Li = P["Hull"], P["Frame"], P["Metal"], P["Light"]
    H.append(grp("base_ring", [cyl("flange", [0, .025, 0], .2, .05, HULL, round=.2), box("ring_line", [0, .025, 0], [.6, .006, .6], DARK, mode="seam", blend=.006)]))
    H.append(cyl("base", [0, .1, 0], .15, .12, HULL, round=.08))
    H.append(grp("fins", [box("fin", [.165, .09, 0], [.06, .1, .022], HULL, round=.15)], repeat=rad(12, 0, "y")))
    M.append(grp("flange_bolts", [cyl("nut", [0, .056, 0], .014, .022, STEEL, round=.3)], repeat=rad(6, .178, "y"), rotate=[0, 15, 0]))
    F.append(cyl("collar", [0, .18, 0], .16, .05, FRAME, round=.2))
    F.append(grp("reflector", [cyl("cup", [0, .215, 0], .138, .04, DARK, round=.1)]))
    Li.append(lathe("lens", [0, .325, 0], [[.108, -.1], [.108, .02], [.098, .065], [.068, .1], [0, .12]], CORE))
    Li.append(grp("lens_ribs", [cyl("rib", [0, 0, 0], .114, .012, HOT, round=.5)], at=[0, .285, 0], repeat=lin(ny=4, sy=.032)))
    for y in (.245, .345):
        M.append(grp(f"hoop{int(y*1000)}", [cyl("o", [0, y, 0], .145, .018, STEEL, round=.3), cyl("i", [0, y, 0], .127, .06, STEEL, mode="sub")]))
    M.append(grp("bars", [box("post", [.136, .27, 0], [.018, .15, .018], STEEL, round=.3)], repeat=rad(6, 0, "y")))
    arch = grp("arch_shell", [ball("o", [0, .34, 0], .29, STEEL), ball("i", [0, .34, 0], .254, STEEL, mode="sub"),
                              box("top_half", [0, .44, 0], [.4, .2, .4], STEEL, mode="intersect")])
    keep = grp("keep", [box("blade", [0, .42, 0], [.4, .24, .018], STEEL, repeat=rad(3, 0, "y"))], mode="intersect")
    M.append(grp("crown", [arch, keep]))
    M.append(cyl("crown_cap", [0, .485, 0], .05, .028, STEEL, round=.3))
    gland(P, "gland", [-.148, .1, 0], "-x")
    cable(P, "lead", [[-.17, .1, 0], [-.215, .08, 0], [-.21, .016, .02]])
    return P


def beacon_red():
    P = new(); H, F, M, Li, Gl = P["Hull"], P["Frame"], P["Metal"], P["Light"], P["Glass"]
    H.append(cyl("flange", [0, .025, 0], .2, .05, HULL, round=.2))
    H.append(cyl("base", [0, .085, 0], .165, .08, HULL, round=.15))
    H.append(grp("ribs", [box("rib", [.175, .065, 0], [.04, .08, .034], HULL, round=.15)], repeat=rad(8, 0, "y")))
    M.append(grp("flange_bolts", [cyl("nut", [0, .056, 0], .015, .022, STEEL, round=.3)], repeat=rad(8, .18, "y"), rotate=[0, 22.5, 0]))
    F.append(cyl("seat", [0, .14, 0], .155, .04, FRAME, round=.2))
    Gl.append(grp("lens", [lathe("dome", [0, .29, 0], [[.12, -.14], [.12, .04], [.108, .09], [.072, .125], [0, .14]], RED),
                           box("grooves", [0, .2475, 0], [.5, .011, .5], RED_D, mode="seam", blend=.008, repeat=lin(ny=4, sy=.045))]))
    def strip(n, r, w, h, c): return grp(n, [cyl("skin", [0, .245, 0], r, h, c), box("keep", [0, .245, .1], [w, h, .2], c, mode="intersect")], rotate=[0, 20, 0])
    Li.append(strip("reflector", .123, .08, .17, PANEL))
    Li.append(strip("emitter", .126, .022, .13, CORE))
    for i, a in enumerate((65, 155)):
        u, w = math.cos(math.radians(a)), math.sin(math.radians(a))
        pts = [(-.142, .14), (-.142, .31), (-.11, .41), (0, .452), (.11, .41), (.142, .31), (.142, .14)]
        M.append({"name": f"hoop{i}", "points": [[x*u, y, x*w, .009] for x, y in pts], "color": STEEL, "blend": 0, "curvature": .8})
    gland(P, "gland", [-.163, .085, 0], "-x")
    cable(P, "lead", [[-.185, .085, 0], [-.23, .07, .02], [-.225, .016, .05]])
    return P


def floodlight_flat():
    P = new(); H, F, M, Li = P["Hull"], P["Frame"], P["Metal"], P["Light"]
    w, h, y = .56, .34, .36
    def wedge(n, c):
        return grp(n, [box("body", [0, 0, -.01], [w-.04, h-.04, .2], c, round=.04),
                       box("slope_top", [0, h/2+.03, -.11], [1, .16, .3], c, mode="sub", rotate=[-30, 0, 0]),
                       box("slope_bot", [0, -h/2-.03, -.11], [1, .16, .3], c, mode="sub", rotate=[30, 0, 0])], at=[0, y, 0])
    H.append(wedge("housing", HULL))
    H.append(grp("bezel", [clip_box("frame", [0, 0, .11], [w, h, .07], .045, HULL_L),
                           box("window", [0, 0, .14], [w-.09, h-.09, .07], HULL_L, mode="sub", round=.08)], at=[0, y, 0]))
    F.append(box("reflector", [0, y, .1], [w-.085, h-.085, .03], DARK))
    Li.append(grp("strip_rings", [box("ring", [0, 0, 0], [.42, .052, .016], HOT, round=.2)], at=[0, y, .12], repeat=lin(ny=3, sy=.072)))
    Li.append(grp("strips", [box("led", [0, 0, 0], [.39, .028, .012], CORE, round=.3)], at=[0, y, .128], repeat=lin(ny=3, sy=.072)))
    M.append(grp("bezel_screws", [bolt("s", [w/2-.028, h/2-.075, .145], .012, mirror="xy")], at=[0, y, 0]))
    H.append(grp("fins", [box("fin", [0, y, -.125], [.022, .2, .1], HULL, round=.1, repeat=lin(nx=8, sx=.056))]))
    F.append(grp("pin_boss", [cyl("boss", [w/2-.01, y, -.03], .06, .05, FRAME, axis="x", round=.15)], mirror="x"))
    # U bracket: side arms from the pins down and back to a bar on a bolted foot
    H.append(grp("bracket", [box("arm", [.305, .235, -.09], [.035, .32, .06], HULL, round=.15, rotate=[26, 0, 0]),
                             cyl("eye", [.305, y, -.03], .048, .035, HULL, axis="x", round=.15),
                             grp("tilt_arc", [cyl("disc", [.305, y, -.03], .095, .03, HULL, axis="x", round=.1),
                                              box("sector", [.305, y-.05, -.09], [.2, .19, .12], HULL, mode="intersect")]),
                             grp("slot", [grp("band", [cyl("o", [.305, y, -.03], .075, .2, FRAME, axis="x"), cyl("i", [.305, y, -.03], .057, .3, FRAME, axis="x", mode="sub")]),
                                          box("span", [.305, y, -.11], [.3, .07, .11], FRAME, mode="intersect")], mode="sub")], mirror="x"))
    M.append(grp("lock_knob", [cyl("knob", [.322, y-.008, -.096], .012, .03, STEEL, axis="x", round=.3)], mirror="x"))
    H.append(box("crossbar", [0, .1, -.155], [.645, .055, .055], HULL, round=.2))
    H.append(box("stem", [0, .06, -.155], [.12, .07, .07], HULL, round=.15))
    H.append(box("foot", [0, .02, -.13], [.3, .04, .2], HULL_D, round=.15))
    M.append(grp("foot_bolts", [cyl("nut", [.11, .045, -.07], .018, .022, STEEL, round=.3)], mirror="x"))
    pivot("tilt_pin", [.318, y, -.03], .032, .02, F, M)
    P["Accent"].append(box("tag", [.12, y+h/2-.022, .142], [.09, .016, .012], ACCENT))
    gland(P, "gland", [.14, .25, -.1], "-z")
    cable(P, "lead", [[.14, .25, -.13], [.16, .2, -.22], [.12, .05, -.25], [.08, .03, -.19]])
    return P


def floodlight_led():
    P = new(); H, F, M, Li = P["Hull"], P["Frame"], P["Metal"], P["Light"]
    w, h, y = .52, .38, .42
    H.append(grp("housing", [clip_box("shell", [0, 0, .02], [w, h, .14], .08, HULL),
                             box("face", [0, 0, .1], [w-.07, h-.07, .08], DARK, mode="sub", round=.12)], at=[0, y, 0]))
    def grid(n, kids, z): return grp(n, [grp("row", kids, repeat=lin(nx=3, sx=.14))], at=[0, y, z], repeat=lin(ny=2, sy=.135))
    F.append(grid("cups", [cyl("o", [0, 0, 0], .064, .045, DARK, axis="z", round=.1), cyl("i", [0, 0, .03], .052, .05, DARK, axis="z", mode="sub")], .075))
    M.append(grid("cup_rings", [cyl("o", [0, 0, 0], .065, .012, STEEL, axis="z"), cyl("i", [0, 0, 0], .054, .05, STEEL, axis="z", mode="sub")], .1))
    Li.append(grid("emitters", [cyl("ring", [0, 0, 0], .05, .016, HOT, axis="z", round=.3), cyl("led", [0, 0, .008], .036, .012, CORE, axis="z", round=.3)], .082))
    H.append(box("back", [0, y, -.07], [w-.12, h-.1, .05], HULL_D, round=.1))
    H.append(grp("fins", [box("fin", [0, y, -.12], [.02, h-.07, .08], HULL_L, round=.1, repeat=lin(nx=8, sx=.052))]))
    M.append(grp("face_screws", [bolt("s", [w/2-.02, .07, .09], .012, mirror="xy")], at=[0, y, 0]))
    # U yoke under the housing on a block foot
    F.append(grp("yoke", [box("cheek", [.29, .29, -.02], [.035, .27, .07], FRAME, round=.15),
                          cyl("eye", [.29, y, -.02], .055, .037, FRAME, axis="x", round=.15),
                          box("knee", [.25, .165, -.02], [.11, .035, .07], FRAME, round=.15, rotate=[0, 0, 40])], mirror="x"))
    def corner(x, y0, c): return box("mitre", [x, y0, -.02], [c*2**.5, c*2**.5, .3], FRAME, rotate=[0, 0, 45], mode="sub", mirror="x")
    F.append(grp("yoke", [box("outer", [0, .32, -.02], [.515, .3, .07], FRAME, round=.08), corner(.2575, .17, .075),
                          grp("inside", [box("gap", [0, .415, -.02], [.445, .4, .2], FRAME), corner(.2225, .215, .058)], mode="sub")]))
    F.append(grp("yoke_eyes", [cyl("eye", [.24, y, -.02], .055, .037, FRAME, axis="x", round=.15)], mirror="x"))
    F.append(grp("pin_boss", [cyl("boss", [.262, y, -.02], .045, .03, FRAME, axis="x", round=.1)], mirror="x"))
    pivot("tilt_pin", [.306, y, -.02], .032, .02, F, M)
    H.append(box("block", [0, .085, -.02], [.11, .07, .1], HULL, round=.15))
    H.append(box("plate", [0, .025, -.02], [.26, .05, .17], HULL_D, round=.15))
    M.append(cyl("block_pin", [0, .085, .032], .022, .02, STEEL, axis="z", round=.3))
    M.append(grp("foot_bolts", [cyl("nut", [.095, .055, .03], .016, .022, STEEL, round=.3)], mirror="x"))
    P["Accent"].append(box("tag", [0, y+h/2-.015, .087], [.1, .016, .012], ACCENT))
    gland(P, "gland", [.12, y-h/2+.005, -.02], "-y")
    cable(P, "lead", [[.12, .19, -.02], [.14, .1, -.08], [.08, .08, -.04], [.04, .08, -.04]])
    return P


def zlathe(n, at, prof, c, **k): return lathe(n, at, prof, c, rotate=[90, 0, 0], **k)

def light_recessed():
    P = new(); H, F, M, Li = P["Hull"], P["Frame"], P["Metal"], P["Light"]
    H.append(grp("plate", [box("slab", [0, 0, .03], [.56, .56, .06], HULL, round=.03),
                           box("clip", [.28, .28, .03], [.09, .09, .3], HULL, mode="sub", rotate=[0, 0, 45], mirror="xy"),
                           cyl("bore", [0, 0, .12], .2, .2, DARK, axis="z", mode="sub")]))
    H.append(grp("bezel", [cyl("drum", [0, 0, .075], .235, .05, HULL_L, axis="z", round=.25), cyl("hole", [0, 0, .08], .195, .2, HULL_L, axis="z", mode="sub")]))
    M.append(grp("bezel_screws", [cyl("nut", [0, 0, .1], .01, .014, STEEL, axis="z", round=.3)], repeat=rad(8, .215, "z")))
    F.append(grp("cone", [cyl("fill", [0, 0, .056], .197, .08, FRAME, axis="z"),
                          zlathe("hollow", [0, 0, .075], [[.158, -.045], [.194, .045]], FRAME, mode="sub")]))
    M.append(grp("lamp_ring", [cyl("o", [0, 0, .036], .162, .022, STEEL, axis="z", round=.2), cyl("i", [0, 0, .036], .147, .1, STEEL, axis="z", mode="sub")]))
    Li.append(cyl("ring", [0, 0, .025], .15, .034, HOT, axis="z", round=.1))
    Li.append(cyl("lamp", [0, 0, .044], .112, .016, CORE, axis="z", round=.4))
    M.append(grp("corner_bolts", [bolt("b", [.22, .22, .06], .024, mirror="xy")]))
    F.append(grp("corner_washers", [cyl("w", [.22, .22, .064], .036, .012, FRAME, axis="z", round=.2)], mirror="xy"))
    gland(P, "gland", [.1, -.278, .03], "-y", r=.018)
    cable(P, "lead", [[.1, -.3, .03], [.11, -.34, .03], [.15, -.34, .014]], .012)
    P["Accent"].append(box("tag", [0, .258, .058], [.09, .018, .01], ACCENT))
    return P


def spotlight_round():
    P = new(); H, F, M, Li, Ru = P["Hull"], P["Frame"], P["Metal"], P["Light"], P["Rubber"]
    y = .45
    foot(.17, H, F, M, h=.05)
    F.append(cyl("stem", [0, .16, 0], .055, .08, FRAME, round=.15))
    F.append(box("yoke_bar", [0, .19, -.02], [.4, .05, .09], FRAME, round=.15))
    F.append(grp("yoke", [box("cheek", [.24, .33, -.02], [.035, .25, .07], FRAME, round=.15),
                          box("knee", [.21, .21, -.02], [.1, .045, .09], FRAME, round=.15, rotate=[0, 0, 40]),
                          cyl("eye", [.24, y, -.02], .055, .037, FRAME, axis="x", round=.15)], mirror="x"))
    F.append(grp("pin_boss", [cyl("boss", [.21, y, -.02], .05, .04, FRAME, axis="x", round=.1)], mirror="x"))
    pivot("tilt_pin", [.256, y, -.02], .032, .02, F, M)
    H.append(grp("drum", [cyl("can", [0, y, -.02], .2, .24, HULL, axis="z", round=.12),
                          box("band_line", [0, y, -.045], [1, 1, .012], DARK, mode="seam", blend=.008)]))
    H.append(grp("bezel", [cyl("o", [0, y, .13], .22, .08, HULL_L, axis="z", round=.2), cyl("i", [0, y, .16], .182, .14, HULL_L, axis="z", mode="sub")]))
    F.append(grp("reflector", [cyl("o", [0, y, .115], .185, .04, DARK, axis="z"), cyl("i", [0, y, .14], .155, .05, DARK, axis="z", mode="sub")]))
    Li.append(cyl("ring", [0, y, .128], .148, .024, HOT, axis="z", round=.2))
    Li.append(cyl("lamp", [0, y, .14], .1, .012, CORE, axis="z", round=.4))
    M.append(grp("lens_ring", [cyl("o", [0, y, .14], .156, .014, STEEL, axis="z"), cyl("i", [0, y, .14], .143, .1, STEEL, axis="z", mode="sub")]))
    M.append(grp("bezel_screws", [cyl("nut", [0, 0, 0], .009, .014, STEEL, axis="z", round=.3)], at=[0, y, .17], repeat=rad(8, .2, "z")))
    H.append(cyl("rear", [0, y, -.17], .15, .08, HULL_D, axis="z", round=.2))
    H.append(grp("fins", [cyl("fin", [0, y, -.175], .185, .016, HULL, axis="z", round=.3, repeat=lin(nz=3, sz=.034))]))
    F.append(cyl("back_cap", [0, y, -.23], .09, .05, FRAME, axis="z", round=.25))
    F.append(cyl("hinge", [0, y+.222, .145], .014, .3, FRAME, axis="x", round=.2))
    H.append(box("visor", [0, y+.246, .205], [.3, .016, .13], HULL, round=.2, rotate=[-18, 0, 0]))
    H.append(box("top_box", [0, y+.2, -.01], [.13, .06, .15], HULL_L, round=.2))
    P["Accent"].append(box("tag", [0, y+.227, -.01], [.05, .012, .09], ACCENT))
    gland(P, "gland", [0, y-.04, -.252], "-z")
    cable(P, "lead", [[0, y-.04, -.28], [0, .33, -.32], [0, .2, -.2], [0, .15, -.04]])
    return P


ABOUT = {
    "beacon_caged": "Caged beacon. Finned, bolted base; ribbed lit lens seated in a dark reflector cup, inside a steel cage of posts, two hoops and a crown of bars. Cable gland on the side. Stands on its flange.",
    "beacon_red": "Warning beacon. Bolted ribbed base; red dome built as cap, lower ring and four mullions so the lit lamp inside shows against its dark well. Cable gland on the side. Stands on its flange.",
    "floodlight_flat": "Floodlight. Wide wedge housing with a lit LED panel in a dark reflector behind a chamfered bezel, heat sink fins behind, U bracket on pivot pins down to a bolted foot.",
    "floodlight_led": "LED work light. Chamfered housing, six emitters each in a dark reflector cup, finned back, U yoke on pins down to a block foot.",
    "light_recessed": "Recessed lamp. Square clipped plate, back flat on z=0, four corner bolts, deep stepped dark reflector with a lit lamp at the bottom.",
    "spotlight_round": "Searchlight. Round drum with screwed bezel, lit lens in a dark reflector, ring heat sink and cable gland behind, yoke on pins over a bolted swivel foot.",
}
ROUGH = {"Hull": (.55, .6), "Frame": (.6, .7), "Metal": (.3, 1), "Rubber": (.9, 0), "Glass": (.1, .2), "Light": (.4, 0), "Accent": (.5, 0)}

if __name__ == "__main__":
    for i in sys.argv[1:] or ABOUT:
        d = ROOT / i / "candidates"
        nums = [int(p.stem[1:]) for p in d.glob("c*.json")]
        out = d / f"c{max(nums, default=0) + 1:02d}.json"
        json.dump({"about": ABOUT[i], "layers": [L(n, v, *ROUGH[n]) for n, v in globals()[i]().items() if v]}, open(out, "w"), indent=1)
        print(i, out.name)
