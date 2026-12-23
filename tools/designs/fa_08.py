"""Fantasy batch FA08: lights.  python tools/designs/fa_08.py [id ...]"""
import json, math, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parents[1]))
from sdfkit import *
from fantasy_kit import *
ROOT = pathlib.Path(__file__).parents[2]
BR2, GLASS, PITCH = "#8a6a30", "#f2c46a", "#2e2a27"

def M(s): return L("Metal", s, .4, 1)
def W(s): return L("Wax", s, .6)
def F(s): return L("Flame", s, .5)
def around(n, kids, count, turn=0, at=(0, 0, 0)):
    """count copies of kids about the y axis at `at`; kids point +z, turned by `turn` degrees."""
    return grp(n, [grp(n+"_ring", kids, repeat=rad(count, 0))], at=at, rotate=[0, turn, 0])
def side(n, kids, at=(0, 0, 0)):
    """Draw in x-y (x = out from the wall or axis); it lands in z-y."""
    return grp(n, kids, at=at, rotate=[0, -90, 0])
def loop(n, at, R, ri, t, c, axis="z"):
    return grp(n, [cyl("o", [0, 0, 0], R, t, c, axis=axis, round=.25), cyl("i", [0, 0, 0], ri, t+.05, c, axis=axis, mode="sub")], at=at)

def spline(n, pts, c, **k): return {"name": n, "points": pts, "color": c, "blend": k.pop("blend", 0), **k}

def candelabra():
    steps = [cyl("step_low", [0, .006, 0], .132, .012, BRASS, round=.05), cyl("step_up", [0, .016, 0], .123, .012, BR2, round=.05),
             cyl("bead_low", [0, .112, 0], .037, .012, BR2, round=.1), cyl("bead_high", [0, .29, 0], .027, .011, BR2, round=.1)]
    base = lathe("foot", [0, .05, 0], [[.115, -.05], [.118, -.032], [.095, -.024], [.085, -.008], [.05, .012], [.024, .03], [.018, .05]], BRASS)
    stem = lathe("baluster", [0, .27, 0], [[.018, -.18], [.028, -.155], [.016, -.13], [.042, -.08], [.036, -.045], [.015, .0], [.02, .06], [.032, .075], [.018, .095], [.016, .2]], BRASS)
    pan = lambda n, x, z, y: [lathe(n+"_pan", [x, y, z], [[.012, -.014], [.042, -.002], [.047, .012]], BRASS), cyl(n+"_socket", [x, y+.024, z], .023, .03, BRASS, round=.15), cyl(n+"_lip", [x, y+.039, z], .028, .008, BR2, round=.3)]
    arm = side("arm", [horn("swoop", [.092, .345, 0], .092, .022, .015, 182, 358, .018, BRASS, round=.2), horn("curl", [.046, .262, 0], .027, .013, .009, 85, 262, .016, BRASS),
                       ball("curl_end", [.044, .241, 0], .019, BRASS), cyl("riser", [.175, .365, 0], .009, .06, BRASS)] + pan("arm", .175, 0, .392))
    metal = [*steps, base, stem, cyl("collar", [0, .345, 0], .028, .03, BR2, round=.3), around("Arms", [arm], 4, 22), *pan("mid", 0, 0, .478)]
    wax = [around("Arm_candles", [candle("c", [0, .43, .175], .017, .115)], 4, 22), candle("Mid_candle", [0, .516, 0], .018, .13)]
    fl = [around("Arm_flames", [flame("f", [0, .553, .175], .062)], 4, 22), flame("Mid_flame", [0, .654, 0], .068)]
    return "Mass: turned foot and baluster stem. Repeats: one swooping arm with curl, pan and socket, four times round; a fifth on top.", [M(metal), W(wax), F(fl)]

