"""Sheet 38, rows 3-4: sixteen birds, and four plants to make again. python tools/designs/gr_38b.py [id ...]
Birds are traced off their pictures (shown 966 wide, head to the left): z = (500-px)/100 (front +z), y = (ground-py)/100."""
import math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"tools"), str(ROOT/"tools/designs")]
import numpy as np
import grow_kit as G
from grow_kit import piece, layer, grp, lathe, ball, box, cyl, rod, run, sn, cs, P
from gr_16d import Bird as Base, B, T, F, A, R
from gr_35c import lens, turned, rolled, oval, lobed, leaflets, spoon, stem, way, add, mul, mound, done, TAU, G as GREEN, G2, G3
G.OUT.clear()


class Bird(Base):
    def add(s, *sh):
        "one more piece of the body itself (patches lie on it)"
        for q in sh: s.body.append(q); s.core.append(q)
    def neck(s, pts, c, blend=.3, n="neck_long"):
        s.add(T(n, [(*s.p(px, py), r/100) for px, py, r in pts], c, blend))
    def tube(s, n, pts, c, into=None, blend=.02):
        "(px, py, x in pixels, radius in pixels)"
        (s.horn if into is None else into).append(T(n, [(*s.p(px, py, x=x/100), r/100) for px, py, x, r in pts], c, blend))
    def foot(s, n, x, path, c, toes, tr, web=None, claw=None, thigh=None):
        "path: (px, py, r) hip to foot; toes: (pixels forward(-)/back(+), pixels sideways) from the foot"
        (px0, py0, r0), (px1, py1, r1) = path[0], path[1]      # feathered to half way down to the joint
        mx, my = (px0+px1)/2, (py0+py1)/2
        s.tube(f"{n}_thigh", [(px0, py0-20, x*.8, r0), (mx, my, x, r1*1.35)], thigh or s.c, into=s.coat, blend=.08)
        s.tube(n, [(mx, my, x, r1*1.05), *[(px, py, x, r) for px, py, r in path[1:]]], c)
        fx, fy, fr = path[-1]; g = s.gy
        for j, (dz, dx) in enumerate(toes):
            s.tube(f"{n}_t{j}", [(fx, fy, x, fr), (fx+dz*.55, g-tr*1.15, x+dx*.6, tr*1.1), (fx+dz, g-tr*.7, x+dx, tr*.7)], c)
            if claw: s.tube(f"{n}_c{j}", [(fx+dz, g-tr*.7, x+dx, tr*.55), (fx+dz*1.18, g-tr*.3, x+dx*1.15, tr*.25)], claw)
        if web:
            L = max(-q for q, _ in toes); W = max(abs(q) for _, q in toes)
            s.horn.append(B(f"{n}_web", s.p(fx-L*.48, g-tr*.7, x=x/100), (W*1.7/100, tr*1.1/100, L*.92/100), web, .03))
    def drape(s, n, c, lines, w=11, rise=.03):
        for i, q in enumerate(lines): s.mk(f"{n}{i}", c, list(q), [2, w, 2], rise)
    def grid(s, n, c, rows, r, ry=None, sink=.45):
        "rows of spots: (x0, y, x1, step, shift)"
        pts = [(x, y+(x-x0)*sl) for x0, y, x1, st, sl in rows for x in np.arange(x0, x1+1, st)]
        s.dots(n, c, [(float(a), float(b)) for a, b in pts], r, ry=ry, sink=sink)
    def fin(s, length, about, aka, setting=("forest",), float_at=None, light=.12):
        about, layers, tags = s.done(length, about, aka)
        tags["setting"] = list(setting)
        for l in layers:
            if l["name"] == "Meat": l["_tag"]["hollow"] = True
        def lift(x, f):      # the render darkens: every colour a step lighter
            if "color" in x: x["color"] = "#" + "".join(f"{round(int(x['color'][i:i+2], 16)*(1-f)+255*f):02x}" for i in (1, 3, 5))
            for y in x.get("children", []): lift(y, f)
        for l in layers:
            if l["name"] in ("Feather", "Horn"):
                for x in l["shapes"]: lift(x, light)
        if float_at is not None:      # it floats: flat underneath, and stands on that
            yc = (s.gy-float_at)/100; m0 = layers[0]["shapes"][0]["children"][0]; drop = -yc - m0["at"][1]; k = layers[0]["shapes"][0]["size"]
            for l in layers:
                m = l["shapes"][0]["children"][0]
                m["children"] = [*m["children"], box("waterline", [0, round(yc-3, 4), 0], [12, 6, 16], m["children"][0].get("color", "#dddddd"), mode="sub", round=0)]
                m["at"] = [m["at"][0], round(-yc, 4), m["at"][2]]
            tags["sockets"]["head"]["at"][1] = round(tags["sockets"]["head"]["at"][1] + drop*k, 4)
            tags["mount"] = "water"
        return about, layers, tags


# ------------------------------------------------------------------ kiwi: 45 cm long, 33 cm high
@piece("kiwi_bird")
def kiwi_bird():
    br, br2, dk, face, pink, leg = "#94704c", "#76563a", "#60442e", "#ab8a64", "#e8b49a", "#9c7a66"
    b = Bird(832)
    b.base(br, (318, 378, 205, 188), (605, 418, 520, 430, 8), (450, 440, 290), (395, 385, 235), (695, 470, 340, 310, -22))
    b.patch("face", face, [(285, 385, 185, 150, -20)], .016, head=True, body=False)
    b.drape("hair", br2, [[(430, 300), (600, 300), (760, 420)], [(470, 350), (650, 385), (790, 530)], [(440, 420), (590, 460), (690, 580)], [(540, 250), (700, 270), (830, 390)], [(420, 480), (500, 530), (560, 600)]], 12)
    b.drape("tip", "#b08e66", [[(520, 290), (660, 320), (790, 450)], [(500, 395), (630, 430), (740, 540)], [(600, 230), (720, 240), (800, 300)]], 9, .035)
    for i, (x, y, dx) in enumerate(((600, 570, 25), (680, 590, 30), (760, 560, 35), (820, 500, 35), (845, 430, 30), (530, 570, 15))):
        for sg in (1, -1):
            b.coat.append(T(f"shag{i}{sg}", [(*b.p(x, y-70, x=sg*(.95-.12*(i == 4))), .24), (*b.p(x+dx, y+25, x=sg*.8), .06)], br if i % 2 else br2, .1))
    b.beak("upper", [(262, 420, 27), (205, 478, 16), (148, 548, 11), (92, 634, 9)], pink)
    b.eye((293, 377), 15)
    feet = [(-112, 0), (-72, 58), (-72, -52), (48, 0)]
    b.foot("legr", 82, [(690, 570, 46), (728, 665, 27), (708, 770, 24), (705, 795, 24)], leg, feet, 17, claw="#4a3a34")
    b.foot("legl", -82, [(585, 560, 46), (622, 655, 27), (565, 740, 24), (548, 780, 24)], leg, feet, 17, claw="#4a3a34")
    return b.fin(.46, "Brown kiwi: round pear-shaped shaggy brown body without wings or tail, small head, very long curved pink bill, stout legs.", ["kiwi", "bird"])


# ------------------------------------------------------------------ emu: 1.7 m high
@piece("emu")
def emu():
    tan, br, dk, skin, navy, leg = "#b39a7a", "#876c50", "#57463a", "#aab8c6", "#2e3450", "#a08e76"
    b = Bird(884)
    b.base(tan, (258, 112, 122, 92), (522, 428, 540, 335, -6), (322, 425, 240), (290, 360, 150), (690, 462, 360, 280, -34))
    b.neck([(264, 120, 34), (268, 170, 29), (250, 235, 25), (246, 290, 28)], skin, .1, "throat")
    b.neck([(246, 278, 30), (262, 350, 52), (330, 430, 105)], tan, .35, "base")
    b.patch("ruff", navy, [(245, 285, 95, 74, 70)], .014)
    b.patch("cap", dk, [(268, 72, 118, 52, -5), (312, 130, 40, 110, 0)], .022, head=True, body=False)
    b.drape("shag", br, [[(370, 330), (520, 360), (610, 480)], [(470, 300), (620, 340), (720, 490)], [(580, 290), (720, 360), (800, 500)], [(330, 420), (420, 450), (480, 560)], [(420, 390), (530, 440), (600, 570)], [(660, 320), (760, 400), (830, 500)]], 13, .035)
    b.drape("light", "#cdb894", [[(420, 320), (570, 345), (670, 470)], [(520, 290), (670, 330), (770, 470)], [(360, 385), (470, 420), (540, 540)]], 9, .04)
    for i, (x, y, dx, w) in enumerate(((330, 500, 15, .8), (400, 545, 22, 1.0), (480, 560, 25, 1.15), (570, 550, 30, 1.15), (660, 570, 30, 1.1), (735, 590, 30, 1.0), (800, 545, 30, .75), (825, 480, 25, .6))):
        for sg in (1, -1):
            b.coat.append(T(f"droop{i}{sg}", [(*b.p(x-35, y-110, x=sg*w), .36), (*b.p(x, y-25, x=sg*w*.9), .2), (*b.p(x+dx, y+30, x=sg*w*.78), .05)], tan if i % 2 else br, .12))
    b.beak("upper", [(226, 116, 21), (188, 130, 13), (163, 147, 6)], "#55525a")
    b.beak("lower", [(232, 134, 13), (196, 143, 8), (172, 148, 4)], "#6c6870")
    b.eye((243, 112), 15, ring="#3a3438", iris="#8a3a14", pupil="#100a08")
    toes = [(-100, 0), (-68, 52), (-68, -52)]
    b.foot("legr", 80, [(560, 520, 52), (606, 655, 26), (612, 760, 18), (616, 848, 21)], leg, toes, 17, claw="#4a403a", thigh=tan)
    b.foot("legl", -80, [(430, 520, 52), (486, 650, 26), (462, 750, 18), (448, 835, 21)], leg, toes, 17, claw="#4a403a", thigh=tan)
    return b.fin(1.42, "Emu: tall flightless bird with a shaggy drooping brown body, long thin pale blue-grey neck, small dark-capped head and long bare legs.", ["emu bird", "bird"], ("farm",))


