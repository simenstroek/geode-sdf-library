"""Medieval: thatched roof section, timber roof truss, clay bread oven.
    python tools/designs/roof_thatch.py roof_thatch|truss_hammerbeam|bread_oven   -> writes candidates/c01.json
"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parent), str(here.parents[1])]
from med_lib import ST, ST2, ST3, DK, ROOT_M, group, ashlar
from hand_batch4 import cube, rod, layer
from chimney_stack import box, cut, r4, slope, P, C, S, TAN

STRAW, STRAW2, STRAW3 = "#bfa060", "#cdb070", "#a88c50"
W1, W2, W3 = "#8a6440", "#a07850", "#94704a"


def clip():
    return box("clipx", [0, 2, 0], [3.0, 8, 9], STRAW, mode="intersect")


def roof_thatch():
    H, T, L = 2.86, 0.42, 3.11

    def half(n, kids):  # one slope, trimmed at the ridge plane, mirrored to the other side
        return group(n, [slope(n + "s", H, kids), cut(n + "trim", [0, 2, -1.5], [4, 6, 3], STRAW)], mirror="z")

    body = [box("under", [0, -T / 2 - 0.04, (L - 0.26) / 2], [3.0, T - 0.08, L - 0.26], STRAW3, round=0),
            box("mid", [0, -0.2, (L - 0.13) / 2], [3.0, 0.24, L - 0.13], STRAW, round=0)]
    e = (L - 0.3) / 3
    for k in range(3):  # three stepped courses, the lowest one is the eave
        z0, z1 = 0.3 + k * e - 0.12, 0.3 + (k + 1) * e
        body.append(box(f"course{k}", [0, -0.075, (z0 + z1) / 2], [3.0, 0.15, z1 - z0], [STRAW, STRAW2][k % 2], rotate=[-3, 0, 0]))
        for i in range(20):  # ragged cut ends, period 0.15
            x = -1.5 + (i + 0.5) * 0.15
            d = (0.09, 0.06, 0.11, 0.07)[(i + k) % 4]
            body.append(cut(f"rag{k}_{i}", [x, -0.02, z1 + 0.02], [d, 0.24, d], STRAW3, rotate=[0, 45, 0]))
        for i in range(19):  # combed straw: short V grooves
            x = -1.425 + i * 0.158
            a, ln = ((i * 7 + k * 3) % 10) / 16, (0.28, 0.4, 0.2)[(i + k) % 3]
            body.append(cut(f"comb{k}_{i}", [x, 0.01, z0 + 0.15 + a * (z1 - z0 - 0.3)], [0.036, 0.036, ln], STRAW3, rotate=[0, 0, 45]))
    cap = [box("cap", [0, 0.03, 0.34], [3.0, 0.13, 0.68], STRAW2)]
    for i in range(6):  # pointed lower edge, period 0.5
        x = -1.5 + 0.5 * i
        cap.append(cut(f"point{i}", [x, 0.03, 0.72], [0.3, 0.3, 0.3], STRAW3, rotate=[0, 45, 0]))
    cap.append(cut("point6", [1.5, 0.03, 0.72], [0.3, 0.3, 0.3], STRAW3, rotate=[0, 45, 0]))
    accent = [half("thatch", body), half("ridgecap", cap),
              rod("roll", [-1.5, H - 0.1, 0], [1.5, H - 0.1, 0], 0.25, STRAW2), clip()]

    spars = []
    for n, z, y in (("lig0", 0.22, 0.1), ("lig1", 0.52, 0.1), ("lig_eave", L - 0.34, 0.02)):
        spars.append(rod(n, [-1.5, y, z], [1.5, y, z], 0.034, W1))
    for i in range(6):  # crossed spars between the two ridge liggers
        x = -1.5 + 0.5 * i
        spars += [rod(f"xa{i}", [x, 0.11, 0.22], [x + 0.5, 0.11, 0.52], 0.028, W2),
                  rod(f"xb{i}", [x, 0.11, 0.52], [x + 0.5, 0.11, 0.22], 0.028, W2)]
    for i in range(12):  # hazel staples pinning the eave ligger
        x = -1.5 + (i + 0.5) * 0.25
        spars.append(rod(f"staple{i}", [x - 0.05, 0.035, L - 0.42], [x + 0.05, 0.035, L - 0.26], 0.026, W2))
    wood = [group("spars", [slope("sparslope", H, spars)], mirror="z"),
            rod("ridge_spar", [-1.5, H + 0.15, 0], [1.5, H + 0.15, 0], 0.04, W1)]
    frame = []
    for i, x in enumerate((-1.0, 0.0, 1.0)):
        frame.append(box(f"rafter{i}", [x, -T - 0.06, (0.4 + 3.14) / 2], [0.12, 0.14, 3.14 - 0.4], W1, round=0.05))
    for i, z in enumerate((0.95, 1.7, 2.45)):
        frame.append(box(f"batten{i}", [0, -T + 0.005, z], [3.0, 0.05, 0.08], W3))
    wood.append(group("rafters", [slope("rafterslope", H, frame)], mirror="z"))
    for i, x in enumerate((-1.0, 0.0, 1.0)):
        y_at = lambda z: H - (T + 0.06) / C - z * TAN  # rafter centre line height at z
        wood += [box(f"tie{i}", [x, 0.14, 0], [0.13, 0.14, 3.5], W2, round=0.05),
                 box(f"collar{i}", [x + 0.07, 1.55, 0], [0.08, 0.13, 2 * (H - (T + 0.06) / C - 1.55) / TAN + 0.14], W2, round=0.05),
                 rod(f"peg{i}", [x - 0.09, 1.55, (y_at(0) - 1.55) / TAN], [x + 0.13, 1.55, (y_at(0) - 1.55) / TAN], 0.028, W3, mirror="z")]
    wood += [box("plate", [0, 0.07, 1.55], [3.0, 0.14, 0.18], W3, mirror="z", round=0.04),
             box("purlin", [0, y_at(0) - 0.1, 0], [3.0, 0.14, 0.12], W3, round=0.04), clip()]
    return {"layers": [layer("Accent", accent, 0.95), layer("Wood", wood, 0.75)]}


def peg(n, x, y, depth=0.3):
    return rod(n, [round(x, 3), round(y, 3), -depth / 2 - 0.015], [round(x, 3), round(y, 3), depth / 2 + 0.015], 0.036, "#b89064", round=0.1)


def brace(n, cx, cy, r, w, box_at, box_size, c, side):
    """Arched brace: a flat ring clipped to the angle between post and beam."""
    return group(n, [rod(n + "o", [side * cx, cy, -0.09], [side * cx, cy, 0.09], r + w / 2, c, round=0),
                     rod(n + "i", [side * cx, cy, -0.3], [side * cx, cy, 0.3], r - w / 2, c, mode="sub"),
                     box(n + "clip", [side * box_at[0], box_at[1], 0], [box_size[0], box_size[1], 0.4], c, mode="intersect")])


def truss_hammerbeam():
    post_x, post_w = 2.82, 0.3
    face = post_x - post_w / 2  # inner face of the wall post
    tb0, tb1 = 2.1, 2.45        # tie beam
    pitch = math.radians(40)
    t = math.tan(pitch)
    apex = tb1 + 2.85 * t       # rafter centre line: (2.85, tb1) to (0, apex)
    yc = lambda x: apex - abs(x) * t
    s = []
    for sd, n in ((1, "R"), (-1, "L")):
        X = lambda x: sd * x
        s += [box("post" + n, [X(post_x), tb0 / 2 + 0.02, 0], [post_w, tb0 + 0.04, 0.28], W1, round=0.03),
              box("foot" + n, [X(post_x), 0.09, 0], [0.36, 0.18, 0.32], W3, round=0.08),
              box("footm" + n, [X(post_x), 0.21, 0], [0.33, 0.07, 0.3], W2, round=0.35),
              box("jowl" + n, [X(face - 0.02), tb0 - 0.14, 0], [0.16, 0.28, 0.28], W1, round=0.04),
              box("jowl2" + n, [X(face - 0.01), tb0 - 0.33, 0], [0.1, 0.14, 0.28], W1, round=0.5)]
        for k, z in enumerate((-0.14, 0.14)):  # stop-chamfered inner arrises of the post
            s.append(cut(f"pch{n}{k}", [X(face), 0.62, z], [0.075, 0.6, 0.075], W3, rotate=[0, 45, 0]))
        # principal rafter, seated on the tie end and tenoned into the king post
        rl = math.hypot(2.95, 2.95 * t)
        rafter = [box("rf" + n, [X(1.45), yc(1.45), 0], [rl, 0.26, 0.26], W2, rotate=[0, 0, -sd * 40], round=0.02),
                  box("rfc" + n, [X(1.5), tb1 + 2, 0], [2.96, 4.1, 0.5], W2, mode="intersect")]
        for k, x in enumerate((0.95, 2.05)):  # purlin housings in the back of the rafter
            y = yc(x) + 0.13 / math.cos(pitch)
            rafter.append(cut(f"trench{n}{k}", [X(x), y, 0], [0.2, 0.14, 0.5], W3, rotate=[0, 0, -sd * 40]))
        s.append(group("principal" + n, rafter))
        # curved brace, wall post to tie beam
        a, r = 1.45, 1.65
        s.append(brace("arch" + n, face - 0.0 - a, tb0 - a, r, 0.19, (face - 0.6, tb0 - 0.55), (1.3, 1.2), W3, sd))
        # raking strut, king post to principal
        x0, y0, x1, y1 = 0.08, tb1 + 0.22, 1.45, yc(1.45) - 0.02
        ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
        s.append(box("strut" + n, [X((x0 + x1) / 2), (y0 + y1) / 2, 0], [math.hypot(x1 - x0, y1 - y0), 0.17, 0.2], W1, rotate=[0, 0, round(sd * ang, 2)], round=0.02))
        s += [peg("pg_post" + n, X(post_x), tb0 - 0.13), peg("pg_tie" + n, X(post_x), tb0 + 0.17),
              peg("pg_foot" + n, X(2.42), tb1 - 0.1), peg("pg_raft" + n, X(2.5), yc(2.5)),
              peg("pg_strut" + n, X(1.42), yc(1.42)), peg("pg_brace_a" + n, X(face + 0.07), 1.3),
              peg("pg_brace_b" + n, X(face - 0.7), tb0 + 0.07), peg("pg_king" + n, X(0.07), yc(0.2) - 0.03)]
    tie = [box("tie", [0, (tb0 + tb1) / 2, 0], [6.0, tb1 - tb0, 0.3], W1, round=0.02)]
    for k, z in enumerate((-0.15, 0.15)):
        for i, x in enumerate((-0.72, 0.72)):  # stop chamfers between the joints
            tie.append(cut(f"tch{i}{k}", [x, tb0, z], [1.05, 0.09, 0.09], W3, rotate=[45, 0, 0]))
        tie.append(cut(f"tline{k}", [0, tb1 - 0.09, z], [5.7, 0.028, 0.04], W3))
    s.append(group("tiebeam", tie))
    top = apex + 0.22
    king = [box("king", [0, (tb1 + top) / 2 - 0.03, 0], [0.24, top - tb1 + 0.06, 0.28], W2, round=0.02),
            box("head", [0, apex - 0.02, 0], [0.4, 0.5, 0.28], W2, round=0.03),
            box("kfoot", [0, tb1 + 0.13, 0], [0.38, 0.3, 0.28], W2, round=0.03),
            cut("ridge", [0, top, 0], [0.13, 0.22, 0.5], W3)]
    for sd in (1, -1):
        king.append(cut(f"neck{sd + 1}", [sd * 0.225, apex - 0.4, 0], [0.12, 0.3, 0.5], W3, rotate=[0, 0, sd * 28]))
        for z in (-0.14, 0.14):
            king.append(cut(f"kch{sd + 1}{int(z > 0)}", [sd * 0.12, (tb1 + apex) / 2 - 0.05, z], [0.065, apex - tb1 - 0.9, 0.065], W3, rotate=[0, 45, 0]))
    s.append(group("kingpost", king))
    s += [peg("pg_ktie", 0, tb0 + 0.18), peg("pg_kfoot", 0, tb1 + 0.12)]
    return {"layers": [layer("Wood", s, 0.7)]}


def bread_oven():
    BR, BR2, BR3, SOOT = "#a85a40", "#b96a4c", "#94503a", "#6e4a3a"
    CL, CL2 = "#cdb696", "#bfa582"
    cz, ys = -0.12, 0.98  # dome centre and top of the stone slab

    def mouth(n, w, spring, z0, z1, c, mode="sub"):
        return group(n, [rod(n + "a", [0, spring, z0], [0, spring, z1], w, c),
                         box(n + "j", [0, (spring + ys) / 2, (z0 + z1) / 2], [2 * w, spring - ys, z1 - z0], c)], mode=mode)

    # stone base: core, joints on all four faces, wood-store niche, slab and hearth shelf
    base = [box("foot", [0, 0.07, 0], [1.78, 0.14, 1.78], ST2, round=0.1),
            box("core", [0, 0.49, 0], [1.66, 0.74, 1.66], ST, round=0.015)]
    rows = (0.14, 0.39, 0.62)
    for k, y in enumerate(rows):
        if k:
            base.append(cut(f"bedz{k}", [0, y, 0.83], [1.7, 0.03, 0.07], DK, mirror="z"))
            base.append(cut(f"bedx{k}", [0.83, y, 0], [0.07, 0.03, 1.7], DK, mirror="x"))
        top = rows[k + 1] if k < 2 else 0.86
        for j, v in enumerate(((-0.42, 0.13, 0.55), (-0.62, 0.5), (-0.3, 0.3))[k]):
            base.append(cut(f"hz{k}_{j}", [v, (y + top) / 2, 0.83], [0.03, top - y, 0.07], DK, mirror="z"))
            base.append(cut(f"hx{k}_{j}", [0.83, (y + top) / 2, -v], [0.07, top - y, 0.03], DK, mirror="x"))
    base += [group("niche", [rod("na", [0, 0.36, 0.2], [0, 0.36, 1.1], 0.33, DK),
                             box("nh", [0, 0.71, 0.65], [0.8, 0.7, 1.0], DK, mode="intersect"),
                             box("nj", [0, 0.255, 0.65], [0.66, 0.23, 0.9], DK)], mode="sub"),
             box("slab", [0, 0.92, 0], [1.84, 0.12, 1.84], ST3, round=0.12),
             box("shelf", [0, 0.92, 0.95], [0.86, 0.12, 0.22], ST3, round=0.12),
             box("corbel", [0.3, 0.8, 0.88], [0.14, 0.13, 0.14], ST2, mirror="x", round=0.15)]
    for x in (-0.46, 0.46):
        base.append(cut(f"sj{int(x > 0)}", [x, 0.92, 0], [0.025, 0.14, 2.3], DK))
    # niche arch stones
    ring = [rod("vo", [0, 0.36, 0.76], [0, 0.36, 0.855], 0.47, ST2), rod("vi", [0, 0.36, 0.5], [0, 0.36, 1.0], 0.33, ST2, mode="sub"),
            box("vk", [0, 0.61, 0.8], [1.2, 0.5, 0.3], ST2, mode="intersect")]
    for i, a in enumerate((30, 66, 114, 150)):
        ring.append(cut(f"vj{i}", [0.4 * math.cos(math.radians(a)), 0.36 + 0.4 * math.sin(math.radians(a)), 0.82], [0.2, 0.025, 0.2], DK, rotate=[0, 0, a]))
    base += [group("nring", ring), box("nkey", [0, 0.8, 0.82], [0.14, 0.2, 0.1], ST3, round=0.05)]

    # clay dome over a collar, with a baking chamber
    spring = ys + 0.17
    dome = [{"name": "dome", "brush": "lathe", "at": [0, ys, cz], "color": CL,
             "profile": [[0.74, -0.02], [0.735, 0.16], [0.68, 0.38], [0.56, 0.58], [0.37, 0.72], [0.18, 0.79], [0.0, 0.81]]},
            rod("collar", [0, ys - 0.01, cz], [0, ys + 0.09, cz], 0.775, CL2, round=0.25),
            rod("band", [0, ys + 0.4, cz], [0, ys + 0.45, cz], 0.69, CL2, round=0.3),
            box("throat", [0, ys + 0.23, 0.38], [0.9, 0.48, 0.46], CL, round=0.18),
            {"name": "chamber", "brush": "sphere", "at": [0, ys, cz], "size": [1.1, 0.92, 1.1], "color": SOOT, "mode": "sub"},
            cut("floor", [0, ys - 0.25, 0], [2, 0.5, 2], SOOT),
            mouth("way", 0.23, spring, 0.0, 1.0, SOOT),
            box("seat", [0, ys + 0.3, 0.72], [0.84, 0.66, 0.3], CL, mode="sub"),
            cut("flueway", [0, 1.55, 0.38], [0.18, 0.6, 0.16], SOOT)]

    # brick mouth arch, key brick, flue
    arch = [rod("ao", [0, spring, 0.54], [0, spring, 0.75], 0.42, BR), mouth("legs", 0.42, spring, 0.54, 0.75, BR, "add"),
            mouth("hole", 0.23, spring, 0.3, 1.0, SOOT)]
    for i, a in enumerate((0, 30, 60, 120, 150, 180)):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        arch.append(cut(f"aj{i}", [0.33 * c, spring + 0.33 * s, 0.75], [0.23, 0.022, 0.07], SOOT, rotate=[0, 0, a]))
    key = group("keyb", [box("key", [0, spring + 0.34, 0.665], [0.19, 0.25, 0.21], BR2, round=0.03),
                         cut("kl", [0.13, spring + 0.34, 0.665], [0.08, 0.4, 0.3], BR2, rotate=[0, 0, -9]),
                         cut("kr", [-0.13, spring + 0.34, 0.665], [0.08, 0.4, 0.3], BR2, rotate=[0, 0, 9])])
    flue = [box("shaft", [0, 1.725, 0.38], [0.34, 0.65, 0.32], BR3, round=0.02),
            box("fcap", [0, 2.08, 0.38], [0.44, 0.09, 0.42], BR2, round=0.08),
            box("fneck", [0, 1.98, 0.38], [0.39, 0.05, 0.37], BR, round=0.05)]
    for k, y in enumerate((1.68, 1.8, 1.91)):
        flue += [cut(f"fb{k}", [0, y, 0.54], [0.36, 0.022, 0.05], SOOT), cut(f"fbb{k}", [0, y, 0.22], [0.36, 0.022, 0.05], SOOT),
                 cut(f"fs{k}", [0.17, y, 0.38], [0.05, 0.022, 0.36], SOOT, mirror="x"),
                 cut(f"fv{k}", [0.05 if k % 2 else -0.05, y - 0.06, 0.54], [0.022, 0.11, 0.05], SOOT)]
    flue.append(cut("bore", [0, 1.85, 0.38], [0.18, 0.8, 0.16], SOOT))
    brick = [group("mouth", arch), key, group("flue", flue)]
    return {"layers": [layer("Stone", base, 0.9), layer("Plaster", dome, 0.9), layer("Brick", brick, 0.85)]}


if __name__ == "__main__":
    t = sys.argv[1]
    cat = "village" if t == "bread_oven" else "roofs"
    out = ROOT_M / "architecture" / cat / t / "candidates" / "c01.json"
    json.dump(globals()[t](), open(out, "w"), indent=1)
    print(out)
