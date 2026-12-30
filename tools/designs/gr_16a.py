"""Grow sheet 16, rows 1-2: dogs, cats, young animals. python tools/designs/gr_16a.py [id ...]
Four-legged ones are designed with the withers near y = 6 (cats sitting: head near y = 6), z forward; K scales them to life size."""
import pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1]), str(pathlib.Path(__file__).resolve().parent)]
from grow_kit import *
import numpy as np
from animal_kit import body as hbody, patches, patch, inflate
from beasts import Head, Hide, A, bounds, curve, frame, unit, look, side, front
from he01 import R
from ev2_b36 import B, T, M, eye, paw, pointed_ear, mouthline


def done(about, K, core, coat, head_at, head_w, skin=(), eyes=(), horn=(), extra=(), meat="meat", coat_mat="fur", coat_name="Fur", thick=.22, setting=("home",), sockets=None):
    """Centre on the ground, scale by K, make the layers. extra: [(name, material, shapes, rough)]."""
    inner = inflate([x for x in core if "size" not in x or min(x["size"]) > 2*thick+.2], -thick, "#a8443c")
    ls = [(meat.capitalize(), meat, inner, .6), (coat_name, coat_mat, [grp("coat", list(coat))], .85),
          ("Skin_nose" if coat_name == "Skin" else "Skin", "skin", list(skin), .45), ("Horn", "horn", list(horn), .4), ("Eyes", "obsidian", list(eyes), .12), *extra]
    ls = [l for l in ls if l[2]]
    solid = lambda sh: [({**x, "children": solid(x["children"])} if "children" in x else x) for x in sh if x["name"] != "spots"]
    lo, hi = zip(*[bounds(solid(l[2])) for l in ls]); lo, hi = np.min(lo, 0), np.max(hi, 0)
    off = A([-(lo[0]+hi[0])/2, -lo[1], -(lo[2]+hi[2])/2])
    out = [layer(n, m, [grp(n, [grp("m", s, at=R(off))], size=K)], rough=r, hollow=(n == coat_name)) for n, m, s, r in ls]
    tg = {"setting": list(setting), "sockets": {"head": {"takes": "head", "at": R((A(head_at)+off)*K), "size": round(head_w*K, 4)}, **(sockets or {})}}
    return about, out, tg

# ------------------------------------------------------------------ standing body with paws
def stand(c, cw=1., depth=1., L=1., legr=1., pw=.95, pc=None, drop=0, x=.88, legc=None):
    """withers 6; drop: how much lower the hips are."""
    Z = lambda z: z*L; h = drop
    core = [B("body_chest", (0, 4.5, Z(1.35)), (2.5*cw, 3.0*depth, 2.9*L), c), T("body_barrel", [(0, 4.45, Z(1.3), 1.30*cw), (0, 4.6-h*.4, Z(-.5), 1.05*cw), (0, 4.65-h, Z(-2.1), 1.10*cw)], c, .55),
            B("body_hip", (0, 4.65-h, Z(-2.3)), (2.3*cw, 2.4, 2.4), c, .4)]
    cl, paws = [], []
    for sx, n in ((1, "r"), (-1, "l")):
        dz = sx*.35; X = sx*x*cw
        F = [(X*.86, 4.3, Z(1.8), .74*legr), (X, 2.9, Z(1.5)+dz*.25, .48*legr), (X, 1.1, Z(1.85)+dz*.7, .33*legr), (X, .4, Z(1.95)+dz, .34*legr)]
        H = [(X*.9, 4.7-h, Z(-2.3), .9*legr), (X*1.05, 3.0-h*.6, Z(-1.75)-dz*.25, .58*legr), (X, 1.5, Z(-2.9)-dz*.7, .31*legr), (X, .4, Z(-2.7)-dz, .33*legr)]
        cl += [T(f"leg_f{n}", F, legc or c, .18), M(f"leg_t{n}", (X*.8, H[0][1], H[0][2]), H[1][:3], 1.0*legr, 2.1, c, .35, long=1.3), T(f"leg_h{n}", H[1:], legc or c, .18)]
        paws += paw(f"paw_f{n}", X, F[3][2]+.17*pw, pw, pc or legc or c) + paw(f"paw_h{n}", X, H[3][2]+.17*pw, pw, pc or legc or c)
    return core, cl, paws

def dhead(c, hc, s=1., m=.95, mr=(.60, .38), cheek=1., open_=False, ez=28, el=9, er=.16, iris="#4a2a12", mouth_c="#2a1a14", jaw=True, nose_c="#1d1715"):
    hc = A(hc); P = lambda x, y, z: hc+A([x, y, z])*s
    head = [B("head_skull", hc, (1.85*s, 1.68*s, 1.75*s), c, .25), B("head_cheek", P(.46*cheek, -.30, .25), (1.0*s*cheek, 1.0*s, 1.1*s), c, .3*s, mirror="x"),
            T("head_muzzle", [(*P(0, -.25, .45), mr[0]*s), (*P(0, -.40, .5+m), mr[1]*s)], c, .3*s)]
    zt = .5+m
    if open_: head.append(T("head_jaw", [(*P(0, -.72, .35), .34*s), (*P(0, -1.12, zt-.18), mr[1]*.52*s)], c, .12*s))
    elif jaw: head.append(T("head_jaw", [(*P(0, -.66, .35), .34*s), (*P(0, -.42-mr[1]*.62, zt-.15), mr[1]*.58*s)], c, .15*s))
    nose = [B("nose", P(0, -.40+mr[1]*.50, zt+mr[1]*.80), (mr[1]*1.15*s, mr[1]*.82*s, mr[1]*.72*s), nose_c, .03)]
    ym = -.40-mr[1]*.52
    mouth = [mouthline(head, [(hc[2]+(zt+mr[1]*.55)*s, hc[1]+ym*s), (hc[2]+(.5+m*.55)*s, hc[1]+(ym-.04)*s), (hc[2]+.62*s, hc[1]+(ym+.07)*s)], r=.035*s, c=mouth_c),
             T("philtrum", [(*P(0, -.40+mr[1]*.15, zt+mr[1]*.98), .03*s), (*P(0, ym+.05, zt+mr[1]*.86), .03*s)], mouth_c)]
    if open_:
        mouth = mouth[1:] + [B("maw", P(0, -.82, .45+m*.45), (mr[1]*1.5*s, .40*s, m*.95*s), "#5a2424"),
                             M("tongue", P(0, -.90, .5+m*.35), P(0, -1.16, zt+.10), mr[1]*1.15*s, .17*s, "#e0727e", long=1.15)]
    eyes = eye(head, hc, ez, el, er*s, iris, sink=.55)
    return head, nose+mouth, eyes, P

def flap(n, base, tip, w, t, c, mid=None, out=(1, 0, 0)):
    "a hanging or folded ear: a flat flap from base through mid to tip"
    base, tip = A(base), A(tip); mid = A(mid) if mid is not None else (base+tip)/2+A([w*.12, 0, 0])
    return grp(n, [M("e1", base, mid, t, w*.72, c, long=1.45, nrm=out), M("e2", mid, tip, t*.92, w, c, t*.6, long=1.3, nrm=out)], mirror="x", blend=.05)

CORE_ = ["body", "leg", "head_"]

