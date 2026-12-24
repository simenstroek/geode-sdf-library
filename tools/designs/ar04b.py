"""AR04 part 2: round hut, meeting shelter, reed fence; pueblo adobe kit. Loaded by ar04.py."""
import math, random
from ar04 import *
from ar04 import thatch_tiers


def hut_round():
    R0, hw = 1.62, 2.05
    wall = lathe("wall", [0, hw/2, 0], [[R0+.09, -hw/2], [R0+.05, -hw/2+.25], [R0, -.35], [R0-.04, .45], [R0-.07, hw/2]], MUD)
    bumps = [ball(f"b{i}", [(R0-.34)*math.sin(math.radians(a)), y, (R0-.34)*math.cos(math.radians(a))], [.62, .5, .62], MUD, blend=.14)
             for i, (a, y) in enumerate(((70, .7), (130, 1.5), (180, .6), (235, 1.3), (290, .8)))]
    zf = R0
    mud = [wall, *bumps,
           arch("porch", 1.16, 0, 1.14, .50, MUD_L, z=zf-.06), pinnacle("horn", .56, 1.2, 1.80, .11, z=zf-.02, mirror="x", blend=.05),
           cyl("room", [0, 1.1, 0], R0-.3, 2.3, DARK, mode="sub"),
           arch("door", .72, -.2, 1.04, 1.4, DARK, z=R0, mode="sub"),
           box("step", [0, .07, R0+.2], [1.1, .14, .46], MUD_D, round=.45, blend=.05),
           box("below", [0, -1, 0], [8, 2, 8], MUD, mode="sub")]
    def not_door(n, kids, c): return grp(n, [*kids, box("doorway", [0, .9, R0], [1.45, 2.4, 1.2], c, mode="sub")])
    def band(n, y, h, c, t=.025):
        ro = R0-.045*(y/hw)+t
        return not_door(n, [cyl("o", [0, y, 0], ro, h, c), cyl("in", [0, y, 0], R0-.2, h+.1, c, mode="sub")], c)
    def diamonds(n, y, s, c, m, turn, t=.04):
        return grp(n, [box("d", [0, y, R0+t-.04], [s, s, .09], c, rotate=[0, 0, 45])], repeat=rad(m, 0), rotate=[0, turn, 0])
    red = [band("band", 1.33, .56, RED), band("base", .22, .24, RED, .08)]
    black = [band("low", 1.02, .09, BLACK, .045), band("high", 1.66, .09, BLACK, .04)]
    white = [not_door("teeth", [diamonds("d", 1.33, .34, WHITE, 20, 9, .035)], WHITE)]
    black.append(not_door("dots", [diamonds("d", 1.33, .14, BLACK, 20, 9, .05)], BLACK))
    th = thatch_tiers("tier", 2.25, 2.05, 5, 36, y0=1.93)
    th += [lathe("hollow", [0, 1.93, 0], [[1.95, -.14], [1.75, .08], [.9, .72], [0, 1.25]], STRAW_D, mode="sub"),
           lathe("knot", [0, 4.0, 0], [[.26, -.22], [.14, .0], [.11, .07], [.2, .18], [.15, .29], [0, .40]], STRAW_L),
           grp("knot_cuts", [box("v", [0, 4.25, .2], [.035, .24, .12], STRAW_D)], repeat=rad(12, 0), mode="sub")]
    rope = [grp("tie", [cyl("o", [0, 3.92, 0], .24, .09, ROPE, round=.8), cyl("i", [0, 3.92, 0], .12, .4, ROPE, mode="sub")])]
    wood = [grp("rafters", [rod("r", (0, 1.90, 2.3), (0, 2.38, 1.45), .055, PALM, round=.2)], repeat=rad(20, 0), rotate=[0, 9, 0]),
            box("lintel", [0, 1.45, R0+.16], [.98, .12, .18], PALM, round=.3),
            grp("pegs", [cyl("p", [0, 1.79, R0], .05, .26, PALM_L, axis="z", round=.2)], repeat=rad(8, 0), rotate=[0, 22.5, 0])]
    return ("Mass: a tapered round mud wall, hollow, under a high cone of five ragged thatch skirts with a tied knot. Cut: the room and a low arched door in a raised mud porch. Added: a painted band of white diamonds on red between black lines, red plinth, palm lintel, pegs, rafter ends.",
            tags("house", ["hut", "round house", "mud hut", "village house", "rondavel"], "ground", {"Mud": {"material": "mud", "hollow": True}, "Mud_white": PAINT(), "Mud_red": PAINT(), "Mud_black": PAINT(), "Thatch": {"material": "thatch", "hollow": True}, "Wood": "log", "Rope": "rope"}, setting=["home", "farm"]),
            [L("Mud", mud, .97), L("Mud_white", white, .9), L("Mud_red", red, .9), L("Mud_black", black, .9), L("Thatch", th, .98), L("Wood", wood, .85), L("Rope", rope, .95)])


