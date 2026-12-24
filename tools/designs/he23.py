"""HE23 showpieces, full animals: shaggy bison, walking elephant, resting lion, loaded llama, moa, rearing horse.
Usage: python tools/designs/he23.py [type ...]   (writes candidates/cNN.json; reuses the number it made before). Bodies come from beasts.py."""
import json
from beasts import *
from he08 import tags
from he04 import inflate
from he22 import leg, hleg, gather, clean, horse_head

MX = dict(mirror="x")
def lin_(a, b, m): return [a+(b-a)*i/(m-1) for i in range(m)]
def plain(n): return {"material": n}
def only(shapes, n): return Hide([x for x in shapes if x["name"].startswith(n)])      # one leg by itself, so that its fur does not run off over the body
def bands(n, F, v, ts, angs, w, c, deep=None, bow=0):
    """Wrinkles across a leg or trunk: a groove at each t of wrap() v, bowed along it by `bow` in the middle."""
    k = len(angs); return [groove(f"{n}{i}", F, v, [(t+bow*math.sin(math.pi*j/(k-1)), a) for j, a in enumerate(angs)], w, c, deep) for i, t in enumerate(ts)]


# ---------------------------------------------------------------- bison
def bison_standing():
    C, T1, T2, B, D, D2, HF, HN = "#7d5433", "#a5723f", "#8f5f35", "#6b472a", "#543b28", "#69492f", "#5a4d42", "#5d5145"
    body = trunk([(1.02, .80, .33), (1.02, .35, .43), (1.00, -.15, .43), (1.02, -.60, .37), (1.02, -.92, .25)], [(1.36, -.15, .13), (1.25, -.60, .15), (1.15, -.96, .10)], C, [(.68, .50, .20), (.65, .05, .20), (.74, -.50, .16)], blend=.10)
    mantle = [spl("hump", [(0, 1.22, 1.00, .24), (0, 1.45, .68, .25), (0, 1.48, .36, .22), (0, 1.33, .02, .14)], B, .10), ball("mantle", [0, 1.12, .54], [.96, 1.02, .98], B, blend=.08)]
    neck = [spl("neck", [(0, 1.10, .85, .34), (.03, 1.13, 1.03, .27)], D, .08), spl("dewlap", [(0, .74, .72, .20), (.01, .78, .98, .17), (.03, .92, 1.06, .14)], D, .08)]
    hf = dict(r=.105, h=.105, horn=HF, cloven=True); hh = dict(r=.095, h=.10, horn=HF, cloven=True)
    legs, horn = gather(foreleg("fl", leg((.20, 1.30, .48), (.27, .96, .88), (.27, .74, .62), (.235, .42, .72), (.23, .165, .74), (.23, 0, .84)), .118, D, None, hf), foreleg("fr", leg((-.20, 1.30, .48), (-.27, .96, .86), (-.27, .73, .57), (-.235, .42, .58), (-.23, .165, .56), (-.23, 0, .66)), .118, D, None, hf),
                        hindleg("hl", hleg((.20, 1.18, -.58), (.17, 1.02, -.95), (.25, .74, -.52), (.215, .47, -.88), (.21, .16, -.83), (.21, 0, -.73)), .112, C, D2, hh), hindleg("hr", hleg((-.20, 1.18, -.58), (-.17, 1.02, -.95), (-.25, .74, -.56), (-.215, .48, -1.02), (-.21, .16, -1.03), (-.21, 0, -.93)), .112, C, D2, hh))
    h = Head(D); at, ro, ln = (.06, 1.27, 1.20), (56, 24, 3), .68
    h.mass(ball("skull", [0, -.02, .20], [.58, .46, .58], D), ball("wool", [0, .13, .13], [.52, .30, .46], D, blend=.06), spl("nose", [(0, .02, .40, .19), (0, -.02, .68, .135), (0, -.06, .88, .125)], D2, .06), ball("cheek", [.14, -.16, .30], [.24, .36, .46], D, blend=.06, **MX), spl("jaw", [(.09, -.22, .40, .08), (.05, -.19, .66, .07), (.02, -.17, .86, .06)], D2, .05, **MX),
           spl("orbit", [(.215, .06, .26, .055), (.215, .07, .38, .055), (.17, .04, .48, .045)], D2, .04, **MX), ball("muzzle", [0, -.07, .93], [.31, .25, .21], "#2e231d", blend=.05), ball("chin", [0, -.18, .87], [.18, .10, .18], "#2e231d", blend=.03))
    h.nostril((.10, -.02, 1.0), 32, (.075, .055), 25, rim="#2e231d"); h.line("mouth", [(1.02, -.135), (.93, -.145), (.83, -.135), (.72, -.105)], .018, "#120d0a", deep=.016)
    h.eye((.215, .05, .39), 60, .060, .046, -10, iris="#33190d", el=6, brow=0, pupil=(.9, .6)); h.ear((.27, .03, .06), (30, 20, -112), .24, .13, c=D2, inner="#2c1f17")
    h.horn += [spl("horn", [(.22, .08, .13, .080), (.37, .11, .13, .074), (.475, .19, .02, .054), (.485, .29, -.13, .032), (.455, .35, -.22, .012)], HN, mirror="x"), *[ball(f"horn_ring{i}", [x, y, z], [w*.5, w, w], shade(HN, .8), mirror="x", rotate=[0, 0, a]) for i, (x, y, z, w, a) in enumerate(((.29, .09, .135, .172, 8), (.345, .105, .135, .166, 12)))]]
    hF = h.F
    h.coat += shag("brow_wool", hF, over, [(0, -.06), (.08, -.05), (-.08, -.06), (.16, -.04), (-.16, -.04), (.04, .10), (-.05, .09), (.12, .10), (-.13, .10), (0, .22), (.08, .20), (-.08, .21)], lambda x, z: (x*.35, .27), .050, (D, D2), .55, .02, (.02, 0), 4)
    h.coat += shag("cheek_wool", hF, side(), [(.02, -.02), (.12, -.10), (.24, -.17), (.36, -.20), (.48, -.18), (.06, -.18)], lambda z, y: (.05, -.21), .046, (D2, D), .5, .03, (.02, 0), 5, **MX)
    hd = h.place(at, ro, ln, .08); W = lambda *p: h.world(p, at, ro, ln)
    coat = [*body, *mantle, *neck, *legs]; F = Hide(coat+hd["coat"]); fur = []; g = np.random.default_rng(3)
    # beard: a full bundle that hangs plumb from chin and jaw, longest in the middle
    for i, (x, z, l) in enumerate(((0, .74, .30), (.06, .66, .40), (-.06, .67, .38), (0, .58, .50), (.10, .54, .40), (-.10, .55, .42), (.045, .48, .47), (-.05, .47, .45), (.12, .42, .33), (-.12, .42, .34), (0, .38, .40))):
        p = W(x, -.17, z); s = g.uniform(-.03, .03); fur.append(spl(f"beard{i}", [(*p, .040), (*(p+A([x*.12+s, -l*.38, .0])), .046), (*(p+A([x*.05-s*.4, -l*.74, -.035])), .031), (*(p+A([-x*.15+s, -l, -.075])), .010)], (D, D2)[i % 2], .004))
    FB = Hide([*body, *mantle, *neck, *legs])
    # the cape: locks from the crest of the hump down and back, five rows a side
    ax = wrap([(0, 1.10, 1.10), (0, 1.12, .6), (0, 1.08, -.35)]); V = lambda t, a: ax(t, a)
    fur += shag("cape", F, V, staggered([(2, 11, .03, .82), (25, 11, .03, .80), (48, 11, .05, .76), (72, 10, .07, .68), (96, 8, .09, .52)], 0, 1), lambda t, a: (.13+.05*math.cos(math.radians(a)), 40 if a < 60 else 35), .044, (T1, T2), .42, .020, (.018, 3), 7, (.75, 1.3), **MX)
    fur += shag("crest", F, V, [(t, a) for t, a in zip(lin_(.0, .80, 9), (5, -6, 4, -3, 6, -5, 3, -6, 4))], lambda t, a: (.17, a*2.5), .040, (T1, T2), .55, .022, (.0, 7), 8)
    for sg, n in ((1, "l"), (-1, "r")):                          # woolly trousers to the knee
        z0 = .66 if sg > 0 else .60; v = wrap([(sg*.27, 1.0, z0+.04), (sg*.265, .74, z0-.02), (sg*.24, .42, z0+(.05 if sg > 0 else -.02))])
        fur += shag("trousers_"+n, only(legs, "f"+n), v, [(.16+.08*(i % 2), sg*(-150+45*i)) for i in range(8)]+[(.50, sg*(-130+60*i)) for i in range(6)], lambda t, a: (.50, 8), .048, (D, D2), .40, .035, (0, 12), 9+sg, blend=.004)
    fur += shag("neck", FB, wrap([(.02, 1.06, 1.34), (0, 1.10, .60)]), [(t, a) for a, ts in ((38, (.34, .52)), (66, (.24, .40, .56)), (94, (.22, .36, .50, .64)), (122, (.26, .42, .58))) for t in ts], lambda t, a: (.10, 34), .044, (T2, D2, D2), .42, .02, (.02, 3), 11, **MX)
    fur += shag("nape", F, over, [(x, z) for z, xs in ((.80, (-.20, -.07, .06, .19)), (.97, (-.24, -.12, 0, .12, .24))) for x in xs], lambda x, z: (x*.35+.02, .30), .046, (T2, D2), .45, .02, (.02, 0), 14)
    fur += shag("chest", FB, front, [(x, y) for y, xs in ((1.02, (-.27, .26)), (.88, (-.30, -.20, -.10, .10, .20, .30))) for x in xs], lambda x, y: (-x*.15, -.30), .046, (D, D2), .42, .02, (.02, 0), 13)
    fur += [spl(f"brisket{i}", [(x, .72, z, .055), (x+.02, .58, z-.02, .050), (x*.9, .46-.04*(i % 2), z-.07, .012)], (D, D2)[i % 2], .006) for i, (x, z) in enumerate(((0, 1.0), (.08, .93), (-.08, .92), (.02, .84), (.11, .80), (-.11, .79), (0, .70)))]
    sv = side(); K = shade(C, .84)
    fur += [groove("flank", F, sv, [(-.44, 1.16), (-.38, .96), (-.41, .78)], [.016, .026, .016], K, .014, blend=.03, **MX), groove("ham", F, sv, [(-.80, 1.16), (-.78, .95), (-.70, .76), (-.72, .64)], [.014, .022, .020, .012], K, .012, blend=.02, **MX)]
    fur += [spl("tail", [(0, 1.13, -1.08, .05), (.02, 1.10, -1.21, .042), (.03, .92, -1.29, .034), (.03, .74, -1.28, .036)], C, .03), *[spl(f"tail_tuft{i}", [(.03+x*.3, .78, -1.28, .030), (.03+x, .64, -1.28+z, .036), (.03+x*.7, .48+.05*(i % 2), -1.28+z, .011)], (D, D2)[i % 2], .004) for i, (x, z) in enumerate(((.02, .03), (-.02, .025), (.02, -.03), (-.025, -.02)))]]
    return ("Mass: deep barrel, high narrow hump and low head as blended masses on real joints; short legs with the backward hock, one pair ahead of the other. Head in its own frame: broad brow, short nose, lidded eyes, horns that go out and up. "
            "Cut: nostrils, mouth, cloven hooves flat on the ground, folds at flank and thigh. Added: a pelt of long slender locks that hang down and back from the crest of the hump in five overlapping rows, uneven in length so that the cape ends ragged on the short coat; a full beard, wool on brow and cheeks, brisket and trousers. The cape is mirrored, stance and head are not."),\
           tags("bison", ["buffalo", "american bison", "wild ox", "bull", "tatanka"], "ground", {"Fur": plain("furred_body"), "Horn": plain("horn"), "Eyes": plain("flesh")}), \
           finish([L("Fur", [grp("bison", coat+hd["coat"]+fur)], .85), L("Horn", horn+hd["horn"], .45), L("Eyes", hd["eyes"], .15)])


