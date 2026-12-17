"""Japanese religious props: jizo statue, saisen box.   python tools/designs/jizo_statue.py -> c01 for both"""
import json, math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from hand_batch4 import cube, rod, layer
from med_lib import group
from render import ROOT

ST, ST2, ST3 = "#a7a397", "#b6b2a4", "#8f8c82"
RED, RED2 = "#b8352c", "#a02b24"
WOOD, WOOD2, WOOD3 = "#a87550", "#95673f", "#7a5232"
IRON, IRON2 = "#4a4c50", "#6a6c70"


def sharp(o):
    o["blend"] = 0
    if "brush" in o:
        o["round"] = min(o.get("round", 0), 0.02)
    for k in o.get("children", []):
        sharp(k)
    return o


def sph(n, at, size, c, **k):
    return {"name": n, "brush": "sphere", "at": at, "size": size, "color": c, **k}


def jizo():
    s, a = [], []
    # plinth and lotus
    s.append(group("plinth", [
        cube("slab", [0, 0.06, 0], [0.62, 0.12, 0.62], ST3, round=0),
        cube("j1", [0, 0.06, 0.2], [0.7, 0.03, 0.02], ST3, mode="sub", round=0),
        cube("j2", [0.2, 0.06, 0], [0.02, 0.03, 0.7], ST3, mode="sub", round=0),
        cube("chamfer", [0, 0.115, 0], [0.62, 0.02, 0.62], ST3, rotate=[0, 45, 0], mode="sub", round=0) if False else cube("lip", [0, 0.125, 0], [0.5, 0.02, 0.5], ST3, round=0),
    ]))
    lot = [{"name": "bowl", "brush": "lathe", "at": [0, 0.2, 0], "color": ST2,
            "profile": [[0.15, -0.065], [0.24, -0.04], [0.285, 0.0], [0.26, 0.04], [0.22, 0.065]]}]
    for i in range(12):  # petal gaps cut between lotus petals
        ang = i * 30 + 15
        r = 0.27
        lot.append(cube(f"gap{i}", [round(r * math.sin(math.radians(ang)), 4), 0.185, round(r * math.cos(math.radians(ang)), 4)],
                        [0.02, 0.1, 0.12], ST2, rotate=[0, ang, 0], mode="sub", round=0))
    lot.append(rod("seam", [0, 0.232, 0], [0, 0.238, 0], 0.3, ST2, mode="sub", round=0) if False else rod("neckring", [0, 0.255, 0], [0, 0.275, 0], 0.215, ST3))
    s.append(group("lotus", lot))
    # body: robe lathe
    body = [{"name": "robe", "brush": "lathe", "at": [0, 0.55, 0], "color": ST,
             "profile": [[0.215, -0.28], [0.225, -0.2], [0.2, -0.05], [0.172, 0.1], [0.165, 0.18], [0.12, 0.235], [0.06, 0.265]]},
            rod("hem", [0, 0.288, 0], [0, 0.31, 0], 0.222, ST3)]
    for i, x in enumerate((-0.12, -0.06, 0.0, 0.06, 0.12)):  # robe fold grooves, front
        body.append(cube(f"fold{i}", [x, 0.43, 0.2], [0.012, 0.26 - 0.03 * abs(i - 2), 0.04], ST, rotate=[0, 0, (i - 2) * 2.5], mode="sub", round=0))
    for i, x in enumerate((-0.14, -0.07, 0.0, 0.07, 0.14)):  # back
        body.append(cube(f"bfold{i}", [x, 0.43, -0.2], [0.012, 0.28, 0.04], ST, mode="sub", round=0))
    for sx in (1, -1):  # collar V grooves and side folds
        body.append(cube(f"collar{sx}", [sx * 0.028, 0.735, 0.13], [0.015, 0.09, 0.04], ST, rotate=[0, 0, -sx * 28], mode="sub", round=0))
        body.append(cube(f"sidefold{sx}", [sx * 0.2, 0.44, 0.04], [0.04, 0.24, 0.012], ST, mode="sub", round=0))
    s.append(group("body", body))
    # sleeves (round bands), hands, jewel
    for sx in (1, -1):
        sh, hd = (sx * 0.16, 0.74, 0.0), (sx * (0.08 if sx > 0 else 0.15), 0.6, 0.15)
        s.append(group(f"sleeve{sx}", [rod("arm", sh, hd, 0.062, ST2, round=1),
                                       rod("cuff", [hd[0], hd[1] + 0.012, hd[2] - 0.012], [hd[0], hd[1] - 0.04, hd[2] + 0.02], 0.07, ST2),
                                       cube("cufcut", [hd[0], hd[1] - 0.03, hd[2] + 0.03], [0.2, 0.012, 0.012], ST2, mode="sub", round=0),
                                       sph("hand", [hd[0], hd[1] - 0.045, hd[2] + 0.03], 0.08, ST)]))
    s.append(group("jewel", [rod("seat", [0.08, 0.545, 0.2], [0.08, 0.565, 0.2], 0.04, ST3), sph("pearl", [0.08, 0.6, 0.2], 0.085, ST),
                             rod("tip", [0.08, 0.64, 0.2], [0.08, 0.66, 0.2], 0.012, ST2)]))
    # staff held at the left hand: thick shaft, rings
    sx_, sz_ = -0.15, 0.185
    st = [rod("shaft", [sx_, 0.24, sz_], [sx_, 1.0, sz_], 0.03, ST),
          rod("collar", [sx_, 0.97, sz_], [sx_, 1.02, sz_], 0.042, ST3),
          sph("boss", [sx_, 1.03, sz_], 0.08, ST2)]
    st.append(group("ring", [rod("o", [0, 0, -0.022], [0, 0, 0.022], 0.095, ST, axis=None) if False else
                             {"name": "ro", "brush": "cylinder", "at": [0, 0, 0], "axis": "z", "size": [0.19, 0.044, 0.19], "color": ST},
                             {"name": "ri", "brush": "cylinder", "at": [0, 0, 0], "axis": "z", "size": [0.115, 0.07, 0.115], "color": ST, "mode": "sub"},
                             cube("cutbase", [0, -0.12, 0], [0.3, 0.1, 0.1], ST, mode="sub", round=0)], at=[sx_, 1.11, sz_]))
    s.append(group("staff", st))
    # head: neck, skull, ears, face cuts, halo
    head = [rod("neck", [0, 0.76, 0], [0, 0.8, 0], 0.062, ST),
            {"name": "skull", "brush": "sphere", "at": [0, 0.9, 0], "size": [0.205, 0.23, 0.22], "color": ST},
            sph("ushnisha", [0, 1.0, -0.005], 0.1, ST2),
            sph("urna", [0, 0.93, 0.108], 0.016, ST3, mode="paint")]
    for sx in (1, -1):
        head.append({"name": f"ear{sx}", "brush": "sphere", "at": [sx * 0.105, 0.895, 0.0], "size": [0.03, 0.095, 0.05], "color": ST2})
        head.append(cube(f"eye{sx}", [sx * 0.042, 0.905, 0.107], [0.04, 0.007, 0.03], ST, rotate=[0, 0, sx * 6], mode="sub", round=0))
    head.append(cube("nose", [0, 0.88, 0.112], [0.012, 0.03, 0.03], ST, mode="paint"))
    head.append(cube("mouth", [0, 0.842, 0.108], [0.04, 0.007, 0.03], ST, mode="sub", round=0))
    s.append(group("head", head))
    halo = [{"name": "disc", "brush": "cylinder", "at": [0, 0, 0], "axis": "z", "size": [0.46, 0.05, 0.46], "color": ST2},
            {"name": "groove", "brush": "cylinder", "at": [0, 0, 0.02], "axis": "z", "size": [0.38, 0.03, 0.38], "color": ST2, "mode": "sub"},
            {"name": "hub", "brush": "cylinder", "at": [0, 0, 0.012], "axis": "z", "size": [0.3, 0.03, 0.3], "color": ST2}]
    for i in range(8):  # rays cut at the rim
        ang = i * 45
        halo.append(cube(f"ray{i}", [round(0.23 * math.sin(math.radians(ang)), 4), round(0.23 * math.cos(math.radians(ang)), 4), 0.03], [0.02, 0.05, 0.03],
                         ST2, rotate=[0, 0, -ang], mode="sub", round=0))
    s.append(group("halo", halo, at=[0, 0.93, -0.12]))
    # bib (yodarekake) and cloth cap band in Accent
    bib = [rod("o", [0, 0.64, 0], [0, 0.77, 0], 0.18, RED), rod("i", [0, 0.6, 0], [0, 0.81, 0], 0.14, RED, mode="sub"),
           cube("keep", [0, 0.7, 0.2], [0.17, 0.2, 0.2], RED, mode="intersect", round=0),
           cube("hem", [0, 0.636, 0.2], [0.17, 0.015, 0.06], RED2, mode="paint", round=0)]
    for i in (-1, 0, 1):
        bib.append(cube(f"seam{i}", [i * 0.05, 0.7, 0.2], [0.008, 0.11, 0.04], RED, mode="sub", round=0))
    a.append(group("bib", bib))
    a.append(rod("tie", [0, 0.775, 0], [0, 0.79, 0], 0.07, RED2))
    return {"layers": [layer("Stone", [sharp(o) for o in s], 0.9), layer("Accent", [sharp(o) for o in a], 0.85)]}


