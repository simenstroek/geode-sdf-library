"""Everyday animals, hoofed: horse, sheep, goat, lamb, donkey, piglet, bull, zebra, deer, llama, camel."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from animal_kit import *

M = dict(mirror="x")
LEGS = ("fl_", "fr_", "hl_", "hr_"); TRUNK = ("barrel", "topline", "belly")
ALL = TRUNK+("neck", "throat")+LEGS
FARM, WILD = ("farm",), ("forest",)

def neck(pts, c, under=.7, drop=.09, blend=.06):
    """pts: (y, z, r) from the breast to the poll; a second, lower spline fills the throat."""
    return [spl("neck", [(0, y, z, r) for y, z, r in pts], c, blend), spl("throat", [(0, y-drop*(1-.4*i/2), z+drop*.45, r*under) for i, (y, z, r) in enumerate(pts)], c, blend)]
def head(c, mz, top=(.12, .13, .10, .08), deep=.13, mw=(.22, .20, .22), jowl=.16, chin=None, forehead=0, s=1):
    """Plain grazer's head: skull, lower line, jowls, muzzle of colour mz (w, h, d), chin."""
    h = Head(c); a, b, d, e = top
    h.mass(spl("topline", [(0, .07, .02, a), (0, .075, .24, b), (0, .035, .52*s, d), (0, .00, .82*s, e)], c), spl("middle", [(0, -.06, .10, deep), (0, -.07, .36, deep*.86), (0, -.07, .66*s, e*.95), (0, -.07, .86*s, e)], c, .05),
           ball("jowl", [.070, -.09, .18], [jowl, .34, .36], c, blend=.04, **M), spl("orbit", [(.105, .12, .20, .045), (.118, .12, .30, .048), (.095, .085, .40, .036)], c, .035, **M),
           ball("muzzle", [0, -.050, .875*s], list(mw), mz, blend=.04), ball("chin", [0, -.145, .84*s], [mw[0]*.62, .08, mw[2]*.7], chin or mz, blend=.02))
    if forehead: h.mass(ball("forehead", [0, .07, .22], [forehead, .22, .40], c, blend=.05))
    return h
def muzzle(h, mz="#3a2a26", w=.05, mouth=-.105, z=.97, y=-.02):
    h.nostril((w, y, z), 38, (.044, .040), 24); h.line("mouth", [(z+.02, mouth), (z-.08, mouth-.012), (z-.18, mouth-.004), (z-.26, mouth+.018)], .015, mz, deep=.013)

def chest_neck(top, under, c, blend=.11):
    """A neck as wide as the chest at its root, and one gentle throat line from between the forelegs to the jaw. top, under: (y, z, r)."""
    return [spl("neck", [(0, y, z, r) for y, z, r in top], c, blend), spl("throat", [(0, y, z, r) for y, z, r in under], c, blend)]

# ---------------------------------------------------------------- horse, donkey, zebra
def equine_head(c, mz, ear=(.27, .115), inner="#4a382c", iris="#24150e"):
    h = head(c, mz, (.115, .130, .092, .072), .135, (.215, .200, .220), .14)
    h.mass(spl("jawbone", [(.070, -.210, .20, .045), (.050, -.165, .42, .042), (.032, -.130, .68, .036), (.018, -.125, .84, .036)], c, .035, **M))
    h.nostril((.07, -.010, .955), 48, (.046, .064), -28, rim=mz); h.line("mouth", [(1.0, -.105), (.94, -.110), (.86, -.106), (.77, -.088)], .017, "#1c1412", deep=.015)
    h.mass(spl("socket_bone", [(.070, .140, .14, .050), (.092, .120, .27, .068), (.072, .080, .42, .048)], c, .08, **M))
    h.eye((.12, .09, .27), 60, .070, .055, -10, sink=.40, bulge=.42, iris=iris, lid=c, rim=c, el=6, brow=.6, pupil=(.9, .6))
    h.ear((.075, .175, .02), (-6, 24, -16), ear[0], ear[1], inner=inner)
    return h