# ---------------------------------------------------------------- elephant
def elephant_walking():
    C, C2, K, IN, NAIL, IV, D = "#8b8178", "#7f766e", "#5f5750", "#9c8a7e", "#b9ab94", "#e8dcc0", "#3b3532"
    body = trunk([(1.95, .78, .56), (1.88, .30, .70), (1.86, -.35, .74), (1.95, -.90, .60), (1.90, -1.22, .36)], [(2.52, .70, .20), (2.44, .10, .20), (2.52, -.55, .20), (2.36, -1.05, .18), (2.05, -1.40, .10)], C, [(1.45, .55, .30), (1.36, .0, .36), (1.44, -.60, .34)], blend=.16)
    def pillar(n, P, r, hind=0):
        x, _, z = P[-1]; R0 = r[-1]; s = [spl(n, [(*p, q) for p, q in zip(P, r)], C, .10), lathe(n+"_foot", [x, 0, z], [[R0*1.10, 0], [R0*1.16, .05], [R0*1.10, .14], [R0*.98, .26], [R0*.80, .36]], C2, blend=.03)]
        nails = [ball(f"{n}_nail{i}", R([x+math.sin(math.radians(a))*R0*1.08, .075, z+math.cos(math.radians(a))*R0*1.08]), [.125, .15, .075], NAIL, rotate=[0, a, 0]) for i, a in enumerate((-54, -18, 18, 54) if not hind else (-40, 0, 40))]
        return s, [grp(n+"_nails", [*nails, box("ground", [x, -.5, z], [1, 1, 1], NAIL, mode="sub")])]
    LG = {"fl": ([(.36, 1.85, .72), (.41, 1.38, .82), (.40, .82, 1.04), (.38, .36, 1.16), (.38, .14, 1.20)], (.32, .245, .185, .175, .195), 0), "fr": ([(-.36, 1.85, .66), (-.41, 1.36, .56), (-.40, .82, .46), (-.38, .36, .28), (-.38, .14, .26)], (.32, .245, .185, .175, .195), 0),
          "hl": ([(.36, 1.80, -.92), (.42, 1.22, -.92), (.40, .74, -1.18), (.37, .36, -1.40), (.37, .14, -1.42)], (.38, .275, .180, .160, .180), 1), "hr": ([(-.36, 1.80, -.88), (-.42, 1.18, -.58), (-.40, .72, -.62), (-.37, .36, -.62), (-.37, .14, -.58)], (.38, .275, .180, .160, .180), 1)}
    legs, horn = gather(*[pillar(n, *q) for n, q in LG.items()])
    legs += [muscle("shoulder", (.34, 2.25, .42), (.43, 1.55, .78), .34, .62, C, .10, **MX), muscle("thigh", (.32, 2.05, -.95), (.44, 1.35, -.72), .34, .74, C, .12, **MX), spl("breast", [(0, 1.85, 1.05, .42), (0, 1.50, .98, .26)], C, .12)]
    h = Head(C); at, ro = (.02, 2.38, 1.20), (4, 10, 0)
    tp = [(0, .12, .52, .30), (.01, -.30, .74, .245), (.03, -.72, .82, .185), (.05, -1.12, .82, .145), (.05, -1.46, .90, .118), (.02, -1.64, 1.12, .098), (-.03, -1.54, 1.33, .080), (-.05, -1.34, 1.40, .070)]
    h.mass(ball("skull", [0, .16, .12], [.92, .98, .96], C), ball("dome", [.15, .50, .14], [.46, .40, .56], C, blend=.12, **MX), ball("forehead", [0, .20, .40], [.62, .72, .52], C, blend=.12), ball("cheek", [.26, -.18, .22], [.36, .62, .56], C, blend=.12, **MX), spl("trunk", tp, C, .12),
           spl("tusk_sheath", [(.20, -.02, .50, .13), (.235, -.24, .60, .115), (.255, -.38, .68, .100)], C, .07, **MX), spl("orbit", [(.36, .22, .36, .06), (.40, .20, .46, .06), (.35, .10, .55, .05)], C, .05, **MX), spl("lower_lip", [(0, -.36, .28, .17), (0, -.52, .44, .11), (0, -.62, .54, .055)], C, .06),
           ball("temple", [.50, .22, .20], [.24, .32, .28], C, mode="sub", blend=.10, **MX))
    h.eye((.37, .16, .47), 62, .054, .038, -8, iris="#7a4a22", el=4, brow=1.0, pupil=(.45, .45), rim="#38312d", sink=.12)
    hF = h.F; tw = wrap([p[:3] for p in tp], up=(0, 0, 1)); ts = [.17, .235, .30, .36, .42, .48, .54, .595, .65, .70, .75, .80, .85, .90]
    h.coat += bands("trunk_wrinkle", hF, tw, ts, (-105, -55, 0, 55, 105), [.014, .020, .023, .020, .014], K, .016, .012)
    h.coat += [ball("nostril", [-.05+x, -1.285, 1.405], [.045, .14, .055], D, mode="sub") for x in (-.028, .028)]
    h.line("mouth", [(.52, -.50), (.40, -.44), (.28, -.34)], .020, K, deep=.018)
    for i, q in enumerate(([(.34, .10), (.44, .055), (.54, .06)], [(.33, .03), (.44, -.02), (.55, .00)])): h.line(f"eye_fold{i}", q, .013, K, deep=.011)
    # ear: a sheet cut from a spherical shell, hollow side to the front; outline of round lobes, nicked edge, veins that fan out from the root
    e2 = lambda n, x, y, r, **k: cyl(n, [x, y, 0], r, 1.2, C, axis="z", **k)
    shell = [e2("upper", .50, .26, .50), e2("middle", .52, -.08, .44, blend=.12), e2("lobe", .38, -.52, .25, blend=.20), box("root", [.12, .02, 0], [.36, .86, 1.2], C, blend=.10), *[e2(f"nick{i}", x, y, r, mode="sub", blend=.03) for i, (x, y, r) in enumerate(((1.02, .30, .055), (1.01, -.14, .075), (.86, -.47, .05), (.70, .77, .04)))],
             ball("back", [.45, .05, 1.55], [3.1]*3, C, mode="intersect", blend=.03), ball("hollow", [.45, .05, 1.55], [2.93]*3, IN, mode="sub", blend=.03)]
    EF = Hide(shell); fr = front
    ear = shell+[lay("rolled_edge", EF, fr, [(.12, .56), (.30, .70), (.52, .73), (.76, .63), (.92, .44)], [.045, .062, .066, .055, .03], [.0, .012, .014, .010, .0], C, .03)]
    ear += [lay(f"vein{i}", EF, fr, q, r, [x*.15 for x in r], shade(IN, .86), .012) for i, (q, r) in enumerate((([(.14, .22), (.38, .34), (.60, .52), (.74, .54)], (.034, .030, .022, .012)), ([(.14, .16), (.42, .20), (.68, .26), (.88, .24)], (.036, .032, .024, .012)), ([(.14, .08), (.42, .02), (.66, -.06), (.84, -.12)], (.036, .032, .024, .012)),
            ([(.14, .0), (.36, -.18), (.52, -.34), (.62, -.44)], (.034, .028, .022, .012)), ([(.14, -.08), (.26, -.30), (.34, -.52), (.36, -.66)], (.032, .026, .020, .012)), ([(.42, .20), (.60, .12), (.76, .08), (.86, .06)], (.026, .022, .018, .011))))]
    h.coat.append(grp("ear", ear, at=[.33, .14, -.02], rotate=[-4, 30, -4], mirror="x", blend=.05))
    h.bone.append(spl("tusk", [(.245, -.30, .62, .070), (.285, -.60, .80, .068), (.315, -.82, 1.04, .056), (.300, -.86, 1.32, .040), (.250, -.74, 1.54, .013)], IV, **MX))
    hd = h.place(at, ro, 1.0, .16); coat = [*body, *legs]; F = Hide(coat+hd["coat"]); FL = Hide(coat); sk = []
    for n, (P, r, hd_) in LG.items():                            # knee and ankle wrinkles, in front
        v = wrap(P, up=(0, 0, 1)); sk += bands(f"{n}_knee", FL, v, (.52, .575, .63) if not hd_ else (.50, .57, .74), (-80, -40, 0, 40, 80), [.013, .020, .022, .020, .013], K, .015, .014)+bands(f"{n}_ankle", FL, v, (.86,), (-90, -40, 0, 40, 90), [.013, .018, .020, .018, .013], K, .013)
    for sg in (1, -1):
        s = side(sg); f = lambda n, q, w=.024: groove(f"{n}{sg}", F, s, q, [w*.5, w, w, w*.5], K, w*.62, blend=.03)
        sk += [f("elbow_fold", [(.30, 1.95), (.34, 1.68), (.46, 1.48), (.62, 1.38)] if sg > 0 else [(.22, 1.95), (.22, 1.68), (.28, 1.48), (.40, 1.36)]), f("flank_fold", [(-.36, 2.05), (-.40, 1.75), (-.36, 1.52), (-.30, 1.38)]), f("flank_fold2", [(-.24, 1.86), (-.27, 1.66), (-.24, 1.50), (-.18, 1.38)], .018), f("rump_fold", [(-1.26, 1.95), (-1.20, 1.66), (-1.17, 1.40), (-1.20, 1.15)], .020), f("side_fold", [(.12, 2.05), (.10, 1.80), (.13, 1.58), (.20, 1.42)], .017)]
    sk += [spl("tail", [(0, 2.08, -1.42, .085), (.02, 1.90, -1.58, .058), (.06, 1.50, -1.64, .046), (.08, 1.16, -1.62, .044)], C, .05)]
    tuft = [spl(f"tuft{i}", [(.08+x*.2, 1.22, -1.62, .038), (.08+x, 1.02, -1.62+z, .042), (.08+x*1.1, .80+.06*(i % 2), -1.62+z, .014)], (D, shade(D, 1.25))[i % 2]) for i, (x, z) in enumerate(((.03, .03), (-.03, .02), (.0, -.035)))]
    return ("Mass: barrel with the dipped back and sloping rump, four pillar legs with low knees in a slow walk (diagonal pairs), round pads flat on the ground, domed skull, all blended. Trunk one tapering mass that curls up at the tip. "
            "Cut: wrinkles across trunk, knees and ankles, folds behind elbow and before the thigh, temples, mouth, nostrils. Ears cut from a thin spherical shell with an outline of round lobes, nicked at the edge, veins raised inside. Added: tusks, toenails, tail tuft. Head and ears mirrored, legs not."),\
           tags("elephant", ["african elephant", "tusker", "savanna elephant", "bull elephant", "pachyderm"], "ground", {"Skin": plain("flesh"), "Horn": plain("horn"), "Ivory": plain("ivory"), "Eyes": plain("flesh"), "Hair": plain("horsehair")}), \
           finish([L("Skin", [grp("elephant", coat+hd["coat"]+sk+[box("ground", [0, -1, 0], [8, 2, 8], C2, mode="sub")])], .9), L("Horn", horn, .5), L("Ivory", hd["bone"], .35), L("Eyes", hd["eyes"], .15), L("Hair", tuft, .8)])


