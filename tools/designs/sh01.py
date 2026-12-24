"""SH01: Korean house kit, 20 pieces from reference pictures.
Usage: python tools/designs/sh01.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L

ST, ST_D, ST_L = "#a09d95", "#75726b", "#b6b3a9"
W, W_D, W_L = "#84502f", "#5b341e", "#9a6440"
T, T_D, T_L = "#565b60", "#3f4347", "#70767b"
IR, PAPER, PL = "#33363a", "#f4ecd6", "#ddd3bc"
GREEN, GREEN_D, RED, OCHRE, BLUE, WHITE, PINK = "#4f8a6a", "#2f6049", "#a63a2b", "#d29a3a", "#3d6a8c", "#e8ddc2", "#c9796b"
ARCH = {"setting": ["home", "town"]}
PAL = {"home": ["home", "palace", "town"]}


def tags(is_, aka, mount, layers, **k): return {"schema": 1, "is": is_, "aka": aka, "mount": mount, "layers": layers, **k}
def M(**k): return {n: ({"material": v} if isinstance(v, str) else v) for n, v in k.items()}
def R(v): return [round(float(x), 4) for x in v]
def spl(n, pts, c, blend=0, **k): return {"name": n, "points": [R(p) for p in pts], "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": blend, **k}
def wall_ends(half=1.5): return {"left": {"joins": "wall", "at": [-half, 0, 0], "dir": [-1, 0, 0]}, "right": {"joins": "wall", "at": [half, 0, 0], "dir": [1, 0, 0]}}
def rod(n, a, b, r, c, **k): return {"name": n, "brush": "cylinder", "from": R(a), "to": R(b), "radius": r, "color": c, "blend": 0, "round": k.pop("round", 0), **k}
def painted(names): return {n: {"material": "pine", "finish": ["painted"]} for n in names}
def layers_of(d, rough=.7): return [L(n, s, rough) for n, s in d.items() if s]
def zc(n, x, y, z, r, d, c, **k): return cyl(n, [x, y, z], r, d, c, axis="z", **k)


def volute(n, cx, cy, z, r0, turns, rr, c, a0=0, hand=1, blend=0, taper=.4):
    """A spiral ridge in the xy plane at depth z."""
    m = int(8*turns)+4; pts = []
    for i in range(m):
        t = i/(m-1); a = math.radians(a0)+hand*2*math.pi*turns*t; q = r0*(1-.80*t)
        pts.append((cx+q*math.cos(a), cy+q*math.sin(a), z, rr*(1-taper*t)))
    return spl(n, pts, c, blend)


# ================================================================ brackets and beams
def zband(n, x, yc, h, w, d, c, a=24, z=0, e=.012):
    """A chevron stripe wrapped round a beam section h x d centred on (yc, z)."""
    a_ = math.radians(a); dx = h/4*math.tan(a_); ln = h/2/math.cos(a_)+w
    return grp(n, [box("up", [x-dx, yc+h/4, z], [w, ln, d+e], c, rotate=[0, 0, a]), box("dn", [x-dx, yc-h/4, z], [w, ln, d+e], c, rotate=[0, 0, -a]),
                   box("clip", [x, yc, z], [1.2, h+e, d+e+.01], c, mode="intersect")])


def bracket_painted():
    red = [box("post", [0, .24, 0], [.21, .48, .21], RED, bevel=.08), box("post_top", [0, .60, 0], [.19, .18, .19], RED)]
    green = [box("band0", [0, .455, 0], [.25, .05, .25], GREEN), box("cap_low", [0, .52, 0], [.29, .08, .29], GREEN, round=.04),
             box("waist", [0, .575, 0], [.25, .05, .25], GREEN_D), box("cap", [0, .645, 0], [.33, .09, .33], GREEN, round=.04),
             box("seat", [0, .71, 0], [.27, .06, .27], GREEN_D)]
    red += [box("line_a", [0, .487, 0], [.30, .016, .30], RED), box("line_b", [0, .603, 0], [.34, .016, .34], RED)]
    white = [box("pearls_f", [0, .52, .146], [.036, .036, .012], WHITE, mirror="z", repeat=lin(4, 1, 1, .065)),
             box("pearls_s", [.146, .52, 0], [.012, .036, .036], WHITE, mirror="x", repeat=lin(1, 1, 4, 0, 0, .065))]
    # the long arm, tipped up toward its end
    A = 9; yc, h, d = .83, .20, .17
    arm = lambda n, kids: grp(n, kids, at=[0, yc, 0], rotate=[0, 0, A])
    ag = [box("beam", [.45, 0, 0], [1.20, h, d], GREEN, round=.04)]
    ar = [box("head", [1.075, 0, 0], [.07, h+.03, d+.02], RED, round=.08), box("top_line", [.45, h/2, d/2-.012], [1.20, .016, .030], RED, mirror="z")]
    aw = [box("head_line", [1.09, 0, 0], [.014, h-.04, d+.026], WHITE)]
    ab, ap, ao, ak = [], [], [], []
    for i, (x, c) in enumerate(((.255, "r"), (.300, "w"), (.345, "b"), (.393, "p"), (.438, "o"), (.485, "r"), (.528, "b"))):
        {"r": ar, "w": aw, "b": ab, "p": ap, "o": ao}[c].append(zband(f"z{i}", x, 0, h-.012, .040, d, {"r": RED, "w": WHITE, "b": BLUE, "p": PINK, "o": OCHRE}[c]))
    zf = d/2+.002
    for s, z in (("f", zf), ("b", -zf)):
        aw.append(volute(f"cloud{s}", .80, 0, z, .070, 1.6, .016, WHITE, a0=200))
        aw.append(spl(f"tail{s}", [(.74, -.035, z, .014), (.66, -.050, z, .012), (.61, -.020, z, .010)], WHITE))
        ap += [ball(f"bloss{s}{i}", [.10+dx, dy, z], [.055, .055, .022], PINK) for i, (dx, dy) in enumerate(((0, .032), (.055, -.022), (-.045, -.035)))]
        ao += [ball(f"heart{s}{i}", [.10+dx, dy, z*1.12], [.022, .022, .018], OCHRE) for i, (dx, dy) in enumerate(((0, .032), (.055, -.022), (-.045, -.035)))]
    # the cross arm toward the front, with its latticed end
    green += [box("cross", [0, .815, .10], [.165, .17, .52], GREEN, round=.04), box("tongue", [0, .735, .27], [.13, .06, .14], GREEN_D, round=.3)]
    red += [box("end_frame", [0, .815, .365], [.175, .18, .014], RED)]
    white += [box("end_field", [0, .815, .372], [.135, .14, .012], WHITE, round=.05)]
    red += [grp("lattice", [box("s", [0, 0, 0], [.020, .20, .014], RED, repeat=lin(4, 1, 1, .048), rotate=[0, 0, 45]), box("t", [0, 0, 0], [.020, .20, .014], RED, repeat=lin(4, 1, 1, .048), rotate=[0, 0, -45]),
                             box("clip", [0, 0, 0], [.105, .11, .03], RED, mode="intersect")], at=[0, .815, .379])]
    back = [box("back_arm", [-.19, .82, 0], [.20, .16, .15], GREEN, round=.04)]
    green += back
    # the carved scroll under the long arm
    pz = .10
    plate = grp("scroll", [box("plank", [.36, .66, 0], [.56, .27, pz], GREEN, round=.04),
                           cyl("bite0", [.72, .48, 0], .175, .4, GREEN, axis="z", mode="sub"), cyl("bite1", [.43, .47, 0], .085, .4, GREEN, axis="z", mode="sub"),
                           cyl("bite2", [.235, .51, 0], .045, .4, GREEN, axis="z", mode="sub"),
                           zc("lobe0", .585, .665, 0, .075, pz-.002, GREEN), zc("lobe1", .31, .59, 0, .072, pz-.004, GREEN),
                           zc("lobe2", .17, .545, 0, .052, pz-.006, GREEN), box("toe", [.13, .50, 0], [.08, .09, pz-.008], GREEN, round=.3),
                           spl("tip", [(.60, .735, 0, .040), (.75, .745, 0, .034), (.84, .80, 0, .022)], GREEN)])
    green.append(plate)
    z = pz/2+.004
    for s, zz in (("f", z), ("b", -z)):
        red.append(spl(f"edge{s}", [(.84, .805, zz*.6, .016), (.74, .72, zz, .020), (.62, .735, zz, .018), (.55, .695, zz, .020), (.475, .60, zz, .022), (.38, .565, zz, .022), (.30, .52, zz, .022), (.20, .495, zz, .022), (.12, .47, zz, .020)], RED))
        white.append(volute(f"w1{s}", .31, .635, zz, .082, 1.5, .015, WHITE, a0=250, hand=-1))
        white.append(volute(f"w2{s}", .56, .68, zz, .062, 1.3, .013, WHITE, a0=40))
        red.append(volute(f"r1{s}", .17, .555, zz, .040, 1.2, .014, RED, a0=150))
        green.append(volute(f"g1{s}", .44, .66, zz, .050, 1.2, .014, GREEN_D, a0=100, hand=-1))
    layers = {"Red": red+[arm("ar", ar)], "Green": green+[arm("ag", ag)], "White": white+[arm("aw", aw)], "Blue": [arm("ab", ab)],
              "Pink": [arm("ap", ap)], "Ochre": [arm("ao", ao)]}
    return ("Mass: a red post stub with a stepped green capital, a long arm tipped up to one side, a short arm with a latticed end to the front and a carved scroll plank under the long arm. Repeats: chevron paint stripes, pearl blocks, lattice bars. Added: cloud scroll and blossom paint.",
            tags("bracket", ["dancheong bracket", "painted bracket arm", "roof bracket", "gongpo"], "wall", painted(layers), setting=["palace", "shrine"]), layers_of(layers))


def octa(n, at, lx, h, d, c, cut=.045, **k):
    """A beam along x with chamfered long edges."""
    q = (h+d)/2-cut
    return grp(n, [box("b", [0, 0, 0], [lx, h, d], c), box("ch", [0, 0, 0], [lx+.1, q*2**.5, q*2**.5], c, mode="intersect", rotate=[45, 0, 0])], at=list(at), **{x: v for x, v in k.items() if x != "round"})


def beam_painted():
    LX, h, d = 2.40, .34, .30; yc = h/2
    green = [octa("core", [0, yc, 0], LX-.02, h, d, GREEN, round=.0)]
    dark = [box("panel", [0, yc, d/2], [.86, .16, .010], GREEN_D, mirror="z"), box("panel_top", [0, h, 0], [.86, .010, .14], GREEN_D)]
    cols = {"r": (RED, []), "w": (WHITE, []), "b": (BLUE, []), "p": (PINK, []), "o": (OCHRE, []), "k": ("#2b2b2b", [])}
    for i, (x, w, c) in enumerate(((.490, .022, "k"), (.522, .045, "o"), (.570, .050, "b"), (.620, .050, "p"), (.668, .045, "w"), (.715, .050, "r"), (.750, .022, "k"))):
        for s in (1, -1):
            cols[c][1].append(zband(f"z{i}{'l' if s < 0 else 'r'}", s*x, yc, h-.006, w, d-.006, cols[c][0], a=s*22, e=.016))
    # blossom clusters in the end fields, front, back and top
    def cluster(x, s):
        out = []
        for j, (dx, dy, r) in enumerate(((-.075, .065, .052), (.045, -.005, .062), (-.045, -.075, .046))):
            for f, face in enumerate(("f", "b", "t")):
                if face == "t": p, sz = [x+s*dx, h, dy*.8], [r*.85, .016, r*.85]
                else: p, sz = [x+s*dx, yc+dy, (d/2)*(1 if face == "f" else -1)], [r*.85, r*.85, .016]
                for q in range(5):
                    a = math.radians(q*72+90)
                    o = [p[0]+r*.52*math.cos(a), p[1], p[2]+r*.52*math.sin(a)] if face == "t" else [p[0]+r*.52*math.cos(a), p[1]+r*.52*math.sin(a), p[2]]
                    cols["w" if j != 1 else "p"][1].append(ball(f"pet{face}{j}{q}{'l' if s < 0 else 'r'}", o, sz, WHITE if j != 1 else PINK))
                cols["o"][1].append(ball(f"eye{face}{j}{'l' if s < 0 else 'r'}", p, [r*.5 if face != "t" else r*.5, r*.5 if face != "t" else .03, .03 if face != "t" else r*.5], OCHRE))
        return out
    cluster(.945, 1); cluster(-.945, -1)
    for s in (1, -1):
        cols["r"][1].append(box(f"end_rim{s}", [s*(LX/2-.050), yc, 0], [.022, h+.008, d+.008], RED))
        cols["w"][1].append(box(f"end_line{s}", [s*(LX/2-.075), yc, 0], [.012, h+.008, d+.008], WHITE))
    # a lotus on each end face
    xe = LX/2-.008
    def petals(n, r, ln, wd, x, c, a0):
        out = []
        for q in range(8):
            a = math.radians(q*45+a0)
            out.append(ball(f"{n}{q}", [x, yc+r*math.sin(a), r*math.cos(a)], [.018, wd, ln], c, rotate=[-round(math.degrees(a), 1), 0, 0], mirror="x"))
        return out
    cols["w"][1].extend(petals("lw", .085, .105, .070, xe, WHITE, 0))
    cols["r"][1].extend(petals("lr", .078, .085, .052, xe+.007, RED, 0))
    cols["o"][1].append(cyl("disc", [xe+.008, yc, 0], .048, .02, OCHRE, axis="x", round=.5, mirror="x"))
    layers = {"Green": green, "Green_dark": dark, "Red": cols["r"][1], "White": cols["w"][1], "Blue": cols["b"][1], "Pink": cols["p"][1], "Ochre": cols["o"][1], "Dark": cols["k"][1]}
    return ("Mass: one long beam with chamfered edges and flat square ends, so that beams repeat in a row. Paint: mirrored chevron stripe bands, blossom clusters in the end fields, a plain dark middle panel, a lotus on each end face.",
            tags("beam", ["dancheong beam", "painted beam", "lintel", "hanok beam"], "wall", painted(layers), setting=["palace", "shrine"]), layers_of(layers))


def bracket_carved():
    wood = [box("stub", [0, .09, 0], [.21, .18, .21], W_D, bevel=.10),
            box("s1", [0, .21, 0], [.27, .07, .27], W), box("s2", [0, .28, 0], [.34, .08, .34], W, bevel=.12), box("s3", [0, .345, 0], [.28, .06, .28], W_D),
            box("block", [0, .48, 0], [.22, .24, .22], W)]
    beams, dark, carve = [], [], []
    h, d = .24, .17; yb = .76
    def side(n, rot):
        ps = [(.12, .65), (.62, .65), (.60, .575), (.50, .545), (.47, .45), (.36, .43), (.31, .33), (.20, .32), (.10, .30)]
        kids = [box("plank", [.30, .50, 0], [.42, .30, .09], W_L, round=0)]
        # scalloped lower edge: bites out, lobes in
        bites = [zc(f"bite{i}", x, y, 0, r, .3, W_L, mode="sub") for i, (x, y, r) in enumerate(((.52, .36, .11), (.335, .295, .075), (.60, .50, .048)))]
        kids += bites + [zc("lobe0", .50, .57, 0, .085, .088, W_L), zc("lobe1", .385, .465, 0, .078, .086, W_L), zc("lobe2", .225, .385, 0, .082, .084, W_L)]
        field = [grp("field", [box("f", [.29, .515, z], [.36, .24, .016], W_D, round=.3) for z in (.044, -.044)])]
        ridges = []
        for s, z in (("f", .050), ("b", -.050)):
            ridges += [volute(f"a{s}", .485, .565, z, .075, 1.6, .017, W_L, a0=200, hand=-1),
                       volute(f"b{s}", .235, .43, z, .088, 1.7, .018, W_L, a0=60),
                       volute(f"c{s}", .375, .495, z, .050, 1.3, .014, W_L, a0=260, hand=-1),
                       spl(f"rim{s}", [(.56, .625, z, .016), (.55, .52, z, .018), (.46, .475, z, .018), (.40, .40, z, .018), (.30, .38, z, .018), (.245, .31, z, .018), (.14, .32, z, .018)], W_L),
                       spl(f"leaf{s}", [(.12, .60, z, .020), (.24, .575, z, .022), (.36, .615, z, .010)], W_L)]
        beam = [box("beam", [.30, yb+.005, 0], [.80, h-.01, d], W_L, round=.025),
                box("check", [.42, yb+.02, d/2], [.45, .009, .03], W_D, mode="sub"), box("check2", [.55, yb-.05, -d/2], [.40, .009, .03], W_D, mode="sub"),
                box("end_chip", [.70, yb-h/2, d/2], [.06, .05, .05], W_D, mode="sub", rotate=[30, 40, 45])]
        wood.append(grp(n+"c", kids, rotate=rot)); dark.append(grp(n+"d", field, rotate=rot)); carve.append(grp(n+"r", ridges, rotate=rot)); beams.append(grp(n+"b", beam, rotate=rot))
    side("x", [0, 0, 0]); side("z", [0, -90, 0])
    layers = {"Beam": beams, "Block": wood, "Field": dark, "Carving": carve}
    return ("Mass: a corner bracket: two bare timber arms at a right angle over a stepped block on a post stub, a carved scroll plank under each arm. Cut: scalloped lower edge, drying checks, chips. Repeats: the same plank both ways. Carving: raised spiral ridges on a darker field.",
            tags("bracket", ["carved bracket", "corbel", "wooden bracket", "roof bracket"], "wall", M(**{n: "pine" for n in layers}), setting=["home", "palace", "shrine"]), layers_of(layers))


# ================================================================ tiles
def petal(n, x, y, z, ang, ln, wd, dp, c):
    """A pointed petal prism (axis z), its middle at (x, y), pointing along angle ang (degrees from +x)."""
    a, b = ln/2, wd/2; Rr = (a*a+b*b)/(2*b)
    return grp(n, [zc("a", 0, Rr-b, 0, Rr, dp, c), zc("b", 0, -(Rr-b), 0, Rr, dp, c, mode="intersect")], at=R([x, y, z]), rotate=[0, 0, round(ang, 1)])


def tile_end_lotus():
    r = .15; cy = r; zf = .12
    barrel = [grp("barrel", [zc("o", 0, cy, -.02, .142, .26, T), zc("i", 0, cy, -.02, .110, .4, T_D, mode="sub"),
                             box("low", [0, cy-.2, -.02], [.5, .4, .4], T_D, mode="sub")]),
              grp("lip", [zc("o", 0, cy, -.145, .149, .035, T_D), zc("i", 0, cy, -.145, .116, .1, T_D, mode="sub"), box("low", [0, cy-.2, -.145], [.5, .4, .2], T_D, mode="sub")])]
    disc = [zc("disc", 0, cy, zf, r, .065, T, round=.06), zc("recess", 0, cy, zf+.036, r-.024, .030, T_D, mode="sub")]
    face = zf+.020
    pet, inner = [], []
    for i in range(8):
        a = i*45+90; q = math.radians(a)
        pet.append(petal(f"p{i}", .074*math.cos(q), cy+.074*math.sin(q), face, a, .100, .064, .022, T_L))
        pet.append(ball(f"d{i}", [.075*math.cos(q), cy+.075*math.sin(q), face+.008], [.070, .036, .028], T_L, rotate=[0, 0, a]))
        q2 = math.radians(a+22.5)
        inner.append(petal(f"s{i}", .098*math.cos(q2), cy+.098*math.sin(q2), face-.005, a+22.5, .052, .040, .018, T))
    eye = [zc("eye", 0, cy, face+.008, .042, .030, T_L, round=.2), zc("eye_groove", 0, cy, face+.025, .030, .012, T_D, mode="sub"),
           zc("eye_in", 0, cy, face+.018, .022, .020, T, round=.3)]
    for i in range(8):
        q = math.radians(i*45+22.5); eye.append(ball(f"seed{i}", [.022*math.cos(q), cy+.022*math.sin(q), face+.027], .012, T_L))
    chips = [box("chip", [-.11, cy+.11, zf+.03], [.035, .02, .04], T_D, mode="sub", rotate=[20, 30, 45])]
    layers = {"Tile": barrel+disc+pet+inner+eye+chips}
    return ("Mass: a half-round roof tile running back from a thick disc. Cut: the face recessed inside a raised rim, a groove round the seed pod. Repeats: eight pointed petals with domed hearts, eight small ones between. Fired grey clay, a chip on the rim.",
            tags("roof_tile", ["lotus tile", "end tile", "eave tile", "giwa"], "roof", M(Tile="roof_tile"), setting=["palace", "shrine", "home"]), layers_of(layers))


def tile_end_dragon():
    Ri = .30; h0 = .135; ay = h0+Ri            # the trough's inner circle
    half = .195; t = .034
    arc = lambda n, ro, ri, z, dp, c, w=half: grp(n, [zc("o", 0, ay, z, ro, dp, c), zc("i", 0, ay, z, ri, dp+.1, c, mode="sub"), box("clip", [0, .2, z], [2*w, .6, dp+.1], c, mode="intersect")])
    trough = [arc("trough", Ri+t, Ri, -.075, .31, T_D), arc("lip_back", Ri+t+.008, Ri-.004, -.215, .035, T_D, half+.006),
              arc("lip_front", Ri+t+.006, Ri-.010, .068, .036, T_L, half+.006)]
    # crescent face hanging below the front edge
    top = ay-Ri-t*.5; ex = half; ey = ay-math.sqrt(Ri*Ri-ex*ex)
    low = 0.0; br = (ex*ex+(ey-low)**2)/(2*(ey-low)); by = low+br
    cres = lambda n, ins, z, dp, c, **k: grp(n, [zc("o", 0, by, z, br-ins, dp, c), zc("i", 0, ay, z, Ri+ins*1.2, dp+.1, c, mode="sub"), box("clip", [0, .2, z], [2*(half+.004), .6, dp+.1], c, mode="intersect")], **k)
    face = [cres("plate", 0, .100, .045, T), cres("recess", .022, .130, .036, T_D, mode="sub")]
    zz = .110; cy = .068
    relief = [zc("boss", 0, cy, zz, .030, .022, T_L, round=.4), zc("boss_eye", 0, cy, zz+.012, .012, .014, T, round=.5)]
    for i in range(7):
        a = i*360/7+90; q = math.radians(a)
        relief.append(ball(f"pet{i}", [.036*math.cos(q), cy+.030*math.sin(q), zz], [.034, .026, .022], T_L, rotate=[0, 0, round(a, 1)]))
    for s in (1, -1):
        n = "r" if s > 0 else "l"
        relief += [spl(f"vine{n}", [(s*.050, .062, zz, .010), (s*.082, .048, zz, .0105), (s*.112, .066, zz, .0105), (s*.135, .096, zz, .010), (s*.162, .112, zz, .010)], T_L),
                   volute(f"curl{n}", s*.095, .083, zz, .024, 1.1, .010, T_L, a0=270, hand=s),
                   spl(f"leaf{n}", [(s*.110, .062, zz, .010), (s*.134, .066, zz, .014), (s*.153, .083, zz, .010)], T_L),
                   spl(f"leaf2{n}", [(s*.065, .052, zz, .010), (s*.072, .036, zz, .012), (s*.090, .032, zz, .010)], T_L)]
    layers = {"Tile": trough+face+relief}
    return ("Mass: a wide curved tile with a crescent face hanging from its front edge. Cut: the face recessed inside a raised rim. Relief: one blossom with a curling vine to each side, mirrored.",
            tags("roof_tile", ["eave tile", "drip tile", "curved tile", "giwa"], "roof", M(Tile="roof_tile"), setting=["palace", "shrine", "home"]), layers_of(layers))


def tile_ridge_dragon():
    def outline(n, ins, z, dp, c, **k):
        return grp(n, [zc("top", 0, .285, z, .150-ins, dp, c), zc("sh", .170, .212, z, .100-ins, dp, c, mirror="x"),
                       box("body", [0, (.02+.215)/2, z], [2*(.275-ins), .215-.02, dp], c), box("neck", [0, .24, z], [.34-2*ins, .09, dp], c),
                       zc("base", 0, -.42, z, .52+ins*1.2, dp+.1, c, mode="sub"), box("floor", [0, -.3+ins*.5, z], [1, .6, dp+.1], c, mode="sub")], **k)
    plate = [outline("plate", 0, 0, .085, T), outline("field", .028, .052, .050, T_D, mode="sub"), outline("back", .040, -.060, .050, T_D, mode="sub"),
             box("chip", [.255, .225, .05], [.04, .025, .05], T_D, mode="sub", rotate=[20, 30, 45])]
    z = .030; G = T_L
    drg = [spl("body", [(-.085, .285, z, .032), (-.030, .265, z, .036), (-.040, .200, z, .036), (.000, .150, z, .036), (.075, .150, z, .034), (.120, .200, z, .030), (.170, .225, z, .026), (.205, .185, z, .020), (.195, .140, z, .012)], G),
           spl("skull", [(-.085, .295, z+.004, .040), (-.135, .300, z+.006, .034)], G, .01),
           spl("snout", [(-.125, .305, z+.008, .026), (-.170, .318, z+.008, .018), (-.190, .332, z+.008, .018)], G, .008),
           spl("jaw", [(-.110, .268, z+.004, .018), (-.150, .252, z+.004, .013), (-.182, .258, z+.004, .011)], G),
           ball("eye", [-.112, .315, z+.040], .024, T), ball("pupil", [-.114, .315, z+.052], .012, T_D),
           spl("brow", [(-.140, .332, z+.028, .011), (-.108, .346, z+.028, .012), (-.075, .330, z+.020, .010)], G),
           spl("horn", [(-.092, .340, z, .013), (-.050, .385, z, .011), (-.005, .392, z, .010)], G),
           spl("horn2", [(-.070, .320, z, .012), (-.020, .345, z, .010), (.030, .342, z, .010)], G),
           spl("mane", [(-.062, .295, z, .013), (-.010, .315, z, .012), (.045, .298, z, .010)], G),
           spl("mane2", [(-.050, .270, z, .012), (.000, .262, z, .011), (.040, .232, z, .010)], G),
           spl("whisk", [(-.185, .325, z+.010, .010), (-.215, .290, z, .010), (-.195, .250, z, .010), (-.215, .225, z, .010)], G),
           spl("beard", [(-.135, .252, z, .012), (-.130, .215, z, .010), (-.155, .200, z, .010)], G),
           spl("arm", [(-.035, .195, z+.008, .018), (-.095, .165, z+.008, .013), (-.135, .175, z+.008, .012)], G),
           spl("leg", [(.085, .150, z+.008, .018), (.075, .100, z+.006, .013), (.035, .095, z+.006, .012)], G),
           spl("flame", [(-.180, .110, z-.004, .010), (-.120, .128, z-.004, .011), (-.085, .100, z-.004, .010)], G),
           spl("flame2", [(.110, .110, z-.004, .010), (.160, .100, z-.004, .012), (.210, .112, z-.004, .010)], G),
           volute("pearl", -.185, .165, z, .030, 1.3, .011, G, a0=0)]
    for n, (px, py), ds in (("claw", (-.135, .175), ((-.035, .022), (-.042, -.008), (-.022, -.032))), ("foot", (.035, .095), ((-.034, .018), (-.040, -.006), (-.018, -.020)))):
        drg += [spl(f"{n}{i}", [(px, py, z+.008, .011), (px+dx, py+dy, z+.006, .010)], G) for i, (dx, dy) in enumerate(ds)]
    pts = [(-.035, .235), (-.040, .200), (-.022, .170), (.005, .150), (.040, .146), (.075, .150), (.103, .174), (.125, .202), (.152, .222), (.183, .215)]
    drg += [ball(f"scale{i}", [x, y, z+.032-i*.0012], [.024, .024, .010], G) for i, (x, y) in enumerate(pts)]
    drg += [spl(f"fin{i}", [(x, y, z, .012), (x+dx, y+dy, z, .010)], G) for i, (x, y, dx, dy) in enumerate(((-.070, .210, -.028, .000), (-.038, .128, -.018, -.024), (.045, .118, .004, -.030), (.140, .185, .022, -.022), (.165, .248, .006, .032)))]
    ring = [ball(f"knob{i}", [x, y, .040], [.022, .022, .018], T) for i, (x, y) in enumerate(())]
    layers = {"Plaque": plate, "Dragon": drg+ring}
    return ("Mass: an upright fired-clay plaque with a three-lobed arched top and a hollow arched foot that sits astride the ridge. Cut: the field inside a raised rim. Relief: a coiling dragon with horns, jaws, whiskers, claws, scales and a pearl.",
            tags("roof_tile", ["ridge plaque", "dragon tile", "ridge end tile", "mangwa"], "roof", M(Plaque="roof_tile", Dragon="roof_tile"), setting=["palace", "shrine"], depicts="dragon"), layers_of(layers))


# ================================================================ windows and doors
def mitres(n, w, h, f, y0, dp):
    """Seams at the four corners of a frame on its front face."""
    ym = y0+h/2
    return grp(n, [box("m", [sx*(w/2-f/2), ym+sy*(h/2-f/2), dp/2], [.008, f*1.6, .03], W_D, rotate=[0, 0, -sx*sy*45]) for sx in (1, -1) for sy in (1, -1)], mode="sub")


def seg(n, x0, y0, x1, y1, z, w, dp, c):
    return box(n, [(x0+x1)/2, (y0+y1)/2, z], [abs(x1-x0)+w, abs(y1-y0)+w, dp], c)


def lower(shapes, dz): return shapes


def window_lattice_flower():
    WW, H, f, dp = 1.14, 1.66, .10, .40
    frame = [box("jamb", [WW/2-f/2, H/2, 0], [f, H, dp], W, mirror="x"), box("lintel", [0, H-f/2, 0], [WW, f, dp], W), box("sill", [0, f/2, 0], [WW, f, dp], W),
             mitres("mitres", WW, H, f, 0, dp), box("bead", [WW/2-f+.004, H/2, dp/2], [.022, H-2*f, .05], W_D, mode="sub", mirror="x"),
             box("bead_h", [0, H-f+.004, dp/2], [WW-2*f, .022, .05], W_D, mode="sub")]
    iw, ih = WW-2*f-.008, H-2*f-.008; ym = H/2; z = .12; sw = .045
    sash = [box("stile", [iw/2-sw/2, ym, z], [sw, ih, .07], W_L, mirror="x"), box("rail_t", [0, ym+ih/2-sw/2, z], [iw-2*sw+.01, sw, .068], W_L), box("rail_b", [0, ym-ih/2+sw/2, z], [iw-2*sw+.01, sw, .068], W_L)]
    cw, ch = iw-2*sw+.02, ih-2*sw+.02
    d = cw/5                                      # triangular lattice: three families through common points
    fam = []
    for i, a in enumerate((0, 60, -60)):
        m = int(math.hypot(cw, ch)/d)+2
        if m % 2 == 0: m += 1
        fam.append(grp(f"fam{i}", [box("bar", [0, 0, 0], [.030, 2.2, .030-i*.002], W_L, repeat=lin(m, 1, 1, d))], at=[0, 0, 0], rotate=[0, 0, a]))
    s3 = 3**.5
    bosses = []
    for k in range(-4, 5):
        for m in range(-8, 9):
            x = k*d; y = m*2*d/s3+(k % 2)*d/s3
            if abs(x) < cw/2-.05 and abs(y) < ch/2-.05: bosses.append(zc(f"f{k}_{m}", x, y, .008, .040, .032, W_L, round=.4))
    lattice = grp("lattice", [*fam, *bosses, box("clip", [0, 0, 0], [cw, ch, .3], W_L, mode="intersect")], at=[0, ym, z])
    paper = [box("sheet", [0, ym, z-.030], [iw-.05, ih-.05, .016], PAPER)]
    metal = [box("hinge", [-iw/2+.018, ym+s*.52, z+.038], [.030, .10, .014], IR, round=.2) for s in (1, -1)]+[zc("pull", iw/2-.022, ym, z+.046, .022, .024, IR, round=.4)]
    layers = [L("Wood", frame, .75), L("Wood_leaf", sash+[lattice], .7), L("Paper_leaf", paper, .95), L("Metal_leaf", metal, .5, 1)]
    mats = M(Wood="pine", Wood_leaf="pine", Paper_leaf="paper", Metal_leaf="iron")
    parts = {"leaf": {"layers": ["Wood_leaf", "Paper_leaf", "Metal_leaf"], "joint": "hinge", "pivot": [R([-iw/2])[0], 0, z], "axis": [0, 1, 0]}}
    return ("Mass: a deep mitred timber frame with one hinged sash: a star lattice of three families of bars with a flower boss at each crossing, paper behind. Repeats: bars and bosses. Cut: corner mitres, bead groove.",
            tags("window", ["flower lattice window", "star lattice window", "paper window", "hanok window"], "opening", mats, parts=parts, cut={"shape": "rect", "at": [0, f/2, 0], "size": [WW-f, H-f]}, **ARCH), layers)


def transom_frame(WW, H, f, dp):
    return [box("jamb", [WW/2-f/2, H/2, 0], [f, H, dp], W, mirror="x"), box("lintel", [0, H-f/2, 0], [WW, f, dp], W), box("sill", [0, f/2, 0], [WW, f, dp], W),
            mitres("mitres", WW, H, f, 0, dp), box("bead", [WW/2-f+.004, H/2, dp/2], [.022, H-2*f, .05], W_D, mode="sub", mirror="x"),
            box("bead_h", [0, H-f+.004, dp/2], [WW-2*f, .022, .05], W_D, mode="sub")]


def transom_lattice():
    WW, H, f, dp = 1.70, .84, .09, .40; iw, ih = WW-2*f, H-2*f; ym = H/2; z = .12
    a, b = iw/2, ih/2; w = .034; bars = []
    def add(x0, y0, x1, y1, m="xy"):
        bars.append(box(f"s{len(bars)}", [(x0+x1)/2, (y0+y1)/2, 0], [abs(x1-x0)+w, abs(y1-y0)+w, .045-(len(bars) % 5)*.001], W_L, mirror=m) if m else
                    box(f"s{len(bars)}", [(x0+x1)/2, (y0+y1)/2, 0], [abs(x1-x0)+w, abs(y1-y0)+w, .046], W_L))
    X, Y = a-.11, b-.095                                      # inner rectangle
    add(0, Y, X, Y); add(X, 0, X, Y)
    for x in (.10, .33, .55): add(x, Y, x, b+.02)             # ticks to the frame
    for y in (0, .14): add(X, y, a+.02, y)
    add(0, .19, .20, .19); add(.20, 0, .20, .19)              # the central paper field
    add(.20, .09, .48, .09); add(.48, 0, .48, .17); add(.36, .09, .36, Y)
    add(.48, .17, X, .17); add(.60, 0, .60, .17); add(.20, .19, .20, Y); add(.48, .0, X, .0)
    lattice = grp("lattice", bars, at=[0, ym, z])
    paper = [box("sheet", [0, ym, z-.028], [iw+.02, ih+.02, .016], PAPER)]
    layers = [L("Wood", transom_frame(WW, H, f, dp), .75), L("Lattice", [lattice], .7), L("Paper", paper, .95)]
    return ("Mass: a low wide mitred frame with a stepped lattice round a central paper field and two side fields. Symmetry: x and y. Fixed light over a door. Cut: mitres, bead groove.",
            tags("window", ["transom", "lattice transom", "fanlight", "hanok window"], "opening", M(Wood="pine", Lattice="pine", Paper="paper"), cut={"shape": "rect", "at": [0, f/2, 0], "size": [WW-f, H-f]}, **ARCH), layers)


def transom_carved():
    WW, H, f, dp = 1.70, .76, .09, .40; iw, ih = WW-2*f, H-2*f; ym = H/2; z = .13
    inner = [box("jamb2", [iw/2-.022, ym, z], [.044, ih, .09], W_L, mirror="x"), box("rail2", [0, ym+ih/2-.022, z], [iw, .044, .088], W_L), box("rail3", [0, ym-ih/2+.022, z], [iw, .044, .088], W_L)]
    r = .024
    v = []
    def S_(n, pts, mirror="x"):
        v.append(grp(n, [spl("s", [(x, y, 0, q) for x, y, q in pts], W_L)], mirror=mirror))
    b = ih/2-.04
    for sy, s in ((1, "u"), (-1, "d")):
        S_("stem"+s, [(.10, sy*.030, r), (.19, sy*.075, r), (.30, sy*.050, r), (.40, sy*.000, r*1.1), (.52, sy*-.0, r), (.60, sy*.07, r), (.70, sy*.085, r*.9)])
        v.append(grp("c1"+s, [volute("v", .245, sy*.125, 0, .095, 1.35, r, W_L, a0=-90*sy, hand=sy)], mirror="x"))
        v.append(grp("c2"+s, [volute("v", .555, sy*.120, 0, .100, 1.35, r, W_L, a0=200 if sy > 0 else 160, hand=sy)], mirror="x"))
        S_("leafa"+s, [(.36, sy*.03, r*.9), (.40, sy*.12, r), (.38, sy*b, .012)])
        S_("leafb"+s, [(.66, sy*.085, r*.9), (.71, sy*.15, r*.9), (.77, sy*b, .012)])
        S_("leafc"+s, [(.63, sy*.05, r*.8), (.72, sy*.035, r*.9), (.775, sy*.075, .011)])
        S_("tie"+s, [(.245, sy*.21, r*.8), (.245, sy*(b+.03), r*.7)])
    S_("end", [(.50, 0, r), (.70, 0, r*.9), (.80, 0, r*.8)])
    flower = []
    for i in range(10):
        a = i*36+90; q = math.radians(a); ln = .15 if i % 5 == 0 else .135
        flower.append(petal(f"p{i}", .095*math.cos(q), .095*math.sin(q), .008, a, ln, .072, .052, W_L))
        flower.append(ball(f"rib{i}", [.10*math.cos(q), .10*math.sin(q), .032], [.090, .017, .016], W_L, rotate=[0, 0, a]))
    flower += [zc("boss", 0, 0, .026, .078, .040, W_L, round=.3), zc("ring", 0, 0, .048, .045, .018, W_D, mode="sub"), zc("eye", 0, 0, .040, .030, .030, W, round=.4)]
    carve = grp("carving", v+flower, at=[0, ym, z])
    back = [box("board", [0, ym, z-.050], [iw+.02, ih+.02, .02], "#38241a")]
    layers = [L("Wood", transom_frame(WW, H, f, dp), .75), L("Carving", inner+[carve], .65), L("Backing", back, .9)]
    return ("Mass: a low mitred frame with a pierced carving of curling vines round one many-petalled flower, over a dark board. Symmetry: x, and the vines above and below. Cut: mitres, bead groove.",
            tags("window", ["carved transom", "transom", "pierced panel", "fanlight"], "opening", M(Wood="pine", Carving="pine", Backing="pine"), cut={"shape": "rect", "at": [0, f/2, 0], "size": [WW-f, H-f]}, setting=["palace", "shrine", "home"]), layers)


def door_lattice_double():
    WW, H, f, dp = 1.62, 2.30, .11, .40; iw = WW-2*f; y0, y1 = .10, H-f
    frame = [box("jamb", [WW/2-f/2, H/2, 0], [f, H, dp], W, mirror="x"), box("lintel", [0, H-f/2, 0], [WW, f, dp+.01], W), box("threshold", [0, y0/2, 0], [WW-.02, y0, dp+.04], W_D, round=.06),
             grp("mitres", [box("m", [sx*(WW/2-f/2), H-f/2, dp/2], [.008, f*1.6, .03], W_D, rotate=[0, 0, -sx*45]) for sx in (1, -1)], mode="sub"),
             box("bead", [iw/2+.006, (y0+y1)/2, dp/2], [.024, y1-y0, .05], W_D, mode="sub", mirror="x")]
    layers = [L("Wood", frame, .75)]; mats = M(Wood="pine"); parts = {}; z = .11
    for side, s in (("left", -1), ("right", 1)):
        lw = iw/2-.005; cx = s*iw/4; h = y1-y0-.008; ym = (y0+y1)/2; sw = .075; inner = lw-2*sw
        yb = y0+.004; panel_top = yb+.50; top = y1-.004-sw
        wood = [box("stile", [cx+d*(lw/2-sw/2), ym, z], [sw, h, .07], W_L, round=.05) for d in (-1, 1)]
        wood += [box("rail_t", [cx, y1-.004-sw/2, z], [inner+.01, sw, .066], W_L), box("rail_b", [cx, yb+sw/2, z], [inner+.01, sw, .066], W_L),
                 box("rail_m", [cx, panel_top, z], [inner+.01, sw, .066], W_L),
                 box("panel", [cx, (yb+sw+panel_top-sw/2)/2, z-.008], [inner+.02, panel_top-sw*1.5-yb+.02, .040], W),
                 box("field", [cx, (yb+sw+panel_top-sw/2)/2, z+.014], [inner-.09, panel_top-sw*1.5-yb-.09, .020], W_L, round=.15)]
        gy0 = panel_top+sw/2; gh = top-gy0
        wood.append(box("upright", [cx, gy0+gh/2, z+.006], [.028, gh+.02, .030], W_L, repeat=lin(6, 1, 1, inner/7)))
        sp = .060
        for i, (cy, m) in enumerate(((top-.030-1.5*sp, 4), (gy0+gh*.50, 5), (gy0+.030+1.5*sp, 4))):
            cyy = cy
            wood.append(box(f"cross{i}", [cx, cyy, z+.002], [inner+.02, .028, .026], W_L, repeat=lin(1, m, 1, 0, sp, 0)))
        xr = cx-s*(lw/2-sw/2); yr = 1.08
        metal = [box("plate", [xr, yr, z+.038], [.048, .17, .014], IR, round=.2),
                 grp("ring", [zc("o", xr, yr-.045, z+.056, .040, .018, IR, round=.3), zc("i", xr, yr-.045, z+.056, .022, .1, IR, mode="sub")]),
                 ball("staple", [xr, yr-.004, z+.048], .030, IR)]
        xh = cx+s*(lw/2-.030)
        for i, y in enumerate((.36, 1.92)):
            metal += [box(f"strap{i}", [xh, y, z+.038], [.060, .050, .012], IR), cyl(f"knuckle{i}", [cx+s*(lw/2-.004), y, z+.042], .016, .13, IR, round=.3)]
        paper = [box("sheet", [cx, gy0+gh/2, z-.022], [inner+.04, gh+.04, .016], PAPER)]
        layers += [L(f"Wood_{side}", wood, .7), L(f"Paper_{side}", paper, .95), L(f"Metal_{side}", metal, .5, 1)]
        mats.update(M(**{f"Wood_{side}": "pine", f"Paper_{side}": "paper", f"Metal_{side}": "iron"}))
        parts[f"{side}_leaf"] = {"layers": [f"Wood_{side}", f"Paper_{side}", f"Metal_{side}"], "joint": "hinge", "pivot": [R([s*iw/2])[0], 0, z], "axis": [0, 1, 0]}
    return ("Mass: a deep timber frame with a threshold, two hinged leaves each with a raised lower panel and above it uprights crossed by three bands of rails, paper behind. Repeats: uprights and rails. Mirrored leaves. Added: ring pulls, strap hinges.",
            tags("door", ["double doors", "lattice doors", "paper doors", "hanok door"], "opening", mats, parts=parts, cut={"shape": "rect", "at": [0, 0, 0], "size": [WW-f, H-f/2]}, **ARCH), layers)


# ================================================================ part 2
def circle_ring(n, y, ro, ri, z, dp, c, **k):
    return grp(n, [zc("o", 0, y, z, ro, dp, c), zc("i", 0, y, z, ri, dp+.2, c, mode="sub")], **k)


def window_round_lattice():
    ro, cy, dp = .62, .62, .40; z = .11
    frame = [circle_ring("ring", cy, ro, .52, 0, dp, W), circle_ring("lip", cy, ro+.004, .575, dp/2, .05, W_L), circle_ring("bead", cy, .565, .545, dp/2, .05, W_D, mode="sub")]
    sash = [circle_ring("sash", cy, .535, .470, z, .07, W_L)]
    ps = (-.35, -.25, -.15, 0, .15, .25, .35)
    w = .030
    grid = grp("grid", [box(f"v{i}", [x, 0, 0], [w, 1.0, .046], W_L) for i, x in enumerate(ps)] + [box(f"h{i}", [0, y, 0], [1.0, w, .044], W_L) for i, y in enumerate(ps)]
               + [box("cross_w", [0, 0, 0], [.50-w, .30-w, .2], W_L, mode="sub"), box("cross_t", [0, 0, 0], [.30-w, .50-w, .2], W_L, mode="sub"), zc("clip", 0, 0, 0, .49, .3, W_L, mode="intersect")], at=[0, cy, z])
    paper = [zc("sheet", 0, cy, z-.028, .495, .016, PAPER)]
    layers = [L("Wood", frame, .75), L("Wood_leaf", sash+[grid], .7), L("Paper_leaf", paper, .95)]
    parts = {"leaf": {"layers": ["Wood_leaf", "Paper_leaf"], "joint": "hinge", "pivot": [-.51, cy, z], "axis": [0, 1, 0]}}
    return ("Mass: a deep round timber frame with a round sash: a square grid of bars left open in a cross-shaped paper field in the middle. Symmetry: x and y. Cut: the cross field, a bead groove.",
            tags("window", ["round window", "moon window", "lattice window", "hanok window"], "opening", M(Wood="pine", Wood_leaf="pine", Paper_leaf="paper"), parts=parts,
                 cut={"shape": "circle", "at": [0, round(cy-.575, 3), 0], "size": [1.15, 1.15]}, **ARCH), layers)


def door_sliding_paper():
    WW, H, f, dp = 1.90, 2.12, .09, .40; iw = WW-2*f; y0, y1 = .09, H-f
    frame = [box("jamb", [WW/2-f/2, H/2, 0], [f, H, dp], W, mirror="x"), box("lintel", [0, H-f/2, 0], [WW+.08, f, dp+.02], W), box("sill", [0, y0/2, 0], [WW+.08, y0, dp+.04], W_D),
             box("track_a", [0, y0, .115], [iw, .03, .045], W_D, mode="sub"), box("track_b", [0, y0, .035], [iw, .03, .045], W_D, mode="sub")]
    h = y1-y0+.012; ym = y0+h/2-.012; lw = iw/2+.03; sw = .055
    def leaf(cx, z, t):
        return [box("stile", [cx+d*(lw/2-sw/2), ym, z], [sw, h, t], W_L, round=.04) for d in (-1, 1)] + [box("rail_t", [cx, ym+h/2-sw/2, z], [lw-2*sw+.01, sw, t-.003], W_L), box("rail_b", [cx, ym-h/2+sw/2+.0, z], [lw-2*sw+.01, sw, t-.003], W_L)]
    zp, zl = .115, .040
    cp, cl = -(iw/2-lw/2), iw/2-lw/2
    pw = leaf(cp, zp, .055); pp = [box("sheet", [cp, ym, zp+.004], [lw-2*sw+.03, h-2*sw+.03, .022], PAPER)]
    lwd = leaf(cl, zl, .055); inner = lw-2*sw; gh = h-2*sw; top = ym+gh/2
    lwd.append(box("upright", [cl, ym, zl+.004], [.028, gh+.02, .030], W_L, repeat=lin(8, 1, 1, inner/9)))
    for i, (cy, m) in enumerate(((top-.14, 3), (ym+.02, 4), (ym-gh/2+.14, 3))):
        lwd.append(box(f"cross{i}", [cl, cy, zl], [inner+.02, .028, .026], W_L, repeat=lin(1, m, 1, 0, .072, 0)))
    pl = [box("sheet", [cl, ym, zl-.022], [inner+.03, gh+.03, .014], PAPER)]
    def pulls(x, z): return [box("plate", [x, 1.05, z+.030], [.030, .15, .012], IR, round=.3), box("grip", [x, 1.05, z+.043], [.018, .09, .022], IR, round=.3)]
    layers = [L("Wood", frame, .75), L("Wood_paper_leaf", pw, .7), L("Paper_paper_leaf", pp, .95), L("Metal_paper_leaf", pulls(cp+lw/2-sw/2, zp), .5, 1),
              L("Wood_lattice_leaf", lwd, .7), L("Paper_lattice_leaf", pl, .95), L("Metal_lattice_leaf", pulls(cl+lw/2-sw/2, zl), .5, 1)]
    mats = M(Wood="pine", Wood_paper_leaf="pine", Paper_paper_leaf="paper", Metal_paper_leaf="iron", Wood_lattice_leaf="pine", Paper_lattice_leaf="paper", Metal_lattice_leaf="iron")
    parts = {f"{n}_leaf": {"layers": [f"Wood_{n}_leaf", f"Paper_{n}_leaf", f"Metal_{n}_leaf"], "joint": "slide", "pivot": [R([x])[0], round(ym, 3), z], "axis": [1, 0, 0]}
             for n, x, z in (("paper", cp, zp), ("lattice", cl, zl))}
    return ("Mass: a deep timber frame with two tracks: a plain paper leaf in front on the left, a lattice leaf behind it on the right. Repeats: uprights, three bands of cross rails. Cut: tracks. Each leaf slides along x.",
            tags("door", ["sliding door", "paper door", "changhoji door", "hanok door"], "opening", mats, parts=parts, cut={"shape": "rect", "at": [0, 0, 0], "size": [WW-f, H-f/2]}, **ARCH), layers)


def post_square_plain():
    H, a = 2.7, .52
    q = a*2**.5-.09
    body = grp("timber", [box("b", [0, H/2, 0], [a, H, a], W_L), box("ch", [0, H/2, 0], [q, H+.1, q], W_L, rotate=[0, 45, 0], mode="intersect")])
    h = a/2
    def crack(n, pts): return spl(n, [(x, y*H/3.0, z, q*1.35) for x, y, z, q in pts], W_D, mode="sub")
    def on(face, u, y, r, d=0):
        return {"f": (u, y, h-d, r), "b": (u, y, -h+d, r), "r": (h-d, y, u, r), "l": (-h+d, y, u, r)}[face]
    cracks = []
    for i, (face, pts) in enumerate((("f", ((-.045, 3.02, .016), (-.055, 2.55, .019), (-.038, 2.10, .014), (-.050, 1.75, .010))), ("f", ((.075, -.02, .017), (.062, .45, .018), (.080, .90, .012), (.070, 1.20, .010))),
                                     ("r", ((.020, 3.02, .014), (.045, 2.50, .016), (.025, 1.90, .013), (.040, 1.40, .010))), ("r", ((-.060, .80, .010), (-.070, .35, .016), (-.055, -.02, .016))),
                                     ("b", ((.030, 2.40, .010), (.010, 1.80, .018), (.035, 1.10, .016), (.015, .55, .010))), ("l", ((-.020, 3.02, .016), (-.005, 2.30, .016), (-.035, 1.55, .010))))):
        cracks.append(crack(f"crack{i}", [on(face, u, y, r) for u, y, r in pts]))
    knot = [circle_ring("knot_f", 1.55, .075, .045, h, .022, W_D, mode="sub"), zc("knot_eye", .006, 1.55, h-.002, .022, .016, W_D),
            zc("knot2", -.085, .62, h, .020, .016, W_D, mode="sub")]
    for o in knot: o["at"] = [o["at"][0]+.02, o["at"][1], o["at"][2]]
    tool = [box(f"adze{i}", [x, y, z], [sx, sy, sz], W_D, mode="sub", rotate=rot) for i, (x, y, z, sx, sy, sz, rot) in enumerate((
        (h, H, h-.03, .08, .09, .08, [30, 40, 35]), (-h+.02, H, -.03, .07, .05, .09, [20, 10, 45]), (h-.01, .02, h-.01, .09, .07, .09, [40, 45, 20]), (-h, .9, h-.02, .045, .14, .045, [0, 45, 8])))]
    rings = [circle_ring("end_ring", 0, .10, .085, 0, .02, W_D)]
    top = [grp("annual", [cyl("o", [0, 0, 0], r, .014, W_D), cyl("i", [0, 0, 0], r-.009, .1, W_D, mode="sub")], at=[.02, H, -.01], mode="sub") for r in (.065, .125, .185)]
    heart = [box("split", [.02, H, -.01], [.012, .06, a], W_D, mode="sub", rotate=[0, 25, 0])]
    return ("Mass: one square hewn pillar with chamfered edges, flat at both ends. Cut: long drying cracks on every face, a knot, adze chips at the corners, growth rings and a split in the end grain.",
            tags("pillar", ["square post", "wooden pillar", "timber column", "post"], "ground", M(Wood="pine"), setting=["home", "palace", "shrine"]),
            [L("Wood", [body, *cracks, *knot, *tool, *top, *heart], .75)])


def beam_curved():
    hz = .12
    def yc(x): return .175+(.30*(1+math.cos(math.pi*(x-.08)/.92))/2 if abs(x-.08) < .92 else 0)
    xs = [-1.0+i*.125 for i in range(17)]
    bow = grp("bow", [spl("log", [(x, yc(x), 0, .175+.018*math.sin(x*3.1+1)) for x in xs], W_L), box("faces", [0, .5, 0], [2.06, 1.4, 2*hz], W, mode="intersect")])
    ends = [box("end", [s*1.07, .175, 0], [.24, .30, 2*hz+.012], W_L, bevel=.04) for s in (1, -1)]
    tenons = [box("tenon", [s*1.245, .175, 0], [.13, .15, .11], W) for s in (1, -1)]
    cracks = []
    for s in (1, -1):
        z = s*hz
        for i, (x0, x1, dy, r) in enumerate(((-1.20, -.20, .02, .016), (-.55, .65, -.075, .013), (.30, 1.20, .045, .014))):
            pts = [(x0+(x1-x0)*k/6, yc(x0+(x1-x0)*k/6)+dy+.012*math.sin(k*2.3+i), z, max(.010, r*(1-abs(k-3)/5))) for k in range(7)]
            cracks.append(spl(f"crack{i}{'f' if s > 0 else 'b'}", pts, W_D, mode="sub"))
    knot = [circle_ring("knot", yc(.25)+.03, .040, .024, hz, .02, W_D, mode="sub")]
    knot[0]["at"] = [.25, 0, 0]
    pegs = [zc("peg", s*1.06, .175, 0, .028, 2*hz+.04, W_D, round=.2) for s in (1, -1)]
    return ("Mass: a naturally bowed timber, hewn flat on its two faces, with squared ends and a tenon at each. Cut: long cracks following the bow, a knot. Added: wooden pegs through the ends.",
            tags("beam", ["curved beam", "tie beam", "bowed timber", "rafter beam"], "wall", M(Wood="pine", Pegs="pine"), setting=["home", "palace", "shrine"]),
            [L("Wood", [bow, *ends, *tenons, *cracks, *knot], .75), L("Pegs", pegs, .7)])


def railing_wood():
    half = 1.0; pw = .11
    wood = [box("post", [half-pw/2, .42, 0], [pw, .84, pw], W, bevel=.10, mirror="x"),
            box("neck", [half-pw/2, .855, 0], [.075, .04, .075], W_D, mirror="x"), box("knob", [half-pw/2, .925, 0], [.115, .11, .115], W, bevel=.22, mirror="x"),
            box("sill", [0, .075, 0], [2*half-pw, .13, .095], W_D), box("mid", [0, .415, 0], [2*half-pw, .07, .10], W),
            cyl("top_rail", [0, .735, 0], .042, 2*half-pw, W_L, axis="x")]
    iw = 2*half-2*pw; pitch = iw/4
    panels = [box("board", [0, .26, 0], [2*half-pw, .26, .045], W_L)]
    for i in range(4):
        x = -iw/2+pitch*(i+.5)
        panels.append(grp(f"cloud{i}", [zc("c", 0, 0, 0, .062, .3, W_D), zc("s", .072, -.008, 0, .046, .3, W_D, mirror="x"), zc("t", .036, .030, 0, .036, .3, W_D, mirror="x"), zc("u", .038, -.034, 0, .032, .3, W_D, mirror="x")], at=[x, .26, 0], mode="sub"))
        wood.append(grp(f"frame{i}", [box("o", [0, 0, 0], [pitch-.075, .22, .066], W), box("i", [0, 0, 0], [pitch-.11, .185, .2], W, mode="sub")], at=[x, .26, 0]))
    for i in range(1, 4):
        x = -iw/2+pitch*i
        wood += [box(f"stud{i}", [x, .26, 0], [.055, .28, .075], W),
                 box(f"bal{i}", [x, .565, 0], [.055, .24, .055], W), box(f"foot{i}", [x, .47, 0], [.085, .045, .085], W_D, bevel=.2),
                 box(f"cup{i}", [x, .675, 0], [.090, .060, .090], W, bevel=.15)]
    wood += [box("peg", [half-pw/2, .415, pw/2], [.035, .035, .02], W_D, mirror="xz")]
    return ("Mass: a veranda railing: two posts with square knobs, a sill, a middle rail, a round top rail on turned blocks. Low panels pierced with cloud shapes. Ends square so that sections repeat in a row. Repeats: four panels.",
            tags("railing", ["veranda railing", "wooden fence", "balustrade", "banister"], "ground", M(Wood="pine", Panels="pine"), setting=["home", "palace", "garden"]),
            [L("Wood", wood, .7), L("Panels", panels, .75)])


def gable_painted():
    X = 1.46
    def y(u):
        t = u/X; return 1.30-.86*t-.13*math.sin(math.pi*t)+.17*t**4
    us = [X*i/10 for i in range(11)]
    def band(n, dy, r, z0, z1, c, to=X):
        pts = [(-.06, y(0)+dy-.035, (z0+z1)/2, r)]+[(u, y(u)+dy, (z0+z1)/2, r) for u in us if u <= to]
        d = z1-z0
        sh = [spl("s", pts, c)]
        if d < 2*r: sh.append(box("slab", [.7, .8, (z0+z1)/2], [2.2, 2.4, d], c, mode="intersect"))
        sh.append(box("half", [1.0, .8, 0], [2.0, 2.6, 2], c, mode="intersect"))
        return grp(n, [grp("k", sh)], mirror="x")
    tile = [band("bed", .045, .11, -.30, .02, T_D), band("roll_front", .165, .040, -.03, .07, T_L), band("roll_mid", .185, .052, -.16, -.04, T), band("roll_back", .150, .048, -.30, -.18, T_D)]
    u = .13; i = 0
    while u < X-.02:
        yy = y(u)+.035
        tile += [zc(f"disc{i}", u, yy, .045, .076, .10, T_L, round=.12, mirror="x"), zc(f"rim{i}", u, yy, .10, .048, .024, T_D, mode="sub", mirror="x"), zc(f"boss{i}", u, yy, .088, .028, .030, T, round=.4, mirror="x")]
        if u+.08 < X: tile.append(ball(f"drip{i}", [u+.082, y(u+.082)-.008, .055], [.10, .075, .050], T, mirror="x"))
        u += .166; i += 1
    cap = [box("cap", [0, y(0)+.215, -.10], [.22, .15, .36], T_L, round=.35), box("cap_top", [0, y(0)+.30, -.10], [.13, .07, .30], T, round=.4), zc("cap_face", 0, y(0)+.205, .075, .062, .03, T_D, round=.3), zc("cap_boss", 0, y(0)+.205, .092, .028, .02, T_L, round=.4)]
    RD, RD_D = "#8c3b2c", "#6c2b20"
    boards = [band("board", -.165, .135, -.085, .005, RD), band("board_line", -.245, .022, -.01, .018, RD_D), band("soffit", -.10, .07, -.28, -.07, W_D)]
    ay = y(0)-.20
    pend = grp("pendant", [box("stem", [0, -.14, 0], [.11, .34, .05], RD), zc("l0", 0, -.02, 0, .10, .048, RD), zc("l1", .075, -.19, 0, .075, .046, RD, mirror="x"),
                           zc("l2", 0, -.33, 0, .078, .044, RD), box("tip", [0, -.40, 0], [.07, .07, .042], RD, rotate=[0, 0, 45])], at=[0, ay, .02])
    carve = [volute("v1", .075, ay-.19, .046, .052, 1.3, .012, "#b5624a", a0=180), volute("v2", -.075, ay-.19, .046, .052, 1.3, .012, "#b5624a", a0=0, hand=-1),
             volute("v3", .030, ay-.015, .047, .050, 1.2, .012, "#b5624a", a0=180, hand=-1), volute("v4", -.030, ay-.015, .047, .050, 1.2, .012, "#b5624a", a0=0),
             zc("dot", 0, ay-.33, .042, .028, .03, "#b5624a", round=.4), spl("rib", [(0, ay-.07, .046, .012), (0, ay-.27, .044, .012)], "#b5624a")]
    low = min(y(u_)-.30 for u_ in us if u_ < X-.05)
    lift = lambda n, sh: [grp(n, sh, at=[0, round(-low, 3), 0])]
    return ("Mass: the end of a tiled roof: two bowed slopes meeting at a ridge cap, three tile rolls, a verge of round end tiles with drips over red boards and a carved pendant at the apex. Symmetry: x. Repeats: end tiles.",
            tags("gable", ["gable end", "roof gable", "tiled gable", "hanok roof"], "roof", M(Tile="roof_tile", Wood={"material": "pine", "finish": ["painted"]}, Carving={"material": "pine", "finish": ["painted"]}), setting=["home", "palace", "shrine"]),
            [L("Tile", lift("t", tile+cap), .7), L("Wood", lift("w", boards+[pend]), .75), L("Carving", lift("c", carve), .7)])


def facets(n, r, c, cx, cy, cz, hx, hy, hz, m, depth, size=.3, tilt=16):
    """Big tilted planes knocking the sides of a rough block."""
    out = []
    for i in range(m):
        a = i*2*math.pi/m+r.uniform(-.25, .25)
        dx, dz = math.cos(a), math.sin(a); k = min(hx/max(1e-6, abs(dx)), hz/max(1e-6, abs(dz)))
        d = depth*r.uniform(.5, 1.1)
        out.append(box(f"{n}{i}", [cx+dx*(k+size/2-d), cy+r.uniform(-hy*.7, hy*.7), cz+dz*(k+size/2-d)], [size, size, size], c, mode="sub",
                       rotate=[round(r.uniform(-tilt, tilt), 1), round(-math.degrees(a)+r.uniform(-12, 12), 1), round(r.uniform(-tilt, tilt), 1)]))
    return out


def plinth_square():
    r = random.Random(11); C, CD, CL = "#b3b0a6", "#8d8a81", "#c2bfb5"
    base = [grp("rough", [box("a", [0, .15, 0], [.72, .30, .72], C, cone=.14, round=.10), box("b", [0, .15, 0], [.70, .36, .70], C, rotate=[5, 6, -4], mode="intersect"),
                          box("c", [0, .15, 0], [.71, .37, .71], C, rotate=[-4, -5, 5], mode="intersect"), box("level", [0, -.2, 0], [1.2, .4, 1.2], C, mode="sub")])]
    for side in range(4):
        kids = []
        for i, x in enumerate((-.25, -.12, .01, .13, .26)):
            s_ = r.uniform(.17, .23); y = r.uniform(.06, .19); d = r.uniform(.022, .040)
            kids.append(box(f"n{i}", [x+r.uniform(-.03, .03), y, .325-(y-.15)*.15+s_*.707-d], [s_, s_, s_], "#a7a49a", rotate=[round(45+r.uniform(-12, 12), 1), round(r.uniform(-14, 14), 1), round(r.uniform(-40, 40), 1)]))
        base.append(grp(f"dents{side}", kids, rotate=[0, side*90, 0], mode="sub"))
    top = [box("dressed", [0, .46, 0], [.45, .38, .45], CL, cone=.22, round=.03),
           box("chip_a", [.20, .65, .20], [.08, .07, .08], C, mode="sub", rotate=[35, 45, 20]), box("chip_b", [-.23, .33, .22], [.07, .10, .07], C, mode="sub", rotate=[20, 40, 35]),
           spl("crack", [(-.06, .66, .185, .010), (-.035, .55, .200, .011), (-.065, .45, .210, .010)], CD, mode="sub")]
    for i in range(14):
        x, y = r.uniform(-.14, .14), r.uniform(.33, .60); top.append(box(f"tool{i}", [x, y, .238-(y-.27)*.13], [.050, .010, .014], CD, mode="sub", rotate=[0, 0, r.uniform(25, 40)]))
    return ("Mass: a squat rough granite block with a dressed, tapering square top to carry a pillar. Cut: big broken planes round the base, knocked corners, chisel strokes, a crack and chips.",
            tags("plinth", ["pillar stone", "column base", "foundation stone", "plinth stone"], "ground", M(Base="granite", Top="granite"), setting=["home", "palace", "shrine"]),
            [L("Base", base, .95), L("Top", top, .85)])


def plinth_round():
    r = random.Random(4); C, CD, CL = "#b3b0a6", "#8d8a81", "#c2bfb5"
    slab = [box("slab", [0, .085, 0], [.74, .17, .74], C, round=.10)]
    for i, (x, y, z, s) in enumerate(((.37, .17, .37, .10), (-.37, .02, .36, .09), (-.36, .17, -.37, .12), (.38, .10, -.10, .06), (.05, .175, .375, .05))):
        slab.append(box(f"chip{i}", [x, y, z], [s, s, s], CD, mode="sub", rotate=[35, 45+i*17, 25]))
    slab.append(spl("crack", [(.12, .171, .34, .010), (.17, .09, .371, .011), (.14, .00, .372, .010)], CD, mode="sub"))
    drum = [lathe("drum", [0, .165, 0], [[.335, 0], [.345, .035], [.335, .085], [.30, .11], [.268, .115], [.275, .145], [.268, .17], [.238, .18], [.243, .30], [.243, .43], [.232, .545], [.215, .565]], CL),
            box("chip_top", [.20, .73, .11], [.09, .06, .09], C, mode="sub", rotate=[35, 30, 30]), box("chip_foot", [-.30, .25, .17], [.08, .08, .08], C, mode="sub", rotate=[30, 50, 20]),
            spl("flaw", [(-.03, .72, .236, .010), (-.005, .62, .246, .011), (-.035, .52, .244, .010), (-.02, .45, .246, .010)], CD, mode="sub"),
            cyl("seat", [0, .73, 0], .075, .09, CD, mode="sub")]
    return ("Mass: a round granite drum with a torus moulding on a square slab, a socket hole in the top for the pillar tenon. Cut: chips on the edges, hairline cracks, the socket.",
            tags("plinth", ["round pillar stone", "column base", "foundation stone", "drum base"], "ground", M(Slab="granite", Drum="granite"), setting=["palace", "shrine", "home"]),
            [L("Slab", slab, .9), L("Drum", drum, .85)])


def balustrade_stair_stone():
    C, CD, CL = "#aeaba1", "#85827a", "#c0bdb3"
    stone = [box("foot", [-.58, .08, 0], [.50, .16, .50], C, round=.05),
             box("newel", [-.58, .49, 0], [.40, .68, .40], CL, round=.03),
             box("cap", [-.58, .855, 0], [.44, .07, .44], C, round=.12), cyl("neck", [-.58, .90, 0], .085, .05, CD),
             ball("ball", [-.58, 1.06, 0], .32, CL), ball("nib", [-.58, 1.22, 0], [.07, .05, .07], C)]
    for i in range(4):
        x0 = -.40+i*.24
        stone.append(box(f"step{i}", [(x0+.50)/2, i*.25+.125, 0], [.50-x0, .25, .36-i*.002], [C, "#a8a59b"][i % 2]))
        stone.append(box(f"joint{i}", [x0+.24, (i+1)*.25, 0], [.44, .012, .5], CD, mode="sub"))
    stone += [box("upper", [.62, .81, 0], [.32, 1.62, .34], C, round=.02), box("upper_cap", [.62, 1.645, 0], [.34, .05, .36], CL, round=.3)]
    ang = math.degrees(math.atan2(.75, 1.16)); ln = math.hypot(.75, 1.16)
    stone.append(grp("rail", [box("bar", [0, 0, 0], [ln, .19, .19], CL), box("ch", [0, 0, 0], [ln+.1, .228, .228], CL, rotate=[45, 0, 0], mode="intersect")], at=[0, 1.125, 0], rotate=[0, 0, round(ang, 2)]))
    # carved scrolls on the three faces of the newel
    def scroll(n, rot):
        return grp(n, [grp("panel", [box("o", [0, .49, .20], [.31, .58, .05], CD), box("i", [0, .49, .20], [.25, .52, .2], CD, mode="sub")], mode="sub"),
                       volute("a", .000, .628, .203, .090, 1.45, .020, CL, a0=-90, hand=1), volute("b", .000, .352, .203, .090, 1.45, .020, CL, a0=90, hand=1),
                       spl("s", [(0, .545, .203, .020), (-.040, .49, .203, .020), (.000, .435, .203, .020)], CL)], rotate=rot, at=[0, 0, 0])
    carve = [grp("faces", [scroll("front", [0, 0, 0]), scroll("left", [0, -90, 0]), scroll("back", [0, 180, 0])], at=[-.58, 0, 0])]
    return ("Mass: the granite side of a stair: a carved newel post topped with a ball, four stepped blocks, a tall upper post and a chamfered sloping rail between them. Cut: step joints, sunk panels. Carving: an S of two scrolls on three faces.",
            tags("balustrade", ["stone railing", "stair rail", "stair balustrade", "handrail"], "ground", M(Stone="granite", Scrolls="granite"), setting=["palace", "shrine", "garden"]),
            [L("Stone", stone, .9), L("Scrolls", carve, .85)])


def wall_fieldstone():
    r = random.Random(23); H = 3.0
    cols = ["#aaa79d", "#96938a", "#a89c87"]
    stones = {c: [] for c in cols}
    heights = [.42, .40, .45, .36, .44, .34, .31, .28]
    k = H/sum(heights); y = 0; n = 0
    def stone(x0, x1, y0, y1, top=False, edge=False):
        nonlocal n; n += 1
        c = r.choice(cols); w, h = x1-x0, y1-y0
        t = r.uniform(.38, .46); tilt = 0 if top or edge else r.uniform(-7, 7)
        body = [box("b", [0, 0, 0], [w-.012+(0 if top or edge else .02), h-.012, t], c, round=.28 if top or edge else round(r.uniform(.45, .75), 2), rotate=[0, 0, round(tilt, 1)])]
        for q in range(1):
            sx, sy = r.choice((-1, 1)), r.choice((-1, 1))
            body.append(box(f"f{q}", [sx*r.uniform(0, w*.4), sy*r.uniform(0, h*.4), t/2+.11-r.uniform(.008, .028)], [.5, .5, .22], c, mode="sub", mirror="z",
                                rotate=[round(r.uniform(-9, 9), 1), round(r.uniform(-9, 9), 1), round(r.uniform(0, 90), 1)]))
        stones[c].append(grp(f"s{n}", body, at=R([(x0+x1)/2, (y0+y1)/2, 0])))
    for j, hh in enumerate(heights):
        h = hh*k; top = j == len(heights)-1; x = -1.5
        while x < 1.5-1e-6:
            w = h*r.uniform(1.05, 1.9)
            if 1.5-(x+w) < h*.85: w = 1.5-x
            x1 = x+w
            edge = x < -1.49 or x1 > 1.49
            if not top and not edge and r.random() < .16:
                m = y+h*r.uniform(.4, .6); stone(x, x1, y, m); stone(x, x1, m, y+h)
            else: stone(x, x1, y, y+h, top, edge)
            x = x1
        y += h
    core = [box("core", [0, H/2-.04, 0], [3.0, H-.09, .28], "#6b665e")]
    layers = []
    for i, c in enumerate(cols):
        layers.append(L(f"Stone_{i}", [grp("all", stones[c]+[box("clip", [0, H/2, 0], [3.0, H, .46], c, mode="intersect")])], .95))
    layers.append(L("Mortar", core, .95))
    return ("Mass: a wall of fitted rounded fieldstones in loose courses over a mortar core, flat square ends at x = -1.5 and 1.5 so that walls repeat. Cut: broken faces on every stone. Flat top course.",
            tags("wall", ["stone wall", "fieldstone wall", "boundary wall", "fortress wall"], "ground", M(Stone_0="granite", Stone_1="granite", Stone_2="granite", Mortar="mortar"), sockets=wall_ends(), setting=["home", "palace", "garden"]), layers)



P = "korean/architecture/"
TYPES = {t: P+d for d, ts in {"brackets": "bracket_painted bracket_carved", "beams": "beam_painted beam_curved", "roofs": "tile_end_lotus tile_end_dragon tile_ridge_dragon gable_painted",
                              "windows": "window_lattice_flower transom_lattice transom_carved window_round_lattice", "doors": "door_lattice_double door_sliding_paper", "posts": "post_square_plain", "fences": "railing_wood",
                              "columns": "plinth_square plinth_round", "stairs": "balustrade_stair_stone", "walls": "wall_fieldstone"}.items() for t in ts.split()}


def clean(x):
    if isinstance(x, dict): return {k: clean(v) for k, v in x.items() if v is not None}
    return [clean(v) for v in x] if isinstance(x, (list, tuple)) else x


def main(args):
    memo = ROOT / "_scratch/sh01/numbers.json"
    nums = json.load(open(memo)) if memo.exists() else {}
    for t in args or TYPES:
        d = ROOT / TYPES[t] / t / "candidates"; d.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        about, tg, layers = globals()[t]()
        json.dump(clean({"about": about, "tags": tg, "layers": layers}), open(d / f"{nums[t]}.json", "w"), indent=1, default=float)
    json.dump(nums, open(memo, "w"))


if __name__ == "__main__":
    main(sys.argv[1:])