def saisen():
    T = math.radians(10)
    ny, nz = math.cos(T), math.sin(T)
    yp = 0.69

    def on(d, z=0.0):  # point on the sloped top plane, moved d along its normal; z in plane
        return [0, round(yp - z * math.tan(T) + d / math.cos(T) * 1 if False else yp - z * math.tan(T) + d * ny, 4), round(z + d * nz, 4)]
    W, D, Y0, Y1 = 1.1, 0.56, 0.26, 0.78
    w, m, s = [], [], []
    s.append(group("plinth", [cube("slab", [0, 0.05, 0], [1.3, 0.1, 0.72], ST3, round=0),
                              cube("jf", [0, 0.05, 0.12], [1.4, 0.03, 0.02], ST3, mode="sub", round=0),
                              cube("jg", [0.3, 0.05, 0], [0.02, 0.03, 0.8], ST3, mode="sub", round=0),
                              cube("jh", [-0.3, 0.05, 0], [0.02, 0.03, 0.8], ST3, mode="sub", round=0),
                              cube("step", [0, 0.11, 0], [1.2, 0.02, 0.62], ST2, round=0)]))
    for sx in (1, -1):
        for sz in (1, -1):
            w.append(cube(f"leg{sx}{sz}", [sx * 0.49, 0.18, sz * 0.22], [0.13, 0.16, 0.13], WOOD3, round=0.01))
    body = [cube("box", [0, (Y0 + Y1) / 2, 0], [W, Y1 - Y0, D], WOOD, round=0),
            cube("slope", [0, round(yp + 0.25 * ny, 4), round(0.25 * nz, 4)], [2.0, 0.5, 1.2], WOOD, rotate=[10, 0, 0], mode="sub", round=0),
            cube("ledge", on(-0.02), [1.0, 0.04, 0.46], WOOD, rotate=[10, 0, 0], mode="sub", round=0),
            cube("cavity", on(-0.19), [0.9, 0.3, 0.36], WOOD, rotate=[10, 0, 0], mode="sub", round=0)]
    # board joints on all four faces
    for i in range(-4, 5):
        x = round(i * 0.1, 3)
        if abs(x) > 0.12 or True:
            body.append(cube(f"fg{i}", [x, 0.4, D / 2], [0.012, 0.3, 0.03], WOOD, mode="sub", round=0)) if abs(x) > 0.12 else None
        body.append(cube(f"bg{i}", [x, 0.43, -D / 2], [0.012, 0.34, 0.03], WOOD, mode="sub", round=0))
    for i in range(-2, 3):
        z = round(i * 0.1, 3)
        for sx in (1, -1):
            body.append(cube(f"sg{sx}{i}", [sx * W / 2, 0.43, z], [0.03, 0.34, 0.012], WOOD, mode="sub", round=0))
    body = [b for b in body if b]
    w.append(group("body", body))
    for sx in (1, -1):  # corner posts proud of the faces
        for sz in (1, -1):
            top = yp - sz * 0.28 * math.tan(T) + 0.0
            w.append(cube(f"post{sx}{sz}", [sx * 0.54, round((Y0 + top) / 2, 4), sz * 0.275], [0.07, round(top - Y0, 4), 0.07], WOOD2, round=0))
    # grate slab: slits cut right through to the cavity
    g = [cube("slab", [0, 0.0, 0], [0.98, 0.045, 0.44], WOOD2, round=0)]
    for i in range(-7, 8):
        g.append(cube(f"slit{i}", [round(i * 0.062, 3), 0, 0.0], [0.024, 0.2, 0.34], WOOD2, mode="sub", round=0))
    for i in range(-2, 3):  # cross bar under the grating keeps the bars together
        pass
    c = on(-0.0215)
    w.append(group("grate", g, at=c, rotate=[10, 0, 0]))
    w.append(group("rim", [cube("rimf", [0, 0.0, 0.0], [1.06, 0.03, 0.5], WOOD3, round=0),
                           cube("hole", [0, 0.0, 0.0], [0.96, 0.2, 0.42], WOOD3, mode="sub", round=0)], at=on(0.012), rotate=[10, 0, 0]))
    # iron: bands round the box, corner straps with nails, crest plate
    for y in (0.34, 0.68 - 0.04):
        pass
    for y in (0.33, 0.62):
        m.append(cube(f"bandf{y}", [0, y, 0.2915], [1.14, 0.05, 0.02], IRON, round=0)) if y < 0.55 else m.append(cube(f"bandf{y}", [0, y - 0.03, 0.2915], [1.14, 0.05, 0.02], IRON, round=0))
        m.append(cube(f"bandb{y}", [0, y, -0.2915], [1.14, 0.05, 0.02], IRON, round=0))
        for sx in (1, -1):
            m.append(cube(f"bands{sx}{y}", [sx * 0.5615, y, 0], [0.02, 0.05, 0.58], IRON, round=0))
    for sx in (1, -1):  # corner straps down the posts
        for sz in (1, -1):
            m.append(cube(f"strapA{sx}{sz}", [sx * 0.54, 0.46, sz * 0.3015], [0.07, 0.38, 0.012], IRON2, round=0))
    for i, x in enumerate((-0.45, -0.3, 0.3, 0.45)):
        for y in (0.33, 0.57):
            m.append(rod(f"nail{i}{y}", [x, y, 0.3], [x, y, 0.312], 0.013, IRON2))
    m.append(group("crest", [rod("plate", [0, 0.455, 0.275], [0, 0.455, 0.3], 0.1, IRON2),
                             rod("ring", [0, 0.455, 0.3], [0, 0.455, 0.312], 0.1, IRON),
                             rod("cut", [0, 0.455, 0.307], [0, 0.455, 0.32], 0.08, IRON, mode="sub")]))
    m.append(rod("boss", [0, 0.455, 0.3], [0, 0.455, 0.309], 0.075, IRON2))
    return {"layers": [layer("Stone", [sharp(o) for o in s], 0.9), layer("Wood", [sharp(o) for o in w], 0.7), layer("Metal", [sharp(o) for o in m], 0.5)]}


if __name__ == "__main__":
    b = ROOT / "japanese/props/religious"
    for n, f in (("jizo_statue", jizo), ("saisen_box", saisen)):
        (b / n / "candidates" / "c01.json").write_text(json.dumps(f(), indent=1))
