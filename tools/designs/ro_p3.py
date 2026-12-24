"""Roman small props from the reference sheets (batch ro_p3). `python tools/designs/ro_p3.py id ...` writes each type's candidate and builds it."""
import json, math, pathlib, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from sdfkit import S, box, cyl, ball, grp, lin, rad, L, almond
from fantasy_kit import chain

BRONZE, BRONZE_D, IRON, IRON_D, COAL, EMBER = "#8a6d3a", "#66502c", "#565a5f", "#3d4044", "#2b2b2b", "#6e3524"
CLAY, CLAY_D, WOOD, WOOD_D, LEATHER, LEATHER_D = "#b0683e", "#8a4c2e", "#7a4a2c", "#4a2f20", "#8a4a2c", "#5e321f"
MARBLE, MARBLE_D, STONE, STONE_D, PLASTER = "#e4ddcc", "#b9b0a0", "#c8bfaa", "#8f8773", "#d9cbae"
BONE, STEEL, STEEL_D, GOLD, GOLD_D, PARCH, WAX, HORN = "#dccfae", "#a4a9ae", "#6e7378", "#c39a3c", "#96742a", "#e2d2a8", "#33342c", "#d9bd82"

def R(v): return [round(q, 4) for q in v]
def lathe(n, pts, c, x=0, z=0, **k):
    """Turned shape; pts are [radius, height] with absolute heights."""
    m = (pts[0][1] + pts[-1][1]) / 2
    return {"name": n, "brush": "lathe", "at": R([x, m, z]), "profile": [R([r, h - m]) for r, h in pts], "color": c, "blend": k.pop("blend", 0), **k}
def spl(n, pts, c, blend=0, **k): return {"name": n, "points": [R(p) for p in pts], "color": c, "blend": blend, "curvature": 1, **k}
def rod(n, a, b, r, c, **k): return {"name": n, "brush": "cylinder", "from": R(a), "to": R(b), "radius": r, "color": c, "round": k.pop("round", 0), "blend": k.pop("blend", 0), **k}
def hoop(n, at, ro, wire, c, axis="y", h=None, **k):
    """Flat-sided ring: a cylinder minus a cylinder."""
    ax = {} if axis == "y" else {"axis": axis}
    return grp(n, [cyl("o", [0, 0, 0], ro, h or wire, c, round=.5, **ax), cyl("i", [0, 0, 0], ro - wire, (h or wire) * 3, c, mode="sub", **ax)], at=at, **k)
def three(n, kids, turn=0): return [grp(f"{n}{i}", kids, rotate=[0, turn + 120 * i, 0]) for i in range(3)]
def polar(r, deg, y): return [r * math.sin(math.radians(deg)), y, r * math.cos(math.radians(deg))]
def fire(at, size): return {"for": "fire", "at": R(at), "size": size}
def T(is_, mount, layers, aka, **k): return {"schema": 1, "is": is_, "aka": aka, "mount": mount, "layers": layers, **k}
def M(material, hollow=False, **k): return {"material": material, **({"hollow": True} if hollow else {}), **k}

# ---------------- lighting ----------------
def smooth(pts, n=20):
    """Resample [radius, height] keys into n points of a smooth (Catmull-Rom) curve, so no facet bands show."""
    out = []
    for i in range(n):
        t = i / (n - 1) * (len(pts) - 1); k = min(int(t), len(pts) - 2); u = t - k
        a, b, c, d = pts[max(k - 1, 0)], pts[k], pts[k + 1], pts[min(k + 2, len(pts) - 1)]
        out.append([max(0, .5 * (2 * b[j] + (c[j] - a[j]) * u + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * u * u + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * u ** 3)) for j in (0, 1)])
    return out
def lens(R, y0, y1, n=18, foot=.55):
    """Smooth rounded lens profile from y0 to y1, open flat at the foot."""
    pts = []
    for i in range(n):
        a = -math.pi / 2 * foot + i / (n - 1) * (math.pi / 2 * (foot + .88))
        lo, hi = math.sin(-math.pi / 2 * foot), math.sin(math.pi / 2 * .88)
        pts.append([R * math.cos(a) ** .85, y0 + (y1 - y0) * (math.sin(a) - lo) / (hi - lo)])
    pts.append([0, y1 + .002])
    return pts

def lucerna():
    body = [lathe("body", lens(.128, .004, .1), CLAY, z=-.02),
            lathe("foot", [[.07, 0], [.076, .012]], CLAY_D, z=-.02),
            ball("neck", [0, .054, .11], [.082, .07, .17], CLAY, blend=.05),
            lathe("tip", smooth([[.03, .026], [.046, .04], [.049, .058], [.044, .076], [.032, .084]], 14), CLAY, z=.175, blend=.045),
            hoop("disc_rim", [0, .1, -.02], .072, .016, CLAY, h=.014),
            grp("handle", [hoop("loop", [0, 0, 0], .052, .022, CLAY, axis="x", h=.035)], at=[0, .097, -.175], blend=.014),
            cyl("fill_dish", [0, .112, -.02], .056, .03, CLAY_D, mode="sub"),
            cyl("fill_hole", [0, .08, -.02], .032, .09, "#2f1d14", mode="sub"),
            cyl("wick_hole", [0, .085, .178], .022, .05, "#2f1d14", mode="sub"),
            box("channel", [0, .103, .085], [.02, .016, .07], CLAY_D, mode="sub"),
            ball("air", [0, .1, .058], .014, "#2f1d14", mode="sub")]
    return ("Moulded clay oil lamp three times life size, one teardrop: smooth lens body narrowing through a neck into the spout, which widens at the wick hole, all one blend. Ring handle, sunk filling disc, fill, wick and air holes. Symmetric in x.",
            T("oil_lamp", "surface", {"Terracotta": M("terracotta", True)}, ["lamp", "lucerna", "clay lamp", "roman lamp"], setting=["home"], contents=["oil"], scale=3,
              sockets={"flame": fire([0, .083, .178], .045)}), [L("Terracotta", body, .75)])

def lamp_pedestal():
    stand = [lathe("stand", smooth([[.088, 0], [.092, .016], [.068, .036], [.04, .06], [.03, .11], [.032, .14], [.043, .153], [.029, .168], [.03, .2], [.055, .218]], 22), CLAY),
             lathe("tray", smooth([[.048, .212], [.088, .224], [.11, .238], [.115, .253]], 10), CLAY),
             cyl("tray_well", [0, .256, 0], .097, .024, CLAY_D, mode="sub")]
    lamp = [lathe("cup", smooth([[.04, .243], [.062, .253], [.073, .27], [.072, .292]], 12), CLAY, z=-.01),
            ball("neck", [0, .274, .058], [.05, .034, .085], CLAY, blend=.024),
            lathe("tip", smooth([[.014, .258], [.024, .27], [.026, .281], [.022, .292]], 9), CLAY, z=.096, blend=.022),
            cyl("well", [0, .296, -.01], .056, .044, CLAY_D, mode="sub"),
            cyl("wick_hole", [0, .29, .096], .012, .03, "#2f1d14", mode="sub"),
            box("notch", [0, .294, .066], [.013, .012, .05], CLAY_D, mode="sub"),
            grp("handle", [hoop("loop", [0, 0, 0], .033, .014, CLAY, axis="x", h=.022)], at=[0, .294, -.103], blend=.008)]
    return ("Clay lamp standing loose on a turned clay stand with a dished tray. Lamp: shallow cup with a pinched spout blended out of it, wick hole and notch, ring handle. Smooth stand profile. Symmetric in x.",
            T("oil_lamp", "surface", {"Terracotta": M("terracotta", True), "Terracotta_lamp": M("terracotta", True)}, ["lamp", "lamp stand", "clay lamp"], setting=["home"], contents=["oil"],
              parts={"lamp": {"layers": ["Terracotta_lamp"], "joint": "loose"}}, sockets={"flame": fire([0, .29, .096], .02)}),
            [L("Terracotta", stand, .75), L("Terracotta_lamp", lamp, .7)])

