"""Quality redo, batch ga_07: amplifier, clarinet, soccer_goal, golf_set, monitor, stethoscope, crib, birdbath, snowplow, theater.
python tools/designs/ga_07.py <type> [...]  writes candidates/c02.json (as the reference) and c03.json."""
import json, math, sys
from ga_01 import ROOT, S, box, cyl, ball, lathe, grp, lin, rad, L, rod, spl, ext, lz, write
from ga_04 import scaled
from ga_05 import smooth, chain

E = "everyday/props/"
def tags(D, hollow=(), **k):
    """The present tags, with `hollow` set as given and anything else in k replaced."""
    t = json.load(open(ROOT/D/"meta.json", encoding="utf8"))["tags"]
    t.update(k)
    for n, l in t["layers"].items():
        l.pop("hollow", None)
        if n in hollow: l["hollow"] = True
    return t
def ringx(n, at, ro, ri, w, c, axis="z", **k):
    return grp(n, [cyl("o", [0, 0, 0], ro, w, c, axis=axis, round=.3), cyl("i", [0, 0, 0], ri, w*3, c, axis=axis, mode="sub")], at=at, **k)


# ================================================================= amplifier
def amplifier(v):
    D = E+"instruments/amplifier"
    K, K2, K3, SV, BR, TW, TW2, TW3 = "#2a2b30", "#3a3b41", "#141518", "#c9ccd1", "#c8a878", "#8d7c64", "#b6a488", "#5d5040"
    if v == 3: K, K2, K3, TW, TW2, TW3 = "#35302c", "#4a423b", "#191715", "#7b7a72", "#a9a79c", "#4a4943"
    W, H, DP, Y = .52, .48, .26, .018
    zf = DP/2
    top = Y+H
    body = [box("cab", [0, Y+H/2, 0], [W, H, DP], K, round=.09),
            box("front_well", [0, Y+H/2-.006, zf], [W-.044, H-.056, .044], K3, mode="sub", round=.03),
            box("back_well", [0, Y+.19, -zf], [W-.07, .27, .19], K3, mode="sub", round=.03),
            box("back_top", [0, Y+H-.075, -zf-.002], [W-.06, .09, .012], K2, round=.15),
            box("back_low", [0, Y+.085, -zf+.035], [W-.07, .085, .016], K2, round=.1),
            grp("piping", [box("o", [0, Y+.195, zf-.016], [W-.04, .365, .016], "#d8cfba"), box("i", [0, Y+.195, zf-.016], [W-.056, .349, .05], "#d8cfba", mode="sub")]),
            box("panel", [0, Y+H-.074, zf-.018], [W-.046, .072, .02], "#232427", round=.1),
            box("panel_rail", [0, Y+H-.115, zf-.010], [W-.04, .010, .018], SV if v == 3 else K2, round=.3)]
    if v == 3: body += [grp("tolex", [box("s", [0, Y+H/2, 0], [.006, 2, 2], K2)], mode="seam", blend=.003, repeat=lin(2, 1, 1, W-.07, 0, 0))]
    py = Y+H-.074
    xs = [-.116, -.074, -.032, .010, .052, .094]
    steel = [grp("knobs", [cyl("skirt", [x, py, zf-.004], .0165, .008, SV, axis="z", round=.3) for x in xs]
                          + [cyl("cap", [x, py, zf+.006], .0125, .020, K3 if v == 2 else "#efe6cf", axis="z", round=.35) for x in xs]
                          + [box("mark", [x, py+.007, zf+.017], [.003, .009, .004], SV) for x in xs]),
             grp("jacks", [ringx("nut", [x, py, zf-.004], .016, .007, .010, BR) for x in (-.208, -.165)] + [cyl("hole", [x, py, zf-.009], .0075, .006, K3, axis="z") for x in (-.208, -.165)]),
             box("switch_plate", [.205, py, zf-.006], [.034, .040, .008], SV, round=.2), box("switch", [.205, py, zf+.002], [.020, .028, .012], "#d8372c", round=.3),
             cyl("pilot", [.160, py, zf-.004], .008, .012, "#e8543c", axis="z", round=.6),
             box("logo_plate", [.143, py+.020, zf-.008], [.050, .010, .006], SV, round=.3)]
    # corner caps: three plates on each front and back corner
    for sy, yy in (("top", top), ("low", Y)):
        d = -1 if sy == "top" else 1
        for sz_, z in (("f", zf), ("b", -zf)):
            e = -1 if sz_ == "f" else 1
            steel.append(grp(f"corner_{sy}_{sz_}", [box("face", [W/2-.015, yy+d*.015, z+e*.001], [.033, .033, .006], BR, round=.55),
                                                  box("side", [W/2-.001, yy+d*.015, z+e*.015], [.006, .033, .033], BR, round=.55),
                                                  box("cap", [W/2-.015, yy+d*.001, z+e*.015], [.033, .006, .033], BR, round=.55)], mirror="x"))
    hz = 0
    hp = smooth([(-.095, top+.006), (-.070, top+.030), (-.035, top+.046), (.035, top+.046), (.070, top+.030), (.095, top+.006)], 4)
    steel += [grp("handle", [rod(f"h{i}", (a[0], a[1], hz), (b[0], b[1], hz), .011, K3) for i, (a, b) in enumerate(zip(hp, hp[1:]))]),
              grp("handle_ends", [box("strap", [.108, top+.004, 0], [.050, .010, .034], BR, round=.3), cyl("screw", [.120, top+.010, 0], .006, .005, SV, round=.5)], mirror="x"),
              grp("back_screws", [cyl("s", [.20, y, -zf-.006], .007, .006, SV, axis="z", round=.5) for y in (top-.045, top-.105, Y+.04)], mirror="x"),
              grp("back_plate", [box("plate", [0, top-.075, -zf-.008], [.13, .045, .006], SV, round=.2), cyl("a", [-.035, top-.075, -zf-.012], .008, .006, K3, axis="z"),
                                 cyl("b", [0, top-.075, -zf-.012], .008, .006, K3, axis="z"), box("c", [.038, top-.075, -zf-.011], [.022, .022, .006], K3, round=.2)]),
              ringx("speaker_frame", [0, Y+.195, -.045], .125, .105, .02, "#6c7077"), cyl("magnet", [0, Y+.195, -.04], .055, .07, "#55585e", axis="z", round=.15),
              grp("spokes", [box("s", [0, 0, 0], [.23, .018, .012], "#6c7077")], at=[0, Y+.195, -.05]), box("spoke_v", [0, Y+.195, -.05], [.018, .23, .012], "#6c7077")]
    # ---- grille cloth: woven tweed, ribs both ways
    gw, gh, gy, gz = W-.058, .346, Y+.195, zf-.022
    cloth = [box("backing", [0, gy, gz-.004], [gw+.012, gh+.012, .014], TW),
             box("warp", [0, gy, gz+.003], [.0052, gh, .006], TW2, repeat=lin(33, 1, 1, gw/33, 0, 0)),
             box("weft", [0, gy, gz+.0022], [gw, .0045, .0045], TW3, repeat=lin(1, 29, 1, 0, gh/29, 0))]
    feet = [grp("feet", [cyl("f", [.20, .011, .085], .022, .022, K3, round=.35, mirror="xz")])]
    write(D, f"c0{v}", "Guitar combo amplifier: black covered cabinet with recessed front, control panel with six knobs, two jacks and a red switch, woven tweed grille in a pale piping, leather handle, metal corners, open back with speaker.",
          tags(D, hollow=("Plywood",)), [L("Plywood", body+feet, .75), L("Cloth", cloth, .95), L("Steel", steel, .35, .7)])


