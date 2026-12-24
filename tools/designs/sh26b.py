# part 2, run inside sh26.py's namespace
import itertools
from sh25 import shell, stamp, bloom, leaf, WHITE, BLUE

def onskin(n, f, a, y, s, petals=6, leaves=True):
    """A raised bloom of flattened beads lying on a turned surface at angle a, height y."""
    def pt(x, yy, d): return P(x, yy, math.sqrt(max(0, f(yy)**2-x*x))-.001)
    k = [ball("eye", pt(0, y, 0), [s*.7, s*.7, .01], BLUE)]
    for i in range(petals):
        t = 360*i/petals+90; k.append(ball(f"p{i}", pt(s*cs(t), y+s*sn(t), 0), [s*.95, s*.95, .009], BLUE))
    if leaves:
        for h in (1, -1):
            k += [ball(f"l{h}", pt(h*s*2.1, y-s*.1*h, 0), [s*1.3, s*.6, .009], BLUE, rotate=[0, h*math.degrees(math.asin(min(.9, s*2.1/f(y)))), h*30])]
    return grp(n, k, rotate=[0, r4(a), 0])

# ------------------------------------------------------------------ porcelain garden stool
@design("furniture/stool_drum")
def stool_drum():
    H = .46
    f = nspline([(.0, .145), (.05, .162), (.14, .18), (.23, .187), (.32, .18), (.41, .162), (.46, .145)])
    body = [turned("barrel", f, 0, H, WHITE, k=19),
            lathe("cavity", [0, 0, 0], [P(0, -.04), P(f(0)-.035, -.02)]+[P(f(y)-.026, y) for y in (.05, .14, .23, .32, .41)]+[P(f(.43)-.04, .43), P(0, .433)], "#cfd3cc", mode="sub"),
            ring("top_lip", H-.014, H+.006, .152, .12, WHITE, round=.5)]
    hole = [grp(f"petal{i}", [almond("p", [0, .045, 0], .024, .04, .5, "#cfd3cc")], rotate=[0, 0, 90*i]) for i in range(4)]
    body.append(grp("coins", [grp("x", hole, at=[0, .23, .17]), grp("x2", hole, at=[0, .23, -.17]), grp("z", [grp("t", hole, at=[0, .23, .17])], rotate=[0, 90, 0]),
                             grp("z2", [grp("t", hole, at=[0, .23, .17])], rotate=[0, -90, 0]), grp("top", [grp("t", hole, rotate=[90, 0, 0])], at=[0, H, 0])], mode="sub"))
    blue = []
    for n, y in (("lo", .062), ("hi", H-.062)):
        blue.append(ball(f"boss_{n}", [0, y, 0], [.028, .028, .028], BLUE, repeat=rad(18, r4(f(y)+.002))))
    for n, y in (("a", .025), ("b", .1), ("c", H-.1), ("d", H-.025)):
        blue.append(ring("band_"+n, y-.006, y+.006, f(y)+.004, f(y)-.008, BLUE, round=.4))
    pts = []
    for i in range(17):
        t = 360*i/16; x, y = .087*cs(t), .23+.087*sn(t)
        pts.append(P(x, y, math.sqrt(f(y)**2-x*x)-.003, .0095))
    blue += [grp(f"coin_rim{i}", [spl("o", pts, BLUE)], rotate=[0, 90*i, 0]) for i in range(4)]
    for i in range(4):
        a = 90*i+45
        blue.append(onskin(f"bloom{i}", f, a, .23, .022, 6, False))
        blue += [grp(f"bud{i}{j}", [ball("b", [0, y, r4(f(y)-.001)], [.018, .04, .01], BLUE)], rotate=[0, a, 0]) for j, y in enumerate((.172, .288))]
    about = "Mass: a hollow barrel of porcelain, widest at the middle, with a flat seat. Cut: a four-petal coin piercing on each side and in the top. Added: two rows of round bosses, blue bands, blue rings round the piercings and a bloom between them."
    return about, tags("stool", ["garden stool", "porcelain stool", "drum stool", "seat", "chinese stool"], "ground",
                       {"Porcelain": M("porcelain", "glazed", hollow=True), "Porcelain_blue": M("porcelain", "glazed", hollow=True)}, setting=["home", "garden"]), [L("Porcelain", body, .2), L("Porcelain_blue", blue, .2)]