def links(n, a, b, link, c):
    """Chain of chunky links from a to b (both in the x = 0 plane), each link's bar resting in the next."""
    th, w = link * .2, link * .66
    d = [q - p for p, q in zip(a, b)]; ln = math.hypot(d[1], d[2])
    k = max(2, round((ln - link) / (link - 1.8 * th)) + 1); pitch = (ln - link) / (k - 1)
    kids = [grp(f"l{i}", [box("o", [0, 0, 0], [w, link, th], c, round=.9), box("i", [0, 0, 0], [w - 2 * th, link - 2 * th, th * 3], c, round=.5, mode="sub")],
                at=[0, link / 2 + i * pitch, 0], rotate=[0, 90 if i % 2 else 0, 0]) for i in range(k)]
    return grp(n, kids, at=R(a), rotate=[round(math.degrees(math.atan2(d[2], d[1])), 2), 0, 0])

def lamp_hanging():
    body = [lathe("belly", lens(.122, 0, .128, foot=.93), BRONZE)]
    for i in range(3):
        a = 120 * i
        body.append(ball(f"neck{i}", polar(.12, a, .068), [.08, .066, .15], BRONZE, rotate=[0, a, 0], blend=.05))
        body.append(lathe(f"tip{i}", smooth([[.016, .048], [.03, .058], [.034, .074], [.029, .09], [.02, .097]], 12), BRONZE, x=polar(.182, a, 0)[0], z=polar(.182, a, 0)[2], blend=.035))
    for i in range(3):
        body.append(cyl(f"wick{i}", polar(.182, 120 * i, .098), .018, .05, "#2a2012", mode="sub"))
        body.append(grp(f"lug{i}", [hoop("eye", [0, .116, .085], .019, .009, BRONZE, axis="x", h=.012)], rotate=[0, 120 * i + 60, 0]))
    body.append(cyl("mouth", [0, .14, 0], .04, .06, "#2a2012", mode="sub"))
    lid = [lathe("lid", smooth([[.054, .122], [.052, .136], [.036, .15], [.02, .155], [0, .163]], 12), BRONZE_D),
           lathe("knob", [[.009, .152], [.017, .167], [0, .182]], BRONZE_D)]
    top = .457
    hang = [grp(f"turn{i}", [links("chain", [0, .126, .089], [0, top, .02], .062, BRONZE_D)], rotate=[0, 120 * i + 60, 0]) for i in range(3)]
    hang += [hoop("ring", [0, .483, 0], .036, .012, BRONZE, axis="z", h=.012), cyl("collar", [0, .449, 0], .028, .018, BRONZE, round=.2)]
    return ("Cast bronze lamp with three spouts, loose lid, hung on three chains of large links from one ring. Smooth lens body with the spouts flowing out of it in one blend, wick holes and mouth cut. Three-fold symmetric.",
            T("hanging_lamp", "ceiling", {"Bronze": M("bronze", True), "Bronze_lid": M("bronze", True), "Bronze_chain": M("bronze")}, ["lamp", "oil lamp", "chandelier"], setting=["home", "palace"], contents=["oil"],
              parts={"lid": {"layers": ["Bronze_lid"], "joint": "loose"}},
              sockets={f"flame_{i+1}": fire(polar(.182, 120 * i, .096), .03) for i in range(3)}),
            [L("Bronze", body, .35, 1), L("Bronze_lid", lid, .35, 1), L("Bronze_chain", hang, .45, 1)])

def lantern_bronze():
    w, y0, y1 = .082, .045, .262
    fr = [box("floor", [0, y0, 0], [.19, .022, .19], BRONZE, round=.08), box("floor_lip", [0, y0 + .016, 0], [.172, .014, .172], BRONZE),
          grp("feet", [ball("foot", [.07, .019, .07], .038, BRONZE), rod("neck", [.07, .02, .07], [.07, .045, .07], .01, BRONZE)], mirror="xz", blend=.006),
          box("post", [w - .006, (y0 + y1) / 2, w - .006], [.018, y1 - y0, .018], BRONZE, mirror="xz"),
          box("head_x", [0, y1, w - .006], [.165, .024, .018], BRONZE, mirror="z"), box("head_z", [w - .006, y1, 0], [.018, .024, .165], BRONZE, mirror="x"),
          box("eave", [0, y1 + .017, 0], [.2, .014, .2], BRONZE_D, round=.1),
          box("cap", [0, y1 + .06, 0], [.18, .074, .18], BRONZE, cone=.72),
          cyl("vent_x", [0, y1 + .055, 0], .011, .3, "#2a2012", axis="x", mode="sub"), cyl("vent_z", [0, y1 + .055, 0], .011, .3, "#2a2012", axis="z", mode="sub"),
          box("crown", [0, y1 + .1, 0], [.06, .016, .06], BRONZE_D, round=.15), ball("knob", [0, y1 + .118, 0], .03, BRONZE),
          hoop("eye", [0, y1 + .147, 0], .022, .009, BRONZE, axis="x", h=.011), hoop("ring", [0, y1 + .183, 0], .026, .009, BRONZE, axis="z", h=.01),
          cyl("wick_cup", [0, y0 + .03, 0], .028, .03, BRONZE_D, round=.2), cyl("wick_hole", [0, y0 + .05, 0], .017, .03, "#2a2012", mode="sub")]
    pane_h, pane_y = y1 - y0 - .014, (y0 + y1) / 2 + .002
    horn = [box("back", [0, pane_y, -w + .008], [.14, pane_h, .007], HORN), box("sides", [w - .008, pane_y, 0], [.007, pane_h, .14], HORN, mirror="x")]
    door = [box("rail", [0, y0 + .022, w - .004], [.14, .016, .012], BRONZE_D), box("rail_top", [0, y1 - .018, w - .004], [.14, .016, .012], BRONZE_D),
            box("stile", [.063, pane_y, w - .004], [.014, y1 - y0 - .024, .012], BRONZE_D, mirror="x"),
            cyl("hinge", [-.072, y0 + .055, w + .002], .007, .03, BRONZE_D), cyl("hinge_top", [-.072, y1 - .05, w + .002], .007, .03, BRONZE_D),
            ball("catch", [.052, pane_y, w + .006], .018, BRONZE)]
    pane = [box("pane", [0, pane_y, w - .006], [.122, pane_h - .034, .006], HORN)]
    return ("Square bronze lantern with horn panes. Frame: floor on four knob feet, corner posts, head rails, pyramid cap pierced by two vents, ring. Front pane in its own hinged door. Wick cup inside. Mirrored in x and z.",
            T("lantern", "surface", {"Bronze": M("bronze", True), "Horn": M("horn"), "Bronze_door": M("bronze"), "Horn_door": M("horn")}, ["lamp", "light", "horn lantern"], setting=["home", "street"],
              parts={"door": {"layers": ["Bronze_door", "Horn_door"], "joint": "hinge", "pivot": [-.072, .15, .084], "axis": [0, 1, 0]}},
              sockets={"flame": fire([0, y0 + .045, 0], .02)}),
            [L("Bronze", fr, .4, 1), L("Horn", horn, .3), L("Bronze_door", door, .4, 1), L("Horn_door", pane, .3)])

