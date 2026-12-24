"""Everyday small creatures: mouse, rat, hamster, guinea pig, squirrel (one rodent body), bat, spider, bee, butterfly, ladybird."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from animal_kit import *
from ev_04 import S, B, M, DARK, eyes, cut
from ev_06 import make

PINK, NOSE = "#eba7a0", "#d4707a"
def bigeyes(coat, centre, az, el, r, mirror="x"):
    """White eye with a dark pupil and a glint: for dark heads."""
    P, N = Hide(coat).hits([look(centre, az, el)(0, 0)]); p, n = P[0], N[0]; q = p-n*r*.35; k = {"mirror": mirror} if mirror else {}
    return [ball("white", R(q), [round(2*r, 4)]*3, "#f6f5ee", **k), ball("pupil", R(q+n*r*.58), [round(1.16*r, 4)]*3, DARK, **k), ball("glint", R(q+n*r*1.1+A([0, r*.22, 0])), [round(.36*r, 4)]*3, "#ffffff", **k)]

def rodent(is_, aka, about, dim, c, barrel, head, snout, ear, tail=None, arms=(), legs=(), muzzle=None, belly=None, more=(), skin=(), patch_=(), extra=(), nose=NOSE, eye=(36, 8, .18), setting="garden"):
    """barrel: (y, z, r). head: (y, z, r). snout: (length beyond the head, tip radius). ear: (x, y, z, size, inner colour). tail: (x, y, z, r) in skin. arms, legs: coat shapes."""
    core = [S("barrel", [(0, y, z, r) for y, z, r in barrel], c, 0)]
    hy, hz, hr = head; l, tr = snout
    face_ = [B("head", (0, hy, hz), 2*hr, c, hr*.45), S("snout", [(0, hy-hr*.12, hz+hr*.4, hr*.66), (0, hy-hr*.26, hz+hr+l, tr)], c, hr*.3)]
    tip = hz+hr+l+tr
    ex, ey, ez, es, inner = ear
    ears = [grp("ear", [ball("shell", [0, 0, 0], [es, es, es*.34], c), ball("cup", [0, 0, es*.17], [es*.68, es*.68, es*.22], inner, mode="sub", blend=es*.05)], at=[ex, ey, ez], rotate=[0, 22, -18], blend=.02, **M)]
    coat = core+face_+list(arms)+list(legs)+ears
    paint = []
    if muzzle: paint.append(patches("muzzle", face_, [patch("m", (0, hy-hr*.55, hz+hr*.8), (hr*1.9, hr*1.2, hr*1.6))], muzzle, .005))
    if belly: paint.append(patches("belly", core, [B("b", belly[0], belly[1], belly[2], 0)], belly[2], .006))
    for i, (col, sp) in enumerate(patch_): paint.append(patches(f"coat{i}", core+face_[:1], [B(f"p{k}", at, d, col, 0) for k, (at, d) in enumerate(sp)], col, .007+i*.003, blend=0))
    nose_ = [B("nose", (0, hy-hr*.22, tip-.012), (min(tr, .065)*1.3, min(tr, .065), min(tr, .065)*.9), nose, .004),
             cut("mouth", face_, front, [(-hr*.26, hy-hr*.56), (-hr*.12, hy-hr*.66), (0, hy-hr*.52), (hr*.12, hy-hr*.66), (hr*.26, hy-hr*.56)], .010, "#4a2a24", None)]
    skin_ = list(skin)+([S("tail", tail, PINK, .01)] if tail else [])
    E = eyes(coat, (0, hy, hz), eye[0], eye[1], hr*eye[2], .32)
    k = make(is_, aka, about, dim, coat+paint+list(more)+nose_, E, core, mat="fur", name="Fur", extra=[*([("Skin", "skin", skin_, .6)] if skin_ else []), *extra], setting=setting, thick=.03)
    return k

def sit_legs(c, x=.17, y=.17, z=.0, r=.15, foot=PINK):
    """Haunches and long hind feet of a sitting rodent. -> coat, skin"""
    return [B("haunch", (x, y, z-.05), (r*1.5, r*2, r*2.1), c, .05, **M)], [S("foot", [(x+.02, .045, z, .048), (x+.04, .034, z+.22, .036)], foot, .006, **M)]
def hands(c, x, y, z, sx=.13, sy=.46, sz=.06):
    return [S("arm", [(sx, sy, sz, .070), (x+.02, y, z-.03, .042)], c, .03, **M)], [B("hand", (x, y-.01, z), (.075, .065, .08), PINK, .006, **M)]

def mouse():
    c, w = "#9c9ca4", "#dcdbdb"
    leg, feet = sit_legs(c, .16, .18, .02, .14); arm, hd = hands(c, .065, .42, .27, .12, .47, .08)
    return rodent("mouse", ["mice"], "Sitting grey mouse: very big round ears pink inside, pointed pink nose, little pink hands and feet, long pink tail curled beside it.",
                  .13, c, [(.24, -.05, .22), (.42, .0, .18), (.56, .05, .12)], (.70, .10, .17), (.09, .040), (.19, .92, .05, .34, PINK), arms=arm, legs=leg, skin=feet+hd,
                  tail=[(0, .12, -.24, .040), (.12, .04, -.42, .034), (.38, .034, -.34, .030), (.46, .030, -.05, .026), (.40, .026, .18, .020)], belly=((0, .36, .18), (.28, .46, .22), w))
def rat():
    c, w = "#8b6a4e", "#d9c6a8"
    legs = [B("shoulder", (.13, .20, .20), (.15, .22, .18), c, .04, **M), B("haunch", (.17, .20, -.24), (.20, .30, .30), c, .04, **M)]
    feet = [S("ffoot", [(.15, .045, .24, .046), (.16, .034, .38, .032)], PINK, .006, **M), S("hfoot", [(.21, .045, -.24, .048), (.23, .034, -.06, .034)], PINK, .006, **M),
            S("fleg", [(.14, .17, .22, .048), (.15, .05, .24, .040)], PINK, .01, **M)]
    return rodent("rat", ["pet rat"], "Brown rat on all fours: long body, long pointed snout, round ears, pink paws and a long thick tail curled close round its side.",
                  .35, c, [(.26, .20, .14), (.29, -.04, .21), (.26, -.28, .19)], (.33, .40, .14), (.11, .052), (.12, .48, .34, .17, PINK), legs=legs, skin=feet,
                  tail=[(0, .20, -.42, .058), (.14, .06, -.58, .048), (.40, .045, -.42, .040), (.44, .040, -.08, .032), (.38, .032, .18, .022)], belly=((0, .10, .0), (.34, .22, .70), w), eye=(48, 16, .18))
def hamster():
    c, w = "#e3a44e", "#fbf3e2"
    leg, feet = sit_legs(c, .20, .18, .02, .16); arm, hd = hands(c, .075, .42, .34, .19, .46, .12)
    seed = [B("seed", (0, .43, .375), (.095, .15, .075), "#6b4a24", .0), B("stripe", (0, .43, .41), (.028, .13, .02), "#e8d8a8", .0)]
    cheeks = [B("cheek", (.11, .60, .15), (.24, .21, .24), c, .07, **M), B("pad", (.050, .60, .28), (.12, .10, .10), w, .012, **M)]
    return rodent("hamster", ["hammy"], "Golden hamster sitting up with a seed in its paws: round body, big head with white cheeks and belly, small round ears, stubby tail.",
                  .12, c, [(.28, -.04, .28), (.48, .0, .23)], (.68, .06, .23), (.015, .055), (.18, .90, .02, .15, PINK), arms=arm, legs=leg, skin=feet+hd, more=cheeks,
                  tail=[(0, .12, -.30, .045), (0, .11, -.39, .030)], muzzle=None, belly=((0, .34, .22), (.34, .48, .28), w), extra=[("Seed", "plant", seed, .7)], eye=(34, 14, .16), setting="home")
def guinea_pig():
    w, g, k = "#f5efe2", "#cd7a2e", "#2e2623"
    feet = [S("ffoot", [(.15, .05, .24, .055), (.16, .040, .36, .040)], PINK, .008, **M), S("hfoot", [(.19, .05, -.26, .060), (.21, .040, -.12, .042)], PINK, .008, **M)]
    short = [B("leg", (.15, .12, .20), (.14, .17, .15), w, .03, **M), B("hleg", (.18, .13, -.24), (.17, .20, .22), w, .03, **M)]
    return rodent("guinea_pig", ["guinea pig", "cavy", "cuy"], "Guinea pig crouching like a loaf: blunt nose, small drooping ears, tiny pink feet, no tail, white coat with ginger and black patches.",
                  .25, w, [(.31, .14, .23), (.33, -.08, .28), (.29, -.30, .23)], (.39, .34, .21), (-.05, .13), (.22, .50, .28, .17, PINK), legs=short, skin=feet,
                  patch_=((g, (((.20, .58, .36), .30), ((-.22, .55, .40), .26), ((-.20, .46, -.20), .44))), (k, (((.24, .46, -.30), .40), ((-.05, .62, -.02), .24)))), eye=(52, 12, .16), setting="home")
def squirrel():
    c, w, c2 = "#c25f24", "#f6e4c4", "#a94c18"
    leg, feet = sit_legs(c, .15, .19, .02, .15, c); arm, hd = hands(c, .065, .46, .28, .12, .51, .08)
    hd = [B("hand", (.065, .45, .28), (.075, .065, .08), c2, .006, **M)]
    bush = [S("tail", [(0, .14, -.20, .07), (0, .20, -.44, .14), (0, .50, -.55, .19), (0, .83, -.48, .18), (0, 1.00, -.30, .12), (0, .98, -.14, .05)], c, .03)]
    tuft = [S("tuft", [(.13, .94, .04, .035), (.18, 1.09, .01, .010)], c2, .01, **M)]
    acorn = [B("nut", (0, .43, .315), (.12, .14, .12), "#a9722f", 0), B("cap", (0, .50, .315), (.14, .075, .14), "#5e3d1c", .006), S("stem", [(0, .52, .315, .014), (0, .575, .32, .012)], "#5e3d1c", .004)]
    return rodent("squirrel", ["chipmunk"], "Red squirrel sitting up with an acorn: great bushy tail curving over its back, tufted ears, cream belly.",
                  .25, c, [(.25, -.04, .20), (.45, .01, .17), (.58, .05, .12)], (.74, .10, .17), (.05, .045), (.12, .90, .07, .16, "#e8a085"), arms=arm, legs=leg+feet+hd+bush+tuft,
                  muzzle=w, belly=((0, .38, .17), (.26, .50, .20), w), extra=[("Acorn", "plant", acorn, .7)], nose="#7a3a30", eye=(40, 10, .20), setting="forest")

def bat():
    c, c2, wg, bone = "#6e4a34", "#c49a6c", "#4a3440", "#76505a"
    core = [S("barrel", [(0, .50, 0, .15), (0, .64, .0, .17)], c, 0)]
    head = [B("head", (0, .90, .03), (.38, .34, .34), c, .06), S("snout", [(0, .86, .14, .09), (0, .83, .26, .050)], c2, .03)]
    ear = [S("ear", [(.11, .99, .01, .085), (.19, 1.14, .0, .058), (.24, 1.26, -.01, .012)], c, .02, **M), S("inner", [(.125, 1.02, .065, .040), (.185, 1.13, .043, .034), (.22, 1.21, .012, .010)], PINK, .006, **M)]
    feet = [S("foot", [(.08, .44, .02, .045), (.085, .34, .03, .038)], c, .01, **M), S("toe", [(.085, .345, .03, .030), (.085, .325, .10, .024)], c, .006, **M)]
    fur = patches("ruff", core, [patch("b", (0, .62, .16), (.24, .30, .20))], c2, .006)
    membrane = grp("membrane", [box("web", [.55, .60, -.02], [.92, .44, .045], wg), *[cyl(f"scallop{i}", [x, .33, -.02], r, .2, wg, axis="z", mode="sub") for i, (x, r) in enumerate(((.29, .17), (.60, .16), (.90, .165)))],
                                cyl("shoulder", [.13, .96, -.02], .20, .2, wg, axis="z", mode="sub"), cyl("tip", [1.05, .93, -.02], .27, .2, wg, axis="z", mode="sub")], **M)
    bones = [S("arm", [(.13, .68, -.01, .045), (.35, .75, -.02, .040), (.56, .82, -.02, .038)], bone, .01, **M), S("f1", [(.56, .82, -.02, .030), (.76, .73, -.02, .026), (1.00, .58, -.02, .018)], bone, .006, **M),
             S("f2", [(.56, .82, -.02, .028), (.70, .62, -.02, .024), (.75, .41, -.02, .018)], bone, .006, **M), S("f3", [(.56, .82, -.02, .028), (.47, .62, -.02, .024), (.45, .41, -.02, .018)], bone, .006, **M),
             S("claw", [(.56, .82, -.02, .030), (.57, .90, -.01, .018)], bone, .006, **M)]
    stand_ = [cyl("base", [0, .04, -.02], .30, .08, "#8a5c34", round=.3), cyl("post", [0, .21, -.05], .05, .32, "#6e4626"), cyl("perch", [0, .34, .02], .045, .34, "#8a5c34", axis="x", round=.3), S("link", [(0, .34, -.05, .05), (0, .34, .02, .045)], "#6e4626", .01)]
    nose = [B("nose", (0, .852, .305), (.055, .040, .038), "#3a241c", .004), cut("smile", head, front, [(-.055, .805), (-.028, .785), (0, .795), (.028, .785), (.055, .805)], .011, "#3a1c18", None)]
    E = eyes(head, (0, .92, .06), 27, 4, .042, .30)
    return make("bat", ["fruit bat", "flying fox"], "Friendly fruit bat on a little stand: wings spread with scalloped edges and finger bones, big ears, fox-like face, pale ruff.",
                .32, core+head+ear+feet+[fur]+nose, E, core, mat="fur", name="Fur", extra=[("Skin", "skin", [membrane, *bones], .6), ("Wood", "wood", stand_, .8)], setting="forest", thick=.03)

def spider():
    k, br, br2 = "#3a3038", "#9a6238", "#c98f52"
    body_ = [B("abdomen", (0, .42, -.24), (.54, .46, .60), k, 0), B("front", (0, .34, .17), (.44, .38, .40), k, .05)]
    legs, bands = [], []
    for i, (z0, kx, kz, fx, fz) in enumerate(((.26, .46, .48, .62, .76), (.17, .56, .25, .80, .34), (.06, .56, -.02, .82, -.14), (-.04, .48, -.30, .66, -.62))):
        legs.append(S(f"leg{i}", [(.15, .32, z0, .065), (kx, .52, kz, .058), (fx, .045, fz, .045)], k, .015, **M))
        bands.append(B(f"knee{i}", (kx, .52, kz), .135, br, .006, **M)); bands.append(B(f"paw{i}", (fx, .05, fz), .11, br2, .006, **M))
    mark_ = patches("mark", body_[:1], [B("a", (0, .66, -.16), (.22, .2, .20), br, 0), B("b", (0, .64, -.40), (.16, .2, .14), br, 0)], br, .006, blend=0)
    E = bigeyes(body_[1:], (0, .38, .17), 22, 12, .085)+bigeyes(body_[1:], (0, .38, .17), 30, 46, .036)
    smile = cut("smile", body_[1:], front, [(-.085, .28), (-.045, .245), (0, .235), (.045, .245), (.085, .28)], .015, "#f08a86", None)
    return make("spider", ["tarantula"], "Plush spider: fuzzy round body with a brown mark, eight thick bent legs with brown knees and paws, big friendly eyes and a smile.",
                .32, body_+legs+bands+[mark_, smile], E, mat="felt", name="Felt", setting="home")
def bee():
    y, k, wc = "#ffc61c", "#2a2420", "#dcecf6"
    body_ = [B("body", (0, .44, -.14), (.54, .50, .70), y, 0)]
    head = [B("head", (0, .50, .30), (.42, .40, .38), y, .03)]
    stripes = patches("stripes", body_, [B("s1", (0, .44, -.08), (.9, .9, .13), k, 0), B("s2", (0, .44, -.31), (.9, .9, .13), k, 0)], k, .006, blend=0)
    cap = patches("cap", head, [patch("c", (0, .70, .24), (.40, .22, .34))], k, .006)
    sting = [S("sting", [(0, .43, -.47, .055), (0, .42, -.58, .012)], k, .006)]
    ant = [S("ant", [(.08, .66, .36, .024), (.13, .82, .44, .020), (.18, .86, .50, .018)], k, .006, **M), B("knob", (.185, .862, .505), .075, k, .006, **M)]
    legs = [S(f"leg{i}", [(.13, .32, z, .045), (.24, .20, z+dz*.5, .040), (.27, .040, z+dz, .038)], k, .01, **M) for i, (z, dz) in enumerate(((.10, .10), (-.10, .0), (-.28, -.10)))]
    wings = [grp("wing", [B("blade", (0, 0, 0), (.50, .045, .30), wc, 0)], at=[.30, .76, -.08], rotate=[0, 28, 24], **M),
             grp("wing2", [B("blade", (0, 0, 0), (.34, .042, .22), wc, 0)], at=[.24, .69, -.27], rotate=[0, 42, 14], **M)]
    cheeks = patches("cheek", head, [patch("l", (.13, .43, .46), (.09, .07, .08)), patch("r", (-.13, .43, .46), (.09, .07, .08))], "#f2907a", .004, blend=0)
    smile = cut("smile", head, front, [(-.075, .44), (-.04, .40), (0, .39), (.04, .40), (.075, .44)], .013, "#5a1a10", None)
    E = eyes(head, (0, .52, .30), 24, 8, .058, .35)
    return make("bee", ["bumblebee"], "Plush bumblebee: round yellow body with black stripes, smiling face with rosy cheeks, two antennae, four pale wings, little legs and a stinger.",
                .2, body_+head+[stripes, cap, cheeks, smile]+sting+ant+legs, E, mat="felt", name="Felt", extra=[("Silk", "silk", wings, .4)], setting="garden")
def butterfly():
    o, k, w = "#f7841a", "#221a18", "#fbf7ea"; y = .14
    def wing(n, at, lx, lz, yaw, roll):
        rim = grp(n, [ball("edge", [0, 0, 0], [lx, .046, lz], k), ball("field", [-lx*.035, 0, 0], [lx*.83, .062, lz*.80], o)]
                  +[spl(f"vein{i}", [(-lx*.44, .030, 0, .010), (-lx*.10, .032, dz*lz*.14, .010), (lx*.34, .024, dz*lz*.32, .010)], k, 0) for i, dz in enumerate((-1, 0, 1))]
                  +[ball(f"dot{i}", [round(lx*.43*math.cos(math.radians(a)), 4), .016, round(lz*.43*math.sin(math.radians(a)), 4)], [.030]*3, w) for i, a in enumerate((-62, -34, -8, 18, 46))], at=at, rotate=[0, yaw, roll], mirror="x")
        return rim
    wings = [wing("fore", [.33, y+.015, .13], .66, .36, -28, 7), wing("hind", [.24, y, -.19], .48, .38, 32, 5)]
    body_ = [S("body", [(0, y, -.32, .028), (0, y, -.10, .046), (0, y+.005, .14, .052)], k, 0), B("head", (0, y+.015, .23), .13, k, .02)]
    ant = [S("ant", [(.03, y+.06, .28, .016), (.10, y+.10, .42, .014), (.17, y+.11, .50, .014)], k, .004, **M), B("knob", (.175, y+.11, .505), .050, k, .004, **M)]
    E = bigeyes(body_, (0, y+.015, .24), 32, 40, .034)
    base = [cyl("base", [0, .042, -.04], .20, .084, "#9a968c", round=.3)]
    return make("butterfly", ["monarch butterfly"], "Monarch butterfly resting with wings spread on a flat stone: orange wings with black veins, black edges with white dots, two knobbed antennae.",
                .13, body_+ant+wings, E, mat="enamel", name="Enamel", extra=[("Stone", "stone", base, .9)], setting="garden", thick=.02)
def bug():
    r, k = "#e32b1f", "#1f1a19"
    shell = [grp("shell", [ball("dome", [0, .22, -.08], [.80, .66, .92], r), box("cut", [0, -.17, -.08], [1, .66, 1.1], r, mode="sub")])]
    dome_ = [ball("dome", [0, .22, -.08], [.80, .66, .92], r)]
    dots_ = patches("dots", dome_, [B(f"d{i}{s}", (s*x, yy, z), d, k, 0) for i, (x, yy, z, d) in enumerate(((.17, .53, .08, .19), (.33, .37, -.14, .18), (.17, .48, -.38, .16))) for s in (1, -1)], k, .007, blend=0)
    under = [B("under", (0, .18, -.05), (.66, .16, .80), k, 0), B("head", (0, .29, .39), (.42, .32, .28), k, .02)]
    seam = cut("seam", dome_, over, [(0, -.52), (0, -.30), (0, -.05), (0, .20), (0, .33)], .012, k, None)
    legs = [S(f"leg{i}", [(.24, .20, z, .048), (.44, .18, z+dz*.5, .042), (.50, .035, z+dz, .038)], k, .01, **M) for i, (z, dz) in enumerate(((.22, .12), (-.04, .0), (-.28, -.12)))]
    ant = [S("ant", [(.09, .40, .46, .022), (.15, .56, .52, .018), (.21, .59, .57, .018)], k, .006, **M), B("knob", (.215, .592, .575), .070, k, .006, **M)]
    E = bigeyes(under[1:], (0, .31, .39), 27, 16, .072)
    smile = cut("smile", under[1:], front, [(-.065, .25), (-.035, .22), (0, .21), (.035, .22), (.065, .25)], .013, "#f07c76", None)
    return make("ladybird", ["insect", "beetle", "ladybug", "bug"], "Toy ladybird: round red shell with black spots and a middle seam, black head with big friendly eyes and a smile, antennae, six short legs.",
                .25, shell+under+legs+ant+[dots_, seam, smile], E, mat="enamel", name="Enamel", setting="garden")

TYPES = {f.__name__: f for f in (mouse, rat, hamster, guinea_pig, squirrel, bat, spider, bee, butterfly, bug)}
if __name__ == "__main__": write(TYPES, sys.argv[1:])