# ------------------------------------------------------------------ cassowary: 1.75 m high
@piece("cassowary")
def cassowary():
    bk, bk2, blue, cyan, red, casq, leg = "#40405a", "#62668a", "#2c62c8", "#38d0cc", "#dc3438", "#b09a78", "#968672"
    b = Bird(890)
    b.base(bk, (255, 208, 128, 98), (545, 445, 560, 370, -8), (350, 465, 240), (330, 410, 160), (690, 490, 310, 300, -38))
    b.neck([(266, 215, 34), (262, 290, 32), (246, 360, 34), (262, 410, 38)], blue, .1, "throat")
    b.neck([(262, 405, 42), (300, 450, 75), (380, 470, 120)], bk, .3, "base")
    b.patch("face", blue, [(245, 215, 170, 120, 0)], .012, head=True, body=False)
    b.patch("teal", cyan, [(268, 196, 100, 62, 10)], .024, head=True, body=False)
    b.drape("shag", bk2, [[(370, 350), (520, 340), (650, 460)], [(470, 290), (630, 320), (740, 470)], [(590, 290), (720, 350), (800, 500)], [(340, 450), (430, 470), (500, 560)], [(420, 400), (540, 440), (620, 570)], [(650, 400), (720, 480), (770, 590)]], 12, .035)
    for i, (x, y, dx, w) in enumerate(((380, 560, 15, .85), (460, 590, 20, 1.1), (550, 580, 24, 1.2), (640, 600, 25, 1.2), (720, 585, 22, 1.05), (790, 555, 20, .8), (810, 480, 20, .6))):
        for sg in (1, -1):
            b.coat.append(T(f"droop{i}{sg}", [(*b.p(x-35, y-110, x=sg*w), .36), (*b.p(x, y-30, x=sg*w*.9), .2), (*b.p(x+dx, y+25, x=sg*w*.78), .05)], bk if i % 2 else bk2, .12))
    b.coat.append(F("casque", b.p(244, 196), b.p(252, 62), 1.0, .30, casq, nrm=(1, 0, 0), long=1.02, blend=.04))
    b.coat.append(B("casque_root", b.p(236, 168), (.34, .5, .9), casq, .08))
    for sg, x0, y0, y1 in ((1, 222, 352, 478), (-1, 228, 345, 460)):
        b.tube(f"wattle{sg}", [(240, y0-20, sg*22, 12), (x0, y0+20, sg*30, 16), (x0, y1, sg*30, 19)], red, into=b.coat)
    b.beak("upper", [(212, 212, 24), (170, 222, 17), (136, 246, 6)], "#3a3a44")
    b.beak("lower", [(218, 238, 14), (182, 240, 9), (158, 240, 5)], "#4c4a54")
    b.eye((240, 192), 17, ring="#1c2830", iris="#b4701c", pupil="#100a08")
    toes = [(-105, 0), (-70, 56), (-70, -56)]
    b.foot("legr", 85, [(590, 560, 62), (604, 665, 33), (592, 770, 24), (586, 852, 27)], leg, toes, 21, claw="#3c3430", thigh=bk)
    b.foot("legl", -85, [(470, 560, 62), (492, 660, 33), (465, 750, 24), (445, 832, 27)], leg, toes, 21, claw="#3c3430", thigh=bk)
    return b.fin(1.46, "Cassowary: heavy black hair-feathered body, bright blue bare neck with two red wattles, turquoise face and a tall horn casque on the head.", ["cassowary bird", "bird"], ("forest",))


# ------------------------------------------------------------------ roadrunner: 56 cm with the tail
@piece("roadrunner")
def roadrunner():
    br, dk, cr, tan, navy, leg = "#9a7652", "#47332a", "#eee0c2", "#c8a87e", "#2c4058", "#a49c92"
    b = Bird(780)
    b.base(tan, (202, 322, 160, 112), (415, 490, 390, 205, -6), (330, 465, 190), (280, 385, 110), (540, 475, 240, 140, 28))
    b.neck([(225, 332, 40), (290, 400, 50), (345, 460, 70)], tan, .25)
    b.patch("back", br, [(440, 440, 440, 150, -10), (270, 360, 200, 70, -45), (220, 290, 200, 60, 0)], .014, head=True)
    b.patch("belly", cr, [(350, 560, 340, 110, -4), (215, 375, 150, 50, -40)], .022, head=True)
    for n, pts in (("c0", [(185, 290, 26), (172, 235, 5)]), ("c1", [(215, 288, 30), (205, 205, 5)]), ("c2", [(240, 292, 28), (258, 218, 5)]), ("c3", [(255, 305, 24), (292, 256, 5)])):
        b.coat.append(T(n, [(*b.p(px, py), r/100) for px, py, r in pts], dk, .06))
    b.dots("speck", cr, [(188, 262), (210, 245), (233, 258), (256, 270)], 7, sink=.4)
    b.wing("cov", (335, 455), (540, 510), 100, br, th=.2)
    b.wing("pri", (430, 505), (650, 548), 56, dk, th=.16, x=(.6, .22))
    b.tube("tailcore", [(545, 472, 0, 34), (740, 335, 0, 17), (898, 213, 0, 15)], br, into=b.coat)
    b.tail("tail", (545, 475), (898, 213), 70, br, th=.34, long=1.08)
    b.tail("tail_s", (550, 495), (885, 256), 52, navy, th=.27, xa=6, xb=7)
    b.tail("tail_w", (555, 510), (880, 292), 40, cr, th=.25, xa=2, xb=2)
    for i, q in enumerate(([(255, 380), (300, 430), (330, 475)], [(290, 385), (360, 425), (430, 445)], [(300, 430), (400, 465), (520, 470)], [(350, 465), (450, 500), (560, 520)], [(220, 355), (250, 385), (275, 425)])):
        b.mk(f"st{i}", dk, q, [2, 8, 2], .02)
    b.mk("edge", cr, [(380, 510), (480, 535), (590, 530)], [2, 7, 2], .025)
    b.mk("line", cr, [(160, 335), (215, 345), (270, 325)], [3, 7, 3], .02)
    b.beak("upper", [(135, 315, 19), (90, 316, 13), (38, 334, 6)], "#5c585c")
    b.beak("lower", [(140, 332, 11), (96, 334, 8), (55, 337, 5)], "#8c807c")
    b.eye((192, 311), 17, ring="#e8dcc0", iris="#b07c20", pupil="#100a08")
    b.foot("legl", -48, [(385, 550, 38), (388, 650, 20), (330, 700, 14), (250, 758, 15)], leg, [(-72, 16), (-55, -26), (70, 10)], 11, thigh=cr)
    b.foot("legr", 48, [(490, 545, 38), (545, 610, 20), (562, 690, 15), (592, 748, 15)], leg, [(52, 20), (40, -20), (-40, 0)], 11, thigh=cr)
    return b.fin(.56, "Greater roadrunner running: slim streaked brown bird leaning forward, shaggy crest, long dark bill, very long raised tail, long legs in stride.", ["road runner", "bird"], ("farm",))


