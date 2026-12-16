"""Medieval: Gothic pointed doorway, Romanesque portal, lancet window bay.
    python tools/designs/arch_pointed.py arch_pointed|arch_romanesque|window_lancet   -> writes candidates/c01.json
"""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from med_lib import ST, ST2, ST3, DK, ROOT_M, ashlar, group
from hand_batch4 import cube, rod, layer


def arch(n, c, w, spring, z0, z1, col=ST, **k):
    """Solid pointed arch above `spring`, half-width w, arc centres at x = -c and +c (c = 0 is round)."""
    R = w + c
    return group(n, [rod(n + "l", [-c, spring, z0], [-c, spring, z1], R, col),
                     rod(n + "r", [c, spring, z0], [c, spring, z1], R, col, mode="intersect"),
                     cube(n + "h", [0, spring + 2, (z0 + z1) / 2], [6, 4, abs(z1 - z0) + 0.2], col, mode="intersect", round=0)], **k)


def void(n, c, w, spring, z0, z1, col=ST, base=-0.3):
    return group(n, [cube(n + "j", [0, (base + spring) / 2 + 0.005, (z0 + z1) / 2], [2 * w, spring - base + 0.01, z1 - z0], col, round=0),
                     arch(n + "a", c, w, spring, z0, z1, col)], mode="sub")


def band(n, c, w0, w1, spring, z0, z1, col, **k):
    return group(n, [arch(n + "o", c, w1, spring, z0, z1, col), arch(n + "i", c, w0, spring - 0.2, z0 - 0.2, z1 + 0.2, col, mode="sub")], **k)


def radial(n, c, spring, w0, w1, z, depth, count, col=ST, thick=0.022):
    """Voussoir joints between half-widths w0 and w1, radial to the shared centres."""
    out, m = [], c + (w0 + w1) / 2
    amax = math.acos(c / m)
    for side in (-1, 1):
        for i in range(1, count + 1):
            if i == count:
                continue  # the apex joint is one vertical cut below
            a = amax * i / count
            out.append(cube(f"{n}{int(side > 0)}_{i}", [round(side * (m * math.cos(a) - c), 4), round(spring + m * math.sin(a), 4), z],
                            [w1 - w0 + 0.02, thick, depth], col, rotate=[0, 0, round(side * math.degrees(a), 3)], mode="sub", round=0))
    if c:  # pointed: one vertical apex joint
        lo, hi = (math.sqrt((c + w) ** 2 - c * c) for w in (w0, w1))
        out.append(cube(n + "apex", [0, round(spring + (lo + hi) / 2, 4), z], [thick, round(hi - lo + 0.06, 4), depth], col, mode="sub", round=0))
    return out


def lathe(n, at, prof, col):
    return {"name": n, "brush": "lathe", "at": at, "color": col, "profile": prof}