# ------------------------------------------------------------------ folding stool
@design("furniture/stool_folding")
def stool_folding():
    W, WL, WD = "#7a4a2c", "#94603a", "#4a2a17"
    X, H, Z = .2, .42, .19
    fr = []
    for n, z, s in (("front", Z, 1), ("back", Z, -1)):
        fr += [rod(n+"_a", (-X, .03, s*z), (X, H, s*z), .02, W), rod(n+"_b", (X, .03, s*z), (-X, H, s*z), .02, W),
               cyl(n+"_pin", [0, (H+.03)/2, s*(z+.022)], .022, .016, "#b08d3f", axis="z", round=.3)]
    poles = [grp("seat_poles", [cyl("p", [X, H, 0], .028, .50, WL, axis="z", round=.2)], mirror="x"),
             grp("foot_poles", [cyl("p", [X, .028, 0], .028, .50, W, axis="z", round=.2)], mirror="x"),
             cyl("pivot", [0, (H+.03)/2, 0], .016, 2*Z+.02, WD, axis="z")]
    bind = [grp("wraps", [cyl("w", [X, H, Z+.025], .033, .014, "#3f2414", axis="z", round=.3), cyl("w2", [X, H, Z+.044], .033, .012, "#3f2414", axis="z", round=.3)], mirror="xz")]
    weave = [box("mat", [0, H+.008, 0], [2*X, .016, .36], "#8a5a34")]
    weave += [box("warp", [0, H+.017, 0], [.044, .01, .352], "#b08350", round=.3, repeat=lin(6, 1, 1, .062, 0, 0)),
              box("weft", [0, H+.0185, 0], [2*X-.05, .009, .034], "#9a6b3e", round=.3, repeat=lin(1, 1, 6, 0, 0, .06)),
              grp("over", [box("k", [0, H+.021, 0], [.044, .008, .036], "#b08350", round=.3, repeat=lin(3, 1, 3, .124, 0, .12))], at=[0, 0, 0]),
              grp("over2", [box("k", [0, H+.021, 0], [.044, .008, .036], "#b08350", round=.3, repeat=lin(2, 1, 2, .124, 0, .12))], at=[0, 0, 0])]
    about = "Mass: two pairs of crossed hardwood legs on a pivot rod, joined by round poles at the floor and the seat. Added: brass pivot caps, dark cord bindings at the pole ends, a woven seat stretched between the two upper poles."
    return about, tags("stool", ["folding stool", "camp stool", "seat", "folding chair"], "ground", {"Wood": M("lumber"), "Rope": M("rope"), "Cane": M("reed")}, setting=["home", "camp"]), \
        [L("Wood", fr+poles, .45), L("Rope", bind, .8), L("Cane", weave, .7)]

# ------------------------------------------------------------------ ginger jar
@design("ceramics/jar_ginger")
def jar_ginger():
    C, CL, CD = "#c0b696", "#d0c8aa", "#8d8264"
    f = nspline([(0, .098), (.04, .103), (.11, .127), (.19, .152), (.26, .158), (.31, .142), (.345, .105), (.37, .088), (.39, .09)])
    body = [turned("body", f, 0, .39, C, k=21), ring("foot", 0, .018, .104, .07, CD, round=.3), ring("shoulder_line", .366, .371, .11, f(.368)-.004, CD, mode="sub"),
            lathe("cavity", [0, 0, 0], [P(0, .03)]+[P(f(y)-.02, y) for y in (.05, .11, .19, .26, .31, .345)]+[P(.07, .38), P(.07, .43)], CD, mode="sub")]
    lid = [lathe("flange", [0, 0, 0], [[.092, .388], [.11, .394], [.11, .408], [.096, .414]], CL),
           lathe("dome", [0, 0, 0], [[.09, .405], [.089, .425], [.078, .448], [.055, .463], [.02, .47], [0, .4705]], C),
           ring("seat", .365, .39, .066, .05, CD), cyl("neck", [0, .476, 0], .018, .02, C), ball("knob", [0, .5, 0], [.056, .048, .056], CL), ring("knob_line", .498, .503, .04, .025, CD, mode="sub")]
    about = "Mass: a full-shouldered pale glazed jar on a low foot, hollow. Added: a loose domed lid with a flat flange and a ball knob. Cut: the inside and a fine line under the neck."
    return about, tags("jar", ["ginger jar", "lidded jar", "temple jar", "urn", "porcelain jar"], "surface", {"Stoneware": M("stoneware", hollow=True), "Stoneware_lid": M("stoneware", hollow=True)},
                       parts={"lid": part(["Stoneware_lid"])}, setting=["home", "kitchen"]), [L("Stoneware", body, .22), L("Stoneware_lid", lid, .22)]