# ------------------------------------------------------------------ partridge: grey partridge, 30 cm
@piece("partridge")
def partridge():
    grey, orange, br, br2, cr, rust, wh, leg = "#bcc0c4", "#e8964c", "#98724e", "#6e4c34", "#e8dcc0", "#b4501e", "#f0ece4", "#d09c90"
    b = Bird(872)
    b.base(grey, (264, 175, 180, 140), (465, 500, 540, 335, 33), (335, 425, 265), (300, 270, 160), (640, 620, 260, 170, 34))
    b.neck([(285, 190, 55), (325, 300, 90), (370, 420, 130)], grey, .3)
    b.patch("belly", wh, [(420, 640, 420, 190, 22)], .014)
    b.patch("rump", br, [(640, 490, 420, 170, -42)], .022)
    b.patch("cap", br, [(285, 110, 180, 60, -15)], .018, head=True, body=False)
    b.patch("face", orange, [(225, 185, 150, 130, 0), (265, 232, 100, 80, 40)], .028, head=True, body=False)
    b.wing("cov", (405, 405), (650, 565), 185, br, th=.25)
    b.wing("sec", (480, 500), (735, 615), 90, br2, th=.19)
    b.tail("tail", (640, 610), (865, 718), 95, br, th=.32)
    b.tail("tail_u", (625, 650), (815, 712), 66, rust, th=.28)
    for i, q in enumerate(([(390, 470), (410, 510), (385, 560)], [(425, 500), (445, 545), (425, 600)], [(485, 545), (500, 585), (475, 635)], [(530, 590), (540, 625), (510, 665)], [(575, 620), (578, 645), (555, 672)])):
        b.mk(f"bar{i}", rust, q, [5, 14, 5], .03)
    b.mk("belly_patch", rust, [(310, 595), (330, 620), (350, 645)], [8, 20, 8], .02)
    b.dots("pale", cr, [(430, 390), (475, 420), (520, 390), (525, 455), (575, 430), (575, 500), (625, 475), (630, 540), (670, 540), (460, 370), (570, 385), (485, 475)], 9, ry=17, sink=.45)
    b.mk("edge", cr, [(410, 410), (480, 500), (590, 585)], [3, 8, 2], .022)
    b.mk("brow", cr, [(220, 140), (285, 140), (340, 205)], [3, 7, 3], .02)
    b.beak("upper", [(207, 172, 19), (182, 176, 13), (162, 192, 6)], "#b4a492")
    b.beak("lower", [(212, 192, 12), (188, 196, 7), (175, 195, 4)], "#c4b4a0")
    b.eye((258, 155), 17, ring="#4a3428")
    toes = [(-92, 0), (-66, 48), (-66, -48), (44, 0)]
    b.foot("legr", 62, [(535, 690, 36), (545, 748, 17), (522, 835, 15), (520, 848, 15)], leg, toes, 12, claw="#5a4440", thigh=wh)
    b.foot("legl", -62, [(440, 690, 36), (458, 735, 17), (420, 805, 15), (410, 820, 15)], leg, toes, 12, claw="#5a4440", thigh=wh)
    return b.fin(.31, "Grey partridge: round plump body, orange face, soft grey breast, chestnut bars on the white flank, mottled brown wing, short rusty tail.", ["grey partridge", "bird"], ("farm",))


# ------------------------------------------------------------------ grouse: ruffed grouse, 44 cm
@piece("grouse")
def grouse():
    br, br2, dk, tan, cr, bk, leg = "#a27c54", "#6e5036", "#4c3626", "#cba678", "#eadcc0", "#26201e", "#b09a80"
    b = Bird(878)
    b.base(br, (255, 218, 180, 148), (460, 505, 550, 325, 30), (325, 435, 285), (300, 310, 175), (640, 615, 260, 170, 30))
    b.neck([(272, 225, 62), (310, 330, 95), (355, 430, 135)], br, .3)
    b.patch("belly", cr, [(390, 610, 440, 220, 27)], .014)
    b.patch("breast", tan, [(280, 425, 190, 190, 0)], .022)
    b.patch("throat", cr, [(200, 265, 120, 75, 30)], .03, head=True)
    b.patch("ruff", "#3a2c24", [(292, 370, 96, 50, 30)], .044)
    b.patch("eyeline", dk, [(275, 208, 200, 36, -14)], .036, head=True, body=False)
    for n, pts in (("crest", [(245, 180, 52), (232, 125, 22), (228, 68, 4)]), ("crest2", [(265, 185, 45), (262, 130, 18), (262, 92, 4)]), ("crest3", [(285, 195, 40), (298, 155, 14), (312, 128, 4)])):
        b.coat.append(T(n, [(*b.p(px, py), r/100) for px, py, r in pts], br if n == "crest2" else br2, .08))
    b.wing("cov", (400, 405), (640, 575), 185, br, th=.25)
    b.wing("sec", (470, 505), (690, 615), 92, br2, th=.19)
    b.tail("tail", (630, 610), (870, 712), 150, br, th=.36)
    b.tail("tail_s", (625, 650), (835, 722), 76, tan, th=.28, xa=12, xb=22)
    for i, (x, y) in enumerate(((725, 625), (778, 655), (828, 690))):
        b.mk(f"tb{i}", dk if i == 2 else br2, [(x+28, y-48), (x, y), (x-22, y+36)], [5, 13 if i == 2 else 8, 5], .03)
    for i, (y, x0, x1) in enumerate(((470, 205, 330), (515, 205, 350), (562, 225, 390), (610, 260, 560), (655, 330, 590), (695, 400, 540))):
        b.mk(f"bar{i}", br2, [(x0, y-12), ((x0+x1)/2, y+6), (x1, y)], [2, 7, 2], .022)
    b.dots("pale", cr, [(425, 400), (470, 440), (520, 415), (540, 480), (590, 455), (590, 525), (640, 505), (500, 520), (645, 565), (445, 475), (560, 560), (485, 380)], 10, ry=18, sink=.45)
    b.dots("dark", dk, [(455, 405), (500, 445), (550, 425), (575, 490), (620, 485), (525, 505), (610, 555), (400, 385)], 12, ry=16, sink=.55)
    b.beak("upper", [(184, 220, 21), (158, 226, 14), (134, 242, 6)], "#8c7c6c")
    b.beak("lower", [(192, 238, 12), (165, 243, 7), (148, 243, 4)], "#a89880")
    b.eye((232, 200), 17, ring="#e8dcc0")
    toes = [(-95, 0), (-68, 50), (-68, -50), (44, 0)]
    b.foot("legr", 66, [(505, 690, 38), (490, 755, 18), (472, 830, 16), (465, 848, 16)], leg, toes, 13, claw="#4a3a30", thigh=cr)
    b.foot("legl", -66, [(420, 690, 38), (415, 735, 18), (378, 800, 16), (362, 818, 16)], leg, toes, 13, claw="#4a3a30", thigh=cr)
    return b.fin(.43, "Ruffed grouse: plump mottled brown bird with a pointed crest, black neck patch, barred cream belly and a broad banded fan tail.", ["ruffed grouse", "bird"], ("forest",))


# ------------------------------------------------------------------ guinea fowl: 55 cm
@piece("guinea_fowl")
def guinea_fowl():
    slate, slate2, purple, face, red, horn, wh, leg = "#606070", "#484856", "#8a5c8c", "#a4d0ec", "#e43c2c", "#d09a78", "#f2f0ea", "#9c847c"
    b = Bird(868)
    b.base(slate, (220, 158, 135, 120), (512, 478, 650, 440, -10), (345, 448, 290), (275, 380, 170), (690, 560, 340, 270, -38))
    b.neck([(232, 165, 42), (248, 250, 37), (270, 320, 62), (330, 400, 110)], slate, .2)
    b.patch("purple", purple, [(255, 350, 180, 150, -45)], .012)
    b.patch("black", "#24222c", [(240, 260, 90, 100, 0)], .02, head=True)
    b.patch("face", face, [(228, 168, 150, 130, 0), (262, 222, 60, 110, 0)], .03, head=True, body=False)
    b.patch("cere", red, [(165, 130, 75, 90, 0)], .042, head=True, body=False)
    b.coat.append(T("helmet", [(*b.p(214, 120), .30), (*b.p(232, 88), .18), (*b.p(248, 70), .11)], horn, .05))
    b.wing("cov", (400, 455), (750, 575), 165, slate2, th=.24)
    b.tail("tail", (700, 590), (855, 708), 100, slate2, th=.32)
    b.tube("tailcore", [(700, 600, 0, 45), (845, 698, 0, 11)], slate2, into=b.coat)
    rows = []
    for k, (y, x0, x1) in enumerate(((310, 390, 620), (348, 360, 690), (388, 330, 750), (430, 310, 780), (474, 285, 795), (518, 280, 800), (562, 305, 805), (606, 340, 800), (648, 410, 770))):
        rows.append((x0+(k % 2)*24, y, x1, 48, 0))
    b.grid("spot", wh, rows, 9.5, sink=.82)
    b.beak("upper", [(172, 152, 30), (146, 165, 20), (116, 200, 7)], red)
    b.beak("lower", [(178, 188, 15), (150, 196, 10), (132, 200, 5)], "#d4885c")
    b.tube("wattle_r", [(182, 185, 20, 13), (190, 232, 30, 19)], red, into=b.coat)
    b.tube("wattle_l", [(182, 185, -20, 13), (190, 232, -30, 19)], red, into=b.coat)
    b.eye((212, 157), 16, ring="#e8f0f8")
    toes = [(-92, 0), (-64, 46), (-64, -46), (46, 0)]
    b.foot("legr", 70, [(580, 660, 38), (578, 725, 18), (552, 815, 16), (548, 838, 16)], leg, toes, 13)
    b.foot("legl", -70, [(470, 660, 38), (478, 720, 18), (432, 790, 16), (420, 808, 16)], leg, toes, 13)
    return b.fin(.55, "Helmeted guinea fowl: humped slate body dotted all over with white, small bare blue head with a horn helmet, red bill and wattles.", ["guineafowl", "guinea hen", "bird"], ("farm",))