def equine(H, L, r, t, c, legc, mz, headlen, hoof="#4a3c32", **head_kw):
    k = H/1.45
    b = body(H=H, L=L, belly=.50, r=r, t=t, c=c, c2=legc, hoof=dict(r=t*.88, h=t*1.05, horn=hoof), step=.20*k, chest=.82)
    nk = chest_neck([(1.10*k, .38*k, .245*k), (1.46*k, .65*k, .150*k), (1.80*k, .84*k, .105*k)],
                    [(.93*k, .52*k, .150*k), (1.24*k, .70*k, .112*k), (1.53*k, .84*k, .086*k), (1.73*k, .95*k, .070*k)], c, .11*k)
    hd = equine_head(c, mz, **head_kw).place((0, 1.88*k, .86*k), (44, 0, 0), headlen, .06)
    under = [*b.coat, *nk]; F = Hide(under+hd["coat"])
    ax = wrap([(0, 1.30*k, .34*k), (0, 1.56*k, .62*k), (0, 1.76*k, .80*k), (0, 1.92*k, .88*k)])
    return b, nk, hd, under, F, ax
def mane(F, ax, k, col, col2):
    out = [lay("mane_root", F, ax, [(t, 0) for t in (.05, .3, .55, .8, 1)], [.030*k, .044*k, .044*k, .042*k, .036*k], .012*k, col)]
    for i in range(10):
        t = .06+.098*i; w = (.050, .044, .054)[i % 3]*k; e = 92+14*math.sin(i*2.1)
        out.append(lock(f"mane{i}", F, ax, [(t, 2), (t-.01, 32), (t-.045, 66), (t-.085-.02*(i % 2), e)], [w*.8, w, w*.85, w*.3], (col, col2)[i % 2], .30, .004, .006))
    return out
def horse_tail(H, L, k, col, col2):
    z = -.46*L-.10*k; y = H*.92
    out = [spl("dock", [(0, y, -.44*L, .065*k), (0, y+.01, z, .060*k), (0, y-.14*k, z-.08*k, .065*k)], col)]
    for i, (x, dz, low, r) in enumerate(((0, 0, .34, .075), (.05, .0, .46, .058), (-.05, .0, .44, .058), (0, -.05, .52, .058))):
        out.append(spl(f"tail{i}", [(x*.4*k, y-.04*k, z, r*.8*k), (x*k, y-.30*k, z-(.11-dz)*k, r*k), (x*1.4*k, y*.60, z-(.13-dz)*k, r*1.05*k), (x*1.2*k, low*k+.14*k, z-(.11-dz)*k, r*.75*k), (x*.9*k, low*k, z-.09*k, r*.25*k)], (col, col2)[i % 2], .008))
    return out
def fore(col, k):
    return [spl("forelock", [(0, 2.02*k, .86*k, .035*k), (.012, 2.00*k, .97*k, .042*k), (.02, 1.88*k, 1.07*k, .014*k)], col, .008)]

def horse():
    C, BL, MZ, H2 = "#93502a", "#2b201b", "#4b342b", "#3d2d24"
    H, L = 1.45, 1.50
    b, nk, hd, under, F, ax = equine(H, L, .29, .092, C, BL, MZ, .62)
    hair = [*mane(F, ax, 1, BL, H2), *fore(BL, 1), *horse_tail(H, L, 1, BL, H2)]
    blaze = patches("blaze", hd["coat"][0]["children"][:2], [patch("star", (0, .24, .30), (.075, .30, .20)), patch("stripe", (0, .14, .60), (.055, .30, .50))], "#f1e8da", .006)
    hd["coat"][0]["children"].insert(2, blaze)
    return animal("horse", ["pony", "mare", "stallion", "foal", "steed"], "Standing bay horse: deep barrel on long legs with round hooves, arched neck, long head with soft dark muzzle, pricked ears, black mane, forelock, tail and lower legs.",
                  "meat", b.core, [*under, *hd["coat"]], hd, b.horn, extra=[("Hair", "hair", [grp("hair", hair)], .75)])
