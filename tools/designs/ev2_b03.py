"""ev2 batch b03: 11 animals and creatures. python tools/designs/ev2_b03.py [id ...]  (writes candidates/c01.json)"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"tools"), str(ROOT/"tools/designs")]
from animal_kit import *
from animal_kit import clean
from sdfkit import ring as sring

X = (1, 0, 0); Y = (0, 1, 0); Z = (0, 0, 1)
def B(n, at, d, c, blend=0, **k): return ball(n, R(at), R(d if isinstance(d, (list, tuple)) else [d]*3), c, blend=blend, **k)
def T(n, pts, c, blend=0, **k): return spl(n, pts, c, blend, **k)
def F(n, a, b, w, th, c, nrm=X, long=1.08, blend=0, **k):
    "flat blade (feather, fin) from a to b, width w, thickness th along nrm"
    return muscle(n, a, b, th, w, c, blend, out=nrm, long=long, **k)
def rod(n, a, b, r, c, rd=.3, **k): return {"name": n, "brush": "cylinder", "from": R(a), "to": R(b), "radius": round(r, 4), "color": c, "round": rd, "blend": k.pop("blend", 0), **k}
def eyes(coat, centre, az, el, r, iris="#171210", pupil=None, sink=.45, mirror="x"):
    "eye pair where the ray from (az, el) meets the skin round centre; iris disc with pupil and glint"
    P, N = Hide(coat).hits([look(centre, az, el)(0, 0)]); p, n = P[0], N[0]; q = p-n*r*sink; k = {"mirror": mirror} if mirror else {}
    e = [B("eye", q, 2*r, iris, **k)]
    if pupil: e.append(B("pupil", q+n*r*.55, r*1.05, pupil, **k))
    e.append(B("glint", q+n*r*1.02+A([0, r*.36, 0]), r*.42, "#f6f6f0", **k))
    return e

def solid(sh): return [({**x, "children": solid(x["children"])} if "children" in x else x) for x in sh if x["name"] != "spots"]
def make(t, layers, aka, about, is_=None, k=1.0, head=None, parts=None, hollow=(), setting=("forest",), ground=False):
    """layers: [(name, material, shapes, roughness[, metallic])]; head: (at, size) in design units."""
    layers = [l for l in layers if l[2]]
    lo, hi = zip(*[bounds(solid(l[2])) for l in layers]); lo, hi = np.min(lo, 0), np.max(hi, 0)
    off = A([-(lo[0]+hi[0])/2, -lo[1] if ground else 0, -(lo[2]+hi[2])/2])
    lt = {l[0]: {"material": l[1], **({"hollow": True} if l[0] in hollow else {})} for l in layers}
    extra = {"setting": list(setting)}
    if head: extra["sockets"] = {"head": {"takes": "head", "at": R((A(head[0])+off)*k), "size": round(head[1]*k, 4)}}
    if parts: extra["parts"] = {n: {"layers": v, "joint": "loose"} for n, v in parts.items()}
    out = [L(l[0], [grp(l[0], [grp("m", l[2], at=R(off))], size=round(k, 5))] if k != 1 else [grp(l[0], l[2], at=R(off))], l[3], l[4] if len(l) > 4 else 0) for l in layers]
    d = ROOT/"everyday/props/animals"/t/"candidates"; d.mkdir(exist_ok=True)
    tg = tags(is_ or t, aka, "ground", lt, **extra)
    json.dump(clean({"about": about, "tags": tg, "layers": out}), open(d/"c01.json", "w"), indent=1, default=float); print(t)

def meat(core, d, c="#a8443c"): return inflate(core, -d, c)


# ------------------------------------------------------------------ swordfish (design = metres)
def swordfish():
    top, mid, sil, fin, dk = "#4a86bc", "#7fb0d6", "#f2f6f8", "#8f9fe0", "#55749a"
    y = .66
    core = [B("body", (0, y, .12), (.34, .54, 1.45), mid), B("chest", (0, y+.01, .40), (.33, .52, .80), mid, .08),
            T("rear", [(0, y, -.20, .15), (0, y, -.62, .085), (0, y+.01, -.98, .042)], mid, .07),
            T("snout", [(0, y+.02, .62, .17), (0, y+.03, .86, .095), (0, y+.035, 1.02, .048)], mid, .07)]
    bill = [T("sword", [(0, y+.045, .96, .056), (0, y+.05, 1.40, .032), (0, y+.052, 1.90, .014)], dk, .02),
            T("jaw", [(0, y-.085, .66, .07), (0, y-.075, .88, .035), (0, y-.05, 1.08, .012)], sil, .015)]
    skin = core+[]
    back = patches("back", core, [B("u", (0, y+.34, .0), (.8, .5, 2.4), top)], top, .004)
    belly = patches("belly", core, [B("d", (0, y-.27, .22), (.8, .42, 1.75), sil), B("cheek", (0, y-.08, .66), (.6, .26, .42), sil)], sil, .007)
    band = patches("band", core, [B(f"s{i}", (.17-.004*i*i*.5, y+.045+.018*(i % 2), .46-.11*i), (.14, .042, .075), "#f4ecd2", mirror="x") for i in range(10)], "#f4ecd2", .009, blend=0)
    fins = [F("dorsal", (0, y+.20, .42), (0, y+.64, .10), .25, 0.051, fin), F("dorsal_tip", (0, y+.45, .22), (0, y+.66, .02), .07, 0.050, fin),
            F("dorsal_back", (0, y+.22, .24), (0, y+.33, -.02), .13, 0.050, fin), F("dorsal_low", (0, y+.23, .05), (0, y+.22, -.30), .06, 0.050, fin),
            F("dorsal2", (0, y+.06, -.66), (0, y+.15, -.78), .05, 0.050, fin), F("anal", (0, y-.20, -.20), (0, y-.40, -.42), .14, 0.050, fin),
            F("anal2", (0, y-.06, -.66), (0, y-.15, -.78), .05, 0.050, fin),
            F("tail_up", (0, y, -.95), (0, y+.34, -1.17), .15, 0.050, fin), F("tail_up2", (0, y+.27, -1.13), (0, y+.56, -1.34), .07, 0.050, fin),
            F("tail_dn", (0, y, -.95), (0, y-.34, -1.17), .15, 0.050, fin), F("tail_dn2", (0, y-.27, -1.13), (0, y-.54, -1.32), .07, 0.050, fin),
            B("keel", (0, y, -.90), (.16, .045, .22), top, .02),
            F("pec", (.13, y-.12, .38), (.34, y-.53, -.02), .17, .095, fin, nrm=(1, .5, 0), long=1.0, mirror="x"),
            F("pelvic", (.05, y-.22, .28), (.085, y-.43, .08), .09, .09, fin, long=.94, mirror="x")]
    head = [B("gill", (.158, y-.02, .46), (.05, .34, .10), "#7d9bb0", .0, rotate=[0, 0, 0], mirror="x"), B("gill_in", (.15, y-.02, .49), (.06, .33, .10), sil, .0, mirror="x")]
    E = eyes(core, (0, y+.06, .70), 72, 6, .052, "#d9cf9a", "#14100c")
    make("swordfish", [("Fish", "fish", meat(core, .03), .6), ("Skin", "skin", [grp("coat", [*core, back, belly, band, *fins, *bill, *head])], .35), ("Eyes", "obsidian", E, .12)],
         ["sailfish", "marlin", "billfish", "broadbill"], "Swordfish: deep blue back, silver belly with a pale dotted flank line, long flat sword over a short lower jaw, tall sickle back fin and crescent tail.",
         head=((0, y+.17, .72), .23), hollow=("Skin",), setting=("harbour",), ground=True)

# ------------------------------------------------------------------ narwhal
def narwhal():
    g, gd, lt, ft = "#a9b6c2", "#77879a", "#eef1f2", "#8294aa"
    core = [B("chest", (0, .56, .45), (.88, .98, 1.80), g), B("head", (0, .68, 1.18), (.70, .74, .90), g, .18), B("melon", (0, .80, 1.34), (.56, .56, .60), g, .10),
            T("rear", [(0, .55, .10, .42), (0, .46, -.65, .28), (0, .38, -1.25, .15), (0, .40, -1.70, .075)], g, .16)]
    belly = patches("belly", core, [B("d", (0, .12, .55), (1.3, .80, 2.7), lt, rotate=[-5, 0, 0]), B("chin", (0, .46, 1.45), (.9, .36, .7), lt)], lt, .012, blend=.08)
    back = patches("back", core, [B("u", (0, 1.04, .45), (.7, .42, 2.1), gd), T("u2", [(0, .88, -.3, .2), (0, .62, -1.2, .12), (0, .52, -1.6, .08)], gd), B("cap", (0, 1.10, 1.24), (.6, .3, .55), gd)], gd, .008, blend=.08)
    rng = np.random.default_rng(4); sp = []
    for i in range(34):
        z = 1.0-i*.065+rng.uniform(-.04, .04); a = [.9, .55, .72, 1.08][i % 4]+rng.uniform(-.1, .1)
        yy = .57-.1*max(0, -z); rr = max(.16, .47-.19*max(0, -z))
        sp.append(B(f"m{i}", (rr*math.sin(a), yy+rr*1.05*math.cos(a), z), (rng.uniform(.10, .19), rng.uniform(.07, .13), rng.uniform(.09, .17)), gd, mirror="x"))
    mott = patches("mottle", core, sp, "#66768a", .017, blend=0)
    fins = [F("flipper", (.36, .40, .72), (.72, .06, .40), .30, .09, ft, nrm=(.7, .7, 0), blend=.04, mirror="x"),
            F("fluke", (0, .40, -1.62), (.56, .36, -2.02), .32, .075, ft, nrm=Y, long=1.15, blend=.04, mirror="x"),
            F("fluke_tip", (.34, .38, -1.90), (.70, .36, -2.10), .14, .05, ft, nrm=Y, blend=.02, mirror="x"),
            F("ridge", (0, .80, -.42), (0, .66, -.95), .10, .06, gd, blend=.04)]
    mouth = [groove("mouth", Hide(core), side(), [(1.66, .66), (1.52, .60), (1.36, .61)], .022, "#2b333c", .02, mirror="x")]
    E = eyes(core, (0, .72, 1.28), 68, -2, .045, "#151a20", None)
    tusk = [rod("tusk", (0, .74, 1.55), (0, 1.06, 2.20), .058, "#cdb58c", .2), rod("tusk2", (0, 1.04, 2.16), (0, 1.33, 2.76), .040, "#d8c49c", .1),
            rod("tip", (0, 1.31, 2.72), (0, 1.46, 3.02), .022, "#e6d7b4", .9)]
    tusk += [B(f"twist{i}", (0, .74+.72*u, 1.55+1.47*u), (.124-.085*u, .026, .124-.085*u), "#a98f68", rotate=[64, 0, 20]) for i, u in enumerate((.08, .17, .26, .35, .44, .53, .62, .71, .80))]
    make("narwhal", [("Fish", "meat", meat(core, .05), .6), ("Skin", "skin", [grp("coat", [*core, belly, back, mott, *fins, *mouth])], .4), ("Ivory", "ivory", tusk, .4), ("Eyes", "obsidian", E, .1)],
         ["unicorn whale", "tusked whale", "arctic whale"], "Narwhal: plump grey whale with a round forehead, pale belly, mottled flanks, two flippers, wide tail flukes and one long twisted tusk.",
         head=((0, .87, 1.28), .58), hollow=("Skin",), setting=("harbour",), ground=True)

# ------------------------------------------------------------------ electric eel
def electric_eel():
    g, dk, tan, fin = "#7b95aa", "#566c7e", "#dcc08c", "#9ab0c2"
    path = [(.06, .115, .98, .090), (.02, .125, .72, .118), (-.10, .120, .38, .125), (.06, .115, .03, .120), (.36, .110, -.20, .110),
            (.38, .115, -.52, .092), (.04, .150, -.68, .072), (-.30, .27, -.80, .048), (-.52, .40, -.92, .022)]
    core = [T("body", path, g), B("head", (.065, .112, 1.02), (.23, .165, .34), g, .05), B("snout", (.07, .10, 1.15), (.17, .11, .17), g, .03)]
    under = T("under", [(x, y-r*.30, z, r*.76) for x, y, z, r in path[:7]], tan)
    bel = patches("belly", core, [under, B("chin", (.07, .03, 1.02), (.3, .12, .42), tan)], tan, .004, only=["body", "head", "snout"])
    ridge = T("ridge", [(x, y+r*.93, z, max(.016, r*.20)) for x, y, z, r in path[2:]], dk, .02)
    anal = T("anal", [(x, y-r*.80, z, max(.018, r*.30)) for x, y, z, r in path[3:]], fin, .02)
    paddle = F("tail", (-.47, .39, -.90), (-.62, .45, -.99), .09, .022, fin, nrm=(.7, 0, -.7), blend=.02)
    pec = [F("pec", (.135, .09, .80), (.28, .035, .66), .10, .022, fin, nrm=(.3, 1, 0), blend=.008), F("pec2", (-.02, .09, .80), (-.17, .035, .68), .10, .022, fin, nrm=(-.3, 1, 0), blend=.008)]
    H = Hide(core)
    face = [groove("mouth", H, side(1), [(1.20, .092), (1.10, .078), (.99, .088)], .012, "#222c34", .012), groove("mouth2", H, side(-1), [(1.20, .092), (1.10, .078), (.99, .088)], .012, "#222c34", .012),
            groove("gill", H, side(1), [(.90, .19), (.855, .125), (.88, .05)], .010, "#2c3a46", .009), groove("gill2", H, side(-1), [(.90, .19), (.855, .125), (.88, .05)], .010, "#2c3a46", .009)]
    spots = patches("pits", core, [B(f"d{i}", (.02+.03*(i % 2), .2, 1.05-.055*i), (.028, .2, .028), "#c4cfd6") for i in range(5)], "#a9bac6", .006, only=["body", "head"], blend=0)
    E = []
    for sg in (1, -1):
        P, N = H.hits([look((.065, .13, 1.07), 62*sg, 16)(0, 0)]); p, n = P[0], N[0]
        E += [B(f"rim{sg}", p-n*.012, .042, "#c8b98c"), B(f"eye{sg}", p+n*.001, .027, "#101418"), B(f"glint{sg}", p+n*.012+A([0, .010, 0]), .009, "#f4f4ee")]
    make("electric_eel", [("Fish", "fish", meat(core, .022), .6), ("Skin", "skin", [grp("coat", [*core, bel, ridge, anal, paddle, spots, *pec, *face])], .3), ("Eyes", "obsidian", E, .12)],
         ["eel", "shock eel", "knifefish"], "Electric eel lying in an S bend with its tail tip raised: long grey-blue body, broad flat head, tan throat and belly, a long ribbon fin below and small side fins.",
         k=.92, head=((.066, .192, 1.04), .20), hollow=("Skin",), setting=("harbour",), ground=True)

# ------------------------------------------------------------------ chameleon (design in decimetres: k = .1)
def chameleon():
    g, gd, yl, wh, br = "#7ed455", "#3fa860", "#e2e656", "#f2f7ea", "#96684a"
    by = 1.55
    core = [B("belly", (0, by+.62, -.12), (.62, 1.25, 1.95), g), B("chest", (0, by+.45, .40), (.56, .88, 1.05), g, .15),
            B("hip", (0, by+.50, -.82), (.48, .85, .90), g, .2), T("neck", [(0, by+.55, .55, .34), (0, by+.72, 1.00, .30)], g, .15),
            B("skull", (0, by+.75, 1.15), (.64, .60, .80), g, .12)]
    face = [B("snout", (0, by+.66, 1.48), (.38, .34, .62), g, .14), B("jaw", (0, by+.52, 1.20), (.44, .26, .86), g, .08),
            F("casque", (0, by+.85, 1.20), (0, by+1.48, .72), .52, .20, g, blend=.10), B("brow", (.22, by+1.00, 1.32), (.20, .12, .50), "#a8a046", .03, rotate=[22, 0, 0], mirror="x")]
    stripes = patches("bands", core, [B(f"s{i}", (0, by+.7, z), (1.4, 1.9, w), yl, rotate=[-12, 0, 0]) for i, (z, w) in enumerate(((.50, .15), (.08, .19), (-.34, .19), (-.76, .16)))], yl, .012, blend=0)
    dark = patches("dark", core, [B(f"d{i}", (0, by+.75, z), (1.4, 1.4, .13), gd, rotate=[-12, 0, 0]) for i, z in enumerate((.29, -.13, -.55))], gd, .008, blend=0)
    line = patches("line", core, [B(f"l{i}", (.3, y_, z), (.3, .085, ln), wh, mirror="x") for i, (y_, z, ln) in enumerate(((by+.73, .55, .30), (by+.76, .16, .34), (by+.72, -.25, .30), (by+.63, -.62, .24)))], wh, .009, blend=0)
    tail = [T("tail", [(0, by+.45, -1.05, .27), (0, by+.22, -1.52, .20), (0, by-.38, -1.72, .16), (0, by-.98, -1.55, .135), (0, by-1.10, -1.08, .12), (0, by-.78, -.82, .105),
                       (0, by-.45, -.98, .09), (0, by-.50, -1.28, .078), (0, by-.72, -1.32, .066), (0, by-.78, -1.17, .058)], g, .08)]
    tband = [B(f"tb{i}", p, d, yl) for i, (p, d) in enumerate((((0, by+.20, -1.53), (.6, .15, .6)), ((0, by-.45, -1.71), (.6, .14, .6)), ((0, by-1.14, -1.33), (.13, .5, .5))))]
    tb = patches("tail_bands", tail, tband, yl, .008, blend=0)
    crest = []
    pts = [(by+1.19, .42), (by+1.245, .24), (by+1.27, .04), (by+1.275, -.18), (by+1.25, -.42), (by+1.20, -.62), (by+1.09, -.82), (by+.95, -1.02), (by+.82, -1.20), (by+.66, -1.36), (by+.50, -1.56)]
    crest = [B(f"sp{i}", (0, yy, z), (.08, .13, .10), "#b9b24a", .01, rotate=[-8-i*5, 0, 0]) for i, (yy, z) in enumerate(pts)]
    chin = [B(f"ch{i}", (0, by+.40+.012*i*i, 1.50-.17*i), (.08, .12, .09), "#b9b24a", .01) for i in range(5)]
    legs, toes = [], []
    for sx, dz in ((1, .10), (-1, -.14)):
        n = "r" if sx > 0 else "l"
        for m, hip, knee, foot in (("f", (.22, by+.40, .50), (.62, by+.52, .34+dz), (.22, by-.04, .78+dz)), ("h", (.20, by+.40, -.72), (.62, by+.56, -.42+dz), (.22, by-.04, -.66+dz))):
            h, kn, ft = [(sx*p[0], p[1], p[2]) for p in (hip, knee, foot)]
            legs += [T(f"{n}{m}_thigh", [(*h, .20), (*kn, .125)], g, .10), T(f"{n}{m}_shin", [(*kn, .12), (*ft, .085)], g, .06), B(f"{n}{m}_wrist", ft, (.24, .22, .26), g, .05),
                     T(f"{n}{m}_toe_out", [(ft[0], ft[1], ft[2], .085), (sx*.30, by-.22, ft[2]+.14, .072), (sx*.20, by-.38, ft[2]+.20, .05)], g, .03),
                     T(f"{n}{m}_toe_in", [(ft[0], ft[1], ft[2], .085), (sx*.03, by+.00, ft[2]-.14, .070), (-sx*.19, by-.14, ft[2]-.20, .05)], g, .03)]
    H = Hide(core+face)
    mouth = [groove("mouth", H, side(sg), [(1.80, by+.64), (1.45, by+.56), (1.12, by+.60)], .028, "#3d6a26", .03) for sg in (1, -1)]
    P, N = H.hits([look((0, by+.82, 1.22), 78, 6)(0, 0)]); p, n = P[0], N[0]
    q = p+n*.01
    turret = [B("turret", q-n*.04, .40, "#7cc050", .03, mirror="x"), B("turret_ring", q+n*.07, .27, "#8a9a40", .015, mirror="x"), B("turret_in", q+n*.11, .22, "#b8c860", .01, mirror="x")]
    E = [B("iris", q+n*.19, .13, "#c8862a", mirror="x"), B("pupil", q+n*.235, .078, "#100c08", mirror="x"), B("glint", q+n*.265+A([0, .03, .01]), .032, "#f6f6f0", mirror="x")]
    wood = [T("branch", [(0, by-.20, 1.85, .10), (.02, by-.19, .70, .14), (-.02, by-.22, -.40, .145), (0, by-.20, -1.30, .12)], br),
            T("fork", [(0, by-.22, .25, .12), (.04, by-.90, .35, .12), (0, .14, .28, .15)], br, .05),
            T("twig1", [(0, by-.22, 1.35, .07), (.30, by-.42, 1.52, .045)], br, .02), T("twig2", [(0, by-.22, -.90, .07), (-.34, by-.02, -1.02, .04)], br, .02),
            B("foot", (0, .08, .28), (.95, .24, .95), br, .08)]
    make("chameleon", [("Meat", "meat", meat(core, .10), .6), ("Skin", "skin", [grp("coat", [*core, *face, *tail, *legs, stripes, dark, line, tb, *crest, *chin, *turret, *mouth])], .45),
                       ("Wood", "wood", wood, .85), ("Eyes", "obsidian", E, .12)],
         ["lizard", "veiled chameleon", "color changing lizard"], "Green chameleon on a forked twig: tall casque, turret eyes, yellow bands and a white flank line, a spiny back, gripping feet and a curled tail.",
         k=.1, head=((0, by+1.04, 1.24), .56), hollow=("Skin",), setting=("forest",), ground=True)

# ------------------------------------------------------------------ frog prince (design in decimetres: k = .1)
def frog_prince():
    g, gd, cr, ft, pad, pd = "#7ab62e", "#5a9224", "#e6e0a4", "#c9b63a", "#4f8c38", "#3c7030"
    core = [B("body", (0, .50, -.10), (.80, .70, .92), g, rotate=[-32, 0, 0]), B("chest", (0, .50, .16), (.66, .62, .56), g, .14),
            B("head", (0, .80, .25), (.76, .46, .60), g, .14), B("muzzle", (0, .76, .43), (.56, .31, .36), g, .08)]
    belly = patches("belly", core, [B("u", (0, .40, .42), (.64, .66, .50), cr), B("lip", (0, .66, .50), (.80, .17, .50), cr)], cr, .012, blend=.04)
    spots = patches("spots", core, [B(f"s{i}", (x, y, z), d, gd) for i, (x, y, z, d) in enumerate(((.20, .86, -.18, .12), (-.14, .88, -.08, .09), (.30, .66, -.36, .10), (-.28, .74, -.26, .13), (.02, .70, -.46, .10)))], gd, .006, blend=0)
    legs = []
    for sx in (1, -1):
        n = "r" if sx > 0 else "l"; P = lambda x, y, z, r: (sx*x, y, z, r)
        legs += [T(n+"_thigh", [P(.24, .36, -.32, .17), P(.50, .44, -.10, .14), P(.60, .43, .05, .11)], g, .04),
                 T(n+"_shin", [P(.60, .42, .05, .095), P(.60, .22, -.20, .085), P(.50, .14, -.32, .065)], g, .02),
                 T(n+"_hfoot", [P(.50, .14, -.32, .062), P(.60, .10, -.10, .055), P(.64, .09, .06, .050)], ft, .02),
                 T(n+"_arm", [P(.24, .55, .20, .13), P(.43, .40, .28, .09), P(.34, .12, .46, .062)], g, .05),
                 B(n+"_hand", (sx*.35, .10, .48), (.15, .09, .15), ft, .03)]
        for i, (ax, az) in enumerate(((-.12, .20), (.02, .23), (.16, .16))):
            legs += [T(f"{n}_ftoe{i}", [(sx*.35, .095, .48, .040), (sx*(.35+ax), .08, .48+az, .028)], ft, .02), B(f"{n}_fpad{i}", (sx*(.35+ax), .082, .48+az), .075, ft, .01)]
        for i, (tx, tz) in enumerate(((.80, .22), (.66, .30), (.52, .26))):
            legs += [T(f"{n}_htoe{i}", [(sx*.62, .09, .03, .045), (sx*tx, .08, tz, .030)], ft, .02), B(f"{n}_hpad{i}", (sx*tx, .082, tz), .08, ft, .01)]
    sockets_ = [B("eyedome", (.27, .99, .28), .34, g, .06, mirror="x")]
    H = Hide(core+sockets_)
    mouth = [groove("mouth", H, front, [(-.34, .80), (-.17, .735), (0, .72), (.17, .735), (.34, .80)], .013, "#46601c", .016),
             B("nostril", (.07, .845, .595), (.035, .03, .05), "#2c3c14", .005, mode="sub", mirror="x")]
    E = []
    q = A([.285, 1.005, .30]); n = unit([.45, .08, .89])
    E = [B("white", q+n*.045, .27, "#d96a1c", mirror="x"), B("pupil", q+n*.095, .20, "#140d0a", mirror="x"), B("glint", q+n*.18+A([-.01, .05, 0]), .055, "#f8f8f2", mirror="x")]
    lid = [T("lid", [(.16, 1.09, .38, .026), (.28, 1.15, .37, .030), (.41, 1.07, .34, .026)], g, .01, mirror="x")]
    leaf = [lathe("pad", [0, .04, 0], [[.86, -.04], [.93, -.008], [.90, .030], [0, .045]], pad),
            box("notch", [0, .04, -.88], [.30, .3, .55], pad, mode="sub", rotate=[0, 45, 0]),
            *[box(f"vein{i}", [0, .09, 0], [.018, .022, 1.55], pd, rotate=[0, a, 0]) for i, a in enumerate((20, 62, 104, 146))]]
    cy = 1.06
    def cone(n, at, r, h): return {"name": n, "brush": "cylinder", "from": R(at), "to": R((at[0]*1.12, at[1]+h, at[2])), "radius": r, "color": "#f0b92c", "round": .2, "blend": 0}
    crown = [cyl("band", [0, cy+.07, .18], .185, .14, "#e9ae22", round=.15), cyl("bore", [0, cy+.12, .18], .13, .14, "#e9ae22", mode="sub"),
             cyl("lower", [0, cy+.015, .18], .20, .04, "#f4c43a", round=.5)]
    for i in range(5):
        a = math.radians(i*72); x, z = .158*math.sin(a), .158*math.cos(a)
        top = (x*1.20, cy+.34, .18+z*1.20)
        crown += [rod(f"point{i}", (x, cy+.11, .18+z), (x*1.09, cy+.22, .18+z*1.09), .045, "#e9ae22"), rod(f"tip{i}", (x*1.09, cy+.21, .18+z*1.09), top, .024, "#e9ae22"), B(f"pearl{i}", top, .075, "#f8ce48")]
    crown.append(B("jewel", (0, cy+.07, .365), (.07, .08, .04), "#c02a3a"))
    make("frog_prince", [("Meat", "meat", meat(core, .08), .6), ("Skin", "skin", [grp("coat", [*core, *sockets_, *legs, belly, spots, *lid, *mouth])], .35),
                         ("Eyes", "obsidian", E, .1), ("Leaf", "leaf", leaf, .6), ("Gold_crown", "gold", crown, .28, 1)],
         ["frog with crown", "frog king", "enchanted prince", "toad prince"], "Frog prince: plump green frog with a cream throat and big eyes, sitting on a lily pad, wearing a small gold crown with five points that lifts off.",
         k=.087, head=((0, 1.085, .20), .56), parts={"crown": ["Gold_crown"]}, hollow=("Skin",), setting=("garden",))

# ------------------------------------------------------------------ wings from feathers (griffin, pegasus, phoenix)
def wing(n, sg, root, wrist, tip, trail, nrm, cols, th=.05, nprim=9, nsec=7, wp=.17, lens=1.0):
    """arm root-wrist-tip is the leading edge; trail: the direction secondaries point. cols: (bone, coverts, mid, flight)"""
    root, wrist, tip, trail, nrm = [A(v)*[sg, 1, 1] for v in (root, wrist, tip, trail, nrm)]; trail = unit(trail); nrm = unit(nrm)
    bone, cov, md, fl = cols; hand = unit(tip-wrist); reach = np.linalg.norm(tip-wrist)
    th = max(th, .054); out = [T(n+"_arm", [(*root, th*1.5), (*mix(root, wrist, .55)-trail*.04, th*1.3), (*wrist, th*1.1), (*mix(wrist, tip, .55), th*.55)], bone, .03)]
    for i in range(nsec):
        u = (i+.3)/nsec; a = mix(root, wrist, u)+trail*.02; d = unit(mix(trail, unit(trail*.8+hand*.6), u)); l = lens*reach*(.55+.18*u)
        out += [F(f"{n}_sec{i}", a+nrm*.004*(i % 2), a+d*l, wp, th*.66, fl, nrm=nrm), F(f"{n}_mid{i}", a+nrm*th*.35, a+d*l*.62+nrm*th*.35, wp*.95, th*.7, md, nrm=nrm), F(f"{n}_cov{i}", a+nrm*th*.6-trail*.03, a+d*l*.30+nrm*th*.6, wp*.9, th*.8, cov, nrm=nrm)]
    for i in range(nprim):
        u = i/(nprim-1); a = mix(wrist, tip, u*.82); d = unit(mix(unit(trail*.8+hand*.6), hand, u**.8)); l = lens*reach*(.78-.16*u+.14*math.sin(u*3))
        out.append(F(f"{n}_pri{i}", a+nrm*.006*(i % 2), a+d*l, wp*.86, th*.62, fl, nrm=nrm, long=1.04))
        out.append(F(f"{n}_pmid{i}", a+nrm*th*.35, a+d*l*.55+nrm*th*.35, wp*.8, th*.7, md, nrm=nrm))
    return out

# ------------------------------------------------------------------ griffin
def griffin():
    tn, tl, br, bd, wh, yl, dk = "#e0ac66", "#f4d8a0", "#b08254", "#8a6440", "#faf7ee", "#ffc428", "#4a3626"
    core = [B("chest", (0, .98, .38), (.62, .74, .80), tn), B("belly", (0, .93, -.05), (.48, .52, .85), tn, .18), B("hips", (0, 1.00, -.52), (.50, .60, .62), tn, .18)]
    ruff = [T("neck", [(0, 1.02, .52, .28), (0, 1.38, .72, .19), (0, 1.62, .82, .145)], wh, .10), B("bib", (0, 1.05, .70), (.44, .54, .28), wh, .10),
            B("skull", (0, 1.70, .87), (.36, .34, .42), wh, .08), B("cheek", (0, 1.62, .92), (.34, .26, .36), wh, .08)]
    tufts = []
    for i, (y, z, r, dn) in enumerate(((1.40, .72, .22, .22), (1.17, .66, .29, .24), (1.02, .62, .31, .22))):
        for j, a in enumerate((-105, -63, -21, 21, 63, 105)):
            s, c = math.sin(math.radians(a+(i % 2)*16)), math.cos(math.radians(a+(i % 2)*16))
            tufts.append(F(f"tuft{i}_{j}", (s*r*.85, y+.08, z+c*r*.80), (s*r*1.14, y-dn*.7, z+c*r*1.02), .12, .05, wh, nrm=(s, .2, c), blend=.01))
    ears = [F("ear", (.11, 1.83, .80), (.19, 2.00, .70), .10, .05, wh, nrm=Z, blend=.02, mirror="x"), F("ear_in", (.12, 1.85, .822), (.175, 1.965, .745), .045, .04, "#c9a88a", nrm=Z, mirror="x")]
    brow = [T("brow", [(.05, 1.765, 1.085, .030), (.135, 1.775, 1.02, .040), (.17, 1.745, .93, .022)], "#d8d0c0", .02, mirror="x")]
    beak = [T("beak", [(0, 1.685, 1.02, .100), (0, 1.700, 1.16, .082), (0, 1.660, 1.265, .056), (0, 1.565, 1.280, .022)], yl, .01),
            B("cere", (0, 1.70, 1.05), (.19, .17, .15), "#f4c848", .03), T("lower", [(0, 1.605, 1.02, .062), (0, 1.585, 1.14, .040), (0, 1.578, 1.19, .022)], "#d99a18", .008),
            B("nostril", (.064, 1.73, 1.12), (.022, .018, .045), "#5a3c10", .004, mode="sub", mirror="x")]
    body_feather = patches("mantle", core, [B("f", (0, 1.14, .48), (.9, .80, .72), br)], br, .012, blend=0)
    light = patches("under", core, [B("u", (0, .66, -.25), (.6, .28, 1.0), tl)], tl, .006)
    scall = [F(f"sc{i}_{j}", (sg*(.30-.02*i), 1.10-.17*j, .50-.12*i+.05*j), (sg*(.335-.02*i), .97-.17*j, .42-.12*i+.05*j), .11, .03, (br, bd)[(i+j) % 2], nrm=(sg, 0, .25))
             for sg in (1, -1) for i in range(3) for j in range(2) for _ in [0] if True]
    front_, claws, hind = [], [], []
    for sx, dz in ((1, .14), (-1, -.10)):
        n = "r" if sx > 0 else "l"; x = sx*.22; z = .50+dz
        front_ += [B(n+"_shoulder", (sx*.20, .96, .44), (.26, .50, .36), br, .09), T(n+"_upper", [(sx*.21, .92, .42, .14), (x, .66, z-.10, .105), (x, .44, z-.01, .072)], br, .05),
                   B(n+"_trouser", (x, .58, z-.07), (.17, .30, .20), bd, .04)]
        claws += [T(n+"_tarsus", [(x, .48, z-.01, .062), (x, .24, z+.02, .050), (x, .085, z+.07, .055)], yl)]
        for i, (tx, tz) in enumerate(((-.11, .17), (.0, .22), (.11, .17), (.02, -.11))):
            claws += [T(f"{n}_toe{i}", [(x, .085, z+.07, .050), (x+tx*.6, .078, z+.07+tz*.6, .042), (x+tx, .050, z+.07+tz, .032)], yl, .012),
                      T(f"{n}_claw{i}", [(x+tx*.95, .062, z+.07+tz*.95, .030), (x+tx*1.22, .050, z+.07+tz*1.22, .018), (x+tx*1.34, .012, z+.07+tz*1.34, .010)], dk)]
    for sx, dz in ((1, -.12), (-1, .14)):
        n = "r" if sx > 0 else "l"; x = sx*.21; z = -.55+dz
        J = dict(hip=(sx*.16, 1.12, -.50), but=(sx*.13, 1.02, -.72), sti=(sx*.24, .72, -.40+dz*.3), hock=(x, .40, -.74+dz*.7), foot=(x, 0, z+.02))
        a, h = hindleg(n+"_hind", J, .095, tn, None, None, dict(w=.20, l=.25, h=.11, toes=4, claw=.035, horn=dk), .05)
        hind += a; claws += h
    tail = [T("tail", [(0, 1.10, -.76, .075), (0, .92, -1.08, .048), (0, .68, -1.22, .040), (0, .76, -1.46, .034), (0, 1.02, -1.50, .030)], tn, .04),
            T("tassel", [(0, .99, -1.50, .040), (0, 1.14, -1.50, .085), (0, 1.29, -1.44, .050), (0, 1.38, -1.36, .015)], bd, .02),
            F("tassel2", (0, 1.03, -1.50), (0, 1.28, -1.60), .10, .07, bd, blend=.03)]
    wings = []
    for sg in (1, -1):
        wings += wing("w"+("r" if sg > 0 else "l"), sg, (.20, 1.28, .26), (.62, 1.95, -.02), (.94, 2.36, -.42), (.20, -.22, -1.0), (.75, -.35, .45), ("#a4744a", "#96663c", "#bc9062", "#d8b488"), th=.07, nsec=6, nprim=8, wp=.19)
    E = eyes(ruff+brow, (0, 1.71, .93), 52, 2, .040, "#e8a81c", "#120d08")
    make("griffin", [("Meat", "meat", meat(core, .08), .6), ("Fur", "fur", [grp("coat", [*core, light, body_feather, *hind, *tail])], .85),
                     ("Feather", "feather", [*ruff, *tufts, *ears, *brow, *front_, *scall], .7), ("Feather_wings", "feather", wings, .7),
                     ("Horn", "horn", [*beak, *claws], .4), ("Eyes", "obsidian", E, .12)],
         ["gryphon", "eagle lion", "mythical beast"], "Griffin standing: eagle head with a hooked yellow beak, ear tufts and a white feather ruff, yellow taloned front feet, tawny lion hind body with a tufted tail, and two raised brown wings.",
         k=.94, head=((0, 1.79, .90), .33), hollow=("Fur",), setting=("castle",), ground=True)

# ------------------------------------------------------------------ pegasus
def pegasus():
    w, ws, mn, hf = "#f4f2ec", "#dedbd2", "#e6e2d6", "#7a6a5a"
    core = [B("chest", (0, 1.30, .34), (.54, .68, .66), w), B("barrel", (0, 1.18, -.04), (.52, .60, .90), w, .16, rotate=[-18, 0, 0]), B("croup", (0, 1.10, -.46), (.52, .62, .68), w, .15)]
    neck = [T("neck", [(0, 1.32, .42, .24), (0, 1.66, .66, .155), (0, 1.93, .76, .115)], w, .12), T("crest", [(0, 1.52, .36, .10), (0, 1.84, .58, .08), (0, 2.02, .72, .07)], w, .10)]
    headm = [B("skull", (0, 1.95, .80), (.25, .28, .30), w, .07), T("face", [(0, 1.95, .80, .115), (0, 1.80, .99, .072), (0, 1.69, 1.10, .066)], w, .06),
             B("jowl", (0, 1.84, .84), (.20, .24, .26), w, .06), B("muzzle", (0, 1.67, 1.12), (.17, .15, .19), "#d9cfc6", .04)]
    ears = [F("ear", (.075, 2.04, .76), (.12, 2.22, .72), .095, .050, w, nrm=(0, 0, 1), blend=.02, mirror="x"), F("ear_in", (.08, 2.07, .785), (.112, 2.18, .755), .040, .030, "#d8b8ae", nrm=Z, mirror="x")]
    H = Hide(headm)
    cuts = [B("nostril", (.060, 1.675, 1.20), (.035, .05, .05), "#4a3a36", .006, mode="sub", mirror="x"),
            *[groove(f"mouth{s}", H, side(s), [(1.21, 1.645), (1.12, 1.625), (1.04, 1.645)], .011, "#8a7a74", .012) for s in (1, -1)]]
    legs, hooves = [], []
    def hoof(n, at, pitch): return grp(n, [lathe("wall", [0, .045, 0], [[.085, -.045], [.074, .0], [.058, .05]], hf)], at=R(at), rotate=[pitch, 0, 0])
    for sx in (1, -1):
        n = "r" if sx > 0 else "l"; up = .14 if sx > 0 else -.04
        sho, knee, fet, foot = (sx*.19, 1.20, .50), (sx*.21, 1.02+up*.5, .92+up*.3), (sx*.21, .72+up, .86+up*.4), (sx*.21, .60+up, .94+up*.4)
        legs += [B(n+"_shoulder", (sx*.17, 1.30, .40), (.24, .52, .34), w, .09, rotate=[-30, 0, 0]), T(n+"_forearm", [(sx*.19, 1.20, .48, .105), (sx*.205, 1.10+up*.3, .70, .075), (*knee, .052)], w, .05),
                 B(n+"_knee", knee, .115, w, .02), T(n+"_cannon", [(*knee, .046), (*fet, .038)], w, .01), B(n+"_fetlock", fet, .095, w, .015), T(n+"_pastern", [(*fet, .040), (*foot, .050)], w, .01)]
        hooves.append(hoof(n+"_fhoof", (foot[0], foot[1]-.075, foot[2]+.02), -38))
        dz = .14 if sx > 0 else -.16
        sti, hock, fl, ft = (sx*.23, .84, -.36+dz*.4), (sx*.21, .52, -.68+dz*.7), (sx*.21, .18, -.62+dz), (sx*.21, .08, -.56+dz)
        legs += [B(n+"_thigh", (sx*.17, 1.02, -.47+dz*.15), (.27, .56, .42), w, .09, rotate=[18, 0, 0]), T(n+"_gaskin", [(sx*.19, .98, -.48, .14), (*sti, .11), (*hock, .058)], w, .05),
                 T(n+"_hcannon", [(*hock, .054), (sx*.21, .34, -.66+dz*.85, .040), (*fl, .042)], w, .01), B(n+"_hfet", fl, .10, w, .015), T(n+"_hpastern", [(*fl, .042), (*ft, .052)], w, .01)]
        hooves.append(hoof(n+"_hhoof", (ft[0], 0, ft[2]+.03), 0))
    mane = []
    for i, (y, z, l) in enumerate(((2.06, .74, .30), (1.98, .62, .36), (1.88, .55, .40), (1.77, .48, .42), (1.65, .40, .42), (1.54, .33, .36))):
        s = 1 if i % 2 else -1
        mane.append(T(f"mane{i}", [(0, y, z, .060), (s*.07, y-.03, z-l*.45, .052), (s*.11, y-.14, z-l*.72, .036), (s*.10, y-.15, z-l, .012)], mn, .03))
    mane += [T("forelock", [(0, 2.09, .80, .045), (.04, 2.08, .92, .035), (.07, 1.97, .97, .010)], mn, .02)]
    for i, (dx, dy, dz) in enumerate(((0, 0, 0), (.09, -.10, .06), (-.09, -.09, .04), (.05, .10, .03), (-.05, -.24, .10))):
        mane.append(T(f"tail{i}", [(0, 1.30, -.74, .065), (dx*.7, 1.32+dy*.4, -1.00, .080), (dx*1.4, 1.05+dy, -1.20+dz, .066), (dx*1.7, .70+dy, -1.22+dz*2, .040), (dx*2.0, .52+dy, -1.40+dz*2, .012)], (mn, w)[i % 2], .02))
    wings = []
    for sg in (1, -1):
        wings += wing("w"+("r" if sg > 0 else "l"), sg, (.20, 1.52, .16), (.64, 2.20, -.12), (.98, 2.62, -.52), (.22, -.25, -1.0), (.75, -.35, .45), (w, w, ws, "#f7f6f2"), th=.095, nsec=7, nprim=9, wp=.18)
    E = eyes(headm, (0, 1.91, .85), 72, 6, .034, "#2a1c14")
    lid = [T("lid", [(.095, 1.94, .91, .018), (.128, 1.96, .86, .022), (.13, 1.935, .80, .016)], ws, .008, mirror="x")]
    make("pegasus", [("Meat", "meat", meat(core, .08), .6), ("Fur", "fur", [grp("coat", [*core, *neck, *headm, *ears, *legs, *lid, *cuts])], .8),
                     ("Hair", "hair", mane, .7), ("Feather_wings", "feather", wings, .65), ("Horn", "horn", hooves, .4), ("Eyes", "obsidian", E, .12)],
         ["winged horse", "flying horse", "white horse with wings"], "Pegasus: white horse prancing on its hind legs with the forelegs lifted, two big raised feather wings, flowing mane and tail and dark hooves.",
         head=((0, 2.035, .80), .22), hollow=("Fur",), setting=("castle",), ground=True)

# ------------------------------------------------------------------ phoenix
def phoenix():
    red, rd, orn, gold, yl = "#c62a18", "#96180f", "#f06a14", "#fba51c", "#ffd83a"
    core = [B("body", (0, .56, .00), (.26, .29, .44), red, rotate=[-38, 0, 0]), B("chest", (0, .61, .09), (.23, .27, .25), red, .07)]
    neck = [T("neck", [(0, .64, .09, .095), (0, .80, .16, .060), (0, .93, .17, .052)], red, .05), B("head", (0, .965, .19), (.135, .130, .16), red, .03)]
    bib = patches("bib", core+neck, [B("f", (0, .60, .24), (.20, .34, .18), gold), B("f2", (0, .78, .22), (.09, .22, .10), gold)], orn, .006, only=["body", "chest", "neck"], blend=.02)
    heart = patches("heart", core, [B("h", (0, .58, .24), (.13, .20, .14), yl)], yl, .010)
    feathers_ = []
    for j, (y, z, r, c) in enumerate(((.70, .165, .07, gold), (.63, .20, .09, orn), (.55, .19, .10, red))):
        for i, a in enumerate((-60, -20, 20, 60)):
            s, co = math.sin(math.radians(a)), math.cos(math.radians(a))
            feathers_.append(F(f"br{j}_{i}", (s*r*.9, y+.03, z+co*r*.55), (s*r*1.2, y-.07, z+co*r*.50-.01), .06, .022, c, nrm=(s, .1, co)))
    crest = [T(f"crest{i}", pts, c, .01) for i, (pts, c) in enumerate((([(0, 1.00, .17, .030), (0, 1.11, .10, .028), (0, 1.17, -.02, .020), (0, 1.24, -.08, .010)], gold),
                                                        ([(0, .99, .14, .028), (0, 1.04, .02, .026), (0, 1.08, -.09, .018), (0, 1.14, -.17, .010)], orn),
                                                        ([(0, .97, .12, .026), (0, .94, .01, .022), (0, .93, -.08, .014), (0, .96, -.14, .010)], red)))]
    crest.append(T("plume", [(.04, 1.00, .15, .020), (.085, 1.06, .06, .018), (.10, 1.13, -.03, .010)], yl, .01, mirror="x"))
    beak = [T("beak", [(0, .965, .25, .038), (0, .962, .31, .028), (0, .935, .345, .016), (0, .905, .342, .010)], "#f2b01c", .006), T("lower", [(0, .932, .25, .026), (0, .920, .31, .012)], "#d08c10", .004)]
    wings = []
    for sg in (1, -1):
        wings += wing("w"+("r" if sg > 0 else "l"), sg, (.09, .69, .03), (.42, .93, -.03), (.64, 1.21, -.10), (.28, -1.0, -.18), (0, -.1, 1.0), (red, red, orn, gold), th=.060, nsec=7, nprim=9, wp=.098, lens=1.02)
    tail = []
    for i, (sx, c, ty, tz, up) in enumerate(((0, red, .03, -.78, .14), (.13, orn, .035, -.68, .03), (-.13, orn, .035, -.68, .03), (.27, gold, .09, -.55, .12), (-.27, gold, .09, -.55, .12))):
        tail += [T(f"tail{i}", [(sx*.2, .46, -.14, .055), (sx*.55, .26, -.34, .044), (sx*.9, .09+up*.2, -.52, .032), (sx*1.1, ty, tz, .022), (sx*1.35, ty+up, tz-.12, .012)], c, .02),
                 F(f"eye{i}", (sx*.95, .10+up*.15, -.50), (sx*1.12, ty+.005, tz-.03), .11, .032, gold if i < 3 else yl, nrm=(0, 1, .6), blend=.01),
                 F(f"eye_in{i}", (sx*1.0, .105+up*.15, -.555), (sx*1.09, ty+.03, tz+.03), .055, .030, red if i < 3 else orn, nrm=(0, 1, .6))]
    tail += [F(f"rump{i}", (x*.5, .50, -.12), (x, .28, -.34), .09, .030, (orn, red, orn)[i], nrm=(0, .8, -.6)) for i, x in enumerate((-.09, 0, .09))]
    legs, claws = [], []
    for sx in (1, -1):
        x = sx*.085; n = "r" if sx > 0 else "l"
        legs += [T(n+"_thigh", [(sx*.07, .52, -.01, .065), (x, .36, .06, .034)], rd, .03)]
        claws += [T(n+"_shank", [(x, .37, .06, .022), (x, .20, .02, .018), (x, .035, .08, .022)], "#e8a21c")]
        for i, (tx, tz) in enumerate(((-.06, .09), (0, .12), (.06, .09), (0, -.08))):
            claws.append(T(f"{n}_toe{i}", [(x, .035, .08, .020), (x+tx*.65, .032, .08+tz*.65, .016), (x+tx, .010, .08+tz, .010)], "#d98a14", .006))
    E = eyes(neck, (0, .975, .215), 55, 4, .021, "#ffd83a", "#140c08")
    make("phoenix", [("Meat", "poultry", meat(core, .035), .6), ("Feather", "feather", [grp("coat", [*core, *neck, bib, heart, *feathers_, *crest, *legs])], .65),
                     ("Feather_wings", "feather", wings, .65), ("Feather_tail", "feather", tail, .65), ("Horn", "horn", [*beak, *claws], .4), ("Eyes", "obsidian", E, .12)],
         ["firebird", "mythical bird", "fire bird", "phoenix bird"], "Phoenix standing with its wings spread high: red body, golden breast, crest of curling plumes, orange and gold wing feathers and a long sweeping tail with gold eyes. No flames.",
         head=((0, 1.02, .19), .13), hollow=("Feather",), setting=("temple",), ground=True)

# ------------------------------------------------------------------ robot dog
def robot_dog():
    sv, sl, dk, gun, cy = "#c3c8cc", "#dde1e4", "#2c3036", "#5a6068", "#35d8f0"
    def cx(n, at, r, w, c, **k): return cyl(n, list(at), r, w, c, axis="x", round=k.pop("round", .2), **k)
    shell = [box("chest", [0, .42, .16], [.22, .20, .22], sv, round=.65), box("hips", [0, .42, -.20], [.20, .19, .20], sv, round=.65),
             cyl("waist", [0, .43, -.02], .082, .22, sl, axis="z", round=.3), box("back_plate", [0, .515, -.02], [.12, .04, .22], sv, round=.5),
             box("chest_slot", [0, .36, .27], [.09, .016, .04], dk, mode="sub"), box("seam", [0, .42, .085], [.3, .3, .008], dk, mode="sub"),
             box("seam2", [0, .42, -.13], [.3, .3, .008], dk, mode="sub")]
    head = [box("head", [0, .68, .27], [.27, .215, .23], sv, round=.78), box("muzzle", [0, .622, .385], [.15, .085, .09], sl, round=.75),
            box("face", [0, .702, .40], [.205, .088, .10], sv, round=.55, mode="sub"), box("crown_seam", [0, .76, .27], [.4, .007, .4], dk, mode="sub"),
            box("mouth", [0, .605, .43], [.075, .008, .03], dk, mode="sub")]
    visor = [box("visor", [0, .702, .342], [.20, .083, .04], "#11141a", round=.55), B("nose", (0, .648, .432), (.050, .030, .026), "#1a1d22")]
    eyes_ = [cyl("eye", [.048, .705, .360], .024, .012, cy, axis="z", round=.3, mirror="x"), cyl("eye_dot", [.048, .705, .368], .012, .008, "#c8fbff", axis="z", mirror="x")]
    ears = [cx("ear", (.140, .69, .255), .062, .040, sl, mirror="x"), cx("ear_cap", (.165, .69, .255), .034, .024, gun, mirror="x"), cx("ear_hub", (.178, .69, .255), .013, .014, sl, mirror="x")]
    neck = [rod("neck", (0, .46, .20), (0, .60, .26), .045, dk), B("collar", (0, .515, .225), (.14, .05, .13), gun, rotate=[20, 0, 0]), B("collar2", (0, .555, .24), (.12, .04, .11), dk, rotate=[20, 0, 0])]
    joints, legs = [], []
    for sx in (1, -1):
        n = "r" if sx > 0 else "l"
        for m, z0, kz, az, fz, dz in (("f", .17, .13, .20, .22, .045*sx), ("h", -.20, -.14, -.25, -.22, -.045*sx)):
            hip, knee, ank, paw = (sx*.145, .41, z0), (sx*.15, .25, kz+dz*.5), (sx*.15, .085, az+dz), (sx*.15, .035, fz+dz)
            legs += [cx(f"{n}{m}_hipdisc", (sx*.135, .41, z0), .072, .055, sl), cx(f"{n}{m}_hipring", (sx*.168, .41, z0), .042, .016, gun),
                     rod(f"{n}{m}_thigh", hip, knee, .034, sv), rod(f"{n}{m}_shin", knee, ank, .026, sv),
                     box(f"{n}{m}_paw", [paw[0], .032, paw[2]+.012], [.085, .064, .115], sv, round=.55),
                     box(f"{n}{m}_toe1", [paw[0]-.014, .02, paw[2]+.07], [.008, .06, .04], dk, mode="sub"), box(f"{n}{m}_toe2", [paw[0]+.014, .02, paw[2]+.07], [.008, .06, .04], dk, mode="sub")]
            joints += [cx(f"{n}{m}_hipaxle", (sx*.105, .41, z0), .045, .08, dk), cx(f"{n}{m}_knee", knee, .037, .085, dk), cx(f"{n}{m}_kneecap", (sx*.196, .25, kz+dz*.5), .016, .012, gun),
                       cx(f"{n}{m}_ankle", ank, .030, .070, dk), rod(f"{n}{m}_wrist", ank, paw, .018, gun),
                       rod(f"{n}{m}_piston", (sx*.15, .36, z0-.045), (sx*.15, .23, kz+dz*.5-.04), .012, gun), rod(f"{n}{m}_pin", (sx*.15, .23, kz+dz*.5-.045), (*knee,), .012, gun)]
    joints += [cyl("mid", [0, .43, -.02], .068, .26, dk, axis="z"), cyl("belly", [0, .36, -.02], .045, .20, gun, axis="z"), cx("tail_root", (0, .49, -.29), .030, .060, dk)]
    tail = [T("tail", [(0, .49, -.29, .024), (0, .55, -.37, .020), (0, .65, -.39, .017), (0, .72, -.36, .015)], sv), B("tail_tip", (0, .725, -.356), .042, gun)]
    make("robot_dog", [("Aluminium", "aluminium", [*shell, grp("head", head), *ears, *legs, *tail], .32, 1), ("Steel", "steel", [*joints, *neck], .45, 1),
                       ("Plastic", "plastic", visor, .12), ("Lamp", "lamp", eyes_, .3)],
         ["robot pet", "robo dog", "mechanical dog", "cyber dog"], "Robot dog standing: rounded silver head with a black visor and two cyan lamp eyes, round ear hubs, jointed legs with dark axles and pistons, paw blocks and an upright tail.",
         head=((0, .765, .27), .255), setting=("home", "laboratory"), ground=False)

# ------------------------------------------------------------------ sloth in a hammock
def sloth_hammock():
    fur, fl, face, dk, wood, wd, rope = "#8d6a48", "#a98660", "#ecdcbc", "#3e2a1c", "#8a5a34", "#6e4626", "#d9c9a2"
    cols = ["#c8452f", "#ece0c4", "#2f8a86", "#ece0c4", "#e3a32c"]
    HY, rx, ry, rz = .66, .66, .34, .34
    ham = []
    n = 9; w = 2*rx/n
    for i in range(n):
        xc = -rx+w*(i+.5); c = cols[[0, 1, 2, 3, 4, 3, 2, 1, 0][i]]
        ham.append(grp(f"stripe{i}", [B("outer", (0, HY, 0), (2*rx, 2*ry, 2*rz), c), B("inner", (0, HY+.03, 0), (2*rx-.08, 2*ry-.07, 2*rz-.08), c, mode="sub"),
                                      box("open", [0, HY+.33, 0], [2, .66, 2], c, mode="sub"), box("slab", [xc, HY-.2, 0], [w+.004, .8, 1.0], c, mode="intersect")]))
    ham += [rod(f"hem{s}", (-.60, HY-.004, s*.14), (0, HY-.004, s*.338), .022, "#c8452f", 1) for s in (1, -1)]+[rod(f"hem2{s}", (0, HY-.004, s*.338), (.60, HY-.004, s*.14), .022, "#c8452f", 1) for s in (1, -1)]
    ropes, posts = [], []
    for sx in (1, -1):
        knot = (sx*.77, .86, 0)
        ropes += [rod(f"cord{sx}_{i}", (sx*x, HY-.02, z), knot, .0095, rope, .5) for i, (x, z) in enumerate(((.62, .11), (.645, .0), (.62, -.11), (.55, .21), (.55, -.21)))]
        ropes += [rod(f"main{sx}", knot, (sx*.84, .93, 0), .018, rope, .5), B(f"knot{sx}", knot, .06, rope)]
        ropes += [cyl(f"wrap{sx}{i}", [sx*.84, .90+.028*i, 0], .068, .026, rope, round=1) for i in range(3)]
        posts += [rod(f"post{sx}", (sx*.84, .0, 0), (sx*.84, 1.12, 0), .058, wood, .2), cyl(f"top{sx}", [sx*.84, 1.125, 0], .062, .03, wd, round=.4),
                  box(f"foot{sx}", [sx*.84, .028, 0], [.16, .056, .52], wd, round=.3), rod(f"brace{sx}a", (sx*.84, .24, 0), (sx*.84, .04, .21), .025, wd), rod(f"brace{sx}b", (sx*.84, .24, 0), (sx*.84, .04, -.21), .025, wd)]
    posts += [rod("beam", (-.84, .06, 0), (.84, .06, 0), .034, wd, .2)]
    # sloth: head at +x, lying on its back, face turned to +z
    core = [B("belly", (-.04, .56, 0), (.60, .36, .42), fur), B("chest", (.18, .63, .0), (.40, .36, .36), fur, .08), B("rump", (-.26, .55, 0), (.34, .30, .38), fur, .08)]
    hx, hy, hz = .36, .85, .07
    headm = [B("head", (hx, hy, hz), (.33, .30, .28), fur, .03)]
    facem = [B("mask", (hx, hy-.015, hz+.092), (.27, .215, .12), face, .02), B("muzzle", (hx, hy-.055, hz+.14), (.13, .10, .09), face, .02),
             F("stripe", (hx+.040, hy+.020, hz+.146), (hx+.128, hy-.040, hz+.115), .060, .030, dk, nrm=(.2, 0, 1), blend=.008), F("stripe2", (hx-.040, hy+.020, hz+.146), (hx-.128, hy-.040, hz+.115), .060, .030, dk, nrm=(-.2, 0, 1), blend=.008)]
    nose = [B("nose", (hx, hy-.028, hz+.187), (.060, .040, .035), "#2a1a12")]
    smile = [T("smile", [(hx-.045, hy-.068, hz+.174, .008), (hx, hy-.087, hz+.183, .008), (hx+.045, hy-.068, hz+.174, .008)], "#4a2e1c")]
    E = []
    for sx in (1, -1):
        E += [B(f"eye{sx}", (hx+sx*.058, hy+.004, hz+.156), .036, "#140e0a"), B(f"glint{sx}", (hx+sx*.053, hy+.016, hz+.174), .011, "#f6f4ee")]
    tuft = [F(f"hair{i}", (hx+d, hy+.12, hz), (hx+d*1.8, hy+.185, hz+.02), .055, .04, fl, nrm=Z, blend=.015) for i, d in enumerate((-.04, .0, .04))]
    limbs = [T("arm_r", [(.22, .66, .14, .085), (.07, .66, .26, .062), (.02, .76, .22, .048)], fur, .03), T("arm_l", [(.22, .66, -.15, .085), (.28, .76, -.27, .062), (.33, .80, -.20, .05)], fur, .03),
             T("leg_r", [(-.24, .55, .11, .11), (-.38, .80, .17, .070), (-.49, .66, .24, .050)], fur, .03), T("leg_l", [(-.24, .55, -.11, .11), (-.32, .77, -.18, .070), (-.48, .70, -.22, .050)], fur, .03),
             B("hand_r", (.015, .775, .215), .10, fl, .02)]
    claws = []
    for n_, p, d in (("a", (.015, .775, .24), (-.06, -.02, .03)), ("b", (-.49, .66, .25), (-.035, -.05, .045))):
        for i, o in enumerate((-.028, 0, .028)):
            claws.append(T(f"claw{n_}{i}", [(p[0]+o, p[1]+.02, p[2], .014), (p[0]+o+d[0]*.6, p[1]+d[1]*.3+.015, p[2]+d[2], .012), (p[0]+o+d[0], p[1]+d[1], p[2]+d[2]*.8, .010)], "#e4d8b8"))
    bel = patches("tummy", core, [B("t", (.04, .72, .11), (.36, .22, .24), fl)], fl, .008)
    make("sloth_hammock", [("Meat", "meat", meat(core, .04), .6), ("Fur", "fur", [grp("coat", [*core, *headm, *facem, *limbs, *tuft, bel])], .9),
                           ("Skin", "skin", [*nose, *smile], .5), ("Horn", "horn", claws, .45), ("Eyes", "obsidian", E, .12),
                           ("Cloth", "cotton", ham, .9), ("Rope", "rope", ropes, .9), ("Wood", "wood", posts, .8)],
         ["sloth", "lazy sloth", "hammock", "sleeping sloth"], "Smiling sloth lying back in a striped hammock slung by cords between two wooden posts: cream face with dark eye stripes, long limbs with pale claws.",
         k=.9, head=((hx, hy+.07, hz), .31), hollow=("Fur",), setting=("forest", "home"), ground=False)

# ------------------------------------------------------------------ snake charmer basket
def snake_charmer_basket():
    wk, wkl, wkd, sk, skd, pale, red = "#d0a05c", "#e2b874", "#a87a40", "#9a7a48", "#4e3a22", "#e6d29a", "#c03040"
    # basket: swollen lathe with coil ridges, hollowed
    prof = [(0, .150), (.012, .175), (.040, .205), (.062, .216), (.070, .212), (.092, .228), (.100, .224), (.122, .231), (.130, .226), (.152, .227), (.160, .221), (.182, .213), (.190, .206), (.208, .195), (.220, .186)]
    body = [lathe("wall", [0, 0, 0], [[r, y] for y, r in prof], wk), lathe("hollow", [0, 0, 0], [[.10, .025], [.170, .05], [.197, .12], [.180, .19], [.163, .25]], wkd, mode="sub"),
            grp("staves", [box("stave", [0, .115, 0], [.010, .15, .012], wk, round=.5)], repeat=rad(28, .2215))]
    def torus(n, y, r, t, c, m=32): return grp(n, [ball("bead", [0, 0, 0], [t*1.1, t*.9, t*2.4], c, rotate=[38, 0, 0])], at=[0, y, 0], repeat=rad(m, r))
    body += [cyl("lip", [0, .222, 0], .196, .030, wkl, round=1), cyl("lip_in", [0, .222, 0], .166, .06, wkl, mode="sub"), torus("braid", .234, .182, .024, "#a87a3e", 40),
             cyl("base_ring", [0, .012, 0], .178, .024, wkd, round=1)]
    # lid leaning on the basket's side
    disc = [lathe("disc", [0, 0, 0], [[.166, -.018], [.174, -.004], [.166, .008], [.10, .020], [0, .030]], wk),
            sring("coil0", .002, .022, .146, .124, wkl, round=.5), sring("coil1", .006, .030, .104, .082, wkl, round=.5), sring("coil2", .010, .038, .060, .040, wkl, round=.5),
            cyl("boss", [0, .030, 0], .018, .018, wkd, round=.8), box("strap", [0, .028, 0], [.32, .014, .022], wkd, round=.5), box("strap2", [0, .028, 0], [.022, .014, .32], wkd, round=.5),
            torus("rim", -.002, .170, .026, "#a87a3e", 40)]
    lid = [grp("lid", disc, at=[.254, .186, .03], rotate=[0, 0, -68])]
    # cobra
    path = [(-.10, .052, .00, .034), (.02, .050, -.11, .040), (.11, .055, .01, .042), (.00, .070, .09, .044), (-.05, .13, .01, .046), (-.02, .26, -.03, .044), (-.03, .40, -.01, .042), (-.04, .50, .00, .037), (-.04, .565, .03, .032)]
    core = [T("body", path, sk)]
    hood = [B("hood", (-.038, .470, -.012), (.185, .240, .058), sk, .03), B("hood_up", (-.04, .525, -.006), (.135, .15, .052), sk, .025)]
    head = [B("head", (-.04, .590, .060), (.082, .062, .125), sk, .022), B("snout", (-.04, .583, .112), (.056, .044, .060), sk, .012)]
    bellyp = [(-.05, .15, .04, .030), (-.022, .27, .012, .033), (-.031, .40, .022, .034), (-.040, .50, .030, .029), (-.04, .555, .052, .024)]
    front_ = [T("front", bellyp, pale, .004), B("throat", (-.04, .575, .085), (.064, .032, .085), pale, .008)]
    plates = [B(f"plate{i}", (-.035, y, z), (.072, .006, .032), "#b8a066", 0, mode="sub") for i, (y, z) in enumerate(((.245, .045), (.280, .045), (.315, .050), (.350, .054), (.385, .056), (.420, .062), (.455, .065), (.490, .061)))]
    back = patches("bands", core+hood, [B(f"b{i}", (-.04, y, -.05), (.26, .022, .08), skd) for i, y in enumerate((.20, .29, .38, .46, .54))], skd, .004, only=["body", "hood"], blend=0)
    marks = [B("spot", (-.085, .50, -.037), (.038, .048, .018), pale, .004), B("spot2", (.008, .50, -.037), (.038, .048, .018), pale, .004), B("cap", (-.04, .618, .055), (.055, .018, .09), skd, .008)]
    mouth = [B("mouth", (-.04, .570, .138), (.07, .007, .055), "#3a2414", 0, mode="sub")]
    tongue = [T("tongue", [(-.04, .569, .110, .010), (-.04, .562, .160, .010), (-.04, .540, .185, .010)], red), T("fork", [(-.04, .541, .184, .010), (-.052, .522, .200, .010)], red), T("fork2", [(-.04, .541, .184, .010), (-.028, .522, .200, .010)], red)]
    E = []
    for sx in (1, -1):
        E += [B(f"eye{sx}", (-.04+sx*.035, .600, .088), .022, "#d8961c"), B(f"pupil{sx}", (-.04+sx*.043, .600, .093), .013, "#120c08"), B(f"glint{sx}", (-.04+sx*.047, .605, .097), .005, "#f6f4ee")]
    make("snake_charmer_basket", [("Wicker", "wicker", body, .85), ("Wicker_lid", "wicker", lid, .85), ("Meat", "meat", meat(core, .014), .6),
                                  ("Skin", "skin", [grp("coat", [*core, *hood, *head, *front_, back, *marks, *plates, *mouth]), *tongue], .4), ("Eyes", "obsidian", E, .12)],
         ["cobra in a basket", "snake basket", "cobra", "snake charmer"], "Round wicker basket with a braided rim, its lid leaning against it, and a cobra rising out with spread hood, pale ringed throat and forked tongue.",
         head=((-.04, .618, .07), .08), parts={"lid": ["Wicker_lid"]}, hollow=("Skin",), setting=("market", "desert"), ground=False)

ALL = [swordfish, narwhal, electric_eel, chameleon, frog_prince, griffin, pegasus, phoenix, robot_dog, sloth_hammock, snake_charmer_basket]
if __name__ == "__main__":
    for f in ALL:
        if len(sys.argv) == 1 or f.__name__ in sys.argv[1:]: f()