# ================================================================= clarinet
def clarinet(v):
    D = E+"instruments/clarinet"
    EB, EB2, SV, SV2, CA, RB = "#24232a", "#3a3942", "#d4d6da", "#9fa3aa", "#d9b66a", "#151517"
    Y = .045   # foot of the bell
    wood = [lathe("bell", [0, Y, 0], [[.040, 0], [.0425, .006], [.034, .022], [.024, .050], [.0185, .085], [.0175, .105]], EB),
            cyl("bell_bore", [0, Y, 0], .031, .05, RB, mode="sub"),
            lathe("lower_joint", [0, Y, 0], [[.0165, .10], [.0165, .33], [.019, .335], [.019, .355], [.0155, .36]], EB),
            lathe("upper_joint", [0, Y, 0], [[.0155, .35], [.0155, .515], [.018, .52]], EB),
            lathe("barrel", [0, Y, 0], [[.018, .515], [.0205, .53], [.0205, .555], [.018, .578]], EB),
            lathe("mouthpiece", [0, Y, 0], [[.0165, .575], [.0165, .60], [.013, .63], [.009, .652], [.004, .662]], RB),
            box("beak", [0, Y+.668, -.025], [.06, .07, .03], RB, rotate=[24, 0, 0], mode="sub")]
    rings = [(.004, .0435, .008), (.103, .0195, .011), (.118, .0185, .006), (.338, .0205, .009), (.356, .0185, .007), (.515, .020, .009), (.578, .019, .008), (.598, .018, .006)]
    steel = [grp(f"ring{i}", [cyl("o", [0, 0, 0], r, h, SV, round=.35), cyl("i", [0, 0, 0], r-.006, h*3, SV, mode="sub")], at=[0, Y+y, 0]) for i, (y, r, h) in enumerate(rings)]
    Z = .0165
    def cup(n, x, y, r=.0095, z=Z+.006): return grp(n, [cyl("pad", [0, 0, -.003], r*.8, .008, SV2, axis="z"), cyl("cup", [0, 0, .001], r, .006, SV, axis="z", round=.6)], at=[x, Y+y, z])
    def lever(n, pts, r=.0036): return grp(n, [rod(f"l{i}", (a[0], Y+a[1], a[2]), (b[0], Y+b[1], b[2]), r, SV) for i, (a, b) in enumerate(zip(pts, pts[1:]))])
    def post(n, x, y): return rod(n, (x*.4, Y+y, .006), (x, Y+y, Z+.004), .0038, SV2)
    for i, (x, y) in enumerate([(0, .485), (0, .452), (0, .418), (0, .285), (0, .250), (0, .212)]):
        steel += [ringx(f"tonehole{i}", [x, Y+y, Z], .0088, .0042, .006, SV)]
    for i, (x, y, r) in enumerate([(.016, .468, .008), (-.017, .404, .009), (.017, .372, .009), (-.017, .235, .009), (.015, .178, .0125), (-.012, .145, .0125), (.006, .128, .010)]):
        steel.append(cup(f"key{i}", x, y, r, Z+.002 if abs(x) > .01 else Z+.005))
    rods = [("long", -.016, .30, .50), ("long2", .016, .19, .37), ("low", -.017, .13, .235), ("up", .015, .40, .51)]
    for n, x, a, b in rods:
        steel += [lever(n, [(x, a, Z+.006), (x, b, Z+.006)]), post(n+"_p0", x, a), post(n+"_p1", x, b), post(n+"_p2", x, (a+b)/2)]
    steel += [lever("throat_a", [(-.004, .520, .020), (-.002, .500, .026), (-.010, .478, .022)], .0048), lever("throat_b", [(.016, .50, .022), (.008, .515, .024)], .004),
              lever("side1", [(-.016, .33, .022), (-.026, .345, .022), (-.026, .385, .020), (-.014, .40, .02)]),
              lever("side2", [(.016, .30, .022), (.027, .315, .022), (.028, .365, .022), (.016, .38, .02)], .004),
              box("spatula1", [-.024, Y+.305, .022], [.011, .040, .008], SV, round=.6, rotate=[0, 0, 14]), box("spatula2", [-.026, Y+.262, .021], [.011, .036, .008], SV, round=.6, rotate=[0, 0, -10]),
              box("pinky1", [.026, Y+.165, .020], [.012, .038, .008], SV, round=.6, rotate=[0, 0, -20]), box("pinky2", [.029, Y+.128, .018], [.012, .030, .008], SV, round=.6, rotate=[0, 0, 18]),
              lever("pinky_arm", [(.016, .19, .022), (.028, .175, .022), (.028, .14, .02)]),
              # register key and thumb rest behind
              lever("register", [(0, .475, -.022), (0, .525, -.022)], .004), cup("thumb_ring", 0, .46, .008, -Z-.001), box("thumb_rest", [0, Y+.26, -.022], [.014, .030, .016], SV2, round=.4),
              box("ligature_screw", [.020, Y+.612, -.008], [.010, .022, .008], SV, round=.4)]
    steel += [grp("ligature", [cyl("o", [0, 0, 0], .0172, .030, SV, round=.2), cyl("i", [0, 0, 0], .0125, .1, SV, mode="sub")], at=[0, Y+.612, 0])]
    cane = [ext("reed", [(-.0090, Y+.588), (.0090, Y+.588), (.0075, Y+.650), (.0045, Y+.660), (-.0045, Y+.660), (-.0075, Y+.650)], -.0175, -.0090, CA, axis="z", soft=.002)]
    stand = [lathe("cone", [0, 0, 0], [[.034, .020], [.038, .030], [.030, .045], [.022, .075], [.015, .095]], "#2b2c31"), cyl("hub", [0, .024, 0], .030, .022, "#3c3e44", round=.3)]
    n = 5 if v == 2 else 3
    for i in range(n):
        a = math.radians(90+360*i/n+(0 if v == 2 else 0))
        e = (.118*math.cos(a), .010, .118*math.sin(a))
        stand += [rod(f"leg{i}", (0, .026, 0), e, .0068, "#77797f" if v == 2 else "#3c3e44"), ball(f"foot{i}", list(e), [.022, .018, .022], RB)]
    t = tags(D, hollow=("Ebony", "Steel"), parts={"stand": {"layers": ["Steel_stand"], "joint": "loose"}})
    t["layers"]["Steel_stand"] = {"material": "steel", "hollow": True}
    write(D, f"c0{v}", f"B flat clarinet upright on a {n}-leg peg stand: flared bell, two joints, barrel and mouthpiece with reed and ligature, silver tenon rings, ring keys, padded cups, long key rods on posts.",
          t, [L("Ebony", wood, .25), L("Steel", steel, .25, .9), L("Cane", cane, .7), L("Steel_stand", stand, .4, .6)])


# ================================================================= soccer goal
def soccer_goal(v):
    D = E+"toys/soccer_goal"
    W, W2, NET = "#f4f4f1", "#c7c9cc", "#e9e9e4"
    if v == 3: W, W2, NET = "#f4f4f1", "#e2574c", "#d9dce0"
    X, H, R = 1.46, 1.80, .048     # half width, crossbar height, tube radius
    zf, zt, zb = .55, .02, -.62    # front posts, back of the top bar, rear bottom bar
    def tube(n, pts, r=R, c=W): return grp(n, [rod(f"t{i}", a, b, r, c, round=0) for i, (a, b) in enumerate(zip(pts, pts[1:]))]+[ball(f"j{i}", list(p), 2*r, c) for i, p in enumerate(pts)])
    side = [(X, R, zf), (X, H, zf), (X, H, zt+.10), (X, H-.025, zt+.035), (X, H-.09, zt-.01), (X, R, zb)]
    frame = [grp("sides", [tube("side", side), tube("ground", [(X, R, zf), (X, R, zb)])], mirror="x"),
             tube("crossbar", [(-X, H, zf), (X, H, zf)]), tube("rear_bottom", [(-X, R, zb), (X, R, zb)])]
    if v == 3: frame += [grp("bands", [cyl("b", [X, y, zf], R+.006, .14, W2) for y in (.35, .80, 1.25)], mirror="x")]
    else: frame += [tube("rear_top", [(-X, H-.09, zt-.01), (X, H-.09, zt-.01)], .030), grp("clips", [cyl("c", [X, y, zf-.035], .018, .06, W2) for y in (.25, .7, 1.15, 1.6)], mirror="x")]
    P, t = .155, .017
    # back net on the slanting plane
    y0, z0, y1, z1 = R, zb, H-.09, zt-.01
    ln = math.hypot(y1-y0, z1-z0); tilt = math.degrees(math.atan2(z1-z0, y1-y0))
    nx, ny = round(2*X/P), round(ln/P)
    back = grp("back", [box("up", [0, 0, 0], [t, ln, t], NET, repeat=lin(nx-1, 1, 1, 2*X/nx, 0, 0)),
                        box("across", [0, 0, 0], [2*X, t, t], NET, repeat=lin(1, ny-1, 1, 0, ln/ny, 0))], at=[0, (y0+y1)/2, (z0+z1)/2], rotate=[tilt, 0, 0])
    # roof strip
    top = grp("roof", [box("along", [0, H-.02, (zf+zt+.05)/2], [t, t, zf-zt-.02], NET, repeat=lin(nx-1, 1, 1, 2*X/nx, 0, 0)),
                       box("across", [0, H-.02, (zf+zt+.05)/2], [2*X, t, t], NET, repeat=lin(1, 1, 3, 0, 0, .14))])
    lip = grp("roof_lip", [box("run", [0, H-.055, zt+.02], [t, t, .10], NET, rotate=[38, 0, 0], repeat=None)] if False else
              [box("run", [x, H-.055, zt+.025], [t, t, .12], NET, rotate=[38, 0, 0]) for x in [(-X+2*X*i/nx) for i in range(1, nx)]])
    prof = [(zf, R), (zf, H-.01), (zt+.08, H-.01), (zt-.01, H-.09), (zb, R)]
    sides = grp("sides", [grp("grid", [box("up", [X, H/2, (zf+zb)/2], [t, H, t], NET, repeat=lin(1, 1, 7, 0, 0, P)),
                                       box("across", [X, H/2, (zf+zb)/2], [t, t, zf-zb], NET, repeat=lin(1, round(H/P)-1, 1, 0, H/round(H/P), 0))]),
                          ext("clip", prof, X-.05, X+.05, NET, mode="intersect")], mirror="x")
    write(D, f"c0{v}", "Soccer goal of white steel tube: posts and crossbar, short top return bars bending down into slanting back stays, ground frame, square mesh net on back, roof and both sides" + (", red banded posts." if v == 3 else "."),
          tags(D, hollow=("Steel",)), [L("Steel", frame, .35, .3), L("Rope", [back, top, sides], .9)])