def shelter_togu():
    r = random.Random(5); xs, zs = (-1.6, 0, 1.6), (-1.05, 0, 1.05); W1, W2, CARVE = "#8c5a34", "#a26d42", "#4a2a16"
    stone = [box("floor", [0, .07, 0], [4.3, .14, 3.1], STONE, round=.3),
             grp("floor_joints", [box("j", [0, .14, 0], [.03, .1, 4], STONE_D)], repeat=lin(5, 1, 1, .83, 0, 0), mode="sub"),
             box("floor_joint_z", [0, .14, .53], [5, .1, .03], STONE_D, mode="sub", mirror="z")]
    wood = []
    for i, x in enumerate(xs):
        for j, z in enumerate(zs):
            if x == 0 and z == 0: continue
            c = W1 if (i+j) % 2 else W2; k = f"{i}{j}"
            sh = [cyl("trunk", [0, .78, 0], .17, 1.36, c, round=.12),
                  spl("fork", [(0, 1.30, 0, .13), (.17, 1.48, 0, .09), (.21, 1.70, 0, .075)], c, mirror="x"),
                  box("base_ring", [0, .24, 0], [.40, .12, .40], CARVE, round=.3)]
            if z > 0 or x != 0:
                sh += [ball("head", [0, 1.22, .15], [.17, .22, .13], c), box("brow", [0, 1.25, .215], [.13, .022, .03], CARVE), box("nose", [0, 1.19, .22], [.028, .08, .04], c),
                       box("eye", [.038, 1.225, .22], [.035, .018, .03], CARVE, mode="sub", mirror="x"),
                       box("torso", [0, .92, .155], [.17, .36, .08], c, round=.35), rod("arm", (.11, 1.07, .16), (.055, .83, .21), .032, c, mirror="x", round=.5),
                       box("wrap", [0, .72, .165], [.20, .12, .08], CARVE, round=.25),
                       box("leg", [.052, .52, .155], [.06, .30, .07], c, round=.35, mirror="x"),
                       grp("zig", [box("v", [0, .38, .17], [.065, .065, .06], CARVE, rotate=[0, 0, 45])], repeat=lin(3, 1, 1, .09, 0, 0))]
            face = 180 if z < 0 else (90 if (z == 0 and x > 0) else -90 if z == 0 else 0)
            wood.append(grp(f"post{k}", sh, at=[x, .08, z], rotate=[0, face, 0]))
    wood += [box(f"beam{j}", [0, 1.79, z], [4.1, .15, .22], PALM, round=.3) for j, z in enumerate(zs)]
    wood += [cyl("joist", [x, 1.93, 0], .08, 2.9, PALM_L, axis="z", round=.15) for x in (-1.85, -1.1, -.37, .37, 1.1, 1.85)]
    th = []
    y = 2.0
    for i, (w, d, h, c) in enumerate(((4.5, 3.3, .34, STRAW_D), (4.2, 3.08, .32, STRAW), (4.42, 3.22, .32, STRAW_D), (3.95, 2.85, .30, STRAW))):
        cx, cz = r.uniform(-.09, .09), r.uniform(-.07, .07); p = .17 if i % 2 else .21
        kids = [box("mat", [cx, y+h/2, cz], [w, h, d], c, round=.38),
                *[ball(f"tuft{k}", [cx+r.uniform(-w/2+.4, w/2-.4), y+h/2+r.uniform(-.06, .06), cz+(1 if k % 2 else -1)*(d/2-.14)], [r.uniform(.4, .9), h*.85, .38], c, blend=.07) for k in range(4)],
                box("gx", [cx+(i % 2)*.06, y+h/2, cz+d/2+.02], [.05, h*1.3, .24], PALM_L, mode="sub", repeat=lin(int(w/p), 1, 1, p, 0, 0)),
                box("gxb", [cx-(i % 2)*.05, y+h/2, cz-d/2-.02], [.05, h*1.3, .24], PALM_L, mode="sub", repeat=lin(int(w/p), 1, 1, p, 0, 0)),
                box("gz", [cx+w/2+.02, y+h/2, cz], [.24, h*1.3, .05], PALM_L, mode="sub", repeat=lin(1, 1, int(d/p), 0, 0, p)),
                box("gzb", [cx-w/2-.02, y+h/2, cz], [.24, h*1.3, .05], PALM_L, mode="sub", repeat=lin(1, 1, int(d/p), 0, 0, p))]
        th.append(grp(f"layer{i}", kids)); y += h-.035
    heap = [cyl(f"bundle{k}", [r.uniform(-.14, .14), y+.02+(.05 if k % 3 == 1 else 0)-.02*abs(k-5.5)/3, -1.2+k*.218], .125, r.uniform(3.2, 3.75), (STRAW, STRAW_L, STRAW_D)[k % 3], axis="x", round=.6) for k in range(12)]
    heap += [box("ties", [0, y+.14, 0], [.06, .2, 3.2], PALM_L, mode="seam", blend=.035, repeat=lin(4, 1, 1, .8, 0, 0))]
    th.append(grp("heap", heap))
    th.append(grp("sticks", [rod(f"s{i}", (x, y+.02, z), (x+r.choice([-1, 1])*r.uniform(.6, 1.1), y+.14, z+r.uniform(-.25, .25)), .045, STRAW if i % 2 else STRAW_D, round=.4) for i, (x, z) in enumerate((r.uniform(-.8, .8), r.uniform(-.6, .6)) for _ in range(10))]))
    return ("Mass: a paved floor, eight short forked posts carved with standing figures, beams and joists, and a very thick roof of four layers of millet stalks. Cut: stalk grooves and cut stalk ends alternating by layer. Added: loose stalks on top. The low roof is meant: men sit under it.",
            tags("shelter", ["togu na", "meeting house", "palaver hut", "village shelter", "pavilion"], "ground", {"Stone": "sandstone", "Wood": {"material": "lumber", "finish": ["carved"]}, "Thatch": {"material": "thatch", "hollow": True}}, setting=["town"]),
            [L("Stone", stone, .95), L("Wood", wood, .75), L("Thatch", th, .98)])