def donkey():
    C, D, P, K = "#8d8780", "#5d564f", "#e8e0d2", "#332c27"
    H, L = 1.08, 1.14; k = H/1.45
    b, nk, hd, under, F, ax = equine(H, L, .235, .072, C, C, P, .55, ear=(.56, .17), inner="#d8c4b4")
    hair = []
    for i in range(9):
        p, n = F.hits([ax(.06+.11*i, 0)]); p = p[0]+n[0]*.028
        hair.append(ball(f"mane{i}", R(p), [.05, .11, .09], (K, D)[i % 2], blend=.02, rotate=[35, 0, 0]))
    z = -.46*L-.04
    tl = tail([(0, H*.90, -.45*L, .035), (0, H*.84, z-.04, .028), (0, H*.60, z-.07, .022), (0, H*.46, z-.07, .020)], C, (.20, .05, K))
    cross = patches("cross", under, [patch("stripe", (0, H*1.0, .22*L), (.9, .60, .055))], D, only=TRUNK)
    return animal("donkey", ["mule", "burro", "ass", "jackass"], "Standing grey donkey: short barrel on sturdy legs, big head with pale muzzle, very long upright ears, short stiff mane, shoulder cross, tufted tail.",
                  "meat", b.core, [*under, *hd["coat"], *tl, cross], hd, b.horn, extra=[("Hair", "hair", [grp("hair", hair)], .75)])
def zebra():
    W, K, MZ = "#f3f0e8", "#1d1a19", "#2b2624"
    H, L = 1.28, 1.34; k = H/1.45
    b, nk, hd, under, F, ax = equine(H, L, .275, .082, W, W, MZ, .56, hoof="#332b27", inner="#3a3230", ear=(.30, .15), iris="#241712")
    S = []; bx = lambda n, at, size, rx=0, **kw: box(n, R(at), R(size), K, rotate=[rx, 0, 0], **kw)
    for i, (z, a) in enumerate(((.30, 12), (.13, 6), (-.05, 0), (-.23, -12), (-.42, -28))): S.append(bx(f"rib{i}", (0, H*.80, z*L/1.34), (1, H*.66, .070), a))
    for i, (y, z, _) in enumerate(((H*.97, -.62, 0), (H*.82, -.66, 0), (H*.66, -.66, 0))): S.append(bx(f"rump{i}", (0, y, z*L/1.34), (1, .065, .36), -28+i*12))
    for i in range(6): S.append(bx(f"band{i}", (0, .14+i*.095, 0), (1, .042, 2.2)))
    for i in range(6):
        t = i/5; S.append(bx(f"collar{i}", (0, (1.24+.62*t)*k, (.46+.40*t)*k), (.6, .052*(1-.2*t), .70*(1-.45*t)), 32))
    pt = patches("stripes", under, S, K, .006, only=ALL, blend=.004)
    head_ = hd["coat"][0]["children"]
    st = [box(f"face{i}", [0, .05, z], [.6, .5, .034], K, rotate=[a, 0, 0]) for i, (z, a) in enumerate(((.14, 25), (.42, -20), (.54, -16), (.66, -12)))]
    st += [box("blaze_line", [0, .16, .5], [.022, .2, .5], K)]
    head_.insert(3, patches("face_stripes", [x for x in head_ if x["name"] in ("topline", "middle", "jowl")], st, K, .007, blend=.004))
    hair = []
    for i in range(13):
        p, n = F.hits([ax(.04+.078*i, 0)]); p = p[0]+n[0]*.035
        hair.append(ball(f"mane{i}", R(p), [.045, .13, .075], (K, W)[i % 2], blend=.008, rotate=[32, 0, 0]))
    z = -.46*L-.04
    tl = tail([(0, H*.90, -.45*L, .040), (0, H*.84, z-.04, .032), (0, H*.60, z-.08, .024), (0, H*.46, z-.08, .022)], W, (.24, .065, K))
    return animal("zebra", ["zebra foal"], "Standing zebra: horse body with bold black stripes over white, striped face with dark muzzle, round-tipped upright ears, upright striped mane, tufted tail.",
                  "meat", b.core, [*under, *hd["coat"], *tl, pt], hd, b.horn, extra=[("Hair", "hair", [grp("hair", hair)], .75)], setting=FARM)

# ---------------------------------------------------------------- sheep, lamb, goat
def fleece(under, path, c, c2, r, angs, ts, seed=3):
    """Bobbles of wool sitting on the skin of the trunk."""
    F = Hide(under); v = wrap(path); g = np.random.default_rng(seed)
    pts = [(t+(.04 if j % 2 else 0)+g.uniform(-.015, .015), a+g.uniform(-6, 6)) for j, a in enumerate(angs) for t in ts]
    P, N = F.hits([v(*p) for p in pts])
    return [ball(f"bob{i}", R(p-n*r*.55), [round(float(r*g.uniform(1.9, 2.3)), 4)]*3, (c, c2)[i % 2], blend=r*.5) for i, (p, n) in enumerate(zip(P, N))]