# ---------------------------------------------------------------- pointed doorway
def arch_pointed():
    c, sp, W = 0.6, 2.2, [0.6, 0.76, 0.92, 1.08]
    Z = [0.05, 0.2, 0.35]
    w = [cube("wall", [0, 2.08, 0], [3.0, 4.16, 0.94], ST, round=0.004),
         *ashlar("f", -1.5, 1.5, 0, 3.9, 0.47, ST, 0.39, 0.7), *ashlar("b", -1.5, 1.5, 0, 3.9, -0.47, ST, 0.39, 0.7),
         void("door", c, W[0], sp, -1, 1)]
    for s, k in ((1, "f"), (-1, "b")):
        for i in range(3):
            z0, z1 = sorted([s * Z[i], s * 0.8])
            w.append(void(f"order{k}{i}", c, W[i + 1], sp, z0, z1))
    for s, k in ((1, "f"), (-1, "b")):
        for i in range(3):  # roll mouldings continuing the colonnettes round the arch
            z, x = s * (Z[i] + 0.075), W[i + 1] - 0.075
            w.append(band(f"roll{k}{i}", c, x - 0.05, x + 0.055, sp, z - 0.052, z + 0.052, ST3 if i % 2 else ST2))
    w += radial("vj", c, sp, 0.58, 1.14, 0, 1.3, 7)
    for s, k in ((1, "f"), (-1, "b")):
        z = s * 0.49
        w.append(band(f"hood{k}", c, 1.14, 1.27, sp, z - 0.06, z + 0.06, ST3))
        w.append(band(f"hoodfillet{k}", c, 1.2, 1.3, sp, z - 0.03, z + 0.03, ST2))
    w.append(cube("cope", [0, 4.2, 0], [3.0, 0.14, 1.12], ST3, round=0.2))
    add = []
    for x in (1.0,):
        add += [cube("plinth", [1.05, 0.17, 0], [0.9, 0.34, 1.1], ST2, round=0.04),
                cube("plinth_top", [1.05, 0.37, 0], [0.9, 0.08, 1.02], ST3, round=0.3)]
    for s, k in ((1, "f"), (-1, "b")):
        for i in range(3):
            x, z = W[i + 1] - 0.075, s * (Z[i] + 0.075)
            add += [cube(f"sock{k}{i}", [x, 0.46, z], [0.15, 0.12, 0.15], ST2, round=0.08),
                    lathe(f"base{k}{i}", [x, 0.57, z], [[0.085, -0.07], [0.087, -0.035], [0.06, -0.01], [0.072, 0.025], [0.052, 0.07]], ST3),
                    rod(f"shaft{k}{i}", [x, 0.6, z], [x, sp - 0.2, z], 0.055, ST3 if i % 2 else ST2),
                    lathe(f"ring{k}{i}", [x, 1.35, z], [[0.052, -0.05], [0.082, 0.0], [0.052, 0.05]], ST3),
                    lathe(f"bell{k}{i}", [x, sp - 0.15, z], [[0.055, -0.1], [0.075, -0.085], [0.058, -0.06], [0.065, 0.0], [0.095, 0.08]], ST3),
                    cube(f"abacus{k}{i}", [x, sp - 0.035, z], [0.165, 0.09, 0.165], ST2, round=0.06)]
        add += [cube(f"impost{k}", [1.32, sp - 0.035, s * 0.49], [0.36, 0.09, 0.12], ST3, round=0.1),
                cube(f"label{k}", [1.21, sp - 0.14, s * 0.5], [0.18, 0.18, 0.14], ST2, round=0.15),
                cube(f"labelboss{k}", [1.21, sp - 0.14, s * 0.565], [0.09, 0.09, 0.06], ST3, rotate=[0, 0, 45], round=0.1)]
    w.append(group("jambs", add, mirror="x"))
    return {"layers": [layer("Stone", w, 0.9)]}


# ---------------------------------------------------------------- romanesque portal
def chevrons(n, sp, r0, r1, z, count, col=ST):
    out, step = [], math.pi / count
    pt = lambda r, a: (r * math.cos(a), sp + r * math.sin(a))
    for i in range(count):
        for j, (a, b) in enumerate((((r0, i * step), (r1, (i + 0.5) * step)), ((r1, (i + 0.5) * step), (r0, (i + 1) * step)))):
            (x0, y0), (x1, y1) = pt(*a), pt(*b)
            out.append(cube(f"{n}{i}_{j}", [round((x0 + x1) / 2, 4), round((y0 + y1) / 2, 4), z],
                            [round(math.hypot(x1 - x0, y1 - y0) + 0.035, 4), 0.072, 0.09], col,
                            rotate=[0, 0, round(math.degrees(math.atan2(y1 - y0, x1 - x0)), 3)], mode="sub", round=0))
    return out