def torch_bracket():
    wall = [box("plate", [0, .34, -.12], [.13, .26, .024], IRON, round=.06),
            box("plate_face", [0, .34, -.106], [.09, .21, .01], IRON_D),
            grp("rivets", [ball("rivet", [.043, 0, 0], .028, IRON)], at=[0, .34, -.104], repeat=lin(1, 2, 1, 0, .2, 0), mirror="x"),
            cyl("boss", [0, .34, -.095], .032, .03, IRON, axis="z", round=.2),
            rod("arm", [0, .34, -.1], [0, .34, .03], .019, IRON),
            rod("strut", [0, .27, -.11], [0, .335, -.02], .013, IRON)]
    lean = 18
    ax = lambda y: [0, y, .04 + (y - .34) * math.tan(math.radians(lean))]
    iron = [grp("torch_iron", [hoop("clip", [0, 0, 0], .047, .018, IRON, h=.04),
                               hoop("clip_band", [0, .035, 0], .045, .014, IRON_D, h=.016),
                               cyl("shoe", [0, -.29, 0], .024, .05, IRON, round=.3), ball("tip", [0, -.318, 0], .024, IRON),
                               hoop("cup", [0, .19, 0], .058, .026, IRON, h=.04),
                               hoop("mid", [0, .275, 0], .073, .012, IRON, h=.018), hoop("lip", [0, .355, 0], .083, .013, IRON, h=.02),
                               ] + [grp(f"bar{i}", [rod("bar", [0, .19, .05], [0, .36, .078], .0085, IRON)], rotate=[0, 45 * i, 0]) for i in range(8)],
                at=R(ax(.34)), rotate=[lean, 0, 0])]
    wood = [grp("shaft", [lathe("pole", [[.02, -.29], [.027, -.1], [.036, .1], [.044, .2]], WOOD)], at=R(ax(.34)), rotate=[lean, 0, 0])]
    head = [grp("head", [ball("wad", [0, .24, 0], [.1, .12, .1], "#3a2a1c"), hoop("wrap", [0, .23, 0], .055, .02, "#2c2016", h=.018),
                         hoop("wrap2", [0, .262, 0], .052, .02, "#2c2016", h=.018)], at=R(ax(.34)), rotate=[lean, 0, 0])]
    low = ax(.34)
    return ("Wall torch: riveted wall plate, arm and strut to a clip ring; turned wooden torch leaning out from the wall, iron basket of eight bars and three hoops holding a pitched wad. Mirrored in x.",
            T("torch", "wall", {"Iron": M("iron"), "Wood": M("lumber"), "Pitch": M("pitch")}, ["sconce", "torch holder", "cresset", "wall light"], setting=["dungeon", "castle", "street"],
              sockets={"flame": fire([0, .34 + .3 * math.cos(math.radians(lean)), low[2] + .3 * math.sin(math.radians(lean))], .11)}),
            [L("Iron", wall + iron, .55, 1), L("Wood", wood, .8), L("Pitch", head, .6)])

def coals(y, r, size, c, n=(6, 1)):
    out = [ball("lump0", [0, y + size * .2, 0], [size * 1.2, size * .85, size], c)]
    for i in range(n[0]):
        a = 360 / n[0] * i + 12
        out.append(box(f"lump{i+1}", polar(r, a, y + size * .03 * (i % 3)), [size * (1 + .15 * (i % 2)), size * .72, size * .9], c, rotate=[17 * (i % 3) - 15, a + 20 * i, 14 - 11 * (i % 3)], round=.55))
    return out

def brazier():
    iron = [lathe("dish", smooth([[.07, .665], [.19, .685], [.275, .73], [.315, .785], [.328, .835]], 16), IRON),
            hoop("lip", [0, .835, 0], .347, .044, IRON, h=.026),
            lathe("well", smooth([[0, .715], [.14, .725], [.235, .76], [.285, .81], [.302, .87]], 14), IRON_D, mode="sub"),
            hoop("brace", [0, .3, 0], .235, .032, IRON, h=.038)]
    leg = [spl("leg_bar", [[0, .77, .29, .026], [0, .62, .262, .023], [0, .40, .222, .021], [0, .21, .238, .02], [0, .11, .3, .021], [0, .06, .345, .025]], IRON),
           lathe("hoof", smooth([[.048, 0], [.044, .022], [.031, .048], [.02, .085]], 9), IRON, z=.358, blend=.035),
           box("cleft", [0, .012, .405], [.012, .06, .06], "#26282b", mode="sub"),
           ball("boss", [0, .76, .31], .066, IRON, blend=.02), rod("finial", [0, .79, .325], [0, .868, .348], .017, IRON, round=1),
           hoop("handle", [0, .692, .345], .06, .018, IRON, axis="z", h=.018)]
    iron += [grp(f"leg{i}", leg, rotate=[0, 60 + 120 * i, 0]) for i in range(3)]
    return ("Slender iron tripod brazier: deep dish with rolled lip, three S-curved legs each swelling into a cloven hoof in one piece, ring brace, a short spike and drop ring on each leg head. Three-fold symmetric.",
            T("brazier", "ground", {"Iron": M("wrought_iron", True)}, ["fire bowl", "tripod", "fire dish"], setting=["home", "shrine", "palace"], sockets={"flame": fire([0, .735, 0], .4)}),
            [L("Iron", iron, .55, 1)])

def brazier_coal():
    bowl = [lathe("bowl", [[.305 * math.sin(math.radians(t)), .475 - .305 * math.cos(math.radians(t))] for t in range(20, 91, 5)], BRONZE),
            hoop("lip", [0, .475, 0], .328, .052, BRONZE, h=.032),
            hoop("cradle", [0, .265, 0], .238, .03, BRONZE_D, h=.034),
            cyl("well", [0, .5, 0], .268, .17, "#3a2c18", mode="sub")]
    # one curved band a leg: three bars side by side, melted together, spreading a little into the foot
    path = [(.425, .292, 0), (.34, .29, 0), (.26, .255, 0), (.19, .228, 0), (.12, .243, .002), (.06, .29, .008), (.022, .355, .018)]
    leg = [spl(f"bar{j}", [[j * (.03 + sp), y, z, .022] for y, z, sp in path], BRONZE_D, blend=.022) for j in (-1, 0, 1)]
    leg += [ball("stud", [0, .39, .312], .036, BRONZE, blend=.006), box("flat_sole", [0, -.1, .3], [.4, .2, .4], BRONZE_D, mode="sub")]
    bowl += [grp(f"leg{i}", leg, rotate=[0, 120 * i, 0]) for i in range(3)]
    for k, a in enumerate((90, 270)):
        bowl.append(grp(f"handle{k}", [ball("boss", [0, .41, .292], [.085, .085, .05], BRONZE_D), hoop("eye", [0, .39, .314], .026, .012, BRONZE_D, axis="x", h=.022),
                                       hoop("ring", [0, .322, .322], .068, .02, BRONZE, axis="z", h=.022)], rotate=[0, a, 0]))
    coal = [cyl("bed", [0, .405, 0], .272, .045, COAL, round=.2)] + coals(.445, .16, .12, COAL, (6, 1))
    return ("Squat cast bronze coal brazier: deep round-bellied bowl with a heavy rolled lip, three broad curved band legs hugging the bowl and sweeping out into flat feet, cradle ring, two boss drop rings, heaped coals.",
            T("brazier", "ground", {"Bronze": M("bronze", True), "Coal": M("charcoal")}, ["coal pan", "fire bowl", "heater"], setting=["home", "bath", "palace"], sockets={"flame": fire([0, .49, 0], .4)}),
            [L("Bronze", bowl, .45, 1), L("Coal", coal, .95)])