def sheep_head(wc, fc, mz, inner, young=False):
    h = head(fc, mz, (.16, .175, .125, .095) if young else (.15, .165, .12, .095), .17, (.26, .21, .22), .22, forehead=.36, s=.74 if young else .84)
    muzzle(h, "#8a5a58" if young else "#4a3a38", .055, -.115, .97*(.74 if young else .84))
    h.eye((.15, .07, .30), 55, .082 if young else .068, .070 if young else .055, -4, sink=.10, iris="#3a2414" if young else "#6b4a1c", el=8, brow=.6, rim="#2a1f1c" if young else "#4a3a30", lid=fc)
    h.ear((.14, .08, .10), (10, 30, -104), .40, .20, c=fc, inner=inner)
    return h
def sheep():
    W, W2, K, H = "#efe8d6", "#e6ddc6", "#2f2a28", "#191514"
    b = body(H=.66, L=.74, belly=.45, r=.20, t=.052, c=K, hoof=dict(r=.040, h=.048, horn=H, cloven=True), step=.08)
    trunkm = [{**x, "color": W} for x in inflate(b.core, .035, W)]
    up = inflate([x for x in b.coat if x["name"] in ("fl_blade", "fr_blade", "fl_tri", "fr_tri", "hl_thigh", "hr_thigh", "hl_ham", "hr_ham")], .022, W)
    nk = [spl("neck", [(0, .54, .22, .165), (0, .66, .36, .115), (0, .74, .43, .095)], W, .05)]
    wool = [*trunkm, *up, *nk]
    bob = fleece(wool, [(0, .52, .50), (0, .52, 0), (0, .55, -.50)], W, W2, .050, (0, 36, -36, 72, -72, 108, -108, 144, -144), (.14, .25, .36, .47, .58, .69, .80, .90))
    bob += [ball(f"end{i}", [x, y, z], [.13]*3, (W, W2)[i % 2], blend=.012) for i, (x, y, z) in enumerate(((0, .58, -.42), (.08, .50, -.41), (-.08, .50, -.41), (0, .46, -.43), (0, .66, -.38)))]
    h = sheep_head(W, K, "#3a3331", "#8a6560")
    hd = h.place((0, .80, .44), (30, 0, 0), .30)
    cap = [ball(f"cap{i}", [x, y, z], [r*2]*3, (W, W2)[i % 2], blend=.012) for i, (x, y, z, r) in enumerate(((0, .87, .46, .060), (.055, .85, .45, .045), (-.055, .85, .45, .045), (0, .85, .41, .060)))]
    return animal("sheep", ["ewe", "ram", "woolly sheep"], "Standing sheep: round bobbly cream fleece, black face with calm eyes and ears out to the side, thin black legs with cloven hooves, wool cap between the ears, short tail.",
                  "lamb", b.core, [*wool, *bob, *cap], hd, b.horn, coat_material="wool", coat_name="Wool", extra=[("Fur", "fur", [grp("face_legs", [*b.coat, *hd["coat"]])], .8)])
def lamb():
    W, W2, P, H = "#f7f2e6", "#ece4d2", "#f0c4bc", "#5a4a42"
    b = body(H=.34, L=.34, belly=.56, r=.085, t=.030, c=W, hoof=dict(r=.023, h=.028, horn=H, cloven=True), step=.05)
    nk = neck([(.29, .11, .070), (.36, .17, .050), (.41, .20, .045)], W, .75, .03, .03)
    wool = [*inflate(b.core, .012, W), *nk]
    bob = fleece([*b.coat, *wool], [(0, .27, .24), (0, .27, 0), (0, .29, -.24)], W, W2, .024, (0, 36, -36, 72, -72, 108, -108, 144, -144), (.16, .28, .40, .52, .64, .76, .88))
    h = sheep_head(W, W, "#f3dcd2", P, True)
    hd = h.place((0, .445, .185), (18, 0, 0), .165, .02)
    cap = [ball(f"cap{i}", [x, y, z], [r*2]*3, (W, W2)[i % 2], blend=.006) for i, (x, y, z, r) in enumerate(((0, .485, .20, .030), (.028, .475, .19, .023), (-.028, .475, .19, .023)))]
    tl = [spl("tail", [(0, .31, -.17, .028), (0, .27, -.20, .030), (0, .20, -.195, .020)], W, .008)]
    return animal("lamb", ["baby sheep", "lambkin"], "Standing lamb: small curly white body on long legs with little cloven hooves, big head with pink muzzle, large eyes and pink ears, wool tuft, long tail.",
                  "lamb", b.core, [*b.coat, *wool, *bob, *cap, *hd["coat"], *tl], hd, b.horn, coat_material="wool", coat_name="Wool")