# ------------------------------------------------------------------ dove: white dove, 31 cm
@piece("dove")
def dove():
    wh, wh2, shade, line, pink, rose = "#f4f3ee", "#e2e3e4", "#c8ccd4", "#aab0bc", "#e47c7c", "#ecc8c0"
    b = Bird(866)
    b.base(wh, (248, 162, 178, 148), (425, 500, 520, 298, 30), (305, 440, 270), (265, 285, 160), (590, 595, 260, 150, 30))
    b.neck([(262, 180, 60), (278, 290, 75), (330, 420, 125)], wh, .3)
    b.wing("cov", (340, 405), (640, 575), 180, wh2, th=.23)
    b.wing("pri", (500, 540), (800, 658), 80, shade, th=.17, x=(1.0, .25), out=-.04)
    b.tail("tail", (610, 620), (885, 765), 95, wh, th=.19)
    b.tail("tail_u", (590, 640), (800, 722), 70, wh2, th=.16)
    b.mk("edge", line, [(400, 530), (490, 585), (600, 610)], [2, 6, 2], .022)
    b.mk("v1", line, [(520, 530), (570, 560), (660, 590)], [2, 5, 2], .022)
    b.mk("v2", line, [(545, 488), (610, 530), (700, 590)], [2, 5, 2], .022)
    b.beak("upper", [(188, 172, 19), (150, 188, 13), (122, 215, 5)], rose)
    b.beak("lower", [(192, 193, 11), (160, 200, 7), (140, 210, 4)], "#dcaca4")
    b.coat.append(B("cere", b.p(170, 171), (.26, .2, .42), "#f8ece8", .03))
    b.eye((228, 156), 16, ring="#e48c84", iris="#2a1210")
    toes = [(-90, 0), (-62, 46), (-62, -46), (46, 0)]
    b.foot("legr", 58, [(470, 660, 38), (462, 745, 18), (428, 825, 16), (422, 838, 16)], pink, toes, 13, claw="#7a4a4a", thigh=wh)
    b.foot("legl", -58, [(400, 665, 38), (392, 730, 18), (350, 798, 16), (340, 812, 16)], pink, toes, 13, claw="#7a4a4a", thigh=wh)
    return b.fin(.31, "White dove: slim white bird with a small round head, short pale pink bill, folded pointed wings, long tail and red-pink feet.", ["white dove", "bird"], ("garden",))


# ------------------------------------------------------------------ albatross: 1.1 m long
@piece("albatross")
def albatross():
    wh, wh2, br, br2, pink, tip, leg, web = "#f6f5f0", "#dcdcd8", "#66524a", "#433634", "#f0b4b8", "#e8c89c", "#dca4b8", "#d494ac"
    b = Bird(885)
    b.base(wh, (320, 140, 192, 148), (470, 520, 545, 325, 12), (355, 460, 260), (340, 310, 150), (640, 590, 370, 160, 6))
    b.neck([(338, 160, 62), (335, 285, 60), (355, 390, 105), (400, 470, 140)], wh, .3)
    b.wing("cov", (420, 430), (720, 530), 165, br, th=.26)
    b.wing("sec", (500, 525), (800, 575), 90, br2, th=.2)
    b.wing("pri", (620, 560), (895, 608), 56, br2, th=.17, x=(1.05, .2))
    b.tail("tail", (690, 625), (885, 645), 75, wh, th=.18)
    b.tail("tail_d", (700, 610), (850, 625), 40, "#5c5458", th=.14)
    for i, q in enumerate(([(640, 545), (670, 575), (690, 590)], [(680, 525), (720, 560), (745, 578)], [(720, 505), (760, 540), (795, 560)])):
        b.mk(f"white{i}", wh, q, [3, 10, 3], .026)
    b.mk("cov_edge", "#8c766c", [(450, 410), (580, 420), (730, 490)], [3, 8, 2], .022)
    b.mk("brow", "#9c9698", [(285, 112), (312, 104), (345, 112)], [2, 5, 2], .012)
    b.beak("upper", [(258, 148, 36), (200, 178, 26), (130, 212, 22)], pink)
    b.beak("hook", [(130, 212, 23), (112, 228, 20), (115, 254, 9)], tip)
    b.beak("lower", [(262, 185, 17), (200, 206, 13), (138, 236, 9)], "#dc9ca4")
    b.eye((311, 124), 14, ring="#6a5450", iris="#8a5424", pupil="#140c08")
    toes = [(-112, 8), (-88, 58), (-88, -50)]
    b.foot("legr", 75, [(545, 665, 45), (548, 730, 20), (535, 820, 17), (532, 852, 19)], leg, toes, 14, web=web, thigh=wh)
    b.foot("legl", -75, [(440, 665, 45), (442, 710, 20), (428, 785, 17), (422, 810, 19)], leg, toes, 14, web=web, thigh=wh)
    return b.fin(1.1, "Albatross standing: large white seabird with long folded dark brown wings, long pink hooked bill and pink webbed feet.", ["wandering albatross", "seabird", "bird"], ("harbour",))


# ------------------------------------------------------------------ cormorant: 80 cm
@piece("cormorant")
def cormorant():
    bk, br, br2, br3, yl, grey, leg, web = "#38332f", "#62493a", "#7c624a", "#a08664", "#eab438", "#8c8a8c", "#4c4644", "#5a524e"
    b = Bird(882)
    b.base(bk, (340, 143, 178, 112), (482, 545, 540, 285, 52), (385, 480, 215), (370, 290, 130), (620, 672, 270, 155, 42))
    b.neck([(362, 145, 50), (388, 232, 42), (338, 325, 52), (332, 410, 88), (385, 490, 115)], br, .2)
    b.patch("breast", bk, [(420, 640, 340, 280, 50)], .012)
    b.patch("throat", yl, [(290, 176, 80, 62, -30)], .024, head=True)
    b.wing("cov", (408, 410), (640, 640), 170, br2, th=.24)
    b.wing("sec", (490, 560), (690, 705), 80, br, th=.19)
    b.tail("tail", (650, 700), (865, 835), 90, bk, th=.19)
    b.tail("tail_s", (640, 710), (835, 825), 55, "#4c443e", th=.16, xa=10, xb=16)
    for i, q in enumerate(([(400, 440), (450, 440), (500, 415)], [(410, 500), (470, 500), (540, 455)], [(440, 550), (520, 545), (585, 500)], [(490, 590), (560, 590), (625, 550)], [(540, 640), (600, 630), (660, 600)])):
        b.mk(f"sc{i}", br3, q, [2, 8, 2], .022)
    b.beak("upper", [(282, 138, 24), (210, 122, 15), (148, 120, 12)], grey)
    b.beak("hook", [(148, 120, 13), (137, 128, 11), (139, 147, 5)], "#b4aca4")
    b.beak("lower", [(282, 165, 17), (215, 143, 9), (150, 136, 6)], yl)
    b.eye((300, 120), 13, ring="#c8b070", iris="#2a8070", pupil="#08100c")
    toes = [(-118, 8), (-92, 55), (-92, -48)]
    b.foot("legr", 68, [(525, 700, 48), (522, 775, 24), (502, 835, 20), (496, 850, 22)], leg, toes, 15, web=web)
    b.foot("legl", -68, [(455, 690, 48), (455, 745, 24), (428, 795, 20), (420, 812, 22)], leg, toes, 15, web=web)
    return b.fin(.78, "Cormorant standing upright: dark brown-black waterbird with an S-shaped neck, long hooked bill with a yellow throat, scaled wings and webbed feet.", ["cormorant bird", "bird"], ("harbour",), light=.22)


