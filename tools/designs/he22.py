"""HE22 showpieces, full animals: bison, painted horse, bear with a salmon, folk-painting tiger, red stag, howling wolf.
Usage: python tools/designs/he22.py [type ...]   (writes candidates/cNN.json; reuses the number it made before). Bodies come from beasts.py."""
import json
from beasts import *
from he08 import tags
from na02 import feather
from he04 import inflate

def leg(*pts): return dict(zip(("top", "sho", "elb", "wri", "fet", "foot") if len(pts) == 6 else ("top", "sho", "elb", "wri", "foot"), pts))
def hleg(*pts): return dict(zip(("hip", "but", "sti", "hock", "fet", "foot") if len(pts) == 6 else ("hip", "but", "sti", "hock", "foot"), pts))
def gather(*legs): return [x for a, _ in legs for x in a], [x for _, b in legs for x in b]


# ---------------------------------------------------------------- horse
def horse_head(c, dark):
    h = Head(c); m = dict(mirror="x")
    h.mass(spl("topline", [(0, .08, -.02, .115), (0, .095, .20, .125), (0, .055, .50, .088), (0, .015, .80, .072), (0, -.02, .93, .062)], c),
           spl("middle", [(0, -.05, .10, .13), (0, -.05, .35, .115), (0, -.055, .62, .078), (0, -.06, .88, .078)], c, .05),
           ball("jowl", [.072, -.095, .150], [.135, .35, .36], c, blend=.04, **m), spl("jawbone", [(.070, -.215, .20, .045), (.050, -.165, .42, .042), (.032, -.130, .68, .036), (.018, -.125, .84, .036)], c, .035, **m),
           spl("orbit", [(.105, .130, .17, .040), (.118, .140, .25, .042), (.100, .105, .34, .036)], c, .035, **m), spl("cheekbone", [(.120, .020, .24, .034), (.098, .000, .40, .024), (.070, -.012, .55, .018)], c, .035, **m),
           ball("muzzle", [0, -.050, .900], [.195, .185, .200], dark, blend=.05), ball("chin", [0, -.135, .865], [.105, .075, .125], dark, blend=.02), ball("lip", [0, -.085, .955], [.150, .090, .110], dark, blend=.03))
    h.nostril((.07, -.010, .955), 48, (.040, .066), -28, rim=dark)
    h.line("mouth", [(1.0, -.100), (.94, -.104), (.86, -.102), (.78, -.088)], .0165, "#1c1412", deep=.014)
    h.eye((.13, .085, .26), 66, .056, .042, -14, sink=.2, iris="#3a2114", el=8, brow=.75, pupil=(.9, .5))
    h.ear((.072, .185, .00), (-6, 28, -12), .27, .115, inner="#4a382c")
    return h
