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


# ====================================================================== HELICOPTER
BLUE_H, WHITE_H, DARK_H, GREY_H = "#2b7fd4", "#f0f3f4", "#2f353c", "#aab3bc"
EGG, EC = (1.9, 1.78, 2.5), (0, 1.56, 1.3)
def egg(n, c, i=0): return ball(n, list(EC), [r4(d-2*i) for d in EGG], c)
def shell(n, c, out, inn): return [egg(n+"o", c, out), egg(n+"i", c, inn) | {"mode": "sub"}]
def slab(n, x0, x1, y0, y1, z0, z1, c): return bx(n, x0, x1, y0, y1, z0, z1, c, mode="intersect")

@design("helicopter", "c02")
def helicopter():
    G = "#9fc9e4"
    door_o = lambda g, c, mode="intersect": xbox("door_o", .3, 1.4, .78-g, 2.13+g, .66-g, 1.66+g, c, .3, mode=mode)
    al, glass = [], []
    # tub under the bubble
    al += [grp("tub", [*shell("s", BLUE_H, -.012, .07), slab("cut", -1.5, 1.5, 0, 1.13, .3, 3, BLUE_H), door_o(.006, BLUE_H, "sub")]),
           grp("floor", [egg("e", DARK_H, .02), slab("s", -1, 1, .84, .93, .5, 3, DARK_H)]),
           grp("belt", [*shell("s", WHITE_H, -.03, .05), slab("cut", -1.5, 1.5, 1.08, 1.17, .35, 3, WHITE_H), door_o(.006, WHITE_H, "sub")]),
           grp("chin", [*shell("s", WHITE_H, -.02, .03), slab("cut", -1.5, 1.5, .5, .87, .5, 3, WHITE_H), door_o(.006, WHITE_H, "sub")])]
    # frames of the bubble
    al += [grp("spine", [*shell("s", WHITE_H, -.025, .05), slab("cut", -.035, .035, 1.13, 3, .45, 3, WHITE_H)]),
           grp("rear_hoop", [*shell("s", WHITE_H, -.035, .08), slab("cut", -1.5, 1.5, .85, 3, .46, .62, WHITE_H), door_o(.006, WHITE_H, "sub")]),
           grp("brow", [*shell("s", WHITE_H, -.022, .05), slab("cut", -1.5, 1.5, 2.1, 2.19, .6, 3, WHITE_H), door_o(.006, WHITE_H, "sub")]),
           grp("jambs", [*shell("s", WHITE_H, -.022, .05), door_o(.07, WHITE_H), door_o(.006, WHITE_H, "sub"), slab("cut", 0, 1.5, 1.13, 3, 0, 3, WHITE_H)]),
           grp("jambs_left", [*shell("s", WHITE_H, -.022, .05), grp("o", [xbox("a", -1.4, -.3, .71, 2.2, .59, 1.73, WHITE_H, .3), xbox("b", -1.4, -.3, .78, 2.13, .66, 1.66, WHITE_H, .3, mode="sub")], mode="intersect")])]
    glass += [grp("bubble", [*shell("s", G, 0, .03), slab("cut", -1.5, 1.5, 1.12, 3, .5, 3, G), door_o(.006, G, "sub")])]
    door = [grp("frame", [*shell("s", WHITE_H, -.03, .045), door_o(0, WHITE_H), xbox("win", .3, 1.4, .87, 2.04, .75, 1.57, WHITE_H, .3, mode="sub")]),
            grp("panel", [*shell("s", BLUE_H, -.026, .035), door_o(-.04, BLUE_H), slab("cut", 0, 1.5, 0, 1.13, 0, 3, BLUE_H)]),
            grp("handle", [bx("h", .9, 1.0, 1.0, 1.06, .82, 1.0, DARK_H, round=.5)], at=[-.02, 0, 0])]
    door_glass = [grp("pane", [*shell("s", G, -.005, .02), door_o(-.06, G), slab("cut", 0, 1.5, 1.1, 3, 0, 3, G)])]
    # seats, console, stick
    for sg in (-1, 1):
        x = sg*.37
        al += [bx(f"seat_box{sg}", x-.2, x+.2, .9, 1.14, .82, 1.28, DARK_H, round=.15), bx(f"seat{sg}", x-.24, x+.24, 1.12, 1.26, .8, 1.34, "#c9752f", round=.4),
               box(f"back{sg}", P(x, 1.57, .77), [.48, .7, .14], "#c9752f", rotate=[-8, 0, 0], round=.55),
               box(f"head{sg}", P(x, 2.0, .72), [.3, .22, .12], "#c9752f", rotate=[-8, 0, 0], round=.6),
               path(f"stick{sg}", [(x, .9, 1.55), (x, 1.15, 1.6), (x, 1.36, 1.52)], .028, DARK_H), ball(f"grip{sg}", [x, 1.39, 1.5], [.08, .1, .08], DARK_H)]
    al += [bx("pedestal", -.1, .1, .9, 1.35, 1.75, 2.0, DARK_H, round=.3), box("console", P(0, 1.4, 1.95), [.8, .3, .14], DARK_H, rotate=[-20, 0, 0], round=.3),
           *[cylz(f"dial{i}", 1.86, 1.92, .07, WHITE_H, x=x, y=1.44) for i, x in enumerate((-.24, 0, .24))]]
    # rear pod, engine, exhaust
    al += [grp("pod", [ball("p", [0, 1.55, .12], [1.62, 1.55, 1.9], BLUE_H), ball("p2", [0, 1.75, -.55], [1.0, .95, 1.5], BLUE_H, blend=.2),
                       slab("front", -2, 2, 0, 3, -3, .52, BLUE_H),
                       bx("stripe_line", -1, 1, 1.5, 1.515, -1.6, .45, WHITE_H, mode="seam", blend=.02),
                       xbox("hatch", -1.2, 1.2, 1.0, 1.42, -.45, .25, "#1d5d9e", .3, mode="seam", blend=.02)]),
           grp("pod_stripe", [ball("o", [0, 1.55, .12], [1.65, 1.58, 1.93], WHITE_H), ball("i", [0, 1.55, .12], [1.56, 1.49, 1.84], WHITE_H, mode="sub"),
                              slab("b", -2, 2, 1.3, 1.42, -.7, .5, WHITE_H)]),
           bx("deck", -.46, .46, 2.06, 2.42, -.75, .46, WHITE_H, round=.45),
           bx("cowl_top", -.3, .3, 2.36, 2.56, -.35, .35, WHITE_H, round=.5),
           *[bx(f"louvre{i}", .42, .6, 2.14, 2.34, z, z+.05, DARK_H, mode="sub") for i, z in enumerate((-.62, -.5, -.38, -.26))],
           *[bx(f"louvre_l{i}", -.6, -.42, 2.14, 2.34, z, z+.05, DARK_H, mode="sub") for i, z in enumerate((-.62, -.5, -.38, -.26))],
           tubex("tank", -.02, .02, .01, .0, GREY_H) if False else cylz("turbine", -1.12, -.6, .24, GREY_H, y=2.23, round=.2),
           ringz("turbine_band", -1.0, -.92, .265, .2, DARK_H, y=2.23),
           path("exhaust", [(.14, 2.23, -1.05), (.3, 2.27, -1.28), (.34, 2.32, -1.42)], .085, DARK_H),
           path("exhaust_l", [(-.14, 2.23, -1.05), (-.3, 2.27, -1.28), (-.34, 2.32, -1.42)], .085, DARK_H)]
    # mast and swashplate
    al += [cyly("mast_base", 2.44, 2.68, .14, DARK_H, z=.0, round=.2), cyly("mast", 2.5, 3.08, .075, GREY_H), cyly("swash", 2.72, 2.8, .2, GREY_H, round=.3), cyly("swash2", 2.79, 2.85, .15, DARK_H, round=.3),
           rod("link_a", (.17, 2.82, 0), (.07, 3.07, .14), .022, GREY_H), rod("link_b", (-.17, 2.82, 0), (-.07, 3.07, -.14), .022, GREY_H),
           rod("strut_a", (.3, 2.45, -.25), (.04, 2.72, 0), .03, DARK_H), rod("strut_b", (-.3, 2.45, -.25), (-.04, 2.72, 0), .03, DARK_H),
           rod("strut_c", (0, 2.45, .42), (0, 2.72, .03), .03, DARK_H),
           ball("beacon", [0, 2.6, -.62], [.14, .16, .14], "#e2362c"), rod("beacon_stem", (0, 2.3, -.62), (0, 2.57, -.62), .025, DARK_H)]
    # tail boom, fins
    boom = [lathe("boom", [0, 1.85, -3.1], [[.0, -2.12], [.09, -2.07], [.12, -1.8], [.19, -.4], [.29, 1.2], [.38, 2.3]], BLUE_H, rotate=[90, 0, 0])]
    al += boom + [ringz(f"joint{i}", z-.025, z+.025, r+.015, r-.05, WHITE_H, y=1.85, round=.3) for i, (z, r) in enumerate(((-2.0, .31), (-3.3, .21), (-4.5, .142)))]
    al += [path("shaft_cover", [(0, 2.23, -1.0), (0, 2.14, -2.0), (0, 2.02, -3.5), (0, 1.96, -4.85)], .05, GREY_H),
           box("fin", P(0, 2.3, -5.06), [.08, 1.15, .42], BLUE_H, rotate=[-28, 0, 0], round=.3),
           box("fin_tip", P(0, 2.84, -5.33), [.095, .22, .4], WHITE_H, rotate=[-28, 0, 0], round=.3),
           box("ventral", P(0, 1.6, -4.98), [.07, .55, .26], BLUE_H, rotate=[35, 0, 0], round=.3),
           path("tail_skid", [(0, 1.45, -5.02), (0, 1.24, -5.3)], .03, DARK_H),
           bx("stabiliser", -.95, .95, 1.82, 1.89, -3.85, -3.52, WHITE_H, round=.4),
           bx("end_plate", .9, .98, 1.66, 2.12, -3.95, -3.48, BLUE_H, round=.4, mirror="x"),
           cylx("gearbox", -.02, .17, .11, DARK_H, y=2.25, z=-5.0, round=.3)]
    skids = []
    for sg in (-1, 1):
        x = sg*1.05
        skids.append(path(f"skid{sg}", [(x, .072, -1.05), (x, .072, 1.75), (x, .14, 2.05), (x, .3, 2.25)], .07, GREY_H))
        skids.append(ball(f"skid_end{sg}", [x, .072, -1.07], [.17, .15, .12], DARK_H))
    for i, z in enumerate((1.45, -.18)):
        skids.append(path(f"cross{i}", [(-1.05, .08, z), (-.82, .48, z), (-.55, .74, z), (-.2, .82, z), (.2, .82, z), (.55, .74, z), (.82, .48, z), (1.05, .08, z)], .055, GREY_H))
    skids += [bx("mount", -.3, .3, .76, .9, -.26, -.1, DARK_H), bx("mount_f", -.22, .22, .72, .84, 1.37, 1.53, DARK_H)]
    Y = 3.12
    rotor = [cyly("hub", 3.02, 3.22, .13, DARK_H, round=.25), ball("cap", [0, 3.23, 0], [.2, .14, .2], GREY_H), bx("yoke", -.1, .1, Y-.06, Y+.05, -.55, .55, GREY_H, round=.3),
             cylx("flybar", -.95, .95, .024, GREY_H, y=3.05), cylx("fly_weight", .82, 1.0, .06, DARK_H, y=3.05, round=.4, mirror="x")]
    for sg in (-1, 1):
        a, b = sorted((sg*.5, sg*4.45)); c, d = sorted((sg*4.45, sg*4.8)); e, f = sorted((sg*.35, sg*.75))
        rotor += [bx(f"blade{sg}", -.15, .15, Y-.045, Y+.035, a, b, DARK_H, round=.5), bx(f"tip{sg}", -.152, .152, Y-.047, Y+.037, c, d, "#f4c025", round=.5),
                  cylz(f"grip{sg}", e, f, .075, DARK_H, y=Y, round=.3)]
    tail = [cylx("hub", .14, .31, .075, DARK_H, y=2.25, z=-5.0, round=.3), ball("cap", [.31, 2.25, -5.0], [.08, .11, .11], GREY_H)]
    for i, sg in enumerate((-1, 1)):
        a, b = sorted((2.25+sg*.05, 2.25+sg*.52)); c, d = sorted((2.25+sg*.5, 2.25+sg*.66))
        tail += [bx(f"blade{i}", .215, .27, a, b, -5.075, -4.925, DARK_H, round=.5), bx(f"tip{i}", .213, .272, c, d, -5.077, -4.923, "#f4c025", round=.5)]
    paint = M("aluminium", "painted", hollow=True)
    parts = {"main_rotor": {"layers": ["Steel_rotor"], "joint": "spin", "pivot": [0, Y, 0], "axis": [0, 1, 0]},
             "tail_rotor": {"layers": ["Steel_tail_rotor"], "joint": "spin", "pivot": [.24, 2.25, -5.0], "axis": [1, 0, 0]},
             "door": {"layers": ["Aluminium_door", "Clear_glass_door"], "joint": "hinge", "pivot": [.86, 1.45, 1.66], "axis": [0, 1, 0]}}
    tg = tags("helicopter", ["chopper", "whirlybird"], "ground", {"Aluminium": paint, "Clear_glass": M("clear_glass"), "Steel_skids": M("steel"), "Steel_rotor": M("steel"),
              "Steel_tail_rotor": M("steel"), "Aluminium_door": paint, "Clear_glass_door": M("clear_glass")}, setting=["street"], parts=parts)
    layers = [L("Aluminium", al, .35, .3), L("Clear_glass", glass, .08, .1), L("Aluminium_door", door, .35, .3), L("Clear_glass_door", door_glass, .08, .1),
              L("Steel_skids", skids, .35, .5), L("Steel_rotor", rotor, .4, .4), L("Steel_tail_rotor", tail, .4, .4)]
    about = "Mass: a glass bubble over a round tub, a rear pod with the engine on top, a slim tapered tail boom. Cut: hollow cockpit, door opening, engine louvres. Added: bubble frames, seats, sticks and console, turbine and exhausts, mast with swashplate and links, two-blade rotor with flybar, fins, stabiliser, tail rotor, tube skids on arched struts."
    return about, tg, layers