# ------------------------------------------------------------------ tern: 35 cm
@piece("tern")
def tern():
    wh, grey, grey2, dk, cap, red = "#f5f5f2", "#bcc2cc", "#8c94a2", "#58606c", "#242228", "#e2382c"
    b = Bird(748)
    b.base(wh, (278, 265, 195, 145), (435, 482, 470, 245, 10), (325, 440, 225), (295, 350, 165), (590, 520, 280, 125, 8))
    b.neck([(295, 275, 68), (305, 370, 80), (360, 455, 105)], wh, .25)
    b.patch("cap", cap, [(268, 222, 220, 90, -8), (348, 265, 95, 85, 30)], .026, head=True, body=False)
    b.wing("cov", (370, 415), (680, 505), 150, grey, th=.23)
    b.wing("sec", (440, 505), (720, 520), 78, grey, th=.18, out=-.02)
    b.wing("pri", (560, 510), (915, 488), 40, grey2, th=.15, x=(1.0, .14))
    b.wing("pri2", (550, 535), (955, 568), 36, dk, th=.14, x=(.95, .3), out=-.05)
    b.tail("fork", (610, 545), (915, 595), 40, wh, th=.14, xa=8, xb=42, long=1.12)
    b.tail("mid", (590, 540), (740, 550), 80, wh, th=.18)
    b.mk("fold", grey2, [(390, 440), (520, 455), (690, 500)], [2, 6, 2], .02)
    b.beak("upper", [(200, 285, 23), (148, 303, 15), (80, 328, 5)], red)
    b.beak("lower", [(212, 310, 13), (160, 316, 8), (112, 324, 4)], "#c42c24")
    b.eye((254, 263), 16, ring="#484048")
    toes = [(-72, 4), (-54, 32), (-54, -30)]
    b.foot("legr", 45, [(466, 590, 26), (462, 660, 14), (452, 712, 12), (450, 728, 13)], red, toes, 10, web="#d8342a", thigh=wh)
    b.foot("legl", -45, [(415, 585, 26), (408, 640, 14), (396, 690, 12), (392, 706, 13)], red, toes, 10, web="#d8342a", thigh=wh)
    return b.fin(.36, "Tern standing: slim white seabird with a black cap, sharp red bill, long pale grey pointed wings, forked tail and short red legs.", ["tern", "seabird", "bird"], ("harbour",))


# ------------------------------------------------------------------ loon: 78 cm, floats
@piece("loon")
def loon():
    bk, green, wh, dk, grey, red = "#222228", "#1d4038", "#f2f2ec", "#2e2e38", "#4a4c58", "#d8281c"
    b = Bird(728)
    b.base(bk, (312, 296, 230, 172), (540, 598, 720, 270, -3), (305, 588, 250), (335, 460, 165), (730, 602, 320, 150, 6))
    b.neck([(325, 300, 75), (338, 420, 68), (325, 500, 80), (370, 570, 120)], bk, .2)
    b.patch("green", green, [(320, 475, 210, 90, -15)], .012)
    b.patch("breast", wh, [(265, 620, 240, 210, -20), (500, 690, 600, 92, -3)], .022)
    b.wing("cov", (420, 545), (800, 580), 150, bk, th=.24)
    b.wing("pri", (600, 565), (875, 560), 52, dk, th=.17, x=(1.05, .2))
    b.tail("tail", (760, 600), (940, 606), 80, grey, th=.19)
    for i in range(7):
        x = 270+i*19
        b.mk(f"collar{i}", wh, [(x+4, 448-i), (x+1, 468), (x-4, 490+i)], [3.5, 5, 3.5], .022)
    b.grid("chk", wh, [(430, 505, 650, 44, .06), (415, 540, 720, 44, .03), (440, 578, 750, 44, 0)], 13, ry=12, sink=.45)
    b.grid("fleck", wh, [(420, 612, 760, 40, -.03), (455, 644, 660, 40, -.03)], 7.5, sink=.45)
    for i, q in enumerate(([(300, 600), (340, 640), (420, 668)], [(345, 580), (385, 615), (440, 630)])):
        b.mk(f"side{i}", bk, q, [2, 7, 2], .024)
    b.beak("upper", [(218, 298, 28), (130, 312, 17), (55, 325, 5)], "#4c4e5a")
    b.beak("lower", [(222, 325, 17), (150, 328, 10), (95, 328, 5)], "#3c3e48")
    b.eye((276, 297), 17, ring=red, iris="#c01c10", pupil="#140604", ringw=1.25)
    return b.fin(.78, "Loon floating: low heavy waterbird with a black head, dagger bill, red eye, striped white collar, white breast and a checkered black back.", ["loon", "great northern diver", "bird"], ("harbour",), float_at=695)


# ------------------------------------------------------------------ mallard drake: 58 cm
@piece("mallard")
def mallard():
    green, wh, chest, grey, br, br2, bk, yl, og, blue = "#1f7c42", "#f4f3ee", "#73362e", "#d4ccbe", "#94806a", "#6a5446", "#222228", "#f0c030", "#f0812c", "#2456c4"
    b = Bird(884)
    b.base(grey, (298, 188, 205, 160), (485, 540, 640, 325, 2), (305, 500, 265), (318, 320, 160), (680, 580, 300, 170, 10))
    b.neck([(318, 195, 70), (330, 300, 55), (318, 390, 80), (340, 480, 125)], green, .1)
    b.patch("chest", chest, [(260, 470, 250, 300, 0)], .016)
    b.patch("head", green, [(298, 190, 235, 210, 0), (318, 285, 160, 100, 90)], .024, head=True)
    b.patch("ring", wh, [(325, 340, 190, 30, -8)], .038, head=True)
    b.patch("back", br, [(580, 420, 470, 140, -14)], .022)
    b.patch("vent", bk, [(790, 590, 160, 150, 20)], .034)
    b.wing("cov", (400, 440), (760, 525), 135, br, th=.23)
    b.wing("sec", (520, 505), (800, 545), 72, br2, th=.19)
    b.tail("tail", (740, 580), (875, 560), 75, bk, th=.19)
    b.tail("tail_w", (745, 610), (905, 590), 62, wh, th=.17)
    b.mk("spec_w", wh, [(590, 525), (640, 552), (692, 568)], [8, 24, 8], .03)
    b.mk("spec", blue, [(598, 525), (640, 548), (685, 562)], [5, 15, 5], .048)
    b.coat.append(T("curl", [(*b.p(800, 560), .12), (*b.p(855, 520), .09), (*b.p(835, 495), .05)], bk, .04))
    b.beak("upper", [(228, 222, 34), (170, 250, 21), (115, 272, 15)], yl)
    b.horn.append(B("broad", b.p(170, 252), (.56, .28, 1.3), yl, .08, rotate=[24, 0, 0]))
    b.beak("lower", [(232, 250, 15), (170, 268, 11), (122, 281, 7)], "#c89420")
    b.beak("nail", [(116, 270, 11), (103, 280, 8)], "#38302a")
    b.eye((279, 164), 15, ring="#3c3020")
    toes = [(-118, 6), (-90, 55), (-90, -50)]
    b.foot("legr", 72, [(560, 690, 36), (548, 770, 21), (540, 825, 19), (532, 850, 20)], og, toes, 14, web="#e87424", thigh=grey)
    b.foot("legl", -72, [(455, 690, 36), (442, 750, 21), (428, 790, 19), (418, 808, 20)], og, toes, 14, web="#e87424", thigh=grey)
    return b.fin(.58, "Mallard drake: glossy green head, yellow bill, white neck ring, chestnut breast, pale grey body, brown back, blue wing patch and orange webbed feet.", ["mallard duck", "duck", "drake", "bird"], ("farm",))