def fence_reed():
    r = random.Random(9); W_ = 3.0; z = .055
    R1, R2, R3 = "#c9a861", "#b08b48", "#7a5a30"
    reed = []
    xs = [-1.5+.2*i for i in range(16)]
    for s in (0, 1):
        pts = [(x, 0, z*(1 if (i+s) % 2 else -1), .05) for i, x in enumerate(xs)]
        for k, (y, c) in enumerate(((.20, R1), (.42, R3), (.64, R1), (.86, R2), (1.08, R3), (1.30, R1), (1.52, R2))):
            yy = y+.108*s
            if yy > 1.65: continue
            reed.append(spl(f"row{s}_{k}", [(x, yy, zz, .056) for x, _, zz, rr in pts], c if not (s and c == R3) else R2))
    for i, x in enumerate(xs[:-1]):
        xm = x+.1; top = 1.72+r.uniform(0, .22)
        reed.append(cyl(f"stem{i}", [xm-.1 if i else xm-.07, (top+.06)/2, 0], .036, top-.06, R2 if i % 3 else R1, round=.6))
    wood = [cyl("pole", [x, .98, 0], .085, 1.96, PALM, round=.25) for x in (-1.43, 0, 1.43)]
    wood += [cyl("rail", [0, y, .14], .05, 3.0, PALM_L, axis="x", round=.3) for y in (.34, 1.50)]
    wood += [cyl("rail_b", [0, .92, -.14], .05, 3.0, PALM_L, axis="x", round=.3)]
    rope = []
    for x in (-1.43, 0, 1.43):
        for y, sz in ((.34, 1), (1.50, 1), (.92, -1)):
            rope.append(grp(f"lash{x}{y}", [box("a", [0, 0, 0], [.055, .25, .05], ROPE, rotate=[0, 0, 40], round=.5), box("b", [0, 0, 0], [.055, .25, .05], ROPE, rotate=[0, 0, -40], round=.5),
                                            box("back", [0, 0, -.11*sz], [.20, .11, .16], ROPE, round=.4)], at=[x, y, .19*sz]))
    return ("Mass: a mat of horizontal reed bundles woven in and out of upright stems, hung on three poles with rails. Repeats: rows and stems, in two tones, ragged tops. Added: cross lashings of rope at each pole and rail.",
            tags("fence", ["reed fence", "woven fence", "screen", "mat fence", "enclosure"], "ground", {"Reed": "reed", "Wood": "log", "Rope": "rope"}, setting=["home", "farm"]),
            [L("Reed", reed, .9), L("Wood", wood, .85), L("Rope", rope, .95)])