def arc3(n, f, t0, t1, k, r, c):
    pts = [f(t0+(t1-t0)*i/k) for i in range(k+1)]
    return path(n, pts, r, c)

# ====================================================================== PAINT CAN
TIN, TIN_L, TIN_D, TIN_IN = "#c9d0d6", "#eef2f5", "#868f98", "#a9b2ba"
@design("paint_can", "c02")
def paint_can():
    R, H = .082, .188
    can = [cyly("wall", .004, H-.004, R, TIN, round=.03),
           cyly("inside", .009, H+.1, R-.0055, TIN_IN, mode="sub"),
           tubey("foot_rim", 0, .012, R+.0035, R-.004, TIN_L, round=.6),
           tubey("top_roll", H-.01, H+.002, R+.0035, R-.007, TIN_L, round=.6),
           # the lid's seat: a ledge with a channel and an inner lip
           tubey("ledge", H-.019, H-.008, R-.004, R-.019, TIN, round=.2),
           tubey("lip", H-.014, H-.002, R-.0155, R-.0195, TIN_L, round=.5),
           tubey("bead_lo", .028, .034, R+.0016, R-.003, TIN, round=.9), tubey("bead_lo2", .038, .044, R+.0016, R-.003, TIN, round=.9),
           bx("body_seam", -.0042, .0042, .012, H-.012, -R-.0018, -R+.004, TIN_L, round=.2),
           bx("seam_line", .0058, .0076, .012, H-.012, -.1, -R+.0022, TIN_D, mode="sub")]
    for sg in (-1, 1):
        can += [cylx(f"ear{sg}", *sorted((sg*(R-.001), sg*(R+.0065))), .0135, TIN_L, y=.148, round=.3),
                cylx(f"rivet{sg}", *sorted((sg*(R+.005), sg*(R+.012))), .0055, TIN_D, y=.148, round=.5)]
    rb, phi = R+.0125, 70
    pt = lambda t: (rb*cs(t), .148-rb*sn(t)*cs(phi), rb*sn(t)*sn(phi))
    can += [arc3("bail", pt, 0, 180, 24, .0028, TIN_D),
            path("grip", [pt(t) for t in (72, 81, 90, 99, 108)], .0075, "#8a5a32") ]
    # a paper label with a blob of the colour on it
    lab = [tubey("band", .055, .128, R+.0014, R-.002, "#2f7fd4", round=.1),
           tubey("edge_lo", .055, .062, R+.0018, R-.002, "#f4f2ea", round=.2), tubey("edge_hi", .121, .128, R+.0018, R-.002, "#f4f2ea", round=.2),
           bx("gap", -.011, .011, .04, .15, -R-.02, -R+.02, TIN, mode="sub")]
    lab += [grp("drop", [grp("form", [cylz("round", R-.012, R+.02, .019, "#f4f2ea", y=.085), box("tip", [0, .0984, R+.004], [.019, .019, .032], "#f4f2ea", rotate=[0, 0, 45])]),
                         grp("skin", [cyly("o", 0, .2, R+.0029, "#f4f2ea"), cyly("i", -.1, .3, R, "#f4f2ea", mode="sub")], mode="intersect")])]
    # the lid, standing on its edge and leaning on the can
    r = R-.008
    lid_k = [cyly("disc", -.0028, .0028, r, TIN, round=.2),
             tubey("flange", -.011, .001, r, r-.006, TIN_L, round=.3),
             tubey("rim", .0005, .006, r+.002, r-.009, TIN_L, round=.6),
             cyly("panel", 0, .0058, r-.022, TIN, round=.6),
             tubey("panel_ring", .002, .0075, r-.034, r-.043, TIN_L, round=.8),
             cyly("centre", .002, .0072, .011, TIN, round=.6)]
    a = 70
    foot = R+.0035+r*cs(a)+.0065
    lid = grp("lid", lid_k, at=P(foot-r*cs(a)+.0, r*sn(a)+.0055*cs(a)-.0014, .0), rotate=[0, 0, -a])
    lid = grp("lid_turn", [lid], rotate=[0, 38, 0])
    about = "Mass: a hollow tin with rolled rims. Cut: the open inside, the body seam. Added: lid seat with its channel and inner lip, pressed beads, two ears with rivets, a wire bail hanging to the front with a wood grip, a paper label with a splash of the colour, and the pressed lid leaning against the side."
    tg = tags("paint_can", ["paint", "paint tin", "tin of paint"], "ground", {"Steel": M("steel"), "Steel_lid": M("steel"), "Paper_label": M("paper")},
              setting=["workshop"], parts={"lid": {"layers": ["Steel_lid"], "joint": "loose"}}, sockets={"paint": {"for": "dye", "at": [0, .155, 0], "size": .14}})
    return about, tg, [L("Steel", can, .3, .6), L("Paper_label", lab, .7), L("Steel_lid", [lid], .3, .6)]