def goat():
    W, T, P, H = "#f0ebdd", "#b47a42", "#d9a9a0", "#4a4038"
    b = body(H=.66, L=.70, belly=.48, r=.155, t=.047, c=W, hoof=dict(r=.038, h=.046, horn=H, cloven=True), step=.08, sag=.012)
    nk = neck([(.55, .22, .115), (.68, .34, .078), (.81, .41, .062)], W, .7, .05, .04)
    h = head(W, "#e2bfb0", (.13, .145, .105, .08), .14, (.21, .18, .20), .18, forehead=.30)
    muzzle(h, "#8a5a52", .048, -.11)
    h.eye((.14, .08, .30), 62, .070, .055, -6, sink=.10, iris="#c8922c", el=8, brow=.65, pupil=(.85, .4))
    h.ear((.13, .06, .09), (8, 32, -100), .40, .17, inner=P)
    h.horn.append(spl("horn", [(.065, .17, .14, .050), (.09, .36, .04, .043), (.13, .46, -.14, .033), (.18, .44, -.32, .022), (.21, .36, -.42, .008)], "#9a8668", **M))
    h.mass(spl("beard", [(0, -.17, .64, .055), (0, -.29, .60, .050), (0, -.46, .57, .012)], T, .015))
    face = patches("cheeks", h.coat[:4], [patch("stripe", (.16, .02, .50), (.20, .16, .80), mirror="x")], T, .008)
    h.coat.insert(4, face)
    hd = h.place((0, .875, .42), (30, 0, 0), .30)
    under = [*b.coat, *nk]
    pt = patches("tan", under, [patch("saddle", (.10, .66, -.05), (.34, .30, .34)), patch("haunch", (-.12, .52, -.30), (.24, .30, .26)), patch("shoulder", (-.16, .55, .16), (.20, .22, .20)), patch("collar", (0, .78, .38), (.3, .22, .2))], T, only=TRUNK+("neck", "throat", "hl_thigh", "hr_thigh", "fl_blade", "fr_blade"))
    tl = [spl("tail", [(0, .62, -.31, .032), (0, .69, -.36, .030), (0, .75, -.36, .012)], W, .012)]
    return animal("goat", ["billy goat", "nanny goat", "kid goat", "kid"], "Standing goat: light white body with tan patches on slim legs with cloven hooves, narrow head with yellow eyes, ears out to the side, backswept horns, beard, short upturned tail.",
                  "lamb", b.core, [*under, *hd["coat"], *tl, pt], hd, b.horn)

# ---------------------------------------------------------------- piglet, bull
def piglet():
    P, D, H = "#f2b7ab", "#e0968c", "#8a6258"
    b = body(H=.165, L=.185, belly=.30, r=.063, t=.021, c=P, hoof=dict(r=.014, h=.016, horn=H, cloven=True), step=.022, sag=.003)
    nk = [spl("neck", [(0, .11, .07, .056), (0, .125, .11, .05)], P, .014)]
    h = Head(P)
    h.mass(spl("topline", [(0, .06, .08, .30), (0, .06, .30, .28), (0, -.04, .60, .19), (0, -.07, .78, .150)], P), ball("cheek", [.16, -.12, .26], [.30, .40, .44], P, blend=.08, **M), spl("jaw", [(0, -.20, .30, .15), (0, -.20, .64, .10), (0, -.19, .76, .08)], P, .06), cyl("snout", [0, -.07, .85], .165, .12, D, axis="z", round=.35, blend=.02))
    h.F = Hide(h.coat); h.coat += [cyl("nostril", [.062, -.065, .92], .036, .10, "#9a5550", axis="z", mode="sub", blend=.008, **M)]
    h.line("mouth", [(.82, -.215), (.71, -.222), (.58, -.195), (.48, -.15)], .018, "#a86058", deep=.015); h.eye((.19, .08, .40), 48, .082, .078, -4, sink=.08, iris="#2a1a12", el=10, brow=.5)
    h.ear((.18, .27, .18), (30, 26, -30), .42, .30, inner=D)
    hd = h.place((0, .160, .095), (8, 0, 0), .125, .012)
    curl = [spl("tail", [(0, .125, -.095, .0065), (.008, .135, -.111, .006), (0, .145, -.116, .0058), (-.010, .136, -.117, .0055), (-.002, .126, -.123, .005), (.009, .131, -.128, .0045)], D, .003)]
    return animal("piglet", ["piggy", "baby pig", "little pig"], "Standing piglet: small pink round body with little trotters, big head with flat snout disc, big eyes, upright tipping ears, curled tail.",
                  "pork", b.core, [*b.coat, *nk, *hd["coat"], *curl], hd, b.horn, coat_material="skin", coat_name="Skin")