# ================================================================= golf set
def golf_set(v):
    D = E+"toys/golf_set"
    K, K2, SV, SV2, W, GR, GR2, TEE = "#1c1d22", "#34363d", "#c9ccd2", "#8e9299", "#f7f7f2", "#4f9a2f", "#76bd3c", "#4fb53a"
    if v == 3: K, K2, TEE = "#24386f", "#35508f", "#d6402f"
    # head: heel at x 0, toe towards -x, face +z
    head = [grp("shell", [S("sphere", "dome", [-.062, .028, -.022], [.150, .086, .116], K),
                          box("sole", [-.062, -.025, -.02], [.3, .05, .3], K, mode="sub", blend=.006),
                          box("face_cut", [-.06, .03, .053], [.3, .2, .07], SV2, mode="sub", blend=.003)]),
            grp("insert", [S("sphere", "dome", [-.062, .028, -.022], [.140, .078, .112], SV2), box("slab", [-.064, .032, .018], [.112, .056, .012], SV2, mode="intersect", round=.3)], at=[0, 0, .001]),
            box("lines", [-.064, .032, .0245], [.070, .0028, .004], K2, mode="sub", repeat=lin(1, 6, 1, 0, .0075, 0)),
            grp("sole_line", [S("sphere", "s", [-.062, .028, -.022], [.152, .030, .118], SV)], mode="seam", blend=.003),
            box("crown_mark", [-.062, .070, -.008], [.006, .008, .016], W, round=.5)]
    ang = math.radians(61 if v == 2 else 68)
    u = (math.cos(ang), math.sin(ang), -.08)
    h0 = (-.004, .040, -.008)
    P = lambda s: (h0[0]+u[0]*s, h0[1]+u[1]*s, h0[2]+u[2]*s)
    head += [rod("hosel", (-.022, .030, -.01), P(.055), .0135, K), rod("ferrule", P(.052), P(.10), .0115, K)]
    steel = [rod("shaft_low", P(.09), P(.45), .0095, SV, round=0), rod("shaft_up", P(.45), P(.80), .0112, SV, round=0),
             rod("collar", P(.100), P(.114), .0128, SV), rod("step1", P(.44), P(.46), .0118, SV2), rod("step2", P(.60), P(.612), .0122, SV2)]
    grip = [rod("grip", P(.79), P(1.04), .0145, K2, round=.3), rod("butt", P(1.035), P(1.052), .0165, K), rod("grip_end", P(.782), P(.80), .0155, K)]
    grip += [rod(f"wrap{i}", P(.82+.035*i), P(.826+.035*i), .0152, K) for i in range(6)]
    bx, by, bz, br = -.082, .072, .058, .0245
    # dimples: rings of small balls sunk into the cover
    dim = []
    N = 9
    for i in range(1, N):
        th = math.pi*i/N; rr, yy = math.sin(th)*br*1.02, math.cos(th)*br*1.02
        n = max(5, round(2*math.pi*rr/.0100))
        dim.append(grp(f"ring{i}", [ball("d", [0, 0, 0], .0064, "#d9dad4")], at=[0, yy, 0], repeat=rad(n, rr)))
    ball_ = [grp("ball", [ball("cover", [0, 0, 0], 2*br, W), grp("dimples", dim, mode="sub", blend=.0012),
                          ball("pole", [0, br*1.02, 0], .0064, "#d9dad4", mode="sub", blend=.0012)], at=[bx, by, bz]),
             lathe("tee", [bx, 0, bz], [[.009, .004], [.0068, .014], [.0068, .034], [.012, .046], [.013, .049]], TEE),
             ball("tee_cup", [bx, .052, bz], [.020, .012, .020], TEE, mode="sub")]
    grass = [lathe("turf", [bx, 0, bz], [[.033, 0], [.028, .004], [.014, .007], [0, .008]], GR)]
    for k, (n, r, h, lean, c) in enumerate([(11, .026, .016, 40, GR2), (7, .016, .018, 25, GR), (12, .030, .010, 60, GR)]):
        for i in range(n):
            a = 2*math.pi*(i+.37*k)/n
            x, z = bx+r*math.cos(a), bz+r*math.sin(a)
            e = math.tan(math.radians(lean))*h
            grass.append(spl(f"blade{k}_{i}", [(x*25, .1, z*25, .12), ((x+e*.4*math.cos(a))*25, h*14, (z+e*.4*math.sin(a))*25, .11), ((x+e*math.cos(a))*25, h*25*(1+.2*(i % 3-1)), (z+e*math.sin(a))*25, .10)], c))
    n_ = len(grass)-1
    grass = [grass[0], grp("blades", grass[1:], size=.04)]
    write(D, f"c0{v}", "Golf driver resting on its sole with the shaft raised: domed head with grey grooved face, ferrule, steel shaft, wrapped grip; a dimpled white ball on a tee in a tuft of grass before the face.",
          tags(D, hollow=("Wood", "Steel", "Rubber")), [L("Wood", head, .25), L("Steel", steel, .25, .9), L("Rubber", grip, .85), L("Plastic", ball_, .35), L("Grass", grass, .9)])


# ================================================================= monitor
def monitor(v):
    D = E+"tech/monitor"
    AL, AL2, AL3, BZ, K = "#d3d6da", "#aeb2b8", "#8c9097", "#101114", "#35373d"
    if v == 3: AL, AL2, AL3 = "#4b4e56", "#3b3e45", "#2c2e34"
    W, k = .60, .60/411                       # reference pixel to metres
    X = lambda p: (p-256.5)*k
    Y = lambda p: (433-p)*k
    def pl(pts): return [(X(a), Y(b)) for a, b in pts]
    case = [box("front", [0, (Y(88)+Y(379))/2, 0], [W, Y(88)-Y(379), .024], AL, round=.3),
            box("bezel_well", [0, (Y(88)+Y(338))/2, .016], [W+.05, Y(88)-Y(338)+.004, .016], BZ, mode="sub"),
            grp("bezel", [box("b", [0, (Y(89)+Y(339))/2, .004], [W-.004, Y(89)-Y(339), .014], BZ, round=.12)]),
            box("screen_well", [0, (Y(104)+Y(323))/2, .016], [X(446)-X(66), Y(104)-Y(323), .014], BZ, mode="sub"),
            S("sphere", "back_bulge", [0, Y(225), -.028], [W*.86, .29, .056], AL),
            box("camera", [0, Y(96), .012], [.008, .008, .004], K, round=.8),
            grp("chin_line", [box("c", [0, Y(338.5), .0115], [W-.004, .003, .002], AL3)]),
            grp("vents", [box("v", [0, 0, 0], [.012, .004, .02], K)], at=[0, Y(92), -.012], repeat=lin(14, 1, 1, .022, 0, 0)),
            box("port_bay", [.0, Y(300), -.052], [.17, .05, .03], AL2, round=.25),
            grp("ports", [box("p", [0, 0, 0], [.014, .007, .008], K)], at=[0, Y(300), -.067], repeat=lin(5, 1, 1, .028, 0, 0)),
            cyl("power", [-.24, Y(355), -.012], .010, .008, AL3, axis="z", round=.4)]
    # stand: bent aluminium blade and foot plate
    case += [ext("neck", [(-.030, .006), (-.012, .006), (-.012, Y(372)), (-.034, Y(300)), (-.052, Y(300)), (-.052, .10)], X(212), X(301), AL, soft=.005),
             grp("neck_waist", [cyl("c", [X(195), .04, -.02], .030, .3, AL, axis="z")], mode="sub", mirror="x") if False else
             ext("flare", pl([(212, 410), (301, 410), (312, 431), (201, 431)]), -.036, -.008, AL, axis="z", soft=.004),
             ext("foot", [(X(192), -.085), (X(321), -.085), (X(321), .058), (X(315), .066), (X(198), .066), (X(192), .058)], 0, .012, AL, axis="y", soft=.004),
]
    case[-3:-2] = [grp("neck_holed", [case[-3], cyl("cable_hole", [0, .062, -.03], .014, .1, K, axis="z", mode="sub")])]
    # ---- picture: sky is the glass, the land stands proud of it
    sl, sr, st, sb = X(66), X(446), Y(104), Y(323)
    glass = [box("sky", [0, (st+sb)/2, .0105], [sr-sl+.002, st-sb+.002, .003], "#8fbfe6"),
             box("haze", [0, Y(190), .0118], [sr-sl, .075, .0012], "#e4f1fb")]
    def poly(n, pts, z, c): return ext(n, pl(pts), .010, z, c, axis="z")
    def cloud(n, x, y, s): return grp(n, [cyl("a", [X(x), Y(y), .0112], 9*s*k, .003, "#ffffff", axis="z"), cyl("b", [X(x+11*s), Y(y-5*s), .0112], 11*s*k, .003, "#ffffff", axis="z"),
                                          cyl("c", [X(x+24*s), Y(y+1), .0112], 8*s*k, .003, "#ffffff", axis="z"), box("base", [X(x+12*s), Y(y+5*s), .0112], [30*s*k, 8*s*k, .003], "#f2f7fb", round=.8)])
    pic = [cloud("cloud1", 135, 140, 1.4), cloud("cloud2", 300, 128, 1.1), cloud("cloud3", 385, 142, .9), poly("mount_far", [(150, 235), (228, 162), (300, 235)], .0122, "#7288a8"), poly("mount_main", [(196, 235), (262, 156), (345, 235)], .0126, "#566c8c"),
           poly("snow_far", [(207, 184), (228, 162), (252, 185), (240, 182), (230, 192), (220, 181)], .0130, "#eef3f8"),
           poly("snow_main", [(238, 185), (262, 156), (292, 186), (277, 182), (266, 198), (252, 180)], .0132, "#f7fafc"),
           poly("hill_l", [(120, 205), (200, 212), (262, 236), (120, 236)], .0134, "#44704a"), poly("hill_r", [(262, 236), (330, 200), (420, 190), (420, 236)], .0136, "#3b6444"),
           poly("water", [(66, 236), (446, 236), (446, 323), (66, 323)], .0118, "#6f97b4"),
           poly("reflect_mount", [(215, 250), (310, 250), (265, 296)], .0124, "#a9bfd0"), poly("reflect_snow", [(248, 278), (282, 278), (265, 296)], .0126, "#e3edf4"),
           poly("reflect_l", [(66, 242), (215, 242), (175, 262), (120, 290), (66, 300)], .0128, "#35573d"), poly("reflect_r", [(300, 242), (446, 242), (446, 298), (390, 280), (340, 258)], .0130, "#3b5c43"),
           poly("shore_l", [(66, 232), (190, 234), (218, 242), (150, 250), (66, 264)], .0142, "#a9a640"), poly("shore_r", [(300, 232), (446, 232), (446, 246), (380, 244), (330, 240)], .0140, "#8d9443")]
    def fir(n, x, base, h, w, c, z):
        return grp(n, [ext(f"t{i}", pl([(x-w*(1-.22*i), base-h*(.27*i)), (x+w*(1-.22*i), base-h*(.27*i)), (x, base-h*(.27*i+.46))]), .010, z, c, axis="z") for i in range(3)])
    trees = [(78, 240, 105, 14), (97, 240, 92, 13), (118, 238, 126, 17), (141, 236, 98, 13), (160, 236, 76, 12), (186, 237, 62, 11), (205, 236, 42, 9),
             (432, 236, 90, 14), (412, 236, 72, 12), (394, 238, 82, 13), (374, 236, 60, 10), (355, 234, 50, 9), (338, 233, 36, 8)]
    pic += [fir(f"fir{i}", x, b, h, w, "#2f5a34" if i % 2 else "#3d6d3c", .0150+.0002*(i % 3)) for i, (x, b, h, w) in enumerate(trees)]
    pic += [fir(f"mirror{i}", x, b+8, -h*.55, w*.9, "#2b4a36", .0134) for i, (x, b, h, w) in enumerate(trees[:10:2])]
    pic += [ball(f"rock{i}", [X(x), Y(y), .012], [a*k, b*k, .009], c) for i, (x, y, a, b, c) in enumerate([(356, 314, 40, 20, "#7a6a52"), (388, 309, 26, 17, "#918068"), (415, 317, 34, 14, "#665a48"), (336, 320, 18, 10, "#86765e")])]
    if v == 3:
        pic = [p for p in pic if not p["name"].startswith(("fir", "mirror"))] + [ball("sun", [X(380), Y(150), .011], [.045, .045, .006], "#ffd84a")]
    write(D, f"c0{v}", "All-in-one style desktop monitor: black framed screen over a brushed metal chin, curved stand blade on a flat foot, ports behind; the screen shows a lake with fir banks and snowy peaks in shallow relief.",
          tags(D, hollow=("Plastic",)), [L("Plastic", case+[grp("picture", pic)], .35), L("Clear_glass", glass, .1)])