# ------------------------------------------------------------------ bowl and chopsticks
@design("tableware/bowl_blue_white")
def bowl_blue_white():
    h, R = .185, .19
    y0 = .02
    f = nspline([(y0, .08), (.045, .125), (.08, .155), (.12, .173), (.155, .182), (h, R)])
    inner = [P(0, .045)]+[P(f(y)-.016, y) for y in (.06, .09, .125, .16)]+[P(R-.011, h), P(R-.006, h+.03)]
    w = [turned("wall", f, y0, h, WHITE), ring("foot", 0, y0+.006, .092, .07, WHITE, round=.25), lathe("cavity", [0, 0, 0], inner, WHITE, mode="sub")]
    pat = []
    for k in range(5):
        a = 72*k
        pat.append(onskin(f"f{k}", f, a, .098, .024, 6))
        pat.append(grp(f"d{k}", [ball("d", [0, .076, r4(f(.076)-.001)], [.02, .02, .009], BLUE), ball("e", [.01, .1, r4(math.sqrt(f(.1)**2-.0001)-.001)], [.014, .014, .009], BLUE)], rotate=[0, a+36, 0]))
    blue = [grp("sprigs", pat),
            grp("bands", [shell("band", f, h-.043, h-.008, BLUE, .0025, .006, 6), box("lattice", [0, h-.0255, 0], [.012, .012, .06], WHITE, mode="sub", rotate=[0, 0, 45]) if False else
                          grp("gaps", [box("g", [0, h-.0255, 0], [.011, .011, .05], WHITE, rotate=[0, 0, 45])], repeat=rad(32, r4(f(h-.025))), mode="sub")]),
            ring("lip", h-.004, h+.001, R+.0015, R-.004, BLUE), ring("low", .038, .048, f(.043)+.0025, f(.043)-.006, BLUE),
            ring("inner_band", h-.03, h-.012, f(h-.02)-.0125, f(h-.02)-.02, BLUE), ring("inner_line", h-.045, h-.039, f(h-.042)-.0135, f(h-.042)-.02, BLUE),
            ring("well", .0445, .048, .05, .042, BLUE), cyl("well_dot", [0, .0455, 0], .016, .004, BLUE)]
    st = []
    for i, (z0, z1) in enumerate(((.045, .02), (.082, .066))):
        a, b = (-.245, h+.007, z0), (.255, h+.008, z1)
        st.append({"name": f"stick{i}", "brush": "cylinder", "from": P(*a), "to": P(*b), "radius": .0085, "color": "#8a4a2a", "round": .2, "blend": 0})
        st.append(rod(f"tip{i}", a, tuple(p+(q-p)*.16 for p, q in zip(a, b)), .0095, "#4a2414"))
    about = "Mass: a thin-walled porcelain rice bowl on a foot ring, hollow. Added: cobalt bloom sprigs, a broad latticed rim band, inner rim and well lines; a pair of loose wooden chopsticks lying across the rim."
    return about, tags("bowl", ["rice bowl", "porcelain bowl", "blue and white bowl", "soup bowl", "chopsticks"], "surface",
                       {"Porcelain": M("porcelain", "glazed"), "Porcelain_blue": M("porcelain", "glazed"), "Wood_chopsticks": M("lumber", "lacquered")}, scale=2,
                       parts={"chopsticks": part(["Wood_chopsticks"])}, sockets={"soup": {"for": "water", "at": [0, .14, 0], "size": .32}}, setting=["home", "kitchen"]), \
        [L("Porcelain", w, .18), L("Porcelain_blue", blue, .18), L("Wood_chopsticks", st, .4)]

# ------------------------------------------------------------------ fortune sticks
@design("religious/sticks_fortune")
def sticks_fortune():
    C, CL, CD = "#b98446", "#d0a05c", "#7a5026"
    r, h = .1, .33
    cup = [cyl("tube", [0, h/2, 0], r, h, C, round=.02), ring("foot", 0, .03, r+.012, r-.02, CL, round=.4), ring("node", .046, .066, r+.007, r-.02, CL, round=.5), ring("lip", h-.035, h+.004, r+.009, r-.014, CL, round=.35),
           ring("groove", .034, .042, r+.02, r-.004, CD, mode="sub"), ring("groove2", h-.045, h-.037, r+.02, r-.004, CD, mode="sub"),
           cyl("hollow", [0, h/2+.03, 0], r-.015, h, CD, mode="sub"),
           grp("grain", [box("g", [0, .19, r], [.006, .19, .006], CD, mode="sub")], repeat=rad(14, 0))]
    cup.pop()
    for i, (a, y) in enumerate(((-28, .21), (5, .15), (35, .23), (70, .17), (-65, .16), (140, .2), (220, .18))):
        cup.append(grp(f"mark{i}", [almond("m", [0, 0, r], .009, .028, .007, CD), box("tie", [0, 0, r], [.026, .007, .007], CD)], at=[0, y, 0], rotate=[0, a, 0]))
    st = []
    for i, (bx_, bz, tx, tz, top) in enumerate(((.02, 0, -.125, .01, .59), (.0, .03, -.062, .05, .625), (-.02, -.02, -.012, -.05, .66), (.04, .01, .04, .02, .64),
                                                (-.04, .03, .078, .045, .615), (-.05, -.01, .115, -.02, .6), (.0, -.045, .03, -.08, .57), (-.01, .0, -.075, -.055, .575))):
        a, b = (bx_, .036, bz), (tx, top, tz)
        st.append(rod(f"stick{i}", a, b, .0085, "#d9b476"))
        st.append(rod(f"tip{i}", tuple(p+(q-p)*.9 for p, q in zip(a, b)), tuple(p+(q-p)*1.004 for p, q in zip(a, b)), .0095, "#a63a2b"))
    about = "Mass: a tall bamboo cup with raised node rings at foot and lip, hollow. Cut: grooves and small carved marks. Added: eight flat fortune sticks with red ends fanned out of it, loose."
    return about, tags("fortune_sticks", ["kau cim", "chien tung", "lot sticks", "divination sticks", "temple oracle"], "surface", {"Bamboo": M("bamboo", hollow=True), "Bamboo_sticks": M("bamboo")}, scale=2,
                       parts={"sticks": part(["Bamboo_sticks"])}, setting=["temple", "home"]), [L("Bamboo", cup, .4), L("Bamboo_sticks", st, .5)]