def bull():
    C, D, MZ, H = "#5e3a26", "#3f271b", "#b9907c", "#2e2620"
    b = body(H=1.50, L=1.75, belly=.45, r=.39, t=.125, c=C, hoof=dict(r=.095, h=.11, horn=H, cloven=True), step=.16, chest=1.08, wide=.56)
    nk = [spl("neck", [(0, 1.20, .50, .32), (0, 1.29, .80, .25), (0, 1.33, 1.02, .19)], C, .08), spl("dewlap", [(0, .82, .70, .14), (0, .96, .90, .11), (0, 1.12, 1.08, .09)], C, .08), spl("hump", [(0, 1.42, .66, .16), (0, 1.52, .42, .19), (0, 1.42, .14, .14)], C, .12)]
    h = Head(C)
    h.mass(spl("topline", [(0, .06, .02, .20), (0, .075, .28, .21), (0, .03, .56, .165), (0, -.02, .80, .15)], C), spl("middle", [(0, -.07, .12, .19), (0, -.09, .40, .175), (0, -.10, .70, .15), (0, -.10, .84, .15)], C, .06), ball("jowl", [.10, -.12, .20], [.20, .38, .40], C, blend=.05, **M),
           spl("orbit", [(.17, .10, .22, .06), (.19, .10, .32, .06), (.15, .06, .42, .05)], C, .04, **M), ball("poll", [0, .17, .08], [.40, .18, .24], D, blend=.06), ball("muzzle", [0, -.075, .875], [.39, .30, .26], MZ, blend=.05), ball("chin", [0, -.20, .83], [.24, .11, .22], MZ, blend=.03))
    h.nostril((.095, -.02, .98), 36, (.062, .05), 22, c="#3a1c18"); h.line("mouth", [(.99, -.170), (.92, -.180), (.82, -.175), (.72, -.150)], .016, "#4a2a22", deep=.014)
    h.eye((.19, .08, .32), 58, .066, .050, -8, sink=.10, iris="#3a2012", el=8, brow=.7); h.ear((.21, .07, .06), (0, 30, -100), .32, .18, inner="#a8786a")
    h.horn.append(spl("horn", [(.14, .17, .08, .080), (.34, .19, .08, .066), (.47, .26, .17, .048), (.49, .35, .30, .016)], "#e3d5b4", **M))
    hd = h.place((0, 1.42, 1.02), (32, 0, 0), .56, .08)
    tl = tail([(0, 1.36, -.85, .045), (0, 1.26, -.97, .035), (.01, .96, -1.00, .028), (.02, .70, -.99, .025)], C, (.26, .060, D))
    return animal("bull", ["ox", "steer", "angus"], "Standing bull: massive dark brown body with heavy shoulder hump and thick neck, short thick legs with cloven hooves, broad head with pale muzzle, horns curving forward, tufted tail, no udder.",
                  "beef", b.core, [*b.coat, *nk, *hd["coat"], *tl], hd, b.horn)