# ================================================================= stethoscope
def stethoscope(v):
    D = E+"tech/stethoscope"
    T, T2, SV, SV2, EAR = "#23252b", "#454852", "#cfd2d7", "#8f949c", "#f1ede2"
    if v == 3: T, T2 = "#2460b8", "#4a85d8"
    k = .00125
    def P(px, py, h): return (round((px-262)*k, 4), h, round((py-256)*k, 4))
    R, r = .0082, .0052
    def path(n, pts, rr, c, n_=5):
        q = smooth([P(a, b, h) for a, b, h in pts], n_)
        return grp(n, [rod(f"l{i}", a, b, rr, c) for i, (a, b) in enumerate(zip(q, q[1:]))])
    j = .0092
    rubber = [path("arm_l", [(181, 172, j), (163, 200, j), (150, 236, j), (153, 258, j), (166, 270, j)], R, T),
              path("arm_r", [(280, 214, j), (254, 236, j), (222, 262, j), (192, 272, j), (166, 270, j)], R, T),
              path("main", [(166, 270, j), (138, 296, R), (117, 340, R), (112, 385, R), (135, 418, R), (185, 440, R), (240, 441, R), (288, 420, R),
                            (318, 388, R), (324, 348, R), (306, 317, R), (270, 300, R), (232, 304, R), (200, 325, R), (188, 357, R), (197, 392, R),
                            (228, 413, .022), (270, 427, .022), (318, 414, R), (355, 383, R), (374, 345, .013), (384, 322, .018)], R*1.05, T),
              ball("yoke", list(P(166, 270, j)), [.028, .019, .030], T),
              grp("cuffs", [rod("l", P(186, 165, j), P(174, 184, j), .0095, T2), rod("r", P(287, 209, j), P(268, 224, j), .0095, T2)]),
              grp("ear_tips", [S("sphere", "a", list(P(304, 76, .013)), [.030, .024, .024], EAR, rotate=[0, -20, 0]), ball("a_neck", list(P(295, 73, .011)), .016, EAR),
                               S("sphere", "b", list(P(327, 87, .013)), [.030, .024, .024], EAR, rotate=[0, -40, 0]), ball("b_neck", list(P(336, 92, .011)), .016, EAR)])]
    steel = [path("ear_l", [(295, 73, .010), (266, 71, .009), (240, 82, .009), (216, 110, .009), (196, 148, .009), (182, 174, j)], r, SV),
             path("ear_r", [(335, 90, .010), (356, 100, .009), (363, 118, .009), (352, 147, .009), (326, 180, .009), (300, 198, .009), (279, 215, j)], r, SV),
             path("spring", [(180, 180, .008), (179, 200, .006), (190, 222, .006), (213, 236, .006), (238, 236, .006), (262, 226, .006), (274, 218, .008)], r*.85, SV),
             rod("band_l", P(246, 80, .009), P(238, 85, .009), r*1.25, SV2), rod("band_r", P(318, 185, .009), P(308, 193, .009), r*1.25, SV2),
             rod("stem", P(380, 328, .017), P(392, 305, .017), .0075, SV), rod("stem_nut", P(382, 324, .018), P(386, 317, .018), .0105, SV2)]
    cx, cz = P(394, 298, 0)[0], P(394, 298, 0)[2]
    steel += [lathe("bell", [cx, 0, cz], [[.046, 0], [.050, .005], [.047, .012], [.034, .016], [.030, .026], [.033, .030], [.031, .036]], SV),
              ringx("rim", [cx, .006, cz], .0515, .044, .009, SV2, axis="y"),
              cyl("face_well", [cx, .037, cz], .022, .008, SV2, mode="sub"),
              ringx("black_ring", [cx, .0345, cz], .023, .0185, .006, T, axis="y"),
              ball("boss", [cx, .032, cz], [.018, .010, .018], SV)]
    write(D, f"c0{v}", "Stethoscope lying curled: two chrome ear tubes with white tips and a leaf spring, rubber Y tubing coiled in a loop, round two-step chest piece.",
          tags(D, hollow=("Rubber", "Steel")), [L("Rubber", rubber, .45), L("Steel", steel, .2, .9)])


# ================================================================= crib
def crib(v):
    D = E+"furniture/crib"
    W0, W1, W2, MT, MT2, BL, BL2 = "#a9662f", "#b9763b", "#7c4720", "#f4f1e9", "#d8d4ca", "#6fa8d6", "#4e86b8"
    if v == 3: W0, W1, W2 = "#efece2", "#f7f4ec", "#c9c4b6"
    X, Z, p = .665, .345, .062
    wood, cloth = [], []
    post = grp("post", [box("shaft", [X, .50, Z], [p, 1.0, p], W0, round=.14), box("cap", [X, 1.004, Z], [p+.008, .012, p+.008], W2, round=.3)], mirror="xz")
    wood.append(post)
    # ---- end boards: arched crown on top, rail, slats, bottom rail
    a = smooth([(-Z-.045, .975), (-Z+.03, .985), (-.20, 1.045), (-.09, 1.10), (0, 1.115), (.09, 1.10), (.20, 1.045), (Z-.03, .985), (Z+.045, .975)], 4)
    end = [grp("crown", [ext(f"seg{i}", [(a0[0], .90), (a1[0], .90), (a1[0], a1[1]), (a0[0], a0[1])], X-.022, X+.022, W1) for i, (a0, a1) in enumerate(zip(a, a[1:]))]),
           grp("cap_mould", [rod(f"m{i}", (X, a0[1], a0[0]), (X, a1[1], a1[0]), .027, W0) for i, (a0, a1) in enumerate(zip(a, a[1:]))]),
           box("panel_cut", [X+.025, .975, 0], [.014, .075, .40], W0, mode="sub", round=.4),
           box("under_rail", [X, .895, 0], [.052, .045, 2*Z], W0, round=.15),
           box("low_rail", [X, .295, 0], [.040, .095, 2*Z], W0, round=.12),
           box("slat", [X, .595, 0], [.022, .56, .040], W1, round=.35, repeat=lin(1, 1, 6, 0, 0, .097))]
    wood.append(grp("end", end, mirror="x"))
    for n, z, top in (("front", Z, .90), ("back", -Z, .955)):
        wood += [box(f"{n}_top", [0, top, z], [2*X, .052, .046], W0, round=.3), box(f"{n}_low", [0, .295, z], [2*X, .095, .040], W0, round=.12),
                 box(f"{n}_slat", [0, (top+.33)/2, z], [.040, top-.34, .022], W1, round=.35, repeat=lin(13, 1, 1, .092, 0, 0))]
    wood += [grp("screws", [cyl("s", [X, .295, Z+.030], .009, .006, W2, axis="z", round=.5)], mirror="x"),
             box("base_boards", [0, .295, 0], [.12, .025, 2*Z-.02], W2, repeat=lin(8, 1, 1, .17, 0, 0))]
    cloth += [box("mattress", [0, .405, 0], [2*X-.075, .155, 2*Z-.062], MT, round=.28),
              grp("piping", [box("low", [0, .345, 0], [1.4, .008, .8], MT2), box("high", [0, .465, 0], [1.4, .008, .8], MT2)], mode="seam", blend=.008)]
    if v == 3:
        cloth += [box("pillow", [-.44, .515, 0], [.26, .075, .42], MT, round=.9),
                  box("blanket", [.17, .493, 0], [.80, .045, 2*Z-.052], BL, round=.5), box("fold", [-.215, .512, 0], [.11, .032, 2*Z-.052], MT, round=.8),
                  grp("quilt", [box("x", [.17, .52, 0], [.01, .04, .8], BL2, repeat=lin(4, 1, 1, .17, 0, 0)), box("z", [.17, .52, 0], [.8, .04, .01], BL2, repeat=lin(1, 1, 3, 0, 0, .16))], mode="seam", blend=.008)]
    write(D, f"c0{v}", "Baby crib: four square posts, arched end boards with a moulded crown over slats, slatted long sides with the front rail lower, deep piped mattress" + (", pillow and quilted blue blanket, white paint." if v == 3 else ", warm wood."),
          tags(D, hollow=("Cotton",)), [L("Lumber", wood, .5), L("Cotton", cloth, .95)])