# ---------------------------------------------------------------- lion
def lion_resting():
    C, W, K, HN = "#c6985a", "#e6d3a6", "#2a1f1a", "#3a2f28"; M1, M2, M3, M4 = "#b07a3c", "#94602f", "#744624", "#54331f"
    body = trunk([(.44, .40, .22), (.39, .12, .225), (.34, -.22, .205), (.32, -.52, .200), (.29, -.74, .15)], [(.62, .24, .07), (.52, -.14, .065), (.50, -.48, .08), (.40, -.80, .06)], C, [(.16, .32, .15), (.13, -.10, .13), (.13, -.50, .13)], "#d3b27a", blend=.05)
    body += [muscle("shoulder", (.13, .58, .20), (.215, .22, .34), .17, .30, C, .04, **MX), muscle("haunch", (.13, .42, -.62), (.275, .24, -.28), .23, .48, C, .045, **MX), spl("shank", [(.285, .22, -.26, .085), (.292, .13, -.44, .066), (.280, .066, -.61, .054)], C, .03, **MX), spl("hindfoot", [(.280, .054, -.62, .050), (.302, .046, -.50, .046), (.325, .046, -.38, .046)], C, .02, **MX)]
    paws, horn = [], []
    for n, sg, z, tx in (("l", 1, .0, .185), ("r", -1, -.10, .135)):
        body.append(spl("forearm_"+n, [(sg*.215, .17, .28, .098), (sg*.215, .115, .46+z*.3, .082), (sg*(tx+.015), .078, .72+z, .062), (sg*tx, .064, .86+z, .060)], C, .035))
        a, b = paw_("fore_"+n, (sg*tx, 0, .955+z), dict(w=.185, l=.235, h=.108, toes=4, claw=.018, turn=2 if sg > 0 else -14, horn=HN), C); paws += a; horn += b
        a, b = paw_("hind_"+n, (sg*.335, 0, -.29), dict(w=.182, l=.22, h=.100, toes=4, claw=.012, turn=10, horn=HN), C); paws += a; horn += b
    h = Head(C); at, ro, ln = (.02, .82, .50), (8, 24, -4), .47
    h.mass(ball("cranium", [0, .08, .22], [.70, .62, .64], C), spl("bridge", [(0, .25, .36, .135), (0, .165, .60, .118), (0, .075, .84, .098)], C, .06), ball("cheek", [.19, -.07, .28], [.36, .42, .44], C, blend=.07, **MX), ball("brow", [.13, .245, .42], [.22, .15, .22], C, blend=.05, **MX),
           ball("pad", [.088, -.055, .82], [.235, .215, .27], W, blend=.035, **MX), ball("muzzle_side", [.12, -.03, .66], [.24, .24, .30], C, blend=.05, **MX), spl("jaw", [(0, -.20, .36, .13), (0, -.215, .60, .115), (0, -.205, .79, .095)], W, .04))
    h.eye((.175, .150, .50), 34, .088, .058, 16, iris="#c98a2a", el=6, brow=1.1, pupil=(.45, .55), iris_r=1.1, rim=K, sink=.02)
    h.line("lips", [(0, -.03), (0, -.105), (.035, -.150), (.11, -.170), (.175, -.145), (.205, -.10)], [.013, .015, .017, .018, .016, .011], "#3a211a", front, deep=.015)
    h.mass(ball("nose", [0, .070, .925], [.205, .110, .12], "#6d3f35", blend=.012)); h.coat.append(ball("nostril", [.060, .058, .975], [.048, .034, .05], "#24130f", mode="sub", blend=.006, **MX))
    h.coat += [spot(f"whisker{i}", h.F, look((.09, -.06, .82), 42), p, (.022, .022), K, .006, **MX) for i, p in enumerate(((-.02, .035), (.045, .03), (.01, -.005), (.07, -.01)))]
    h.ear((.285, .32, .13), (-6, 22, -34), .22, .25, c=C, inner="#5b3d28", kind="round")
    base = [spl("mane_base", [(0, .80, .52, .235), (0, .70, .36, .285), (0, .56, .20, .245)], M3, .05), ball("mane_chest", [0, .46, .52], [.40, .52, .34], M3, blend=.06)]
    hd = h.place(at, ro, ln, .02); coat = [*body, *paws]; F = Hide(coat+base+hd["coat"]); FM = Hide(coat+base); fur = []
    F0 = Hide(coat+base+[{**x, "children": [y for y in x["children"] if y["name"] in ("cranium", "cheek", "brow", "bridge")]} for x in hd["coat"]])
    # mane: three rings of long locks round the face, shoulder and back, each hangs down as it runs back; a bib in front
    hv = wrap([h.world((0, .06, z), at, ro, ln) for z in (.36, .1, -.2, -.5, -.9)]); down = lambda k: (lambda t, a: (.34, k*math.sin(math.radians(a))))
    rim_ = [-168+24*i for i in range(15)]
    fur += shag("face", FM, hv, [(.05+.05*(i % 2), a) for i, a in enumerate(range(-170, 171, 20))], down(26), .036, (M1, M1, M2), .55, .030, (0, 9), 3)
    # cheek locks: roots just outside the face, seen along the head's own axis, so that no bare mane shows beside the turned head
    fv = look(h.world((0, .06, .30), at, ro, ln), 24, 0); cheek = [(.205*math.sin(math.radians(q)), .20*math.cos(math.radians(q))-.01) for q in (-150, -128, -106, -84, -62, 62, 84, 106, 128, 150)]
    fur += shag("cheek_lock", FM, fv, cheek, lambda x, y: (x*.55, y*.4-.07), .034, (M1, M2, M1), .55, .02, (.010, .010), 4, (.85, 1.1))
    fur += shag("ring", F0, hv, [(.30+.05*(i % 2), a+12) for i, a in enumerate(rim_)], down(40), .040, (M2, M1, M3), .50, .030, (0, 9), 5)
    bv = wrap([(0, .72, .50), (0, .62, .28), (0, .46, -.20)])
    fur += shag("cape", FM, bv, [(.10+.06*(i % 2), a) for i, a in enumerate(range(-128, 129, 16))], down(44), .042, (M3, M2, M4), .45, .028, (0, 8), 6)
    fur += shag("back", FM, bv, [(.38+.07*(i % 2), a) for i, a in enumerate(range(-108, 109, 18))], down(40), .040, (M4, M3), .40, .024, (0, 8), 9)
    fur += shag("bib", FM, front, [(x, y+.04*(i % 2)) for y, xs in ((.60, (-.13, -.045, .045, .13)), (.46, (-.16, -.08, 0, .08, .16)), (.33, (-.10, -.03, .04, .11))) for i, x in enumerate(xs)], lambda x, y: (-x*.25, -.23 if y > .4 else -.15), .038, (M2, M3, M4), .50, .024, (.022, 0), 12)
    for sg in (1, -1):
        s = side(sg); kk = shade(C, .82); fur += [groove(f"haunch_fold{sg}", FM, s, [(-.36, .50), (-.22, .42), (-.13, .30), (-.15, .17)], [.008, .014, .015, .009], kk, .010, blend=.015), *[groove(f"rib{sg}{i}", FM, s, [(z, .44), (z-.03, .36), (z-.02, .28)], [.007, .012, .007], kk, .006, blend=.02) for i, z in enumerate((-.02, -.11))]]
    tail = [spl("tail", [(0, .36, -.84, .050), (.08, .14, -.98, .042), (.30, .042, -1.02, .038), (.50, .040, -.84, .036), (.56, .040, -.58, .034), (.52, .045, -.38, .034)], C, .03)]
    tail += [spl(f"tail_tuft{i}", [(.53, .05, -.42, .032), (.52+x, .05+y, -.30, .046), (.49+x*1.2, .04+y*.6, -.16+.03*i, .013)], (M4, M3)[i % 2], .006) for i, (x, y) in enumerate(((.025, .0), (-.03, .0), (.0, .035)))]
    return ("Mass: long low trunk lying on its belly, folded haunches with the hind feet beside it, forelegs stretched forward with one paw ahead and one turned in, chest and head raised, blended over real joints; head turned to the side. Head in its own frame: broad nose bridge, square muzzle, lidded amber eyes. "
            "Cut: lips, nostrils, eye sockets, ear cups, folds of haunch and ribs. Added: mane of long locks in rings from golden at the face to dark on the shoulders, a bib down to the paws, tail laid round the flank with its tuft."),\
           tags("lion", ["male lion", "king of beasts", "big cat", "simba", "savanna lion"], "ground", {"Fur": plain("furred_body"), "Horn": plain("horn"), "Eyes": plain("flesh")}), \
           finish([L("Fur", [grp("lion", coat+base+hd["coat"]+fur+tail+[box("ground", [0, -1, 0], [6, 2, 6], C, mode="sub")])], .85), L("Horn", horn, .45), L("Eyes", hd["eyes"], .15)])