# ------------------------------------------------------------------ dogs
@piece("jack_russell_terrier")
def jrt():
    # 32 cm at the withers
    wh, br = "#f4f1e8", "#b56d30"
    core, cl, paws = stand(wh, cw=.95, depth=1.04, L=.88, legr=.88, pw=.82, x=.90)
    core.append(T("body_neck", [(0, 5.1, 1.85, 1.0), (0, 6.35, 2.6, .90)], wh, .5))
    hc = (0, 6.75, 2.8)
    head, face, eyes, P = dhead(wh, hc, s=1.14, m=.85, mr=(.55, .32), ez=29)
    tan = patches("tan", head, [B("m", P(.62, .15, .05), (1.35, 1.75, 1.85), br, mirror="x")], br, .02, blend=0)
    ears = flap("head_ear", P(.60, .66, -.1), P(1.06, .12, .46), .80, .20, br, mid=P(1.02, .82, .08))
    tail = [T("tail", [(0, 5.2, -2.9, .38), (0, 6.3, -3.55, .28), (0, 7.5, -3.45, .14)], wh, .2)]
    sp = patches("spots", core+cl, [B("s1", (1.15, 5.0, .55), (1.6, 1.9, 1.7), br), B("s2", (.8, 5.6, -.2), (1.3, 1.1, 1.2), br, .2), B("s3", (-1.0, 5.6, -1.0), (1.8, 1.6, 1.9), br), B("s4", (0, 5.7, -2.9), (1.9, 1.3, 1.3), br)],
                 br, .025, blend=0, only=["body_b", "body_h", "body_c", "leg_t"])
    tp = patches("tailbase", tail, [B("t", (0, 5.4, -3.0), (1.4, 1.6, 1.4), br)], br, .015, blend=0)
    return done("Jack Russell terrier standing: small white dog with a tan mask round the eyes, white blaze, folded button ears, tan patches on the back and an upright tail.",
                .32/6, core+head, [*core, *cl, *head, ears, *tail, tan, sp, tp, *paws], P(0, .66, 0), 1.85, skin=face, eyes=eyes)

@piece("pit_bull")
def pit_bull():
    # 50 cm at the withers
    br, dk, wh = "#a68a6c", "#6a5442", "#f4f0e8"
    core, cl, paws = stand(br, cw=1.14, depth=1.0, L=.95, legr=1.12, pw=1.08, x=1.02)
    core += [T("body_neck", [(0, 5.0, 1.8, 1.45), (0, 6.1, 2.75, 1.25)], br, .5), B("body_pec", (0, 4.15, 2.35), (2.6, 2.1, 1.5), br, .45)]
    hc = (0, 6.55, 3.05)
    head, face, eyes, P = dhead(br, hc, s=1.22, m=.62, mr=(.72, .50), cheek=1.2, el=12, er=.135, iris="#8a5a20")
    ears = flap("head_ear", P(.62, .60, -.2), P(1.22, .40, .22), .62, .18, br, mid=P(1.06, .94, -.08))
    tail = [T("tail", [(0, 5.1, -2.9, .34), (0, 3.9, -3.75, .20), (0, 3.0, -4.6, .10)], br, .2)]
    stripes = []
    for i, (z, r) in enumerate(((.55, -16), (-.35, -12), (-1.25, -18), (-2.25, -26))):
        stripes.append(B(f"st{i}", (0, 5.1, z*.95), (5.0, 2.7, .30), dk, rotate=[r, 0, 0]))
    stripes += [B("ls1", (1.15, 2.4, 1.7), (1.4, .22, 1.6), dk, mirror="x", rotate=[18, 0, 0]), B("ls2", (1.2, 1.7, 1.8), (1.4, .20, 1.6), dk, mirror="x", rotate=[18, 0, 0]),
                B("ls3", (1.2, 2.4, -2.5), (1.4, .24, 2.4), dk, mirror="x", rotate=[-30, 0, 0])]
    st = patches("brindle", core+cl, stripes, dk, .02, blend=0, only=["body_b", "body_h", "leg"])
    white = patches("white", core+cl+head, [B("bib", (0, 4.0, 3.1), (2.2, 3.4, 2.6), wh), B("chest", (0, 2.9, 1.8), (1.3, 1.0, 2.2), wh), box("socks", [0, .45, 0], [6, 1.25, 10], wh, round=.3),
                    B("muzzle", P(0, -.62, 1.25), (1.2, 1.0, 1.25), wh), T("blaze", [(*P(0, -.1, 1.05), .20), (*P(0, .40, .85), .13), (*P(0, .82, .35), .08)], wh)],
                    wh, .035, blend=.05, only=["body_c", "body_p", "body_n", "leg_f", "leg_h", "head_"])
    return done("Pit bull standing: broad muscular brindle dog with a wide head, short muzzle, small folded ears, white blaze, chest and paws, thin tail.",
                .50/6, core+head, [*core, *cl, *head, ears, *tail, st, white, *paws], P(0, .66, 0), 2.1, skin=face, eyes=eyes)

@piece("shiba_inu")
def shiba():
    # 39 cm at the withers
    og, cr = "#e89a48", "#f6ead4"
    core, cl, paws = stand(og, cw=1.05, depth=1.05, L=.86, legr=.95, pw=.86)
    core += [T("body_neck", [(0, 5.1, 1.75, 1.2), (0, 6.3, 2.5, 1.08)], og, .55), B("body_ruff", (0, 5.1, 2.0), (2.4, 2.4, 1.7), og, .45)]
    hc = (0, 6.75, 2.75)
    head, face, eyes, P = dhead(og, hc, s=1.18, m=.70, mr=(.55, .30), cheek=1.18, ez=29, el=10, er=.135, iris="#3a2010")
    ears = pointed_ear(P(.60, .70, -.15), [2, 14, -18], 1.0, .98, og, cr)
    tail = [T("tail", [(0, 5.2, -2.5, .55), (0, 6.6, -3.2, .68), (0, 7.45, -2.3, .65), (.35, 6.65, -1.65, .48), (.8, 6.0, -2.0, .25)], og, .2)]
    white = patches("cream", core+cl+head, [B("bib", (0, 4.2, 2.9), (2.2, 2.9, 1.9), cr), B("throat", (0, 5.9, 3.1), (1.7, 1.6, 1.5), cr), B("belly", (0, 3.1, -.2), (2.0, 1.2, 4.8), cr),
                    B("sockf", (.86, .5, 2.2), (1.3, 3.0, 1.5), cr, mirror="x"), B("sockh", (.86, .4, -2.2), (1.3, 2.4, 1.7), cr, mirror="x"), B("muzzle", P(0, -.66, 1.0), (1.5, 1.05, 1.6), cr), B("cheek", P(.66, -.55, .62), (1.05, .9, 1.1), cr, mirror="x"),
                    B("brow", P(.34, .42, .80), (.34, .26, .5), cr, mirror="x")], cr, .03, blend=.05, only=["body_b", "body_c", "body_n", "body_r", "leg_f", "leg_h", "head_"])
    plume = patches("plume", tail, [B("p", (.3, 6.5, -1.9), (1.9, 2.0, 1.9), "#f0c488")], "#f0c488", .02, blend=0)
    return done("Shiba inu standing: red-orange dog with small erect ears, cream cheeks, brow dots, chest and legs, and a thick tail curled over its back.",
                .39/6, core+head, [*core, *cl, *head, ears, *tail, white, plume, *paws], P(0, .66, 0), 2.1, skin=face, eyes=eyes)