def horse_painted(plain=False):
    C, D, H, HF, RED, WH, BL = "#d3a468", "#43301f", "#33261e", "#5a4c3f", "#b3301c", "#f3ead6", "#23405a"
    M = "#6d5442"
    m = dict(mirror="x")
    body = trunk([(1.10, .55, .20), (1.12, .30, .27), (1.10, .0, .300), (1.12, -.28, .285), (1.19, -.52, .24), (1.17, -.68, .15)], [(1.44, .40, .075), (1.40, .20, .075), (1.32, -.08, .10), (1.40, -.42, .105), (1.33, -.68, .07)], C, [(.90, .42, .10), (.87, .10, .12), (.92, -.22, .12)])
    neck = [spl("neck", [(0, 1.24, .42, .20), (.01, 1.46, .66, .150), (.045, 1.70, .84, .112), (.08, 1.86, .93, .090)], C, .06), spl("crest", [(0, 1.46, .38, .075), (.01, 1.66, .60, .072), (.045, 1.86, .80, .070), (.08, 1.95, .93, .070)], C, .06),
            spl("throat", [(0, 1.04, .58, .15), (.01, 1.28, .74, .115), (.045, 1.54, .87, .085), (.08, 1.70, .94, .080)], C, .06), ball("breast", [.095, 1.04, .655], [.21, .27, .19], C, blend=.03, **m)]
    hf = dict(r=.070, h=.085, horn=HF); hh = dict(r=.066, h=.080, horn=HF)
    legs, horn = gather(foreleg("fl", leg((.11, 1.40, .36), (.165, 1.06, .60), (.165, .88, .41), (.145, .50, .47), (.14, .185, .50), (.14, 0, .59)), .078, C, D, hf),
                        foreleg("fr", leg((-.11, 1.40, .36), (-.165, 1.05, .59), (-.165, .87, .38), (-.145, .50, .39), (-.14, .185, .39), (-.14, 0, .48)), .078, C, D, hf),
                        hindleg("hl", hleg((.14, 1.34, -.42), (.115, 1.18, -.70), (.180, .92, -.34), (.145, .56, -.66), (.14, .185, -.62), (.14, 0, -.53)), .088, C, D, hh),
                        hindleg("hr", hleg((-.14, 1.34, -.42), (-.115, 1.18, -.70), (-.180, .91, -.38), (-.145, .57, -.78), (-.14, .185, -.80), (-.14, 0, -.71)), .088, C, D, hh))
    h = horse_head(C, M); at, ro = (.085, 1.915, .955), (46, 26, 0); hd = h.place(at, ro, .62)
    coat = [*body, *neck, *legs]; F = Hide(coat+hd["coat"]); lay_, hair = [], []
    # mane: locks fall over the left side of the neck (+x), the one the viewer sees, forelock between the ears
    nk = wrap([(0, 1.36, .36), (.01, 1.56, .62), (.045, 1.77, .82), (.08, 1.90, .94)])
    hair.append(lay("mane_root", F, nk, [(t, -4) for t in (.05, .3, .55, .8, 1)], [.030, .040, .040, .038, .034], .010, H))
    for i in range(11):
        t = .04+.092*i; w = (.040, .036, .043)[i % 3]; e = 98+16*math.sin(i*2.1); hair.append(lock(f"mane{i}", F, nk, [(t, 2), (t-.01, 32), (t-.045, 68), (t-.085-.02*(i % 2), e)], [w*.8, w, w*.85, w*.28], (H, "#4a382c")[i % 2], .30, .004, .004))
    T = [spl("dock", [(0, 1.36, -.70, .055), (0, 1.36, -.80, .050), (0, 1.24, -.88, .050)], H)]
    for i, (x, z, l, r) in enumerate(((0, .02, .30, .060), (.045, .0, .38, .048), (-.045, .0, .36, .048), (.03, -.04, .44, .045), (-.03, -.045, .50, .045), (0, .05, .46, .042))):
        T.append(spl(f"tail{i}", [(x*.4, 1.35, -.79+z*.4, r*.7), (x, 1.12, -.905+z, r), (x*1.5, .80, -.93+z*1.4, r*1.05), (x*1.25+.02, l+.12, -.92+z, r*.75), (x*.9+.04, l, -.90+z, r*.22)], (H, "#4a382c")[i % 2], .004))
    hair += T
    s1, s2 = side(1), side(-1); K = shade(C, .82)
    for n, v in (("l", s1), ("r", s2)):                          # the edges of the big muscles, a darker line in a shallow fold
        lay_ += [groove(n+"_shoulder", F, v, [(.40, 1.34), (.54, 1.22), (.635, 1.08), (.62, .98)], [.012, .018, .018, .012], K, .010, blend=.02), groove(n+"_elbow", F, v, [(.18, 1.12), (.23, .98), (.33, .87), (.43, .84)], [.012, .018, .018, .012], K, .010, blend=.02),
                 groove(n+"_flank", F, v, [(-.26, 1.18), (-.19, 1.04), (-.20, .90)], [.012, .018, .012], K, .010, blend=.02), groove(n+"_ham", F, v, [(-.60, 1.22), (-.58, 1.04), (-.53, .88), (-.54, .77)], [.012, .018, .016, .010], K, .010, blend=.02)]
    if plain: extra = []
    else:
        # paint: a hand, rings and bars, different on the two sides
        fl, fr = (wrap([(sx*.165, .84, z), (sx*.15, .55, z+.045)]) for sx, z in ((1, .41), (-1, .385)))
        lay_ += [*hand("hand", F, s1, (-.46, 1.12), .25, RED, 0, .005), ring("ring", F, s1, (.42, 1.13), .085, .019, WH, .005), spot("ring_dot", F, s1, (.42, 1.13), (.06, .06), RED, .005),
                 *hand("hand_r", F, s2, (.42, 1.14), .24, WH, 0, .005, -1), ring("ring_r", F, s2, (-.46, 1.12), .09, .019, RED, .005), spot("ring_dot_r", F, s2, (-.46, 1.12), (.06, .06), WH, .005)]
        for j, f in enumerate((fl, fr)):
            for i in range(3): lay_.append(mark(f"bar{j}{i}", F, f, [(.30+.24*i, a) for a in range(-180, 200, 40)], .0125, (RED, WH, RED)[i], .005))
        h.coat += [ring("eye_ring", h.F, look((.13, .085, .26), 72, 8), (0, 0), .125, .020, WH, .007, 12, .92, mirror="x"), *[mark(f"nose_bar{i}", h.F, wrap([(0, -.03, .2), (0, -.05, .9)]), [(t, a) for a in (-62, -30, 0, 30, 62)], [0, .017, .019, .017, 0], RED, .007) for i, t in enumerate((.50, .60, .70))]]
        # saddle pad: a thick skin of the back itself, clipped to a rounded sheet; red border, fringe, girth
        def sheet(n, z0, z1, y0, d, c, more=(), q=.35): return grp(n, [*inflate(body, d, c), box("cut", [0, (y0+2)/2, (z0+z1)/2], [2-y0, 3, z1-z0], c, bevel=q, rotate=[0, 0, 90], mode="intersect", blend=.014), *more])
        pad = [sheet("pad", -.34, .22, .97, .034, "#8a5a34"), sheet("border", -.315, .195, .995, .040, RED, [box("inside", [0, 1.55, -.06], [1, 3, .42], RED, bevel=.3, rotate=[0, 0, 90], mode="sub")]), sheet("field", -.235, .115, 1.075, .041, "#d9c193")]
        pad += [box("diamond", [0, 1.19, -.06], [2, .13, .13], BL, rotate=[45, 0, 0])]; pad[-1] = grp("diamonds", [*inflate(body, .046, BL), box("cut", [0, 1.19, -.06], [2, .13, .13], BL, rotate=[45, 0, 0], mode="intersect")])
        Fp = Hide(inflate(body, .030, C)); fringe = [spl(f"fringe{i}", [(*(p+q*.008), .0135), (*(p+q*.012-A([0, .06, 0])), .0135), (*(p+q*.004-A([0, .115, 0])), .011)], "#c79c66", mirror="x") for i, (p, q) in enumerate(zip(*Fp.hits([s1(-.27+.07*i, .995) for i in range(7)])))]
        girth = grp("girth", [*inflate(body, .016, "#6b3f24"), box("strap", [0, 1, .10], [2, 3, .07], "#6b3f24", mode="intersect")])
        lay2 = h.world((0, -.17, .80), at, ro, .62)
        loop = [lay("jaw_loop", h.F, wrap([(0, -.07, 0), (0, -.07, .9)]), [(.80, a) for a in range(0, 400, 40)], .021, .010, "#7a5a35")]
        rein = [grp("Head", loop, at=R(at), rotate=list(ro), size=.62), spl("rein", [(*lay2, .012), (*(lay2+A([.02, -.13, -.17])), .012), *[(*(p+q*.006), .012) for p, q in zip(*F.hits([nk(.62, 105), nk(.30, 80), nk(.06, 40), nk(0, 5)]))]], "#7a5a35")]
        p, q = F.hits([nk(.90, 62)]); fe = [grp(f"feather{i}", [feather("f", [0, 0, 0], l, .105, .022, c=WH, tip=(D, RED)[i], tilt=t)], at=R(p[0]+q[0]*(.045+.018*i)), rotate=[0, 90, 0]) for i, (l, t) in enumerate(((.40, 146), (.33, 172)))]
        extra = [L("Hide", [*pad, *fringe, girth], .8), L("Rope", rein, .85), L("Feather", fe, .7)]
        hd = h.place(at, ro, .62)
    about = ("Mass: barrel, neck and legs as tapered blended masses hung on real joints (shoulder blade, elbow, knee, backward hock), muscle groups at shoulder, breast, thigh and gaskin; one hind leg back, neck bent and head turned to the left. "
             "Head in its own frame: jowl, cheekbone, soft muzzle, lidded eyes, cupped ears. Cut: nostrils, mouth, folds between the muscles, hooves flat on the ground. Added: mane and tail as thick locks, painted hands, rings and bars lying on the skin, "
             "a hide pad that is a thickened skin of the back with border, fringe and girth, jaw rope with rein, two feathers in the mane. No symmetry.")
    L_ = [L("Coat", [grp("horse", coat+hd["coat"]+lay_)], .7), L("Horn", horn, .5), L("Eyes", hd["eyes"], .15), L("Horsehair", hair, .75), *extra]
    return about, tags("horse", ["war horse", "painted horse", "pony", "mustang", "mount", "warhorse"], "ground", {"Coat": {"material": "furred_body"}, "Horn": {"material": "horn"}, "Eyes": {"material": "furred_body"}, "Horsehair": {"material": "horsehair"},
                "Hide": {"material": "rawhide", "finish": ["painted"], "hollow": True}, "Rope": {"material": "rope"}, "Feather": {"material": "feather"}}, setting=["battlefield", "camp"]), finish(L_)
def horse_plain(): return horse_painted(True)