# ====================================================================== PIANO
WD, WD_L, WD_D = "#7a3a22", "#8f4a2c", "#4e2314"
@design("piano", "c02")
def piano():
    lum, lid, klid, white, black, brass = [], [], [], [], [], []
    # case: two cheeks, back, shelves
    lum += [bx("side", .682, .735, .06, 1.19, -.31, -.01, WD, round=.08, mirror="x"),
            bx("back", -.7, .7, .08, 1.19, -.31, -.275, WD_D),
            bx("top_rail", -.7, .7, 1.145, 1.19, -.29, -.045, WD_D),
            bx("plinth", -.7, .7, .06, .17, -.29, -.015, WD, round=.08),
            bx("plinth_lip", -.688, .688, .168, .188, -.05, -.005, WD_L, round=.4),
            # upper front panel with three raised fields
            bx("upper", -.69, .69, .8, 1.15, -.08, -.045, WD),
            bx("upper_cornice", -.69, .69, 1.125, 1.16, -.06, -.02, WD_L, round=.4),
            *[bx(f"frame_u{i}", x-w/2, x+w/2, .93, 1.105, -.05, -.03, WD_L, round=.15) for i, (x, w) in enumerate(((-.465, .34), (0, .5), (.465, .34)))],
            *[bx(f"field_u{i}", x-w/2+.022, x+w/2-.022, .952, 1.083, -.04, -.01, WD_D, mode="sub", round=.1) for i, (x, w) in enumerate(((-.465, .34), (0, .5), (.465, .34)))],
            *[bx(f"inlay{i}", x-w/2+.05, x+w/2-.05, .975, 1.06, -.05, -.031, WD, round=.3) for i, (x, w) in enumerate(((-.465, .34), (0, .5), (.465, .34)))],
            # music desk
            bx("desk_ledge", -.34, .34, .883, .903, -.05, .012, WD_L, round=.3), bx("desk_lip", -.34, .34, .9, .92, -.002, .014, WD_L, round=.4),
            # lower front panel
            bx("lower", -.69, .69, .17, .66, -.085, -.05, WD),
            *[bx(f"frame_l{i}", x-.29, x+.29, .24, .59, -.055, -.033, WD_L, round=.1) for i, x in enumerate((-.34, .34))],
            *[bx(f"field_l{i}", x-.262, x+.262, .268, .562, -.042, -.012, WD_D, mode="sub", round=.05) for i, x in enumerate((-.34, .34))],
            *[bx(f"raised{i}", x-.215, x+.215, .315, .515, -.052, -.037, WD, round=.35) for i, x in enumerate((-.34, .34))]]
    lum += [bx(f"post{i}", x-.035, x+.035, .1, 1.17, -.325, -.3, WD, round=.15) for i, x in enumerate((-.62, -.21, .21, .62))]
    lum += [bx(f"beam{i}", -.7, .7, y-.035, y+.035, -.32, -.3, WD, round=.15) for i, y in enumerate((.2, 1.1))]
    lum += [bx("hand_grip", .3, .5, .72, .76, -.35, -.3, WD_D, round=.4, mirror="x")]
    # keyboard: bed, cheek blocks, key slip
    lum += [bx("key_bed", -.735, .735, .64, .708, -.07, .315, WD, round=.08),
            bx("bed_lip", -.62, .62, .622, .65, .27, .3, WD_D, round=.4),
            bx("key_slip", -.66, .66, .69, .732, .303, .338, WD_L, round=.35),
            bx("cheek", .645, .735, .7, .79, -.06, .34, WD, round=.18, mirror="x"),
            cylx("cheek_roll", .645, .735, .028, WD_L, y=.775, z=.305, round=.25, mirror="x"),
            bx("name_rail", -.66, .66, .708, .76, -.05, .118, WD_D, round=.1),
            bx("felt", -.645, .645, .752, .766, .098, .128, "#a4262c", round=.3)]
    # legs on toe blocks, casters
    for sg in (-1, 1):
        x = sg*.69
        lum += [lathe(f"leg{sg}", [x, .385, .255], [[.035, -.27], [.044, -.23], [.026, -.19], [.03, -.08], [.042, .08], [.048, .16], [.03, .2], [.042, .235], [.04, .27]], WD_L),
                bx(f"leg_top{sg}", x-.042, x+.042, .59, .66, .21, .3, WD, round=.15), bx(f"leg_foot{sg}", x-.04, x+.04, .09, .14, .213, .297, WD, round=.2),
                bx(f"toe{sg}", x-.046, x+.046, .04, .11, -.29, .34, WD, round=.3),
                cylx(f"roller_f{sg}", x-.022, x+.022, .028, WD_D, y=.028, z=.28, round=.3), cylx(f"roller_b{sg}", x-.022, x+.022, .028, WD_D, y=.028, z=-.23, round=.3)]
    # keys: 36 white, black in twos and threes
    n, p = 36, .0358
    x0 = -p*(n-1)/2
    white += [bx("key_base", x0-p/2, -x0+p/2, .708, .72, .12, .292, "#cfcabd"),
              box("white_key", P(0, .7325, .216), [p-.0042, .027, .17], "#f6f3e8", round=.12, repeat=lin(n, 1, 1, p, 0, 0))]
    for i in range(n-1):
        if i % 7 in (0, 1, 3, 4, 5):
            x = x0+p*i+p/2
            black.append(bx(f"black{i}", x-.0105, x+.0105, .742, .776, .122, .226, "#17171b", round=.22))
    black += [bx("black_rail", x0-p/2, -x0+p/2, .718, .752, .115, .128, "#17171b")]
    # fall board, folded open, leaning back
    klid += [grp("fall", [bx("board", -.643, .643, 0, .12, -.012, .012, WD, round=.3), bx("lip", -.643, .643, .1, .125, -.012, .03, WD_L, round=.4),
                          bx("line", -.6, .6, .02, .08, .006, .03, WD_D, mode="seam", blend=.006)], at=[0, .758, .085], rotate=[-24, 0, 0])]
    lid += [bx("top", -.75, .75, 1.188, 1.22, -.325, .005, WD, round=.25), bx("top_under", -.73, .73, 1.17, 1.19, -.29, -.02, WD_D, round=.3),
            bx("top_split", -.76, .76, 1.205, 1.24, -.165, -.158, WD_D, mode="seam", blend=.006)]
    # pedals
    lum += [bx("pedal_box", -.17, .17, .075, .165, -.05, -.005, WD_D, round=.2)]
    for i, x in enumerate((-.1, 0, .1)):
        brass += [path(f"pedal{i}", [(x, .12, -.02), (x, .095, .05), (x, .082, .1)], .012, "#e2b350"),
                  bx(f"toe_plate{i}", x-.022, x+.022, .068, .092, .08, .165, "#e2b350", round=.6)]
    brass += [cylz(f"lock", .334, .342, .012, "#e2b350", x=0, y=.71, round=.3)]
    parts = {"key_lid": {"layers": ["Lumber_key_lid"], "joint": "hinge", "pivot": [0, .758, .085], "axis": [1, 0, 0]},
             "top_lid": {"layers": ["Lumber_lid"], "joint": "hinge", "pivot": [0, 1.19, -.31], "axis": [1, 0, 0]}}
    tg = tags("piano", ["upright piano", "keyboard"], "ground", {"Lumber": M("lumber", "lacquered"), "Plastic_keys_white": M("plastic"), "Ebony_keys_black": M("ebony"),
              "Lumber_lid": M("lumber", "lacquered"), "Lumber_key_lid": M("lumber", "lacquered"), "Brass_pedals": M("brass")}, setting=["home", "school", "theatre"], parts=parts)
    about = "Mass: an upright case between two cheeks with a keyboard shelf. Cut: sunk panel fields above and below, lid lines. Added: raised mouldings, music desk, 36 white keys with black keys in twos and threes, key slip, felt strip, cheek rolls, turned legs on toe blocks with rollers, open fall board, overhanging top lid, three brass pedals."
    return about, tg, [L("Lumber", lum, .45), L("Lumber_lid", lid, .45), L("Lumber_key_lid", klid, .45), L("Plastic_keys_white", white, .3), L("Ebony_keys_black", black, .4), L("Brass_pedals", brass, .3, .8)]

