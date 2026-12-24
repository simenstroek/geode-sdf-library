"""Everyday animals, pets and wild: three dogs, cat, rabbit, fox, wolf, bear, polar bear, tiger, lion, leopard, panda."""
import math, pathlib, sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from animal_kit import *
from ev_02 import chest_neck

M = dict(mirror="x")
TRUNK = ("barrel", "topline", "belly"); ALL = TRUNK+("neck", "throat", "fl_", "fr_", "hl_", "hr_")
DARK = "#1d1613"

# ---------------------------------------------------------------- heads
def pet_head(c, mz, nz=.95, mr=(.16, .11), my=-.10, skull=(.66, .56, .56), cheek=1.0, chin=None, spots=()):
    """Broad skull, clear stop, muzzle of colour mz ending at nz. spots: (colour, [patch...]) painted before nose, mouth and eyes."""
    h = Head(c); r0, r1 = mr
    h.mass(ball("cranium", [0, .03, .27], list(skull), c), ball("cheek", [.16, -.09, .27], [.28*cheek, .34*cheek, .38*cheek], c, blend=.07, **M), ball("brow", [.13, .17, .42], [.24, .18, .22], c, blend=.07, **M),
           spl("muzzle", [(0, my, .40, r0), (0, my-.008, (.45+nz)/2, (r0+r1)/2), (0, my-.012, nz-r1, r1)], mz, .035), spl("jaw", [(0, my-.13, .28, .12), (0, my-r1*.85, nz-r1*1.6, r1*.6)], chin or mz, .05),
           ball("pads", [r1*.45, my-r1*.25, nz-r1*.9], [r1*1.35, r1*1.2, r1*1.4], mz, blend=.02, **M))
    for i, (col, sp) in enumerate(spots): h.mass(patches(f"mark{i}", [x for x in h.coat if "children" not in x], sp, col, .007+.002*i, blend=.02))
    return h
def face(h, eye=(.15, .07, .47), a=.075, b=.064, az=20, iris="#4a2a10", nz=.95, mr=(.16, .11), my=-.10, nose=DARK, ns=(.17, .11, .10), rim="#2a1c14", pupil=(.62, .66), lid=None, white=None, brow=.45, sink=.34, bead=0):
    """Nose, smiling mouth and two calm eyes that look forward."""
    r1 = mr[1]; y = my+r1*.42
    h.coat += [ball("nose", [0, y, nz-.035], list(ns), nose, blend=.012), ball("nostril", [ns[0]*.27, y-.004, nz-.035+ns[2]*.47], [.034, .028, .04], "#060404", mode="sub", **M)]
    h.F = Hide(h.coat)
    h.line("philtrum", [(0, y-ns[1]*.45), (0, my-r1*.55)], .012, "#2a1a14", view=front, deep=.012, mirror=None)
    h.line("smile", [(0, my-r1*.55), (r1*.45, my-r1*.76), (r1*.95, my-r1*.46)], .013, "#2a1a14", view=front, deep=.013)
    if bead:        # plain glossy button eye: on a big dark head a lidded one reads as a frown
        P, N = h.F.hits([look(eye, az, 8)(0, 0)]); h.eyes.append(ball("eye", R(P[0]-N[0]*bead*.15), [2*bead]*3, DARK, mirror="x"))
        return h
    h.eye(eye, az, a, b, 4, iris=iris, lid=lid, rim=rim, sink=sink, bulge=.46, el=3, brow=brow, pupil=pupil, white=white, iris_r=.95 if white is None else .8)
    return h
def pointed(h, c, inner, x=.21, y=.24, z=.20, l=.34, w=.26, out=22): h.ear((x, y, z), (-8, 14, -out), l, w, c=c, inner=inner)
def round_(h, c, inner, x=.27, y=.26, z=.20, s=.22): h.ear((x, y, z), (-6, 16, -34), s, s*1.15, c=c, inner=inner, kind="round")
def drop(h, c, x=.34, y=.04, z=.24, l=.46, w=.28):
    h.coat += [ball("ear_flap", [x, y, z], [.11, l, w], c, blend=.025, rotate=[-8, 0, 16], **M), ball("ear_root", [x-.06, y+l*.36, z], [.18, .14, w*.8], c, blend=.06, rotate=[0, 0, 40], **M)]

