"""Everyday animals, zoo: elephant, giraffe, hippo, rhino, gorilla, monkey, kangaroo, crocodile, snake, dinosaur."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from animal_kit import *
from ev_03 import sample, dots

M = dict(mirror="x")
DARK, IV = "#15100e", "#efe6cc"
def S(n, pts, c, b=.03, **k): return spl(n, pts, c, b, **k)
def B(n, at, d, c, b=.03, **k): return ball(n, R(at), R(d if isinstance(d, (list, tuple)) else [d]*3), c, blend=b, **k)
def eyes(coat, centre, az, el, r, sink=.40, c=DARK, mirror="x"):
    """Button eyes with a glint, sunk where the ray from (az, el) meets the skin round `centre`."""
    P, N = Hide(coat).hits([look(centre, az, el)(0, 0)]); p, n = P[0], N[0]; q = p-n*r*sink
    g = q+n*r*.93+A([0, r*.34, 0])
    k = {"mirror": mirror} if mirror else {}
    return [ball("eye", R(q), [round(2*r, 4)]*3, c, **k), ball("glint", R(g), [round(r*.5, 4)]*3, "#f4f4ee", **k)]
def cut(n, coat, v, pts, w, c, mirror="x", deep=None): return groove(n, Hide(coat), v, pts, w, c, deep, **({"mirror": mirror} if mirror else {}))
def ground(res):
    about, tg, layers = res; lo = min(bounds(l["shapes"])[0][1] for l in layers)
    for l in layers: l["shapes"][0]["at"][1] = round(float(l["shapes"][0]["at"][1]-lo), 4)
    return about, tg, layers
def beast(is_, aka, about, core, coat, E=(), horn=(), bone=(), meat="meat", setting=("forest",), **k):
    return ground(animal(is_, aka, about, meat, core, coat, dict(coat=[], eyes=list(E), horn=[], bone=list(bone)), horn, setting=setting, **k))
def pillar(n, x, z, top, r, c, nail, foot=1.08, toes=3, b=.10):
    """Column leg: thigh into the body, a flat round foot, `toes` nails on its front."""
    coat = [S(n, [(x*.85, top, z, r*1.35), (x, top*.55, z, r*1.05), (x, top*.25, z, r*.9), (x, r*.55, z, r)], c, b),
            cyl(n+"_foot", R((x, r*.4, z)), r*foot, r*.8, c, round=.3, blend=r*.3)]
    horn = [B(f"{n}_nail{i}", (x+r*foot*math.sin(a), r*.26, z+r*foot*math.cos(a)*.97), (r*.46, r*.50, r*.30), nail, 0, rotate=[0, round(math.degrees(a), 1), 0]) for i, a in enumerate(math.radians(q) for q in (-42, 0, 42)[:toes])]
    return coat, horn
def four(x, zf, zh, top, r, c, nail, **k):
    coat, horn = [], []
    for n, sx, z in (("fl", 1, zf), ("fr", -1, zf), ("hl", 1, zh), ("hr", -1, zh)):
        a, h = pillar(n, sx*x, z, top, r, c, nail, **k); coat += a; horn += h
    return coat, horn

def elephant():
    c, d, pk = "#8d8f97", "#6f7078", "#c39a9e"
    core = [S("barrel", [(0, 1.95, .75, .70), (0, 1.95, .05, .86), (0, 2.02, -.75, .80), (0, 1.90, -1.15, .55)], c, 0)]
    legs, nails = four(.50, .66, -.80, 1.7, .29, c, "#e9e0c8")
    head = [B("skull", (0, 2.35, 1.50), (1.10, 1.22, 1.00), c, .22), B("dome", (.22, 2.80, 1.55), (.55, .45, .55), c, .14, **M), B("cheek", (.30, 2.02, 1.72), (.50, .66, .55), c, .14, **M),
            S("trunk", [(0, 2.25, 1.80, .36), (0, 1.75, 2.12, .26), (0, 1.15, 2.22, .19), (0, .62, 2.22, .15), (0, .36, 2.34, .12), (0, .40, 2.54, .10), (0, .54, 2.60, .085)], c, .12)]
    coat = core+legs+head
    ears = [grp("ear", [B("flap", (0, 0, 0), (1.15, 1.42, .16), c, 0), B("lobe", (.10, -.55, 0), (.62, .72, .13), c, .15), B("inner", (.06, -.03, .075), (.84, 1.10, .09), pk, .02)], at=[.90, 2.30, 1.22], rotate=[0, 24, 6], **M)]
    wr = [cut(f"wr{i}", coat, front, [(-.14, y), (0, y-.02), (.14, y)], .016, d, None) for i, y in enumerate((1.45, 1.22, .99))]
    nose = [B("tip_hole", (.035, .585, 2.63), (.05, .04, .06), DARK, .005, mode="sub", **M)]
    tusk = [S("tusk", [(.27, 2.02, 1.90, .085), (.37, 1.55, 2.28, .072), (.40, 1.36, 2.55, .052), (.39, 1.44, 2.74, .028)], IV, .01, **M)]
    tl = tail([(0, 2.25, -1.60, .09), (0, 1.75, -1.82, .065), (0, 1.15, -1.84, .05)], c, (.30, .09, "#4a4648"))
    E = eyes(coat, (0, 2.36, 1.45), 47, 3, .075)
    return beast("elephant", ["baby elephant"], "Standing grey elephant: trunk hanging with a curl at the tip, big fan ears pink inside, two ivory tusks, pillar legs with toenails, thin tail with tuft.",
                 core, coat+ears+wr+nose+tl, E, nails, coat_material="skin", coat_name="Skin", thick=.09, extra=[("Ivory", "ivory", tusk, .4)])

def giraffe():
    c, br, H = "#ecc77a", "#8c4f22", "#4a3526"
    b = body(H=2.55, L=1.75, belly=.60, r=.37, t=.115, c=c, hoof=dict(r=.11, h=.13, horn=H, cloven=True), step=.20, chest=1.05, rump=.9, wide=.66)
    neck = [S("neck", [(0, 2.20, .50, .33), (0, 2.90, .88, .21), (0, 3.65, 1.14, .16), (0, 4.30, 1.36, .135)], c, .14)]
    head = [B("skull", (0, 4.40, 1.43), (.36, .36, .42), c, .08), S("muzzle", [(0, 4.40, 1.50, .16), (0, 4.24, 1.82, .11), (0, 4.19, 1.98, .10)], c, .06), B("lips", (0, 4.155, 2.02), (.22, .17, .17), "#d9b08a", .03)]
    knob = [S("ossicone", [(.09, 4.52, 1.38, .048), (.11, 4.78, 1.33, .040)], c, .02, **M), B("knob", (.112, 4.79, 1.328), .115, H, .01, **M)]
    ear = [grp("ear", [S("flap", [(0, 0, 0, .05), (.13, .02, 0, .085), (.30, .05, 0, .02)], c, 0), S("in", [(.08, .02, .065, .03), (.20, .03, .07, .045), (.27, .045, .045, .012)], "#c58d76", .01)], at=[.15, 4.46, 1.33], rotate=[0, 15, 10], **M)]
    mane = [S("mane", [(0, 2.85, .55, .06), (0, 3.45, .91, .065), (0, 4.10, 1.135, .055), (0, 4.50, 1.22, .03)], "#7a4520", .02)]
    coat = b.coat+neck+head
    nose = [B("nostril", (.055, 4.215, 2.085), (.04, .03, .05), "#3a2419", .004, mode="sub", **M)]
    mouth = [cut("mouth", coat, side(), [(2.10, 4.13), (1.98, 4.11), (1.86, 4.13)], .014, "#6b4030")]
    under = b.core+neck+[x for x in b.coat if x["name"].startswith(("fl_", "fr_", "hl_", "hr_"))]
    body_pts = sample(b.core, 36, [(0, 1.95, -.85), (0, 2.0, .70)], (18, 140), (.14, .18), 3)
    neck_pts = sample(neck, 28, [(0, 2.55, .72), (0, 4.10, 1.29)], (25, 175), (.085, .12), 5)
    legs = [(.60, 1.55), (.66, 1.22), (-.62, 1.60), (-.72, 1.22)]
    leg_pts = sample(under, 4, [(0, 2.0, -.6), (0, 2.0, .5)], (60, 90), (.02, .03), 7, legs)[4:]
    spots = dots("patches", under, body_pts+neck_pts+[(p, .10) for p, _ in leg_pts], br, only=("barrel", "topline", "belly", "neck", "fl_", "fr_", "hl_", "hr_"))
    tl = tail([(0, 2.35, -.90, .055), (0, 1.90, -1.06, .035), (0, 1.35, -1.06, .03)], c, (.40, .09, "#4a2f1c"))
    E = eyes(coat, (0, 4.40, 1.47), 62, 10, .058, .35)
    return beast("giraffe", ["baby giraffe"], "Standing giraffe: very long neck, long legs with cloven hooves, sloping back, brown patches on cream, two knobbed ossicones, short mane, tufted tail.",
                 b.core, coat+knob+ear+mane+nose+mouth+tl+[spots], E, b.horn, thick=.05)

def hippo():
    c, pk, d = "#8b7488", "#d59aa2", "#5c4358"
    core = [S("barrel", [(0, .95, .55, .55), (0, .93, -.05, .70), (0, .98, -.65, .66), (0, .98, -1.02, .42)], c, 0)]
    legs, nails = four(.42, .50, -.68, .85, .22, c, "#e6d6c4")
    head = [S("neck", [(0, 1.05, .70, .52), (0, 1.12, 1.10, .40)], c, .15), B("skull", (0, 1.16, 1.22), (.82, .66, .66), c, .12), B("muzzle", (0, .94, 1.72), (.94, .56, .66), c, .12),
            B("pad", (.24, 1.10, 1.86), (.38, .30, .36), c, .08, **M), B("nose_bump", (.17, 1.22, 1.90), (.17, .15, .18), c, .04, **M), B("eye_bump", (.26, 1.44, 1.34), (.26, .24, .26), c, .07, **M)]
    jaw = [B("jaw", (0, .74, 1.62), (.82, .34, .62), pk, .02)]
    ear = [grp("ear", [B("flap", (0, 0, 0), (.20, .26, .11), c, 0), B("in", (0, .01, .05), (.12, .17, .07), pk, .01, mode="sub")], at=[.30, 1.53, 1.02], rotate=[0, 18, -28], **M)]
    coat = core+legs+head+jaw
    nose = [B("nostril", (.17, 1.27, 1.975), (.07, .06, .08), "#3a2438", .008, mode="sub", **M)]
    mouth = [cut("mouth", coat, front, [(-.40, .90), (-.22, .80), (0, .78), (.22, .80), (.40, .90)], .022, d, None), cut("corner", coat, side(), [(2.0, .86), (1.70, .83), (1.45, .90), (1.38, .98)], .022, d)]
    belly = patches("blush", coat, [patch("m", (0, .82, 1.95), (1.0, .34, .40)), patch("cheekl", (.38, 1.0, 1.55), (.20, .22, .30)), patch("cheekr", (-.38, 1.0, 1.55), (.20, .22, .30))], pk, .008, only=("muzzle", "pad", "skull", "jaw"))
    teeth = [B("tooth", (.19, .84, 2.03), (.10, .12, .07), IV, .0, **M)]
    tl = tail([(0, 1.25, -1.35, .08), (0, .95, -1.50, .045)], c)
    E = eyes(coat, (0, 1.44, 1.34), 68, 14, .062, .30)
    return beast("hippo", ["hippopotamus"], "Standing hippo: huge round barrel on short thick legs, wide square muzzle with nostril bumps, eyes and small ears high on the head, pink cheeks and jaw, two small teeth.",
                 core, coat+ear+nose+mouth+[belly]+tl, E, nails, coat_material="skin", coat_name="Skin", thick=.07, extra=[("Ivory", "ivory", teeth, .4)])

def rhino():
    c, d, H = "#9a9a98", "#6d6d6c", "#d8cdb2"
    core = [S("barrel", [(0, 1.02, .65, .54), (0, .99, .05, .60), (0, 1.06, -.60, .60), (0, 1.02, -.98, .42)], c, 0)]
    legs, nails = four(.40, .60, -.70, .95, .19, c, "#cfc4ac")
    head = [B("shoulder", (0, 1.38, .55), (.70, .62, .70), c, .18), S("neck", [(0, 1.18, .80, .42), (0, 1.02, 1.28, .30)], c, .14), B("skull", (0, 1.05, 1.42), (.56, .56, .56), c, .10),
            S("face", [(0, 1.04, 1.45, .27), (0, .84, 1.82, .20), (0, .76, 2.08, .19)], c, .08), B("muzzle", (0, .74, 2.10), (.46, .34, .34), c, .07)]
    ear = [grp("ear", [S("shell", [(0, 0, 0, .075), (0, .14, 0, .11), (0, .33, -.02, .02)], c, 0), S("cup", [(0, .06, .10, .035), (0, .16, .11, .07), (0, .27, .08, .02)], "#b98d88", .01, mode="sub")], at=[.22, 1.27, 1.20], rotate=[-10, 20, -25], **M)]
    horn = [S("horn_front", [(0, .90, 2.08, .12), (0, 1.14, 2.22, .085), (0, 1.40, 2.27, .048), (0, 1.56, 2.23, .024)], H, 0), S("horn_back", [(0, 1.04, 1.78, .095), (0, 1.24, 1.82, .055), (0, 1.35, 1.80, .024)], H, 0)]
    coat = core+legs+head
    plates = [cut(f"fold{i}", coat, side(), pts, .022, d) for i, pts in enumerate(([(.62, 1.62), (.50, 1.35), (.56, .90), (.66, .66)], [(-.42, 1.62), (-.32, 1.35), (-.40, .90), (-.48, .66)], [(1.14, 1.55), (1.02, 1.15), (1.08, .72)]))]
    nose = [B("nostril", (.12, .78, 2.255), (.07, .05, .07), "#2b2222", .006, mode="sub", **M), cut("mouth", coat, side(), [(2.27, .66), (2.08, .63), (1.88, .68)], .018, "#4a3c3c")]
    tl = tail([(0, 1.25, -1.33, .06), (0, .92, -1.46, .04)], c, (.22, .07, "#4a4848"))
    E = eyes(coat, (0, 1.05, 1.52), 60, 6, .055, .35)
    return beast("rhino", ["rhinoceros"], "Standing rhino: heavy barrel with skin folds like plates on thick short legs, low long head with two horns on the nose, upright tube ears, tufted tail.",
                 core, coat+ear+plates+nose+tl, E, nails+horn, coat_material="skin", coat_name="Skin", thick=.06)

def gorilla():
    c, sil, sk, skd = "#2e2b2f", "#8e8e96", "#5d504c", "#3c302d"
    core = [S("barrel", [(0, .92, .16, .30), (0, .78, -.08, .29), (0, .56, -.30, .24)], c, 0)]
    arm = [S("arm", [(.30, 1.08, .14, .17), (.45, .78, .24, .125), (.43, .46, .34, .10), (.40, .14, .44, .095)], c, .07, **M)]
    leg = [S("thigh", [(.20, .56, -.32, .19), (.33, .38, -.05, .125), (.30, .12, -.20, .10)], c, .07, **M)]
    head = [S("neck", [(0, 1.05, .22, .22), (0, 1.20, .36, .17)], c, .10), B("skull", (0, 1.27, .42), (.38, .40, .38), c, .07), B("crest", (0, 1.43, .38), (.20, .22, .28), c, .07), B("ear", (.19, 1.27, .40), (.07, .11, .08), c, .01, **M)]
    coat = core+arm+leg+head
    face = [B("mask", (.065, 1.275, .545), (.17, .17, .12), sk, .03, **M), B("muzzle", (0, 1.16, .57), (.27, .19, .18), sk, .03), B("brow", (0, 1.355, .555), (.29, .07, .11), sk, .035), B("nose", (0, 1.215, .645), (.14, .075, .08), skd, .02),
            B("nostril", (.035, 1.215, .685), (.042, .032, .04), DARK, .004, mode="sub", **M)]
    face.append(cut("mouth", face, front, [(-.085, 1.145), (-.045, 1.12), (0, 1.115), (.045, 1.12), (.085, 1.145)], .011, "#1f1614", None))
    hands = []
    for n, x, z in (("hand", .41, .46), ("toe", .30, -.12)):
        hands += [B(n, (x, .075, z), (.21, .15, .19), sk, .02, **M)]+[S(f"{n}{i}", [(x+o, .07, z+.05, .036), (x+o, .036, z+.12, .033)], sk, .008, **M) for i, o in enumerate((-.068, 0, .068))]
    silver = patches("silver", core, [patch("back", (0, .92, -.30), (.70, .60, .50))], sil, .006)
    E = eyes(coat+face, (0, 1.30, .45), 19, 0, .032, .25)
    return beast("gorilla", ["ape"], "Gorilla in knuckle stance: huge shoulders, long arms resting on the knuckles, short bent legs, crested head with a calm dark face, silver back.",
                 core, coat+[silver], E, thick=.035, skin=face+hands)

def monkey():
    c, sk, pk = "#8a5a32", "#e9bd92", "#c58a6c"
    core = [S("barrel", [(0, .13, -.04, .10), (0, .22, -.01, .095), (0, .30, .01, .085)], c, 0)]
    leg = [S("thigh", [(.07, .11, -.03, .075), (.155, .14, .085, .048), (.13, .045, .075, .036)], c, .025, **M)]
    arm = [S("arm", [(.085, .31, .01, .047), (.135, .21, .06, .033), (.065, .14, .15, .028)], c, .02, **M)]
    head = [B("skull", (0, .42, .03), (.21, .20, .19), c, .03), B("tuft", (0, .525, .045), (.05, .06, .05), c, .02)]
    ear = [grp("ear", [B("shell", (0, 0, 0), (.085, .095, .035), sk, 0), B("cup", (0, 0, .022), (.05, .06, .03), pk, .004, mode="sub")], at=[.125, .43, .015], rotate=[0, 18, 0], **M)]
    face = [B("mask", (.026, .430, .098), (.094, .085, .062), sk, .030, **M), B("muzzle", (0, .385, .108), (.125, .085, .085), sk, .016), B("nose", (.014, .405, .150), (.016, .012, .012), "#6b4232", .002, mode="sub", **M)]
    face.append(cut("smile", face, front, [(-.045, .378), (-.022, .362), (0, .358), (.022, .362), (.045, .378)], .0065, "#6b3228", None))
    hands = [B("hand", (.055, .135, .165), (.058, .05, .06), sk, .006, **M), S("foot", [(.13, .032, .07, .034), (.12, .026, .17, .026)], sk, .01, **M)]
    belly = patches("belly", core, [patch("b", (0, .20, .08), (.12, .22, .10))], "#d9a878", .003, blend=.01)
    tl = [S("tail", [(0, .10, -.10, .030), (.04, .036, -.20, .028), (.18, .028, -.16, .026), (.23, .028, -.01, .024), (.245, .08, .05, .022), (.235, .14, .02, .021), (.22, .12, -.035, .020), (.225, .085, -.01, .019)], c, .012)]
    coat = core+leg+arm+head
    E = eyes(coat+face, (0, .43, .05), 18, 2, .0145, .35)
    return beast("monkey", ["chimp", "chimpanzee", "ape"], "Sitting monkey: round head with pale heart-shaped face and big round ears, hands held in front, long tail curled beside it.",
                 core, coat+[belly]+tl, E, thick=.012, skin=ear+face+hands)

def kangaroo():
    c, cr, d = "#c08a55", "#ecd8b4", "#3b2a22"
    core = [S("barrel", [(0, .52, -.18, .25), (0, .72, -.06, .23), (0, .95, .06, .16), (0, 1.10, .11, .12)], c, 0)]
    legs = [S("thigh", [(.17, .62, -.22, .17), (.22, .45, .02, .13), (.19, .19, -.17, .060), (.18, .065, -.20, .055)], c, .05, **M), S("foot", [(.18, .065, -.22, .055), (.18, .05, .10, .052), (.18, .045, .34, .040)], c, .03, **M)]
    arms = [S("arm", [(.12, 1.04, .09, .065), (.19, .90, .18, .042), (.13, .87, .32, .032)], c, .025, **M), B("paw", (.115, .855, .345), (.07, .08, .07), c, .008, **M)]
    head = [S("neck", [(0, 1.02, .08, .12), (0, 1.28, .17, .085)], c, .06), B("skull", (0, 1.34, .20), (.21, .21, .23), c, .04), S("snout", [(0, 1.34, .24, .085), (0, 1.29, .41, .050), (0, 1.285, .455, .042)], c, .03)]
    ear = [grp("ear", [S("shell", [(0, 0, 0, .035), (0, .11, 0, .058), (0, .27, -.01, .012)], c, 0), S("cup", [(0, .05, .055, .02), (0, .13, .058, .036), (0, .23, .04, .01)], "#e0a594", .006, mode="sub")], at=[.07, 1.42, .16], rotate=[0, 14, -18], **M)]
    tl = [S("tail", [(0, .48, -.30, .13), (0, .20, -.56, .09), (0, .065, -.82, .062), (0, .040, -1.08, .038)], c, .07)]
    coat = core+legs+arms+head
    front_ = patches("cream", core, [patch("chest", (0, .84, .20), (.24, .60, .24)), patch("belly", (0, .55, .14), (.30, .38, .22))], cr, .005, blend=.04)
    muzzle = patches("lip", head, [patch("m", (0, 1.27, .43), (.14, .09, .12))], cr, .003, only=("snout",))
    pouch = [S("pouch", [(-.15, .60, .13, .022), (-.08, .545, .215, .028), (0, .53, .235, .028), (.08, .545, .215, .028), (.15, .60, .13, .022)], "#a8753f", .02)]
    joey = [B("joey", (0, .64, .235), (.175, .16, .15), "#d9aa74", .006), S("joey_snout", [(0, .63, .27, .055), (0, .605, .355, .030)], "#d9aa74", .012),
            S("joey_ear", [(.052, .70, .235, .026), (.082, .77, .23, .033), (.108, .85, .22, .008)], "#d9aa74", .006, **M)]
    nose = [B("nose", (0, 1.305, .490), (.055, .038, .030), d, .002), cut("mouth", head, front, [(-.028, 1.265), (0, 1.255), (.028, 1.265)], .006, d, None)]
    E = eyes(coat, (0, 1.355, .22), 52, 8, .030, .35)+eyes(joey, (0, .65, .235), 30, 10, .021, .3)+[ball("joey_nose", [0, .608, .388], [.032, .025, .022], d)]
    return beast("kangaroo", ["wallaby", "roo"], "Kangaroo standing upright on long feet, resting on its thick tail: big haunches, small arms, long ears, cream front, a joey peeping out of the pouch.",
                 core, coat+ear+tl+[front_, muzzle]+pouch+joey+nose, E, thick=.028)

def crocodile():
    c, y, d = "#647a32", "#d9cc72", "#465624"
    core = [S("barrel", [(0, .24, .50, .16), (0, .25, .05, .23), (0, .24, -.40, .19)], c, 0)]
    tl = [S("tail", [(0, .24, -.40, .19), (0, .17, -.90, .12), (.07, .10, -1.35, .075), (.20, .065, -1.68, .045), (.34, .055, -1.85, .025)], c, .06)]
    head = [S("neck", [(0, .24, .50, .17), (0, .27, .78, .14)], c, .05), B("skull", (0, .30, .86), (.32, .19, .30), c, .05), S("upper", [(0, .295, .88, .115), (0, .28, 1.20, .068), (0, .285, 1.42, .058)], c, .04),
            B("snout_tip", (0, .29, 1.43), (.17, .11, .14), c, .02), B("eye_bump", (.095, .385, .86), (.12, .12, .14), c, .025, **M), B("nostril_bump", (.038, .34, 1.46), (.055, .055, .065), c, .012, **M)]
    jaw = [S("jaw", [(0, .21, .72, .11), (0, .135, 1.05, .062), (0, .115, 1.36, .045)], y, .02)]
    legs = []
    for n, z, out in (("f", .40, 1), ("h", -.40, -1)):
        legs += [S(n+"leg", [(.14, .22, z, .09), (.31, .17, z-.04*out, .065), (.34, .05, z+.06, .05)], c, .03, **M)]
        legs += [S(f"{n}toe{i}", [(.34, .045, z+.07, .040), (.34+dx, .030, z+.18-abs(dx)*.4, .026)], c, .01, **M) for i, dx in enumerate((-.07, 0, .07))]
    coat = core+tl+head+legs
    scutes = [S(f"scute{i}", [(x, yy-.02, z, r), (x, yy+r*.9, z-r*.4, r*.3)], d, .008, **({"mirror": "x"} if x else {}))
              for i, (x, yy, z, r) in enumerate([(.075, .46, .30-.19*k, .045) for k in range(4)]+[(.06, .395, -.46, .042), (.045, .33, -.66, .040), (0, .29, -.87, .042), (0, .215, -1.08, .036), (.055, .185, -1.28, .032)])]
    belly = patches("belly", core+tl[:1], [S(f"b{i}", [(0, yy, a, r), (0, yy, b, r)], y, 0) for i, (yy, a, b, r) in enumerate([(-.02, .60, -.45, .17), (-.02, -.45, -1.0, .11)])], y, .005)
    teeth = [B(f"tu{i}", (w, .222, z), (.028, .055, .028), IV, 0, **M) for i, (w, z) in enumerate(((.098, 1.02), (.075, 1.15), (.060, 1.28), (.058, 1.40)))]
    nose = [B("nostril", (.038, .375, 1.475), (.022, .022, .028), DARK, .003, mode="sub", **M), cut("smile", head, side(), [(1.25, .262), (1.02, .25), (.86, .265), (.78, .30)], .011, "#2c3616")]
    E = eyes(coat, (0, .395, .86), 50, 22, .034, .30)
    return beast("crocodile", ["alligator", "caiman", "croc"], "Crocodile lying low on four short legs: long snout slightly open with small teeth and a smile, eyes on bumps, ridged back, yellow belly, long curving tail.",
                 core+tl[:1], coat+scutes+[belly]+nose, E, coat_material="skin", coat_name="Skin", thick=.02, extra=[("Jaw", "skin", jaw, .6), ("Ivory", "ivory", teeth, .4)])

def sized(x, k):
    """A shape list, k times as large."""
    if isinstance(x, list): return [sized(v, k) for v in x]
    out = dict(x)
    for n in ("at", "size"):
        if n in out: out[n] = R(np.array(out[n])*k)
    if out.get("blend"): out["blend"] = round(float(out["blend"]*k), 5)
    if "points" in out: out["points"] = [R(np.array(p)*k) for p in out["points"]]
    if "children" in out: out["children"] = sized(out["children"], k)
    return out

def snake():
    c, y = "#4f9a3c", "#f0d24a"
    pts = []
    for i in range(29):                       # two turns of coil, then the neck rises from the inner end
        t = i/28; a = -math.pi*.5+t*math.pi*4.1; rr = .185-.095*t
        pts.append((rr*math.cos(a), .046+.050*max(0, t-.45)/.55, rr*math.sin(a), .020+.028*min(1, t*2.2)))
    pts += [(.015, .15, .07, .042), (0, .23, .05, .037), (0, .285, .075, .034)]
    pts = [tuple(round(v, 4) for v in p) for p in pts]
    core = [S("body", pts, c, 0)]
    head = [B("head", (0, .298, .115), (.105, .080, .13), c, .025), B("snout", (0, .290, .165), (.078, .058, .07), c, .02)]
    coat = core+head
    bands = patches("bands", core, [B(f"band{i}", p[:3], p[3]*2.7 if i else .06, y, 0) for i, p in enumerate(pts[1:30:3])], y, .003, blend=0)
    tongue = [S("tongue", [(0, .280, .165, .008), (0, .272, .225, .008)], "#d8444c", .0), S("fork", [(0, .272, .222, .008), (.018, .268, .250, .007)], "#d8444c", .003, **M)]
    nose = [B("nostril", (.018, .300, .199), (.010, .010, .012), DARK, .001, mode="sub", **M), cut("smile", head, side(), [(.20, .277), (.15, .268), (.10, .272), (.08, .285)], .0055, "#1f4418")]
    E = eyes(coat, (0, .305, .115), 50, 18, .016, .35)
    about, tg, layers = beast("snake", ["serpent", "cobra"], "Coiled green snake with yellow bands, head raised, friendly smile and little forked tongue.",
                 core, coat+[bands]+nose, E, coat_material="skin", coat_name="Skin", thick=.010, extra=[("Tongue", "skin", tongue, .5)])
    # built 5 times as large and shrunk: Geode thickens thinner splines, which tore a sliver off the mouth
    return about, tg, [{**l, "shapes": [grp(l["name"]+"_scale", sized(l["shapes"], 5), size=.2)]} for l in layers]

def dinosaur():
    c, y, d = "#5c9444", "#e6d48a", "#3f6c30"
    core = [S("barrel", [(0, 1.70, .35, .40), (0, 1.50, -.10, .50), (0, 1.35, -.55, .40)], c, 0)]
    tl = [S("tail", [(0, 1.40, -.45, .40), (0, .95, -1.15, .24), (0, .42, -1.75, .14), (0, .10, -2.30, .06)], c, .12)]
    head = [S("neck", [(0, 1.75, .35, .34), (0, 2.12, .72, .25)], c, .14), B("skull", (0, 2.28, .86), (.62, .54, .60), c, .10), S("upper", [(0, 2.28, .90, .26), (0, 2.21, 1.30, .19), (0, 2.21, 1.44, .17)], c, .07),
            B("brow", (.20, 2.49, 1.00), (.20, .15, .28), c, .06, **M), S("jaw", [(0, 2.03, .76, .18), (0, 1.87, 1.12, .14), (0, 1.84, 1.36, .10)], c, .05)]
    legs = [S("thigh", [(.30, 1.50, -.35, .30), (.42, 1.05, -.02, .22), (.40, .55, -.36, .13), (.40, .13, -.12, .12)], c, .08, **M), S("foot", [(.40, .14, -.14, .14), (.40, .10, .14, .12)], c, .05, **M)]
    legs += [S(f"toe{i}", [(.40, .10, .10, .09), (.40+x, .065, .40-abs(x)*.5, .062)], c, .025, **M) for i, x in enumerate((-.15, 0, .15))]
    claws = [S(f"claw{i}", [(.40+x, .065, .41-abs(x)*.5, .042), (.40+x*1.15, .028, .52-abs(x)*.5, .022)], "#3a3228", 0, **M) for i, x in enumerate((-.15, 0, .15))]
    arms = [S("arm", [(.30, 1.66, .42, .11), (.40, 1.40, .55, .07), (.36, 1.38, .80, .055)], c, .03, **M)]
    arms += [S(f"finger{i}", [(.36, 1.38, .80, .045), (.36+x, 1.31, .91, .034)], c, .01, **M) for i, x in enumerate((-.045, .045))]
    coat = core+tl+head+legs+arms
    belly = patches("belly", core+tl+head, [S("b", [(0, 2.0, .98, .18), (0, 1.62, .78, .30), (0, 1.15, .28, .34), (0, .80, -.55, .30), (0, .35, -1.30, .20)], y, 0)], y, .01, only=("barrel", "neck", "tail", "jaw"))
    spikes = [S(f"plate{i}", [(0, yy-.05, z, r), (0, yy+r*1.5, z-r*.6, r*.25)], d, .02) for i, (yy, z, r) in enumerate(((2.53, .70, .085), (2.20, .34, .095), (2.04, .04, .10), (1.88, -.30, .095), (1.66, -.66, .09), (1.34, -.98, .08), (.90, -1.36, .065)))]
    teeth = [B(f"tu{i}", (x, yy, z), (.075, .12, .075), IV, 0, **M) for i, (x, yy, z) in enumerate(((.20, 2.045, 1.10), (.17, 2.035, 1.25), (.14, 2.035, 1.38), (.065, 2.045, 1.53)))]
    nose = [B("nostril", (.08, 2.32, 1.60), (.05, .045, .07), "#1f3318", .006, mode="sub", **M), cut("smile", head, side(), [(1.45, 2.09), (1.15, 2.07), (.90, 2.10), (.78, 2.18)], .02, "#2c4a1e")]
    E = eyes(coat, (0, 2.34, .98), 52, 8, .085, .35)
    return beast("dinosaur", ["dino", "T-rex"], "Friendly toy T-rex standing upright: big head with smiling jaws and small teeth, tiny two-fingered arms, strong legs, long tail to the ground, cream belly, back plates.",
                 core+tl, coat+[belly]+spikes+nose, E, claws, coat_material="skin", coat_name="Skin", thick=.05, extra=[("Ivory", "ivory", teeth, .4)])

TYPES = {f.__name__: f for f in (elephant, giraffe, hippo, rhino, gorilla, monkey, kangaroo, crocodile, snake, dinosaur)}
if __name__ == "__main__": write(TYPES, sys.argv[1:])