# ------------------------------------------------------------------ mandarin duck drake: 46 cm
@piece("mandarin_duck")
def mandarin_duck():
    wh, og, og2, purple, teal, teal2, rust, tan, bk, red, leg = "#f6f2e8", "#e8872a", "#c8622c", "#704084", "#1c7a6c", "#225478", "#a8402a", "#c89858", "#222026", "#e84c48", "#ee9438"
    b = Bird(868)
    b.base(tan, (272, 225, 200, 172), (485, 548, 660, 320, 0), (290, 492, 262), (305, 345, 195), (690, 590, 300, 165, 8))
    b.neck([(295, 230, 80), (312, 340, 92), (320, 450, 125)], og2, .2)
    b.patch("breast", purple, [(250, 445, 240, 180, -15)], .014)
    b.patch("belly", wh, [(400, 665, 660, 135, 4), (195, 545, 130, 120, -40), (690, 650, 220, 90, -10)], .024)
    b.patch("face", wh, [(262, 185, 220, 105, 14)], .026, head=True, body=False)
    b.patch("cheek", og, [(235, 262, 140, 85, -10), (310, 262, 120, 70, 20)], .036, head=True, body=False)
    b.patch("crown", teal, [(230, 140, 170, 45, 25)], .046, head=True, body=False)
    b.patch("crown2", rust, [(345, 165, 180, 60, -35)], .052, head=True, body=False)
    b.coat.append(T("mane", [(*b.p(300, 175), .44), (*b.p(375, 240), .34), (*b.p(455, 322), .07)], rust, .12))
    b.coat.append(T("mane2", [(*b.p(335, 235), .38), (*b.p(400, 300), .2), (*b.p(440, 350), .06)], teal, .1))
    for i, (x, y) in enumerate(((225, 300), (265, 320), (305, 330), (345, 320))):
        b.mk(f"whisk{i}", og if i % 2 else "#f2a850", [(x-5, y-35), (x+18, y+15), (x+38, y+75)], [4, 11, 3], .03)
    b.wing("cov", (400, 440), (620, 470), 90, teal2, th=.22)
    b.wing("flank", (420, 540), (650, 590), 160, tan, th=.2)
    for sg in (1, -1):
        b.coat.append(F(f"sail{sg}", b.p(635, 545, x=sg*.72), b.p(645, 290, x=sg*.98), 1.4, .2, og2 if sg > 0 else og2, nrm=(sg, 0, 0), long=1.06, blend=.04))
        b.coat.append(T(f"sail_edge{sg}", [(*b.p(668, 560, x=sg*.72), .09), (*b.p(715, 420, x=sg*.95), .09), (*b.p(645, 288, x=sg*1.0), .07)], wh, .02))
        b.coat.append(T(f"sail_blue{sg}", [(*b.p(545, 485, x=sg*.95), .09), (*b.p(605, 540, x=sg*1.0), .1), (*b.p(625, 610, x=sg*.85), .06)], teal2, .03))
    b.mk("b1", bk, [(330, 440), (285, 510), (215, 560)], [8, 23, 8], .026)
    b.mk("w1", wh, [(318, 432), (270, 500), (200, 545)], [4, 8, 4], .05)
    b.mk("w2", wh, [(360, 450), (320, 530), (245, 578)], [4, 8, 4], .05)
    b.mk("sline", wh, [(455, 452), (520, 442), (585, 412)], [3, 9, 3], .035)
    b.tail("tail", (720, 590), (910, 648), 85, "#66544a", th=.19)
    b.tail("tail_g", (700, 550), (865, 560), 62, teal, th=.17)
    b.mk("tline", wh, [(690, 560), (760, 540), (830, 552)], [2, 6, 2], .022)
    b.beak("upper", [(212, 248, 32), (165, 282, 22), (118, 313, 11)], red)
    b.beak("lower", [(212, 280, 15), (170, 300, 10), (135, 315, 6)], "#d0504c")
    b.beak("nail", [(122, 313, 11), (110, 323, 8)], wh)
    b.eye((250, 214), 15, ring=wh)
    toes = [(-108, 6), (-82, 50), (-82, -46)]
    b.foot("legr", 68, [(505, 690, 34), (490, 765, 20), (478, 815, 18), (472, 838, 19)], leg, toes, 13, web="#e48830", thigh=wh)
    b.foot("legl", -68, [(420, 690, 34), (406, 745, 20), (388, 778, 18), (380, 796, 19)], leg, toes, 13, web="#e48830", thigh=wh)
    return b.fin(.46, "Mandarin duck drake: red bill, white and orange face with a long crest, purple breast with white bars, tan flanks and two upright orange sail feathers.", ["mandarin", "duck", "bird"], ("garden",))


# ------------------------------------------------------------------ rockhopper penguin: 55 cm high
@piece("rockhopper_penguin")
def rockhopper_penguin():
    bk, navy, wh, red, yl, pink, grey = "#24242c", "#333c50", "#f5f3ec", "#e8542c", "#f4cc34", "#e8a0b0", "#8c7c80"
    b = Bird(892)
    b.core = []
    b.base(navy, (452, 165, 205, 185), (505, 525, 600, 335, 80), (475, 580, 340), (478, 300, 225), (535, 690, 330, 220, 68))
    b.neck([(465, 180, 85), (480, 290, 110), (495, 420, 160)], navy, .3)
    b.patch("black", bk, [(450, 175, 260, 165, 0)], .012, head=True)
    b.patch("front", wh, [(380, 530, 620, 330, 82), (430, 700, 260, 250, 0)], .022)
    for sg in (1, -1):
        b.coat.append(F(f"flip{sg}", b.p(520, 325, x=sg*1.42), b.p(625, 670, x=sg*2.05), 1.15, .24, "#46526e", nrm=(sg, .28, 0), long=1.14, blend=.05))
        b.coat.append(T(f"flip_root{sg}", [(*b.p(515, 325, x=sg*.9), .34), (*b.p(535, 370, x=sg*1.5), .22)], navy, .15))
        b.coat.append(T(f"brow{sg}", [(*b.p(382, 150, x=sg*.28), .085), (*b.p(455, 112, x=sg*.72), .085), (*b.p(525, 100, x=sg*.82), .08)], yl, .02))
        for i, (ex, ey, x) in enumerate(((640, 140, 1.08), (625, 100, .98), (585, 72, .82), (575, 185, 1.02))):
            b.coat.append(T(f"tuft{sg}{i}", [(*b.p(505, 105, x=sg*.75), .085), (*b.p((505+ex)/2, ey-18, x=sg*(x*.95)), .075), (*b.p(ex, ey, x=sg*x), .045)], yl, .02))
    b.tail("tail", (575, 720), (715, 850), 90, bk, th=.3)
    b.beak("upper", [(400, 150, 30), (365, 170, 23), (328, 196, 9)], red)
    b.beak("lower", [(405, 185, 17), (372, 195, 12), (345, 199, 7)], "#c8442c")
    b.eye((418, 150), 17, ring="#e8a030", iris="#8a1c10", pupil="#140806", ringw=1.4)
    toes = [(-100, 0), (-72, 52), (-72, -44)]
    for sg in (1, -1):
        b.foot(f"leg{sg}", sg*85, [(505, 720, 65), (495, 810, 45), (470, 852, 34)], pink, toes, 20, claw="#38303a", thigh=wh)
    return b.fin(.34, "Rockhopper penguin standing upright: black head and back, white front, red bill, red eye, spiky yellow eyebrow plumes, flippers and pink feet.", ["penguin", "rockhopper", "bird"], ("harbour",))


# ------------------------------------------------------------------ dodo: 1 m high
@piece("dodo")
def dodo():
    grey, grey2, tan, face, bill, hook, cream, wh, leg = "#9a9a9e", "#80808a", "#c4ae8e", "#dcbc88", "#d8b47c", "#8c6a44", "#e6ceac", "#f3eee2", "#d0a454"
    b = Bird(884)
    b.base(grey, (312, 152, 200, 172), (535, 520, 550, 410, 6), (355, 465, 285), (335, 300, 160), (645, 550, 320, 310, -15))
    b.neck([(335, 165, 72), (348, 265, 58), (318, 370, 75), (345, 465, 130)], grey, .25)
    b.patch("front", tan, [(290, 500, 280, 340, 0), (380, 620, 300, 160, 20)], .014)
    b.patch("face", face, [(268, 180, 190, 135, -15)], .028, head=True, body=False)
    b.wing("cov", (440, 435), (625, 545), 185, "#b4b4b8", th=.42, out=.12)
    for i, (x0, y0, x1, y1) in enumerate(((530, 430, 610, 500), (505, 480, 625, 545), (500, 530, 600, 580))):
        b.wing(f"tip{i}", (x0, y0), (x1+25, y1+10), 56, cream, th=.3, out=.28, long=1.14)
    for n, pts, r in (("c0", [(710, 450), (770, 340), (850, 370), (865, 440)], (.36, .34, .22, .08)), ("c1", [(720, 480), (795, 400), (850, 430), (835, 500)], (.32, .28, .2, .07)),
                      ("c2", [(700, 440), (720, 350), (770, 305), (815, 330)], (.3, .26, .19, .07))):
        x = {"c0": 0, "c1": .22, "c2": -.2}[n]
        b.coat.append(T(n, [(*b.p(px, py, x=x), q) for (px, py), q in zip(pts, r)], wh, .07))
    b.drape("row", "#b49c7c", [[(225, 420), (270, 450), (320, 430)], [(230, 490), (290, 520), (350, 500)], [(260, 560), (330, 590), (400, 570)]], 6, .022)
    b.beak("upper", [(248, 165, 48), (185, 178, 36), (135, 195, 45)], bill)
    b.beak("hook", [(135, 195, 46), (105, 235, 33), (122, 288, 9)], hook)
    b.beak("lower", [(255, 215, 26), (190, 240, 20), (142, 250, 15)], "#c49c68")
    b.eye((299, 147), 18, ring="#f0e4c8", iris="#3a2818")
    toes = [(-115, 0), (-80, 62), (-80, -58), (52, 0)]
    b.foot("legr", 100, [(590, 640, 80), (596, 730, 34), (568, 815, 28), (562, 843, 30)], leg, toes, 22, claw="#4a3a30", thigh=grey)
    b.foot("legl", -100, [(460, 640, 80), (458, 715, 34), (425, 780, 28), (415, 812, 30)], leg, toes, 22, claw="#4a3a30", thigh=grey)
    return b.fin(.92, "Dodo: plump grey bird with a huge hooked bill in a bare tan face, stubby wings, a curly white tail tuft and sturdy yellow legs.", ["dodo bird", "bird"], ("forest",))