# ================================================================ PUEBLO
def adobe_body(seed, lump_x=(-.8, .1, .8), y1=2.1):
    """Shared body of both pueblo walls: same section at the ends."""
    return [box("body", [0, 1.28, 0], [3.3, 2.96, .50], AD, round=.02),
            cyl("shoulder", [0, 2.76, 0], .25, 3.3, AD, axis="x"),
            box("plinth", [0, .17, 0], [3.3, .34, .58], AD_D, round=.45, blend=.10),
            *lumps("lump", seed, lump_x, .8, y1, .25, AD, (.95, .7), .03, .16)]


def vigas(n, xs, y, z0, z1, r=.095, c=LOG):
    kids = []
    for i, x in enumerate(xs):
        yy = y+(.018 if i % 2 else -.014); a = z0-(.03 if i % 3 == 0 else 0); b = z1+(.05 if i % 2 else -.01)
        kids += [cyl(f"log{i}", [x, yy, (a+b)/2], r-(.008 if i % 2 else 0), b-a, c, axis="z", round=.1),
                 cyl(f"ringa{i}", [x, yy, b], r*.62, .03, LOG_L, axis="z"), cyl(f"core{i}", [x, yy, b], r*.22, .045, LOG_D, axis="z")]
    return grp(n, kids)


def wall_adobe():
    mud = adobe_body(12)+[ball("dip_a", [-.55, 3.07, 0], [.9, .24, 1], AD, mode="sub", blend=.09), ball("dip_b", [.75, 3.06, 0], [.6, .18, 1], AD, mode="sub", blend=.08),
                          ball("swell", [.15, 2.88, 0], [.7, .24, .52], AD, blend=.1),
                          grp("crack", [spl("c", [(-.9, 1.75, .285, .012), (-.82, 1.45, .285, .012), (-.9, 1.2, .285, .012), (-.84, .95, .285, .012)], AD_D)], mode="sub"),
                          ends(AD)]
    wood = [vigas("vigas", [-1.2, -.6, 0, .6, 1.2], 2.36, -.36, .52)]
    return ("Mass: a tan adobe wall .5 thick with a soft rounded top and a thicker plinth. Unevenness: broad swells on both faces, two dips in the crest, a crack. Repeats: one row of five peeled log vigas, longer on the front. Ends flat and square at x +-1.5.",
            tags("wall", ["adobe wall", "pueblo wall", "mud brick wall", "desert wall", "southwest wall"], "ground", {"Adobe": "adobe", "Wood": "log"}, sockets=walls2(), setting=["home", "town"]),
            [L("Adobe", mud, .97), L("Wood", wood, .8)])