# ================================================================= birdbath
def birdbath(v):
    D = E+"garden/birdbath"
    ST, ST2, ST3, HI = "#bdb4a0", "#a49b88", "#857d6c", "#cbc3b0"
    if v == 3: ST, ST2, ST3, HI = "#b4b5b0", "#9b9d99", "#7d807d", "#c4c5c0"
    R = .34
    stone = [lathe("plinth", [0, 0, 0], [[.200, 0], [.205, .012], [.205, .050], [.192, .062], [.170, .066], [.176, .082], [.162, .096], [.130, .10]], ST),
             lathe("stem", [0, 0, 0], [[.135, .095], [.098, .135], [.072, .150], [.084, .165], [.070, .180], [.088, .215], [.108, .26], [.100, .31], [.068, .355], [.058, .37],
                                       [.054, .45], [.060, .50], [.080, .51], [.062, .525], [.076, .545], [.070, .56]], ST),
             lathe("bowl", [0, 0, 0], [[.075, .555], [.155, .575], [.255, .605], [.310, .645], [.325, .665], [.318, .675], [R, .688], [R+.004, .710], [R-.010, .728], [R-.034, .732]], ST),
             lathe("basin", [0, 0, 0], [[0, .662], [.14, .668], [.24, .690], [R-.050, .726], [R-.045, .80]], ST2, mode="sub")]
    # gadroons under the bowl, leaves on the knop and foot, flutes on the neck
    def petals(n, k, rr, y, size, tilt, c=HI, turn=0):
        return grp(n, [grp(f"p{i}", [S("sphere", "leaf", [0, y, rr], size, c, rotate=[tilt, 0, 0])], rotate=[0, 360*i/k+turn, 0]) for i in range(k)])
    stone += [petals("gadroons", 20, .246, .622, [.072, .050, .135], -24), petals("gadroon_lips", 20, .283, .650, [.064, .040, .050], -24, ST, 0),
              petals("knop_leaves", 8, .096, .262, [.072, .150, .040], -6), petals("knop_tips", 8, .100, .300, [.030, .066, .028], 18, HI),
              petals("knop_under", 8, .092, .232, [.044, .100, .030], -28, ST2, 22.5),
              petals("foot_leaves", 14, .130, .108, [.046, .030, .100], 30, HI),
              grp("flutes", [cyl("f", [0, .435, 0], .011, .13, ST3, round=.8)], repeat=rad(12, .061), mode="sub", blend=.006),
              ringx("neck_ring", [0, .372, 0], .068, .03, .016, HI, axis="y"), ringx("foot_ring", [0, .056, 0], .210, .15, .016, HI, axis="y"),
              ringx("lip_bead", [0, .668, 0], .328, .28, .012, ST2, axis="y"),
              lathe("boss", [0, 0, 0], [[.055, .66], [.045, .680], [.022, .687], [.028, .70], [0, .715]], ST2),
              grp("speckle", [ball(f"s{i}", [r*math.cos(i*2.4), y, r*math.sin(i*2.4)], d, ST3) for i, (r, y, d) in
                              enumerate([(.205, .03, .008), (.205, .045, .006), (.108, .27, .006), (.338, .712, .007), (.205, .02, .006), (.335, .70, .008), (.062, .41, .006), (.34, .71, .006), (.3, .73, .007), (.19, .06, .007)])], mode="sub", blend=.002)]
    t = tags(D)
    t["sockets"] = {"water": {"for": "water", "at": [0, .708, 0], "size": .55}}
    layers = [L("Stone", stone, .92)]
    if v == 3:
        RD, RD2, OR = "#d6402f", "#a92d22", "#e8a032"
        bird = [S("sphere", "body", [0, .045, 0], [.062, .060, .088], RD), ball("head", [0, .083, .030], .047, RD),
                ext("tail", [(-.02, .050), (-.02, .030), (-.095, .068), (-.088, .080)], -.014, .014, RD2, soft=.004),
                S("sphere", "wing", [.028, .050, -.008], [.018, .034, .062], RD2, mirror="x"),
                lz("beak", 0, .082, [(.010, .050), (0, .072)], OR), ball("eye", [.019, .090, .043], .010, "#17171a", mirror="x"),
                rod("leg", (.010, .0, .004), (.010, .022, .004), .0045, OR, mirror="x")]
        layers.append(L("Feather", [grp("bird", bird, at=[.19, .728, .254], rotate=[0, -40, 0])], .85))
    else:
        t["layers"].pop("Feather", None)
    t["layers"].pop("Clear_glass", None)
    write(D, f"c0{v}", "Carved stone birdbath: moulded round plinth with a leaf collar, baluster stem with acanthus knop and fluted neck, wide gadrooned bowl with a rolled lip, dry hollow basin with a small boss" + (", a red bird on the rim." if v == 3 else "."),
          t, layers)


