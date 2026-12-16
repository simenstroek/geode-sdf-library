"""Medieval batch 14: iron wall lantern, octagonal baptismal font, gargoyle waterspout.
    python tools/designs/lantern_wall.py [lantern_wall|font_baptismal|gargoyle]   -> writes candidates/c01.json
"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parent), str(here.parents[1])]
from med_lib import ST, ST2, ST3, DK, ROOT_M, group, ring, ashlar, pointed_void
from hand_batch4 import cube, rod, ball, layer
from well_roofed import IRON, IRON2, sharp
from cauldron import arc

HORN = "#f4d58a"


def both(n, at, size, c, **k):
    """A part and its mirror image across x."""
    return [cube(f"{n}{s}", [s * at[0], at[1], at[2]], size, c, **k) for s in (-1, 1)]


def lantern():
    wz = -0.2  # face of the stone block
    z = 0.08   # lantern axis
    w = 0.12   # half width of the cage
    stone = [cube("block", [0, 0.35, wz - 0.05], [0.34, 0.7, 0.1], ST, round=0.01),
             cube("joint", [0, 0.235, wz], [0.4, 0.012, 0.03], ST, mode="sub", round=0),
             cube("joint2", [0, 0.47, wz], [0.4, 0.012, 0.03], ST, mode="sub", round=0),
             cube("head", [0.06, 0.35, wz], [0.012, 0.23, 0.03], ST, mode="sub", round=0)]
    m = [cube("plate", [0, 0.3, wz + 0.01], [0.13, 0.56, 0.03], IRON, round=0.01)]
    for y in (0.055, 0.3, 0.545):
        m += both("bolt", [0.042, y, wz + 0.027], [0.026, 0.026, 0.018], IRON2, round=0.3)
    # bracket: flat arm under the lantern, quarter-ring brace below it
    m.append(cube("arm", [0, 0.2, (wz + z + 0.08) / 2], [0.07, 0.035, z + 0.08 - wz], IRON, round=0.01))
    r = 0.17
    cy, cz = 0.19 - r, wz + 0.015 + r
    m.append(group("brace", [rod("bo", [-0.025, cy, cz], [0.025, cy, cz], r, IRON2),
                             rod("bi", [-0.1, cy, cz], [0.1, cy, cz], r - 0.032, IRON2, mode="sub"),
                             cube("bk", [0, cy + r / 2, cz - r / 2], [0.3, r, r], IRON2, mode="intersect", round=0)]))
    # floor tray, cage posts and top frame
    m += [cube("tray", [0, 0.232, z], [2 * w + 0.05, 0.035, 2 * w + 0.05], IRON, round=0.01),
          cube("sill", [0, 0.262, z], [2 * w + 0.015, 0.03, 2 * w + 0.015], IRON2, round=0),
          cube("head", [0, 0.51, z], [2 * w + 0.015, 0.035, 2 * w + 0.015], IRON2, round=0),
          cube("eave", [0, 0.537, z], [2 * w + 0.06, 0.025, 2 * w + 0.06], IRON, round=0.01)]
    for sx in (-1, 1):
        for sz in (-1, 1):
            m.append(cube(f"post{sx}{sz}", [sx * (w - 0.012), 0.385, z + sz * (w - 0.012)], [0.026, 0.25, 0.026], IRON, round=0))
    # glazing: one bar across and one up each closed face, standing proud of the horn
    for s in (-1, 1):
        m.append(cube(f"hbar{s}", [s * (w - 0.008), 0.385, z], [0.018, 0.018, 2 * w - 0.03], IRON, round=0))
        m.append(cube(f"vbar{s}", [s * (w - 0.008), 0.385, z], [0.018, 0.24, 0.018], IRON, round=0))
    # front door: its own frame, two knuckle hinges on pins, latch with a knob
    f = z + w - 0.002
    m += both("stile", [w - 0.043, 0.385, f], [0.024, 0.226, 0.022], IRON2, round=0)
    m += [cube("drail_lo", [0, 0.29, f], [2 * w - 0.07, 0.026, 0.022], IRON2, round=0),
          cube("drail_hi", [0, 0.482, f], [2 * w - 0.07, 0.026, 0.022], IRON2, round=0),
          cube("dbar", [0, 0.385, f - 0.006], [2 * w - 0.08, 0.016, 0.016], IRON, round=0)]
    for i, y in enumerate((0.315, 0.455)):
        m += [cube(f"leaf{i}", [-w + 0.035, y, f + 0.008], [0.06, 0.022, 0.014], IRON, round=0),
              rod(f"knuckle{i}", [-w + 0.008, y - 0.028, f + 0.012], [-w + 0.008, y + 0.028, f + 0.012], 0.015, IRON, round=0.05),
              rod(f"pin{i}", [-w + 0.008, y - 0.038, f + 0.012], [-w + 0.008, y + 0.038, f + 0.012], 0.007, IRON2)]
    m += [cube("latch", [w - 0.035, 0.385, f + 0.01], [0.075, 0.022, 0.016], IRON, round=0),
          ball("latchknob", [w - 0.06, 0.385, f + 0.024], 0.032, IRON)]
    # pyramid cap with vent slots, collar and hanging ring
    roof = [cube("cone", [0, 0.61, z], [2 * w + 0.03, 0.125, 2 * w + 0.03], IRON2, round=0)]
    slope = math.degrees(math.atan2(0.1, 0.125))
    a, c = math.radians(slope), math.cos(math.radians(slope))
    for i, yaw in enumerate((0, 90, 180, 270)):
        # slab whose inner face runs from the eave (out = w+0.015, y = 0.55) inwards at `slope` from vertical
        out = w + 0.015 - 0.0625 * math.tan(a) + 0.1 / c
        roof.append(group(f"face{i}", [cube(f"slab{i}", [0, 0.6125, out], [0.6, 0.3, 0.2], IRON2, rotate=[-round(slope, 2), 0, 0], round=0),
                                       cube(f"vent{i}", [0, 0.6, w - 0.02], [0.09, 0.016, 0.12], IRON, round=0)],
                          at=[0, 0, z], rotate=[0, yaw, 0], mode="sub"))
    m.append(group("roof", roof, at=[0, 0, 0]))
    m += [cube("collar", [0, 0.68, z], [0.085, 0.03, 0.085], IRON, round=0.02),
          group("eye", [rod("eo", [0, 0.728, z - 0.012], [0, 0.728, z + 0.012], 0.042, IRON),
                        rod("ei", [0, 0.728, z - 0.1], [0, 0.728, z + 0.1], 0.022, IRON, mode="sub")])]
    g = [cube(f"horn{s}", [s * (w - 0.018), 0.385, z], [0.014, 0.235, 2 * w - 0.036], HORN, round=0) for s in (-1, 1)]
    g += [cube(f"hornz{s}", [0, 0.385, z + s * (w - 0.02)], [2 * w - 0.036, 0.235, 0.014], HORN, round=0) for s in (-1, 1)]
    return {"layers": [layer("Stone", [sharp(o) for o in stone], 0.9),
                       {"name": "Metal", "roughness": 0.5, "metallic": 1, "shapes": [sharp(o) for o in m]},
                       layer("Glass", [sharp(o) for o in g], 0.3)]}


def octa(n, y0, y1, a, c, **k):
    """Octagonal slab with flat faces at yaw 0, 45, ...; a is the centre-to-face distance."""
    y, h = (y0 + y1) / 2, y1 - y0
    return group(n, [cube(n + "a", [0, y, 0], [2 * a, h, 2 * a], c, round=0),
                     cube(n + "b", [0, y, 0], [2 * a, h + 0.2, 2 * a], c, rotate=[0, 45, 0], mode="intersect", round=0)], **k)


def font():
    w = [octa("step1", 0.0, 0.11, 0.48, ST), octa("step2", 0.11, 0.21, 0.385, ST2), octa("base", 0.21, 0.29, 0.29, ST3),
         rod("core", [0, 0.27, 0], [0, 0.66, 0], 0.14, ST, round=0)]
    for i in range(8):  # clustered stem: eight shafts, each with base and capital
        a = math.radians(45 * i)
        p = lambda r, y: [round(r * math.sin(a), 4), y, round(r * math.cos(a), 4)]
        if i % 2 == 0:
            w += [rod(f"shaft{i}", p(0.165, 0.28), p(0.165, 0.66), 0.065, ST2, round=0),
                  rod(f"sbase{i}", p(0.165, 0.285), p(0.165, 0.345), 0.084, ST3, round=0.05),
                  rod(f"scap{i}", p(0.165, 0.585), p(0.165, 0.645), 0.084, ST3, round=0.05)]
        else:
            w.append(rod(f"shaft{i}", p(0.15, 0.28), p(0.15, 0.66), 0.038, ST3, round=0))
    w += [octa("neck", 0.63, 0.69, 0.3, ST3)]
    # bowl: octagon with a chamfered underside
    y0, y1, A = 0.66, 1.1, 0.46
    bowl = [cube("ba", [0, (y0 + y1) / 2, 0], [2 * A, y1 - y0, 2 * A], ST, round=0),
            cube("bb", [0, (y0 + y1) / 2, 0], [2 * A, 1, 2 * A], ST, rotate=[0, 45, 0], mode="intersect", round=0)]
    for i in range(8):
        # 45 degree chamfer through (out 0.31, y 0.66) and (out 0.46, y 0.81)
        d = 0.385 + 0.2 * 0.7071
        bowl.append(group(f"ch{i}", [cube(f"chc{i}", [0, 0.735 - 0.2 * 0.7071, d], [1, 0.4, 0.4], ST, rotate=[45, 0, 0], round=0)],
                          rotate=[0, 45 * i, 0], mode="sub"))
    w.append(group("bowl", bowl))
    w += [group("rim", [octa("ro", 1.02, 1.11, 0.485, ST3), octa("ri", 0.9, 1.3, 0.37, ST3, mode="sub")]),
          group("bead", [octa("mo", 0.8, 0.838, 0.475, ST3), octa("mi", 0.7, 0.9, 0.42, ST3, mode="sub")])]
    for i in range(8):  # carved panel on each face: pointed niche or quatrefoil, alternating
        if i % 2 == 0:
            kids = [cube("field", [0, 0.93, A], [0.27, 0.15, 0.07], DK, round=0)]
            for dx, dy in ((0, 0.036), (0, -0.036), (0.036, 0), (-0.036, 0)):
                kids.append(rod(f"lobe{dx}{dy}", [dx, 0.93 + dy, A - 0.06], [dx, 0.93 + dy, A - 0.012], 0.036, ST3, round=0))
            kids.append(rod("eyec", [0, 0.93, A - 0.06], [0, 0.93, A + 0.004], 0.024, ST2, round=0))
        else:
            kids = [cube("field", [0, 0.93, A], [0.27, 0.15, 0.07], DK, round=0)]
            for x in (-0.066, 0.066):
                kids.append(pointed_void(f"light{x}", x, 0.87, 0.918, 0.045, A - 0.05, A - 0.004, ST3, mode="add"))
        # field is cut; the ornament stands back up inside the recess
        w.append(group(f"cutp{i}", [kids[0]], rotate=[0, 45 * i, 0], mode="sub"))
        w.append(group(f"orn{i}", kids[1:], rotate=[0, 45 * i, 0]))
    # basin, lead lining left as stone, drain hole
    w += [octa("basin", 0.85, 1.3, 0.33, ST2, mode="sub"),
          rod("sump", [0, 0.82, 0], [0, 0.9, 0], 0.17, DK, mode="sub", round=0),
          rod("drain", [0, 0.6, 0], [0, 0.9, 0], 0.028, DK, mode="sub", round=0)]
    return {"layers": [layer("Stone", [sharp(o) for o in w], 0.85)]}


def gargoyle():
    def c(n, at, size, col=ST2, r=0.05, **k):
        return cube(n, at, size, col, round=r, blend=0, **k)

    def e(n, at, d, col=ST2, **k):
        return ball(n, at, d, col, blend=0, **k)

    def limb(n, a, b, r, col=ST2, **k):
        return rod(n, a, b, r, col, round=k.pop("round", 0.5), blend=0, **k)

    # wall block with coping, joints on every visible face, and a stepped corbel under the chest
    w = [c("block", [0, 0.42, -0.37], [0.62, 0.84, 0.28], ST, 0.01),
         c("cope", [0, 0.87, -0.37], [0.68, 0.09, 0.34], ST3, 0.02)]
    for y in (0.21, 0.42, 0.63):
        w += [c(f"bedf{y}", [0, y, -0.23], [0.7, 0.016, 0.03], ST, 0, mode="sub"),
              c(f"bedb{y}", [0, y, -0.51], [0.7, 0.016, 0.03], ST, 0, mode="sub")]
        w += [c(f"beds{y}{s}", [s * 0.31, y, -0.37], [0.03, 0.016, 0.4], ST, 0, mode="sub") for s in (-1, 1)]
    for i, (x, y) in enumerate(((0.19, 0.105), (-0.2, 0.315), (0.2, 0.525), (-0.19, 0.735))):
        w.append(c(f"hd{i}", [x, y, -0.23], [0.016, 0.21, 0.03], ST, 0, mode="sub"))
    w += [c("corb1", [0, 0.2, -0.17], [0.24, 0.14, 0.14], ST3, 0.02), c("corb2", [0, 0.33, -0.11], [0.28, 0.14, 0.26], ST, 0.02),
          c("corb3", [0, 0.45, -0.06], [0.34, 0.12, 0.38], ST3, 0.02)]
    # body: rump socketed in the wall, ribbed back, deep chest leaning out
    w += [c("rump", [0, 0.63, -0.17], [0.34, 0.28, 0.24], ST2, 0.25),
          c("belly", [0, 0.6, 0.0], [0.25, 0.22, 0.3], ST2, 0.3),
          c("chest", [0, 0.62, 0.13], [0.32, 0.29, 0.22], ST2, 0.35, rotate=[-15, 0, 0])]
    w += [limb("neck", [0, 0.66, 0.15], [0, 0.73, 0.33], 0.095, round=0.3)]
    for i, z in enumerate((-0.14, -0.06, 0.02, 0.1)):  # spine knobs
        w.append(c(f"spine{i}", [0, 0.775, z], [0.06, 0.08, 0.06], ST3, 0.15, rotate=[35, 0, 0]))
    for s in (-1, 1):
        k = "r" if s > 0 else "l"
        # haunch and folded hind leg gripping the corbel
        w += [e("haunch" + k, [s * 0.16, 0.6, -0.14], [0.17, 0.3, 0.27]),
              limb("shank" + k, [s * 0.2, 0.54, -0.05], [s * 0.19, 0.49, -0.17], 0.052),
              c("hpaw" + k, [s * 0.17, 0.485, -0.01], [0.11, 0.075, 0.17], ST3, 0.2)]
        # fore leg: shoulder, forearm, paw wrapped over the corbel's nose
        w += [e("shoulder" + k, [s * 0.14, 0.65, 0.13], [0.14, 0.2, 0.18]),
              limb("upper" + k, [s * 0.165, 0.62, 0.13], [s * 0.14, 0.49, 0.09], 0.052),
              limb("fore" + k, [s * 0.14, 0.49, 0.09], [s * 0.11, 0.5, 0.2], 0.045),
              c("paw" + k, [s * 0.11, 0.48, 0.19], [0.11, 0.09, 0.12], ST3, 0.2)]
        for j in (-1, 1):
            w.append(c(f"toe{k}{j}", [s * 0.11 + j * 0.02, 0.47, 0.25], [0.012, 0.1, 0.05], DK, 0, mode="sub"))
            w.append(c(f"htoe{k}{j}", [s * 0.17 + j * 0.02, 0.48, 0.075], [0.012, 0.09, 0.05], DK, 0, mode="sub"))
        # folded wing: a thick slab against the flank, scalloped underneath, ribbed
        wx = s * 0.19
        wing = [c("wslab", [wx, 0.84, -0.075], [0.05, 0.4, 0.33], ST, 0.01),
                c("wfront", [wx, 0.904, 0.226], [0.2, 0.6, 0.3], ST, 0, rotate=[-13.2, 0, 0], mode="sub")]
        for j, (z, y, r) in enumerate(((-0.04, 1.065, 0.06), (-0.155, 1.05, 0.06))):
            wing.append(rod(f"scal{j}", [wx - 0.1, y, z], [wx + 0.1, y, z], r, DK, mode="sub", round=0, blend=0))
        for j, (z, y) in enumerate(((-0.1, 1.0), (-0.21, 0.94), (-0.21, 0.78))):
            a = math.atan2(y - 1.02, z - 0.03)
            wing.append(c(f"rib{j}", [wx + s * 0.025, round(1.02 + 0.17 * math.sin(a), 4), round(0.03 + 0.17 * math.cos(a), 4)],
                          [0.024, 0.022, 0.28], DK, 0, rotate=[round(-math.degrees(math.atan2(y - 1.02, z - 0.03)) + 180, 2), 0, 0], mode="sub"))
        wing.append(limb("wbone" + k, [wx, 0.69, 0.095], [wx, 1.025, 0.02], 0.03, ST2))
        wing.append({"name": "claw" + k, "brush": "lathe", "at": [wx, 1.05, 0.035], "rotate": [40, 0, 0], "color": ST3, "blend": 0,
                     "profile": [[0.028, -0.045], [0.018, 0.01], [0.0, 0.055]]})
        # splay the whole wing outward about its root, so the membrane shows from the front
        root = [wx, 0.68, 0]
        for o in wing:
            for key in ("at", "from", "to"):
                if key in o:
                    o[key] = [round(o[key][i] - root[i], 4) for i in range(3)]
        w.append(group("wing" + k, wing, at=root, rotate=[0, 0, -s * 32]))
    # head: skull, brow, muzzle and dropped jaw with an open, channelled mouth
    head = [c("skull", [0, 0.775, 0.36], [0.26, 0.2, 0.2], ST3, 0.3),
            c("muzzle", [0, 0.755, 0.48], [0.19, 0.11, 0.18], ST3, 0.45),
            c("snoutridge", [0, 0.81, 0.51], [0.05, 0.035, 0.12], ST3, 0.3, rotate=[10, 0, 0]),
            c("jaw", [0, 0.625, 0.445], [0.18, 0.075, 0.23], ST3, 0.25, rotate=[10, 0, 0]),
            c("throat", [0, 0.68, 0.34], [0.17, 0.13, 0.1], ST2, 0.2),
            c("brow", [0, 0.835, 0.45], [0.27, 0.055, 0.075], ST3, 0.1, rotate=[14, 0, 0]),
            c("browcut", [0, 0.87, 0.47], [0.035, 0.08, 0.16], DK, 0, mode="sub"),
            rod("gullet", [0, 0.68, 0.34], [0, 0.66, 0.66], 0.042, DK, mode="sub", round=0, blend=0)]
    for s in (-1, 1):
        k = "r" if s > 0 else "l"
        head += [e("socket" + k, [s * 0.072, 0.795, 0.465], [0.09, 0.062, 0.075], DK, mode="sub"),
                 e("eye" + k, [s * 0.072, 0.792, 0.44], 0.052, ST3),
                 e("nostril" + k, [s * 0.042, 0.775, 0.575], [0.035, 0.03, 0.05], DK, mode="sub"),
                 c("cheek" + k, [s * 0.115, 0.71, 0.39], [0.07, 0.09, 0.13], ST3, 0.3),
                 limb("fang" + k, [s * 0.065, 0.71, 0.54], [s * 0.065, 0.655, 0.545], 0.017, ST3, round=0.3),
                 limb("tusk" + k, [s * 0.058, 0.63, 0.535], [s * 0.058, 0.675, 0.54], 0.014, ST3, round=0.3),
                 # horn swept back, ear out to the side
                 {"name": "horn" + k, "brush": "lathe", "at": [s * 0.095, 0.915, 0.29], "rotate": [-52, 0, -s * 24], "color": ST3, "blend": 0,
                  "profile": [[0.045, -0.1], [0.036, -0.02], [0.022, 0.05], [0.0, 0.12]]},
                 {"name": "ear" + k, "brush": "lathe", "at": [s * 0.15, 0.815, 0.34], "rotate": [0, 0, -s * 75], "color": ST2, "blend": 0,
                  "profile": [[0.036, -0.05], [0.032, 0.0], [0.0, 0.07]]}]
    head.append(c("tongue", [0, 0.66, 0.46], [0.05, 0.022, 0.18], ST3, 0.3, rotate=[8, 0, 0]))
    w.append(group("head", head))
    # water channel along the back into the head
    w.append(c("gutter", [0, 0.79, -0.08], [0.028, 0.035, 0.3], DK, 0, mode="sub"))
    return {"layers": [layer("Stone", w, 0.9)]}


if __name__ == "__main__":
    for n, cat, fn in (("lantern_wall", "lighting", lantern), ("font_baptismal", "religious", font), ("gargoyle", "religious", gargoyle)):
        if len(sys.argv) > 1 and n not in sys.argv[1:]:
            continue
        json.dump(fn(), open(ROOT_M / "props" / cat / n / "candidates" / "c01.json", "w"), indent=1)
