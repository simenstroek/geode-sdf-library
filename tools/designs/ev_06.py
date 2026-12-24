"""Everyday water animals: trout, goldfish, shark (one fish body), dolphin, whale, seal, turtle, tortoise, frog, crab."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from animal_kit import *
from ev_04 import S, B, M, DARK, IV, eyes, cut, ground
from ev_05 import scaled

W = "#f2f1ea"
def make(is_, aka, about, dim, coat, E=(), core=(), meat="meat", mat="skin", name="Skin", horn=(), extra=(), setting="harbour", thick=.035):
    """Designed in any unit (about 2 long, so that no spline is under .01); `dim` is the largest dimension in metres."""
    every = list(coat)+list(E)+list(horn)+[s for x in extra for s in x[2]]
    lo, hi = bounds(every); k = float(dim/max(np.array(hi)-np.array(lo)))
    return scaled(ground(animal(is_, aka, about, meat, list(core), list(coat), dict(coat=[], eyes=list(E), horn=[], bone=[]), list(horn), extra=list(extra),
                                coat_material=mat, coat_name=name, thick=thick, setting=(setting,))), k)

def blade(n, pts, c, axis="x", at=0, t=.05):
    """Flat fin: a tapering shape through pts (x, y, z, r), kept only in a slab `t` thick across `axis`."""
    i = "xyz".index(axis); pos = [float(v) for v in np.mean([p[:3] for p in pts], axis=0)]; pos[i] = at; size = [8.0]*3; size[i] = t
    return grp(n, [spl("s", pts, c, 0), box("slab", pos, size, c, mode="intersect", round=.0)])
def stand(z, top, mat_c="#8a5c34", r=.45):
    return [cyl("base", [0, .05, z], r, .10, mat_c, round=.25), cyl("post", [0, top/2, z], .045, top, "#6e4626")]

# ---------------------------------------------------------------- one fish body
def fish_body(c, y, w, h, l, stem=.34, tail=((.34, .30), (.34, .30)), dorsal=(.30, .30), pec=(.26, .12), tail_t=.05):
    """An upright oval body w x h x l at height y, a stem to the tail, two tail lobes (length, height) up and down, dorsal fin (height, length) and pectorals (length, width)."""
    zr = -l*.5
    body_ = [B("body", (0, y, 0), (w, h, l), c, 0), S("stem", [(0, y, -l*.22, w*.40), (0, y, zr-stem*.5, w*.16), (0, y, zr-stem, w*.10)], c, h*.12)]
    z = zr-stem+.05; fins = []
    for n, (ln, ht), s in (("up", tail[0], 1), ("down", tail[1], -1)):
        fins.append(blade("tail_"+n, [(0, y, z+.04, w*.16+.04), (0, y+s*ht*.55, z-ln*.55, ln*.24), (0, y+s*ht, z-ln, .012)], c, t=tail_t))
    dh, dl = dorsal; top = y+h*.5
    fins.append(blade("dorsal", [(0, top-.10, dl*.15, dl*.42), (0, top+dh*.45, -dl*.18, dl*.22), (0, top+dh, -dl*.52, .015)], c, t=tail_t*1.2))
    pl, pw = pec
    fins.append(B("pec", (w*.47+pl*.25, y-h*.22, l*.06), (pl, tail_t+.015, pw), c, .02, rotate=[0, 32, -34], **M))
    return body_, fins
def face(coat, y, l, ex, ey, er, mouth=None, az=62):
    E = eyes(coat, (0, ey, ex), az, 6, er, .35)
    cuts = [cut("gill", coat, side(), [(l*.20, y+l*.13), (l*.14, y), (l*.20, y-l*.13)], .014, "#35506a")] if mouth is None else []
    return E, cuts

def fish():
    silver, blue, pale = "#a9c2d2", "#3d6d94", "#e8eef0"; y, w, h, l = .62, .28, .52, 1.20
    b, fins = fish_body(silver, y, w, h, l, tail=((.34, .27), (.34, .27)), dorsal=(.20, .34))
    back_ = patches("back", b, [B("t", (0, y+h*.55, -.2), (.6, h*.62, l*1.5), blue, 0)], blue, .004, blend=0)
    belly = patches("belly", b, [B("u", (0, y-h*.55, .1), (.6, h*.60, l*1.1), pale, 0)], pale, .006, blend=0)
    dots_ = [B(f"spot{i}", (w*.47*math.sqrt(max(0, 1-(z/(l/2))**2-((yy)/(h/2))**2)), y+yy, z), .045, "#24405a", .0, **M) for i, (z, yy) in enumerate(((.12, .09), (-.05, .14), (-.18, .05), (-.30, .10), (.00, .05)))]
    gill = cut("gill", b, side(), [(.25, y+.17), (.17, y), (.25, y-.17)], .013, "#35506a")
    mouth = cut("mouth", b, side(), [(.62, y-.03), (.50, y-.05), (.42, y-.09)], .013, "#35506a")
    E = eyes(b, (0, y+.05, .40), 62, 4, .055, .35)
    return make("fish", ["fishy", "trout"], "Trout on a small wooden stand: slim silver body with a blue spotted back, pale belly, forked tail and fins.",
                .35, b+[back_, belly]+[x for x in fins]+dots_+[gill, mouth], E, b, meat="fish", extra=[("Wood", "wood", stand(-.02, y-h*.45, r=.34), .8)], thick=.03)
def goldfish():
    o, o2, y = "#ff8a1c", "#ffac3c", .66
    b, fins = fish_body(o, y, .46, .68, .84, stem=.24, tail=((.56, .48), (.56, .42)), dorsal=(.30, .38), pec=(.30, .18), tail_t=.06)
    fins += [B("veil", (.09, y-.34, -.02), (.05, .22, .30), o2, .01, rotate=[-35, 0, -20], **M)]
    belly = patches("belly", b, [B("u", (0, y-.38, .12), (.8, .40, .70), o2, 0)], o2, .005)
    smile = cut("mouth", b, front, [(-.07, y-.07), (-.035, y-.11), (0, y-.12), (.035, y-.11), (.07, y-.07)], .014, "#a8481a", None)
    gill = cut("gill", b, side(), [(.12, y+.20), (.05, y), (.12, y-.20)], .013, "#c65c10")
    E = eyes(b, (0, y+.08, .25), 52, 6, .085, .35)
    pebble = [B("pebble", (0, .12, -.03), (.62, .24, .56), "#9a978f", 0), B("lump", (.14, .10, .10), (.34, .18, .30), "#8a877f", .05), cyl("weed", [0, .27, -.03], .045, .20, "#9a978f")]
    return make("goldfish", ["pet fish"], "Orange goldfish with a round body, long flowing forked tail and soft fins, resting above a pebble.",
                .12, b+[belly]+fins+[smile, gill], E, b, extra=[("Stone", "stone", pebble, .9)], setting="home")
def shark():
    g, w, y = "#7d8a96", "#f1f1ec", .66
    b, fins = fish_body(g, y, .56, .62, 1.70, stem=.55, tail=((.46, .56), (.28, .28)), dorsal=(.46, .50), pec=(.56, .24), tail_t=.07)
    snout = B("snout", (0, y+.04, .66), (.34, .28, .56), g, .10)
    coat0 = b+[snout]
    belly = patches("belly", coat0, [B("u", (0, y-.29, .34), (.8, .54, 1.90), w, 0)], w, .006)
    grin = cut("grin", coat0, front, [(-.19, y-.02), (-.11, y-.11), (0, y-.13), (.11, y-.11), (.19, y-.02)], .034, "#5a2a30", None)
    F = Hide(coat0+[grin]); teeth = []
    for i, x in enumerate((-.10, -.05, 0, .05, .10)):
        p = Hide(coat0).hits([front(x*1.2, y-.11+abs(x)*.35)])[0][0]
        teeth.append(B(f"tooth{i}", (x*1.2, p[1]+.012, p[2]-.008), (.05, .075, .05), IV, 0))
    gills = [cut(f"gill{i}", coat0, side(), [(z+.03, y+.10), (z, y), (z+.03, y-.09)], .012, "#46525c") for i, z in enumerate((.26, .19, .12))]
    E = eyes(coat0, (0, y+.07, .56), 58, 8, .055, .35)
    base = [B("rock", (0, .12, -.05), (.62, .28, .85), "#8d8a82", 0), cyl("post", [0, .30, -.05], .09, .22, "#8d8a82")]
    return make("shark", ["great white"], "Friendly shark, grey above and white below, tall dorsal fin, long upper tail lobe, gill slits and a grin with small teeth, on a rock.",
                2.8, coat0+[belly]+fins+[grin]+gills, E, coat0, meat="fish", extra=[("Ivory", "ivory", teeth, .4), ("Stone", "stone", base, .9)], thick=.03)

# ---------------------------------------------------------------- other swimmers
def dolphin():
    g, p, d = "#6f8fae", "#e9edf0", "#40586f"
    path = [(0, .60, .78, .10), (0, .80, .55, .20), (0, .96, .18, .255), (0, .93, -.22, .22), (0, .72, -.55, .13), (0, .48, -.74, .075)]
    body_ = [S("body", path, g, 0)]
    head = [B("melon", (0, .80, .60), (.34, .34, .36), g, .08), S("beak", [(0, .68, .68, .10), (0, .55, .88, .060), (0, .49, 1.00, .045)], g, .05)]
    coat0 = body_+head
    belly = patches("belly", coat0, [S("u", [(0, .46, 1.0, .09), (0, .60, .68, .18), (0, .68, .30, .22), (0, .66, -.15, .20), (0, .50, -.50, .11)], p, 0)], p, .006)
    fins = [blade("dorsal", [(0, 1.14, .06, .14), (0, 1.36, -.10, .08), (0, 1.47, -.30, .012)], g, t=.06),
            B("flipper", (.27, .72, .22), (.36, .055, .17), g, .02, rotate=[0, 36, -38], **M),
            B("fluke", (.17, .47, -.82), (.40, .06, .18), g, .02, rotate=[30, 28, 0], **M)]
    smile = [cut("smile", coat0, side(), [(1.02, .475), (.88, .53), (.74, .63), (.68, .72)], .014, d)]
    E = eyes(coat0, (0, .79, .62), 66, 2, .045, .35)
    hole = [B("blow", (0, 1.00, .57), (.05, .05, .05), "#22303c", .005, mode="sub")]
    base = [cyl("base", [0, .05, -.55], .45, .10, "#8d8a82", round=.3), S("splash", [(0, .08, -.62, .14), (0, .28, -.70, .09), (0, .47, -.76, .07)], "#8d8a82", .04)]
    return make("dolphin", ["porpoise"], "Dolphin leaping in an arc from a stone base: long beak with a smile, rounded forehead, curved back fin, flippers and flat tail flukes, pale belly.",
                2.2, coat0+[belly]+fins+smile+hole, E, coat0, extra=[("Stone", "stone", base, .9)], thick=.03)
def whale():
    bl, p, d = "#4a7199", "#dfe6ea", "#2b4762"
    body_ = [B("head", (0, .50, .42), (.92, .80, 1.20), bl, 0), S("body", [(0, .50, .40, .40), (0, .46, -.10, .36), (0, .30, -.62, .19), (0, .34, -.95, .10), (0, .55, -1.14, .075)], bl, .16)]
    belly = patches("belly", body_, [B("u", (0, .12, .48), (1.2, .58, 1.55), p, 0)], p, .006)
    pleats = [cut(f"pleat{i}", body_, front, [(x*.75, .14+i*.02), (x, .22+i*.02), (x*1.02, .27+i*.02)], .012, "#9db0bf", None) for i, x in enumerate(())]
    pleats = [cut(f"pleat{i}", body_, side(), [(1.02-.03*i, yy), (.60, yy-.015), (.12, yy+.01)], .012, "#8ea3b4") for i, yy in enumerate((.30, .22, .15))]
    mouth = [cut("mouth", body_, side(), [(1.05, .46), (.80, .39), (.52, .39), (.36, .48)], .022, d)]
    fins = [B("flipper", (.47, .20, .14), (.52, .09, .26), bl, .04, rotate=[0, 28, -20], **M), B("fluke", (.22, .58, -1.22), (.52, .085, .26), bl, .035, rotate=[18, 24, -10], **M),
            blade("dorsal", [(0, .60, -.50, .10), (0, .72, -.64, .035), (0, .75, -.72, .012)], bl, t=.07)]
    E = eyes(body_, (0, .50, .52), 68, 0, .052, .35)
    hole = [B("blow", (.035, .90, .48), (.045, .10, .08), "#1b2f42", .008, mode="sub", **M)]
    return make("whale", ["blue whale"], "Blue whale resting on its belly: huge rounded head with a long smiling mouth, pleated pale throat, small flippers, tail flukes raised.",
                3.5, body_+[belly]+fins+pleats+mouth+hole, E, body_, thick=.035)
def seal():
    c, p, d, n = "#9aa0a8", "#c9ccd0", "#646a73", "#2a2426"
    body_ = [S("body", [(0, .66, .36, .24), (0, .40, .10, .32), (0, .24, -.32, .24), (0, .11, -.72, .10)], c, 0)]
    neck = [S("neck", [(0, .60, .34, .23), (0, .90, .52, .165)], c, .10), B("head", (0, .98, .57), (.40, .36, .40), c, .06)]
    muzzle = [B("pad", (.062, .925, .755), (.16, .14, .14), p, .02, **M), B("chin", (0, .865, .73), (.13, .08, .11), p, .025)]
    coat0 = body_+neck
    flip = [S("arm", [(.20, .52, .34, .12), (.34, .22, .47, .09), (.41, .06, .55, .07)], c, .05, **M), B("hand", (.42, .045, .56), (.34, .09, .22), d, .03, rotate=[0, -32, 0], **M),
            B("hind", (.13, .045, -.90), (.18, .09, .34), d, .03, rotate=[0, -24, 0], **M)]
    spots_ = sample_spots(coat0)
    spots = patches("spots", coat0, [B(f"s{i}", q, r, d, 0) for i, (q, r) in enumerate(spots_)], d, .004, blend=0)
    nose = [B("nose", (0, .962, .815), (.085, .055, .055), n, .006), cut("mouth", muzzle, front, [(-.075, .875), (-.038, .858), (0, .885), (.038, .858), (.075, .875)], .010, n, None),
            cut("phil", muzzle, front, [(0, .94), (0, .885)], .009, n, None)]
    wh = [S(f"whisker{i}", [(.11, .93-.028*i, .79, .010), (.25, .935-.045*i, .80, .010)], "#f4f3ee", 0, **M) for i in range(2)]
    E = eyes(coat0, (0, 1.02, .58), 30, 4, .055, .35)
    return make("seal", ["sea lion"], "Grey seal propped on its front flippers: round head with big dark eyes, pale whisker pads and whiskers, spotted back, hind flippers together.",
                1.7, coat0+[spots]+muzzle+flip+nose, E, body_, mat="fur", name="Fur", extra=[("Hair", "hair", wh, .6)], thick=.04)
def sample_spots(shapes):
    g = np.random.default_rng(4); F = Hide(shapes); v = wrap([(0, .14, -.66), (0, .30, -.20), (0, .60, .30), (0, .80, .45)])
    rays, rr = [], []
    for i in range(7):
        for j, a in enumerate((25, 70, 115)):
            rays.append(v((i+g.uniform(.2, .8))/7, (a+g.uniform(-18, 18))*(1 if (i+j) % 2 else -1))); rr.append(round(float(g.uniform(.07, .13)), 3))
    return list(zip(F.hits(rays)[0], rr))

# ---------------------------------------------------------------- shells, frog, crab
def dome(n, w, h, l, y, c):
    """Upper half and a little more of an oval, flat below."""
    return grp(n, [ball("o", [0, y, 0], [w, h*2, l], c), box("cut", [0, y-h, 0], [w*1.2, h*1.8, l*1.2], c, mode="sub")])
def turtle():
    g, g2, sh, sh2, y = "#7da25a", "#5e8246", "#7a6a35", "#564a24", .17
    shell = dome("shell", .92, .32, 1.10, y+.05, sh)
    plates = [B(f"c{i}", (0, y+.34, z), (.27, .30, .23), "#a08c46", 0) for i, z in enumerate((.29, .02, -.25))]+[B(f"s{i}{k}", (s*.29, y+.26, z), (.21, .30, .21), "#a08c46", 0) for k, s in enumerate((1, -1)) for i, z in enumerate((.17, -.12, -.35))]
    pat = patches("plates", [ball("o", [0, y+.05, 0], [.92, .64, 1.10], sh)], plates, "#9c8943", .006, blend=0)
    head = [S("neck", [(0, y, .42, .12), (0, y+.08, .66, .105)], g, .02), B("head", (0, y+.11, .75), (.27, .22, .30), g, .05)]
    belly = [B("plastron", (0, y-.02, 0), (.74, .20, .92), "#d8c98c", 0)]
    flip = [B("front", (.55, .045, .32), (.56, .09, .23), g, .03, rotate=[0, -28, 0], **M), B("froot", (.36, .09, .36), (.28, .14, .20), g, .04, rotate=[0, -10, -18], **M),
            B("rear", (.34, .045, -.54), (.20, .09, .34), g, .03, rotate=[0, -28, 0], **M), S("rroot", [(.22, y-.04, -.36, .085), (.33, .06, -.50, .06)], g, .02, **M), S("tail", [(0, y-.04, -.48, .06), (0, y-.07, -.66, .025)], g, .01)]
    spots = patches("freckle", head, [B(f"f{i}", p, .05, g2, 0) for i, p in enumerate(((.07, y+.21, .73), (-.05, y+.22, .80), (0, y+.22, .68), (.11, y+.16, .66), (-.11, y+.15, .70)))], g2, .003, blend=0)
    nose = [B("nostril", (.028, y+.13, .895), (.022, .022, .03), DARK, .002, mode="sub", **M), cut("smile", head, front, [(-.075, y+.085), (-.04, y+.055), (0, y+.048), (.04, y+.055), (.075, y+.085)], .010, "#3d5426", None)]
    E = eyes(head, (0, y+.13, .75), 46, 10, .047, .35)
    return make("turtle", ["sea turtle", "terrapin"], "Sea turtle resting flat: smooth olive-brown shell with plates, broad front flippers, short rear flippers, round smiling head.",
                .9, head+flip+belly+[spots]+nose, E, [B("core", (0, y+.06, 0), (.66, .30, .80), g, 0)], horn=[shell, pat], thick=.0)
def tortoise():
    t, t2, sh, sh2, y = "#c2a46a", "#9c8150", "#6e5128", "#b38a44", .26
    shell = dome("shell", .80, .48, .98, y+.02, sh)
    ring_ = [(0, .26), (0, -.06), (0, -.34)]+[(s*.25, z) for s in (1, -1) for z in (.16, -.14, -.38)]+[(s*.24, .36) for s in (1, -1)]
    base_ = [ball("o", [0, y+.02, 0], [.80, .96, .98], sh)]
    plates = patches("plates", base_, [B(f"p{i}", (x, y+.50-abs(x)*.45, z), (.22, .50, .22), sh2, 0) for i, (x, z) in enumerate(ring_)], sh2, .012, blend=0)
    inner = patches("growth", base_, [B(f"q{i}", (x, y+.50-abs(x)*.45, z), (.09, .60, .09), "#d8b466", 0) for i, (x, z) in enumerate(ring_)], "#d8b466", .022, blend=0)
    rim = [grp("rim", [ball("o", [0, y+.02, 0], [.88, .14, 1.06], "#a58040"), ball("i", [0, y+.02, 0], [.66, .3, .84], "#a58040", mode="sub")])]
    head = [S("neck", [(0, y-.02, .36, .12), (0, y+.12, .58, .095)], t, .02), B("head", (0, y+.17, .66), (.25, .22, .27), t, .05)]
    legs = [S("leg", [(.24, y, .28, .12), (.36, .12, .38, .105), (.37, .09, .39, .105)], t, .02, **M), S("hleg", [(.24, y, -.28, .12), (.35, .12, -.36, .11), (.36, .10, -.37, .11)], t, .02, **M)]
    claws = [B(f"claw{i}{n}", (.37+dx, .03, z+.10-abs(dx)*.4), (.045, .05, .06), "#f0e4c4", 0, **M) for n, z in enumerate((.39, -.37)) for i, dx in enumerate((-.06, 0, .06))]
    tail_ = [S("tail", [(0, y-.06, -.44, .065), (0, y-.11, -.60, .02)], t, .01)]
    belly = [B("plastron", (0, y-.02, 0), (.62, .20, .80), "#d8c08a", 0)]
    nose = [B("nostril", (.026, y+.19, .792), (.02, .02, .03), DARK, .002, mode="sub", **M), cut("smile", head, front, [(-.07, y+.145), (-.035, y+.118), (0, y+.112), (.035, y+.118), (.07, y+.145)], .010, "#5e4a2a", None)]
    E = eyes(head, (0, y+.19, .66), 44, 10, .045, .35)
    return make("tortoise", ["pet tortoise"], "Tortoise with a high domed shell of raised plates, stumpy legs with pale claws, round smiling head, little tail.",
                .35, head+legs+tail_+belly+nose, E, [B("core", (0, y+.12, 0), (.58, .40, .72), t, 0)], horn=[shell, plates, inner, *rim, *claws], setting="garden", thick=.0)
def frog():
    g, g2, bl = "#55b52e", "#2f7f22", "#e9e690"
    core = [S("body", [(0, .40, .16, .25), (0, .30, -.06, .30), (0, .20, -.28, .19)], g, 0)]
    head = [B("head", (0, .48, .25), (.66, .36, .48), g, .08), B("bump", (.19, .65, .24), (.26, .26, .26), g, .04, **M)]
    hind = [S("thigh", [(.20, .24, -.24, .13), (.50, .28, -.02, .11)], g, .03, **M), S("shin", [(.50, .26, -.02, .095), (.42, .09, -.34, .065)], g, .02, **M), S("foot", [(.42, .07, -.34, .06), (.58, .05, -.06, .045)], g, .02, **M)]
    front_ = [S("arm", [(.21, .34, .17, .095), (.33, .20, .28, .066), (.29, .06, .34, .055)], g, .02, **M)]
    toes = [S(f"toe{n}{i}", [(x, .05, z, .040), (x+dx, .030, z+dz, .028)], g, .006, **M) for n, (x, z, dirs) in enumerate(((.29, .34, ((-.06, .11), (.03, .13), (.11, .08))), (.58, -.06, ((.01, .14), (.09, .12), (.14, .05))))) for i, (dx, dz) in enumerate(dirs)]
    pads = [B(f"pad{n}{i}", (x+dx, .030, z+dz), .072, g, .008, **M) for n, (x, z, dirs) in enumerate(((.29, .34, ((-.06, .11), (.03, .13), (.11, .08))), (.58, -.06, ((.01, .14), (.09, .12), (.14, .05))))) for i, (dx, dz) in enumerate(dirs)]
    coat0 = core+head
    belly = patches("belly", coat0, [B("u", (0, .20, .34), (.52, .42, .44), bl, 0)], bl, .006, only=("body", "head"))
    spots = patches("spot", coat0, [B(f"s{i}", p, d, g2, 0) for i, (p, d) in enumerate((((.14, .58, -.02), .13), ((-.18, .52, -.10), .11), ((.04, .46, -.26), .12), ((-.08, .62, .06), .09)))], g2, .004, blend=0)
    smile = cut("smile", head, front, [(-.25, .50), (-.15, .42), (0, .395), (.15, .42), (.25, .50)], .016, "#1f5416", None)
    nose = [B("nostril", (.05, .545, .485), (.028, .028, .05), "#1f4418", .002, mode="sub", **M)]
    E = eyes(head, (.19, .66, .24), 16, 8, .082, .42, mirror="x")
    return make("frog", ["toad"], "Squat bright green frog: wide smiling head with bulging eyes on top, folded hind legs, front feet with round toe pads, pale belly.",
                .09, coat0+hind+front_+toes+pads+[belly, spots, smile]+nose, E, core, setting="garden", thick=.03)
def crab():
    r, r2, cr = "#e0432c", "#b92f1e", "#f6c9a0"
    core = [B("carapace", (0, .34, 0), (.92, .40, .62), r, 0)]
    legs = [S(f"leg{i}", [(.32, .32, z, .072), (.64+x, .44, z*1.5, .062), (.78+x, .04, z*2.0, .042)], r, .012, **M) for i, (z, x) in enumerate(((.10, 0), (-.04, .03), (-.18, -.02)))]
    arms = [S("arm", [(.34, .34, .18, .085), (.62, .38, .36, .075), (.58, .60, .48, .085)], r, .015, **M), B("claw", (.58, .74, .50), (.30, .34, .18), r, .03, rotate=[0, 0, -12], **M),
            S("finger", [(.66, .80, .50, .075), (.70, .97, .51, .050), (.63, 1.06, .52, .018)], r, .02, **M), S("thumb", [(.51, .82, .50, .062), (.45, .94, .51, .040), (.50, 1.01, .52, .016)], r, .015, **M)]
    stalk = [S("stalk", [(.14, .46, .22, .060), (.16, .66, .27, .055)], r, .02, **M), B("orb", (.16, .70, .28), .17, r, .02, **M)]
    belly = patches("belly", core, [B("u", (0, .19, .18), (.62, .24, .45), cr, 0)], cr, .005)
    bumps = [B(f"bump{i}", p, .07, r2, .01) for i, p in enumerate(((0, .525, -.08), (.17, .51, -.02), (-.17, .51, -.02)))]
    smile = cut("smile", core, front, [(-.14, .36), (-.08, .31), (0, .295), (.08, .31), (.14, .36)], .017, "#6a150c", None)
    E = eyes([B("orb", (.16, .70, .28), .17, r, 0)], (.16, .70, .28), 8, 4, .062, .35, mirror="x")
    return make("crab", ["hermit crab"], "Red crab: wide flat shell with a smile, eyes on stalks, two raised claws and three thick legs a side.",
                .28, core+[belly]+legs+arms+stalk+bumps+[smile], E, core, meat="fish", mat="shell", name="Shell", thick=.03)

TYPES = {f.__name__: f for f in (fish, goldfish, shark, dolphin, whale, seal, turtle, tortoise, frog, crab)}
if __name__ == "__main__": write(TYPES, sys.argv[1:])