# ================================================================= snowplow
def snowplow(v):
    D = "vehicles/props/vehicles/snowplow"
    O, O2, O3, K, K2, G, G2, SV, GL, AM = "#e8762a", "#c95f1c", "#9c4916", "#1c1d21", "#33353b", "#8e939a", "#5e6269", "#d5d8dc", "#3f566b", "#ffb21e"
    if v == 3: O, O2, O3 = "#f2b21c", "#d0930f", "#9c6c0a"
    RW, FZ, R1, R2, XW = .56, 2.05, -1.15, -2.50, 1.02
    steel, glass, blade, lights = [], [], [], []
    # ---- chassis, bumper, tanks, steps, exhaust
    steel += [box("rail", [.52, .80, -.35], [.16, .24, 6.0], K2, mirror="x"), grp("axles", [cyl("a", [0, RW, z], .10, 1.9, K, axis="x") for z in (FZ, R1, R2)]),
              box("cross", [0, .80, -.4], [1.0, .16, .25], K2, repeat=lin(1, 1, 3, 0, 0, 1.9)),
              box("bumper", [0, .80, 2.90], [1.9, .26, .22], K2, round=.2),
              grp("tank", [cyl("drum", [.93, .76, .45], .30, .85, SV, axis="z", round=.15), box("strap", [.93, .76, .2], [.66, .66, .05], G2, round=.6, repeat=lin(1, 1, 2, 0, 0, .5)),
                           box("step", [1.14, .46, .80], [.30, .07, .62], G, round=.2), box("step_top", [1.20, .78, .97], [.22, .06, .34], G, round=.2)], mirror="x"),
              cyl("exhaust", [-.80, 2.15, -.02], .09, 2.2, G2, round=.1), cyl("exhaust_cap", [-.80, 3.27, -.02], .11, .10, K, round=.3),
              box("flap", [1.02, .62, -3.30], [.46, .72, .05], K, mirror="x", round=.1), box("rear_bar", [0, .80, -3.36], [2.3, .16, .14], K2)]
    # ---- hood, grille, fenders
    if v == 2:
        hood = grp("hood", [ext("side", [(1.35, .95), (2.72, .95), (2.74, 1.82), (2.55, 1.92), (1.35, 2.08)], -.66, .66, O, soft=.14),
                            ext("plan", [(-.66, 1.3), (.66, 1.3), (.54, 2.8), (-.54, 2.8)], .9, 2.2, O, axis="y", soft=.10, mode="intersect")])
    else:
        hood = grp("hood", [box("block", [0, 1.48, 2.02], [1.24, 1.05, 1.42], O, round=.22), box("crown", [0, 1.98, 1.85], [.80, .16, 1.1], O, round=.5)])
    steel += [hood, grp("hood_line", [box("c", [0, 1.9, 2.0], [.02, .5, 1.5], O3), box("s", [0, 1.55, 2.0], [1.5, .016, 1.3], O3)], mode="seam", blend=.016),
              box("vents", [.63, 1.62, 1.62], [.10, .035, .26], K, mirror="x", repeat=lin(1, 3, 1, 0, .085, 0), round=.3),
              box("grille_frame", [0, 1.42, 2.74], [1.06, .86, .10], SV, round=.2), box("grille_well", [0, 1.42, 2.80], [.90, .70, .08], K, mode="sub"),
              box("bars", [0, 1.42, 2.755], [.045, .70, .05], SV, repeat=lin(8, 1, 1, .115, 0, 0), round=.3), box("mid_bar", [0, 1.50, 2.775], [.92, .05, .04], SV),
              cyl("badge", [0, 1.86, 2.79], .07, .05, G2, axis="z", round=.5)]
    fender = [grp("arch", [cyl("o", [0, RW, FZ], .80, .52, O, axis="x", round=.25), cyl("i", [0, RW, FZ], .66, .9, K, axis="x", mode="sub"),
                           box("half", [0, RW-.55, FZ], [1, 1.4, 3], O, mode="sub")], at=[.95, 0, 0]),
              box("lamp_house", [.93, 1.24, 2.62], [.46, .27, .34], O, round=.35), box("apron", [.72, 1.10, 2.05], [.20, .34, 1.1], O2, round=.2)]
    steel.append(grp("fenders", fender, mirror="x"))
    # ---- cab
    cab = [ext("side", [(.02, .98), (1.42, .98), (1.42, 1.95), (1.14, 2.86), (.02, 2.86)], -1.12, 1.12, O, soft=.12),
           ext("front", [(-1.12, .9), (1.12, .9), (1.12, 2.0), (1.0, 2.9), (-1.0, 2.9), (-1.12, 2.0)], -.1, 1.6, O, axis="z", soft=.08, mode="intersect")]
    ang = math.degrees(math.atan2(.28, .91))
    cab += [grp("screen_wells", [box("w", [.50, 2.39, 1.29], [.86, .66, .14], K, round=.12, rotate=[-ang, 0, 0])], mirror="x", mode="sub"),
            grp("side_wells", [box("w", [1.11, 2.36, .70], [.14, .62, .80], K, round=.14), box("v", [1.11, 2.25, 1.19], [.14, .36, .10], K, round=.2)], mirror="x", mode="sub"),
            box("back_well", [0, 2.40, .0], [1.3, .48, .14], K, mode="sub", round=.2),
            grp("door", [box("d", [1.12, 1.90, .68], [.2, 1.72, 1.02], O3, round=.06)], mirror="x", mode="seam", blend=.018)]
    steel += [grp("cab", cab), grp("handles", [box("h", [1.135, 1.86, .30], [.04, .06, .18], K, round=.4)], mirror="x"),
              grp("wipers", [rod("w", (.20, 2.10, 1.425), (.62, 2.26, 1.385), .014, K)], mirror="x"),
              grp("mirrors", [rod("top", (1.08, 2.62, 1.14), (1.40, 2.56, 1.30), .022, K), rod("low", (1.08, 1.95, 1.34), (1.40, 2.08, 1.30), .022, K),
                              rod("post", (1.40, 2.04, 1.30), (1.40, 2.60, 1.30), .024, K), box("glass_back", [1.40, 2.33, 1.30], [.12, .44, .08], K, round=.4)], mirror="x"),
              rod("antenna", (-.85, 2.85, .2), (-.85, 3.45, .2), .022, K)]
    glass += [grp("screen", [box("g", [.50, 2.375, 1.245], [.90, .70, .03], GL, rotate=[-ang, 0, 0])], mirror="x"),
              grp("sides", [box("g", [1.045, 2.36, .70], [.03, .66, .84], GL), box("q", [1.045, 2.25, 1.19], [.03, .40, .14], GL)], mirror="x"),
              box("back", [0, 2.40, .07], [1.34, .52, .03], GL)]
    # ---- dump body with ribbed sides, cab shield
    Z0, Z1 = -3.45, -.14
    zc, ln = (Z0+Z1)/2, Z1-Z0
    bed = [box("shell", [0, 1.89, zc], [2.34, 1.38, ln], O, round=.04),
           box("well", [0, 2.20, zc], [2.12, 1.6, ln-.22], G, mode="sub", round=.03),
           box("ribs", [1.19, 1.86, zc], [.08, 1.16, .11], O2, round=.25, mirror="x", repeat=lin(1, 1, 5, 0, 0, (ln-.16)/4)),
           box("top_rail", [1.135, 2.60, zc], [.18, .13, ln+.04], O, round=.25, mirror="x"), box("low_rail", [1.17, 1.24, zc], [.12, .14, ln], O2, round=.2, mirror="x"),
           box("front_rail", [0, 2.60, Z1-.07], [2.44, .13, .18], O, round=.25), box("tail_rail", [0, 2.60, Z0+.07], [2.44, .13, .18], O, round=.25),
           box("tail_ribs", [0, 1.86, Z0-.02], [.11, 1.16, .07], O2, round=.25, repeat=lin(4, 1, 1, .68, 0, 0)),
           ext("shield", [(-.30, 2.58), (-.14, 2.58), (-.14, 3.0), (.36, 3.0), (.42, 3.08), (-.30, 3.08)], -1.15, 1.15, O, soft=.02),
           grp("shield_gussets", [ext("g", [(-.14, 2.62), (.18, 3.0), (-.14, 3.0)], .86, .94, O2)], mirror="x"),
           box("hoist", [0, 1.10, -1.9], [.9, .24, 1.4], K2, round=.1)]
    steel.append(grp("dump_body", bed))
    # ---- blade: a curved mouldboard, angled, with cutting edge, end markers, push frame
    BW = 3.25
    def arc(n, ro, ri, w, c, y0=.10, y1=1.28, **k):
        return grp(n, [cyl("o", [0, .72, .86], ro, w, c, axis="x"), cyl("i", [0, .72, .86], ri, w+1, c, axis="x", mode="sub"),
                       box("clip", [0, (y0+y1)/2, -.05], [w+1, y1-y0, .9], c, mode="intersect")], **k)
    mould = [arc("board", .99, .90, BW, O),
             arc("top_roll", 1.02, .90, BW, O2, 1.16, 1.30),
             grp("back_ribs", [arc("r", 1.06, .95, .09, O2)], repeat=lin(5, 1, 1, .70, 0, 0)),
             grp("end_plates", [arc("e", 1.01, .80, .08, O2, .10, 1.30)], at=[BW/2-.04, 0, 0], mirror="x"),
             box("edge", [0, .17, .085], [BW, .22, .07], G, rotate=[18, 0, 0], round=.1),
             box("bolts", [0, .19, .128], [.055, .055, .035], SV, repeat=lin(11, 1, 1, .29, 0, 0), round=.8),
             grp("markers", [rod("m", (BW/2-.06, 1.22, -.02), (BW/2-.06, 2.05, -.02), .025, "#d8432b"), rod("tip", (BW/2-.06, 1.85, -.02), (BW/2-.06, 2.08, -.02), .033, AM)], mirror="x")]
    blade.append(grp("blade", mould, at=[0, 0, 3.50], rotate=[0, -14 if v == 2 else 0, 0]))
    blade += [grp("push", [box("arm", [.55, .62, 3.04], [.14, .14, .44], K2), rod("ram", (.62, 1.0, 2.90), (.45, .75, 3.35), .06, SV), rod("ram_body", (.62, 1.0, 2.90), (.54, .88, 3.10), .085, K2)], mirror="x"),
              box("hitch", [0, .66, 3.14], [1.3, .26, .18], K2, round=.1), cyl("pivot", [0, .66, 3.22], .14, .40, K, round=.2)]
    # ---- lamps: headlights, plough lights, roof beacons, tail lamps
    lights += [grp("head", [box("bezel", [.93, 1.24, 2.80], [.36, .18, .04], SV, round=.3), box("lens", [.86, 1.24, 2.825], [.15, .12, .04], "#fff5cf", round=.5),
                            box("turn", [1.035, 1.24, 2.825], [.09, .12, .04], AM, round=.4)], mirror="x"),
               grp("roof_marks", [ball("m", [0, 0, 0], [.11, .12, .11], AM)], at=[0, 3.06, .30], repeat=lin(5, 1, 1, .24, 0, 0)),
               grp("beacons", [cyl("base", [.90, 3.11, -.10], .11, .07, K, round=.2), cyl("dome", [.90, 3.21, -.10], .09, .16, AM, round=.55)], mirror="x"),
               grp("tail", [box("house", [.95, .82, -3.44], [.30, .13, .05], K, round=.3), box("lens", [.95, .82, -3.47], [.22, .08, .04], "#d93426", round=.4)], mirror="x")]
    # ---- wheels
    names, parts, wheels = [], {}, []
    n = 0
    for z in (FZ, R1, R2):
        for s in (1, -1):
            n += 1
            x = s*(XW if z == FZ else XW+.04); w = .36 if z == FZ else .46
            tyre = [grp("tyre", [cyl("t", [0, 0, 0], RW, w, K, axis="x", round=.28), cyl("hole", [0, 0, 0], .33, 1, K, axis="x", mode="sub"),
                                 grp("grooves", [box("g", [0, 0, 0], [w*.36, .06, .075], "#101114")], mode="sub", repeat=rad(20, RW, "x")),
                                 grp("mid", [cyl("o", [0, 0, 0], RW+.05, .035, "#101114", axis="x"), cyl("i", [0, 0, 0], RW-.03, .2, "#101114", axis="x", mode="sub")], mode="sub"),
                                 grp("wall", [cyl("o", [s*w/2, 0, 0], .46, .05, K2, axis="x"), cyl("i", [s*w/2, 0, 0], .40, .2, K2, axis="x", mode="sub")], mode="seam", blend=.02)], at=[x, RW, z])]
            face = s*(w/2-.05)
            rim = [grp("rim", [cyl("barrel", [0, 0, 0], .345, w-.04, SV, axis="x", round=.1), cyl("dish", [face+s*.08, 0, 0], .27, .14, G, axis="x", mode="sub"),
                               cyl("hub", [face, 0, 0], .13, .16, G2, axis="x", round=.3), ball("cap", [face+s*.07, 0, 0], [.10, .13, .13], SV),
                               grp("holes", [cyl("h", [0, 0, 0], .045, .3, K, axis="x")], at=[face, 0, 0], mode="sub", repeat=rad(6, .205, "x")),
                               grp("nuts", [cyl("n", [0, 0, 0], .022, .05, SV, axis="x", round=.3)], at=[face+s*.085, 0, 0], repeat=rad(8, .085, "x"))], at=[x, RW, z])]
            wheels += [L(f"Rubber_wheel_{n}", tyre, .92), L(f"Steel_wheel_{n}", rim, .35, .7)]
            parts[f"wheel_{n}"] = {"layers": [f"Rubber_wheel_{n}", f"Steel_wheel_{n}"], "joint": "spin", "pivot": [round(x, 4), RW, z], "axis": [1, 0, 0]}
    SK = .88                                   # drawn 8.3 m long, real size is under 7.5
    for q in parts.values(): q["pivot"] = [round(c*SK, 4) for c in q["pivot"]]
    t = tags(D, parts=parts)
    t["layers"].pop("Snow", None)
    for i in (5, 6): t["layers"][f"Rubber_wheel_{i}"] = {"material": "rubber"}; t["layers"][f"Steel_wheel_{i}"] = {"material": "steel"}
    for m in ("Steel", "Steel_blade"): t["layers"][m]["hollow"] = True
    write(D, f"c0{v}", "Snow plow truck: long bonnet with barred chrome grille, arched front fenders with lamps, tall cab with split windscreen, ribbed dump body with cab shield, three axles, curved angled blade with bolted steel edge and marker rods.",
          t, scaled([L("Steel", steel, .45, .3), L("Clear_glass", glass, .08), L("Steel_blade", blade, .45, .4), L("Plastic_lights", lights, .25)]+wheels, SK))