# ------------------------------------------------------------------ brass box
@design("containers/lock_box_brass")
def lock_box_brass():
    B1, BL_, BD_ = "#9c7f3c", "#c3a455", "#63501f"
    hw, H, hd, ys = .18, .25, .055, .175
    body = [B("body", -hw, hw, 0, ys, -hd, hd, B1, .05), B("well", -hw+.016, hw-.016, .016, ys+.05, -hd+.016, hd-.016, BD_, mode="sub"),
            B("base_bead", -hw-.006, hw+.006, 0, .014, -hd-.006, hd+.006, BL_, .4), B("mouth_bead", -hw-.004, hw+.004, ys-.012, ys-.001, -hd-.004, hd+.004, BL_, .4)]
    lid = [B("lid", -hw, hw, ys+.001, H, -hd, hd, B1, .08), B("under", -hw+.016, hw-.016, ys-.02, H-.016, -hd+.016, hd-.016, BD_, mode="sub"),
           B("lid_bead", -hw-.004, hw+.004, ys+.001, ys+.012, -hd-.004, hd+.004, BL_, .4)]
    z = hd+.001
    def filigree(n, x, y, sx, sy):
        k = [curl("c1", x+sx*.038, y+sy*.018, z, .014, 90 if sy > 0 else 270, -sx*sy, .007, BL_, 1.0, [(x+sx*.008, y+sy*.008)]),
             curl("c2", x+sx*.016, y+sy*.042, z, .012, 0 if sx > 0 else 180, sx*sy, .0065, BL_, 1.0, [(x+sx*.008, y+sy*.008)]),
             ball("dot", P(x+sx*.012, y+sy*.012, z), [.018, .018, .012], BL_)]
        return grp(n, k)
    body += [filigree("fl", -hw+.004, .016, 1, 1), filigree("fr", hw-.004, .016, -1, 1)]
    lid += [filigree("tl", -hw+.004, H-.004, 1, -1), filigree("tr", hw-.004, H-.004, -1, -1)]
    def cloud(n, pts, y, s=1.0, c=BL_, t=.008, dz=0):
        return grp(n, [cyl(f"l{i}", P(x*s, y+yy*s, z+dz), rr*s, t, c, axis="z", round=.3) for i, (x, yy, rr) in enumerate(pts)])
    body.append(cloud("plate", [(0, 0, .052), (-.05, .02, .028), (.05, .02, .028), (-.055, -.02, .025), (.055, -.02, .025), (-.025, -.045, .025), (.025, -.045, .025), (0, -.062, .018), (0, .035, .04)], .105))
    body.append(grp("plate_curls", [curl("c", .082, .12, z, .024, 180, -1, .0075, B1, 1.1, [(.055, .09), (.07, .1)])], mirror="x"))
    lid.append(cloud("top_cloud", [(0, 0, .03), (-.04, -.004, .022), (.04, -.004, .022), (-.07, -.012, .014), (.07, -.012, .014)], .218))
    strap = [B("strap", -.036, .036, .09, .215, z+.002, z+.014, BL_, .1), cloud("strap_end", [(0, 0, .034), (-.034, .012, .016), (.034, .012, .016), (0, -.028, .016)], .1, 1, BL_, .012, .008),
             cyl("bar", [0, .198, z+.027], .015, .17, BL_, axis="x", round=.2), grp("bar_ends", [cyl("e", [.09, .198, z+.027], .019, .016, BD_, axis="x", round=.3)], mirror="x")]
    body.append(grp("bar_eyes", [B("eye", .055, .075, .188, .2, hd-.004, z+.03, B1, .2)], mirror="x"))
    body.pop()
    knobs = [grp("knob", [ball("k", [.02, .1, z+.028], [.026, .034, .026], BD_), ball("cap", [.02, .118, z+.028], [.028, .014, .028], BL_), cyl("pin", [.02, .1, z+.016], .006, .02, BD_, axis="z")], mirror="x")]
    eyes = [grp("eyes", [B("eye", .05, .068, .187, .209, hd-.006, z+.032, B1, .3)], mirror="x")]
    about = "Mass: a flat upright brass case with a lid that takes its top third, hollow. Added: scrolled corner mounts, a cloud-edged lock plate, a hasp strap hanging from a rod through two eyes, two acorn lock pins."
    return about, tags("box", ["brass box", "lock box", "treasure box", "money box", "casket"], "surface", {"Brass": M("brass", hollow=True), "Brass_lid": M("brass", hollow=True)},
                       parts={"lid": part(["Brass_lid"], "hinge", [0, ys, -hd], [1, 0, 0])}, setting=["home", "palace"]), [L("Brass", body, .38, 1), L("Brass_lid", lid+strap+knobs+eyes, .38, 1)]

