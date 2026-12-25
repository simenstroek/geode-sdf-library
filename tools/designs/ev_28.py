"""Birds, beasts, small creatures, dogs. python tools/designs/ev_28.py [id ...] [cNN]. Facing +Z, on y = 0. Also writes each type.json."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from animal_kit import *
from ev_04 import S, B, M, DARK, IV, eyes, cut
from ev_05 import bird, feathers
from ev_06 import make
from ev_07 import bigeyes

W, PINK = "#f4f2ea", "#e8959c"
DIMS = dict(pigeon=.35, seagull=.55, crow=.45, hawk=.8, pelican=1.3, hummingbird=.16, parakeet=.3, hyena=1.4, walrus=2.6, otter=.8, badger=.8, sloth=.9, orangutan=1.3,
            platypus=.55, gazelle=1.4, yak=2.4, iguana=1.2, scorpion=.25, caterpillar=.25, dragonfly=.2, grasshopper=.16, seahorse=.25, stingray=1.4, shrimp=.2, clam=.5,
            poodle=.9, bulldog=.75, pug=.55)
def wood(shapes): return ("Wood", "wood", shapes, .8)
def stick(n, pts, c="#8a5c34"): return S(n, pts, c, 0)
def beady(hy, hz, hr, az=48, el=12, k=.24): return bigeyes([B("h", (0, hy, hz), 2*hr, "#888888", 0)], (0, hy, hz), az, el, hr*k)
def mk(is_, aka, about, coat, E=(), core=(), **k): return make(is_, aka, about, DIMS[is_], coat, E, list(core), **k)
def legs(n, c, pts, paw=None, pz=.05, ps=None):
    """pts: (x, y, z, r) from the body down, mirrored; paw: colour of a foot under the last point."""
    out = [S(n, pts, c, .02, **M)]
    if paw: x, y, z, r = pts[-1]; out.append(B(n+"_paw", (x, r*.95, z+pz), ps or (r*2.5, r*1.9, r*3.2), paw, .015, **M))
    return out

# ---------------------------------------------------------------- birds
def pigeon():
    g, g2, dk = "#8f9db0", "#b4bfcc", "#3b4252"; hy, hz = .80, .22
    neckc = [S("collar_g", [(0, .60, .16, .128), (0, .68, .20, .108)], "#2f9a7a", .02), S("collar_p", [(0, .55, .14, .148), (0, .60, .16, .130)], "#7a55a8", .02)]
    bars = [B(f"bar{i}", (.243, .47-.015*i, z), (.045, .25, .06), dk, 0, rotate=[35, 0, 0], **M) for i, z in enumerate((-.10, -.22))]
    return bird("pigeon", ["dove"], "Pigeon: plump blue-grey bird with a green and purple neck, two dark wing bars, dark tail tip and pink feet.",
                DIMS["pigeon"], g, [(.47, .13, .19), (.46, -.04, .22), (.46, -.22, .13)], (hy, hz, .11), [(.56, .14, .15), (.70, .20, .10), (hy, hz, .09)],
                beak=("cone", .09, .040, "#5a5560"), legs=dict(x=.10, z=.02, r=.030, c="#e0606a", top=.33), wing=(.195, .49, -.06, .08, .23, .44, 14, g2),
                tail=[feathers("tail", [(0, .46, -.28, .10), (0, .40, -.56, .055)], g), feathers("tailtip", [(0, .41, -.52, .066), (0, .385, -.62, .045)], dk)],
                more=neckc+bars+[B("cere", (0, hy+.02, hz+.112), (.065, .04, .05), W, .005)], eye=(50, 12, .22), meat="poultry", setting=("town",))
def seagull():
    w, g, k = "#fbfaf6", "#9fb0c0", "#24242a"; hy, hz = .86, .24
    tips = [S("wtip", [(.215, .47, -.38, .050), (.17, .50, -.66, .022)], k, .01, **M)]
    return bird("seagull", ["gull", "sea gull"], "Seagull standing on a wooden post: white head and breast, grey wings with black tips, yellow beak with a red dot, yellow webbed feet.",
                DIMS["seagull"], w, [(.50, .14, .19), (.49, -.05, .215), (.50, -.28, .12)], (hy, hz, .12), [(.60, .15, .15), (.74, .21, .11), (hy, hz, .10)],
                beak=("cone", .17, .048, "#f5b81e"), legs=dict(x=.09, z=.0, r=.028, c="#f0a020", top=.34, web=True), wing=(.19, .52, -.06, .075, .22, .52, 8, g),
                tail=[feathers("tail", [(0, .48, -.34, .09), (0, .47, -.58, .035)], w)], more=tips+[B("dot", (.022, hy-.055, hz+.215), .030, "#d8342a", 0, **M)],
                eye=(48, 10, .20), extra=[wood([cyl("post", [0, -.14, .02], .20, .34, "#8a6a48", round=.1), cyl("band", [0, -.05, .02], .212, .05, "#c9b48a")])], meat="poultry", setting=("harbour",))
def crow():
    k, k2, k3 = "#34364a", "#23242f", "#4a4e70"; hy, hz = .82, .22
    return bird("crow", ["raven"], "Black crow: glossy blue-black feathers, heavy dark beak, long tail and grey legs, bright eyes.",
                DIMS["crow"], k, [(.48, .13, .18), (.46, -.04, .21), (.45, -.22, .12)], (hy, hz, .12), [(.56, .14, .14), (.70, .20, .11), (hy, hz, .10)],
                beak=("cone", .17, .062, "#5b5e68"), legs=dict(x=.10, z=.03, r=.030, c="#6a6a72", top=.33), wing=(.19, .50, -.06, .08, .23, .50, 14, k3),
                tail=[feathers("tail", [(0, .45, -.26, .10), (0, .34, -.62, .060)], k2)], eye=None, extra_eyes=beady(hy, hz, .12, 50, 14, .22), meat="poultry", setting=("farm",))
def hawk():
    br, br2, cr, rd, y = "#7a4a28", "#56331c", "#ead9b4", "#b5522a", "#f5b81e"; hy, hz = .93, .19
    breast = [B("breast", (0, .57, .20), (.29, .40, .18), cr, .03)]
    ticks = [B(f"tick{i}", (x, yy, .295-abs(x)*.28), (.030, .065, .045), br, 0) for i, (x, yy) in enumerate(((-.055, .66), (.03, .68), (-.02, .59), (.065, .58), (-.075, .52), (.02, .49), (.075, .47)))]
    return bird("hawk", ["falcon", "bird of prey"], "Hawk on a stump: brown back and folded wings, cream speckled breast, rust-red tail, hooked yellow beak and big yellow feet.",
                DIMS["hawk"], br, [(.56, .09, .19), (.47, -.04, .21), (.36, -.18, .13)], (hy, hz, .13), [(.66, .11, .16), (.82, .17, .12), (hy, hz, .11)],
                beak=("hook", .09, .055, y), legs=dict(x=.10, z=.03, r=.038, c=y, top=.34, toe=.14, skin=True), wing=(.19, .55, -.08, .085, .26, .52, 34, br2),
                tail=[feathers(f"tail{i}", [(x*.4, .38, -.22, .08), (x, .22, -.42, .065), (x*1.5, .09, -.55, .035)], rd) for i, x in enumerate((0, .07, -.07))],
                more=breast+ticks+[B("brow", (.075, hy+.055, hz+.075), (.09, .04, .09), br2, .0, **M)], eye=(46, 8, .22),
                extra=[wood([cyl("stump", [0, -.11, .02], .24, .28, "#8a6038", round=.15), cyl("top", [0, .025, .02], .20, .03, "#c99a62")])], meat="poultry", setting=("forest",))
def pelican():
    w, w2, o, p, k = "#fbf9f2", "#e6e2d6", "#f49a1e", "#f7c83a", "#2c2a30"; hy, hz = 1.12, .12
    bill = [S("upper", [(0, hy-.01, hz+.08, .052), (0, hy-.12, hz+.34, .045), (0, hy-.24, hz+.58, .030)], o, .01), B("hook", (0, hy-.27, hz+.60), .065, "#d8602a", .01),
            S("pouch", [(0, hy-.08, hz+.07, .060), (0, hy-.22, hz+.24, .105), (0, hy-.28, hz+.42, .055), (0, hy-.26, hz+.56, .022)], p, .03)]
    return bird("pelican", ["water bird", "pouch bird"], "White pelican: huge orange bill with a yellow throat pouch, long curved neck, black wing tips, short orange legs and webbed feet.",
                DIMS["pelican"], w, [(.52, .12, .23), (.50, -.10, .27), (.52, -.34, .16)], (hy, hz, .11), [(.62, .16, .17), (.82, .04, .09), (1.00, .03, .08), (hy, hz, .09)],
                legs=dict(x=.13, z=.02, r=.045, c=o, top=.34, web=True), wing=(.245, .56, -.10, .09, .28, .54, 10, w2),
                tail=[feathers("tail", [(0, .52, -.42, .09), (0, .52, -.64, .035)], w)], more=[S("wtip", [(.265, .50, -.42, .065), (.20, .48, -.70, .025)], k, .01, **M), feathers("tuft", [(0, hy+.09, hz-.03, .035), (0, hy+.16, hz-.14, .022)], w, .01)],
                horn=bill, eye=(64, 24, .22), meat="poultry", setting=("harbour",))
def hummingbird():
    g, g2, r, w = "#17a866", "#0f7a58", "#e2244a", "#eef0e6"; hy, hz = .94, .12
    wings = [grp("wing", [S("w", [(0, 0, 0, .070), (.20, .18, -.07, .058), (.40, .34, -.18, .022)], g2, .02), S("w2", [(.02, -.02, -.04, .050), (.18, .08, -.16, .040), (.30, .14, -.28, .022)], g2, .02)], at=[.09, .80, -.04], **M)]
    flower = [S("stem", [(0, .04, .06, .040), (0, .34, .02, .034), (0, .52, -.06, .034)], "#3f8f30", .0), B("leaf", (.14, .20, .06), (.30, .05, .15), "#54a83a", .0, rotate=[0, 0, 25])]
    head = [B("throat", (0, hy-.075, hz+.045), (.15, .11, .14), r, .02), B("belly", (0, .66, .075), (.17, .24, .16), w, .03)]
    petals = [B(f"petal{i}", (.13*math.cos(a), .54, -.06+.13*math.sin(a)), (.17, .06, .10), "#ff6fae", .0, rotate=[0, -math.degrees(a), 0]) for i, a in enumerate(math.radians(q) for q in range(0, 360, 60))]
    return bird("hummingbird", ["humming bird"], "Tiny green hummingbird with a ruby throat and long thin beak, wings raised, resting on a pink flower.",
                DIMS["hummingbird"], g, [(.74, .03, .11), (.68, -.05, .12), (.62, -.14, .07)], (hy, hz, .10), None, wing=None,
                horn=[S("beak", [(0, hy-.01, hz+.08, .030), (0, hy-.03, hz+.42, .022)], "#2a2626", 0)],
                tail=[feathers(f"tail{i}", [(0, .63, -.14, .055), (x, .50, -.34, .030)], g2) for i, x in enumerate((-.07, 0, .07))], more=wings+head, eye=(58, 12, .24),
                extra=[("Plant", "plant", flower, .8), ("Flower", "flower", petals+[B("heart", (0, .545, -.06), (.17, .08, .17), "#ffd23c", 0)], .7)], meat="poultry", setting=("garden",))
def parakeet():
    g, y, k, bl = "#48b83c", "#ffe04a", "#2a2a30", "#2a62c8"; hy, hz = .69, .13
    face_ = [B("face", (0, hy, hz+.02), .27, y, 0)]
    bars = [B(f"bar{i}", (0, hy+.075-.055*i, hz-.11-.012*i), (.24, .020, .10), k, 0) for i in range(3)]
    cheek = [B("cheek", (.106, hy-.085, hz+.075), (.05, .065, .065), bl, 0, **M)]+[B(f"dot{i}", (x, hy-.095, hz+.092), .036, k, 0, **M) for i, x in enumerate((.05,))]
    wbars = [B(f"wbar{i}", (.185, .45-.04*i, -.07-.05*i), (.055, .030, .22), k, 0, rotate=[35, 0, 0], **M) for i in range(3)]
    return bird("parakeet", ["budgie", "budgerigar"], "Budgie on a wooden perch: yellow face with blue cheek patches, black barred head and wings, green belly and long blue tail.",
                DIMS["parakeet"], g, [(.42, .08, .14), (.36, -.02, .16), (.28, -.14, .08)], (hy, hz, .13), [(.48, .09, .13), (hy-.08, hz, .11)],
                beak=("hook", .03, .045, "#d8b060"), legs=dict(x=.08, z=.02, r=.028, c="#b08a90", top=.27, toe=.085), wing=(.145, .42, -.06, .07, .19, .40, 34, "#8cc43a"),
                tail=[feathers("tail", [(0, .28, -.14, .07), (0, .08, -.34, .048), (0, -.12, -.46, .026)], bl)], more=face_+bars+cheek, eye=(52, 14, .19),
                extra=[wood([cyl("perch", [0, -.025, .02], .05, .60, "#b98a52", axis="x"), cyl("post", [0, -.20, -.0], .045, .34, "#8a5c34"), cyl("base", [0, -.39, 0], .24, .08, "#8a5c34", round=.2)])], meat="poultry", setting=("home",))

# ---------------------------------------------------------------- beasts
def dog_face(hy, hz): return (0, hy, hz)
def smile_(coat, y, w, c="#2a2024", t=.016): return cut("mouth", coat, front, [(-w, y+w*.25), (-w*.5, y), (0, y+w*.12), (w*.5, y), (w, y+w*.25)], t, c, None)

def hyena():
    c, dk, lt = "#c2a06a", "#4a382a", "#e0c89a"
    body_ = [S("body", [(0, .98, .34, .30), (0, .92, .0, .28), (0, .76, -.40, .23)], c, 0)]
    neck = [S("neck", [(0, 1.00, .38, .24), (0, 1.22, .66, .17)], c, .08), B("head", (0, 1.30, .76), (.42, .36, .38), c, .05)]
    snout = [S("snout", [(0, 1.25, .86, .13), (0, 1.19, 1.08, .085)], dk, .03)]
    ears = [S("ear", [(.14, 1.42, .70, .09), (.23, 1.62, .66, .060)], c, .02, **M), B("earin", (.21, 1.57, .725), (.07, .13, .04), dk, .0, rotate=[0, 0, -25], **M)]
    lg = legs("fl", c, [(.19, .90, .34, .14), (.20, .52, .40, .085), (.20, .12, .42, .065)], dk)+legs("hl", c, [(.17, .76, -.36, .16), (.21, .48, -.26, .09), (.20, .28, -.48, .065), (.20, .12, -.42, .058)], dk)
    mane = [S("mane", [(0, 1.45, .66, .050), (0, 1.36, .42, .075), (0, 1.25, .14, .060), (0, 1.14, -.14, .030)], dk, .03)]
    tl = [S("tail", [(0, .84, -.56, .07), (0, .68, -.74, .085), (0, .50, -.78, .040)], c, .03), B("tuft", (0, .50, -.78), (.15, .22, .15), dk, .03)]
    g = np.random.default_rng(3)
    spots = patches("spots", body_+lg[:1], [B(f"s{i}", (.26, float(y), float(z)), (.24, float(d), float(d)), dk, 0, **M) for i, (z, y, d) in enumerate(((.24, 1.04, .12), (.06, .90, .10), (-.14, 1.02, .11), (-.30, .82, .12), (.14, .76, .09), (-.08, .76, .08), (-.44, .68, .09), (.34, .86, .08)))], dk, .006, blend=0)
    chest = [B("muzzle_top", (0, 1.27, .93), (.16, .10, .22), lt, .02)]
    nose = [B("nose", (0, 1.215, 1.16), (.11, .09, .08), "#1c1616", .01), smile_(snout, 1.145, .07, "#f0dcc0", .014)]
    E = bigeyes(neck[1:], (0, 1.30, .76), 36, 14, .058)
    coat = body_+neck+snout+ears+lg+mane+tl+[spots]+chest+nose
    return mk("hyena", ["hyaena", "laughing hyena"], "Spotted hyena: tawny coat with dark spots, high shoulders sloping to low hips, big rounded ears, stiff mane and dark muzzle.", coat, E, body_, mat="fur", name="Fur", setting="forest", thick=.04)
def walrus():
    c, c2, d, iv = "#a06a52", "#d9a488", "#6e4638", "#f6efd8"
    body_ = [S("body", [(0, .68, .34, .40), (0, .48, -.02, .46), (0, .30, -.44, .32), (0, .16, -.86, .13)], c, 0)]
    head = [S("neck", [(0, .68, .34, .38), (0, 1.04, .55, .27)], c, .10), B("head", (0, 1.14, .60), (.58, .48, .50), c, .06)]
    pads = [B("pad", (.125, 1.02, .84), (.30, .24, .22), c2, .02, **M)]
    dots_ = [B(f"d{i}", (x, y, .945-abs(x-.125)*.30), .032, d, 0, **M) for i, (x, y) in enumerate(((.08, 1.03), (.15, 1.06), (.21, 1.01), (.13, .97)))]
    tusk = [S("tusk", [(.10, .98, .86, .058), (.12, .70, .96, .045), (.11, .42, .96, .022)], iv, 0, **M)]
    flip = [S("arm", [(.30, .50, .28, .15), (.46, .22, .46, .11), (.54, .09, .56, .08)], c, .05, **M), B("hand", (.57, .055, .60), (.42, .11, .28), d, .03, rotate=[0, -35, 0], **M),
            B("hind", (.18, .06, -1.02), (.24, .11, .40), d, .03, rotate=[0, -30, 0], **M)]
    nose = [B("nose", (0, 1.13, .875), (.13, .08, .08), d, .01)]
    E = eyes(body_+head, (0, 1.17, .60), 36, 14, .048, .35)
    coat = body_+head+flip+pads+dots_+nose
    return mk("walrus", ["tusked seal", "walruses"], "Walrus propped on its front flippers: big brown body, wide whiskery muzzle pads, two long white tusks, small eyes, tail flippers.", coat, E, body_, mat="skin", horn=tusk, setting="harbour", thick=.045)
def otter():
    c, c2, dk = "#7a4a2c", "#e4c49c", "#4c2e1c"
    body_ = [S("body", [(0, .42, -.08, .30), (0, .80, .0, .235), (0, 1.14, .04, .17)], c, 0)]
    head = [B("head", (0, 1.34, .10), (.46, .38, .40), c, .08), B("cheek", (.085, 1.25, .26), (.20, .15, .16), c2, .03, **M), B("chin", (0, 1.20, .22), (.18, .10, .14), c2, .03)]
    ears = [B("ear", (.21, 1.47, .06), (.12, .12, .07), dk, .015, **M)]
    belly = patches("belly", body_, [B("u", (0, .78, .28), (.30, .96, .32), c2, 0)], c2, .006)
    arms = [S("arm", [(.19, 1.00, .06, .085), (.24, .82, .22, .065), (.08, .80, .30, .055)], c, .02, **M), B("paw", (.075, .80, .32), (.11, .10, .10), dk, .01, **M)]
    hind = [B("thigh", (.22, .26, .02), (.26, .38, .40), c, .05, **M), B("foot", (.23, .055, .26), (.19, .11, .34), dk, .02, **M)]
    tl = [S("tail", [(0, .30, -.26, .15), (.08, .09, -.56, .09), (.30, .06, -.72, .06), (.52, .05, -.66, .030)], c, .04)]
    nose = [B("nose", (0, 1.305, .345), (.11, .075, .07), "#1c1414", .008), smile_(head, 1.21, .07, t=.013)]
    wh = [S(f"whisker{i}", [(.10, 1.27-.03*i, .32, .022), (.29, 1.28-.06*i, .30, .022)], "#f4f0e6", 0, **M) for i in range(2)]
    clam_ = [B("shellfish", (0, .80, .36), (.17, .13, .08), "#e8c9a8", .0)]
    E = eyes(head[:1], (0, 1.34, .10), 30, 16, .045, .3)
    return mk("otter", ["river otter", "sea otter"], "Otter sitting up on its hind legs holding a shell: sleek brown fur, cream face and belly, small ears, whiskers and a long thick tail.",
              body_+head+ears+[belly]+arms+hind+tl+nose, E, body_, mat="fur", name="Fur", extra=[("Hair", "hair", wh, .6), ("Shell", "shell", clam_, .4)], setting="forest")
def badger():
    g, k, w = "#8b8a8e", "#26242a", "#f4f2ec"
    body_ = [S("body", [(0, .52, .22, .28), (0, .55, -.10, .36), (0, .50, -.42, .29)], g, 0)]
    head = [S("head", [(0, .62, .42, .25), (0, .53, .72, .13), (0, .48, .90, .065)], w, .05)]
    stripes = patches("stripes", head, [S("st", [(.10, .54, .92, .045), (.15, .70, .62, .085), (.20, .78, .30, .12)], k, 0, **M)], k, .008, blend=0)
    ears = [B("ear", (.20, .85, .42), (.14, .15, .09), k, .01, **M), B("eartip", (.205, .885, .455), (.085, .085, .05), w, 0, **M)]
    lg = legs("fl", k, [(.21, .46, .24, .12), (.25, .14, .32, .085)], "#1c1a1e", .06)+legs("hl", k, [(.22, .46, -.36, .14), (.26, .14, -.40, .09)], "#1c1a1e", .07)
    tl = [S("tail", [(0, .52, -.62, .11), (0, .48, -.82, .08), (0, .46, -.92, .03)], g, .03), B("tip", (0, .47, -.86), .13, w, .02)]
    claws = [S(f"claw{i}", [(.25+dx, .06, .47, .026), (.25+dx*1.2, .035, .55, .022)], "#e8dcc0", 0, **M) for i, dx in enumerate((-.06, 0, .06))]
    nose = [B("nose", (0, .50, .955), (.10, .085, .07), "#171418", .008)]
    E = bigeyes(head, (0, .62, .55), 42, 24, .040)
    return mk("badger", ["brock", "badgers"], "Badger: low stocky grey body, white face with two broad black stripes, black legs with digging claws, short white-tipped tail.",
              body_+head+[stripes]+ears+lg+tl+nose, E, body_, mat="fur", name="Fur", horn=claws, setting="forest")
def sloth():
    c, c2, dk, bk = "#9a8260", "#e2cfa8", "#54402c", "#7a5230"
    body_ = [S("body", [(0, .66, -.36, .24), (0, .56, -.02, .28), (0, .70, .34, .22)], c, 0)]
    head = [B("head", (0, .80, .58), (.48, .42, .42), c, .06), B("face", (0, .79, .72), (.36, .30, .20), c2, .02)]
    mask = [S("mask", [(.045, .83, .815, .034), (.14, .79, .80, .044), (.21, .76, .72, .034)], dk, .01, **M)]
    arms = [S("arm", [(.17, .68, .36, .11), (.30, 1.00, .42, .08), (.17, 1.36, .34, .065)], c, .03, **M), S("leg", [(.15, .66, -.34, .13), (.31, .98, -.44, .09), (.17, 1.36, -.38, .070)], c, .03, **M)]
    claws = [S(f"claw{i}{j}", [(.15, 1.38, z+dz, .030), (.05, 1.50, z+dz, .030), (-.075, 1.45, z+dz, .022)], "#e8dcc0", 0, **M) for i, z in enumerate((.34, -.38)) for j, dz in enumerate((-.045, .045))]
    nose = [B("nose", (0, .775, .835), (.11, .075, .06), "#3a2a20", .008), smile_(head[1:], .715, .065, "#54402c", .014)]
    E = eyes(head+mask, (0, .80, .66), 30, 8, .036, .2, c="#0c0a0a")
    tree = [cyl("branch", [0, 1.43, 0], .085, 1.50, bk, axis="z"), cyl("post", [0, .72, -.82], .09, 1.50, bk), stick("fork", [(0, 1.10, -.82, .06), (0, 1.40, -.62, .055)], bk), cyl("base", [0, .05, -.46], .44, .10, "#6e4626", round=.2)]
    leaves = [B(f"leaf{i}", p, (.28, .06, .15), "#4f9a3c", .0, rotate=[0, a, b]) for i, (p, a, b) in enumerate((((.14, 1.51, .72), 20, 25), ((-.13, 1.50, .70), -30, -25), ((.12, 1.53, -.70), 60, 20), ((-.14, 1.52, -.82), -10, -30)))]
    return mk("sloth", ["tree sloth", "sloths"], "Smiling sloth hanging upside down below a branch by its long curved claws, pale face with dark eye stripes.",
              body_+head+mask+arms+nose, E, body_, mat="fur", name="Fur", horn=claws, extra=[wood(tree), ("Leaf", "leaf", leaves, .8)], setting="forest")
def orangutan():
    o, o2, sk, dk = "#d2641e", "#b04c12", "#8a5a48", "#3c2620"
    body_ = [S("body", [(0, .46, -.08, .34), (0, .84, -.04, .36), (0, 1.08, .0, .25)], o, 0)]
    head = [B("head", (0, 1.38, .08), (.50, .50, .44), o, .06)]
    face_ = [B("pad", (.20, 1.30, .18), (.24, .42, .18), sk, .03, **M), B("face", (0, 1.34, .24), (.34, .34, .18), "#a8705a", .02), B("muzzle", (0, 1.23, .31), (.32, .23, .20), "#c89478", .03)]
    hairs_ = [S("tuft", [(0, 1.60, .08, .055), (.04, 1.72, .02, .025)], o2, .02), S("beard", [(0, 1.14, .20, .09), (0, .99, .27, .030)], o, .03)]
    arms = [S("arm", [(.30, .98, -.02, .15), (.52, .66, .10, .11), (.46, .16, .34, .085)], o, .04, **M), B("hand", (.45, .065, .42), (.19, .13, .27), dk, .03, **M)]
    lg = [S("leg", [(.18, .40, -.06, .18), (.36, .36, .22, .12), (.18, .11, .40, .08)], o, .04, **M), B("foot", (.15, .065, .46), (.16, .13, .24), dk, .03, **M)]
    fringe = [S(f"fringe{i}", [(.42+.03*i, .82-.14*i, .0, .07), (.55+.02*i, .62-.14*i, -.04, .022)], o2, .02, **M) for i in range(3)]
    belly = patches("belly", body_, [B("u", (0, .72, .32), (.38, .56, .30), "#c98a60", 0)], "#c98a60", .006)
    nose = [B("nostril", (.028, 1.265, .41), (.035, .028, .03), dk, 0, **M), smile_(face_[2:], 1.18, .09, "#4a2a22", .015)]
    E = eyes(head+face_[1:2], (0, 1.38, .18), 20, 6, .040, .25)
    return mk("orangutan", ["ape"], "Sitting orangutan: shaggy orange fur, very long arms resting on the ground, wide cheek pads, gentle face.",
              body_+head+face_+hairs_+arms+lg+fringe+[belly]+nose, E, body_, mat="fur", name="Fur", setting="forest")
def platypus():
    br, br2, bill, dk = "#6e4830", "#b89470", "#4a4a56", "#35323c"
    body_ = [S("body", [(0, .25, .26, .19), (0, .29, -.06, .27), (0, .23, -.42, .18)], br, 0)]
    head = [B("head", (0, .30, .44), (.36, .30, .34), br, .06)]
    bill_ = [B("bill", (0, .24, .75), (.32, .09, .42), bill, .0), B("billroot", (0, .27, .59), (.28, .14, .12), dk, .02), B("nare", (.045, .285, .87), (.035, .03, .04), "#1c1a20", 0, **M)]
    tl = [B("tail", (0, .14, -.78), (.40, .12, .60), "#503424", .02), S("troot", [(0, .22, -.48, .11), (0, .16, -.66, .08)], br, .04)]
    hatch = [cut("hatch%d" % i, tl[:1], over, [(-.15, z), (0, z-.04), (.15, z)], .016, "#2e1c12", None) for i, z in enumerate((-.70, -.82, -.94))]
    lg = []
    for n, z in (("f", .28), ("h", -.30)):
        lg += [S(n+"leg", [(.17, .22, z, .085), (.31, .07, z+.06, .055)], br, .02, **M), B(n+"web", (.36, .035, z+.13), (.24, .06, .22), dk, .01, rotate=[0, -30, 0], **M)]
        lg += [S(f"{n}toe{j}", [(.34, .04, z+.11, .035), (.36+dx, .03, z+.27-abs(dx)*.3, .022)], dk, .01, **M) for j, dx in enumerate((-.06, .03, .11))]
    belly = patches("belly", body_+head, [B("u", (0, .08, .08), (.50, .22, .90), br2, 0)], br2, .006)
    E = bigeyes(head, (0, .30, .44), 38, 30, .042)
    return mk("platypus", ["duckbill"], "Platypus: brown furry body, broad dark duck bill, flat paddle tail and webbed feet.",
              body_+head+bill_+tl+hatch+lg+[belly], E, body_, mat="fur", name="Fur", setting="forest", thick=.03)
def gazelle():
    c, w, k, hn = "#d09450", "#f8f2e4", "#3a2a20", "#5a4632"
    body_ = [S("body", [(0, 1.06, .26, .22), (0, 1.04, -.02, .22), (0, 1.09, -.34, .21)], c, 0)]
    neck = [S("neck", [(0, 1.10, .32, .16), (0, 1.46, .55, .085), (0, 1.68, .62, .085)], c, .06), B("head", (0, 1.72, .65), (.24, .24, .26), c, .03), S("snout", [(0, 1.70, .72, .095), (0, 1.60, .93, .050)], c, .03)]
    ears = [S("ear", [(.09, 1.80, .58, .040), (.21, 1.95, .53, .062), (.29, 2.04, .50, .022)], c, .02, **M)]
    lg = legs("fl", c, [(.13, 1.00, .28, .09), (.135, .60, .33, .048), (.135, .10, .33, .034)], k, .02, (.09, .11, .13))+legs("hl", c, [(.12, 1.02, -.32, .12), (.15, .70, -.22, .065), (.14, .46, -.46, .042), (.14, .10, -.40, .034)], k, .02, (.09, .11, .13))
    belly = patches("belly", body_, [B("u", (0, .82, -.02), (.6, .24, 1.0), w, 0), B("rump", (0, 1.04, -.56), (.34, .40, .22), w, 0)], w, .006)
    stripe = patches("stripe", body_, [S("st", [(.20, 1.00, .30, .045), (.23, .96, 0, .050), (.20, 1.00, -.30, .045)], k, 0, **M)], k, .011, blend=0)
    face_ = [S("eyestripe", [(.09, 1.75, .72, .022), (.055, 1.65, .875, .022)], k, .008, **M), B("muzzle", (0, 1.60, .93), (.11, .10, .10), w, .01)]
    tl = [S("tail", [(0, 1.14, -.52, .045), (0, .92, -.60, .030)], k, .02)]
    horns = [S("horn", [(.055, 1.82, .63, .040), (.12, 2.08, .55, .032), (.14, 2.30, .50, .026), (.10, 2.46, .55, .022)], hn, 0, **M)]+[B(f"ring{i}", (x, y, z), (.085, .030, .085), hn, 0, **M) for i, (x, y, z) in enumerate(((.072, 1.90, .61), (.092, 1.98, .583), (.112, 2.06, .557)))]
    nose = [B("nose", (0, 1.61, .985), (.065, .05, .04), "#2a1c18", .006)]
    E = eyes(neck[1:2], (0, 1.73, .65), 56, 10, .040, .3)
    return mk("gazelle", ["antelope"], "Gazelle: slim tan antelope with a white belly and rump, dark side stripe, long thin legs and ridged curving horns.",
              body_+neck+ears+lg+[belly, stripe]+face_+tl+nose, E, body_, meat="venison", mat="fur", name="Fur", horn=horns, setting="forest", thick=.03)
def yak():
    c, dk, lt, hn = "#5a3a28", "#38241a", "#c9ae8a", "#e8ddc0"
    body_ = [S("body", [(0, 1.02, .28, .42), (0, .96, -.06, .44), (0, .98, -.52, .36)], c, 0), B("hump", (0, 1.34, .24), (.56, .42, .56), c, .12)]
    head = [S("neck", [(0, 1.14, .46, .30), (0, 1.08, .78, .22)], c, .08), B("head", (0, 1.06, .88), (.44, .44, .36), c, .04), S("snout", [(0, 1.02, .96, .17), (0, .88, 1.14, .12)], c, .04)]
    muzzle = [B("muzzle", (0, .87, 1.20), (.27, .19, .14), lt, .02), B("nostril", (.065, .89, 1.265), (.05, .04, .03), "#2a1a14", 0, **M), smile_([B("m", (0, .87, 1.20), (.27, .19, .14), lt, 0)], .83, .07, "#4a3022", .015)]
    ears = [B("ear", (.29, 1.18, .80), (.20, .10, .11), c, .02, rotate=[0, 0, -15], **M)]
    horns = [S("horn", [(.15, 1.25, .84, .080), (.44, 1.36, .84, .062), (.54, 1.58, .86, .044), (.45, 1.76, .90, .022)], hn, 0, **M)]
    lg = legs("fl", dk, [(.28, .80, .34, .16), (.28, .14, .38, .10)], "#1e1612", .02, (.23, .17, .27))+legs("hl", dk, [(.26, .80, -.50, .17), (.27, .40, -.56, .11), (.27, .14, -.50, .095)], "#1e1612", .02, (.23, .17, .27))
    skirt = [S(f"lock{i}_{j}", [(x, .92, z, .13), (x*1.06, .62, z, .10), (x*1.04, .34+.05*(j % 2), z+.02, .028)], dk if j % 2 else c, .04, **M) for i, x in enumerate((.34,)) for j, z in enumerate((.34, .18, .02, -.14, -.30, -.46))]
    fore = [S(f"forelock{i}", [(x, 1.30, .94, .075), (x*1.3, 1.14, 1.06, .030)], dk, .02) for i, x in enumerate((-.08, 0, .08))]
    beard = [S("beard", [(0, .92, .86, .15), (0, .58, .84, .030)], dk, .05)]
    tl = [S("tail", [(0, 1.14, -.82, .08), (0, .92, -1.00, .17), (0, .48, -.98, .05)], dk, .03)]
    E = bigeyes(head[1:2], (0, 1.08, .88), 36, 8, .052)
    return mk("yak", ["ox"], "Yak: huge shaggy brown ox with a shoulder hump, long hair hanging to the knees, wide up-curved horns and a bushy tail.",
              body_+head+muzzle+ears+lg+skirt+fore+beard+tl, E, body_[:1], meat="beef", mat="fur", name="Fur", horn=horns, setting="mountain", thick=.045)
def iguana():
    g, g2, dk, y = "#5cac3c", "#8cc848", "#2e6a2a", "#e8c84a"
    body_ = [S("body", [(0, .36, .28, .17), (0, .34, .0, .21), (0, .28, -.34, .14)], g, 0)]
    head = [S("neck", [(0, .38, .34, .15), (0, .52, .52, .13)], g, .05), B("head", (0, .56, .62), (.30, .26, .34), g, .03), S("snout", [(0, .55, .70, .11), (0, .52, .88, .075)], g, .02)]
    flap = [S("dewlap", [(0, .46, .72, .035), (0, .28, .56, .060), (0, .26, .40, .035)], y, .03), B("plate", (.13, .49, .62), (.06, .13, .13), "#bcd8a0", .01, **M)]
    spikes = [S(f"spike{i}", [(0, yy-.04, z, .040), (0, yy+h, z-.04, .022)], y if i < 2 else dk, 0) for i, (yy, z, h) in enumerate(((.68, .66, .08), (.69, .55, .11), (.62, .42, .14), (.55, .29, .15), (.55, .15, .15), (.55, .0, .14), (.51, -.14, .13), (.45, -.27, .11), (.38, -.40, .09)))]
    tl = [S("tail", [(0, .28, -.38, .12), (.04, .14, -.72, .085), (.24, .06, -1.02, .055), (.54, .045, -1.08, .040), (.74, .04, -.90, .022)], g, .02)]
    bands = patches("bands", tl, [B(f"b{i}", p, (.11, .5, .11), dk, 0) for i, p in enumerate(((.02, .14, -.68), (.11, .10, -.89), (.29, .06, -1.05), (.52, .05, -1.09)))], dk, .007, blend=0)
    lg = []
    for n, z, dz in (("f", .26, .12), ("h", -.28, -.06)):
        lg += [S(n+"leg", [(.14, .32, z, .085), (.36, .24, z-dz*.3, .060), (.40, .045, z+dz, .045)], g, .02, **M)]
        lg += [S(f"{n}toe{j}", [(.40, .04, z+dz, .032), (.40+dx, .025, z+dz+dzz, .022)], dk, .01, **M) for j, (dx, dzz) in enumerate(((-.05, .13), (.05, .13), (.13, .06)))]
    E = bigeyes(head[1:2], (0, .56, .62), 52, 18, .055)
    nose = [smile_(head[2:], .50, .06, dk, .014)]
    return mk("iguana", ["lizard", "green iguana"], "Green iguana: crest of spikes down its back, yellow throat flap, splayed clawed legs and a long banded tail.",
              body_+head+flap+spikes+tl+[bands]+lg+nose, E, body_, mat="skin", setting="forest", thick=.03)

# ---------------------------------------------------------------- small creatures
def scorpion():
    c, c2, dk = "#c8781e", "#9a5412", "#5a2e0a"
    body_ = [B(f"seg{i}", (0, .24, z), (w, .24, .30), c if i % 2 else "#d88a2a", .0) for i, (z, w) in enumerate(((.34, .50), (.12, .56), (-.10, .52), (-.30, .42)))]
    arms = [S("arm", [(.16, .24, .42, .075), (.50, .28, .50, .065), (.48, .26, .80, .075)], c, .01, **M), B("claw", (.48, .26, .94), (.30, .18, .34), c2, .02, **M),
            S("finger", [(.55, .26, 1.02, .075), (.57, .26, 1.20, .050), (.49, .26, 1.34, .022)], c2, .02, **M), S("thumb", [(.39, .26, 1.02, .060), (.35, .26, 1.18, .040), (.42, .26, 1.28, .022)], c2, .015, **M)]
    lg = [S(f"leg{i}", [(.18, .22, z, .060), (.50, .36, z+dz*.5, .045), (.70, .035, z+dz, .030)], c2, .01, **M) for i, (z, dz) in enumerate(((.24, .16), (.08, .04), (-.08, -.10), (-.22, -.24)))]
    tl = [B(f"tail{i}", p, d, c if i % 2 else c2, .01) for i, (p, d) in enumerate((((0, .30, -.46), .25), ((0, .45, -.62), .23), ((0, .66, -.68), .21), ((0, .86, -.62), .19), ((0, 1.00, -.46), .18)))]
    sting = [B("bulb", (0, 1.04, -.28), (.18, .18, .24), c, .01), S("sting", [(0, 1.04, -.18, .055), (0, .98, -.04, .030), (0, .86, .02, .022)], dk, .0)]
    E = beady(.34, .40, .13, 24, 40, .42)
    return mk("scorpion", ["scorpio", "scorpions"], "Scorpion: orange armoured segments, two big pincers held forward, eight legs and a tail curled over its back with a sting.",
              body_+arms+lg+tl+sting+[smile_(body_[:1], .22, .08, dk, .018)], E, body_, mat="shell", name="Shell", setting="desert", thick=.035)
def caterpillar():
    g, g2, y, k = "#6cbc38", "#9ad84a", "#ffd23c", "#3a2a22"
    seg = [B(f"seg{i}", (x, h, z), .40, g if i % 2 else g2, .02) for i, (x, h, z) in enumerate(((0, .24, .30), (.05, .28, .02), (.03, .34, -.26), (-.05, .28, -.54), (-.08, .23, -.80), (-.05, .20, -1.02)))]
    head = [B("head", (0, .52, .58), .54, "#8ed040", .03)]
    spots = [B(f"spot{i}", (x, h+.19, z), (.13, .07, .13), y, 0) for i, (x, h, z) in enumerate(((0, .24, .30), (.05, .28, .02), (.03, .34, -.26), (-.05, .28, -.54), (-.08, .23, -.80), (-.05, .20, -1.02)))]
    feet = [B(f"foot{i}_{s}", (x+s*.13, max(.12, h-.08)/2, z), (.13, max(.12, h-.08), .15), k, .02) for i, (x, h, z) in enumerate(((0, .24, .30), (.05, .28, .02), (.03, .34, -.26), (-.05, .28, -.54), (-.08, .23, -.80), (-.05, .20, -1.02))) for s in (-1, 1)]
    ant_ = [S("feeler", [(.11, .74, .58, .035), (.17, .96, .60, .028), (.27, 1.04, .66, .025)], k, .006, **M), B("knob", (.28, 1.045, .665), .11, "#e8502a", .006, **M)]
    cheek = [B("cheek", (.16, .43, .79), (.11, .08, .06), "#f08a80", .005, **M)]
    E = bigeyes(head, (0, .52, .58), 24, 14, .085)
    return mk("caterpillar", ["grub", "inchworm"], "Friendly green caterpillar: a chain of round segments with yellow spots and little feet, big smiling head with red-tipped feelers.",
              seg+head+spots+feet+ant_+cheek+[smile_(head, .39, .09, "#2e5a1a", .018)], E, seg, mat="skin", setting="garden", thick=.04)
def dragonfly():
    bl, bl2, dk, wg = "#1e86d8", "#14b8b0", "#173a5a", "#cdeef8"
    reed = [cyl("reed", [0, .42, 0], .05, .84, "#6a9a3a"), B("tip", (0, .84, 0), .11, "#6a9a3a", 0), S("blade", [(0, .10, .0, .045), (.14, .42, .05, .040), (.26, .60, .08, .022)], "#54a83a", 0), cyl("foot", [0, .03, 0], .30, .06, "#8d8a82", round=.2)]
    th = [B("thorax", (0, .99, .06), (.26, .26, .38), bl, .0), B("head", (0, 1.04, .34), (.26, .22, .22), dk, .02)]
    abd = [B(f"seg{i}", (0, .99, -.20-.16*i), (.16-.01*i, .16-.01*i, .22), bl if i % 2 else bl2, .0) for i in range(6)]
    eyes_ = [B("bigeye", (.115, 1.09, .38), .19, "#3ad06a", 0, **M), B("pupil", (.15, 1.115, .45), .07, DARK, 0, **M), B("glint", (.155, 1.145, .475), .03, W, 0, **M)]
    lg = [S(f"leg{i}", [(.07, .94, z, .028), (.20, .90, z+dz, .024), (.04, .78, dz*.3, .022)], dk, .0, **M) for i, (z, dz) in enumerate(((.16, .10), (.06, .0), (-.04, -.08)))]
    wings = []
    for n, z, a, ln in (("f", .14, -8, .94), ("h", -.08, 18, .86)):
        wings += [grp(n+"wing", [B("pane", (ln/2+.06, 0, 0), (ln, .045, .24), wg, 0), B("spot", (ln*.90, .004, -.02), (.13, .055, .07), dk, 0), S("vein", [(.02, .012, .06, .026), (ln*.9, .012, .06, .022)], bl, 0)], at=[.06, 1.10, z], rotate=[0, a, 7], **M)]
    return mk("dragonfly", ["dragon fly", "damselfly"], "Blue dragonfly resting on a reed: long banded body, huge green eyes and four long clear wings spread flat.",
              th+abd+lg+[smile_(th[1:], .99, .05, W, .013)], eyes_, th, mat="shell", name="Shell",
              extra=[("Skin_wings", "skin", wings, .3), ("Plant", "plant", reed[:3], .8), ("Stone", "stone", reed[3:], .9)], setting="garden", thick=.03)
def grasshopper():
    g, g2, dk, y = "#6cae2e", "#9cd04a", "#386a1c", "#d8cc52"
    body_ = [S("abdomen", [(0, .36, .10, .15), (0, .33, -.28, .14), (0, .28, -.68, .055)], g2, 0), B("thorax", (0, .42, .20), (.29, .31, .36), g, .02), B("head", (0, .50, .46), (.27, .36, .27), g, .02)]
    wing = [S("wing", [(.07, .48, .12, .060), (.07, .48, -.35, .060), (.04, .42, -.86, .022)], dk, .01, **M)]
    hind = [S("thigh", [(.14, .32, .0, .075), (.26, .50, -.24, .085), (.30, .76, -.52, .035)], g, .01, **M), S("shin", [(.30, .76, -.52, .040), (.33, .38, -.50, .030), (.34, .04, -.36, .028)], dk, .01, **M), S("hfoot", [(.34, .04, -.36, .032), (.38, .03, -.16, .024)], dk, .01, **M)]
    lg = [S(f"leg{i}", [(.11, .34, z, .045), (.30, .30, z+dz*.5, .033), (.36, .03, z+dz, .028)], dk, .008, **M) for i, (z, dz) in enumerate(((.30, .24), (.14, .08)))]
    ant_ = [S("feeler", [(.06, .66, .52, .026), (.14, .94, .60, .022), (.28, 1.06, .46, .022)], dk, 0, **M)]
    belly = [B("belly", (0, .26, -.10), (.20, .12, .62), y, .02)]
    E = bigeyes(body_[2:], (0, .50, .46), 40, 18, .072)
    return mk("grasshopper", ["cricket", "locust"], "Green grasshopper: big folded jumping legs rising above its back, long wings, two feelers and large eyes.",
              body_+wing+hind+lg+ant_+belly+[smile_(body_[2:], .41, .055, dk, .014)], E, body_[:1], mat="shell", name="Shell", setting="garden", thick=.035)
def seahorse():
    o, o2, y, dk = "#f59a1e", "#ffc23c", "#ffe27a", "#a85a0a"
    body_ = [S("body", [(0, 1.34, .02, .12), (0, 1.12, -.08, .10), (0, .88, .04, .17), (0, .64, .04, .14), (0, .44, -.08, .085), (0, .26, -.08, .070), (0, .17, .08, .058), (0, .26, .20, .048), (0, .37, .13, .034)], o, 0)]
    head = [B("head", (0, 1.42, .05), (.26, .26, .28), o, .04), S("snout", [(0, 1.39, .14, .080), (0, 1.29, .38, .048), (0, 1.27, .44, .062)], o, .02)]
    crest = [S(f"crest{i}", [(0, yy, z, .045), (0, yy+dy, z+dz, .022)], o2, .01) for i, (yy, z, dy, dz) in enumerate(((1.53, .02, .14, -.02), (1.50, -.07, .10, -.10), (1.36, -.10, .03, -.13), (1.12, -.16, .0, -.11)))]
    fin = [B(f"ray{i}", (0, .92+dy, -.20), (.045, .075, .26), y, .02, rotate=[a, 0, 0]) for i, (dy, a) in enumerate(((.09, 28), (0, 0), (-.09, -28)))]
    ribs = [B(f"rib{i}", (0, yy, z), (w, .045, w*.7), y, 0) for i, (yy, z, w) in enumerate(((1.00, .06, .24), (.90, .12, .29), (.79, .13, .28), (.68, .11, .25), (.57, .08, .20)))]
    E = bigeyes(head[:1], (0, 1.42, .05), 58, 12, .058)
    base = [cyl("sand", [0, .05, .02], .34, .12, "#e2c890", round=.3)]
    weed = [S("weed", [(0, .08, -.06, .05), (0, .18, .06, .038), (.02, .42, -.02, .030)], "#2f8a4a", 0), S("weed2", [(.12, .08, .0, .048), (.24, .40, -.05, .040), (.20, .66, .02, .022)], "#3f9f55", 0)]
    return mk("seahorse", ["sea horse"], "Orange seahorse with a long snout, crown-like crest, ridged belly, back fin and curled tail, on a sandy base with seaweed.",
              body_+head+crest+fin+ribs, E, body_, meat="fish", mat="skin", extra=[("Sand", "sand", base, .95), ("Seaweed", "seaweed", weed, .8)], setting="harbour", thick=.03)
def stingray():
    g, lt, dk, sp = "#5e7a92", "#e4e2da", "#3a5068", "#b8d4e4"; y = .62
    disc_ = [B("disc", (0, y, .0), (1.00, .20, 1.00), g, 0), B("middle", (0, y+.04, .05), (.46, .28, .82), g, .08)]
    wing = [grp("wing", [S("w", [(0, 0, .05, .11), (.40, .03, -.02, .07), (.76, .09, -.12, .025)], g, .0), S("lead", [(0, 0, .34, .09), (.38, .02, .16, .065), (.76, .09, -.12, .022)], g, .04), S("trail", [(0, 0, -.30, .09), (.38, .02, -.24, .06), (.76, .09, -.12, .022)], g, .04), S("web", [(.14, 0, .08, .09), (.40, .02, -.05, .085), (.56, .05, -.09, .05)], g, .08)], at=[.16, y, 0], blend=.08, **M)]
    head = [B("snout", (0, y, .46), (.36, .15, .30), g, .08), B("eyebump", (.13, y+.15, .30), (.17, .15, .18), g, .04, **M)]
    tl = [S("tail", [(0, y, -.44, .085), (0, y+.01, -.90, .045), (.06, y+.10, -1.36, .028), (.10, y+.22, -1.62, .022)], dk, .02), S("barb", [(0, y+.05, -.80, .032), (0, y+.17, -1.04, .022)], lt, 0)]
    spots = patches("spots", disc_, [B(f"s{i}", (x, y+.14, z), (d, .3, d), sp, 0, **M) for i, (x, z, d) in enumerate(((.24, -.02, .09), (.13, -.22, .08), (.33, -.20, .07), (.10, .08, .06)))], sp, .006, blend=0)
    E = bigeyes([head[1]], (.13, y+.15, .30), 30, 35, .055, mirror="x")
    mouth = [smile_(disc_+head[:1], y-.02, .09, "#24344a", .016)]
    stand_ = [cyl("base", [0, .05, 0], .30, .10, "#e2c890", round=.3)]
    post = [cyl("post", [0, y/2, 0], .05, y, "#8a5c34")]
    return mk("stingray", ["ray", "manta", "manta ray"], "Stingray gliding on a little post: flat blue-grey diamond with wide wings, pale spots, raised eyes and a long thin tail.",
              disc_+wing+head+tl+[spots]+mouth, E, disc_, meat="fish", mat="skin", extra=[("Sand", "sand", stand_, .95), wood(post)], setting="harbour", thick=.03)
def shrimp():
    p, p2, p3, dk = "#f47a5a", "#ffa484", "#d8503a", "#7a2418"
    path = [(.60, .34, .34), (.66, .10, .33), (.64, -.14, .29), (.54, -.34, .25), (.38, -.47, .21), (.22, -.48, .17)]
    seg = [B(f"seg{i}", (0, y, z), (d*.82, d, d), p if i % 2 else p2, .02) for i, (y, z, d) in enumerate(path)]
    head = [B("carapace", (0, .57, .48), (.33, .36, .46), p, .03), S("rostrum", [(0, .70, .62, .050), (0, .76, .90, .022)], p3, .01)]
    fan = [B("telson", (0, .13, -.38), (.12, .07, .34), p3, .02, rotate=[-22, 0, 0]), B("fan", (.12, .12, -.36), (.16, .06, .32), p2, .02, rotate=[-22, -35, 0], **M), S("root", [(0, .22, -.48, .075), (0, .15, -.40, .05)], p, .02)]
    lg = [S(f"leg{i}", [(.09, y, z, .038), (.19, y*.55, z+.05, .028), (.20, .03, z+.10, .026)], p3, .01, **M) for i, (y, z) in enumerate(((.47, .50), (.47, .30), (.50, .10), (.47, -.10)))]
    feel = [S("feeler", [(.08, .62, .68, .026), (.24, .92, .82, .022), (.36, 1.00, .34, .022), (.40, .86, -.20, .022)], p3, 0, **M), S("short", [(.05, .54, .70, .030), (.12, .50, 1.00, .022)], p3, 0, **M), S("stalk", [(.10, .66, .62, .050), (.17, .73, .70, .045)], p, .01, **M)]
    orb = [B("orb", (.175, .745, .715), .14, DARK, .0, **M), B("glint", (.20, .775, .77), .045, W, 0, **M)]
    return mk("shrimp", ["prawn"], "Pink shrimp standing on its little legs: curled segmented body, fan tail, long feelers and black eyes on stalks.",
              seg+head+fan+lg+feel+[smile_(head[:1], .50, .06, dk, .014)], orb, seg, meat="fish", mat="shell", name="Shell", setting="harbour", thick=.035)
def clam():
    c, c2, inn, pk = "#c77fa8", "#f0c2d6", "#fbe6e4", "#e8808c"
    def half(n, up):
        s = -1 if up else 1
        cup = grp("cup", [B("out", (0, 0, 0), (1.30, .66, 1.04), c, 0), B("in", (0, .03*s, .0), (1.14, .50, .90), inn, 0, mode="sub"), box("cut", [0, .5*s, 0], [2, 1, 2], c2, mode="sub")])
        ribs = [S(f"rib{i}", [(0, -.14*s, -.50, .050), (.34*math.sin(a), -.34*s, -.50+.55*(1+math.cos(a))*.5, .060), (.63*math.sin(a), -.04*s, .50*math.cos(a), .045)], c2, .0)
                for i, a in enumerate(math.radians(q) for q in (-100, -66, -33, 0, 33, 66, 100))]
        return [cup, *ribs]
    low = [grp("low", half("low", False), at=[0, .38, 0])]
    lid = [grp("lid", [grp("turn", half("lid", True), at=[0, 0, .50])], at=[0, .40, -.50], rotate=[-52, 0, 0])]
    flesh = [B("flesh", (0, .24, .0), (.92, .22, .72), pk, 0), B("lip", (0, .30, .26), (.60, .12, .24), "#f2a0a8", .03)]
    pearl = [B("pearl", (0, .46, .08), .30, "#fdf8f0", 0)]
    hinge = [cyl("hinge", [0, .38, -.50], .08, .50, "#9a5c80", axis="x", round=.3)]
    about, tg, layers = mk("clam", ["oyster", "pearl", "shellfish"], "Open clam with a ribbed pink shell, soft flesh inside and a big white pearl.",
              low+hinge+lid, [], [], mat="shell", name="Shell", extra=[("Fish", "fish", flesh, .5), ("Shell_pearl", "shell", pearl, .12)], meat="fish", setting="harbour")
    return about, tg, layers

# ---------------------------------------------------------------- dogs
def poodle():
    w, sk, k = "#f6f1ea", "#f0c4bc", "#241c20"
    body_ = [S("body", [(0, .92, .20, .21), (0, .86, -.30, .17)], w, 0)]
    mane = [B("chest", (0, 1.00, .22), (.62, .58, .48), w, .05)]+[B(f"curl{i}", (x, y, z), .22, w, .02, **M) for i, (x, y, z) in enumerate(((.22, 1.12, .28), (.22, .88, .34), (.24, 1.02, .08), (.10, .82, .38), (.12, 1.20, .12)))]
    neck = [S("neck", [(0, 1.08, .30, .15), (0, 1.36, .46, .12)], w, .05), B("head", (0, 1.46, .50), (.34, .32, .32), w, .03), S("snout", [(0, 1.42, .58, .095), (0, 1.38, .84, .062)], w, .02)]
    top = [B("topknot", (0, 1.68, .46), (.34, .28, .30), w, .03), B("topcurl", (.09, 1.73, .50), .17, w, .02, **M)]
    ears = [B("ear", (.22, 1.34, .44), (.17, .44, .22), w, .02, **M), B("earpuff", (.25, 1.20, .45), .21, w, .03, **M)]
    lg = legs("fl", w, [(.14, .88, .24, .085), (.15, .40, .28, .048), (.15, .10, .28, .044)])+legs("hl", w, [(.13, .84, -.28, .11), (.16, .56, -.20, .065), (.15, .34, -.40, .045), (.15, .10, -.34, .044)])
    pom = [B(f"pom{i}", (.15, .16, z), (.22, .24, .23), w, .0, **M) for i, z in enumerate((.29, -.33))]+[B(f"paw{i}", (.15, .05, z), (.13, .10, .19), sk, .01, **M) for i, z in enumerate((.33, -.29))]+[B("hip", (.14, .90, -.32), (.24, .28, .28), w, .03, **M)]
    tl = [S("tail", [(0, .94, -.44, .045), (0, 1.24, -.60, .035)], w, .02), B("tailpom", (0, 1.30, -.63), .24, w, .0)]
    nose = [B("nose", (0, 1.40, .895), (.095, .075, .07), k, .006), smile_(neck[2:], 1.335, .045, "#8a5a5a", .012)]
    bow = [B("bow", (.07, 1.565, .665), (.13, .085, .055), "#ff5c9c", .0, rotate=[0, 0, 22], **M), B("knot", (0, 1.555, .675), .060, "#d83a7a", 0)]
    E = eyes(neck[1:2], (0, 1.46, .50), 30, 10, .040, .3)
    return mk("poodle", ["dog", "puppy"], "White poodle with its show clip: fluffy chest, topknot with a pink bow, puffy ears, pompom ankles and tail.",
              body_+mane+neck+top+ears+lg+pom+tl+nose, E, body_, mat="wool", name="Wool", extra=[("Cloth", "cloth", bow, .8)], setting="home", thick=.03)
def bulldog():
    c, w, k, p = "#c98a50", "#f6efe4", "#221a1c", "#e8808c"
    body_ = [S("body", [(0, .62, .18, .36), (0, .56, -.34, .26)], c, 0)]
    head = [B("head", (0, .92, .50), (.66, .54, .48), c, .06), B("jowl", (.17, .77, .70), (.32, .27, .24), w, .03, **M), B("jaw", (0, .68, .68), (.40, .18, .24), w, .03), B("bridge", (0, .91, .72), (.22, .18, .16), w, .02)]
    ears = [B("ear", (.27, 1.12, .45), (.20, .11, .14), c, .02, rotate=[0, 0, -28], **M)]
    blaze = patches("blaze", head[:1], [S("b", [(0, 1.22, .54, .055), (0, .92, .76, .085)], w, 0)], w, .008, blend=0)
    chest = patches("chest", body_, [B("u", (0, .46, .48), (.48, .48, .34), w, 0)], w, .008)
    lg = legs("fl", c, [(.29, .56, .24, .15), (.34, .30, .32, .10), (.34, .10, .34, .095)], w, .07, (.24, .16, .30))+legs("hl", c, [(.22, .52, -.32, .16), (.28, .28, -.28, .11), (.28, .10, -.34, .08)], w, .07, (.19, .14, .26))
    wrinkle = [cut("wrinkle%d" % i, head, front, [(-.13, y-.03), (0, y), (.13, y-.03)], .016, "#8a5830", None) for i, y in enumerate((1.04, 1.10))]
    teeth = [B("tooth", (.085, .765, .815), (.050, .075, .045), "#fffdf4", 0, **M)]
    nose = [B("nose", (0, .925, .805), (.18, .11, .09), k, .01), B("tongue", (0, .665, .80), (.12, .09, .06), p, .01), cut("lip", head[1:4], front, [(-.17, .70), (-.09, .735), (0, .75), (.09, .735), (.17, .70)], .020, "#5a3028", None)]
    tl = [B("tail", (0, .66, -.60), (.13, .13, .16), c, .02)]
    collar = [grp("collar", [cyl("o", [0, 0, 0], .345, .08, "#d8302a"), cyl("i", [0, 0, 0], .28, .3, "#d8302a", mode="sub")], at=[0, .74, .36], rotate=[52, 0, 0])]
    E = bigeyes(head[:1], (0, .92, .50), 28, 14, .060)
    return mk("bulldog", ["dog", "puppy"], "Chunky bulldog: broad head with droopy white jowls and two little teeth, wide bowed front legs, fawn and white coat, red collar.",
              body_+head+ears+[blaze, chest]+lg+wrinkle+nose+tl, E, body_, mat="fur", name="Fur", horn=teeth, extra=[("Leather", "leather", collar, .6)], setting="home")
def pug():
    c, k, p = "#e6c08a", "#2c2224", "#e8808c"
    body_ = [S("body", [(0, .56, .14, .27), (0, .54, -.26, .25)], c, 0)]
    head = [B("head", (0, .98, .34), (.62, .54, .48), c, .06)]
    mask = [B("muzzle", (0, .88, .56), (.34, .24, .16), k, .02)]+[B("patch", (.135, 1.04, .545), (.19, .18, .08), "#4a3834", .02, rotate=[0, 22, 0], **M)]
    ears = [B("ear", (.29, 1.14, .34), (.17, .26, .10), k, .02, rotate=[0, 0, 30], **M)]
    lg = legs("fl", c, [(.17, .50, .22, .11), (.18, .12, .28, .075)], c)+legs("hl", c, [(.16, .50, -.28, .14), (.21, .24, -.22, .09), (.20, .12, -.26, .065)], c)
    tl = [S("tail", [(0, .70, -.46, .070), (0, .90, -.52, .060), (.06, .94, -.40, .048), (.08, .82, -.36, .036), (.06, .79, -.44, .026)], c, .01)]
    wrinkle = [cut("wrinkle%d" % i, head, front, [(-.10, y-.025), (0, y), (.10, y-.025)], .015, "#8a6a48", None) for i, y in enumerate((1.11, 1.17))]
    nose = [B("nose", (0, .935, .645), (.11, .07, .06), "#120e10", .006), B("tongue", (0, .795, .615), (.085, .09, .05), p, .01), smile_(mask[:1], .84, .085, "#e8c8b0", .012)]
    collar = [grp("collar", [cyl("o", [0, 0, 0], .262, .07, "#2a62c8"), cyl("i", [0, 0, 0], .205, .3, "#2a62c8", mode="sub")], at=[0, .72, .26], rotate=[38, 0, 0])]
    E = bigeyes(head+mask[1:], (0, .98, .34), 30, 10, .075)
    return mk("pug", ["dog", "puppy"], "Little pug: tan body, round head with black muzzle and ears, big eyes, pink tongue and a curly tail, blue collar.",
              body_+head+mask+ears+lg+tl+wrinkle+nose, E, body_, mat="fur", name="Fur", extra=[("Leather", "leather", collar, .6)], setting="home")

TYPES = {n: globals()[n] for n in DIMS}
def mktype(pack, category, batch, n, res, dim):
    d = ROOT/pack/n; (d/"candidates").mkdir(parents=True, exist_ok=True); about, tg, _ = res
    json.dump({"id": n, "category": category, "culture": "everyday", "name": n.replace("_", " ").capitalize(), "brief": about, "max_dim_m": [round(dim*.8, 3), round(dim*1.25, 3)], "batch": batch, "aka": tg["aka"]}, open(d/"type.json", "w"), indent=1)
if __name__ == "__main__":
    for t in [a for a in sys.argv[1:] if a in TYPES] or list(TYPES):
        mktype("everyday/props/animals", "props/animals", "7 Animals: more", t, TYPES[t](), DIMS[t]); write(TYPES, [t], pack="everyday/props/animals")