def brazier_stand():
    bowl = [lathe("bowl", [[.09, 1.02], [.18, 1.04], [.245, 1.09], [.265, 1.15]], IRON_D),
            hoop("lip", [0, 1.155, 0], .285, .036, IRON, h=.022),
            cyl("well", [0, 1.17, 0], .24, .11, "#232528", mode="sub")]
    frame = [hoop("seat", [0, 1.04, 0], .2, .026, IRON, h=.028)]
    top = lambda a: polar(.195, a, 1.04)
    foot = lambda a: polar(.285, a, .04)
    for i in range(3):
        a = 120 * i + 60
        frame.append(rod(f"leg{i}", foot(a), top(a), .016, IRON))
        frame.append(rod(f"cross_a{i}", polar(.268, a, .2), polar(.208, a + 120, .93), .0115, IRON_D))
        frame.append(rod(f"cross_b{i}", polar(.268, a + 120, .2), polar(.208, a, .93), .0115, IRON_D))
        frame.append(grp(f"foot{i}", [cyl("pad", [0, .018, .312], .038, .036, IRON, round=.2), rod("toe", [0, .05, .283], [0, .02, .312], .017, IRON, round=1),
                                      ball("pin_top", [0, .93, .212], .044, IRON), ball("pin_low", [0, .2, .268], .044, IRON)], rotate=[0, a, 0]))
    frame.append(hoop("slider", [0, .57, 0], .075, .022, IRON, h=.03))
    for i in range(3):
        a = 120 * i + 60
        frame.append(rod(f"stay{i}", polar(.06, a, .57), polar(.238, a, .57), .01, IRON_D))
    coal = [cyl("bed", [0, 1.105, 0], .235, .045, COAL, round=.2)] + coals(1.145, .15, .095, COAL, (6, 1))
    ember = [ball(f"ember{i}", polar(.085, 60 * i + 45, 1.155), [.07, .045, .055], EMBER, rotate=[0, 60 * i, 12]) for i in range(0, 6, 2)]
    return ("Tall folding iron stand: three straight legs crossed by pairs of pinned stays, a sliding hub ring, flat pad feet, carrying a shallow iron fire bowl of coals. Three-fold symmetric.",
            T("brazier", "ground", {"Iron": M("wrought_iron"), "Iron_bowl": M("wrought_iron", True), "Coal": M("charcoal"), "Embers": M("embers")}, ["fire bowl", "cresset stand", "fire stand"],
              setting=["camp", "palace", "shrine"], parts={"bowl": {"layers": ["Iron_bowl", "Coal", "Embers"], "joint": "loose"}}, sockets={"flame": fire([0, 1.18, 0], .36)}),
            [L("Iron", frame, .55, 1), L("Iron_bowl", bowl, .55, 1), L("Coal", coal, .95), L("Embers", ember, .8)])

def candelabrum():
    b = [lathe("base", [[.17, .085], [.175, .105], [.15, .125], [.09, .15], [.055, .19], [.034, .235]], BRONZE),
         hoop("base_bead", [0, .1, 0], .188, .03, BRONZE, h=.022),
         lathe("shaft", [[.036, .22], [.02, .27], [.024, .36], [.046, .41], [.024, .46], [.019, .55], [.022, .62], [.06, .68], [.04, .72], [.019, .76], [.019, .84], [.038, .88], [.022, .92], [.02, 1.06], [.034, 1.1], [.02, 1.14]], BRONZE),
         hoop("ring_a", [0, .27, 0], .04, .02, BRONZE_D, h=.022), hoop("ring_b", [0, .6, 0], .042, .022, BRONZE_D, h=.022), hoop("ring_c", [0, .78, 0], .038, .02, BRONZE_D, h=.022)]
    paw = [spl("leg", [[0, .12, .13, .03], [0, .095, .2, .025], [0, .04, .215, .022], [0, .026, .25, .026]], BRONZE),
           box("paw", [0, .022, .262], [.072, .044, .07], BRONZE, round=.45), box("toe", [.012, .02, .3], [.009, .06, .03], "#3a2c18", mode="sub", mirror="x"),
           ball("knee", [0, .092, .202], .055, BRONZE)]
    b += three("paw", paw, 0)
    def cup(n, x, y, z):
        return grp(n, [lathe("pan", [[.012, y], [.03, y + .014], [.058, y + .026], [.064, y + .042]], BRONZE),
                       cyl("well", [0, y + .048, 0], .048, .02, "#3a2c18", mode="sub"), cyl("socket", [0, y + .048, 0], .019, .034, BRONZE_D, round=.2),
                       cyl("hole", [0, y + .07, 0], .009, .02, "#2a2012", mode="sub")], at=[x, 0, z])
    b.append(cup("cup_top", 0, 1.13, 0))
    ends = []
    for i, (yaw, y, rr) in enumerate(((90, 1.04, .27), (270, 1.04, .27), (0, .96, .17), (180, .96, .17))):
        arm = [spl("arm", [[0, y - .16, .015, .02], [0, y - .155, rr * .55, .016], [0, y - .11, rr * .93, .015], [0, y - .02, rr, .017]], BRONZE),
               spl("curl", [[0, y - .155, rr * .55, .012], [0, y - .19, rr * .48, .011], [0, y - .18, rr * .36, .01]], BRONZE),
               ball("knop", [0, y - .02, rr], .042, BRONZE), cup("cup", 0, y - .01, rr)]
        b.append(grp(f"arm{i}", arm, rotate=[0, yaw, 0]))
        ends.append(polar(rr, yaw, y + .06))
    ends.append([0, 1.2, 0])
    return ("Cast bronze candelabrum: moulded round foot on three lion paws, turned shaft of knops and rings, four curled arms (two long, two short and lower) and a top pan: five cups, no candles.",
            T("candelabrum", "ground", {"Bronze": M("bronze")}, ["candle stand", "candlestick", "lamp stand"], setting=["palace", "home", "shrine"],
              sockets={f"flame_{i+1}": fire(e, .02) for i, e in enumerate(ends)}),
            [L("Bronze", b, .35, 1)])

# ---------------- writing ----------------
def scrolls_pair():
    wood, paper = [], []
    for i, (z, x, yaw) in enumerate(((-.062, .012, 0), (.064, -.012, 0))):
        wood.append(grp(f"rod{i}", [cyl("core", [0, 0, 0], .012, .33, WOOD, axis="x"),
                                    grp("end", [cyl("flange", [.137, 0, 0], .04, .016, WOOD, axis="x", round=.3), cyl("neck", [.152, 0, 0], .017, .022, WOOD_D, axis="x"),
                                                ball("knob", [.17, 0, 0], [.028, .045, .045], WOOD)], mirror="x")], at=[x, .045, z]))
        paper.append(grp(f"roll{i}", [cyl("roll", [0, 0, 0], .036, .256, PARCH, axis="x", round=.08),
                                      cyl("layer", [0, 0, 0], .0385, .07, "#d5c294", axis="x"),
                                      grp("spiral", [cyl("o", [0, 0, 0], .026, .03, "#a8936a", axis="x"), cyl("i", [0, 0, 0], .019, .1, "#a8936a", axis="x", mode="sub")], at=[.128, 0, 0], mode="sub")],
                         at=[x, .045, z]))
    paper.append(box("sheet", [0, .012, .0], [.226, .008, .12], PARCH))
    paper.append(grp("lines", [box("line", [0, 0, 0], [.19, .004, .006], "#6e5a3e")], at=[0, .017, 0], repeat=lin(1, 1, 3, 0, 0, .017)))
    return ("Two half-rolled scrolls side by side on turned wooden rods with knobbed ends, the written sheet running between them (lines as three thin ridges).",
            T("scroll", "surface", {"Wood": M("lumber"), "Parchment": M("parchment")}, ["scrolls", "book", "document", "papyrus"], setting=["library", "office"]),
            [L("Wood", wood, .6), L("Parchment", paper, .85)])