def wall_adobe_window():
    nx, ny = -.35, 1.15
    def patch(n, x, y, w, h, s=1):
        return [grp(f"{n}hole", [ball("a", [x-w*.14, y+h*.08, s*.34], [w*.7, h*.8, .2], AD_D), ball("b", [x+w*.18, y-h*.1, s*.34], [w*.66, h*.7, .2], AD_D), ball("c", [x+w*.08, y+h*.2, s*.34], [w*.4, h*.55, .2], AD_D)], mode="sub", blend=.012)]
    mud = adobe_body(21, (.95,), 1.8)
    mud += [ball("dip", [.35, 3.07, 0], [1.1, .22, 1], AD, mode="sub", blend=.09),
            grp("niche", [box("b", [nx, ny+.42, .30], [.86, .84, .60], AD_HOLE, round=.08), cyl("h", [nx, ny+.80, .30], .43, .60, AD_HOLE, axis="z")], mode="sub", blend=.03),
            *patch("p1", .78, .92, .92, .66), *patch("p2", -1.05, 2.15, .46, .34), *patch("p3", .2, 1.55, .80, .60, -1),
            ends(AD)]
    bricks = []
    for n, (x, y, rows, s) in enumerate(((.78, .92, 4, 1), (-1.05, 2.15, 2, 1), (.2, 1.55, 4, -1))):
        for i in range(rows):
            yy = y+(i-(rows-1)/2)*.12; m = 3 if rows > 2 else 2
            for j in range(m):
                xx = x+(j-(m-1)/2)*.22+(.055 if i % 2 else -.055)
                if rows > 2 and ((xx-x)/.38)**2+((yy-y)/.27)**2 > 1.05: continue
                if rows == 2 and abs(xx-x) > .13: continue
                bricks.append(box(f"br{n}{i}{j}", [xx, yy, s*.215], [.20, .10, .08], "#a87c52" if (i+j) % 2 else "#98704a", round=.2))
    r = random.Random(2)
    straw = [box(f"fleck{i}", [x, y, z-.004], [.075, .022, .03], "#d9bd86", rotate=[0, 0, r.uniform(-70, 70)]) for i, (x, y, z) in enumerate(
        (r.choice([r.uniform(-1.3, -.9), r.uniform(.3, 1.3)]), r.uniform(.5, 2.1), .254) for _ in range(22)) if not (.35 < x < 1.25 and .6 < y < 1.25) and not (x < -.8 and y > 1.95)]
    wood = [box("shelf", [nx, ny+.50, .10], [1.0, .08, .38], LOG_L, round=.2), box("sill", [nx, ny-.01, .17], [1.04, .09, .34], LOG, round=.3),
            vigas("vigas", [-1.2, -.6, 0, .6, 1.2], 2.36, -.36, .52)]
    def jar(n, x, y, s, c):
        return grp(n, [lathe("pot", [0, .13*s, 0], [[.06*s, -.13*s], [.12*s, -.08*s], [.14*s, 0], [.10*s, .07*s], [.06*s, .10*s], [.085*s, .15*s]], c), cyl("m", [0, .28*s, 0], .055*s, .1*s, AD_HOLE, mode="sub"),
                       cyl("band", [0, .14*s, 0], .143*s, .035*s, "#2b2b2b")], at=[x, y, .10])
    pots = [jar("j1", nx-.22, ny+.03, 1.3, "#a95f3c"), jar("j2", nx+.2, ny+.03, 1.0, "#d8c7a0"), jar("j3", nx+.04, ny+.53, 1.05, "#a95f3c")]
    return ("Mass: the kit's adobe wall. Cut: a deep arched niche on the front, three patches where plaster has fallen off, showing adobe bricks. Added: sill, wooden shelf, painted jars, straw flecks in the plaster, the row of vigas. Ends flat at x +-1.5.",
            tags("wall", ["niche wall", "adobe wall", "pueblo wall", "wall with shelf", "alcove"], "ground", {"Adobe": "adobe", "Adobe_brick": "adobe", "Straw": "straw", "Wood": "log", "Terracotta": {"material": "terracotta", "finish": ["painted"], "hollow": True}}, sockets=walls2(), setting=["home"]),
            [L("Adobe", mud, .97), L("Adobe_brick", bricks, .95), L("Straw", straw, .9), L("Wood", wood, .8), L("Terracotta", pots, .7)])