# ====================================================================== SHOWER
CER, CER_D, CHR, CHR_L, CHR_D, GLS = "#f2f5f6", "#cdd6da", "#c2cbd2", "#eef3f6", "#6f7a84", "#bfe0ee"
@design("shower", "c02")
def shower():
    tray = [bx("base", -.46, .46, 0, .14, -.46, .46, CER, round=.18),
            bx("well", -.405, .405, .085, .3, -.405, .405, CER, mode="sub", round=.14),
            ball("fall", [0, .087, 0], [.72, .03, .72], CER_D, mode="sub"),
            cyly("drain_seat", .06, .2, .058, CER_D, mode="sub"),
            bx("skirt_line", -.5, .5, .035, .042, -.5, .5, CER_D, mode="seam", blend=.008)]
    # tiled back and left walls
    def tiles(n, x0, x1, z0, z1, face):
        kids = [bx("panel", x0, x1, .08, 2.06, z0, z1, CER, round=.05)]
        kids += [bx("bed", -.6, .6, y-.004, y+.004, -.6, .6, CER_D, mode="seam", blend=.009) for y in (.44, .71, .98, 1.25, 1.52, 1.79)]
        for j, t in enumerate((-.235, .0, .235)):
            kids.append(bx(f"head{j}", t-.004, t+.004, .05, 2.1, -.6, .6, CER_D, mode="seam", blend=.009) if face == "z" else bx(f"head{j}", -.6, .6, .05, 2.1, t-.004, t+.004, CER_D, mode="seam", blend=.009))
        return grp(n, kids)
    wall = [tiles("back_wall", -.46, .46, -.46, -.41, "z"), tiles("left_wall", -.46, -.41, -.44, .44, "x")]
    st = [cyly("drain", .06, .088, .052, CHR, round=.3), *[bx(f"slot{i}", -.035, .035, .08, .12, z-.005, z+.005, CHR_D, mode="sub") for i, z in enumerate((-.022, 0, .022))],
          bx("cap_back", -.466, .466, 2.05, 2.085, -.47, -.4, CHR, round=.3), bx("cap_left", -.47, -.4, 2.05, 2.085, -.466, .466, CHR, round=.3)]
    # mixer and riser on the back wall
    st += [cylz("plate_a", -.412, -.39, .05, CHR_L, x=-.12, y=1.02, round=.3), cylz("plate_b", -.412, -.39, .05, CHR_L, x=.12, y=1.02, round=.3),
           cylx("mixer", -.17, .17, .033, CHR, y=1.02, z=-.362, round=.3), cylz("neck_a", -.41, -.36, .022, CHR, x=-.12, y=1.02), cylz("neck_b", -.41, -.36, .022, CHR, x=.12, y=1.02),
           cylx("knob_temp", .165, .23, .042, CHR_L, y=1.02, z=-.362, round=.3), cylx("knob_flow", -.23, -.165, .042, CHR_L, y=1.02, z=-.362, round=.3),
           path("lever", [(.2, 1.02, -.34), (.2, .97, -.3)], .012, CHR_L), bx("red_dot", .185, .215, 1.055, 1.07, -.372, -.352, "#d9342b", round=.6), bx("blue_dot", -.215, -.185, 1.055, 1.07, -.372, -.352, "#2f6fd8", round=.6),
           path("riser", [(0, 1.04, -.362), (0, 1.99, -.362), (0, 2.035, -.345), (0, 2.055, -.31), (0, 2.055, -.14), (0, 2.035, -.11), (0, 2.0, -.095)], .019, CHR),
           cylz("bracket", -.41, -.36, .016, CHR, y=1.82), cylz("bracket_plate", -.412, -.398, .036, CHR_L, y=1.82, round=.3),
           cyly("joint", 1.955, 2.0, .034, CHR_L, z=-.095, round=.5),
           lathe("head", [0, 1.935, -.095], [[.135, -.022], [.14, -.01], [.132, .002], [.07, .018], [.03, .03], [0, .032]], CHR_L),
           cyly("face", 1.9, 1.918, .118, CHR_D, z=-.095, round=.2)]
    for i, (r, k) in enumerate(((0, 1), (.042, 6), (.084, 12))):
        st += [cyly(f"nozzle{i}_{j}", 1.89, 1.91, .0095, CHR_L, x=r*cs(360*j/k), z=-.095+r*sn(360*j/k), round=.6) for j in range(k)]
    # hand shower on a slider, with hose
    st += [cyly("slider", 1.48, 1.56, .032, CHR_L, z=-.362, round=.3), path("holder", [(0, 1.52, -.36), (.075, 1.53, -.32)], .016, CHR),
           path("wand", [(.075, 1.46, -.325), (.085, 1.6, -.305), (.09, 1.66, -.29)], .019, CHR_L),
           ball("wand_head", [.092, 1.69, -.275], [.085, .085, .05], CHR_L), ball("wand_face", [.092, 1.688, -.25], [.06, .06, .016], CHR_D),
           path("hose", [(.075, 1.46, -.325), (.1, 1.3, -.33), (.16, 1.0, -.33), (.17, .75, -.33), (.14, .62, -.33), (.09, .58, -.335), (.045, .64, -.345), (.035, .82, -.36), (.04, 1.0, -.362)], .0115, CHR_D),
           bx("shelf", -.41, -.22, 1.2, 1.225, -.41, -.29, CHR, round=.35), path("shelf_rail", [(-.405, 1.265, -.3), (-.235, 1.265, -.3), (-.23, 1.265, -.4)], .009, CHR),
           path("shelf_post", [(-.235, 1.215, -.3), (-.235, 1.265, -.3)], .008, CHR)]
    # front frame: posts and header for the door
    st += [bx("post_r", .42, .46, .12, 2.02, .405, .455, CHR, round=.2), bx("jamb_l", -.462, -.425, .12, 2.02, .405, .455, CHR, round=.2),
           bx("header", -.462, .46, 1.99, 2.035, .405, .455, CHR, round=.25), bx("threshold", -.44, .44, .128, .152, .41, .45, CHR, round=.3),
           bx("side_brace", .42, .46, 1.995, 2.03, -.44, .42, CHR, round=.25)]
    door_st = [bx("rail_l", -.422, -.39, .165, 1.975, .418, .448, CHR_L, round=.25), bx("rail_r", .383, .415, .165, 1.975, .418, .448, CHR_L, round=.25),
               bx("rail_top", -.41, .4, 1.943, 1.975, .418, .448, CHR_L, round=.25), bx("rail_bot", -.41, .4, .165, .205, .418, .448, CHR_L, round=.25),
               *[cyly(f"hinge{i}", y-.06, y+.06, .019, CHR_D, x=-.425, z=.458, round=.3) for i, y in enumerate((.42, 1.72))],
               *[bx(f"leaf{i}", -.425, -.37, y-.045, y+.045, .442, .462, CHR_D, round=.3) for i, y in enumerate((.42, 1.72))],
               path("handle_out", [(.32, .92, .44), (.32, .93, .5), (.32, 1.27, .5), (.32, 1.28, .44)], .016, CHR_D),
               path("handle_in", [(.32, .95, .43), (.32, .96, .385), (.32, 1.24, .385), (.32, 1.25, .43)], .013, CHR_D)]
    glass = [bx("pane", -.395, .388, .195, 1.95, .425, .441, GLS)]
    parts = {"door": {"layers": ["Clear_glass_door", "Steel_door"], "joint": "hinge", "pivot": [-.425, 1.07, .458], "axis": [0, 1, 0]}}
    tg = tags("shower", ["douche", "shower cubicle"], "ground", {"Ceramic_tray": M("ceramic"), "Ceramic_wall": M("ceramic"), "Steel_chrome": M("steel"),
              "Clear_glass_door": M("clear_glass"), "Steel_door": M("steel")}, setting=["home", "bath"], parts=parts, sockets={"head": {"for": "water", "at": [0, 1.89, -.095], "dir": [0, -1, 0], "size": .22}})
    about = "Mass: a tray and two tiled walls make a corner cubicle. Cut: tray well falling to the drain, grate slots, grout lines. Added: mixer with knobs and lever, riser and arm with a round head and nozzles, hand shower with hose, corner shelf, chrome posts and header, a framed glass door with two hinges and a bar handle."
    return about, tg, [L("Ceramic_tray", tray, .2), L("Ceramic_wall", wall, .2), L("Steel_chrome", st, .25, .7), L("Steel_door", door_st, .25, .7), L("Clear_glass_door", glass, .08, .1)]