def arch_romanesque():
    sp, W, Z = 1.95, [0.68, 0.9, 1.12, 1.34], [0.08, 0.21, 0.34]
    w = [cube("wall", [0, 1.9, 0], [3.5, 3.8, 0.92], ST, round=0.004),
         *ashlar("f", -1.75, 1.75, 0, 3.7, 0.46, ST, 0.37, 0.7), *ashlar("b", -1.75, 1.75, 0, 3.7, -0.46, ST, 0.37, 0.7),
         void("door", 0, W[0], sp, -1, 1)]
    for s, k in ((1, "f"), (-1, "b")):
        for i in range(3):
            z0, z1 = sorted([s * Z[i], s * 0.8])
            w.append(void(f"order{k}{i}", 0, W[i + 1], sp, z0, z1))
    for s, k in ((1, "f"), (-1, "b")):
        for i in range(3):
            w += chevrons(f"zz{k}{i}", sp, W[i] + 0.058, W[i + 1] - 0.045, s * Z[i], 5 + i)
        w.append(band(f"label{k}", 0, 1.56, 1.69, sp, s * 0.48 - 0.07, s * 0.48 + 0.07, ST3))
        for i in range(36):  # billet moulding: notches in the label
            a = math.radians(2.5 + 5 * i)
            w.append(cube(f"billet{k}{i}", [round(1.625 * math.cos(a), 4), round(sp + 1.625 * math.sin(a), 4), s * 0.56], [0.14, 0.05, 0.09], ST2,
                          rotate=[0, 0, round(math.degrees(a), 3)], mode="sub", round=0))
    w += radial("vj", 0, sp, 1.34, 1.555, 0, 1.3, 8, thick=0.026)
    for s, k in ((1, "f"), (-1, "b")):  # keystone, proud and larger than its neighbours
        w.append(cube(f"key{k}", [0, sp + 1.5, s * 0.5], [0.34, 0.48, 0.16], ST2, round=0.05))
        w.append(cube(f"keyboss{k}", [0, sp + 1.5, s * 0.59], [0.13, 0.13, 0.06], ST3, rotate=[0, 0, 45], round=0.1))
    w.append(cube("cope", [0, 3.83, 0], [3.5, 0.14, 1.08], ST3, round=0.2))
    add = [cube("plinth", [1.23, 0.17, 0], [1.1, 0.34, 1.08], ST2, round=0.04), cube("plinth_top", [1.23, 0.37, 0], [1.1, 0.08, 1.0], ST3, round=0.3)]
    for s, k in ((1, "f"), (-1, "b")):
        for i in range(3):
            x, z = W[i + 1] - 0.095, s * (Z[i] + 0.085)
            cush = group(f"cush{k}{i}", [cube(f"cc{k}{i}", [x, sp - 0.22, z], [0.2, 0.22, 0.2], ST3, round=0),
                                        {"name": f"cs{k}{i}", "brush": "sphere", "at": [x, sp - 0.11, z], "size": [0.29, 0.44, 0.29], "color": ST3, "mode": "intersect"}])
            add += [cube(f"sock{k}{i}", [x, 0.46, z], [0.18, 0.12, 0.18], ST2, round=0.08),
                    lathe(f"base{k}{i}", [x, 0.57, z], [[0.098, -0.07], [0.102, -0.03], [0.07, 0.0], [0.086, 0.03], [0.064, 0.07]], ST3),
                    rod(f"shaft{k}{i}", [x, 0.6, z], [x, sp - 0.3, z], 0.068, ST2 if i % 2 else ST3),
                    lathe(f"neck{k}{i}", [x, sp - 0.335, z], [[0.064, -0.03], [0.09, 0.0], [0.064, 0.03]], ST2),
                    cush,
                    cube(f"abacus{k}{i}", [x, sp - 0.06, z], [0.21, 0.11, 0.21], ST2, round=0.03)]
        add.append(cube(f"impost{k}", [1.54, sp - 0.06, s * 0.48], [0.42, 0.11, 0.12], ST2, round=0.06))
    w.append(group("jambs", add, mirror="x"))
    return {"layers": [layer("Stone", w, 0.9)]}