def candle_cluster():
    spots = [(.0, -.05, .048, .29), (-.095, .012, .046, .17), (.098, -.004, .042, .19), (.014, .075, .045, .11)]
    wax, fl = [], []
    pool = [cyl("pool_core", [0, .008, 0], .12, .016, WAX, round=.5)]
    for i, (x, z, r, h) in enumerate(spots):
        wax.append(candle(f"c{i}", [x, 0, z], r, h))
        pool.append(cyl(f"skirt{i}", [x, .012, z], r*1.35, .024, WAX, round=.7, blend=.02))
        for j, a in enumerate((20+i*47, 190+i*53)):
            u, v = math.cos(math.radians(a)), math.sin(math.radians(a)); top = h*(.97-.1*j); ln = h*(.28+.17*((i+j) % 3))
            wax += [cyl(f"drip{i}_{j}", [x+u*r*.95, top-ln/2, z+v*r*.95], r*.17, ln, WAX, round=1, blend=.006)]
        pool += [cyl(f"lobe{i}", [x*1.75, .007, z*1.75+(.02 if i == 0 else 0)], .032, .014, WAX, round=.8, blend=.022)]
        fl.append(flame(f"f{i}", [x, h+r*.5, z], .085))
    return "Mass: four fat candles of different heights in one blended pool. Cut: sunk melted tops. Added: wax runs, wicks, flames.", [W([grp("Pool", pool)] + wax), F(fl)]

def candlestick_pan():
    dish = grp("Dish", [lathe("bowl", [0, .016, 0], [[.082, -.016], [.102, -.004], [.112, .016]], PEWTER), lathe("hollow", [0, .024, 0], [[.07, -.014], [.09, -.004], [.102, .02]], PEWTER, mode="sub")])
    metal = [dish, loop("Rim", [0, .031, 0], .116, .101, .009, IRON_L, axis="y"),
             lathe("socket", [0, .068, 0], [[.042, -.058], [.038, -.048], [.018, -.034], [.016, -.012], [.028, .0], [.02, .014], [.022, .036], [.033, .044], [.033, .056]], PEWTER),
             loop("Handle", [.138, .056, 0], .040, .026, .022, IRON_L), box("handle_root", [.112, .028, 0], [.03, .016, .026], IRON_L, round=.3), ball("thumb", [.138, .099, 0], [.034, .014, .026], IRON_L)]
    return "Mass: a dished pan. Cut: the hollow. Added: rolled rim, turned socket, ring handle with thumb rest, candle.", [M(metal), W([candle("Candle", [0, .12, 0], .022, .105)]), F([flame("Flame", [0, .236, 0], .07)])]

def lamp_oil():
    foot = lathe("foot", [0, .032, 0], [[.068, -.032], [.07, -.018], [.052, -.01], [.03, .006], [.026, .02], [.04, .032]], BRASS)
    body = lathe("belly", [0, .1, 0], [[.035, -.042], [.078, -.022], [.096, .0], [.082, .02], [.046, .032], [.04, .038]], BRASS)
    spout = grp("Spout", [spline("neck", [[-.045, .094, 0, .036], [-.11, .1, 0, .022], [-.17, .111, 0, .0145], [-.212, .128, 0, .015], [-.228, .14, 0, .017]], BRASS),
                          box("trim", [-.23, .189, 0], [.12, .1, .08], BRASS, mode="sub")], blend=.018)
    handle = [spline("s_grip", [[.06, .126, 0, .016], [.089, .148, 0, .01], [.107, .186, 0, .009], [.132, .213, 0, .0095], [.161, .213, 0, .0105], [.176, .188, 0, .0105],
                                [.168, .154, 0, .0095], [.144, .117, 0, .009], [.114, .095, 0, .009], [.078, .094, 0, .012]], BRASS, blend=.012),
              spline("top_curl", [[.133, .213, 0, .008], [.111, .23, 0, .006], [.092, .219, 0, .0047], [.096, .202, 0, .0045], [.109, .203, 0, .0045]], BRASS, blend=.002),
              spline("low_curl", [[.122, .099, 0, .008], [.141, .084, 0, .006], [.137, .064, 0, .0047], [.119, .062, 0, .0045], [.114, .076, 0, .0045]], BRASS, blend=.002),
              ball("thumb_rest", [.146, .226, 0], [.036, .014, .028], BR2, blend=.005)]
    vessel = grp("Vessel", [body, spout, *handle, cyl("wick_hole", [-.226, .137, 0], .0095, .04, PITCH, mode="sub"), ball("air_hole", [-.045, .133, 0], [.014, .02, .014], PITCH, mode="sub")])
    lid = [cyl("lid_band", [0, .138, 0], .048, .01, BR2, round=.3), lathe("lid", [0, .158, 0], [[.043, -.018], [.036, -.002], [.016, .012], [.008, .018]], BRASS),
           lathe("knob", [0, .194, 0], [[.007, -.02], [.016, -.004], [.009, .008], [0, .022]], BR2)]
    return "Mass: turned foot, squat belly, a low long spout filleted in. Cut: level mouth, wick hole, air hole. Added: lid with knob, one cast S handle with curls and thumb rest.", [M([foot, vessel, *lid, cyl("wick", [-.226, .138, 0], .005, .03, IRON)]), F([flame("Flame", [-.226, .15, 0], .085)])]