# ------------------------------------------------------------------ endless knot
def strands(p, q, walls):
    """he16.knot with a height at every crossing: list of (u, v, over) paths."""
    done = set(); out = []
    for i in range(2*p):
        for j in range(2*q):
            for d0 in ((1, 1), (1, -1)):
                a = (i, j+(d0[1] < 0))
                if (a[0]+a[1]) % 2 == 0 or (i+.5, j+.5) in done: continue
                mid = (i+.5, j+.5); m, d, pts = mid, d0, []
                while True:
                    done.add(m); n = (round(m[0]+d[0]/2), round(m[1]+d[1]/2))
                    w = "v" if n[0] in (0, 2*p) else "h" if n[1] in (0, 2*q) else walls.get(n)
                    pts.append((m[0], m[1], 0)); e = d
                    if w == "v": e = (-d[0], d[1]); pts.append((n[0]-d[0]*.3, n[1], 0))
                    elif w == "h": e = (d[0], -d[1]); pts.append((n[0], n[1]-d[1]*.3, 0))
                    else: pts.append((n[0], n[1], 1 if (n[0] % 2 == 0) == (d[0] == d[1]) else -1))
                    m = (n[0]+e[0]/2, n[1]+e[1]/2); d = e
                    if m == mid: break
                out.append([(x-p, y-q, z) for x, y, z in [*pts, pts[0]]])
    return out
def one_cord(p, q):
    inner = [(i, j) for i in range(1, 2*p) for j in range(1, 2*q) if (i+j) % 2]
    orbits = []
    for i, j in inner:
        o = frozenset({(i, j), (2*p-i, 2*q-j), (2*p-i, j), (i, 2*q-j)})
        if o not in orbits: orbits.append(o)
    for k in range(len(orbits)+1):
        for pick in itertools.combinations(orbits, k):
            for h in itertools.product("vh", repeat=k):
                walls = {n: t for o, t in zip(pick, h) for n in o}
                s = strands(p, q, walls)
                if len(s) == 1: return s[0], walls
    return strands(p, q, {})[0], {}

@design("decor/knot_tassel")
def knot_tassel():
    RD, RD_D, GD = "#b82c22", "#86190f", "#d1a53e"
    path, walls = one_cord(3, 3) if False else one_cord(3, 4)
    p_, q_ = 3, 4
    u = .0215; cy = .285
    def put(x, y, z):   # rotate the lattice 45 degrees
        return (u*(x-y)*.7071*1.0, cy+u*(x+y)*.7071, z*.0095)
    path, _ = one_cord(3, 3)
    pts = [P(*put(x, y, z), .0092) for x, y, z in path]
    ext = u*3*1.4142
    cord = [spl("knot", pts, RD)]
    top, bot = cy+ext-.008, cy-ext+.008
    cord += [sp("loop", [(0, top, 0, .0085), (-.014, top+.03, 0, .0085), (-.02, top+.065, 0, .0085), (0, top+.09, 0, .0085), (.02, top+.065, 0, .0085), (.014, top+.03, 0, .0085), (0, top, 0, .0085)], RD),
             ball("top_bead", [0, top+.018, 0], [.038, .034, .034], RD_D), ball("low_knot", [0, bot-.014, 0], [.036, .03, .034], RD_D)]
    cord.append(grp("ears", [sp("ear", [(ext-.02, cy+.012, 0, .0075), (ext+.008, cy+.018, 0, .0075), (ext+.015, cy, 0, .0075), (ext+.008, cy-.018, 0, .0075), (ext-.02, cy-.012, 0, .0075)], RD)], mirror="x"))
    ty = bot-.03
    gold = [cyl("collar", [0, ty-.012, 0], .024, .016, GD, round=.4), cyl("collar2", [0, ty-.028, 0], .028, .012, GD, round=.4), ball("bead", [0, ty+.002, 0], [.028, .022, .028], GD)]
    y1 = ty-.026
    tas = [lathe("tassel", [0, 0, 0], [P(.036, 0), P(.035, y1*.35), P(.028, y1*.75), P(.022, y1), P(0, y1+.008)], RD),
           box("cuts", [0, y1*.42, 0], [.006, y1*.9, .02], RD_D, mode="sub", repeat=rad(14, .034))]
    about = "Mass: one unbroken chunky red cord plaited into a square endless knot set on its point, strands passing over and under. Added: a hanging loop, side loops, gilt collar and bead, a thick cut tassel."
    return about, tags("knot", ["chinese knot", "lucky knot", "tassel", "good luck charm", "hanging decoration"], "wall", {"Silk": M("silk"), "Brass": M("brass", "gilded"), "Silk_tassel": M("silk")}, setting=["home", "town"]), \
        [L("Silk", cord, .6), L("Brass", gold, .35, 1), L("Silk_tassel", tas, .7)]