# ---------------------------------------------------------------- shared pieces
def sample(under, n, path, angs=(12, 168), r=(.03, .05), seed=1, legs=()):
    """Points on the trunk skin (both sides) and leg outsides: [(point, radius)], spread evenly."""
    g = np.random.default_rng(seed); F = Hide(under); v = wrap(path); rays, rad_ = [], []
    cols = max(1, n//4)
    for i in range(cols):
        for j in range(4):
            a = angs[0]+(angs[1]-angs[0])*(j+g.uniform(.2, .8))/4
            rays.append(v((i+g.uniform(.15, .85))/cols, a*(1 if (i+j) % 2 else -1))); rad_.append(g.uniform(*r))
    for sg in (1, -1):
        for z, y in legs: rays.append(side(sg)(z+g.uniform(-.01, .01), y)); rad_.append(g.uniform(*r)*.75)
    P = F.hits(rays)[0]
    return list(zip(P, rad_))
def dots(n, under, pts, c, k=1.0, rise=.004, only=ALL):
    return patches(n, under, [ball(f"d{i}", R(p), [round(float(2*r*k), 4)]*3, c) for i, (p, r) in enumerate(pts)], c, rise, only=only, blend=.004)

def quad(H, L, belly, r, t, c, c2=None, paw=None, head=(1.0, .5), nr=.1, step=.14, chest=.8, rump=1, throat=None):
    """A standing hunter: body on paws, a neck as wide as the chest up to head (y, z) in H and L. -> body, neck, head place."""
    k = H
    p = dict(w=2.3*t, l=2.8*t, h=1.2*t, toes=4, claw=0, turn=3); p.update(paw or {})
    b = body(H=H, L=L, belly=belly, r=r, t=t, c=c, c2=c2, paw=p, step=step*H, chest=chest, rump=rump)
    hy, hz = head[0]*H, head[1]*L; y0, z0 = .72*H, .26*L
    nk = chest_neck([(y0, z0, r*.90), ((y0+hy)/2+.02*H, (z0+hz)/2, (r*.8+nr)/2), (hy, hz, nr)],
                    [((belly+.14)*H, .34*L, r*.64), (((belly+.14)*H+hy-nr)/2-.01*H, (.34*L+hz+nr*.5)/2+.01*L, (r*.55+nr*.6)/2), (hy-nr*.55, hz+nr*.55, nr*.62)], throat or c, r*.45)
    return b, nk

def sit(s, c, cc, lc=None, pc=None, g=1.0, legr=1.0, claw=None, neck=1.05):
    """A sitting animal, about 1.45 s high: upright trunk on folded haunches, straight forelegs. -> core, coat, horn."""
    lc = lc or c; pc = pc or lc; P = lambda x, y, z, r=None: (x*s, y*s, z*s) if r is None else (x*s, y*s, z*s, r*s)
    core = [spl("barrel", [P(0, .30, -.26, .250*g), P(0, .52, -.15, .235*g), P(0, .76, -.02, .200*g), P(0, .90, .04, .165*g)], c)]
    coat = [*core, ball("belly", R(P(0, .38, -.02)), R(P(.36*g, .46, .36*g)), cc, blend=.06*s), ball("chest", R(P(0, .66, .065)), R(P(.31*g, .46, .28*g)), cc, blend=.07*s),
            spl("throat", [P(0, .72, .07, .150*g), P(0, .90, .10, .118), P(0, neck, .13, .085)], cc, .08*s),
            spl("neck", [P(0, .78, -.04, .170*g), P(0, neck+.02, .04, .125)], c, .08*s),
            muscle("fl_shoulder", P(.135*g, .84, -.02), P(.155*g, .54, .09), .17*s*legr, .24*s*legr, lc, .05*s, **M),
            spl("fl_leg", [P(.150*g, .60, .08, .100*legr), P(.148*g, .40, .13, .082*legr), P(.142*g, .22, .155, .068*legr), P(.138*g, .09, .160, .066*legr)], lc, .03*s, **M),
            muscle("hl_haunch", P(.165*g, .40, -.30), P(.255*g, .28, .02), .22*s, .40*s, c, .05*s, long=1.35, **M),
            spl("hl_shank", [P(.255*g, .25, .04, .095*legr), P(.255*g, .12, -.07, .074*legr), P(.245*g, .075, -.18, .062*legr)], c, .03*s, **M),
            spl("hl_foot", [P(.248*g, .072, -.20, .062*legr), P(.29*g, .064, -.06, .062*legr), P(.31*g, .062, .06, .064*legr)], c, .03*s, **M)]
    horn = []
    for sg in (1, -1):
        for n, at, w, turn in (("fore", (sg*.138*g, 0, .185), .160, 4), ("hind", (sg*.315*g, 0, .09), .150, 16)):
            a, bb = paw_(f"{n}{sg}", P(*at), dict(w=w*s*legr, l=.205*s*legr, h=.110*s*legr, toes=4, claw=claw or 0, turn=turn, horn="#d9d0c0"), pc); coat += a; horn += bb
    return core, coat, horn

# ---------------------------------------------------------------- dogs
def dog_head(c, mz, earc, spots=(), nz=.98, **f):
    mr = (.175, .13)
    h = pet_head(c, mz, nz, mr, -.09, (.64, .56, .56), spots=spots)
    face(h, nz=nz, mr=mr, my=-.09, ns=(.19, .13, .11), **f); drop(h, earc)
    return h
def dog_labrador():
    C, L_, E, T = "#d99d4e", "#e8bb75", "#bd7f38", "#d4776e"
    s = .56; core, coat, horn = sit(s, C, L_, legr=1.12, g=1.02)
    h = dog_head(C, L_, E, iris="#3a2010", a=.070, b=.062)
    h.coat.append(spl("tongue", [(0, -.215, .80, .045), (0, -.29, .84, .048), (0, -.345, .83, .030)], T, .008))
    hd = h.place((0, 1.15*s, -.01*s), (6, 0, 0), .53*s, .03)
    tl = [spl("tail", [(x*s, y*s, z*s, r*s) for x, y, z, r in ((0, .16, -.44, .080), (.20, .08, -.52, .070), (.42, .065, -.40, .055), (.54, .06, -.18, .030))], C, .03*s)]
    return animal("dog", ["puppy", "labrador", "retriever", "golden retriever", "doggy", "hound", "pup"], "Sitting golden labrador: upright chest on folded haunches, straight forelegs with round paws, broad head with a clear stop, soft muzzle with black nose, smiling mouth and tongue, hanging ears, thick tail on the ground.",
                  "meat", core, [*coat, *hd["coat"], *tl], hd, horn, setting=("home", "garden"))
def dog_dalmatian():
    W, K = "#f6f3ec", "#221e1d"
    H, L = .56, .56
    b, nk = quad(H, L, .50, .125, .043, W, head=(1.12, .48), nr=.072, step=.16, chest=.82)
    h = dog_head(W, W, K, spots=[(K, [patch("eye_spot", (.20, .14, .46), (.22, .22, .24)), patch("head_dot", (-.10, .27, .30), (.12, .12, .14)), patch("head_dot2", (-.25, -.06, .42), (.11,)*3), patch("head_dot3", (.07, -.02, .86), (.06,)*3)])], iris="#3a2010")
    hd = h.place((0, 1.19*H, .44*L), (8, 0, 0), .255, .03)
    under = [*b.coat, *nk]
    pts = sample(under, 32, [(0, .72*H, .46*L), (0, .76*H, 0), (0, .80*H, -.50*L)], (10, 165), (.018, .034), 5, legs=[(.20, .30), (.17, .17), (.22, .44), (-.24, .34), (-.28, .22), (-.20, .42)])
    neck_pts = sample(under, 8, [(0, .84*H, .30*L), (0, 1.08*H, .46*L)], (20, 160), (.014, .024), 9)
    tl = [spl("tail", [(0, .90*H, -.46*L, .032), (0, .94*H, -.66*L, .024), (0, 1.12*H, -.84*L, .016), (0, 1.30*H, -.88*L, .009)], W, .02)]
    return animal("dalmatian", ["spotty dog", "spotted dog", "fire dog"], "Standing dalmatian: slim white body on long legs, broad head with clear stop and black nose, hanging black ears, one black eye patch, round black spots all over, thin tail carried up.",
                  "meat", b.core, [*under, *hd["coat"], *tl, dots("spots", under, pts+neck_pts, K)], hd, b.horn+[], setting=("home",))
def dog_chihuahua():
    C, L_, E = "#d9a366", "#f3e2c4", "#d99c92"
    H, L = .165, .19
    b, nk = quad(H, L, .50, .050, .0165, C, c2=L_, head=(1.22, .44), nr=.032, step=.16, chest=.85, throat=L_)
    h = pet_head(C, L_, .84, (.14, .085), -.11, (.70, .60, .56), cheek=.9)
    face(h, (.165, .06, .48), .105, .095, 20, "#3a1c0a", .84, (.14, .085), -.11, ns=(.13, .095, .085), pupil=(.7, .72))
    pointed(h, C, E, x=.22, y=.22, z=.20, l=.52, w=.40, out=40)
    hd = h.place((0, 1.30*H, .36*L), (4, 0, 0), .125, .012)
    tl = [spl("tail", [(0, .88*H, -.46*L, .012), (0, 1.02*H, -.70*L, .009), (0, 1.28*H, -.66*L, .006), (0, 1.36*H, -.50*L, .004)], C, .006)]
    return animal("chihuahua", ["small dog", "tiny dog", "puppy"], "Standing chihuahua: tiny light body on thin legs, big round head with huge upright ears, very big dark eyes, short pale muzzle, pale chest and paws, curled tail.",
                  "meat", b.core, [*b.coat, *nk, *hd["coat"], *tl], hd, b.horn, setting=("home",))

# ---------------------------------------------------------------- cat, rabbit, panda (sitting)
def cat():
    C, W, K, P = "#e0913c", "#f8efdc", "#a9541c", "#d98a86"
    s = .27; core, coat, horn = sit(s, C, W, pc=W, legr=1.05, g=.95)
    h = pet_head(C, W, .76, (.15, .095), -.11, (.76, .60, .56), cheek=1.15, chin=W,
                 spots=[])
    face(h, (.17, .06, .48), .095, .085, 20, "#9ab53a", .76, (.15, .095), -.11, nose=P, ns=(.11, .075, .07), pupil=(.34, .74))
    pointed(h, C, P, x=.24, y=.23, z=.22, l=.36, w=.32, out=24)
    hF = h.F; top = look((0, .1, .3), 0, 40); ck = look((.2, -.05, .25), 65, 0)
    h.coat += [mark("brow_mid", hF, top, [(0, -.06), (0, .04), (0, .14)], [0, .028, 0], K, .012), mark("brow_side", hF, top, [(.09, -.04), (.12, .05), (.13, .14)], [0, .028, 0], K, .012, **M),
               *[mark(f"cheek{i}", hF, ck, [(-.08, y), (.04, y-.02), (.16, y-.01)], [0, .026, 0], K, .012, **M) for i, y in enumerate((.04, -.09))]]
    hd = h.place((0, 1.18*s, .0), (4, 0, 0), .56*s, .015)
    tail = [(0, .14, -.44, .070), (.22, .072, -.50, .066), (.44, .064, -.34, .062), (.54, .062, -.06, .060), (.50, .064, .22, .058), (.32, .062, .38, .052), (.14, .060, .40, .038)]
    tp = [(x*s, y*s, z*s, r*s) for x, y, z, r in tail]; tl = [spl("tail", tp, C, .02*s)]
    F = Hide(coat); tw = wrap([(0, .20*s, -.27*s), (0, .52*s, -.15*s), (0, .76*s, -.02*s), (0, .92*s, .04*s)], up=(0, .3, -1)); ta = wrap([p[:3] for p in tp])
    st = [mark(f"back{i}", F, tw, [(t, 6), (t-.02, 40), (t-.03, 70), (t-.01, 92)], [0, .024*s, .022*s, 0], K, .005*s, **M) for i, t in enumerate((.20, .38, .56, .74))]
    st += [mark(f"thigh{i}", F, side(), [(z*s, y*s) for z, y in q], [0, .024*s, .024*s, 0], K, .005*s, **M) for i, q in enumerate(([(-.40, .40), (-.30, .36), (-.19, .36), (-.08, .40)], [(-.40, .27), (-.28, .235), (-.15, .245), (-.03, .29)]))]
    st += [mark(f"foreleg{i}", F, front, [((x-.06)*s, y*s), (x*s, (y-.01)*s), ((x+.06)*s, y*s)], [0, .018*s, 0], K, .005*s, **M) for i, (x, y) in enumerate(((.145, .42), (.14, .30)))]
    st += [lay(f"tail_ring{i}", F if False else Hide(tl), ta, [(t, a) for a in range(0, 400, 40)], .030*s, -.0285*s, K) for i, t in enumerate((.18, .36, .54, .72))]
    st += [spl("tail_tip", [(.22*s, .061*s, .40*s, .046*s), (.12*s, .060*s, .40*s, .040*s)], W, .004*s)]
    return animal("cat", ["kitten", "kitty", "moggy", "tabby", "pussy cat"], "Sitting orange tabby cat: upright on folded haunches, white chest and paws, broad head with pointed ears, big green eyes, small pink nose, stripes on brow, back and legs, tail curled round.",
                  "meat", core, [*coat, *hd["coat"], *tl, *st], hd, horn, setting=("home",))
def rabbit():
    C, W, P = "#a39a90", "#f6f2ea", "#e3a7a4"
    s = .21; core, coat, horn = sit(s, C, W, pc=W, legr=1.0, g=1.12, neck=1.0)
    coat += [spl(f"longfoot{sg}", [(sg*.31*s, .065*s, -.10*s, .075*s), (sg*.33*s, .060*s, .22*s, .068*s)], W, .03*s) for sg in (1, -1)]
    h = pet_head(C, W, .80, (.17, .11), -.10, (.66, .60, .58), cheek=1.2, chin=W)
    face(h, (.19, .07, .45), .095, .090, 30, "#2a170c", .80, (.17, .11), -.10, nose=P, ns=(.10, .065, .065), pupil=(.74, .76))
    h.coat.append(box("teeth", [0, -.185, .715], [.085, .09, .05], "#fbf8ee", round=.3))
    for sg in (1, -1):
        h.coat.append(grp("ear", [spl("shell", [(0, -.04, 0, .075), (0, .20, 0, .125), (0, .52, -.02, .12), (0, .76, -.05, .045)], C), spl("cup", [(0, .10, .125, .03), (0, .24, .125, .068), (0, .50, .105, .064), (0, .64, .08, .02)], P, .006, mode="sub")],
                          at=[sg*.14, .27, .20], rotate=[-10, sg*14, -sg*10], blend=.03))
    hd = h.place((0, 1.12*s, .0), (6, 0, 0), .60*s, .012)
    tl = [ball("cottontail", [0, .22*s, -.55*s], [.24*s]*3, W, blend=.02*s)]
    return animal("rabbit", ["bunny", "hare", "bunny rabbit"], "Rabbit sitting up: round grey body on big white hind feet, small forepaws, white chest, round head with long upright ears pink inside, big dark eyes, pink nose, two front teeth, cotton tail.",
                  "meat", core, [*coat, *hd["coat"], *tl], hd, horn, setting=("garden",))
def panda():
    W, K = "#f4f1e8", "#242022"
    s = .70; core, coat, horn = sit(s, W, W, lc=K, pc=K, legr=1.45, g=1.22, neck=1.0)
    for x in coat:
        if x["name"].startswith(("hl_", "fl_")) and "children" not in x: x["color"] = K
    coat.append(spl("saddle", [(sg*x*s, y*s, z*s, r*s) for sg, x, y, z, r in ((1, .20, .72, .03, .075), (1, .13, .84, -.10, .085), (1, 0, .88, -.13, .09), (-1, .13, .84, -.10, .085), (-1, .20, .72, .03, .075))], K, .03*s))
    h = pet_head(W, W, .82, (.19, .13), -.11, (.82, .68, .60), cheek=1.25, spots=[(K, [patch("eye_patch", (.185, .03, .52), (.22, .31, .30), mirror="x", rotate=[0, 0, -32])])])
    face(h, (.165, .055, .50), .070, .064, 16, "#4a2a14", .82, (.19, .13), -.11, ns=(.17, .11, .10), rim="#e8e2d8", lid=K, white="#f4f1e8", pupil=(.66, .68))
    round_(h, K, "#3a3436", x=.33, y=.29, z=.20, s=.23)
    hd = h.place((0, 1.14*s, -.02*s), (6, 0, 0), .62*s, .03)
    tl = [ball("tail", [0, .20*s, -.53*s], [.18*s]*3, W, blend=.03*s)]
    return animal("panda", ["panda bear", "giant panda"], "Sitting giant panda: round white body with black shoulders, arms and legs, big round head with black ears and black eye patches, short muzzle with black nose.",
                  "meat", core, [*coat, *hd["coat"], *tl], hd, horn, setting=("forest",))

# ---------------------------------------------------------------- fox, wolf
def canid_head(c, pale, nz, ear_l, ear_w, ear_tip, iris):
    mr = (.155, .085)
    h = pet_head(c, pale, nz, mr, -.11, (.64, .50, .54), cheek=1.15, spots=[(pale, [patch("cheek_pale", (.24, -.16, .34), (.34, .24, .50), mirror="x")]), (c, [patch("bridge", (0, .02, (.45+nz)/2), (.13, .14, nz-.45))])])
    face(h, (.14, .07, .50), .072, .052, 20, iris, nz, mr, -.11, ns=(.13, .10, .09), pupil=(.5, .65))
    pointed(h, c, pale, x=.22, y=.22, z=.18, l=ear_l, w=ear_w, out=20)
    if ear_tip: h.coat.append(ball("ear_tips", [.22+ear_l*.33, .22+ear_l*.85, .17], [.09, .14, .09], ear_tip, blend=.02, rotate=[0, 0, -20], **M))
    return h
def fox():
    C, W, K = "#d0641f", "#f7efe2", "#2c2220"
    H, L = .38, .48
    b, nk = quad(H, L, .50, .092, .029, C, c2=K, head=(1.16, .50), nr=.058, step=.18, chest=.8)
    h = canid_head(C, W, 1.04, .50, .34, None, "#c8861c")
    hd = h.place((0, 1.21*H, .43*L), (8, 0, 0), .23, .018)
    under = [*b.coat, *nk]
    pt = patches("white", under, [patch("bib", (0, .76*H, .56*L), (.11, .42*H, .18))], W, .004, only=("barrel", "throat", "belly", "neck"))
    z = -.46*L
    tl = [spl("tail", [(0, .84*H, z+.02, .030), (0, .80*H, z-.08, .070), (0, .66*H, z-.20, .082), (0, .52*H, z-.29, .065)], C, .02), spl("tail_tip", [(0, .55*H, z-.27, .068), (0, .46*H, z-.34, .045), (0, .40*H, z-.40, .008)], W, .008)]
    return animal("fox", ["vixen", "red fox"], "Standing red fox: light rust body on slim black-socked legs, broad-cheeked head with narrow pointed muzzle, big pointed ears, amber eyes, white cheeks and chest, thick brush with a white tip.",
                  "meat", b.core, [*under, *hd["coat"], *tl, pt], hd, b.horn, setting=("forest",))
def wolf():
    G, D, P = "#85827d", "#55535a", "#e3dccb"
    H, L = .74, .78
    b, nk = quad(H, L, .50, .165, .053, G, c2=P, head=(1.13, .50), nr=.110, step=.18, chest=.82, rump=.95)
    h = canid_head(G, P, 1.02, .38, .31, None, "#c99a2e")
    hd = h.place((0, 1.18*H, .42*L), (8, 0, 0), .34, .04)
    under = [*b.coat, *nk]
    z = -.46*L
    tl = [spl("tail", [(0, .88*H, z+.02, .048), (0, .76*H, z-.09, .085), (0, .54*H, z-.17, .092), (0, .34*H, z-.20, .055), (0, .24*H, z-.21, .010)], G, .03), spl("tail_tip", [(0, .42*H, z-.19, .068), (0, .24*H, z-.215, .020)], D, .01)]
    return animal("wolf", ["timber wolf", "grey wolf"], "Standing grey wolf, calm: deep chest and long legs, broad head with long muzzle, upright ears, amber eyes, pale cheeks, throat and legs, grey back, bushy tail held low.",
                  "meat", b.core, [*under, *hd["coat"], *tl], hd, b.horn, setting=("forest", "mountain"))

# ---------------------------------------------------------------- bears
def bear_head(c, mz, nz, ear, narrow=1.0):
    mr = (.175, .125)
    h = pet_head(c, mz, nz, mr, -.10, (.74*narrow, .60*narrow, .60), cheek=1.15*narrow)
    face(h, (.17*narrow, .15, .50), .075, .066, 20, "#2a1608", nz, mr, -.10, ns=(.21, .14, .12), bead=.064)
    round_(h, c, ear, x=.28*narrow, y=.27*narrow, z=.18, s=.22*narrow)
    return h
def ursine(H, L, r, t, c, legc, mz, nz, ear, head, nr, headlen, hump, claw, narrow=1.0):
    b, nk = quad(H, L, .42, r, t, c, c2=legc, paw=dict(w=2.35*t, l=2.85*t, h=1.2*t, toes=5, claw=.25*t, horn=claw), head=head, nr=nr, step=.20, chest=.85)
    h = bear_head(c, mz, nz, ear, narrow)
    hd = h.place((0, head[0]*H+headlen*.10, head[1]*L-headlen*.18), (8, 0, 0), headlen, .06)
    hu = [spl("hump", [(0, .93*H, .30*L, r*.60), (0, (.93+hump)*H, .12*L, r*.62), (0, .90*H, -.12*L, r*.50)], c, r*.5)] if hump else []
    z = -.46*L; tl = [ball("tail", [0, .84*H, z-r*.30], [r*.45, r*.55, r*.45], c, blend=r*.15)]
    return b, [*b.coat, *nk, *hu, *tl], hd
def bear():
    C, D, MZ = "#8d5a32", "#6e4324", "#c79a6a"
    b, under, hd = ursine(1.04, 1.18, .355, .122, C, D, MZ, .96, "#c79a6a", (.98, .56), .215, .50, .16, "#4a3a2c")
    return animal("bear", ["brown bear", "grizzly", "grizzly bear"], "Brown bear on all fours, calm: heavy body with a shoulder hump on thick legs with broad paws and claws, big round head with small round ears, pale muzzle, black nose, stub tail.",
                  "meat", b.core, [*under, *hd["coat"]], hd, b.horn, setting=("forest",))
def polar_bear():
    W, L_, MZ = "#f3efe2", "#e9e3d2", "#ece6d6"
    b, under, hd = ursine(1.14, 1.48, .355, .128, W, L_, MZ, 1.04, "#b9b0a4", (1.10, .66), .165, .48, 0, "#3a3430", .86)
    return animal("polar_bear", ["polar bear", "ice bear", "white bear"], "Polar bear on all fours: long white body and long neck, smallish narrow head with small round ears, black nose and eyes, thick legs on very broad paws.",
                  "meat", b.core, [*under, *hd["coat"]], hd, b.horn, setting=("mountain",))

# ---------------------------------------------------------------- big cats
def cat_head(c, pale, nz=.80, spots=(), iris="#d9a21c"):
    mr = (.19, .125)
    h = pet_head(c, pale, nz, mr, -.11, (.74, .60, .58), cheek=1.2, chin=pale, spots=list(spots))
    face(h, (.16, .08, .50), .086, .068, 20, iris, nz, mr, -.11, nose="#8a4a42", ns=(.18, .10, .09), pupil=(.46, .56))
    return h
def big_cat(H, L, r, t, c, legc, headlen, head=(1.04, .52)):
    b, nk = quad(H, L, .50, r, t, c, c2=legc, paw=dict(w=2.4*t, l=2.9*t, h=1.25*t), head=head, nr=r*.60, step=.20, chest=.84, rump=.96)
    at = (0, head[0]*H+headlen*.10, head[1]*L-headlen*.20)
    return b, nk, at
def long_tail(H, L, r, c, tip=None, up=1.0):
    z = -.46*L; pts = [(0, .88*H, z+.03, r), (0, .80*H, z-.14*H, r*.85), (0, .52*H, z-.28*H, r*.75), (0, .28*H, z-.42*H, r*.72), (0, .22*H, z-.60*H, r*.72), (0, .34*H*up, z-.72*H, r*.70)]
    return pts, [spl("tail", pts, c, r*.5)]
def tiger():
    C, W, K = "#e2852a", "#f8efdc", "#231a16"
    H, L = .90, 1.20
    b, nk, at = big_cat(H, L, .245, .085, C, C, .42)
    h = cat_head(C, W, spots=[(W, [patch("brow_white", (.17, .19, .50), (.13, .045, .18), mirror="x", rotate=[0, 0, 18]), patch("ruff_white", (.30, -.18, .28), (.30, .30, .44), mirror="x")])])
    round_(h, C, W, x=.29, y=.27, z=.18, s=.21)
    hF = h.F; top = look((0, .15, .3), 0, 42); ck = look((.2, -.05, .25), 66, 0)
    h.coat += [*[mark(f"brow{i}", hF, top, [(x0, y), (x0+.07, y+.02), (x0+.15, y-.005)], [0, .026, 0], K, .014, **M) for i, (x0, y) in enumerate(((.005, -.02), (.015, .08)))],
               *[mark(f"cheek{i}", hF, ck, [(-.08, y), (.04, y-.03), (.17, y-.02)], [0, .030, 0], K, .014, **M) for i, y in enumerate((.10, -.02, -.14))]]
    hd = h.place(at, (6, 0, 0), .42, .05)
    under = [*b.coat, *nk]
    belly = patches("white", under, [patch("underside", (0, .50*H, .02*L), (.34, .22*H, L*.80)), patch("bib", (0, .76*H, .54*L), (.22, .62*H, .26))], W, .004, only=("barrel", "belly", "throat", "neck"))
    tp, tl = long_tail(H, L, .052, C)
    F = Hide(under); tw = wrap([(0, .72*H, .48*L), (0, .76*H, 0), (0, .80*H, -.50*L)]); ta = wrap([p[:3] for p in tp]); nw = wrap([(0, .78*H, .30*L), (0, 1.02*H, .50*L)], up=(0, 1, -.6))
    st = [mark(f"back{i}", F, tw, [(t, 3), (t+.02, 38), (t-.01, 74), (t+.015, 112-8*(i % 2))], [.010, .030, .024, 0], K, .009, **M) for i, t in enumerate((.14, .27, .40, .52, .64, .76, .88))]
    st += [mark(f"nape{i}", F, nw, [(t, 4), (t+.04, 45), (t, 90)], [.006, .024, 0], K, .009, **M) for i, t in enumerate((.35, .65))]
    for sg, n in ((1, "l"), (-1, "r")):
        v = side(sg)
        for lead, z0 in (("f", .39*L), ("h", -.43*L)):
            st += [mark(f"{lead}{n}{i}", F, v, [(z0-.11, y*H+.02), (z0-.01, y*H), (z0+.11, y*H+.015)], [0, .022, 0], K, .009) for i, y in enumerate((.20, .33, .46))]
    st += [lay(f"ring{i}", Hide(tl), ta, [(t, a) for a in range(0, 400, 40)], .020, -.012, K) for i, t in enumerate((.20, .34, .48, .62, .76))]+[spl("tail_tip", [tp[-2][:3]+(.040,), tp[-1][:3]+(.040,)], K, .01)]
    return animal("tiger", ["big cat"], "Standing tiger: long orange body on thick legs with big paws, broad head with round ears, amber eyes, white cheeks, brows, chest and belly, black stripes on body, face, legs and long tail.",
                  "meat", b.core, [*under, *hd["coat"], *tl, belly, *st], hd, b.horn, setting=("forest",))
def lion():
    C, P, MN, MN2 = "#d9a555", "#f0dcae", "#6d3a1c", "#85481f"
    H, L = .96, 1.14
    b, nk, at = big_cat(H, L, .25, .090, C, C, .44, (1.10, .52))
    h = cat_head(C, P, .84, iris="#b9781a")
    round_(h, C, MN, x=.31, y=.31, z=.20, s=.20)
    hd = h.place(at, (6, 0, 0), .44, .03)
    cx, cy, cz = at; cz += .10; cy -= .01
    mane = [ball("mane_core", [0, cy-.04, cz-.07], [.48, .54, .34], MN, blend=.06)]
    for j, (rr, dz, m, l, col) in enumerate(((.22, .00, 13, .12, MN2), (.24, -.12, 12, .14, MN))):
        for i in range(m):
            a = 2*math.pi*(i+.5*j)/m; sx, sy = math.sin(a), math.cos(a); low = 1.35 if sy < -.3 else 1
            mane.append(spl(f"mane{j}_{i}", [(sx*rr*.75, cy+sy*rr*.75-.03, cz+dz, .095), (sx*rr*1.08, cy+sy*rr*1.08*low-.04, cz+dz-.04, .070), (sx*(rr+l*.7), cy+sy*(rr+l*.8)*low-.07, cz+dz-.10, .008)], col, .025))
    mane += [spl("mane_chest", [(0, cy-.20, cz-.02, .15), (0, .66*H, .48*L, .13), (0, .50*H, .46*L, .03)], MN, .06)]
    under = [*b.coat, *nk]
    tp, tl = long_tail(H, L, .036, C, up=1.1)
    tl.append(spl("tuft", [(0, .30*H, tp[-1][2]+.05, .040), tp[-1][:3]+(.075,), (0, .46*H, tp[-1][2]-.07, .010)], MN, .012))
    return animal("lion", ["big cat", "lioness", "king of the jungle"], "Standing male lion: tawny body on thick legs with big paws, broad head framed by a full brown mane down to the chest, round ears, amber eyes, pale muzzle, long tail with a dark tuft.",
                  "meat", b.core, [*under, *mane, *hd["coat"], *tl], hd, b.horn, setting=("desert",))
def leopard():
    C, C2, P, K = "#e3ab45", "#b9762a", "#f6ebcf", "#2a1f18"
    H, L = .64, .92
    b, nk, at = big_cat(H, L, .165, .056, C, C, .29)
    fs = [patch("fd", p, (.075, .075, .09), mirror="x") for p in ((.10, .29, .36), (.24, .16, .42), (.31, .02, .34), (.34, -.14, .36), (.20, .30, .18), (.34, .10, .16))]
    h = cat_head(C, P, spots=[(K, fs)], iris="#9ab53a")
    round_(h, C, P, x=.30, y=.26, z=.18, s=.22)
    hd = h.place(at, (6, 0, 0), .29, .035)
    under = [*b.coat, *nk]
    belly = patches("white", under, [patch("underside", (0, .49*H, .02*L), (.22, .18*H, L*.80)), patch("bib", (0, .66*H, .50*L), (.13, .36*H, .12))], P, .003, only=("barrel", "belly", "throat"))
    pts = sample(under, 24, [(0, .72*H, .46*L), (0, .76*H, 0), (0, .80*H, -.50*L)], (8, 135), (.030, .040), 3)
    pts += sample(under, 8, [(0, .82*H, .32*L), (0, 1.0*H, .48*L)], (15, 110), (.020, .028), 8)
    F = Hide(under)
    small = [(p, .018) for p in F.hits([side(sg)(z*L, y*H) for sg in (1, -1) for z, y in ((.40, .44), (.37, .30), (.40, .18), (-.34, .50), (-.46, .40), (-.45, .26), (-.42, .15))])[0]]
    tp, tl = long_tail(H, L, .040, C, up=1.2)
    tpts = [(p, .020) for p in Hide(tl).hits([wrap([q[:3] for q in tp])(t, a) for t, a in ((.14, 60), (.22, -40), (.31, 100), (.40, -90), (.49, 40), (.58, -30), (.67, 110), (.75, -80), (.83, 20), (.90, -40))])[0]]
    ros = dots("rosettes", under, pts+small, K, 1.0, .004); inner = dots("centres", under, [(p, r*.52) for p, r in pts], C2, 1.0, .007)
    ts = dots("tail_spots", tl, tpts, K, 1.0, .004, only=("tail",))
    return animal("leopard", ["jaguar", "cheetah", "big cat", "panther"], "Standing leopard: supple yellow body on strong legs, small broad head with round ears and green eyes, pale muzzle and belly, ringed rosettes and spots all over, very long curving tail.",
                  "meat", b.core, [*under, *hd["coat"], *tl, belly, ros, inner, ts], hd, b.horn, setting=("forest",))

TYPES = {"dog_labrador": dog_labrador, "dog_dalmatian": dog_dalmatian, "dog_chihuahua": dog_chihuahua, "cat": cat, "rabbit": rabbit, "fox": fox, "wolf": wolf, "bear": bear, "polar_bear": polar_bear, "tiger": tiger, "lion": lion, "leopard": leopard, "panda": panda}
if __name__ == "__main__": write(TYPES, sys.argv[1:])