def chandelier_ring():
    R, Y = .36, .137                                      # hoop radius, hoop mid height
    hoop = [loop("Hoop", [0, Y, 0], R+.014, R-.014, .1, IRON, axis="y"), loop("Bead_low", [0, Y-.048, 0], R+.022, R-.02, .016, IRON_L, axis="y"), loop("Bead_top", [0, Y+.048, 0], R+.022, R-.02, .016, IRON_L, axis="y")]
    arm = side("arm", [horn("swoop", [R+.072, Y+.005, 0], .09, .026, .019, 180, 358, .022, IRON, round=.2), ball("curl", [R+.052, Y-.064, 0], .034, IRON_L),
                       cyl("riser", [R+.152, Y+.045, 0], .011, .095, IRON), ball("collar", [R+.152, Y+.038, 0], [.034, .022, .034], IRON_L),
                       lathe("pan", [R+.152, Y+.096, 0], [[.014, -.014], [.058, -.002], [.065, .012]], IRON), cyl("socket", [R+.152, Y+.118, 0], .033, .026, IRON_L, round=.15)])
    tail = side("tail", [horn("scroll", [R+.046, Y-.101, 0], .03, .015, .01, 85, 262, .018, IRON), ball("end", [R+.043, Y-.128, 0], .018, IRON_L)])
    stud = around("Studs", [ball("s", [0, Y, R+.014], [.036, .036, .02], IRON_L)], 6, 30)
    k = 5; ln = chain("probe", [0, 0, 0], .72)[1]; a = math.degrees(math.asin(R/ln)); top = Y+.088+ln*math.cos(math.radians(a))
    chains = around("Chains", [grp("lean", [chain("c", [0, 0, 0], .72, link=.11)[0]], at=[0, top, 0], rotate=[-a, 0, 0])], 3)
    crown = [lathe("crown", [0, top+.02, 0], [[.02, -.055], [.055, -.025], [.038, 0], [.06, .025], [.024, .04], [.016, .07]], IRON), loop("ring", [0, top+.13, 0], .055, .033, .022, IRON_L),
             lathe("drop", [0, top-.08, 0], [[0, -.07], [.022, -.03], [.01, .0], [.012, .05]], IRON_L)]
    lugs = around("Lugs", [loop("eye", [0, Y+.072, R], .032, .017, .018, IRON_L, axis="x"), ball("eye_root", [0, Y+.05, R], [.046, .02, .04], IRON_L)], 3)
    wax = [around("Candles", [candle("c", [0, Y+.128, R+.152], .027, .14)], 6)]
    fl = [around("Flames", [flame("f", [0, Y+.128+.154, R+.152], .085)], 6)]
    return "Mass: a flat iron hoop with rolled edges. Repeats: six S arms with pan and candle; three chains to a turned crown and ring.", [M(hoop + [around("Arms", [arm, tail], 6), stud, lugs, chains, *crown]), W(wax), F(fl)]