# ---------------------------------------------------------------- bison
def bison_standing():
    C, T1, T2, D, D2, HF, HN = "#94653a", "#c08c50", "#aa7a44", "#5e432d", "#75553a", "#5a4d42", "#5d5145"
    m = dict(mirror="x")
    body = trunk([(1.02, .80, .33), (1.02, .35, .43), (1.00, -.15, .44), (1.02, -.60, .37), (1.02, -.92, .25)], [(1.36, -.15, .15), (1.25, -.60, .15), (1.15, -.96, .10)], C, [(.68, .50, .20), (.65, .05, .20), (.74, -.50, .16)], blend=.10)
    mantle = [spl("hump", [(0, 1.24, 1.00, .24), (0, 1.47, .68, .25), (0, 1.50, .36, .22), (0, 1.33, .02, .17)], T1, .10), ball("mantle", [0, 1.13, .52], [1.00, 1.05, 1.06], T1, blend=.06)]
    neck = [spl("neck", [(0, 1.10, .85, .34), (.03, 1.13, 1.03, .27)], D, .08), spl("dewlap", [(0, .74, .72, .20), (.01, .78, .98, .17), (.03, .92, 1.06, .14)], D, .08)]
    hf = dict(r=.105, h=.105, horn=HF, cloven=True); hh = dict(r=.095, h=.10, horn=HF, cloven=True)
    legs, horn = gather(foreleg("fl", leg((.20, 1.30, .48), (.27, .96, .88), (.27, .74, .62), (.235, .42, .72), (.23, .165, .74), (.23, 0, .84)), .118, D, None, hf), foreleg("fr", leg((-.20, 1.30, .48), (-.27, .96, .86), (-.27, .73, .57), (-.235, .42, .58), (-.23, .165, .56), (-.23, 0, .66)), .118, D, None, hf),
                        hindleg("hl", hleg((.20, 1.18, -.58), (.17, 1.02, -.95), (.25, .74, -.52), (.215, .47, -.88), (.21, .16, -.83), (.21, 0, -.73)), .112, C, D2, hh), hindleg("hr", hleg((-.20, 1.18, -.58), (-.17, 1.02, -.95), (-.25, .74, -.56), (-.215, .48, -1.02), (-.21, .16, -1.03), (-.21, 0, -.93)), .112, C, D2, hh))
    h = Head(D); at, ro, ln = (.06, 1.27, 1.20), (56, 24, 3), .68
    h.mass(ball("skull", [0, -.02, .20], [.58, .46, .58], D), ball("wool", [0, .13, .13], [.52, .30, .46], D, blend=.06), spl("nose", [(0, .02, .40, .19), (0, -.02, .68, .135), (0, -.06, .88, .125)], D2, .06), ball("cheek", [.14, -.16, .30], [.24, .36, .46], D, blend=.06, **m), spl("jaw", [(.09, -.22, .40, .08), (.05, -.19, .66, .07), (.02, -.17, .86, .06)], D2, .05, **m),
           spl("orbit", [(.215, .06, .26, .055), (.215, .07, .38, .055), (.17, .04, .48, .045)], D2, .04, **m), ball("muzzle", [0, -.07, .93], [.31, .25, .21], "#2e231d", blend=.05), ball("chin", [0, -.18, .87], [.18, .10, .18], "#2e231d", blend=.03))
    h.nostril((.10, -.02, 1.0), 32, (.075, .055), 25, rim="#2e231d"); h.line("mouth", [(1.02, -.135), (.93, -.145), (.83, -.135), (.72, -.105)], .018, "#120d0a", deep=.016)
    h.eye((.215, .05, .39), 60, .060, .046, -10, iris="#5a3216", el=6, brow=.8, pupil=(.9, .6)); h.ear((.27, .03, .06), (30, 20, -112), .24, .13, c=D2, inner="#2c1f17")
    h.horn += [spl("horn", [(.22, .08, .13, .080), (.37, .11, .13, .074), (.475, .19, .02, .054), (.485, .29, -.13, .032), (.455, .35, -.22, .012)], HN, mirror="x"), *[ball(f"horn_ring{i}", [x, y, z], [w*.5, w, w], shade(HN, .8), mirror="x", rotate=[0, 0, a]) for i, (x, y, z, w, a) in enumerate(((.29, .09, .135, .172, 8), (.345, .105, .135, .166, 12)))]]
    hF, up = h.F, over                                           # wool on the brow: locks from between the horns down over the forehead
    for i, (x, z, dx, l) in enumerate(((0, -.02, .02, .40), (.10, -.02, .05, .38), (-.10, -.03, -.04, .42), (.18, -.02, .03, .24), (-.18, -.02, -.04, .24), (.05, .14, .03, .36), (-.06, .13, -.02, .34))):
        h.coat.append(lock(f"brow_wool{i}", hF, up, [(x, z), (x+dx*.3, z+l*.35), (x+dx*.9, z+l*.7), (x+dx*.7, z+l)], .072, (D, D2)[i % 2], .55, .02)); h.coat.append(part(f"brow_part{i}", hF, up, [(x, z), (x+dx*.3, z+l*.35), (x+dx*.9, z+l*.7), (x+dx*.7, z+l)], .072, shade(D, .7), .55, .02, .012))
    for i, (z, y) in enumerate(((.08, -.08), (.20, -.16), (.36, -.20), (.50, -.19))): h.coat.append(lock(f"cheek_wool{i}", hF, side(), [(z, y), (z+.07, y-.09), (z+.16, y-.15)], .068, (D2, D)[i % 2], .4, .03, mirror="x"))
    hd = h.place(at, ro, ln, .08); W = lambda *p: h.world(p, at, ro, ln)
    coat = [*body, *mantle, *neck, *legs]; F = Hide(coat+hd["coat"]); fur = []
    for i, (x, z, l, r) in enumerate(((0, .62, .40, .075), (.07, .52, .36, .066), (-.07, .52, .38, .066), (.03, .42, .30, .07), (-.03, .73, .30, .058), (.05, .70, .26, .05))):      # the beard hangs plumb from the jaw
        p = W(x, -.20, z); fur.append(spl(f"beard{i}", [(*p, r*.9), (*(p+A([x*.15, -l*.4, -.01])), r), (*(p+A([x*.05, -l*.78, -.04])), r*.62), (*(p+A([-x*.2, -l, -.07])), .014)], (D, D2, D, D2, D, D2)[i], .008))
    ax = wrap([(0, 1.10, .98), (0, 1.12, .5), (0, 1.08, .0)])
    span = lambda a, b, m: [a+(b-a)*i/(m-1) for i in range(m)]; mt = (T2, T1, shade(T1, 1.07))
    V = lambda a, t: ax(t, a)                                    # rows run along the trunk: (angle, t)
    for j, (a, m_, t0, t1, l) in enumerate(((36, 7, .10, .80, 34), (62, 8, .06, .86, 32), (88, 7, .10, .84, 32))):
        for i, t in enumerate(span(t0, t1, m_)): q = l*(1, .85, 1.12)[(i+j) % 3]; fur.append(lock(f"mantle{j}{i}", F, V, [(a, t), (a+q*.35, t+.035), (a+q*.7, t+.085), (a+q, t+.10+.03*(i % 2))], .060, mt[(i+j) % 3], .34, .018, .004, **m))
    for sg, n in ((1, "l"), (-1, "r")):                          # woolly trousers on the forelegs
        z0 = .66 if sg > 0 else .60; v = wrap([(sg*.27, .90, z0+.02), (sg*.25, .50, z0+(.05 if sg > 0 else -.01))])
        for i, a in enumerate((90, 20, 160, -120)): fur.append(lock(f"trousers_{n}{i}", F, v, [(.18, sg*a), (.48, sg*a), (.80, sg*(a+8)), (1, sg*(a+12))], .085, (D, D2)[i % 2], .3, .035, .010))
    for i, (x, z) in enumerate(((0, .98), (.10, .86), (-.10, .86), (0, .74))): fur.append(spl(f"brisket{i}", [(x, .70, z, .09), (x, .58, z-.02, .075), (x*.9, .47, z-.06, .016)], (D, D2)[i % 2], .02))
    sv = side(); K = shade(C, .86)
    fur += [groove("flank", F, sv, [(-.34, 1.16), (-.28, .96), (-.33, .76)], [.016, .026, .016], K, .014, blend=.03, **m), groove("ham", F, sv, [(-.80, 1.16), (-.78, .95), (-.70, .76), (-.72, .64)], [.014, .022, .020, .012], K, .012, blend=.02, **m)]
    fur += [spl("tail", [(0, 1.13, -1.08, .05), (.02, 1.10, -1.21, .042), (.03, .92, -1.29, .034), (.03, .74, -1.28, .036)], C, .03), spl("tail_tuft", [(.03, .76, -1.28, .035), (.04, .64, -1.28, .055), (.03, .50, -1.27, .014)], D, .004), spl("tail_tuft2", [(.03, .74, -1.28, .03), (.0, .62, -1.30, .045), (.01, .54, -1.32, .014)], D2, .004)]
    return ("Mass: deep barrel, high narrow hump and low head as blended masses on real joints; short legs with the backward hock, one pair ahead of the other. Head in its own frame: broad brow, short nose, lidded eyes, horns that go out and up. "
            "Cut: nostrils, mouth, cloven hooves flat on the ground, folds at flank and thigh. Added: overlapping thick locks lying on the skin: mantle in three rows, wool on brow and cheeks, beard, brisket and trousers; tail with a tuft. The mantle is mirrored, stance and head are not."),\
           tags("bison", ["buffalo", "american bison", "wild ox", "bull", "tatanka"], "ground", {"Fur": {"material": "furred_body"}, "Horn": {"material": "horn"}, "Eyes": {"material": "furred_body"}}), \
           finish([L("Fur", [grp("bison", coat+hd["coat"]+fur)], .85), L("Horn", horn+hd["horn"], .45), L("Eyes", hd["eyes"], .15)])