# ====================================================================== SLIDE
FR_, FR_D, ST_B, YE, YE_D, RD = "#d8352c", "#9c231d", "#2f6fd0", "#ffc928", "#e0a012", "#e2432f"
@design("playground_slide", "c02")
def playground_slide():
    PY, z0, z1 = 1.3, -.72, -.3                      # platform
    fr, ch = [], []
    # ladder: two sloping stringers, flat treads
    foot_z, top_z = -1.37, z0
    at = lambda t: (foot_z+(top_z-foot_z)*t, .04+(PY-.04)*t)
    for sg in (-1, 1):
        x = sg*.25
        fr += [rod(f"stringer{sg}", (x, .03, foot_z), (x, PY, top_z), .032, FR_, .8),
               cyly(f"shoe_l{sg}", 0, .045, .06, FR_D, x=x, z=foot_z, round=.4),
               path(f"hand{sg}", [(x*1.16, .5, at(.36)[0]-.1), (x*1.16, .66, at(.36)[0]-.1), (x*1.16, 1.78, top_z-.08), (x*1.16, 1.93, top_z+.02), (x*1.16, 1.97, top_z+.14), (x*1.16, 1.93, z1-.08), (x*1.16, 1.78, z1), (x*1.16, PY, z1)], .026, YE),
               path(f"hand_tie{sg}", [(x*1.16, .5, at(.36)[0]-.1), (x, at(.34)[1], at(.34)[0])], .022, YE),
               # platform legs and side guard
               rod(f"leg_f{sg}", (sg*.27, PY, z1-.02), (sg*.31, .03, z1+.12), .032, FR_, .8),
               rod(f"leg_b{sg}", (sg*.27, PY, z0+.03), (sg*.31, .03, z0+.02), .032, FR_, .8),
               cyly(f"shoe_f{sg}", 0, .045, .06, FR_D, x=sg*.31, z=z1+.12, round=.4), cyly(f"shoe_b{sg}", 0, .045, .06, FR_D, x=sg*.31, z=z0+.02, round=.4),
               rod(f"brace_side{sg}", (sg*.305, .24, z0+.02), (sg*.28, 1.1, z1+.0), .02, FR_),
               rod(f"tie_side{sg}", (sg*.305, .3, z0+.02), (sg*.305, .3, z1+.09), .022, FR_),
               rod(f"guard_top{sg}", (x*1.16, 1.68, z0+.02), (x*1.16, 1.68, z1), .024, FR_),
               rod(f"guard_mid{sg}", (x*1.16, 1.43, z0+.0), (x*1.16, 1.43, z1), .018, FR_),
               *[rod(f"bar{sg}{i}", (x*1.16, PY, z), (x*1.16, 1.68, z), .016, FR_) for i, z in enumerate((z0+.09, z0+.19, z0+.29))],
               rod(f"post{sg}", (x*1.16, PY-.04, z0+.02), (x*1.16, 1.7, z0+.02), .026, FR_)]
    for i in range(1, 6):
        z, y = at(i/6)
        fr += [bx(f"tread{i}", -.255, .255, y-.018, y+.018, z-.075, z+.065, ST_B, round=.3),
               bx(f"grip{i}", -.21, .21, y+.012, y+.028, z-.03, z-.012, "#1f4f9c", round=.5)]
    fr += [bx("deck", -.29, .29, PY-.05, PY+.005, z0, z1+.03, ST_B, round=.2),
           *[bx(f"deck_rib{i}", -.25, .25, PY, PY+.014, z-.012, z+.012, "#1f4f9c", round=.5) for i, z in enumerate((-.63, -.54, -.45, -.36))],
           rod("cross_front", (-.3, .3, z1+.09), (.3, .3, z1+.09), .022, FR_),
           rod("cross_back", (-.3, .3, z0+.02), (.3, .3, z0+.02), .022, FR_),
           rod("x_a", (-.3, .32, z0+.02), (.28, 1.2, z0+.03), .018, FR_), rod("x_b", (.3, .32, z0+.02), (-.28, 1.2, z0+.03), .018, FR_),
           rod("foot_bar", (-.25, .1, at(.047)[0]), (.25, .1, at(.047)[0]), .022, FR_)]
    # chute: a smooth path (z, y): lip, long slope, run-out, rounded end
    key = [(-.32, 1.305), (-.2, 1.29), (-.08, 1.22), (.1, 1.055), (.45, .73), (.72, .5), (.9, .38), (1.06, .325), (1.25, .31), (1.45, .31), (1.53, .295)]
    for i, ((za, ya), (zb, yb)) in enumerate(zip(key, key[1:])):
        ln = math.hypot(zb-za, yb-ya); ang = math.degrees(math.atan2(ya-yb, zb-za)); mz, my = (za+zb)/2, (ya+yb)/2
        ch.append(box(f"bed{i}", P(0, my-.016*cs(ang), mz-.016*sn(ang)), [.44, .034, r4(ln+.02)], YE, rotate=[r4(ang), 0, 0], round=.2))
        ch += [box(f"wall{s}{i}", P(s*.234, my+.052*cs(ang), mz+.052*sn(ang)), [.04, .17, r4(ln+.025)], RD, rotate=[r4(ang), 0, 0], round=.3) for s in (-1, 1)]
    for s in (-1, 1):
        top = [(s*.234, y+.135*cs(math.degrees(math.atan2(ya, 1)) if False else 0), z) for (z, y), ya in zip(key, [0]*len(key))]
        rim = []
        for i, (z, y) in enumerate(key):
            a, b = key[max(0, i-1)], key[min(len(key)-1, i+1)]
            ang = math.atan2(a[1]-b[1], b[0]-a[0])
            rim.append((s*.238, y+.137*math.cos(ang), z+.137*math.sin(ang)))
        ch.append(path(f"rim{s}", rim, .033, RD))
        ch.append(path(f"rim_end{s}", [rim[-1], (s*.236, .36, 1.6), (s*.234, .29, 1.585)], .032, RD))
        ch.append(path(f"rim_head{s}", [rim[0], (s*.238, 1.33, -.33)], .033, RD))
    ch += [cylx("end_roll", -.22, .22, .027, YE, y=.27, z=1.53, round=.3)]
    # run-out legs
    for sg in (-1, 1):
        fr += [rod(f"run_leg{sg}", (sg*.17, .29, 1.24), (sg*.23, .03, 1.26), .028, FR_, .8), cyly(f"run_shoe{sg}", 0, .045, .055, FR_D, x=sg*.23, z=1.26, round=.4),
               rod(f"mid_leg{sg}", (sg*.19, .72, .47), (sg*.27, .03, .5), .028, FR_, .8), cyly(f"mid_shoe{sg}", 0, .045, .055, FR_D, x=sg*.27, z=.5, round=.4)]
    fr += [rod("run_tie", (-.2, .17, 1.25), (.2, .17, 1.25), .02, FR_), rod("mid_tie", (-.23, .36, .485), (.23, .36, .485), .022, FR_)]
    about = "Mass: a ladder, a platform on four splayed legs and one long curved chute. Added: flat treads with grip strips, looped handrails, barred guard sides, cross braces and foot plates, a chute bed between raised walls with a rounded rim, a lip at the platform, a level run-out with rolled end and its own legs."
    return about, tags("playground_slide", ["slide"], "ground", {"Steel_frame": M("steel", "painted"), "Plastic_chute": M("plastic")}, setting=["garden", "school"]), [L("Steel_frame", fr, .4, .3), L("Plastic_chute", ch, .3)]