# ---------------------------------------------------------------- lancet window bay
def window_lancet():
    c, sp, base = 0.6, 2.55, 1.1
    w = [cube("wall", [0, 2.0, 0], [2.0, 4.0, 0.6], ST, round=0.004),
         *ashlar("f", -1, 1, 0.3, 3.85, 0.3, ST, 0.355, 0.55), *ashlar("b", -1, 1, 0.3, 3.85, -0.3, ST, 0.355, 0.55),
         void("light", c, 0.3, sp, -1, 1, base=base)]
    for i, (z, hw) in enumerate(((-0.03, 0.37), (0.05, 0.43), (0.13, 0.49), (0.21, 0.55))):  # stepped splay
        w.append(void(f"splay{i}", c, hw, sp, z, 0.6, ST2 if i % 2 else ST3, base=base - 0.03 * i))
    w.append(void("rear", c, 0.42, sp, -0.6, -0.2, ST2, base=base - 0.08))
    w += radial("vj", c, sp, 0.28, 0.72, 0.15, 0.5, 5) + radial("vjb", c, sp, 0.4, 0.62, -0.27, 0.2, 4)
    w.append(band("seam", c, 0.62, 0.645, sp, -0.36, -0.27, ST, mode="sub"))
    w += [band("hood", c, 0.66, 0.77, sp, 0.24, 0.39, ST3), band("hoodfillet", c, 0.71, 0.8, sp, 0.26, 0.35, ST2),
          cube("label", [0.73, sp - 0.07, 0.32], [0.16, 0.16, 0.15], ST2, mirror="x", round=0.15),
          cube("labelboss", [0.73, sp - 0.07, 0.4], [0.08, 0.08, 0.05], ST3, mirror="x", rotate=[0, 0, 45], round=0.1),
          group("sill", [cube("sillblock", [0, base - 0.14, 0.17], [1.34, 0.22, 0.44], ST2, round=0.04),
                         cube("sillslope", [0, base + 0.08, 0.27], [1.6, 0.2, 0.6], ST2, rotate=[24, 0, 0], mode="sub", round=0),
                         cube("drip", [0, base - 0.27, 0.36], [1.6, 0.06, 0.08], ST2, mode="sub", round=0)]),
          cube("plinth", [0, 0.17, 0], [2.0, 0.34, 0.76], ST2, round=0.04),
          cube("plinth_top", [0, 0.36, 0], [2.0, 0.08, 0.68], ST3, round=0.35),
          cube("cope", [0, 4.0, 0], [2.0, 0.16, 0.78], ST3, round=0.2),
          cube("corbel", [-0.75, 3.85, 0], [0.18, 0.16, 0.72], DK, round=0.2, repeat={"linear": [4, 1, 1], "steps": [0.5, 0, 0]})]
    w[-1]["at"] = [0, 3.85, 0]

    lead = "#3b3f45"
    pane = [void("g", c, 0.33, sp, -0.17, -0.09, "#6f8f9e", base=base - 0.03)]
    pane[0]["mode"] = "add"
    for i in range(-9, 16):
        for a in (52, -52):
            pane.append(cube(f"q{i}_{int(a > 0)}", [0, round(base + i * 0.22, 3), -0.09], [2.4, 0.022, 0.04], lead, rotate=[0, 0, a], mode="sub", round=0))
            pane.append(cube(f"qb{i}_{int(a > 0)}", [0, round(base + i * 0.22, 3), -0.17], [2.4, 0.022, 0.04], lead, rotate=[0, 0, a], mode="sub", round=0))
    for y in (1.75, 2.45):
        pane.append(cube(f"saddle{int(y * 10)}", [0, y, -0.09], [0.64, 0.045, 0.05], lead, round=0.1))
    return {"layers": [layer("Stone", w, 0.9), layer("Glass", pane, 0.2)]}


if __name__ == "__main__":
    t = sys.argv[1]
    out = ROOT_M / "architecture/arches" / t / "candidates" / "c01.json"
    json.dump(globals()[t](), open(out, "w"), indent=1)
    print(out)