def post_corner_adobe():
    mud = [box("foot", [0, .20, 0], [1.08, .40, 1.08], AD_D, round=.55),
           box("shaft", [0, 1.45, 0], [.94, 2.8, .94], AD, round=.42, cone=.20, blend=.12),
           box("shoulder", [0, 2.78, 0], [.84, .42, .84], AD, round=.65, blend=.08),
           ball("crown", [0, 3.02, 0], [.56, .34, .56], AD, blend=.10),
           ball("swell_x", [.32, 1.0, 0], [.34, .8, .66], AD, blend=.14, mirror="x"), ball("swell_z", [0, 1.7, .29], [.62, .8, .34], AD, blend=.14, mirror="z"),
           box("floor", [0, -1, 0], [4, 2, 4], AD, mode="sub")]
    wood = [cyl("vx", [0, 2.36, .12], .085, 1.06, LOG, axis="x", round=.1), cyl("vz", [-.12, 2.19, 0], .085, 1.06, LOG, axis="z", round=.1),
            cyl("vx_ring", [0, 2.36, .12], .05, 1.085, LOG_L, axis="x"), cyl("vz_ring", [-.12, 2.19, 0], .05, 1.085, LOG_L, axis="z")]
    return ("Mass: a battered, strongly rounded adobe buttress on a swollen foot with soft round shoulders and a low domed crown. Unevenness: swells on the faces. Added: two crossing log ends.",
            tags("post", ["corner post", "buttress", "adobe pillar", "pueblo corner", "mud post"], "ground", {"Adobe": "adobe", "Wood": "log"}, sockets=POST, setting=["home", "town"]),
            [L("Adobe", mud, .97), L("Wood", wood, .8)])