# ------------------------------------------------------------------ amulet
@design("decor/amulet_wood")
def amulet_wood():
    C, CL, CD = "#7b3c20", "#a25a2e", "#451d0c"
    cy, t = .128, .034
    plate = [B("mid", -.085, .085, cy-.11, cy+.11, -t/2, t/2, C, .25), cyl("top", [0, cy+.095, 0], .048, t, C, axis="z", round=.25), cyl("bot", [0, cy-.095, 0], .052, t, C, axis="z", round=.25),
             grp("lobes", [cyl("a", [.078, cy+.082, 0], .032, t, C, axis="z", round=.25), cyl("b", [.078, cy-.082, 0], .032, t, C, axis="z", round=.25), cyl("c", [.074, cy, 0], .028, t, C, axis="z", round=.25)], mirror="x"),
             grp("nicks", [cyl("n", [.118, cy+.043, 0], .022, .2, CD, axis="z"), cyl("m", [.118, cy-.043, 0], .022, .2, CD, axis="z")], mode="sub", mirror="x")]
    holes = []
    for x, y, a, b, ang in ((.055, .088, .011, .026, -40), (.073, .037, .01, .022, 10), (.073, -.037, .01, .022, -10), (.055, -.088, .011, .026, 40), (.022, .083, .009, .019, 70), (.022, -.083, .009, .019, -70)):
        holes.append(grp(f"h{len(holes)}", [almond("a", [0, 0, 0], a, b, .2, CD)], at=[x, cy+y, 0], rotate=[0, 0, ang]))
    plate.append(grp("pierce", holes, mode="sub", mirror="x"))
    plate.append(grp("sink", [cyl("o", [0, cy, t/2], .064, .014, CD, axis="z")], mode="sub", mirror="z"))
    plate.append(cyl("eye_boss", [0, cy+.132, 0], .022, t, C, axis="z", round=.3))
    plate.append(cyl("eye", [0, cy+.132, 0], .0085, .2, CD, axis="z", mode="sub"))
    f = t/2-.006
    med = [grp("rim", [cyl("o", [0, 0, 0], .062, .016, CL, axis="z", round=.2), cyl("i", [0, 0, 0], .049, .1, CL, axis="z", mode="sub")]),
           box("v", [0, 0, -.001], [.01, .1, .012], CL), box("h", [0, 0, -.001], [.1, .01, .012], CL),
           grp("sq", [box("o", [0, 0, 0], [.056, .056, .014], CL), box("i", [0, 0, 0], [.038, .038, .1], CL, mode="sub")]),
           grp("q", [box("a", [.031, .019, 0], [.022, .009, .012], CL), box("b", [.019, .031, 0], [.009, .022, .012], CL)], mirror="xy")]
    rel = [grp("medal", med, at=[0, cy, f+.002])]
    rel.append(grp("scrolls", [curl("a", .056, cy+.068, t/2, .016, 200, 1, .0062, CL, 1.1, [(.012, cy+.078), (.035, cy+.088)]),
                               curl("b", .056, cy-.068, t/2, .016, 160, -1, .0062, CL, 1.1, [(.012, cy-.078), (.035, cy-.088)]),
                               curl("c", .081, cy+.01, t/2, .011, 270, 1, .0058, CL, 1.0, [(.077, cy-.03)])], mirror="x"))
    rel.append(curl("top", .0, cy+.1, t/2, .012, 90, 1, .0062, CL, 1.2))
    plate.append(grp("relief", rel, mirror="z"))
    top = cy+.132
    cord = [sp("loop", [(0, top, .022, .0062), (-.016, top+.04, .008, .0062), (-.024, top+.08, 0, .0062), (0, top+.105, 0, .0062), (.024, top+.08, 0, .0062), (.016, top+.04, -.008, .0062), (0, top, -.022, .0062), (0, top-.012, 0, .0062), (0, top, .022, .0062)], "#a8301f")]
    bead = [ball("bead", [0, top+.043, 0], [.046, .034, .034], "#c03a26")]
    about = "Mass: a flat lobed hardwood plaque, both faces carved. Cut: pierced petal openings, a sunk round field, the cord hole. Added: a ringed medallion with a square lattice of bars, scrolling tendrils, a red cord loop with a bead."
    return about, tags("amulet", ["charm", "wooden pendant", "talisman", "lucky charm", "pendant"], "wall", {"Wood": M("lumber", "carved", "lacquered"), "Silk": M("silk"), "Wood_bead": M("lumber", "lacquered")}, scale=3, setting=["home", "temple"]), \
        [L("Wood", plate, .35), L("Silk", cord, .6), L("Wood_bead", bead, .3)]