def flat(n, p, q, width, thick, face, c):
    """Flat band from p to q: its broad face looks towards `face`."""
    unit = lambda v: [x / math.sqrt(sum(y * y for y in v)) for x in v]
    cross = lambda a, b: [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
    y = unit([b - a for a, b in zip(p, q)]); x = unit(cross(y, face)); z = cross(x, y)
    ang = [math.atan2(y[2], z[2]), math.asin(max(-1, min(1, -x[2]))), math.atan2(x[1], x[0])]     # Rz Ry Rx
    return box(n, [(a + b) / 2 for a, b in zip(p, q)], [width, math.dist(p, q) + thick, thick], c, rotate=[round(math.degrees(v), 2) for v in ang], round=.1)

def capsa_scrolls():
    W, t = .044, .009
    body = [cyl("drum", [0, .147, 0], .1, .27, LEATHER, round=.04), cyl("foot_band", [0, .028, 0], .106, .044, LEATHER_D, round=.2),
            cyl("rim_band", [0, .272, 0], .104, .016, LEATHER_D),
            box("seam", [0, .15, -.1], [.008, .24, .008], LEATHER_D),
            box("tab", [.103, .226, 0], [.02, .06, .046], LEATHER_D, mirror="x"),
            grp("diagonal", [cyl("o", [0, .147, 0], .111, .4, "#a0603a"), cyl("i", [0, .147, 0], .1, .5, "#a0603a", mode="sub"),
                             grp("slab", [box("s", [0, 0, 0], [.4, W, .3], "#a0603a")], at=[0, .137, 0], rotate=[0, 0, 36], mode="intersect"),
                             box("front", [0, .147, .075], [.4, .4, .15], "#a0603a", mode="intersect")]),
            flat("strap_low", [-.104, .06, .012], [-.168, .006, .045], W, t, [-.5, 1, 0], "#a0603a"),
            flat("strap_side", [-.168, .006, .045], [-.128, .215, 0], W, t, [-1, .2, 0], "#a0603a")]
    lid = [cyl("cap", [0, .307, 0], .107, .056, LEATHER, round=.12), cyl("top", [0, .336, 0], .09, .012, LEATHER, round=.3),
           hoop("lid_band", [0, .285, 0], .112, .012, LEATHER_D, h=.014),
           box("hasp_top", [0, .343, .048], [.03, .01, .1], LEATHER_D, round=.3), box("hasp", [0, .3, .108], [.03, .08, .012], LEATHER_D, round=.3)]
    metal = [grp("rings", [hoop("ring", [.122, .22, 0], .021, .007, BRONZE, axis="z", h=.012), ball("rivet", [.11, .248, 0], .018, BRONZE)], mirror="x"),
             ball("stud", [0, .266, .11], .022, BRONZE)]
    return ("Upright leather scroll drum with foot band, a loose cap with its hasp, bronze rings, and a flat leather shoulder strap from ring to ring that crosses the front diagonally and sags to the floor at one side.",
            T("scroll_case", "surface", {"Leather": M("leather", True), "Leather_lid": M("leather", True), "Bronze": M("bronze")}, ["capsa", "document case", "scroll box", "quiver"], setting=["library", "office"],
              parts={"lid": {"layers": ["Leather_lid"], "joint": "loose"}}),
            [L("Leather", body, .65), L("Leather_lid", lid, .65), L("Bronze", metal, .4, 1)])

def tablet_wax():
    W, H = .2, .34
    def leaf(c=WOOD):
        return [box("board", [W / 2, H / 2, 0], [W, H, .03], c, round=.06), box("field", [W / 2, H / 2, .016], [W - .05, H - .05, .018], WOOD_D, mode="sub")]
    wax = lambda: [box("wax", [W / 2, H / 2, .0045], [W - .046, H - .046, .007], "#2a2b25")]
    yaw = 20
    place = lambda kids, s: [grp("leaf", kids if s > 0 else [grp("m", kids, at=[-W, 0, 0])], at=[s * .006, 0, 0], rotate=[0, -s * yaw, 0])]
    c, s_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    hinge = [grp("hinge", [cyl("knuckle", [0, 0, .014], .011, .044, BRONZE), box("strap", [.016, 0, .018], [.03, .018, .008], BRONZE, rotate=[0, -yaw, 0])], at=[0, y, 0]) for y in (.09, .25)]
    ring_l = [hoop("ring", [-(.006 + (W + .012) * c), .17, (W + .012) * s_ + .004], .022, .007, BRONZE, axis="z", h=.009)]
    ring_r = [hoop("ring", [(.006 + (W + .012) * c), .17, (W + .012) * s_ + .004], .022, .007, BRONZE, axis="z", h=.009)]
    a, b = [.045, .006, .105], [.14, .27, .066]
    u = [(q - p) for p, q in zip(a, b)]
    at = lambda t: [p + t * q for p, q in zip(a, u)]
    stylus = [rod("shaft", at(.06), at(.94), .0075, BRONZE), rod("point", a, at(.1), .0042, BRONZE), rod("flat", at(.92), b, .012, BRONZE, round=.4),
              rod("grip", at(.55), at(.72), .0095, BRONZE_D, round=.2)]
    return ("Two-leaf wax tablet twice life size, standing open in a shallow V with bronze hinges and pull rings, plain dark sunk wax fields, a bronze stylus leaning on the right leaf.",
            T("writing_tablet", "surface", {"Wood": M("lumber"), "Wax": M("wax"), "Wood_leaf": M("lumber"), "Wax_leaf": M("wax"), "Bronze": M("bronze"), "Bronze_leaf": M("bronze"), "Bronze_stylus": M("bronze")},
              ["wax tablet", "tablet", "notebook", "stylus"], setting=["office", "school"], scale=2,
              parts={"leaf": {"layers": ["Wood_leaf", "Wax_leaf", "Bronze_leaf"], "joint": "hinge", "pivot": [0, .17, .012], "axis": [0, 1, 0]}, "stylus": {"layers": ["Bronze_stylus"], "joint": "loose"}}),
            [L("Wood", place(leaf(), -1), .7), L("Wax", place(wax(), -1), .45), L("Wood_leaf", place(leaf(), 1), .7), L("Wax_leaf", place(wax(), 1), .45),
             L("Bronze", hinge + ring_l, .4, 1), L("Bronze_leaf", ring_r, .4, 1), L("Bronze_stylus", stylus, .35, 1)])

# ---------------- town, tombs, religious ----------------
def sundial():
    dark = "#8b8372"
    stone = [cyl("plate", [0, .05, 0], .3, .1, MARBLE, round=.12), cyl("face", [0, .105, 0], .278, .016, MARBLE, round=.15),
             hoop("ring_o", [0, .113, 0], .26, .012, dark, h=.014, mode="sub"), hoop("ring_i", [0, .113, 0], .185, .012, dark, h=.014, mode="sub")]
    hours = [box(f"hour{i}", polar(.135 if i % 3 else .128, a, .113), [.009, .012, .25 if i % 3 else .26], dark, rotate=[0, a, 0], mode="sub") for i, a in enumerate(range(-105, 106, 15))]
    ticks = [box(f"tick{i}", polar(.222, a, .113), [.012, .012, .044], dark, rotate=[0, a, 0], mode="sub") for i, a in enumerate(range(-97, 99, 15))]
    chip = [box("chip", [-.24, .1, .2], [.09, .05, .09], MARBLE_D, rotate=[35, 45, 0], mode="sub"), box("chip2", [.3, .01, -.02], [.06, .05, .07], MARBLE_D, rotate=[0, 30, 40], mode="sub")]
    # gnomon: triangular fin from the centre, rising to the back
    g = [grp("fin", [box("tri", [0, .2, -.07], [.022, .2, .22], BRONZE), box("slope", [0, .352, .065], [.1, .4, .6], BRONZE, rotate=[40.6, 0, 0], mode="sub"),
                     cyl("scoop", [0, .19, -.215], .055, .1, BRONZE, axis="x", mode="sub")]),
         box("shoe", [0, .116, -.055], [.05, .012, .2], BRONZE_D, round=.2)]
    return ("Round marble sundial plate lying flat: two incised rings, hour lines radiating over the half day with tick notches, a chipped edge, bronze triangular gnomon on a shoe. Mirrored but for the chips.",
            T("sundial", "surface", {"Marble": M("marble"), "Bronze": M("bronze", condition=["weathered"])}, ["sun clock", "clock", "solarium"], setting=["garden", "town"]),
            [L("Marble", stone + hours + ticks + chip, .5), L("Bronze", g, .45, 1)])

def stele_plain():
    st = [box("slab", [0, .55, 0], [.5, .8, .17], STONE, round=.03), cyl("top", [0, .95, 0], .25, .17, STONE, axis="z", round=.06)]
    st += [box("block", [0, .1, 0], [.68, .2, .34], "#b8af9b", round=.08),
           box("bevel", [0, .2, .17], [.8, .05, .05], STONE_D, rotate=[45, 0, 0], mode="sub", mirror="z")]
    cuts = [box(f"line{i}", [x, y, .09], [w, .026, .04], STONE_D, mode="sub") for i, (x, y, w) in enumerate(((0, .9, .2), (0, .79, .36), (.01, .69, .32), (-.01, .59, .35), (0, .47, .22)))]
    cuts += [cyl("patera", [0, 1.03, .09], .055, .04, STONE_D, axis="z", mode="sub"), ball("boss", [0, 1.03, .073], [.05, .05, .025], STONE)]
    wear = [box(f"chip{i}", p, s, STONE_D, rotate=r, mode="sub") for i, (p, s, r) in enumerate((
        ((-.27, .93, .08), (.09, .12, .09), (30, 35, 30)), ((.21, 1.14, -.07), (.1, .1, .1), (40, 20, 45)), ((.27, .46, .09), (.08, .1, .08), (10, 45, 20)),
        ((-.25, .24, -.09), (.09, .08, .1), (40, 40, 10)), ((.35, .2, .17), (.12, .09, .1), (35, 30, 40)), ((-.34, .01, -.17), (.1, .08, .1), (30, 45, 20)),
        ((-.07, 1.21, .09), (.08, .06, .07), (45, 10, 30))))]
    return ("Weathered round-topped limestone gravestone on a bevelled footing block: rosette and five sunk inscription lines, chipped edges front and back.",
            T("gravestone", "ground", {"Limestone": M("limestone", condition=["weathered", "chipped"])}, ["tombstone", "stele", "grave", "headstone"], setting=["graveyard", "ruins"]),
            [L("Limestone", st + cuts + wear, .9)])

def columbarium_niche():
    W, H, t = 3.0, 2.6, .5
    xs, ys = lin(5, 3, 1, .54, .62, 0), [.55, 1.17, 1.79]
    def niche(n, at_y, c, grow=0, depth=.56, z=.25):
        """Arched hole, five across and three up."""
        w, h = .36 + 2 * grow, .24
        return grp(n, [box("jambs", [0, -.02 + (h - .24) / 2, 0], [w, h + 2 * grow, depth], c), cyl("arch", [0, .1, 0], w / 2, depth, c, axis="z")], at=[0, at_y, z], repeat=xs)
    wall = [box("wall", [0, H / 2, 0], [W, H, t], PLASTER),
            grp("trim", [niche("frames", 1.17, "#c4b294", grow=.035, depth=.05, z=.25)]),
            {**niche("holes", 1.17, "#a8906c", depth=.52, z=.25), "mode": "sub"}]
    stone = [box("plinth", [0, .09, 0], [W, .18, t + .12], STONE), box("plinth_bevel", [0, .18, .31], [W + .2, .06, .06], STONE_D, rotate=[45, 0, 0], mode="sub"),
             box("sills", [0, 1.0, .27], [W, .05, .08], STONE, repeat=lin(1, 3, 1, 0, .62, 0)),
             box("frieze", [0, H - .2, .0], [W, .06, t + .06], STONE), box("cornice", [0, H - .08, 0], [W, .09, t + .14], STONE, round=.15), box("coping", [0, H - .015, 0], [W, .05, t + .1], STONE_D),
             grp("block_joints", [box("j", [0, .09, .3], [.02, .2, .05], STONE_D)], repeat=lin(3, 1, 1, .9, 0, 0), mode="sub")]
    def pot(n, x):
        return grp(n, [ball("belly", [0, -.002, 0], [.23, .22, .23], CLAY), cyl("neck", [0, .11, 0], .066, .05, CLAY), cyl("lid", [0, .14, 0], .088, .03, CLAY_D, round=.3), ball("knob", [0, .165, 0], .045, CLAY_D)],
                   at=[x, 0, 0])
    # sunk into the niche floors (sill top is .415)
    pots = [grp("pots", [pot("pot", 0)], at=[0, 1.11, .11], repeat=xs)]
    plates = [grp("plates", [box("plate", [0, 0, 0], [.3, .11, .035], MARBLE, round=.05), box("l1", [0, .02, .02], [.22, .014, .014], "#7d7566", mode="sub"), box("l2", [0, -.022, .02], [.16, .014, .014], "#7d7566", mode="sub")],
                  at=[0, .92, .262], repeat=xs)]
    return ("One bay of a columbarium wall, 3 x 2.6 x .5 m, ends flat so bays repeat: plastered wall with three rows of five arched niches, a clay ash urn with lid standing in each, a marble name plate under each, stone sills, plinth and cornice. Back plain.",
            T("columbarium", "ground", {"Plaster": M("plaster"), "Travertine": M("travertine"), "Terracotta": M("terracotta", True), "Marble": M("marble")}, ["tomb wall", "urn wall", "niche wall", "catacomb wall"], setting=["graveyard", "ruins"],
              sockets={"left": {"joins": "wall", "at": [-1.5, 0, 0], "dir": [-1, 0, 0]}, "right": {"joins": "wall", "at": [1.5, 0, 0], "dir": [1, 0, 0]}}),
            [L("Plaster", wall, .9), L("Travertine", stone, .8), L("Terracotta", pots, .75), L("Marble", plates, .45)])

def lararium():
    shade = "#b4ab98"
    m = [box("step", [0, .045, 0], [.88, .09, .46], MARBLE), box("step_mid", [0, .11, 0], [.81, .04, .42], MARBLE_D), box("base", [0, .19, 0], [.77, .12, .39], MARBLE),
         box("base_cap", [0, .265, 0], [.84, .035, .44], MARBLE, round=.15),
         box("cella", [0, .62, -.06], [.6, .7, .24], MARBLE),
         grp("niche", [box("jambs", [0, .49, .06], [.34, .42, .26], shade), cyl("arch", [0, .7, .06], .17, .26, shade, axis="z")], mode="sub"),
         hoop("archivolt", [0, .7, .062], .212, .044, MARBLE, axis="z", h=.024),
         ]
    # keep only the upper half of the archivolt
    m[-1] = grp("archivolt", [hoop("ring", [0, .7, .062], .212, .044, MARBLE, axis="z", h=.026), box("half", [0, .85, .06], [.5, .3, .1], MARBLE, mode="intersect")])
    m += [box("impost", [.19, .695, .065], [.05, .028, .03], MARBLE_D, mirror="x"),
          box("sill", [0, .3, .09], [.44, .035, .11], MARBLE),
          grp("column", [box("plinth", [0, .3, 0], [.13, .035, .13], MARBLE),
                         lathe("base", [[.065, .315], [.06, .33], [.048, .34], [.056, .355], [.044, .37]], MARBLE),
                         lathe("shaft", [[.044, .365], [.043, .55], [.036, .84]], MARBLE),
                         lathe("capital", [[.036, .835], [.052, .852], [.042, .86], [.064, .892]], MARBLE),
                         box("abacus", [0, .907, 0], [.135, .032, .135], MARBLE)], at=[.335, 0, .12], mirror="x"),
          box("architrave", [0, .95, .0], [.83, .055, .39], MARBLE), box("frieze", [0, .995, -.004], [.8, .04, .37], MARBLE_D),
          box("cornice", [0, 1.035, .0], [.89, .04, .44], MARBLE, round=.1),
          box("dentil", [0, 1.01, .187], [.026, .022, .03], MARBLE, repeat=lin(13, 1, 1, .06, 0, 0))]
    # pediment: a solid gable, its field sunk front, raking cornices on top
    rise, half = .22, .43
    ang = math.degrees(math.atan2(rise, half))
    ln = math.hypot(rise, half)
    def gable(n, h, w, z, d, c, y0, **k):
        a = math.degrees(math.atan2(h, w))
        tall = 2 * h
        return grp(n, [box("g", [0, y0 + h / 2, z], [2 * w, h, d], c),
                       grp("clip", [box("cut", [0, y0 + h + math.cos(math.radians(a)) * .2, z], [2 * w, .4, d + .2], c)], mode="sub") if False else
                       box("cut", [w / 2 + math.sin(math.radians(a)) * .2, y0 + h / 2 + math.cos(math.radians(a)) * .2, z], [2 * ln + .2, .4, d + .2], c, rotate=[0, 0, -a], mode="sub", mirror="x")], **k)
    m += [gable("tympanum", rise, half, -.005, .36, MARBLE, 1.053),
          gable("field", rise - .075, half - .15, .19, .08, MARBLE_D, 1.075, mode="sub"),
          box("rake", [half / 2 + .01, 1.053 + rise / 2 + .012, .0], [ln + .05, .04, .44], MARBLE, rotate=[0, 0, -ang], mirror="x", round=.1),
          ball("apex", [0, 1.053 + rise + .03, 0], [.05, .06, .05], MARBLE),
          cyl("phiale", [0, 1.11, .175], .035, .02, MARBLE, axis="z", round=.3)]
    return ("Household shrine as a small temple front: stepped base, back block with an arched niche and archivolt, two tapered columns on plinths, entablature with dentils, pediment with a sunk field and a dish in it. Mirrored in x.",
            T("shrine", "surface", {"Marble": M("marble")}, ["lararium", "house altar", "altar", "aedicule"], setting=["home", "shrine"], style=["classical"]),
            [L("Marble", m, .5)])

# ---------------- arms, decor ----------------
def blade_shape(c, y0, y_tip, w_top, w_waist, w_belly, t, rib=True):
    """Waisted double-edged blade, edges to +-x, from shoulder y0 up to the point y_tip."""
    mid = y0 + (y_tip - y0) * .6
    k = [box("shank", [0, (y0 + mid) / 2, 0], [2 * w_top, mid - y0, t], c)]
    half = (mid - y0) / 2
    sag = w_top - w_waist
    Rw = (half * half + sag * sag) / (2 * sag)
    k.append(cyl("waist", [w_waist + Rw, y0 + half, 0], Rw, t * 3, c, axis="z", mode="sub", mirror="x"))
    # swell out to the belly, then a long straight-edged point
    h = y_tip - mid
    def edge(n, x0, y0_, x1, y1, side):
        a = math.degrees(math.atan2(x1 - x0, y1 - y0_))
        return box(n, [(x0 + x1) / 2 + .1 * math.cos(math.radians(a)), (y0_ + y1) / 2 - .1 * math.sin(math.radians(a)), 0], [.2, .5, .1], c, rotate=[0, 0, round(-a, 2)])
    belly = mid + h * .3
    k.append(grp("point", [box("b", [0, mid + h / 2, 0], [2 * w_belly + .006, h, t], c),
                           grp("cuts", [edge("tip", w_belly, belly, 0, y_tip, 1), edge("swell", w_top, mid, w_belly, belly, 1)], mirror="x", mode="sub")]))
    out = [grp("flat", k)]
    if rib:
        out.append(grp("rib", [box("r", [0, (y0 + y_tip) / 2 - .012, 0], [t * 1.05, y_tip - y0 - .03, t * 1.05], c, rotate=[0, 45, 0])]))
    return out

def taper(n, y0, y1, w0, w1, t, c):
    """Flat piece with straight edges, half width w0 at y0 to w1 at y1."""
    w = max(w0, w1) + .004
    a = math.atan2(w1 - w0, y1 - y0)
    cut = box("edge", [(w0 + w1) / 2 + .1 * math.cos(a), (y0 + y1) / 2 - .1 * math.sin(a), 0], [.2, .6, .1], c, rotate=[0, 0, round(-math.degrees(a), 2)])
    return grp(n, [box("flat", [0, (y0 + y1) / 2, 0], [2 * w, y1 - y0, t], c), grp("cuts", [cut], mirror="x", mode="sub")])

def pugio():
    # blade .26, grip .104
    y0, yw, yb, tip = .155, .255, .325, .415
    steel = [taper("shoulder", y0, yw + .001, .03, .021, .008, STEEL_D), taper("belly", yw, yb + .001, .021, .028, .008, STEEL_D),
             taper("point", yb, tip, .028, .0004, .008, STEEL_D),
             grp("rib", [box("r", [0, (y0 + tip) / 2 - .012, 0], [.011, tip - y0 - .024, .011], "#c3c8cd", rotate=[0, 45, 0])])]
    bronze = [box("guard", [0, .149, 0], [.086, .018, .03], BRONZE, round=.25), box("guard_plate", [0, .162, 0], [.066, .012, .02], BRONZE_D),
              cyl("pommel", [0, .027, 0], .029, .022, BRONZE, axis="z", round=.3), box("pommel_bar", [0, .046, 0], [.044, .012, .024], BRONZE_D),
              grp("rivets", [cyl("rivet", [0, 0, 0], .0065, .036, BRONZE, axis="z", round=.5)], at=[0, .096, 0], repeat=lin(1, 3, 1, 0, .029, 0)),
              hoop("boss", [0, .027, .011], .015, .005, BRONZE_D, axis="z", h=.006)]
    wood = [box("grip", [0, .096, 0], [.028, .098, .022], "#7a2e22", round=.4), ball("swell", [0, .096, 0], [.035, .044, .026], "#7a2e22", blend=.012)]
    return ("Legionary dagger, point up: straight-edged blade slightly waisted then tapering to a long point, raised diamond midrib on both faces, bronze guard, long riveted red-brown grip swelling in the middle, disc pommel.",
            T("dagger", "held", {"Steel": M("iron"), "Bronze": M("bronze"), "Wood": M("lumber")}, ["pugio", "knife", "blade", "weapon"], setting=["battlefield", "arena"]),
            [L("Steel", steel, .3, 1), L("Bronze", bronze, .35, 1), L("Wood", wood, .55)])

def gladius():
    # sheath below, hilt up
    sh = [grp("body", [box("shaft", [0, .3, 0], [.09, .42, .036], LEATHER_D, round=.15),
                       grp("tip", [almond("leaf", [0, 0, 0], .045, .09, .036, LEATHER_D, round=.1), box("lower", [0, -.1, 0], [.2, .2, .1], LEATHER_D, mode="intersect")], at=[0, .092, 0]),
                       ], color=LEATHER_D),
          box("mouth_slot", [0, .5, 0], [.066, .05, .016], "#24140c", mode="sub")]
    br = [box("mouth", [0, .492, 0], [.106, .036, .05], BRONZE, round=.2), box("mouth_slot", [0, .52, 0], [.064, .06, .018], "#3a2c18", mode="sub"),
          grp("ribs", [box("r", [0, 0, 0], [.1, .011, .046], BRONZE, round=.3)], at=[0, .435, 0], repeat=lin(1, 4, 1, 0, .019, 0)),
          box("band", [0, .34, 0], [.104, .028, .05], BRONZE, round=.2),
          grp("rings", [hoop("ring", [.064, 0, 0], .02, .007, BRONZE, axis="z", h=.01), box("lug", [.05, 0, 0], [.018, .016, .016], BRONZE)], at=[0, .37, 0], repeat=lin(1, 2, 1, 0, .066, 0), mirror="x"),
          grp("chape", [almond("leaf", [0, 0, 0], .051, .096, .044, BRONZE), box("lower", [0, -.135, 0], [.2, .2, .1], BRONZE, mode="intersect")], at=[0, .092, 0]),
          box("chape_band", [0, .06, 0], [.068, .016, .048], BRONZE_D, round=.2),
          ball("end", [0, .009, 0], [.026, .03, .026], BRONZE),
          box("chape_cut", [0, .075, .024], [.012, .05, .01], "#3a2c18", mode="sub", mirror="z")]
    steel = [box("blade", [0, .32, 0], [.058, .41, .011], STEEL), grp("point", [almond("leaf", [0, 0, 0], .029, .07, .011, STEEL)], at=[0, .115, 0])]
    wood = [box("guard", [0, .528, 0], [.102, .038, .056], WOOD_D, round=.45), ball("pommel", [0, .668, 0], [.074, .062, .062], WOOD),
            ball("button_seat", [0, .642, 0], [.046, .02, .042], WOOD)]
    bone = [lathe("grip", [[.019, .54], [.022, .555], [.017, .58], [.02, .61], [.022, .635]], BONE),
            grp("finger", [hoop("groove", [0, 0, 0], .026, .008, "#b3a380", h=.006, mode="sub")], at=[0, .57, 0], repeat=lin(1, 3, 1, 0, .022, 0), mode="sub")]
    nail = [ball("button", [0, .702, 0], [.022, .02, .022], BRONZE), box("guard_plate", [0, .548, 0], [.062, .01, .038], BRONZE, round=.2)]
    return ("Gladius standing hilt up in its scabbard: leather-faced sheath with bronze mouth, ribbed locket, band with four suspension rings and a pointed chape with end knob; loose sword of iron blade, wooden guard and ball pommel, grooved bone grip. Mirrored in x.",
            T("sword", "held", {"Leather": M("leather", True), "Bronze": M("bronze"), "Steel_sword": M("iron"), "Wood_sword": M("lumber"), "Bone_sword": M("bone"), "Bronze_sword": M("bronze")},
              ["gladius", "short sword", "scabbard", "weapon"], setting=["battlefield", "arena"],
              parts={"sword": {"layers": ["Steel_sword", "Wood_sword", "Bone_sword", "Bronze_sword"], "joint": "slide", "pivot": [0, .5, 0], "axis": [0, 1, 0]}}),
            [L("Leather", sh, .65), L("Bronze", br, .35, 1), L("Steel_sword", steel, .3, 1), L("Wood_sword", wood, .55), L("Bone_sword", bone, .5), L("Bronze_sword", nail, .35, 1)])

def wreath_laurel():
    cy, Rr = .17, .11
    def pt(a, r=Rr): return [r * math.sin(math.radians(a)), cy - r * math.cos(math.radians(a)), 0]
    gold = [grp("branch", [hoop("ring", [0, cy, 0], Rr + .006, .012, GOLD_D, axis="z", h=.012),
                           box("open", [0, cy + Rr, 0], [.07, .09, .1], GOLD_D, mode="sub"),
                           box("half", [.15, cy, 0], [.3, .4, .1], GOLD_D, mode="intersect")], mirror="x")]
    leaves = []
    for i, a in enumerate((32, 56, 80, 104, 128, 150)):
        for s, side in enumerate((1, -1)):
            # tangent of the branch at angle a, spread outwards or inwards
            base = pt(a)
            lean = a + 90 - (40 if side > 0 else -40)        # degrees from -y towards +x
            d = [math.sin(math.radians(lean)), -math.cos(math.radians(lean))]
            ln = .025 - .002 * (i > 3)
            c = [base[0] + d[0] * ln * .95, base[1] + d[1] * ln * .95, .004 * side]
            roll = math.degrees(math.atan2(-d[0], d[1]))
            leaves.append(grp(f"leaf{i}_{s}", [almond("blade", [0, 0, 0], .0118, ln + .002, .009, GOLD), box("vein", [0, 0, .005], [.0022, ln * 1.5, .003], GOLD_D, mode="sub")], at=R(c), rotate=[0, 0, round(roll, 1)]))
    tip = pt(157)
    leaves.append(grp("leaf_tip", [almond("blade", [0, 0, 0], .01, .024, .009, GOLD)], at=R([tip[0] - .008, tip[1] + .02, 0]), rotate=[0, 0, 22]))
    gold.append(grp("leaves", leaves, mirror="x"))
    gold.append(ball("tie", [0, cy - Rr, 0], [.032, .022, .022], GOLD_D))
    stand = [box("block", [0, .011, 0], [.13, .022, .062], BRONZE, round=.12), box("step", [0, .026, 0], [.104, .012, .044], BRONZE_D, round=.15),
             rod("stem", [0, .028, 0], [0, cy - Rr, 0], .0075, BRONZE),
             grp("feet", [rod("foot", [.028, .03, 0], [0, .052, 0], .006, BRONZE, round=1)], mirror="x")]
    return ("Gilded laurel wreath on a small bronze stand: two branches (one ring, open at the top) each with six pairs of thick pointed leaves and a tip leaf, tied at the foot. One side built, mirrored in x.",
            T("wreath", "surface", {"Gold": M("gold"), "Bronze": M("bronze")}, ["laurel", "crown", "laurels", "trophy", "award"], setting=["palace", "arena"]),
            [L("Gold", gold, .3, 1), L("Bronze", stand, .4, 1)])

FOLDER = {n: "lighting" for n in "lucerna lamp_hanging candelabrum brazier_stand brazier_coal brazier torch_bracket lantern_bronze lamp_pedestal".split()}
FOLDER.update(scrolls_pair="writing", capsa_scrolls="writing", tablet_wax="writing", sundial="town", stele_plain="tombs", columbarium_niche="tombs",
              lararium="religious", gladius="arms", pugio="arms", wreath_laurel="decor")

if __name__ == "__main__":
    nums = ROOT / "_scratch/ro_p3/nums.json"
    nums.parent.mkdir(parents=True, exist_ok=True)
    used = json.loads(nums.read_text()) if nums.exists() else {}
    for name in sys.argv[1:] or FOLDER:
        d = ROOT / "roman/props" / FOLDER[name] / name
        (d / "candidates").mkdir(exist_ok=True)
        if name not in used:
            used[name] = "c%02d" % (max([int(p.stem[1:]) for p in (d / "candidates").glob("c*.json")] + [0]) + 1)
            nums.write_text(json.dumps(used))
        about, tags, layers = globals()[name]()
        (d / "candidates" / f"{used[name]}.json").write_text(json.dumps({"about": about, "tags": tags, "layers": layers}, indent=1), encoding="utf-8")
        print(f"{d.relative_to(ROOT).as_posix()}:{used[name]}", flush=True)
        subprocess.run([sys.executable, str(ROOT / "tools/lib.py"), "build", str(d), used[name]], cwd=ROOT)