# ---------------------------------------------------------------- llama
def llama_loaded():
    C, C2, B, F_, HF, RED, BLK, TQ, CR, YL = "#eadcc2", "#dccaa9", "#a8754a", "#c9ad86", "#40362f", "#b23327", "#2c2726", "#2f9a94", "#efe3c6", "#d99a2e"
    body = trunk([(.90, .30, .17), (.88, .06, .215), (.89, -.22, .215), (.93, -.44, .165)], [(1.07, .24, .07), (1.06, -.10, .07), (1.05, -.42, .07)], C, [(.76, .22, .11), (.75, -.10, .13), (.80, -.36, .10)], blend=.05)
    neck = [spl("neck", [(0, .94, .34, .155), (0, 1.14, .46, .115), (.01, 1.34, .52, .094), (.02, 1.50, .54, .082)], C, .05)]
    hf = dict(r=.046, h=.052, horn=HF, cloven=True)
    legs, horn = gather(foreleg("fl", leg((.09, 1.02, .22), (.115, .84, .40), (.115, .70, .28), (.105, .40, .36), (.10, .135, .39), (.10, 0, .45)), .058, C, F_, hf), foreleg("fr", leg((-.09, 1.02, .22), (-.115, .84, .39), (-.115, .69, .24), (-.105, .39, .25), (-.10, .135, .235), (-.10, 0, .295)), .058, C, F_, hf),
                        hindleg("hl", hleg((.10, 1.00, -.34), (.085, .90, -.52), (.13, .72, -.28), (.11, .44, -.50), (.105, .135, -.47), (.105, 0, -.41)), .064, C, F_, hf), hindleg("hr", hleg((-.10, 1.00, -.34), (-.085, .90, -.52), (-.13, .72, -.32), (-.11, .45, -.60), (-.105, .135, -.61), (-.105, 0, -.55)), .064, C, F_, hf))
    h = Head(C); at, ro, ln = (.02, 1.555, .52), (14, 26, 0), .36
    h.mass(ball("skull", [0, .02, .18], [.42, .44, .48], C), spl("nose", [(0, .06, .34, .150), (0, .015, .60, .115), (0, -.03, .82, .098)], C2, .06), ball("cheek", [.09, -.09, .25], [.24, .30, .36], C, blend=.06, **MX), spl("orbit", [(.160, .09, .24, .05), (.170, .09, .34, .05), (.13, .05, .44, .045)], C, .04, **MX), ball("lip", [.045, -.065, .88], [.135, .150, .15], F_, blend=.03, **MX), ball("chin", [0, -.145, .83], [.13, .09, .17], F_, blend=.03))
    h.line("cleft", [(0, .005), (0, -.05), (0, -.10)], .012, "#4b3427", front, deep=.012, mirror=None); h.line("mouth", [(.96, -.10), (.88, -.125), (.78, -.120), (.68, -.09)], .015, "#4b3427", deep=.013); h.nostril((.05, .015, .93), 40, (.052, .026), 30, c="#3a261d")
    h.eye((.165, .07, .33), 66, .060, .046, -8, iris="#2f1c12", el=6, brow=0, sink=-.05, pupil=(.95, .55), rim="#2a1d17")
    ear = lambda s: [spl("shell", [(0, -.05, 0, .055), (.050, .16, .0, .085), (.075, .38, .0, .080), (.030, .60, .0, .052), (-.045, .72, .0, .018)], C2), spl("cup", [(.01, .04, .085, .03), (.045, .18, .100, .056), (.062, .38, .095, .050), (.022, .58, .062, .026)], "#c08f78", .006, mode="sub")]
    h.coat.append(grp("ear", ear(1), at=[.115, .19, .06], rotate=[-10, 16, -14], mirror="x", blend=.03))
    h.coat += shag("topknot", h.F, over, [(0, -.02), (.09, -.02), (-.09, -.02), (.045, .08), (-.05, .08)], lambda x, z: (x*.3, .20), .060, (C, C2), .5, .02, (.02, 0), 2, blend=.015)
    # tassels: a knot at the root of the outer ear, three strands of yarn
    yarn = [grp("tassels", [ball("knot", [.205, .30, .06], [.11, .10, .11], YL), *[spl(f"strand{i}", [(.205+x*.4, .28, .06+z*.4, .040), (.235+x, .14, .06+z, .050), (.24+x*1.1, -.04-.03*i, .06+z, .030)], c) for i, (x, z, c) in enumerate(((.02, .05, RED), (.03, -.05, RED), (-.02, .0, TQ)))]], **MX)]
    halter = [lay("noseband", h.F, wrap([(0, -.01, .1), (0, -.04, .9)]), [(.58, a) for a in range(0, 400, 40)], .040, .010, RED), lay("cheek_strap", h.F, side(), [(.565, .0), (.40, -.05), (.22, -.02), (.06, .06)], .036, .008, RED, **MX), lay("throat", h.F, wrap([(0, -.01, .1), (0, -.04, .9)]), [(.02, a) for a in range(60, 301, 30)], .036, .010, RED)]
    hd = h.place(at, ro, ln, .03); coat = [*body, *neck, *legs]; F = Hide(coat+hd["coat"]); FB = Hide(coat); wool = []; T = (C, C2, shade(C, 1.03))
    ax = wrap([(0, .90, .42), (0, .90, .0), (0, .92, -.60)]); nk = wrap([(0, .86, .30), (0, 1.14, .46), (.01, 1.34, .52), (.02, 1.52, .54)], up=(0, .3, -1))
    wool += shag("fleece", FB, ax, staggered([(100, 6), (128, 6)], .10, .78)+staggered([(8, 2), (40, 2), (72, 2)], .72, .95)+staggered([(20, 2), (50, 2), (76, 2)], .02, .20), lambda t, a: (.05, 38), .058, T, .30, .012, (.012, 4), 3, blend=.014, **MX)
    wool += shag("neck_wool", F, nk, [(t, a+(18 if j % 2 else 0)) for j, t in enumerate((.94, .74, .54, .34)) for a in range(0, 360, 51)], lambda t, a: (-.20, 6), .054, T, .34, .014, (0, 10), 4, blend=.012)
    for n, sg, k, w in (("fl", 1, (.115, .80, .33), (.105, .38, .37)), ("fr", -1, (.115, .79, .30), (.105, .37, .26)), ("hl", 1, (.13, .78, -.34), (.11, .42, -.48)), ("hr", -1, (.13, .78, -.38), (.11, .43, -.58))):
        v = wrap([(sg*k[0], *k[1:]), (sg*w[0], (k[1]+w[1])/2, (k[2]+w[2])/2), (sg*w[0], *w[1:])]); wool += shag("chaps_"+n, only(legs, n), v, [(.12+.10*(i % 2), sg*(20+60*i)) for i in range(6)], lambda t, a: (.55, 6), .044, T, .34, .022, (0, 9), 5, blend=.010)
    wool += [spl(f"tail{i}", [(x*.4, 1.02, -.56, .050), (x, .95, -.655, .056), (x*1.2, .80, -.67, .045), (x, .70+.03*abs(i-1), -.65, .012)], T[i], .014) for i, x in enumerate((-.03, .0, .03))]
    # load: striped blanket (a thick skin of the back), a pillow-shaped sack on each side, bound with two ropes
    sheet = lambda n, d, c, z0, z1, y0: grp(n, [*inflate(body, d, c), box("cut", [0, (y0+2)/2, (z0+z1)/2], [1, 2-y0, z1-z0], c, mode="intersect", blend=.010)])
    cloth = [sheet("blanket", .040, CR, -.34, .20, .74), *[sheet(f"blanket_band{i}", .046, c, z-.022, z+.022, .75) for i, (z, c) in enumerate(((.170, RED), (.115, TQ), (-.255, TQ), (-.310, RED)))]]
    sack = lambda g, c: [box("sack", [0, -.02, 0], [.20+g, .40+g, .46+g], c, round=.75), ball("belly", [.015, -.06, 0], [.29+g, .44+g, .52+g], c, blend=.05), ball("pucker", [0, .20, 0], [.12+g, .13+g, .42+g], c, blend=.03)]
    st = [(-.285, .200, RED), (-.135, .035, BLK), (-.075, .030, YL), (.0, .070, RED), (.075, .030, YL), (.135, .035, BLK), (.285, .200, RED)]; sat, sro = [.325, .90, -.07], [0, 0, 7]
    bag = [*sack(0, CR), *[grp("stripes_"+str(j), [*sack(.012, c), grp("bands", [box("band", [0, 0, z], [1, 1, w], c) for z, w, q in st if q == c], mode="intersect")]) for j, c in enumerate((RED, BLK, YL))]]
    cloth.append(grp("saddlebag", bag, at=sat, rotate=sro, **MX)); FC = Hide([*inflate(body, .04, C), grp("bags", sack(0, C), at=sat, rotate=sro, mirror="x")])
    lx = wrap([(0, .94, .40), (0, .94, -.60)]); rope = [lay(f"lashing{i}", FC, lx, [(t, a) for a in range(0, 396, 24)], .0185, .010, "#8d6a40") for i, t in enumerate((.36, .58))]+[lay("top_rope", FC, over, [(.23, z) for z in (-.24, -.15, -.07, .01, .10)], .0185, .012, "#8d6a40", **MX), ball("knot", [0, 1.185, -.07], [.075, .055, .075], "#8d6a40"), lay("cross", FC, over, [(-.22, -.18), (-.1, -.12), (0, -.07), (.1, -.02), (.22, .04)], .0185, .014, "#8d6a40"), lay("cross2", FC, over, [(.22, -.18), (.1, -.12), (0, -.07), (-.1, -.02), (-.22, .04)], .0185, .014, "#8d6a40")]
    F2 = Hide(coat); yarn2 = [lay("collar", F2, nk, [(.16, a) for a in range(0, 400, 40)], .027, .042, RED)]
    P, N = F2.hits([nk(.16, a) for a in (180, 140, 220, 100, 260)]); yarn2 += [ball(f"pompom{i}", R(p+q*.080-A([0, .045, 0])), [.082]*3, (YL, TQ, TQ, YL, YL)[i]) for i, (p, q) in enumerate(zip(P, N))]
    G = lambda s: [grp("Head", s, at=R(at), rotate=list(ro), size=ln)]
    return ("Mass: deep round trunk, upright neck and slender legs with two-toed feet as blended masses on real joints, one step in the stance; small head turned to the side with split lip, large dark eyes and ears curved like bananas. "
            "Cut: ear cups, mouth, cleft lip, nostrils, clefts of the feet. Added: soft tufts of fleece in rows on neck, flank and thighs; a banded blanket that is a thickened skin of the back, two pillow-shaped striped sacks lashed with rope, red halter, yarn tassels at the ears, collar with pompoms. Sacks mirrored, legs and head not."),\
           tags("llama", ["pack llama", "alpaca", "pack animal", "guanaco", "beast of burden"], "ground", {"Wool": plain("furred_body"), "Horn": plain("horn"), "Eyes": plain("flesh"), "Cloth": {"material": "wool", "hollow": True}, "Rope": plain("rope"), "Yarn": plain("wool")}, setting=["mountain", "market"]), \
           finish([L("Wool", [grp("llama", coat+hd["coat"]+wool)], .9), L("Horn", horn, .5), L("Eyes", hd["eyes"], .15), L("Cloth", cloth, .9), L("Rope", rope, .9), L("Yarn", [*G(yarn+halter), *yarn2], .9)])