# ---------------------------------------------------------------- bear with a salmon
def bear_salmon():
    C, C2, C3, MZ, HN, PINK = "#9a673c", "#a8744a", "#855631", "#c79b6c", "#3f362e", "#a5564a"
    m = dict(mirror="x")
    body = trunk([(.68, .45, .22), (.68, .15, .275), (.67, -.20, .285), (.69, -.50, .25), (.67, -.66, .17)], [(.90, .46, .13), (.96, .24, .135), (.88, -.10, .12), (.88, -.45, .12), (.80, -.68, .08)], C, [(.50, .30, .14), (.45, -.10, .15), (.50, -.45, .13)], C3, .07)
    neck = [spl("neck", [(0, .80, .42, .21), (.02, .85, .64, .175), (.05, .90, .82, .150)], C, .07), spl("throat", [(0, .60, .50, .16), (.03, .70, .72, .135), (.05, .79, .86, .12)], C, .06)]
    pf = dict(w=.23, l=.29, h=.12, toes=5, claw=.060, horn=HN, turn=-6); ph = dict(w=.22, l=.34, h=.12, toes=5, claw=.030, horn=HN, turn=10)
    legs, horn = gather(foreleg("fl", leg((.13, .92, .24), (.19, .70, .50), (.205, .52, .30), (.195, .23, .40), (.20, 0, .45)), .108, C, None, None, pf), foreleg("fr", leg((-.13, .92, .24), (-.19, .72, .52), (-.205, .60, .37), (-.20, .43, .55), (-.20, .235, .63)), .108, C, None, None, pf),
                        hindleg("hl", hleg((.14, .82, -.40), (.125, .72, -.66), (.215, .48, -.36), (.195, .19, -.64), (.20, 0, -.50)), .118, C, None, None, ph), hindleg("hr", hleg((-.14, .82, -.40), (-.125, .72, -.64), (-.215, .48, -.28), (-.195, .19, -.48), (-.20, 0, -.34)), .118, C, None, None, ph))
    h = Head(C); at, ro, ln = (.06, .955, .82), (14, 30, -4), .50
    h.mass(ball("cranium", [0, .02, .22], [.62, .56, .60], C), ball("cheek", [.17, -.09, .20], [.32, .46, .42], C, blend=.07, **m), spl("snout", [(0, .015, .42, .185), (0, -.005, .64, .152), (0, -.02, .82, .128)], MZ, .05), spl("brow", [(.05, .19, .40, .07), (.14, .20, .37, .07), (.21, .14, .30, .06)], C, .05, **m),
           spl("jaw", [(0, -.26, .28, .13), (0, -.335, .58, .088), (0, -.35, .82, .070)], C3, .05), ball("lip", [.065, -.075, .77], [.16, .15, .28], MZ, blend=.03, **m))
    h.coat.append(ball("gape", [0, -.215, .74], [.44, .17, .74], "#5e1f1b", mode="sub", blend=.02)); h.F = Hide(h.coat)
    h.coat += [ball("tongue", [0, -.27, .62], [.15, .06, .42], PINK, blend=.01), ball("nose", [0, .040, .925], [.175, .120, .12], "#1d1815", blend=.01), ball("nostril", [.044, .034, .980], [.045, .035, .05], "#080605", mode="sub", **m)]
    h.line("lip_line", [(.86, -.075), (.76, -.085), (.64, -.09)], .013, C3); h.eye((.175, .125, .43), 32, .048, .042, -8, iris="#4a2b14", el=8, brow=.8, pupil=(.7, .7), iris_r=.95); h.ear((.225, .20, .13), (-8, 22, -28), .19, .22, c=C, inner="#4d3120", kind="round")
    h.bone += fangs([(.075, -.125, .82, 1), (.032, -.120, .88, .5)], .095, .024)+fangs([(.050, -.30, .84, .9)], .08, .022, down=False)
    # the salmon across the jaws, in the head's frame
    fy, fz = -.205, .70; Y = lambda x: fy-.40*x*x; RD, GR, BE, FN = "#c2402c", "#6d7d4e", "#e3a58a", "#8f2c22"
    fish = [spl("back", [(-.62, Y(-.62)+.005, fz, .028), (-.40, Y(-.40)+.025, fz, .062), (-.05, Y(-.05)+.045, fz, .092), (.28, Y(.28)+.035, fz, .082), (.42, Y(.42)+.02, fz, .068)], RD), spl("belly", [(-.62, Y(-.62)-.005, fz, .026), (-.35, Y(-.35)-.035, fz, .058), (-.02, Y(0)-.055, fz, .080), (.30, Y(.30)-.045, fz, .072), (.42, Y(.42)-.03, fz, .060)], "#d8674a", .02),
            spl("head", [(.41, Y(.41)-.005, fz, .088), (.52, Y(.52)-.012, fz, .066), (.635, Y(.62)-.02, fz, .026)], GR, .015), spl("gill", [(.40, Y(.40)+.085, fz+.045, .014), (.375, Y(.38), fz+.092, .014), (.40, Y(.40)-.085, fz+.045, .014)], "#3f4a2f", .003, mode="sub"), spl("fish_mouth", [(.66, Y(.6)-.045, fz+.03, .012), (.57, Y(.55)-.035, fz+.055, .012)], "#3f4a2f", .002, mode="sub"),
            ball("fish_eye", [.545, Y(.54)+.012, fz+.052], [.036, .036, .026], "#ece0bd"), ball("fish_pupil", [.547, Y(.54)+.012, fz+.063], [.018, .018, .014], "#14110f"),
            *[spl(f"tail_fin{i}", [(-.60, Y(-.60), fz, .026), (-.70, Y(-.66)+a*.5, fz, .030), (-.78, Y(-.70)+a, fz, .018)], FN, .015) for i, a in enumerate((.11, 0, -.12))], spl("dorsal", [(.05, Y(0)+.12, fz, .022), (-.02, Y(0)+.185, fz, .022), (-.10, Y(0)+.17, fz, .016)], FN, .02), spl("dorsal2", [(-.03, Y(0)+.11, fz, .022), (-.09, Y(0)+.14, fz, .020), (-.14, Y(0)+.12, fz, .014)], FN, .02),
            spl("pelvic", [(-.12, Y(-.1)-.12, fz, .022), (-.18, Y(-.1)-.185, fz, .014)], FN, .012), spl("pectoral", [(.33, Y(.33)-.07, fz+.06, .022), (.25, Y(.28)-.12, fz+.085, .018), (.18, Y(.2)-.155, fz+.085, .012)], FN, .01), spl("anal", [(-.38, Y(-.38)-.08, fz, .020), (-.45, Y(-.42)-.135, fz, .014)], FN, .012)]
    hd = h.place(at, ro, ln, .06); coat = [*body, *neck, *legs]; F = Hide(coat+hd["coat"]); fur = []; T = (C2, C, shade(C, .93))
    nk = wrap([(0, .78, .35), (.02, .82, .62), (.05, .86, .80)]); tr = wrap([(0, .70, .42), (0, .69, 0), (0, .70, -.60)])
    fur += rows("ruff", F, nk, [(.86, (58, 84, 110, 136), -.26, 18), (.56, (62, 86, 112), -.28, 18)], .040, (C2, C), .34, .012, **m)
    K = shade(C, .87); hv = lambda a, t: tr(t, a)
    fur += hairs("parting", F, hv, [(42, .10), (70, .16), (38, .30), (62, .37), (92, .30), (40, .52), (66, .58), (94, .52), (44, .74), (72, .80), (104, .72)], 17, .035, .0125, K, **m)
    for i, (z, x) in enumerate(((.28, .05), (.10, -.05), (-.08, .05), (-.26, -.04), (-.42, .04))): fur.append(spl(f"belly{i}", [(x, .42, z, .07), (x, .335, z-.04, .050), (x, .275, z-.10, .012)], T[1+i % 2], .03))
    for sg, dz in ((1, 0), (-1, .06)): fur += [lock(f"elbow{sg}", F, side(sg), [(.22+dz, .60), (.17+dz, .50), (.155+dz, .41), (.14+dz, .34)], .058, C2, .3, .01, .015), lock(f"ham{sg}", F, side(sg), [(-.58+(sg < 0)*.05, .60), (-.62+(sg < 0)*.06, .48), (-.64+(sg < 0)*.09, .37)], .056, C2, .2, .01, .015)]
    fur.append(ball("tail", [0, .74, -.80], [.12, .18, .12], C3, blend=.03, rotate=[-25, 0, 0]))
    rock = [boulder("Rock", (-.23, 0, .64), (.60, .40, .62), "#8b8a83", 13, 4, top=.238, soft=.035, c2="#99978f"), boulder("Rock_small", (-.40, 0, .33), (.34, .24, .34), "#7d7c76", 9, 7)]
    return ("Mass: heavy barrel with the shoulder hump, belly, neck and thick legs blended on real joints, flat soles behind; one forepaw up on a stone, head low and turned with the catch. Head in its own frame: broad cranium, cheeks, brow, straight snout. "
            "Cut: open jaws, nostrils, eye sockets, ear bowls, facets of the stones. Added: a salmon gripped crosswise between the teeth, claws, thick locks of fur at ruff, flank, elbow, ham and belly. Fur is mirrored, stance and head are not."),\
           tags("bear", ["grizzly", "brown bear", "grizzly bear", "bear with fish", "bear fishing"], "ground", {"Fur": {"material": "furred_body"}, "Horn": {"material": "horn"}, "Eyes": {"material": "furred_body"}, "Bone": {"material": "bone"}, "Fish": {"material": "fish_flesh"}, "Stone": {"material": "stone"}}, setting=["forest"]), \
           finish([L("Fur", [grp("bear", coat+hd["coat"]+fur)], .85), L("Horn", horn, .45), L("Eyes", hd["eyes"], .15), L("Bone", hd["bone"], .4), L("Fish", [grp("Salmon", fish, at=R(at), rotate=list(ro), size=ln)], .35), L("Stone", rock, .85)])