def lantern_cage():
    H = .1                                                # half width to the post centres
    waisted = [box("post", [H, .2, H], [.028, .33, .028], IRON, round=.1),
               cyl("waist_z", [H, .2, H+.014+1.5-.009], 1.5, .1, IRON, axis="x", mode="sub"), cyl("waist_x", [H+.014+1.5-.009, .2, H], 1.5, .1, IRON, axis="z", mode="sub")]
    posts = around("Posts", [grp("post", waisted), box("foot", [H, .018, H], [.034, .036, .034], IRON_L, round=.2)], 4)
    face = [box("band_mid", [0, .165, H], [2*H, .02, .018], IRON_L), box("band_up", [0, .255, H], [2*H, .02, .018], IRON_L), box("bar", [.033, .2, H-.004], [.013, .33, .012], IRON, mirror="x"),
            *[ball(f"rivet{i}", [x, y, H+.009], .015, IRON_L) for i, (x, y) in enumerate([(.033, .165), (.033, .255), (-.033, .165), (-.033, .255), (H-.006, .165), (H-.006, .255)])],
            box("sill", [0, .048, H], [2*H+.05, .034, .036], IRON, round=.08), box("lintel", [0, .355, H], [2*H+.05, .03, .036], IRON, round=.08)]
    a, b, y0 = .11, .12, .374                             # dome half width, height, springing
    ell = lambda n, sx, sy, d, **k: S("cylinder", n, [0, 0, 0], [2*sx, d, 2*sy], IRON, axis="z", **k)
    dome = grp("Dome", [S("cylinder", "vault_x", [0, y0, 0], [2*b, 2*a, 2*a], IRON, axis="x"), S("cylinder", "vault_z", [0, y0, 0], [2*a, 2*a, 2*b], IRON, axis="z", mode="intersect"),
                        box("upper", [0, y0+.15, 0], [.4, .3, .4], IRON, mode="intersect")])
    rib = grp("rib", [ell("o", a*1.414+.009, b+.008, .018), ell("i", a*1.414-.012, b-.012, .05, mode="sub"), box("quarter", [.2, .15, 0], [.4, .3, .1], IRON_L, mode="intersect")], rotate=[0, -90, 0])
    rib["children"][0]["color"] = IRON_L
    ribs = around("Ribs", [rib, ball("finial", [a-.002, .384, a-.002], .028, IRON_L)], 4, 45, at=(0, y0, 0))
    ribs["children"][0]["children"][1]["at"] = [(a-.004)*1.414*0, .012, (a-.004)*1.414]
    studs_ = around("Dome_studs", [ball("s", [0, y0+.04, a*.945-.002], .022, IRON_L), ball("s2", [0, y0+.078, a*.76-.002], .018, IRON_L)], 4)
    metal = [posts, around("Faces", face, 4), box("floor", [0, .045, 0], [2*H, .018, 2*H], IRON), box("eave", [0, .372, 0], [2*H+.062, .018, 2*H+.062], IRON_L, round=.1), dome, ribs, studs_,
             cyl("boss", [0, y0+b, 0], .036, .016, IRON_L, round=.2), lathe("knob", [0, y0+b+.022, 0], [[.022, -.016], [.028, -.004], [.022, .008], [.008, .017]], IRON),
             loop("Ring", [0, y0+b+.082, 0], .048, .032, .017, IRON_L)]
    return "Mass: square cage, empty, slightly waisted posts. Repeats: one face (riveted bars, bands, rails), post and rib, four times round. Cap: a bell-like cloister dome with corner ribs and a domed knob, ring.", [M(metal)]

def lantern_body(y, hw, hh, paned):
    """Square lantern, base at y, half width hw, window height hh. Returns (iron shapes, glass shapes, top of the finial)."""
    b, t = y+.075, y+.075+hh; c = (b+t)/2
    bars = [box("x1", [0, c, hw], [.013, math.hypot(2*hw, hh), .012], IRON_L, rotate=[0, 0, math.degrees(math.atan2(2*hw, hh))]),
            box("x2", [0, c, hw+.001], [.013, math.hypot(2*hw, hh), .012], IRON_L, rotate=[0, 0, -math.degrees(math.atan2(2*hw, hh))])]
    if paned:
        bars = [box("mullion", [0, c, hw], [.012, hh, .012], IRON_L), box("transom", [0, c+hh*.12, hw], [2*hw, .012, .013], IRON_L),
                grp("head", [box("p", [0, t-.022, hw], [2*hw, .044, .013], IRON_L), cyl("a1", [hw/2, t-.05, hw], hw*.42, .1, IRON_L, axis="z", mode="sub"), cyl("a2", [-hw/2, t-.05, hw], hw*.42, .1, IRON_L, axis="z", mode="sub")])]
    iron = [around("Posts", [box("post", [hw, c, hw], [.026, hh+.02, .026], IRON, round=.1), box("foot", [hw+.006, y+.016, hw+.006], [.036, .032, .036], IRON, round=.2)], 4),
            around("Faces", bars + [box("sill", [0, b-.004, hw], [2*hw+.03, .022, .03], IRON), box("lintel", [0, t+.004, hw], [2*hw+.03, .022, .03], IRON)], 4),
            box("base", [0, y+.045, 0], [2*hw+.06, .034, 2*hw+.06], IRON, round=.08), box("base_lip", [0, y+.064, 0], [2*hw+.04, .012, 2*hw+.04], IRON_L),
            box("eave", [0, t+.022, 0], [2*hw+.07, .018, 2*hw+.07], IRON_L, round=.1), box("cap", [0, t+.075, 0], [2*hw+.05, .092, 2*hw+.05], IRON, cone=.55),
            box("vent", [0, t+.138, 0], [hw*.95, .046, hw*.95], IRON), around("Vent_slots", [box("slot", [0, t+.138, hw*.475], [.016, .028, .03], PITCH, mode="sub")], 4),
            box("vent_cap", [0, t+.178, 0], [hw*1.4, .04, hw*1.4], IRON_L, cone=.6), ball("knob", [0, t+.206, 0], .036, IRON),
            around("Cap_studs", [ball("s", [0, t+.062, hw-.004], .019, IRON_L)], 4)]
    glass = [box("pane", [0, c, 0], [2*hw-.012, hh, 2*hw-.012], GLASS)]
    return iron, glass, t+.222