# ---------------------------------------------------------------- moa
def moa_standing():
    B, T1, T2, T3, SK, SK2, HN, BL = "#5d4029", "#8a633c", "#725031", "#a07a4d", "#9a865f", "#7c6a48", "#3a312a", "#8d7b5e"
    body = [spl("barrel", [(0, 1.40, .32, .25), (0, 1.38, .06, .35), (0, 1.33, -.26, .36), (0, 1.22, -.56, .24), (0, 1.12, -.74, .12)], B), spl("back", [(0, 1.62, .14, .13), (0, 1.67, -.14, .14), (0, 1.54, -.45, .12)], B, .06)]
    nkp = [(0, 1.42, .40, .200), (0, 1.52, .64, .135), (.01, 1.76, .79, .098), (.03, 2.04, .77, .080), (.05, 2.25, .80, .074)]; neck = [spl("neck", nkp, B, .08)]
    J = {"l": ((.19, 1.28, -.08), (.27, 1.03, .24), (.235, .60, .02), (.22, .075, .16)), "r": ((-.19, 1.28, -.08), (-.27, 1.02, .12), (-.235, .59, -.22), (-.22, .075, -.16))}
    skin, claws, thigh = [], [], []
    for n, (hip, kn, an, ft) in J.items():
        thigh += [muscle("thigh_"+n, hip, kn, .32, .46, B, .06, long=1.5), spl("drumstick_"+n, [(*kn, .170), (*(mix(kn, an, .30)+A([0, 0, -.02])), .172), (*mix(kn, an, .68), .110), (*mix(kn, an, .94), .078)], B, .05)]
        an, ft = A(an), A(ft); s = [spl("shin_"+n, [(*mix(an, kn, .16), .070), (*an, .080), (*mix(an, ft, .35), .062), (*mix(an, ft, .75), .060), (*ft, .070)], SK), ball("ankle_"+n, R(an+A([0, 0, -.025])), [.155, .17, .175], SK, blend=.03), ball("sole_"+n, R(ft*[1, 0, 1]+A([0, .055, .01])), [.20, .11, .20], SK, blend=.03)]
        for i, a in enumerate((-34, 0, 34)):
            a = math.radians(a+(6 if n == "l" else -6)); d = A([math.sin(a), 0, math.cos(a)]); g = ft*[1, 0, 1]; l = (.30, .36, .30)[i]
            s.append(spl(f"toe_{n}{i}", [(*(g+d*.04+A([0, .065, 0])), .058), (*(g+d*l*.40+A([0, .062, 0])), .050), (*(g+d*l*.58+A([0, .050, 0])), .040), (*(g+d*l*.80+A([0, .056, 0])), .046), (*(g+d*l+A([0, .038, 0])), .032)], SK, .02))
            e = g+d*l; claws.append(muscle(f"claw_{n}{i}", e+d*.0+A([0, .045, 0]), e+d*.10+A([0, .016, 0]), .046, .050, HN, 0, out=np.cross(d, (0, 1, 0))))
            for q in (.30, .52, .72): c = g+d*l*q; u = np.cross(A([0, 1., 0]), d); s.append(spl(f"toe_joint_{n}{i}_{int(q*100)}", [(*(c-u*.055+A([0, .06, 0])), .010), (*(c+A([0, .116-.028*q, 0])), .013), (*(c+u*.055+A([0, .06, 0])), .010)], SK2, .003, mode="sub"))
        s.append(box("ground_"+n, [ft[0], -.5, ft[2]], [2, 1, 2], SK, mode="sub")); one = grp("leg_"+n, s); skin.append(one)
        v = wrap([an+A([0, .02, 0]), mix(an, ft, .5), ft], up=(0, 0, 1)); G_ = Hide([one])
        for i in range(10): t = .02+.096*i; skin.append(lay(f"scute_{n}{i}", G_, v, [(t-.02, -84), (t+.012, -42), (t+.022, 0), (t+.012, 42), (t-.02, 84)], [.010, .024, .027, .024, .010], [-.004, -.008, -.008, -.008, -.004], (SK, shade(SK, 1.1))[i % 2], .002))
    h = Head(T2); at, ro, ln = (.05, 2.285, .765), (10, 30, 0), .40
    h.mass(ball("skull", [0, .02, .20], [.40, .38, .50], T2), ball("face", [0, -.02, .40], [.30, .30, .34], SK2, blend=.06), spl("brow_ridge", [(.10, .13, .20, .05), (.135, .115, .32, .045), (.10, .07, .43, .04)], T2, .04, **MX))
    h.eye((.15, .04, .32), 72, .055, .046, -6, iris="#8a4f1f", el=4, brow=.7, pupil=(.5, .5), lid=SK2, sink=.1)
    bill = [grp("bill", [spl("upper", [(0, .035, .42, .115), (0, .030, .62, .092), (0, -.015, .82, .062), (0, -.095, .98, .024)], BL), ball("ridge", [0, .095, .58], [.12, .10, .40], shade(BL, 1.12), blend=.03), spl("lower", [(0, -.085, .42, .080), (0, -.105, .64, .056), (0, -.120, .84, .028)], shade(BL, .85), .004), ball("nostril", [.082, .045, .66], [.05, .035, .11], "#2b241e", mode="sub", rotate=[8, 0, 0], **MX)])]
    h.coat += shag("crown", h.F, over, [(0, .30), (.08, .26), (-.08, .27), (.14, .16), (-.14, .16), (0, .14)], lambda x, z: (x*.3, -.30), .038, (T1, T2), .25, .004, (.02, 0), 2)
    hd = h.place(at, ro, ln, .03); coat = [*body, *neck, *thigh]; F = Hide(coat+hd["coat"]); FB = Hide(coat); fe = []; T = (T1, T2, T1, T3)
    ax = wrap([(0, 1.42, .44), (0, 1.40, .0), (0, 1.26, -.72)]); V = lambda t, a: ax(t, a)
    fe += shag("plumage", FB, V, staggered([(2, 8, -.02, .84), (24, 9, -.02, .86), (46, 9, .0, .88), (68, 9, .0, .90), (92, 8, .02, .90), (118, 7, .05, .86)], 0, 1), lambda t, a: (.27, 26+10*math.sin(math.radians(a))), .042, T, .42, .022, (.02, 5), 7, (.8, 1.25), **MX)
    nk = wrap([p[:3] for p in nkp], up=(0, .3, -1)); fe += shag("neck", F, nk, [(t, a+(20 if j % 2 else 0)) for j, t in enumerate((.98, .82, .64, .46, .28)) for a in range(0, 360, 40 if j > 2 else 60)], lambda t, a: (-.20, 4), .032, (T1, T2, T2), .36, .014, (0, 10), 5)
    for n, (hip, kn, an, ft) in J.items():
        sg = 1 if n == "l" else -1; v = wrap([mix(hip, kn, .7), mix(kn, an, .25), mix(kn, an, .95)]); fe += shag("breeches_"+n, Hide(thigh[:2] if n == "l" else thigh[2:]), v, [(.16+.08*(i % 2), sg*(-160+36*i)) for i in range(10)]+[(.50, sg*(-140+72*i)) for i in range(5)], lambda t, a: (.42, 10), .038, (T2, T1), .4, .022, (0, 10), 6)
    fe += shag("thigh_front", FB, front, [(-.31, 1.24), (-.24, 1.30), (-.17, 1.24), (-.09, 1.30), (0, 1.34), (.09, 1.30), (.17, 1.24), (.24, 1.30), (.31, 1.24), (-.27, 1.06), (-.19, 1.08), (.19, 1.08), (.27, 1.06)], lambda x, y: (x*.12, -.32), .042, (T1, T2), .4, .022, (.02, 0), 3)
    fe += [spl(f"rump{i}", [(x*.7, y, z, .035), (x, y-.10, z-.14, .044), (x*1.2, y-.28, z-.22, .034), (x*1.25, y-.44-.04*(i % 3), z-.23, .011)], T[i % 4], .004) for i, (x, y, z) in enumerate(((0, 1.30, -.70), (.07, 1.28, -.66), (-.07, 1.28, -.66), (.14, 1.24, -.60), (-.14, 1.24, -.60), (.03, 1.18, -.72), (-.04, 1.18, -.72), (.10, 1.12, -.66), (-.10, 1.12, -.66)))]
    return ("Mass: heavy barrel with a rounded back carried level on two huge drumsticks, S-shaped neck, small flat head with a broad down-curved bill; no wings. One leg ahead of the other, the backward ankle half way up, three long toes flat on the ground. "
            "Cut: nostrils, eye sockets, creases across the toes. Added: a pelt of long hair-like feathers in overlapping rows, down and back over body and thighs, short on the neck, falling loose at the rump; scutes down the front of the shins; claws. Body plumage mirrored, legs, neck and head not."),\
           tags("moa", ["giant moa", "flightless bird", "ostrich", "emu", "dinornis", "extinct bird"], "ground", {"Plumage": plain("feathered_body"), "Skin": plain("flesh"), "Horn": plain("horn"), "Eyes": plain("flesh")}, setting=["forest"]), \
           finish([L("Plumage", [grp("moa", coat+hd["coat"]+fe)], .85), L("Skin", skin, .7), L("Horn", claws+[grp("Head", bill, at=R(at), rotate=list(ro), size=ln)], .45), L("Eyes", hd["eyes"], .15)])