def locks(prefix, specs, c, blend=.55):
    "broad soft locks: (from x,y,z, to x,y,z, radius)"
    out = []
    for i, (x, y, z, x1, y1, z1, r) in enumerate(specs):
        out.append(T(f"{prefix}{i}", [(x, y, z, r), ((x+x1)/2*1.03, (y+y1)/2, (z+z1)/2, r*.68), (x1, y1, z1, r*.34)], c, blend, mirror="x" if x else None))
    return out

@piece("sheepdog")
def sheepdog():
    # Old English sheepdog, 60 cm at the withers
    wh, gr = "#f1efea", "#8e929a"
    core, cl, paws = stand(gr, cw=1.14, depth=1.06, L=.88, legr=1.55, pw=1.45, pc=wh, x=1.0)
    core += [T("body_neck", [(0, 5.3, 1.7, 1.5), (0, 6.6, 2.5, 1.15)], wh, .6), B("body_rump", (0, 5.0, -2.15), (2.7, 2.6, 2.4), gr, .5)]
    hc = (0, 7.2, 3.0)
    head, face, eyes, P = dhead(wh, hc, s=1.36, m=.65, mr=(.66, .46), cheek=1.15, open_=True, ez=25, el=9, er=.155)
    head += [T("head_stache", [(*P(.20, -.42, 1.05), .34), (*P(.62, -.75, .95), .26), (*P(.82, -1.18, .72), .07)], wh, .2, mirror="x"),
             B("head_top", P(0, .62, -.05), (1.9, 1.0, 1.7), wh, .35), T("head_forelock", [(*P(.15, .85, .35), .36), (*P(.50, .72, .85), .22), (*P(.82, .30, .92), .06)], wh, .25, mirror="x")]
    ears = flap("head_ear", P(.80, .45, -.2), P(1.22, -.85, .15), 1.20, .60, gr, mid=P(1.20, -.15, 0), out=(1, 0, .55))
    fl = locks("leg_lk", ((1.1, 2.4, 1.75, 1.32, .75, 2.0, .55), (1.1, 2.5, -2.5, 1.35, .9, -2.9, .60)), wh)
    fl += locks("body_lk", ((0, 4.6, 2.9, 0, 2.5, 2.75, .75), (.8, 4.6, 2.7, 1.1, 2.8, 2.55, .65)), wh)
    gl = locks("body_gl", ((1.0, 4.2, -.4, 1.35, 2.45, -.7, .60), (.9, 4.4, -2.9, 1.25, 2.8, -3.6, .65), (0, 5.2, -3.1, 0, 3.6, -4.0, .75)), gr)
    cl = [{**x, "color": wh} if x["name"].startswith("leg_f") else x for x in cl]
    white = patches("white", core+cl+head, [B("front", (0, 4.6, 3.1), (5.5, 6.5, 3.6), wh), box("socks", [0, .7, 0], [7, 1.8, 11], wh, round=.3), B("blaze", (0, 6.3, 1.9), (2.6, 2.6, 2.2), wh)],
                    wh, .03, blend=.3, only=["body_c", "body_b", "leg_f", "leg_h", "body_n"])
    return done("Old English sheepdog standing: shaggy round dog, white head and front, grey hindquarters and ears, hair falling over the legs, tongue out.",
                .60/6, core+head, [*core, *cl, *head, ears, *fl, *gl, white, *paws], P(0, 1.0, 0), 2.5, skin=face, eyes=eyes, setting=("farm", "home"), thick=.3)

def strap(n, skin, cutter, c, rise=.09):
    return grp(n, [grp("skin", inflate(skin, rise, c)), grp("band", cutter, mode="intersect")])

@piece("police_dog")
def police_dog():
    # German shepherd, 62 cm at the withers, plain harness
    tan, dk, md, st = "#dc9c50", "#332a28", "#8a5a2c", "#3a6a98"
    core, cl, paws = stand(tan, cw=1.04, depth=1.08, L=.98, legr=.95, pw=.95, drop=.45)
    core += [T("body_neck", [(0, 5.2, 1.9, 1.2), (0, 6.55, 2.85, .95)], tan, .55), B("body_ruff", (0, 4.9, 2.3), (2.2, 2.6, 1.7), tan, .5)]
    hc = (0, 7.05, 3.15)
    head, face, eyes, P = dhead(tan, hc, s=1.10, m=1.05, mr=(.58, .34), open_=True, er=.155, iris="#5a3414")
    ears = pointed_ear(P(.56, .62, -.2), [-2, 10, -16], 1.55, 1.05, dk, "#b8846a")
    tail = [T("tail", [(0, 4.6, -3.0, .48), (0, 3.2, -4.0, .55), (0, 2.0, -4.7, .42), (0, 1.55, -5.4, .12)], tan, .25)]
    sad = patches("saddle", core+cl, [B("s", (0, 5.9, -.9), (4.4, 3.4, 6.2), dk), B("nape", (0, 6.8, 1.6), (2.0, 2.4, 1.8), dk)], dk, .045, blend=.15, only=["body_b", "body_h", "body_n", "body_c", "leg_t"])
    mask = patches("mask", head, [B("muz", P(0, -.55, 1.45), (1.5*1, 1.35, 1.7), dk), B("eyes", P(.42, .12, .75), (.75, .62, .8), dk, mirror="x"), T("brow", [(*P(0, .2, .9), .16), (*P(0, .85, .25), .14)], dk)], dk, .02, blend=.12)
    tip = patches("tip", tail, [B("t", (0, 1.9, -5.0), (2.0, 2.0, 2.0), dk), B("top", (0, 4.2, -3.9), (1.0, 2.6, 1.2), dk)], dk, .015, blend=0)
    under = core+cl[:0]
    harness = [strap("girth", [core[0], core[1]], [B("c", (0, 4.5, .75), (7, 7, .01), st), box("b", [0, 4.5, .7], [7, 8, .55], st, round=.2)], st, .10),
               strap("chest", [core[0], core[1], core[3], core[4]], [box("b", [0, 4.55, 2.0], [7, .55, 4.2], st, rotate=[-22, 0, 0], round=.2)], st, .12),
               strap("back", [core[0], core[1]], [box("b", [0, 6.0, 1.25], [1.5, 2.4, 1.5], st, round=.3)], st, .14)]
    harness[0]["children"][1]["children"].pop(0)
    return done("Police dog standing: German shepherd with tall erect ears, black saddle and muzzle, tan legs, sloping back, bushy tail and a plain working harness.",
                .62/6, core+head, [*core, *cl, *head, ears, *tail, sad, mask, tip, *paws], P(0, .66, 0), 1.85, skin=face, eyes=eyes, setting=("home",),
                extra=[("Cloth_harness", "cloth", harness, .8)])