# ---------------------------------------------------------------- deer
def deer():
    C, CR, HF, AN = "#b97a45", "#f0dfbc", "#38302a", "#cdb084"
    b = body(H=1.05, L=1.00, belly=.55, r=.19, t=.060, c=C, hoof=dict(r=.050, h=.064, horn=HF, cloven=True), step=.14)
    nk = neck([(.92, .28, .140), (1.16, .42, .098), (1.37, .50, .075)], C, .75, .07, .05)
    h = head(C, C, (.130, .140, .095, .072), .135, (.19, .175, .20), .15, CR, forehead=.34)
    h.mass(ball("nose", [0, -.030, .945], [.165, .135, .11], "#241c19", blend=.015))
    muzzle(h, "#241c19", .05, -.105, .99)
    h.eye((.13, .085, .29), 62, .072, .058, -10, sink=.14, iris="#3a2114", el=8, brow=.7, pupil=(.9, .6)); h.ear((.125, .12, .03), (-4, 30, -62), .44, .19, inner=CR)
    s = lambda p: [(.07+(x-.07)*.75, .16+(y-.16)*.62, z*.8, r*1.15) for x, y, z, r in p]
    beam = [(.075, .16, .08, .062), (.20, .42, -.10, .058), (.45, .78, -.22, .052), (.60, 1.14, -.16, .044), (.60, 1.48, .02, .022)]
    tines = [[(.14, .28, .04, .046), (.18, .34, .28, .038), (.22, .54, .42, .022)], [(.38, .66, -.19, .042), (.48, .72, .06, .034), (.52, .94, .20, .021)], [(.58, 1.04, -.18, .040), (.74, 1.26, -.24, .030), (.78, 1.48, -.20, .020)]]
    antler = [spl("beam", s(beam), AN, mirror="x"), *[spl(f"tine{i}", s(t), AN, .03, mirror="x") for i, t in enumerate(tines)]]
    hd = h.place((0, 1.42, .48), (22, 0, 0), .40, .035)
    antler = [grp("Antlers", antler, at=[0, 1.42, .48], rotate=[22, 0, 0], size=.40)]
    under = [*b.coat, *nk]
    pt = patches("white", under, [patch("rump", (0, .90, -.50), (.34, .40, .22)), patch("breast_bib", (0, .76, .02), (.20, .18, .5))], CR, only=TRUNK+("hl_ham", "hr_ham"))
    tl = [spl("tail", [(0, 1.01, -.48, .034), (0, .95, -.55, .036), (0, .86, -.56, .014)], C, .008), spl("tail_under", [(0, .98, -.555, .022), (0, .88, -.575, .018)], CR, .006)]
    return animal("deer", ["stag", "reindeer", "fawn", "red deer", "buck"], "Standing deer: light tan body on long slim legs with cloven hooves, neck held high, narrow head with black nose and big ears, branched antlers, white rump and short tail.",
                  "venison", b.core, [*under, *hd["coat"], *tl, pt], hd, b.horn, extra=[("Antler", "antler", antler, .6)], setting=WILD)

# ---------------------------------------------------------------- llama, camel
def llama():
    C, BR, MZ, H = "#efe3c6", "#9a6436", "#d8b89a", "#4a3c32"
    b = body(H=1.00, L=.86, belly=.49, r=.235, t=.064, c=C, hoof=dict(r=.050, h=.055, horn=H, cloven=True), step=.12, chest=.74, rump=1.08)
    nk = chest_neck([(.76, .22, .195), (1.10, .36, .128), (1.42, .42, .102), (1.60, .44, .092)], [(.66, .36, .150), (.94, .45, .112), (1.26, .48, .082), (1.55, .49, .060)], C, .10)
    h = head(C, MZ, (.15, .17, .12, .095), .16, (.26, .23, .24), .20, forehead=.38)
    muzzle(h, "#6a4438", .06, -.12)
    h.line("cleft", [(.02, -.02), (0, -.11)], .012, "#6a4438", view=front, deep=.012, mirror=None)
    h.eye((.15, .08, .32), 56, .078, .062, -4, sink=.10, iris="#2a1a12", el=8, brow=.6, pupil=(.8, .7))
    for sg in (1, -1): h.coat.append(spl("ear", [(sg*.10, .15, .10, .060), (sg*.19, .38, .06, .068), (sg*.19, .58, .06, .044), (sg*.12, .72, .08, .014)], C, .03))
    h.mass(*[spl(f"ear_in{i}", [(sg*.135, .27, .15, .022), (sg*.19, .42, .12, .030), (sg*.175, .57, .11, .010)], "#c99a86", .01) for i, sg in enumerate((1, -1))])
    h.mass(*[ball(f"knot{i}", [x, y, z], [r]*3, C, blend=.04) for i, (x, y, z, r) in enumerate(((0, .21, .24, .17), (.07, .18, .17, .14), (-.07, .18, .17, .14), (0, .20, .13, .15)))])
    hd = h.place((0, 1.66, .44), (16, 0, 0), .33, .04)
    under = [*b.coat, *nk]
    wool = [*inflate(b.core, .048, C), *inflate(nk, .012, C), *inflate([x for x in b.coat if x["name"] in ("fl_blade", "fr_blade", "fl_tri", "fr_tri", "hl_thigh", "hr_thigh", "hl_ham", "hr_ham")], .03, C)]
    pt = patches("brown", wool, [patch("saddle", (0, 1.04, -.08), (.70, .30, .40))], BR, .006, only=TRUNK)
    tl = [spl("tail", [(0, .92, -.40, .060), (0, .95, -.49, .065), (0, .76, -.53, .040)], C, .02)]
    return animal("llama", ["alpaca", "lama"], "Standing llama: round woolly cream body on slim legs, very long upright neck, small head with banana ears, split lip, top knot, a soft brown saddle, short tail.",
                  "meat", b.core, [*under, *wool, *hd["coat"], *tl, pt], hd, b.horn, setting=("farm", "mountain"))
