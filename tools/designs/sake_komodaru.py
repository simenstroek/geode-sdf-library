"""Japanese containers: komodaru, rice bales (tawara), tsubo.  python tools/designs/sake_komodaru.py"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parent), str(here.parents[1])]
from med_lib import group, ring, around, around_point
from hand_batch4 import cube, rod, ball, layer
from well_roofed import sharp
from jug_pitcher import turned

OUT = here.parents[2] / "japanese" / "props" / "containers"


def interp(prof, y):
    for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
        if y0 <= y <= y1:
            return r0 + (r1 - r0) * (y - y0) / (y1 - y0)
    return prof[-1][0]


def komodaru():
    S, S2, ROPE, W, W2 = "#c9a85a", "#a8863f", "#6e4d28", "#b98a52", "#8f6638"
    prof = [[0.2, 0.0], [0.25, 0.05], [0.268, 0.2], [0.275, 0.32], [0.268, 0.44], [0.25, 0.54], [0.23, 0.6]]
    a = [turned("body", prof, S)]
    for i, ang, _ in around(22, 1, 0):  # straw ridges: grooves cut into the body, bulge-following
        for y0, y1, r0, r1 in ((0.08, 0.3, 0.238, 0.27), (0.3, 0.55, 0.27, 0.24)):
            a.append(rod(f"ridge{i}_{y0}", around_point(r0, ang, y0), around_point(r1, ang, y1), 0.007, S2, mode="sub", round=1))
    for k, y in enumerate((0.1, 0.25, 0.52)):  # rope bands: proud rings with a groove below
        r = interp(prof, y)
        a.append(ring(f"rope{k}", y - 0.022, y + 0.022, r + 0.014, r - 0.03, ROPE))
        a.append(ring(f"seam{k}", y + 0.03, y + 0.036, r + 0.01, r - 0.012, S2, mode="sub"))
    a.append(ball("knot", [0.0, 0.25, interp(prof, 0.25) + 0.016], [0.07, 0.07, 0.04], ROPE))
    a.append(cube("recess", [0, 0.395, 0.268], [0.19, 0.2, 0.04], S2, mode="sub", round=0))
    w = [rod("lid", [0, 0.598, 0], [0, 0.64, 0], 0.19, W, round=0.03),
         rod("lidrim", [0, 0.592, 0], [0, 0.604, 0], 0.215, W2, round=0.03),
         cube("plate", [0, 0.395, 0.268], [0.17, 0.18, 0.034], W, round=0.02),
         cube("frame", [0, 0.395, 0.289], [0.13, 0.14, 0.02], W2, mode="sub", round=0),
         cube("panel", [0, 0.395, 0.286], [0.115, 0.125, 0.012], W, round=0)]
    for k in (-1, 1):  # plank joints and end cleats on the lid
        w.append(cube(f"plank{k}", [0.07 * k, 0.64, 0], [0.006, 0.02, 0.4], W2, mode="sub", round=0))
    w.append(cube("cleat", [0, 0.642, 0], [0.34, 0.012, 0.05], W2, round=0.01))
    return {"layers": [layer("Accent", [sharp(o) for o in a], 0.95), layer("Wood", [sharp(o) for o in w], 0.7)]}


def bale(n, at, rot):
    S, S2, CAP, RIM, ROPE = "#d2b068", "#b0894a", "#c4a05a", "#e0c27c", "#9a7440"
    prof = [[0.25, -0.5], [0.29, -0.47], [0.305, -0.38], [0.315, 0], [0.305, 0.38], [0.29, 0.47], [0.25, 0.5]]
    k = [turned("b" + n, prof, S, at=[0, 0, 0])]
    for i, ang, _ in around(40, 1, 0):  # fine straw ridges along the length
        k.append(rod(f"rg{n}{i}", around_point(0.3, ang, -0.44), around_point(0.3, ang, 0.44), 0.005, S2, mode="sub", round=1))
    for e in (-1, 1):  # recessed woven cap with a raised rim
        k.append(rod(f"rec{n}{e}", [0, e * 0.47, 0], [0, e * 0.53, 0], 0.225, S2, mode="sub", round=0))
        k.append(rod(f"cap{n}{e}", [0, e * 0.462, 0], [0, e * 0.472, 0], 0.226, CAP, round=0))
        k.append(ring(f"rim{n}{e}", e * 0.462, e * 0.492, 0.236, 0.205, RIM))
        for j, rr in enumerate((0.04, 0.09, 0.14, 0.185)):  # woven rings
            k.append(ring(f"wv{n}{e}{j}", e * 0.47, e * 0.48, rr + 0.007, rr, S2, mode="sub"))
    for y in (-0.3, 0.0, 0.3):  # thin low rope bands
        r = interp([[p[0], p[1]] for p in prof], y)
        k.append(ring(f"rp{n}{y}", y - 0.014, y + 0.014, r + 0.007, r - 0.03, ROPE))
        k.append(ring(f"rs{n}{y}", y + 0.017, y + 0.021, r + 0.005, r - 0.01, S2, mode="sub"))
    return group("bale" + n, [sharp(o) for o in k], at=at, rotate=rot)


def bales():
    W, W2 = "#8a6238", "#6b4a2b"
    a = [bale("l", [0, 0.395, -0.295], [0, 0, 90]), bale("r", [0, 0.395, 0.295], [0, 0, 90]),
         bale("t", [0, 0.906, 0], [0, 0, 90])]
    w = []
    for s in (-0.34, 0.34):
        w += [cube(f"sleeper{s}", [s, 0.05, 0], [0.13, 0.1, 1.3], W, round=0.04),
              cube(f"kerf{s}", [s, 0.098, 0], [0.01, 0.008, 1.3], W2, mode="sub", round=0)]
        for z in (-0.6, 0.6):  # end-grain chamfer and peg
            w.append(rod(f"peg{s}{z}", [s, 0.1, z - 0.01], [s, 0.1, z + 0.01], 0.014, W2, mode="sub", round=0))
        for z in (-0.295, 0.295):
            w.append(rod(f"sad{s}{z}", [s - 0.2, 0.395, z], [s + 0.2, 0.395, z], 0.302, W2, mode="sub", round=0))
    return {"layers": [layer("Accent", a, 0.95), layer("Wood", [sharp(o) for o in w], 0.75)]}


def tsubo():
    C, G, GD, W, W2, CORD = "#8a4a2c", "#cfc7a2", "#a8a07c", "#9a7040", "#75532b", "#5a3f22"
    prof = [[0.11, 0.0], [0.13, 0.03], [0.2, 0.08], [0.245, 0.2], [0.265, 0.32], [0.255, 0.4], [0.2, 0.45], [0.14, 0.49], [0.13, 0.52]]
    t = [turned("body", prof, C),
         turned("hollow", [[0.0, 0.03], [0.1, 0.06], [0.22, 0.2], [0.24, 0.32], [0.185, 0.43], [0.11, 0.49], [0.1, 0.56]], C, mode="sub"),
         ring("lip", 0.5, 0.53, 0.152, 0.1, C),
         ring("footring", 0.0, 0.025, 0.113, 0.08, C, mode="sub")]
    for i, ang, p in around(36, 0.18, 0.065):  # thumb dents round the foot
        t.append(ball(f"dent{i}", [p[0], 0.02, p[2]], [0.02, 0.03, 0.02], C, mode="sub", rotate=[0, ang, 0]) if False else cube(f"gr{i}", around_point(0.155, ang, 0.04), [0.012, 0.05, 0.02], C, mode="sub", round=0, rotate=[0, ang, 0]))
    for k, y in enumerate((0.16, 0.2)):  # incised throwing lines
        r = interp(prof, y)
        t.append(ring(f"inc{k}", y - 0.004, y + 0.004, r + 0.02, r - 0.007, GD, mode="sub"))
    for i, ang in enumerate((45, 135, 225, 315)):  # flat tabs with a cord hole
        yk = 0.39
        r = interp(prof, yk)
        t.append(group(f"lug{i}", [cube(f"lb{i}", [0, yk, r + 0.014], [0.075, 0.07, 0.034], C, round=0.12),
                                  rod(f"lh{i}", [0, yk, r + 0.015], [0, yk, r + 0.07], 0.013, C, mode="sub", round=0)], rotate=[0, ang, 0]))
    a = [ring("band", 0.385, 0.435, 0.0, 0.0, G)] if False else []
    ra = interp(prof, 0.42)
    a.append(ring("glazeband", 0.405, 0.435, ra + 0.012, ra - 0.04, G))
    for i, ang, _ in around(12, 1, 0):  # flush, wide, rounded glaze tongues running from the band
        L = 0.09 + 0.05 * ((i * 7) % 4)
        yc = 0.415 - L / 2
        r = interp(prof, yc)
        aa = ang + 8 * (i % 3)
        a.append(ball(f"drip{i}", around_point(r, aa, yc), [0.05, L, 0.014], G, rotate=[0, aa, 0]))
    for i, ang, _ in around(4, 1, 0):  # cord lashing lid down through the lugs
        a.append(rod(f"cord{i}", around_point(0.172, ang + 45, 0.535), around_point(0.14, ang + 45, 0.47), 0.011, CORD, round=1))
    a += [ring("cordtop", 0.532, 0.552, 0.184, 0.168, CORD), ring("cordneck", 0.455, 0.478, 0.152, 0.12, CORD),
          ball("knot", [0, 0.545, 0.185], [0.06, 0.06, 0.04], CORD)]
    w = [turned("lid", [[0.17, 0.53], [0.18, 0.535], [0.18, 0.555], [0.15, 0.58], [0.09, 0.605], [0.0, 0.615]], W),
         rod("knob", [0, 0.6, 0], [0, 0.65, 0], 0.03, W2, round=0.1),
         ring("lidgroove", 0.545, 0.551, 0.19, 0.172, W2, mode="sub")]
    return {"layers": [layer("Terracotta", [sharp(o) for o in t], 0.5), layer("Wood", [sharp(o) for o in w], 0.7),
                       layer("Accent", [sharp(o) for o in a], 0.4)]}


if __name__ == "__main__":
    for d, f in (("sake_komodaru", komodaru), ("rice_bales", bales), ("pot_tsubo", tsubo)):
        p = OUT / d / "candidates"
        p.mkdir(exist_ok=True)
        json.dump(f(), open(p / "c01.json", "w"), indent=1)