# ------------------------------------------------------------------ hydrangea: bush 75 cm, seven round heads of four-petalled florets
def toothed(n, base, yaw, el, L, c):
    """Broad pointed leaf with saw teeth and a midrib groove, its tip bent down."""
    W = L*.60; t = .016
    def part(n2, z0, ln, w, rib):
        k = [lens("blade", ln, w, t, c)]
        if rib: k.append(box("rib", [0, 0, ln*.5], [.008, L, ln*.9], "#c0e08a", mode="seam", blend=.005))
        return k
    near = part("near", 0, L*.98, W, True)
    near += [ball(f"tooth{i}", [W*f, 0, L*z], [.022, t*.9, L*.15], c, rotate=[0, 38, 0], mirror="x", blend=.003) for i, (z, f) in enumerate(((.38, .48), (.62, .42)))]
    tip = [lens("tip", L*.62, W*.54, t*.95, c)]
    m = mul([0, 0, 1], L*.66)
    return rolled(n, [grp("near", near), turned("far", tip, m, [28, 0, 0])], base, yaw, el, 0)


def mophead(n, at, R, petal, body, lean, seed):
    q = random.Random(seed)
    kids = [ball("body", [0, 0, 0], [R*1.66, R*1.5, R*1.66], body)]
    for ring, (th, num) in enumerate(((0, 1), (44, 5), (86, 7))):
        for j in range(num):
            a = j*360/num + ring*19 + q.uniform(-4, 4)
            nv = [sn(th)*sn(a), cs(th), sn(th)*cs(a)]
            pos = [nv[0]*R*.90, nv[1]*R*.82, nv[2]*R*.90]
            c = petal[(j + ring) % len(petal)]; sp = q.uniform(0, 90); s_ = R*.82
            fl = [ball("a", [0, 0, 0], [s_, s_*.24, s_*.46], c, rotate=[0, sp, 0]), ball("b", [0, 0, 0], [s_*.46, s_*.24, s_], c, rotate=[0, sp, 0])]
            kids.append(turned(f"f{ring}_{j}", fl, pos, [th, a, 0]))
    return turned(n, kids, at, lean)


@piece("hydrangea")
def hydrangea():
    # life size: bush 75 cm wide, 62 cm high; mop heads 20-23 cm
    blue = (["#8eaef4", "#9cbcf8", "#80a0ec"], "#5f7cc8"); lilac = (["#b695e2", "#c4a6ea", "#a886d8"], "#8466b8")
    heads = [(-.02, .45, -.09, .125, blue), (.19, .38, -.05, .115, lilac), (-.20, .36, -.03, .112, blue), (.01, .34, .09, .128, blue),
             (-.18, .23, .14, .11, lilac), (.17, .22, .15, .118, lilac)]
    fl, lf = [], []
    for i, (x, y, z, r, (c, b)) in enumerate(heads):
        fl.append(mophead(f"head{i}", [x, y, z], r, c, b, [z*110, 0, -x*90], i))
        lf.append(stem(f"stem{i}", [(x*.1, .02, z*.1), (x*.5, y*.55, z*.5), (x, y-.03, z)], .010, .008, m=1))
    for i, (yaw, r0, y, el, L) in enumerate(((0, .17, .15, -22, .23), (50, .20, .20, -8, .24), (-52, .20, .21, -10, .24), (105, .19, .26, 8, .23), (-108, .19, .24, 6, .23),
                                             (160, .16, .23, 14, .23), (-158, .16, .29, 18, .22), (24, .20, .09, -6, .20))):
        base = [r0*sn(yaw), y, r0*cs(yaw)]
        lf.append(rod(f"ls{i}", [0, .02, 0], add(base, mul(way(yaw, el), .02)), .008, G2, round_=1))
        lf.append(toothed(f"leaf{i}", base, yaw, el, L, [GREEN, G2, G3][i % 3]))
    return done("Hydrangea bush: seven round heads covered in small four-petalled florets, blue and violet, over broad toothed leaves, on a patch of soil.",
                soil=mound(.27, .05, 2, 3), leaf=lf, flower=fl)


# ------------------------------------------------------------------ chrysanthemum: bush 52 cm, domed heads of long curving petals
def mum(n, at, rot, s, seed):
    q = random.Random(seed)
    k = [ball("base", [0, .016*s, 0], [.082*s, .064*s, .082*s], "#eca416")]
    rings = ((11, .056, -.002, .012, .022, "#f7b420", .0098), (8, .042, .030, .028, .054, "#fcc52e", .0092), (5, .020, .048, .006, .060, "#ffd648", .0090))
    for i, (num, r, ym, rt, yt, c, th) in enumerate(rings):
        for j in range(num):
            a = i*17 + j*360/num + q.uniform(-5, 5); d = [sn(a), cs(a)]
            r_tip = [.066, .028, .006][i]
            pt = lambda rr, y: [d[0]*rr*s, y*s, d[1]*rr*s]
            mid = pt(r, ym); tip = pt(r_tip, yt + (.008 if i == 0 else 0))
            if i < 1: k.append(rod(f"p{i}_{j}a", pt(.008, ym+.004), mid, th*s, c, round_=1))
            k.append(rod(f"p{i}_{j}b", mid if i < 1 else pt(.008, ym), tip, th*s*.92, c, round_=1))
    return turned(n, k, at, rot)


@piece("chrysanthemum")
def chrysanthemum():
    # life size: bush 52 cm wide, 46 cm high; heads 11-12 cm
    heads = [((-.11, .39, -.09), (14, -20, 0), .96), ((.08, .40, -.10), (14, 15, 0), .96), ((-.20, .29, .00), (28, -50, 0), .9), ((.20, .30, -.01), (28, 48, 0), .92),
             ((.00, .33, .03), (30, 0, 0), 1.05), ((-.10, .21, .13), (44, -22, 0), .96), ((.11, .21, .13), (42, 28, 0), .96)]
    fl, lf = [], []
    for i, (at, rot, s) in enumerate(heads[:3]+heads[4:]):
        at = (at[0], at[1]-.035, at[2])
        fl.append(mum(f"head{i}", at, rot, s*1.14, i))
        lf.append(stem(f"stem{i}", [(at[0]*.15, .02, at[2]*.15), (at[0]*.6, at[1]*.6, at[2]*.6-.01), (at[0], at[1]+.004, at[2]-.004)], .007, .007, m=1))
        for j, f in enumerate((.6,) if i in (2, 3) else ()):
            p = [at[0]*f*.95, at[1]*f, at[2]*f*.95]; yaw = math.degrees(math.atan2(at[0], at[2])) + (70 if (i+j) % 2 else -70)
            lf.append(lobed(f"sl{i}_{j}", p, yaw, 8, .10, [GREEN, G2][j]))
    for i in range(6):
        yaw = i*360/6 + 12; base = [.05*sn(yaw), .07 + .03*(i % 2), .05*cs(yaw)]
        lf.append(lobed(f"low{i}", base, yaw, 8 + 16*(i % 2), .21, [G2, "#56943a"][i % 2]))
        lf.append(rod(f"ls{i}", [0, .02, 0], base, .006, G2, round_=1))
    for i, yaw in enumerate((-30, 34, 100, -104)):
        base = [.07*sn(yaw), .18, .07*cs(yaw)]
        lf.append(lobed(f"high{i}", base, yaw, -4, .17, ["#4c8c36", GREEN][i % 2]))
        lf.append(rod(f"hs{i}", [0, .02, 0], base, .006, G2, round_=1))
    return done("Chrysanthemum bush: seven domed golden heads of long curving petals over deeply lobed leaves, on a patch of soil.",
                soil=mound(.19, .04, 7, 3), leaf=lf, flower=fl)


# ------------------------------------------------------------------ peony: bush 70 cm, ball-shaped ruffled blooms
def petal(n, az, r0, y, el, L, W, c, roll=0, notch=True):
    """Broad cupped petal, its edge notched into waves."""
    d = .34*L
    k = [ball("out", [0, 0, L/2], [W, d, L], c), ball("in", [0, d*.66, L*.52], [W*.80, d*.9, L*.80], c, mode="sub")]
    if notch: k.append(ball("n0", [0, 0, L*1.02], [W*.16, d*3, L*.17], c, mode="sub"))
    return rolled(n, k, [r0*sn(az), y, r0*cs(az)], az, el, roll)