def lantern_glazed():
    iron, glass, top = lantern_body(0, .095, .23, False)
    return "Mass: square frame on four feet. Repeats: one face with crossed bars, four times. Pitched cap, slotted vent, ring. Warm glass inside.", [M(iron + [loop("Ring", [0, top+.035, 0], .055, .037, .018, IRON_L)]), L("Glass", glass, .1)]

def torch_sconce():
    outline = [box("plate", [0, .30, .012], [.15, .30, .024], IRON), box("point_top", [0, .45, .0119], [.106, .106, .0238], IRON, rotate=[0, 0, 45]), box("point_low", [0, .15, .0119], [.106, .106, .0238], IRON, rotate=[0, 0, 45]),
               *[box(f"ear{i}", [0, y, .0111], [.196, .042, .0222], IRON, round=.15) for i, y in enumerate([.21, .39])],
               *[cyl(f"waist{i}", [x, .30, .012], .09, .1, IRON, axis="z", mode="sub") for i, x in enumerate([.135, -.135])],
               *[cyl(f"nick{i}", [x, y, .012], .022, .1, IRON, axis="z", mode="sub") for i, (x, y) in enumerate([(.083, .435), (-.083, .435), (.083, .165), (-.083, .165)])]]
    plate = [grp("Plate", outline), ball("tip_top", [0, .528, .012], .03, IRON_L), ball("tip_low", [0, .072, .012], .03, IRON_L),
             box("boss", [0, .30, .03], [.06, .11, .018], IRON_L, round=.2), *[ball(f"rivet{i}", [x, y, .026], .022, IRON_L) for i, (x, y) in enumerate([(0, .47), (0, .13), (.077, .39), (-.077, .39), (.077, .21), (-.077, .21)])]]
    lean = 16; z0, y0 = .16, .30                           # torch axis passes through (y0, z0), its top leaning out
    def T(kids): return grp("Torch", kids, at=[0, y0, z0], rotate=[lean, 0, 0])
    iron = plate + [box("arm", [0, .30, .085], [.034, .036, .13], IRON, round=.15), ball("arm_root", [0, .30, .04], [.055, .06, .035], IRON_L),
                    T([loop("clamp", [0, 0, 0], .044, .024, .036, IRON_L, axis="y"), box("lugs", [.053, 0, 0], [.032, .03, .03], IRON_L, round=.15),
                       cyl("bolt", [.055, 0, 0], .007, .052, IRON, axis="z"), S("polygon", "head", [.055, 0, .024], [.022, .01, .022], IRON_L, axis="z", points=6), S("polygon", "nut", [.055, 0, -.024], [.022, .01, .022], IRON_L, axis="z", points=6), lathe("pommel", [0, -.275, 0], [[0, -.035], [.024, -.012], [.015, .006], [.03, .022], [.024, .035]], IRON_L),
                       lathe("cup", [0, .205, 0], [[.03, -.035], [.05, -.012], [.075, .02], [.078, .035]], IRON),
                       around("Staves", [box("stave", [0, .295, .08], [.017, .15, .014], IRON, rotate=[7, 0, 0]), S("cube", "prong", [0, .388, .092], [.022, .05, .018], IRON, cone=.7, rotate=[12, 0, 0])], 8),
                       loop("hoop_mid", [0, .29, 0], .089, .072, .017, IRON_L, axis="y"), loop("hoop_top", [0, .362, 0], .099, .082, .019, IRON_L, axis="y")])]
    wood = [T([lathe("shaft", [0, -.03, 0], [[.019, -.22], [.024, -.05], [.029, .12], [.034, .21]], OAK), lathe("wrap", [0, .14, 0], [[.033, -.025], [.036, .025]], LEATHER_D),
               cyl("fuel", [0, .27, 0], .056, .08, PITCH, round=.3)])]
    fl = [T([flame("Flame", [0, .295, 0], .26)])]
    low = y0 + (-.31)*math.cos(math.radians(lean))
    def up(s): return grp("Sconce", s, at=[0, -min(low, .075), 0])
    return "Mass: pointed back plate and arm. Added: leaning torch through a collar, turned pommel, slatted basket with hoops and prongs, pitch and flame.", [M([up(iron)]), L("Wood", [up(wood)], .8), F([up(fl)])]

