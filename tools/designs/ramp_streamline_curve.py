"""Art deco: curved streamline ramp, stepped balcony bay, mezzanine bridge. python tools/designs/ramp_streamline_curve.py [ramp balcony bridge]"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from render import ROOT
BASE = ROOT / "art_deco/architecture/stairs_balconies"
CREAM, CREAM2, MARB, BRASS, JADE, RED, CHROME = "#ece0bf", "#dccb9c", "#3b3d4a", "#d4a43a", "#2f9a73", "#b8281e", "#d9e1e6"


def c(n, at, size, col, rot=None, **k):
    o = {"name": n, "brush": "cube", "at": [round(v, 4) for v in at], "size": [round(v, 4) for v in size], "color": col, "blend": 0, "round": k.pop("round", 0.008), **k}
    if rot:
        o["rotate"] = rot
    return o


def cyl(n, at, r, h, col, **k):
    return {"name": n, "brush": "cylinder", "at": [round(v, 4) for v in at], "size": [2 * r, h, 2 * r], "color": col, "blend": 0, "round": k.pop("round", 0.01), **k}


def disc_z(n, x, y, z0, z1, r, col, **k):
    return {"name": n, "brush": "cylinder", "from": [x, y, z0], "to": [x, y, z1], "radius": r, "color": col, "blend": 0, "round": 0.004, **k}


def disc_x(n, x0, x1, y, z, r, col, **k):
    return {"name": n, "brush": "cylinder", "from": [x0, y, z], "to": [x1, y, z], "radius": r, "color": col, "blend": 0, "round": 0.004, **k}


def L(name, shapes, rough, met=0):
    return {"name": name, "roughness": rough, "metallic": met, "shapes": shapes}


def fan_z(zf, cx, cy, n, ang, d, ln, wd, th, col, pre):
    out = []
    for k in range(n):
        a = (k - (n - 1) / 2) * ang
        r = math.radians(a)
        out.append(c(f"{pre}{k}", [cx - math.sin(r) * d, cy + math.cos(r) * d, zf], [wd, ln, th], col, rot=[0, 0, a], round=0.004))
    return out


def fan_x(xf, cy, cz, n, ang, d, ln, wd, th, col, pre):
    out = []
    for k in range(n):
        a = (k - (n - 1) / 2) * ang
        r = math.radians(a)
        out.append(c(f"{pre}{k}", [xf, cy + math.cos(r) * d, cz + math.sin(r) * d], [th, ln, wd], col, rot=[a, 0, 0], round=0.004))
    return out


def chev_z(zf, cx, cy, L_, t, depth, phi, col, pre):
    """V-chevron (apex up) on a face normal to z; centred on (cx, cy)"""
    out = []
    h = L_ * math.sin(math.radians(phi)) / 2
    for s in (-1, 1):
        px = cx + s * L_ / 2 * math.cos(math.radians(phi))
        out.append(c(f"{pre}{s}", [px, cy + h / 2 * 0 , zf], [L_, t, depth], col, rot=[0, 0, -s * phi], round=0.004))
    return out


def chev_x(xf, cy, cz, L_, t, depth, phi, col, pre):
    out = []
    for s in (-1, 1):
        pz = cz + s * L_ / 2 * math.cos(math.radians(phi))
        out.append(c(f"{pre}{s}", [xf, cy, pz], [depth, t, L_], col, rot=[s * phi, 0, 0], round=0.004))
    return out


# ------------------------------------------------------------ curved ramp
CX, CZ = -1.8, -1.8


def pol(r, th):
    t = math.radians(th)
    return CX + r * math.sin(t), CZ + r * math.cos(t)


def slice_cube(n, r, th, rad, tan, y0, y1, col, **k):
    x, z = pol(r, th)
    return c(n, [x, (y0 + y1) / 2, z], [tan, y1 - y0, rad], col, rot=[0, th, 0], **k)


def ramp():
    N, R0, R1, H = 40, 1.6, 3.6, 1.0
    da = 90 / N
    tan = 2 * 3.7 * math.tan(math.radians(da / 2)) + 0.03
    CH, CT = 0.26, 0.36  # cheek width, cheek height over floor
    ST, MB, MT, AC = [], [], [], []
    for i in range(N):
        th = (i + 0.5) * da
        yt = 0.12 + (i + 1) * (H - 0.12) / N
        rm = (R0 + R1) / 2
        ST.append(slice_cube(f"fl{i}", rm, th, R1 - R0, tan, 0, yt, CREAM, round=0))
        for s, rc in ((0, R0 + CH / 2), (1, R1 - CH / 2)):
            ST.append(slice_cube(f"ck{s}{i}", rc, th, CH, tan, 0, yt + CT, CREAM, round=0.01))
            MT.append(slice_cube(f"cc{s}{i}", rc, th, CH + 0.06, tan, yt + CT - 0.01, yt + CT + 0.045, BRASS, round=0.006))
            MB.append(slice_cube(f"pl{s}{i}", R0 - 0.03 + s * (R1 - R0 + 0.06), th, 0.08, tan, 0, 0.12, MARB, round=0.004))
        # three speed-line grooves in each cheek's outer face
        for g in range(3):
            gy = yt + 0.06 + g * 0.11
            ST.append(slice_cube(f"gr{i}_{g}", R1 + 0.005 - 0.02, th, 0.1, tan, gy, gy + 0.055, JADE, mode="sub", round=0))
        # jade tread inlay stripe down the middle of the walking surface, chrome ribs
        AC.append(slice_cube(f"in{i}", rm, th, 0.3, tan, yt - 0.004, yt + 0.008, JADE, round=0))
        if i % 4 == 0:
            MT.append(slice_cube(f"rb{i}", rm, th, R1 - R0 - 2 * CH, 0.05, yt - 0.004, yt + 0.02, BRASS, round=0.003))
    # chrome nosing across the low end
    x, z = pol(2.6, 0)
    MT.append(c("nose", [x, 0.14, z + 0.045], [0.07, 0.07, R1 - R0 + 0.08], CHROME, round=0.01))
    # low-end newel blocks capping each cheek with lamp
    for s, rr in ((0, R0 + CH / 2), (1, R1 - CH / 2)):
        x, z = pol(rr, 0)
        ST.append(c(f"nw{s}", [x, 0.25, z + 0.05], [CH + 0.12, 0.5, 0.3], CREAM, round=0.01))
        MT.append(c(f"nc{s}", [x, 0.52, z + 0.05], [CH + 0.2, 0.05, 0.38], BRASS))
        AC.append(c(f"nj{s}", [x, 0.62, z + 0.05], [CH * 0.7, 0.15, 0.2], JADE))
        MT.append(c(f"nt{s}", [x, 0.72, z + 0.05], [CH * 0.5, 0.05, 0.14], BRASS))
    # high end face (z = CZ - 0.0): recess with brass fan on it
    xc = CX + 2.6
    ST.append(c("er", [xc, 0.5, CZ - 0.06], [1.3, 0.62, 0.2], CREAM2, mode="sub", round=0))
    MT += fan_z(CZ - 0.0, xc, 0.2, 7, 25, 0.28, 0.4, 0.1, 0.1, BRASS, "hf")
    AC.append(disc_z("hh", xc, 0.2, CZ - 0.06, CZ + 0.04, 0.13, JADE))
    # curved outer-face jade medallion band between grooves is skipped; end of the low front has stepped plinth
    return {"layers": [L("Stone", ST, 0.75), L("Marble", MB, 0.2), L("Metal", MT, 0.3, 0.9), L("Accent", AC, 0.4)]}


# ------------------------------------------------------------ stepped balcony
def balcony():
    W, ZB, ZF = 3.0, -0.75, 0.75
    ST, MB, MT, AC = [], [], [], []
    # back plate with fluted pilasters and fan
    ST.append(c("bp", [0, 0.6, ZB + 0.1], [W + 0.1, 1.2, 0.2], CREAM, round=0.01))
    for s in (-1, 1):
        ST.append(c(f"pl{s}", [s * 1.25, 0.75, ZB + 0.24], [0.3, 1.3, 0.1], CREAM, round=0.006))
        MT.append(c(f"pc{s}", [s * 1.25, 1.42, ZB + 0.26], [0.38, 0.06, 0.16], BRASS))
        for f in (-1, 1):
            ST.append(c(f"fl{s}{f}", [s * 1.25 + f * 0.07, 0.8, ZB + 0.3], [0.05, 1.0, 0.05], CREAM2, mode="sub", round=0))
        AC.append(c(f"pj{s}", [s * 1.25, 0.88, ZB + 0.3], [0.1, 0.5, 0.03], JADE, round=0))
    MT += fan_z(ZB + 0.205, 0, 0.78, 7, 24, 0.3, 0.42, 0.1, 0.06, BRASS, "bf")
    AC.append(disc_z("bfh", 0, 0.78, ZB + 0.2, ZB + 0.26, 0.15, JADE))
    # corbels: inverted ziggurat tiers under the slab
    tiers = [(0.38, 0.5, 2.9, 1.3), (0.25, 0.38, 2.5, 1.0), (0.12, 0.25, 2.1, 0.7), (0.0, 0.12, 1.7, 0.45)]
    for k, (y0, y1, w, d) in enumerate(tiers):
        zc = ZB + 0.2 + d / 2
        ST.append(c(f"co{k}", [0, (y0 + y1) / 2, zc], [w, y1 - y0, d], CREAM, round=0.008))
        MT.append(c(f"cb{k}", [0, y1 - 0.03, zc + d / 2 + 0.0], [w - 0.05, 0.035, 0.03], BRASS, round=0))
        AC.append(c(f"cj{k}", [0, (y0 + y1) / 2 - 0.005, zc + d / 2 + 0.008], [w * 0.55, 0.05, 0.02], JADE, round=0))
        for s in (-1, 1):
            AC.append(c(f"cs{k}{s}", [s * (w / 2 + 0.008), (y0 + y1) / 2 - 0.005, zc], [0.02, 0.05, d * 0.5], JADE, round=0))
    # slab and marble floor
    ST.append(c("slab", [0, 0.6, 0.1], [3.06, 0.2, 1.7 - 0.0], CREAM, round=0.01))
    MT.append(c("slb", [0, 0.5, 0.95], [3.12, 0.035, 0.03], BRASS, round=0)) if False else None
    MB.append(c("floor", [0, 0.71, 0.1 + 0.0], [2.7, 0.03, 1.4], MARB, round=0.004))
    MT.append(c("flb", [0, 0.727, 0.1], [0.08, 0.012, 1.4], BRASS, round=0))
    for k in range(5):
        MT.append(c(f"fr{k}", [-1.1 + k * 0.55, 0.727, 0.1], [0.05, 0.012, 1.3], BRASS, round=0)) if False else None
    # parapet: front and two sides, thick, with brass cap and chevron panels
    PH, PT = 0.44, 0.26
    y0, y1 = 0.7, 0.7 + PH
    zf = ZF - 0.0 - PT / 2 + 0.0
    ST.append(c("pf", [0, (y0 + y1) / 2, ZF - PT / 2 + 0.1 - 0.0 + 0.0], [W + 0.0, PH, PT], CREAM, round=0.01))
    for s in (-1, 1):
        ST.append(c(f"ps{s}", [s * (W / 2 - PT / 2), (y0 + y1) / 2, 0.1 - 0.0], [PT, PH, 1.5 - 0.3], CREAM, round=0.01))
    zfc = ZF - PT / 2 + 0.1
    # front face z = zfc + PT/2
    zface = zfc + PT / 2
    MT.append(c("capf", [0, y1 + 0.03, zfc], [W + 0.06, 0.06, PT + 0.08], BRASS, round=0.006))
    for s in (-1, 1):
        MT.append(c(f"caps{s}", [s * (W / 2 - PT / 2), y1 + 0.03, 0.1], [PT + 0.08, 0.06, 1.2], BRASS, round=0.006))
    # corner posts
    for sx in (-1, 1):
        px = sx * (W / 2 - 0.0 - 0.1)
        ST.append(c(f"po{sx}", [px, 0.7 + 0.28, zfc], [0.34, 0.56, 0.34], CREAM, round=0.01))
        MT.append(c(f"pc{sx}b", [px, 1.0 + 0.0, zfc], [0.4, 0.05, 0.4], BRASS)) if False else None
        MT.append(c(f"pk{sx}", [px, 1.3 - 0.0 - 0.02, zfc], [0.4, 0.06, 0.4], BRASS))
        AC.append(c(f"pj2{sx}", [px, 1.2 + 0.0, zfc], [0.14, 0.1, 0.14], JADE))
    # chevron panels, front: three, each a jade backing with two brass chevrons
    for k, px in enumerate((-0.9, 0.0, 0.9)):
        AC.append(c(f"pnj{k}", [px, (y0 + y1) / 2 - 0.02, zface + 0.012], [0.7, 0.3, 0.024], JADE, round=0.004))
        MT += chev_z(zface + 0.034, px, (y0 + y1) / 2 + 0.05, 0.3, 0.06, 0.03, 38, BRASS, f"cv{k}a")
        MT += chev_z(zface + 0.034, px, (y0 + y1) / 2 - 0.08, 0.3, 0.06, 0.03, 38, BRASS, f"cv{k}b")
    # side panels (x faces), one each: chevrons
    for s in (-1, 1):
        xf = s * W / 2
        AC.append(c(f"spj{s}", [xf + s * 0.012, (y0 + y1) / 2 - 0.02, 0.1], [0.024, 0.3, 0.7], JADE, round=0.004))
        MT += chev_x(xf + s * 0.034, (y0 + y1) / 2 + 0.05, 0.1, 0.3, 0.06, 0.03, 38, BRASS, f"sa{s}")
        MT += chev_x(xf + s * 0.034, (y0 + y1) / 2 - 0.08, 0.1, 0.3, 0.06, 0.03, 38, BRASS, f"sb{s}")
    return {"layers": [L("Stone", ST, 0.75), L("Marble", MB, 0.2), L("Metal", MT, 0.3, 0.9), L("Accent", AC, 0.4)]}


# ------------------------------------------------------------ mezzanine bridge
def bridge():
    ST, MB, MT, AC = [], [], [], []
    LX = 3.9  # body length
    # stepped body
    for k, (y0, y1, ln, w) in enumerate([(0, 0.15, 3.5, 1.5), (0.15, 0.3, 3.7, 1.75), (0.3, 0.6, LX, 2.0)]):
        ST.append(c(f"b{k}", [0, (y0 + y1) / 2, 0], [ln, y1 - y0, w], CREAM, round=0.01))
    for s in (-1, 1):
        MT.append(c(f"bb{s}", [0, 0.31, s * 1.005], [LX - 0.1, 0.045, 0.03], BRASS, round=0))
        MT.append(c(f"bs{s}", [0, 0.155, s * 0.88], [3.55, 0.03, 0.03], BRASS, round=0))
        # speed-line grooves low on the sides, jade
        for g in range(2):
            ST.append(c(f"gr{s}{g}", [0, 0.1 + 0.07 * g + 0.15, s * 1.0], [LX - 0.5, 0.04, 0.05], JADE, mode="sub", round=0)) if False else None
    # deck and walls
    MB.append(c("deck", [0, 0.62, 0], [3.5, 0.04, 1.3], MARB, round=0.004))
    for s in (-1, 1):
        ST.append(c(f"w{s}", [0, 0.8, s * 0.825], [3.5, 0.4, 0.35], CREAM, round=0.01))
        MT.append(c(f"wc{s}", [0, 1.02, s * 0.825], [3.56, 0.05, 0.43], BRASS, round=0.006))
        MT.append(c(f"wb{s}", [0, 0.61, s * 0.675], [3.5, 0.03, 0.04], BRASS, round=0))
    MT.append(c("dl", [0, 0.643, 0], [3.3, 0.012, 0.06], BRASS, round=0))
    for k in range(6):
        AC.append(c(f"dj{k}", [-1.375 + k * 0.55, 0.643, 0], [0.22, 0.012, 0.4], JADE, round=0)) if False else None
    for sx in (-1, 1):
        AC.append(c(f"dc{sx}", [sx * 1.4, 0.643, 0], [0.5, 0.012, 0.9], RED, round=0))
        MT.append(c(f"dcb{sx}", [sx * 1.4, 0.648, 0], [0.3, 0.012, 0.5], BRASS, round=0))
    # sunburst medallions on the outer faces, three a side (also on the inside faces)
    for s in (-1, 1):
        zface = s * 1.0
        for k, mx in enumerate((-1.2, 0, 1.2)):
            AC.append(disc_z(f"md{s}{k}", mx, 0.8, zface - s * 0.01, zface + s * 0.04, 0.12, JADE))
            MT += fan_z(zface + s * 0.02, mx, 0.8, 12, 30, 0.19, 0.12, 0.08, 0.04, BRASS, f"mr{s}{k}")
            MT.append(disc_z(f"mc{s}{k}", mx, 0.8, zface + s * 0.03, zface + s * 0.05, 0.05, BRASS))
        for k, mx in enumerate((-0.6, 0.6)):
            MT += chev_z(zface + s * 0.025, mx, 0.8, 0.28, 0.06, 0.04, 38, BRASS, f"vc{s}{k}") if s > 0 else []
            if s < 0:
                for q, ch in enumerate(chev_z(zface - 0.025, mx, 0.8, 0.28, 0.06, 0.04, 38, BRASS, f"vc{s}{k}")):
                    MT.append(ch)
        # red lacquer band below medallions
        AC.append(c(f"rb{s}", [0, 0.44, s * 1.008], [LX - 0.5, 0.08, 0.02], RED, round=0))
    # pylons: chunky brass blocks on stone bases with jade lamp
    for sx in (-1, 1):
        for sz in (-1, 1):
            px, pz = sx * 1.85, sz * 0.82
            ST.append(c(f"pb{sx}{sz}", [px, 0.7, pz], [0.46, 0.2, 0.46], CREAM, round=0.01))
            MT.append(c(f"pk{sx}{sz}", [px, 0.95, pz], [0.38, 0.34, 0.38], BRASS, round=0.01))
            MT.append(c(f"pr{sx}{sz}", [px, 1.13, pz], [0.46, 0.05, 0.46], BRASS, round=0.006))
            AC.append(c(f"pjd{sx}{sz}", [px, 1.19, pz], [0.2, 0.08, 0.2], JADE))
            ST.append(c(f"pt{sx}{sz}", [px, 1.25, pz], [0.12, 0.06, 0.12], CREAM, round=0.004))
            AC.append(c(f"pst{sx}{sz}", [px + sx * 0.0, 0.95, pz + sz * 0.193], [0.1, 0.24, 0.02], JADE, round=0)) if False else None
        # end face fan, on the body end between pylons
        xe = sx * LX / 2
        MT += fan_x(xe + sx * 0.02, 0.32, 0, 5, 28, 0.15, 0.3, 0.1, 0.06, BRASS, f"ef{sx}")
        AC.append(disc_x(f"eh{sx}", xe - sx * 0.01, xe + sx * 0.04, 0.32, 0, 0.1, JADE))
    return {"layers": [L("Marble", MB, 0.2), L("Stone", ST, 0.75), L("Metal", MT, 0.3, 0.9), L("Accent", AC, 0.4)]}


T = {"ramp": ("ramp_streamline_curve", ramp), "balcony": ("balcony_stepped_bay", balcony), "bridge": ("walkway_mezzanine_bridge", bridge)}
if __name__ == "__main__":
    for k in (sys.argv[1:] or T):
        name, fn = T[k]
        d = BASE / name / "candidates"
        d.mkdir(exist_ok=True)
        nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1)
        json.dump(fn(), open(d / nxt, "w"))
        print(name, nxt)