# ================================================================= theater
def theater(v):
    D = "everyday/architecture/buildings/theater"
    C, C2, C3, HI, GD, GD2, GL, WD, WD2, PV, LAMP = "#e2d3b4", "#cdbd9c", "#a9987a", "#eee2c6", "#b08a45", "#8a6830", "#34414d", "#7a4a26", "#55311a", "#a9a69f", "#fff6da"
    BR, BR2 = C2, C3
    if v == 3: BR, BR2 = "#a4382c", "#7e261f"
    k = .024
    X = lambda p: (p-256)*k
    Y = lambda p: (447-p)*k+.20
    HW, zf = X(442)-X(256)+.12, 1.0       # half width, front face of the facade
    W = 2*HW
    bays = [X(184), X(256), X(329)]
    stone, brick, lamps, masks, wood, glass = [], [], [], [], [], []
    def arch(n, x, y0, y1, w, z, d, c, **kw):
        ys = y1-w/2
        return grp(n, [box("jambs", [0, (y0+ys)/2, 0], [w, ys-y0, d], c), cyl("head", [0, ys, 0], w/2, d, c, axis="z")], at=[x, 0, z], **kw)
    def cutters():
        c = [arch(f"win{i}", x, Y(302), Y(208), 1.20, zf, .60, C3) for i, x in enumerate(bays)]
        c += [box(f"door{i}", [x, (Y(358)+Y(434))/2, zf], [1.22, Y(358)-Y(434), .60], C3) for i, x in enumerate(bays)]
        c += [box(f"sidewin{i}", [x, (Y(249)+Y(300))/2, zf], [.52, Y(249)-Y(300), .44], C3) for i, x in enumerate((X(103), X(409)))]
        c += [box(f"lowwin{i}", [x, (Y(370)+Y(418))/2, zf], [.76, Y(370)-Y(418), .44], C3) for i, x in enumerate((X(103), X(409)))]
        return c
    # ---- body behind (Brick layer): hollow mass with side and rear windows
    brick += [box("mass", [0, (.20+Y(150))/2, -1.85], [W-.10, Y(150)-.20, 5.2], BR, round=.005),
              box("front_cut", [0, 4, 1.05], [W+1, 8, .9], BR, mode="sub"),
              grp("side_wells", [box("w", [HW-.05, 2.0, -1.85], [.3, 1.5, .8], BR2), arch("a", HW-.05, Y(302), Y(215), .8, -1.85, .3, BR2) if False else box("u", [HW-.05, 4.6, -1.85], [.3, 1.7, .8], BR2)],
                  mode="sub", repeat=lin(1, 1, 3, 0, 0, 1.6)),
              box("back_wells", [0, 4.6, -4.45], [.8, 1.7, .3], BR2, mode="sub", repeat=lin(4, 1, 1, 2.0, 0, 0)),
              box("stage_door", [3.0, 1.25, -4.45], [1.0, 2.1, .2], BR2, mode="sub"),
              box("side_cornice", [0, Y(155), -1.85], [W+.16, .24, 5.3], C2, round=.15), box("side_band", [0, Y(322), -1.85], [W+.06, .16, 5.26], C2),
              box("roof_well", [0, Y(150)+.1, -1.85], [W-.7, .7, 4.6], C3, mode="sub")]
    if v == 3: brick += [box("mortar", [0, 3.3, -1.85], [W+1, .03, 5.0], "#c9a48c", mode="sub", repeat=lin(1, 16, 1, 0, .38, 0))] if False else []
    glass += [grp("side_panes", [box("l", [HW-.19, 2.0, -1.85], [.05, 1.54, .84], GL), box("u", [HW-.19, 4.6, -1.85], [.05, 1.74, .84], GL)], mirror="x", repeat=lin(1, 1, 3, 0, 0, 1.6))]
    glass += [box("back_panes", [0, 4.6, -4.31], [.84, 1.74, .05], GL, repeat=lin(4, 1, 1, 2.0, 0, 0))]
    # stone lintels and sills round the side and rear openings
    trim = [grp("side_trim", [box("s", [HW-.04, y, 0], [.14, .12, 1.02], C2, round=.2) for y in (1.19, 2.81, 3.69, 5.51)], at=[0, 0, -1.85], mirror="x", repeat=lin(1, 1, 3, 0, 0, 1.6)),
            grp("back_trim", [box("s", [0, y, -4.47], [1.02, .12, .14], C2, round=.2) for y in (3.69, 5.51)], repeat=lin(4, 1, 1, 2.0, 0, 0)),
            box("back_band", [0, Y(322), -4.46], [W+.06, .16, .10], C2),
            box("back_piers", [HW-.28, (.2+Y(155))/2, -4.46], [.34, Y(155)-.2, .10], C2, mirror="x")]
    stone += trim
    # ---- facade slab
    FC = C if v == 2 else "#b4463a"
    wall = [box("slab", [0, (.20+Y(150))/2, .70], [W, Y(150)-.20, .60], FC),
            box("ground_floor", [0, (.20+Y(325))/2, 1.02], [W+.04, Y(325)-.20, .16], C),
            box("courses", [0, .55, zf+.10], [W+1, .035, .06], C3, mode="sub", repeat=None) if False else
            grp("courses", [box("h", [0, 0, 0], [W+1, .035, .07], C3)], at=[0, (.20+Y(325))/2, 1.10], mode="sub", repeat=lin(1, 6, 1, 0, .40, 0)),
            grp("joints", [box("v", [0, 0, 0], [.035, .40, .07], C3)], at=[0, (.20+Y(325))/2, 1.10], mode="sub", repeat=lin(9, 3, 1, 1.05, .80, 0))] + [grp("holes", cutters(), mode="sub")]
    stone.append(grp("facade", wall))
    stone += [box("pavement", [0, .10, 1.0], [W+.9, .20, 1.6], PV, round=.05), box("plinth", [0, .34, .95], [W+.14, .28, .46], C2, round=.05, mirror=None) if False else
              box("plinth_l", [X(95), .34, 1.02], [1.9, .28, .30], C2, mirror="x") if False else grp("plinth", [box("p", [(X(330)+X(442))/2+.4, .34, 1.06], [1.6, .28, .22], C2, round=.08)], mirror="x")]
    # pilasters
    def pil(n, x, y0, y1, w, d=.22, c=HI):
        return grp(n, [box("shaft", [x, (y0+y1)/2, zf+d/2-.02], [w, y1-y0, d], c, round=.06),
                       box("base", [x, y0+.10, zf+d/2-.01], [w+.12, .20, d+.06], C2, round=.12), box("capital", [x, y1-.14, zf+d/2-.01], [w+.14, .20, d+.07], C2, round=.25),
                       box("abacus", [x, y1-.03, zf+d/2], [w+.20, .07, d+.09], c),
                       box("flute", [x, (y0+y1)/2, zf+d-.02], [.045, (y1-y0)-.6, .05], C2, mode="sub", repeat=lin(2, 1, 1, w*.38, 0, 0))])
    for i, p in enumerate((72, 133, 219, 293, 376, 440)):
        stone.append(pil(f"pilaster{i}", X(p), Y(322), Y(188), .34 if p in (219, 293) else .38))
    for i, p in enumerate((143, 219, 293, 370)):
        stone.append(grp(f"door_pier{i}", [box("shaft", [X(p), 1.45, 1.20], [.44, 2.5, .22], HI, round=.08), box("foot", [X(p), .40, 1.23], [.54, .40, .28], C2, round=.08), box("cap", [X(p), 2.62, 1.23], [.56, .16, .28], C2, round=.2)]))
    # arched window surrounds, keystones
    for i, x in enumerate(bays):
        stone.append(grp(f"arch_mould{i}", [arch("o", 0, Y(303), Y(202), 1.46, 0, .14, HI), arch("i", 0, Y(310), Y(208), 1.20, 0, .5, HI, mode="sub")], at=[x, 0, zf+.05]))
        stone += [box(f"keystone{i}", [x, Y(204), zf+.14], [.18, .32, .14], C2, round=.2), box(f"sill{i}", [x, Y(304), zf+.12], [1.56, .14, .28], C2, round=.15)]
    # side windows with pediments, medallions
    side = [box("frame_top", [X(102), Y(245), zf+.06], [.80, .14, .16], HI), box("frame_sill", [X(102), Y(303), zf+.08], [.84, .12, .20], C2),
            box("frame_side", [X(102)-.32, (Y(249)+Y(300))/2, zf+.04], [.11, Y(249)-Y(300), .10], HI), box("frame_side2", [X(102)+.32, (Y(249)+Y(300))/2, zf+.04], [.11, Y(249)-Y(300), .10], HI),
            ext("pediment", [(X(102)-.50, Y(242)), (X(102)+.50, Y(242)), (X(102), Y(226))], zf, zf+.16, HI, axis="z", soft=.02),
            ringx("medal_ring", [X(102), Y(211), zf+.04], .42, .32, .14, HI), cyl("medal", [X(102), Y(211), zf+.02], .32, .08, C2, axis="z"),
            box("panel_low", [X(102), Y(315), zf+.02], [.95, .28, .07], C2, round=.2)]
    mxa, mxb = X(102), X(410)
    def shift(o, dx):
        o = json.loads(json.dumps(o))
        def go(s):
            s["at"] = [round(s["at"][0]+dx, 4)]+s["at"][1:]
        if "brush" in o or any(o["at"]): go(o)
        else:
            for c in o["children"]: shift_in(c, dx)
        return o
    def shift_in(s, dx):
        if "brush" in s or any(s.get("at", [0, 0, 0])): s["at"] = [round(s["at"][0]+dx, 4)]+s["at"][1:]
        else:
            for c in s["children"]: shift_in(c, dx)
    right = []
    for o in side:
        o2 = json.loads(json.dumps(o)); o2["name"] += "_r"; shift_in(o2, mxb-mxa); right.append(o2)
    stone += side+right
    # masks in the medallions: one laughing, one sad
    for n, x, up in (("laugh", X(102), 1), ("sad", X(410), -1)):
        masks.append(grp(f"mask_{n}", [S("sphere", "face", [0, 0, 0], [.44, .52, .22], "#f4ecd9"), ball("brow_l", [-.09, .11, .09], [.15, .06, .09], "#f4ecd9"), ball("brow_r", [.09, .11, .09], [.15, .06, .09], "#f4ecd9"),
                                       ball("eyes", [.085, .055, .11], [.10, .055 if up > 0 else .07, .10], "#3a2c22", mode="sub", mirror="x"),
                                       ball("nose", [0, -.005, .11], [.055, .12, .07], "#f4ecd9"),
                                       grp("mouth", [ball("m", [0, 0, 0], [.22, .11, .14], "#6d1f18"), box("half", [0, .07*up, 0], [.3, .14, .2], "#6d1f18", mode="sub")], at=[0, -.10-.02*(1-up), .11], mode="sub")],
                        at=[x, Y(211), zf+.10]))
    # ---- entablature, dentils, cornice
    stone += [box("architrave", [0, Y(184), zf+.02], [W+.12, .20, .50], C2), box("frieze", [0, Y(171), zf-.04], [W+.04, .44, .40], C),
              box("cornice_low", [0, Y(161), zf+.08], [W+.22, .14, .62], HI, round=.1), box("dentil", [0, Y(157.5), zf+.34], [.14, .15, .16], C2, repeat=lin(34, 1, 1, .28, 0, 0)),
              box("cornice", [0, Y(152), zf+.12], [W+.46, .18, .78], HI, round=.15), box("cornice_top", [0, Y(147), zf+.08], [W+.36, .10, .68], C2, round=.2),
              grp("frieze_carving", [ball("boss", [0, 0, 0], [.20, .14, .12], C2), ball("leaf", [.17, 0, -.01], [.22, .08, .10], C2, mirror="x")], at=[0, Y(171), zf+.17], repeat=lin(7, 1, 1, 1.25, 0, 0))]
    # ---- parapet: end balustrades, pedestals with urns, curved central gable
    bal = lathe("baluster", [0, 0, 0], [[.075, 0], [.075, .05], [.045, .09], [.085, .18], [.05, .34], [.04, .44], [.075, .50], [.075, .55]], HI)
    y0 = Y(143)
    for i, (a, b) in enumerate(((78, 130), (383, 434))):
        xa, xb = X(a), X(b)
        stone += [box(f"bal_base{i}", [(xa+xb)/2, y0+.07, zf-.05], [xb-xa, .14, .34], C2), box(f"bal_rail{i}", [(xa+xb)/2, y0+.73, zf-.05], [xb-xa, .14, .36], HI, round=.2),
                  grp(f"balusters{i}", [bal], at=[(xa+xb)/2, y0+.13, zf-.05], repeat=lin(5, 1, 1, (xb-xa)/5.3, 0, 0))]
    for i, p in enumerate((70, 137, 376, 441)):
        x = X(p)
        stone += [grp(f"pedestal{i}", [box("die", [0, .42, 0], [.42, .84, .42], C, round=.04), box("cap", [0, .88, 0], [.54, .12, .54], HI, round=.2),
                                        lathe("urn", [0, .93, 0], [[.10, 0], [.05, .07], [.15, .19], [.16, .25], [.07, .31], [.05, .36], [.08, .40], [0, .47]], C2)], at=[x, y0, zf-.05])]
    gp = smooth([(150, 143), (172, 138), (196, 120), (208, 100), (222, 90), (240, 84), (256, 78), (272, 84), (290, 90), (304, 100), (316, 120), (340, 138), (366, 143)], 3)
    gpx = [(X(a), Y(b)) for a, b in gp]
    stone += [grp("gable", [ext(f"seg{i}", [(a[0], y0-.03), (b[0], y0-.03), b, a], zf-.28, zf+.10, C, axis="z") for i, (a, b) in enumerate(zip(gpx, gpx[1:])) if b[0]-a[0] > .02]),
              grp("gable_mould", [rod(f"m{i}", (a[0], a[1], zf+.02), (b[0], b[1], zf+.02), .11, HI) for i, (a, b) in enumerate(zip(gpx, gpx[1:]))]),
              grp("scrolls", [ringx("o", [X(207), Y(99), zf+.04], .24, .10, .26, HI), ringx("p", [X(160), Y(137), zf+.04], .22, .09, .26, HI)]),
              grp("scrolls_r", [ringx("o", [X(305), Y(99), zf+.04], .24, .10, .26, HI), ringx("p", [X(354), Y(137), zf+.04], .22, .09, .26, HI)]),
              ball("finial", [0, Y(68), zf], [.62, .42, .34], HI), ball("finial_top", [0, Y(62), zf], [.24, .30, .22], C2),
              grp("cartouche", [S("sphere", "shield", [0, 0, 0], [.78, 1.02, .28], C2), ringx("rim", [0, 0, .07], .50, .39, .12, HI),
                                ball("gem", [0, 0, .13], [.30, .42, .12], HI), ball("leaf1", [.66, -.12, .02], [.62, .24, .14], C2, mirror="x"), ball("leaf2", [.56, .24, .02], [.42, .20, .14], C2, mirror="x"),
                                ball("leaf3", [1.05, -.30, 0], [.50, .18, .12], C2, mirror="x"), ball("crest", [0, .60, .04], [.40, .26, .18], HI)], at=[0, Y(116), zf+.12])]
    # ---- marquee
    my, mh = (Y(309)+Y(352))/2, Y(309)-Y(352)
    mw = X(393)-X(117)
    stone += [box("canopy", [0, my, zf+.50], [mw-.20, mh-.06, 1.0], GD2, round=.1),
              box("canopy_top", [0, my+mh/2, zf+.54], [mw+.06, .14, 1.12], GD, round=.25), box("canopy_bottom", [0, my-mh/2, zf+.54], [mw+.06, .14, 1.12], GD, round=.25),
              box("field_cut", [0, my, zf+1.05], [X(378)-X(135), mh-.24, .14], GD2, mode=None) if False else
              grp("end_posts", [box("p", [mw/2-.14, my, zf+1.02], [.34, mh+.12, .14], GD, round=.2)], mirror="x"),
              grp("chains", [rod("c", (X(150)*-1, my+mh/2, zf+1.0), (X(150)*-1, Y(283), zf+.05), .03, "#4a4038")], mirror="x")]
    crest = [(0, 1.0), (.45, .55), (.9, .62), (1.5, .34), (2.1, .46), (2.6, .22), (3.0, .34)]
    stone += [grp("crest", [ball(f"s{i}", [x, h*.26, 0], [.55, h*.62, .16], GD) for i, (x, h) in enumerate(crest)]
                  + [ringx(f"c{i}", [x, h*.40, .06], .15, .08, .08, GD2) for i, (x, h) in enumerate(crest[1::2])] + [ball(f"bud{i}", [x+.14, h*.55, .03], [.16, .30, .14], GD2) for i, (x, h) in enumerate(crest[:-1])]
                  + [box("base", [1.5, .06, 0], [3.2, .12, .18], GD, round=.3)], at=[0, my+mh/2+.02, zf+.98], mirror="x")]
    lamps += [box("sign", [0, my, zf+1.01], [X(378)-X(135), mh-.20, .08], LAMP, round=.1),
              grp("end_bulbs", [ball("b", [mw/2-.14, my, zf+1.10], .13, "#ffe9a0", repeat=lin(1, 4, 1, 0, .24, 0))], mirror="x"),
              box("under_bulbs", [0, my-mh/2-.07, zf+.90], [.12, .07, .12], "#ffe9a0", round=.8, repeat=lin(14, 1, 1, .46, 0, 0))]
    for i, p in enumerate((143, 219, 293, 370)):
        lamps.append(grp(f"wall_lamp{i}", [ball("globe", [0, 0, 0], [.20, .28, .18], "#ffe9a0")], at=[X(p), Y(402), 1.42]))
        stone.append(grp(f"lamp_iron{i}", [box("cap", [0, .18, 0], [.26, .08, .22], "#4a4038", round=.3), box("cup", [0, -.17, 0], [.16, .07, .16], "#4a4038", round=.3), box("arm", [0, -.17, -.08], [.07, .07, .14], "#4a4038")], at=[X(p), Y(402), 1.42]))
    # ---- windows and doors
    for i, x in enumerate(bays):
        glass.append(arch(f"pane{i}", x, Y(304), Y(207), 1.24, .80, .06, GL))
        stone.append(grp(f"glazing{i}", [box("mull", [0, (Y(302)+Y(212))/2, 0], [.07, Y(212)-Y(302), .07], "#5d4a36"), box("transom", [0, Y(232), 0], [1.2, .08, .07], "#5d4a36"),
                                         box("bar", [0, (Y(302)+Y(232))/2, 0], [1.2, .04, .05], "#5d4a36", repeat=lin(1, 3, 1, 0, .42, 0)), box("v", [0, (Y(302)+Y(232))/2, 0], [.04, 1.7, .05], "#5d4a36", repeat=lin(2, 1, 1, .60, 0, 0)),
                                         box("sill", [0, Y(301), 0], [1.2, .10, .10], "#5d4a36")], at=[x, 0, .86]))
        dy, dh = (Y(358)+Y(434))/2, Y(358)-Y(434)
        leaf = [box("leaf", [.295, dy, 0], [.56, dh-.36, .09], WD, round=.05), box("light_cut", [.295, dy+.22, 0], [.36, .72, .3], WD2, mode="sub"),
                box("panel", [.295, dy-.48, .05], [.34, .36, .04], WD2, round=.2), box("pull", [.08, dy-.12, .08], [.04, .30, .05], GD, round=.6)]
        wood.append(grp(f"door{i}", [grp("leaves", leaf, mirror="x"), box("transom", [0, dy+dh/2-.19, 0], [1.22, .10, .11], WD2), box("fan", [0, dy+dh/2-.07, -.02], [1.22, .16, .05], WD)], at=[x, 0, .86]))
        glass.append(box(f"door_glass{i}", [x, dy+.22, .84], [.98, .76, .03], GL))
    for i, x in enumerate((X(103), X(409))):
        glass += [box(f"side_pane{i}", [x, (Y(249)+Y(300))/2, .83], [.56, Y(249)-Y(300)+.04, .04], GL), box(f"low_pane{i}", [x, (Y(370)+Y(418))/2, .83], [.80, Y(370)-Y(418)+.04, .04], GL)]
        stone += [grp(f"side_bars{i}", [box("v", [0, 0, 0], [.05, Y(249)-Y(300), .05], "#5d4a36"), box("h", [0, 0, 0], [.52, .05, .05], "#5d4a36", repeat=lin(1, 2, 1, 0, .40, 0))], at=[x, (Y(249)+Y(300))/2, .87]),
                  grp(f"low_frame{i}", [box("o", [0, 0, 0], [.90, Y(370)-Y(418)+.14, .12], WD), box("i", [0, 0, 0], [.70, Y(370)-Y(418)-.06, .4], WD, mode="sub"), box("m", [0, 0, -.02], [.05, 1.1, .05], WD)], at=[x, (Y(370)+Y(418))/2, 1.10])]
    t = tags(D, hollow=("Brick", "Marble"), parts={"door": {"layers": ["Wood_door"], "joint": "slide", "pivot": [0, round((Y(358)+Y(434))/2, 3), .86], "axis": [1, 0, 0]}})
    t["layers"]["Clear_glass"] = {"material": "clear_glass"}
    write(D, f"c0{v}", "Old playhouse: " + ("cream stone" if v == 2 else "red") + " front with rusticated ground floor, three double doors, lit blank marquee with gilded crest, three arched windows between pilasters, mask medallions, dentil cornice, balustrades with urns and a scrolled central gable.",
          t, [L("Brick", brick, .85), L("Marble", stone, .7), L("Lamp", lamps, .4), L("Plaster_masks", masks, .8), L("Wood_door", wood, .6), L("Clear_glass", glass, .1)])


if __name__ == "__main__":
    for n in sys.argv[1:]:
        for v in (2, 3):
            globals()[n](v)