def door_t_shaped():
    sw, bw, ym, yt = .66, 1.14, 1.22, 2.0
    def tee(n, g, y0, d, c, **k): return grp(n, [box("stem", [0, (y0+ym+.02)/2, 0], [sw+2*g, ym+.02-y0, d], c), box("bar", [0, (ym-g+yt+g)/2, 0], [bw+2*g, yt-ym+2*g, d], c)], **k)
    mud = [box("panel", [0, 1.17, 0], [1.56, 2.34, .58], AD, round=.10),
           cyl("top", [0, 2.28, 0], .2, 1.40, AD, axis="x", round=.7, blend=.12),
           box("plinth", [0, .15, 0], [1.66, .30, .60], AD_D, round=.45, blend=.08),
           tee("hole", .09, -.3, 1.2, AD_HOLE, mode="sub"),
           box("floor", [0, -1, 0], [4, 2, 4], AD, mode="sub")]
    r = random.Random(3); stone = []
    def block(n, x, y, w, h): stone.append(box(n, [x+r.uniform(-.008, .008), y, 0], [w-.018, h-.018, .64+r.uniform(-.02, .03)], r.choice([STONE, STONE_D, "#b7a890"]), round=.28))
    y = .0
    for i, h in enumerate((.32, .27, .34, .29)):
        for s in (-1, 1): block(f"j{i}{s}", s*(sw/2+.075), y+h/2, .17 if i % 2 else .20, h)
        y += h
    for s in (-1, 1):
        block(f"sh{s}", s*(sw/2+.20), ym-.065, .34, .14)
        for i, (h, yy) in enumerate(((.26, ym), (.30, ym+.26), (.22, ym+.56))): block(f"u{i}{s}", s*(bw/2+.075), yy+h/2, .19 if i % 2 else .16, h)
    wood = [box("lintel", [0, yt+.13, 0], [1.52, .15, .60], LOG, round=.3),
            box("lintel2", [0, yt+.015, .0], [1.36, .10, .56], LOG_L, round=.3),
            box("threshold", [0, .045, 0], [.90, .09, .62], STONE_D, round=.3)]
    wood.pop()
    stone.append(box("threshold", [0, .045, 0], [.92, .09, .64], STONE_D, round=.3))
    wood.append(cyl("rod", [0, 1.86, .06], .032, 1.20, LOG_D, axis="x", round=.2))
    HIDE, HIDE_D = "#a5764a", "#6f4a2c"
    hx = -.36
    hide = [spl("gather", [(-.12, 1.83, .07, .12), (hx-.04, 1.46, .07, .10), (hx+.02, 1.15, .07, .065), (hx-.06, .72, .07, .13), (hx-.05, .22, .07, .11)], HIDE),
            box("head", [-.30, 1.80, .06], [.56, .22, .11], HIDE, round=.6, blend=.06),
            spl("fold", [(-.22, 1.80, .14, .045), (hx+.06, 1.45, .15, .04), (hx+.04, 1.15, .13, .032), (hx+.01, .65, .18, .045), (hx+.04, .14, .16, .04)], HIDE, .02),
            spl("fold2", [(-.45, 1.80, .14, .045), (hx-.10, 1.40, .14, .04), (hx-.04, 1.15, .13, .03), (hx-.13, .60, .17, .048), (hx-.14, .16, .15, .04)], HIDE, .02),
            grp("tie", [cyl("o", [hx+.02, 1.15, .08], .08, .07, HIDE_D, round=.6)]),
            spl("tie_end", [(hx+.02, 1.15, .15, .018), (hx+.07, .98, .17, .018), (hx+.06, .86, .17, .022)], HIDE_D),
            grp("loops", [cyl("o", [0, 0, 0], .06, .06, HIDE_D, axis="x", round=.4), cyl("i", [0, 0, 0], .030, .2, HIDE_D, axis="x", mode="sub")], at=[-.26, 1.86, .06], repeat=lin(3, 1, 1, .22, 0, 0))]
    return ("Mass: an adobe jamb panel with a rounded head and plinth. Cut: the T opening, wide at the top. Added: separate stone blocks edging the T, two timber lintels, a threshold, a hide curtain on a rod, gathered and tied to the left.",
            tags("door", ["t door", "doorway", "pueblo door", "keyhole door", "adobe doorway"], "opening", {"Adobe": "adobe", "Stone": "sandstone", "Wood": "log", "Leather": "leather"}, cut={"shape": "rect", "at": [0, 0, 0], "size": [1.36, 2.16]}, setting=["home"]),
            [L("Adobe", mud, .97), L("Stone", stone, .9), L("Wood", wood, .8), L("Leather", hide, .85)])


def window_adobe():
    mud = [box("panel", [0, .50, 0], [1.08, .98, .62], AD, round=.22),
           ball("swell", [.28, .84, 0], [.52, .30, .54], AD, blend=.12), ball("swell2", [-.34, .25, 0], [.40, .42, .56], AD, blend=.12),
           box("hole", [0, .48, 0], [.54, .52, 1.4], AD_HOLE, mode="sub", round=.10, blend=.02),
           box("splay", [0, .48, .38], [.70, .66, .20], AD_D, mode="sub", round=.3, blend=.05),
           box("splay_b", [0, .48, -.38], [.70, .66, .20], AD_D, mode="sub", round=.3, blend=.05)]
    wood = [box("lintel", [.02, .80, 0], [.94, .12, .70], LOG, round=.3),
            cyl("sill", [-.01, .19, 0], .058, .82, LOG_L, axis="x", round=.2),
            cyl("sill_b", [0, .19, .22], .058, .78, LOG, axis="x", round=.2), cyl("sill_c", [0, .19, -.22], .058, .78, LOG, axis="x", round=.2),
            cyl("bar", [.095, .49, 0], .032, .62, LOG_L, mirror="x", round=.2), cyl("rail", [0, .47, .02], .027, .62, LOG_D, axis="x", round=.2),
            grp("peg", [cyl("p", [0, 0, 0], .028, .66, LOG_D, axis="z", round=.3)], at=[.34, .80, 0], mirror="x")]
    return ("Mass: a small thick rounded adobe surround. Cut: a deep square opening with splayed reveals on both faces. Added: a protruding timber lintel with pegs, three sill sticks, two wooden bars and a rail.",
            tags("window", ["small window", "adobe window", "barred window", "pueblo window"], "opening", {"Adobe": "adobe", "Wood": "log"}, cut={"shape": "rect", "at": [0, .14, 0], "size": [.72, .68]}, setting=["home"]),
            [L("Adobe", mud, .97), L("Wood", wood, .8)])