def tri(n, base, yaw, el, L, c, q):
    """Three pointed leaflets on one stalk, each a single flat blade."""
    a = add(base, mul(way(yaw, el), L*.22))
    k = [rod("stalk", base, add(base, mul(way(yaw, el), L*.4)), .008, G2, round_=1)]
    for i, (dy, f) in enumerate(((0, 1), (42, .82), (-42, .82))):
        d = way(yaw+dy, el - abs(dy)*.15)
        k.append(ball(f"l{i}", add(a, mul(d, L*f*.48)), [L*f*.34, .026, L*f], c, rotate=[round(-(el - abs(dy)*.15), 2), yaw+dy, 40*sn(yaw)]))
    return grp(n, k)


def bloom(n, at, rot, s, seed):
    q = random.Random(seed)
    PALE, MID, DEEP = "#fbc0d4", "#f297b6", "#e47099"
    k = [ball("cup", [0, .020*s, 0], [.075*s, .060*s, .075*s], DEEP)]
    for i, (num, r0, y, el, L, W, c) in enumerate(((6, .012, .000, 30, .080, .088, MID), (5, .016, .012, 60, .074, .078, PALE), (4, .018, .026, 80, .062, .064, MID))):
        for j in range(num):
            az = j*360/num + i*31 + q.uniform(-8, 8)
            k.append(petal(f"p{i}_{j}", az, r0*s, y*s, el + q.uniform(-6, 6), L*s, W*s, c, q.uniform(-14, 14), i == 0))
    k.append(ball("core", [0, .048*s, 0], [.070*s, .058*s, .070*s], PALE))
    k += [ball(f"stamen{j}", [.012*s*sn(j*120), .078*s, .012*s*cs(j*120)], .016*s, "#f8c430") for j in range(3)]
    k.append(rod("eye", [0, .03*s, 0], [0, .072*s, 0], .009*s, "#f2b030", round_=1))
    return turned(n, k, at, rot)


@piece("peony")
def peony():
    # life size: bush 70 cm wide, 62 cm high; blooms 15-17 cm
    q = random.Random(5)
    heads = [((-.01, .48, -.09), (16, 0, 4), 1.08), ((-.24, .34, .02), (36, -40, 0), 1.0), ((.24, .32, .03), (38, 42, 0), 1.0), ((.02, .25, .16), (48, 4, 0), 1.14)]
    fl, lf = [], []
    for i, (at, rot, s) in enumerate(heads):
        fl.append(bloom(f"bloom{i}", at, rot, s*1.36, i))
        lf.append(stem(f"stem{i}", [(at[0]*.12, .02, at[2]*.12), (at[0]*.55, at[1]*.6, at[2]*.55-.01), (at[0], at[1]+.012, at[2]-.006)], .011, .010, m=1))
    bud = (.23, .50, -.08)
    lf.append(stem("bud_stem", [(.02, .02, -.02), (.13, .34, -.07), bud], .008, .007, m=1))
    fl += [ball("bud", [bud[0], bud[1]+.026, bud[2]], .064, "#ee7ca4"), ball("bud_wrap", [bud[0]+.006, bud[1]+.034, bud[2]+.008], [.048, .054, .048], "#fbb0ca")]
    lf += [spoon(f"sepal{i}", [bud[0], bud[1]-.006, bud[2]], i*120+20, 55, .052, .040, .018, GREEN) for i in range(3)]
    for i, (yaw, y, r, el) in enumerate(((0, .09, .09, 6), (58, .14, .08, 16), (118, .20, .06, 30), (178, .14, .08, 18), (238, .20, .06, 30), (300, .13, .09, 14))):
        base = [r*sn(yaw), y, r*cs(yaw)]
        lf.append(rod(f"ls{i}", [0, .02, 0], base, .009, G2, round_=1))
        lf.append(tri(f"leaf{i}", base, yaw, el, .22, ["#4e8c3a", "#5c9c42", "#437c34"][i % 3], q))
    return done("Peony bush: four big ball-shaped ruffled pink blooms with yellow stamens and a round closed bud, over dark green leaves of three pointed leaflets, on a patch of soil.",
                soil=mound(.22, .045, 4, 3), leaf=lf, flower=fl)


# ------------------------------------------------------------------ rhubarb: 95 cm wide, red stalks with big heart leaves
def heart_leaf(n, at, yaw, el, L, c, roll, seed):
    """Heart-shaped leaf from its stalk at z = 0 to a drooping tip at z = L, the edge in waves."""
    W = L*.86; t = .021
    def h(x, z):
        u = z/L
        return .10*L*abs(x/L)*1.4 - .10*L*(x/L)**2*4 - .34*L*max(u-.45, 0)**2*1.6 + .02*L
    half = [(.13, -.10), (.34, -.04), (.45, .20), (.42, .44), (.29, .68), (.13, .87)]
    rim = [(x, z) for x, z in half] + [(0, .99)] + [(-x, z) for x, z in reversed(half)]
    kids = []
    def disc(nm, x, z, dx, dz, lift=0, tilt=0, roll_=0, blend=.02):
        y = h(x*W, z*L) + lift
        slope = math.degrees(math.atan2(h(x*W, z*L+.01)-h(x*W, z*L-.01), .02)); side_ = math.degrees(math.atan2(h(x*W+.01, z*L)-h(x*W-.01, z*L), .02))
        return ball(nm, P(x*W, y, z*L), P(dx*L, t, dz*L), c, rotate=[round(-slope+tilt, 2), 0, round(side_+roll_, 2)], blend=blend)
    for i, (x, z) in enumerate(((.17, .18), (-.17, .18), (0, .34), (0, .58), (0, .80))):
        kids.append(disc(f"mid{i}", x, z, .46 if i < 4 else .28, .38 if i < 4 else .30))
    for i, (x, z) in enumerate(rim):
        w = 1 if i % 2 else -1
        kids.append(disc(f"rim{i}", x*.84, .05+(z-.05)*.91, .24, .23, w*.024*L, w*14, w*10*(1 if x > 0 else -1), .022))
    def vein(nm, pts, r0):
        q = [[x*W, h(x*W, z*L) + t*.56, z*L] for x, z in pts]
        return [rod(f"{nm}_{j}", a, b, r0*(1 - .18*j), "#e8b8a0", round_=1) for j, (a, b) in enumerate(zip(q, q[1:]))]
    kids += vein("main", [(0, -.01), (0, .30), (0, .60), (0, .86)], .0125)
    for sx in (1, -1):
        kids += vein(f"v1{sx}", [(0, .20), (sx*.33, .40)], .008)
        kids += vein(f"v2{sx}", [(0, .46), (sx*.23, .68)], .007)
    return rolled(n, kids, at, yaw, el, roll)


@piece("rhubarb")
def rhubarb():
    # life size: 95 cm wide, 65 cm high; red ribbed stalks 3.5 cm thick
    lf, stalks = [], []
    RED, RED2, RIB = "#d0324e", "#b42640", "#e4687a"
    leaves = [(-92, .24, .38, 34, .32, 30), (92, .24, .38, 32, .33, -30), (-44, .20, .29, 30, .33, 12), (44, .20, .27, 28, .33, -12), (0, .12, .24, 34, .29, 0),
              (-146, .14, .50, 56, .33, 14), (152, .13, .52, 58, .32, -14)]
    for i, (yaw, r, h, el, L, roll) in enumerate(leaves):
        v = way(yaw, 0); base = [v[0]*r*.8, h, v[2]*r*.8]
        foot = [v[0]*.03, .015, v[2]*.03]
        mid = [v[0]*(.03 + r*.28), h*.62, v[2]*(.03 + r*.28)]
        pts = [tuple(foot), tuple(mid), tuple(add(base, [0, -.004, 0]))]
        stalks.append(stem(f"stalk{i}", pts, .019, .012, RED if i % 2 else RED2, m=1))
        off = [v[0]*.012, .001, v[2]*.012]
        stalks.append(stem(f"rib{i}", [tuple(add(p, off)) for p in pts], .008, .005, RIB, m=1))
        lf.append(heart_leaf(f"leaf{i}", base, yaw, el, L*1.04, ["#56a03a", "#66ae44", "#4a9034"][i % 3], roll, i))
    stalks.append(ball("crown", [0, .028, 0], [.115, .058, .115], "#b84c5c"))
    return done("Rhubarb plant: thick red ribbed stalks fanning from a crown, each carrying a big heart-shaped leaf with a wavy edge and pale red veins, on a patch of soil.",
                soil=mound(.18, .042, 33, 3), leaf=lf, extra=[("Vegetable", "vegetable", stalks)])


run(__file__)
