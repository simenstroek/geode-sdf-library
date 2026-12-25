"""REDO05: everyday/vehicles redo, batch redo05: vehicles, football, home and playground things.
Usage: python tools/designs/redo05.py type[:cNN] ...   (writes candidates/cNN.json)"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L

V = "vehicles/props/vehicles/"
DIRS = {**{t: V+t for t in ("car_wheel", "van", "ambulance", "train", "helicopter")},
        "football": "everyday/props/toys/football", "paint_can": "everyday/props/tools/paint_can",
        "piano": "everyday/props/instruments/piano", "shower": "everyday/props/household/shower",
        "playground_slide": "everyday/props/toys/playground_slide", "sandbox": "everyday/props/toys/sandbox",
        "light_switch": "everyday/props/household/light_switch"}
FUN = {}
def design(t, c):
    def f(fn): FUN.setdefault(t, {})[c] = fn; return fn
    return f
def r4(v): return round(float(v), 4)
def P(*v): return [r4(q) for q in v]
def sn(a): return math.sin(math.radians(a))
def cs(a): return math.cos(math.radians(a))
def M(m, *fin, **k):
    d = {"material": m, **k}
    if fin: d["finish"] = list(fin)
    return d
def tags(is_, aka, mount, layers, **k): return {"schema": 1, "is": is_, "aka": aka, "mount": mount, "layers": layers, **k}
def rod(n, a, b, r, c, rd=.3, **k): return {"name": n, "brush": "cylinder", "from": P(*a), "to": P(*b), "radius": r4(r), "color": c, "round": rd, "blend": k.pop("blend", 0), **k}
def path(n, pts, r, c, **k):
    """A bent bar: capsules from point to point."""
    return grp(n, [rod(f"{n}{i}", a, b, r, c, 1) for i, (a, b) in enumerate(zip(pts, pts[1:]))], **k)
def cylx(n, x0, x1, r, c, y=0, z=0, **k): return cyl(n, P((x0+x1)/2, y, z), r, r4(x1-x0), c, axis="x", **k)
def cyly(n, y0, y1, r, c, x=0, z=0, **k): return cyl(n, P(x, (y0+y1)/2, z), r, r4(y1-y0), c, **k)
def cylz(n, z0, z1, r, c, x=0, y=0, **k): return cyl(n, P(x, y, (z0+z1)/2), r, r4(z1-z0), c, axis="z", **k)
def bx(n, x0, x1, y0, y1, z0, z1, c, **k): return box(n, P((x0+x1)/2, (y0+y1)/2, (z0+z1)/2), P(x1-x0, y1-y0, z1-z0), c, **k)
def tubex(n, x0, x1, ro, ri, c, y=0, z=0, **k):
    return grp(n, [cylx("o", x0, x1, ro, c, round=k.pop("round", 0)), cylx("i", x0-.5, x1+.5, ri, c, mode="sub")], at=P(0, y, z), **k)
def tubey(n, y0, y1, ro, ri, c, x=0, z=0, **k):
    return grp(n, [cyly("o", y0, y1, ro, c, round=k.pop("round", 0)), cyly("i", y0-.3, y1+.3, ri, c, mode="sub")], at=P(x, 0, z), **k)
def half(n, z, y, ang, c, big=4.4, **k):
    """Box covering the half space beyond the line through (z, y) towards direction ang (degrees from +Z to +Y)."""
    d = big/2
    return box(n, P(0, y+d*sn(ang), z+d*cs(ang)), [big, big, big], c, rotate=[r4(-ang), 0, 0], **k)

# ====================================================================== WHEEL (car_wheel; reused by van and ambulance)
TYRE, TYRE_D = "#3a3d42", "#1b1d20"
SILVER, SILVER_L, GUN, GUN_D = "#d6dce2", "#f6f8fa", "#7b828b", "#3c4148"

def tyre(W=.22, tread=30, lite=False):
    h = W/2
    prof = [[.25, -.113], [.275, -.112], [.292, -.108], [.309, -.099], [.319, -.087], [.3245, -.07], [.325, -.03],
            [.325, .03], [.3245, .07], [.319, .087], [.309, .099], [.292, .108], [.275, .112], [.25, .113]]
    out = [lathe("carcass", [0, 0, 0], prof, TYRE, rotate=[0, 0, -90]), cylx("bore", -.3, .3, .214, TYRE_D, mode="sub")]
    out += [tubex(f"groove{i}", x-.0065, x+.0065, .4, .312, TYRE_D, mode="sub") for i, x in enumerate((-.045, 0, .045))]
    out += [box(f"slot{s}", [s*.088, 0, 0], [.05, .026, .012], TYRE_D, mode="sub", repeat=rad(tread, .325, "x")) for s in (-1, 1)]
    out += [grp(f"sipes{s}", [box("sipe", [0, 0, 0], [.03, .022, .0065], TYRE_D, rotate=[0, 28*s, 0])], at=[s*.024, 0, 0], mode="sub", repeat=rad(tread, .325, "x")) for s in (-1, 1)]
    if lite: return out[:7]
    out += [tubex(f"rim_rib{s}", s*.113-.004, s*.113+.004, .235, .221, TYRE, round=.6) for s in (-1, 1)]
    out += [tubex(f"rib{s}", s*.112-.0035, s*.112+.0035, .272, .26, TYRE, round=.6) for s in (-1, 1)]
    return out

def rim(lite=False):
    out = [tubex("barrel", -.097, .086, .218, .19, GUN),
           tubex("lip", .078, .104, .233, .196, SILVER_L, round=.35), tubex("lip_in", -.104, -.084, .228, .19, SILVER, round=.35),
           tubex("bead", .066, .082, .214, .186, SILVER),
           cylx("back", -.03, -.008, .196, GUN_D),
           tubex("disc_ring", -.012, .012, .158, .085, GUN, round=.2),
           cylx("hub_back", -.01, .06, .082, GUN),
           cylx("hub", .045, .084, .078, SILVER, round=.25, blend=.006)]
    for i in range(5):
        kids = []
        for s in ((0,) if lite else (-1, 1)):
            a0, a1 = 8*s, 13.5*s
            y0, z0, y1, z1 = .05*cs(a0), .05*sn(a0), .203*cs(a1), .203*sn(a1)
            ln = math.hypot(y1-y0, z1-z0); phi = math.degrees(math.atan2(z1-z0, y1-y0))
            kids.append(box(f"arm{s}", P(.069, (y0+y1)/2, (z0+z1)/2), [.03, r4(ln), .048 if lite else .025], SILVER_L, rotate=[r4(phi), 0, 0], round=.3))
            kids.append(box(f"web{s}", P(.048, (y0+y1)/2, (z0+z1)/2), [.022, r4(ln), .03 if lite else .013], GUN, rotate=[r4(phi), 0, 0]))
        out.append(grp(f"spoke{i}", kids, rotate=[72*i, 0, 0]))
    out += [cylx("boss", .08, .092, .058, SILVER_L, round=.3),
            ball("cap", [.092, 0, 0], [.022, .052, .052], SILVER_L),
            tubex("cap_ring", .089, .096, .03, .025, GUN),
            rod("valve", [.088, -.178, -.04], [.11, -.166, -.037], .007, GUN_D)]
    if lite: return [q for q in out if q["name"] not in ("bead", "disc_ring", "cap_ring", "valve", "lip_in", "boss")] + [cylx(f"nut{i}", .08, .096, .0095, GUN, y=.046*cs(36+72*i), z=.046*sn(36+72*i)) for i in range(5)]
    for i in range(5):
        y, z = .046*cs(36+72*i), .046*sn(36+72*i)
        out += [cylx(f"seat{i}", .08, .1, .0115, GUN_D, y=y, z=z, mode="sub"),
                S("polygon", f"nut{i}", P(.089, y, z), [.0185, .016, .0185], SILVER_L, points=6, rotate=[0, 0, -90])]
    return out

def wheel(n, x, y, z, R, side=1, lite=False):
    """(rubber, steel) groups of one wheel of radius R at x, y, z, its face turned to side (+1 = +x)."""
    f = R/.325
    g = lambda nm, kids: grp(nm, kids, at=P(x, y, z), rotate=[0, 0 if side > 0 else 180, 0], size=r4(f))
    return g(f"{n}_tyre", tyre(tread=24 if lite else 30, lite=lite)), g(f"{n}_rim", rim(lite))

@design("car_wheel", "c03")
def car_wheel():
    R = .325
    r, s = wheel("w", 0, R, 0, R)
    about = "Mass: a tyre turned from one profile (flat tread, round shoulders, bulging sidewall), bored for the rim. Cut: three tread channels, shoulder slots and slanted sipes by radial repeat. Rim: barrel with rolled lips, five split spokes in front of a dark brake disc, hub, five wheel nuts in seats, cap, valve."
    return about, tags("car_wheel", ["wheel", "tyre", "tire"], "ground", {"Rubber": M("rubber", hollow=True), "Steel_rim": M("steel")}, setting=["street"]), [L("Rubber", [r], .85), L("Steel_rim", [s], .35, .4)]

# ====================================================================== FOOTBALL
LEATHER, LEATHER_D, LACE = "#8c4524", "#4a2010", "#f4efe2"
FL, FR = .28, .086            # length, greatest radius
def fr(x, inset=0):
    t = min(1, abs(x)/(FL/2))
    return max(0, FR*(1-t*t)**.82 - inset) if t < 1 else 0
def fball(n, inset=0, c=LEATHER):
    xs = [-1, -.975, -.93, -.85, -.73, -.58, -.4, -.2, 0, .2, .4, .58, .73, .85, .93, .975, 1]
    prof = []
    for t in xs:
        x = t*FL/2*(1-inset/(FL/2))
        prof.append([r4(fr(t*FL/2, inset)), r4(x)])
    prof[0][0] = prof[-1][0] = 0
    return lathe(n, [0, 0, 0], prof, c, rotate=[0, 0, -90])

@design("football", "c02")
def football():
    rest = FR
    up_ = 32                                  # the laces lean towards the front
    bands = (-.084, .084); bw = .018
    body = [fball("ball")]
    body += [box("seam_a", [0, .15, 0], [.5, .3, .3], LEATHER_D, mode="seam", blend=.0035),
             box("seam_b", [0, 0, .15], [.5, .3, .3], LEATHER_D, mode="seam", blend=.0035)]
    for i, x in enumerate(bands):
        body.append(grp(f"inlay{i}", [bx("o", x-bw/2, x+bw/2, -.2, .2, -.2, .2, LEATHER_D), fball("core", .0035, LEATHER_D) | {"mode": "sub"}], mode="sub"))
    # the lace patch: a panel outline stitched round the laces
    body.append(grp("patch", [bx("o", -.074, .074, 0, .2, -.021, .021, LEATHER_D, round=0)], mode="seam", blend=.0022))
    white = [grp(f"band{i}", [fball("skin", .0006, LACE), fball("core", .006, LACE) | {"mode": "sub"}, bx("clip", x-bw/2-.0003, x+bw/2+.0003, -.2, .2, -.2, .2, LACE, mode="intersect")]) for i, x in enumerate(bands)]
    # laces
    lz = .0105
    for s in (-1, 1):
        xs = [-.062+.124*i/8 for i in range(9)]
        white.append(path(f"cord{s}", [(x, fr(x)+.001, s*lz*.55) for x in xs], .0036, LACE))
    for i in range(8):
        x = -.0525+.015*i; h = fr(x)
        white.append(path(f"cross{i}", [(x, h-.0015, -.0185), (x, h+.0032, -.0105), (x, h+.0048, 0), (x, h+.0032, .0105), (x, h-.0015, .0185)], .0043, LACE))
    turned = lambda n, kids: grp(n, kids, at=[0, rest, 0], rotate=[up_, 0, 0])
    about = "Mass: one turned spindle with pointed ends. Cut: four panel seams along it, a stitched lace panel, two grooves round it that the white stripe bands lie in. Added: two cords and eight raised cross laces."
    return about, tags("football", ["american football", "rugby ball"], "ground", {"Leather": M("leather"), "Leather_laces": M("leather")}, setting=["street"]), [
        L("Leather", [turned("Ball", body)], .6), L("Leather_laces", [turned("White", white)], .6)]


# ====================================================================== VAN and AMBULANCE (one front, one skin)
def zbox(n, x0, x1, y0, y1, z0, z1, c, bev=.3, **k):
    """A box with rounded corners in the front view (x-y)."""
    return box(n, P((x0+x1)/2, (y0+y1)/2, (z0+z1)/2), P(x1-x0, z1-z0, y1-y0), c, rotate=[90, 0, 0], bevel=bev, **k)
def xbox(n, x0, x1, y0, y1, z0, z1, c, bev=.3, **k):
    """A box with rounded corners in the side view (z-y)."""
    return box(n, P((x0+x1)/2, (y0+y1)/2, (z0+z1)/2), P(y1-y0, x1-x0, z1-z0), c, rotate=[0, 0, 90], bevel=bev, **k)
def side_lean(n, x0, y0, ang, c, big=1.2):
    return [box(f"{n}{s}", P(s*(x0+big/2*cs(ang)), y0+big/2*sn(ang), 0), [big, big, 6.5], c, rotate=[0, 0, s*ang], mode="sub", blend=.09) for s in (-1, 1)]
def skin(n, c, i=0, dz=0, back=-2.58, **k):
    """The van body as a solid, pulled in by i on every face; dz moves the nose forward."""
    def cut(nm, z, y, ang, bl): return half(nm, z+dz-i*cs(ang), y-i*sn(ang), ang, c, mode="sub", blend=bl)
    lower = grp("lower", [bx("block", -1+i, 1-i, .36+i, 1.52-i, back+i, 2.58+dz-i, c, round=.13),
                          cut("hood", 2.2, 1.197, 65, .09), cut("face", 2.58, .82, 16, .09)])
    upper = grp("upper", [bx("block", -1+i, 1-i, 1.2, 2.37-i, back+i, 1.95+dz-i, c, round=.16),
                          cut("screen", 1.5, 1.815, 40.5, .06), cut("brow", 1.1, 2.3, 66, .1), *side_lean("lean", 1-i, 1.36, 7, c)])
    return grp(n, [lower, upper], **k)
def arches(c, zs, y, r, **k):
    return grp("arches", [cylx(f"a{j}{s}", *sorted((s*.6, s*1.4)), r, c, y=y, z=z, mode="add") for j, z in enumerate(zs) for s in (-1, 1)], mode="sub", **k)
def screen_hole(c, dz=0): return zbox("screen_hole", -.86, .86, 1.47, 2.17, .9+dz, 2.6+dz, c, .35)
def side_hole(c, dz=0, z0=.74): return grp("side_hole", [xbox("o", -1.3, 1.3, 1.46, 2.13, z0+dz, 1.9+dz, c, .28), half("slant", 1.38+dz, 1.815, 40.5, c, mode="sub")])
def cab_cavity(c, dz=0, back=.62, **k):
    return grp("cab_cavity", [skin("in", c, .07, dz), bx("limit", -1.2, 1.2, .74, 2.6, back+dz, 3.2+dz, c, mode="intersect")], **k)
def cab_seam(c, dz=0, z0=.64):
    return grp("door_line", [grp("outline", [xbox("o", -1.3, 1.3, .56, 2.2, z0+dz, 2.0+dz, c, .08), half("slant", 1.47+dz, 1.815, 40.5, c, mode="sub")])], mode="seam", blend=.014)
def interior(c, c2, dz=0, floor=.75):
    out = []
    for s in (-1, 1):
        x = s*.47
        out += [bx(f"seat_base{s}", x-.22, x+.22, floor-.02, floor+.22, .76+dz, 1.3+dz, c2, round=.15),
                bx(f"seat{s}", x-.27, x+.27, floor+.2, floor+.36, .74+dz, 1.32+dz, c, round=.35),
                box(f"back{s}", P(x, floor+.68, .76+dz), [.52, .7, .15], c, rotate=[-9, 0, 0], round=.5),
                box(f"head{s}", P(x, floor+1.13, .68+dz), [.3, .24, .12], c, rotate=[-6, 0, 0], round=.6),
                rod(f"post{s}", (x, floor+.95, .72+dz), (x, floor+1.08, .69+dz), .03, c2)]
    out += [bx("dash", -.95, .95, 1.12, 1.33, 1.5+dz, 1.82+dz, c2, round=.3), bx("console", -.14, .14, floor-.02, 1.16, 1.45+dz, 1.68+dz, c2, round=.15),
            grp("steering", [cyl("o", [0, 0, 0], .2, .045, c2, round=.6), cyl("i", [0, 0, 0], .155, .2, c2, mode="sub"),
                             box("spoke", [0, 0, 0], [.34, .03, .05], c2), cyl("hub", [0, 0, 0], .055, .05, c2, round=.3)], at=P(.47, 1.42, 1.38+dz), rotate=[-58, 0, 0]),
            rod("column", (.47, 1.42, 1.38+dz), (.47, 1.24, 1.6+dz), .03, c2)]
    return out
def nose(c_body, dz, TRIM, TRIM_L):
    """Grille slats and bezels, mirrors (trim); lamp lenses."""
    trim = [bx(f"slat{i}", -.56, .56, y-.016, y+.016, 2.47+dz, 2.55+dz-i*.008, TRIM_L, round=.5) for i, y in enumerate((.855, .925, .995))]
    trim += [bx("slat_post", -.025, .025, .8, 1.03, 2.46+dz, 2.55+dz, TRIM_L)]
    trim += [grp("bezel", [zbox("o", .6, .93, .84, 1.1, 2.46+dz, 2.555+dz, TRIM, .7), zbox("i", .625, .905, .865, 1.075, 2.5+dz, 2.8+dz, TRIM, .7, mode="sub")], mirror="x")]
    trim += [grp("mirrors", [path("arm", [(.93, 1.44, 1.66+dz), (1.13, 1.48, 1.74+dz)], .03, TRIM), path("arm2", [(.93, 1.62, 1.6+dz), (1.13, 1.68, 1.72+dz)], .022, TRIM),
                             bx("house", 1.08, 1.22, 1.38, 1.8, 1.66+dz, 1.82+dz, TRIM, round=.45),
                             bx("glass", 1.098, 1.202, 1.41, 1.77, 1.648+dz, 1.675+dz, "#aebfd0", round=.2)], mirror="x")]
    lamps = [grp("head", [zbox("lens", .62, .84, .86, 1.08, 2.47+dz, 2.55+dz, "#f8f6e4", .7), cylz("bulb", 2.53+dz, 2.563+dz, .06, "#ffffff", x=.71, y=.97, round=.5),
                          zbox("blink", .847, .91, .865, 1.075, 2.47+dz, 2.548+dz, "#ff9d1f", .5)], mirror="x")]
    return trim, lamps
def nose_cuts(c, dz):
    return [zbox("grille_hole", -.57, .57, .8, 1.04, 2.48+dz, 2.9+dz, "#1c1f23", .35, mode="sub"),
            grp("lamp_holes", [zbox("h", .61, .92, .85, 1.09, 2.48+dz, 2.9+dz, "#2a2e33", .7)], mirror="x", mode="sub")]
def under(c, c2, zs, y, x, zb, zf):
    out = [cylx(f"axle{i}", -x, x, .055, c2, y=y, z=z) for i, z in enumerate(zs)]
    out += [bx("rail", .38, .5, .27, .42, zb+.1, zf-.3, c, mirror="x")]
    out += [bx(f"cross{i}", -.5, .5, .29, .4, z-.06, z+.06, c) for i, z in enumerate((zb+.4, -.3, .8, zf-.5))]
    out += [bx("tank", -.9, -.45, .22, .4, -.7, .2, c2, round=.3), cylz("muffler", -.9, -.1, .09, c2, x=.68, y=.3, round=.3),
            path("exhaust", [(.68, .3, -.85), (.68, .3, -1.2), (.3, .27, -1.35), (.3, .27, zb+.1), (.3, .29, zb-.02)], .038, c2),
            path("exhaust_front", [(.68, .3, -.15), (.3, .32, .4), (.3, .34, 1.7)], .032, c2),
            bx("hanger", .28, .7, .3, .39, -.55, -.49, c2),
            ball("diff", [0, y, zs[-1]], [.3, .22, .26], c2), cylz("shaft", zs[-1], 1.2, .032, c2, y=y)]
    return out
def wheels4(x, R, zs):
    out = []
    for i, (z, s) in enumerate(((zs[0], 1), (zs[0], -1), (zs[1], 1), (zs[1], -1))):
        t, r = wheel(f"w{i+1}", s*x, R, z, R, s, True)
        out += [L(f"Rubber_wheel_{i+1}", [t], .85), L(f"Steel_wheel_{i+1}", [r], .35, .4)]
    parts = {f"wheel_{i+1}": {"layers": [f"Rubber_wheel_{i+1}", f"Steel_wheel_{i+1}"], "joint": "spin", "pivot": P(s*x, R, z), "axis": [1, 0, 0]}
             for i, (z, s) in enumerate(((zs[0], 1), (zs[0], -1), (zs[1], 1), (zs[1], -1)))}
    mats = {}
    for i in range(1, 5): mats[f"Rubber_wheel_{i}"] = M("rubber", hollow=True); mats[f"Steel_wheel_{i}"] = M("steel")
    return out, parts, mats

PAINT, PAINT_D, SEAM = "#eef0ec", "#8d949b", "#9aa0a6"
TRIM, TRIM_L, CHASSIS, IRON = "#565c65", "#aab1b9", "#2b2e33", "#6d737b"

@design("van", "c03")
def van():
    zs, R, X = (1.68, -1.6), .37, .87
    slide = lambda g, c: xbox(f"slide_o{g}", .6, 1.3, .52-g, 2.17+g, -.78-g, .54+g, c, .06)
    rear = lambda g, c: zbox(f"rear_o{g}", -.85-g, .85+g, .55-g, 2.19+g, -3.0, -2.49, c, .1)
    steel = [skin("shell", PAINT),
             cab_cavity("#5b6168", mode="sub"),
             arches(CHASSIS, zs, R, .45),
             screen_hole(TRIM) | {"mode": "sub"}, side_hole(TRIM) | {"mode": "sub"},
             grp("slide_recess", [slide(.008, TRIM), skin("keep", TRIM, .055) | {"mode": "sub"}], mode="sub"),
             grp("rear_recess", [rear(.008, TRIM), skin("keep", TRIM, .055) | {"mode": "sub"}], mode="sub"),
             cab_seam(SEAM),
             *nose_cuts(PAINT, 0),
             grp("panel", [xbox("p", -1.3, -.6, .9, 2.02, -2.3, -.95, SEAM, .1), xbox("q", -1.3, -.6, .9, 2.02, -.8, .46, SEAM, .1)], mode="seam", blend=.012),
             xbox("panel_r", .6, 1.3, .9, 2.02, -2.34, -.95, SEAM, .1, mode="seam", blend=.012),
             cylx("fuel_cap", -1.3, -.6, .09, SEAM, y=1.05, z=-.55, mode="seam", blend=.012),
             bx("roof_ribs", .2, .25, 2.34, 2.5, -2.3, .7, SEAM, mode="seam", blend=.016, mirror="x"),
             bx("hood_line", .66, .7, 1.0, 1.6, 1.9, 2.5, SEAM, mode="seam", blend=.012, mirror="x"),
             bx("rail_groove", .965, 1.3, 1.3, 1.37, -2.3, -.77, CHASSIS, mode="sub")]
    steel += under(CHASSIS, IRON, zs, R, X, -2.55, 2.5)
    door_s = [grp("leaf", [skin("o", PAINT), skin("i", "#5b6168", .06) | {"mode": "sub"}, slide(0, TRIM) | {"mode": "intersect"},
                           xbox("press", .6, 1.3, .92, 2.02, -.64, .4, SEAM, .1, mode="seam", blend=.012)]),
              grp("band", [skin("o", TRIM, -.012), skin("i", TRIM, .03) | {"mode": "sub"}, slide(-.002, TRIM) | {"mode": "intersect"},
                           bx("h", -1.3, 1.3, .3, .8, -3, 3, TRIM, mode="intersect")]),
              bx("handle", .985, 1.028, 1.19, 1.245, .24, .46, TRIM, round=.5),
              bx("runner", .945, 1.02, 1.305, 1.365, -.8, -.66, IRON, round=.3)]
    door_r = [grp("leaf", [skin("o", PAINT), skin("i", "#5b6168", .06) | {"mode": "sub"}, rear(0, TRIM) | {"mode": "intersect"},
                           zbox("press_lo", -.66, .66, .9, 1.45, -3, -2.3, SEAM, .15, mode="seam", blend=.012),
                           zbox("press_hi", -.66, .66, 1.6, 2.02, -3, -2.3, SEAM, .15, mode="seam", blend=.012),
                           bx("split", -.005, .005, .4, 2.3, -3, -2.3, SEAM, mode="seam", blend=.012)]),
              bx("handle", -.3, -.08, 1.29, 1.35, -2.625, -2.56, TRIM, round=.5),
              grp("hinges", [cyly("barrel", -.07, .07, .028, IRON, x=.85, z=-2.585, round=.3)], at=[0, 1.0, 0]),
              grp("hinges2", [cyly("barrel", -.07, .07, .028, IRON, x=.85, z=-2.585, round=.3)], at=[0, 1.85, 0])]
    glass = [grp("panes", [skin("o", "#8fb4cf", .018), skin("i", "#8fb4cf", .042) | {"mode": "sub"},
                           grp("where", [screen_hole("#8fb4cf", 0), side_hole("#8fb4cf", 0)], mode="intersect")])]
    trim = [grp("cladding", [skin("o", TRIM, -.012), skin("i", TRIM, .03) | {"mode": "sub"}, bx("h", -1.3, 1.3, .3, .8, -2.52, 2.4, TRIM, mode="intersect"),
                             arches(TRIM, zs, R, .45), slide(.008, TRIM) | {"mode": "sub"}]),
            grp("lips", [tubex(f"lip{i}", .93, 1.035, .51, .44, TRIM, y=R, z=z, round=.25) for i, z in enumerate(zs)] +
                        [bx("clip", .5, 1.3, .36, 1.5, -2.6, 2.6, TRIM, mode="intersect")], mirror="x"),
            bx("rail", .955, 1.012, 1.312, 1.358, -2.28, -.78, TRIM, round=.2),
            bx("cab_handle", .985, 1.022, 1.19, 1.245, .72, .94, TRIM, round=.5, mirror="x"),
            path("wiper_a", [(.05, 1.47, 1.9), (.55, 1.68, 1.73)], .016, TRIM), path("wiper_b", [(-.7, 1.47, 1.9), (-.2, 1.68, 1.73)], .016, TRIM),
            bx("cowl", -.78, .78, 1.39, 1.41, 1.82, 1.86, TRIM, round=.4),
            *interior(TRIM, CHASSIS)]
    ntrim, lamps = nose(PAINT, 0, TRIM, TRIM_L)
    trim += ntrim
    bumper = [grp("front", [bx("bar", -1.035, 1.035, .34, .74, 2.3, 2.68, TRIM, round=.45), skin("body", TRIM, .02) | {"mode": "sub"},
                            zbox("intake", -.55, .55, .43, .6, 2.6, 2.9, CHASSIS, .6, mode="sub"),
                            cylz("fog", 2.62, 2.9, .075, CHASSIS, x=.76, y=.52, mode="sub"), cylz("fog2", 2.62, 2.9, .075, CHASSIS, x=-.76, y=.52, mode="sub"),
                            arches(TRIM, zs, R, .46)]),
              grp("rear", [bx("bar", -1.02, 1.02, .32, .54, -2.72, -2.44, TRIM, round=.35), skin("body", TRIM, .02) | {"mode": "sub"}]),
              bx("step", -.6, .6, .5, .56, -2.73, -2.6, IRON, round=.3)]
    lamps += [cylz("fog_lens", 2.6, 2.645, .062, "#f8f6e4", x=.76, y=.52, round=.5, mirror="x"),
              grp("tail", [bx("red", .875, .975, 1.12, 1.5, -2.6, -2.52, "#d9261c", round=.5), bx("amber", .875, .975, 1.0, 1.115, -2.597, -2.52, "#ff9d1f", round=.4),
                           bx("white", .875, .975, .9, .995, -2.594, -2.52, "#f4f4ee", round=.4)], mirror="x"),
              bx("brake", -.18, .18, 2.23, 2.29, -2.6, -2.54, "#d9261c", round=.5)]
    wl, parts, mats = wheels4(X, R, zs)
    parts["door_slide"] = {"layers": ["Steel_door_slide"], "joint": "slide", "pivot": [1.0, 1.3, -.12], "axis": [0, 0, -1]}
    parts["door_rear"] = {"layers": ["Steel_door_rear"], "joint": "hinge", "pivot": [.85, 1.36, -2.58], "axis": [0, 1, 0]}
    layers = [L("Steel", steel, .35, .25), L("Steel_door_slide", door_s, .35, .25), L("Steel_door_rear", door_r, .35, .25), L("Clear_glass", glass, .08, .1),
              L("Rubber_trim", trim, .85), L("Rubber_bumper", bumper, .85), L("Plastic_lights", lamps, .3), *wl]
    paint = M("steel", "painted", hollow=True)
    tg = tags("van", ["minivan", "delivery van"], "ground", {"Steel": paint, "Steel_door_slide": paint, "Steel_door_rear": paint, "Clear_glass": M("clear_glass"),
              "Rubber_trim": M("rubber"), "Rubber_bumper": M("rubber"), "Plastic_lights": M("plastic"), **mats}, setting=["street"], parts=parts)
    about = "Mass: one rounded skin with a short sloped hood, raked screen and tall leaning sides. Cut: wheel arches, hollow cab with screen and side windows, recesses for the sliding and rear doors, grille and lamp pockets, panel and door lines. Added: glass set into the openings, cladding and arch lips, bumpers, lamps, mirrors, rail, seats, dash and wheel, chassis, axles and exhaust."
    return about, tg, layers


RED, BLUE, INSIDE = "#dd2a22", "#2560d8", "#4c525a"
@design("ambulance", "c03")
def ambulance():
    zs, R, X, dz = (1.86, -1.66), .39, .93, .2
    ZB, ZF = -2.75, .86                         # the box body
    def box_solid(c, i=0): return bx("boxbody", -1.11+i, 1.11-i, .6+i, 2.76-i, ZB+i, ZF-i, c, round=.09-min(0, i))
    def band(n, solid_out, solid_in, limit): return grp(n, [solid_out, solid_in | {"mode": "sub"}, limit | {"mode": "intersect"}])
    stripe_y = lambda z0, z1: grp("stripe_y", [bx("main", -1.4, 1.4, 1.16, 1.34, z0, z1, RED), bx("thin", -1.4, 1.4, 1.375, 1.415, z0, z1, RED)])
    # ---- cab
    cab = grp("cab", [skin("shell", PAINT, dz=dz), cab_cavity(INSIDE, dz, back=.72, mode="sub"),
                      screen_hole("#3b3f45", dz) | {"mode": "sub"}, side_hole("#3b3f45", dz) | {"mode": "sub"},
                      cab_seam(SEAM, dz, .72), *nose_cuts(PAINT, dz),
                      bx("hood_line", .66, .7, 1.0, 1.6, 2.1, 2.7, SEAM, mode="seam", blend=.012, mirror="x"),
                      bx("limit", -1.4, 1.4, 0, 3.2, ZF-.03, 3.2, PAINT, mode="intersect")])
    boxb = [box_solid(PAINT),
            grp("door_recess", [bx("o", -.868, .868, .662, 2.208, ZB-.3, ZB+.05, "#8d949b")], mode="sub"),
            grp("win_pockets", [zbox("p", .18, .7, 1.6, 2.08, ZB, ZB+.26, INSIDE, .25)], mirror="x", mode="sub"),
            xbox("side_win_a", 1.04, 1.4, 1.68, 2.2, -2.1, -1.5, INSIDE, .3, mode="sub"),
            xbox("side_win_b", 1.04, 1.4, 1.68, 2.2, -1.38, -.78, INSIDE, .3, mode="sub"),
            xbox("side_win_c", -1.4, -1.04, 1.68, 2.2, -.9, -.2, INSIDE, .3, mode="sub"),
            grp("frames", [xbox("a", 1.0, 1.4, 1.62, 2.26, -2.16, -1.44, SEAM, .3), xbox("b", 1.0, 1.4, 1.62, 2.26, -1.44, -.72, SEAM, .3)], mode="seam", blend=.012),
            xbox("entry", .8, 1.4, .72, 2.55, -.5, .62, SEAM, .07, mode="seam", blend=.016),
            xbox("entry_win", .8, 1.4, 1.75, 2.3, -.34, .46, SEAM, .2, mode="seam", blend=.016),
            xbox("locker_a", -1.4, -.8, .72, 1.62, .0, .7, SEAM, .08, mode="seam", blend=.016),
            xbox("locker_b", -1.4, -.8, .72, 2.55, -2.4, -1.25, SEAM, .08, mode="seam", blend=.016),
            bx("locker_b_split", -1.4, -.8, .5, 2.7, -1.832, -1.818, SEAM, mode="seam", blend=.012),
            xbox("locker_c", -1.4, -.8, 1.55, 2.55, -.95, -.15, SEAM, .08, mode="seam", blend=.016),
            xbox("locker_d", .8, 1.4, .72, 1.08, -1.0, -.6, SEAM, .1, mode="seam", blend=.016),
            bx("roof_lines", .55, .57, 2.7, 2.9, ZB+.3, ZF-.3, SEAM, mode="seam", blend=.014, mirror="x"),
            arches(CHASSIS, zs, R, .49)]
    stripes = [band("stripe_box", box_solid(RED, -.008), box_solid(RED, .02), grp("l", [stripe_y(ZB+.03, ZF+.1), arches(RED, zs, R, .49)])),
               grp("stripe_cab_sides", [band("stripe_cab", skin("o", RED, -.008, dz), skin("i", RED, .02, dz), stripe_y(ZF, 2.6)), bx("not_hood", -.87, .87, .9, 1.7, 1.2, 3.2, RED, mode="sub")])]
    steel = [cab, grp("body", boxb), *stripes,
             bx("lintel", -1.0, 1.0, 2.68, 2.82, ZB+.02, ZB+.18, PAINT, round=.35),
             bx("vent", -.35, .35, 2.74, 2.82, -1.7, -1.0, PAINT, round=.4),
             bx("vent_line", -.3, .3, 2.81, 2.83, -1.6, -1.56, CHASSIS, mode="sub", repeat=lin(1, 1, 4, 0, 0, .1)),
             bx("sill", -1.06, 1.06, .52, .66, -.9, ZF-.04, "#b9bfc6", round=.15),
             bx("sill_rear", -1.06, 1.06, .52, .66, ZB+.02, -2.2, "#b9bfc6", round=.15),
             bx("neck", -.9, .9, .55, 1.6, ZF-.12, ZF+.06, CHASSIS),
             bx("entry_handle", 1.09, 1.135, 1.5, 1.56, .36, .52, TRIM, round=.5),
             bx("handle_b", -1.135, -1.09, 1.5, 1.56, -1.95, -1.72, TRIM, round=.5),
             bx("handle_c", -1.135, -1.09, 1.68, 1.74, -.45, -.25, TRIM, round=.5),
             bx("handle_a", -1.135, -1.09, 1.1, 1.16, .14, .34, TRIM, round=.5),
             grp("tank_step", [bx("t", .65, 1.02, .3, .66, -.55, .5, CHASSIS, round=.2)])]
    steel += under(CHASSIS, IRON, zs, R, X, -2.6, 2.7)
    doors = {}
    for nm, sg in (("l", 1), ("r", -1)):
        def sx(a, b): return sorted((a*sg, b*sg))
        d = [grp("leaf", [bx("slab", *sx(.006, .86), .67, 2.2, ZB-.004, ZB+.056, PAINT, round=.04),
                          zbox("hole", *sx(.2, .68), 1.62, 2.06, ZB-.3, ZB+.3, TRIM, .25, mode="sub"),
                          zbox("press", *sx(.12, .74), .78, 1.08, ZB-.3, ZB+.0, SEAM, .2, mode="seam", blend=.012)]),
             bx("stripe", *sx(.006, .86), 1.16, 1.34, ZB-.012, ZB+.02, RED), bx("stripe2", *sx(.006, .86), 1.375, 1.415, ZB-.012, ZB+.02, RED),
             bx("handle", *sx(.05, .2), 1.46, 1.52, ZB-.03, ZB+.01, TRIM, round=.5),
             cyly("hinge_lo", .82, .98, .028, IRON, x=sg*.862, z=ZB-.006, round=.3), cyly("hinge_hi", 1.9, 2.06, .028, IRON, x=sg*.862, z=ZB-.006, round=.3)]
        doors[f"Steel_door_rear_{nm}"] = d
        doors[f"Clear_glass_door_rear_{nm}"] = [zbox("pane", *sx(.19, .69), 1.61, 2.07, ZB+.015, ZB+.04, "#8fb4cf", .25)]
    glass = [grp("panes", [skin("o", "#8fb4cf", .018, dz), skin("i", "#8fb4cf", .042, dz) | {"mode": "sub"},
                           grp("where", [screen_hole("#8fb4cf", dz), side_hole("#8fb4cf", dz)], mode="intersect")]),
             xbox("win_a", 1.035, 1.085, 1.67, 2.21, -2.11, -1.49, "#8fb4cf", .3), xbox("win_b", 1.035, 1.085, 1.67, 2.21, -1.39, -.77, "#8fb4cf", .3),
             xbox("win_c", -1.085, -1.035, 1.67, 2.21, -.91, -.19, "#8fb4cf", .3)]
    ntrim, lamps = nose(PAINT, dz, TRIM, TRIM_L)
    trim = [*ntrim, *interior(TRIM, CHASSIS, dz),
            grp("lips", [tubex(f"lip{i}", 1.02 if i else .93, 1.135 if i else 1.04, .55, .48, TRIM, y=R, z=z, round=.25) for i, z in enumerate(zs)] +
                        [bx("clip", .5, 1.3, .36, 1.6, -2.7, 2.7, TRIM, mode="intersect")], mirror="x"),
            grp("front", [bx("bar", -1.045, 1.045, .34, .76, 2.5, 2.9, TRIM_L, round=.45), skin("body", TRIM_L, .02, dz) | {"mode": "sub"},
                          zbox("intake", -.55, .55, .43, .62, 2.8, 3.1, CHASSIS, .6, mode="sub"), arches(TRIM, zs, R, .49)]),
            grp("rear", [bx("bar", -1.06, 1.06, .38, .6, -2.95, -2.68, TRIM_L, round=.3), bx("tread", -.6, .6, .59, .64, -2.93, -2.7, IRON, round=.2),
                         bx("groove", -.55, .55, .63, .66, -2.86, -2.83, CHASSIS, mode="sub"), bx("hang", .38, .5, .3, .5, -2.75, -2.55, CHASSIS, mirror="x")]),
            bx("step", .96, 1.14, .38, .46, .85, 1.75, IRON, round=.3, mirror="x"),
            bx("cab_handle", .985, 1.022, 1.19, 1.245, .98, 1.2, TRIM, round=.5, mirror="x"),
            path("wiper_a", [(.05, 1.47, 1.9+dz), (.55, 1.68, 1.73+dz)], .016, TRIM), path("wiper_b", [(-.7, 1.47, 1.9+dz), (-.2, 1.68, 1.73+dz)], .016, TRIM)]
    bar = [bx("base", -.82, .82, 2.33, 2.42, 1.12, 1.46, TRIM, round=.3)]
    bar += [bx(f"lens{i}", x-.13, x+.13, 2.4, 2.53, 1.15, 1.43, c, round=.45) for i, (x, c) in enumerate(((-.63, RED), (-.35, BLUE), (.35, RED), (.63, BLUE)))]
    bar += [bx("clear", -.2, .2, 2.4, 2.5, 1.18, 1.4, "#f2f4f6", round=.4)]
    for nm, x, y, z, c, w in (("fl", .86, 2.56, ZF, RED, .26), ("fr", -.86, 2.56, ZF, BLUE, .26), ("fm", 0, 2.56, ZF, "#f2f4f6", .2),
                              ("bl", .9, 2.45, ZB, RED, .2), ("br", -.9, 2.45, ZB, RED, .2)):
        bar += [bx(f"{nm}_frame", x-w/2-.025, x+w/2+.025, y-.095, y+.095, z-.025, z+.025, TRIM, round=.35),
                bx(f"{nm}_lens", x-w/2, x+w/2, y-.07, y+.07, z-.045, z+.045, c, round=.45)]
    bar += [bx("side_lamp", 1.095, 1.14, 2.48, 2.62, z-.12, z+.12, c, round=.4) for z, c in ((-2.35, RED), (.45, BLUE))]
    bar += [bx("side_lamp_l", -1.14, -1.095, 2.48, 2.62, z-.12, z+.12, c, round=.4) for z, c in ((-2.35, BLUE), (.45, RED))]
    for i, q in enumerate(bar):
        if q["name"] == "side_lamp" or q["name"] == "side_lamp_l": q["name"] += str(i)
    lamps += [grp("tail", [bx("red", .9, 1.04, .88, 1.14, ZB-.02, ZB+.05, "#d9261c", round=.4), bx("amber", .9, 1.04, .76, .875, ZB-.017, ZB+.05, "#ff9d1f", round=.4)], mirror="x")]
    wl, parts, mats = wheels4(X, R, zs)
    for nm, sg in (("l", 1), ("r", -1)):
        parts[f"door_rear_{nm}"] = {"layers": [f"Steel_door_rear_{nm}", f"Clear_glass_door_rear_{nm}"], "joint": "hinge", "pivot": [.862*sg, 1.435, -2.756], "axis": [0, 1, 0]}
    layers = [L("Steel", steel, .35, .25)] + [L(n, q, .08 if n.startswith("Clear") else .35, .1 if n.startswith("Clear") else .25) for n, q in doors.items()]
    layers += [L("Clear_glass", glass, .08, .1), L("Rubber_bumper", trim, .85), L("Plastic_lightbar", bar, .3), L("Plastic_lights", lamps, .3), *wl]
    paint = M("steel", "painted", hollow=True)
    tg = tags("ambulance", ["emergency van"], "ground", {"Steel": paint, "Steel_door_rear_l": paint, "Steel_door_rear_r": paint, "Clear_glass": M("clear_glass"),
              "Clear_glass_door_rear_l": M("clear_glass"), "Clear_glass_door_rear_r": M("clear_glass"),
              "Rubber_bumper": M("rubber"), "Plastic_lightbar": M("plastic"), "Plastic_lights": M("plastic"), **mats}, setting=["street"], parts=parts)
    about = "Mass: the van's rounded nose and cab with a tall box body behind it. Cut: hollow cab and windows, wheel arches, rear door opening, side windows, entry and locker door lines. Added: red raised stripes, light bar and corner lamps, two rear doors with windows and hinges, bumpers, step, mirrors, seats and wheel, chassis. No lettering and no cross."
    return about, tg, layers


# ====================================================================== TRAIN
GRN, GRN_D, BLK, CRED, CRED_D, BRASS, STL, STL_D = "#22935c", "#166b42", "#2b2e34", "#d23a30", "#93251f", "#e8b54a", "#c3cad1", "#6c737c"
def ringz(n, z0, z1, ro, ri, c, y=0, x=0, **k):
    return grp(n, [cylz("o", z0, z1, ro, c, round=k.pop("round", 0)), cylz("i", z0-.6, z1+.6, ri, c, mode="sub")], at=P(x, y, 0), **k)
def loco_wheel(n, side, z, R, spokes, crank=0):
    """Flanged spoked wheel; lowest point of the flange on y = 0."""
    F = R+.075; y = F
    k = [tubex("flange", -.11, -.055, F, R-.13, STL_D, round=.35), tubex("tyre", -.06, .085, R, R-.13, STL, round=.15),
         tubex("felloe", -.055, .06, R-.11, R-.19, CRED),
         cylx("hub", -.09, .11, R*.22, CRED, round=.25), cylx("cap", .08, .15, R*.11, BRASS, round=.4), cylx("axle_end", -.16, -.05, .09, STL_D)]
    for i in range(spokes):
        a = 360*i/spokes+9
        k.append(box(f"spoke{i}", P(.01, (R-.15)/2*cs(a), (R-.15)/2*sn(a)), [.07, r4(R-.15), r4(max(.055, R*.1))], CRED, rotate=[r4(a), 0, 0], round=.3))
    if crank:
        k += [grp("weight", [cylx("disc", -.03, .085, R-.16, CRED_D), box("keep", P(.03, R*.66, 0), [.4, r4(R*.62), 2*R], CRED_D, mode="intersect")]),
              cylx("pin_boss", .0, .12, .15, CRED_D, y=-crank, round=.3), cylx("pin", .08, .27, .065, STL, y=-crank, round=.3)]
    return grp(n, k, at=P(side*1.02, y, z), rotate=[0, 0 if side > 0 else 180, 0])

@design("train", "c03")
def train():
    BY = 2.56                                   # boiler axis
    Rd, Rf, crank = .86, .5, .36
    Yd, Yf = Rd+.075, Rf+.075
    zd, zf = (.62, -1.38), 3.12
    st, boiler = [], []
    # ---- frame and running boards
    st += [bx("frame", .52, .78, 1.12, 1.72, -4.55, 4.25, CRED_D, round=.06, mirror="x"),
           bx("frame_bed", -.62, .62, 1.6, 1.82, -4.5, 4.1, BLK),
           *[cylx(f"axle{i}", -1.0, 1.0, .085, STL_D, y=y, z=z) for i, (y, z) in enumerate(((Yd, zd[0]), (Yd, zd[1]), (Yf, zf)))],
           bx("pony", .5, .75, Yf-.14, 1.3, zf-.2, zf+.2, BLK, mirror="x"),
           bx("hanger", .52, .78, Yd-.15, 1.2, -.55, -.2, BLK, mirror="x")]
    st += [bx("board", .6, 1.36, 1.98, 2.07, -1.75, 3.9, BLK, round=.2, mirror="x"),
           bx("valance", 1.3, 1.37, 1.86, 2.04, -1.75, 3.9, CRED, round=.2, mirror="x"),
           bx("bracket", .7, 1.3, 1.6, 2.0, -.42, -.32, BLK, mirror="x"), bx("bracket2", .7, 1.3, 1.6, 2.0, 2.1, 2.2, BLK, mirror="x"),
           bx("front_deck", -1.36, 1.36, 1.72, 1.84, 3.9, 4.32, BLK, round=.2),
           bx("step_down", .6, 1.36, 1.76, 2.05, 3.86, 3.94, CRED, mirror="x"),
           bx("beam", -1.42, 1.42, 1.3, 1.74, 4.22, 4.5, CRED, round=.1),
           cylz("buffer_stem", 4.45, 4.68, .09, STL_D, x=1.0, y=1.52, mirror="x"), cylz("buffer", 4.66, 4.76, .22, STL, x=1.0, y=1.52, round=.45, mirror="x"),
           *[cylz(f"bolt{i}", 4.48, 4.53, .045, BRASS, x=x, y=y, round=.5) for i, (x, y) in enumerate((x, y) for x in (-1.3, -.68, .68, 1.3) for y in (1.39, 1.65))]]
    # ---- boiler
    boiler += [cylz("barrel", -1.9, 3.0, .86, GRN, y=BY),
               ringz("belly_seam", -.02, .02, .9, .8, GRN_D, y=BY),
               cylz("smokebox", 2.95, 3.86, .91, BLK, y=BY, round=.05),
               ringz("smokebox_band", 2.9, 3.05, .96, .8, BRASS, y=BY, round=.3),
               ringz("front_ring", 3.8, 3.94, .93, .7, BLK, y=BY, round=.35),
               cylz("door", 3.84, 3.98, .72, "#3d424a", y=BY, round=.25),
               ball("dome_face", [0, BY, 3.95], [1.0, 1.0, .2], "#3d424a"),
               ringz("door_rim", 3.95, 4.01, .66, .6, BLK, y=BY, round=.3),
               bx("strap_a", -.7, .34, BY+.27, BY+.34, 3.97, 4.07, STL_D, round=.4), bx("strap_b", -.7, .34, BY-.34, BY-.27, 3.97, 4.07, STL_D, round=.4),
               grp("handwheel", [ringz("o", -.025, .025, .19, .145, STL, round=.4), box("a", [0, 0, 0], [.34, .045, .04], STL), box("b", [0, 0, 0], [.045, .34, .04], STL),
                                 cylz("h", -.04, .05, .06, BRASS, round=.4)], at=[0, BY, 4.085]),
               cylz("hand_stem", 4.0, 4.1, .04, STL_D, y=BY),
               *[ball(f"rivet{i}", P(.8*cs(30*i+15), BY+.8*sn(30*i+15), 3.935), [.07, .07, .05], STL_D) for i in range(12)],
               *[ringz(f"band{i}", z-.055, z+.055, .895, .8, BRASS, y=BY, round=.3) for i, z in enumerate((-.75, .55, 1.95))],
               bx("saddle", -.6, .6, 1.6, 2.05, 3.05, 3.75, BLK, round=.15),
               bx("support", -.45, .45, 1.75, 1.85, -1.5, 2.7, BLK)]
    # funnel: flared, open, on the smokebox
    boiler += [grp("funnel", [lathe("shell", [0, 0, 0], [[.36, -.6], [.3, -.46], [.27, -.25], [.29, -.02], [.37, .2], [.5, .4], [.56, .52]], BLK),
                              lathe("flare_bore", [0, .28, 0], [[.19, -.3], [.21, -.08], [.3, .08], [.43, .24], [.45, .34]], "#0c0d0f", mode="sub")], at=[0, 3.98, 3.42]),
               tubey("funnel_lip", 4.45, 4.55, .59, .44, BRASS, z=3.42, round=.4)]
    boiler += [cyly("funnel_collar", 3.45, 3.62, .37, BRASS, z=3.42, round=.3)]
    # domes
    for nm, z, r, h, c in (("steam", 1.25, .44, .62, BRASS), ("sand", -.08, .36, .5, GRN)):
        boiler += [cyly(f"{nm}_seat", 3.28, 3.48, r+.09, BRASS if c == GRN else GRN_D, z=z, round=.3),
                   cyly(f"{nm}_drum", 3.4, 3.42+h*.55, r, c, z=z),
                   ball(f"{nm}_cap", [0, 3.42+h*.55, z], [2*r, h, 2*r], c),
                   ball(f"{nm}_knob", [0, 3.42+h*1.07, z], [.16, .16, .16], BRASS)]
    boiler += [cyly("whistle_stem", 3.3, 3.85, .05, BRASS, z=-1.2), cyly("whistle", 3.8, 4.08, .09, BRASS, z=-1.2, round=.3), ball("whistle_top", [0, 4.1, -1.2], [.14, .1, .14], BRASS)]
    # handrails
    for sg in (-1, 1):
        st.append(path(f"rail{sg}", [(sg*.98, 2.92, -1.75), (sg*.98, 2.92, 2.9), (sg*.96, 2.96, 3.5), (sg*.72, 3.24, 3.9), (sg*.3, 3.4, 4.02)], .038, BRASS))
        st += [rod(f"stan{sg}{i}", (sg*.8, 2.85, z), (sg*.99, 2.92, z), .035, BRASS) for i, z in enumerate((-1.2, .0, 1.2, 2.4, 3.4))]
    # lamp on top of the front
    st += [bx("lamp_foot", -.14, .14, 3.36, 3.56, 3.8, 4.0, BLK), bx("lamp_box", -.27, .27, 3.5, 3.98, 3.82, 4.2, CRED, round=.18),
           bx("lamp_roof", -.32, .32, 3.95, 4.05, 3.78, 4.25, BLK, round=.4), cyly("lamp_vent", 4.0, 4.14, .09, BLK, z=4.0, round=.3),
           ringz("lamp_rim", 4.17, 4.26, .2, .15, BRASS, y=3.73, round=.4)]
    # cylinders, rods, crosshead
    rods = []
    for sg in (-1, 1):
        x = sg*1.14
        st += [cylz(f"cyl{sg}", 2.0, 3.05, .33, BLK, x=sg*1.02, y=1.5, round=.12),
               ringz(f"cyl_band_a{sg}", 2.02, 2.14, .36, .2, BRASS, x=sg*1.02, y=1.5, round=.3), ringz(f"cyl_band_b{sg}", 2.9, 3.02, .36, .2, BRASS, x=sg*1.02, y=1.5, round=.3),
               bx(f"cyl_mount{sg}", *sorted((sg*.6, sg*.95)), 1.4, 1.95, 2.2, 2.85, BLK),
               cylz(f"piston{sg}", 1.45, 2.05, .065, STL, x=sg*1.2, y=1.36), bx(f"crosshead{sg}", *sorted((sg*1.14, sg*1.27)), 1.26, 1.46, 1.42, 1.72, STL_D, round=.3),
               bx(f"guide{sg}", *sorted((sg*1.14, sg*1.24)), 1.48, 1.55, 1.2, 2.05, STL_D),
               rod(f"main_rod{sg}", (sg*1.27, 1.36, 1.55), (sg*1.27, Yd-crank, zd[0]), .06, STL),
               rod(f"coupling{sg}", (sg*1.23, Yd-crank, zd[0]), (sg*1.23, Yd-crank, zd[1]), .065, STL),
               *[cylx(f"joint{sg}{i}", *sorted((sg*1.18, sg*1.33)), .1, STL_D, y=Yd-crank, z=z, round=.3) for i, z in enumerate(zd)],
               cylx(f"gudgeon{sg}", *sorted((sg*1.14, sg*1.32)), .08, STL, y=1.36, z=1.55, round=.3)]
        # splashers over the drivers
        for i, z in enumerate(zd):
            st.append(grp(f"splash{sg}{i}", [tubex("arc", -.14, .14, Rd+.22, Rd+.13, CRED, round=.2), bx("top", -.3, .3, 2.0-Yd, 2, -2, 2, CRED, mode="intersect")], at=P(sg*1.03, Yd, z)))
    # cowcatcher
    st += [path("cow_rail", [(-1.32, .24, 4.42), (-.7, .2, 4.75), (0, .2, 5.08), (.7, .2, 4.75), (1.32, .24, 4.42)], .085, CRED)]
    st += [rod(f"cow{i}", (i*.2, 1.34, 4.42), (i*.262, .2, 5.06-abs(i*.262)*.49), .055, CRED) for i in range(-5, 6)]
    st += [rod("cow_back", (-1.3, .24, 4.4), (-1.3, 1.34, 4.34), .06, CRED, mirror="x") if False else rod(f"cow_side{s}", (s*1.32, .24, 4.42), (s*1.32, 1.34, 4.36), .065, CRED) for s in (-1, 1)]
    # ---- cab
    zb, zc = -3.95, -1.78
    top = lambda nm, r, c: cylz(nm, -6, 1, r, c, y=1.83)
    shell = [bx("walls", -1.36, 1.36, 1.95, 4.5, zb, zc, CRED, round=.02), top("arch", 2.62, CRED) | {"mode": "intersect"},
             bx("hollow", -1.25, 1.25, 2.1, 5, zb+.11, zc-.11, CRED_D, mode="sub"),
             bx("back_open", -.95, .95, 2.95, 4.05, zb-.3, zb+.3, CRED_D, mode="sub", round=.1),
             bx("boiler_hole", -.87, .87, 1.9, BY, zc-.3, zc+.3, CRED_D, mode="sub"), cylz("boiler_hole2", zc-.3, zc+.3, .86, CRED_D, y=BY, mode="sub"),
             grp("portholes", [cylz("p", zc-.3, zc+.3, .2, CRED_D, x=1.0, y=3.5)], mirror="x", mode="sub"),
             grp("side_windows", [box("w", P(1.3, 3.3, z), [.6, .62, .68], CRED_D, round=.0) for z in (-2.3,)] +
                                  [cylx("wt", 1.0, 1.6, .34, CRED_D, y=3.6, z=-2.3)], mirror="x", mode="sub"),
             bx("door_way", 1.0, 1.6, 2.1, 3.82, -3.72, -2.96, CRED_D, mode="sub"),
             bx("left_window", -1.6, -1.0, 3.0, 3.75, -3.62, -3.02, CRED_D, mode="sub", round=.15)]
    st += [grp("cab", shell),
           bx("cab_floor", -1.4, 1.4, 1.82, 2.12, zb-.05, zc+.03, BLK, round=.1),
           bx("waist", 1.34, 1.385, 2.72, 2.8, zb, -3.78, BRASS, mirror="x"), bx("waist_b", 1.34, 1.385, 2.72, 2.8, -2.9, zc, BRASS, mirror="x"),
           bx("waist_front", .9, 1.36, 2.72, 2.8, zc-.02, zc+.025, BRASS, mirror="x"),
           *[tubex(f"win_rim{s}", *sorted((s*1.33, s*1.395)), .4, .33, BRASS, y=3.6, z=-2.3, round=.3) for s in ()],
           bx("sill", 1.3, 1.42, 2.94, 3.01, -2.7, -1.9, BRASS, mirror="x"),
           bx("mullion", 1.27, 1.33, 2.98, 3.96, -2.325, -2.275, BRASS, mirror="x"),
           ringz("port_a", zc-.015, zc+.05, .26, .19, BRASS, x=1.0, y=3.5, round=.3), ringz("port_b", zc-.015, zc+.05, .26, .19, BRASS, x=-1.0, y=3.5, round=.3),
           grp("roof", [top("outer", 2.74, BLK), top("inner", 2.61, BLK) | {"mode": "sub"}, bx("clip", -1.56, 1.56, 3.6, 5, zb-.35, zc+.32, BLK, mode="intersect")]),
           grp("roof_ribs", [top("outer", 2.775, STL_D), top("inner", 2.70, STL_D) | {"mode": "sub"},
                             grp("strips", [bx("a", -1.58, 1.58, 3.6, 5, zb-.3, zb-.2, STL_D), bx("b", -1.58, 1.58, 3.6, 5, -2.9, -2.8, STL_D), bx("c", -1.58, 1.58, 3.6, 5, zc+.17, zc+.27, STL_D)], mode="intersect")]),
           bx("roof_hatch", -.45, .45, 4.52, 4.64, -3.3, -2.5, STL_D, round=.3),
           bx("ladder_step", 1.05, 1.42, 1.2, 1.3, -3.7, -3.0, BLK, mirror="x", round=.3), bx("ladder_step_lo", 1.05, 1.42, .7, .8, -3.7, -3.0, BLK, mirror="x", round=.3),
           bx("ladder_hanger", 1.1, 1.18, .72, 1.9, -3.66, -3.58, BLK, mirror="x"), bx("ladder_hanger2", 1.1, 1.18, .72, 1.9, -3.12, -3.04, BLK, mirror="x"),
           bx("step_tie", .7, 1.18, 1.6, 1.7, -3.66, -3.58, BLK, mirror="x"),
           rod("grab_a", (1.42, 2.3, -3.82), (1.42, 3.6, -3.82), .032, BRASS, mirror="x"), rod("grab_b", (1.42, 2.3, -2.86), (1.42, 3.6, -2.86), .032, BRASS, mirror="x")]
    for sg in (-1, 1):
        st += [cylx(f"grab_end{sg}{i}", *sorted((sg*1.34, sg*1.44)), .03, BRASS, y=y, z=z) for i, (y, z) in enumerate((y, z) for y in (2.35, 3.55) for z in (-3.82, -2.86))]
    # coal bunker behind
    st += [grp("bunker", [bx("o", -1.34, 1.34, 1.75, 3.0, -4.85, zb+.03, GRN_D, round=.08), bx("i", -1.22, 1.22, 2.1, 3.4, -4.73, zb-.09, BLK, mode="sub")]),
           bx("bunker_rim", -1.39, 1.39, 2.96, 3.07, -4.9, -4.74, BRASS, round=.3), bx("bunker_rim_side", 1.21, 1.39, 2.96, 3.07, -4.8, zb, BRASS, mirror="x", round=.3),
           bx("bunker_panel", 1.33, 1.37, 2.0, 2.75, -4.68, -4.12, CRED, mirror="x", round=.3),
           bx("rear_beam", -1.4, 1.4, 1.3, 1.78, -4.95, -4.68, CRED, round=.1),
           cylz("rear_buffer_stem", -5.06, -4.9, .09, STL_D, x=1.0, y=1.52, mirror="x"), cylz("rear_buffer", -5.12, -5.03, .22, STL, x=1.0, y=1.52, round=.45, mirror="x"),
           bx("coupler", -.12, .12, 1.4, 1.62, -5.1, -4.9, BLK, round=.3),
           cylz("tail_lamp", -4.93, -4.82, .11, "#e3402f", x=1.12, y=2.2, round=.4, mirror="x")]
    coal = [bx("bed", -1.24, 1.24, 2.08, 2.78, -4.75, zb-.07, "#1a1b1f", round=.1)]
    for i in range(22):
        a = (i*137.5) % 360; q = (i*.618) % 1
        coal.append(box(f"lump{i}", P(-.95+1.9*((i*.618) % 1), 2.8+.12*math.sin(i*2.3)+.05, -4.55+.45*((i*.415) % 1)), [r4(.27+.1*q), r4(.22+.08*((i*.37) % 1)), .25], "#24262b" if i % 3 else "#34373e", rotate=[r4(a % 50-25), r4(a), r4(a % 40-20)], round=.18))
    bell = [lathe("bell", [0, 3.67, 2.45], [[.24, -.2], [.19, -.15], [.15, -.02], [.13, .1], [.07, .18], [0, .2]], BRASS), ball("clapper", [0, 3.47, 2.45], [.1, .1, .1], BRASS),
            cyly("crown", 3.84, 3.96, .04, BRASS, z=2.45), cylx("bell_bar", -.34, .34, .035, BRASS, y=3.94, z=2.45),
            bx("yoke", .28, .36, 3.3, 4.0, 2.4, 2.5, BRASS, mirror="x", round=.3), bx("yoke_base", -.38, .38, 3.34, 3.44, 2.36, 2.54, BRASS, round=.3)]
    G = "#9fc3da"
    glass = [cylz("port", zc-.075, zc-.035, .215, G, x=1.0, y=3.5, mirror="x"),
             bx("side", 1.262, 1.3, 2.99, 3.96, -2.66, -1.94, G, mirror="x"),
             bx("left", -1.3, -1.262, 2.98, 3.77, -3.64, -3.0, G),
             cylz("lamp_glass", 4.17, 4.235, .16, "#ffeaa0", y=3.73, round=.3)]
    door = [grp("leaf", [bx("slab", 1.29, 1.375, 2.11, 3.81, -3.715, -2.965, CRED, round=.03),
                         bx("win", 1.0, 1.6, 3.02, 3.6, -3.56, -3.12, CRED_D, mode="sub", round=.2),
                         bx("panel", 1.36, 1.5, 2.28, 2.68, -3.57, -3.11, CRED_D, mode="seam", blend=.03)]),
            bx("frame_t", 1.36, 1.39, 3.6, 3.66, -3.6, -3.08, BRASS, round=.3), bx("frame_b", 1.36, 1.39, 2.96, 3.02, -3.6, -3.08, BRASS, round=.3),
            bx("frame_l", 1.36, 1.39, 2.96, 3.66, -3.6, -3.54, BRASS, round=.3), bx("frame_r", 1.36, 1.39, 2.96, 3.66, -3.14, -3.08, BRASS, round=.3),
            ball("knob", [1.41, 2.82, -3.06], [.11, .11, .11], BRASS),
            cyly("hinge_a", 2.3, 2.52, .04, BLK, x=1.375, z=-3.71), cyly("hinge_b", 3.4, 3.62, .04, BLK, x=1.375, z=-3.71)]
    door_glass = [bx("pane", 1.31, 1.34, 3.0, 3.62, -3.57, -3.11, G)]
    wheels = [("wheel_1", 1, zf, Rf, 8, 0), ("wheel_2", -1, zf, Rf, 8, 0), ("wheel_3", 1, zd[0], Rd, 12, crank), ("wheel_4", -1, zd[0], Rd, 12, crank),
              ("wheel_5", 1, zd[1], Rd, 12, crank), ("wheel_6", -1, zd[1], Rd, 12, crank)]
    wl = [L(f"Steel_{n}", [loco_wheel(n, sg, z, R, sp, cr)], .35, .35) for n, sg, z, R, sp, cr in wheels]
    parts = {n: {"layers": [f"Steel_{n}"], "joint": "spin", "pivot": P(sg*1.02, R+.075, z), "axis": [1, 0, 0]} for n, sg, z, R, sp, cr in wheels}
    parts["door"] = {"layers": ["Steel_door", "Clear_glass_door"], "joint": "hinge", "pivot": [1.375, 2.96, -3.715], "axis": [0, 1, 0]}
    paint = M("steel", "painted", hollow=True)
    tg = tags("train", ["locomotive", "railway engine", "choo choo"], "ground",
              {"Steel": paint, "Cast_iron_boiler": M("cast_iron", "painted"), "Clear_glass": M("clear_glass"), "Brass_bell": M("brass"), "Coal": M("coal"),
               "Steel_door": paint, "Clear_glass_door": M("clear_glass"), **{f"Steel_wheel_{i}": M("steel") for i in range(1, 7)}}, setting=["street"], parts=parts)
    layers = [L("Steel", st, .35, .25), L("Cast_iron_boiler", boiler, .3, .25), L("Brass_bell", bell, .3, .8), L("Coal", coal, .7), L("Clear_glass", glass, .08, .1),
              L("Steel_door", door, .35, .25), L("Clear_glass_door", door_glass, .08, .1), *wl]
    about = "Mass: a long boiler with smokebox and flared open funnel over a red frame, a cab with an arched roof and a coal bunker. Cut: cab hollow with windows and doorway, funnel bore, splasher arcs. Added: brass bands and domes, bell in its yoke, handrails, lamp, pistons, coupling and main rods on crank pins, spoked flanged wheels, V cowcatcher, buffers, steps."
    return about, tg, layers


def write(t, c):
    about, tg, layers = FUN[t][c]()
    d = ROOT / DIRS[t] / "candidates"; d.mkdir(exist_ok=True)
    (d / f"{c}.json").write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, indent=1), encoding="utf-8")
    def count(x): return sum(count(q["children"]) if "children" in q else 1 for q in x)
    print(t, c, "shapes", sum(count(l["shapes"]) for l in layers))

if __name__ == "__main__":
    for a in sys.argv[1:]:
        t, _, c = a.partition(":")
        for q in ([c] if c else FUN[t]): write(t, q)