def roof_vigas():
    hx, hz = .72, .55
    mud = [box("deck", [0, .34, 0], [2.9, .14, 2.8], AD_D, round=.2),
           box("wall", [0, .58, 0], [2.96, .42, 2.86], AD, round=.5, blend=.05),
           box("sunk", [0, .92, 0], [2.42, 1.0, 2.32], AD_D, round=.2, mode="sub", blend=.05),
           *[ball(f"k{x}{z}", [x*1.28, .70, z*1.23], [.54, .42, .54], AD, blend=.16) for x in (-1, 1) for z in (-1, 1)],
           ball("dip", [-.3, .86, 1.3], [1.0, .24, .6], AD, mode="sub", blend=.08), ball("dip_b", [1.38, .84, .1], [.6, .22, .9], AD, mode="sub", blend=.08),
           box("hatch", [hx, .35, hz], [.78, .7, .78], AD_HOLE, mode="sub", round=.06),
           box("scupper", [-.7, .52, 1.4], [.24, .18, .6], AD_HOLE, mode="sub")]
    frame = [grp("frame", [box("o", [0, 0, 0], [.98, .11, .98], LOG_L, round=.15), box("i", [0, 0, 0], [.78, .4, .78], LOG_D, mode="sub")], at=[hx, .45, hz])]
    wood = [vigas("vigas", [-1.2, -.6, 0, .6, 1.2], .19, -1.66, 1.70, .105), *frame]
    lat = [grp("lat", [rod("s", (-1.05, .30, -.9), (1.05, .30, .9), .04, "#b98d5a", round=.2)], at=[x, 0, 0]) for x in ()]
    for i in range(9):
        z = -1.2+i*.3
        lat.append(rod(f"a{i}", (-1.62 if i % 2 else -1.54, .29, z-.14), (0, .29, z+.14), .042, "#b98d5a" if i % 2 else "#a07a48", round=.2))
        lat.append(rod(f"b{i}", (0, .29, z+.14), (1.60 if i % 3 else 1.52, .29, z-.14), .042, "#a07a48" if i % 2 else "#b98d5a", round=.2))
    clay = [grp("spout", [box("pipe", [0, 0, 0], [.22, .15, .74], LOG, round=.25), box("trough", [0, .07, .06], [.11, .12, .8], LOG_D, mode="sub")], at=[-.7, .47, 1.60], rotate=[8, 0, 0])]
    return ("Mass: a mud deck with a low rounded parapet and swollen corners. Cut: the sunk roof, a square hatch that shows the sticks, a scupper, dips in the parapet. Added: five log vigas out front and back, herringbone latillas across them showing at the sides, a hatch frame, a wooden water spout.",
            tags("roof", ["flat roof", "viga roof", "adobe roof", "pueblo roof", "terrace roof"], "roof", {"Adobe": "adobe", "Wood": "log", "Wood_latilla": "lumber", "Wood_spout": "lumber"},
                 sockets={"spout": {"for": "water", "at": [-.7, .40, 1.98], "dir": [0, 0, 1], "size": .11}}, setting=["home", "town"]),
            [L("Adobe", mud, .97), L("Wood", wood, .8), L("Wood_latilla", lat, .85), L("Wood_spout", clay, .8)])
