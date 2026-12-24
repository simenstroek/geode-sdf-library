"""Fun animals. python tools/designs/ev_22.py [id ...] [cNN]. Facing +Z, on y = 0."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from animal_kit import *
from sdfkit import rad
from ev_04 import S, B, M, DARK, IV, eyes, cut
from ev_05 import bird, feathers
from ev_06 import make
from ev_07 import bigeyes

W = "#f4f2ea"
def wood(x, y): return ("Wood", "wood", x, .8) if y else None
def rock(y=-.12, rx=.42, h=.26, z=0): return ("Stone", "stone", [B("rock", (0, y, z), (rx*2, h, rx*1.8), "#8d8a82", 0), B("lump", (rx*.5, y-.03, z+.12), (rx, h*.7, rx), "#7d7a72", .06)], .9)
def plush(is_, aka, about, dim, coat, E, extra=(), setting="garden"):
    return make(is_, aka, about, dim, coat, E, [], mat="felt", name="Felt", extra=list(extra), setting=setting)
def disc(n, at, d, c, t=.05, **k): return cyl(n, at, d/2, t, c, axis="z", **k)

def eagle():
    br, br2, w, yl = "#6a4124", "#4e2f1a", "#f6f3ea", "#f7b51e"
    return bird("eagle", ["bald eagle"], "Eagle standing on a rock: dark brown body and folded wings, white head and tail, big hooked yellow beak, yellow feet.",
                .9, br, [(.55, .15, .22), (.46, -.02, .25), (.34, -.20, .17), (.27, -.30, .09)], (.98, .22, .17), [(.62, .15, .20), (.80, .19, .165), (.96, .21, .15)],
                beak=("hook", .17, .08, yl), legs=dict(x=.12, z=.02, r=.048, c=yl, top=.34, toe=.17, skin=True), wing=(.235, .50, -.08, .10, .30, .56, 30, br2),
                tail=[feathers(f"tail{i}", [(x*.4, .36, -.28, .09), (x, .22, -.52, .065), (x*1.4, .13, -.66, .028)], w) for i, x in enumerate((0, .09, -.09))],
                more=[B("whitehead", (0, .98, .22), .36, w, .01), S("whiteneck", [(0, .78, .18, .185), (0, .96, .21, .165)], w, .01), B("brow", (.10, 1.075, .33), (.12, .05, .10), br2, .0, **M)],
                eye=(48, 8, .24), extra=[rock(-.11, .30, .26)], meat="poultry", setting=("forest",))

def swan():
    w, w2, o = "#fbfaf5", "#e8e6de", "#f08a1c"; hy, hz = 1.12, .42
    wg = [grp("wing", [B("plate", (0, 0, 0), (.13, .34, .62), w, 0), S("t1", [(0, .06, -.2, .10), (0, .17, -.42, .055), (0, .26, -.55, .018)], w, .05), S("t2", [(0, -.04, -.2, .08), (0, .02, -.45, .04), (0, .08, -.56, .016)], w2, .04)],
              at=[.23, .42, -.10], rotate=[6, 0, -8], **M)]
    return bird("swan", ["white swan"], "White swan: boat-shaped body, raised folded wings, long S-shaped neck, orange bill with a black base.",
                1.1, w, [(.33, .24, .20), (.33, 0, .28), (.34, -.28, .22), (.42, -.50, .08)], (hy, hz, .105), [(.40, .28, .15), (.62, .46, .085), (.86, .40, .072), (1.06, .33, .072), (hy, hz-.02, .08)],
                beak=("flat", .14, .050, o), tail=[feathers("tail", [(0, .42, -.45, .09), (0, .55, -.64, .025)], w)], more=wg,
                horn=[B("knob", (0, hy+.015, hz+.10), (.09, .08, .08), "#1d1a1a", .01)], eye=(56, 12, .24), extra=[("Stone", "stone", [B("pad", (0, .12, -.08), (.62, .11, 1.0), "#8d8a82", 0)], .9)], meat="poultry", setting=("garden",))

def peacock():
    bl, gr, gr2, gold, br = "#1566c8", "#1f9a62", "#15714a", "#e8b52e", "#9a6a3a"; hy, hz = 1.16, .30
    fy, fz = .62, -.24
    fan = [grp("fan", [disc("sheet", [0, fy, fz], 1.82, gr, .07), grp("scallops", [ball("s", [0, 0, 0], [.25, .25, .09], gr)], at=[0, fy, fz], repeat=rad(28, .90, "z")),
                       box("low", [0, fy-1.6, fz], [3, 3, 1], gr, mode="sub")])]
    spots = []
    for ring_, (rr, n, d) in enumerate(((.79, 11, .17), (.56, 8, .15), (.34, 5, .12))):
        for i in range(n):
            a = math.radians(10+160*i/(n-1)); x, y = rr*math.cos(a), fy+rr*math.sin(a)
            for j, (dd, c, t, dy) in enumerate(((d, gold, .082, 0), (d*.66, "#17b5b0", .096, -.008), (d*.36, "#14307a", .11, -.018))):
                spots.append(disc(f"eye{ring_}_{i}_{j}", [x, y+dy, fz], dd, c, t))
    crest = [S(f"crest{i}", [(x*.3, hy+.08, hz, .022), (x, hy+.21, hz-.02, .022)], bl, .006) for i, x in enumerate((-.09, 0, .09))]+[B(f"tip{i}", (x, hy+.22, hz-.02), .065, bl, .006) for i, x in enumerate((-.09, 0, .09))]
    patch_ = [B("cheek", (.075, hy+.0, hz+.04), (.06, .075, .11), W, .005, **M)]
    return bird("peacock", ["peafowl"], "Peacock with its tail fanned open: blue body and neck, little crest, a great green fan with golden eye spots.",
                1.45, bl, [(.52, .14, .18), (.46, -.02, .21), (.50, -.17, .13)], (hy, hz, .10), [(.58, .15, .14), (.82, .27, .075), (1.02, .27, .065), (hy, hz, .07)],
                beak=("cone", .09, .040, "#c9b48a"), legs=dict(x=.10, z=.04, r=.030, c="#9a8a70", top=.36), wing=(.185, .50, -.04, .08, .21, .36, 16, br),
                tail=(), more=fan+spots+crest+patch_, eye=(50, 14, .24), meat="poultry", setting=("garden",))

def ostrich():
    k, w, pk, pk2 = "#2e2a2c", "#f6f3ea", "#e8a890", "#c87e6a"; hy, hz = 1.90, .48
    lg = []
    for sx in (1, -1):
        x = .14*sx
        lg += [S(f"thigh{sx}", [(x, .92, -.02, .115), (x, .66, .08, .060)], pk, .02), S(f"shin{sx}", [(x, .66, .08, .052), (x, .36, -.08, .040), (x, .08, .01, .040)], pk, .02), B(f"knee{sx}", (x, .36, -.08), .115, pk, .02),
               S(f"toe{sx}a", [(x, .06, 0, .055), (x+.02*sx, .04, .20, .036)], pk2, .01), S(f"toe{sx}b", [(x, .06, 0, .045), (x+.10*sx, .032, .11, .030)], pk2, .01)]
    tail = [feathers(f"plume{i}", [(x*.5, 1.12, -.34, .11), (x, 1.22, -.55, .095), (x*1.4, 1.08, -.70, .035)], w) for i, x in enumerate((0, .10, -.10))]
    wg = [grp("wing", [B("plate", (0, 0, 0), (.12, .30, .55), k, 0), S("tip", [(0, -.04, -.1, .075), (0, -.13, -.36, .05), (0, -.16, -.46, .02)], w, .03)], at=[.32, 1.05, -.06], rotate=[8, 0, 8], **M)]
    return bird("ostrich", ["emu"], "Ostrich: round black body with white wing tips and tail plumes, very long pink legs and neck, small head, big eyes.",
                2.2, k, [(1.04, .18, .24), (1.06, -.04, .34), (1.08, -.30, .22)], (hy, hz, .12), [], beak=("flat", .13, .055, "#f0a860"), tail=tail, more=wg,
                skin=[S("neck", [(0, 1.14, .30, .11), (0, 1.36, .47, .060), (0, 1.62, .41, .055), (0, hy-.03, hz-.02, .066)], pk, .03), *lg], eye=(46, 16, .34), meat="poultry", setting=("forest",))

def koala():
    g, g2, w, nk, bk = "#9aa2ac", "#c4c9cf", "#f1efe8", "#2b2a30", "#8a5c34"
    body_ = [B("body", (0, .72, -.04), (.62, .74, .54), g, 0), B("head", (0, 1.20, .10), (.66, .54, .50), g, .06)]
    ears = [B("ear", (.33, 1.42, .06), (.34, .34, .17), g, .04, **M)]
    limbs = [S("arm", [(.24, .92, .02, .11), (.30, .76, .26, .09), (.11, .73, .39, .075)], g, .03, **M), S("leg", [(.22, .52, .00, .15), (.34, .45, .24, .11), (.14, .38, .39, .085)], g, .03, **M)]
    coat0 = body_+ears+limbs
    fluff = [B("earin", (.34, 1.42, .14), (.20, .21, .09), w, .01, **M), B("chin", (0, 1.03, .30), (.28, .14, .14), w, .03), B("belly", (0, .72, .19), (.34, .46, .14), g2, .04)]
    nose = [B("nose", (0, 1.17, .36), (.15, .22, .13), nk, .012)]
    smile = cut("mouth", [body_[1]]+fluff, front, [(-.085, 1.04), (-.04, 1.005), (0, 1.00), (.04, 1.005), (.085, 1.04)], .014, "#4a3a3c", None)
    E = eyes([body_[1]], (.0, 1.22, .10), 30, 8, .048, .3)
    tree = [rod_("trunk", (0, 0, .34), (0, .95, .31), .115, bk), rod_("branch", (0, .24, .33), (.42, .50, .26), .06, bk), B("base", (0, .05, .24), (.80, .16, .66), "#6e4626", 0)]
    leaves = [B(f"leaf{i}", p, (.22, .06, .12), "#4f9a3c", .0, rotate=[0, a, b]) for i, (p, a, b) in enumerate((((.48, .55, .26), 0, 35), ((.52, .50, .30), 30, -20), ((.04, 1.04, .33), 20, 30), ((-.07, 1.04, .28), -10, -35)))]
    return make("koala", ["koala bear"], "Koala hugging a eucalyptus trunk on a stand: grey fur, big fluffy round ears, large black nose.",
                .7, coat0+fluff+[smile], E, coat0[:2], mat="fur", name="Fur", horn=nose, extra=[("Wood", "wood", tree, .8), ("Leaf", "leaf", leaves, .8)], setting="forest")

def rod_(n, a, b, r, c, **k): return {"name": n, "brush": "cylinder", "from": list(a), "to": list(b), "radius": r, "color": c, "blend": 0, "round": .2, **k}

def quad(c, y, bw, bh, bl, leg, lr, foot):
    """Chunky body and four legs."""
    body_ = [B("body", (0, y, -.05), (bw, bh, bl), c, 0)]
    legs = [S(f"leg{i}", [(bw*.28, y-bh*.1, z, lr*1.4), (bw*.32, .09, z+.03, lr)], c, .04, **M) for i, z in enumerate(leg)]
    paws = [B(f"paw{i}", (bw*.32, .06, z+.07), (lr*2.4, .12, lr*3.0), foot, .02, **M) for i, z in enumerate(leg)]
    return body_, legs, paws

def raccoon():
    g, g2, bk, w = "#8d8a8c", "#b9b5b0", "#26232a", "#f4f2ec"; y = .46
    body_, legs, paws = quad(g, y, .56, .50, .80, (.20, -.30), .075, bk)
    head = [B("head", (0, .80, .38), (.56, .46, .44), g, .06), S("snout", [(0, .73, .52, .12), (0, .72, .72, .055)], g2, .05), B("cheek", (.20, .70, .40), (.24, .20, .24), g2, .05, **M)]
    ears = [S("ear", [(.18, .96, .35, .085), (.25, 1.13, .33, .025)], g, .02, **M)]
    mask = patches("mask", head[:1], [B("m", (.14, .80, .58), (.26, .17, .24), bk, 0, rotate=[0, 0, -20], **M)], bk, .006, blend=0)
    brow = patches("brow", head[:1], [B("b", (.12, .91, .55), (.22, .08, .24), w, 0, **M)], w, .009, blend=0)
    muzzle = [B("muzzle", (0, .715, .62), (.19, .13, .18), w, .02)]
    earin = [B("earin", (.215, 1.035, .385), (.065, .11, .05), bk, .005, **M)]
    tp = [(0, .50, -.40), (.06, .50, -.60), (.14, .57, -.76), (.21, .69, -.86), (.25, .83, -.90)]
    tail = [B(f"tail{i}", p, .30-.012*i-(.08 if i == 4 else 0), bk if i % 2 else g, .0) for i, p in enumerate([tuple(mix(a, b, t)) for a, b in zip(tp, tp[1:]) for t in (0, .5)]+[tp[-1]])]
    for i, t in enumerate(tail): t["color"] = bk if (i//2) % 2 or i == 8 else g2
    nose = [B("nose", (0, .745, .775), (.085, .065, .065), bk, .008)]
    E = bigeyes(head[:1], (0, .80, .38), 32, 3, .055)
    return make("raccoon", ["racoon", "trash panda"], "Raccoon: grey fur, black bandit mask with white brows, pointed ears, black paws, thick ringed tail.",
                .7, body_+legs+paws+head+ears+[mask, brow]+muzzle+earin+tail+nose, E, body_+head[:1], mat="fur", name="Fur", setting="forest")

def hedgehog():
    br, br2, tan, dk = "#5a4030", "#a8845c", "#e8c49a", "#3a2a22"
    body_ = [B("body", (0, .44, -.10), (.86, .70, 1.04), br, 0)]
    face_ = [B("face", (0, .34, .34), (.54, .46, .44), tan, .06), S("snout", [(0, .32, .48, .15), (0, .30, .76, .055)], tan, .06), B("ear", (.23, .57, .38), (.17, .18, .09), tan, .02, **M)]
    feet = [B("foot", (.24, .07, z), (.19, .14, .26), tan, .03, **M) for z in (.24, -.34)]
    feet = [B(f"foot{i}", (.24, .11, z), (.19, .22, .26), tan, .03, **M) for i, z in enumerate((.26, -.34))]
    spikes = []; n = 120; c0 = np.array([0, .44, -.10]); h = np.array([.43, .35, .52])
    for i in range(n):
        uy = 1-(i+.5)/n*1.55; a = i*2.39996; s = math.sqrt(1-uy*uy); u = np.array([s*math.cos(a), uy, s*math.sin(a)])
        if u[2] > .45 and u[1] < .72: continue
        p = c0+u*h; nn = u/h; nn /= np.linalg.norm(nn); d = nn+np.array([0, .1, -.55]); d /= np.linalg.norm(d)
        a0, a1 = p-nn*.03, p+d*.15
        spikes.append(spl(f"q{i}", [(*a0, .045), (*a1, .022)], br2 if i % 3 == 0 else dk if i % 3 == 1 else br, 0))
    nose = [B("nose", (0, .31, .79), (.10, .09, .09), DARK, .008)]
    E = eyes(face_[:2], (0, .38, .34), 34, 12, .055, .35)
    smile = cut("mouth", face_[:2], front, [(-.06, .25), (0, .22), (.06, .25)], .014, "#7a4a3a", None)
    return make("hedgehog", ["porcupine"], "Hedgehog: round coat of brown spines, tan face with a pointed black-tipped snout, little ears and feet.",
                .25, body_+face_+feet+nose+[smile], E, body_+face_[:1], mat="fur", name="Fur", extra=[("Quill", "quill", spikes, .7)], setting="garden")

def skunk():
    bk, w, pk = "#232026", "#f6f4ee", "#e8908a"; y = .42
    body_, legs, paws = quad(bk, y, .54, .46, .80, (.20, -.30), .075, bk)
    head = [B("head", (0, .68, .42), (.48, .40, .42), bk, .06), S("snout", [(0, .63, .56, .11), (0, .60, .74, .05)], bk, .05), B("ear", (.18, .88, .38), (.15, .17, .09), bk, .02, **M)]
    tail = [S("tail", [(0, .48, -.42, .13), (0, .74, -.66, .19), (0, 1.10, -.62, .22), (0, 1.28, -.38, .17), (0, 1.24, -.18, .09)], bk, .04)]
    stripes = patches("stripes", body_+tail, [B("a", (.13, .80, -.1), (.14, .5, 1.1), w, 0, **M), S("t", [(0, .52, -.62, .10), (0, .80, -.86, .14), (0, 1.22, -.74, .15), (0, 1.44, -.40, .13), (0, 1.34, -.12, .09)], w, 0)], w, .008, blend=0)
    blaze = patches("blaze", head[:2], [B("b", (0, .84, .56), (.10, .40, .44), w, 0)], w, .008, blend=0)
    cap = patches("cap", head[:1], [B("c", (0, .95, .30), (.40, .24, .34), w, 0)], w, .006, blend=0)
    nose = [B("nose", (0, .615, .785), (.075, .06, .06), pk, .006)]
    E = bigeyes(head[:2], (0, .69, .42), 34, 10, .058)
    return make("skunk", ["polecat"], "Skunk: black fur with two white stripes down the back and tail, white blaze on the face, big bushy tail held high.",
                .6, body_+legs+paws+head+tail+[stripes, blaze, cap]+nose, E, body_+head[:1], mat="fur", name="Fur", setting="forest")

def moose():
    br, br2, dk, an = "#6e4a30", "#8a6446", "#3a2618", "#e2c58c"
    body_ = [B("body", (0, 1.15, -.20), (.60, .66, 1.20), br, 0), B("hump", (0, 1.34, .18), (.52, .56, .62), br, .12)]
    legs = [S("fleg", [(.20, 1.02, .24, .13), (.21, .55, .27, .072), (.21, .10, .26, .062)], br, .04, **M), S("hleg", [(.20, 1.10, -.62, .16), (.21, .62, -.76, .080), (.21, .10, -.66, .062)], br, .04, **M)]
    hooves = [cyl("fhoof", [.21, .06, .28], .085, .12, dk, mirror="x", round=.2), cyl("hhoof", [.21, .06, -.64], .085, .12, dk, mirror="x", round=.2)]
    neck = [S("neck", [(0, 1.24, .28, .23), (0, 1.55, .55, .16)], br, .10), B("head", (0, 1.64, .64), (.34, .34, .38), br, .06), S("nose", [(0, 1.60, .74, .14), (0, 1.40, 1.02, .13)], br, .08),
            B("muzzle", (0, 1.38, 1.04), (.30, .25, .27), br2, .04), S("beard", [(0, 1.46, .66, .07), (0, 1.22, .66, .035)], dk, .02), S("ear", [(.14, 1.78, .54, .07), (.32, 1.90, .50, .025)], br, .02, **M),
            S("tail", [(0, 1.24, -.76, .08), (0, 1.10, -.86, .03)], br, .02)]
    antlers = [grp("antler", [S("stem", [(.08, 1.78, .62, .055), (.30, 1.90, .60, .055), (.50, 1.98, .56, .06)], an, 0),
                              grp("palm", [B("p", (0, 0, 0), (.62, .34, .085), an, 0), *[S(f"tine{i}", [(x, .06, 0, .05), (x*1.35, y, 0, .026)], an, .02) for i, (x, y) in enumerate(((-.20, .34), (-.04, .39), (.12, .38), (.24, .28)))]], at=[.66, 2.05, .54], rotate=[-12, -10, 24])], **M)]
    nostril = [B("nostril", (.075, 1.42, 1.165), (.05, .04, .05), DARK, .004, **M)]
    E = eyes(neck[1:2], (0, 1.66, .64), 48, 10, .045, .3)
    smile = cut("mouth", neck[2:4], front, [(-.09, 1.31), (0, 1.28), (.09, 1.31)], .016, dk, None)
    return make("moose", ["elk"], "Moose: tall brown body with humped shoulders, long legs with dark hooves, big drooping nose, beard and broad palmate antlers.",
                2.6, body_+legs+neck+nostril+[smile], E, body_, meat="venison", mat="fur", name="Fur", horn=hooves, extra=[("Antler", "antler", antlers, .5)], setting="forest")

def beaver():
    br, br2, tl, w = "#8a5228", "#c89660", "#4a3a34", "#fff6e0"
    body_ = [B("body", (0, .46, -.08), (.64, .72, .66), br, 0), B("head", (0, .92, .12), (.54, .46, .46), br, .08)]
    limbs = [B("haunch", (.25, .24, -.08), (.26, .42, .46), br, .04, **M), B("foot", (.24, .06, .20), (.22, .12, .36), tl, .02, **M), S("arm", [(.24, .66, .10, .09), (.19, .50, .34, .065), (.07, .50, .38, .06)], br, .02, **M)]
    ears = [B("ear", (.22, 1.13, .05), (.14, .15, .09), br, .02, **M)]
    muzzle = [B("pad", (.085, .85, .33), (.21, .18, .17), br2, .02, **M)]
    belly = patches("belly", body_[:1], [B("u", (0, .42, .28), (.42, .58, .3), br2, 0)], br2, .006)
    paddle = [grp("tail", [cyl("p", [0, 0, 0], .22, .09, tl, round=.5, size=None) if False else B("p", (0, 0, 0), (.46, .10, .74), tl, 0),
                           grp("cross", [box("a", [0, .06, 0], [.9, .05, .014], "#2e2420", rotate=[0, 45, 0]), box("b", [0, .06, 0], [.9, .05, .014], "#2e2420", rotate=[0, -45, 0])], mode="sub", repeat=lin(1, 1, 5, 0, 0, .13))], at=[0, .06, -.66])]
    root = [S("root", [(0, .26, -.30, .11), (0, .08, -.42, .06)], br, .03)]
    teeth = [box("tooth", [.034, .735, .385], [.062, .13, .045], w, round=.25, mirror="x")]
    nose = [B("nose", (0, .925, .405), (.14, .09, .08), "#3a2620", .008)]
    E = eyes(body_[1:], (0, .95, .12), 33, 12, .052, .3)
    log = [rod_("log", (-.24, .50, .44), (.24, .50, .44), .065, "#b88a4a")]
    return make("beaver", ["castor"], "Beaver sitting up, holding a stick: round brown body, two big front teeth, small ears and a flat crosshatched paddle tail.",
                .8, body_+limbs+ears+muzzle+[belly]+paddle+root+nose, E, body_, mat="fur", name="Fur", extra=[("Ivory", "ivory", teeth, .4), ("Wood", "wood", log, .8)], setting="forest")

def lizard():
    g, g2, bl = "#55b83a", "#2f7f2a", "#e8e690"
    body_ = [S("body", [(0, .22, .42, .11), (0, .23, .14, .18), (0, .22, -.20, .16), (0, .17, -.45, .11)], g, 0)]
    tail = [S("tail", [(0, .17, -.45, .11), (.08, .10, -.75, .075), (.30, .07, -.93, .055), (.55, .06, -.86, .04), (.64, .06, -.64, .028)], g, .03)]
    head = [B("head", (0, .30, .55), (.36, .24, .42), g, .06), B("snout", (0, .27, .73), (.24, .16, .22), g, .06)]
    legs = [S(f"leg{i}", [(.10, .21, z, .085), (.34, .22, z+dz*.3, .062), (.40, .05, z+dz, .045)], g, .02, **M) for i, (z, dz) in enumerate(((.22, .10), (-.24, -.08)))]
    toes = [S(f"toe{i}{j}", [(.40, .045, z, .042), (.40+dx, .03, z+dz, .028)], g, .008, **M) for i, z in enumerate((.32, -.32)) for j, (dx, dz) in enumerate(((.0, .12), (.10, .07), (.13, -.03)))]
    coat0 = body_+head
    spots = patches("spots", body_+tail, [B(f"s{i}", p, .11, g2, 0) for i, p in enumerate(((0, .40, .22), (.07, .39, .0), (-.06, .38, -.18), (0, .31, -.38), (.03, .18, -.68), (.2, .12, -.90)))], g2, .006, blend=0)
    smile = cut("mouth", head, side(), [(.86, .26), (.72, .245), (.55, .27)], .013, "#1f5416")
    nose = [B("nostril", (.045, .31, .825), .03, "#1f4418", .002, mode="sub", **M)]
    E = bigeyes(head[:1], (0, .31, .55), 48, 30, .062)
    return make("lizard", ["gecko"], "Green lizard with darker spots: flat head, big eyes, four splayed legs with toes, long curled tail.",
                .3, coat0+tail+legs+toes+[spots, smile]+nose, E, body_, setting="garden")

def snail():
    sk, sh, sh2 = "#e8c48a", "#c8682c", "#7a3614"
    foot = [S("foot", [(0, .10, -.66, .045), (0, .11, -.35, .115), (0, .13, .20, .15), (0, .22, .50, .13)], sk, 0), S("neck", [(0, .18, .42, .14), (0, .46, .58, .12)], sk, .08), B("head", (0, .52, .60), (.30, .28, .28), sk, .05),
            S("stalk", [(.07, .60, .62, .045), (.17, .90, .70, .032)], sk, .02, **M)]
    knob = [B("knob", (.17, .92, .71), .115, W, .005, **M), B("pupil", (.172, .925, .76), .062, DARK, .0, **M)]
    cy, cz = .60, -.14
    shell = [B("whorl", (0, cy, cz), (.46, .92, .92), sh, 0), B("boss", (0, cy, cz), (.56, .50, .50), sh, .06), B("eye_", (0, cy-.02, cz+.02), (.62, .22, .22), sh, .04)]
    spiral = [(.04+.40*t/2.3, t*2*math.pi) for t in [i/12 for i in range(1, 28)]]
    def on(r, a):
        y, z = r*math.cos(a), r*math.sin(a); xs = [hw*math.sqrt(max(0, 1-(y*y+z*z)/(rr*rr))) for hw, rr in ((.23, .46), (.28, .25), (.31, .11))]
        return (max(xs)+.004, cy+y, cz+z, .026)
    stripe = [S("spiral", [on(r, a) for r, a in spiral], sh2, 0, **M)]
    smile = cut("mouth", foot[1:3], front, [(-.06, .47), (0, .44), (.06, .47)], .013, "#8a4a2a", None)
    return make("snail", ["slug"], "Snail: soft tan body with two eye stalks and a smile, carrying a big orange-brown spiral shell.",
                .12, foot+[smile]+knob, [], foot[:2], extra=[("Shell", "shell", shell+stripe, .35)], setting="garden")

def worm():
    pk, pk2 = "#f08c8c", "#d86a74"
    pts = [(0, .12, -.75, .085), (.26, .13, -.55, .115), (.02, .14, -.25, .13), (-.24, .14, .0, .135), (0, .16, .24, .14), (.06, .38, .36, .14), (0, .66, .38, .15)]
    body_ = [S("body", pts, pk, 0), B("head", (0, .74, .40), (.38, .36, .36), pk, .05)]
    c = curve(body_[0]["points"], 6)
    rings = [B(f"ring{i}", tuple(c[j][:3]), float(c[j][3])*2.12, pk2 , 0) for i, j in enumerate((int(len(c)*t) for t in (.14, .30, .46, .62)))]
    rings = []
    for i, t in enumerate((.12, .24, .36, .48, .60, .72)):
        j = int(len(c)*t); p, q = c[j-2][:3], c[j+2][:3]; d = (q-p)/np.linalg.norm(q-p); r = float(c[j][3])
        rings.append(rod_(f"ring{i}", R(p-d*.02), R(p+d*.02), round(r+.008, 4), pk2))
    E = eyes(body_[1:], (0, .76, .40), 24, 10, .052, .3)
    smile = cut("mouth", body_[1:], front, [(-.09, .68), (-.045, .645), (0, .64), (.045, .645), (.09, .68)], .016, "#8a2a3a", None)
    cheeks = patches("cheek", body_[1:], [patch("l", (.12, .69, .55), (.09, .07, .1)), patch("r", (-.12, .69, .55), (.09, .07, .1))], "#e8606e", .004, blend=0)
    return plush("worm", ["earthworm"], "Plush earthworm: pink wiggly ringed body rearing up with a smiling face.", .15, body_+rings+[cheeks, smile], E)

def ant():
    k, k2 = "#9a3420", "#5a1c12"
    body_ = [B("abdomen", (0, .50, -.50), (.54, .48, .66), k, 0), B("thorax", (0, .46, .0), (.30, .30, .42), k, .02), B("head", (0, .68, .40), (.52, .46, .44), k, .03)]
    link = [S("waist", [(0, .47, -.30, .065), (0, .46, -.08, .08)], k2, .01), S("neck", [(0, .50, .14, .09), (0, .62, .32, .10)], k2, .02)]
    legs = [S(f"leg{i}", [(.08, .42, z, .060), (x1, .58, z+dz*.5, .045), (x2, .04, z+dz, .038)], k2, .01, **M) for i, (z, dz, x1, x2) in enumerate(((.12, .34, .38, .48), (0, .0, .50, .66), (-.10, -.40, .42, .56)))]
    ant_ = [S("feeler", [(.11, .86, .46, .030), (.20, 1.12, .56, .027), (.34, 1.14, .76, .024)], k2, .006, **M), B("knob", (.345, 1.14, .77), .09, k2, .006, **M)]
    E = bigeyes(body_[2:], (0, .68, .40), 28, 12, .095)
    smile = cut("mouth", body_[2:], front, [(-.09, .59), (-.045, .555), (0, .545), (.045, .555), (.09, .59)], .015, "#f6c0a0", None)
    return plush("ant", ["ants"], "Plush ant: three round red-brown segments, six bent legs, two antennae and a smiling face.", .13, body_+link+legs+ant_+[smile], E)

def octopus():
    o, o2, lt = "#e8603c", "#b83c28", "#f8c4a0"
    head = [B("mantle", (0, .82, -.06), (.74, .84, .72), o, 0), B("face", (0, .56, .06), (.66, .46, .58), o, .08)]
    arms, cups = [], []
    for i in range(8):
        a = math.radians(22.5+45*i); s, c = math.sin(a), math.cos(a); t = math.radians(30 if i % 2 else -30)
        pt = lambda rr, y, sw, r: (rr*s+sw*c, y, rr*c-sw*s, r)
        sg = 1 if s > 0 else -1
        pts = [pt(.16, .46, 0, .14), pt(.46, .17, 0, .105), pt(.72, .08, .03*sg, .075), pt(.90, .09, .13*sg, .050), pt(.90, .20, .22*sg, .034), pt(.80, .22, .20*sg, .025)]
        arms.append(S(f"arm{i}", pts, o, .03))
        cups += [B(f"cup{i}_{j}", pt(rr, y, 0, 0)[:3], d, lt, 0) for j, (rr, y, d) in enumerate(((.47, .265, .075), (.62, .19, .065), (.74, .15, .055)))]
    spots = patches("spots", head[:1], [B(f"s{i}", p, .13, o2, 0) for i, p in enumerate(((.12, 1.21, .06), (-.14, 1.17, -.14), (.05, 1.14, -.30), (.28, 1.04, -.10)))], o2, .006, blend=0)
    E = bigeyes(head, (0, .68, .02), 27, 8, .10)
    smile = cut("mouth", head, front, [(-.10, .53), (-.05, .485), (0, .475), (.05, .485), (.10, .53)], .018, "#6a150c", None)
    return make("octopus", ["squid"], "Octopus: big round orange head with a smile, eight curling arms with pale suckers.",
                .8, head+arms+cups+[spots, smile], E, head, meat="fish", setting="harbour")

def starfish():
    o, lt, dk = "#f7862a", "#ffc46a", "#d8601a"; cy = .86
    tips = [(math.sin(math.radians(72*i))*.92, cy+math.cos(math.radians(72*i))*.92) for i in range(5)]
    body_ = [B("middle", (0, cy, 0), (.62, .62, .34), o, 0)]
    arms = [S(f"arm{i}", [(0, cy, 0, .22), (x*.5, cy+(y-cy)*.5, 0, .155), (x, y, 0, .085)], o, .10) for i, (x, y) in enumerate(tips)]
    bumps = [B(f"bump{i}_{j}", (x*t, cy+(y-cy)*t, z), .075-.02*j, lt, 0) for i, (x, y) in enumerate(tips) for j, (t, z) in enumerate(((.55, .15), (.75, .115), (.92, .085)))]
    E = eyes(body_, (0, cy+.04, 0), 26, 8, .065, .35)
    smile = cut("mouth", body_, front, [(-.11, cy-.08), (-.055, cy-.13), (0, cy-.14), (.055, cy-.13), (.11, cy-.08)], .018, "#8a2a10", None)
    cheeks = patches("cheek", body_, [patch("l", (.19, cy-.05, .15), (.1, .07, .1)), patch("r", (-.19, cy-.05, .15), (.1, .07, .1))], "#f2606a", .004, blend=0)
    sand = [("Stone", "stone", [B("sand", (0, .02, -.02), (1.45, .24, .55), "#e2cc92", 0)], .9)]
    return plush("starfish", ["sea star"], "Orange plush starfish standing on two arms in a little mound of sand, smiling.", .25, body_+arms+bumps+[cheeks, smile], E, sand, "harbour")

def jellyfish():
    p, p2, lt, wd = "#d870d8", "#a848b8", "#f4c0f0", "#8a5c34"
    bell = [grp("bell", [B("dome", (0, 1.30, 0), (1.0, .82, 1.0), p, 0), box("low", [0, .63, 0], [2, 1.2, 2], p, mode="sub", round=0)])]
    frill = [grp("frill", [ball("f", [0, 0, 0], [.25, .17, .25], lt)], at=[0, 1.25, 0], repeat=rad(12, .43))]
    tent = [grp("tent", [S("t", [(0, 1.30, .0, .075), (.07, 1.0, .04, .055), (-.05, .74, .02, .045), (.04, .46, .05, .032)], p2, 0)], at=[0, 0, 0])]
    tent = [S(f"tent{i}", [(x, 1.28, z, .065), (x*1.25+(.07 if i % 2 else -.07), .98, z*1.25, .050), (x*1.15-(.06 if i % 2 else -.06), .70, z*1.15, .040), (x*1.4, .42+.1*(i % 3), z*1.4, .028)], p2 if i % 2 else p, 0)
            for i, (x, z) in enumerate((.34*math.sin(math.radians(45*i+22)), .34*math.cos(math.radians(45*i+22))) for i in range(8))]
    core = [S("oral", [(0, 1.30, 0, .17), (.05, .90, 0, .13), (-.04, .55, 0, .085), (0, .10, 0, .06)], lt, 0)]
    spots = patches("spots", [bell[0]["children"][0]], [B(f"s{i}", q, .15, lt, 0) for i, q in enumerate(((.18, 1.70, .1), (-.2, 1.66, .14), (0, 1.66, -.25), (.34, 1.52, -.14), (-.33, 1.55, -.1)))], lt, .006, blend=0)
    head = [B("dome", (0, 1.30, 0), (1.0, .82, 1.0), p, 0)]
    E = eyes(head, (0, 1.45, 0), 24, 0, .075, .35)
    smile = cut("mouth", head, front, [(-.085, 1.37), (0, 1.325), (.085, 1.37)], .02, "#5a1a5a", None)
    stand_ = [("Wood", "wood", [cyl("base", [0, .06, 0], .40, .12, wd, round=.2)], .8)]
    return plush("jellyfish", ["jelly fish"], "Plush jellyfish on a wooden stand: purple domed bell with a smiling face, pale frill and wavy trailing arms.",
                 .5, core+bell+frill+tent+[spots, smile], E, stand_, "harbour")

def lobster():
    r, r2, cr = "#e03424", "#a81e14", "#f6b48a"
    carap = [B("carapace", (0, .28, .14), (.46, .36, .66), r, 0), B("head", (0, .32, .45), (.34, .28, .28), r, .04)]
    segs = [B(f"seg{i}", (0, y, z), (w, h, .28), r, .0) for i, (y, z, w, h) in enumerate(((.26, -.24, .42, .31), (.23, -.42, .37, .26), (.20, -.58, .32, .22), (.16, -.73, .27, .18)))]
    fan = [B("telson", (0, .10, -.93), (.22, .10, .36), r, .02), B("fan", (.17, .09, -.89), (.22, .09, .34), r2, .02, rotate=[0, -32, 0], **M)]
    arms = [S("arm", [(.17, .24, .34, .085), (.46, .24, .48, .075), (.46, .26, .72, .085)], r, .015, **M), B("claw", (.46, .28, .93), (.34, .20, .44), r, .03, **M),
            S("finger", [(.55, .28, 1.04, .085), (.56, .28, 1.24, .055), (.47, .28, 1.36, .022)], r, .02, **M), S("thumb", [(.36, .28, 1.04, .065), (.31, .28, 1.20, .040), (.37, .28, 1.30, .022)], r, .015, **M)]
    legs = [S(f"leg{i}", [(.16, .22, z, .055), (.40, .27, z-.03, .046), (.52, .035, z-.08, .034)], r2, .01, **M) for i, z in enumerate((.26, .10, -.06, -.22))]
    feel = [S("feeler", [(.07, .40, .54, .028), (.22, .62, .72, .025), (.48, .66, .62, .022)], r2, .006, **M), S("stalk", [(.09, .38, .52, .05), (.13, .52, .58, .045)], r, .01, **M)]
    orbs = [B("orb", (.135, .545, .595), .13, W, .0, **M), B("pupil", (.14, .555, .65), .072, DARK, .0, **M)]
    smile = cut("mouth", carap[1:], front, [(-.085, .30), (0, .265), (.085, .30)], .016, "#6a150c", None)
    return make("lobster", ["crayfish"], "Red lobster: two big claws held forward, segmented tail with a fan, eight little legs, long feelers and eyes on stalks.",
                .5, carap+segs+fan+arms+legs+feel+orbs+[smile], [], carap+segs[:3], meat="fish", mat="shell", name="Shell", setting="harbour")

TYPES = {f.__name__: f for f in (eagle, swan, peacock, ostrich, koala, raccoon, hedgehog, skunk, moose, beaver, lizard, snail, worm, ant, octopus, starfish, jellyfish, lobster)}
if __name__ == "__main__":
    for t in [a for a in sys.argv[1:] if a in TYPES] or list(TYPES):
        write(TYPES, [t], pack="everyday/props/animals")