# ---------------------------------------------------------------- folk-painting tiger
def tiger_sitting():
    C, W, K, HN, YE = "#dc9136", "#f1e4c4", "#2a211d", "#efe4cc", "#e8b23a"
    m = dict(mirror="x"); trunk_ = [(0, .30, -.26), (0, .52, -.15), (0, .76, -.01), (0, .92, .06)]
    body = [spl("torso", [(*p, r) for p, r in zip(trunk_, (.250, .235, .200, .170))], C), ball("belly", [0, .36, -.02], [.36, .44, .36], W, blend=.05), ball("chest", [0, .66, .085], [.33, .44, .27], W, blend=.04),
            muscle("shoulder", (.135, .84, -.02), (.160, .56, .10), .17, .25, C, .05, **m), spl("foreleg", [(.150, .60, .08, .100), (.150, .42, .13, .082), (.143, .24, .155, .066), (.138, .09, .155, .064)], C, .03, **m), ball("wrist", [.140, .21, .165], [.145, .17, .14], C, blend=.03, **m),
            muscle("haunch", (.165, .40, -.30), (.255, .30, .04), .22, .40, C, .05, long=1.35, **m), spl("shank", [(.255, .27, .06, .095), (.250, .13, -.06, .075), (.235, .08, -.20, .062)], C, .03, **m), spl("hindfoot", [(.235, .075, -.22, .062), (.285, .065, -.08, .060), (.318, .062, .00, .062)], C, .03, **m)]
    horn = []; paws = []
    for sg in (1, -1):
        a, b = paw_(f"fore{sg}", (sg*.140, 0, .215), dict(w=.200, l=.25, h=.115, toes=4, claw=0, turn=4), W); c, d = paw_(f"hind{sg}", (sg*.335, 0, .04), dict(w=.185, l=.25, h=.110, toes=4, claw=0, turn=22), W); paws += a+c; horn += b+d
    tail = [(0, .13, -.44, .062), (.20, .07, -.50, .058), (.42, .06, -.34, .056), (.52, .06, -.06, .055), (.50, .065, .20, .056), (.40, .10, .36, .058), (.36, .20, .40, .056)]
    body.append(spl("tail", tail, C, .03))
    h = Head(C); at, ro, ln = (.0, .965, .0), (4, 16, -7), .56
    h.mass(ball("cranium", [0, .10, .24], [.86, .76, .64], C), ball("cheek", [.23, -.08, .27], [.46, .50, .44], C, blend=.07, **m), ball("ruff", [.30, -.17, .22], [.36, .40, .28], W, blend=.04, **m), spl("bridge", [(0, .22, .46, .12), (0, .10, .56, .095), (0, .02, .66, .070)], C, .05), ball("brow", [.16, .27, .43], [.24, .17, .20], C, blend=.05, **m))
    h.eye((.185, .115, .50), 22, .112, .108, -4, iris=YE, white="#f7eed6", look_=(.20, .02), pupil=(.46, .46), iris_r=.72, bulge=.55, rim=K, sink=.02)
    h.mass(ball("pad", [.110, -.100, .605], [.30, .26, .27], W, blend=.03, **m), ball("pad_top", [.150, -.040, .565], [.22, .17, .22], W, blend=.02, **m), ball("chin", [0, -.255, .52], [.27, .19, .24], W, blend=.03))
    h.line("smile", [(.0, -.055), (.0, -.13), (.035, -.190), (.13, -.232), (.24, -.205), (.315, -.125), (.335, -.07)], [.018, .018, .021, .023, .022, .018, .012], "#5e2a1e", front, deep=.018)
    h.coat += [ball("nose", [0, .020, .725], [.195, .110, .10], "#b8604a", blend=.008), ball("nostril", [.052, .005, .765], [.040, .028, .04], "#4a1d16", mode="sub", **m)]
    h.ear((.300, .375, .16), (-10, 18, -30), .25, .29, c=C, inner=W, kind="round")
    hF, cr = h.F, look((0, .2, .3), 0, 38); ws = [0, .020, .026, .018, 0]; ck = look((.2, -.05, .25), 62, 0)
    h.coat += [mark("brow_mid", hF, cr, [(0, .02), (0, .10), (0, .20), (0, .30)], [0, .022, .026, 0], K, .008), *[mark(f"brow{i}", hF, cr, [(.045, y), (.11, y+.035), (.18, y+.035), (.25, y-.01)], [0, .022, .024, 0], K, .008, **m) for i, y in enumerate((.05, .145, .235))],
               *[mark(f"cheek{i}", hF, ck, [(-.05+.02*i, y), (.05, y-.02-.02*i), (.15, y-.01-.03*i), (.22, y+.03-.03*i)], [0, .022, .024, 0], K, .008, **m) for i, y in enumerate((.13, .02, -.09))], *[spot(f"whisker{i}", hF, look((.105, -.1, .58), 25), p, (.026, .026), K, .008, **m) for i, p in enumerate(((.02, .035), (.075, .02), (.045, -.02), (.095, -.035)))],
               *[spot("white_brow", hF, look((.16, .27, .43), 18, 20), (.02, .02), (.17, .075), W, .010, 12, **m)]]
    hd = h.place(at, ro, ln, .05); coat = body+paws; F = Hide(coat+hd["coat"]); marks = []; tw = wrap([(0, .20, -.27), *trunk_[:-1], (0, .90, .04)], up=(0, .3, -1)); sv = side()
    for i, (t, a0, a1, w) in enumerate(((.16, 8, 62, .026), (.30, 26, 74, .024), (.42, 6, 82, .028), (.55, 26, 92, .025), (.68, 6, 86, .028), (.81, 22, 84, .024), (.92, 4, 70, .022))):
        d = a1-a0; marks.append(mark(f"back{i}", F, tw, [(t, a0), (t-.02, a0+d*.35), (t-.03, a0+d*.7), (t-.01, a1)], [0, w, w*.9, 0], K, .006, **m))
    marks += [mark(f"spine{i}", F, tw, [(t-.05, 0), (t, 0), (t+.05, 0)], [0, .020, 0], K, .006) for i, t in enumerate((.23, .49, .75))]
    for i, q in enumerate(([(-.34, .53), (-.26, .47), (-.17, .47), (-.09, .51)], [(-.44, .42), (-.33, .37), (-.21, .38), (-.10, .43)], [(-.46, .29), (-.34, .265), (-.21, .28), (-.08, .335)], [(-.36, .165), (-.24, .185), (-.12, .215), (-.01, .255)])): marks.append(mark(f"haunch{i}", F, sv, q, [0, .025, .026, 0], K, .006, **m))
    fw = wrap([(.155, .66, .05), (.150, .42, .13), (.143, .24, .155), (.138, .12, .155)], up=(0, 0, 1))
    for i, (t, a0, a1) in enumerate(((.10, 40, 150), (.27, 30, 175), (.44, 20, 180), (.60, 15, 180), (.76, 10, 180))): marks.append(mark(f"leg{i}", F, fw, [(t, a0), (t+.02, a0*.6+a1*.4), (t+.01, a0*.25+a1*.75), (t-.02, a1)], [0, .018, .018, 0], K, .006, **m))
    ta = wrap([p[:3] for p in tail]); marks += [lay(f"tail_ring{i}", F, ta, [(t, a) for a in range(0, 400, 40)], .022, -.016, K) for i, t in enumerate((.20, .33, .46, .59, .72, .84))]+[spl("tail_tip", [(.385, .15, .385, .057), (.36, .205, .40, .063), (.355, .27, .395, .040)], K, .004)]
    marks += [lock(f"bib{i}", Hide(body), front, [(x, y), (x*1.05, y-.06), (x*.9, y-.13), (x*.7, y-.19)], .050, W if i % 2 else shade(W, .92), .2, .006, .006, **({} if x == 0 else m)) for i, (x, y) in enumerate(((0, .74), (.085, .75), (.050, .66), (0, .57)))]
    return ("Mass: a sitting cat with real weight: upright trunk on folded haunches, straight forelegs under the shoulders, broad paws, blended and mirrored; the head, a third of the height, is tilted and turned, the tail lies round one side. "
            "Folk style in the face: round white eyes with a sidelong look, wide smile, round ears. Cut: smile, nostrils, ear bowls. Added: tapered stripes as flat lenses that follow the skin on back, haunch, legs, brow and cheeks, rings on the tail, locks on the chest."),\
           tags("tiger", ["korean tiger", "folk tiger", "minhwa tiger", "big cat", "sitting tiger"], "ground", {"Fur": {"material": "furred_body"}, "Eyes": {"material": "furred_body"}}), \
           finish([L("Fur", [grp("tiger", coat+hd["coat"]+marks)], .75), L("Eyes", hd["eyes"], .15)])