@piece("guide_dog")
def guide_dog():
    # Labrador, 57 cm at the withers, harness with a handle
    c, ec, st, sl = "#f4dfb0", "#e2b97c", "#8a4f2a", "#b9bec4"
    core, cl, paws = stand(c, cw=1.07, depth=1.02, L=.95, legr=1.08, pw=1.02)
    core += [T("body_neck", [(0, 5.1, 1.85, 1.3), (0, 6.35, 2.7, 1.08)], c, .55)]
    hc = (0, 6.85, 3.0)
    head, face, eyes, P = dhead(c, hc, s=1.18, m=.90, mr=(.66, .46), cheek=1.05, open_=True, er=.145, iris="#3c2010", nose_c="#2c2220")
    ears = flap("head_ear", P(.72, .48, -.2), P(1.16, -.70, .20), 1.08, .28, ec, mid=P(1.15, .18, .05), out=(1, 0, .5))
    tail = [T("tail", [(0, 5.0, -2.9, .55), (0, 4.6, -4.1, .38), (0, 4.75, -5.3, .12)], c, .25)]
    harness = [strap("girth", [core[0], core[1]], [box("b", [0, 4.5, .55], [7, 8, .55], st, round=.2)], st, .10),
               strap("chest", [core[0], core[1], core[3]], [box("b", [0, 4.55, 1.9], [7, .60, 4.6], st, rotate=[-20, 0, 0], round=.2)], st, .12),
               strap("back", [core[0], core[1]], [box("b", [0, 6.0, .9], [1.0, 2.4, 1.6], st, round=.3)], st, .14)]
    top = 6.0
    handle = [bent("handle", [(1.32, 5.0, .6), (1.2, 6.45, -.35), (.62, 7.0, -.9), (-.62, 7.0, -.9), (-1.2, 6.45, -.35), (-1.32, 5.0, .6)], .11, sl, f=.5),
              rod("grip", (-.55, 7.0, -.9), (.55, 7.0, -.9), .19, "#33302e", round_=.5)]
    return done("Guide dog standing: cream Labrador with soft hanging ears, broad muzzle, open mouth, thick tail and a leather harness with a tall handle over the back.",
                .57/6, core+head, [*core, *cl, *head, ears, *tail, *paws], P(0, .66, 0), 2.0, skin=face, eyes=eyes, setting=("home",),
                extra=[("Leather", "leather", harness, .6), ("Steel", "steel", handle, .4)])

# ------------------------------------------------------------------ sitting
def sit(c, w=1., hipw=1., fr=1., pc=None, lc=None, neck=(4.3, .45, .90), top=None, pwid=1.0, fx=.72):
    """sitting cat or dog, seat on the ground; head comes near y = 6."""
    core = [B("body_hip", (0, 1.75, -1.0), (3.0*hipw, 3.1, 3.2), c), T("body_torso", [(0, 2.0, -.8, 1.40*w), (0, 3.2, -.05, 1.15*w), (0, neck[0], neck[1], neck[2])], c, .7),
            B("body_chest", (0, 3.35, .38), (2.15*w, 2.8, 2.0), c, .5)]
    limbs, paws = [], []
    for sx, n in ((1, "r"), (-1, "l")):
        X = sx*fx
        limbs += [T(f"leg_f{n}", [(X*1.1, 3.6, .7, .68*fr), (X*1.02, 2.0, 1.28, .43*fr), (X, .45, 1.55, .38*fr)], lc or c, .2),
                  M(f"leg_th{n}", (sx*1.15*hipw, 2.3, -1.35), (sx*1.40*hipw, .9, .05), 1.25, 2.0, c, .25, long=1.35),
                  T(f"leg_h{n}", [(sx*1.45*hipw, 1.0, -.95, .55*fr), (sx*1.55*hipw, .42, .15, .40*fr), (sx*1.60*hipw, .33, .75, .32*fr)], c, .2)]
        paws += paw(f"paw_f{n}", X, 1.75, .92*fr*pwid, pc or lc or c) + paw(f"paw_h{n}", sx*1.62*hipw, .98, .82*fr*pwid, pc or c)
    return core, limbs, paws

def cface(head, hc, s, zf, yn, nose_c="#c8787a", line="#8a4436", whisk=None):
    "nose and mouth on the front of a cat's muzzle"
    Hh = Hide(head)
    def on(x, y):
        q, n = Hh.hits([front(x*s, hc[1]+y*s)]); return q[0]+n[0]*.02*s
    a = on(0, yn); b = on(0, yn-.26)
    nose = [B("nose", a+[0, .02*s, -.02*s], (.40*s, .24*s, .24*s), nose_c, .03)]
    mouth = [T("mouth", [(*(a+[0, -.08*s, .03*s]), .032*s), (*b, .032*s)], line),
             T("mouth2", [(*b, .032*s), (*on(.20, yn-.36), .032*s), (*on(.40, yn-.28), .028*s)], line, mirror="x")]
    return nose+mouth

def chead(c, hc, s=1., wedge=False, flat=False, mz=None):
    hc = A(hc); P = lambda x, y, z: hc+A([x, y, z])*s
    if wedge:
        head = [B("head_skull", P(0, .10, -.1), (2.5*s, 2.25*s, 2.3*s), c, .25), B("head_cheek", P(.45, -.35, .25), (1.3*s, 1.15*s, 1.4*s), c, .35*s, mirror="x"),
                T("head_muzzle", [(*P(0, -.10, .45), .72*s), (*P(0, -.55, 1.20), .42*s)], c, .4*s), B("head_chin", P(0, -.95, .85), (.62*s, .42*s, .72*s), c, .2*s)]
    elif flat:
        head = [B("head_skull", P(0, 0, 0), (3.2*s, 2.8*s, 2.6*s), c, .25), B("head_cheek", P(.82, -.50, .25), (1.85*s, 1.55*s, 1.7*s), c, .4*s, mirror="x"),
                B("head_pad", P(.30, -.55, 1.12), (.80*s, .62*s, .48*s), c, .18*s, mirror="x"), B("head_chin", P(0, -.98, .92), (.80*s, .45*s, .60*s), c, .15*s)]
    else:
        head = [B("head_skull", P(0, 0, 0), (2.75*s, 2.4*s, 2.3*s), c, .25), B("head_cheek", P(.56, -.45, .35), (1.45*s, 1.2*s, 1.35*s), c, .35*s, mirror="x"),
                B("head_muzzle", P(.24, -.62, 1.02), (.66*s, .52*s, .62*s), c, .2*s, mirror="x"), B("head_chin", P(0, -.95, .85), (.66*s, .44*s, .62*s), c, .15*s),
                T("head_bridge", [(*P(0, .25, .9), .36*s), (*P(0, -.35, 1.10), .30*s)], c, .3*s)]
    return head, P

