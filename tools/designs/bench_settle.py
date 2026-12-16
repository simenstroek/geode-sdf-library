"""Medieval batch 12: high-backed settle, church lectern, trestle table.
    python tools/designs/bench_settle.py bench_settle|lectern|table_trestle   -> writes candidates/c01.json
"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parent), str(here.parents[1])]
from med_lib import ROOT_M, group
from hand_batch4 import cube, rod, layer
from well_roofed import sharp

OAK, OAK2, PEG = "#b89064", "#caa578", "#a27a50"  # light: previews shade them down


def box(n, x0, x1, y0, y1, z0, z1, c=OAK, **k):
    return cube(n, [round((x0 + x1) / 2, 4), round((y0 + y1) / 2, 4), round((z0 + z1) / 2, 4)],
                [round(x1 - x0, 4), round(y1 - y0, 4), round(z1 - z0, 4)], c, round=k.pop("round", 0.02), **k)


def bevel(n, at, s, length, axis, c=OAK):
    """45 degree chamfer cut along an edge running on the given axis."""
    size, rot = {"x": ([length, s, s], [45, 0, 0]), "y": ([s, length, s], [0, 45, 0]), "z": ([s, s, length], [0, 0, 45])}[axis]
    return cube(n, [round(v, 4) for v in at], size, c, rotate=rot, mode="sub", round=0)


def table_trestle():
    top = [box(f"plank{i}", -1.2, 1.2, 0.715, 0.78, z, z + 0.28, OAK2 if i != 1 else "#c09a6c") for i, z in enumerate((-0.42, -0.14, 0.14))]
    for k, z in enumerate((-0.14, 0.14)):
        top.append(box(f"seam{k}", -1.3, 1.3, 0.766, 0.8, z - 0.004, z + 0.004, OAK, mode="sub"))
        top += [box(f"endseam{k}{x}", x - 0.012, x + 0.012, 0.6, 0.8, z - 0.004, z + 0.004, OAK, mode="sub") for x in (-1.2, 1.2)]
    for z in (-0.42, 0.42):
        for y in (0.715, 0.78):
            top.append(bevel(f"tl{z}{y}", [0, y, z], 0.022, 2.6, "x", OAK2))
    for x in (-1.2, 1.2):
        top.append(bevel(f"te{x}", [x, 0.715, 0], 0.03, 1.0, "z", OAK2))
    w = [group("top", top)]
    for sx in (-1, 1):
        x, k = sx * 0.85, "r" if sx > 0 else "l"
        bearer = [box("b", -0.065, 0.065, 0.63, 0.72, -0.37, 0.37)]
        for z in (-0.37, 0.37):
            bearer.append(bevel(f"end{z}", [0, 0.63, z], 0.085, 0.3, "x"))
            bearer += [bevel(f"side{z}{e}", [e, 0.63, z * 0.75], 0.026, 0.13, "z") for e in (-0.065, 0.065)]
        w.append(group("bearer" + k, bearer, at=[x, 0, 0]))
        for sz in (-1, 1):
            ang = -sz * math.degrees(math.atan2(0.19, 0.68))
            leg = [box("post", -0.065, 0.065, -0.39, 0.39, -0.05, 0.05)]
            leg += [bevel(f"ch{a}{b}", [a * 0.065, -0.02, b * 0.05], 0.028, 0.44, "y") for a in (-1, 1) for b in (-1, 1)]
            w.append(group(f"leg{k}{sz}", [group("l", leg, at=[0, 0.33, sz * 0.238], rotate=[round(ang, 2), 0, 0]),
                                           box("floor", -0.2, 0.2, -0.3, 0, -0.6, 0.6, mode="sub")], at=[x, 0, 0]))
            w.append(rod(f"peg_low{k}{sz}", [x - 0.074, 0.3, sz * 0.246], [x + 0.074, 0.3, sz * 0.246], 0.022, PEG))
            w.append(rod(f"peg_high{k}{sz}", [x - 0.082, 0.674, sz * 0.14], [x + 0.082, 0.674, sz * 0.14], 0.022, PEG))
            w.append(rod(f"peg_top{k}{sz}", [x, 0.75, sz * 0.27], [x, 0.786, sz * 0.27], 0.024, PEG))
        w.append(box("crossbar" + k, x - 0.028, x + 0.028, 0.235, 0.365, -0.3, 0.3, OAK2))
        splat = [box("s", -0.022, 0.022, 0.36, 0.635, -0.12, 0.12, OAK2)]
        for z in (-1, 1):
            splat.append(rod(f"waist{z}", [-0.1, 0.5, z * 0.19], [0.1, 0.5, z * 0.19], 0.09, OAK2, mode="sub"))
        for i, (dy, dz) in enumerate(((0.028, 0), (-0.028, 0), (0, 0.028), (0, -0.028))):
            splat.append(rod(f"foil{i}", [-0.1, 0.5 + dy, dz], [0.1, 0.5 + dy, dz], 0.027, OAK2, mode="sub"))
        w.append(group("splat" + k, splat, at=[x, 0, 0]))
        w.append(box("tenon" + k, *sorted((sx * 0.8, sx * 1.02)), 0.263, 0.337, -0.023, 0.023))
        w.append(cube("wedge" + k, [sx * 0.925, 0.305, 0], [0.042, 0.19, 0.028], PEG, rotate=[0, 0, sx * 5], round=0.03))
    st = [box("s", -0.822, 0.822, 0.245, 0.355, -0.035, 0.035)]
    st += [bevel(f"c{y}{z}", [0, y, z], 0.024, 1.3, "x") for y in (0.245, 0.355) for z in (-0.035, 0.035)]
    w.append(group("stretcher", st))
    return w


def lectern():
    w = []
    for axis in "xz":
        def b(n, u0, u1, y0, y1, h, c=OAK, **k):
            return box(n, u0, u1, y0, y1, -h, h, c, **k) if axis == "x" else box(n, -h, h, y0, y1, u0, u1, c, **k)
        other = "z" if axis == "x" else "x"
        arm = [b("beam", -0.33, 0.33, 0.035, 0.12, 0.045)]
        for u in (-0.33, 0.33):
            at = [u, 0.12, 0] if axis == "x" else [0, 0.12, u]
            arm.append(bevel(f"end{u}", at, 0.075, 0.2, other))
        for e in (-0.045, 0.045):
            for u in (-0.19, 0.19):
                at = [u, 0.12, e] if axis == "x" else [e, 0.12, u]
                arm.append(bevel(f"side{e}{u}", at, 0.024, 0.14, axis))
        w.append(group("arm" + axis, arm))
        for s in (-1, 1):
            w.append(b(f"pad{axis}{s}", *sorted((s * 0.22, s * 0.31)), 0, 0.045, 0.052, OAK2))
            # curved brace standing on the arm, pegged into the stem block
            br = [b("p", *sorted((s * 0.065, s * 0.25)), 0.115, 0.34, 0.022, OAK2)]
            c = [s * 0.27, 0.36, 0] if axis == "x" else [0, 0.36, s * 0.27]
            d = [0.1, 0, 0] if axis == "z" else [0, 0, 0.1]
            br.append(rod("sweep", [c[i] - d[i] for i in range(3)], [c[i] + d[i] for i in range(3)], 0.19, OAK2, mode="sub"))
            h = [s * 0.115, 0.175, 0] if axis == "x" else [0, 0.175, s * 0.115]
            br.append(rod("eye", [h[i] - d[i] for i in range(3)], [h[i] + d[i] for i in range(3)], 0.022, OAK2, mode="sub"))
            w.append(group(f"brace{axis}{s}", br))
        # halving seam on top of the crossing
        w.append(rod(f"peg_brace{axis}", [-0.082 if axis == "x" else 0, 0.3, -0.082 if axis == "z" else 0],
                     [0.082 if axis == "x" else 0, 0.3, 0.082 if axis == "z" else 0], 0.015, PEG))
    blk = [box("b", -0.07, 0.07, 0.11, 0.36, -0.07, 0.07)]
    blk += [bevel(f"c{a}{b}", [a * 0.07, 0.29, b * 0.07], 0.035, 0.09, "y") for a in (-1, 1) for b in (-1, 1)]
    w.append(group("base_block", blk))
    prof = [[0.06, -0.3], [0.04, -0.24], [0.062, -0.16], [0.066, -0.11], [0.038, 0.04], [0.032, 0.14], [0.034, 0.21], [0.058, 0.3]]
    w.append({"name": "stem", "brush": "lathe", "at": [0, 0.65, 0], "color": OAK2, "profile": prof})
    for i, (y, r) in enumerate(((0.37, 0.068), (0.41, 0.054), (0.78, 0.052), (0.94, 0.07))):
        w.append(rod(f"collar{i}", [0, y - 0.011, 0], [0, y + 0.011, 0], r, OAK, round=0.1))
    tilt = 28
    c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    cy = 1.17
    head = [box("h", -0.075, 0.075, 0.945, 1.25, -0.085, 0.085),
            cube("cut", [0, round(cy + 0.2 * c, 4), round(0.2 * s, 4)], [0.5, 0.4, 0.8], OAK, rotate=[tilt, 0, 0], mode="sub", round=0)]
    head += [bevel(f"c{a}{b}", [a * 0.075, 1.02, b * 0.085], 0.035, 0.09, "y") for a in (-1, 1) for b in (-1, 1)]
    w.append(group("head", head))
    w.append(rod("peg_head", [-0.088, 1.05, 0], [0.088, 1.05, 0], 0.018, PEG))
    desk = [box("board", -0.31, 0.31, -0.022, 0.022, -0.23, 0.23, OAK2),
            box("field", -0.26, 0.26, 0.01, 0.06, -0.17, 0.155, OAK2, mode="sub")]
    loz = [cube("o", [0, 0.01, -0.008], [0.14, 0.022, 0.14], OAK, rotate=[0, 45, 0], round=0),
           cube("i", [0, 0.01, -0.008], [0.085, 0.1, 0.085], OAK, rotate=[0, 45, 0], mode="sub", round=0)]
    boss = rod("boss", [0, 0.0, -0.008], [0, 0.026, -0.008], 0.025, PEG)
    ledge = [box("l", -0.32, 0.32, 0.0, 0.062, 0.19, 0.235, OAK), bevel("c", [0, 0.062, 0.235], 0.025, 0.8, "x")]
    crest = [box("r", -0.32, 0.32, 0.0, 0.048, -0.235, -0.195, OAK)]
    crest += [rod(f"bead{e}", [e * 0.31, 0.028, -0.242], [e * 0.31, 0.028, -0.188], 0.032, OAK) for e in (-1, 1)]
    ribs = []
    for e in (-1, 1):
        rib = [box("r", e * 0.2 - 0.022, e * 0.2 + 0.022, -0.07, -0.015, -0.2, 0.2)]
        rib += [bevel(f"c{z}", [e * 0.2, -0.07, z], 0.07, 0.1, "x") for z in (-0.2, 0.2)]
        ribs.append(group(f"rib{e}", rib))
    pegs = [rod(f"dp{a}{b}", [a * 0.2, 0.0, b * 0.2], [a * 0.2, 0.028, b * 0.2], 0.015, PEG) for a in (-1, 1) for b in (-1, 0.8)]
    w.append(group("desk", [group("top", desk), group("lozenge", loz), boss, group("ledge", ledge), group("crest", crest), *ribs, *pegs],
                   at=[0, cy, 0], rotate=[tilt, 0, 0]))
    return w


def bench_settle():
    w = []
    for sx in (-1, 1):
        x0, x1 = sorted((sx * 0.745, sx * 0.8))
        xm = sx * 0.7725

        def xrod(n, y, z, r, c=OAK, pad=0.1, **k):
            return rod(n, [xm - pad, y, z], [xm + pad, y, z], r, c, **k)
        end = [box("lower", x0, x1, 0, 0.66, -0.26, 0.27),
               box("back", x0, x1, 0, 1.33, -0.26, -0.07),
               group("sweep", [box("f", x0, x1, 0.65, 0.93, -0.075, 0.09), xrod("cut", 0.93, 0.09, 0.2, mode="sub")]),
               xrod("round_top", 1.33, -0.165, 0.095, pad=0.0275),
               xrod("foot_arch", 0.0, 0.005, 0.14, mode="sub"),
               box("panel", *sorted((sx * 0.787, sx * 0.83)), 0.22, 0.56, -0.19, 0.2, mode="sub"),
               box("mullion", *sorted((sx * 0.77, sx * 0.797)), 0.21, 0.57, -0.015, 0.025),
               *[xrod(f"foil{i}", 1.19 + dy, -0.135 + dz, 0.027, mode="sub") for i, (dy, dz) in enumerate(((0.03, 0), (-0.018, 0.027), (-0.018, -0.027)))],
               xrod("eye", 1.34, -0.165, 0.034, mode="sub")]
        w.append(group(f"end{sx}", end))
        arm = [box("a", *sorted((sx * 0.725, sx * 0.83)), 0.65, 0.71, -0.08, 0.27, OAK2),
               rod("knob", [sx * 0.72, 0.68, 0.27], [sx * 0.835, 0.68, 0.27], 0.05, OAK2)]
        arm.append(rod("scroll", [sx * 0.6, 0.68, 0.27], [sx * 0.95, 0.68, 0.27], 0.017, OAK, mode="sub"))
        w.append(group(f"arm{sx}", arm))
        w.append(rod(f"arm_eye{sx}", [sx * 0.73, 0.68, 0.27], [sx * 0.842, 0.68, 0.27], 0.02, PEG))
        w.append(box(f"cap{sx}", *sorted((sx * 0.735, sx * 0.81)), 0.0, 0.06, -0.27, -0.13, OAK2))
        for i, y in enumerate((0.16, 0.405, 0.52, 1.25)):  # through tenons and their pegs
            z = 0.235 if i < 2 else -0.22
            w.append(box(f"tenon{sx}{i}", *sorted((sx * 0.79, sx * 0.816)), y - 0.026, y + 0.026, z - 0.016, z + 0.016, OAK2))
            edge, o = (0.27, 1) if i < 2 else (-0.26, -1)  # drawbore peg in from the board edge, across the tenon
            w.append(rod(f"tpeg{sx}{i}", [sx * 0.7725, y, edge - o * 0.05], [sx * 0.7725, y, edge + o * 0.008], 0.015, PEG))

    seat = [box("s", -0.75, 0.75, 0.43, 0.48, -0.21, 0.29, OAK2),
            box("lid_back", -0.66, 0.66, 0.468, 0.5, -0.108, -0.1, OAK, mode="sub"),
            *[box(f"lid_end{x}", x - 0.004, x + 0.004, 0.468, 0.5, -0.104, 0.3, OAK, mode="sub") for x in (-0.66, 0.66)],
            bevel("nose_lo", [0, 0.43, 0.29], 0.03, 1.6, "x", OAK2), bevel("nose_hi", [0, 0.48, 0.29], 0.016, 1.6, "x", OAK2)]
    w.append(group("seat", seat))
    for x in (-0.45, 0.45):
        w.append(box(f"strap{x}", x - 0.022, x + 0.022, 0.475, 0.489, -0.19, 0.02, PEG))
        w.append(rod(f"knuckle{x}", [x - 0.045, 0.482, -0.104], [x + 0.045, 0.482, -0.104], 0.014, PEG))

    # box front: rails, stiles, fielded panels
    front = [box("bottom", -0.75, 0.75, 0.11, 0.19, 0.21, 0.26), box("top", -0.75, 0.75, 0.37, 0.44, 0.21, 0.26)]
    xs = (-0.725, -0.3625, 0, 0.3625, 0.725)
    front += [box(f"st{i}", x - 0.035, x + 0.035, 0.18, 0.38, 0.21, 0.26) for i, x in enumerate(xs)]
    w.append(group("front", front))
    for i in range(4):
        xm = (xs[i] + xs[i + 1]) / 2
        w.append(box(f"fpanel{i}", xm - 0.15, xm + 0.15, 0.18, 0.38, 0.213, 0.232, OAK2))
        dia = [cube("o", [xm, 0.28, 0.237], [0.105, 0.105, 0.022], OAK2, rotate=[0, 0, 45], round=0)]
        w.append(group(f"diamond{i}", dia))
        w.append(rod(f"rose{i}", [xm, 0.28, 0.24], [xm, 0.28, 0.258], 0.022, OAK))
    w += [box("floor_board", -0.75, 0.75, 0.13, 0.165, -0.22, 0.22), box("box_back", -0.75, 0.75, 0.13, 0.44, -0.23, -0.2)]

    # framed back with linenfold panels
    xs = (-0.71, -0.237, 0.237, 0.71)
    rails = [box("r0", -0.75, 0.75, 0.475, 0.565, -0.245, -0.19), box("r1", -0.75, 0.75, 1.2, 1.3, -0.245, -0.19)]
    rails += [box(f"s{i}", x - 0.042, x + 0.042, 0.56, 1.205, -0.245, -0.19) for i, x in enumerate(xs)]
    rails += [bevel(f"rc{y}", [0, y, -0.19], 0.026, 1.6, "x") for y in (0.565, 1.2)]
    w.append(group("back_frame", rails))
    for i in range(3):
        xm = (xs[i] + xs[i + 1]) / 2
        w.append(box(f"bpanel{i}", xm - 0.2, xm + 0.2, 0.55, 1.215, -0.232, -0.21, OAK2))
        for j, dx in enumerate((-0.11, -0.055, 0, 0.055, 0.11)):
            h = 0.035 if j % 2 else 0
            w.append(box(f"fold{i}{j}", xm + dx - 0.017, xm + dx + 0.017, 0.625 + h, 1.14 - h, -0.215, -0.19 if j % 2 == 0 else -0.198,
                         OAK2 if j % 2 == 0 else OAK, round=0.05))
    crest = [box("c", -0.75, 0.75, 1.29, 1.37, -0.26, -0.175, OAK2), bevel("lo", [0, 1.29, -0.175], 0.045, 1.6, "x", OAK2),
             bevel("hi", [0, 1.37, -0.175], 0.025, 1.6, "x", OAK2)]
    crest += [box(f"notch{i}", x - 0.035, x + 0.035, 1.34, 1.4, -0.3, -0.1, OAK2, mode="sub") for i, x in enumerate((-0.54, -0.36, -0.18, 0, 0.18, 0.36, 0.54))]
    w.append(group("crest", crest))
    for i, x in enumerate((-0.71, -0.237, 0.237, 0.71)):
        for y in (0.52, 1.25):
            w.append(rod(f"peg{i}{y}", [x, y, -0.254], [x, y, -0.181], 0.016, PEG))
        w.append(rod(f"fpeg{i}", [x * 1.02, 0.405, 0.24], [x * 1.02, 0.405, 0.268], 0.015, PEG))
    return w


DIRS = {"bench_settle": "props/furniture/bench_settle", "lectern": "props/furniture/lectern", "table_trestle": "props/furniture/table_trestle"}

if __name__ == "__main__":
    n = sys.argv[1]
    spec = {"layers": [layer("Wood", [sharp(o) for o in globals()[n]()], 0.75)]}
    json.dump(spec, open(ROOT_M / DIRS[n] / "candidates" / "c01.json", "w"), indent=1)