# ====================================================================== SANDBOX
PL, PL2, PL_D, SND, SND_L, SND_D = "#b9773f", "#c7864c", "#7f4d27", "#e2c283", "#edd29a", "#c8a564"
@design("sandbox", "c02")
def sandbox():
    H, T = .72, .065
    lum, sc = [], []
    def side(n, rot):
        k = []
        for j, (y0, y1, c) in enumerate(((0, .132, PL), (.142, .272, PL2))):
            k += [bx(f"plank{j}", -H+.02, H-.02, y0, y1, H-T, H, c, round=.14),
                  bx(f"grain{j}a", -.5+.2*j, .05+.2*j, y0+.04, y0+.047, H-.005, H+.02, PL_D, mode="sub"),
                  bx(f"grain{j}b", .1-.3*j, .5-.2*j, y0+.087, y0+.094, H-.005, H+.02, PL_D, mode="sub")]
        return grp(n, k, rotate=[0, rot, 0])
    lum += [side(f"side{i}", 90*i) for i in range(4)]
    for i, (sx, sz) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1))):
        lum.append(bx(f"post{i}", *sorted((sx*(H-.085), sx*(H+.012))), 0, .292, *sorted((sz*(H-.085), sz*(H+.012))), PL_D, round=.12))
        # corner seat: three boards across the corner
        rot = {(1, 1): 0, (1, -1): 90, (-1, -1): 180, (-1, 1): 270}[(sx, sz)]
        boards = []
        for j, (d0, d1) in enumerate(((-.095, .02), (.028, .143), (.151, .262))):
            boards.append(bx(f"board{j}", -.5, .5, .29, .33, -d1, -d0, PL2 if j % 2 else PL, round=.18))
        clip = [bx("sq", -.5, .5, 0, .5, -.5, .5, PL_D, mode="intersect")]
        seat = grp(f"seat{i}", [grp("turn", boards, at=[.645, 0, .645], rotate=[0, 45, 0]),
                                bx("keep", .25, .748, .2, .4, .25, .748, PL, mode="intersect")], rotate=[0, rot, 0])
        lum.append(seat)
        sc += [grp(f"screws{i}", [ball("a", [.66, .331, .45], [.034, .014, .034], "#9aa1a8"), ball("b", [.45, .331, .66], [.034, .014, .034], "#9aa1a8"), ball("c", [.69, .331, .69], [.034, .014, .034], "#9aa1a8"),
                                  bx("sa", .648, .672, .334, .344, .446, .454, "#565c64"), bx("sb", .446, .454, .334, .344, .648, .672, "#565c64"), bx("sc", .678, .702, .334, .344, .686, .694, "#565c64")], rotate=[0, rot, 0])]
        sc += [grp(f"nails{i}", [ball(f"n{y}_{x}", [x, y, H+.001], [.03, .03, .012], "#9aa1a8") for y in (.066, .207) for x in (-.6, .6)], rotate=[0, 90*i, 0])]
    # sand
    sand = [bx("fill", -H+T-.01, H-T+.01, .01, .18, -H+T-.01, H-T+.01, SND, round=.04),
            lathe("mound", [-.2, .24, -.17], [[.36, -.08], [.3, -.045], [.2, .02], [.11, .085], [.05, .115], [0, .125]], SND, blend=.04),
            ball("foot", [-.08, .18, -.22], [.46, .16, .38], SND, blend=.07), ball("shoulder", [-.33, .2, -.05], [.3, .17, .34], SND_L, blend=.07),
            ball("heap", [.3, .17, -.3], [.38, .11, .3], SND_L, blend=.06), ball("drift", [-.45, .17, .34], [.46, .08, .3], SND_L, blend=.05),
            ball("drift2", [.45, .17, .12], [.3, .08, .44], SND, blend=.05), ball("drift3", [-.1, .17, .34], [.4, .06, .22], SND, blend=.05),
            ball("dip", [.14, .22, .12], [.36, .11, .3], SND_D, mode="sub", blend=.06),
            ball("lump_a", [.02, .185, .02], [.09, .05, .08], SND_L, blend=.02), ball("lump_b", [-.3, .182, .48], [.08, .04, .07], SND, blend=.02),
            ball("lump_c", [.4, .19, .38], [.11, .06, .1], SND_L, blend=.025)]
    for i in range(5):
        sand.append(path(f"furrow{i}", [(.0+.06*i, .181, .5), (.08+.06*i, .181, .38), (.22+.06*i, .181, .31), (.32+.06*i, .181, .3)], .013, SND_D, mode="sub", blend=.012))
    about = "Mass: a square frame of two courses of thick planks with a gap between. Cut: grain grooves; a hollow and a raked patch in the sand. Added: corner posts, three-board corner seats with screws, side nails, a bed of sand with a soft mound and drifts."
    tg = tags("sandbox", ["sand box", "sand pit", "sandpit"], "ground", {"Lumber": M("lumber"), "Sand": M("sand"), "Steel_screws": M("steel")}, setting=["garden", "school"])
    return about, tg, [L("Lumber", lum, .75), L("Sand", sand, .95), L("Steel_screws", sc, .35, .6)]