@piece("siamese_cat")
def siamese():
    # sitting, 40 cm to the ear tips
    cr, dk = "#ecdfc6", "#46322a"
    core, limbs, paws = sit(cr, w=.90, hipw=.95, fr=.86, pc=dk, neck=(4.9, .55, .68), fx=.62)
    hc = (0, 6.0, .80)
    head, P = chead(cr, hc, 1.0, wedge=True)
    ears = pointed_ear(P(.80, .68, -.25), [-4, 14, -34], 1.60, 1.35, dk, "#8a5a50", blend=.12)
    tail = [T("tail", [(.2, .8, -2.3, .40), (1.9, .40, -2.0, .36), (2.45, .36, -.3, .32), (1.9, .36, 1.1, .28), (.6, .34, 1.75, .20)], dk, .15)]
    pts = patches("legs", limbs, [B("f", (.62, .5, 1.6), (1.6, 4.2, 2.6), dk, mirror="x"), B("h", (1.55, .3, .2), (1.7, 1.6, 3.0), dk, mirror="x")], dk, .016, blend=0, only=["leg_f", "leg_h"])
    mask = patches("mask", head, [B("m", P(0, -.40, 1.05), (1.75, 1.85, 1.6), dk), B("e", P(.48, .08, .90), (.95, .85, .9), dk, mirror="x")], dk, .016, blend=.2)
    brown = patches("shade", core, [B("s", (0, 2.3, -2.6), (3.2, 2.6, 1.6), "#d6bd98")], "#d6bd98", .012, blend=0)
    eyes = eye(head, hc, 25, 3, .28, "#5aa8e0", rim="#1c120e", pr=.56, sink=.62, rs=.9)
    face = cface(head, A(hc), .93, 1.2, -.62, nose_c="#241612", line="#1c100c")
    wh = [rod(f"w{i}", tuple(P(.34, -.72+i*.02, 1.24)), tuple(P(1.55, -.60-i*.26, 1.05)), .028, "#f4efe2", mirror="x") for i in range(2)]
    return done("Siamese cat sitting: slim cream cat with a wedge head, very large ears, blue almond eyes and dark brown mask, ears, legs and curled tail.",
                .40/8.5, core+head, [*core, *limbs, *head, ears, *tail, brown, pts, mask, *paws, *wh], P(0, .72, 0), 2.35, skin=face, eyes=eyes)

@piece("persian_cat")
def persian():
    # sitting, 35 cm; long white coat in a few broad locks
    wh = "#f3efe6"
    core, limbs, paws = sit(wh, w=1.28, hipw=1.18, fr=1.2, neck=(4.4, .4, 1.3), fx=.74)
    core.append(B("body_ruff", (0, 3.9, .55), (3.4, 2.5, 2.5), wh, .5))
    hc = (0, 5.75, .95)
    head, P = chead(wh, hc, 1.16, flat=True)
    ears = pointed_ear(P(1.08, .90, -.05), [-4, 16, -34], 1.02, 1.05, wh, "#e8aaa8", blend=.15)
    fur = locks("body_lk", ((0, 3.9, 1.4, 0, 1.75, 1.75, .62), (.70, 4.2, 1.2, 1.05, 2.3, 1.55, .58), (1.25, 4.6, .6, 2.0, 3.2, .55, .60), (1.7, 2.4, -1.0, 2.35, .7, -1.1, .65), (0, 2.6, -2.2, 0, .6, -3.0, .9)), wh, .7)
    fur += locks("head_lk", ((1.35, 5.3, 1.0, 1.85, 4.75, .8, .55), (.85, 4.8, 1.4, 1.1, 4.3, 1.3, .45)), wh, .5)
    tail = [T("tail", [(.5, 1.0, -2.3, .65), (2.3, .85, -2.0, .92), (3.35, .75, -.55, .85), (3.45, .55, .85, .25)], wh, .25)]
    eyes = eye(head, hc, 25, 2, .34, "#d08a20", rim="#8a5a3a", pr=.55, sink=.64, rs=.9)
    face = cface(head, A(hc), 1.16, 1.3, -.34, nose_c="#d8808a", line="#a8685c")
    wk = [rod(f"w{i}", tuple(P(.40, -.60, 1.30)), tuple(P(1.75, -.55-i*.30, 1.20)), .028, "#d8d2c6", mirror="x") for i in range(2)]
    return done("Persian cat sitting: round fluffy white cat with a flat face, small wide-set ears, big orange eyes, a full ruff and a plumed tail.",
                .35/7.6, core+head, [*core, *limbs, *head, ears, *fur, *tail, *paws, *wk], P(0, 1.0, 0), 3.3, skin=face, eyes=eyes, thick=.25)

@piece("sphynx_cat")
def sphynx():
    # sitting, 40 cm to the ear tips; bare wrinkled skin
    sk, dk, pk = "#d5aaa0", "#b4837c", "#e7a7a4"
    core, limbs, paws = sit(sk, w=.86, hipw=.98, fr=.74, neck=(4.9, .55, .62), pwid=1.12, fx=.60)
    hc = (0, 5.95, .80)
    head, P = chead(sk, hc, 1.0, wedge=True)
    ears = pointed_ear(P(.82, .62, -.20), [-4, 16, -40], 1.95, 1.65, sk, pk, blend=.12)
    tail = [T("tail", [(.2, .7, -2.3, .30), (1.8, .25, -2.0, .22), (2.45, .22, -.4, .17), (1.9, .20, 1.0, .09)], sk, .15)]
    F = Hide(core+head)
    def fold(n, pts, r=.05):
        q = [F.hits([ray])[0][0] for ray in pts]; return T(n, [(*p, r) for p in q], dk, mirror="x")
    cuts = [fold(f"neck{i}", [front(x, y) for x, y in ((0, y0), (.30, y0+.06), (.58, y0+.24))], .045) for i, y0 in enumerate((4.35, 3.95))]
    cuts += [fold("brow0", [front(x, y) for x, y in ((.10, 6.42), (.16, 6.75), (.30, 7.0))], .035), fold("brow1", [front(x, y) for x, y in ((0, 6.5), (0, 6.8), (0, 7.05))], .03),
             fold("belly", [side(1)(z, y) for z, y in ((-.1, 1.9), (-.55, 2.55), (-1.25, 2.85))], .05)]
    eyes = eye(head, hc, 26, 3, .31, "#a8a850", rim="#8a5a56", pr=.55, sink=.62, rs=.92)
    face = cface(head, A(hc), 1.0, 1.2, -.62, nose_c="#c87c80", line="#8a5450")
    return done("Sphynx cat sitting: hairless pinkish cat with enormous ears, big yellow-green eyes, wedge head, skin folds at neck and brow, thin whip tail.",
                .40/9.0, core+head, [*core, *limbs, *head, ears, *tail, *cuts, *paws], P(0, .68, 0), 2.3, skin=face, eyes=eyes, coat_mat="skin", coat_name="Skin")