# ---------------------------------------------------------------- red stag
def stag_antlered():
    C, N, N2, CR, D, HF, AN = "#b8703f", "#865233", "#98603c", "#ead4a8", "#6e4630", "#38302a", "#b89c70"
    m = dict(mirror="x")
    body = trunk([(.88, .42, .15), (.87, .22, .200), (.87, -.02, .212), (.90, -.25, .195), (.95, -.42, .165), (.94, -.52, .11)], [(1.13, .30, .065), (1.09, .10, .06), (1.05, -.10, .07), (1.11, -.36, .07), (1.05, -.54, .045)], C, [(.73, .28, .07), (.70, .02, .08), (.75, -.20, .08)], blend=.04)
    neck = [spl("neck", [(0, .98, .34, .165), (.01, 1.16, .46, .135), (.03, 1.33, .535, .105), (.05, 1.45, .56, .085)], N, .05), spl("throat", [(0, .86, .44, .12), (.01, 1.04, .55, .105), (.03, 1.24, .60, .085)], N, .05), ball("breast", [.06, .86, .47], [.16, .22, .15], C, blend=.03, **m)]
    hf = dict(r=.048, h=.062, horn=HF, cloven=True)
    legs, horn = gather(foreleg("fl", leg((.075, 1.08, .26), (.115, .87, .44), (.115, .71, .31), (.10, .405, .37), (.095, .145, .40), (.095, 0, .465)), .056, C, D, hf), foreleg("fr", leg((-.075, 1.08, .26), (-.115, .87, .43), (-.115, .70, .28), (-.10, .40, .28), (-.095, .145, .27), (-.095, 0, .335)), .056, C, D, hf),
                        hindleg("hl", hleg((.095, 1.06, -.32), (.08, .95, -.52), (.125, .74, -.27), (.10, .475, -.50), (.095, .145, -.46), (.095, 0, -.39)), .062, C, D, hf), hindleg("hr", hleg((-.095, 1.06, -.32), (-.08, .95, -.52), (-.125, .74, -.31), (-.10, .48, -.60), (-.095, .145, -.62), (-.095, 0, -.55)), .062, C, D, hf))
    h = Head(C); at, ro, ln = (.05, 1.475, .535), (20, 48, -3), .42
    h.mass(spl("topline", [(0, .06, .00, .135), (0, .09, .22, .140), (0, .050, .44, .098), (0, .012, .68, .072), (0, -.010, .88, .062)], C), spl("middle", [(0, -.05, .10, .135), (0, -.07, .36, .110), (0, -.075, .66, .070), (0, -.075, .88, .064)], C, .05), ball("jowl", [.065, -.10, .16], [.14, .30, .34], C, blend=.04, **m), spl("jawbone", [(.055, -.18, .24, .045), (.035, -.145, .50, .038), (.015, -.13, .82, .032)], CR, .03, **m),
           spl("orbit", [(.115, .115, .20, .045), (.128, .115, .29, .045), (.100, .075, .38, .035)], C, .03, **m), ball("forehead", [0, .085, .20], [.36, .20, .42], C, blend=.05), ball("muzzle", [0, -.055, .85], [.19, .175, .20], C, blend=.04), ball("chin", [0, -.135, .84], [.12, .07, .16], CR, blend=.015), ball("nose", [0, -.030, .945], [.165, .135, .10], "#241c19", blend=.015))
    h.nostril((.05, -.03, .98), 38, (.042, .034), 20); h.line("mouth", [(.98, -.105), (.90, -.115), (.80, -.108), (.70, -.090)], .014, "#241c19", deep=.012); h.line("tear", [(.40, .045), (.46, .025), (.52, .005)], .013, N, deep=.010)
    h.eye((.13, .085, .29), 62, .058, .045, -12, sink=.16, iris="#3a2114", el=8, brow=.75, pupil=(.9, .55)); h.ear((.125, .125, .01), (-12, 34, -66), .38, .155, inner=CR)
    beam = [(.075, .16, .08, .062), (.20, .42, -.10, .058), (.47, .80, -.24, .056), (.70, 1.22, -.18, .052), (.70, 1.62, .00, .044), (.60, 1.90, .12, .022)]; B = lambda *p: spl("tine", p, AN, .03, mirror="x")
    h.horn += [spl("beam", beam, AN, mirror="x"), ball("coronet", [.088, .200, .055], [.185, .075, .185], shade(AN, .82), mirror="x", rotate=[24, 0, -24], blend=.008), B((.12, .26, .02, .048), (.16, .27, .24, .044), (.20, .40, .42, .034), (.21, .56, .47, .020)), B((.30, .56, -.16, .046), (.43, .57, .04, .040), (.50, .69, .19, .031), (.51, .83, .22, .018)), B((.58, .97, -.23, .046), (.70, 1.00, .00, .040), (.74, 1.14, .15, .029), (.73, 1.27, .19, .020)),
               B((.72, 1.42, -.10, .044), (.88, 1.62, -.16, .036), (.93, 1.84, -.14, .020)), B((.71, 1.55, -.04, .042), (.72, 1.78, -.18, .034), (.70, 1.98, -.22, .020)), B((.70, 1.60, .00, .040), (.80, 1.78, .12, .032), (.80, 1.95, .19, .020)),
               *[spl(f"gutter{i}", [(x+dx, y, z+.052, .011) for x, y, z, _ in beam[1:5]], shade(AN, .7), mode="sub", mirror="x") for i, dx in enumerate((-.012,))]]
    hd = h.place(at, ro, ln, .035); coat = [*body, *neck, *legs]; F = Hide(coat+hd["coat"]); fur = []; T = (N, N2, D)
    nk = wrap([(0, .96, .36), (.01, 1.12, .48), (.03, 1.29, .56), (.05, 1.42, .57)], up=(0, .3, -1))
    ring_ = lambda a, b, m: [a+(b-a)*i/(m-1) for i in range(m)]
    fur += rows("mane", F, nk, [(.86, ring_(60, 300, 9), -.34, 0), (.62, ring_(44, 316, 11), -.36, 0), (.36, ring_(56, 304, 10), -.38, 0)], .031, T, .42, .014)
    K = shade(C, .84); fur += [spl("rump_patch", [(.0, 1.06, -.565, .045), (.0, .97, -.590, .055), (0, .87, -.575, .040)], CR, .02), spl("tail", [(0, 1.07, -.575, .030), (0, 1.02, -.645, .032), (0, .93, -.660, .012)], N, .01)]
    for sg in (1, -1): v = side(sg); fur += [groove(f"shoulder{sg}", F, v, [(.28, 1.05), (.20, .92), (.19, .80), (.26, .72)], [.010, .014, .014, .010], K, .008, blend=.015), groove(f"flank{sg}", F, v, [(-.21, .98), (-.15, .87), (-.16, .75)], [.010, .014, .010], K, .008, blend=.015), groove(f"ham{sg}", F, v, [(-.45, 1.0), (-.43, .87), (-.385, .74), (-.40, .66)], [.010, .014, .013, .009], K, .008, blend=.012)]
    return ("Mass: light barrel on long legs with real joints and cloven hooves, deep neck held high, blended; one step in the stance, head turned to the side. Head in its own frame: narrow muzzle, orbits, lidded eyes, wide cupped ears. "
            "Cut: nostrils, mouth, tear line, clefts, folds at shoulder, flank and thigh. Added: antlers with coronet, brow, bez and trez tine and a crown of four, three rows of mane locks round the neck, pale rump. Antlers mirrored, body not."),\
           tags("stag", ["deer", "red deer", "hart", "buck", "antlers"], "ground", {"Fur": {"material": "furred_body"}, "Horn": {"material": "horn"}, "Eyes": {"material": "furred_body"}, "Antler": {"material": "antler"}}, setting=["forest"]), \
           finish([L("Fur", [grp("stag", coat+hd["coat"]+fur)], .8), L("Horn", horn, .45), L("Eyes", hd["eyes"], .15), L("Antler", hd["horn"], .6)])


