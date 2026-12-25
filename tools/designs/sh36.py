"""SH36: fort bastion redo, Latin American, Norse and Celtic props.
Usage: python tools/designs/sh36.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, almond, L
from he16 import up

FUN, TYPES = {}, {}
def design(p):
    def f(fn):
        t = p.split("/")[-1]; TYPES[t] = p; FUN[t] = fn; return fn
    return f
def r4(v): return round(float(v), 4)
def P(*v): return [r4(q) for q in v]
def sn(a): return math.sin(math.radians(a))
def cs(a): return math.cos(math.radians(a))
def M(m, *fin, **k):
    d = {"material": m, **k}
    if fin: d["finish"] = list(fin)
    return d
def tags(is_, aka, mount, layers, **k): return {"schema": 1, "is": is_, "aka": aka, "mount": mount, "layers": layers, **k}
def sock(f, at, size): return {"for": f, "at": P(*at), "size": r4(size)}
def spl(n, pts, c, blend=0, **k): return {"name": n, "points": [P(*p) for p in pts], "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": blend, **k}
def rod(n, a, b, r, c, rd=.3, **k): return {"name": n, "brush": "cylinder", "from": P(*a), "to": P(*b), "radius": r4(r), "color": c, "round": rd, "blend": k.pop("blend", 0), **k}
def turn(n, prof, c, at=(0, 0, 0), **k): return lathe(n, P(*at), [P(*p) for p in prof], c, **k)
def bx(n, x0, x1, y0, y1, z0, z1, c, rd=0, **k): return box(n, P((x0+x1)/2, (y0+y1)/2, (z0+z1)/2), P(x1-x0, y1-y0, z1-z0), c, round=rd, **k)
def E(n, at, d, c, **k): return ball(n, P(*at), P(*d), c, **k)
def seam(n, y, c, w=.02, b=.02, a=6): return box(n, [0, r4(y), 0], [a, w, a], c, mode="seam", blend=b)
def tor(n, at, R, r, c, rot=(0, 0, 0), sq=1.0, m=18, a0=0, a1=360, **k):
    pts = [(R*cs(a0+(a1-a0)*i/m), R*sq*sn(a0+(a1-a0)*i/m), 0, r) for i in range(m+1)]
    return grp(n, [spl(n+"_s", pts, c)], at=P(*at), rotate=list(rot), **k)
def flat(n, at, R, r, c, **k): return tor(n, at, R, r, c, rot=(90, 0, 0), **k)

# ================================================================ PART 1
@design("indian/architecture/buildings/tower_fort")
def tower_fort():
    from sh29 import battlement, turned, RED, RED_D, RED_L, RED_J
    T = [RED, "#9d5044", "#b36253"]
    R_ = lambda y: 4.25-.55*min(1, max(0, (y-.6)/3.68))
    sh = [turned("step0", [(0, 0), (4.62, .001), (4.62, .22), (0, .221)], RED_D), turned("step1", [(0, .21), (4.52, .22), (4.52, .42), (0, .421)], RED),
          turned("step2", [(0, .41), (4.42, .42), (4.42, .62), (0, .621)], RED_D)]
    ys = [.6, 1.06, 1.52, 1.98, 2.44, 2.9, 3.36, 3.82, 4.28]
    for i, (a, b) in enumerate(zip(ys, ys[1:])):
        sh.append(turned(f"c{i}", [(0, a), (R_(a)-.035, a+.001), (R_(a), a+.035), (R_(b), b-.035), (R_(b)-.035, b), (0, b+.001)], T[(0, 1, 0, 2, 0, 1, 2, 0)[i]]))
        sh.append(grp(f"v{i}", [box("h", [0, r4((a+b)/2), 0], [.022, r4(b-a), .10], RED_J, repeat=rad(30, r4((R_(a)+R_(b))/2)))], mode="sub", rotate=[0, 6*(i % 2), 0]))
    sh += [turned("upper", [(0, 4.27), (3.70, 4.28), (3.70, 6.2), (0, 6.201)], RED),
           turned("band_low", [(0, 4.24), (3.76, 4.241), (3.80, 4.29), (3.75, 4.34), (0, 4.341)], RED_L),
           turned("band_mid", [(0, 4.96), (3.75, 4.961), (3.82, 5.01), (3.76, 5.06), (0, 5.061)], RED_L),
           box("corbel", [0, 5.98, 0], [.20, .20, .22], RED_D, repeat=rad(36, 3.73)),
           turned("band_top", [(0, 6.06), (3.78, 6.061), (3.92, 6.14), (3.86, 6.22), (0, 6.221)], RED_L)]
    for n, y, h in (("j5", 4.66, .022), ("j6", 5.52, .022)):
        sh.append(grp(n, [cyl("o", [0, y, 0], 3.9, h, RED_J), cyl("i", [0, y, 0], 3.675, .3, RED_J, mode="sub")], mode="sub"))
    sh += [grp("slits", [box("slit", [0, 5.52, 0], [.085, .50, .6], "#3a211d", repeat=rad(24, 3.68))], mode="sub", rotate=[0, 7.5, 0]),
           grp("parapet", [cyl("o", [0, 6.36, 0], 3.76, .34, RED), cyl("i", [0, 6.45, 0], 3.36, .5, RED, mode="sub")])]
    for i in range(30):
        mer = battlement("m", 0, 0, .52, .72, .34, RED, RED_D); mer["at"] = [0, 6.50, 3.56]
        sh.append(grp(f"mer{i}", [mer], rotate=[0, 12*i, 0]))
    soc = {n: {"joins": "wall", "at": P(3.0*x, 0, 3.0*z), "dir": [x, 0, z]} for n, x, z in (("left", -1, 0), ("right", 1, 0), ("front", 0, 1), ("back", 0, -1))}
    about = "Mass: a solid round red sandstone bastion 9 m across and 7.2 m high: three plinth steps, battered block courses, a drum carried up past the 6 m fort wall, walkway at 6.2 m (above the wall's merlons), corbelled top band, thirty leaf merlons. Four wall sockets 3 m from the axis, so wall ends sit inside the solid mass."
    return about, tags("tower", ["bastion", "fort tower", "round tower", "castle tower", "rampart tower"], "ground", {"Stone": {"material": "sandstone", "hollow": True}}, setting=["fortress", "palace"], sockets=soc), [L("Stone", sh, .85)]

# ---------------------------------------------------------------- atlante
@design("latin_american/props/statues/statue_atlante")
def atlante():
    C, CL, CD = "#9c8a72", "#b3a288", "#5e5142"
    s = [bx("base", -.78, .78, 0, .16, -.52, .60, CD, .04), bx("base2", -.68, .68, .16, .24, -.44, .50, C, .03)]
    half = [bx("sole", .09, .47, .24, .34, -.24, .46, CD, .15), bx("foot", .11, .45, .32, .50, -.22, .40, C, .45),
            bx("toes", .11, .45, .30, .40, .36, .47, CL, .3), bx("strap", .10, .46, .44, .51, .06, .16, CL, .2),
            bx("heel_guard", .10, .46, .34, .72, -.27, -.12, CL, .2),
            turn("shin", [(.001, -.73), (.185, -.72), (.21, -.43), (.19, -.13), (.20, -.06), (.25, .37), (.245, .72), (.001, .73)], C, at=(.28, 1.18, 0)),
            flat("anklet", (.28, .60, 0), .195, .035, CL), flat("knee_band", (.28, 1.14, 0), .21, .04, CL), E("knee_knot", (.28, 1.14, .23), (.14, .13, .09), CL)]
    s.append(grp("legs", half, mirror="x"))
    s += [bx("hips", -.55, .55, 1.82, 2.26, -.30, .30, C, .35),
          bx("belt", -.57, .57, 2.16, 2.34, -.33, .33, CL, .12), box("belt_bead", [0, 2.25, .34], [.07, .08, .05], CD, mode="sub", repeat=lin(7, 1, 1, .14)),
          bx("apron", -.21, .21, 1.38, 2.18, .24, .37, CL, .08), bx("apron_hem", -.23, .23, 1.38, 1.50, .24, .39, C, .05),
          box("fringe", [0, 1.40, .38], [.025, .17, .06], CD, mode="sub", repeat=lin(5, 1, 1, .085)),
          grp("back_disc", [cyl("d", [0, 2.22, -.34], .34, .09, CL, axis="z", round=.2), cyl("d2", [0, 2.22, -.40], .20, .08, C, axis="z", round=.2),
                            box("ray", [0, 2.22, -.39], [.03, .10, .09], CD, mode="sub", repeat=rad(14, .27, "z")), E("boss", (0, 2.22, -.44), (.14, .14, .08), CL)]),
          bx("waist", -.45, .45, 2.28, 2.75, -.27, .27, C, .45),
          bx("chest", -.58, .58, 2.60, 3.38, -.31, .31, C, .40)]
    wing = [E("wing_up", (.24, 3.05, .30), (.50, .28, .13), CL, rotate=[0, 0, 24]), E("wing_low", (.19, 2.80, .30), (.36, .25, .12), CL, rotate=[0, 0, -30]),
            E("eye_up", (.29, 3.075, .365), (.24, .11, .05), CD, mode="sub"), E("eye_low", (.22, 2.775, .36), (.16, .09, .05), CD, mode="sub")]
    s.append(grp("butterfly", [grp("wings", wing, mirror="x"), E("body", (0, 2.92, .33), (.11, .44, .12), C), E("bhead", (0, 3.17, .34), (.13, .13, .12), CL),
                               grp("ant", [spl("a", [(.035, 3.19, .355, .022), (.10, 3.27, .325, .02), (.18, 3.28, .30, .018)], CL)], mirror="x")]))
    arm = [E("shoulder", (.62, 3.19, 0), (.36, .34, .36), C),
           spl("upper", [(.66, 3.20, 0, .155), (.73, 2.85, -.02, .14), (.76, 2.55, -.02, .125)], C),
           spl("fore", [(.76, 2.58, -.02, .125), (.75, 2.25, .03, .12), (.70, 1.95, .08, .095)], C),
           flat("armlet", (.715, 2.93, -.012), .145, .035, CL), flat("cuff", (.715, 2.05, .065), .11, .045, CL),
           E("fist", (.69, 1.84, .09), (.21, .24, .23), C),
           box("fingers", [.69, 1.84, .21], [.3, .018, .06], CD, mode="sub", repeat=lin(1, 3, 1, 0, .058))]
    s.append(grp("arms", arm, mirror="x"))
    s += [rod("atlatl", (-.69, 1.30, .11), (-.69, 2.10, .11), .05, CL), tor("loop", (-.69, 1.92, .17), .07, .028, CD), E("hook", (-.69, 1.33, .15), (.11, .14, .11), CD)]
    s += [rod(f"dart{i}", (.69+d, 1.25, .08+e), (.69+d, 2.45, .08+e), .033, CL if i != 1 else C) for i, (d, e) in enumerate(((-.055, .02), (.02, .06), (.07, -.01)))]
    s += [bx("tie", .60, .80, 1.45, 1.55, .02, .19, CD, .3)]
    # head
    s += [cyl("neck", [0, 3.42, 0], .24, .20, C), bx("collar", -.30, .30, 3.34, 3.43, -.33, .35, CL, .3),
          bx("head", -.36, .36, 3.46, 4.14, -.30, .30, C, .28),
          grp("face", [bx("brow", .02, .31, 3.90, 3.975, .24, .355, CL, .35),
                       E("socket", (.155, 3.845, .33), (.22, .11, .11), CD, mode="sub"), E("eye", (.155, 3.845, .28), (.19, .085, .08), CL),
                       box("lid", [.155, 3.845, .32], [.15, .018, .06], CD, mode="sub"),
                       bx("ear", .34, .45, 3.66, 3.92, -.09, .11, CL, .15), cyl("ear_in", [.45, 3.79, .01], .06, .06, CD, axis="x", mode="sub"),
                       bx("ear_drop", .345, .43, 3.50, 3.68, -.06, .08, C, .2), E("cheek", (.20, 3.72, .25), (.22, .17, .13), C)], mirror="x"),
          spl("nose", [(0, 3.93, .29, .045), (0, 3.73, .37, .065)], CL), E("nostrils", (0, 3.72, .34), (.19, .08, .11), CL),
          E("mouth_mass", (0, 3.60, .29), (.31, .15, .11), CL), bx("mouth", -.12, .12, 3.588, 3.612, .26, .40, CD, .5, mode="sub"),
          bx("hair", -.38, .38, 3.55, 4.12, -.36, -.14, CD, .3), box("strands", [0, 3.75, -.37], [.025, .45, .06], C, mode="sub", repeat=lin(6, 1, 1, .11))]
    s += [turn("band", [(.001, -.11), (.43, -.10), (.45, .10), (.001, .11)], CL, at=(0, 4.20, 0)),
          box("bead", [0, 4.20, 0], [.09, .10, .09], CD, repeat=rad(18, .44)),
          turn("crest", [(.001, -.28), (.40, -.27), (.47, .24), (.001, .25)], C, at=(0, 4.57, 0)),
          box("quill", [0, 4.57, 0], [.028, .7, .10], CD, mode="sub", repeat=rad(18, .46)),
          grp("tips", [E("tip", (0, 4.83, 0), (.14, .20, .09), CL, repeat=rad(18, .41))], rotate=[0, 10, 0]),
          cyl("top", [0, 4.78, 0], .34, .12, CD, round=.3)]
    s += [seam("drum1", 1.14+.17, CD, .022, .03), seam("drum2", 2.44, CD, .022, .03), seam("drum3", 3.40, CD, .022, .03)]
    about = "Mass: a Toltec Atlantean warrior pillar on a plinth, four stacked stone drums (seams). Legs with knee bands and sandals, loincloth apron, belt with back sun disc, butterfly breastplate, arms straight holding an atlatl and darts, calm square face with ear plugs, beaded band and a ring of upright feathers."
    return about, tags("statue", ["atlantean statue", "toltec warrior", "warrior column", "tula statue", "stone warrior"], "ground", {"Stone": M("basalt", "carved")}, depicts="warrior", setting=["temple", "ruins"]), [L("Stone", s, .85)]

# ---------------------------------------------------------------- chinampa
@design("latin_american/props/farming/chinampa_garden")
def chinampa():
    rng = random.Random(5)
    soil = [bx("bed", -1.74, 1.74, 0, .36, -1.05, 1.05, "#4a3424", .12), bx("top", -1.66, 1.66, .30, .42, -.96, .96, "#5a3f2a", .3),
            box("furrow", [0, .43, 0], [3.1, .07, .11], "#3a281b", mode="sub", round=.4, repeat=lin(1, 1, 4, 0, 0, .46))]
    reed = []
    for z in (1.09, -1.09):
        reed += [bx(f"band{j}{z}", -1.78, 1.78, y, y+.09, z-.055, z+.055, "#b59a55", .5) for j, y in enumerate((.10, .27))]
    for x in (1.79, -1.79):
        reed += [bx(f"sband{j}{x}", x-.055, x+.055, y, y+.09, -1.09, 1.09, "#b59a55", .5) for j, y in enumerate((.10, .27))]
    wood = [cyl("stake_l", [0, .25, 1.09], .05, .50, "#7a5a38", repeat=lin(11, 1, 1, .354), mirror="z"),
            cyl("stake_s", [1.79, .25, 0], .05, .50, "#7a5a38", repeat=lin(1, 1, 6, 0, 0, .36), mirror="x")]
    leaf, stem, fruit, flower = [], [], [], []
    # willow stakes at the corners: slim trunks with narrow upright crowns
    for i, (x, z) in enumerate(((1.73, 1.04), (-1.73, 1.04), (1.73, -1.04), (-1.73, -1.04))):
        h = (1.55, 2.0, 2.15, 1.75)[i]
        wood.append(spl(f"willow{i}", [(x, 0, z, .085), (x*1.005, h*.6, z, .065), (x*.99, h, z*.99, .045)], "#6b4e32"))
        for j in range(7):
            t = j/6; a = j*137+i*50; w = .34*math.sin(math.pi*(.2+.7*t))
            leaf.append(E(f"wl{i}_{j}", (x*.99+.09*sn(a)*(1-t*.5), h*.66+h*.46*t, z*.99+.09*cs(a)*(1-t*.5)), (w, .34, w), ("#7a9a3c", "#8cab48", "#688833")[j % 3], blend=.05))
    def blade(n, p0, yaw, ln, rise, c, w=.085):
        dx, dz = sn(yaw), cs(yaw); x, y, z = p0
        return spl(n, [(x, y, z, .028), (x+dx*ln*.4, y+rise, z+dz*ln*.4, w*.72), (x+dx*ln*.75, y+rise*.85, z+dz*ln*.75, w*.52), (x+dx*ln, y+rise*.25, z+dz*ln, .024)], c)
    for i, (x, z) in enumerate(((-1.35, -.55), (-.78, -.62), (-.2, -.52), (.4, -.64), (-1.1, -.1), (-.5, -.12), (.1, -.08), (.95, -.55))):
        h = 1.15+rng.uniform(-.15, .2)
        stem.append(spl(f"maize{i}", [(x, .36, z, .048), (x+rng.uniform(-.03, .03), .36+h*.6, z, .038), (x, .36+h, z, .026)], "#8c9a3e"))
        for j in range(5):
            leaf.append(blade(f"ml{i}_{j}", (x, .50+h*j*.15, z), j*150+i*47, .46-.03*j, .20, ("#5d8a2c", "#72a034")[j % 2]))
        for j in range(5):
            a = j*72+i*20
            stem.append(spl(f"tas{i}_{j}", [(x, .33+h, z, .022), (x+.07*sn(a), .50+h, z+.07*cs(a), .024), (x+.12*sn(a), .54+h, z+.12*cs(a), .022)], "#d8bd6a"))
        a = i*77
        fruit.append(spl(f"cob{i}", [(x+.04*sn(a), .36+h*.45, z+.04*cs(a), .028), (x+.10*sn(a), .36+h*.56, z+.10*cs(a), .052), (x+.13*sn(a), .36+h*.68, z+.13*cs(a), .018)], "#e3bb3c"))
    for i, (x, z, r) in enumerate(((1.25, .15, .19), (.62, .48, .15), (1.45, .68, .13), (.95, -.05, .12))):
        c = ("#d8782a", "#e0952f", "#6f8a35", "#d8782a")[i]
        fruit.append(grp(f"sq{i}", [E("b", (0, 0, 0), (r*2, r*1.45, r*2), c), box("rib", [0, 0, 0], [.022, r*3, .09], "#8a4a1a", mode="sub", repeat=rad(9, r*1.02))], at=P(x, .40+r*.6, z)))
        stem.append(spl(f"knob{i}", [(x, .40+r*1.2, z, .035), (x+.03, .40+r*1.6, z, .028), (x+.08, .40+r*1.75, z, .02)], "#6d7a30"))
    for i, (x, z) in enumerate(((1.0, .42), (1.55, .30), (.38, .20), (1.15, .75), (.80, -.35), (1.55, -.15), (.2, .62))):
        stem.append(spl(f"pet{i}", [(x, .36, z, .025), (x+.03, .58, z+.02, .022)], "#6d8a30"))
        leaf.append(grp(f"sl{i}", [E("l", (0, 0, 0), (.42, .075, .36), ("#3f7328", "#4f8630")[i % 2]), box("notch", [.2, 0, 0], [.14, .3, .06], "#3f7328", mode="sub"),
                                   spl("vein", [(-.17, .03, 0, .016), (0, .045, 0, .014), (.13, .03, 0, .011)], "#9ab85a")], at=P(x+.03, .60, z+.02), rotate=[r4(rng.uniform(-14, 14)), i*67, r4(rng.uniform(-14, 14))]))
    for i in range(13):
        x = -1.55+i*.26; z = .78+.05*(i % 2)-(0 if i < 8 else .0)
        if .35 < x < 1.6: z = .86
        h = .30+.06*(i % 3)
        stem.append(spl(f"fs{i}", [(x, .36, z, .022), (x, .36+h, z, .02)], "#557a2a"))
        col = ("#f0971e", "#f6b21f", "#c92f4a")[i % 3]
        flower.append(E(f"fl{i}", (x, .38+h, z), (.17, .12, .17), col))
        flower.append(E(f"fc{i}", (x, .42+h, z), (.085, .085, .085), ("#d9731a", "#e8901a", "#f1c23c")[i % 3]))
        leaf.append(E(f"fb{i}", (x, .46, z), (.19, .12, .17), "#4a7a2a"))
    for i, (x, z) in enumerate(((-1.55, .42), (-1.0, .40), (-.45, .42), (.05, .34))):
        for j in range(5):
            leaf.append(blade(f"gr{i}_{j}", (x, .38, z), j*72+i*30, .26, .22, "#6c9438", .06))
    about = "Mass: a long floating garden bed of black soil with furrows, held by woven reed bands on stakes, four slim willow stakes at the corners. Maize at the back, ribbed squash under broad leaves, young greens and a row of marigolds in front."
    return about, tags("garden_bed", ["chinampa", "floating garden", "vegetable bed", "milpa", "aztec farm plot"], "water",
                       {"Soil": M("soil"), "Reed": M("reed"), "Wood": M("willow"), "Leaf": M("leaf", hollow=True), "Stem": M("herb"), "Fruit": M("vegetable"), "Flower": M("flower")}, setting=["farm", "garden"]), \
        [L(n, up(q, .97), r) for n, q, r in (("Soil", soil, .95), ("Reed", reed, .8), ("Wood", wood, .85), ("Leaf", leaf, .75), ("Stem", stem, .75), ("Fruit", fruit, .55), ("Flower", flower, .6))]

# ---------------------------------------------------------------- trees kit
def pad(n, at, r, cols, seed, flat_=.42, m=7):
    """A flattened mass of leaf lobes."""
    rng = random.Random(seed)
    g = [E("core", (0, 0, 0), (r*1.6, r*flat_, r*1.6), cols[2])]
    for j in range(m):
        t = (j+.5)/m; rr = r*math.sqrt(t)*.92; az = math.degrees(j*2.39996+seed)
        g.append(E(f"t{j}", (rr*sn(az), r*flat_*.42*(1-t)+rng.uniform(-.03, .05)*r, rr*cs(az)), (r*.78, r*flat_*.66, r*.60), cols[j % 3], rotate=[r4(rng.uniform(-16, 16)), r4(az), r4(rng.uniform(-16, 16))]))
    for j in range(4):
        az = j*90+seed*31
        g.append(E(f"u{j}", (r*.80*sn(az), -r*flat_*.16, r*.80*cs(az)), (r*.60, r*flat_*.5, r*.48), cols[2], rotate=[0, r4(az), 0]))
    return grp(n, g, at=P(*at))

@design("latin_american/props/plants/tree_ceiba")
def ceiba():
    BK, BK2, TH = "#8f8a76", "#a19b86", "#6f6a58"
    G = ("#4d7d2c", "#66963a", "#376022")
    w = [turn("trunk", [(.001, -2.6), (.66, -2.58), (.50, -1.8), (.43, -.5), (.40, 1.0), (.36, 2.2), (.001, 2.6)], BK, at=(0, 2.6, 0))]
    for i, (a, ln, h) in enumerate(((10, 1.65, 2.2), (70, 1.3, 1.7), (135, 1.55, 2.0), (200, 1.45, 2.4), (262, 1.25, 1.6), (315, 1.55, 1.9))):
        fin = [box("f", [ln/2+.15, h/2, 0], [ln, h, .20], BK2 if i % 2 else BK, round=.3),
               S("cylinder", "cut", [ln+.45, h+.18, 0], [2*ln*1.04+.2, 1, 2*h*.98], BK2 if i % 2 else BK, axis="z", mode="sub"),
               spl("root", [(.45, .12, 0, .16), (ln, .07, .02, .11), (ln+.42, .03, .10, .045)], BK)]
        w.append(grp(f"but{i}", fin, rotate=[0, a, 0]))
    rng = random.Random(8)
    for i in range(34):
        y = 1.5+i*.092; a = i*137.5; r = .47-.028*y
        w.append(spl(f"thorn{i}", [((r-.03)*sn(a), y, (r-.03)*cs(a), .06), ((r+.07)*sn(a), y+.02, (r+.07)*cs(a), .032), ((r+.12)*sn(a), y+.045, (r+.12)*cs(a), .022)], TH))
    pads = []
    limbs = [(20, 2.5, 5.75, .95), (95, 2.2, 6.15, .85), (165, 2.6, 5.65, .95), (235, 2.3, 6.2, .9), (305, 2.45, 5.8, .95)]
    for i, (a, rr, y, pr) in enumerate(limbs):
        x, z = rr*sn(a), rr*cs(a)
        w.append(spl(f"limb{i}", [(0, 4.5, 0, .27), (x*.35, 5.25, z*.35, .17), (x*.7, y-.15, z*.7, .12), (x, y, z, .07)], BK2 if i % 2 else BK, .04))
        w.append(spl(f"twig{i}", [(x*.5, 5.45, z*.5, .10), (x*.6+.5*cs(a), y+.25, z*.6-.5*sn(a), .06)], BK, .03))
        pads.append(pad(f"pad{i}", (x, y+.22, z), pr*1.18, G, i+2, .46))
        pads.append(pad(f"mid{i}", (x*.58+.4*cs(a), y+.45, z*.58-.4*sn(a)), .84, G, i+9))
    w.append(spl("lead", [(0, 4.5, 0, .3), (.1, 6.0, .05, .16), (0, 7.1, 0, .08)], BK, .04))
    pads += [pad("top", (0, 7.35, 0), 1.55, G, 17, .5, 11), pad("top2", (.75, 6.85, .5), .85, G, 21), pad("top3", (-.7, 6.9, -.45), .85, G, 25)]
    about = "Mass: a ceiba: a straight grey trunk on six tall thin buttress roots with concave edges, studded with conical spines, forking high into flat spreading limbs that carry layered flat leaf masses in two tiers and a broad crown."
    return about, tags("tree", ["ceiba", "kapok tree", "jungle tree", "maya world tree", "tropical tree"], "ground", {"Wood": M("log"), "Leaf": M("leaf", hollow=True)}, setting=["garden"]), \
        [L("Wood", w, .9), L("Leaf", pads, .85)]

@design("latin_american/props/plants/palm_coconut")
def palm():
    TK, TK2, TKD = "#8c6f4e", "#a2845e", "#5f4a32"
    pos = lambda t: (1.35*t**1.8, 5.7*t, 0)
    rad_ = lambda t: .27-.11*min(1, t*1.6) if t < .9 else .16+.03*(t-.9)*10
    t_ = [i/14 for i in range(15)]
    w = [spl("trunk", [(*pos(t), rad_(t)) for t in t_], TK), turn("foot", [(.001, -.22), (.40, -.21), (.29, .05), (.001, .22)], TKD, at=(0, .22, 0))]
    for i in range(1, 25):
        t = i/25.5; x, y, z = pos(t); x2, y2, _ = pos(t+.01); tilt = math.degrees(math.atan2(x2-x, y2-y))
        r = rad_(t)
        w.append(grp(f"ring{i}", [turn("r", [(r*.9, -.075), (r+.028, .045), (r*.95, .06)], TK2 if i % 2 else TK)], at=P(x, y, z), rotate=[0, 0, r4(-tilt)]))
    cx, cy, _ = pos(1)
    G1, G2, G3, RB = "#4d8a2a", "#66a034", "#3a6e22", "#b5b852"
    leaf, rib = [], []
    for k, (yaw, el, ln, droop) in enumerate(((0, 38, 2.5, 82), (42, 8, 2.35, 62), (80, 55, 2.3, 100), (123, 20, 2.55, 78), (165, 45, 2.4, 92), (207, 5, 2.3, 60), (248, 50, 2.55, 100), (290, 18, 2.45, 72), (326, 62, 2.0, 80))):
        n = 12; x, y = 0.0, 0.0; pts = [(0, 0)]; els = []
        for i in range(n):
            e = el-droop*((i+.5)/n)**1.3; els.append(e); x += ln/n*cs(e); y += ln/n*sn(e); pts.append((x, y))
        col = (G1, G2, G3)[k % 3]
        g = []
        for j in range(1, n):
            px, py = pts[j]; e = els[j]; t = j/n
            l = .78*math.sin(math.pi*(.12+.80*t))**.7
            g.append(grp(f"lf{j}", [E("b", (l*.40, 0, 0), (l, .13, .21), col)], at=P(px, py, .02), rotate=[24, -52, r4(e)] if False else [r4(22), r4(-50), r4(e)]))
        fr = [grp("leaflets", g, mirror="z"), E("tip", (pts[-1][0], pts[-1][1], 0), (.34, .10, .12), col, rotate=[0, 0, r4(els[-1])])]
        leaf.append(grp(f"fr{k}", fr, at=P(cx, cy, 0), rotate=[0, yaw, 0]))
        rib.append(grp(f"rib{k}", [spl("m", [(px, py+.02, 0, .075-.055*i/n) for i, (px, py) in enumerate(pts)], RB)], at=P(cx, cy, 0), rotate=[0, yaw, 0]))
    rib.append(E("heart", (cx, cy+.02, 0), (.46, .58, .46), "#8f9a40"))
    nuts = []
    for i, (a, dy, c) in enumerate(((10, -.32, "#8a9c34"), (75, -.38, "#b09a38"), (140, -.30, "#7a8a2c"), (215, -.40, "#8a6a34"), (285, -.33, "#9aa83a"), (330, -.55, "#8a6a34"), (105, -.58, "#8a9c34"))):
        x, z = cx+.29*sn(a), .29*cs(a)
        nuts.append(E(f"nut{i}", (x, cy+dy, z), (.34, .40, .34), c))
        rib.append(spl(f"st{i}", [(cx, cy, 0, .06), (x, cy+dy+.16, z, .035)], "#8f9a40"))
    about = "Mass: a coconut palm: a curved tapering trunk ringed with leaf scars on a swollen foot, a crown of nine arching fronds, each a midrib with paired leaflets, and a cluster of coconuts under the crown."
    return about, tags("tree", ["palm tree", "coconut palm", "coconut tree", "beach palm", "palm"], "ground",
                       {"Wood": M("wood"), "Leaf": M("leaf", hollow=True), "Leaf_rib": M("leaf"), "Fruit": M("fruit", hollow=True)}, setting=["garden"]), \
        [L("Wood", w, .9), L("Leaf", leaf, .7), L("Leaf_rib", rib, .7), L("Fruit", nuts, .55)]

# ---------------------------------------------------------------- churros
@design("latin_american/props/food/churros_chocolate")
def churros():
    D1, D2 = "#c9802e", "#dc9a44"
    paper = [box("sheet", [.02, .005, .0], [.235, .010, .185], "#e8dcc0", rotate=[0, 8, 0], round=.3),
             grp("cuff", [cyl("o", [0, 0, 0], .070, .085, "#efe4ca", axis="x"), cyl("i", [0, 0, 0], .061, .3, "#d9cba8", axis="x", mode="sub"),
                          box("open", [0, .066, 0], [.3, .10, .3], "#efe4ca", mode="sub"), box("floor", [0, -.066, 0], [.3, .08, .3], "#efe4ca", mode="sub")], at=[.078, .030, .0]),
             grp("stripe", [cyl("o", [0, 0, 0], .0715, .016, "#b53a2e", axis="x"), cyl("i", [0, 0, 0], .066, .3, "#b53a2e", axis="x", mode="sub"),
                            box("open", [0, .068, 0], [.3, .10, .3], "#b53a2e", mode="sub"), box("floor", [0, -.066, 0], [.3, .08, .3], "#b53a2e", mode="sub")], at=[.078, .030, 0], repeat=lin(2, 1, 1, .046))]
    food, sug = [], []
    def stick(n, at, yaw, pitch, ln, c):
        return grp(n, [cyl("core", [0, 0, 0], .0145, ln, c, axis="x", round=.6), cyl("ridge", [0, 0, 0], .0062, ln-.004, c, axis="x", round=.9, repeat=rad(7, .0142, "x"))], at=P(*at), rotate=[0, yaw, pitch])
    rng = random.Random(4)
    for i, (x, y, z, yaw, pi, ln, c) in enumerate(((.02, .028, .040, 14, 0, .23, D1), (.01, .028, .000, 0, 0, .245, D2), (.02, .028, -.042, -13, 0, .23, D1), (.035, .058, .020, 8, 3, .22, D2), (.03, .058, -.022, -7, 4, .22, D1))):
        food.append(stick(f"ch{i}", (x, y, z), yaw, pi, ln, c))
        for j in range(11):
            t = rng.uniform(-.47, .3)*ln; a = rng.uniform(-60, 60)
            px = x+t*cs(yaw); pz = z-t*sn(yaw); py = y+t*sn(pi)
            sug.append(box(f"s{i}_{j}", P(px, py+.0197*cs(a), pz+.0197*sn(a)), [.0048, .0048, .0048], "#fbf4e2", rotate=[45, rng.randint(0, 80), 20]))
    CL1, CL2 = "#a8532f", "#e8d6b0"
    cx, cz = -.125, -.035
    cup = [turn("body", [(.001, -.05), (.027, -.049), (.030, -.040), (.031, -.015), (.036, .020), (.042, .046), (.043, .050)], CL1, at=(cx, .050, cz)),
           cyl("hollow", [cx, .090, cz], .0355, .065, "#4a2014", mode="sub"),
           grp("stripe", [cyl("o", [cx, .064, cz], .0366, .008, CL2), cyl("i", [cx, .064, cz], .0335, .1, CL2, mode="sub")]),
           tor("handle", (cx-.035, .056, cz), .024, .0075, CL1, a0=80, a1=280)]
    cup = [grp("cup", cup)]
    about = "Mass: five ridged sugared churros fanned in a striped paper wrap on its sheet, and a small glazed clay cup with a handle beside them, touching. The cup is empty, with a chocolate socket."
    return about, tags("churros", ["churros with chocolate", "churro", "dessert", "fried dough", "snack"], "surface",
                       {"Paper": M("paper"), "Food": M("bread"), "Sugar": M("sugar"), "Terracotta_cup": M("terracotta", "glazed", hollow=True)},
                       sockets={"chocolate": sock("liquid", (cx, .085, cz), .068)}, parts={"cup": {"layers": ["Terracotta_cup"], "joint": "loose"}}, setting=["market", "kitchen"]), \
        [L("Paper", paper, .85), L("Food", food, .7), L("Sugar", sug, .6), L("Terracotta_cup", cup, .3)]

# ---------------------------------------------------------------- world serpent
@design("norse/props/statues/statue_serpent_wood")
def serpent():
    W, WL, WD, DK = "#7a4a2c", "#a06a3e", "#53301c", "#2e1a10"
    CY, RR = .98, .66
    def pos(a, off=0, z=0):
        r = RR+.028*sn(a*6)+off
        return (r*cs(a), CY+r*sn(a), z)
    A0, A1 = 97, 97+330                       # tail tip (in the jaws) -> neck, counter-clockwise
    def th(a):
        u = (a-A0)/(A1-A0)
        return float(min(.135, .035+u*.36) if u < .7 else .135-(u-.7)*.06)
    body = [spl("body", [(*pos(A0+(A1-A0)*i/48), th(A0+(A1-A0)*i/48)) for i in range(49)], W),
            spl("tail_in", [(*pos(97), .036), (*pos(88), .028), (*pos(80), .018)], W)]
    for i in range(30):
        a = A0+28+i*10
        if a > A1-6: break
        t = th(a)
        body.append(grp(f"sc{i}", [spl("v", [(*pos(a, -t*.66, t*.80), .016), (*pos(a+7.5, 0, t*1.04), .019), (*pos(a, t*.66, t*.80), .016)], DK)], mirror="z", mode="sub"))
        body.append(E(f"knob{i}", pos(a+3, 0, t*.90), (t*.52, t*.52, t*.42), WL, mirror="z"))
        body.append(grp(f"fin{i}", [E("f", (0, 0, 0), (.055, t*.95, .05), WD)], at=P(*pos(a, t*.98)), rotate=[0, 0, r4(a-90+40)]))
    body.append(spl("belly", [(*pos(a, -th(a)*.93), th(a)*.34) for a in range(A0+30, A1, 10)], WL))
    # head at the neck, snout running on counter-clockwise; local y points to the middle of the ring
    hx, hy, _ = pos(A1)
    mir = dict(mirror="z")
    head = [E("skull", (.01, -.005, 0), (.30, .26, .28), W),
            spl("upper", [(.03, -.055, 0, .105), (.17, -.095, 0, .072), (.28, -.085, 0, .048), (.31, -.065, 0, .032)], W, .03),
            spl("lower", [(.02, .065, 0, .085), (.15, .115, 0, .048), (.25, .105, 0, .030)], WD, .02),
            spl("lip", [(.08, -.045, .082, .022), (.19, -.060, .058, .019), (.29, -.052, .03, .016)], WL, **mir),
            E("brow", (.085, -.105, .095), (.14, .055, .08), WL, rotate=[0, 0, 12], **mir), E("eye", (.095, -.062, .122), (.065, .055, .04), "#d9c394", **mir),
            E("pupil", (.10, -.062, .142), (.022, .042, .018), DK, **mir), E("nostril", (.29, -.115, .030), (.035, .03, .03), DK, mode="sub", **mir),
            spl("horn", [(-.02, -.10, .075, .048), (-.14, -.16, .11, .030), (-.25, -.16, .12, .013)], "#d9c394", **mir),
            spl("frill", [(-.05, .0, .12, .045), (-.16, .02, .15, .030), (-.24, -.02, .15, .013)], WL, **mir),
            spl("frill2", [(-.03, .07, .10, .040), (-.12, .11, .12, .025), (-.19, .10, .12, .012)], WL, **mir)]
    head += [spl(f"fang{i}", [(x, -.04, z, .022), (x+.005, .015, z*.95, .013)], "#e6d8b6", mirror="z") for i, (x, z) in enumerate(((.17, .045), (.25, .028)))]
    body.append(grp("head", head, at=P(hx, hy, 0), rotate=[0, 0, r4(A1+90-360+10)]))
    base = [bx("plinth", -.50, .50, 0, .14, -.24, .24, WD, .12), bx("block", -.40, .40, .12, .27, -.18, .18, W, .15),
            grp("waves", [box("w", [0, .07, .245], [.065, .065, .045], DK, rotate=[0, 0, 45])], repeat=lin(7, 1, 1, .13), mode="sub"),
            grp("waves_b", [box("w", [0, .07, -.245], [.065, .065, .045], DK, rotate=[0, 0, 45])], repeat=lin(7, 1, 1, .13), mode="sub"),
            bx("grip", -.17, .17, .24, .38, -.15, .15, WD, .3)]
    about = "Mass: the world serpent carved from wood as an upright ring on a plinth, one body tapering to the tail which its own jaws bite. Carved chevron scales with raised bosses, pale belly strip, back fins, a horned head with brow, eyes, frills and fangs."
    return about, tags("statue", ["world serpent", "jormungandr", "snake carving", "ouroboros", "midgard serpent"], "ground", {"Wood": M("oak", "carved")}, depicts="snake", setting=["temple", "home"]), [L("Wood", base+body, .65)]

# ---------------------------------------------------------------- troll
@design("norse/props/statues/stone_troll")
def troll():
    C, CL, CD, DK = "#8b8a82", "#a09e94", "#6b6a63", "#45453f"
    rng = random.Random(9)
    body = [E("belly", (0, .80, -.05), (1.75, 1.50, 1.30), C), E("hump", (0, 1.40, -.28), (1.70, 1.35, 1.20), C, blend=.15),
            E("shoulder", (.66, 1.30, .02), (.75, .80, .80), C, blend=.10, mirror="x")]
    for i, (a, el, d, t) in enumerate(((30, 45, .95, 1), (-40, 35, .96, 2), (115, 25, .92, 3), (-120, 20, .93, 4), (180, 40, .90, 5), (150, -5, .92, 6), (-165, 5, .94, 7), (80, 55, .97, 8), (-85, 60, .96, 9), (180, 75, .93, 10), (100, -10, .96, 11), (-100, -12, .97, 12))):
        dx, dy, dz = sn(a)*cs(el), sn(el), cs(a)*cs(el)
        dist = d+.5
        body.append(box(f"plane{i}", P(dx*dist*1.02, 1.1+dy*dist*.98, -.12+dz*dist*.78), [1.9, 1.0, 1.9], CD if i % 3 == 0 else C, mode="sub", round=.06,
                        rotate=[r4(math.degrees(math.atan2(dz, dy))), 0, r4(-math.degrees(math.asin(dx)))]))
    s = [grp("mass", body),
         E("base_rock", (0, .12, .05), (1.9, .36, 1.55), CD), bx("base_cut", -1.5, 1.5, -.5, 0, -1.5, 1.5, CD, 0, mode="sub")]
    foot = [E("foot", (.52, .27, .66), (.56, .36, .66), C), E("toe1", (.36, .22, .97), (.19, .20, .20), CL), E("toe2", (.55, .21, 1.00), (.19, .19, .19), CL), E("toe3", (.72, .20, .93), (.17, .18, .18), CL),
            E("knee", (.66, .55, .40), (.60, .58, .66), C, blend=.08)]
    s.append(grp("feet", foot, mirror="x"))
    s += [E("head", (0, 1.60, .42), (1.06, .96, .86), CL),
          E("jaw", (0, 1.32, .55), (.78, .40, .62), CL, blend=.08),
          grp("face", [E("socket", (.20, 1.71, .87), (.29, .19, .22), DK, mode="sub"), E("ball", (.19, 1.70, .765), (.21, .15, .14), C),
                       box("lid", [.19, 1.69, .84], [.19, .026, .08], DK, mode="sub", rotate=[0, 0, -6]),
                       spl("brow", [(.03, 1.83, .85, .085), (.20, 1.90, .83, .10), (.40, 1.80, .70, .065)], C, .02),
                       E("cheek", (.30, 1.53, .72), (.34, .24, .28), CL, blend=.04),
                       E("ear", (.57, 1.66, .33), (.18, .46, .30), C, rotate=[0, 0, -24]), E("ear_in", (.66, 1.68, .36), (.13, .28, .15), DK, mode="sub", rotate=[0, 0, -24])], mirror="x"),
          spl("nose", [(0, 1.82, .84, .085), (0, 1.62, 1.00, .12), (0, 1.47, 1.10, .17)], CL, .03),
          E("nostril", (.085, 1.34, 1.10), (.09, .07, .11), DK, mode="sub", mirror="x"),
          spl("mouth", [(-.30, 1.20, .78, .024), (-.13, 1.26, .86, .028), (.13, 1.26, .86, .028), (.30, 1.20, .78, .024)], DK, mode="sub"),
          E("lip", (0, 1.19, .80), (.42, .11, .18), C)]
    # folded arms: two thick forearms lying across the chest, hands on the opposite arm
    def arm(sg, y, z, n):
        out = [spl(n+"_up", [(sg*.80, 1.38, .10, .24), (sg*.93, .98, .38, .21), (sg*.74, y, z, .19)], C, .03),
               spl(n+"_fore", [(sg*.74, y, z, .19), (sg*.20, y+.04, z+.16, .165), (-sg*.34, y+.02, z+.10, .12)], CL, .01)]
        for j in range(4):
            out.append(spl(f"{n}_f{j}", [(-sg*.34, y+.10-j*.075, z+.12, .058), (-sg*.52, y+.11-j*.08, z+.10, .05), (-sg*.63, y+.08-j*.085, z-.02, .042)], CL))
        return out
    s += arm(1, .78, .66, "armr")+arm(-1, .98, .60, "arml")
    s += [spl("crack1", [(-.55, 2.05, .02, .024), (-.40, 1.95, .33, .02), (-.47, 1.78, .50, .016)], DK, mode="sub"),
                                               spl("crack2", [(.45, .62, .93, .022), (.34, .45, .82, .018), (.40, .30, .76, .016)], DK, mode="sub")]
    moss = []
    G = ("#5d7434", "#6f8a3c", "#4b602a")
    for i, (x, y, z, w_, h) in enumerate(((0, 2.04, -.22, .80, .22), (-.35, 1.93, -.10, .55, .24), (.38, 1.90, -.35, .60, .24), (.02, 1.86, -.62, .70, .30), (0, 2.04, .38, .50, .14), (.72, 1.64, -.02, .44, .20), (-.74, 1.60, .08, .40, .20),
                                          (-.30, 1.62, -.78, .48, .30), (.40, 1.20, -.85, .45, .28), (.70, .28, -.30, .5, .18), (-.72, .26, -.25, .45, .18))):
        moss.append(E(f"m{i}", (x, y, z), (w_, h, w_*.85), G[i % 3], blend=.03, rotate=[r4(z*25), i*40, r4(-x*35)]))
        for j in range(3):
            a = j*120+i*37
            moss.append(E(f"m{i}_{j}", (x+w_*.42*sn(a), y-h*.12, z+w_*.36*cs(a)), (w_*.34, h*.6, w_*.34), G[(i+j) % 3]))
    about = "Mass: a troll turned to stone: a hunched boulder cut by big tilted planes, a heavy head sunk forward with brow, closed eyes, long drooping nose, wide mouth and big ears; thick arms folded across the chest with fingers, stubby knees and toes, moss on the crown and back."
    return about, tags("statue", ["stone troll", "troll rock", "petrified troll", "troll", "boulder face"], "ground", {"Stone": M("granite"), "Moss": M("moss")}, depicts="troll", setting=["forest", "mountain"]), [L("Stone", s, .95), L("Moss", moss, 1.0)]

# ---------------------------------------------------------------- wall hanging
@design("norse/props/decor/rune_staff_hanging")
def hanging():
    BG, RD, CR, OC, BL, GR, BR = "#2f3f52", "#9a3327", "#e2d6b8", "#c8912f", "#3f6478", "#4f6b35", "#5a3a22"
    W = .76; y0, y1 = .24, 2.02
    cl = [bx("cloth", -W/2, W/2, y0, y1, -.022, .022, BG, .3)]
    def pat(n, x0, x1, a, b, c, d=0): return bx(n, x0, x1, a, b, .005, .036+d, c, .1)
    for i, x in enumerate((-W/2+.04, W/2-.04)):
        cl.append(pat(f"side{i}", x-.032, x+.032, y0, y1, RD))
        cl.append(box(f"dia{i}", [r4(x), 1.13, .036], [.03, .03, .014], OC, rotate=[0, 0, 45], repeat=lin(1, 14, 1, 0, .12)))
    for i, y in enumerate((.29, .93, 1.40, 1.90)):
        cl += [pat(f"band{i}", -.31, .31, y, y+.085, RD), box(f"tri{i}", [0, r4(y+.042), .036], [.04, .04, .014], CR, rotate=[0, 0, 45], repeat=lin(7, 1, 1, .09))]
    def ship(n, y, fl):
        g = [cyl("hull_o", [0, .17, .02], .20, .034, OC, axis="z"), bx("hull_clip", -.3, .3, -.2, .09, -.1, .1, OC, 0, mode="intersect")]
        k = [grp("hull", g),
             spl("prow", [(-.155, .065, .03, .022), (-.215, .15, .03, .022), (-.19, .20, .03, .02), (-.155, .175, .03, .015)], OC), spl("stern", [(.155, .065, .03, .022), (.215, .14, .03, .02), (.21, .19, .03, .013)], OC),
             pat("mast", -.012, .012, .08, .36, CR, .004), pat("sail", -.14, .14, .16, .32, CR), pat("yard", -.17, .17, .315, .345, BR, .008),
             box("stripe", [0, .24, .040], [.042, .16, .012], RD, repeat=lin(3, 1, 1, .09)),
             box("shield", [0, .075, .044], [.040, .040, .012], RD, rotate=[0, 0, 45], repeat=lin(4, 1, 1, .075))]
        k += [spl(f"sea{j}", [(-.26+.065*q, -.01-.035*j+(.022 if q % 2 else 0), .028, .013) for q in range(9)], (CR, BL)[j]) for j in range(2)]
        return grp(n, k, at=[0, y, 0])
    cl += [ship("ship1", 1.48, 1), ship("ship2", .47, -1)]
    def tree(n, x, h):
        k = [pat("trunk", -.018, .018, 0, h*.8, CR, .002)]
        for j in range(3):
            y = h*(.34+.22*j); w = .10-.022*j
            k += [spl(f"br{j}", [(-w, y+.065, .03, .017), (-w*.55, y+.01, .03, .019), (0, y-.01, .03, .02), (w*.55, y+.01, .03, .019), (w, y+.065, .03, .017)], GR if j else "#6c8a42")]
        k += [E("top", (0, h*.90, .024), (.075, .11, .035), "#6c8a42"), pat("r1", -.09, .09, -.005, .022, BR)]
        return grp(n, k, at=[x, 1.025, 0])
    cl += [tree("t0", -.205, .35), tree("t1", 0, .37), tree("t2", .205, .35)]
    for i in range(9):
        x = -.33+.0825*i
        cl += [spl(f"fr{i}", [(x, y0+.03, 0, .022), (x, .115, .004, .018)], CR if i % 2 else OC), E(f"tas{i}", (x, .075, .002), (.056, .15, .045), CR if i % 2 else OC)]
    wood = [cyl("rod", [0, 2.05, 0], .040, W+.20, BR, axis="x", round=.2), E("knob", (W/2+.12, 2.05, 0), (.10, .11, .11), "#7a4a2c", mirror="x"),
            cyl("collar", [W/2+.065, 2.05, 0], .055, .03, "#7a4a2c", axis="x", round=.3, mirror="x")]
    rope = [spl("cord", [(-W/2-.03, 2.07, 0, .022), (-.02, 2.34, 0, .022)], "#b0905c"), spl("cord2", [(.02, 2.34, 0, .022), (W/2+.03, 2.07, 0, .022)], "#b0905c"),
            tor("loop", (0, 2.355, 0), .035, .022, "#b0905c")]
    about = "Mass: a long woven wall hanging on a turned rod with a hanging cord: dark blue ground, red borders with diamonds, two longships with striped sails over wave lines, a row of three trees between patterned bands, and a tasselled fringe. No runes."
    return about, tags("tapestry", ["wall hanging", "viking tapestry", "banner", "woven rug wall", "norse cloth"], "wall", {"Cloth": M("wool", hollow=True), "Wood": M("lumber"), "Rope": M("rope")}, setting=["home", "palace"]), \
        [L("Cloth", cl, .95), L("Wood", wood, .65), L("Rope", rope, .9)]

# ================================================================ PART 2
def wheel(n, x, z, R, W, WD, IR):
    return grp(n, [grp("rim", [cyl("o", [0, 0, 0], R, .11, W, axis="z", round=.12), cyl("i", [0, 0, 0], R-.10, .4, WD, axis="z", mode="sub")]),
                   grp("felloes", [box("j", [0, 0, 0], [.014, .14, .3], WD)], repeat=rad(6, R-.05, "z"), mode="seam", blend=.012),
                   grp("spokes", [cyl("s", [0, 0, 0], .034, R-.12, W, round=.2)], repeat=rad(10, (R-.06)/2, "z")),
                   cyl("hub", [0, 0, 0], .12, .22, WD, axis="z", round=.3), cyl("nose", [0, 0, 0], .075, .30, W, axis="z", round=.3),
                   cyl("pin", [0, 0, 0], .032, .36, IR, axis="z", round=.3)], at=P(x, R, z))

@design("norse/props/vehicles/cart_oseberg")
def cart():
    W, WL, WD, DK, IR = "#7a4a2c", "#9c6a3e", "#553320", "#321d12", "#565a5f"
    R, ZW, XW, FY = .50, .76, .80, 1.30
    def hull(n, g, c, **k): return E(n, (0, FY, 0), (2.34+2*g, 1.16+2*g, 1.14+2*g), c, **k)
    body = [hull("shell", 0, W), bx("open", -2, 2, FY, 3, -1, 1, W, 0, mode="sub"), hull("hollow", -.075, WD, mode="sub")]
    for j, y in enumerate((.99, 1.15)):
        body.append(box(f"strake{j}", [0, y, 0], [3, .02, 2], DK, mode="seam", blend=.022))
    body.append(grp("rail", [hull("o", .045, WL), hull("i", -.085, WL, mode="sub"), bx("cut", -2, 2, FY-.045, FY+.045, -1, 1, WL, 0, mode="intersect")]))
    # end boards with a carved boss
    for sg in (1, -1):
        body += [E(f"boss{sg}", (sg*1.165, 1.16, 0), (.11, .22, .22), WL), E(f"eye{sg}", (sg*1.21, 1.19, .05), (.05, .06, .06), DK)]
        body.append(grp(f"end{sg}", [spl("curl", [(sg*1.10, 1.28, 0, .060), (sg*1.27, 1.42, 0, .052), (sg*1.30, 1.56, 0, .043), (sg*1.21, 1.62, 0, .036), (sg*1.14, 1.56, 0, .031), (sg*1.18, 1.50, 0, .024)], WL)]))
    # carved interlace band on both sides: two crossing strands with knots
    def surf(x, y, g=.012):
        k = 1-(x/1.17)**2-((y-FY)/.58)**2
        return (.57)*math.sqrt(max(0, k))+g
    for j, ph in enumerate((0, 180)):
        pts = []
        for i in range(29):
            x = -.90+1.80*i/28; y = 1.07+.095*sn(i*360/9.33+ph)
            pts.append((x, y, surf(x, y), .024))
        body.append(grp(f"strand{j}", [spl("s", pts, WL)], mirror="z"))
    body += [E(f"knot{i}", (x, 1.07, surf(x, 1.07, .006)), (.085, .085, .05), WL, mirror="z") for i, x in enumerate((-.62, -.21, .21, .62))]
    # cradles under the body, rising into carved heads at the four corners
    frame = []
    for sg in (1, -1):
        x = sg*.62
        cr = [spl("arm", [(x, .74, 0, .085), (x, .80, .34, .08), (x, 1.02, .55, .072), (x, 1.34, .62, .065), (x, 1.56, .68, .06)], WL),
              E("head", (x, 1.63, .715), (.19, .21, .22), WL), E("snout", (x, 1.585, .82), (.12, .10, .13), W), E("brow", (x, 1.675, .80), (.17, .055, .07), WD),
              E("eye", (x+.055, 1.645, .805), (.05, .05, .05), "#d9c394"), E("eye2", (x-.055, 1.645, .805), (.05, .05, .05), "#d9c394"),
              E("ear", (x+.07, 1.73, .66), (.06, .12, .07), WD), E("ear2", (x-.07, 1.73, .66), (.06, .12, .07), WD),
              box("mouth", [x, 1.565, .87], [.2, .018, .12], DK, mode="sub")]
        frame.append(grp(f"cradle{sg}", cr, mirror="z"))
        frame.append(bx(f"bolster{sg}", x-.08, x+.08, .60, .78, -.20, .20, WD, .25))
        frame.append(rod(f"prop{sg}", (sg*XW, R, 0), (x, .68, 0), .075, WD))
        frame.append(cyl(f"axle{sg}", [sg*XW, R, 0], .062, 2*ZW, WD, axis="z", round=.2))
        frame.append(bx(f"axbed{sg}", sg*XW-.09, sg*XW+.09, R-.03, R+.13, -.50, .50, W, .2))
    frame += [bx("reach", -.84, .84, .49, .60, -.065, .065, W, .25),
              spl("shaft_l", [(.82, .52, .34, .045), (1.20, .50, .16, .05), (1.55, .52, 0, .065)], WL), spl("shaft_r", [(.82, .52, -.34, .045), (1.20, .50, -.16, .05), (1.55, .52, 0, .065)], WL),
              spl("pole", [(1.50, .52, 0, .068), (2.10, .60, 0, .058), (2.52, .76, 0, .05)], WL),
              E("pole_head", (2.56, .80, 0), (.17, .14, .12), W), E("pole_eye", (2.59, .83, .055), (.045, .045, .03), DK, mirror="z"),
              rod("yoke", (2.34, .70, -.42), (2.34, .70, .42), .045, WD), E("yoke_end", (2.34, .70, .43), (.11, .11, .09), W, mirror="z")]
    iron = [box(f"stud{i}", [x, FY+.05, z], [.05, .05, .05], IR, round=.6, mirror="z") for i, (x, z) in enumerate(((.0, .575), (.35, .545), (.70, .46), (-.35, .545), (-.70, .46)))]
    layers = [L("Wood", body, .7), L("Wood_frame", frame, .7), L("Iron", iron, .5, 1)]
    mats = {"Wood": M("oak", "carved"), "Wood_frame": M("oak", "carved"), "Iron": M("iron")}; parts = {}
    for k, sx, sz in (("fl", 1, 1), ("fr", 1, -1), ("bl", -1, 1), ("br", -1, -1)):
        n = f"Wood_wheel_{k}"; layers.append(L(n, [wheel("w", sx*XW, sz*ZW, R, W, WD, DK)], .75)); mats[n] = M("oak")
        parts["wheel_"+k] = {"layers": [n], "joint": "spin", "pivot": [sx*XW, R, sz*ZW], "axis": [0, 0, 1]}
    about = "Mass: the Oseberg wagon: a rounded boat-shaped body, hollow, with strake seams, a rail, curled ends and a two-strand interlace, resting in two curved cradles that end in four carved beast heads. Under it axles, a reach, a forked shaft with a headed pole and yoke, four spoked wheels."
    return about, tags("cart", ["wagon", "viking wagon", "oseberg cart", "ceremonial cart", "carriage"], "ground", mats, parts=parts, setting=["village"]), layers

# ---------------------------------------------------------------- ski
@design("norse/props/travel/ski_pair_poles")
def ski():
    W, WL, WD, LE, LD = "#8a5a32", "#b98d5a", "#54341e", "#7a4527", "#4d2a17"
    plank = [grp("body", [bx("o", -.075, .075, .03, 2.02, -.028, .028, W, .25),
                          box("point", [.115, 2.0, 0], [.09, .62, .2], W, mode="sub", rotate=[0, 0, 11], mirror="x")]),
             grp("tip", [spl("t", [(0, 1.93, 0, .040), (0, 2.14, .006, .033), (0, 2.28, .05, .026), (0, 2.34, .12, .020)], W), E("knob", (0, 2.345, .135), (.055, .055, .055), WD)]),
             bx("tail_round", -.064, .064, 0, .10, -.028, .028, W, .5),
             box("ridge", [0, 1.02, .030], [.026, 1.55, .022], WL, round=.6),
             box("score", [.045, 1.05, .033], [.012, 1.4, .02], WD, mode="sub", mirror="x")]
    for i, y in enumerate((.22, 1.80)):
        plank += [box(f"inlay{i}", [0, y, .032], [.055, .055, .016], WD, rotate=[0, 0, 45]), box(f"inlay_b{i}", [0, y+.11*(1 if i else -1), .032], [.038, .038, .016], WD, rotate=[0, 0, 45])]
    strap = [bx("foot_rest", -.075, .075, .93, 1.20, .02, .058, LD, .3),
             grp("toe", [cyl("o", [0, 1.20, .035], .088, .075, LE, round=.2), cyl("i", [0, 1.20, .035], .060, .3, LE, mode="sub"), bx("front", -.2, .2, 1.0, 1.4, .03, .2, LE, 0, mode="intersect")]),
             spl("heel", [(.066, 1.19, .06, .022), (.082, 1.03, .072, .022), (.055, .91, .085, .022), (0, .87, .09, .022), (-.055, .91, .085, .022), (-.082, 1.03, .072, .022), (-.066, 1.19, .06, .022)], LE),
             bx("tie", -.092, .092, 1.03, 1.075, .0, .075, LE, .3), bx("buckle", -.028, .028, 1.022, 1.082, .06, .095, "#b08d3f", .2),
             bx("lace", -.085, .085, 1.215, 1.245, .02, .10, LD, .4)]
    a, b = (.46, .02, .16), (-.055, 2.02, .075)
    at = lambda t: [a[i]+(b[i]-a[i])*t for i in range(3)]
    pole = [rod("shaft", a, b, .029, WL), E("grip_end", at(1.015), (.085, .09, .085), WD), spl("grip", [(*at(.86), .040), (*at(.96), .040)], LE),
            flat("basket", tuple(at(.11)), .085, .022, WD), rod("cross", (at(.11)[0]-.085, at(.11)[1], at(.11)[2]), (at(.11)[0]+.085, at(.11)[1], at(.11)[2]), .018, WD),
            spl("point", [(*at(.03), .026), (*at(-.004), .012)], "#565a5f")]
    about = "Mass: one long wooden ski standing upright, pointed curled tip with a knob, round tail, raised centre ridge, two scored lines and inlaid diamonds, leather toe loop, heel strap and buckle. One staff with leather grip and snow ring leans across it. The second ski comes from the set."
    return about, tags("ski", ["skis", "wooden skis", "snow skis", "ski and pole", "viking skis"], "held", {"Wood": M("pine"), "Leather": M("leather"), "Wood_pole": M("lumber")},
                       parts={"pole": {"layers": ["Wood_pole"], "joint": "loose"}}, setting=["mountain", "village"]), [L("Wood", plank, .6), L("Leather", strap, .75), L("Wood_pole", pole, .7)]

# ---------------------------------------------------------------- horn on a stand
@design("norse/props/tableware/drinking_horn_stand")
def horn_stand():
    H1, H2, H3, SI, IR = "#8a7256", "#c2ab84", "#4a3a2c", "#c0c4c8", "#4a4e54"
    path = [(-.165, .185, .014), (-.14, .14, .019), (-.085, .115, .027), (-.01, .125, .037), (.06, .175, .047), (.10, .25, .055), (.118, .335, .061)]
    horn = [spl("horn", [(x, y, 0, r) for x, y, r in path], H1),
            spl("dark_end", [(x, y, 0, r*1.03) for x, y, r in path[:3]], H3), spl("pale_lip", [(x, y, 0, r*1.02) for x, y, r in path[-2:]], H2),
            bx("trim", -.3, .3, .352, .6, -.2, .2, H2, 0, mode="sub"),
            cyl("mouth", [.118, .352, 0], .046, .040, "#3a2c1c", mode="sub")]
    silver = [flat("rim", (.117, .352, 0), .056, .0105, SI), flat("rim2", (.114, .318, 0), .0625, .006, SI),
              box("rim_stud", [.115, .335, 0], [.016, .016, .016], SI, round=.6, repeat=rad(12, .061)),
              grp("mid", [cyl("o", [0, 0, 0], .0435, .024, SI, round=.3), cyl("i", [0, 0, 0], .034, .1, SI, mode="sub")], at=[.03, .148, 0], rotate=[0, 0, -55]),
              spl("cap", [(-.155, .167, 0, .022), (-.167, .19, 0, .0175), (-.175, .212, 0, .012)], SI), E("tip_ball", (-.177, .222, 0), (.033, .033, .033), SI)]
    iron = []
    for k in range(3):
        a = k*120+90
        iron.append(spl(f"leg{k}", [(.012*sn(a), .05, .012*cs(a), .013), (.07*sn(a), .028, .07*cs(a), .0125), (.115*sn(a), .012, .115*cs(a), .012)], IR))
        iron.append(E(f"foot{k}", (.12*sn(a), .014, .12*cs(a)), (.034, .028, .034), IR))
    for k in range(2):
        iron.append(spl(f"twist{k}", [(.012*sn(k*180+i*60), .045+i*.0065, .012*cs(k*180+i*60), .0115) for i in range(11)], IR))
    iron += [E("knot", (0, .045, 0), (.05, .035, .05), IR),
             spl("yoke_l", [(0, .105, 0, .012), (-.02, .12, .042, .0105), (-.01, .148, .044, .0105)], IR), spl("yoke_r", [(0, .105, 0, .012), (-.02, .12, -.042, .0105), (-.01, .148, -.044, .0105)], IR),
             grp("cradle", [cyl("o", [0, 0, 0], .051, .018, IR), cyl("i", [0, 0, 0], .0385, .1, IR, mode="sub")], at=[-.006, .127, 0], rotate=[0, 0, -76]),
             spl("back", [(.0, .04, -.0, .012), (.08, .09, 0, .0105), (.135, .18, 0, .0105), (.155, .26, 0, .0105)], IR),
             spl("hook_l", [(.155, .26, 0, .0105), (.125, .28, .055, .0105), (.09, .275, .048, .0105)], IR), spl("hook_r", [(.155, .26, 0, .0105), (.125, .28, -.055, .0105), (.09, .275, -.048, .0105)], IR)]
    about = "Mass: a curved drinking horn, dark at the tip and pale at the lip, hollow mouth, resting in a wrought iron stand of three feet, a twisted stem, a cradle and a back arm with two hooks. Silver rim with studs, a mid band and a tip cap. Empty, ale socket."
    return about, tags("drinking_horn", ["horn cup", "viking horn", "mead horn", "horn on stand", "ale horn"], "surface", {"Horn": M("horn", "polished", hollow=True), "Silver": M("silver"), "Iron": M("wrought_iron")},
                       sockets={"ale": sock("ale", (.118, .325, 0), .085)}, parts={"horn": {"layers": ["Horn", "Silver"], "joint": "loose"}}, setting=["tavern", "palace"]), [L("Horn", horn, .35), L("Silver", silver, .3, 1), L("Iron", iron, .55, 1)]

# ---------------------------------------------------------------- spruce
@design("norse/props/plants/tree_spruce_snow")
def spruce():
    G = ("#2f5138", "#3b6344", "#25432f"); SN, SN2 = "#eef3f8", "#dce6f0"
    rng = random.Random(14)
    wood = [turn("trunk", [(.001, -2.9), (.30, -2.88), (.19, -2.3), (.15, -.5), (.04, 2.4), (.001, 2.9)], "#6b4a35", at=(0, 2.9, 0))]
    for i in range(5):
        a = i*72+15
        wood.append(spl(f"root{i}", [(.08*sn(a), .35, .08*cs(a), .12), (.30*sn(a), .09, .30*cs(a), .08), (.55*sn(a), .03, .55*cs(a), .035)], "#6b4a35"))
    nd, snow = [], []
    tiers = [(1.20, 1.85, 9), (1.95, 1.62, 9), (2.65, 1.40, 8), (3.32, 1.18, 8), (3.95, .96, 7), (4.52, .76, 7), (5.05, .56, 6), (5.52, .38, 5)]
    for t, (y, R, n) in enumerate(tiers):
        dr = R*.34
        nd.append(turn(f"skirt{t}", [(.001, -.22), (R*.50, -.20), (R*.58, -.12), (R*.30, .15), (.001, .52 if t < 7 else .42)], G[2], at=(0, y, 0)))
        for i in range(n):
            a = 360*i/n+t*23+rng.uniform(-9, 9); r = R*rng.uniform(.88, 1.08); dy = rng.uniform(-.07, .07)
            w = max(.09, r*.17)
            br = [spl("b", [(0, .24, 0, w*.55), (r*.45, .05, 0, w), (r*.78, -dr*.72, 0, w*.72), (r, -dr*.62, 0, .045)], G[i % 2]),
                  E("side", (r*.55, -dr*.30, w*.75), (r*.46, w*.75, w*1.2), G[(i+1) % 2], rotate=[0, -32, -18]),
                  E("side2", (r*.55, -dr*.30, -w*.75), (r*.46, w*.75, w*1.2), G[(i+1) % 2], rotate=[0, 32, -18])]
            nd.append(grp(f"br{t}_{i}", br, at=P(0, y+dy, 0), rotate=[0, r4(a), 0]))
            sw = [spl("s", [(r*.22, .22+w*.45, 0, w*.45), (r*.50, .05+w*.80, 0, w*.82), (r*.78, -dr*.70+w*.62, 0, w*.55), (r*.92, -dr*.66+w*.30, 0, .038)], SN if i % 2 else SN2, blend=.03)]
            snow.append(grp(f"sn{t}_{i}", sw, at=P(0, y+dy, 0), rotate=[0, r4(a), 0]))
    nd.append(spl("leader", [(0, 5.55, 0, .17), (.02, 6.05, 0, .085), (0, 6.5, 0, .02)], G[1]))
    snow += [E("cap", (.01, 6.12, 0), (.24, .30, .24), SN), E("cap2", (0, 5.84, .05), (.38, .22, .36), SN2),
             E("ground", (0, .06, 0), (1.5, .16, 1.4), SN2), E("ground2", (.45, .06, .35), (.8, .13, .7), SN)]
    about = "Mass: a tall spruce: a tapering trunk on short roots, eight tiers of separate drooping boughs with upturned tips round dark inner cones, a thick pad of snow on every bough, a snow-capped leader and a drift at the foot."
    return about, tags("tree", ["spruce", "snowy pine", "fir tree", "christmas tree", "winter tree", "conifer"], "ground", {"Wood": M("log"), "Leaf": M("leaf", hollow=True), "Snow": M("snow")}, setting=["forest", "mountain"]), \
        [L("Wood", wood, .9), L("Leaf", nd, .85), L("Snow", snow, .7)]

# ---------------------------------------------------------------- porridge
@design("norse/props/food/porridge_bowl")
def porridge():
    W, WL, WD = "#8a5a32", "#a87444", "#5a371f"
    bowl = [turn("body", [(.001, 0), (.11, .001), (.12, .012), (.118, .022), (.165, .038), (.21, .068), (.235, .10), (.248, .14), (.250, .165), (.242, .175), (.001, .176)], W),
            turn("hollow", [(.001, .048), (.12, .052), (.18, .075), (.212, .11), (.224, .16), (.224, .24)], WD, mode="sub"),
            flat("lip", (0, .170, 0), .237, .010, WL), flat("line", (0, .128, 0), .2465, .007, WD, mode="sub"),
            grp("notches", [box("n", [0, 0, 0], [.021, .021, .032], WD, rotate=[0, 0, 45], repeat=rad(30, .2485))], at=[0, .148, 0], mode="sub")]
    C, CL = "#d8bd86", "#e8d2a0"
    food = [turn("fill", [(.001, .05), (.12, .055), (.18, .078), (.212, .112), (.220, .140), (.19, .150), (.12, .160), (.07, .163), (.001, .165)], C)]
    rng = random.Random(2)
    for i in range(54):
        t = (i+.5)/54; r = .072+.135*math.sqrt(t); a = i*137.5
        food.append(E(f"g{i}", (r*sn(a), .166-.030*t*t+rng.uniform(-.004, .002), r*cs(a)), (.030, .017, .020), (CL, "#cfae74", CL)[i % 3], rotate=[0, rng.randint(0, 180), rng.randint(-12, 12)], blend=.006))
    food.append(flat("swirl", (0, .164, 0), .074, .011, CL))
    butter = [E("pool", (0, .164, 0), (.135, .018, .12), "#f2c236"), E("pool2", (.035, .163, .02), (.08, .016, .07), "#f2c236", blend=.012),
              box("pat", [-.008, .179, -.006], [.058, .030, .050], "#f7dc6a", round=.4, rotate=[3, 25, -4])]
    about = "Mass: a turned wooden bowl with a foot, a lip bead, a groove and a row of notches, hollow and filled with thick barley porridge: a heaped surface with grains, a melting butter eye with a pat in the middle. The spoon is left out (its own asset)."
    return about, tags("porridge", ["bowl of porridge", "oatmeal", "gruel", "barley porridge", "breakfast"], "surface", {"Wood": M("lumber", "carved", hollow=True), "Food": M("food"), "Butter": M("butter")}, scale=2, setting=["kitchen", "home"]), \
        [L("Wood", bowl, .6), L("Food", food, .85), L("Butter", butter, .3)]

# ---------------------------------------------------------------- three faces
@design("celtic/props/statues/statue_head_three_faced")
def three_heads():
    C, CL, CD, DK = "#9a978a", "#aeab9d", "#77746a", "#4a4842"
    s = [bx("base", -.13, .13, 0, .055, -.13, .13, CD, .12), turn("neck", [(.001, .04), (.105, .045), (.085, .08), (.09, .125), (.001, .13)], C),
         E("skull", (0, .255, 0), (.29, .32, .29), C)]
    face = [E("plane", (0, .235, .095), (.20, .25, .12), CL, blend=.015),
            spl("brow", [(.002, .292, .156, .014), (.04, .305, .158, .0165), (.082, .287, .128, .013)], CL),
            E("socket", (.043, .268, .160), (.066, .040, .036), CD, mode="sub"),
            E("eye", (.043, .267, .139), (.054, .030, .030), CL), box("lid", [.043, .267, .156], [.046, .0085, .016], DK, mode="sub"),
            spl("nose", [(.001, .296, .155, .011), (.001, .225, .178, .0185)], CL), E("nostril", (.015, .222, .167), (.026, .020, .022), CL),
            spl("moustache", [(.004, .202, .166, .0125), (.042, .196, .158, .012), (.075, .166, .130, .010)], C),
            box("mouth", [.022, .178, .158], [.052, .0095, .05], DK, mode="sub"),
            E("chin", (.001, .135, .128), (.092, .055, .06), CL)]
    for i in range(3):
        s.append(grp(f"face{i}", [grp("half", face, mirror="x")], rotate=[0, 120*i, 0]))
        s.append(grp(f"div{i}", [spl("lock", [(0, .40, .02, .016), (0, .345, .128, .018), (0, .27, .142, .016), (0, .19, .135, .015), (0, .13, .105, .013)], CD)], rotate=[0, 60+120*i, 0]))
    s.append(E("hair", (0, .355, 0), (.265, .155, .265), C, blend=.012))
    s.append(grp("comb", [grp(f"g{i}", [box("g", [0, .427, .085], [.0095, .045, .115], DK, rotate=[18, 0, 0])], rotate=[0, 24*i, 0]) for i in range(15)], mode="sub"))
    s.append(E("knob", (0, .432, 0), (.07, .032, .07), CL))
    about = "Mass: one round stone head on a short neck and square foot with three calm faces at 120 degrees: heavy brow, lidded eyes, long nose, moustache over a slit mouth, chin; a lock of hair between neighbours and a combed cap on top."
    return about, tags("statue", ["three faced head", "celtic head", "stone head", "idol", "carved head"], "ground", {"Stone": M("sandstone", "carved")}, depicts="head", setting=["temple", "ruins"]), [L("Stone", s, .9)]

# ---------------------------------------------------------------- hoard
@design("celtic/props/decor/cup_hoard_gold")
def hoard():
    G1, G2, G3 = "#d3a63c", "#e8c25a", "#a87c28"; PO, PD = "#5a4638", "#33251c"
    pot_k = [turn("body", [(.001, 0), (.085, .002), (.115, .025), (.155, .09), (.162, .15), (.145, .215), (.10, .262), (.092, .285), (.118, .315), (.115, .325)], PO),
             turn("in", [(.001, .02), (.09, .035), (.135, .10), (.14, .16), (.12, .22), (.075, .27), (.085, .34)], PD, mode="sub"),
             flat("rim", (0, .318, 0), .112, .014, PO), flat("band", (0, .215, 0), .147, .009, "#7d6450"), flat("band2", (0, .235, 0), .135, .007, "#7d6450"),
             grp("teeth", [box("t", [0, 0, 0], [.024, .024, .03], "#8d705a", rotate=[0, 0, 45], repeat=rad(16, .156))], at=[0, .178, 0])]
    pot = [grp("tipped", pot_k, at=[-.29, .15, -.07], rotate=[0, 20, -76])]
    gold = [E("heap", (.06, .0, .02), (.38, .13, .30), G3), E("heap_b", (-.005, .055, -.01), (.20, .16, .16), G3, blend=.04), E("neck_heap", (-.02, .085, -.04), (.12, .09, .11), G3, blend=.03),
            E("spill", (.15, .0, .10), (.22, .08, .18), G3, blend=.03), E("rise", (.095, .04, .075), (.17, .11, .11), G3, blend=.025)]
    rng = random.Random(7)
    def coin(n, x, y, z, rx, rz, c, r=.030): return grp(n, [cyl("d", [0, 0, 0], r, .014, c, round=.3), cyl("dot", [0, .007, 0], r*.5, .008, G3, mode="sub")], at=P(x, y, z), rotate=[rx, 0, rz])
    def hy(x, z):
        best = 0
        for (cx, cy, cz, a, b, c) in ((.06, 0, .02, .19, .065, .15), (-.005, .055, -.01, .10, .08, .08), (.15, 0, .10, .11, .04, .09), (-.02, .085, -.04, .06, .045, .055), (.095, .04, .075, .085, .055, .055)):
            k = 1-((x-cx)/a)**2-((z-cz)/c)**2
            if k > 0: best = max(best, cy+b*math.sqrt(k))
        return best
    i = 0
    while i < 62:
        x, z = rng.uniform(-.10, .26), rng.uniform(-.13, .19)
        h = hy(x, z)
        if h < .012: continue
        dx = (hy(x+.015, z)-hy(x-.015, z))/.03; dz = (hy(x, z+.015)-hy(x, z-.015))/.03
        gold.append(coin(f"c{i}", x, h+.002, z, r4(max(-40, min(40, math.degrees(math.atan(dz))+rng.uniform(-12, 12)))), r4(max(-40, min(40, -math.degrees(math.atan(dx))+rng.uniform(-12, 12)))), (G1, G2, G1)[i % 3])); i += 1
    for j, (x, z) in enumerate(((.29, .02), (.235, .185), (.08, .20), (-.04, .16), (.30, .11))):
        gold.append(coin(f"l{j}", x, .008, z, 0, 0, (G1, G2)[j % 2], .032))
        gold.append(E(f"lb{j}", (x*.92, .004, z*.92), (.07, .014, .07), G3))
    # torc: a twisted open ring with knob ends
    torc = [spl(f"strand{k}", [(.078*cs(a)+.012*cs(a)*cs(a*9+k*180), .012*sn(a*9+k*180), .078*sn(a)+.012*sn(a)*cs(a*9+k*180), .0115) for a in range(-58, 239, 8)], (G2, G1)[k]) for k in range(2)]
    torc += [E(f"end{k}", (.078*cs(a), 0, .078*sn(a)), (.038, .038, .038), G2) for k, a in enumerate((-60, 240))]
    gold.append(grp("torc", torc, at=[.165, .072, -.045], rotate=[-14, 20, -10]))
    def cup(n, at, rot, s=1.0):
        return grp(n, [turn("b", [(.001, 0), (.042*s, .002), (.040*s, .014), (.012*s, .026), (.010*s, .065*s), (.028*s, .080*s), (.048*s, .112*s), (.052*s, .155*s), (.050*s, .158*s)], G2),
                       turn("in", [(.001, .085*s), (.030*s, .095*s), (.040*s, .13*s), (.042*s, .18*s)], G3, mode="sub"), flat("lip", (0, .154*s, 0), .050*s, .0075, G1), flat("knop", (0, .045*s, 0), .015*s, .0095, G1)], at=P(*at), rotate=list(rot))
    gold += [cup("cup", (.025, .07, -.085), (-12, 0, -8), 1.05), cup("cup2", (.245, .022, .10), (0, -30, -96), .85)]
    boat = [E("hull", (0, 0, 0), (.21, .075, .080), G2), bx("open", -.2, .2, .004, .2, -.1, .1, G2, 0, mode="sub"), E("hollow", (0, .006, 0), (.175, .052, .056), G3, mode="sub"),
            spl("prow", [(.092, -.006, 0, .013), (.118, .028, 0, .011), (.112, .050, 0, .010)], G2), spl("stern", [(-.092, -.006, 0, .013), (-.118, .028, 0, .011), (-.112, .050, 0, .010)], G2),
            rod("mast", (0, -.02, 0), (0, .085, 0), .010, G1), rod("yard", (-.05, .068, 0), (.05, .068, 0), .010, G1),
            box("thwart", [0, .0, 0], [.014, .012, .068], G1, repeat=lin(2, 1, 1, .09))]
    gold.append(grp("boat", up(boat, 1.12), at=[.095, .122, .085], rotate=[8, 8, 5]))
    about = "Mass: a dark clay jar lying tipped on its side, its mouth pouring a solid mound of coins with loose coins lying on and round it; on the mound a twisted torc, a small golden boat with a mast, a footed cup, and a second cup fallen over."
    return about, tags("treasure", ["gold hoard", "pot of gold", "celtic gold", "treasure pot", "loot", "coins"], "surface", {"Terracotta": M("terracotta", hollow=True), "Gold": M("gold")}, setting=["dungeon", "ruins"]), \
        [L("Terracotta", pot, .6), L("Gold", gold, .28, 1)]

# ---------------------------------------------------------------- yew
@design("celtic/props/plants/tree_yew_ancient")
def yew():
    BK, BK2, BD = "#8a4a36", "#a15c42", "#5c2e22"; G = ("#27432a", "#335233", "#1d3522")
    w = []
    for s in (1, -1):
        trunk = [spl("main", [(s*.55, 0, .02, .44), (s*.74, .65, .0, .33), (s*.86, 1.35, -.02*s, .30), (s*.66, 2.15, .02, .29), (s*.22, 2.75, 0, .34), (s*.05, 3.2, 0, .30)], BK, .05),
                 spl("rib1", [(s*.80, .05, .42, .17), (s*.88, .8, .25, .13), (s*.93, 1.5, .18, .14), (s*.55, 2.3, .24, .13), (-s*.08, 2.85, .24, .12), (-s*.30, 3.3, .18, .09)], BK2, .02),
                 spl("rib2", [(s*.66, .05, -.45, .18), (s*.70, .7, -.28, .12), (s*1.02, 1.3, -.10, .13), (s*.80, 2.1, -.22, .12), (s*.25, 2.75, -.26, .13), (s*.02, 3.4, -.12, .10)], BK2, .02),
                 spl("rib3", [(s*.28, .05, .38, .15), (s*.52, .6, .20, .10), (s*.62, 1.25, .12, .08), (s*.45, 2.0, .18, .09), (s*.12, 2.55, .2, .11)], BD, .03),
                 E("burl", (s*1.02, 1.05+.45*(s < 0), .06), (.34, .46, .34), BK, blend=.06),
                 spl("furrow", [(s*.72, .3, .40, .035), (s*.93, 1.1, .30, .032), (s*.78, 2.0, .34, .035), (s*.34, 2.65, .34, .025)], BD, mode="sub"),
                 spl("root", [(s*.6, .35, .1, .22), (s*1.05, .09, .28, .13), (s*1.5, .03, .42, .05)], BK, .06),
                 spl("root2", [(s*.5, .35, -.2, .2), (s*.85, .08, -.68, .11), (s*1.0, .02, -1.05, .045)], BK, .06),
                 spl("root3", [(s*.4, .28, .25, .17), (s*.35, .06, .75, .09), (s*.55, .02, 1.02, .04)], BK, .05)]
        w.append(grp(f"half{s}", trunk))
    tips = [(-2.0, 3.75, .3), (2.05, 3.6, .1), (-.9, 4.55, 1.1), (1.0, 4.65, -1.0), (.5, 4.0, 1.7), (-.55, 4.0, -1.65), (-1.35, 4.6, -.6), (1.35, 4.55, .75)]
    for i, (x, y, z) in enumerate(tips):
        w.append(spl(f"limb{i}", [(x*.12, 2.95, z*.1, .22), (x*.55, 3.25+(y-3.2)*.35, z*.55, .13), (x, y-.15, z, .055)], BK if i % 2 else BK2, .04))
    w += [spl("lead", [(0, 3.0, 0, .27), (-.12, 4.1, .1, .15), (.05, 5.3, 0, .06)], BK, .04), spl("stub", [(.8, 1.7, .1, .15), (1.25, 2.0, .25, .09), (1.4, 2.35, .28, .05)], BK, .03)]
    pads = [((x, y+.12, z), .92) for x, y, z in tips]+[((0, 5.3, 0), 1.35), ((-1.1, 5.0, .35), 1.0), ((1.05, 5.05, -.15), 1.0), ((.05, 4.75, 1.05), 1.0), ((0, 4.8, -1.05), 1.0), ((0, 4.15, .35), .9), ((.1, 5.9, -.05), .75)]
    leaf = [pad(f"pad{i}", at, r, G, i+4, .60) for i, (at, r) in enumerate(pads)]
    rng = random.Random(31); berry = []
    for i, ((x, y, z), r) in enumerate(pads):
        for j in range(4):
            a = rng.uniform(0, 360); rr = r*rng.uniform(.55, .9)
            berry.append(E(f"b{i}_{j}", (x+rr*sn(a), y+r*.60*.30*(1-rr/r)+r*.11, z+rr*cs(a)), (.14, .14, .14), "#c0282c" if j % 2 else "#d8433a"))
    about = "Mass: an ancient yew: a fluted red-brown trunk split in two twisted halves that part into an opening one can look through and join again above, burls, furrows and spreading roots; heavy limbs carry a broad dark crown of dense leaf masses dotted with red berries."
    return about, tags("tree", ["yew", "ancient yew", "hollow tree", "old tree", "sacred tree"], "ground", {"Wood": M("log"), "Leaf": M("leaf", hollow=True), "Fruit": M("fruit")}, setting=["forest", "graveyard"]), \
        [L("Wood", w, .92), L("Leaf", leaf, .85), L("Fruit", berry, .5)]

# ---------------------------------------------------------------- rowan
@design("celtic/props/plants/rowan_berries")
def rowan():
    BK, BK2 = "#7d7366", "#94897a"; G = ("#5b8a34", "#74a544", "#477028")
    rng = random.Random(5)
    w = [E("foot", (0, .06, 0), (.75, .26, .65), "#5f574c")]
    stems = [((.05, 0, .02), (.12, 1.2, .0), (-.05, 2.3, .06), (.02, 3.3, 0), (0, 4.15, -.02), .15),
             ((-.14, 0, .06), (-.42, 1.0, .14), (-.62, 2.0, .2), (-.9, 2.9, .28), (-1.15, 3.45, .3), .11),
             ((.14, 0, -.08), (.45, .9, -.2), (.72, 1.9, -.28), (.95, 2.9, -.3), (1.1, 3.65, -.32), .11)]
    for i, (a, b, c, d, e, r) in enumerate(stems):
        w.append(spl(f"stem{i}", [(*a, r), (*b, r*.8), (*c, r*.65), (*d, r*.45), (*e, .03)], BK if i else BK2, .03))
    limbs = [((-.02, 2.2, .05), (.45, 3.0, .7)), ((0, 2.6, .03), (-.3, 3.5, -.75)), ((.02, 3.1, 0), (.55, 3.85, .25)), ((0, 3.0, 0), (-.55, 4.0, .15)),
             ((-.6, 2.0, .2), (-1.25, 2.6, -.2)), ((.72, 1.9, -.28), (1.3, 2.6, .25)), ((-.8, 2.7, .26), (-.6, 3.2, .85))]
    for i, (a, b) in enumerate(limbs):
        m = [(a[k]+b[k])/2 for k in range(3)]; m[1] += .12
        w.append(spl(f"limb{i}", [(*a, .065), (*m, .045), (*b, .025)], BK2 if i % 2 else BK, .02))
    ends = [s[4] for s in stems]+[b for a, b in limbs]
    leaf = []
    def spray(n, at, yaw, el, ln, col):
        g = [spl("rib", [(0, 0, 0, .032), (ln*.5, .06, 0, .028), (ln, -.04, 0, .024)], "#6d8a34")]
        for j in range(3):
            t = .24+.30*j; l = ln*.46*(1-.18*abs(j-1)/1.6)
            g.append(E(f"l{j}", (ln*t+l*.22, .08*sn(180*t), l*.40), (l, .10, l*.42), col, rotate=[0, -56, 0], mirror="z"))
        g.append(E("end", (ln*1.08, -.05, 0), (ln*.34, .10, ln*.16), col))
        return grp(n, g, at=P(*at), rotate=[0, r4(yaw), r4(el)])
    for i, (x, y, z) in enumerate(ends):
        leaf.append(pad(f"core{i}", (x, y+.02, z), .40, G, i+1, .75, 3))
        for j in range(3):
            a = j*120+i*37+rng.uniform(-12, 12)
            leaf.append(spray(f"sp{i}_{j}", (x+.12*cs(a), y+rng.uniform(-.05, .22), z-.12*sn(a)), a, rng.uniform(-26, 16), rng.uniform(.62, .82), G[(i+j) % 3]))
        for j in range(1):
            leaf.append(spray(f"up{i}_{j}", (x, y+.12, z), j*120+i*51, 42+rng.uniform(-8, 12), .55, G[(j+1) % 3]))
    berry = []
    for i, (x, y, z) in enumerate(ends):
        for k in range(2 if i < 7 else 1):
            a = i*83+k*170; d = .52
            cx, cy, cz = x+d*sn(a), y-.10-.10*k, z+d*cs(a)
            w.append(spl(f"stk{i}_{k}", [(x, y, z, .02), (cx, cy+.06, cz, .018)], "#6d6a40"))
            berry.append(E(f"bc{i}_{k}", (cx, cy, cz), (.17, .14, .17), "#b8281e"))
            for j in range(5):
                b = j*90; rr = .095 if j < 4 else 0
                berry.append(E(f"b{i}_{k}_{j}", (cx+rr*sn(b), cy+(.01 if j % 2 else -.035) if j < 4 else cy-.08, cz+rr*cs(b)), (.125, .125, .125), "#d8342a" if j % 2 else "#e4522c"))
    about = "Mass: a rowan: three slim grey stems from one foot, forking into thin limbs, a light crown of feathered leaves (midrib with paired leaflets) round small inner masses, and hanging flat clusters of red berries at its outside."
    return about, tags("tree", ["rowan", "mountain ash", "berry tree", "rowan tree", "red berries tree"], "ground", {"Wood": M("log"), "Leaf": M("leaf", hollow=True), "Fruit": M("fruit")}, setting=["forest", "garden"]), \
        [L("Wood", up(w, .95), .9), L("Leaf", up(leaf, .95), .8), L("Fruit", up(berry, .95), .45)]

# ---------------------------------------------------------------- oatcakes
@design("celtic/props/food/oatcakes_honey")
def oatcakes():
    C = ("#c9995a", "#d8ad6c", "#b98748"); DK = "#8a5c2c"
    rng = random.Random(8); cakes = []
    y = 0
    for i, (x, z, r) in enumerate(((0, 0, .098), (.008, -.006, .095), (-.010, .004, .097), (.006, .008, .093), (-.004, -.004, .090))):
        h = .025; c = C[i % 3]
        k = [cyl("d", [0, 0, 0], r, h, c, round=.55)]
        for j in range(13):
            a = j*27.7+i*40
            k.append(E(f"e{j}", ((r-.007)*sn(a), rng.uniform(-.003, .003), (r-.007)*cs(a)), (.030, h*.88, .030), c, blend=.004))
        k += [box("crack", [rng.uniform(-.03, .03), .0, r*.95], [.005, .06, .035], DK, mode="sub", rotate=[0, rng.randint(-30, 30), 0])]
        if i == 4:
            k += [cyl(f"prick{j}", [.045*sn(j*60), .014, .045*cs(j*60)], .006, .014, DK, mode="sub") for j in range(6)]+[cyl("prick_c", [0, .014, 0], .006, .014, DK, mode="sub")]
            k += [E(f"oat{j}", (rng.uniform(-.06, .06), .0115, rng.uniform(-.06, .06)), (.013, .006, .009), "#ecd59a", rotate=[0, rng.randint(0, 180), 0]) for j in range(14)]
        cakes.append(grp(f"cake{i}", k, at=P(x, y+h/2, z), rotate=[0, i*33, 0]))
        y += h-.002
    W1, W2, HN = "#e8b23a", "#f2c95a", "#b86f12"
    comb = [box("slab", [0, 0, 0], [.135, .052, .10], W1, round=.2),
            E("edge", (.055, -.004, .028), (.055, .046, .06), W1, blend=.012), E("edge2", (-.05, -.002, -.03), (.06, .048, .055), W1, blend=.012)]
    hr = .0135
    for row in range(5):
        for col in range(6):
            x = -.058+col*.0235+(row % 2)*.0117; z = -.040+row*.020
            if x > .062: continue
            capped = (row*3+col) % 7 == 0 or (row == 2 and col in (2, 3))
            if capped: comb.append(S("polygon", f"cap{row}{col}", P(x, .026, z), [.019, .006, .019], W2, points=6))
            else: comb.append(S("polygon", f"cell{row}{col}", P(x, .028, z), [.0205, .03, .0205], HN, points=6, mode="sub"))
    comb += [E("drip", (.052, -.018, .046), (.022, .030, .018), "#d8911c"), E("pool", (.05, -.0235, .052), (.07, .006, .055), "#d8911c")]
    wax = [grp("comb", comb, at=[.152, .027, .03], rotate=[0, -22, 0])]
    about = "Mass: a stack of five thick round oatcakes with crumbly edges, cracks, pricked top and oat flakes, and beside it a cut piece of honeycomb with open hexagonal cells, some capped, and a little run of honey. The wooden dipper is left out (its own asset)."
    return about, tags("oatcake", ["oatcakes", "honeycomb", "honey cakes", "biscuits", "snack"], "surface", {"Food": M("bread"), "Wax": M("wax")}, setting=["kitchen", "home"]), [L("Food", cakes, .9), L("Wax", wax, .35)]

def main(args):
    mine = ROOT/"_scratch/sh36/nums.json"; mine.parent.mkdir(parents=True, exist_ok=True)
    nums = json.loads(mine.read_text()) if mine.exists() else {}
    for t in args or list(FUN):
        d = ROOT/TYPES[t]; (d/"candidates").mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d/"candidates"/f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        about, tg, layers = FUN[t]()
        (d/"candidates"/f"{nums[t]}.json").write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, indent=1))
        print(TYPES[t]+":"+nums[t])
    mine.write_text(json.dumps(nums))

if __name__ == "__main__":
    main(sys.argv[1:])