# ---------------------------------------------------------------- rearing horse
def horse_chalk_rearing():
    C, D, H, H2, HF, LE, BZ = "#e9e3d3", "#cfc7b7", "#cbb88f", "#b39d72", "#5a5049", "#6a3b24", "#a8762f"
    TH = -48; RT = rot([TH, 0, 0]); P0, P1 = A([0, 1.22, -.42]), A([0, 1.14, -.42])
    Q = lambda x, y, z: RT @ (A([x, y, z])-P0)+P1                # from the standing horse to the reared trunk
    q = lambda pts: [(*Q(0, y, z)[1:], r) for y, z, r in pts]
    body = trunk(q([(1.10, .55, .20), (1.12, .30, .27), (1.10, .0, .295), (1.13, -.28, .275), (1.19, -.50, .235), (1.17, -.66, .15)]), q([(1.42, .40, .075), (1.39, .20, .075), (1.33, -.08, .09), (1.39, -.42, .105), (1.32, -.66, .07)]), C, q([(.90, .42, .10), (.88, .10, .12), (.95, -.22, .11)]))
    S = Q(0, 1.24, .42)                                          # middle of the neck's base
    nkp = [(0, S[1], S[2]), (.005, S[1]+.25, S[2]+.13), (.02, S[1]+.47, S[2]+.28), (.04, S[1]+.60, S[2]+.42)]
    neck = [spl("neck", [(*p, r) for p, r in zip(nkp, (.20, .152, .115, .092))], C, .06), spl("crest", [(p[0], p[1]+d, p[2]-e, r) for p, d, e, r in zip(nkp, (.04, .07, .085, .08), (.13, .09, .04, .0), (.08, .074, .072, .066))], C, .05), spl("throat", [(p[0], p[1]-d, p[2]+e, r) for p, d, e, r in zip(nkp, (.05, .06, .07, .10), (.16, .10, .06, .03), (.14, .11, .085, .075))], C, .05), ball("breast", R(Q(.095, 1.04, .62)), [.21, .24, .22], C, blend=.03, **MX)]
    hh = dict(r=.068, h=.082, horn=HF); hv = lambda a: dict(r=.070, h=.085, horn=HF, pitch=a)
    def raised(sg, wri, fet, a): f = A(fet); return leg(Q(sg*.11, 1.40, .36), Q(sg*.165, 1.05, .59), Q(sg*.165, .90, .44), A(wri), f, f+rot([a, 0, 0]) @ A([0, -.185, .09]))
    e = Q(0, .90, .44); fl = raised(1, (.15, e[1]+.13, e[2]+.36), (.145, e[1]-.17, e[2]+.29), 52); fr = raised(-1, (-.15, e[1]-.05, e[2]+.38), (-.145, e[1]-.34, e[2]+.26), 62)
    legs, horn = gather(foreleg("fl", fl, .078, C, D, hv(52), lean=TH), foreleg("fr", fr, .078, C, D, hv(62), lean=TH),
                        hindleg("hl", hleg((.14, 1.26, -.44), (.115, 1.00, -.66), (.185, .92, -.12), (.150, .52, -.42), (.145, .175, -.26), (.145, 0, -.16)), .100, C, D, hh, lean=-22), hindleg("hr", hleg((-.14, 1.26, -.44), (-.115, 1.00, -.66), (-.185, .90, -.04), (-.150, .50, -.26), (-.145, .175, -.06), (-.145, 0, .04)), .100, C, D, hh, lean=-22))
    for x in legs:                                               # a bent knee is no ball: smaller and melted into the bones
        if x["name"] in ("fl_joint", "fr_joint"): x["size"] = R(A(x["size"])*.84); x["blend"] = .045
    h = horse_head(C, "#b3aa9b"); at, ro, ln = (nkp[-1][0], nkp[-1][1]+.055, nkp[-1][2]+.015), (44, 24, -4), .62
    LT = lambda n, F, v, pts, w=.030, c=LE, rise=.013, **k: mark(n, F, v, pts, w, c, rise, **k)      # a strap lying on the skin
    hw = wrap([(0, -.04, .05), (0, -.05, .92)]); br = [LT("noseband", h.F, hw, [(.62, a) for a in range(0, 400, 40)], .034, rise=.018), LT("browband", h.F, hw, [(.16, a) for a in (-88, -45, 0, 45, 88)], .034, rise=.018), LT("cheekpiece", h.F, side(), [(.56, -.02), (.40, -.02), (.24, .00), (.10, .06)], .034, rise=.018, **MX), LT("throatlatch", h.F, hw, [(.07, a) for a in range(88, 280, 32)], .030, rise=.018)]
    hd = h.place(at, ro, ln); coat = [*body, *neck, *legs]; F = Hide(coat+hd["coat"]); FB = Hide([*body, *neck]); mus, hair = [], []
    s2 = lambda z, y: tuple(Q(0, y, z)[[2, 1]]); K = shade(C, .80)
    for sg in (1, -1):
        v = side(sg); g = lambda n, pts: groove(f"{n}{sg}", F, v, [s2(*p) for p in pts], [.011, .017, .016, .010][:len(pts)], K, .010, blend=.02)
        mus += [g("shoulder", [(.40, 1.32), (.52, 1.22), (.60, 1.10)]), g("elbow_fold", [(.16, 1.14), (.20, 1.00), (.28, .92)]), g("flank", [(-.28, 1.20), (-.20, 1.08), (-.16, .96)])]
    # mane: six plaits hang plumb from the crest on the side the viewer sees, tied with bronze rings
    nk = wrap([(p[0], p[1]+d, p[2]-e_) for p, d, e_ in zip(nkp, (.02, .04, .05, .05), (.06, .05, .02, .0))], up=(0, .4, -1)); rings = []
    hair.append(lay("mane_root", F, nk, [(t, 4) for t in (.05, .3, .55, .8, 1)], [.030, .042, .044, .042, .036], .010, H))
    for i in range(6):
        t = .09+.165*i; Pq, Nq = F.hits([nk(t, 6), nk(t-.03, 48), nk(t-.10, 88), nk(t-.19, 122)]); w = .042
        pts = [(*(p+m*o), w*f) for p, m, o, f in zip(Pq, Nq, (.012, .030, .030, .034), (1, 1.05, .95, .75))]; hair += plait(f"plait{i}_", pts, [x[3] for x in pts], 7, H, H2)
        c = curve([p[:3] for p in pts], 8); k = unit(c[-1]-c[-3]); rings.append(muscle(f"plait_ring{i}", c[-1]-k*.004, c[-1]+k*.034, .072, .072, BZ, 0, out=(1, 0, 0) if abs(k[0]) < .9 else (0, 0, 1), long=1)); hair.append(muscle(f"plait_end{i}", c[-1]+k*.02, c[-1]+k*.095, .046, .046, H2, 0, long=1.2))
    hair += shag("forelock", Hide(hd["coat"]), lambda a, b: (h.world((a, 1.5, b), at, ro, ln), rot(ro) @ A([0, -1., 0])), [(0, -.02), (.05, .0), (-.05, .0)], lambda x, z: (x*.6, .30), .030, (H, H2), .5, .012, (.02, 0), 3)
    d0 = Q(0, 1.33, -.70); T = [spl("dock", [(*d0, .055), (*(d0+A([0, -.02, -.10])), .052), (*(d0+A([.01, -.14, -.18])), .050)], H)]
    for i, (x, z, l, r) in enumerate(((0, .02, .26, .056), (.045, .0, .34, .046), (-.045, .0, .30, .046), (.03, -.05, .40, .042), (-.03, -.05, .46, .042), (0, .05, .44, .040), (.0, -.08, .36, .036))):
        y0 = d0[1]-.05; z0 = d0[2]-.13; T.append(spl(f"tail{i}", [(x*.4, y0, z0+z*.4, r*.7), (x, y0-.22, z0-.10+z, r), (x*1.6+.02, y0-.45, z0-.12+z*1.5, r*1.05), (x*1.5+.04, mix(y0-.45, l, .60), z0-.13+z*1.5, r*.85), (x*1.2+.07, l, z0-.17+z*1.2, r*.25)], (H, H2)[i % 2], .004))
    hair += T
    tw = wrap([Q(0, 1.12, .50), Q(0, 1.12, .0), Q(0, 1.14, -.70)], up=RT @ A([0, 1., 0])); n2 = wrap(nkp, up=(0, .4, -1)); ring_ = lambda t, a0=0, a1=400: [(t, a) for a in range(a0, a1, 25)]
    strap = [LT("collar", FB, n2, ring_(.13), .036, rise=.015), LT("girth", FB, tw, ring_(.40), .036, rise=.015), LT("trace", FB, tw, [(.04, 84), (.14, 86), (.28, 88), (.40, 90)], .032, rise=.014, **MX), LT("crupper", FB, tw, [(.40, 0), (.56, 0), (.76, 0), (.98, 0)], .030, rise=.014)]
    def disc(n, FF, v, p, r, up=(0, 1, 0), **k):
        P, N = FF.hits([v(*p)]); return grp(n, [cyl("plate", [0, 0, 0], r, .040, BZ, axis="z", round=.15), grp("groove", [cyl("o", [0, 0, .02], r*.80, .016, shade(BZ, .6), axis="z"), cyl("i", [0, 0, .02], r*.62, .06, shade(BZ, .6), axis="z", mode="sub")], mode="sub"), ball("boss", [0, 0, .016], [r*.62, r*.62, .050], shade(BZ, 1.15)), *[ball(f"lobe{i}", [r*.46*math.sin(i*2.0944), r*.46*math.cos(i*2.0944), .018], [r*.26, r*.26, .030], shade(BZ, 1.15)) for i in range(3)]], at=R(P[0]+N[0]*.018), rotate=euler(rot(frame(N[0], up))), **k)
    bronze = [disc("breast_disc", FB, n2, (.13, 180), .085), disc("collar_disc", FB, n2, (.13, 122), .064, **MX), disc("trace_disc", FB, tw, (.21, 87), .060, **MX), disc("girth_disc", FB, tw, (.40, 90), .078, **MX), disc("rump_disc", FB, tw, (.72, 0), .062), *rings]
    bronze.append(grp("Head", [disc("cheek_disc", h.F, side(), (.56, -.02), .085, **MX), disc("brow_disc", h.F, hw, (.16, 0), .070, up=(0, 0, 1))], at=R(at), rotate=list(ro), size=ln))
    return ("Mass: the trunk of a horse tilted up 48 degrees over deeply bent hind legs with the backward hock, hind hooves flat under its weight one before the other, forelegs folded at different heights, neck arched, head tucked and turned; blended masses on real joints. "
            "Cut: nostrils, mouth, eye sockets, ear cups, folds between the muscles, ring grooves of the discs. Added: six plaits of crossing strands tied with bronze rings, flying tail, collar, girth, traces and bridle of leather that lie on the skin, bronze discs with a three-lobed boss."),\
           tags("horse", ["white horse", "rearing horse", "stallion", "war horse", "chariot horse", "chalk horse"], "ground", {"Coat": plain("furred_body"), "Horn": plain("horn"), "Eyes": plain("flesh"), "Horsehair": plain("horsehair"), "Leather": plain("leather"), "Bronze": plain("bronze")}, setting=["battlefield"]), \
           finish([L("Coat", [grp("horse", coat+hd["coat"]+mus)], .7), L("Horn", horn, .5), L("Eyes", hd["eyes"], .15), L("Horsehair", hair, .75), L("Leather", [*strap, grp("Head", br, at=R(at), rotate=list(ro), size=ln)], .7), L("Bronze", bronze, .35, 1)])


P = "props/animals"
TYPES = {"bison_standing": "native_american/"+P, "elephant_walking": "african/"+P, "lion_resting": "african/"+P, "llama_loaded": "latin_american/"+P, "moa_standing": "maori/"+P, "horse_chalk_rearing": "celtic/"+P}
if __name__ == "__main__":
    memo = ROOT / "_scratch/he23/numbers.json"; memo.parent.mkdir(parents=True, exist_ok=True); nums = json.load(open(memo)) if memo.exists() else {}
    for t in sys.argv[1:] or TYPES:
        about, tg, layers = globals()[t](); d = ROOT / TYPES[t] / t / "candidates"; d.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        json.dump(clean({"about": about, "tags": tg, "layers": layers}), open(d / f"{nums[t]}.json", "w"), indent=1, default=float); json.dump(nums, open(memo, "w"))
