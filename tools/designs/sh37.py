"""SH37: African stone enclosure, earth buildings and gates from the reference sheets.
Usage: python tools/designs/sh37.py type ...   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L, almond
from ar04 import tags, R, rod, spl, pinnacle, MUD, MUD_D, MUD_L, DARK, PALM, PALM_D, PALM_L

FUN, TYPES = {}, {}
def design(p):
    def f(fn):
        t = p.split("/")[-1]; TYPES[t] = "african/architecture/" + p; FUN[t] = fn; return fn
    return f
MUDL = {"material": "mud"}
BD = "#54361f"                                   # weathered beam ends


def B(n, x0, x1, y0, y1, z0, z1, c, **k): return box(n, R([(x0+x1)/2, (y0+y1)/2, (z0+z1)/2]), R([x1-x0, y1-y0, z1-z0]), c, **k)
def toron(n, xs, y, face, out=.3, r=.055, back=False, droop=.04, sink=.16):
    """A row of palm beam ends out of a face at z = face (towards +z, or -z with back)."""
    s = -1 if back else 1
    return grp(n, [rod(f"beam{i}", (x, y, face-s*sink), (x, y-droop, face+s*out), r, BD, round=.15) for i, x in enumerate(xs)])
def sides(n, kids_front, kids_side=None, at=(0, 0, 0)):
    """The same things on all four faces of a square tower centred on `at`."""
    k = [grp("f", kids_front), grp("b", [grp("t", kids_front, rotate=[0, 180, 0])])]
    ks = kids_side or kids_front
    k += [grp("r", [grp("t", ks, rotate=[0, 90, 0])]), grp("l", [grp("t", ks, rotate=[0, -90, 0])])]
    return grp(n, k, at=R(at))
def parch(n, cx, y0, w, spring, rise, z, d, c, **k):
    """Pointed arch prism facing +z: width w, springing at `spring`, rise above it."""
    a = w/2; r = (a*a+rise*rise)/(2*a); top = spring+rise
    head = grp("head", [cyl("l", [cx+a-r, spring, z], r, d, c, axis="z"), cyl("r", [cx+r-a, spring, z], r, d, c, axis="z", mode="intersect"),
                        B("top", cx-a, cx+a, spring, top+.05, z-d/2, z+d/2, c, mode="intersect")])
    return grp(n, [B("body", cx-a, cx+a, y0, spring+.01, z-d/2, z+d/2, c), head], **k)
def lancet(n, cx, y0, w, spring, rise, z, d, c, **k):
    """Pointed arch with no shared or touching faces: a box up to the springing and the whole lens of the two arcs over it."""
    a = w/2; r = (a*a+rise*rise)/(2*a)
    return grp(n, [B("body", cx-a, cx+a, y0, spring, z-d/2, z+d/2, c),
                   grp("lens", [cyl("l", [cx+a-r, spring, z], r, d, c, axis="z"), cyl("r", [cx+r-a, spring, z], r, d, c, axis="z", mode="intersect")])], **k)
def horn(n, x, z, y, h, r, c=MUD, **k): return pinnacle(n, x, y, y+h, r, c, z=z, **k)
def plank_door(n, x0, x1, y0, y1, z, t=.08, panels=0, hinge_left=True):
    """Leaf facing +z: planks cut by seams, three rails with nail heads, a ring."""
    w = x1-x0; cx = (x0+x1)/2; h = y1-y0
    k = [B("slab", x0, x1, y0, y1, z-t/2, z+t/2, PALM)]
    if panels:
        ph = h/panels
        for i in range(panels):
            yy = y0+ph*(i+.5)
            k += [B(f"sink{i}", x0+w*.14, x1-w*.14, yy-ph*.36, yy+ph*.36, z+t/2-.03, z+t, PALM_D, mode="sub"),
                  B(f"field{i}", x0+w*.25, x1-w*.25, yy-ph*.25, yy+ph*.25, z+t/2-.05, z+t/2-.008, PALM_L, round=.15)]
    else:
        k += [box("joints", [cx, (y0+y1)/2, z], [.006, h+.2, t*2], PALM_D, mode="seam", blend=.018, repeat=lin(4, 1, 1, w/5, 0, 0))]
        for i, f in enumerate((.16, .52, .86)):
            yy = y0+h*f
            k += [B(f"rail{i}", x0+.03, x1-.03, yy-.045, yy+.045, z+t/2-.01, z+t/2+.025, PALM_D),
                  ball(f"nail{i}", [cx, yy, z+t/2+.028], [.05, .05, .04], "#777c82", repeat=lin(4, 1, 1, w/4.6, 0, 0))]
    k += [B(f"ledge{i}", x0+.03, x1-.03, y0+h*f-.06, y0+h*f+.06, z-t/2-.025, z-t/2+.01, PALM_D) for i, f in enumerate((.14, .5, .86))]
    rx = x1-.12 if hinge_left else x0+.12
    k += [cyl("plate", [rx, y0+h*.46, z+t/2+.012], .07, .03, BD, axis="z", round=.3),
          grp("ring", [cyl("o", [rx, y0+h*.43, z+t/2+.03], .065, .028, BD, axis="z", round=.3), cyl("i", [rx, y0+h*.43, z+t/2+.03], .04, .2, BD, axis="z", mode="sub")])]
    return grp(n, k)
def hinge(layer, x, z): return {"layers": [layer], "joint": "hinge", "pivot": [round(x, 3), 0, round(z, 3)], "axis": [0, 1, 0]}


# ================================================================ 1 great wall
GREY = ["#aaa79c", "#b8b3a4", "#9b968a", "#c0b79f", "#ac9f86"]
@design("buildings/great_wall_zimbabwe")
def great_wall_zimbabwe():
    rnd = random.Random(31)
    H, NC = 3.5, 18; ch = H/NC
    def Ro(y): return 4.25-.30*y/H
    def Ri(y): return 3.40+.02*y/H
    def course(n, y0, h, ro, ri, pitch, col, phase, cz=0.0, r=.32, wob=.012):
        """One course: stones turned round a circle, two lengths, one a little proud."""
        m = max(5, round(2*math.pi*ro/pitch)); da = 360/m; p = 2*math.pi*ro/m
        def rs(nm, ang, ln, o, dy, c):
            zc = (o+ri)/2
            return grp(nm, [box("stone", [0, round(y0+h/2+dy, 4), 0], [round(ln, 3), round(h-.012, 3), round(o-ri, 3)], c, round=r, repeat=rad(m//2, round(zc, 3)))], rotate=[0, round(ang, 3), 0])
        ang = 360/(m//2); 
        return grp(n, [rs("a", phase, p*1.14-.02, ro+wob, 0, col[0]), rs("b", phase+ang/2+rnd.uniform(-.8, .8), p*.86-.018, ro-wob, rnd.uniform(-.006, .006), col[1])], at=[0, 0, cz])
    stones = []
    band0, band1 = 10, 13                                   # courses replaced by the chevron band
    for i in range(NC):
        y = i*ch
        cols = rnd.sample(GREY, 2)
        if band0 <= i < band1:                              # behind the band the inner face keeps its courses
            stones.append(course(f"c{i}", y, ch, Ro(y+ch/2)-.11, Ri(y+ch/2), .4, cols, rnd.uniform(0, 30))); continue
        stones.append(course(f"c{i}", y, ch, Ro(y+ch/2), Ri(y+ch/2), rnd.uniform(.36, .46), cols, rnd.uniform(0, 30)))
    # dark core behind the joints
    ro = Ro(H/2)
    core = grp("core", [lathe("o", [0, (H-ch)/2, 0], [[Ro(0)-.09, -(H-ch)/2], [Ro(H-ch)-.09, (H-ch)/2]], "#726c5e"),
                        lathe("i", [0, H/2, 0], [[Ri(0)+.07, -H], [Ri(H)+.07, H]], "#726c5e", mode="sub")])
    by0, by1 = band0*ch, band1*ch
    ym = (by0+by1)/2; rb = Ro(ym)
    band = [grp("back", [cyl("o", [0, ym, 0], rb-.085, by1-by0+.02, "#837b6a"), cyl("i", [0, ym, 0], Ri(ym), 2, "#837b6a", mode="sub")])]
    m = 46; p = 2*math.pi*rb/m; bh = by1-by0-.09; a = math.degrees(math.atan2(p/2, bh)); ln = math.hypot(p/2, bh)
    for s, off in ((1, -p/4), (-1, p/4)):
        band.append(grp(f"chev{s}", [grp("z", [box("z", [round(off, 3), ym, round(rb-.05, 3)], [.085, round(ln, 3), .12], "#c9bea2", rotate=[0, 0, round(s*a, 2)], round=.2)], repeat=rad(m, 0))]))
    for k, y in enumerate((by0+.02, by1-.02)):
        band.append(course(f"edge{k}", y-.03, .06, rb+.025, rb-.2, .5, ("#8a867a", "#999283"), k*7))
    # ragged coping: loose flat stones of uneven height
    cop = []
    for k, (cnt, ph, h, col, o) in enumerate(((19, 0, .20, "#a39b86", .0), (14, 9, .13, "#8f8d84", -.04), (9, 21, .27, "#837f74", -.1))):
        rr = Ro(H)+o
        cop.append(grp(f"cop{k}", [box("s", [0, H+h/2-.065, 0], [.42, h, .50], col, round=.45, repeat=rad(cnt, round(rr-.27, 3)))], rotate=[0, ph, 0]))
    wall = grp("wall", [core, *stones, *band, *cop, B("clip", -5, 5, -.1, 6, -.95, 5, "#8f8d84", mode="intersect")])
    # the conical tower inside, against the wall's footing
    TH, TN = 5.1, 25; th = TH/TN; tz = -.05
    def tr(y): return 1.38-.60*(y/TH)**1.15
    tower = [lathe("core", [0, (TH-.1)/2, tz], [[tr(0)-.09, -(TH-.1)/2], [tr(TH/2)-.09, 0], [tr(TH-.1)-.09, (TH-.1)/2]], "#726c5e")]
    for i in range(TN):
        y = i*th; r_ = tr(y+th/2); cols = rnd.sample(GREY, 2)
        tower.append(course(f"t{i}", y, th, r_, r_-.34, .34, cols, rnd.uniform(0, 40), cz=tz, wob=.01))
    tower.append(grp("cap", [box("s", [0, TH+.04, 0], [.30, .12, .36], "#999283", round=.45, repeat=rad(11, round(tr(TH)-.2, 3))), cyl("lid", [0, TH-.01, 0], tr(TH)-.12, .12, "#8a8375", round=.6)], at=[0, 0, tz]))
    # floor of the enclosure: flat paving that ties tower and wall together
    floor = [grp("floor", [cyl("slab", [0, .06, 0], 3.55, .12, "#7d776a", round=.2), B("clip", -5, 5, -.1, 1, -.93, 5, "#7d776a", mode="intersect"),
                           box("jx", [0, .12, .5], [8, .03, .025], "#5f5b50", mode="sub", repeat=lin(1, 1, 8, 0, 0, .62)), box("jz", [0, .12, 1.1], [.025, .03, 7], "#5f5b50", mode="sub", repeat=lin(9, 1, 1, .8, 0, 0))])]
    about = ("Mass: a curved dry stone wall 3.5 m high on a circle of radius 4.25, battered, about 200 degrees of arc with flat ends, a ragged coping of loose stones and a chevron band of set stones two thirds up. Behind it the solid conical stone tower, 5.2 m, on a paved floor. Repeats: every course is stones turned round the circle in two lengths.")
    return about, tags("wall", ["great zimbabwe", "stone enclosure", "dry stone wall", "curved wall", "conical tower"], "ground", {"Stone": "granite"}, setting=["ruins", "palace"]), [L("Stone", floor+[wall]+tower, .95)]


# ================================================================ 2 palace with tower
def foot_stones(n, x0, x1, z0, z1, h=.34, proud=.07, c="#94602f"):
    """Rough stone footing round a rectangle: a proud course broken by joints."""
    return grp(n, [B("band", x0-proud, x1+proud, 0, h, z0-proud, z1+proud, c, round=.12),
                   box("jx", [(x0+x1)/2, h*.55, (z0+z1)/2], [.035, h, (z1-z0)+2], "#7a4c24", mode="seam", blend=.03, repeat=lin(int((x1-x0)/.55), 1, 1, .55, 0, 0)),
                   box("jz", [(x0+x1)/2, h*.55, (z0+z1)/2], [(x1-x0)+2, h, .035], "#7a4c24", mode="seam", blend=.03, repeat=lin(1, 1, int((z1-z0)/.55), 0, 0, .55)),
                   box("bed", [(x0+x1)/2, h*.56, (z0+z1)/2], [(x1-x0)+2, .035, (z1-z0)+2], "#7a4c24", mode="seam", blend=.03)])

@design("buildings/palace_earth_tower")
def palace_earth_tower():
    W, D, WH = 3.55, 3.25, 2.85
    dx = 1.75                                                   # courtyard door
    px0, px1, pz = -2.9, -.7, D+.95                             # entrance porch
    pcx = (px0+px1)/2
    court = [box("walls", [0, WH/2, 0], [2*W, WH, 2*D], MUD, round=.04, cone=.035),
             B("yard", -W+.48, W-.48, .3, 6, -D+.48, D-.48, MUD_D, mode="sub", round=.04),
             B("porch", px0, px1, 0, 2.95, D-.3, pz, MUD, round=.09),
             B("porch_cheek", px0-.16, px0+.34, 0, 2.6, pz-.3, pz+.1, MUD, round=.3, blend=.06),
             B("porch_cheek2", px1-.34, px1+.16, 0, 2.6, pz-.3, pz+.1, MUD, round=.3, blend=.06),
             B("porch_top", px0-.04, px1+.04, 2.86, 3.08, D-.3, pz+.06, MUD_L, round=.45, blend=.04),
             B("coping", -W+.05, W-.05, WH-.04, WH+.08, D-.5, D-.04, MUD_L, round=.45, mirror="z"),
             B("coping_s", W-.5, W-.04, WH-.04, WH+.08, -D+.05, D-.05, MUD_L, round=.45, mirror="x"),
             foot_stones("footing", -W, W, -D, D),
             foot_stones("footing_porch", px0-.1, px1+.1, D, pz+.04),
             B("yard_again", -W+.55, W-.55, .3, .34+2, -D+.55, D-.55, MUD_D, mode="sub")]
    for i, (x, z) in enumerate(((W-.25, D-.25), (-W+.25, D-.25), (W-.25, -D+.25), (-W+.25, -D+.25))):
        court.append(horn(f"corner{i}", x, z, WH-.1, .75, .27, blend=.07))
    court += [horn("ph_l", px0+.2, pz-.2, 2.95, .55, .2, blend=.05), horn("ph_r", px1-.2, pz-.2, 2.95, .55, .2, blend=.05),
              horn("ph_m", pcx, pz-.2, 2.98, .28, .2, blend=.08)]
    # doors
    for n_, cx, face, w_ in (("door", dx, D, .98), ("porch_door", pcx, pz, .94)):
        court += [B(n_+"_frame", cx-w_/2-.16, cx+w_/2+.16, 0, 2.2, face-.12, face+.07, MUD_L, round=.15),
                  B(n_+"_hole", cx-w_/2, cx+w_/2, .12, 2.02, face-.28, face+.5, DARK, mode="sub"),
                  B(n_+"_step", cx-w_/2-.2, cx+w_/2+.2, 0, .12, face-.3, face+.34, MUD_D, round=.3)]
    court.append(B("crest", dx-.75, dx+.75, 2.28, 2.40, D-.1, D+.09, MUD_L, round=.3))
    # tower
    tx, tz, T0, TW, TH, cone = .35, -.55, .2, 3.7, 8.0, .2
    def hw(y): return TW/2*(1-cone*(y-T0)/TH)
    top = T0+TH
    tower = [box("shaft", [tx, T0+TH/2, tz], [TW, TH, TW], MUD, round=.04, cone=cone),
             B("parapet", tx-hw(top)-.05, tx+hw(top)+.05, top-.15, top+.42, tz-hw(top)-.05, tz+hw(top)+.05, MUD, round=.09, blend=.04),
             B("deck", tx-hw(top)+.3, tx+hw(top)-.3, top+.02, top+1, tz-hw(top)+.3, tz+hw(top)-.3, MUD_D, mode="sub"),
             grp("horns", [horn("h", hw(top)-.16, hw(top)-.16, top+.3, .72, .24, mirror="xz", blend=.06),
                           horn("m", 0, hw(top)-.14, top+.34, .34, .2, mirror="z", blend=.09),
                           horn("s", hw(top)-.14, 0, top+.34, .34, .2, mirror="x", blend=.09)], at=[tx, 0, tz]),
             B("string", tx-hw(top-.55)-.05, tx+hw(top-.55)+.05, top-.62, top-.48, tz-hw(top-.55)-.05, tz+hw(top-.55)+.05, MUD_L, round=.3)]
    wins = []; beams = []
    def face_things(n, y, xs, w, h):
        return [B(f"{n}{i}", x-w/2, x+w/2, y, y+h, hw(y)-.30, hw(y)+.5, DARK) for i, x in enumerate(xs)]
    def lintels(n, y, xs, w, h):
        return [B(f"{n}l{i}", x-w/2-.08, x+w/2+.08, y+h, y+h+.09, hw(y+h)-.1, hw(y+h)+.05, MUD_L, round=.3) for i, x in enumerate(xs)] + \
               [B(f"{n}s{i}", x-w/2-.08, x+w/2+.08, y-.08, y, hw(y)-.1, hw(y)+.07, MUD_L, round=.3) for i, x in enumerate(xs)]
    wf = []
    for n_, y, xs, w, h in (("w1", 3.55, [-.55, .45], .28, .46), ("w3", 6.45, [.1], .38, .72), ("w3b", 6.75, [-.8], .24, .3)):
        wf += face_things(n_, y, xs, w, h)
        tower += [grp("lint_"+n_, [sides("s", lintels(n_, y, xs, w, h), at=(tx, 0, tz))])]
    tower.append(sides("windows", wf, at=(tx, 0, tz)))
    tower[-1]["mode"] = "sub"
    for y in (5.05, 5.5, 7.55):
        h_ = hw(y)
        beams.append(sides(f"tb{int(y*10)}", [toron("row", [-h_*.72, -h_*.24, h_*.24, h_*.72] if y != 5.5 else [-h_*.48, 0, h_*.48], y, h_, .42, .075)], at=(tx, 0, tz)))
    by = 6.2
    beams.append(sides("balcony", [toron("row", [-.3, -.1, .1, .3, .5], by, hw(by), .34, .05)], at=(tx, 0, tz)))
    wood = beams + [toron("yard_front", [-.1, .45, 1.0], 2.38, D, .4, .07), toron("yard_front2", [2.55, 3.05], 2.38, D, .4, .07),
                    toron("porch_row", [px0+.5, pcx, px1-.5], 2.45, pz, .28, .05),
                    toron("back", [-2.9+i*1.16 for i in range(6)], 2.3, -D, .38, .07, back=True),
                    grp("east", [toron("r", [-2.6+i*1.04 for i in range(6)], 2.3, W, .38, .07)], rotate=[0, 90, 0]),
                    grp("west", [toron("r", [-2.6+i*1.04 for i in range(6)], 2.3, W, .38, .07)], rotate=[0, -90, 0])]
    d1 = plank_door("leaf", dx-.48, dx+.48, .13, 2.0, D-.17)
    d2 = plank_door("leaf", pcx-.46, pcx+.46, .13, 2.0, pz-.17)
    about = ("Mass: a walled yard 7.1 x 6.5 m, 2.85 m high, of battered mud on a rough footing, corner horns, a porch with its own door at the front left and a second door at the front right. From it rises a square tapering tower to 9 m with a parapet, horns, windows with sills on all sides and rows of palm beam ends. Both doors are hinged plank leaves.")
    return (about, tags("palace", ["earth palace", "mud fortress", "tower house", "adobe palace", "sahel palace"], "ground", {"Mud": {"material": "mud", "hollow": True}, "Wood": "log", "Wood_door": "lumber", "Wood_porch_door": "lumber"},
                        parts={"door": hinge("Wood_door", dx-.48, D-.17), "porch_door": hinge("Wood_porch_door", pcx-.46, pz-.17)}, setting=["palace", "town"]),
            [L("Mud", court+tower, .97), L("Wood", wood, .85), L("Wood_door", [d1], .75), L("Wood_porch_door", [d2], .75)])


# ================================================================ 3 mosque front
@design("buildings/mosque_front")
def mosque_front():
    hz = .38
    mud = [B("side", -4.3, 4.3, 0, 4.9, -hz, hz, MUD, round=.06),
           B("centre", -1.55, 1.55, 0, 6.35, -hz-.1, hz+.1, MUD, round=.07)]
    def pier(n, x, w, h, ch, d, y_cap=None, **k):
        """Square buttress running up into a cone."""
        return grp(n, [box("shaft", [0, h/2, 0], [w, h, d], MUD, round=.14, cone=.07),
                       box("foot", [0, .14, 0], [w+.16, .28, d+.14], MUD_D, round=.25),
                       horn("cone", 0, 0, h-.2, ch, w*.52, blend=.08)], at=[x, 0, 0], **k)
    mud += [pier("end", 4.3, .66, 5.65, 1.35, .98, mirror="x"), pier("mid", 1.45, .56, 6.45, 1.15, 1.14, mirror="x"),
            pier("bay", 2.92, .34, 4.75, .5, .94, mirror="x")]
    mud += [pinnacle(f"nub{i}", x, 4.75, 5.62, .22, z=0, mirror="x", blend=.07) for i, x in enumerate((2.2, 2.92, 3.62))]
    mud += [B("plinth", -4.4, 4.4, 0, .28, -hz-.08, hz+.08, MUD_D, round=.3),
            B("cap_side", 1.55, 4.25, 4.78, 4.93, -hz-.05, hz+.05, MUD_L, round=.45, mirror="x"),
            B("turret", -.6, .6, 6.2, 6.62, -.42, .42, MUD, round=.2, blend=.05),
            pinnacle("crown", 0, 6.5, 8.35, .56, z=0, blend=.07),
            B("cap_c", -1.3, 1.3, 6.24, 6.39, -hz-.15, hz+.15, MUD_L, round=.45)]
    # arched bays, front and back
    for i, x in enumerate((2.3, 3.55)):
        for s in (1, -1):
            mud += [parch(f"bay{i}{s}", x, .5, .86, 3.35, .62, s*(hz+.09), .5, MUD_D, mode="sub", mirror="x"),
                    parch(f"bay_in{i}{s}", x, .5, .62, 3.25, .46, s*(hz-.14), .12, MUD_D, mode="sub", mirror="x")]
            mud.append(B(f"sill{i}{s}", x-.19, x+.19, 2.12, 2.22, min(s*.14, s*(hz-.1)), max(s*.14, s*(hz-.1)), MUD_L, round=.3, mirror="x"))
        mud.append(B(f"window{i}", x-.14, x+.14, 2.22, 2.7, -1, 1, DARK, mode="sub", mirror="x"))
        mud.append(B(f"win_wall{i}", x-.15, x+.15, 2.2, 2.72, -.05, .05, DARK, mirror="x"))
    # central door
    zf = hz+.1
    mud += [parch("portal", 0, 0, 1.95, 2.1, 1.0, zf+.06, .24, MUD_L),
            parch("portal_cut", 0, -.2, 1.55, 2.0, .82, zf+.12, .32, MUD_D, mode="sub"),
            parch("tym", 0, -.2, 1.22, 2.25, .5, zf, .2, MUD_D, mode="sub"),
            B("door_hole", -.56, .56, -.2, 2.08, -.06, 1.2, DARK, mode="sub"),
            parch("back_door", 0, -.2, 1.2, 1.9, .6, -zf, .34, MUD_D, mode="sub"),
            B("lintel", -.72, .72, 2.08, 2.22, zf-.28, zf+.02, MUD_L, round=.25),
            B("step", -1.15, 1.15, 0, .14, zf-.1, zf+.45, MUD_D, round=.3),
            B("floor", -9, 9, -2, 0, -3, 3, MUD, mode="sub")]
    wood = []
    for r_, y in enumerate((3.65, 4.3, 4.95, 5.6)):
        xs = [-.82, -.41, 0, .41, .82]
        wood += [toron(f"cf{r_}", xs, y, zf, .34, .055), toron(f"cb{r_}", xs, y, -zf, .34, .055, back=True)]
    for x in (2.3, 3.55):
        for s in (1, -1):
            wood.append(toron(f"side{int(x*10)}{s}", [s*x-.24, s*x+.24], 4.45, hz, .32, .052))
            wood.append(toron(f"sideb{int(x*10)}{s}", [s*x-.24, s*x+.24], 4.45, -hz, .32, .052, back=True))
    wood += [grp("ends", [toron("r", [-.2, .2], y, 4.6, .3, .05) for y in (3.2, 4.4)], rotate=[0, 90, 0]),
             grp("ends_l", [toron("r", [-.2, .2], y, 4.6, .3, .05) for y in (3.2, 4.4)], rotate=[0, -90, 0])]
    door = plank_door("leaf", -.55, .55, .15, 2.07, .12)
    about = ("Mass: a mud facade wall 9 m wide and .76 thick with a taller middle bay, square buttresses running up into cones, a great cone over the middle and pointed pinnacles along the sides. Cut: four tall pointed bays with a window each, a stepped pointed portal with a plank door. Rows of palm beam ends front and back. Symmetric in x.")
    return (about, tags("mosque", ["earth mosque", "mud mosque", "djenne mosque", "mosque facade", "temple front"], "ground", {"Mud": MUDL, "Wood": "log", "Wood_door": "lumber"},
                        parts={"door": hinge("Wood_door", -.55, .12)}, setting=["temple", "town"]),
            [L("Mud", mud, .97), L("Wood", wood, .85), L("Wood_door", [door], .75)])


# ================================================================ 4 twin towered gate
def wsock(x): return {"left": {"joins": "wall", "at": [-x, 0, 0], "dir": [-1, 0, 0]}, "right": {"joins": "wall", "at": [x, 0, 0], "dir": [1, 0, 0]}}

@design("gates/gate_earth_towers")
def gate_earth_towers():
    tx, TW, TD, TH, cone = 2.3, 2.0, 1.5, 5.5, .10
    def hw(y): return TW/2*(1-cone*y/TH)
    def hd(y): return TD/2*(1-cone*y/TH)
    mud = [B("stub", 3.0, 4.5, 0, 3.55, -.25, .25, MUD, mirror="x"),
           B("stub_cap", 3.0, 4.5, 3.5, 3.66, -.29, .29, MUD_L, round=.3, mirror="x"),
           B("stub_foot", 3.0, 4.5, 0, .3, -.3, .3, MUD_D, mirror="x"),
           B("mid", -1.5, 1.5, 0, 3.85, -.42, .42, MUD, round=.03),
           B("mid_cap", -1.45, 1.45, 3.78, 3.96, -.47, .47, MUD_L, round=.4)]
    for i, x in enumerate((3.6, 4.14)): mud.append(horn(f"sm{i}", x, 0, 3.55, .72, .2, mirror="x", blend=.05))
    for i, x in enumerate((-.9, -.45, 0, .45, .9)): mud.append(horn(f"mm{i}", x, 0, 3.86, .72, .19, blend=.05))
    tower = [box("shaft", [0, TH/2, 0], [TW, TH, TD], MUD, round=.06, cone=cone),
             box("foot", [0, .17, 0], [TW+.16, .34, TD+.16], MUD_D, round=.2),
             box("step1", [0, TH+.2, 0], [1.52, .48, 1.14], MUD, round=.1),
             box("lip1", [0, TH+.01, 0], [hw(TH)*2+.1, .12, hd(TH)*2+.1], MUD_L, round=.4),
             box("step2", [0, TH+.66, 0], [1.08, .50, .84], MUD, round=.1),
             box("lip2", [0, TH+.45, 0], [1.6, .1, 1.22], MUD_L, round=.4),
             lathe("spike", [0, TH+1.65, 0], [[.40, -.78], [.34, -.35], [.22, .15], [.11, .55], [0, .80]], MUD, blend=.04)]
    mud.append(grp("towers", tower, at=[tx, 0, 0], mirror="x"))
    mud += [B("jamb", .9, 1.2, 0, 2.5, -.55, .55, MUD, round=.3, mirror="x", blend=.05),
            lancet("surround", 0, 0, 2.1, 2.05, 1.2, 0, 1.0, MUD),
            lancet("passage", 0, -.3, 1.7, 1.95, 1.0, 0, 3.0, MUD_D, mode="sub"),
            lancet("rim_f", 0, -.3, 1.94, 1.95, 1.14, .56, .24, MUD_D, mode="sub"),
            lancet("rim_b", 0, -.3, 1.94, 1.95, 1.14, -.56, .24, MUD_D, mode="sub"),
            B("floor", -9, 9, -2, 0, -3, 3, MUD, mode="sub")]
    wood = []
    for i, y in enumerate((1.3, 2.0, 2.7, 3.4, 4.1, 4.8)):
        xs = [-.54, -.18, .18, .54]
        if i == 5: xs = [-.4, 0, .4]
        for s in (1, -1):
            wood += [toron(f"tf{i}{s}", [s*tx+x for x in xs], y, hd(y), .32, .055), toron(f"tb{i}{s}", [s*tx+x for x in xs], y, -hd(y), .32, .055, back=True)]
    for s in (1, -1):
        for y in (TH+.22, TH+.68): wood.append(toron(f"st{s}{int(y*10)}", [s*tx-.2, s*tx+.2], y, .57 if y < TH+.4 else .42, .26, .045))
        for y in (TH+1.25, TH+1.75):
            r_ = .30 if y < TH+1.5 else .2
            wood.append(rod(f"sx{s}{int(y*10)}", (s*tx-r_-.3, y, 0), (s*tx+r_+.3, y, 0), .042, BD))
            wood.append(rod(f"sz{s}{int(y*10)}", (s*tx, y-.14, -r_-.26), (s*tx, y-.14, r_+.26), .042, BD))
    for s in (1, -1):
        wood += [toron(f"mf{s}", [s*x for x in (.35, .75, 1.15)][::s], 3.35, .42, .32, .055), toron(f"mb{s}", [s*x for x in (.35, .75, 1.15)][::s], 3.35, -.42, .32, .055, back=True),
                 toron(f"sf{s}", [s*x for x in (3.55, 3.95, 4.3)][::s], 2.9, .25, .3, .05), toron(f"sb{s}", [s*x for x in (3.55, 3.95, 4.3)][::s], 2.9, -.25, .3, .05, back=True)]
    about = ("Mass: two battered square mud towers 5.5 m, each with two stepped blocks and a pointed spike crossed by sticks, a wall between them with a pointed arched passage, and a short wall stub at each side ending flat and square at x +-4.5 (sockets). Pointed pinnacles along the walls; rows of palm beam ends front and back. Symmetric in x.")
    return about, tags("gate", ["earth gate", "mud gate", "city gate", "twin towers", "gatehouse"], "ground", {"Mud": MUDL, "Wood": "log"}, sockets=wsock(4.5), setting=["town", "palace"]), [L("Mud", mud, .97), L("Wood", wood, .85)]


# ================================================================ 5 ornate gate
def lattice(n, x0, x1, y0, y1, z, c, pitch=.26, w=.05, d=.09):
    """Interlace band: two sets of slanting straps crossing in a sunk field, one set a little prouder."""
    horiz = (x1-x0) > (y1-y0); short = min(x1-x0, y1-y0); ln = short*1.42+.05
    cx, cy = (x0+x1)/2, (y0+y1)/2; span = max(x1-x0, y1-y0); m = int(span/pitch)+2
    k = []
    for i, (a, off, dz) in enumerate(((45, 0, .012), (-45, pitch/2, 0))):
        at = [cx+off, cy, z+dz] if horiz else [cx, cy+off, z+dz]
        k.append(box(f"s{i}", at, [w, round(ln, 3), d], c, rotate=[0, 0, a], repeat=lin(m, 1, 1, pitch, 0, 0) if horiz else lin(1, m, 1, 0, pitch, 0)))
    mx = [cx, cy, z-.0]
    k.append(box("mid", mx, [x1-x0, w*.8, d] if horiz else [w*.8, y1-y0, d], c))
    k.append(B("clip", x0, x1, y0, y1, z-d, z+d, c, mode="intersect"))
    return grp(n, k)

@design("gates/gate_ornate_earth")
def gate_ornate_earth():
    LT, LD = "#c99b63", "#7a4c26"
    H = 4.9; hz = .42; sh = 4.05
    mud = [B("side", 1.6, 3.5, 0, sh, -.25, .25, MUD, mirror="x"),
           B("side_cap", 1.6, 3.5, sh-.06, sh+.1, -.29, .29, MUD_L, round=.3, mirror="x"),
           B("side_foot", 1.6, 3.5, 0, .46, -.31, .31, MUD_D, mirror="x"),
           B("centre", -1.7, 1.7, 0, H, -hz, hz, MUD, round=.04),
           B("top_cap", -1.74, 1.74, H-.1, H+.08, -hz-.05, hz+.05, MUD_L, round=.35)]
    # crest: two horns and a round hump
    mud += [horn("horn", 1.45, 0, H-.05, 1.05, .27, mirror="x", blend=.05),
            cyl("hump", [0, H+.06, 0], .52, .5, MUD, axis="z", round=.25, blend=.1),
            ball("hump_tip", [0, H+.55, 0], [.3, .36, .4], MUD, blend=.12),
            B("crest_wall", -1.4, 1.4, H, H+.3, -.24, .24, MUD, round=.4, blend=.08)]
    for i, x in enumerate((2.05, 2.5, 2.95)):
        mud.append(cyl(f"merlon{i}", [x, sh+.12, 0], .19, .42, MUD, axis="z", round=.3, mirror="x", blend=.04))
    mud.append(horn("end_horn", 3.3, 0, sh, .8, .2, mirror="x", blend=.05))
    # pilasters with sunk lattice strips, both faces
    for s in (1, -1):
        f = s*hz
        mud += [B(f"pil{s}", 1.08, 1.62, 0, H-.14, min(f, f+s*.14), max(f, f+s*.14), LT, mirror="x"),
                B(f"pil_foot{s}", 1.02, 1.68, 0, .46, min(f, f+s*.2), max(f, f+s*.2), MUD_D, round=.12, mirror="x"),
                B(f"pil_cut{s}", 1.17, 1.53, .62, H-.34, min(f+s*.08, f+s*.3), max(f+s*.08, f+s*.3), LD, mode="sub", mirror="x"),
                B(f"frame_top{s}", -1.1, 1.1, H-.42, H-.14, min(f, f+s*.12), max(f, f+s*.12), LT),
                B(f"panel{s}", -.98, .98, 2.66, 4.1, min(f, f+s*.08), max(f, f+s*.08), LT),
                B(f"panel_sink{s}", -.86, .86, 2.78, 3.98, min(f+s*.03, f+s*.3), max(f+s*.03, f+s*.3), MUD_D, mode="sub"),
                B(f"ledge{s}", -1.1, 1.1, 2.52, 2.68, min(f, f+s*.15), max(f, f+s*.15), MUD_L, round=.25)]
        mud += [lattice(f"lat_l{s}", -1.53, -1.17, .62, H-.34, f+s*.09, LT, .30, .055, .08),
                lattice(f"lat_r{s}", 1.17, 1.53, .62, H-.34, f+s*.09, LT, .30, .055, .08),
                box(f"teeth{s}", [0, H-.28, f+s*.13], [.075, .24, .06], LD, mode="sub", repeat=lin(13, 1, 1, .155, 0, 0)),
                parch(f"niche_rim{s}", 0, 2.84, .92, 3.35, .52, f+s*.05, .08, LT),
                parch(f"niche{s}", 0, 2.92, .74, 3.33, .42, f+s*.09, .1, LD, mode="sub"),
                grp(f"tracery{s}", [box("v", [0, 3.3, f+s*.05], [.05, 1.0, .07], LT), box("d", [0, 3.3, f+s*.05], [.045, 1.2, .07], LT, rotate=[0, 0, 45]), box("d2", [0, 3.3, f+s*.05], [.045, 1.2, .07], LT, rotate=[0, 0, -45]),
                                    box("h", [0, 3.3, f+s*.05], [1, .05, .07], LT), grp("ring", [cyl("o", [0, 3.3, f+s*.05], .25, .07, LT, axis="z"), cyl("i", [0, 3.3, f+s*.05], .2, .2, LT, axis="z", mode="sub")]),
                                    parch("clip", 0, 2.92, .76, 3.33, .43, f+s*.05, .2, LT, mode="intersect")]),
                B(f"loop{s}", .6, .72, 3.0, 3.28, min(f-s*.06, f+s*.2), max(f-s*.06, f+s*.2), DARK, mode="sub", mirror="x")]
        # side walls: band of interlace and a window
        fs = s*.25
        mud += [B(f"band_frame{s}", 1.62, 3.5, 2.78, 3.66, min(fs, fs+s*.09), max(fs, fs+s*.09), LT, mirror="x"),
                B(f"band_sink{s}", 1.7, 3.42, 2.9, 3.54, min(fs+s*.02, fs+s*.3), max(fs+s*.02, fs+s*.3), LD, mode="sub", mirror="x"),
                lattice(f"band_l{s}", -3.42, -1.7, 2.9, 3.54, fs+s*.045, LT, .36, .065, .08),
                lattice(f"band_r{s}", 1.7, 3.42, 2.9, 3.54, fs+s*.045, LT, .36, .065, .08),
                B(f"win_frame{s}", 2.26, 2.84, 1.6, 2.3, min(fs, fs+s*.06), max(fs, fs+s*.06), LT, round=.1, mirror="x")]
    mud += [B("window", 2.37, 2.73, 1.72, 2.18, -1, 1, DARK, mode="sub", mirror="x"),
            B("win_back", 2.36, 2.74, 1.7, 2.2, -.04, .04, DARK, mirror="x"),
            # doorway
            B("jambs", -1.08, 1.08, 0, 2.52, -hz-.06, hz+.06, LT),
            B("doorway", -.86, .86, -.2, 2.3, -2, 2, MUD_D, mode="sub"),
            B("rebate", -.94, .94, -.2, 2.38, hz-.04, 2, MUD_D, mode="sub"),
            B("footstones_j", -5, 5, .2, .235, .28, 1, LD, mode="sub"),
            box("fj", [2.4, .22, 0], [.03, .46, .8], LD, mode="seam", blend=.03, repeat=lin(5, 1, 1, .45, 0, 0)),
            box("fj2", [-2.4, .22, 0], [.03, .46, .8], LD, mode="seam", blend=.03, repeat=lin(5, 1, 1, .45, 0, 0))]
    left = plank_door("leaf", -.87, -.004, .02, 2.31, .12, .1, panels=3, hinge_left=True)
    right = plank_door("leaf", .004, .87, .02, 2.31, .12, .1, panels=3, hinge_left=False)
    about = ("Mass: a tall mud gatehouse wall 3.4 m wide with two horns and a round hump on top, lower side walls ending flat and square at x +-3.5 (sockets) with merlons. Cut and relief on both faces: two pilasters with interlace strips, a toothed head band, a pointed niche with tracery over the door, interlace friezes on the sides, small windows. Two panelled door leaves, hinged.")
    return (about, tags("gate", ["ornate gate", "carved gatehouse", "hausa gate", "palace gate", "decorated doorway"], "ground", {"Mud": MUDL, "Wood_left": "lumber", "Wood_right": "lumber"},
                        sockets=wsock(3.5), parts={"left_leaf": hinge("Wood_left", -.87, .12), "right_leaf": hinge("Wood_right", .87, .12)}, setting=["palace", "town"]),
            [L("Mud", mud, .97), L("Wood_left", [left], .75), L("Wood_right", [right], .75)])


# ================================================================ 6 pinnacle with an egg
@design("roofs/pinnacle_egg")
def pinnacle_egg():
    rnd = random.Random(12)
    C, CL_, CD, CR = "#bd8953", "#d0a16a", "#a4713f", "#80532c"
    prof = [[.385, 0], [.43, .045], [.425, .14], [.40, .31], [.365, .49], [.31, .69], [.235, .89], [.162, 1.05], [.098, 1.155], [0, 1.19]]
    def pr(y): return next(r0+(r1-r0)*(y-y0)/(y1-y0) for (r0, y0), (r1, y1) in zip(prof, prof[1:]) if y0 <= y <= y1)
    body = lambda n, grow, c, dx=0, dz=0, **k: lathe(n, [dx, .595, dz], [[max(0, r+grow), y-.595] for r, y in prof], c, **k)
    def at(a, y, out=0): r = pr(y)+out; return [r*math.sin(a), y, r*math.cos(a)]
    mud = [body("cone", 0, C),
           body("lean_a", -.022, C, .03, .008, blend=.03), body("lean_b", -.024, C, -.022, .025, blend=.03), body("lean_c", -.028, C, -.016, -.032, blend=.03)]
    # later coats of mud: two lifts with ragged lower and upper edges, and a few patches; crisp, a tone apart
    def shard(n, a_, y, w, h, tilt, col):
        return box(n, R(at(a_, y)), R([w, h, w]), col, rotate=[0, round(math.degrees(a_), 1), tilt], round=.55)
    for i, (y0, y1, col) in enumerate(((.36, .52, "#c59159"), (.80, .93, "#b5824f"))):
        band = [box("band", [0, (y0+y1)/2, 0], [1.2, y1-y0, 1.2], col, rotate=[3-7*i, 0, -4+6*i])]
        band += [shard(f"t{j}", j*.483+rnd.uniform(-.1, .1), (y0 if j % 2 else y1)+rnd.uniform(-.025, .025), rnd.uniform(.08, .17), rnd.uniform(.06, .13), rnd.uniform(-40, 40), col) for j in range(13)]
        mud.append(grp(f"lift{i}", [body("skin", .013, col), grp("edge", band, mode="intersect")]))
    for i, (a_, y, w, col) in enumerate(((.3, .66, .15, "#c59159"), (2.4, .24, .19, "#b5824f"), (4.2, .65, .17, "#c59159"), (5.6, .25, .15, "#b5824f"))):
        cut = [shard(f"s{j}", a_+rnd.uniform(-.25, .25), y+rnd.uniform(-.07, .07), w*rnd.uniform(.6, 1.0), w*rnd.uniform(.45, .85), rnd.uniform(-45, 45), col) for j in range(5)]
        mud.append(grp(f"patch{i}", [body("skin", .0165, col), grp("edge", cut, mode="intersect")]))
    # drying cracks: narrow, shallow, forked
    cracks = []
    def crack(n, a, y, steps, dy, wid):
        pts = [(a, y)]
        for j in range(steps): pts.append((pts[-1][0]+(1 if j % 2 else -1)*rnd.uniform(.02, .11), pts[-1][1]+dy*.62*rnd.uniform(.6, 1.3)))
        for j, (p, q) in enumerate(zip(pts, pts[1:])):
            w = wid*(1-.55*j/steps)
            cracks.append(rod(f"{n}_{j}", at(*p, .009), at(*q, .009), w, CR, mode="sub", round=1))
        return pts
    for i, (a, y, steps, dy) in enumerate(((.05, .13, 6, .09), (.75, .78, 6, -.085), (2.5, .2, 5, .1), (3.9, .95, 6, -.095), (5.3, .14, 6, .085), (1.55, .55, 4, -.08))):
        pts = crack(f"crack{i}", a, y, steps, dy, .0095)
        if i % 2 == 0: crack(f"fork{i}", pts[2][0], pts[2][1], 3, dy*.6, .007)
    mud += cracks
    # soft uneven foot
    for i in range(11):
        a = i*.571+rnd.uniform(-.15, .15); rr = .385+rnd.uniform(-.01, .02)
        mud.append(box(f"foot{i}", R([rr*math.sin(a), .04, rr*math.cos(a)]), R([rnd.uniform(.17, .28), rnd.uniform(.08, .15), rnd.uniform(.10, .15)]), C, rotate=[0, round(math.degrees(a)+rnd.uniform(-8, 8), 1), 0], round=.7, blend=.055))
    mud += [box("flat", [0, -.5, 0], [2, 1, 2], "#94602f", mode="sub")]
    # cup of clay leaves hugging the egg, and the egg
    CUP, CUP_D, CUP_L = "#bfa06a", "#96794a", "#cdb07a"
    ey = 1.31
    shell = [[0, -.095], [.04, -.085], [.067, -.057], [.078, -.019], [.077, .016], [.064, .056], [.042, .086], [.02, .099], [0, .102]]
    cup_prof = [[.09, 1.16], [.082, 1.18], [.08, 1.20], [.092, 1.23], [.101, 1.26], [.114, 1.285], [.136, 1.315]]
    bore = lambda: lathe("bore", [0, ey, 0], [[r*.965, y] for r, y in shell], CUP_D, mode="sub")
    cuplathe = lambda n, c: lathe(n, [0, 1.2375, 0], [[r, y-1.2375] for r, y in cup_prof], c)
    cup = [grp("seat", [cuplathe("s", CUP_D), bore(), B("low", -.2, .2, 1.1, 1.212, -.2, .2, CUP_D, mode="intersect")]),
           cyl("collar", [0, 1.172, 0], .094, .03, CUP_D, round=.6)]
    for i in range(8):
        petal = [cuplathe("leaf", CUP if i % 2 else CUP_L), bore(), almond("point", [0, 1.17, .12], .048, .14, .2, CUP, mode="intersect"), B("tip", -.2, .2, 1.0, 1.297, -.2, .2, CUP, mode="intersect")]
        cup.append(grp(f"petal{i}", [grp("p", petal)], rotate=[0, 45*i+10, 0]))
    egg = [lathe("egg", [0, ey, 0], shell, "#eee6cf")]
    about = ("Mass: a hand patted mud cone 1.16 m high with a soft uneven foot, later coats of mud with ragged edges and forked drying cracks. On its blunt tip a cup of eight pointed clay leaves gripping one ostrich egg.")
    return (about, tags("finial", ["ostrich egg pinnacle", "mud spire", "roof finial", "mosque pinnacle", "egg finial"], "roof", {"Mud": MUDL, "Clay": "clay", "Shell": {"material": "shell", "hollow": True}}, setting=["temple", "town"]),
            [L("Mud", mud, .97), L("Clay", cup, .7), L("Shell", egg, .25)])


# ================================================================ 7 batammariba tower house
def round_tower(n, x, z, r0, r1, h, c=MUD, **k):
    return lathe(n, [x, h/2, z], [[r0, -h/2], [r0*.985+r1*.015, -h/2+.15], [(r0+r1)/2-.02, 0], [r1, h/2-.1], [r1-.06, h/2]], c, **k)
def pegs(n, cx, cz, rad_, y, angles, out=.26, r=.05):
    out_ = []
    for i, a in enumerate(angles):
        s, co = math.sin(math.radians(a)), math.cos(math.radians(a))
        out_.append(rod(f"{n}{i}", (cx+(rad_-.15)*s, y, cz+(rad_-.15)*co), (cx+(rad_+out)*s, y-.05, cz+(rad_+out)*co), r, BD, round=.15))
    return grp(n, out_)

@design("buildings/house_tower_batammariba")
def house_tower_batammariba():
    from ar04 import thatch_tiers
    C, CD = "#b5834f", "#8f6135"
    fz = 1.25                                             # front drum centre
    mud = [round_tower("back", 0, -.55, 2.25, 2.08, 3.5, C),
           round_tower("wall_l", -1.7, .45, 1.08, .94, 3.45, C, blend=.08), round_tower("wall_r", 1.7, .45, 1.08, .94, 3.45, C, blend=.08),
           round_tower("front", 0, fz, 1.28, 1.10, 3.95, C),
           round_tower("turret_l", -2.85, .55, .74, .60, 3.75, C), round_tower("turret_r", 2.85, .55, .74, .60, 3.75, C),
           round_tower("rear_l", -1.55, -2.05, .8, .68, 3.9, C, blend=.06), round_tower("rear_r", 1.55, -2.05, .8, .68, 3.9, C, blend=.06)]
    # feet: a rounded earth roll round every drum
    for n_, x, z, r in (("back", 0, -.55, 2.25), ("wl", -1.7, .45, 1.08), ("wr", 1.7, .45, 1.08), ("fr", 0, fz, 1.28), ("tl", -2.85, .55, .74), ("tr", 2.85, .55, .74), ("rl", -1.55, -2.05, .8), ("rr", 1.55, -2.05, .8)):
        mud.append(cyl("foot_"+n_, [x, .09, z], r+.12, .22, CD, round=.85, blend=.06))
    # the roof terrace: sunk into the back and front drums, with a rim all round
    mud += [cyl("terrace", [0, 3.9, -.55], 1.82, 1.6, CD, mode="sub", round=.1),
            cyl("wl_dip", [-1.7, 3.7, .45], .66, .9, CD, mode="sub", round=.2), cyl("wr_dip", [1.7, 3.7, .45], .66, .9, CD, mode="sub", round=.2),
            cyl("deck", [0, 3.95, fz], .82, .9, CD, mode="sub", round=.15)]
    # notched back parapet: raised rounded lumps
    for i, a in enumerate((-38, 0, 38)):
        s, co = math.sin(math.radians(a)), math.cos(math.radians(a))
        mud.append(box(f"lump{i}", R([1.93*s, 3.68, -.55-1.93*co]), [.78, .72, .32], C, rotate=[0, -a, 0], round=.55, cone=.3, blend=.08))
    # door
    zf = fz+1.2
    mud += [B("lintel", -.62, .62, 1.78, 1.98, fz+.9, zf+.07, MUD_L, round=.3),
            box("lintel_line", [0, 1.88, zf+.08], [1.3, .035, .05], CD, mode="sub"),
            B("door_hole", -.4, .4, .12, 1.76, fz+.1, fz+2, DARK, mode="sub"),
            cyl("sill", [0, .08, fz+1.3], .62, .18, MUD_L, round=.7, blend=.05),
            box("floor", [0, -1, 0], [12, 2, 12], CD, mode="sub")]
    for n_, x in (("hl", -2.85), ("hr", 2.85)):
        mud.append(ball(n_, [x+.12*(1 if x < 0 else -1), 2.75, 1.19], [.17, .2, .22], DARK, mode="sub"))
    # loopholes and air holes on the sides and back
    for i, (x, y, z) in enumerate(((-.55, 2.35, -2.73), (.55, 2.35, -2.73), (0, 1.4, -2.77), (-1.55, 2.6, -2.79), (1.55, 2.6, -2.79), (-3.5, 2.5, .55), (3.5, 2.5, .55), (-2.25, 1.9, -.6), (2.25, 1.9, -.6))):
        mud.append(ball(f"vent{i}", [x, y, z], [.22, .26, .22], DARK, mode="sub"))
    wood = [pegs("side_l", 0, -.55, 2.12, 2.9, [248, 262, 276]), pegs("side_r", 0, -.55, 2.12, 2.9, [84, 98, 112]), pegs("rear_l_pegs", -1.55, -2.05, .7, 3.2, [180, 215, 250]), pegs("rear_r_pegs", 1.55, -2.05, .7, 3.2, [110, 145, 180]),
            pegs("front_pegs", 0, fz, 1.12, 3.15, [-44, -28, -12, 4, 20, 36]),
            pegs("wl_pegs", -1.7, .45, .97, 2.95, [-30, -14, 2, 18]), pegs("wr_pegs", 1.7, .45, .97, 2.95, [-18, -2, 14, 30]),
            pegs("back_pegs", 0, -.55, 2.12, 2.9, [150, 165, 180, 195, 210])]
    thatch, sticks = [], []
    for n_, x in (("l", -2.85), ("r", 2.85)):
        roof = thatch_tiers("tier_"+n_, 1.04, 1.36, 4, 30, y0=3.62)
        thatch.append(grp("roof_"+n_, roof, at=[x, 0, .55]))
        for i, (a, b) in enumerate(((-.17, 0), (.17, 0), (0, .15), (-.09, -.14))):
            sticks.append(rod(f"stick_{n_}{i}", (x, 4.9, .55), (x+a, 5.36, .55+b), .028, PALM_D))
    about = ("Mass: a Tata Somba house of battered round mud towers on rolled feet: a front drum with the doorway and terrace, two thin turrets under four-tier thatch cones with stick tips, swelling walls between, a great back drum with a sunk roof terrace and three raised lumps on its parapet, two rear towers. Palm peg ends in rows. Doorway open.")
    return (about, tags("house", ["tata somba", "tower house", "mud castle house", "two storey hut", "batammariba house"], "ground", {"Mud": {"material": "mud", "hollow": True}, "Wood": "log", "Thatch": {"material": "thatch", "hollow": True}}, setting=["home", "farm"]),
            [L("Mud", mud, .97), L("Wood", wood+sticks, .85), L("Thatch", thatch, .98)])


# ================================================================ 8 musgum shell house
@design("buildings/house_shell_earth")
def house_shell_earth():
    C, CL_, CD = "#b98550", "#c4915b", "#8d5e34"
    rnd = random.Random(8)
    prof = [[2.72, 0], [2.66, .7], [2.50, 1.6], [2.20, 2.6], [1.74, 3.6], [1.16, 4.5], [.62, 5.1], [.40, 5.4], [.30, 5.55]]
    def pr(y): return next(r0+(r1-r0)*(y-y0)/(y1-y0) for (r0, y0), (r1, y1) in zip(prof, prof[1:]) if y0 <= y <= y1)
    mud = [lathe("shell", [0, 2.775, 0], [[r, y-2.775] for r, y in prof], C)]
    N = 30
    for i in range(N):
        a = 2*math.pi*(i+.5)/N
        ys = [.05, .75, 1.5, 2.25, 3.0, 3.7, 4.35] if i % 2 else [.05, .75, 1.5, 2.25, 3.0, 3.8, 4.6, 5.0]
        pts = []
        for j, y in enumerate(ys):
            aa = a+rnd.uniform(-.018, .018); r = pr(y)+.015; t = .135*(1-.58*y/5.3)
            pts.append((r*math.sin(aa), y, r*math.cos(aa), t*rnd.uniform(.9, 1.1)))
        pts[-1] = (pts[-1][0]*.95, pts[-1][1], pts[-1][2]*.95, .02)
        mud.append(spl(f"rib{i}", pts, CL_, .045))
        if i % 2 or i % 7 == 0:                           # uneven clumps where ribs meet the ground
            fr = 2.72
            mud.append(box(f"toe{i}", R([fr*math.sin(a), .09, fr*math.cos(a)]), R([rnd.uniform(.3, .75), rnd.uniform(.16, .3), rnd.uniform(.34, .5)]), CD, rotate=[0, round(math.degrees(a)+rnd.uniform(-9, 9), 1), 0], round=.6, blend=.09))
    mud.append(lathe("foot_roll", [0, .11, 0], [[2.74, -.11], [2.82, -.04], [2.8, .05], [2.66, .13]], CD, blend=.07))
    mud += [ring_band("collar", 4.93, .09, pr(4.93)+.05, CD), ring_band("collar2", 5.12, .07, pr(5.12)+.045, CD),
            cyl("neck", [0, 5.68, 0], .27, .36, C, round=.2, blend=.08), cyl("lip", [0, 5.86, 0], .31, .1, CL_, round=.6)]
    # doorway: a proud pointed frame, then the hollow and the opening
    mud += [grp("porch", [parch("frame", 0, 0, 1.6, 1.45, 1.15, 2.42, .72, CL_)], blend=.09),
            lathe("inside", [0, 2.5, 0], [[2.3, -2.4], [2.24, -1.8], [2.08, -.9], [1.78, .1], [1.32, 1.1], [.75, 2.0], [.2, 2.55], [0, 2.6]], DARK, mode="sub"),
            parch("door", 0, .1, .98, 1.35, .78, 2.4, 1.6, "#4f3019", mode="sub"),
            cyl("flue", [0, 5.6, 0], .13, 1.4, DARK, mode="sub"),
            cyl("sill", [0, .06, 2.82], .62, .14, CD, round=.7),
            box("ground", [0, -1, 0], [10, 2, 10], CD, mode="sub")]
    about = ("Mass: a Musgum dome 5.9 m high, a parabolic earth shell with a real cavity, a short open neck at the top. Added: thirty tapering ribs up the outside, alternately long and short, two collar rings, lumpy toes round the foot. Cut: a tall pointed doorway in a proud frame.")
    return (about, tags("house", ["musgum house", "mud dome", "beehive house", "shell house", "clay hut"], "ground", {"Mud": {"material": "mud", "hollow": True}}, setting=["home", "town"]),
            [L("Mud", mud, .97)])
def ring_band(n, y, h, r, c): return grp(n, [cyl("o", [0, y, 0], r, h, c, round=.8), cyl("i", [0, y, 0], r-.16, h+.2, c, mode="sub")])


# ================================================================ 9 kasbah
@design("buildings/fort_kasbah")
def fort_kasbah():
    C, CL_, CD = "#b5784a", "#c48c5c", "#8b5631"
    a = 3.9                                               # tower centres at +-a
    TW, TH, cone = 2.3, 6.3, .10
    def hw(y): return TW/2*(1-cone*y/TH)
    wh = 4.15
    mud = []
    # curtain walls with a walk, parapet ledge and merlons
    def curtain(n, door=False):
        k = [B("wall", -a+.6, a-.6, 0, wh, -.34, .34, C),
             B("foot", -a+.6, a-.6, 0, .55, -.42, .42, CD, round=.08),
             B("ledge", -a+.6, a-.6, wh-.75, wh-.6, -.44, .44, CL_, round=.2),
             B("parapet", -a+.6, a-.6, wh-.62, wh, -.40, .40, C)]
        r11 = lin(11, 1, 1, .49, 0, 0)
        k += [B("merlon_low", -.15, .15, wh-.05, wh+.32, .16, .36, C, repeat=r11), B("merlon_top", -.075, .075, wh+.28, wh+.52, .16, .36, C, repeat=r11),
              B("slit", -.07, .07, wh-1.25, wh-.86, .2, .6, DARK, mode="sub", repeat=r11), B("loop", -.08, .08, wh-.52, wh-.12, .28, .6, DARK, mode="sub", repeat=r11)]
        return grp(n, k)
    mud += [grp("front", [curtain("c", True)], at=[0, 0, a]), grp("back", [grp("t", [curtain("c")], rotate=[0, 180, 0])], at=[0, 0, -a]),
            grp("east", [grp("t", [curtain("c")], rotate=[0, 90, 0])], at=[a, 0, 0]), grp("west", [grp("t", [curtain("c")], rotate=[0, -90, 0])], at=[-a, 0, 0])]
    # towers
    def face():
        return [B("tall", -.09, .09, 4.55, 5.15, hw(4.8)-.22, hw(4.8)+.4, DARK, repeat=lin(3, 1, 1, .42, 0, 0)),
                box("dia_a", R([0, 4.1, hw(4.1)+.1]), [.15, .15, .55], DARK, rotate=[0, 0, 45], repeat=lin(3, 1, 1, .3, 0, 0)),
                box("dia_b", R([0, 3.82, hw(3.82)+.1]), [.15, .15, .55], DARK, rotate=[0, 0, 45], repeat=lin(2, 1, 1, .3, 0, 0))]
    tw = [box("shaft", [0, TH/2, 0], [TW, TH, TW], C, cone=cone, round=.02),
          box("foot", [0, .3, 0], [TW+.16, .6, TW+.16], CD, round=.06),
          B("band", -hw(5.5)-.09, hw(5.5)+.09, 5.45, 5.62, -hw(5.5)-.09, hw(5.5)+.09, CL_, round=.2),
          B("head", -hw(5.6)-.03, hw(5.6)+.03, 5.6, TH+.3, -hw(5.6)-.03, hw(5.6)+.03, C),
          B("deck", -hw(TH)+.22, hw(TH)-.22, TH-.05, TH+1, -hw(TH)+.22, hw(TH)-.22, CD, mode="sub")]
    e = hw(5.6)-.1; y = TH+.3; c_ = e-.06
    crown = [B("cm_a", c_-.18, c_+.18, y-.05, y+.38, c_-.18, c_+.18, C, mirror="xz"), B("cm_b", c_-.09, c_+.09, y+.34, y+.62, c_-.18, c_+.18, C, mirror="xz"),
             B("fm_a", -.17, .17, y-.05, y+.30, e-.12, e+.12, C, mirror="z"), B("fm_b", -.085, .085, y+.26, y+.48, e-.12, e+.12, C, mirror="z"),
             B("sm_a", e-.12, e+.12, y-.05, y+.30, -.17, .17, C, mirror="x"), B("sm_b", e-.12, e+.12, y+.26, y+.48, -.085, .085, C, mirror="x")]
    holes = sides("holes", face()); holes["mode"] = "sub"
    mud.append(grp("towers", [grp("tower", tw+crown+[holes], at=[a, 0, a])], mirror="xz"))
    # inner keep in the back of the court
    mud += [B("house", -1.9, 1.9, 0, 4.0, -a+.2, -1.5, C, round=.03),
            B("house_cap", -2.0, 2.0, 3.95, 4.15, -a+.2, -1.4, CL_, round=.3),
            B("house_deck", -1.6, 1.6, 4.05, 5, -a+.5, -1.8, CD, mode="sub")]
    mud += [B("hm_a", -.17, .17, 4.05, 4.4, -1.74, -1.5, C, repeat=lin(6, 1, 1, .68, 0, 0)), B("hm_b", -.085, .085, 4.36, 4.56, -1.74, -1.5, C, repeat=lin(6, 1, 1, .68, 0, 0))]
    mud += [parch(f"hwin{i}", x, 2.3, .42, 2.95, .3, -1.5, .5, DARK, mode="sub") for i, x in enumerate((-1.2, 0, 1.2))]
    mud.append(parch("house_door", 0, .1, 1.0, 1.6, .5, -1.5, .7, DARK, mode="sub"))
    # gate in the front wall
    zf = a+.34
    mud += [B("gate_block", -1.2, 1.2, 0, 2.95, a-.4, zf+.16, C, round=.04),
            B("gate_cap", -1.28, 1.28, 2.9, 3.06, a-.42, zf+.22, CL_, round=.3),
            parch("gate_rim", 0, -.2, 1.66, 1.85, .7, zf+.16, .14, CD, mode="sub"),
            parch("gate_hole", 0, -.2, 1.4, 1.8, .6, a+.25, .75, CD, mode="sub"),
            parch("gate_through", 0, -.2, 1.28, 1.76, .56, a-.3, 1.2, DARK, mode="sub"),
            box("ground", [0, -1, 0], [14, 2, 14], CD, mode="sub")]
    leaves = []
    for n_, x0, x1, hl in (("left", -.69, -.004, True), ("right", .004, .69, False)):
        lf = plank_door("leaf_"+n_, x0, x1, .03, 2.36, a+.14, .1, hinge_left=hl)
        lf["children"].append(parch("shape", 0, 0, 1.38, 1.8, .59, a+.14, .4, PALM, mode="intersect"))
        leaves.append(lf)
    about = ("Mass: a square kasbah 10 m a side: four battered square towers with a moulded head, stepped merlons and pierced patterns of slits and diamonds on every face, curtain walls with two rows of slits, a ledge and merlons, an inner house at the back of the court, and an arched gate with two hinged plank leaves in the front.")
    return (about, tags("fortress", ["kasbah", "mud fort", "desert fortress", "earth castle", "citadel"], "ground", {"Mud": {"material": "mud", "hollow": True}, "Wood_left": "lumber", "Wood_right": "lumber"},
                        parts={"left_leaf": hinge("Wood_left", -.69, a+.14), "right_leaf": hinge("Wood_right", .69, a+.14)}, setting=["palace", "town"]),
            [L("Mud", mud, .97), L("Wood_left", [leaves[0]], .75), L("Wood_right", [leaves[1]], .75)])


# ================================================================ write
NUM = ROOT / "_scratch/sh37/numbers.json"
def main(names):
    NUM.parent.mkdir(parents=True, exist_ok=True)
    num = json.loads(NUM.read_text()) if NUM.exists() else {}
    for t in names:
        d = ROOT / TYPES[t]
        if t not in num:
            i = 1
            while (d / "candidates" / f"c{i:02d}.json").exists(): i += 1
            num[t] = f"c{i:02d}"
        about, tg, layers = FUN[t]()
        (d / "candidates").mkdir(exist_ok=True)
        (d / "candidates" / f"{num[t]}.json").write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, indent=1), encoding="utf-8")
        NUM.write_text(json.dumps(num))
        print(TYPES[t], num[t], "shapes", sum(count(s) for l in layers for s in l["shapes"]))
def count(x): return sum(count(q) for q in x["children"]) if "children" in x else 1

if __name__ == "__main__":
    main(sys.argv[1:])
