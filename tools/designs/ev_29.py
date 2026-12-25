"""Nature and tales. python tools/designs/ev_29.py [id ...] [cNN]. Facing +Z, on y = 0. Also writes each type.json."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from ev_23 import *
from ev_19 import thing

def C(a): return math.radians(a)
def rz(n, kids, at, a, **k): return grp(n, kids, at=at, rotate=[0, 0, a], **k)
def convex(n, pts, d, c, **k):
    """Flat convex plate facing +z: a slab clipped by one half-plane cutter per edge (pts in any order round the outline)."""
    area = sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(pts, pts[1:]+pts[:1]))
    if area < 0: pts = pts[::-1]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    kids = [box("slab", [(min(xs)+max(xs))/2, (min(ys)+max(ys))/2, 0], [max(xs)-min(xs), max(ys)-min(ys), d], c)]
    for i, (a, b) in enumerate(zip(pts, pts[1:]+pts[:1])):
        ang = math.atan2(b[1]-a[1], b[0]-a[0]); ox, oy = math.sin(ang), -math.cos(ang)
        kids.append(box(f"e{i}", [(a[0]+b[0])/2+ox*4, (a[1]+b[1])/2+oy*4, 0], [8, 8, d+1], c, rotate=[0, 0, math.degrees(ang)], mode="sub"))
    return grp(n, kids, **k)

# ---------------------------------------------------------------- weather and sky
def snowball():
    w, w2 = "#f6faff", "#e2eefc"
    s = [ball("ball", [0, .10, 0], .20, w)]+[ball(f"lump{i}", [.075*math.sin(C(a))*math.cos(C(e)), .10+.075*math.sin(C(e)), .075*math.cos(C(a))*math.cos(C(e))], d, w if i % 2 else w2, blend=.012)
         for i, (a, e, d) in enumerate(((0, 30, .09), (70, -10, .08), (140, 40, .085), (210, 5, .09), (290, 35, .08), (30, -35, .07), (180, -30, .08), (0, 80, .08), (250, -30, .07), (100, 25, .07), (330, 0, .065)))]
    s.append(box("flat", [0, -.5, 0], [1, 1, 1], w, mode="sub"))
    return thing("snowball", ["snow ball"], "One packed round snowball, a little lumpy, flat where it rests.", ("Snow", "snow", s, .9), setting=("mountain",))
def snowflake():
    ice, ice2 = "#bfe8ff", "#e8f8ff"; y = .60
    arm = [box("spine", [0, .22, 0], [.065, .44, .07], ice), box("tip", [0, .45, 0], [.085, .085, .072], ice2, rotate=[0, 0, 45])]
    for j, (h, l) in enumerate(((.20, .17), (.32, .12))):
        arm += [box(f"br{j}", [math.sin(C(50))*l/2, h+math.cos(C(50))*l/2, 0], [.045, l, .055], ice2, rotate=[0, 0, -50], mirror="x")]
    s = [rz(f"arm{i}", arm, [0, y, 0], 60*i) for i in range(6)]+[cyl("hub", [0, y, 0], .12, .09, ice, axis="z"), cyl("boss", [0, y, 0], .06, .11, ice2, axis="z")]
    base = [cyl("foot", [0, .03, 0], .22, .06, "#8ea0b8", round=.2), cyl("post", [0, .10, 0], .035, .12, "#8ea0b8")]
    return thing("snowflake", ["snow flake", "ice crystal"], "Large standing snowflake ornament with six branched ice arms on a small stone foot.",
                 ("Ice", "ice", s, .15), ("Stone", "stone", base, .8), setting=("mountain",), scale=100)
def icicles():
    ice, sn = "#c4ecff", "#f7fbff"
    ledge = [box("ledge", [0, .80, 0], [1.20, .12, .26], sn, round=.4)]+[ball(f"drift{i}", [x, .84, 0], [w, .14, .26], sn, blend=.03) for i, (x, w) in enumerate(((-.40, .40), (-.02, .48), (.38, .40)))]
    s = []
    for i, (x, z, l, r) in enumerate(((-.52, .02, .34, .045), (-.40, -.04, .55, .060), (-.28, .05, .28, .038), (-.15, 0, .76, .070), (-.01, .04, .40, .048), (.12, -.04, .60, .060), (.24, .05, .30, .040), (.36, -.01, .50, .058), (.49, .03, .24, .040), (-.08, -.07, .30, .040))):
        s.append(lathe(f"drip{i}", [x, .76-l/2, z], [[.012, -l/2], [r*.45, -l*.12], [r*.62, l*.05], [r, l*.42], [r*1.1, l/2]], ice))
    return thing("icicles", ["icicle", "ice"], "Row of pointed clear-blue icicles of different lengths hanging from a snowy ledge.",
                 ("Ice", "ice", s, .08), ("Snow", "snow", ledge, .9), mount="ceiling", setting=("mountain",))
def lightning_bolt():
    y, y2 = "#ffd21e", "#ffef7a"
    a = [(-.06, 1.50), (.42, 1.50), (.08, .78), (-.38, .70)]; b = [(-.12, .94), (.42, .98), (-.30, .08)]
    s = [convex("upper", a, .16, y), convex("lower", b, .16, y),
         convex("glint", [(.02, 1.42), (.16, 1.42), (-.12, .84), (-.24, .82)], .18, y2)]
    cl = [ball(f"puff{i}", [x, yy, z], d, "#8c9cc0", blend=.03) for i, (x, yy, z, d) in enumerate(((-.30, .10, 0, .36), (-.54, .06, .02, .24), (-.04, .08, .04, .30), (.16, .06, -.02, .24), (-.28, .12, -.12, .26)))]
    cl.append(box("flat", [0, -.5, 0], [3, 1, 3], "#7c8cb0", mode="sub"))
    return thing("lightning_bolt", ["lightning", "thunderbolt", "flash"], "Big yellow zigzag lightning bolt standing with its tip in a small grey-blue cloud.",
                 ("Ceramic", "ceramic", s, .25), ("Ceramic_cloud", "ceramic", cl, .7))
def tornado():
    tones = ("#8f9bb0", "#aab5c8")
    s = []
    for i in range(11):
        t = i/10; r = .12+.72*t**1.3; y = .08+1.85*t; x, z = .16*math.sin(t*7.5), .12*math.cos(t*6)-.12
        s.append(grp(f"band{i}", [lathe("b", [0, 0, 0], [[r*.62, -.115], [r, -.02], [r*1.04, .05], [r*.80, .11]], tones[i % 2])], at=[x, y, z], rotate=[5*math.sin(i*1.9), 0, 6*math.cos(i*1.4)]))
    s.append(cyl("eye", [.16*math.sin(7.5), 2.06, .12*math.cos(6)-.12], .46, .3, "#5c667c", mode="sub"))
    at_ = lambda t, side: [.16*math.sin(t*7.5)+side*(.12+.72*t**1.3), .08+1.85*t, .12*math.cos(t*6)-.12]
    bits = [box(f"debris{i}", at_(t, side), [.20, .09, .11], c, rotate=[20*i, 30*i, 15*i]) for i, (t, side, c) in enumerate(((.1, 1, "#8a5c34"), (.3, -1, "#a8743c"), (.6, 1, "#8a5c34")))]
    dust = [ball(f"dust{i}", [.20*math.cos(C(a)), .07, .20*math.sin(C(a))-.0], [.28, .18, .28], "#c2ac88", blend=.02) for i, a in enumerate(range(0, 360, 60))]+[box("flat", [0, -.5, 0], [2, 1, 2], "#c2ac88", mode="sub")]
    return thing("tornado", ["twister", "whirlwind", "hurricane"], "Grey tornado funnel of stacked swirling bands, narrow at the dusty foot and wide at the top, with bits of wood whirled round.",
                 ("Ceramic", "ceramic", s, .7), ("Wood", "wood", bits, .9), ("Sand", "sand", dust, .95))
def planet():
    c, b1, b2, rg = "#e8a24a", "#c86a32", "#f6d79a", "#d9c48a"; y = .78
    body_ = [ball("globe", [0, y, 0], 1.0, c)]
    for i, (h, t, col) in enumerate(((.30, .09, b2), (.14, .07, b1), (-.12, .11, b2), (-.30, .08, b1), (.42, .06, b1))):
        body_.append(grp(f"band{i}", [ball("s", [0, 0, 0], 1.012, col), box("clip", [0, h, 0], [2, t, 2], col, mode="intersect")], at=[0, y, 0]))
    ringg = [grp("ring", [cyl("o", [0, 0, 0], .86, .045, rg), cyl("i", [0, 0, 0], .64, .2, rg, mode="sub"), grp("gap", [cyl("o", [0, 0, 0], .76, .2, b1), cyl("i", [0, 0, 0], .735, .3, b1, mode="sub")], mode="sub"),
                          *[box(f"spoke{i}", [.56*math.cos(C(a)), 0, .56*math.sin(C(a))], [.20, .045, .05], rg, rotate=[0, -a, 0]) for i, a in enumerate((0, 120, 240))]], at=[0, y, 0], rotate=[20, 0, -14])]
    base = [cyl("foot", [0, .035, 0], .30, .07, "#5a4a78", round=.2), cyl("post", [0, .18, 0], .045, .30, "#5a4a78")]
    return thing("planet", ["saturn", "space", "ringed planet"], "Orange striped planet with a wide tilted ring, on a small round stand.",
                 ("Ceramic", "ceramic", body_, .5), ("Ceramic_ring", "ceramic", ringg, .4), ("Metal", "steel", base, .4), setting=("laboratory", "home"))
def meteor():
    r0, r1, soil = "#6a5348", "#54423c", "#8a6a48"
    s = [ball("core", [0, .50, 0], [1.0, .88, .92], r0)]+[ball(f"knob{i}", [x, y, z], d, r1 if i % 2 else r0, blend=.06) for i, (x, y, z, d) in enumerate(((.32, .66, .10, .52), (-.34, .48, .14, .56), (.10, .34, -.34, .56), (-.12, .78, -.14, .46), (.28, .34, .28, .42)))]
    s += [ball(f"crater{i}", [x, y, z], d, "#d8702a" if i < 2 else "#3a2c28", mode="sub") for i, (x, y, z, d) in enumerate(((-.16, .72, .50, .34), (.50, .46, .36, .28), (.12, 1.07, -.02, .34), (-.60, .60, .08, .24), (.58, .84, -.12, .22), (.08, .34, .60, .22), (-.30, .92, .14, .16)))]
    rim = [grp("rim", [ball("o", [0, 0, 0], [1.66, .40, 1.56], soil), ball("i", [0, .16, 0], [1.10, .40, 1.02], "#6a4c34", mode="sub")], at=[0, .06, 0]), *[box(f"rubble{i}", [.82*math.cos(C(a)), .09, .76*math.sin(C(a))], [.18, .16, .16], soil, round=.2, rotate=[15, a, 20]) for i, a in enumerate((10, 80, 150, 215, 300))],
           box("flat", [0, -.5, 0], [3, 1, 3], soil, mode="sub")]
    return thing("meteor", ["meteorite", "asteroid", "space rock"], "Pitted brown space rock with round craters, lying in the little earth rim it punched into the ground.",
                 ("Stone", "basalt", s, .9), ("Soil", "soil", rim, .95), setting=("desert",))

# ---------------------------------------------------------------- plants
def mound(c="#7a5638", r=.12): return [ball("mound", [0, 0, 0], [2*r, r*.8, 2*r], c), box("flat", [0, -.5, 0], [2, 1, 2], c, mode="sub")]
def blade_(n, pts, c): return spl(n, pts, c, .004)
def branch():
    br, br2 = "#7a5232", "#96683e"
    w = [spl("main", [(-.72, .07, .0, .070), (-.30, .10, .05, .058), (.15, .09, -.03, .048), (.52, .14, .02, .036), (.74, .22, .08, .022)], br, 0)]
    for i, p in enumerate((((-.30, .10, .05), (-.12, .22, .30), (-.02, .36, .40)), ((.12, .09, -.03), (.28, .24, -.24), (.46, .34, -.36)), ((.40, .12, .0), (.48, .26, .22), (.56, .40, .28)))):
        w.append(spl(f"twig{i}", [(*p[0], .038), (*p[1], .026), (*p[2], .018)], br2, .01))
    w += [cyl("cut", [-.72, .07, 0], .074, .03, "#d8b47a", axis="x"), cyl("knot", [-.46, .14, .03], .030, .07, br2)]
    leaves = []
    for i, (x, y, z, a) in enumerate(((-.02, .37, .41, 30), (.47, .35, -.37, -40), (.57, .41, .29, 60), (.75, .23, .09, 10), (-.12, .23, .31, -70), (.29, .25, -.25, 80))):
        leaves.append(grp(f"leaf{i}", [ball("b", [.09, 0, 0], [.19, .035, .11], "#4f9a34" if i % 2 else "#6cb23c"), box("rib", [.085, .016, 0], [.17, .014, .016], "#a8d060")], at=[x, y, z], rotate=[0, a, 12]))
    return thing("branch", ["stick", "twig", "tree branch"], "Fallen tree branch with a sawn end, three side twigs and a few green leaves.", ("Wood", "wood", w, .95), ("Leaf", "leaf", leaves, .8), setting=("forest", "garden"))
def daisy():
    g, w, y = "#3f9a34", "#fbfaf4", "#ffc61e"
    stem = [spl("stem", [(0, .02, 0, .020), (.02, .22, -.02, .017), (0, .42, .0, .016)], g, 0)]
    lv = [ball(f"leaf{i}", [x, .07, z], [.20, .03, .08], g, rotate=[0, a, t]) for i, (x, z, a, t) in enumerate(((.09, .03, -20, 22), (-.09, .02, 200, 22), (0, -.09, 90, 22)))]
    head = [ball(f"petal{i}", [.12*math.cos(C(i*22.5)), .12*math.sin(C(i*22.5)), -.004*(i % 2)], [.15, .052, .028], w, rotate=[0, 0, i*22.5]) for i in range(16)]
    mid = [ball("eye", [0, 0, .015], [.13, .13, .075], y)]+[ball(f"seed{i}", [.032*math.cos(C(i*60)), .032*math.sin(C(i*60)), .048], .022, "#e89a10") for i in range(6)]
    tilt = dict(at=[0, .44, .02], rotate=[-32, 0, 0])
    return thing("daisy", ["flower", "daisies"], "Daisy: a ring of white petals round a fat yellow centre on a green stem with leaves, in a little soil mound.",
                 ("Flower", "flower", [grp("head", head, **tilt), grp("centre", mid, **tilt)], .6), ("Plant", "plant", stem+lv, .7), ("Soil", "soil", mound(), .95), scale=2)
def tulip():
    g, r, r2 = "#3f9a34", "#e8243c", "#c4122c"
    stem = [spl("stem", [(0, .02, 0, .020), (0, .25, .01, .018), (0, .44, 0, .019)], g, 0)]
    lv = [spl(f"leaf{i}", [(0, .03, 0, .022), (x*.6, .16, z*.6, .034), (x, .34+.03*i, z, .012)], "#55ac3e", .008) for i, (x, z) in enumerate(((.13, .04), (-.12, .03)))]
    cup = [grp("cup", [ball("o", [0, .52, 0], [.18, .21, .18], r2), box("top", [0, .66, 0], [.3, .16, .3], r2, mode="sub")])]
    cup += [grp(f"pet{i}", [spl("p", [(0, .44, .035, .035), (0, .53, .082, .048), (0, .63, .072, .016)], r if i % 2 else "#f4445a", .01)], rotate=[0, 60*i, 0]) for i in range(6)]
    return thing("tulip", ["flower", "tulips"], "Red tulip with a cup of pointed petals, a straight stem and two long leaves, in a little soil mound.",
                 ("Flower", "flower", cup, .5), ("Plant", "plant", stem+lv, .7), ("Soil", "soil", mound(), .95))
def lily():
    g, w, pk = "#3f9a34", "#fdf6f8", "#f272a8"
    stem = [spl("stem", [(0, .02, 0, .022), (.02, .30, -.02, .019), (0, .55, 0, .022)], g, 0)]
    lv = [spl(f"leaf{i}", [(0, h, 0, .012), (x*.6, h+.12, z*.6, .030), (x, h+.16, z, .010)], "#55ac3e", .008) for i, (h, x, z) in enumerate(((.06, .18, .03), (.14, -.18, .02), (.24, .04, -.16)))]
    pet = [grp(f"pet{i}", [spl("p", [(0, 0, .015, .025), (0, .09, .075, .048), (0, .16, .16, .040), (0, .165, .235, .012)], w, .0),
                           spl("mid", [(0, .03, .062, .016), (0, .10, .113, .020), (0, .175, .17, .014)], pk, .0)], rotate=[0, 60*i, 0]) for i in range(6)]
    st = [spl(f"stamen{i}", [(0, .02, 0, .012), (x, .22, z, .011)], "#d8e07a", 0) for i, (x, z) in enumerate(((.05, .05), (-.05, .03), (.0, -.05)))]+[ball(f"anther{i}", [x, .23, z], [.035, .035, .035], "#d86a1a") for i, (x, z) in enumerate(((.05, .05), (-.05, .03), (.0, -.05)))]
    at = dict(at=[0, .55, 0], rotate=[28, 0, 0])
    return thing("lily", ["flower", "lilies"], "White lily with six curved petals striped pink, long stamens and slender leaves, in a little soil mound.",
                 ("Flower", "flower", [grp("head", pet+st, **at)], .5), ("Plant", "plant", stem+lv, .7), ("Soil", "soil", mound(), .95))
def dandelion():
    g, y, w = "#4a9a34", "#ffd414", "#f8f8f2"
    stem = [spl("s1", [(0, .02, 0, .018), (-.07, .20, 0, .016), (-.14, .36, .01, .017)], "#8ab050", 0), spl("s2", [(0, .02, 0, .018), (.09, .24, 0, .016), (.14, .50, 0, .017)], "#8ab050", 0)]
    lv = []
    for i, a in enumerate((10, 85, 160, 250, 320)):
        lv.append(grp(f"leaf{i}", [ball("b", [.12, .035, 0], [.24, .028, .06], g), *[box(f"tooth{j}", [x, .035, 0], [.05, .022, .095], g, rotate=[0, 45, 0]) for j, x in enumerate((.09, .16))]], rotate=[0, a, 4]))
    fl_ = [ball("disc", [-.14, .38, .01], [.14, .08, .14], "#f0b000")]+[ball(f"ray{i}", [-.14+r*math.cos(C(a)), h, .01+r*math.sin(C(a))], [.085, .025, .032], y, rotate=[0, -a, 22]) for i, (r, a, h) in enumerate([(.082, k*30, .39) for k in range(12)]+[(.045, k*45+20, .42) for k in range(8)])]
    cx, cy = .14, .60
    puff = [ball("seedbed", [cx, cy, 0], .09, "#c8b890")]
    for i in range(36):
        u = 1-2*(i+.5)/36; a = i*137.5; q = math.sqrt(1-u*u); d = [q*math.cos(C(a)), u, q*math.sin(C(a))]; o = [cx+.115*d[0], cy+.115*d[1], .115*d[2]]
        puff += [rod(f"ray{i}", [cx, cy, 0], o, .007, "#d8d4c4"), ball(f"tuft{i}", o, .050, w)]
    return thing("dandelion", ["flower", "weed", "dandelion clock"], "Dandelion plant with one bright yellow flower and one round white seed head, jagged leaves flat on a soil mound.",
                 ("Flower", "flower", fl_, .6), ("Plant_seeds", "plant", puff, .9), ("Plant", "plant", stem+lv, .7), ("Soil", "soil", mound(r=.10), .95))
def clover():
    g, g2 = "#35a63a", "#8ad860"; y = .26
    leaf_ = [ball("lobe", [.040, .160, 0], [.108, .125, .034], g, rotate=[0, 0, -24], mirror="x"), convex("point", [(-.092, .145), (.092, .145), (0, .015)], .030, g, blend=.012), ball("root", [0, .05, 0], [.034, .11, .030], g),
             box("vein", [0, .085, .016], [.012, .12, .010], g2, round=.5)]
    head = [rz(f"leaf{i}", leaf_, [0, 0, 0], 45+90*i) for i in range(4)]+[ball("heart", [0, 0, 0], [.055, .055, .05], g2)]
    stem = [spl("stem", [(0, .02, .0, .020), (.05, .16, -.03, .017), (0, .36, -.022, .017)], "#4a9a34", 0)]
    return thing("clover", ["four leaf clover", "shamrock", "lucky clover"], "Lucky four-leaf clover: four heart-shaped leaves with pale markings on a curved stem, in a little soil mound.",
                 ("Leaf", "leaf", [grp("head", head, at=[0, .36, 0], rotate=[-20, 0, 0])], .7), ("Plant", "plant", stem, .7), ("Soil", "soil", mound(r=.11), .95), scale=6)
def wheat():
    s1, s2, s3 = "#e8bc48", "#d49c30", "#f4d470"
    st, ears = [], []
    for i in range(19):
        a = i*137.5; q = math.sqrt((i+.5)/19); cx, cz = math.cos(C(a))*q, math.sin(C(a))*q
        top = (cx*.34, .86-.10*q, cz*.26)
        st.append(spl(f"stalk{i}", [(cx*.24, .015, cz*.20, .016), (cx*.07, .40, cz*.06, .015), (*top, .014)], s1 if i % 2 else s2, 0))
        d = (cx*.34, .17-.05*q, cz*.24)
        ears.append(spl(f"ear{i}", [(*top, .016), (top[0]+d[0]*.25, top[1]+d[1]*.4, top[2]+d[2]*.25, .040), (top[0]+d[0]*.55, top[1]+d[1], top[2]+d[2]*.55, .012)], s3 if i % 3 else s1, 0))
    tie = [cyl("tie", [0, .40, 0], .11, .07, "#b0742a", round=.3), ball("knot", [0, .40, .11], .06, "#b0742a")]
    return thing("wheat", ["sheaf", "corn", "grain"], "Sheaf of golden wheat tied round the middle, stalks spread at the foot and full ears fanning out on top.", ("Straw", "straw", st+ears+tie, .85), setting=("farm",))
def hay_bale():
    s1, s2, rp = "#e0b84c", "#b88a2c", "#8a5a30"
    s = [box("bale", [0, .24, 0], [1.00, .48, .52], s1, round=.18)]
    for i in range(46):
        x, t = -.45+((i*.618) % 1)*.9, (i*.381) % 1
        face_ = i % 3
        p = [x, .06+t*.36, .26] if face_ == 0 else [x, .48, -.20+t*.40] if face_ == 1 else [x, .06+t*.36, -.26]
        s.append(box(f"straw{i}", p, [.15, .016, .028] if face_ == 1 else [.15, .022, .024], s2, mode="sub", rotate=[0, (i*47) % 50-25, 0] if face_ == 1 else [0, 0, (i*47) % 50-25]))
    s += [spl(f"wisp{i}", [(x, y, z, .016), (x+dx, y+dy, z+dz, .011)], "#f0d070", 0) for i, (x, y, z, dx, dy, dz) in enumerate(((.46, .30, .12, .14, .06, .03), (-.46, .14, -.10, -.14, .03, -.02), (.20, .46, .10, .07, .11, .02), (-.28, .46, -.12, -.09, .09, -.02), (.46, .10, -.14, .12, -.03, -.04), (-.46, .38, .14, -.12, .07, .03)))]
    ropes = [grp("band", [box("o", [.26, .24, 0], [.045, .50, .54], rp, round=.0), box("i", [.26, .24, 0], [.2, .455, .495], rp, mode="sub")], mirror="x")]
    return thing("hay_bale", ["hay", "straw bale", "haystack"], "Rectangular golden hay bale bound with two cords, loose straws poking out.", ("Straw", "straw", s, .95), ("Rope", "rope", ropes, .9), setting=("farm",))
def acorn():
    n, n2, cap, cap2 = "#c8842e", "#a86820", "#7a5630", "#5a3c20"
    nut = [lathe("nut", [0, .13, 0], [[.012, -.15], [.055, -.135], [.095, -.09], [.115, -.01], [.11, .05], [.085, .09]], n)]
    cp = [lathe("cap", [0, .235, 0], [[.116, -.045], [.132, -.022], [.115, .022], [.075, .052], [.02, .07]], cap)]
    cp += [ball(f"scale{j}_{i}", [r*math.cos(C(i*360/m+j*13)), y, r*math.sin(C(i*360/m+j*13))], .042, cap2 if j % 2 else "#8a6438") for j, (y, r, m) in enumerate(((.205, .118, 16), (.238, .116, 14), (.272, .086, 10), (.296, .045, 6))) for i in range(m)]
    cp.append(spl("stalk", [(0, .29, 0, .022), (.015, .34, 0, .016), (.05, .365, 0, .014)], cap2, 0))
    tip = lambda sh: [grp("lie", [grp("turn", sh, at=[0, -.13, 0])], at=[.03, .125, 0], rotate=[0, 0, 68])]
    return thing("acorn", ["nut", "oak nut"], "Acorn lying tipped on its side: smooth tan nut in a knobbly brown cup with a short stalk.", ("Fruit", "fruit", tip(nut), .35), ("Wood", "wood", tip(cp), .9), setting=("forest",), scale=10)
def coral():
    pk, og, pu = "#f4607a", "#ff9a3c", "#b060c8"
    def tree(n, x, z, h, c, seed):
        out = [spl(n+"t", [(x, .12, z, .075), (x*1.1, .12+h*.45, z*1.1, .055), (x*1.2, .12+h, z, .040)], c, 0)]
        for i, (t, a, l) in enumerate(((.25, 0, .55), (.40, 180, .55), (.62, 70 if seed else 30, .38), (.68, 215, .34))):
            a += seed*40; bx, by, bz = x*(1+.2*t), .12+h*t, z
            ex, ez = math.cos(C(a))*h*l*.6, math.sin(C(a))*h*l*.35
            out.append(spl(f"{n}b{i}", [(bx, by, bz, .048), (bx+ex*.8, by+h*l*.3, bz+ez*.8, .038), (bx+ex, by+h*l*.8, bz+ez, .032)], c, .01))
        return out
    s = tree("a", 0, -.08, .72, pk, 0)+tree("b", .32, .08, .48, og, 1)+tree("c", -.32, .10, .42, pu, 2)
    brain = [ball("brain", [.04, .15, .22], [.30, .24, .28], "#f0c83a")]+[box(f"groove{i}", [.04+x, .26, .24], [.022, .14, .34], "#b89018", mode="sub", rotate=[0, a, 0]) for i, (x, a) in enumerate(((-.08, 20), (.01, -15), (.09, 25)))]
    base = [ball("rock", [0, .04, 0], [1.02, .30, .70], "#8d8a82"), ball("rock2", [-.30, .05, .10], [.42, .24, .36], "#7a776f"), box("flat", [0, -.5, 0], [3, 1, 3], "#7a776f", mode="sub")]
    return thing("coral", ["coral reef", "reef"], "Clump of bright branching coral in pink, orange and purple with a yellow brain coral, on a rock.",
                 ("Limestone", "limestone", s+[grp("brain_g", brain)], .7), ("Stone", "stone", base, .9), setting=("harbour",))
def seaweed():
    greens = ("#2f8a3a", "#4caa3c", "#217a5a", "#6cb438")
    s = []
    for i, (x, z, h, ph) in enumerate(((0, 0, 1.15, 0), (.17, .06, .85, 2), (-.16, .05, .95, 4), (.08, -.11, .70, 1), (-.09, .13, .55, 3), (.26, -.05, .48, 5))):
        n = int(h/.085)
        s += [ball(f"f{i}_{j}", [x*(1+.6*j/n)+.065*math.sin(j*.85+ph), .10+h*j/n, z], [.14-.08*(j/n)**2, .17, .040], greens[i % 4], rotate=[0, 25*(i % 3)-25, -32*math.cos(j*.85+ph)], blend=.012) for j in range(n)]
    base = [ball("rock", [0, .04, 0], [.72, .22, .52], "#8d8a82"), box("flat", [0, -.5, 0], [2, 1, 2], "#7a776f", mode="sub")]
    return thing("seaweed", ["kelp", "algae", "sea plant"], "Tuft of tall wavy green seaweed fronds growing from a flat rock.", ("Seaweed", "seaweed", s, .6), ("Stone", "stone", base, .9), setting=("harbour",))

# ---------------------------------------------------------------- places
def sand_castle():
    s1, s2, dk = "#ecc97e", "#e0b866", "#a8823e"
    def tower(n, r, h, m):
        return [lathe(n, [0, h/2, 0], [[r*1.12, -h/2], [r, -h/2+.08], [r*.94, h/2]], s1), cyl(n+"rim", [0, h, 0], r*1.08, .07, s2),
                grp(n+"teeth", [box("t", [r*.88, h+.075, 0], [r*.36, .09, r*.45], s2)], repeat=rad(m, 0)) if False else grp(n+"teeth", [box(f"t{i}", [r*.86*math.cos(C(i*360/m)), h+.07, r*.86*math.sin(C(i*360/m))], [.075, .09, .075], s2, rotate=[0, -i*360/m, 0]) for i in range(m)])]
    s = [box("yard", [0, .06, 0], [1.36, .12, 1.24], s2, round=.15)]
    s += [box("wall_fb", [0, .24, .42], [.86, .30, .12], s1, mirror="z"), box("wall_lr", [.45, .24, 0], [.12, .30, .80], s1, mirror="x"),
          grp("merlons", [box("m", [x, .43, .42], [.09, .08, .12], s2, mirror="z") for x in (-.20, 0, .20)]+[box("n", [.45, .43, z], [.12, .08, .09], s2, mirror="x") for z in (-.20, 0, .20)])]
    for i, (x, z) in enumerate(((.45, .42), (-.45, .42), (.45, -.42), (-.45, -.42))):
        s.append(grp(f"corner{i}", tower("t", .15, .50, 6), at=[x, .08, z]))
    s += [grp("keep", tower("k", .23, .76, 8), at=[0, .08, -.06]), lathe("spire", [0, 1.02, -.06], [[.14, -.16], [.07, .0], [.02, .16]], s1),
          box("door", [0, .20, .48], [.16, .22, .08], dk, mode="sub"), cyl("arch", [0, .31, .48], .08, .08, dk, axis="z", mode="sub"),
          box("slit_keep", [0, .58, .17], [.07, .13, .07], dk, mode="sub"), box("slit", [.45, .40, .56], [.05, .11, .08], dk, mode="sub", mirror="x"),
          *[ball(f"pebble{i}", [x, .125, z], [.08, .05, .07], "#f8e8d0") for i, (x, z) in enumerate(((.20, .56), (-.28, .55), (.62, .20), (-.60, -.14)))]]
    flag = [cyl("pole", [0, 1.28, -.06], .020, .32, "#8a5c34")]
    cloth = [convex("flag", [(.01, 1.43), (.25, 1.36), (.01, 1.29)], .03, "#e8344a", at=[0, 0, -.06])]
    return thing("sand_castle", ["sandcastle", "beach castle"], "Sandcastle with a square wall, four crenellated corner towers, a tall middle keep, an arched gate and a little red flag.",
                 ("Sand", "sand", s, .95), ("Wood", "wood", flag, .8), ("Cloth", "cloth", cloth, .8), setting=("harbour",))
def cave():
    r0, r1, r2 = "#8d8880", "#7a756e", "#9c968a"
    lumps = [ball("dome", [0, .9, -.3], [4.2, 3.6, 3.2], r0)]+[ball(f"l{i}", [x, y, z], [w, h, d], (r1, r2, r0)[i % 3], blend=.15) for i, (x, y, z, w, h, d) in enumerate((
        (-1.6, .7, .4, 1.6, 2.0, 1.8), (1.65, .6, .3, 1.6, 1.8, 1.9), (-.9, 2.2, -.2, 1.8, 1.2, 1.7), (.8, 2.3, -.5, 1.7, 1.3, 1.8), (.1, 2.5, .3, 1.5, .9, 1.4), (-1.4, .5, -1.3, 1.7, 1.5, 1.4), (1.3, .7, -1.4, 1.8, 1.8, 1.4), (-1.15, 1.5, .85, 1.0, 1.1, .9), (1.2, 1.55, .8, 1.0, 1.0, .9)))]
    cuts = [ball("hollow", [0, .55, -.35], [2.9, 3.0, 2.4], "#4e4844", mode="sub"), cyl("mouth", [0, .9, 1.2], .90, 2.6, "#5c564e", axis="z", mode="sub"), box("mouth_low", [0, .45, 1.2], [1.8, .9, 2.6], "#5c564e", mode="sub"),
            box("ground", [0, -1.5, 0], [8, 3, 8], "#6a645a", mode="sub")]
    floor_ = [ball("floor", [0, -.02, -.1], [3.6, .18, 3.0], "#8a7458"), box("flat", [0, -.55, 0], [6, 1, 6], "#8a7458", mode="sub")]
    rocks = [ball(f"boulder{i}", [x, y, z], [d, d*.75, d], r1) for i, (x, y, z, d) in enumerate(((1.75, .2, 1.5, .6), (-1.8, .18, 1.35, .5), (-1.35, .1, 1.7, .3)))]
    stal = [lathe(f"stal{i}", [x, 2.05-l/2+.05, z], [[.03, -l/2], [.09, 0], [.17, l/2]], r2) for i, (x, z, l) in enumerate(((-.45, -.5, .55), (.35, -.8, .42), (.55, -.15, .32)))]
    return thing("cave", ["cavern", "grotto", "bear cave"], "Small rounded rock cave with a wide arched mouth one can walk into, a few stone teeth on the roof and boulders outside.",
                 ("Stone", "granite", lumps+cuts+rocks+stal, .95), ("Soil", "soil", floor_, .95), setting=("forest", "mountain"))

# ---------------------------------------------------------------- tale figures
def giant():
    skin, shirt, pants, hc = "#e8ac7c", "#c85a34", "#5a6a48", "#8a4a20"
    m, sk, tp, lg, shoes = person(4.5, 1.05, skin, shirt, pants, "#6a4428", hw=.62)
    H, hip, w, sy, hy, r = (m[k] for k in ("H", "hip", "w", "sy", "hy", "r"))
    sk, tp = noarms(sk, tp)
    a1, h1 = arm("arm_r", (.55, sy-.18, 0), (1.10, 2.95, .25), .21, shirt, skin, .19)
    a2, h2 = arm("arm_l", (-.55, sy-.18, 0), (-.88, 1.95, .12), .21, shirt, skin, .19)
    sk += [h1, h2, ball("beard", [0, hy-.80*r, .55*r], [1.6*r, 1.0*r, .8*r], hc), ball("moustache", [.24*r, hy-.34*r, .97*r], [.55*r, .22*r, .25*r], hc, rotate=[0, 0, -15], mirror="x")]
    tp += a1+a2+[waist(m, pants), belt(m, hip+.065*H, "#4a2c1a"), box("buckle", [0, hip+.065*H, .70*w], [.26, .2, .08], "#ffc62b"), box("patch", [.22, hip+.75, .68*w], [.26, .26, .09], "#e8b848", rotate=[0, 0, 14])]
    club = [rod("trunk", (1.12, 2.55, .27), (1.06, 3.95, .30), .10, "#8a5a2c"), ball("head", [1.05, 4.02, .30], [.46, .62, .46], "#8a5a2c"), *[ball(f"knot{i}", [1.05+x, 4.02+y, .30+z], .16, "#6e4420") for i, (x, y, z) in enumerate(((.20, .1, .05), (-.18, -.1, .1), (0, .2, .18)))]]
    return fig(None, ["giant"], "Painted friendly giant: huge and broad with a ginger beard, patched orange shirt, green trousers and a walking club.",
               [("Ceramic", sk+[shoes]), ("Ceramic_hair", hair(hy, r, hc, fringe=True)), ("Ceramic_shirt", tp), ("Ceramic_trousers", lg), ("Ceramic_club", club)], depicts="giant")
def dwarf():
    skin, tunic, pants, beard_, iron, wood = "#eab088", "#8a2f3a", "#4a4050", "#c8641e", "#9aa4b0", "#8a5a2c"
    m, sk, tp, lg, shoes = person(1.12, .46, skin, tunic, pants, "#4a3020", hw=.22)
    H, hip, w, sy, hy, r = (m[k] for k in ("H", "hip", "w", "sy", "hy", "r"))
    sk, tp = noarms(sk, tp); sk = [x for x in sk if not x["name"].startswith("smile")]
    a1, h1 = arm("arm_r", (.21, sy-.03, 0), (.40, .50, .10), .075, tunic, skin, .065)
    a2, h2 = arm("arm_l", (-.21, sy-.03, 0), (-.36, .36, .10), .075, tunic, skin, .065)
    sk += [h1, h2, ball("bignose", [0, hy-.18*r, 1.05*r], .40*r, "#e09078")]
    br = [ball("beard", [0, hy-.90*r, .62*r], [1.7*r, 1.3*r, .85*r], beard_), lathe("beard_tip", [0, hy-1.95*r, .72*r], [[.012, -.12], [.06, -.04], [.11, .05], [.10, .11]], beard_),
          ball("moustache", [.30*r, hy-.36*r, .99*r], [.62*r, .26*r, .28*r], beard_, rotate=[0, 0, -20], mirror="x"), grp("braid", [ball("b", [.55*r, hy-1.25*r, .72*r], [.34*r, .60*r, .34*r], beard_), cyl("tie", [.57*r, hy-1.55*r, .72*r], .12*r, .10*r, "#ffc62b")], mirror="x"),
          ball("back", [0, hy-.4*r, -.5*r], [2.15*r, 1.6*r, 1.3*r], beard_), box("brow", [.34*r, hy+.22*r, .93*r], [.36*r, .11*r, .12*r], beard_, mirror="x", round=.4)]
    helm = [grp("cap", [ball("d", [0, hy+.25*r, 0], [2.24*r, 1.9*r, 2.24*r], iron), box("cut", [0, hy+.34*r-.5, 0], [1, 1, 1], iron, mode="sub")]), ring("rim", hy+.30*r, hy+.52*r, 1.18*r, .9*r, "#c89a30"), ball("knob", [0, hy+1.23*r, 0], .30*r, "#c89a30")]
    pick = [rod("shaft", (.41, .03, .12), (.40, .86, .11), .028, wood), spl("head", [(.40-.21, .72, .11, .020), (.40-.10, .82, .11, .038), (.40, .85, .11, .048), (.40+.10, .82, .11, .038), (.40+.21, .72, .11, .020)], iron, 0), box("eye", [.40, .85, .11], [.09, .09, .09], iron)]
    tp += a1+a2+[lathe("skirt", [0, hip+.02, 0], [[.26, -.12], [.24, .0], [.21, .10]], tunic), ring("belt", hip+.04, hip+.11, .255, .15, "#3a2a1a"), box("buckle", [0, hip+.075, .255], [.10, .09, .04], "#ffc62b")]
    return fig(None, ["dwarf"], "Painted dwarf miner: short and stout with a big ginger braided beard, round iron helmet, red tunic and a pickaxe.",
               [("Ceramic", sk+[shoes]), ("Ceramic_beard", br), ("Ceramic_helmet", helm), ("Ceramic_tunic", tp), ("Ceramic_trousers", lg), ("Ceramic_pick", pick)], depicts="dwarf")
def elf():
    skin, top, pants, hc, gold = "#c88a5c", "#d8782a", "#5a4a80", "#3a2418", "#ffc62b"
    m, sk, tp, lg, shoes = person(1.30, .42, skin, top, pants, "#2f8a80", hw=.15)
    H, hip, w, sy, hy, r = (m[k] for k in ("H", "hip", "w", "sy", "hy", "r"))
    sk, tp = noarms(sk, tp); sk = [x for x in sk if x["name"] != "ear"]
    a1, h1 = arm("arm_r", (.13, sy-.03, 0), (.33, .80, .10), .044, top, skin, .042)
    a2, h2 = arm("arm_l", (-.13, sy-.03, 0), (-.24, .48, .06), .044, top, skin, .042)
    sk += [h1, h2, spl("ear", [(.93*r, hy-.12*r, 0, .24*r), (1.35*r, hy+.12*r, -.02, .16*r), (1.80*r, hy+.55*r, -.05, .05*r)], skin, .0, mirror="x")]
    hr = hair(hy, r, hc)+[ball("back", [0, hy-.3*r, -.55*r], [2.1*r, 1.8*r, 1.15*r], hc), ball("tail", [0, hy-1.25*r, -1.0*r], [.8*r, 1.5*r, .65*r], hc, rotate=[18, 0, 0])]
    crown_ = [ring("band", hy+.50*r, hy+.64*r, 1.10*r, .85*r, gold)]+[ball(f"lf{i}", [1.08*r*math.sin(C(a)), hy+.68*r, 1.08*r*math.cos(C(a))-.05*r], [.34*r, .18*r, .10*r], "#4caa3c", rotate=[0, a, 30]) for i, a in enumerate((-60, -30, 0, 30, 60))]
    leaf_ = [rod("stalk", (.33, .80, .12), (.36, .97, .14), .016, "#4a8a2a"), ball("blade", [.38, 1.06, .14], [.17, .24, .04], "#4caa3c", rotate=[0, 0, -18]), box("vein", [.378, 1.055, .16], [.016, .20, .014], "#a8d860", rotate=[0, 0, -18])]
    tp += a1+a2+[lathe("skirt", [0, hip, 0], [[.21, -.14], [.18, -.02], [.14, .08]], top), grp("points", [box("p", [0, 0, .2], [.09, .09, .12], top, rotate=[0, 0, 45], mode="sub")], mode="sub", at=[0, hip-.14, 0], repeat=rad(9, .0)),
                 ring("belt", hip+.04, hip+.10, .165, .10, "#5a3a20"), ball("clasp", [0, sy-.05, .70*w], .06, gold)]
    return fig(None, ["elf"], "Painted elf: long pointed ears, dark hair with a golden leaf circlet, orange leaf-hem tunic, holding a big green leaf.",
               [("Ceramic", sk+[shoes]), ("Ceramic_hair", hr), ("Ceramic_crown", crown_), ("Ceramic_tunic", tp), ("Ceramic_trousers", lg), ("Ceramic_leaf", leaf_)], depicts="elf")
def fairy():
    skin, dress, hc, wg, wg2, gold = "#8d5636", "#b860d8", "#24181c", "#aee8f8", "#ff9ed0", "#ffd23c"
    m, sk, tp, _, shoes = person(1.25, .42, skin, dress, None, "#e8489a", hw=.13)
    H, hip, w, sy, hy, r, lx = (m[k] for k in ("H", "hip", "w", "sy", "hy", "r", "lx"))
    sk, tp = noarms(sk, tp)
    a1, h1 = arm("arm_r", (.11, sy-.03, 0), (.34, .80, .12), .038, skin, skin, .040)
    a2, h2 = arm("arm_l", (-.11, sy-.03, 0), (-.28, .52, .08), .038, skin, skin, .040)
    sk += a1+a2+[h1, h2, grp("leg", [rod("l", (lx, .04, 0), (lx, hip+.02, 0), .045, skin)], mirror="x")]
    hr = hair(hy, r, hc)+[ball("puff", [.95*r, hy+.80*r, -.15*r], .95*r, hc, mirror="x"), ball("bow", [.72*r, hy+.62*r, .35*r], [.34*r, .34*r, .30*r], gold, mirror="x")]
    wings = [grp("upper", [ball("o", [.27, .17, 0], [.62, .34, .040], wg, rotate=[0, 0, 36]), ball("i", [.30, .19, .0], [.36, .16, .052], wg2, rotate=[0, 0, 36])], at=[0, sy-.10, -.13], mirror="x"),
             grp("lower", [ball("o", [.20, -.12, 0], [.42, .24, .040], wg2, rotate=[0, 0, -34]), ball("i", [.22, -.13, 0], [.22, .11, .052], wg, rotate=[0, 0, -34])], at=[0, sy-.14, -.13], mirror="x"),
             box("root", [0, sy-.13, -.11], [.10, .14, .08], wg, round=.4)]
    wand = [rod("stick", (.34, .72, .13), (.42, 1.10, .15), .016, "#f4f4ee"), convex("s1", [(0, .10), (.087, -.05), (-.087, -.05)], .04, gold, at=[.425, 1.14, .155]), convex("s2", [(0, -.10), (.087, .05), (-.087, .05)], .04, gold, at=[.425, 1.14, .155])]
    tp += [lathe("skirt", [0, hip-.02, 0], [[.27, -.17], [.21, -.06], [.12, .09], [.10, .14]], dress), grp("points", [box("p", [0, 0, .27], [.10, .10, .2], dress, rotate=[0, 0, 45], mode="sub")], mode="sub", at=[0, hip-.20, 0], repeat=rad(10, 0)),
           ring("sash", hip+.07, hip+.12, .135, .07, gold)]
    return fig(None, ["fairy", "pixie"], "Painted fairy: two pairs of blue and pink wings, black hair in two round puffs, violet petal dress and a star wand.",
               [("Ceramic", sk+[shoes]), ("Ceramic_hair", hr), ("Ceramic_dress", tp), ("Ceramic_wings", wings), ("Ceramic_wand", wand)], depicts="fairy")
def troll():
    skin, skin2, vest, moss, pants = "#8aa08c", "#74887a", "#8a6238", "#5e8a2c", "#6a5040"
    m, sk, tp, lg, shoes = person(1.75, .72, skin, vest, pants, skin2, hw=.34)
    H, hip, w, sy, hy, r, lx = (m[k] for k in ("H", "hip", "w", "sy", "hy", "r", "lx"))
    sk, tp = noarms(sk, tp); sk = [x for x in sk if x["name"] not in ("ear", "nose", "cheek")]
    a1, h1 = arm("arm_r", (.32, sy-.06, 0), (.56, .48, .16), .11, skin, skin, .125)
    a2, h2 = arm("arm_l", (-.32, sy-.06, 0), (-.56, .48, .16), .11, skin, skin, .125)
    sk += a1+a2+[h1, h2, ball("bignose", [0, hy-.20*r, 1.04*r], [.48*r, .55*r, .55*r], skin2), spl("ear", [(.92*r, hy, 0, .26*r), (1.45*r, hy+.18*r, -.02, .20*r), (1.75*r, hy+.45*r, -.04, .06*r)], skin, .0, mirror="x"),
                 box("tooth", [.20*r, hy-.40*r, .93*r], [.11*r, .17*r, .09*r], WHITE, mirror="x", round=.3),
                 ball("foot", [lx, .07, .10], [.26, .16, .38], skin2, mirror="x"), *[ball(f"toe{i}", [lx+dx, .06, .28], .09, skin2, mirror="x") for i, dx in enumerate((-.075, 0, .075))]]
    hr = [ball(f"moss{i}", [x*r, hy+y*r, z*r], [d*r, d*r*.62, d*r], moss if i % 2 else "#78a434") for i, (x, y, z, d) in enumerate(((0, .96, .05, .9), (.52, .80, .15, .65), (-.52, .80, .1, .65), (0, .82, -.55, .85), (.6, .55, -.45, .7), (-.6, .55, -.45, .7), (0, .86, .50, .55)))]
    hr += [rod("shroomstem", (.45*r, hy+.9*r, 0), (.55*r, hy+1.35*r, 0), .022, "#f4ecd8"), ball("shroom", [.56*r, hy+1.38*r, 0], [.17, .10, .17], "#e0442c")]
    tp += [box("front", [0, hip+.22, .66*w], [.14, .5, .05], skin, round=.4), belt(m, hip+.06, "#c8a058")]
    return fig(None, ["troll", "ogre"], "Painted friendly troll: grey-green, big nose and pointed ears, two little teeth, mossy hair with a toadstool, brown vest and big bare feet.",
               [("Ceramic", sk), ("Ceramic_hair", hr), ("Ceramic_vest", tp), ("Ceramic_trousers", lg)], depicts="troll")
def devil():
    skin, red, dk, horn_ = "#f0c09a", "#e0242c", "#a8121c", "#ffd23c"
    m, sk, tp, lg, shoes = person(1.20, .46, skin, red, red, dk, hw=.16)
    H, hip, w, sy, hy, r = (m[k] for k in ("H", "hip", "w", "sy", "hy", "r"))
    sk, tp = noarms(sk, tp); sk = [x for x in sk if x["name"] != "ear"]
    a1, h1 = arm("arm_r", (.14, sy-.03, 0), (.36, .52, .10), .055, red, skin, .050)
    a2, h2 = arm("arm_l", (-.14, sy-.03, 0), (-.30, .38, .06), .055, red, skin, .050)
    hood = [grp("hood", [ball("o", [0, hy+.03*r, -.04*r], [2.30*r, 2.24*r, 2.24*r], red), ball("face", [0, hy-.08*r, .82*r], [1.78*r, 1.84*r, 1.45*r], red, mode="sub")]),
            spl("horns", [(.55*r, hy+.90*r, 0, .24*r), (.85*r, hy+1.30*r, 0, .16*r), (.86*r, hy+1.65*r, .02, .05*r)], horn_, 0, mirror="x")]
    tail = [spl("tail", [(0, hip, -.10, .032), (.20, .20, -.30, .028), (.42, .30, -.24, .026), (.48, .55, -.16, .024)], dk, 0), convex("arrow", [(0, .11), (.09, -.04), (-.09, -.04)], .045, dk, at=[.48, .60, -.16])]
    fork = [rod("shaft", (.37, .03, .12), (.36, 1.02, .11), .022, "#3a2a30"), box("cross", [.36, 1.02, .11], [.22, .045, .045], horn_), grp("tines", [box("t", [x, 1.11, .11], [.035, .17, .035], horn_) for x in (.27, .36, .45)])]
    tp += a1+a2+[waist(m, red), ball("button", [0, sy-.10, .70*w], .05, horn_), ball("button2", [0, sy-.22, .70*w], .05, horn_)]
    return fig(None, ["devil", "imp"], "Painted cute little devil: a child in a red costume suit with a hood with yellow horns, an arrow tail and a toy pitchfork.",
               [("Ceramic", sk+[h1, h2]), ("Ceramic_suit", tp+lg+[shoes]+tail), ("Ceramic_hood", hood), ("Ceramic_fork", fork)], depicts="devil")
def vampire():
    skin, black, red, white = "#d8dcea", "#282434", "#c8202c", "#f6f4ee"
    m, sk, tp, lg, shoes = person(1.70, .44, skin, black, black, "#18141c", hw=.17)
    H, hip, w, sy, hy, r = (m[k] for k in ("H", "hip", "w", "sy", "hy", "r"))
    sk, tp = noarms(sk, tp); sk = [x for x in sk if x["name"] != "cheek"]
    a1, h1 = arm("arm_r", (.15, sy-.04, 0), (.38, 1.02, .16), .056, black, skin, .052)
    a2, h2 = arm("arm_l", (-.15, sy-.04, 0), (-.32, .72, .08), .056, black, skin, .052)
    sk += [h1, h2, box("fang", [.13*r, hy-.50*r, .90*r], [.09*r, .17*r, .09*r], "#ffffff", mirror="x", round=.3), spl("ear", [(.93*r, hy-.05*r, 0, .18*r), (1.20*r, hy+.30*r, -.02, .05*r)], skin, .0, mirror="x")]
    hr = hair(hy, r, "#1c1620", fringe=False)+[ball("peak", [0, hy+.74*r, .70*r], [.55*r, .55*r, .50*r], "#1c1620"), ball("sweep", [0, hy+.80*r, .05*r], [1.8*r, .85*r, 1.8*r], "#1c1620")]
    cape = [grp("cape", [lathe("o", [0, .78, -.02], [[.52, -.66], [.40, -.20], [.27, .30], [.20, .52]], black), lathe("i", [0, .76, -.02], [[.485, -.70], [.365, -.20], [.235, .30], [.165, .52]], red, mode="sub"),
                          box("open", [0, .78, .36], [1.4, 1.6, .70], red, mode="sub")]),
            grp("collar", [convex("c", [(.04, -.02), (.30, .02), (.34, .30), (.10, .12)], .05, red)], at=[0, sy-.02, -.09], mirror="x"), box("yoke", [0, sy-.01, -.10], [.34, .08, .08], black, round=.3)]
    tp += a1+a2+[box("shirt", [0, sy-.17, .66*w], [.13, .28, .05], white, round=.2), box("bow", [.045, sy-.035, .72*w], [.075, .055, .045], red, mirror="x", rotate=[0, 0, 18]), ball("knot", [0, sy-.035, .74*w], .045, red), ball("medal", [0, sy-.16, .70*w+.02], .055, "#ffc62b")]
    return fig(None, ["vampire", "dracula"], "Painted friendly vampire: pale with slicked black hair and two little fangs, black suit, red bow tie and a black cape lined red.",
               [("Ceramic", sk), ("Ceramic_hair", hr), ("Ceramic_suit", tp+lg+[shoes]), ("Ceramic_cape", cape)], depicts="vampire")
def mummy():
    b, b2, dk = "#e8dcbc", "#cbbb94", "#2c2430"; H = 1.65; hy, r = 1.40, .25
    body_ = [ball("head", [0, hy, 0], 2*r, b), lathe("torso", [0, .90, 0], [[.17, -.30], [.21, -.05], [.23, .18], [.10, .30]], b),
             grp("leg", [rod("l", (.10, .06, 0), (.10, .65, 0), .085, b), ball("foot", [.11, .07, .05], [.19, .14, .28], b)], mirror="x"),
             grp("arm", [rod("a", (.21, 1.06, 0), (.19, 1.00, .50), .068, b), ball("sh", [.21, 1.06, 0], .15, b), ball("hand", [.19, 1.00, .53], .15, b)], mirror="x")]
    wraps = [box(f"w{i}", [0, y, 0], [1.2, .016, 1.6], b2, mode="sub", rotate=[0, 0, a]) for i, (y, a) in enumerate(((.20, 8), (.31, -10), (.43, 6), (.54, -7), (.66, 12), (.77, -9), (.87, 7), (.97, -13), (1.11, 8), (1.52, -11), (1.60, 9)))]
    wraps += [box(f"armwrap{i}", [.20, 1.02, z], [.20, .24, .015], b2, mode="sub", rotate=[0, a, 0], mirror="x") for i, (z, a) in enumerate(((.16, 20), (.28, -18), (.40, 15)))]
    mask = [box("slot", [0, hy+.03, .25], [.36, .13, .12], dk, mode="sub", rotate=[0, 0, -5])]
    eyes_ = [ball("back", [0, hy+.03, .13], [.36, .13, .14], dk), ball("eye", [.085, hy+.035, .195], .095, WHITE, mirror="x"), ball("pupil", [.08, hy+.035, .238], .045, INK, mirror="x")]
    loose = [spl("strip", [(.21, .98, .42, .030), (.24, .84, .44, .028), (.21, .72, .40, .022)], b2, 0), spl("strip2", [(-.23, hy+.02, -.05, .030), (-.33, hy-.12, -.04, .028), (-.31, hy-.28, .0, .022)], b2, 0)]
    return fig(None, ["mummy"], "Painted friendly mummy wrapped in cream bandages with big eyes peeping out, arms held forward and two loose ends.",
               [("Ceramic", body_+wraps+mask+loose), ("Ceramic_eyes", eyes_)], depicts="mummy")
def genie():
    skin, vest, sash, br, hat_, sw, gold = "#e8925c", "#7a3fb8", "#e83c6a", "#d8a22c", "#f4f0e8", "#f0609a", "#ffc62b"
    lamp = [lathe("foot", [0, .06, 0], [[.20, -.06], [.17, -.03], [.07, .02], [.08, .06]], br), ball("pot", [0, .22, 0], [.62, .28, .42], br), lathe("lid", [0, .375, 0], [[.14, -.035], [.10, .01], [.03, .04]], br), ball("knob", [0, .43, 0], .07, br),
            spl("spout", [(.24, .22, 0, .085), (.42, .26, 0, .055), (.54, .38, 0, .040)], br, .02), spl("handle", [(-.26, .26, 0, .035), (-.46, .34, 0, .033), (-.46, .16, 0, .033), (-.26, .16, 0, .035)], br, .0)]
    swirl = [spl("tail", [(.54, .38, 0, .038), (.58, .56, .02, .060), (.36, .66, .06, .070), (.10, .66, .02, .095), (0, .80, 0, .125), (0, .96, 0, .145)], sw, .0)]
    hy, r = 1.50, .22
    sk = [lathe("torso", [0, 1.13, 0], [[.15, -.18], [.17, -.05], [.24, .12], [.10, .20]], skin), rod("neck", (0, 1.28, 0), (0, 1.36, 0), .07, skin), ball("head", [0, hy, 0], 2*r, skin), *face(hy, r, skin),
          ball("ear", [r*.97, hy-.04, 0], [.05, .08, .06], skin, mirror="x"), grp("arm", [rod("up", (.22, 1.22, 0), (.37, 1.02, .04), .065, skin), ball("elbow", [.37, 1.02, .04], .13, skin), ball("sh", [.21, 1.22, 0], .16, skin)], mirror="x"),
          rod("fore_r", (.37, 1.02, .04), (-.12, 1.10, .24), .055, skin), rod("fore_l", (-.37, 1.02, .04), (.12, 1.02, .24), .055, skin), ball("hand_r", [-.14, 1.11, .23], .12, skin), ball("hand_l", [.14, 1.01, .23], .12, skin),
          ball("beard", [0, hy-.90*r, .70*r], [.55*r, .75*r, .45*r], "#2a2028"), ball("moustache", [.24*r, hy-.32*r, .98*r], [.50*r, .16*r, .22*r], "#2a2028", rotate=[0, 0, 14], mirror="x")]
    cl = [grp("vest", [lathe("v", [0, 1.14, 0], [[.19, -.13], [.21, -.04], [.265, .12], [.14, .20]], vest), box("open", [0, 1.14, .24], [.18, .5, .34], vest, mode="sub"), lathe("in", [0, 1.14, 0], [[.14, -.2], [.16, -.05], [.22, .1], [.08, .22]], vest, mode="sub")]),
          ring("sash", .93, 1.01, .175, .10, sash), ring("cuff", 0, .07, .075, .04, gold, at=[.0, -5, 0])]
    cl.pop()
    turban = [ball("wrap", [0, hy+.82*r, -.05*r], [2.35*r, 1.35*r, 2.30*r], hat_), ball("top", [0, hy+1.30*r, -.05*r], [1.3*r, 1.0*r, 1.3*r], hat_), box("fold", [0, hy+.90*r, .0], [.8, .018, .8], "#c8c0b0", mode="sub", rotate=[0, 0, 16]), box("fold2", [0, hy+.90*r, 0], [.8, .018, .8], "#c8c0b0", mode="sub", rotate=[0, 0, -16]),
              ball("jewel", [0, hy+.88*r, 1.10*r], [.36*r, .46*r, .26*r], "#2ac8a0"), ball("earring", [r*1.0, hy-.30*r, 0], .06, gold, mirror="x")]
    return fig(None, ["genie", "lamp", "djinn"], "Painted genie rising from a brass lamp on a pink swirl: arms folded, white turban with a green jewel, purple vest and a big smile.",
               [("Metal", "brass", lamp), ("Ceramic_swirl", swirl), ("Ceramic", sk), ("Ceramic_clothes", cl), ("Ceramic_turban", turban)], depicts="genie")

# id: (pack folder, largest real dimension)
N, D = "everyday/props/nature", "everyday/props/decor"
TABLE = dict(snowball=(N, .2), snowflake=(N, 1.05), icicles=(N, 1.2), lightning_bolt=(N, 1.5), tornado=(N, 2.1), planet=(N, 1.7), meteor=(N, 1.7),
             branch=(N, 1.6), daisy=(N, .55), tulip=(N, .62), lily=(N, .75), dandelion=(N, .72), clover=(N, .5), wheat=(N, 1.05), hay_bale=(N, 1.2), acorn=(N, .37), coral=(N, 1.05), seaweed=(N, 1.25),
             sand_castle=(N, 1.45), cave=(N, 5.0), giant_figure=(D, 4.5), dwarf_figure=(D, 1.25), elf_figure=(D, 1.35), fairy_figure=(D, 1.3), troll_figure=(D, 2.0), devil_figure=(D, 1.35), vampire_figure=(D, 1.75), mummy_figure=(D, 1.65), genie_figure=(D, 1.85))
TYPES = {n: globals()[n.removesuffix("_figure")] for n in TABLE}
if __name__ == "__main__":
    for t in [a for a in sys.argv[1:] if a in TYPES] or list(TYPES):
        pack, dim = TABLE[t]; d = ROOT/pack/t/"candidates"; d.mkdir(parents=True, exist_ok=True); res = TYPES[t](); cat = pack.split("/", 1)[1]
        json.dump({"id": t, "category": cat, "culture": "everyday", "name": t.replace("_", " ").capitalize(), "brief": res[0], "max_dim_m": [round(dim*.75, 3), round(dim*1.3, 3)],
                   "batch": "11 People and fantasy (figurines)" if pack == D else "15 Nature and sky", "aka": res[1]["aka"]}, open(d.parent/"type.json", "w"), indent=1)
        write(TYPES, [t], pack=pack)