# ====================================================================== LIGHT SWITCH
PW, PW_R, PW_S, SCR = "#f4f2ec", "#fbfaf6", "#b9b6ae", "#c3c9cf"
@design("light_switch", "c02")
def light_switch():
    # built ten times larger, then shrunk; back of the plate at z = -0.011 as before, y from 0 to 0.12
    def small(n, kids, **k): return grp(n, kids, size=.1, **k)
    plate = [bx("plate", -.39, .39, 0, 1.2, -.11, -.005, PW, round=.06),
             box("bev_r", [.39, .6, -.005], [.085, 1.4, .085], PW, rotate=[0, 45, 0], mode="sub"), box("bev_l", [-.39, .6, -.005], [.085, 1.4, .085], PW, rotate=[0, 45, 0], mode="sub"),
             box("bev_t", [0, 1.2, -.005], [1, .085, .085], PW, rotate=[45, 0, 0], mode="sub"), box("bev_b", [0, 0, -.005], [1, .085, .085], PW, rotate=[45, 0, 0], mode="sub"),
             bx("boss", -.185, .185, .34, .86, -.03, .022, PW_R, round=.12),
             bx("opening", -.14, .14, .385, .815, -.06, .2, PW_S, mode="sub"),
             grp("panel_line", [bx("p", -.29, .29, .075, 1.125, -.06, .1, PW_S, round=.04)], mode="seam", blend=.018),
             cylz("seat_t", -.028, .1, .068, PW_S, y=1.01, mode="sub"), cylz("seat_b", -.028, .1, .068, PW_S, y=.19, mode="sub")]
    rocker = [grp("rock", [bx("body", -.122, .122, -.197, .197, -.05, .048, PW_R, round=.14),
                           box("dip", [0, .1, .11], [.3, .2, .12], PW_R, mode="sub", round=.9),
                           bx("ridge", -.075, .075, -.135, -.11, .04, .062, PW_S, round=.6)], at=[0, .6, -.005], rotate=[9, 0, 0]),
              cylx("pin", -.15, .15, .03, PW_S, y=.6, z=-.035)]
    screws = []
    for nm, y, a in (("t", 1.01, 20), ("b", .19, -35)):
        screws.append(grp(f"screw_{nm}", [ball("head", [0, 0, -.004], [.118, .118, .052], SCR), cylz("shank", -.05, -.005, .04, SCR),
                                          box("slot", [0, 0, .03], [.14, .022, .045], "#5b626a", mode="sub")], at=[0, y, -.01], rotate=[0, 0, a]))
    parts = {"rocker": {"layers": ["Plastic_rocker"], "joint": "hinge", "pivot": [0, .06, -.0005], "axis": [1, 0, 0]}}
    tg = tags("light_switch", ["switch", "lamp switch"], "wall", {"Plastic": M("plastic"), "Plastic_rocker": M("plastic"), "Steel_screws": M("steel")}, setting=["home"], parts=parts)
    about = "Mass: a thin plate with chamfered edges and a raised collar. Cut: the rocker opening, a pressed border line, two screw seats. Added: a tilted rocker with a thumb dip and grip ridge standing clear of the opening by a shadow gap, two slotted screw heads."
    return about, tg, [L("Plastic", [small("plate", plate)], .35), L("Plastic_rocker", [small("rocker", rocker)], .3), L("Steel_screws", [small("screws", screws)], .3, .7)]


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