@piece("maine_coon_cat")
def coon():
    # standing, 36 cm at the shoulder, long tabby coat
    tb, dk, cr = "#a68c6a", "#46382c", "#ece0c6"
    core, cl, paws = stand(tb, cw=1.08, depth=1.0, L=.90, legr=1.15, pw=1.25, x=.90)
    core += [T("body_neck", [(0, 5.0, 1.9, 1.35), (0, 6.3, 2.6, 1.05)], tb, .55), B("body_ruff", (0, 4.9, 2.35), (3.0, 3.1, 1.9), tb, .5)]
    hc = A([0, 7.0, 3.1])
    head, P = chead(tb, hc, 1.08)
    ears = pointed_ear(P(.82, .80, -.15), [-3, 14, -24], 1.55, 1.30, tb, "#d8b0a0", blend=.12)
    tips = [T("head_tuft", [(*P(1.45, 2.05, -.2), .11), (*P(1.72, 2.62, -.22), .035)], dk, .03, mirror="x")]
    fur = locks("body_lk", ((0, 4.6, 3.05, 0, 2.7, 2.85, .80), (.75, 4.9, 2.85, 1.15, 3.2, 2.6, .70), (1.0, 5.6, 2.5, 1.95, 4.3, 2.1, .55), (.95, 4.0, -.3, 1.10, 2.95, -.55, .55), (.9, 4.3, -2.6, 1.10, 3.1, -3.2, .60)), tb, .6)
    fur += locks("head_lk", ((.95, 6.6, 3.3, 1.9, 5.85, 2.9, .45),), tb)
    tp = [(0, 5.0, -2.7, .55), (0, 6.2, -3.9, .90), (0, 7.9, -4.0, 1.0), (0, 8.9, -3.0, .70), (0, 9.0, -2.0, .16)]
    tail = [T("tail", tp, tb, .25)]
    pale = patches("cream", core+cl+head+fur, [B("bib", (0, 4.2, 3.4), (2.8, 2.8, 2.0), cr), B("muz", P(0, -.75, 1.1), (1.25, .85, 1.0), cr)], cr, .03, blend=.2, only=["body_c", "body_r", "body_lk", "head_m", "head_ch"])
    st = [B(f"b{i}", (0, 5.0, z), (6.0, 3.6, .34), dk, rotate=[r, 0, 0]) for i, (z, r) in enumerate(((.55, -14), (-.45, -18), (-1.45, -22), (-2.5, -28)))]
    st.append(T("spine", [(0, 5.95, 1.0, .25), (0, 5.95, -2.8, .22)], dk))
    bs = patches("stripes", core, st, dk, .018, blend=0, only=["body_b", "body_h"])
    ls = patches("legstripes", cl, [B(f"l{i}", (1.0, y, 0), (1.6, .26, 9.0), dk, mirror="x") for i, y in enumerate((2.6, 1.85, 1.1))], dk, .018, blend=0, only=["leg_f", "leg_h"])
    pt = curve(tp, 20); rings = []
    for i, u in enumerate((.24, .46, .68, .97)):
        j = min(int(u*(len(pt)-1)), len(pt)-2); d = unit(pt[j+1][:3]-pt[j][:3]); rings.append(B(f"r{i}", pt[j][:3], (3.0, 3.0, .55 if i < 3 else 1.3), dk, rotate=R(frame(d, (1, 0, 0)))))
    tr = patches("rings", tail, rings, dk, .025, blend=0)
    hs = [M(f"h{i}", P(*a), P(*b), w, .5, dk, long=1.1, mirror="x" if a[0] else None) for i, (a, b, w) in enumerate((((0, 1.2, .5), (0, .45, 1.2), .24), ((.45, 1.1, .5), (.38, .40, 1.2), .22), ((.9, -.05, 1.0), (1.6, -.3, .3), .24), ((.85, -.45, 1.0), (1.5, -.75, .3), .22)))]
    hstr = patches("headstripes", head, hs, dk, .02, blend=0, only=["head_sk", "head_ch"])
    eyes = eye(head, hc, 26, 4, .29, "#a8a83c", rim="#e6d8bc", pr=.55, sink=.62, rs=.9)
    face = cface(head, hc, 1.08, 1.3, -.60, nose_c="#a85a4c", line="#4a2a20")
    wk = [rod(f"w{i}", tuple(P(.40, -.68, 1.22)), tuple(P(1.95, -.55-i*.34, 1.05)), .03, "#f0e8d8", mirror="x") for i in range(2)]
    return done("Maine coon cat standing: large long-haired brown tabby with tufted ears, a full ruff, striped legs and body and a huge plumed tail held high.",
                .36/6, core+head, [*core, *cl, *head, ears, *tips, *fur, *tail, pale, bs, ls, tr, hstr, *paws, *wk], P(0, .85, 0), 2.6, skin=face, eyes=eyes, thick=.28)

@piece("bloodhound")
def bloodhound():
    # sitting, 80 cm to the top of the head
    tan, dk, ec, lp = "#c88646", "#3a2e28", "#9a5a36", "#8a5638"
    core, limbs, paws = sit(tan, w=1.08, hipw=1.05, fr=1.12, neck=(4.75, .75, .90), pwid=1.15, fx=.80)
    core.append(T("body_dewlap", [(0, 5.3, 1.35, .55), (0, 4.0, 1.25, .75)], tan, .5))
    hc = (0, 6.05, 1.25)
    head, face, eyes, P = dhead(tan, hc, s=1.02, m=1.05, mr=(.62, .46), cheek=.95, el=8, er=.135, iris="#4a2410")
    head += [B("head_flew", P(.34, -.82, 1.15), (.62, 1.05, 1.0), tan, .18, mirror="x"), B("head_dome", P(0, .55, -.15), (1.2, 1.0, 1.25), tan, .3),
             T("head_brow", [(*P(.12, .50, .72), .17), (*P(.55, .40, .62), .15), (*P(.82, .05, .35), .09)], tan, .12, mirror="x")]
    ears = flap("head_ear", P(.78, .25, -.35), P(1.12, -2.30, .60), 1.40, .26, ec, mid=P(1.30, -.90, .15), out=(1, 0, .75))
    F = Hide(head)
    wr = [T(f"wr{i}", [(*(F.hits([front(x, y)])[0][0]), .035) for x, y in pts], lp, mirror="x") for i, pts in enumerate((((.02, 6.82), (.24, 6.92), (.46, 6.80)), ((.05, 6.55), (.08, 6.72), (.12, 6.88))))]
    tail = [T("tail", [(.2, 1.1, -2.2, .48), (1.7, .42, -2.7, .34), (3.4, .24, -2.9, .24), (4.7, .20, -2.6, .10)], tan, .25)]
    sad = patches("saddle", core+limbs+tail, [B("s", (0, 3.0, -2.1), (4.0, 3.9, 3.0), dk), B("t", (.8, .9, -2.6), (2.2, 1.6, 1.8), dk)], dk, .016, blend=.2, only=["body_h", "body_t", "leg_th", "tail"])
    lips = patches("lips", head, [B("l", P(0, -.95, 1.45), (1.5, .75, 1.0), lp)], lp, .016, blend=0, only=["head_flew", "head_muzzle"])
    return done("Bloodhound sitting: tan hound with very long hanging ears, wrinkled brow, drooping flews and dewlap, black back and a long tail on the ground.",
                .80/7.6, core+head, [*core, *limbs, *head, ears, *wr, *tail, sad, lips, *paws], P(0, .75, 0), 1.9, skin=face, eyes=eyes, thick=.25)

# ------------------------------------------------------------------ young with hooves
M_ = {"mirror": "x"}
def hoofed(about, b, parts_, hd, coat_extra, head_at, head_w, setting=("farm",), meat="meat", skin=()):
    ls = [(meat.capitalize(), meat, inflate(b.core, -.035, "#a8443c"), .6), ("Fur", "fur", [grp("coat", [*[x for x in parts_ if not x["name"].endswith(("_sinew", "_tendon"))], *hd["coat"], *coat_extra])], .85),
          ("Skin", "skin", list(skin), .55), ("Horn", "horn", [*b.horn, *hd["horn"]], .45), ("Eyes", "obsidian", hd["eyes"], .12), ("Bone", "bone", hd["bone"], .4)]
    ls = [l for l in ls if l[2]]
    lo, hi = zip(*[bounds([x for x in l[2]]) for l in ls]); lo, hi = np.min(lo, 0), np.max(hi, 0)
    off = A([-(lo[0]+hi[0])/2, -lo[1], -(lo[2]+hi[2])/2])
    out = [layer(n, m, [grp(n, s, at=R(off))], rough=r, hollow=(n == "Fur")) for n, m, s, r in ls]
    return about, out, {"setting": list(setting), "sockets": {"head": {"takes": "head", "at": R(A(head_at)+off), "size": head_w}}}