def lantern_bracket():
    zl, hw = .50, .085
    iron, glass, top = lantern_body(0, hw, .19, True)
    ring_y = top+.028; armY = ring_y+.135          # eye and link overlap by one wire
    lant = grp("Lantern", iron + [loop("eye", [0, ring_y, 0], .036, .022, .016, IRON_L, axis="x")], at=[0, 0, zl])
    wall = [box("bar", [0, armY-.19, .011], [.07, .55, .022], IRON, round=.05), box("bar_tip", [0, armY+.085, .0109], [.062, .062, .0218], IRON, rotate=[0, 0, 45]), box("bar_tail", [0, armY-.465, .0109], [.062, .062, .0218], IRON, rotate=[0, 0, 45]),
            *[ball(f"rivet{i}", [0, y, .024], .026, IRON_L) for i, y in enumerate([armY+.075, armY-.06, armY-.32, armY-.45])]]
    arm = side("Arm", [box("beam", [.29, armY, 0], [.56, .032, .03], IRON, round=.1), horn("tip_curl", [.565, armY+.038, 0], .052, .024, .014, -95, 80, .03, IRON, round=.2),
                       horn("tip_curl2", [.556, armY+.061, 0], .029, .014, .009, 75, 240, .024, IRON), ball("tip_end", [.546, armY+.043, 0], .022, IRON_L),
                       horn("brace", [.335, armY-.33, 0], .325, .026, .02, 92, 180, .024, IRON, round=.2),
                       horn("scroll_low", [.075, armY-.31, 0], .058, .018, .014, 95, 270, .024, IRON), ball("scroll_low_end", [.075, armY-.361, 0], .028, IRON_L),
                       horn("scroll_up", [.19, armY-.082, 0], .072, .02, .012, -55, 100, .022, IRON), horn("scroll_up2", [.2, armY-.117, 0], .037, .012, .011, 165, 340, .022, IRON), ball("scroll_up_end", [.169, armY-.109, 0], .022, IRON_L),
                       box("collar", [.45, armY, 0], [.035, .048, .046], IRON_L, round=.2), box("collar2", [.04, armY, 0], [.04, .05, .046], IRON_L, round=.2)])
    hook = [loop("hook_ring", [0, armY-.032, zl], .033, .019, .015, IRON, axis="x"), loop("link", [0, armY-.078, zl], .033, .019, .015, IRON_L, axis="z")]
    low = min(0, armY-.51)
    def up(s): return grp("Bracket", s, at=[0, -low, 0])
    return "Mass: wall bar and beam. Added: curled tip, scroll brace, collars, two links. Lantern: one paned face four times, pitched cap and vent.", [M([up(wall + [arm, lant] + hook)]), L("Glass", [up([grp("Panes", glass, at=[0, 0, zl])])], .1)]

ALL = [candelabra, candle_cluster, candlestick_pan, lamp_oil, chandelier_ring, lantern_cage, lantern_glazed, torch_sconce, lantern_bracket]
if __name__ == "__main__":
    for f in ALL:
        if sys.argv[1:] and f.__name__ not in sys.argv[1:]: continue
        d = ROOT/"fantasy/props/lighting"/f.__name__/"candidates"
        about, layers = f()
        n = d/"c02.json"
        n.write_text(json.dumps({"about": about, "layers": layers}, indent=1))
        print(f.__name__, n.stem)