# ------------------------------------------------------------------ swords
ST_, ST_D = "#aab0b6", "#7e858c"
def tassel(x, y, z, c="#b3251d", d="#7c1710", ln=.16):
    return [sp("cord", [(x, y, z, .007), (x+.03, y-.02, z+.008, .007), (x+.038, y-.06, z+.012, .007)], c), ball("knot", [x+.038, y-.07, z+.012], [.032, .03, .032], d),
            lathe("tassel", [x+.038, y-.07-ln, z+.012], [[.024, 0], [.022, ln*.4], [.012, ln*.82], [.008, ln]], c),
            box("cuts", [x+.038, y-.07-ln*.66, z+.012], [.004, ln*.7, .016], d, mode="sub", repeat=rad(8, .022))]

@design("arms/sabre_dao")
def sabre_dao():
    R, gy = 1.8, .80
    xs = lambda y: -R+math.sqrt(R*R-(gy-y)**2)
    W = nspline([(0, .02), (.05, .048), (.13, .084), (.25, .086), (.55, .066), (.80, .056), (.82, .056)])
    ys = [.011+(gy+.01-.011)*i/11 for i in range(12)]
    def flat(n, pts, c, t, y0=-.1, y1=1.2, extra=()):
        return grp(n, [spl(n+"_s", pts, c), box("slab", [0, (y0+y1)/2, pts[0][2] if False else 0], [1.2, y1-y0, t], c, mode="intersect"), *extra])
    steel = [flat("edge", [P(xs(y), y, 0, max(.01, W(y)/2)) for y in ys], "#d3d8dc", .01),
             flat("back", [P(xs(y)-.008, y, 0, max(.01, W(y)/2-.008)) for y in ys[1:]], ST_, .022),
             grp("fuller", [spl("f", [P(xs(y)-.016, y, .0185, .01) for y in ys[3:]], ST_D)], mode="sub", mirror="z")]
    brass = [grp("guard", [cyl("o", [0, 0, 0], .062, .026, BR, round=.3), ball("q", [.062, -.008, 0], [.034, .034, .03], BR_L), ball("q2", [-.062, .008, 0], [.034, .034, .03], BR_L), cyl("col", [0, -.028, 0], .034, .04, BR_L, round=.2)], at=[0, gy+.012, 0]),
             cyl("ferrule", [0, gy+.036, 0], .027, .022, BR_L, round=.3), cyl("cap", [0, gy+.208, 0], .029, .026, BR_L, round=.3),
             grp("pommel", [cyl("p", [0, 0, 0], .042, .044, BR, axis="z", round=.45), ball("boss", [0, 0, .02], [.038, .038, .022], BR_L, mirror="z"), ball("top", [0, .036, 0], [.034, .03, .034], BR_L)], at=[0, gy+.25, 0])]
    grip = [cyl("core", [0, gy+.12, 0], .023, .17, "#6e2a1c")]
    grip += [grp("wraps", [cyl("w", [0, 0, 0], .0265, .013, "#8e3a24", round=.6, rotate=[0, 0, 12])], at=[0, gy+.05+.0205*i, 0]) for i in range(8)]
    tas = tassel(.03, gy+.25, .0, ln=.15)
    # scabbard beside and a little behind, mouth up
    sx, sz = .083, -.022
    mouth = .73
    def seg(n, y0, y1, r, t, c):
        k = [y0-.03+(y1-y0+.06)*i/8 for i in range(9)]
        return grp(n, [spl(n+"_s", [P(xs(y)+sx, y, 0, r) for y in k], c), box("slab", [sx, (y0+y1)/2, 0], [.6, y1-y0, t], c, mode="intersect")], at=[0, 0, sz])
    scab = [seg("leather", .05, mouth, .042, .036, "#6e2b1c")]
    scab += [seg(f"r{i}", y, y+.016, .046, .042, "#4f1b11") for i, y in enumerate((.2, .235, .27, .46, .495, .53))]
    fit = [seg("mouth", mouth-.055, mouth, .049, .048, BR), seg("mouth_lip", mouth-.012, mouth+.004, .054, .056, BR_L), seg("band", .355, .39, .048, .046, BR),
           seg("chape", .04, .135, .048, .046, BR), seg("chape_lip", .128, .142, .052, .052, BR_L), ball("chape_end", [xs(.042)+sx, .046, sz], [.092, .056, .048], BR),
           torus("ring", (xs(.37)+sx+.052, .37, sz), (1, 0, 0), (0, 1, 0), .018, .0095, BR_L)]
    about = "Mass: a curved single-edged dao standing hilt up, spine on the inside of the curve, widening to a clipped point, its leather scabbard beside it. Added: fuller along the spine, disc guard, wrapped grip, round pommel with a red tassel, brass mouth, band and chape on the scabbard."
    return about, tags("sword", ["sabre", "dao", "broadsword", "chinese sword", "scimitar"], "held",
                       {"Steel": M("steel"), "Brass_sword": M("brass"), "Leather_sword": M("leather"), "Silk_sword": M("silk"), "Leather": M("leather", hollow=True), "Brass": M("brass", hollow=True)},
                       parts={"sword": part(["Steel", "Brass_sword", "Leather_sword", "Silk_sword"])}, setting=["palace"]), \
        [L("Steel", steel, .28, 1), L("Brass_sword", brass, .35, 1), L("Leather_sword", grip, .6), L("Silk_sword", tas, .7), L("Leather", scab, .5), L("Brass", fit, .35, 1)]