BODYN = ("barrel", "topline", "belly", "neck", "fl_blade", "fr_blade", "fl_tri", "fr_tri", "fl_point", "fr_point", "hl_thigh", "hr_thigh", "hl_ham", "hr_ham")

@piece("calf")
def calf():
    # young Ayrshire: 80 cm at the shoulder, red and white
    W, Br, Pk, H = "#f2ede2", "#a4522a", "#e6a89e", "#6a5040"
    b = hbody(H=.80, L=.82, belly=.51, r=.190, t=.078, c=W, hoof=dict(r=.042, h=.055, horn=H, cloven=True), step=.09)
    neck = [spl("neck", [(0, .64, .24, .12), (0, .76, .40, .09), (0, .85, .48, .078)], W, .04)]
    h = Head(Br)
    h.mass(spl("topline", [(0, .06, .02, .17), (0, .075, .28, .18), (0, .02, .56, .14), (0, -.04, .80, .125)], Br), spl("middle", [(0, -.08, .12, .16), (0, -.11, .40, .14), (0, -.12, .72, .12)], Br, .06),
           spl("orbit", [(.15, .08, .22, .05), (.165, .08, .32, .05), (.13, .05, .42, .04)], Br, .04, **M_), ball("muzzle", [0, -.09, .84], [.34, .27, .25], Pk, blend=.05), ball("chin", [0, -.20, .78], [.20, .11, .20], Pk, blend=.03))
    h.mass(patches("blaze", h.coat[:], [spl("b", [(0, .26, .10, .13), (0, .15, .40, .085), (0, .07, .68, .075), (0, -.02, .86, .13)], W)], W, .012, blend=0))
    h.nostril((.085, -.05, .93), 36, (.050, .040), 22, c="#8a4a44"); h.line("mouth", [(.93, -.17), (.86, -.18), (.76, -.175), (.66, -.155)], .014, "#8a4a44", deep=.012)
    h.eye((.165, .05, .32), 62, .074, .058, -8, sink=.12, iris="#2a1a12", el=6, brow=.6); h.ear((.17, .10, .06), (0, 20, -88), .46, .24, inner=Pk)
    hd = h.place((0, .93, .46), (30, 0, 0), .37)
    under = [*b.coat, *neck]
    pt = patches("red", under, [patch("neck_p", (0, .80, .34), (.50, .38, .30)), patch("sh_l", (.19, .66, .15), (.24, .34, .30)), patch("sh_l2", (.19, .76, .02), (.22, .22, .30)), patch("rump_l", (.18, .72, -.33), (.28, .34, .30)), patch("rump_l2", (.17, .62, -.22), (.22, .20, .20)),
                              patch("back", (-.04, .86, -.12), (.34, .18, .42)), patch("sh_r", (-.19, .68, .08), (.26, .36, .36)), patch("rump_r", (-.19, .62, -.28), (.26, .34, .36)), patch("mid_l", (.19, .60, -.04), (.16, .14, .18))], Br, .006, only=("barrel", "neck", "hl_thigh", "hr_thigh", "fl_blade", "fr_blade"), blend=.02)
    tl = [spl("tail", [(0, .76, -.40, .024), (0, .66, -.49, .018), (0, .46, -.50, .016), (0, .36, -.49, .014)], W, .02), spl("tuft", [(0, .37, -.49, .016), (0, .29, -.49, .036), (0, .20, -.485, .010)], Br, .008)]
    return hoofed("Calf standing: young red and white cow with long knobbly legs, cloven hooves, a short pink muzzle, ears out to the sides and a tufted tail.",
                  b, under, hd, [*tl, pt], (0, 1.03, .50), .17, meat="beef")

@piece("foal")
def foal():
    # 95 cm at the withers, very long legs, chestnut
    C, D, W, H, Mu = "#d0803e", "#8c4a22", "#f1e8da", "#4a382c", "#7a5048"
    b = hbody(H=.95, L=.78, belly=.60, r=.150, t=.066, c=C, hoof=dict(r=.038, h=.052, horn=H, cloven=False), step=.09, rump=1.05)
    neck = [spl("neck", [(0, .80, .24, .125), (0, .98, .38, .082), (0, 1.14, .46, .062)], C, .04)]
    h = Head(C)
    h.mass(spl("topline", [(0, .06, .02, .16), (0, .06, .28, .155), (0, .0, .56, .10), (0, -.03, .86, .09)], C), spl("middle", [(0, -.09, .14, .15), (0, -.10, .42, .12), (0, -.09, .72, .085), (0, -.08, .88, .09)], C, .06),
           ball("jowl", [.07, -.11, .22], [.15, .28, .36], C, blend=.05, mirror="x"), ball("muzzle", [0, -.07, .90], [.21, .20, .22], Mu, blend=.05))
    h.mass(patches("blaze", h.coat[:], [spl("b", [(0, .26, .26, .075), (0, .14, .42, .045), (0, .10, .70, .030)], W)], W, .012, blend=0))
    h.nostril((.062, -.045, .99), 40, (.040, .030), 30, c="#3a2420"); h.line("mouth", [(.99, -.13), (.90, -.155), (.80, -.15)], .012, "#4a2a22", deep=.010)
    h.eye((.14, .02, .30), 68, .074, .056, -10, sink=.12, iris="#1e120c", el=6, brow=.7); h.ear((.085, .17, .04), (-4, 20, -20), .36, .16, inner="#c89080")
    hd = h.place((0, 1.23, .45), (38, 0, 0), .34)
    mane = [spl("mane", [(0, 1.275, .42, .040), (0, 1.17, .34, .048), (0, 1.03, .26, .042), (0, .95, .19, .022)], D, .012), spl("forelock", [(0, 1.29, .45, .030), (0, 1.27, .53, .014)], D, .01)]
    under = [*b.coat, *neck]
    socks = patches("socks", b.coat, [box("low", [0, .10, 0], [1.0, .30, 1.6], W, round=.2)], W, .006, only=("fl_cannon", "fr_cannon", "hl_cannon", "hr_cannon", "fl_pastern", "fr_pastern", "hl_pastern", "hr_pastern"), blend=0)
    tl = [spl("tail", [(0, .90, -.37, .035), (0, .82, -.47, .050), (0, .66, -.50, .052), (0, .50, -.49, .018)], D, .03)]
    return hoofed("Foal standing: chestnut young horse with very long legs, short body, white blaze, short upright mane, pointed ears and a short brush tail.",
                  b, under, hd, [*mane, *tl, socks], (0, 1.30, .50), .13)

