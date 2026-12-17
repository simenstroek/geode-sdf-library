"""Japanese batch 32: hasamibako travel chest, floor andon, bronze hanging lantern.
    python tools/designs/box_hasamibako.py [box_hasamibako|andon_floor|lantern_hanging_bronze] -> candidates/c01.json"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parent), str(here.parents[1])]
from med_lib import group
from hand_batch4 import cube, rod, ball, layer
from well_roofed import sharp
from render import ROOT

JP = ROOT / "japanese" / "props"
LAC, LAC2, GOLD, GOLD2 = "#4a1a14", "#5e2a1c", "#c9a24a", "#a98638"
PINE, PINE2, PAPER = "#8a6a43", "#6f5232", "#efe6cf"
BR, BR2, WOOD = "#7f6a3c", "#9a8049", "#5b4128"
metal = lambda s, n="Metal", r=0.4: {"name": n, "roughness": r, "metallic": 1, "shapes": [sharp(o) for o in s]}


def box():
    W, D, B, T = 0.5, 0.3, 0.06, 0.36  # body width, depth, bottom, top (y)
    hx, hz = W / 2, D / 2
    w = [cube("base", [0, 0.03, 0], [0.54, 0.06, 0.34], LAC2, round=0.005),
         cube("foot_x", [0, 0, 0], [0.34, 0.08, 0.5], LAC2, mode="sub", round=0),
         cube("foot_z", [0, 0, 0], [0.5, 0.05, 0.3], LAC2, mode="sub", round=0),
         cube("body", [0, (B + T) / 2, 0], [W, T - B, D], LAC, round=0.004),
         cube("seam", [0, 0.352, 0], [W + 0.02, 0.006, D + 0.02], LAC, mode="sub", round=0)]
    for s in (-1, 1):  # recessed panels on all four faces
        w.append(cube(f"pf{s}", [0, 0.21, s * hz], [0.3, 0.1, 0.02], LAC, mode="sub", round=0))
        w.append(cube(f"ps{s}", [s * hx, 0.21, 0], [0.02, 0.1, 0.1], LAC, mode="sub", round=0))
    lid = group("lid", [rod("dome", [0, 0.05, -0.2], [0, 0.05, 0.2], 0.4, LAC, round=0),
                        cube("clip", [0, 0.41, 0], [W, 0.1, D], LAC, mode="intersect", round=0)])
    w += [lid,
          cube("lidlip", [0, 0.362, 0], [W + 0.012, 0.012, D + 0.012], LAC2, round=0.003)]
    # pole: wood
    w.append(rod("pole", [-0.6, 0.49, 0], [0.6, 0.49, 0], 0.03, PINE, round=0.3))
    m = []
    for sx in (-1, 1):
        for sz in (-1, 1):
            for y in (0.11, 0.31):  # corner fittings wrap both faces, with rivets
                m += [cube(f"cf{sx}{sz}{y}", [sx * (hx - 0.035), y, sz * (hz + 0.003)], [0.07, 0.08, 0.012], GOLD, round=0),
                      cube(f"cs{sx}{sz}{y}", [sx * (hx + 0.003), y, sz * (hz - 0.035)], [0.012, 0.08, 0.07], GOLD, round=0),
                      ball(f"rv{sx}{sz}{y}", [sx * (hx - 0.05), y, sz * (hz + 0.011)], 0.014, GOLD2),
                      ball(f"rw{sx}{sz}{y}", [sx * (hx + 0.011), y, sz * (hz - 0.05)], 0.014, GOLD2)]
        # lid staples carrying the pole
        sx_ = sx * 0.14
        m += [cube(f"sb{sx}", [sx_, 0.43, 0], [0.07, 0.05, 0.04], GOLD, round=0),
              group(f"ring{sx}", [rod("ro", [sx_, 0.49, -0.015], [sx_, 0.49, 0.015], 0.05, GOLD, round=0),
                                  rod("ri", [sx_, 0.49, -0.1], [sx_, 0.49, 0.1], 0.027, GOLD, mode="sub", round=0)])]
    for s in (-1, 1):  # crest plate (blank) on front and back, lock hasp on front
        m += [group(f"crest{s}", [rod("cp", [0, 0.21, s * (hz - 0.01)], [0, 0.21, s * (hz + 0.012)], 0.042, GOLD, round=0),
                                  rod("cin", [0, 0.21, s * (hz + 0.004)], [0, 0.21, s * (hz + 0.02)], 0.03, GOLD, mode="sub", round=0),
                                  rod("cdisc", [0, 0.21, s * (hz + 0.002)], [0, 0.21, s * (hz + 0.014)], 0.026, GOLD2, round=0)])]
    m += [cube("hasp", [0, 0.345, hz + 0.004], [0.05, 0.03, 0.012], GOLD, round=0),
          cube("hasp2", [0, 0.31, hz + 0.004], [0.03, 0.055, 0.012], GOLD2, round=0)]
    return {"layers": [layer("Wood", [sharp(o) for o in w], 0.35), metal(m)]}


def andon():
    a = math.degrees(math.atan2(0.03, 0.555))
    y0, y1, ym, pc = 0.225, 0.78, 0.5025, 0.155
    w = [cube("base", [0, 0.1, 0], [0.44, 0.2, 0.44], WOOD, round=0.004),
         cube("toe_x", [0, 0, 0], [0.36, 0.06, 0.5], WOOD, mode="sub", round=0),
         cube("toe_z", [0, 0, 0], [0.5, 0.06, 0.36], WOOD, mode="sub", round=0),
         cube("cap", [0, 0.2125, 0], [0.46, 0.025, 0.46], PINE2, round=0.004),
         cube("bead", [0, 0.17, 0], [0.45, 0.008, 0.45], WOOD, mode="sub", round=0)]
    for s in (-1, 1):  # drawer outline front and back, finger hole; bead groove already runs round
        for sub in ([0.34, 0.006, 0.02, 0, 0.045], [0.34, 0.006, 0.02, 0, 0.155], [0.006, 0.11, 0.02, -0.17, 0.1], [0.006, 0.11, 0.02, 0.17, 0.1]):
            w.append(cube("dr", [sub[3], sub[4], s * 0.22], sub[:3], WOOD, mode="sub", round=0))
        w.append(rod("pull", [0, 0.1, s * 0.205], [0, 0.1, s * 0.25], 0.016, WOOD, mode="sub", round=0))
    for s in (-1, 1):
        w.append(cube("panel", [s * 0.22, 0.1, 0], [0.02, 0.1, 0.34], WOOD, mode="sub", round=0))
    # posts lean in, square, with a pale plinth under each
    for sx in (-1, 1):
        for sz in (-1, 1):
            w.append(cube(f"post{sx}{sz}", [sx * pc, ym, sz * pc], [0.035, y1 - y0 + 0.02, 0.035], WOOD, rotate=[round(-a * sz, 3), 0, round(a * sx, 3)], round=0.003))
    w += [group("top", [cube("to", [0, 0.7925, 0], [0.38, 0.025, 0.38], PINE2, round=0.004),
                        cube("ti", [0, 0.7925, 0], [0.22, 0.1, 0.22], PINE2, mode="sub", round=0)]),
          group("handle", [rod("ho", [0, 0.76, -0.012], [0, 0.76, 0.012], 0.14, WOOD, round=0),
                           rod("hi", [0, 0.76, -0.1], [0, 0.76, 0.1], 0.115, WOOD, mode="sub", round=0),
                           cube("hc", [0, 0.86, 0], [0.4, 0.15, 0.1], WOOD, mode="intersect", round=0)]),
          rod("saucer", [0, 0.225, 0], [0, 0.245, 0], 0.06, PINE2, round=0.1),
          rod("saucer_in", [0, 0.236, 0], [0, 0.26, 0], 0.045, PINE2, mode="sub", round=0)]
    p = []
    for i, yaw in enumerate((0, 90, 180, 270)):
        face = [cube("rail_lo", [0, y0 - ym + 0.02, 0], [0.31, 0.04, 0.035], WOOD, round=0.002),
                cube("rail_hi", [0, y1 - ym - 0.02, 0], [0.31, 0.04, 0.035], WOOD, round=0.002)]
        bars = [cube(f"v{x}", [x, 0, 0.007], [0.012, 0.5, 0.014], PINE, round=0) for x in (-0.075, 0, 0.075)]
        bars += [cube(f"h{y}", [0, y, 0.007], [0.28, 0.012, 0.014], PINE, round=0) for y in (-0.12, 0, 0.12)]
        inner = group(f"f{i}", [cube("pf", [0, 0, -0.004], [0.3, 0.5, 0.012], PAPER, round=0)], at=[0, ym, pc], rotate=[round(-a, 3), 0, 0])
        fw = group(f"w{i}", face + bars, at=[0, ym, pc], rotate=[round(-a, 3), 0, 0])
        w.append(group(f"yaw{i}", [fw], rotate=[0, yaw, 0]))
        p.append(group(f"pyaw{i}", [inner], rotate=[0, yaw, 0]))
    w = [sharp(o) for o in w]
    return {"layers": [layer("Wood", w, 0.7), layer("Paper", [sharp(o) for o in p], 0.95)]}


def hexa(n, y0, y1, ap, c, **k):
    """Hexagonal slab, flats facing yaw 0, 60, ... (a +z face), centre-to-flat ap."""
    y, h = (y0 + y1) / 2, y1 - y0
    return group(n, [cube(n + str(r), [0, y, 0], [4 * ap, h, 2 * ap], c, rotate=[0, r, 0], round=0, mode="add" if r == 0 else "intersect") for r in (0, 60, 120)], **k)


def lantern():
    ap = 0.13
    side = 2 * ap * math.tan(math.radians(30))
    vr = ap / math.cos(math.radians(30))
    fy0, fy1 = 0.27, 0.5
    m = [hexa("foot", 0.2, 0.235, 0.1, BR), hexa("base", 0.235, 0.27, 0.15, BR2), hexa("rail", 0.5, 0.53, 0.15, BR2),
         hexa("rail2", 0.47, 0.5, 0.135, BR)]
    for k in range(6):
        yaw = 30 + 60 * k
        m.append(group(f"post{k}", [cube("p", [0, (fy0 + fy1) / 2, vr], [0.026, fy1 - fy0, 0.026], BR2, round=0)], rotate=[0, yaw, 0]))
    for i in range(6):
        c = [cube("panel", [0, (fy0 + fy1) / 2, ap], [side + 0.03, fy1 - fy0, 0.012], BR, round=0)]
        if i % 2 == 0:
            c.append(rod("hole", [0, 0.385, ap - 0.03], [0, 0.385, ap + 0.03], 0.05, BR, mode="sub", round=0))
            for dx, dy in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
                c.append(rod(f"h{dx}{dy}", [dx * 0.045, 0.385 + dy * 0.075, ap - 0.03], [dx * 0.045, 0.385 + dy * 0.075, ap + 0.03], 0.014, BR, mode="sub", round=0))
        else:
            for x in (-0.04, 0, 0.04):
                c.append(cube(f"slot{x}", [x, 0.385, ap], [0.02, 0.17, 0.06], BR, mode="sub", round=0))
            for y in (0.31, 0.46):
                c.append(rod(f"dot{y}", [0, y, ap - 0.03], [0, y, ap + 0.03], 0.014, BR, mode="sub", round=0))
        m.append(group(f"face{i}", c, rotate=[0, 60 * i, 0]))
    # hip roof: hex slab cut by six tilted planes, with tile grooves
    ae, ang = 0.215, math.atan(1 / 0.55)
    s, c_ = math.sin(ang), math.cos(ang)
    P0 = (ae, 0.55)
    cut = []
    for i in range(6):
        pz, py = P0[0] + 0.1 * c_, P0[1] + 0.1 * s
        gx = [cube(f"gr{i}{x}", [x, 0, 0], [0.01, 0.2, 0.012], BR, mode="sub", round=0, rotate=[round(-math.degrees(ang), 2), 0, 0]) for x in (-0.05, 0, 0.05)]
        mid = (0.13, 0.55 + (ae - 0.13) * 0.55)
        for g, x in zip(gx, (-0.05, 0, 0.05)):
            g["at"] = [x, mid[1], mid[0]]
        cut.append(group(f"cut{i}", [cube(f"sl{i}", [0, py, pz], [0.7, 0.4, 0.2], BR, rotate=[round(-math.degrees(ang), 2), 0, 0], round=0)] + gx, rotate=[0, 60 * i, 0], mode="sub"))
    m.append(group("roof", [hexa("rs", 0.53, 0.65, ae, BR) ] + cut))
    # upturned eave: wider plate with a raised lip all round
    m += [hexa("eave", 0.52, 0.538, 0.24, BR2),
          group("lip", [hexa("lo", 0.538, 0.572, 0.24, BR2), hexa("li", 0.53, 0.6, 0.222, BR2, mode="sub")])]
    m += [hexa("collar", 0.65, 0.675, 0.045, BR2),
          {"name": "jewel", "brush": "lathe", "at": [0, 0.715, 0], "color": BR2, "profile": [[0.0, -0.04], [0.03, -0.03], [0.042, 0.0], [0.028, 0.03], [0.0, 0.06]]},
          group("ring", [rod("ro", [0, 0.8, -0.012], [0, 0.8, 0.012], 0.05, BR2, round=0), rod("ri", [0, 0.8, -0.1], [0, 0.8, 0.1], 0.032, BR, mode="sub", round=0)]),
          rod("saucer", [0, 0.27, 0], [0, 0.285, 0], 0.07, BR, round=0.1)]
    arm_y = 0.8 + 0.032 + 0.02 - 0.004
    wd = [cube("board", [0, 0.44, -0.325], [0.16, 0.88, 0.05], WOOD, round=0.004),
          cube("arm", [0, arm_y, -0.15], [0.04, 0.04, 0.36], WOOD, round=0.003),
          cube("brace", [0, 0.76, -0.2], [0.03, 0.03, 0.27], WOOD, rotate=[-39.2, 0, 0], round=0.002),
          cube("g1", [-0.05, 0.44, -0.298], [0.008, 0.7, 0.01], WOOD, mode="sub", round=0),
          cube("g2", [0.05, 0.44, -0.298], [0.008, 0.7, 0.01], WOOD, mode="sub", round=0),
          cube("armtop", [0, arm_y + 0.02, -0.15], [0.008, 0.008, 0.3], WOOD, mode="sub", round=0)]
    pins = [ball(f"pin{y}", [0, y, -0.297], 0.02, BR2) for y in (0.1, 0.5, 0.8)]
    return {"layers": [metal(m + pins, "Metal", 0.45), layer("Wood", [sharp(o) for o in wd], 0.8)]}


if __name__ == "__main__":
    for n, cat, fn in (("box_hasamibako", "containers", box), ("andon_floor", "lighting", andon), ("lantern_hanging_bronze", "lighting", lantern)):
        if len(sys.argv) > 1 and n not in sys.argv[1:]:
            continue
        json.dump(fn(), open(JP / cat / n / "candidates" / "c01.json", "w"), indent=1)
