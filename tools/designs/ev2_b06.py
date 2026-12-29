"""ev2 batch b06: 20 new everyday types. Usage: python tools/designs/ev2_b06.py [id ...]"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, ring, L

FUN = {}
def design(cat):
    def f(fn):
        FUN[fn.__name__] = (cat, fn); return fn
    return f
r4 = lambda v: round(v, 4)
def sn(a): return math.sin(math.radians(a))
def cs(a): return math.cos(math.radians(a))
def spl(n, pts, c, **k): return {"name": n, "points": [[r4(v) for v in p] for p in pts], "color": c, "blend": k.pop("blend", 0), "curvature": 1, **k}
def rod(n, a, b, r, c, rd=.3, **k): return {"name": n, "brush": "cylinder", "from": [r4(v) for v in a], "to": [r4(v) for v in b], "radius": r4(r), "color": c, "round": rd, "blend": k.pop("blend", 0), **k}
def M(m, *f, hollow=False, **k):
    d = {"material": m}
    if f: d["finish"] = [f[0]]
    if hollow: d["hollow"] = True
    return d
def tags(is_, aka, mount, layers, **k): return {"schema": 1, "is": is_, "aka": aka, "mount": mount, "layers": layers, **k}

# ------------------------------------------------------------------ wire fence
@design("garden")
def wire_fence():
    G, GD, C = "#a4abb1", "#80888f", "#8d8b86"
    X = 1.15; y0, y1 = .2, 1.72
    posts = [cyl("post", [X, .9, 0], .038, 1.76, G, mirror="x"), cyl("cap", [X, 1.79, 0], .048, .045, GD, round=.4, mirror="x"),
             cyl("rail_top", [0, y1, 0], .024, 2*X, G, axis="x"), cyl("rail_bot", [0, y0, 0], .024, 2*X, G, axis="x")]
    for i, y in enumerate((.42, .96, 1.5)):
        posts.append(cyl(f"clamp{i}", [X, y, 0], .047, .05, GD, mirror="x"))
    ym = (y0+y1)/2; H = y1-y0; W = 2*X; step = .17
    n = int((W+H)/step)+2
    wires = []
    for nm, a, z in (("diag_a", 45, .007), ("diag_b", -45, -.007)):
        wires.append(grp(nm, [grp("set", [box("wire", [0, 0, 0], [.017, H*1.5, .015], G)], at=[0, ym, z], rotate=[0, 0, a]) | {"repeat": lin(n, 1, 1, step, 0, 0)},
                              box("clip", [0, ym, z], [W, H, .08], G, mode="intersect")]))
    wires.append(cyl("tension", [X-.075, ym, 0], .012, H, GD, mirror="x"))
    feet = [box("foot", [X, .035, 0], [.2, .07, .52], C, round=.12, mirror="x"),
            box("lug", [X, .08, 0], [.12, .04, .12], "#77756f", mirror="x", round=.2)]
    about = "Mass: a temporary chain link panel: two posts with caps, top and bottom tube rails, crossed diagonal wires clipped to the frame, post clamps, two concrete feet."
    return about, tags("wire_fence", ["chain link fence", "fence", "mesh fence", "metal fence"], "ground", {"Metal": M("steel", hollow=True), "Concrete": M("concrete")}), \
        [L("Metal", posts+wires, .4, 1), L("Concrete", feet, .9)]

# ------------------------------------------------------------------ baby bottle
@design("household")
def baby_bottle():
    BODY, W, T, INK = "#cfe4ee", "#f4f4f0", "#e5b877", "#3f7fb8"
    prof = [[0, 0], [.028, .001], [.034, .007], [.0345, .02], [.0315, .048], [.0345, .08], [.035, .097], [.032, .108], [.026, .114], [.0255, .128]]
    body = [lathe("body", [0, 0, 0], prof, BODY), cyl("mouth", [0, .128, 0], .022, .03, BODY, mode="sub")]
    marks = []
    for i in range(6):
        y = .028+.012*i
        rr = .0316 if i in (1, 2) else .0325 if i == 3 else .0336
        w = .017 if i % 2 == 0 else .01
        marks.append(box(f"mark{i}", [-.004+w/2, y, rr-.0004 if i != 4 else .0342], [w, .0026, .004], INK))
    marks.append(box("scale", [-.0045, .058, .0318], [.0022, .064, .004], INK))
    collar = [cyl("collar", [0, .130, 0], .0335, .03, W, round=.18), box("rib", [0, .129, 0], [.0038, .021, .004], "#e2e2dc", round=.2, repeat=rad(24, .0332)),
              cyl("lip", [0, .148, 0], .026, .008, W, round=.4)]
    teat = [lathe("teat", [0, 0, 0], [[.024, .150], [.022, .156], [.0125, .165], [.0105, .175], [.0115, .181], [.0112, .186], [.0075, .1905], [0, .192]], T)]
    about = "Mass: a waisted lathe bottle, open neck, blue measure marks without digits on the front, white ribbed screw collar with lip and an amber rubber teat. Empty: milk goes in the socket."
    return about, tags("baby_bottle", ["feeding bottle", "milk bottle", "bottle"], "surface", {"Plastic": M("plastic", hollow=True), "Plastic_marks": M("plastic"), "Plastic_collar": M("plastic", hollow=True), "Rubber_teat": M("rubber", hollow=True)},
                       parts={"top": {"layers": ["Plastic_collar", "Rubber_teat"], "joint": "loose"}},
                       sockets={"milk": {"for": "milk", "at": [0, .085, 0], "size": .055}}), \
        [L("Plastic", body, .15), L("Plastic_marks", marks, .5), L("Plastic_collar", collar, .35), L("Rubber_teat", teat, .3)]

# ------------------------------------------------------------------ carpet
def rug_face(W, D, y, RED, CREAM, NAVY, GOLD):
    """Flat inlaid pattern on a field whose top is at y: each step 2 mm higher than the one under it. W along x (long), D along z."""
    def b(n, w, d, c, lvl, at=(0, 0), **k): return box(n, [at[0], y+.001*lvl-.003, at[1]], [w, .006, d], c, **k)
    out = [b("frame_navy", W-.1, D-.1, NAVY, 1), b("frame_cream", W-.3, D-.3, CREAM, 2), b("field", W-.36, D-.36, RED, 3)]
    step = .17
    nx = int((W-.3)/step); nz = int((D-.3)/step)
    out.append(b("bead_x", .065, .065, GOLD, 3, at=(0, D/2-.1), rotate=[0, 45, 0], mirror="z", repeat=lin(nx, 1, 1, step, 0, 0)))
    out.append(b("bead_z", .065, .065, GOLD, 3, at=(W/2-.1, 0), rotate=[0, 45, 0], mirror="x", repeat=lin(1, 1, nz-1, 0, 0, step)))
    s = D*.5
    def diamond(n, d, c, lvl, at=(0, 0), sx=1.45):
        a, bb = d*sx/2, d/2; h = math.hypot(a, bb); w = 2*a*bb/h; t = math.degrees(math.atan2(a, bb)); yy = y+.001*lvl-.003
        strip = lambda nm, ang, **k: grp(nm, [box("s", [0, 0, 0], [w, .006, 2*(a+bb)*1.5], c)], rotate=[0, r4(ang), 0], **k)
        return grp(n, [strip("p", -t), strip("q", t, mode="intersect")], at=[r4(at[0]), r4(yy), r4(at[1])])
    out += [diamond("medal_navy", s, NAVY, 4), diamond("medal_cream", s*.74, CREAM, 5), diamond("medal_red", s*.52, RED, 6), diamond("medal_gold", s*.26, GOLD, 7)]
    out += [diamond("drop", s*.2, NAVY, 4, at=(s*.9, 0)), ]
    out[-1]["mirror"] = "x"
    out.append(grp("corners", [b("corner_c", .24, .24, CREAM, 4, rotate=[0, 45, 0]), b("corner_n", .13, .13, NAVY, 5, rotate=[0, 45, 0])], at=[W/2-.33, 0, D/2-.33], mirror="xz"))
    return out

@design("household")
def carpet():
    RED, CREAM, NAVY, GOLD = "#9e3b30", "#e6d6ae", "#2c3f63", "#c4923f"
    W, D, T = 2.3, 1.5, .02
    wool = [box("base", [0, T/2, 0], [W, T, D], "#7d2c25", round=.3)] + rug_face(W, D, T, RED, CREAM, NAVY, GOLD)
    n = 40
    fringe = [box("hem", [W/2+.01, .006, 0], [.04, .012, D-.02], CREAM, mirror="x"),
              box("tassel", [W/2+.075, .006, 0], [.11, .012, .018], CREAM, round=.3, mirror="x", repeat=lin(1, 1, n, 0, 0, (D-.04)/(n-1)))]
    about = "Mass: a flat rectangular carpet, border bands, field, centre medallion and corner diamonds as inlaid steps of colour, cotton fringe on both short ends."
    return about, tags("carpet", ["rug", "persian rug", "floor mat"], "ground", {"Wool": M("wool"), "Cotton": M("cotton")}), [L("Wool", wool, .95), L("Cotton", fringe, .9)]

# ------------------------------------------------------------------ cat flap door
@design("household")
def cat_flap():
    OAK, OAK_D, OAK_L, BR, PL, FL = "#a2632f", "#7c4820", "#b4753c", "#c9a045", "#e6e4dd", "#4b5258"
    dw, dh = .9, 2.04; t = .045
    fr = [box("jamb", [dw/2+.035, (dh+.07)/2, 0], [.07, dh+.07, .11], OAK_D, mirror="x", round=.04),
          box("head", [0, dh+.035, 0], [dw+.01, .07, .11], OAK_D, round=.04)]
    fy, fw, fh = .31, .30, .36
    def panel(n, cy, w, h):
        return grp(n, [box("sink", [0, cy, t/2], [w, h, .022], OAK_D, mode="sub"), box("sinkb", [0, cy, -t/2], [w, h, .022], OAK_D, mode="sub")], mode="sub")
    def raised(n, cy, w, h):
        return box(n, [0, cy, 0], [w-.11, h-.11, t-.006], OAK_L, round=.12)
    door = [box("leaf", [0, dh/2+.004, 0], [dw-.008, dh-.01, t], OAK), panel("up", 1.48, .62, .86), panel("low", .70, .62, .46),
            raised("up_field", 1.48, .62, .86), raised("low_field", .70, .62, .46),
            box("hole", [0, fy, 0], [fw-.05, fh-.05, .3], PL, mode="sub")]
    metal = [cyl("rose", [-.36, 1.03, t/2+.004], .034, .012, BR, axis="z") , cyl("neck", [-.36, 1.03, t/2+.025], .012, .045, BR, axis="z"),
             ball("knob", [-.36, 1.03, t/2+.058], [.06, .06, .045], BR),
             cyl("rose_b", [-.36, 1.03, -t/2-.004], .034, .012, BR, axis="z"), cyl("neck_b", [-.36, 1.03, -t/2-.025], .012, .045, BR, axis="z"),
             ball("knob_b", [-.36, 1.03, -t/2-.058], [.06, .06, .045], BR),
             cyl("hinge", [dw/2-.002, .25, t/2], .012, .11, BR), cyl("hinge2", [dw/2-.002, 1.05, t/2], .012, .11, BR), cyl("hinge3", [dw/2-.002, 1.8, t/2], .012, .11, BR)]
    plast = [grp("flap_frame", [box("outer", [0, fy, 0], [fw, fh, t+.03], PL, round=.08), box("open", [0, fy, 0], [fw-.07, fh-.075, .3], "#c9c7c0", mode="sub")]),
             cyl("screw", [fw/2-.02, fy+fh/2-.02, t/2+.016], .007, .006, "#9a988f", axis="z", mirror="x"),
             cyl("screw2", [fw/2-.02, fy-fh/2+.02, t/2+.016], .007, .006, "#9a988f", axis="z", mirror="x"),
             box("latch", [0, fy-fh/2+.017, t/2+.018], [.05, .016, .012], "#b7b5ad", round=.3)]
    flap = [box("flap", [0, fy-.002, .004], [fw-.072, fh-.08, .012], FL, round=.15), box("flap_rim", [0, fy-.01, .011], [fw-.12, fh-.14, .006], "#5c646b", round=.2),
            cyl("flap_pin", [0, fy+(fh-.075)/2-.008, 0], .009, fw-.06, "#9a988f", axis="x")]
    about = "Mass: a plain oak house door in its frame, two sunk panels with raised fields both sides, brass knobs and three hinges, a white screwed cat flap frame cut through the lower rail with a dark hinged flap."
    return about, tags("cat_flap", ["pet door", "cat door", "dog flap", "door"], "opening",
                       {"Wood_frame": M("oak"), "Wood_door": M("oak"), "Metal_door": M("brass"), "Plastic_door": M("plastic"), "Plastic_flap": M("plastic")},
                       parts={"door": {"layers": ["Wood_door", "Metal_door", "Plastic_door"], "joint": "hinge", "pivot": [.45, 1.0, .022], "axis": [0, 1, 0]},
                              "flap": {"layers": ["Plastic_flap"], "joint": "hinge", "pivot": [0, r4(fy+(fh-.075)/2-.008), 0], "axis": [1, 0, 0], "on": "door"}},
                       cut={"shape": "rect", "at": [0, 0, 0], "size": [.98, 2.08]}), \
        [L("Wood_frame", fr, .55), L("Wood_door", door, .5), L("Metal_door", metal, .3, 1), L("Plastic_door", plast, .4), L("Plastic_flap", flap, .25)]

# ------------------------------------------------------------------ clothesline
@design("household")
def clothesline():
    WOOD, WD_D, ROPE, PEG = "#a5743f", "#80552c", "#e4dcc4", "#d4a564"
    X = 1.25
    wood = [cyl("post", [X, .93, 0], .045, 1.86, WOOD, round=.1, mirror="x"), cyl("cap", [X, 1.87, 0], .052, .035, WD_D, round=.4, mirror="x"),
            cyl("foot", [X, .03, 0], .085, .06, WD_D, round=.3, mirror="x")]
    liney = lambda x: 1.63+.11*(x/X)**2
    rope = [spl("line", [(x, liney(x), 0, .011) for x in (-X, -X*.66, -X*.33, 0, X*.33, X*.66, X)], ROPE),
            cyl("wrap", [X, 1.74, 0], .054, .045, ROPE, round=.4, mirror="x")]
    pegs = []
    def peg(x):
        y = liney(x)
        pegs.append(grp(f"peg{len(pegs)}", [box("a", [0, -.008, .014], [.024, .095, .016], PEG, round=.25), box("b", [0, -.008, -.014], [.024, .095, .016], PEG, round=.25),
                                            box("spring", [0, .006, 0], [.028, .012, .048], "#9aa0a6", round=.3)], at=[r4(x), r4(y), 0]))
    # T-shirt
    W1, W2 = "#f2f2ee", "#dcdcd6"; cx = -.72; top = liney(cx)-.012
    shirt = [box("torso", [cx, top-.29, 0], [.40, .58, .034], W1, round=.3),
             grp("sleeves_at", [grp("sleeves", [box("sleeve", [.235, -.11, 0], [.2, .17, .03], W1, rotate=[0, 0, -38], round=.25), box("hem", [.30, -.162, 0], [.022, .175, .036], W2, rotate=[0, 0, -38])], mirror="x")], at=[cx, top, 0]),
             cyl("neck", [cx, top+.012, 0], .09, .2, W2, axis="z", mode="sub"), box("hem", [cx, top-.56, 0], [.405, .022, .04], W2)]
    peg(cx-.16); peg(cx+.16)
    # socks
    S1, S2 = "#cfd3d8", "#8c949e"; socks = []
    for i, x in enumerate((-.22, .07)):
        t = liney(x)-.01
        socks.append(grp(f"sock{i}", [rod("leg", (0, -.02, 0), (0, -.27, 0), .048, S1, rd=.3), rod("foot", (0, -.26, 0), (-.11, -.35, 0), .048, S1, rd=1),
                                      cyl("cuff", [0, -.035, 0], .053, .05, S2, round=.3), cyl("stripe", [0, -.1, 0], .0505, .024, S2), cyl("stripe2", [0, -.14, 0], .0505, .024, S2),
                                      ball("toe", [-.11, -.35, 0], [.1, .1, .1], S2)], at=[r4(x), r4(t), 0]))
        peg(x)
    # jeans
    J, JD, ST = "#4a6f9e", "#35547d", "#d7a44a"; jx = .66; t = liney(jx)-.012
    leg = [box("leg", [.098, -.53, 0], [.165, .78, .036], J, rotate=[0, 0, 3.5], round=.12), box("cuff", [.121, -.90, 0], [.172, .05, .044], JD, rotate=[0, 0, 3.5], round=.15)]
    jeans = [box("hips", [0, -.14, 0], [.37, .26, .04], J, round=.15), grp("legs", leg, mirror="x"), box("band", [0, -.025, 0], [.38, .05, .048], JD, round=.15),
             box("fly", [0, -.13, .018], [.014, .17, .012], ST), grp("pocket", [box("seam", [.115, -.085, .019], [.09, .012, .01], ST, rotate=[0, 0, 28])], mirror="x"),
             cyl("button", [0, -.027, .026], .014, .012, ST, axis="z", round=.4), box("loop", [.11, -.025, 0], [.02, .065, .056], J, mirror="x")]
    jeans = [grp("jeans", jeans, at=[jx, r4(t), 0])]
    peg(jx-.16); peg(jx+.16)
    about = "Mass: two turned wooden posts and a sagging line; a white T-shirt, two striped socks and blue jeans hung by wooden pegs with springs."
    return about, tags("clothesline", ["washing line", "laundry line", "laundry", "hanging clothes"], "ground",
                       {"Wood": M("lumber"), "Rope": M("rope"), "Wood_pegs": M("lumber"), "Cotton_shirt": M("cotton"), "Cotton_socks": M("cotton"), "Cotton_jeans": M("cotton")},
                       parts={"shirt": {"layers": ["Cotton_shirt"], "joint": "loose"}, "socks": {"layers": ["Cotton_socks"], "joint": "loose"}, "jeans": {"layers": ["Cotton_jeans"], "joint": "loose"}}), \
        [L("Wood", wood, .7), L("Rope", rope, .9), L("Wood_pegs", pegs, .6), L("Cotton_shirt", shirt, .9), L("Cotton_socks", socks, .9), L("Cotton_jeans", jeans, .9)]

def ringz(n, at, R, r, c, axis="z", **k):
    """Flat ring: outer radius R, bore r, thickness r."""
    t = k.pop("t", R-r); rd = k.pop("round", .5); g = {x: k.pop(x) for x in ("rotate",) if x in k}
    return grp(n, [cyl("o", [0, 0, 0], R, t, c, axis=axis, round=rd), cyl("i", [0, 0, 0], r, t*3, c, axis=axis, mode="sub")], at=[r4(v) for v in at], **g, **k)

# ------------------------------------------------------------------ flying carpet
@design("household")
def flying_carpet():
    RED, CREAM, NAVY, GOLD, BASE = "#a63c2e", "#ead9ac", "#2b3d66", "#cc9a3e", "#80291f"
    Lx, D, T = 2.2, 1.4, .026; N = 34; dx = Lx/N; A = .13
    k = 2*math.pi/1.45
    f = lambda x: A*math.sin(k*x+.6)+.035*(x/(Lx/2))**2
    ymin = min(f(-Lx/2+Lx*i/400) for i in range(401))
    Y = lambda x: f(x)-ymin+T/2+.075
    slope = lambda x: math.degrees(math.atan((f(x+.001)-f(x-.001))/.002))
    wool, cot = [], []
    for i in range(N):
        x = -Lx/2+dx*(i+.5); ax = abs(x); w = dx/math.cos(math.radians(slope(x)))+.006
        kids = [box("base", [0, 0, 0], [w, T, D], BASE)]
        def band(n, zc, d, c, lvl, mirror=True):
            if d < .012: return
            kids.append(box(n, [0, T/2+.0012*lvl-.004, zc], [w, .008, d], c, **({"mirror": "z"} if mirror else {})))
        if ax < Lx/2-.07:
            band("navy", 0, D-.1, NAVY, 1, False)
            if ax < Lx/2-.16:
                band("cream", 0, D-.3, CREAM, 2, False); band("field", 0, D-.37, RED, 3, False)
                if i % 2 == 0: band("bead", D/2-.1, .055, GOLD, 4)
                h = 1-ax/.55
                if h > 0:
                    band("m_navy", 0, .72*h, NAVY, 4, False); band("m_cream", 0, .72*h-.12, CREAM, 5, False)
                    band("m_red", 0, .72*h-.24, RED, 6, False); band("m_gold", 0, .72*h-.46, GOLD, 7, False)
                cx = abs(ax-.72)
                if cx < .12: band("corner", .33, .24-2*cx, CREAM, 4); band("corner_in", .33, .13-2*cx, NAVY, 5)
        else:
            band("edge", 0, D-.1, CREAM, 1, False)
        wool.append(grp(f"strip{i}", kids, at=[r4(x), r4(Y(x)), 0], rotate=[0, 0, r4(slope(x))]))
    for s in (-1, 1):
        x = s*(Lx/2+.05); a = slope(s*Lx/2)
        cot.append(grp(f"fringe{s}", [box("tassel", [0, 0, 0], [.12, .014, .018], CREAM, round=.3, repeat=lin(1, 1, 32, 0, 0, (D-.1)/31))],
                       at=[r4(x), r4(Y(s*Lx/2)+s*.05*math.tan(math.radians(a))), 0], rotate=[0, 0, r4(a)]))
        for z in (-D/2+.015, D/2-.015):
            x0 = s*(Lx/2-.02); y0 = Y(s*Lx/2)
            e = (x0+s*.07, y0-.05, z)
            cot += [rod(f"cord{s}{z}", (x0, y0, z), e, .012, GOLD), ball(f"knot{s}{z}", list(map(r4, e)), [.045]*3, GOLD),
                    lathe(f"skirt{s}{z}", [r4(e[0]), r4(e[1]-.05), r4(z)], [[0, -.045], [.036, -.04], [.02, .02], [.008, .048]], CREAM)]
    about = "Mass: a carpet rippling in one and a half waves, built of short strips that follow the slope; woven border, medallion and corner diamonds in stepped colour, cream fringe and four hanging corner tassels."
    return about, tags("flying_carpet", ["magic carpet", "carpet", "flying rug"], "ground", {"Wool": M("wool"), "Cotton": M("cotton")}, setting=["palace"]), [L("Wool", wool, .95), L("Cotton", cot, .9)]

# ------------------------------------------------------------------ grocery bag
@design("household")
def grocery_bag():
    K, KD, KL = "#c59a63", "#a67c48", "#d3ac77"
    W, D, H = .30, .18, .34
    bag = [box("shell", [0, H/2, 0], [W, H, D], K, round=.02),
           box("inside", [0, H/2+.02, 0], [W-.016, H, D-.016], KD, mode="sub"),
           grp("zig", [box("tooth", [0, H, 0], [.018, .018, D+.1], KD, rotate=[0, 0, 45], repeat=lin(13, 1, 1, W/13, 0, 0))], mode="sub"),
           grp("zig_side", [box("tooth", [0, H, 0], [W+.1, .018, .018], KD, rotate=[45, 0, 0], repeat=lin(1, 1, 7, 0, 0, D/7))], mode="sub"),
           box("fold_line", [0, .1, 0], [W+.04, .007, D+.04], KD, mode="seam", blend=.003),
           box("gusset", [W/2, H/2+.05, 0], [.04, H, .006], KD, mode="seam", blend=.003, mirror="x"),
           grp("diag", [box("a", [W/2, .05, .045], [.04, .006, .13], KD, rotate=[48, 0, 0]), box("b", [W/2, .05, -.045], [.04, .006, .13], KD, rotate=[-48, 0, 0])], mode="seam", blend=.003, mirror="x")]
    for z in (D/2-.004, -D/2+.004):
        h = grp(f"handle{int(z>0)}", [cyl("o", [0, 0, 0], .062, .009, KD, axis="z"), cyl("i", [0, 0, 0], .046, .1, KD, axis="z", mode="sub"), box("half", [0, -.1, 0], [.3, .2, .1], KD, mode="sub")], at=[0, H-.005, r4(z)])
        bag.append(h); bag.append(box(f"patch{int(z>0)}", [.054, H-.04, z+(.002 if z > 0 else -.002)], [.02, .07, .007], KD, mirror="x"))
    BR, BRL = "#b87732", "#e3b26a"
    bread = [rod("loaf", (-.07, .12, -.02), (-.135, .545, -.03), .037, BR, rd=1)]
    for i in range(4):
        t = .5+.12*i; bread.append(ball(f"score{i}", [r4(-.07-.065*t), r4(.12+.425*t), .0035], [.05, .02, .014], BRL, rotate=[0, 0, 40]))
    GR, GR_L, GR_D, RD, YE = "#4f8c32", "#8fc055", "#34702a", "#cf3a28", "#f0c22c"
    veg = []
    for i, (x, z, lx, lz, h) in enumerate(((.06, -.04, .05, -.01, .54), (.085, -.02, .12, 0, .52), (.04, -.025, .02, 0, .5))):
        veg += [rod(f"white{i}", (x, .2, z), ((x+lx)/2, .39, (z+lz)/2), .011, "#e4ead0"), rod(f"green{i}", ((x+lx)/2, .385, (z+lz)/2), (lx, h, lz), .01, GR_D, rd=1),
                rod(f"blade{i}", ((x+lx)/2, .385, (z+lz)/2), (lx+.035, h-.06, lz+.015), .008, GR, rd=1)]
    def leaves(n, c, pts):
        return [ball(f"{n}{i}", [x, y, z], [.085, .055, .06], c if i % 2 else GR_L, rotate=[rx, i*47, rz]) for i, (x, y, z, rx, rz) in enumerate(pts)]
    veg += leaves("lettuce", GR, [(-.05, .345, .04, 20, 30), (-.085, .34, .015, -10, 45), (-.03, .37, .025, 30, -20)])
    veg += leaves("herb", GR_D, [(.115, .365, .02, 0, -40), (.13, .4, -.01, 20, -60), (.095, .39, .025, -30, -10), (.105, .42, -.02, 0, 30)])
    fruit = [ball("tomato", [-.075, .345, .045], [.08, .07, .08], RD), ball("apple", [.025, .355, .035], [.085, .082, .085], "#b82a2a"), rod("apple_stem", (.025, .39, .035), (.035, .418, .035), .004, "#5a3b1f"),
             cyl("tom_cap", [-.075, .381, .045], .016, .006, GR_D, round=.3),
             ball("lemon", [.095, .362, .04], [.055, .075, .055], YE, rotate=[0, 0, -20]), ball("lemon_tip", [.106, .398, .04], [.018, .022, .018], YE, rotate=[0, 0, -20]),
             ball("pear", [.04, .345, -.03], [.075, .09, .075], "#b9c23c"), ball("orange", [-.02, .335, -.035], [.09]*3, "#e8861f")]
    stuffing = [box("fill_v", [0, .25, 0], [W-.02, .1, D-.02], "#6c8a3a", round=.2)]
    about = "Mass: a brown paper bag with zigzag cut top, fold and gusset creases and two handles; a long loaf, spring onions, lettuce, herbs, tomato, apple, lemon, pear and orange stand out of it."
    return about, tags("grocery_bag", ["shopping bag", "groceries", "paper bag", "food bag"], "ground", {"Paper": M("paper", hollow=True), "Bread": M("bread"), "Vegetable": M("vegetable"), "Fruit": M("fruit")},
                       parts={"food": {"layers": ["Bread", "Vegetable", "Fruit"], "joint": "loose"}}), \
        [L("Paper", bag, .9), L("Bread", bread, .8), L("Vegetable", veg+stuffing, .7), L("Fruit", fruit, .4)]

# ------------------------------------------------------------------ magic lamp
@design("household")
def magic_lamp():
    BR, BL, BD = "#b48a3a", "#d4ad55", "#7d5d24"
    lamp = [lathe("foot", [0, 0, 0], [[.05, 0], [.052, .007], [.043, .012], [.02, .022], [.014, .034], [.019, .042], [.013, .048]], BR),
            cyl("foot_ring", [0, .008, 0], .054, .008, BL, round=.6), cyl("knop", [0, .040, 0], .022, .008, BL, round=.6),
            grp("vessel", [ball("belly", [.005, .083, 0], [.158, .082, .108], BR), ball("shoulder", [-.045, .087, 0], [.10, .05, .06], BR, blend=.02),
                           spl("spout", [(-.04, .083, 0, .028), (-.105, .083, 0, .016), (-.145, .1, 0, .011), (-.178, .126, 0, .0115)], BR, blend=.012)], blend=.005),
            rod("spout_hole", (-.17, .121, 0), (-.188, .132, 0), .0065, BD, rd=0, mode="sub"),
            cyl("belt", [.005, .086, 0], .0805, .006, BL, round=.5) | {"size": [.161, .007, .111]},
            cyl("mouth", [.008, .122, 0], .036, .012, BL, round=.3), cyl("mouth_bore", [.008, .13, 0], .027, .02, BD, mode="sub"),
            spl("handle", [(.072, .096, 0, .01), (.118, .128, 0, .01), (.148, .116, 0, .01), (.14, .082, 0, .01), (.075, .066, 0, .01)], BR),
            spl("curl", [(.118, .128, 0, .01), (.142, .15, 0, .01), (.158, .14, 0, .01)], BL), ball("curl_end", [.158, .14, 0], [.022]*3, BL)]
    lamp += [cyl("low_belt", [.005, .066, 0], .066, .0045, BL, round=.5) | {"size": [.14, .005, .094]},
             grp("leaf", [ball("l", [0, 0, 0], [.03, .012, .006], BL, rotate=[0, 0, 22]), ball("l2", [.022, -.001, 0], [.022, .01, .006], BL, rotate=[0, 0, -25]), ball("dot", [-.02, .001, 0], [.01, .01, .007], BL)], at=[0, .074, .0505], mirror="z")]
    lid = [lathe("lid", [.008, 0, 0], [[.031, .124], [.032, .129], [.026, .136], [.016, .148], [.008, .153], [.006, .158]], BR),
           cyl("lid_rim", [.008, .128, 0], .0335, .006, BL, round=.5), ball("knob", [.008, .165, 0], [.022, .022, .022], BL), ball("tip", [.008, .178, 0], [.01, .016, .01], BL)]
    about = "Mass: a long bellied brass lamp on a turned foot, a rising spout with a wick hole, a looped handle with a curl, fluted underside, a belt and a domed lid with knob."
    return about, tags("magic_lamp", ["genie lamp", "oil lamp", "lamp", "wish lamp", "aladdin lamp"], "surface", {"Brass": M("brass", "polished", hollow=True), "Brass_lid": M("brass", "polished")},
                       parts={"lid": {"layers": ["Brass_lid"], "joint": "loose"}}, setting=["palace"], contents=["oil"],
                       sockets={"flame": {"for": "fire", "at": [-.178, .128, 0], "size": .015}, "genie": {"for": "smoke", "at": [-.18, .128, 0], "dir": [-.6, .8, 0], "size": .013}}), \
        [L("Brass", lamp, .3, 1), L("Brass_lid", lid, .3, 1)]

# ------------------------------------------------------------------ pocket watch
@design("household")
def pocket_watch():
    G, GL, GD, IV, INK = "#b99a52", "#d8bc6e", "#8c7236", "#f1ead2", "#2a2724"
    R = .028; cy = R
    case = [cyl("case", [0, cy, 0], R, .014, G, axis="z", round=.6), cyl("bezel", [0, cy, .0062], R-.001, .005, GL, axis="z", round=.6),
            cyl("well", [0, cy, .0085], R-.0045, .006, GD, axis="z", mode="sub"),
            cyl("stem", [0, cy+R+.002, 0], .0038, .008, G), cyl("crown", [0, cy+R+.0065, 0], .0062, .006, GL, round=.3),
            grp("knurl", [box("k", [0, 0, 0], [.0012, .0065, .002], GD, repeat=rad(12, .0061))], at=[0, cy+R+.0065, 0]),
            ringz("bow", [0, cy+R+.016, 0], .0095, .0065, GL, t=.0032),
            cyl("hinge", [-R-.0005, cy, .006], .0028, .014, GD)]
    dial = [cyl("face", [0, cy, .0055], R-.0042, .0016, IV, axis="z")]
    z = .0066
    marks = [grp("hours", [box("h", [0, 0, 0], [.0016, .0045, .0012], INK, repeat=rad(12, .0196, "z"))], at=[0, cy, z]),
             grp("quarters", [box("q", [0, 0, 0], [.0028, .006, .0014], INK, repeat=rad(4, .019, "z"))], at=[0, cy, z]),
             ringz("sub", [0, cy-.01, z], .0064, .0053, INK, t=.001), rod("sub_hand", (0, cy-.01, z+.0006), (.003, cy-.0075, z+.0006), .0005, INK),
             rod("hour", (0, cy, z+.0008), (-.0095, cy+.0055, z+.0008), .0012, INK), rod("minute", (0, cy, z+.0016), (.0125, cy+.0095, z+.0016), .0009, INK),
             cyl("pin", [0, cy, z+.0016], .002, .003, GD, axis="z", round=.3)]
    hx = -R-.0005; th = 62
    lid = grp("lid", [cyl("shell", [-R, 0, 0], R, .0055, G, axis="z", round=.5), cyl("in", [-R, 0, .0028], R-.004, .003, GD, axis="z", mode="sub"),
                      ringz("boss", [-R, 0, -.0027], .016, .0135, GL, t=.0014)], at=[r4(hx), cy, .008], rotate=[0, -th, 0])
    chain = []
    pts = [(0, cy+R+.022, 0), (.013, cy+R+.02, .001), (.026, .06, .004), (.036, .043, .007), (.042, .026, .011), (.046, .009, .016),
           (.041, .0016, .027), (.028, .0016, .035), (.012, .0016, .039), (-.006, .0016, .038), (-.023, .0016, .032), (-.036, .0016, .022)]
    P = []
    for a, b in zip(pts, pts[1:]):
        d = math.dist(a, b); m = max(1, int(d/.0062))
        P += [[a[j]+(b[j]-a[j])*i/m for j in range(3)] for i in range(m)]
    P.append(list(pts[-1]))
    last = P[0]; out = [P[0]]; step = .0064
    for p in P[1:]:
        while math.dist(last, p) >= step:
            d = math.dist(last, p); last = [last[j]+(p[j]-last[j])*step/d for j in range(3)]; out.append(last)
    for i, p in enumerate(out):
        a = out[max(i-1, 0)]; b = out[min(i+1, len(out)-1)]
        t = [b[j]-a[j] for j in range(3)]; n = math.sqrt(sum(v*v for v in t)) or 1; t = [v/n for v in t]
        flat = abs(t[1]) < .45
        if flat:
            yaw = math.degrees(math.atan2(-t[2], t[0])); tilt = 90 if i % 2 == 0 else 0
            chain.append(grp(f"l{i}", [ringz("r", [0, 0, 0], .0048, .0028, GL, axis="y" if tilt else "z", t=.0018)], at=[r4(p[0]), r4(max(p[1], .0048 if not tilt else .001)), r4(p[2])], rotate=[0, r4(yaw), 0]))
        else:
            roll = math.degrees(math.atan2(t[1], t[0]))
            chain.append(grp(f"l{i}", [ringz("r", [0, 0, 0], .0048, .0028, GL, axis="y" if i % 2 else "z", t=.0018)], at=[r4(v) for v in p], rotate=[0, 0, r4(roll)]))
    chain.append(ringz("end", [-.042, .0065, .018], .0065, .0045, GL, t=.0022))
    about = "Mass: a standing gilt pocket watch: fat round case, bezel, ivory dial with stroke marks and hands, small seconds dial, knurled crown and bow, the lid swung open on its side hinge, a link chain running down and along the table."
    return about, tags("pocket_watch", ["watch", "fob watch", "clock", "timepiece"], "surface", {"Brass": M("brass", "polished", hollow=True), "Paper_dial": M("enamel"), "Paint_marks": M("enamel"), "Brass_lid": M("brass", "polished"), "Brass_chain": M("brass", "polished")},
                       parts={"lid": {"layers": ["Brass_lid"], "joint": "hinge", "pivot": [r4(hx), cy, .008], "axis": [0, 1, 0]}}), \
        [L("Brass", case, .25, 1), L("Paper_dial", dial, .4), L("Paint_marks", marks, .5), L("Brass_lid", [lid], .25, 1), L("Brass_chain", chain, .3, 1)]

# ------------------------------------------------------------------ sewing machine
@design("household")
def sewing_machine():
    BK, BK2, WD, WDD, CH, CHD, GO, TH = "#1c1c20", "#2a2a30", "#86492a", "#5c2f19", "#c3c8cc", "#8a9096", "#c9a24a", "#c8452f"
    base = [box("chest", [0, .035, 0], [.41, .07, .21], WD, round=.08), box("plinth", [0, .008, 0], [.422, .016, .222], WDD, round=.2),
            box("groove", [0, .048, 0], [.5, .005, .3], WDD, mode="seam", blend=.0025),
            cyl("lock", [0, .034, .106], .007, .004, GO, axis="z", round=.3)]
    bed = [box("bed", [0, .076, 0], [.38, .014, .17], BK, round=.25), box("needle_plate", [-.13, .083, .005], [.07, .004, .07], CH, round=.2),
           box("slide", [-.08, .0835, .005], [.028, .003, .06], CHD, round=.2)]
    body = [grp("casting", [box("pillar", [.115, .16, 0], [.07, .17, .07], BK, round=.35), box("arm", [-.01, .228, 0], [.29, .064, .06], BK, round=.45),
                            box("head", [-.145, .2, 0], [.062, .12, .068], BK, round=.35), box("foot", [.115, .092, 0], [.11, .026, .1], BK, round=.45),
                            cyl("throat", [.06, .178, 0], .04, .09, BK, axis="z")], blend=.014),
            grp("arch", [cyl("round", [.02, .162, 0], .058, .2, BK, axis="z"), box("open", [-.05, .137, 0], [.14, .098, .2], BK)], mode="sub"),
            cyl("axle", [.158, .218, 0], .019, .03, BK2, axis="x")]
    steel = [box("face_plate", [-.179, .198, 0], [.01, .105, .052], CH, round=.3), cyl("needle_bar", [-.15, .132, .012], .0045, .05, CH), cyl("needle", [-.15, .1, .012], .0022, .03, CHD),
             cyl("presser_bar", [-.135, .122, -.006], .004, .045, CH), box("presser", [-.143, .087, .006], [.028, .006, .03], CH, round=.3),
             cyl("tension", [-.145, .185, .038], .014, .01, CH, axis="z", round=.3), cyl("tension_pin", [-.145, .185, .048], .004, .014, CHD, axis="z"),
             cyl("take_up", [-.186, .23, .008], .0055, .012, CHD, axis="x"), cyl("spool_pin", [.02, .272, 0], .003, .03, CH),
             cyl("screw", [-.186, .165, 0], .006, .006, CHD, axis="x", round=.3), cyl("screw2", [-.186, .24, -.012], .005, .006, CHD, axis="x", round=.3),
             cyl("bobbin_winder", [.14, .268, 0], .012, .012, CH, axis="x", round=.3), cyl("winder_post", [.135, .262, 0], .005, .016, CHD)]
    gilt = [box("band", [-.015, .228, .0305], [.17, .006, .002], GO, mirror="z"), box("band2", [-.015, .214, .0305], [.12, .0035, .002], GO, mirror="z"),
            grp("sprig", [ball("leaf", [0, 0, 0], [.036, .014, .004], GO, rotate=[0, 0, 40]), ball("leaf2", [.022, -.006, 0], [.032, .012, .004], GO, rotate=[0, 0, -35]), cyl("bud", [.01, .012, 0], .008, .003, GO, axis="z")], at=[.105, .17, .0355]),
            grp("diamond", [box("d", [0, 0, 0], [.022, .022, .002], GO, rotate=[0, 0, 45])], at=[.115, .128, .0355]),
            box("bed_line", [0, .0835, .072], [.33, .0016, .004], GO, mirror="z")]
    spool = [cyl("thread", [.02, .288, 0], .016, .03, TH, round=.15)]
    ends = [cyl("end_a", [.02, .304, 0], .0185, .005, "#d3a86a", round=.3), cyl("end_b", [.02, .273, 0], .0185, .005, "#d3a86a", round=.3)]
    thread = [rod("th1", (.02, .29, .015), (-.145, .265, .026), .0012, TH), rod("th2", (-.145, .265, .026), (-.145, .19, .045), .0012, TH)]
    guide = [cyl("guide", [-.145, .262, .022], .004, .016, CHD, axis="z")]
    wx = .185; wy = .218
    wheel = [grp("wheel", [ringz("rim", [0, 0, 0], .065, .051, BK, axis="x", t=.022, round=.4), box("spoke", [0, 0, 0], [.01, .11, .012], BK), box("spoke2", [0, 0, 0], [.01, .012, .11], BK),
                           cyl("hub", [0, 0, 0], .018, .03, BK2, axis="x", round=.3), cyl("cap", [.016, 0, 0], .008, .006, CH, axis="x", round=.5)], at=[wx, wy, 0])]
    crank = [rod("crank", (wx+.014, wy, 0), (wx+.016, wy-.044, .03), .006, CH), cyl("pin", [wx+.028, wy-.044, .03], .0035, .03, CH, axis="x")]
    knob = [rod("grip", (wx+.026, wy-.044, .03), (wx+.058, wy-.044, .03), .011, "#a5622f", rd=.8)]
    about = "Mass: an old hand-crank machine: black cast arm on a flat bed in a wooden case, throat arch cut out, steel face plate, needle bar, presser foot and thread tension, red cotton spool, spoked hand wheel with a wooden crank grip, a little gilt."
    return about, tags("sewing_machine", ["sewing", "tailor machine", "stitching machine"], "surface",
                       {"Wood": M("mahogany", "polished", hollow=True), "Iron_bed": M("cast_iron", "painted"), "Iron": M("cast_iron", "painted"), "Steel": M("steel", "polished"), "Gold": M("gold"), "Cotton_thread": M("cotton"), "Wood_spool": M("lumber"), "Iron_wheel": M("cast_iron", "painted"), "Steel_wheel": M("steel"), "Wood_wheel": M("lumber", "polished")},
                       parts={"wheel": {"layers": ["Iron_wheel", "Steel_wheel", "Wood_wheel"], "joint": "spin", "pivot": [wx, wy, 0], "axis": [1, 0, 0]}, "spool": {"layers": ["Wood_spool"], "joint": "loose"}}), \
        [L("Wood", base, .45), L("Iron_bed", bed[:1], .3), L("Iron", body, .25), L("Steel", steel+bed[1:]+guide, .25, 1), L("Gold", gilt, .35, 1), L("Cotton_thread", spool+thread, .8), L("Wood_spool", ends, .6),
         L("Iron_wheel", wheel, .25), L("Steel_wheel", crank, .25, 1), L("Wood_wheel", knob, .4)]

# ------------------------------------------------------------------ shoe horn
@design("household")
def shoe_horn():
    BR, BL = "#c6a14e", "#d9bb6c"
    R = .032; t = .0036
    scoop = grp("scoop", [cyl("outer", [-.02, .03, 0], .03, .16, BR, axis="x"), cyl("inner", [-.02, .0306, 0], .03-t, .2, BL, axis="x", mode="sub"),
                          box("under", [-.02, .0058, 0], [.2, .0116, .08], BR, mode="intersect"),
                          grp("outline", [spl("o", [(-.064, .008, 0, .023), (-.02, .008, 0, .0165), (.038, .008, 0, .01)], BR)], mode="intersect")])
    handle = grp("handle", [box("flat", [.06, .0024, 0], [.08, .0048, .04], BR),
                            grp("outline", [spl("h", [(.032, .0024, 0, .01), (.058, .0024, 0, .01), (.082, .0024, 0, .0132)], BR)], mode="intersect"),
                            cyl("hole", [.083, .002, 0], .006, .03, "#8f7134", mode="sub")])
    about = "Mass: a long brass shoehorn lying flat: a thin curved trough with a round tip, narrowing through a neck to a flat handle with a hanging eye."
    return about, tags("shoe_horn", ["shoehorn", "shoe spoon"], "surface", {"Brass": M("brass", "polished")}), [L("Brass", [scoop, handle], .25, 1)]

# ------------------------------------------------------------------ wool loom
@design("household")
def wool_loom():
    W, WD, WL = "#c28f55", "#9a6b39", "#d5a56c"
    X = .56
    frame = []
    def b(n, at, size, c=W, **k): frame.append(box(n, at, size, c, round=k.pop("round", .08), **k))
    b("foot", [X, .05, 0], [.085, .1, 1.3], WD, mirror="x")
    b("front_post", [X, .42, .52], [.085, .68, .085], mirror="x"); b("back_post", [X, .42, -.52], [.085, .68, .085], mirror="x")
    b("side_rail", [X, .66, 0], [.06, .085, 1.16], WL, mirror="x")
    b("low_rail", [X, .24, 0], [.05, .07, 1.04], mirror="x")
    b("castle_post", [X-.055, .82, -.08], [.07, 1.3, .085], mirror="x")
    for i, y in enumerate((1.43, 1.25)): b(f"top{i}", [0, y, -.08], [1.17, .075, .06], WL)
    b("cross_low", [0, .19, -.08], [1.1, .085, .06], WD)
    b("back_low", [0, .24, -.52], [1.14, .07, .06], WD)
    for n, y, z in (("front_beam", .7, .55), ("back_beam", .7, -.55)):
        frame.append(cyl(n, [0, y, z], .05, 1.22, WL, axis="x", round=.15))
    frame.append(cyl("cloth_roll", [0, .36, .44], .05, 1.2, WD, axis="x", round=.1))
    frame.append(cyl("warp_roll", [0, .4, -.44], .05, 1.2, WD, axis="x", round=.1))
    frame.append(cyl("peg", [.625, .7, .55], .03, .03, "#5e4023", axis="x", round=.3, mirror="x"))
    frame.append(grp("ratchet", [cyl("wheel", [0, 0, 0], .075, .025, "#5e4023", axis="x"), box("teeth", [0, 0, 0], [.04, .02, .02], "#5e4023", repeat=rad(12, .08, "x"))], at=[.62, .36, .44]))
    frame.append(rod("lever", (.62, .45, .36), (.62, .86, .3), .016, WD))
    # reed (beater)
    beater = []
    beater += [box("sley", [0, .66, .15], [1.02, .065, .065], WL, round=.1), box("cap", [0, .93, .15], [1.02, .055, .06], WL, round=.1),
               box("arm", [X-.075, .55, .12], [.04, .82, .05], WD, mirror="x", rotate=[5, 0, 0])]
    dents = [box("dent", [0, .8, .15], [.008, .23, .02], "#b9bcc0", repeat=lin(27, 1, 1, .034, 0, 0))]
    heddles = [box("heddle", [0, .955, -.08], [.0085, .55, .012], "#d8d8d4", repeat=lin(25, 1, 1, .038, 0, 0)),
               box("shaft_top", [0, 1.16, -.08], [1.0, .035, .028], "#a0a4a8"), box("shaft_bot", [0, .75, -.08], [1.0, .035, .028], "#a0a4a8"),
               box("eyes", [0, .93, -.08], [.02, .035, .024], "#d8d8d4", repeat=lin(25, 1, 1, .038, 0, 0))]
    cords = [rod("cord", (.3, 1.16, -.08), (.3, 1.23, -.08), .008, "#e4dcc4", mirror="x")]
    # warp and cloth
    cols = ["#c23b3b", "#e07b2a", "#e8c23a", "#4f9a48", "#2f8f9e", "#3c5fb0", "#7b4aa0", "#c4507e"]
    stripes = []; n = 16; sw = .058
    def seg(n_, x, a, b_, c, th=.014):
        dy, dz = b_[0]-a[0], b_[1]-a[1]; Ln = math.hypot(dy, dz)
        return box(n_, [r4(x), r4((a[0]+b_[0])/2), r4((a[1]+b_[1])/2)], [sw, th, r4(Ln+.012)], c, rotate=[r4(-math.degrees(math.atan2(dy, dz))), 0, 0])
    for i in range(n):
        x = (i-(n-1)/2)*(sw-.001); c = cols[i % 8]
        stripes += [seg(f"web{i}", x, (.756, .55), (.775, .19), c), seg(f"drop{i}", x, (.756, .55), (.69, .602), c), seg(f"front{i}", x, (.69, .602), (.36, .49), c),
                    seg(f"warp{i}", x, (.93, -.085), (.756, -.55), c, .008), seg(f"warp_f{i}", x, (.775, .19), (.93, -.085), c, .008), seg(f"warpd{i}", x, (.756, -.55), (.42, -.49), c, .008)]
    shuttle = [grp("boat", [ball("hull", [0, 0, 0], [.3, .045, .075], "#7a4a26"), box("slot", [0, .024, 0], [.11, .03, .036], "#4a2c16", mode="sub")], at=[.12, .797, .34], rotate=[0, 8, 0]),
               cyl("bobbin", [.12, .802, .34], .016, .1, "#c23b3b", axis="x", round=.2)]
    about = "Mass: a floor loom: two side frames on long feet, breast and back beams, cloth and warp rollers, a tall castle with heddle frames, a swinging reed, a striped warp and woven web over the beams, a boat shuttle, ratchet and lever."
    return about, tags("wool_loom", ["loom", "weaving loom", "weaver"], "ground", {"Wood": M("lumber"), "Wood_beater": M("lumber"), "Steel_reed": M("steel"), "Cotton_heddles": M("cotton"), "Wool": M("wool"), "Wood_shuttle": M("lumber", "polished")},
                       parts={"beater": {"layers": ["Wood_beater", "Steel_reed"], "joint": "hinge", "pivot": [0, .19, .09], "axis": [1, 0, 0]}, "shuttle": {"layers": ["Wood_shuttle"], "joint": "loose"}}), \
        [L("Wood", frame, .6), L("Wood_beater", beater, .55), L("Steel_reed", dents, .3, 1), L("Cotton_heddles", heddles+cords, .8), L("Wool", stripes, .95), L("Wood_shuttle", shuttle, .4)]

# ------------------------------------------------------------------ zipper
@design("household")
def zipper():
    TAPE, TAPE_L, BR, BL, BD = "#3b3e44", "#4b4f56", "#b8933f", "#d5b361", "#7e6429"
    tape, teeth = [], []
    y = .0016
    def strip(n, a, b, w, c, lst, h=.0032, yy=y):
        dx, dz = b[0]-a[0], b[1]-a[1]; Ln = math.hypot(dx, dz)
        lst.append(box(n, [r4((a[0]+b[0])/2), yy, r4((a[1]+b[1])/2)], [w, h, r4(Ln+.002)], c, rotate=[0, r4(math.degrees(math.atan2(dx, dz))), 0]))
    split = -.012; top = -.095; bot = .092
    for s in (1, -1):
        strip(f"low{s}", (s*.0125, split), (s*.0125, .1), .023, TAPE, tape)
        strip(f"up{s}", (s*.0125, split+.006), (s*.052, -.098), .023, TAPE, tape)
        strip(f"cord_l{s}", (s*.004, split), (s*.004, .1), .004, TAPE_L, tape, .0045, .00225)
        strip(f"cord_u{s}", (s*.004, split), (s*.0435, -.099), .004, TAPE_L, tape, .0045, .00225)
        strip(f"stitch{s}", (s*.019, split), (s*.019, .099), .0014, "#6d727a", tape, .0012, .0034)
        n = 12
        for i in range(n):
            f = (i+.7)/n; x = s*(.004+.0395*f); z = split+(top-split)*f
            ang = math.degrees(math.atan2(-s*.0395, -(top-split))) if False else math.degrees(math.atan2(s*.0395, top-split))
            teeth.append(box(f"t_u{s}{i}", [r4(x-s*.0022), .0042, r4(z)], [.0085, .0038, .0038], BL if i % 2 else BR, round=.3, rotate=[0, r4(-s*25.4), 0]))
    for i in range(17):
        z = split+.012+i*.0048
        s = 1 if i % 2 else -1
        teeth.append(box(f"t_c{i}", [s*.0012, .0042, r4(z)], [.0085, .0038, .0036], BL if i % 2 else BR, round=.3))
    teeth += [box("stop", [0, .0042, .086], [.016, .0055, .008], BL, round=.25), box("top_stop", [.043, .0042, top-.003], [.008, .0055, .006], BL, round=.3, mirror="x", rotate=[0, -25, 0])]
    teeth[-1] = grp("top_stops", [box("s", [.043, 0, 0], [.009, .0055, .006], BL, round=.3, mirror="x")], at=[0, .0042, top-.003])
    slider = [grp("body", [box("base", [0, .0038, -.012], [.02, .0065, .022], BR, round=.4), box("crown", [0, .0046, -.019], [.025, .0075, .011], BR, round=.45),
                           box("bridge", [0, .0095, -.011], [.0065, .006, .017], BL, round=.4)])]
    pull = [ringz("eye", [0, .0122, -.007], .0058, .0028, BL, axis="y", t=.0028),
            grp("tab", [box("plate", [0, 0, .017], [.0135, .0028, .03], BR, round=.3), box("end", [0, 0, .033], [.0165, .003, .01], BL, round=.4),
                        box("window", [0, 0, .026], [.006, .02, .008], BD, mode="sub")], at=[0, .0118, -.004], rotate=[4, 0, 0])]
    about = "Mass: a metal zipper lying flat, closed at the bottom and opened in a V above the slider: two woven tapes with cords and stitching, brass teeth, a slider with bridge and a pull tab, end stops."
    return about, tags("zipper", ["zip", "zip fastener"], "surface", {"Cotton": M("cotton"), "Brass": M("brass"), "Brass_slider": M("brass", "polished"), "Brass_pull": M("brass", "polished")},
                       parts={"slider": {"layers": ["Brass_slider", "Brass_pull"], "joint": "slide", "pivot": [0, .0042, -.012], "axis": [0, 0, 1]},
                              "pull": {"layers": ["Brass_pull"], "joint": "hinge", "pivot": [0, .012, -.007], "axis": [1, 0, 0], "on": "slider"}} if False else
                             {"slider": {"layers": ["Brass_slider", "Brass_pull"], "joint": "slide", "pivot": [0, .0042, -.012], "axis": [0, 0, 1]}}), \
        [L("Cotton", tape, .95), L("Brass", teeth, .3, 1), L("Brass_slider", slider, .3, 1), L("Brass_pull", pull, .25, 1)]

# ------------------------------------------------------------------ bug spray
@design("tools")
def bug_spray():
    CAN, CAN2, AL, ALD, WH, INK, RD = "#4f8f4a", "#e9dfae", "#c6cacd", "#94999e", "#f1f0ea", "#24261f", "#c9362b"
    R = .033
    can = [cyl("body", [0, .086, 0], R, .16, CAN),
           lathe("bottom", [0, 0, 0], [[.031, 0], [.0345, .002], [.0345, .008], [.0325, .011]], AL),
           lathe("shoulder", [0, 0, 0], [[.0325, .163], [.035, .165], [.035, .170], [.0315, .172], [.028, .182], [.019, .189], [.012, .19]], AL),
           cyl("collar", [0, .192, 0], .0125, .008, ALD, round=.35)]
    label = [ringz("band", [0, .086, 0], R+.0008, R-.002, CAN2, axis="y", t=.086, round=0),
             ringz("stripe", [0, .134, 0], R+.0012, R-.002, "#e3a92f", axis="y", t=.008, round=0), ringz("stripe2", [0, .038, 0], R+.0012, R-.002, "#e3a92f", axis="y", t=.008, round=0)]
    z = R+.0012
    bug = [ringz("no", [0, .086, z-.001], .0235, .0195, RD, t=.0024, round=0),
           ball("abdomen", [0, .0805, z], [.011, .018, .003], INK), ball("thorax", [0, .0925, z], [.0085, .009, .003], INK), ball("head", [0, .0995, z], [.0075, .0065, .003], INK),
           grp("wings", [ball("wing", [.0085, .089, -.0002], [.008, .018, .0022], "#8e9aa3", rotate=[0, 0, 38]),
                         rod("leg1", (.003, .093, 0), (.013, .101, -.0012), .0008, INK), rod("leg2", (.004, .087, 0), (.0145, .083, -.0012), .0008, INK), rod("leg3", (.003, .082, 0), (.011, .071, -.0006), .0008, INK),
                         rod("feeler", (.002, .101, 0), (.007, .108, -.0008), .0007, INK)], mirror="x", at=[0, 0, 0]) | {"at": [0, 0, 0]},
           box("slash", [0, .086, z+.0006], [.043, .0042, .0022], RD, rotate=[0, 0, -45])]
    for x in bug[4]["children"]:
        if x["name"] == "wing": x["at"][2] = z-.0002
        else:
            x["from"][2] += z; x["to"][2] += z
    cap = [cyl("stem", [0, .198, 0], .0045, .008, WH), lathe("button", [0, 0, 0], [[.0115, .2], [.012, .203], [.0105, .217], [.008, .219]], WH),
           rod("nozzle", (0, .210, .006), (0, .210, .0155), .0042, WH, rd=.2), rod("hole", (0, .210, .012), (0, .210, .02), .0016, "#40423c", rd=0, mode="sub")]
    about = "Mass: an aerosol can with rolled seams, aluminium dome and valve, a plain paper label showing a mosquito in a red struck-out ring, and a white spray button facing front."
    return about, tags("bug_spray", ["insect spray", "insecticide", "spray can", "mosquito spray"], "surface",
                       {"Steel": M("steel", "painted", hollow=True), "Paper": M("paper"), "Paint_picture": M("enamel"), "Plastic": M("plastic")},
                       parts={"button": {"layers": ["Plastic"], "joint": "slide", "pivot": [0, .2, 0], "axis": [0, 1, 0]}},
                       sockets={"spray": {"for": "steam", "at": [0, .210, .016], "dir": [0, 0, 1], "size": .004}}), \
        [L("Steel", can, .3, 1), L("Paper", label, .6), L("Paint_picture", bug, .5), L("Plastic", cap, .4)]

# ------------------------------------------------------------------ butterfly net
@design("tools")
def butterfly_net():
    WD, AL, NET, HOOP = "#b07c44", "#b9bec2", "#eef0ee", "#d09a52"
    R = .175
    d = (cs(52), sn(52))
    a = (-.42, .016, 0); b = (a[0]+.66*d[0], a[1]+.66*d[1], 0)
    C = (b[0]+(R+.055)*d[0], b[1]+(R+.055)*d[1], 0)
    pole = [rod("pole", a, b, .0145, WD), ball("butt", list(map(r4, a)), [.034]*3, WD)]
    fer = [rod("ferrule", (b[0]-.07*d[0], b[1]-.07*d[1], 0), (b[0]+.02*d[0], b[1]+.02*d[1], 0), .0195, AL, rd=.25),
           rod("neck", b, (C[0]-R*d[0], C[1]-R*d[1], 0), .009, AL), cyl("rivet", [r4(b[0]-.03*d[0]), r4(b[1]-.03*d[1]), .017], .007, .008, "#80858a", axis="z", round=.3)]
    hoop = [ringz("hoop", C, R+.012, R-.008, HOOP, t=.022, round=.55)]
    N, levels = 16, [0, .2, .42, .64, .84, 1.0]
    T = (C[0]+.13, C[1]-.27, -.27)
    def pt(i, f):
        a_ = 2*math.pi*i/N
        p = (C[0]+R*math.cos(a_), C[1]+R*math.sin(a_), 0)
        sh = 1-f**2.2*.86
        c = [C[0]+(T[0]-C[0])*f**1.6, C[1]+(T[1]-C[1])*f**1.6, T[2]*math.sin(f*math.pi/2)**.9]
        return [r4(c[j]+(p[j]-C[j])*sh) for j in range(3)]
    net = []
    for i in range(N):
        for k in range(len(levels)-1):
            net.append(rod(f"m{i}_{k}", pt(i, levels[k]), pt(i, levels[k+1]), .0045, NET, rd=1))
    for k in range(1, len(levels)):
        for i in range(N):
            net.append(rod(f"r{i}_{k}", pt(i, levels[k]), pt(i+1, levels[k]), .0045, NET, rd=1))
    net.append(ball("tip", pt(0, 1.0), [.001]*3, NET))
    net[-1] = ball("knot", [r4(v) for v in T], [.062, .062, .062], NET)
    about = "Mass: a butterfly net held at a slant: long wooden pole, metal ferrule, a round cane hoop and a deep open mesh bag that hangs back and down to its tip."
    return about, tags("butterfly_net", ["net", "bug net", "insect net"], "held", {"Wood": M("lumber"), "Metal": M("aluminium"), "Cane": M("cane"), "Cotton": M("cotton")}), \
        [L("Wood", pole, .55), L("Metal", fer, .3, 1), L("Cane", hoop, .5), L("Cotton", net, .9)]

# ------------------------------------------------------------------ swiss army knife
@design("tools")
def swiss_army_knife():
    RED, RED_D, ST, STL, STD = "#c22a26", "#8f1c1a", "#b9bfc5", "#d9dde1", "#868d94"
    Lh, Wd = .092, .027
    def slab(n, y, h, c, rd=.35, L_=Lh, w=Wd):
        return [box(n, [0, y, 0], [L_-w, h, w], c, round=0), cyl(n+"_end", [(L_-w)/2, y, 0], w/2, h, c, round=rd, mirror="x"),
                box(n+"_mid", [0, y, 0], [L_-w+.004, h, w], c, round=rd)]
    scales = slab("bottom", .0035, .007, RED) + slab("top", .0145, .007, RED)
    liners = [box("liner", [0, .0067, 0], [Lh-.012, .0012, Wd-.004], STD), box("liner2", [0, .0113, 0], [Lh-.012, .0012, Wd-.004], STD),
              box("spine", [0, .009, 0], [Lh-.03, .0045, .008], STD)]
    y = .009
    pins = [cyl("pin", [.034, .0185, 0], .0032, .0016, STL, round=.3, mirror="x"), cyl("pin_core", [.034, .009, 0], .0035, .018, STD, mirror="x"),
            ringz("key", [-.052, .009, .004], .0075, .0052, STD, axis="y", t=.0025)]
    def tool(n, x, ang, kids): return grp(n, kids, at=[x, y, 0], rotate=[0, ang, 0])
    def tb(n, at, size, c=ST, **k): return box(n, at, size, c, **k)
    blade = tool("blade", -.032, 118, [tb("tang", [.008, 0, 0], [.022, .0032, .012], round=.2),
              grp("steel", [tb("body", [.052, 0, 0], [.074, .0028, .016], STL), cyl("belly", [.043, 0, -.046], .054, .02, STL, mode="intersect"), tb("nick", [.047, .0015, -.0025], [.02, .0016, .002], STD, mode="sub")])])
    opener = tool("opener", -.032, 158, [tb("bar", [.028, -.0001, 0], [.058, .0026, .009], round=.15),
              grp("head", [tb("h", [.055, 0, 0], [.018, .0026, .016], round=.3), cyl("bite", [.054, 0, .0085], .0055, .02, ST, mode="sub")]),
              tb("hook", [.064, 0, .007], [.005, .0026, .009], rotate=[0, 25, 0])])
    driver = tool("driver", .032, 28, [tb("shaft", [.028, 0, 0], [.056, .003, .009], round=.15), tb("neck", [.06, 0, 0], [.012, .003, .006]), tb("tip", [.069, 0, 0], [.009, .0026, .0085], STD),
                                       tb("flat", [.04, 0, .0055], [.016, .003, .004], round=.3)])
    awl = tool("reamer", .032, -18, [tb("shaft", [.022, 0, 0], [.044, .0028, .0075], round=.2), grp("pt", [tb("p", [.052, 0, 0], [.028, .0028, .0075]), cyl("belly", [.035, 0, -.042], .0458, .02, ST, mode="intersect")])])
    def scis(n, ang, x):
        return tool(n, x, ang, [tb("arm", [.02, 0, 0], [.044, .0026, .0062], round=.2),
                    grp("sb", [tb("p", [.06, 0, 0], [.046, .0024, .0084], STL), cyl("belly", [.038, 0, (-1 if n == "scissor_a" else 1)*.0558], .06, .02, STL, mode="intersect")])])
    sa = scis("scissor_a", 76, -.004); sb = scis("scissor_b", 100, .012)
    sb["at"][1] = y+.0022
    # scissor pivot: where the two arms cross
    def cross():
        ax, az = -.004, 0; bx, bz = .012, 0
        da = (cs(76), -sn(76)); db = (cs(100), -sn(100))
        den = da[0]*(-db[1])-(-db[0])*da[1]
        t = ((bx-ax)*(-db[1])-(-db[0])*(bz-az))/den
        return ax+da[0]*t, az+da[1]*t
    cx, cz = cross()
    screw = [cyl("screw", [r4(cx), .0124, r4(cz)], .004, .0022, STD, round=.3), cyl("screw_post", [r4(cx), .0102, r4(cz)], .002, .004, STD)]
    # corkscrew, toward the front
    cork = [rod("root", (.006, .009, 0), (.006, .009, .03), .0028, STD)]
    pts = []
    turns = 3.5; m = int(turns*9)
    for i in range(m+1):
        a_ = 360*i/9; f = i/m
        rr = .0058*(1 if i < m-4 else (m-i)/4)
        pts.append((.006+rr*cs(a_), .009+rr*sn(a_), .03+.037*f))
    pts = [(.006, .009, .029)] + pts
    for i in range(len(pts)-1):
        cork.append(rod(f"c{i}", pts[i], pts[i+1], .0017, STD, rd=1))
    about = "Mass: a flat red pocket knife with rounded ends and steel liners, lying with its tools fanned out: main blade, can opener, scissors with screw, screwdriver, reamer and a coiled corkscrew, key ring. No emblem."
    hinge = lambda layer, x: {"layers": [layer], "joint": "hinge", "pivot": [x, y, 0], "axis": [0, 1, 0]}
    return about, tags("swiss_army_knife", ["pocket knife", "multitool", "penknife", "army knife"], "surface",
                       {"Plastic": M("plastic"), "Steel": M("stainless_steel"), "Steel_blade": M("stainless_steel", "polished"), "Steel_opener": M("stainless_steel"), "Steel_scissors": M("stainless_steel", "polished"), "Steel_driver": M("stainless_steel"), "Steel_corkscrew": M("stainless_steel")},
                       parts={"blade": hinge("Steel_blade", -.032), "opener": hinge("Steel_opener", -.032), "scissors": hinge("Steel_scissors", .004), "screwdriver": hinge("Steel_driver", .032), "corkscrew": {"layers": ["Steel_corkscrew"], "joint": "hinge", "pivot": [.006, .009, 0], "axis": [1, 0, 0]}}), \
        [L("Plastic", scales, .25), L("Steel", liners+pins+[awl], .3, 1), L("Steel_blade", [blade], .2, 1), L("Steel_opener", [opener], .3, 1), L("Steel_scissors", [sa, sb]+screw, .2, 1), L("Steel_driver", [driver], .3, 1), L("Steel_corkscrew", cork, .3, 1)]

# ------------------------------------------------------------------ balloon dog
@design("toys")
def balloon_dog():
    RD, RDD = "#d8262f", "#a8161f"
    bal = []
    def seg(n, a, b, r=.04, end=.018):
        m = [(a[i]+b[i])/2 for i in range(3)]
        q = lambda f: [a[i]+(b[i]-a[i])*f for i in range(3)]
        bal.append(spl(n, [(*q(.03), end), (*q(.2), r*.96), (*m, r), (*q(.8), r*.96), (*q(.97), end)], RD))
    chest = (0, .165, .08); hip = (0, .165, -.085)
    seg("body", chest, hip, .041)
    neck_top = (0, .29, .12)
    seg("neck", chest, neck_top, .038)
    seg("snout", neck_top, (0, .29, .245), .037)
    for s in (1, -1):
        seg(f"ear{s}", neck_top, (s*.05, .41, .09), .037)
        seg(f"fore{s}", chest, (s*.062, .03, .12), .038)
        seg(f"hind{s}", hip, (s*.062, .03, -.115), .038)
    seg("tail", hip, (0, .28, -.14), .033)
    bal.append(rod("tail_tip", (0, .275, -.14), (0, .335, -.157), .011, RD, rd=1))
    bal += [ball(f"twist{i}", list(p), [.042]*3, RDD) for i, p in enumerate((chest, hip, neck_top))]
    bal += [ball("nose", [0, .29, .252], [.022, .022, .018], RDD), ringz("knot", [0, .29, .262], .011, .004, RD, axis="z", t=.007)]
    about = "Mass: a twisted balloon dog of plump sausage bubbles: snout, two ears, neck, two front legs, body, two hind legs and a tail with a thin tip, twists and a tied knot on the nose. Stands on its four feet, facing front."
    return about, tags("balloon_dog", ["balloon animal", "balloon", "dog balloon"], "ground", {"Rubber": M("rubber", hollow=True)}, contents=["air"]), [L("Rubber", bal, .12)]

# ------------------------------------------------------------------ bowling ball
@design("toys")
def bowling_ball():
    BL, BL2, IN = "#1f3f7e", "#3359a0", "#0e1c3a"
    D = .217; R = D/2
    def on(az, el, r): return [r4(r*cs(el)*sn(az)), r4(R+r*sn(el)), r4(r*cs(el)*cs(az))]
    body = [ball("ball", [0, R, 0], [D]*3, BL)]
    for i, (az, el, rr) in enumerate(((-7, 49, .0135), (15, 47, .0135), (6, 16, .0145))):
        body.append(rod(f"hole{i}", on(az, el, R-.045), on(az, el, R+.02), rr, IN, rd=.1, mode="sub"))
        body.append(rod(f"bevel{i}", on(az, el, R-.004), on(az, el, R+.02), rr+.0022, BL2, rd=.5, mode="sub"))
    about = "Mass: a polished deep blue bowling ball with two finger holes and a thumb hole drilled with bevelled mouths toward the front."
    return about, tags("bowling_ball", ["ball", "bowling"], "ground", {"Plastic": M("plastic")}), [L("Plastic", body, .08)]

# ------------------------------------------------------------------ horse stick
@design("toys")
def horse_stick():
    WD, COAT, COAT_D, MANE, MZ, LE, BR, INK = "#b9844c", "#c99257", "#a9763f", "#6e3f1e", "#efe4cf", "#7a4320", "#c9a24a", "#241a14"
    # stick: foot on the ground behind, up into the neck
    a = (0, .019, -.36); b = (0, .66, .015)
    stick = [rod("stick", a, b, .017, WD), ball("end", list(a), [.038]*3, WD)]
    u = [(b[i]-a[i]) for i in range(3)]; n = math.sqrt(sum(v*v for v in u)); u = [v/n for v in u]
    neck = [spl("neck", [(0, .625, -.005, .058), (0, .73, .03, .058), (0, .835, .055, .062)], COAT),
            spl("face", [(0, .85, .07, .07), (0, .81, .15, .055), (0, .75, .215, .043)], COAT, blend=.025),
            ball("cheek", [0, .815, .09], [.135, .13, .12], COAT, blend=.025)]
    neck += [ringz("collar", [0, .636, -.001], .065, .05, COAT_D, axis="y", t=.022, rotate=[29, 0, 0])]
    muz = [ball("muzzle", [0, .742, .228], [.098, .088, .09], MZ), box("blaze", [0, .868, .125], [.024, .02, .1], MZ, round=.5, rotate=[35, 0, 0])]
    ears = [grp("ear", [spl("e", [(.038, .895, .045, .025), (.052, .945, .035, .018), (.062, .98, .032, .01)], COAT),
                        ball("in", [.05, .937, .056], [.018, .05, .012], MZ, rotate=[0, 0, -20])], mirror="x")]
    eyes = [grp("eye", [ball("w", [.0655, .84, .112], [.016, .036, .036], "#f4f0e6"), ball("p", [.0725, .839, .117], [.01, .026, .024], INK), ball("g", [.077, .846, .12], [.004, .007, .007], "#ffffff")], mirror="x"),
            ball("nostril", [.026, .752, .267], [.015, .018, .01], COAT_D, mirror="x")]
    mouth = [spl("smile", [(-.032, .718, .252, .01), (0, .708, .268, .01), (.032, .718, .252, .01)], "#8c6a4c")]
    mane = []
    spots = [(0, .915, .09, 40), (0, .925, .055, 0), (0, .915, .015, -30), (0, .89, -.02, -55), (0, .85, -.03, -70), (0, .805, -.04, -78), (0, .76, -.048, -82), (0, .715, -.052, -82), (0, .67, -.057, -85)]
    for i, (x, yy, z, t) in enumerate(spots):
        for s in (1, -1):
            mane.append(ball(f"tuft{i}{s}", [r4(s*.012), yy, z], [.026, .082, .034], MANE, rotate=[t, 0, -s*24]))
    mane.append(ball("forelock", [.0, .905, .115], [.05, .03, .075], MANE, rotate=[30, 0, 0]))
    def band(n, at, rx, ry, th, tilt, c=LE):
        return grp(n, [cyl("o", [0, 0, 0], 1, th, c) | {"size": [2*(rx+.006), th, 2*(ry+.006)]}, cyl("i", [0, 0, 0], 1, th*4, c, mode="sub") | {"size": [2*(rx-.002), th*4, 2*(ry-.002)]}], at=at, rotate=[tilt, 0, 0])
    tack = [band("noseband", [0, .775, .18], .0505, .0505, .016, 55), band("headstall", [0, .842, .078], .0685, .068, .016, 105)]
    for s in (1, -1):
        tack += [rod(f"cheekstrap{s}", (s*.054, .775, .18), (s*.069, .85, .082), .007, LE, rd=.6),
                 spl(f"rein{s}", [(s*.055, .77, .185, .01), (s*.105, .66, .12, .01), (s*.085, .59, .03, .01), (s*.004, .585, -.028, .01)], LE),
                 ringz(f"ring{s}", [s*.059, .772, .182], .015, .0085, BR, axis="x", t=.007)]
    about = "Mass: a hobby horse: a round wooden stick slanting to the floor, a stuffed tan head on a short neck with collar, white muzzle and blaze, friendly eyes, pricked ears, a brown mane of locks and a leather bridle with brass rings and reins."
    return about, tags("horse_stick", ["hobby horse", "stick horse", "toy horse"], "held", {"Wood": M("lumber", "polished"), "Cotton": M("cotton"), "Felt_mane": M("felt"), "Leather": M("leather"), "Plastic_eyes": M("plastic"), "Brass": M("brass")},
                       depicts="horse", sockets={"head": {"takes": "head", "at": [0, .89, .07], "size": .125}}), \
        [L("Wood", stick, .45), L("Cotton", neck+muz+ears+mouth+eyes[1:], .9), L("Felt_mane", mane, .95), L("Leather", [x for x in tack if not x["name"].startswith("ring")], .6), L("Plastic_eyes", eyes[:1], .2), L("Brass", [x for x in tack if x["name"].startswith("ring")], .3, 1)]

# ------------------------------------------------------------------ hula hoop
@design("toys")
def hula_hoop():
    cols = ["#e23b3b", "#f08a24", "#f2cb2e", "#43a047", "#1e9bd0", "#3456b0", "#8a46a8", "#e2508c"]
    r = .011; R = .43; cy = R+r
    hoop = []
    for i, c in enumerate(cols):
        pts = [(R*cs(45*i+15*k), cy+R*sn(45*i+15*k), 0, r) for k in range(4)]
        hoop.append(spl(f"arc{i}", pts, c))
    about = "Mass: a standing plastic hoop of one round tube, in eight bright colour sections."
    return about, tags("hula_hoop", ["hoop", "hula"], "ground", {"Plastic": M("plastic", hollow=True)}), [L("Plastic", hoop, .25)]

def write(names):
    for t in names:
        cat, fn = FUN[t]
        d = ROOT / "everyday/props" / cat / t / "candidates"; d.mkdir(exist_ok=True)
        about, tg, layers = fn()
        (d / "c01.json").write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, indent=1), encoding="utf-8")

if __name__ == "__main__":
    write([a for a in sys.argv[1:]] or list(FUN))