@piece("kid_goat")
def kid():
    # 40 cm at the shoulder, fawn and white
    C, W, D, Pk, H = "#dcb488", "#f6f2ea", "#8c6844", "#d89c94", "#5c4a3a"
    b = hbody(H=.42, L=.40, belly=.52, r=.092, t=.040, c=C, hoof=dict(r=.022, h=.030, horn=H, cloven=True), step=.05)
    neck = [spl("neck", [(0, .33, .12, .072), (0, .43, .21, .050), (0, .48, .24, .046)], C, .025)]
    h = Head(C)
    h.mass(spl("topline", [(0, .06, .04, .18), (0, .07, .28, .185), (0, .0, .56, .13), (0, -.05, .80, .10)], C), spl("middle", [(0, -.08, .14, .16), (0, -.11, .42, .13), (0, -.11, .74, .095)], C, .06),
           ball("muzzle", [0, -.08, .83], [.22, .20, .20], W, blend=.05), ball("chin", [0, -.17, .76], [.14, .09, .16], W, blend=.03))
    h.mass(patches("blaze", h.coat[:], [spl("b", [(0, .30, .20, .11), (0, .16, .45, .06), (0, .05, .72, .10), (0, -.08, .95, .13)], W)], W, .012, blend=0))
    h.nostril((.055, -.04, .91), 34, (.040, .026), 32, c="#8a5a54"); h.line("mouth", [(.93, -.13), (.86, -.155), (.76, -.15)], .012, "#7a4a44", deep=.010)
    h.eye((.17, .05, .34), 60, .074, .058, -8, sink=.12, iris="#8a5a20", el=6, brow=.6); h.ear((.17, .09, .08), (0, 16, -74), .56, .24, inner=Pk)
    h.horn.append(spl("horn", [(.09, .18, .14, .040), (.11, .30, .10, .028), (.13, .39, .04, .012)], "#8c7a62", mirror="x"))
    hd = h.place((0, .525, .235), (28, 0, 0), .225)
    under = [*b.coat, *neck]
    white = patches("white", under, [patch("flank_l", (.09, .36, -.05), (.11, .15, .14)), patch("flank_l2", (.085, .31, -.10), (.10, .10, .12)), patch("flank_l3", (.085, .40, .02), (.09, .08, .10)), patch("flank_l4", (.09, .33, .03), (.09, .09, .10)), patch("flank_r", (-.09, .36, .0), (.12, .14, .17)), patch("flank_r2", (-.085, .30, -.08), (.10, .12, .12))], W, .004, only=("barrel",), blend=.012)
    socks = patches("socks", b.coat, [box("low", [0, .045, 0], [.5, .12, .8], W, round=.2)], W, .004, only=("fl_cannon", "fr_cannon", "hl_cannon", "hr_cannon"), blend=0)
    knee = patches("knee", b.coat, [box("k", [0, .13, 0], [.5, .045, .8], D, round=.3)], D, .006, only=("fl_cannon", "fr_cannon"), blend=0)
    tl = [spl("tail", [(0, .39, -.195, .024), (0, .45, -.245, .030), (0, .505, -.26, .007)], W, .012)]
    return hoofed("Kid goat standing: small fawn and white young goat with long ears held out, two little horn buds, white blaze, knobbly legs, cloven hooves and a short upturned tail.",
                  b, under, hd, [*tl, white, socks, knee], (0, .59, .26), .095)

# ------------------------------------------------------------------ young water birds
def bird(about, K, down, shade_, wing, tipc, bill, feet, headtop=None, neck_h=0., flat_bill=True):
    """design units: a duckling about 14 high (centimetres)."""
    n = neck_h
    core = [B("body_belly", (0, 5.6, -.6), (6.8, 6.0, 8.2), down), T("body_rear", [(0, 5.6, -1.5, 2.8), (0, 6.0, -4.6, 1.5), (0, 6.9, -6.0, .25)], down, 1.2),
            B("body_breast", (0, 6.0, 1.3), (5.8, 5.8, 5.2), down, 1.0), T("body_neck", [(0, 7.0, 1.7, 2.2), (0, 9.4+n, 2.45, 1.55)], down, 1.2)]
    hc = A([0, 10.7+n, 2.7])
    head = [B("head_skull", hc, (4.6, 4.5, 4.6), down, .7), B("head_cheek", hc+[1.05, -.6, .7], (2.4, 2.4, 2.6), down, .6, mirror="x")]
    wings = [grp("body_wing", [M("w", (3.0, 7.1, 1.0), (3.05, 5.9, -3.6), 1.15, 2.9, wing, long=1.15), T("wt", [(3.0, 6.0, -2.4, .8), (2.55, 6.25, -4.1, .5), (1.9, 6.7, -5.1, .12)], wing, .5)], mirror="x", blend=.35)]
    if flat_bill:
        bl = [grp("bill", [T("up", [(0, 10.25+n, 4.5, .95), (0, 9.85+n, 6.2, .55)], bill, .2), B("tip", (0, 9.78+n, 6.2), (1.7, .55, 1.3), bill, .3),
                           B("base", (0, 10.1+n, 4.9), (2.2, 1.15, 1.6), bill, .4), T("low", [(0, 9.55+n, 4.6, .55), (0, 9.40+n, 6.0, .25)], bill, .12),
                           box("gap", [0, 9.55+n, 5.9], [3.0, .09, 2.4], "#9a5a20", mode="seam", blend=.12, round=0),
                           B("nostril", (.38, 10.38+n, 5.2), (.18, .16, .5), "#7a4418", .02, mirror="x")])]
    legs, webs = [], []
    for sx, nm in ((1, "r"), (-1, "l")):
        x, z = sx*1.75, -.1+sx*.55
        legs += [T(f"leg{nm}", [(x*.9, 3.6, -.5, .72), (x, 1.9, z-.55, .42), (x, .45, z, .40)], feet, .2)]
        toes = [(x, z+2.5), (x-1.3, z+2.0), (x+1.3, z+2.0)]
        webs += [T(f"toe{nm}{i}", [(x, .42, z, .42), (tx, .26, tz, .24)], feet) for i, (tx, tz) in enumerate(toes)]
        webs.append(grp(f"web{nm}", [poly("w", [(-.3, -.2), (.3, -.2), (1.3, 2.0), (0, 2.5), (-1.3, 2.0)], -.13, .13, feet)], at=[x, .2, z], rotate=[90, 0, 0]))
    eyes = eye(head, hc, 52, 9, .44, "#14100c", pupil="#0a0806", rim=None, sink=.55)
    coat = [*core, *head, *wings]
    if headtop:
        coat.append(patches("cap", head, [B("c", hc+[0, 2.1, -.6], (4.4, 3.0, 4.6), headtop), B("s", hc+[0, .2, -2.0], (2.0, 3.4, 2.0), headtop)], headtop, .06, blend=.4))
    if tipc:
        coat.append(patches("back", core, [B("b", (0, 8.6, -2.4), (6.2, 3.2, 5.8), shade_), B("t", (0, 6.6, -5.6), (3.0, 2.4, 2.4), shade_)], shade_, .05, blend=.3, only=["body_be", "body_re"]))
        wings[0]["mirror"] = "x"
    return done(about, K, core+head, coat, hc+[0, 1.3, 0], 4.5, horn=bl, eyes=eyes, extra=[("Skin", "skin", legs+webs, .5)], meat="poultry", coat_mat="feather", coat_name="Feathers",
                thick=.45, setting=("farm",))

@piece("duckling")
def duckling():
    # 14 cm high
    return bird("Duckling standing: round yellow downy body, big round head, flat orange bill, little folded wings, upturned tail and orange webbed feet.",
                .01, "#f7d354", None, "#f2c63e", None, "#f0952c", "#ea8a24")

@piece("gosling")
def gosling():
    # 24 cm high
    return bird("Gosling standing: olive-yellow downy goose chick with a grey-brown cap and back, longer neck, dark bill and grey webbed feet.",
                .0164, "#d8cc7c", "#8c8658", "#b4aa66", "#6e6a48", "#6a6258", "#7c7064", headtop="#9a9058", neck_h=1.3)

run(__file__)