@design("arms/jian")
def jian():
    SH, SHL = "#2a2326", "#453a3d"
    JD_, JL_ = "#6fae82", "#9bcca6"
    y0, ym = .03, .77
    def oct_(n, a, b, w, d, c, rd=.0):
        return grp(n, [B("x", -w/2, w/2, a, b, -d*.28, d*.28, c, rd), box("y", [0, (a+b)/2, 0], [w*.66, b-a, d], c, round=rd), grp("e", [B("p", w*.33-.004, w/2, a, b, -.004, .004, c)], mirror="x")])
    sheath = [oct_("body", y0+.03, ym, .084, .038, SH, .12), B("spine", -.007, .007, y0+.09, ym-.08, -.022, .022, SHL, .3),
              B("slot", -.025, .025, y0+.1, ym+.05, -.009, .009, "#110d0e", mode="sub")]
    jade = [oct_("mouth", ym-.07, ym, .104, .054, JD_, .2), B("mouth_lip", -.058, .058, ym-.014, ym, -.03, .03, JL_, .3),
            oct_("band1", .6, .635, .1, .052, JD_, .25), oct_("band2", .4, .435, .1, .052, JD_, .25),
            grp("lugs", [torus("l", (.058, y, 0), (1, 0, 0), (0, 1, 0), .015, .0095, JL_) for y in (.6175, .4175)]),
            oct_("chape", y0+.02, .14, .104, .054, JD_, .2), ball("chape_end", [0, y0+.022, 0], [.106, .058, .054], JD_), ball("chape_tip", [0, y0, 0], [.032, .03, .028], JL_),
            grp("studs", [cyl("s", [0, y, .027], .016, .012, JL_, axis="z", round=.4) for y in (.098, ym-.04)], mirror="z")]
    blade = [grp("blade", [box("b", [0, .45, 0], [.042, .66, .012], ST_), ball("ricasso", [0, ym-.01, 0], [.046, .05, .016], ST_)])]
    g = ym+.012
    hilt = [grp("guard", [B("g", -.064, .064, g-.008, g+.04, -.03, .03, JD_, .3), grp("wing", [ball("w", [.064, g+.002, 0], [.044, .05, .048], JD_), ball("tip", [.078, g-.028, 0], [.026, .036, .028], JL_)], mirror="x"),
                          box("notch", [0, g-.022, 0], [.046, .046, .2], JD_, mode="sub", rotate=[0, 0, 45]), ball("gem", [0, g+.02, .03], [.034, .034, .016], JL_, mirror="z")]),
            cyl("f1", [0, g+.05, 0], .024, .022, JL_, round=.3), cyl("f2", [0, g+.228, 0], .024, .022, JL_, round=.3),
            grp("pommel", [B("p", -.04, .04, 0, .045, -.022, .022, JD_, .4), grp("c", [ball("c", [.034, .022, 0], [.04, .046, .04], JD_)], mirror="x"), ball("top", [0, .052, 0], [.042, .034, .034], JL_), cyl("eye", [0, .022, 0], .009, .2, "#2c4a36", axis="z", mode="sub")], at=[0, g+.235, 0])]
    grip = [cyl("core", [0, g+.14, 0], .02, .18, "#3a1c14"), cyl("wrap", [0, g+.14, 0], .0235, .011, "#7a2a20", round=.6, repeat=lin(1, 9, 1, 0, .0185, 0))]
    tas = tassel(.008, g+.262, .016, ln=.17)
    about = "Mass: a straight double-edged jian sheathed and standing hilt up in a flattened black lacquer scabbard. Added: jade mouth, two bands with hanging rings and chape, a winged jade guard, cord-wrapped grip, cloud pommel and a red tassel."
    return about, tags("sword", ["jian", "straight sword", "chinese sword", "tai chi sword", "sheathed sword"], "held",
                       {"Wood": M("lumber", "lacquered", hollow=True), "Jade": M("jade", "carved", "polished"), "Steel": M("steel"), "Jade_sword": M("jade", "carved", "polished"), "Leather_sword": M("leather"), "Silk_sword": M("silk")},
                       parts={"sword": part(["Steel", "Jade_sword", "Leather_sword", "Silk_sword"], "slide", [0, ym, 0], [0, 1, 0])}, setting=["palace"]), \
        [L("Wood", sheath, .25), L("Jade", jade, .25), L("Steel", blade, .28, 1), L("Jade_sword", hilt, .25), L("Leather_sword", grip, .6), L("Silk_sword", tas, .7)]
