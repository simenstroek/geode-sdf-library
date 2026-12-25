"""REDO09: everyday and food redo (drum kit ... icicles).
Usage: python tools/designs/redo09.py <type>[:cNN] ...   (writes candidates/cNN.json)"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from redo04 import plane, poly, rrect, rod, spl, r4, P, sn, cs

DIRS = {"drum_kit": "everyday/props/instruments/drum_kit", "circus_tent": "everyday/architecture/buildings/circus_tent",
        "suitcase": "everyday/props/containers/suitcase", "chair": "everyday/props/furniture/chair", "flashlight": "everyday/props/lighting/flashlight",
        "star": "everyday/props/decor/star", "coffee_mug": "food/props/food/coffee_mug", "newspaper": "everyday/props/household/newspaper",
        "pumpkin": "food/props/food/pumpkin", "lemon": "food/props/food/lemon", "planet": "everyday/props/nature/planet", "icicles": "everyday/props/nature/icicles"}
FUN = {}
def design(t, c):
    def f(fn): FUN.setdefault(t, {})[c] = fn; return fn
    return f
def old(t):
    """The present tags: what the game depends on."""
    return json.loads((ROOT / DIRS[t] / "meta.json").read_text(encoding="utf-8"))["tags"]
def aim(a, b):
    """Rotation that turns local +Y onto the direction a -> b, and the length."""
    d = [q-p for p, q in zip(a, b)]; l = math.sqrt(sum(q*q for q in d)); x, y, z = (q/l for q in d)
    return [r4(math.degrees(math.asin(max(-1, min(1, z))))), 0, r4(math.degrees(math.atan2(-x, y)))], l
def turned(n, a, b, prof, c, **k):
    """A lathed spindle from a to b. prof: [(fraction along, radius)]."""
    rot, l = aim(a, b)
    return grp(n, [lathe("turn", [0, 0, 0], [[r4(r), r4((f-.5)*l)] for f, r in prof], c)], at=P(*[(p+q)/2 for p, q in zip(a, b)]), rotate=rot, **k)
def ring(n, ro, ri, h, c, at=(0, 0, 0), rd=.2, **k):
    """Flat ring (axis y) of height h."""
    return grp(n, [cyl("o", [0, 0, 0], r4(ro), r4(h), c, round=rd), cyl("i", [0, 0, 0], r4(ri), r4(h*3), c, mode="sub")], at=P(*at), **k)

# =================================================================== DRUM KIT
@design("drum_kit", "c02")
def drum_kit():
    SH, SH_L, CH, CH_D, BR, BR_D, SKIN, SKIN_D, BLK = "#27406e", "#35548c", "#c9ced6", "#7d848f", "#d5a53f", "#a87c28", "#eeeae0", "#cfc9bc", "#2a2c31"
    wood, skin, steel, brass = [], [], [], []

    def drum(n, c, rot, R, D, lugs, heads=("top", "bot"), phase=0.5):
        """A drum along local +Y, centred on c: shell, two chrome hoops, heads, lugs and tension rods."""
        w = [cyl("shell", [0, 0, 0], R, D, SH), cyl("vent_line", [0, 0, 0], R+.01, .008, SH_L, mode="seam", blend=.003)]
        k = []; s = []
        for sgn, nm in ((1, "top"), (-1, "bot")):
            y = sgn*D/2
            s.append(ring(f"hoop_{nm}", R+.016, R-.008, .022, CH, at=(0, y+sgn*.004, 0), rd=.35))
            s.append(ring(f"hoop_line_{nm}", R+.02, R+.009, .006, CH_D, at=(0, y+sgn*.004, 0), mode="sub"))
            if nm in heads:
                k.append(cyl(f"head_{nm}", [0, y+sgn*.001, 0], R-.006, .012, SKIN, round=.25))
                k.append(ring(f"collar_{nm}", R-.03, R-.042, .006, SKIN_D, at=(0, y+sgn*.008, 0), mode="seam", blend=.0025))
        ll = min(.075, D*.26)
        one = []
        for sgn in (1, -1):
            y0 = sgn*(D/2-.035-ll/2)
            one.append(rod(f"lug{sgn}", (0, y0-ll/2, .007), (0, y0+ll/2, .007), .013, CH, .8))
            one.append(ball(f"nut{sgn}", P(0, sgn*(D/2+.018), .014), [.018, .016, .018], CH))
        one.append(rod("rod", (0, -D/2-.014, .014), (0, D/2+.014, .014), .0055, CH_D, .3))
        s.append(grp("lugs", [grp("lug", one, at=[0, 0, R])] if False else one, repeat=rad(lugs, R)) if not phase else grp("lugs_turned", [grp("lugs", one, repeat=rad(lugs, R))], rotate=[0, r4(360*phase/lugs), 0]))
        for lst, src, nm in ((wood, w, "shell"), (skin, k, "heads"), (steel, s, "hardware")):
            lst.append(grp(f"{n}_{nm}", src, at=P(*c), rotate=list(rot)))

    def foot(n, p): steel.append(ball(n, P(p[0], .016, p[2]), [.052, .034, .052], BLK))
    def tripod(n, x, z, hub, feet):
        for i, (fx, fz) in enumerate(feet):
            f = (fx, .016, fz)
            steel.append(rod(f"{n}_leg{i}", (x, hub, z), f, .0135, CH, .9))
            steel.append(rod(f"{n}_brace{i}", (x, hub*.34, z), (x+(fx-x)*.66, hub*.34, z+(fz-z)*.66), .0095, CH_D, .9))
            foot(f"{n}_foot{i}", f)
        steel.extend([cyl(f"{n}_hub", [x, hub, z], .026, .05, CH_D, round=.3), cyl(f"{n}_hub_low", [x, hub*.34, z], .023, .036, CH_D, round=.3),
                      rod(f"{n}_post", (x, hub*.3, z), (x, hub+.05, z), .017, CH, .2)])
    def mast(n, x, z, y0, y1):
        mid = y0+(y1-y0)*.55
        steel.extend([rod(f"{n}_tube_a", (x, y0, z), (x, mid, z), .0155, CH, .2), rod(f"{n}_tube_b", (x, mid-.02, z), (x, y1, z), .0115, CH, .2),
                      cyl(f"{n}_clamp", [x, mid, z], .024, .042, CH_D, round=.3), ball(f"{n}_wing", P(x+.032, mid, z), [.038, .018, .026], CH)])
    def cymbal(n, c, R, rot, under=False):
        t = .017
        prof = [[R*.985, 0], [R, .006], [R*.96, t], [R*.6, .030], [R*.27, .042], [R*.21, .052], [R*.15, .068], [R*.06, .076], [0, .078]]
        hollow = [[R*.93, -.012], [R*.91, 0], [R*.58, .0135], [R*.26, .027], [R*.16, .048], [0, .058]]
        if under: prof = [[r, -y] for r, y in prof[::-1]]; hollow = [[r, -y] for r, y in hollow[::-1]]
        k = [lathe("plate", [0, 0, 0], [[r4(a), r4(b)] for a, b in prof], BR), lathe("underside", [0, 0, 0], [[r4(a), r4(b)] for a, b in hollow], BR_D, mode="sub")]
        k += [ring(f"groove{i}", R*f, R*f-.006, .2, BR_D, mode="seam", blend=.0022) for i, f in enumerate((.88, .76, .64, .5, .38))]
        brass.append(grp(n, k, at=P(*c), rotate=list(rot)))

    # bass drum, lying along z, front head toward +Z
    BR_, BD, BC = .285, .40, (0, .315, .02)
    drum("bass", BC, (90, 0, 0), BR_, BD, 8)
    for i in range(10):          # claws over the hoops
        a = 18+36*i; x, y = BR_*sn(a), BR_*cs(a)
        for sgn in (1, -1):
            steel.append(grp(f"claw{i}{sgn}", [box("jaw", [0, 0, 0], [.03, .04, .026], CH, round=.4)], at=P(x*1.055, .315+y*1.055, .02+sgn*(BD/2+.008)), rotate=[0, 0, -a]))
    skin.append(grp("port", [ring("rim", .068, .052, .010, BLK, rd=.3), cyl("dark", [0, -.002, 0], .054, .006, "#1a1b1f")], at=[.095, .22, .02+BD/2+.009], rotate=[90, 0, 0]))
    for s in (1, -1):            # spurs
        a, b = (s*(BR_-.005), .25, .14), (s*.43, .02, .31)
        steel.extend([cyl(f"spur_mount{s}", [s*(BR_+.004), .25, .14], .036, .03, CH_D, axis="x", round=.3), rod(f"spur{s}", a, b, .015, CH, .9)])
        foot(f"spur_foot{s}", b)
    # two rack toms on a post from the bass drum
    steel.extend([box("mount_base", [0, .605, .02], [.11, .04, .09], CH_D, round=.3), rod("tom_post", (0, .6, .02), (0, .79, .02), .019, CH, .2)])
    for s, R, D in ((1, .140, .19), (-1, .158, .21)):
        c = (s*.185, .775, .015)
        drum(f"tom{s}", c, (-20, 0, -s*7), R, D, 6, phase=0)
        steel.extend([rod(f"tom_arm{s}", (0, .755, .02), (s*.06, .765, .015), .015, CH, .9), box(f"tom_bracket{s}", [s*(.185-R+.005), .767, .015], [.034, .07, .05], CH_D, round=.35)])
    # floor tom on three legs, on the drummer's right
    FC, FR, FD = (-.575, .425, -.21), .205, .38
    drum("floor", FC, (0, 0, 0), FR, FD, 8, phase=.25)
    for i, a in enumerate((60, 180, 300)):
        x, z = sn(a), cs(a); top = (FC[0]+x*(FR+.035), .53, FC[2]+z*(FR+.035)); bot = (FC[0]+x*(FR+.085), .016, FC[2]+z*(FR+.085))
        steel.extend([rod(f"floor_leg{i}", top, bot, .0135, CH, .9), box(f"floor_clamp{i}", [FC[0]+x*(FR+.016), .49, FC[2]+z*(FR+.016)], [.05, .055, .05], CH_D, round=.35, rotate=[0, a, 0])])
        foot(f"floor_foot{i}", bot)
    # snare on its basket stand
    SC, SR = (.40, .595, -.27), .178
    drum("snare", SC, (-6, 0, 0), SR, .135, 8, phase=.25)
    tripod("snare_stand", SC[0], SC[2], .27, [(.66, -.37), (.21, -.15), (.29, -.47)])
    steel.append(rod("snare_post", (SC[0], .3, SC[2]), (SC[0], .46, SC[2]), .0155, CH, .2))
    steel.append(cyl("basket_hub", [SC[0], .455, SC[2]], .032, .04, CH_D, round=.3))
    for i, a in enumerate((0, 120, 240)):
        e = (SC[0]+sn(a)*SR*1.06, .53, SC[2]+cs(a)*SR*1.06)
        steel.extend([rod(f"basket_arm{i}", (SC[0], .46, SC[2]), e, .012, CH, .9), rod(f"basket_tip{i}", e, (e[0], .575, e[2]), .012, BLK, .9)])
    # hi-hat, on the drummer's left
    hx, hz = .73, -.16
    tripod("hat", hx, hz, .32, [(.62, -.01), (.91, -.07), (.66, -.37)]); mast("hat", hx, hz, .3, .86)
    steel.append(rod("hat_pull", (hx, .83, hz), (hx, 1.03, hz), .0075, CH_D, .5))
    cymbal("hat_low", (hx, .895, hz), .178, (0, 0, 0), under=True); cymbal("hat_top", (hx, .915, hz), .178, (0, 0, 0))
    steel.extend([cyl("hat_seat", [hx, .83, hz], .034, .022, CH_D, round=.3), cyl("hat_clutch", [hx, 1.0, hz], .022, .03, CH_D, round=.3), ball("hat_cap", P(hx, 1.035, hz), [.028, .028, .028], CH)])
    steel.extend([box("hat_board", [hx-.02, .045, hz-.19], [.09, .02, .24], CH_D, round=.4, rotate=[-10, 0, 0]),
                  box("hat_heel", [hx-.02, .016, hz-.30], [.10, .032, .05], BLK, round=.3), rod("hat_link", (hx-.02, .06, hz-.08), (hx, .2, hz), .009, CH, .5)])
    # crash and ride on boom stands
    for n, x, z, top, tip, R, rot, feet in (("crash", .50, .14, 1.04, (.36, 1.17, .02), .215, (-14, 0, 12), [(.43, .31), (.72, .24), (.62, -.01)]),
                                            ("ride", -.68, .08, .93, (-.50, 1.01, -.02), .255, (-13, 0, -11), [(-.43, .31), (-.90, .21), (-.826, -.065)])):
        tripod(n, x, z, .34, feet); mast(n, x, z, .32, top)
        steel.extend([rod(f"{n}_boom", (x+(x-tip[0])*.35, top-(tip[1]-top)*.35, z+(z-tip[2])*.35), tip, .0115, CH, .9),
                      ball(f"{n}_joint", P(x, top, z), [.052, .052, .052], CH_D),
                      cyl(f"{n}_weight", P(x+(x-tip[0])*.35, top-(tip[1]-top)*.35, z+(z-tip[2])*.35), .024, .05, CH_D, round=.4),
                      rod(f"{n}_neck", tip, (tip[0], tip[1]+.035, tip[2]), .012, CH, .5)])
        c = (tip[0], tip[1]+.012, tip[2])
        cymbal(f"{n}_cymbal", c, R, rot)
        steel.append(grp(f"{n}_nut", [cyl("felt", [0, .083, 0], .024, .014, BLK, round=.4), ball("wing", [0, .098, 0], [.042, .02, .022], CH), cyl("pin", [0, .045, 0], .0085, .1, CH_D)], at=P(*c), rotate=list(rot)))
    # bass pedal behind, its beater against the batter head
    pz = .02-BD/2
    steel.extend([box("pedal_base", [0, .012, pz-.17], [.13, .024, .30], CH_D, round=.3),
                  box("pedal_board", [0, .06, pz-.19], [.10, .022, .27], CH, round=.4, rotate=[-13, 0, 0]),
                  box("pedal_heel", [0, .022, pz-.33], [.11, .042, .05], BLK, round=.3),
                  grp("posts", [box("post", [.065, .11, pz-.05], [.022, .2, .04], CH_D, round=.3)], mirror="x"),
                  rod("pedal_axle", (-.08, .2, pz-.05), (.08, .2, pz-.05), .012, CH, .3),
                  cyl("cam", [0, .2, pz-.05], .038, .03, CH_D, axis="x", round=.25), rod("chain", (0, .085, pz-.075), (0, .19, pz-.082), .009, BLK, .3),
                  rod("beater_rod", (0, .2, pz-.045), (0, .315, pz-.05), .01, CH, .5), ball("beater", P(0, .325, pz-.038), [.07, .07, .06], "#e8e3d4"),
                  rod("hoop_clamp", (0, .05, pz-.03), (0, .03, pz+.0), .016, CH_D, .3)])
    about = "Mass: a 57 cm bass drum with two rack toms on a post, floor tom on legs, snare in a basket stand, hi-hat, crash and ride on boom tripods. Real parts: shells, chrome hoops, heads, lugs and tension rods, claws, spurs, port hole, bass pedal and beater, cymbals with bells, hollow undersides and lathing grooves."
    return about, old("drum_kit"), [L("Lumber", wood, .3), L("Plastic_skin", skin, .55), L("Steel", steel, .25, 1), L("Brass", brass, .3, 1)]

# ================================================================ CIRCUS TENT
@design("circus_tent", "c02")
def circus_tent():
    RED, RED_D, WHITE, WHITE_D, SEAM, WOOD, WOOD_D, GOLD, ROPE = "#cf2f2a", "#99201f", "#f2ecdc", "#d8d0bc", "#e9dcbc", "#a06a36", "#70461f", "#e8b32c", "#d8c49a"
    N, step = 16, 22.5
    # roof section: radius against height, a hollow curve from the eave to the peak
    PROF = [(4.85, 2.72), (3.85, 3.12), (2.75, 3.8), (1.7, 4.65), (.85, 5.6), (.34, 6.45), (.16, 6.95)]
    def wedge(a0, a1, c, big=16):
        t = lambda a: (cs(a), 0, -sn(a))
        return [plane("from", tuple(-q for q in t(a0)), (0, 0, 0), c, big), plane("to", t(a1), (0, 0, 0), c, big)]
    d = lambda a, r, y: (r*sn(a), y, r*cs(a))
    def normal(i):
        a, b = PROF[max(0, i-1)], PROF[min(len(PROF)-1, i+1)]
        dr, dy = b[0]-a[0], b[1]-a[1]; l = math.hypot(dr, dy)
        return (dy/l, -dr/l)
    roof, wall, flap, wood, rope = [], [], [], [], []
    pair_r, pair_w = [], []
    for k in range(2):
        mid = k*step; a0, a1 = mid-step/2, mid+step/2
        c, cd = (RED, RED_D) if k % 2 == 0 else (WHITE, WHITE_D)
        outer = [[r, y] for r, y in PROF] + [[0, 7.04]]
        inner = [[PROF[0][0]-.14, 2.45]] + [[r4(max(.02, r-.17)), r4(y-.13)] for r, y in PROF[:-1]] + [[0, 6.6]]
        # the canvas dips between its two seams: one long flat ellipsoid pressed into the lower roof
        slope = math.degrees(math.atan2(1.08, 2.1)); depth = .10
        press = ball("press", [0, 0, 0], [1.35, .5, 2.5], c, mode="sub", rotate=[r4(slope), 0, 0])
        sag = grp("sag", [grp("lie", [press], at=P(0, 3.26+(.25-depth)*cs(slope), 3.8+(.25-depth)*sn(slope)))], rotate=[0, mid, 0], mode="sub")
        press["mode"] = "add"
        kids = [lathe("skin", [0, 0, 0], outer, c), lathe("inside", [0, 0, 0], inner, cd, mode="sub"), sag, *wedge(a0, a1, c)]
        pair_r.append(grp(f"gore{k}", kids))
        # the seam rib along the fold
        pair_r.append(spl(f"seam{k}", [(*d(a1, r, y+.015), .045 if i < 4 else .03) for i, (r, y) in enumerate(PROF)], SEAM))
        # wall panel, bellying between the side poles
        half = 4.3*sn(step/2); depth = .13; rs = (half*half+depth*depth)/(2*depth); q = d(mid, 4.36+rs-depth, 1.4)
        pair_w.append(grp(f"panel{k}", [lathe("cloth", [0, 0, 0], [[4.48, 0], [4.36, .5], [4.30, 1.6], [4.38, 2.82]], c),
                                       cyl("bore", [0, 1.5, 0], 4.18, 3.4, "#7a1d1a" if k == 0 else "#8d8778", mode="sub"), cyl("belly", [q[0], 1.4, q[2]], r4(rs), 3.4, c, mode="sub"),
                                       *wedge(a0, a1, c)]))
        # valance: a band under the eave with three scallops, the other colour
        vc = WHITE if k % 2 == 0 else RED
        half_a = step/6
        band = [grp("band", [cyl("o", [0, 2.63, 0], 4.88, .30, vc), cyl("i", [0, 2.63, 0], 4.74, .5, vc, mode="sub"), *wedge(a0, a1, vc)])]
        for j in range(3):
            a = a0+half_a*(2*j+1); w = 4.81*sn(half_a)
            band.append(grp(f"scallop{j}", [cyl("disc", [0, 0, 0], r4(w*.99), .12, vc, axis="z", round=.3)], at=P(*d(a, 4.81, 2.485)), rotate=[0, r4(a), 0]))
        pair_r.append(grp(f"valance{k}", band))
        pair_r.append(grp(f"binding{k}", [cyl("o", [0, 2.765, 0], 4.875, .075, RED_D), cyl("i", [0, 2.765, 0], 4.70, .3, RED_D, mode="sub"), *wedge(a0, a1, RED_D)]))
    roof.append(grp("gores", pair_r, repeat=rad(8, 0)))
    wall.append(grp("panels", pair_w, repeat=rad(8, 0)))
    for k in range(N):           # guy ropes and pegs, none across the door
        a1 = k*step+step/2
        if abs(((a1+180) % 360)-180) > 20:
            top, bot = d(a1, 4.86, 2.72), d(a1, 6.15, .2)
            rope.append(rod(f"guy{k}", top, bot, .05, ROPE, .6))
            wood.append(turned(f"peg{k}", d(a1, 6.0, 0), d(a1, 6.3, .48), [(0, .06), (.15, .10), (.8, .11), (.84, .15), (1, .12)], WOOD_D))
    wood.append(cyl("floor", [0, .025, 0], 4.3, .05, "#d5a760", round=.2))
    # the entrance: a pointed arch cut through the wall
    wall.append(poly("doorway", [(-1.65, -.1), (1.65, -.1), (1.45, 1.35), (.9, 2.1), (0, 2.66), (-.9, 2.1), (-1.45, 1.35)], 2.5, 5.2, RED_D, mode="sub"))
    # drawn-back flaps: folds that run from the peak of the door to the tie and fall to the ground
    for s in (1, -1):
        side = lambda pts: [(s*x, y) for x, y in pts]
        folds = [poly("upper", side([(.02, 2.70), (.80, 2.50), (1.60, 1.12), (1.34, .98)]), 4.28, 4.40, RED_D),
                 poly("lower", side([(1.34, 1.08), (1.60, 1.08), (1.92, .02), (1.02, .02)]), 4.28, 4.40, RED_D)]
        for j in range(4):
            f = j/3; c = WHITE if j % 2 else RED
            folds.append(spl(f"fold{j}", [(s*(.10+.62*f), 2.66-.14*f, 4.40, .045), (s*(.70+.55*f), 2.00-.32*f, 4.46, .085), (s*(1.38+.17*f), 1.06, 4.45, .055),
                                        (s*(1.28+.36*f), .58, 4.45, .085), (s*(1.12+.70*f), .07, 4.46, .065)], c, blend=.012))
        flap.append(grp(f"flap{s}", folds))
        rope.append(grp(f"tieback{s}", [ring("band", .36, .25, .11, GOLD, rd=.6)], at=[s*1.46, 1.05, 4.50], rotate=[0, 0, s*14]))
        rope.append(ball(f"tassel_knot{s}", P(s*1.73, .95, 4.56), [.15, .15, .15], GOLD))
        rope.append(lathe(f"tassel{s}", [s*1.74, .74, 4.57], [[.10, -.16], [.085, -.05], [.04, .08], [.045, .14]], GOLD))
    # canopy trim over the door
    for j, x in enumerate((-.9, -.3, .3, .9)):
        roof.append(ball(f"door_bob{j}", P(x, 2.34, math.sqrt(4.82**2-x*x)), [.17, .17, .17], GOLD))
    # inside: king pole, ring curb and a drum pedestal for the act
    wood.append(rod("king_pole", (0, 0, 0), (0, 7.9, 0), .11, WOOD, .15))
    curb = [grp(f"curb{i}", [box("block", [0, .17, 0], [.93, .34, .30], c, round=.15), box("cap", [0, .36, 0], [.95, .07, .36], GOLD, round=.3)], at=P(*d(i*18+9, 2.85, 0)), rotate=[0, i*18+9, 0]) for i, c in enumerate((RED, WHITE))]
    wood.append(grp("ring_curb", curb, repeat=rad(10, 0)))
    wood.append(lathe("pedestal", [0, .36, 1.45], [[.55, -.36], [.57, -.28], [.40, -.22], [.34, .22], [.48, .28], [.46, .36]], "#2e62b8"))
    wood.append(ring("pedestal_band", .43, .30, .09, GOLD, at=(0, .36, 1.45)))
    wood.append(cyl("pedestal_top", [0, .74, 1.45], .36, .05, RED, round=.4))
    # peak: cap, gilt ball and pennant
    wood.append(lathe("cap", [0, 7.02, 0], [[.30, -.14], [.34, -.06], [.16, .04], [.12, .14]], GOLD))
    wood.append(ball("finial", [0, 7.98, 0], [.30, .30, .30], GOLD))
    def pennant(n, x, y, z, ln, h):
        parts = []
        nseg = 4
        for i in range(nseg):
            x0, x1 = x+ln*i/nseg, x+ln*(i+1)/nseg+.04
            h0, h1 = h*(1-.8*i/nseg)/2, h*(1-.8*(i+1)/nseg)/2
            dz = (0, .09, -.02, .08, 0)
            sag = lambda i: -.05*i*i/3
            zz = (dz[i]+dz[i+1])/2
            parts.append(poly(f"cloth{i}", [(x0, y-h0+sag(i)), (x1, y-h1+sag(i+1)), (x1, y+h1+sag(i+1)), (x0, y+h0+sag(i))], z+zz-.035, z+zz+.035, RED if i % 2 == 0 else RED_D))
        return grp(n, parts)
    flap.append(pennant("flag", .08, 7.5, 0, 1.7, .82))
    for s in (1, -1):
        x, z = s*3.05, -.55
        wood.append(rod(f"mast{s}", (x, 3.0, z), (x, 5.0, z), .055, WOOD, .2))
        wood.append(ball(f"mast_ball{s}", P(x, 5.05, z), [.17, .17, .17], GOLD))
        flap.append(pennant(f"side_flag{s}", x+.04, 4.75, z, .75, .38))
        roof.append(lathe(f"boot{s}", [x, 3.55, z], [[.36, -.3], [.20, -.05], [.09, .22], [.08, .34]], SEAM))
    tg = old("circus_tent")
    tg["layers"]["Canvas_roof"]["hollow"] = True
    about = "Mass: a ten metre big top, a hollow-curved roof of sixteen gores over a bellied wall. Cut: each gore dips between its seams, pointed entrance. Added: seam ribs, scalloped valance, drawn-back striped flaps with gold ties, side poles, guy ropes and pegs, king pole, ring curb and pedestal inside, three pennants."
    return about, tg, [L("Canvas", wall, .85), L("Canvas_roof", roof, .85), L("Cloth_flaps", flap, .85), L("Lumber", wood, .7), L("Rope", rope, .9)]

# =================================================================== SUITCASE
@design("suitcase", "c02")
def suitcase():
    BL, BL_L, BL_D, DK, DK_L, MT, MT_L, RB, HUB = "#2c579a", "#3d70bc", "#1b3763", "#30343c", "#4a505b", "#aeb4bd", "#d5d9de", "#1b1c20", "#9aa0a9"
    W, H, D, y0 = .385, .545, .232, .083
    cy = y0+H/2
    def shell(n, dz, z, c, grow=0, rd=.05):
        return rrect(n, W+2*grow, H+2*grow, rd+grow, z-dz/2, z+dz/2, c, at=(0, cy, 0))
    def half(n, s):
        # one moulded half: a full plate with a softly stepped, narrower face
        return [shell(f"{n}_side", .076, s*.048, BL, 0, .058), shell(f"{n}_step", .018, s*.09, BL, -.008, .052), shell(f"{n}_face", .018, s*.104, BL, -.021, .042)]
    pl = [grp("back_half", half("b", -1), blend=0), grp("front_half", half("f", 1))]
    # zip: a recessed dark tape between the halves and the row of teeth in it
    pl += [shell("zip_tape", .03, 0, DK, -.006, .052), shell("zip_teeth", .012, 0, DK_L, -.001, .056)]
    pl += [box("tooth_cut", [0, y0+.06+.0115*18.5, 0], [W+.02, .0038, .014], DK, mode="seam", blend=.0016, repeat=lin(1, 38, 1, 0, .0115, 0))]
    # ribs moulded into both faces
    for x in (-.126, -.064, 0, .064, .126):
        for s in (1, -1):
            top = cy+H/2-.055 if x else cy+H/2-.125
            pl.append(rod(f"rib{x}{s}", (x, cy-H/2+.055, s*.112), (x, top, s*.112), .0105, BL_L, .9, blend=.006))
    pl.append(rrect("badge", .072, .030, .008, .110, .1195, MT, at=(0, cy+H/2-.083, 0)))
    pl.append(rrect("badge_in", .056, .016, .005, .118, .121, MT_L, at=(0, cy+H/2-.083, 0)))
    # zip pulls hanging at the top corner
    for i, x in enumerate((.095, .125)):
        pl += [ball(f"slider{i}", P(x, cy+H/2+.001, .002), [.020, .016, .02], MT), box(f"pull{i}", [x+.004, cy+H/2-.022, .0165+i*.001], [.011, .046, .006], MT_L, round=.5, rotate=[0, 0, 7+i*6])]
    # telescopic handle: two tubes from collars at the back, a padded grip with a release button
    top = y0+H
    for s in (1, -1):
        x = s*.082
        pl += [rrect(f"collar{s}", .040, .05, .012, -.085, -.045, DK, at=(x, top-.012, 0)),
               rod(f"tube_low{s}", (x, top-.05, -.064), (x, top+.085, -.064), .0125, MT, .1), cyl(f"ferrule{s}", [x, top+.085, -.064], .0145, .012, MT_L, round=.3),
               rod(f"tube_high{s}", (x, top+.075, -.064), (x, top+.19, -.064), .0098, MT_L, .1)]
    pl += [rrect("grip", .222, .044, .019, -.083, -.045, DK, at=(0, top+.195, 0), rd=.25),
           rrect("button", .060, .012, .005, -.074, -.054, BL_L, at=(0, top+.2175, 0))]
    # carry handles: on top and on the side, each on two feet
    pl += [grp("top_handle", [rod("foot", (.062, -.01, 0), (.055, .022, 0), .012, DK, .4), rod("foot2", (-.062, -.01, 0), (-.055, .022, 0), .012, DK, .4),
                              box("bar", [0, .027, 0], [.135, .020, .034], DK, round=.6), box("soft", [0, .034, 0], [.082, .012, .036], DK_L, round=.7)], at=[0, top, .045]),
           grp("side_handle", [rod("foot", (-.008, .066, 0), (.020, .056, 0), .012, DK, .4), rod("foot2", (-.008, -.066, 0), (.020, -.056, 0), .012, DK, .4),
                               box("bar", [.024, 0, 0], [.019, .142, .034], DK, round=.6), box("soft", [.031, 0, 0], [.011, .084, .036], DK_L, round=.7)], at=[W/2, cy+.03, .048])]
    # combination lock on the side: a plate, three plain ridged wheels, a press button
    lk = [box("plate", [0, 0, 0], [.014, .096, .044], DK, round=.35)]
    lk += [cyl(f"wheel{i}", [.004, .022-.018*i, -.006], .0095, .013, MT, round=.15) for i in range(3)]
    lk += [box("key", [.008, -.034, 0], [.008, .016, .022], MT_L, round=.4)]
    pl.append(grp("lock", lk, at=[W/2+.004, cy+.16, -.046]))
    # corner guards: the grown shell, only near each corner
    for i, (sx, sy) in enumerate(((1, 1), (1, -1))):
        pl.append(grp(f"guard{i}", [shell("cap", .196, 0, DK, .0035, .058),
                                    cyl("near", [sx*W/2, cy+sy*H/2, 0], .064, .5, DK, axis="z", mode="intersect"),
                                    shell("keep_zip", .040, 0, DK, .02, .06) | {"mode": "sub"}], mirror="x"))
    # feet and four twin wheels
    x, z = .145, .072          # one corner, mirrored to all four
    wh = [rrect("housing", .074, .052, .016, z-.036, z+.036, DK, at=(x, y0+.005, 0), rd=.3),
          cyl("swivel", [x, y0-.024, z], .019, .022, MT, round=.25),
          box("fork", [x, .052, z+.004], [.014, .044, .034], DK, round=.35),
          rod("axle", (x-.027, .033, z+.012), (x+.027, .033, z+.012), .0065, MT, .4)]
    tyres = []
    for s_ in (1, -1):
        wx = x+s_*.0185
        tyres.append(grp(f"wheel{s_}", [cyl("tyre", [0, 0, 0], .033, .019, RB, axis="x", round=.45), cyl("dish", [s_*.012, 0, 0], .021, .01, RB, axis="x", mode="sub")], at=P(wx, .033, z+.012)))
        wh.append(grp(f"hub{s_}", [cyl("cap", [0, 0, 0], .018, .014, HUB, axis="x", round=.3), cyl("boss", [s_*.008, 0, 0], .006, .006, MT_L, axis="x", round=.4)], at=P(wx+s_*.001, .033, z+.012)))
    pl.append(grp("castors", wh, mirror="xz"))
    rb = [grp("tyres", tyres, mirror="xz")]
    about = "Mass: a cabin trolley case in two moulded shells. Cut: recessed zip with teeth, stepped faces. Added: ribs, badge plate, zip pulls, telescopic handle in collars, top and side carry handles, combination lock, corner guards, four twin spinner wheels in housings."
    return about, old("suitcase"), [L("Plastic", pl, .32), L("Rubber", rb, .8)]

# ====================================================================== CHAIR
@design("chair", "c02")
def chair():
    WD, WD_L, WD_D = "#b06a2c", "#c47d38", "#8a4d1e"
    w = []
    # front legs: splayed, turned with collars and a swelling
    LEG = [(0, .013), (.06, .019), (.10, .0145), (.13, .022), (.16, .0165), (.30, .021), (.50, .0235), (.62, .0175), (.65, .026), (.69, .0175), (.73, .028), (.92, .027), (1, .019)]
    fl = lambda s: ((s*.198, 0, .192), (s*.162, .44, .150))
    bl = lambda s: ((s*.180, 0, -.232), (s*.166, .45, -.168))
    at = lambda leg, y: tuple(a+(b-a)*(y-leg[0][1])/(leg[1][1]-leg[0][1]) for a, b in zip(*leg))
    SPINDLE = [(0, .0095), (.12, .011), (.40, .0165), (.44, .0135), (.50, .019), (.56, .0135), (.60, .0165), (.88, .011), (1, .0095)]
    for s in (1, -1):
        w.append(turned(f"front_leg{s}", *fl(s), LEG, WD))
        w.append(turned(f"back_leg{s}", *bl(s), [(0, .015), (.08, .020), (.55, .023), (.80, .026), (1, .022)], WD))
        w.append(turned(f"side_stretcher{s}", at(bl(s), .165), at(fl(s), .165), SPINDLE, WD))
        # back posts, raked, turned above the seat, a knob on top
        a, b = (s*.166, .44, -.168), (s*.190, .905, -.262)
        w.append(turned(f"post{s}", a, b, [(0, .023), (.10, .0245), (.16, .017), (.20, .0255), (.24, .018), (.45, .022), (.70, .0185), (.74, .025), (.78, .018), (.90, .022), (1, .021)], WD))
        rot, _ = aim(a, b)
        w.append(grp(f"finial{s}", [lathe("knob", [0, .032, 0], [[.014, -.032], [.012, -.020], [.024, -.012], [.012, -.004], [.022, .012], [.020, .024], [0, .036]], WD_L)], at=list(b), rotate=rot))
    m = lambda s: tuple((p+q)/2 for p, q in zip(at(bl(s), .165), at(fl(s), .165)))
    w.append(turned("cross_stretcher", m(-1), m(1), SPINDLE, WD))
    w.append(turned("front_stretcher", at(fl(-1), .285), at(fl(1), .285), [(0, .0095), (.2, .0125), (.30, .010), (.34, .017), (.38, .011), (.5, .018), (.62, .011), (.66, .017), (.70, .010), (.8, .0125), (1, .0095)], WD_L))
    w.append(turned("back_stretcher", at(bl(-1), .235), at(bl(1), .235), [(0, .0095), (.5, .0145), (1, .0095)], WD))
    # the seat: a thick board, wider at the front, rounded all round, hollowed to sit in
    def slab(n, y, t, grow, c):
        pts = [(-.205-grow, -.19-grow), (.205+grow, -.19-grow), (.232+grow, .185+grow), (-.232-grow, .185+grow)]
        k = [box("body", [0, 0, 0], [.47+2*grow, t, .39+2*grow], c, round=0)]
        for i, (a, b) in enumerate(zip(pts, pts[1:]+pts[:1])):
            dx, dz = b[0]-a[0], b[1]-a[1]; l = math.hypot(dx, dz)
            k.append(plane(f"edge{i}", (dz/l, 0, -dx/l), (a[0], 0, a[1]), c, 1.2))
        for i, (px, pz) in enumerate(pts):
            sx, sz = (1 if px > 0 else -1), (1 if pz > 0 else -1)
            k.append(box(f"corner{i}", [px+sx*.012, 0, pz+sz*.012], [.085, .2, .085], c, rotate=[0, 45, 0], mode="sub"))
        return grp(n, k, at=[0, y, -.005])
    seat = [slab("top", .470, .030, 0, WD_L), grp("under", [slab("u", .449, .022, -.012, WD)], blend=.012)]
    seat += [ball("hollow_l", [.098, .532, .02], [.20, .10, .29], WD_L, mode="sub", blend=.018), ball("hollow_r", [-.098, .532, .02], [.20, .10, .29], WD_L, mode="sub", blend=.018)]
    w.append(grp("seat", seat))
    # five slender spindles with a swelling low down, bent back with the posts
    zr = lambda x: -.262-.024*(1-(x/.19)**2)
    for i, x in enumerate((-.102, -.034, .034, .102)):
        w.append(turned(f"slat{i}", (x*.93, .465, -.170-.008*(1-(x/.11)**2)), (x*1.1, .835, zr(x*1.1)+.012),
                        [(0, .009), (.06, .012), (.10, .009), (.30, .019), (.44, .013), (.75, .0115), (1, .0095)], WD_L))
    # crest rail: curved in plan, arched top and a shallow scoop below, let into the posts
    R = .76
    zc = zr(0)+R
    rail = [cyl("outer", [0, .850, zc], R+.012, .15, WD_L), cyl("inner", [0, .850, zc], R-.012, .3, WD_L, mode="sub"),
            box("width", [0, .85, -.27], [.372, .4, .2], WD_L, mode="intersect"),
            cyl("arch_top", [0, .63, -.27], .292, .4, WD_L, axis="z", mode="intersect"),
            cyl("scoop", [0, .325, -.27], .494, .4, WD, axis="z", mode="sub"),
            cyl("line", [0, .628, -.27], .272, .4, WD_D, axis="z", mode="seam", blend=.0035)]
    w.append(grp("crest", rail))
    about = "Mass: a turned spindle-back dining chair. Turned splayed legs with collars, H stretcher and turned front rung, saddle seat with cut corners, soft underside and two hollows, raked back posts with knobs, four swelled spindles, curved and arched crest rail with a scribed line."
    return about, old("chair"), [L("Lumber", w, .45)]

# ================================================================= FLASHLIGHT
@design("flashlight", "c02")
def flashlight():
    BK, BK_L, BK_D, SIL, SIL_D, RB, RB_L, GL, LED = "#565e6b", "#78818f", "#2c3038", "#dfe3e8", "#a9b0ba", "#26282d", "#4a4d55", "#bcd8e4", "#f5d96a"
    y = .0325
    def z_(n, shapes): return grp(n, shapes, at=[0, y, 0], rotate=[90, 0, 0])      # local +Y is the flashlight's +Z
    def turn(n, prof, c, **k): return lathe(n, [0, 0, 0], [[r4(r), r4(z)] for r, z in prof], c, **k)
    def band(n, z0, z1, ro, ri, c, **k): return ring(n, ro, ri, z1-z0, c, at=(0, (z0+z1)/2, 0), **k)
    body = [turn("tail_cap", [(.0225, -.0920), (.0268, -.0880), (.0270, -.0665), (.0240, -.0645)], BK),
            turn("grip", [(.0222, -.0660), (.0233, -.0600), (.0233, .0080), (.0220, .0140)], BK),
            turn("neck", [(.0218, .0120), (.0215, .0270), (.0245, .0310), (.0245, .0360), (.0222, .0400), (.0224, .0420), (.0305, .0560), (.0322, .0590), (.0322, .0880), (.0310, .0920)], BK)]
    # joints between the screwed parts and the cooling fins on the head
    body += [band("joint_tail", -.0662, -.0645, .04, .0222, BK_D, mode="sub")]
    body += [band(f"fin_cut{i}", z, z+.0030, .05, .0272, BK_D, mode="sub") for i, z in enumerate((.0615, .0680, .0745))]
    body += [band("bright_ring", .0432, .0452, .0262, .02, SIL_D, rd=.3), band("head_ring", .0815, .0833, .0327, .031, SIL_D, mode="sub")]
    # knurling: flats and grooves along and round the grip
    for i in range(30):
        a = i*12
        body.append(box(f"knurl{i}", [r4(.0238*sn(a)), -.0300, r4(.0238*cs(a))], [.0017, .050, .0026], BK_D, rotate=[0, a, 0], mode="sub"))
    body += [band(f"knurl_ring{i}", z, z+.0014, .03, .0222, BK_D, mode="sub") for i, z in enumerate([-.0550+.0062*j for j in range(9)])]
    body += [band("grip_land_a", -.0600, -.0548, .0240, .02, BK_L, rd=.35), band("grip_land_b", -.0062, -.0010, .0240, .02, BK_L, rd=.35)]
    for i in range(18):
        a = i*20
        body.append(box(f"cap_flute{i}", [r4(.0274*sn(a)), -.0772, r4(.0274*cs(a))], [.0030, .0160, .0030], BK_D, rotate=[0, a, 0], mode="sub"))
    # bezel: a bright ring with six notches
    body += [band("bezel", .0905, .0975, .0318, .0262, BK_L, rd=.25)]
    body += [box(f"notch{i}", [r4(.030*sn(i*60)), .0990, r4(.030*cs(i*60))], [.0095, .0070, .012], BK_D, rotate=[0, i*60, 0], mode="sub") for i in range(6)]
    # reflector bowl, its emitter at the bottom
    body += [turn("bowl", [(.0065, .0660), (.0140, .0700), (.0210, .0770), (.0250, .0860), (.0264, .1000)], SIL, mode="sub"),
             cyl("emitter_seat", [0, .0668, 0], .0070, .0030, SIL_D, round=.2), ball("emitter", [0, .0690, 0], [.0085, .0050, .0085], LED)]
    lens = [turn("lens", [(.0262, .0875), (.0266, .0895), (.0240, .0915), (.0130, .0926), (0, .0930)], GL),
            cyl("see_mirror", [0, .0924, 0], .0185, .0014, "#eef4f7", round=.5), cyl("see_bowl", [0, .0930, 0], .0125, .0010, "#aebfca", round=.5),
            cyl("see_led", [0, .0934, 0], .0050, .0010, "#f3dd7a", round=.5)]
    # switch: a domed rubber button in a raised seat on top, next to the head
    collar = [rrect("seat", .0190, .0250, .0080, -.004, .0035, BK_L), rrect("seat_hole", .0130, .0190, .0060, -.0005, .02, BK_D, mode="sub")]
    collar = grp("collar", collar, at=[0, y+.0232, .0230], rotate=[-90, 0, 0])
    button = [box("button", [0, y+.0262, .0230], [.0118, .0062, .0175], RB, round=.8),
              *[box(f"grip_bar{i}", [0, y+.0292, .0190+.004*i], [.0085, .0014, .0017], RB_L, round=.5) for i in range(3)],
              ball("tail_button", [0, y, -.0915], [.0250, .0250, .0130], RB)]
    # wrist loop through an ear on the tail cap
    ear = [box("ear", [0, y, -.0915], [.0090, .0052, .010], BK_L, round=.4)]
    ear_l = [grp("ears", [box("lug", [.0205, 0, 0], [.0075, .0075, .0130], BK, round=.45)], at=[0, y, -.0915], mirror="x"),
             grp("loop", [rod("left", (-.0205, 0, -.001), (-.0205, 0, -.020), .0030, SIL_D, .9), rod("right", (.0205, 0, -.001), (.0205, 0, -.020), .0030, SIL_D, .9),
                          rod("end", (-.0215, 0, -.020), (.0215, 0, -.020), .0030, SIL_D, .9)], at=[0, y, -.0915])]
    alu = [z_("body", body), collar, *ear_l]
    about = "Mass: a turned aluminium torch: knurled grip, narrow neck, flared finned head. Cut: screw joints, knurl grooves, tail cap flutes, reflector bowl, bezel notches. Added: lens in the bezel, emitter, side switch in its seat, rubber tail button, lanyard bail."
    tg = old("flashlight")
    tg["sockets"] = tg.get("sockets") or {"light": {"for": "energy", "at": [0, y, .097], "dir": [0, 0, 1], "size": .045}}
    return about, tg, [L("Aluminium", alu, .28, 1), L("Clear_glass_lens", [z_("lens", lens)], .05), L("Rubber_switch", button, .8)]

# ======================================================================= STAR
@design("star", "c03")
def star():
    Y1, Y2, Y3 = "#ffd227", "#ffdf4a", "#f9bd16"
    R, r, tz, iz, h, rho = .222, .096, .014, .022, .060, .0165
    dist = math.hypot(r*sn(36), R-r*cs(36)); phi = math.asin(r*sn(36)/dist)          # half angle of a point
    centre = R-rho/math.sin(phi); tl = rho/math.tan(phi)
    cy = centre*cs(36)+rho
    pt = lambda a, rr: (rr*cs(a), rr*sn(a))
    def face(n, A, B, C, c):
        u = [b-a for a, b in zip(A, B)]; v = [b-a for a, b in zip(A, C)]
        nn = [u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0]]
        if nn[2]*A[2] < 0: nn = [-q for q in nn]
        return plane(n, nn, A, c, .6, blend=.0035)
    arms = []
    for k in range(5):
        a = 90+72*k; T = pt(a, R); I0, I1 = pt(a-36, r), pt(a+36, r)
        lerp = lambda p, q, t: tuple(p[j]+(q[j]-p[j])*t for j in range(2))
        e0, e1 = lerp(T, I0, tl/dist), lerp(T, I1, tl/dist)
        C = pt(a, centre); O = pt(a+180, .006)
        foot = grp("outline", [poly("kite", [O, I0, e0, e1, I1], -h-.004, h+.004, Y1),
                               cyl("point", [C[0], C[1], 0], rho, 2*h, Y1, axis="z")])
        kids = [foot]
        for s in (1, -1):
            A = (0, 0, s*h); Tz = (T[0], T[1], s*tz)
            for j, I in enumerate((I0, I1)):
                kids.append(face(f"face{s}{j}", A, Tz, (I[0], I[1], s*iz), Y2 if j == 0 else Y3))
        # the point's rim is turned over softly: a rounded disc takes the edge off both faces
        kids.append(grp("soft_rim", [poly("inner", [O, I0, e0, e1, I1], -h-.01, h+.01, Y1),
                                     cyl("nose", [C[0], C[1], 0], rho+.0004, r4(2*tz+.007), Y1, axis="z", round=.75)], mode="intersect"))
        arms.append(grp(f"arm{k}", kids))
    about = "Mass: a fat five-point star, puffed to a point in the middle of each face. Cut: ten flat facets a side that meet in crisp ridges and valleys, each point turned round in one soft nose. Stands on two points."
    return about, old("star"), [L("Gold", [grp("star", arms, at=[0, r4(cy), 0])], .3, 1)]


# ================================================================== PART TWO
def up(x, f):
    """The same shapes at f times the size (spline points scaled, a polygon's side count kept)."""
    if isinstance(x, list): return [up(q, f) for q in x]
    y = dict(x); m = lambda v: [round(q*f, 5) for q in v]
    for k in ("at", "from", "to"):
        if k in y: y[k] = m(y[k])
    if isinstance(y.get("size"), list): y["size"] = m(y["size"])
    for k in ("radius", "blend"):
        if k in y: y[k] = round(y[k]*f, 5)
    if isinstance(y.get("points"), list): y["points"] = [m(p) for p in y["points"]]
    if "profile" in y: y["profile"] = [m(p) for p in y["profile"]]
    if "repeat" in y:
        r = dict(y["repeat"])
        if "radius" in r: r["radius"] = round(r["radius"]*f, 5)
        if "steps" in r: r["steps"] = m(r["steps"])
        y["repeat"] = r
    if "children" in y: y["children"] = up(y["children"], f)
    return y
def fine(n, shapes, f, **k):
    """Shapes given in metres, built f times larger inside a group of size 1/f (for thin splines)."""
    return grp(n, up(shapes, f), size=1/f, **k)

# ================================================================= COFFEE MUG
def mug_parts(RED, RED_L, IN, IN_D, CLAY, y0=0.0):
    """A thick-walled mug standing on y0, handle toward +x."""
    k = [lathe("body", [0, y0+.052, 0], [[.030, -.052], [.0362, -.050], [.0362, -.046], [.0352, -.044], [.0398, -.038], [.0432, -.022], [.0438, .010], [.0425, .032], [.0432, .045], [.0446, .0505], [.0440, .052]], RED),
         ring("rim_roll", .0455, .0379, .0072, CLAY, at=(0, y0+.1028, 0), rd=1),
         spl("handle", [(.040, y0+.088, 0, .0075), (.055, y0+.0915, 0, .0062), (.0685, y0+.081, 0, .0062), (.0715, y0+.060, 0, .0066), (.0655, y0+.041, 0, .0063),
                        (.053, y0+.029, 0, .0062), (.039, y0+.0255, 0, .0078)], RED, blend=.006),
         lathe("inside", [0, y0+.062, 0], [[0, -.047], [.028, -.0455], [.0355, -.040], [.0388, -.024], [.0390, .032], [.0398, .041], [.0400, .056]], IN, mode="sub"),
         cyl("coffee_stain", [0, y0+.050, 0], .0420, .070, IN_D, mode="paint"),
         ring("foot_hollow", .0262, 0.0, .006, CLAY, at=(0, y0+.0, 0), mode="sub")]
    k = [q for q in k if q["name"] != "coffee_stain"]
    k[-1] = cyl("foot_hollow", [0, y0, 0], .026, .007, CLAY, mode="sub", round=.3)
    k.insert(2, ring("glaze_line", .06, .02, .0022, "#8e1f1c", at=(0, y0+.0165, 0), mode="seam", blend=.0008))
    return k
def mug_tags(at_y, x=0.0):
    tg = old("coffee_mug")
    tg["sockets"] = {"drink": {"for": "water", "at": [x, r4(at_y-.014), 0], "size": .074}, "steam": {"for": "steam", "at": [x, r4(at_y), 0], "size": .05}}
    return tg
@design("coffee_mug", "c02")
def coffee_mug():
    k = mug_parts("#c93a30", "#e05a4c", "#6b4330", "#4a2c1e", "#efe4cf")
    about = "Mass: a turned thick-walled mug with a belly. Cut: hollow with a rounded floor, recessed foot, a scribed glaze line. Added: rolled bare rim and a handle whose ends flow into the wall."
    return about, mug_tags(.105), [L("Ceramic", [fine("mug", k, 8)], .18)]
@design("coffee_mug", "c03")
def coffee_cup():
    CR, CR_D, IN, IN_D, TRIM = "#ece0c6", "#d8c7a4", "#5a3522", "#3d2316", "#b98a52"
    y0 = .0085
    saucer = [lathe("dish", [0, .009, 0], [[.040, -.009], [.046, -.0075], [.047, -.004], [.066, .000], [.0735, .0065], [.0745, .0085], [.0730, .0092]], CR),
              lathe("well", [0, .0125, 0], [[0, -.0063], [.031, -.0062], [.034, -.0042], [.044, -.0040], [.064, -.0002], [.0725, .0060], [.074, .012]], CR, mode="sub"),
              ring("edge", .0750, .0718, .0028, TRIM, at=(0, .0165, 0), rd=1),
              ring("seat", .0335, .0295, .0018, CR_D, at=(0, .0068, 0), rd=1),
              cyl("under", [0, 0, 0], .034, .006, CR_D, mode="sub", round=.3)]
    cup = [lathe("body", [0, y0+.033, 0], [[.0225, -.033], [.0265, -.031], [.0265, -.027], [.0250, -.0255], [.0330, -.020], [.0405, -.008], [.0435, .008], [.0445, .024], [.0448, .033]], CR),
           ring("rim_roll", .0462, .0396, .0062, TRIM, at=(0, y0+.066, 0), rd=1),
           spl("handle", [(.040, y0+.055, 0, .0062), (.056, y0+.058, 0, .0052), (.067, y0+.048, 0, .0052), (.065, y0+.033, 0, .0054), (.052, y0+.021, 0, .0052), (.034, y0+.017, 0, .0062)], CR, blend=.006),
           lathe("inside", [0, y0+.044, 0], [[0, -.031], [.022, -.0295], [.0335, -.021], [.0390, -.007], [.0405, .012], [.0410, .030]], IN, mode="sub")]
    about = "Mass: a round-bellied cream cup on its saucer. Cut: hollow cup, saucer well, recessed feet. Added: glazed brown rims, a seat ring, a handle flowing into the wall."
    k = [grp("saucer", saucer), grp("cup", cup, blend=0)]
    g = fine("set", k, 8); g["size"] = .92/8
    return about, mug_tags((y0+.067)*.92), [L("Ceramic", [g], .18)]

# ================================================================== NEWSPAPER
@design("newspaper", "c02")
def newspaper():
    PAPER, PAPER_D, PAPER_L, INK, GREY, PALE, DARK = "#e8e5dc", "#c9c5b8", "#f3f1ea", "#55575c", "#85878c", "#b4b5b7", "#34363b"
    W, D = .375, .285
    rnd = random.Random(7)
    k = []
    th, gap = .0036, .0046
    n = 7
    for i in range(n):
        y = th/2+i*gap
        w, d = W-rnd.uniform(0, .010), D-rnd.uniform(.001, .014)
        x, ang = rnd.uniform(-.005, .005), rnd.uniform(-1.3, 1.3) if i < n-1 else 0
        c = PAPER if i % 2 else PAPER_L
        k.append(grp(f"sheet{i}", [box("leaf", [x, 0, -D/2+.010+d/2-(D/2-d/2)*0], [w, th, d], c, round=.3)], at=[0, y, 0], rotate=[0, r4(ang), 0]))
        if i < n-1:   # pages hold together a little way in from the edges
            k.append(box(f"core{i}", [0, y+gap/2, .008], [W-.030, gap, D-.040], PAPER_D))
    top = th+(n-1)*gap
    # the fold: a soft round spine along the front, pairs of sheets turned over
    k.append(cyl("spine", [0, top/2, D/2-.004], top/2, W-.008, PAPER_L, axis="x", round=.25))
    k.append(box("spine_back", [0, top/2, D/2-.018], [W-.008, top, .028], PAPER))
    for j, f in enumerate((.30, .55, .80)):
        k.append(box(f"leaf_line{j}", [0, top*f, D/2], [W+.02, .0011, .04], PAPER_D, mode="seam", blend=.0008))
    # print on the front page: all of it raised a hair
    y = top+.0002
    def bar(nm, x0, x1, z, h, c, t=.0012): return box(nm, [(x0+x1)/2, y, z], [x1-x0, t, h], c)
    L0, R0 = -W/2+.022, W/2-.024
    ink = [bar("mast", L0+.02, R0-.02, -.110, .019, DARK, .0016), bar("ear_l", L0, L0+.012, -.110, .019, GREY), bar("ear_r", R0-.012, R0, -.110, .019, GREY),
           bar("rule_top", L0, R0, -.093, .0022, INK), bar("rule_thin", L0, R0, -.0875, .0010, GREY),
           bar("headline", L0, R0-.085, -.075, .0125, INK, .0016), bar("subhead", L0, R0-.12, -.060, .0055, GREY),
           bar("side_head", R0-.070, R0, -.074, .0090, INK)]
    cols = 3
    cw = (R0-L0-.008*(cols))/(cols+0.0)
    # the picture: a framed block with hills and a sun
    px0, px1, pz0, pz1 = L0, L0+.205, -.048, .042
    ink += [bar("frame", px0, px1, (pz0+pz1)/2, pz1-pz0, PALE, .0009)]
    def tri(nm, x0, xm, x1, zb, za, c, t):
        kids = [poly("t", [(x0, -zb), (x1, -zb), (xm, -za)], -t/2, t/2, c)]
        return grp(nm, kids, at=[0, y, 0], rotate=[-90, 0, 0])
    ink += [tri("hill_far", px0+.004, px0+.070, px0+.150, pz1-.004, pz0+.030, GREY, .0022),
            tri("hill_near", px0+.075, px0+.140, px1-.004, pz1-.004, pz0+.040, INK, .0028),
            cyl("sun", [px1-.040, y, pz0+.020], .011, .0024, PAPER_L),
            bar("caption", px0, px1-.03, pz1+.008, .0035, GREY)]
    def column(nm, x0, x1, z0, z1, seed):
        r = random.Random(seed); out = []; z = z0; i = 0
        while z <= z1:
            short = r.random() < .14
            end = x1-(x1-x0)*r.uniform(.3, .6) if short else x1-r.uniform(0, .004)
            out.append(bar(f"{nm}{i}", x0, end, z, .0030, GREY, .0010))
            z += .0066 if not short else .0105; i += 1
        return out
    # two columns beside the picture, three under it
    a = px1+.010; b = (a+R0)/2
    ink += column("side_a", a, b-.004, -.058, .048, 3)+column("side_b", b+.004, R0, -.058, .048, 4)
    w3 = (R0-L0-.016)/3
    for i in range(3):
        x0 = L0+i*(w3+.008)
        if i == 1:
            ink += [bar("small_photo", x0, x0+w3, .077, .030, PALE, .0010), bar("small_photo_dark", x0+.012, x0+w3*.55, .080, .020, GREY, .0016)]
            ink += column(f"col{i}", x0, x0+w3, .098, .114, 10+i)
        else:
            ink += [bar(f"cross{i}", x0, x0+w3*.8, .064, .0065, INK)]+column(f"col{i}", x0, x0+w3, .076, .114, 10+i)
    ink += [bar("divider", a-.0055, a-.0045, -.006, .110, PALE)]
    k += ink
    # the back edge of the top sheet curls up and over
    z0, Rc, ta = -D/2+.040, .030, 62
    yc = top-th/2+Rc
    def arc(n, x0, x1, deg, col):
        return grp(n, [cyl("o", [(x0+x1)/2, yc, z0], Rc+th/2, x1-x0, col, axis="x"), cyl("i", [(x0+x1)/2, yc, z0], Rc-th/2, 1, col, axis="x", mode="sub"),
                       box("part", [(x0+x1)/2, yc-Rc-.0, z0-Rc*sn(deg)/2], [1, 2*(Rc*(1-cs(deg))+th*.8), Rc*sn(deg)], col, mode="intersect")])
    k.append(box("trim_back", [0, top, z0-.05], [.6, th+.0014, .10], PAPER_D, mode="sub"))
    k += [arc("curl", -W/2+.008, .06, 45, PAPER_L), arc("curl_corner", .055, W/2-.008, ta, PAPER_L)]
    about = "Mass: a newspaper folded once: seven sheets with their edges stepped unevenly and a soft rounded spine along the front. Cut: leaf lines in the fold. Added: the top sheet's back edge curling up, masthead bar, rules, headlines, a picture with hills and sun, columns of raised grey lines."
    return about, old("newspaper"), [L("Paper", [grp("paper", k, at=[0, 0, -.004])], .92)]

# ==================================================================== PUMPKIN
@design("pumpkin", "c02")
def pumpkin():
    OR, OR2, OR3, GR, ST, ST_D, ST_L = "#ff8a1e", "#ff9728", "#f57d18", "#e26c10", "#8d7a48", "#66572f", "#b3a06a"
    rnd = random.Random(11)
    PROF = [(.040, .000), (.085, .004), (.122, .024), (.146, .062), (.154, .108), (.147, .156), (.122, .196), (.085, .220), (.045, .228), (.014, .2285)]
    k = [lathe("body", [0, .114, 0], [[0, -.1145]]+[[r, r4(y-.114)] for r, y in PROF]+[[0, .116]], OR),
         # it has grown a little to one side
         ball("cheek", [.020, .112, .012], [.270, .200, .272], OR2, blend=.02), ball("shoulder", [-.022, .130, -.016], [.262, .180, .258], OR3, blend=.02)]
    n = 15
    widths = [rnd.uniform(.8, 1.22) for _ in range(n)]
    tot = sum(widths); a = 9.0
    for i in range(n):
        a += 360*widths[i]/tot
        lean = rnd.uniform(-3, 3); depth = rnd.uniform(.0046, .0070); rr = .013
        pts = []
        for j, (r, y) in enumerate(PROF[:]+[(.004, .222)]):
            u = PROF[min(j+1, len(PROF)-1)]; v = PROF[min(max(j-1, 0), len(PROF)-1)]
            dr, dy = u[0]-v[0], u[1]-v[1]; l = math.hypot(dr, dy) or 1
            nr, ny = dy/l, -dr/l
            swell = .007*max(0, sn(a-20))*(1 if .06 < y < .18 else 0)           # out to the fuller side
            d = depth*(1 if .05 < y < .20 else .75)
            q, qy = r+swell+nr*(rr-d), y+ny*(rr-d)
            aa = a+lean*sn(180*y/.23)
            pts.append((q*sn(aa), qy, q*cs(aa), rr))
        k.append(spl(f"groove{i}", pts, GR, mode="sub", blend=.014))
    k += [ball("top_dimple", [0, .240, 0], [.086, .052, .086], GR, mode="sub", blend=.02)]
    body = fine("fruit", k, 4); body["size"] = .93/4
    stalk_size = .93/4
    # the stalk: five sided, twisting and bent over, its ridges running out onto the shoulders
    path = [(0, .178, 0, .030), (.002, .205, 0, .0205), (.006, .228, -.002, .0165), (.015, .250, -.003, .0145), (.028, .268, -.004, .0135), (.043, .280, -.004, .0130)]
    stem = []
    for i, (p, q) in enumerate(zip(path, path[1:])):
        a, b = p[:3], q[:3]; rot, l = aim(a, b); r = (p[3]+q[3])/2
        stem.append(grp(f"seg{i}", [S("polygon", "facets", [0, 0, 0], [r4(2*r), r4(l+.006), r4(2*r)], ST, points=5, round=.25, rotate=[0, 17*i, 0])], at=P(*[(u+v)/2 for u, v in zip(a, b)]), rotate=rot, blend=.004))
    for j in range(5):
        a = 72*j+10
        stem.append(spl(f"ridge{j}", [(.0135*sn(a+45), .222, .0135*cs(a+45), .0048), (.020*sn(a+22), .200, .020*cs(a+22), .0058), (.034*sn(a), .1885, .034*cs(a), .0050), (.050*sn(a-6), .1835, .050*cs(a-6), .0025)], ST_D, blend=.004))
    stem.append(grp("cut_end", [cyl("face", [0, 0, 0], .0122, .007, ST_L, round=.35)], at=[.046, .2825, -.004], rotate=[0, 0, -52]))
    about = "Mass: a flattened pumpkin of thirteen uneven ribs round a core. Cut: grooves running from the sunken top to the foot, a flat seat. Added: a twisted five sided stalk, bent over, flaring into five root ridges, with a pale cut end."
    return about, old("pumpkin"), [L("Vegetable", [body], .42), L("Wood_stem", [fine("stalk", stem, 4) | {"size": stalk_size}], .8)]

# ====================================================================== LEMON
@design("lemon", "c02")
def lemon():
    Y, Y_D, Y_L, GR, BR = "#ffdc22", "#fdd81f", "#ffe43c", "#7d9a2c", "#8a6a28"
    ay = .0305                       # height of the axis; z is along the fruit, the nipple at +z
    prof = [(-.0425, .0065), (-.0405, .0128), (-.035, .0205), (-.024, .0276), (-.010, .0311), (.004, .0308), (.018, .0262), (.028, .0196), (.0352, .0128), (.0392, .0092)]
    body = lathe("rind", [0, 0, 0], [[r4(r), r4(z)] for z, r in prof], Y)
    k = [grp("core", [body], at=[0, ay, 0], rotate=[90, 0, 0]),
         ball("shoulder", [.0030, ay+.0026, -.010], [.058, .057, .062], Y, blend=.008),      # one side fuller than the other
         ball("belly", [-.0042, ay-.0012, .008], [.054, .056, .052], Y_L, blend=.008),
         ball("nipple_neck", [0, ay+.0010, .0390], [.0185, .0180, .0180], Y, blend=.007),
         ball("nipple", [.0006, ay+.0022, .0472], [.0100, .0096, .0112], Y_D, blend=.0035),
         ball("nipple_tip", [.0009, ay+.0026, .0525], [.0036, .0036, .0026], BR, blend=.0008),
         ball("stem_dent", [0, ay, -.0462], [.0190, .0190, .0090], Y_D, mode="sub", blend=.005),
         ball("stem_boss", [0, ay, -.0405], [.0110, .0110, .0080], Y_D, blend=.002),
         S("polygon", "stem", [-.0003, ay+.0004, -.0450], [.0085, .0055, .0085], GR, points=5, round=.35, axis="z"),
         cyl("stem_scar", [-.0003, ay+.0004, -.0480], .0024, .0016, BR, axis="z", round=.4)]
    def surf(z):
        for (z0, r0), (z1, r1) in zip(prof, prof[1:]):
            if z0 <= z <= z1: return r0+(r1-r0)*(z-z0)/(z1-z0)
    rnd = random.Random(5)
    N = 118
    for i in range(N):
        z = -.0355+.069*(i+.5)/N+rnd.uniform(-.0012, .0012)
        a = i*137.508+rnd.uniform(-12, 12)
        d = rnd.uniform(.0019, .0030)
        r = surf(z)
        slope = (surf(min(.039, z+.002))-surf(max(-.042, z-.002)))/.004
        nl = math.hypot(1, slope); nr, nz = 1/nl, -slope/nl
        out = d/2-rnd.uniform(.00016, .00030)          # how far the little ball stays outside: a shallow pit
        rr, zz = r+nr*out, z+nz*out
        sx = (.0030 if sn(a) > 0 else .0) * max(0, sn(a))*0.3
        k.append(ball(f"pit{i}", P(rr*sn(a)+sx, ay+rr*cs(a), zz), [r4(d)]*3, Y_D, mode="sub", blend=.0008))
    about = "Mass: a turned lemon body lying on its side, fuller on one shoulder. Cut: shallow stem dent, more than a hundred small soft pits spread unevenly. Added: the nipple on its neck with a dry tip, the five sided stem button."
    return about, old("lemon"), [L("Fruit", [grp("lemon", k, at=[0, 0, -.0025])], .42)]

# ===================================================================== PLANET
@design("planet", "c02")
def planet():
    cy, R = .84, .48
    CREAM, SAND, TAN, OCHRE, BROWN, PALE, RUST, RUST_L = "#f0dcae", "#dfba7c", "#c99a5c", "#b57c42", "#96603a", "#f8ecca", "#b4502c", "#d8875a"
    rnd = random.Random(3)
    globe = [ball("globe", [0, 0, 0], r4(2*R), SAND)]
    bands = [(.34, .50, BROWN, .000, 5), (.255, .34, TAN, .004, 7), (.165, .255, PALE, .009, 6), (.070, .165, OCHRE, .002, 8), (-.040, .070, CREAM, .008, 5),
             (-.135, -.040, TAN, .001, 7), (-.215, -.135, PALE, .007, 6), (-.305, -.215, BROWN, .003, 8), (-.50, -.305, OCHRE, .000, 5)]
    for i, (y0, y1, c, proud, waves) in enumerate(bands):
        rr = R+proud+.001
        ym = (y0+y1)/2
        region = [box("slab", [0, ym, 0], [1.3, y1-y0, 1.3], c)]
        for j, (yy, sgn) in enumerate(((y1, 1), (y0, -1))):
            if abs(yy) > .45: continue
            ring_r = math.sqrt(R*R-yy*yy); ph = rnd.uniform(0, 360)
            length = 2*math.pi*ring_r/waves
            region.append(grp(f"waves{j}", [grp("w", [ball("swell", [0, 0, ring_r], [r4(length*.82), .058, .20], c)], repeat=rad(waves, 0))], at=[0, yy, 0], rotate=[r4(rnd.uniform(-2.5, 2.5)), r4(ph), r4(rnd.uniform(-2.5, 2.5))]))
        globe.append(grp(f"band{i}", [ball("skin", [0, 0, 0], r4(2*rr), c), grp("region", region, mode="intersect")]))
    # a storm: an oval eye in a pale collar, on the front
    def spot(n, az, lat, w, h, proud, c):
        rot = [r4(-lat), r4(az), 0]
        return grp(n, [ball("skin", [0, 0, 0], r4(2*(R+proud)), c), grp("cut", [S("cylinder", "eye", [0, 0, .5], [w, 1.0, h], c, axis="z")], rotate=rot, mode="intersect")])
    def oval(n, az, lat, w, h, proud, c):
        eye = grp("eye", [cyl("disc", [0, 0, 0], .5, .9, c, axis="z")], at=[0, 0, .5], size=1)
        eye = grp("eye", [S("cylinder", "o", [0, 0, 0], [w, .9, h], c, rotate=[90, 0, 0])], at=[0, 0, .5])
        return grp(n, [ball("skin", [0, 0, 0], r4(2*(R+proud)), c), grp("cut", [eye], rotate=[r4(-lat), r4(az), 0], mode="intersect")])
    globe += [oval("storm_collar", 24, -11, .27, .155, .012, PALE), oval("storm", 24, -11, .215, .112, .016, RUST), oval("storm_eye", 24, -11, .105, .052, .020, RUST_L),
              oval("storm_small", -48, 17, .085, .055, .014, PALE), oval("storm_far", 185, 24, .15, .085, .013, RUST_L)]
    # the ring: flat, in three bands, grooves between them and one real gap crossed by thin webs
    tilt = [17, 0, -14]
    R1, R2, R3, R4_ = .635, .745, .915, 1.02
    def annulus(n, ri, ro, t, c, y=0.0, rd=.4): return ring(n, ro, ri, t, c, at=(0, y, 0), rd=rd)
    rg = [annulus("inner", R1, R2, .022, "#a98d6c"), annulus("main", R2+.012, R3, .034, "#e6d2a8"), annulus("outer", R3+.030, R4_, .028, "#c4a880"),
          annulus("join_in", R2-.01, R2+.022, .010, "#7d6650", rd=0), annulus("join_gap", R3-.01, R3+.04, .008, "#5d4c3c", rd=0),
          annulus("line_a", .665, .678, .032, "#8a7058", rd=.3), annulus("light", .792, .822, .040, "#f4e6c4", rd=.5),
          annulus("line_b", .866, .876, .042, "#b99c74", rd=.4), annulus("line_c", .975, .986, .034, "#e3d0a6", rd=.4)]
    ringg = [grp("ring", rg, at=[0, cy, 0], rotate=tilt)]
    pins = grp("pins", [grp("pin", [rod("rod", (0, 0, R-.02), (0, 0, R1+.012), .013, "#c8b48e", .4)], rotate=[0, a, 0]) for a in (100, 220, 340)], at=[0, cy, 0], rotate=tilt)
    CH, CH_D, CH_L = "#8f8a9c", "#57536a", "#c7c3d2"
    stand = [lathe("base", [0, .075, 0], [[.34, -.075], [.355, -.058], [.355, -.028], [.32, -.012], [.21, .010], [.19, .030], [.12, .048], [.075, .072], [.060, .075]], CH_D),
             ring("base_band", .362, .30, .026, CH_L, at=(0, .034, 0), rd=.6),
             lathe("post", [0, .245, 0], [[.062, -.11], [.040, -.075], [.032, 0], [.040, .05], [.062, .07], [.036, .09], [.036, .12]], CH),
             lathe("cradle", [0, cy-R-.015, 0], [[.040, -.055], [.085, -.030], [.135, .005], [.165, .032], [.158, .042]], CH_L),
             ball("seat", [0, cy, 0], r4(2*R+.004), CH_D, mode="sub")]
    about = "Mass: a ringed gas giant on a small turned stand. Cut: wavy band edges standing proud of each other, grooves and a dark gap in the ring. Added: storm spots, a wide tilted ring in three bands, three thin pins that carry it, a cradle, post and base."
    return about, old("planet"), [L("Ceramic", [grp("world", globe, at=[0, cy, 0], rotate=[7, 0, -10])], .4), L("Ceramic_ring", ringg, .5), L("Metal", stand+[pins], .3, 1)]

# ==================================================================== ICICLES
@design("icicles", "c02")
def icicles():
    ICE, ICE_L, ICE_D, SNOW, SNOW_D = "#cdebfc", "#e4f5ff", "#b0dbf5", "#f6f9fd", "#dde8f4"
    top = .93
    rnd = random.Random(21)
    k = []
    # the frozen lip they grow from: overlapping flat lumps, its underside uneven
    for i, (x, w, h, d, dz) in enumerate(((-.54, .28, .13, .23, .0), (-.36, .34, .15, .27, .015), (-.13, .36, .13, .25, -.01), (.10, .34, .17, .28, .01), (.33, .36, .13, .24, -.012), (.53, .26, .14, .22, .005))):
        k.append(ball(f"lip{i}", [x, top-.035, dz], [w, h, d], ICE_L, blend=.03))
    def icicle(n, x, z, length, r, lean=0.0, c=ICE):
        pts = []
        m = 9
        for i in range(m):
            f = i/(m-1)
            rr = r*((1-f)**.85*.93+.07)
            if 0 < i < m-2: rr *= (1.17 if i % 2 == 0 else .86)*rnd.uniform(.95, 1.06)
            wob = .006*math.sin(i*1.7+x*40)*(f > .1)
            pts.append((x+lean*f*f+wob, top-.045-length*f, z+wob*.6, max(.0052, rr)))
        return spl(n, pts, c, blend=.012)
    # x, z, length, root radius, lean
    for i, (x, z, ln, r, lean, c) in enumerate((
            (-.565, .010, .30, .034, -.012, ICE), (-.475, -.035, .17, .025, .0, ICE_D), (-.395, .030, .52, .052, .008, ICE), (-.322, .012, .34, .036, .018, ICE_L),
            (-.215, -.045, .22, .026, .0, ICE_D), (-.140, .025, .40, .040, -.006, ICE), (-.015, .005, .835, .068, .010, ICE), (.062, .040, .36, .034, .022, ICE_L),
            (.085, -.050, .27, .028, .0, ICE_D), (.205, .018, .48, .045, -.008, ICE), (.300, -.030, .15, .024, .0, ICE_D), (.385, .022, .70, .058, .006, ICE),
            (.445, .045, .25, .027, .014, ICE_L), (.545, -.008, .36, .038, .010, ICE))):
        k.append(icicle(f"icicle{i}", x, z, ln, r, lean, c))
    # short stubs and drips between them
    for i, (x, z, ln, r) in enumerate(((-.51, .06, .07, .022), (-.26, .06, .10, .020), (-.08, -.07, .12, .024), (.14, .075, .08, .022), (.25, -.065, .13, .019), (.49, -.05, .09, .021), (.01, .085, .06, .018))):
        k.append(icicle(f"stub{i}", x, z, ln, r, 0, ICE_L))
    snow = []
    for i, (x, w, h, d, y, dz) in enumerate(((-.55, .26, .12, .24, .000, .0), (-.38, .34, .18, .29, .022, .01), (-.17, .30, .13, .26, .004, -.01), (.02, .36, .20, .31, .024, .012),
                                             (.24, .30, .14, .26, .008, -.012), (.40, .32, .17, .28, .014, .006), (.56, .22, .11, .21, -.004, .0))):
        snow.append(ball(f"drift{i}", [x, top+y, dz], [w, h, d], SNOW, blend=.035))
    for i, (x, y, z, s) in enumerate(((-.45, -.008, .110, .085), (-.20, -.018, .112, .070), (.11, -.010, .128, .095), (.33, -.020, .108, .075), (-.02, -.022, -.125, .085), (.47, -.012, -.100, .07), (-.33, -.012, -.12, .08))):
        snow.append(ball(f"overhang{i}", [x, top+y, z], [s*1.5, s*.75, s], SNOW_D, blend=.028))
    snow.append(box("flat_under", [0, top-.14, 0], [1.6, .20, .5], SNOW_D, mode="sub", blend=.02))
    about = "Mass: a frozen lip with soft snow drifts heaped on it. Cut: the flat underside of the snow. Added: fourteen rippled icicles of clearly different length and thickness, some grown together, with short stubs between them."
    return about, old("icicles"), [L("Ice", [fine("ice", k, 3)], .12), L("Snow", snow, .9)]

def main(*what):
    for w in what:
        t, _, c = w.partition(":")
        for n, fn in FUN[t].items():
            if c and n != c: continue
            about, tags, layers = fn()
            d = ROOT / DIRS[t] / "candidates"
            (d / f"{n}.json").write_text(json.dumps({"about": about, "tags": tags, "layers": layers}), encoding="utf-8")
            print(t, n, count(layers), "shapes")
def count(x):
    if isinstance(x, list): return sum(count(q) for q in x)
    if "shapes" in x: return count(x["shapes"])
    if "children" in x: return count(x["children"])
    return 1

if __name__ == "__main__":
    main(*sys.argv[1:])