def camel():
    C, D, MZ, H = "#cf9f5f", "#7d5530", "#b98c60", "#5a4634"
    b = body(H=1.75, L=1.56, belly=.56, r=.33, t=.105, c=C, hoof=dict(r=.115, h=.085, horn=H, cloven=True), step=.24)
    nk = [spl("neck", [(0, 1.38, .55, .24), (0, 1.22, .90, .145), (0, 1.42, 1.16, .115), (0, 1.78, 1.26, .100), (0, 2.02, 1.30, .092)], C, .07), spl("breast", [(0, 1.14, .55, .18), (0, 1.08, .84, .11), (0, 1.24, 1.08, .085)], C, .07)]
    hump = [spl("hump", [(0, 1.68, .24, .14), (0, 1.84, -.03, .23), (0, 1.95, -.12, .19), (0, 2.00, -.15, .11)], C, .12), ball("hump_base", [0, 1.68, -.10], [.46, .44, .80], C, blend=.14)]
    h = head(C, MZ, (.15, .165, .105, .10), .15, (.27, .22, .24), .19, forehead=.36)
    muzzle(h, "#5a3a2a", .06, -.125)
    h.line("cleft", [(.01, -.02), (0, -.11)], .012, "#5a3a2a", view=front, deep=.012, mirror=None)
    h.eye((.15, .09, .30), 60, .070, .050, -4, sink=.08, iris="#2a1a12", el=6, brow=1.0, pupil=(.8, .7))
    h.ear((.12, .15, .03), (-14, 30, -46), .24, .15, inner=D)
    hd = h.place((0, 2.10, 1.27), (16, 0, 0), .52, .06)
    under = [*b.coat, *nk, *hump]
    hair = [ball(f"crown{i}", [x, y, z], [r]*3, D, blend=.025) for i, (x, y, z, r) in enumerate(((0, 2.07, -.15, .10), (.04, 2.055, -.08, .09), (-.03, 2.055, -.22, .09)))]
    tl = tail([(0, 1.55, -.74, .045), (0, 1.46, -.85, .035), (0, 1.14, -.89, .028), (0, .92, -.88, .025)], C, (.24, .060, D))
    return animal("camel", ["dromedary"], "Standing dromedary camel: one tall hump, long curving neck, long legs with broad two-toed pads, small head with heavy lids, small ears, split lip, a dark tuft on the hump, thin tufted tail.",
                  "meat", b.core, [*under, *hd["coat"], *tl], hd, b.horn, extra=[("Hair", "hair", [grp("hair", hair)], .75)], setting=("desert",))

TYPES = {"horse": horse, "sheep": sheep, "goat": goat, "lamb": lamb, "donkey": donkey, "piglet": piglet, "bull": bull, "zebra": zebra, "deer": deer, "llama": llama, "camel": camel}
if __name__ == "__main__": write(TYPES, sys.argv[1:])