# ---------------------------------------------------------------- howling wolf
def wolf_howling():
    C, D, CR, G, HN, Y0 = "#8d8b86", "#4d4d50", "#d6cfbf", "#a5a29a", "#2b2724", .30
    m = dict(mirror="x"); ax = [(0, .23, -.25), (0, .40, -.15), (0, .57, -.02), (0, .70, .05)]
    body = [spl("torso", [(*p, r) for p, r in zip(ax, (.160, .158, .158, .135))], C), spl("spine", [(0, .30, -.36, .06), (0, .50, -.255, .07), (0, .70, -.10, .075)], D, .04), ball("chest", [0, .52, .07], [.23, .34, .21], CR, blend=.03), spl("neck", [(0, .68, .03, .130), (0, .84, .065, .118), (.005, .97, .075, .100)], C, .04),
            muscle("shoulder", (.075, .66, -.02), (.105, .44, .07), .105, .17, C, .035, **m)]
    legs, horn = [], []
    for sg, dz in ((1, .03), (-1, -.015)):
        legs += [spl(f"foreleg{sg}", [(sg*.100, .47, .05, .066), (sg*.098, .33, .085+dz*.5, .049), (sg*.090, .19, .105+dz, .036), (sg*.085, .07, .115+dz, .032)], C, .025), ball(f"wrist{sg}", [sg*.089, .17, .112+dz], [.080, .100, .080], C, blend=.02),
                 muscle(f"haunch{sg}", (sg*.090, .29, -.29), (sg*.155, .25, -.01), .135, .27, C, .035, long=1.35), spl(f"shank{sg}", [(sg*.155, .22, .00, .058), (sg*.150, .12, -.09, .042), (sg*.140, .055, -.20, .032)], C, .025), spl(f"hindfoot{sg}", [(sg*.140, .045, -.215, .034), (sg*.155, .036, -.08, .031), (sg*.165, .036, .02, .032)], C, .02)]
        for n, f, w in (("fore", (sg*.085, 0, .150+dz), .108), ("hind", (sg*.168, 0, .055), .100)): a, b = paw_(f"{n}{sg}", f, dict(w=w, l=.145, h=.062, toes=4, claw=.018, turn=5, horn=HN), G); legs += a; horn += b
    tail = [spl("tail", [(.02, .13, -.37, .045), (.16, .065, -.43, .062), (.30, .055, -.33, .076), (.36, .050, -.16, .066)], C, .03), spl("tail_tip", [(.36, .050, -.17, .064), (.355, .050, -.06, .048), (.325, .045, .04, .012)], D, .012)]
    h = Head(C); at, ro, ln = (.005, .985, .055), (-54, 14, 0), .36
    h.mass(ball("cranium", [0, .02, .22], [.50, .44, .52], C), ball("cheek", [.140, -.08, .20], [.28, .36, .38], G, blend=.06, **m), spl("muzzle", [(0, .035, .42, .125), (0, .000, .68, .098), (0, -.010, .90, .078)], C, .06), spl("brow", [(.04, .165, .36, .05), (.11, .165, .33, .05), (.17, .115, .27, .045)], C, .04, **m),
           spl("lips", [(.075, -.055, .46, .055), (.055, -.055, .70, .050), (.03, -.055, .88, .045)], CR, .03, **m), spl("jaw", [(0, -.20, .24, .125), (0, -.285, .50, .070), (0, -.345, .72, .052)], CR, .04))
    h.coat.append(grp("gape", [spl("gape", [(0, -.155, .46, .055), (0, -.185, .70, .080), (0, -.215, .98, .12)], "#5e1f1b"), box("wide", [0, -.20, .78], [.6, .075, .60], "#5e1f1b", rotate=[7, 0, 0], round=.5, blend=.03)], mode="sub", blend=.012)); h.F = Hide(h.coat)
    h.coat += [spl("tongue", [(0, -.225, .42, .045), (0, -.262, .58, .042), (0, -.290, .70, .026)], "#b0584e", .01), ball("nose", [0, .015, .965], [.125, .100, .095], "#1b1716", blend=.008), ball("nostril", [.034, .012, 1.005], [.034, .028, .04], "#050404", mode="sub", **m)]
    h.bone += fangs([(.046, -.085, .84, 1), (.060, -.08, .66, .7)], .095, .024)+fangs([(.032, -.305, .73, .9)], .075, .018, down=False)
    h.eye((.135, .10, .38), 42, .060, .036, 24, iris="#c98f2c", el=14, brow=.8, pupil=(.42, .42), iris_r=1.1); h.ear((.150, .170, .08), (-48, 18, -24), .36, .20, inner="#6b5a4e")
    hF = h.F; h.coat += [lock(f"cheek_fur{i}", hF, side(), [(z, y), (z-.09, y-.03), (z-.19, y-.07), (z-.27, y-.12)], .075, q, .2, .02, .01, **m) for i, (z, y, q) in enumerate(((.28, .02, G), (.30, -.10, CR), (.24, -.20, G)))]+[spl("bridge_dark", [(0, .135, .38, .035), (0, .103, .60, .026), (0, .078, .80, .020)], D, .01)]
    hd = h.place(at, ro, ln, .03); coat = [*body, *legs, *tail]; F = Hide(coat+hd["coat"]); fur = []; T = (G, C, D)
    nk = wrap([(0, .52, -.03), (0, .68, .03), (0, .84, .065), (.005, .95, .075)], up=(0, .3, -1))
    ring_ = lambda a, b, m: [a+(b-a)*i/(m-1) for i in range(m)]; tones = lambda a, i: (CR, shade(CR, .88))[i % 2] if abs(180-a) < 52 else (G, C)[i % 2] if abs(180-a) < 112 else (D, shade(D, 1.2))[i % 2]     # light in front, dark behind
    fur += rows("ruff", F, nk, [(.97, ring_(24, 336, 10), -.32, 0), (.74, ring_(8, 338, 12), -.34, 0), (.48, ring_(50, 310, 11), -.36, 0)], .036, tones, .44, .016)
    tw = wrap([(0, .16, -.29), *ax[:3]], up=(0, .3, -1))
    fur += hairs("back", F, tw, [(.86, 30), (.76, 62), (.62, 34), (.52, 66), (.38, 40)], -.16, 10, .0110, shade(D, .86), **m)
    for sg in (1, -1): fur += hairs(f"haunch{sg}", F, side(sg), [(-.08, .35), (-.13, .28), (-.09, .21)], -.10, -.045, .0110, shade(C, .86))
    fur += [spl(f"tail_fur{i}", [(x, y, z, .030), (x+.03, y+.02, z+.09, .034), (x+.02, y+.005, z+.18, .010)], (D, G)[i % 2], .006) for i, (x, y, z) in enumerate(((.20, .10, -.42), (.33, .09, -.32), (.38, .05, -.24)))]
    lift = lambda n, k: [grp(n, k, at=[0, Y0, 0])]
    rock = [boulder("Rock", (.05, 0, -.10), (1.06, .60, 1.08), "#7e7d78", 17, 3, top=Y0+.004, c2="#8d8b84"), boulder("Step", (.32, 0, .36), (.46, .28, .40), "#73726e", 11, 8, c2="#807e78"), boulder("Chock", (-.38, 0, .28), (.36, .22, .36), "#86847d", 10, 5)]
    return ("Mass: a sitting wolf: trunk sloping up from folded haunches, straight forelegs with one a little ahead, thick neck, head thrown back, all blended masses on real joints, on a boulder cut by tilted planes. Head in its own frame: cheeks, brow, long muzzle. "
            "Cut: open howling jaws, nostrils, eye sockets, ear cups, facets of the rock. Added: teeth, tongue, claws, three rows of ruff locks from pale throat to dark back, tufts on back, haunch and the bushy tail that lies round the side."),\
           tags("wolf", ["grey wolf", "howling wolf", "fenrir", "wild dog", "warg"], "ground", {"Fur": {"material": "furred_body"}, "Horn": {"material": "horn"}, "Eyes": {"material": "furred_body"}, "Bone": {"material": "bone"}, "Stone": {"material": "stone"}}, setting=["forest", "mountain"]), \
           finish([L("Fur", lift("wolf", coat+hd["coat"]+fur), .85), L("Horn", lift("claws", horn), .45), L("Eyes", lift("eyes", hd["eyes"]), .15), L("Bone", lift("teeth", hd["bone"]), .4), L("Stone", rock, .9)])


NA, P = "native_american/props/animals", "props/animals"
TYPES = {"bison_standing": NA, "horse_painted": NA, "bear_salmon": "first_nations/"+P, "tiger_sitting": "korean/"+P, "stag_antlered": "celtic/"+P, "wolf_howling": "norse/"+P}
def clean(x):
    if isinstance(x, dict): return {k: clean(v) for k, v in x.items() if v is not None}
    return [clean(v) for v in x] if isinstance(x, (list, tuple)) else x
if __name__ == "__main__":
    memo = ROOT / "_scratch/he22/numbers.json"; memo.parent.mkdir(parents=True, exist_ok=True); nums = json.load(open(memo)) if memo.exists() else {}
    for t in sys.argv[1:] or TYPES:
        about, tg, layers = globals()[t]()
        spec = clean({"about": about, "tags": tg, "layers": layers})
        if t not in TYPES: spec.pop("tags"); json.dump(spec, open(ROOT / f"_scratch/he22/{t}.json", "w"), default=float); continue
        d = ROOT / TYPES[t] / t / "candidates"; d.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        json.dump(spec, open(d / f"{nums[t]}.json", "w"), indent=1, default=float); json.dump(nums, open(memo, "w"))
