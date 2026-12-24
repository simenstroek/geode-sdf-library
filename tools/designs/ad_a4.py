"""Art Deco architecture, batch ad_a4: fronts, doors, street and roof pieces. Usage: python tools/designs/ad_a4.py [name ...]   one candidate per type, rewritten only when changed."""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools/designs"))
from sdfkit import box, cyl, ball, grp, lin, rad, lathe, almond
from ro_p1 import turned as lathed, torus
from ad_p1 import poly, disc, zring, frustum, M
from ad_p4 import bar, slab, LIME, LIME_D, GRANITE, GRAN_D, BRZ, BRZ_D, ABRASS, ABRASS_D
from ad_a1 import four, chevrons, sunburst, CROWN
from ad_a2 import cut, r5
from ad_a3 import made, frame, bars, round_arch, phone_booth, GL, GL_D, COP, COP_D, CREAM

D, MARK = {}, " (ad_a4)"
STEEL, STEEL_D = "#9aa0a4", "#6d7378"
ROOF = "#8b8d8c"
CLEAR = (M("clear_glass"), .1, 0)
BRZM = (M("bronze", hollow=True), .4, .8)
LIMEH = (M("limestone", "carved", hollow=True), .85, 0)
TOWN = ("town", "street")


def design(path):
    def reg(f):
        D[path.split("/")[-1]] = (path, f); return f
    return reg


def hinge(layers, x, z, y=0.0):
    return {"layers": layers, "joint": "hinge", "pivot": [x, y, z], "axis": [0, 1, 0]}


def leaf_door(x0, x1, y0, y1, z, t=.08, rails=(), upr=(), c=BRZ, kick=.35, handle=None):
    """A framed glazed leaf from x0 to x1: (bronze shapes, glass shapes)."""
    w, x = x1-x0, (x0+x1)/2
    br = [frame("f", x0, x1, y0, y1, t, z-.035, z+.035, c), slab("kick", w-t, y0+t-.01, y0+kick, z-.025, z+.025, c, x=x)]
    br += [slab(f"r{i}", w-t, y-.02, y+.02, z-.028, z+.028, c, x=x) for i, y in enumerate(rails)]
    br += [slab(f"u{i}", .035, y0+kick-.01, y1-t+.01, z-.028, z+.028, c, x=x+u) for i, u in enumerate(upr)]
    if handle is not None:
        br.append(slab("handle", .035, y0+.9, y0+1.4, z+.03, z+.085, ABRASS, x=handle, round=.5))
    return br, [slab("g", w-t, y0+kick-.01, y1-t+.01, z-.008, z+.008, GL_D, x=x)]


def railing(half, y0, h, n, c=BRZ, halfz=None):
    """Square walkway railing on all four sides: posts, two rails, a crossed panel in each of n bays."""
    out = []
    for name, L, off, turns in (("fb", half, halfz or half, (0, 180)), ("lr", halfz or half, half, (90, 270))):
        w = 2*L/n
        kids = [slab("top", 2*L+.06, y0+h-.07, y0+h, off-.035, off+.035, c), slab("bot", 2*L, y0+.1, y0+.15, off-.025, off+.025, c),
                box("post", [0, y0+h/2, off], [.08, h, .08], c, repeat=lin(n+1, sx=round(w, 4)))]
        a = round(math.degrees(math.atan2(h-.2, w)), 3); ln = round(math.hypot(w, h-.2), 4)
        kids += [grp(f"x{s}", [box("x", [0, 0, 0], [ln, .035, .03], c, rotate=[0, 0, s*a])], at=r5([0, y0+.12+(h-.19)/2, off]), repeat=lin(n, sx=round(w, 4))) for s in (1, -1)]
        out += [grp(f"rail_{name}{t}", kids, rotate=[0, t, 0]) for t in turns]
    return out


# ================================================================ telephone box: the ad_a3 body, a new roof
def sunrise(n, at, R, z0, zt, c, angles=(-75, -50, -25, 0, 25, 50, 75), step=.86):
    """A round sun with flat-ended rays widening outward, long and short in turn (pointed rays read as a hemp leaf)."""
    gap = min(abs(b-a) for a, b in zip(angles, angles[1:])); t = math.tan(math.radians(gap*.32)); r0 = .34*R
    rays = [poly(f"ray{i}", [(-r0*t, r0), (r0*t, r0), (r1*t, r1), (-r1*t, r1)], z0, zt, c, rotate=[0, 0, -a]) for i, a in enumerate(angles) for r1 in (R*(1 if i % 2 else step),)]
    return grp(n, [cyl("sun", [0, 0, (z0+zt)/2+.005], .24*R, zt-z0+.01, c, axis="z", round=.1), *rays], at=at)


@design("architecture/street/phone_booth")
def phone():
    about, tags, layers = phone_booth()
    br = next(l for l in layers if l["name"] == "Bronze")["shapes"]
    for s in br:
        if s["name"].startswith("head"):
            s["children"] = [k for k in s["children"] if k["name"] != "ped"]
    br[:] = [s for s in br if s["name"] != "roof"]
    # a sphere cut by the square: a smooth dome whose every face ends in a circle arc
    def dome(n, half, grow, c, **k):
        return grp(n, [ball("s", [0, 1.515, 0], 2.238+2*grow, c), slab("sq", 2*half, 2.31, 2.9, -half, half, c, mode="intersect")], **k)
    br += [dome("roof", .53, 0, BRZ), grp("lip", [dome("o", .565, .035, BRZ), slab("in", .99, 2.2, 3.0, -.495, .495, BRZ, mode="sub")])]
    return about.replace("under an arched head on every side, a low domed roof", "a single soft low dome ending in a gentle curved lip over every side"), tags, layers


# ================================================================ roof utilities
def roof_deck(W, D_, h, li):
    li += [slab("deck", W, 0, h-.12, -D_/2, D_/2, LIME), slab("coping", W+.2, h-.14, h, -D_/2-.1, D_/2+.1, LIME),
           slab("foot", W+.14, 0, .1, -D_/2-.07, D_/2+.07, LIME)]


@design("architecture/utilities/tank_roof")
def tank():
    li, br, cu = [], [], []
    roof_deck(4.1, 4.1, .5, li)
    br += railing(1.93, .49, .95, 4)
    R, y0, y1 = 1.4, .48, 2.85
    cu += [cyl("tank", [0, (y0+y1)/2, 0], R, y1-y0, "#8f8a6c"),
           lathed("roof", [(1.56, y1-.02), (1.5, y1+.06), (.8, y1+.45), (.16, y1+.7), (.1, y1+.74)], COP)]
    cu += [grp("ribs", [lathed("o", [(1.59, y1-.02), (1.53, y1+.08), (.82, y1+.485), (.17, y1+.74), (.12, y1+.76)], COP_D),
                        grp("spokes", [box("s", [0, y1+.4, 0], [.05, 1.2, 1.8], COP_D)], repeat=rad(14, .9), mode="intersect")])]
    br += [torus(f"hoop{i}", [0, y, 0], R+.005, .04, BRZ) for i, y in enumerate((.55, 1.3, 2.08))]
    br += [torus("eave", [0, y1, 0], 1.53, .055, BRZ),
           grp("staves", [box("s", [0, (y0+y1)/2, 0], [.07, y1-y0, .07], BRZ)], repeat=rad(16, R+.01)),
           lathed("finial", [(.17, y1+.68), (.17, y1+.8), (.07, y1+.86), (.12, y1+.98), (.04, y1+1.06), (.015, y1+1.32)], BRZ)]
    return made("Mass: a banded copper water tank under a shallow ribbed cone with a finial, standing on a square limestone roof deck with a coping; a bronze walkway railing of crossed bays round it.",
                "water_tank", ["water tower", "roof tank", "rooftop tank", "cistern"], [("Limestone", li), ("Bronze", br), ("Copper", cu)], setting=TOWN)


@design("architecture/utilities/penthouse_stair")
def penthouse():
    li, br, dr, gl, la, rf = [], [], [], [], [], []
    b = .75
    li += [slab("core", 4.3, 0, b-.14, -1.9, 1.9, LIME), slab("coping", 4.6, b-.16, b, -2.05, 2.05, LIME), slab("foot", 4.46, 0, .14, -1.98, 1.98, LIME),
           grp("flutes_f", [box("g", [0, .36, 1.9], [.07, .28, .08], LIME_D, repeat=lin(17, sx=.232))], mode="sub", mirror="z"),
           grp("flutes_s", [box("g", [2.15, .36, 0], [.08, .28, .07], LIME_D, repeat=lin(nz=15, sz=.232))], mode="sub", mirror="x")]
    # the house, set back on the deck
    hx, hw, hd, hz, top = -.45, 1.25, 1.0, -.55, b+2.45
    def rect(n, g, y0, y1, c, **k): return slab(n, 2*(hw+g), y0, y1, hz-hd-g, hz+hd+g, c, x=hx, **k)
    li += [grp("house", [rect("o", 0, b-.02, top, LIME), rect("i", -.2, b+.01, top-.15, LIME_D, mode="sub"),
                         slab("door", .96, b+.01, b+2.0, hz+hd-.4, hz+hd+.2, LIME_D, x=hx+.35, mode="sub"),
                         slab("win", .46, b+1.25, b+1.8, hz+hd-.4, hz+hd+.2, LIME_D, x=hx-.62, mode="sub")]),
           grp("cornice", [rect("o", .1, top-.04, top+.14, LIME), rect("i", -.14, top-.2, top+.3, LIME_D, mode="sub")]),
           rect("string", .05, top-.3, top-.22, LIME), ]
    li[-1] = grp("string", [rect("o", .05, top-.3, top-.22, LIME), rect("i", -.1, top-.4, top, LIME, mode="sub")])
    rf.append(rect("roof", -.08, top-.16, top+.02, ROOF))
    z = hz+hd
    br += [frame("jamb", hx-.19, hx+.89, b-.1, b+2.07, .08, z-.08, z+.05, BRZ_D), frame("winf", hx-.87, hx-.37, b+1.23, b+1.82, .05, z-.1, z+.03, BRZ),
           slab("mull", .035, b+1.26, b+1.8, z-.08, z, BRZ, x=hx-.62)]
    gl.append(slab("g", .42, b+1.27, b+1.78, z-.07, z-.05, GL_D, x=hx-.62))
    x0, x1 = hx-.11, hx+.81
    dr += [slab("leaf", x1-x0, b, b+1.99, z-.09, z-.03, BRZ, x=(x0+x1)/2), frame("panel", x0+.14, x1-.14, b+.2, b+1.8, .05, z-.04, z-.01, ABRASS),
           slab("handle", .05, b+.95, b+1.2, z-.04, z+.02, ABRASS, x=x1-.09, round=.5)]
    for i, x in enumerate((hx-.33, hx+1.07)):
        br.append(slab(f"back{i}", .12, b+1.45, b+1.85, z-.01, z+.04, BRZ, x=x))
        br += [slab(f"cap{i}{j}", .17, y, y+.05, z, z+.15, BRZ, x=x) for j, y in enumerate((b+1.47, b+1.77))]
        la.append(cyl(f"lamp{i}", [x, b+1.645, z+.08], .055, .24, CREAM))
    br += [grp("rail", railing(2.12, b-.01, .9, 5, halfz=1.86))]
    return made("Mass: a limestone rooftop stair house with a cornice and leaded flat roof, a hinged bronze door between two wall lamps and a small window, standing on a fluted limestone roof block with a crossed bronze railing round it; empty inside.",
                "stair_house", ["roof access", "penthouse", "rooftop door", "stairwell house"],
                [("Limestone", li), ("Bronze", br), ("Glass", gl), ("Lamp", la), ("Lead", rf), ("Bronze_door", dr)], setting=TOWN,
                mats={"Limestone": LIMEH, "Lead": (M("lead", hollow=True), .6, .5), "Bronze_door": BRZM},
                parts={"door": {"layers": ["Bronze_door"], "joint": "hinge", "pivot": [round(x0, 3), b, round(z-.06, 3)], "axis": [0, 1, 0]}})


@design("architecture/utilities/shed_louvred")
def shed():
    gr, br, cu, doors = [], [], [], {}
    W, Dp, H = 1.6, .95, 2.3
    gr.append(slab("plinth", 3.45, 0, .16, -1.1, 1.1, "#8b8c8a"))
    br += [grp("corners", [box("p", [W-.06, (H+.14)/2, Dp-.06], [.14, H-.14+.02, .14], BRZ)], mirror="xz"),
           grp("posts", [box("p", [x, 1.23, Dp-.06], [.1, 2.16, .1], BRZ, mirror="x") for x in (.52,)], mirror="z")]
    def ring_(n, y0, y1, g, c): return grp(n, [slab("o", 2*(W+g), y0, y1, -Dp-g, Dp+g, c), slab("i", 2*(W-.12), y0-.1, y1+.1, -Dp+.12, Dp-.12, c, mode="sub")])
    br += [ring_("sill", .15, .3, 0, BRZ), ring_("rail", 1.88, 1.98, -.01, BRZ), ring_("head", 2.22, H+.04, .04, BRZ)]
    br += [grp("louvres", [box("l", [0, 2.04, Dp-.06], [2*W-.2, .035, .09], BRZ_D, rotate=[35, 0, 0]), box("l2", [0, 2.14, Dp-.06], [2*W-.2, .035, .09], BRZ_D, rotate=[35, 0, 0])]),
           grp("louvres_b", [box("l", [0, 2.04, -Dp+.06], [2*W-.2, .035, .09], BRZ_D, rotate=[-35, 0, 0]), box("l2", [0, 2.14, -Dp+.06], [2*W-.2, .035, .09], BRZ_D, rotate=[-35, 0, 0])]),
           grp("louvres_s", [box("l", [W-.06, 2.04, 0], [.09, .035, 2*Dp-.2], BRZ_D, rotate=[0, 0, -35]), box("l2", [W-.06, 2.14, 0], [.09, .035, 2*Dp-.2], BRZ_D, rotate=[0, 0, -35])], mirror="x"),
           box("slat_back", [0, 1.09, -Dp+.06], [.07, 1.62, .045], BRZ, repeat=lin(19, sx=.1533)),
           grp("slat_side", [box("s", [W-.06, 1.09, 0], [.045, 1.62, .07], BRZ, repeat=lin(nz=10, sz=.151))], mirror="x")]
    parts = {}
    z = Dp-.06
    for i, (nm, cx) in enumerate((("left", -1.01), ("mid", 0), ("right", 1.01))):
        w = .92; x0 = cx-w/2
        doors["Bronze_"+nm] = [frame("f", x0, x0+w, .29, 1.89, .08, z-.03, z+.03, BRZ), slab("mr", w-.1, 1.02, 1.1, z-.028, z+.028, BRZ, x=cx),
                               box("slat", [cx, 1.09, z], [.055, 1.48, .035], BRZ, repeat=lin(6, sx=.128)), slab("pull", .045, 1.15, 1.35, z+.02, z+.07, ABRASS, x=cx+(.34 if i < 2 else -.34), round=.5)]
        parts["door_"+nm] = hinge(["Bronze_"+nm], round(x0 if i < 2 else x0+w, 3), round(z, 3), .29)
    # barrel roof along x
    R, rise = 1.52, .55; yc = H+rise-R
    def barrel(n, g, L, c, **k):
        return grp(n, [cyl("o", [0, yc, 0], R+g, L, c, axis="x"), slab("clip", L+.1, H+.02, H+2, -Dp-.14, Dp+.14, c, mode="intersect")], **k)
    cu += [grp("shell", [barrel("o", 0, 3.34, COP), cyl("in", [0, yc, 0], R-.07, 3.1, COP_D, axis="x", mode="sub")]),
           grp("seams", [barrel("o", .025, 3.34, COP_D), box("cuts", [0, H+.5, 0], [.05, 1.2, 2.6], COP_D, repeat=lin(5, sx=.65), mode="intersect"), cyl("in", [0, yc, 0], R-.02, 3.5, COP_D, axis="x", mode="sub")])]
    br.append(grp("barge_r", [barrel("o", .05, .1, BRZ), cyl("in", [0, yc, 0], R-.08, .4, BRZ, axis="x", mode="sub")], at=[W+.05, 0, 0]))
    br.append(grp("barge_l", [barrel("o", .05, .1, BRZ), cyl("in", [0, yc, 0], R-.08, .4, BRZ, axis="x", mode="sub")], at=[-W-.05, 0, 0]))
    return made("Mass: an empty bronze louvred enclosure on a granite foot: posts, upright slats all round, a band of level louvres under the eaves, three hinged slatted doors in front, a seamed copper barrel roof with bronze verge arches.",
                "enclosure", ["louvred shed", "plant room", "vent house", "kiosk", "generator housing"],
                [("Granite", gr), ("Bronze", br), ("Copper", cu)] + list(doors.items()), setting=TOWN,
                mats={k: BRZM for k in doors}, parts=parts)


# ================================================================ entrances and doors
@design("architecture/doors/entrance_stepped")
def entrance_stepped():
    li, gr, br, gl, la, dl, dr_, gll, glr = [], [], [], [], [], [], [], [], []
    y0 = .48
    li += [slab("centre", 4.6, 0, 5.7, -.55, .35, LIME), slab("crown", 3.9, 5.69, 6.15, -.5, .42, LIME), slab("crown_cap", 4.05, 6.0, 6.16, -.56, .48, LIME),
           slab("cap", 4.76, 5.55, 5.72, -.61, .41, LIME),
           grp("wings", [slab("w", .75, 0, 4.7, -.5, .18, LIME, x=2.62), slab("cap", .86, 4.55, 4.72, -.55, .23, LIME, x=2.64),
                         slab("out", .4, 0, 3.7, -.45, .0, LIME, x=3.12), slab("cap2", .5, 3.55, 3.72, -.5, .05, LIME, x=3.14)], mirror="x")]
    # three nested reveals, stepping in
    for i, (hw, top, z) in enumerate(((1.75, 4.55, .18), (1.57, 4.37, .0), (1.39, 4.19, -.18))):
        li.append(slab(f"reveal{i}", 2*hw, y0, top, z, .9, (LIME_D, LIME, LIME_D)[i], mode="sub"))
    li.append(slab("hole", 2.44, y0, 4.05, -1.0, .9, LIME_D, mode="sub"))
    li.append(box("course", [0, 3.0, .35], [8, .012, .012], LIME_D, mode="seam", blend=.012, repeat=lin(ny=4, sy=1.05)))
    li += [slab(f"step{i}", 3.5-.02*i, 0, y0-.16*i, .3, .72+.3*i, LIME) for i in range(3)]
    gr.append(grp("blocks", [slab("b", .9, 0, .95, .3, 1.2, GRANITE, x=2.18), slab("t", .98, .93, 1.05, .26, 1.26, GRANITE, x=2.18)], mirror="x"))
    br += [frame("frame", -1.23, 1.23, y0-.1, 4.06, .11, -.45, -.3, BRZ), slab("transom", 2.3, 3.0, 3.28, -.45, -.28, BRZ),
           bars("grille", 2.26, 3.27, 3.96, 11, 1, .035, -.4, -.34, BRZ),
           grp("sides", [slab("m", .08, y0, 3.02, -.43, -.32, BRZ, x=.86), slab("r1", .3, 1.3, 1.36, -.42, -.34, BRZ, x=1.01), slab("r2", .3, 2.3, 2.36, -.42, -.34, BRZ, x=1.01)], mirror="x"),
           grp("emblem", [poly("shield", [(-.2, 4.55), (.2, 4.55), (.3, 5.3), (-.3, 5.3)], .3, .43, BRZ), sunburst("rays", [0, 4.66, 0], [(0, .04, .55, .07), (26, .04, .48, .055), (-26, .04, .48, .055)], .4, .48, ABRASS)])]
    gl += [slab("transom", 2.26, 3.27, 3.97, -.385, -.37, GL_D), grp("side", [slab("g", .3, y0, 3.02, -.385, -.37, GL_D, x=1.01)], mirror="x")]
    for s, b_, g_ in ((-1, dl, gll), (1, dr_, glr)):
        x0, x1 = sorted((s*.005, s*.82))
        a, g = leaf_door(x0, x1, y0, 3.0, -.37, t=.1, rails=(1.75, 1.87), upr=(-.13, .13), kick=.45, handle=s*.14)
        b_ += a; g_ += g
    for i, x in enumerate((-2.0, 2.0)):
        br.append(slab(f"lback{i}", .2, 2.3, 3.3, .33, .39, BRZ, x=x))
        br += [slab(f"lcap{i}{j}", .28, y, y+.1, .36, .58, BRZ, x=x) for j, y in enumerate((2.36, 3.14))]
        la.append(cyl(f"lamp{i}", [x, 2.8, .48], .09, .7, CREAM))
    return made("Mass: a stepped limestone front with a tall centre, set-back wings and three nested reveals round a bronze doorway with a barred transom and side lights; two hinged glazed leaves, a fanned bronze emblem, two wall lamps, three steps between granite blocks.",
                "entrance", ["building entrance", "doorway", "front door", "facade", "bank entrance"],
                [("Limestone", li), ("Granite", gr), ("Bronze", br), ("Glass", gl), ("Lamp", la), ("Bronze_left", dl), ("Glass_left", gll), ("Bronze_right", dr_), ("Glass_right", glr)],
                setting=TOWN, mats={"Bronze_left": BRZM, "Bronze_right": BRZM, "Glass_left": CLEAR, "Glass_right": CLEAR},
                parts={"door_left": hinge(["Bronze_left", "Glass_left"], -.82, -.37, y0), "door_right": hinge(["Bronze_right", "Glass_right"], .82, -.37, y0)})


@design("architecture/doors/door_vault_round")
def vault():
    st, dr, wh = [], [], []
    cy = 1.5
    def ringz(n, r, ri, z0, z1, c): return grp(n, [disc("o", [0, cy, (z0+z1)/2], r, z1-z0, c), disc("i", [0, cy, (z0+z1)/2], ri, z1-z0+.3, c, mode="sub")])
    st += [ringz("frame", 1.5, 1.14, -.22, .14, STEEL_D), ringz("step", 1.4, 1.14, .1, .2, STEEL), ringz("lip", 1.22, 1.13, .15, .25, STEEL_D),
           grp("rivets", [ball("r", [0, 0, 0], .09, STEEL)], at=[0, cy, .2], repeat=rad(20, 1.31, "z")),
           grp("hinge", [slab("strap", .2, cy-.75, cy+.75, .08, .26, STEEL_D, x=-1.46), slab("knuckle_lo", .22, cy-.75, cy-.5, .2, .46, STEEL, x=-1.42), slab("knuckle_hi", .22, cy+.5, cy+.75, .2, .46, STEEL, x=-1.42)])]
    dr += [disc("plug", [0, cy, -.02], 1.142, .36, STEEL), disc("step1", [0, cy, .2], 1.04, .12, STEEL_D), disc("step2", [0, cy, .29], .88, .1, STEEL),
           zring("groove", [0, cy, .34], .62, .035, STEEL_D, mode="sub"), disc("hub", [0, cy, .37], .34, .09, STEEL_D),
           grp("bolts", [cyl("b", [0, 0, 0], .075, .1, ABRASS_D, axis="z", round=.2)], at=[0, cy, .29], repeat=rad(12, .965, "z")),
           grp("arm", [slab("top", 1.0, .52, .7, .28, .4, STEEL_D, x=-.86), slab("bot", 1.0, -.7, -.52, .28, .4, STEEL_D, x=-.86),
                       cyl("pin", [-1.38, 0, .36], .09, 1.5, STEEL)], at=[0, cy, 0])]
    wh += [cyl("stem", [0, cy, .47], .08, .16, ABRASS, axis="z"), zring("rim", [0, cy, .55], .5, .045, ABRASS),
           grp("spokes", [grp(f"s{a}", [box("s", [0, .3, 0], [.06, .6, .05], ABRASS, round=.3), ball("grip", [0, .62, .01], .13, ABRASS)], rotate=[0, 0, a]) for a in range(0, 360, 60)], at=[0, cy, .55])]
    wh.append(ball("cap", [0, cy, .57], [.26, .26, .16], ABRASS))
    steel = (M("steel", "polished", hollow=True), .3, .9)
    return made("Mass: a round bank vault door: a stepped, riveted steel ring frame; a thick stepped plug with twelve bolts, carried on two strap arms from a hinge post at the left; a six-spoked brass wheel that spins on it.",
                "vault_door", ["bank vault", "safe door", "vault", "strongroom door"], [("Steel", st), ("Steel_door", dr), ("Brass_wheel", wh)], mount="opening", setting=("town",),
                mats={"Steel": steel, "Steel_door": steel, "Brass_wheel": (M("brass", "polished", hollow=True), .3, .9)},
                cut=cut("circle", .18, 2.64, 2.64),
                parts={"door": {"layers": ["Steel_door"], "joint": "hinge", "pivot": [-1.38, cy, .36], "axis": [0, 1, 0]},
                       "wheel": {"layers": ["Brass_wheel"], "joint": "spin", "pivot": [0, cy, .55], "axis": [0, 0, 1], "on": "door"}})


@design("architecture/doors/door_bronze_grille")
def grille_door():
    fr = [frame("outer", -1.2, 1.2, -.3, 2.85, .2, -.16, .12, BRZ), frame("lip", -1.04, 1.04, -.2, 2.69, .05, -.19, .17, ABRASS_D),
          grp("shoes", [slab("s", .27, 0, .26, -.2, .18, BRZ, x=1.085)], mirror="x"),
          slab("cut_floor", 3, -1, 0, -1, 1, BRZ, mode="sub")]
    wv = []
    for d_ in (False, True):
        wv.append(chevrons(f"top{int(d_)}", 2.28, 2.71, .19, .08, .025, .1, .15, ABRASS, down=d_, ylim=(-.02, .1)))
        wv.append(grp(f"side{int(d_)}", [chevrons("z", 2.38, -.04, .17, .08, .025, .1, .15, ABRASS, down=d_, ylim=(-.02, .1))], at=[1.14, 1.45, 0], rotate=[0, 0, 90], mirror=None))
        wv[-1].pop("mirror")
        wv.append(grp(f"side_l{int(d_)}", [chevrons("z", 2.38, -.04, .17, .08, .025, .1, .15, ABRASS, down=d_, ylim=(-.02, .1))], at=[-1.06, 1.45, 0], rotate=[0, 0, 90]))
    fr += wv
    layers, parts = [], {}
    for s, nm in ((-1, "left"), (1, "right")):
        cx = s*.5; br, gl = [], []
        br += [frame("f", cx-.495, cx+.495, .005, 2.65, .13, -.045, .045, BRZ), slab("kick", .76, .1, .34, -.035, .035, BRZ, x=cx),
               slab("panel", .6, .17, .29, .02, .055, ABRASS_D, x=cx)]
        u = lambda n, x, y0, y1: slab(n, .022, y0, y1, -.022, .03, ABRASS, x=x)
        h = lambda n, x0, x1, y: slab(n, x1-x0, y-.011, y+.011, -.022, .03, ABRASS, x=(x0+x1)/2)
        q = [u("a", .07, 0, .98), u("b", .19, .2, .72), u("c", .28, 0, 1.08),
             h("d", 0, .19, .2), h("e", .07, .38, .72), h("f", .19, .38, .42), h("g", 0, .28, .98), h("h", .07, .38, 1.08), u("i", .19, .84, 1.08), h("j", .19, .38, .84)]
        br.append(grp("lattice", [grp("q", q, mirror="xy")], at=[cx, 1.47, 0]))
        br.append(slab("handle", .05, 1.05, 1.65, .07, .11, ABRASS, x=s*.09, round=.6))
        br += [slab(f"stud{j}", .04, y, y+.05, .03, .08, ABRASS, x=s*.09) for j, y in enumerate((1.08, 1.57))]
        gl.append(slab("g", .76, .34, 2.53, -.012, .004, GL_D, x=cx))
        layers += [("Bronze_"+nm, br), ("Glass_"+nm, gl)]
        parts["door_"+nm] = hinge(["Bronze_"+nm, "Glass_"+nm], round(s*.995, 3), 0)
    return made("Mass: a bronze double door: a deep frame carved with a crossed zigzag on head and jambs, square shoes; two hinged leaves, each a broken-line grille of bars over glass with a long handle.",
                "door", ["bronze door", "double door", "grille door", "entrance door", "bank door"], [("Bronze", fr)] + layers, mount="opening", setting=("town",),
                mats={**{n: (CLEAR if n.startswith("Glass") else BRZM) for n, _ in layers}}, parts=parts, cut=cut("rect", 0, 2.2, 2.74))


@design("architecture/doors/door_lift_sunburst")
def lift():
    fr = [frame("outer", -1.04, 1.04, -.3, 2.66, .25, -.14, .1, BRZ), frame("lip", -.82, .82, -.2, 2.43, .045, -.17, .15, ABRASS_D),
          frame("rim", -1.04, 1.04, -.2, 2.66, .03, .08, .135, ABRASS),
          slab("cut_floor", 3, -1, 0, -1, 1, BRZ, mode="sub")]
    # jamb panels: stacked pointed leaves
    leafp = lambda n, y, h: poly(n, [(0, y-h), (.055, y), (0, y+h), (-.055, y)], .08, .135, ABRASS)
    fr.append(grp("jamb_orn", [grp("s", [leafp("a", .4, .24), leafp("b", 1.0, .3), disc("boss", [0, 1.4, .1], .06, .07, ABRASS), leafp("c", 1.8, .3), leafp("d", 2.28, .14)], at=[.915, 0, 0])], mirror="x"))
    fr += [disc("dial", [0, 2.45, .1], .15, .06, CREAM), grp("dial_ring", [zring("r", [0, 2.45, .13], .16, .022, ABRASS), slab("half", .5, 2.45, 2.7, .0, .2, ABRASS, mode="intersect")]),
           slab("dial_foot", .4, 2.425, 2.455, .08, .15, ABRASS), bar("needle", (0, 2.45), (.075, 2.56), .016, .02, BRZ_D, z=.14, ext=.02),
           grp("wings", [poly(f"w{i}", [(.2, y), (.75-.12*i, y+.015), (.2, y+.035)], .08, .13, ABRASS) for i, y in enumerate((2.45, 2.51, 2.57))], mirror="x")]
    layers, parts = [("Bronze", fr)], {}
    O = (0, .06)
    pt = lambda a, r: (O[0]+r*math.sin(math.radians(a)), O[1]+r*math.cos(math.radians(a)))
    for s, nm in ((-1, "left"), (1, "right")):
        x0, x1 = sorted((s*.004, s*.79))
        br = [slab("plate", x1-x0, .004, 2.4, -.035, .025, BRZ, x=(x0+x1)/2)]
        rays = []
        for i, (a, r) in enumerate(((4, 1.75), (14.5, 1.7), (26, 1.6), (39, 1.2), (55, .93), (73, .8))):
            tri = [(s*.012, O[1]), pt(s*(a+3.6), r), pt(s*(a-3.6), r)]
            if s < 0: tri = [(s*.012, O[1]), pt(s*(a-3.6), r), pt(s*(a+3.6), r)][::-1]
            # counterclockwise outline
            (ax, ay), (bx, by), (cx_, cy_) = tri
            if (bx-ax)*(cy_-ay)-(by-ay)*(cx_-ax) < 0: tri = tri[::-1]
            rays.append(poly(f"ray{i}", tri, .02, .045, ABRASS))
        br.append(grp("rays", rays+[slab("clip", .74, .08, 2.32, -.1, .2, ABRASS, x=s*.39, mode="intersect")]))
        br.append(grp("arcs", [zring("a", [0, 1.42, .03], .56, .022, ABRASS), zring("b", [0, 1.42, .03], .43, .018, ABRASS),
                               disc("boss", [0, 1.42, .03], .13, .04, ABRASS), slab("clip", .74, 1.42, 2.3, -.1, .2, ABRASS, x=s*.385, mode="intersect")]))
        br += [slab("hub", .2, .03, .14, .0, .06, ABRASS_D, x=s*.11), slab("edge", .02, .02, 2.38, .0, .045, ABRASS_D, x=s*.03)]
        layers.append(("Bronze_"+nm, br))
        parts["door_"+nm] = {"layers": ["Bronze_"+nm], "joint": "slide", "pivot": [s*.4, 0, 0], "axis": [s, 0, 0]}
    return made("Mass: lift doors: a bronze frame with jamb panels of pointed leaves and a half-round floor dial with a needle and fanned bars over the opening; two sliding leaves that together carry one sunburst of raised rays and half rings.",
                "lift_door", ["elevator door", "lift doors", "sliding door", "sunburst door"], layers, mount="opening", setting=("town", "office"),
                mats={"Bronze_left": BRZM, "Bronze_right": BRZM}, parts=parts, cut=cut("rect", 0, 1.84, 2.54))


@design("architecture/doors/door_revolving_frame")
def revolving():
    br, gl, wb, wg = [], [], [], []
    R = 1.14
    def tube(n, r, ri, y0, y1, c, **k): return grp(n, [cyl("o", [0, (y0+y1)/2, 0], r, y1-y0, c), cyl("i", [0, (y0+y1)/2, 0], ri, y1-y0+.3, c, mode="sub")], **k)
    br += [tube("canopy", R+.04, .96, 2.3, 2.66, BRZ), tube("crown", R+.08, .96, 2.64, 2.72, ABRASS), tube("lip", R+.07, .96, 2.3, 2.36, ABRASS),
           cyl("ceil", [0, 2.54, 0], 1.0, .12, BRZ_D), lathed("cap", [(.99, 2.6), (.95, 2.69), (.4, 2.75), (.06, 2.77)], BRZ), tube("floor", R+.02, .9, 0, .04, BRZ_D)]
    def side(n, parts_, **k): return grp(n, parts_+[box("cut", [1.35, 1.3, 0], [1.4, 3, 2.8], BRZ, mode="intersect")], mirror="x", **k)
    br += [side("kick", [tube("t", R, R-.07, .02, .26, BRZ)]), side("rail", [tube("t", R, R-.06, 1.08, 1.14, BRZ)])]
    br.append(grp("posts", [cyl("end", [.68, 1.17, .9], .06, 2.34, BRZ, mirror="xz"),
                            cyl("mid", [R-.04, 1.17, 0], .045, 2.34, BRZ, mirror="x")]))
    gl.append(side("glass", [tube("t", R-.025, R-.045, .24, 2.32, GL_D)]))
    wb.append(cyl("spindle", [0, 1.17, 0], .06, 2.31, BRZ))
    for a in (45, 135, 225, 315):
        a_ = [frame("f", .03, .99, .06, 2.24, .085, -.025, .025, BRZ), slab("kick", .82, .13, .34, -.02, .02, BRZ, x=.5),
              slab("h1", .9, 1.02, 1.05, .03, .07, ABRASS, x=.5), slab("h2", .9, 1.13, 1.16, .03, .07, ABRASS, x=.5),
              slab("h1s", .04, 1.0, 1.18, .0, .06, ABRASS, x=.12), slab("h2s", .04, 1.0, 1.18, .0, .06, ABRASS, x=.9)]
        wb.append(grp(f"wing{a}", a_, rotate=[0, a, 0]))
        wg.append(grp(f"pane{a}", [slab("g", .82, .32, 2.17, -.006, .006, GL_D, x=.51)], rotate=[0, a, 0]))
    return made("Mass: a revolving door: a round bronze drum head with two bright lips and a ceiling, curved glazed side walls with posts and rails, a floor ring; four glazed wings with push bars on a spindle, turning as one.",
                "revolving_door", ["rotating door", "hotel door", "turning door"], [("Bronze", br), ("Glass", gl), ("Bronze_wing", wb), ("Glass_wing", wg)], mount="opening", setting=("town",),
                mats={"Bronze_wing": BRZM, "Glass_wing": CLEAR},
                parts={"wings": {"layers": ["Bronze_wing", "Glass_wing"], "joint": "spin", "pivot": [0, 0, 0], "axis": [0, 1, 0]}}, cut=cut("rect", 0, 2.16, 2.5))


@design("architecture/doors/entrance_arch")
def entrance_arch():
    li, gr, br, gl, la = [], [], [], [], []
    hw, ys = 1.7, 3.25
    li += [slab("front", 6.2, 0, 5.75, -.4, .3, LIME), slab("frieze", 6.2, 5.55, 5.75, -.45, .36, LIME), slab("cornice", 6.2, 5.93, 6.15, -.55, .55, LIME),
           slab("bed", 6.2, 5.74, 5.95, -.45, .38, LIME),
           box("dentil", [0, 5.82, .39], [.13, .15, .12], LIME, repeat=lin(27, sx=.2285)),
           round_arch("splay", 0, -.1, ys, hw+.34, .14, .9, LIME_D, mode="sub"), round_arch("step2", 0, -.1, ys, hw+.17, -.02, .9, LIME, mode="sub"),
           round_arch("hole", 0, -.1, ys, hw, -.9, .9, LIME_D, mode="sub"),
           grp("roll", [zring("r", [0, ys, .3], hw+.43, .055, LIME), slab("up", 6, ys, 7, .0, .6, LIME, mode="intersect")]),
           poly("key", [(-.14, ys+hw-.08), (.14, ys+hw-.08), (.26, 5.6), (-.26, 5.6)], .1, .48, LIME),
           poly("key_face", [(-.07, ys+hw-.12), (.07, ys+hw-.12), (.13, 5.62), (-.13, 5.62)], .2, .53, LIME),
           box("course", [0, 2.75, .3], [6.4, .012, .012], LIME_D, mode="seam", blend=.012, repeat=lin(ny=7, sy=.55))]
    gr.append(grp("plinth", [slab("p", .98, 0, 1.15, -.45, .38, GRANITE, x=2.6), slab("c", 1.0, 1.13, 1.22, -.46, .4, GRANITE, x=2.6)], mirror="x"))
    z = -.2
    br += [grp("frame", [round_arch("o", 0, 0, ys, hw+.02, z-.07, z+.07, BRZ), round_arch("i", 0, -.2, ys, hw-.09, z-.3, z+.3, BRZ, mode="sub")]),
           slab("transom", 3.3, 2.62, 2.74, z-.07, z+.08, BRZ), slab("lintel", 3.3, 3.16, ys+.06, z-.07, z+.08, BRZ), slab("panel", 3.3, 2.72, 3.18, z-.05, z+.02, BRZ_D),
           grp("panel_orn", [sunrise("sb", [0, 2.78, 0], .36, z, z+.07, ABRASS)]),
           grp("mull", [slab("m", .12, 0, 2.66, z-.07, z+.08, BRZ, x=.52), slab("j", .1, 0, 2.66, z-.07, z+.08, BRZ, x=1.6)], mirror="x"),
           # fan light: spokes and two rings
           grp("spokes", [grp(f"s{a}", [slab("s", .04, .3, hw-.05, z-.025, z+.025, ABRASS)], rotate=[0, 0, a]) for a in (-67.5, -45, -22.5, 0, 22.5, 45, 67.5)], at=[0, ys, 0]),
           grp("rings", [zring("a", [0, ys, z], .42, .03, ABRASS), zring("b", [0, ys, z], 1.08, .025, ABRASS), slab("up", 4, ys, 6, z-.2, z+.2, ABRASS, mode="intersect")])]
    gl.append(grp("fan", [round_arch("g", 0, 3.2, ys, hw-.05, z-.015, z-.003, GL_D)]))
    layers, mats, parts = [], {}, {}
    for i, (nm, cx) in enumerate((("left", -1.06), ("mid", 0), ("right", 1.06))):
        w = .9 if i == 1 else .96
        a, g = leaf_door(cx-w/2, cx+w/2, .02, 2.62, z, t=.09, rails=(1.05, 1.17), upr=(-.14, .14), kick=.4, handle=cx+(.32 if i < 2 else -.32))
        layers += [("Bronze_"+nm, a), ("Glass_"+nm, g)]; mats.update({"Bronze_"+nm: BRZM, "Glass_"+nm: CLEAR})
        parts["door_"+nm] = hinge(["Bronze_"+nm, "Glass_"+nm], round(cx+(-w/2 if i < 2 else w/2), 3), z)
    for i, x in enumerate((-2.55, 2.55)):
        br.append(slab(f"lback{i}", .18, 2.15, 3.05, .28, .35, BRZ, x=x))
        br += [slab(f"lcap{i}{j}", .26, y, y+.1, .32, .54, BRZ, x=x) for j, y in enumerate((2.2, 2.9))]
        la.append(cyl(f"lamp{i}", [x, 2.6, .44], .085, .62, CREAM))
    return made("Mass: a limestone front with square ends and a dentilled cornice, a deep stepped round arch with a tall keystone on granite plinths; bronze doorway with a sunburst band, a glazed fan of spokes and rings over three hinged glazed doors; two wall lamps.",
                "entrance", ["arched entrance", "building entrance", "bronze doors", "doorway", "station entrance"],
                [("Limestone", li), ("Granite", gr), ("Bronze", br), ("Glass", gl), ("Lamp", la)] + layers, setting=TOWN, mats=mats, parts=parts)


# ================================================================ street
@design("architecture/street/arcade_deco")
def arcade():
    li, gr, br, gl = [], [], [], []
    W, ys, hw = 3.5, 3.0, 1.22
    gr.append(slab("floor", W, 0, .14, -1.25, 1.25, "#8b8c8a"))
    li += [grp("front", [slab("wall", W, .12, 4.75, .55, 1.0, LIME),
                         round_arch("open", 0, 0, ys, hw, .0, 1.6, LIME_D, mode="sub")]),
           grp("piers", [slab("base", .56, .12, .5, .49, 1.08, LIME, x=W/2-.25), slab("pil", .3, .5, 4.35, .95, 1.07, LIME, x=W/2-.14),
                         slab("imp", .56, ys-.14, ys+.06, .5, 1.09, LIME, x=W/2-.25)], mirror="x"),
           grp("arch_roll", [zring("r", [0, ys, 1.0], hw+.1, .07, LIME), slab("up", W, ys, 6, .5, 1.3, LIME, mode="intersect")]),
           poly("key", [(-.1, ys+hw-.05), (.1, ys+hw-.05), (.18, 4.62), (-.18, 4.62)], .9, 1.12, LIME),
           slab("bed", W, 4.45, 4.62, .52, 1.09, LIME), slab("cornice", W, 4.82, 5.0, .48, 1.2, LIME), slab("neck", W, 4.73, 4.84, .52, 1.05, LIME),
           box("dentil", [0, 4.68, 1.04], [.13, .14, .1], LIME, repeat=lin(14, sx=.25)),
           slab("back", W, .12, 4.75, -1.15, -.75, LIME), slab("back_cap", W, 4.73, 4.9, -1.2, -.7, LIME),
           slab("lid", W, 4.45, 4.7, -.8, .6, LIME_D),
           grp("back_pil", [slab("p", .3, .12, 4.46, -.78, -.62, LIME, x=W/2-.14)], mirror="x"),
           round_arch("niche", 0, .9, 3.0, .85, -.9, -.6, LIME_D, mode="sub")]
    br += [grp("window", [round_arch("o", 0, .88, 3.0, .87, -.9, -.78, BRZ), round_arch("i", 0, .98, 3.0, .77, -1.0, -.7, BRZ, mode="sub")]),
           bars("bars", 1.56, .95, 3.02, 2, 3, .045, -.875, -.82, BRZ), slab("spring", 1.56, 2.98, 3.06, -.88, -.81, BRZ),
           grp("fan", [grp(f"s{a}", [slab("s", .04, 0, .8, -.875, -.82, BRZ)], rotate=[0, 0, a]) for a in (-45, 0, 45)], at=[0, 3.0, 0])]
    gl.append(round_arch("g", 0, .95, 3.0, .8, -.89, -.87, GL_D))
    return made("Mass: one 3.5 m bay of an arcade with square cut ends: half piers with pilasters and impost blocks, a round arch with roll and keystone, a dentilled cornice; behind, a back wall with a blind arched bronze window, a ceiling and a granite floor.",
                "arcade", ["arches", "colonnade", "loggia", "covered walk", "arcade bay"], [("Limestone", li), ("Bronze", br), ("Glass", gl), ("Granite", gr)], setting=TOWN)


@design("architecture/street/canopy_fan")
def canopy():
    br, gl = [], []
    front = lambda n, c, y0=-.5: slab("front", 5, y0, 2, 0, 3, c, mode="intersect")
    def cone(n, g, y, c, **k): return lathed(n, [(2.0+g, y), (1.3+g*.7, y+.23), (.4+g*.3, y+.47), (.12, y+.52)], c, **k)
    gl.append(grp("glass", [cone("o", 0, .2, GL), cone("i", 0, .17, GL, mode="sub"), front("f", GL)]))
    br.append(grp("ribs", [cone("o", .02, .235, BRZ), cone("i", -.02, .14, BRZ, mode="sub"),
                           grp("spokes", [box("s", [0, .5, 0], [.06, 1.4, 2.1], BRZ)], repeat=rad(16, 1.05), mode="intersect"), front("f", BRZ)]))
    def half(n, r, ri, y0, y1, c, **k): return grp(n, [cyl("o", [0, (y0+y1)/2, 0], r, y1-y0, c), cyl("i", [0, (y0+y1)/2, 0], ri, y1-y0+.3, c, mode="sub"), front("f", c)], **k)
    br += [half("fascia", 2.04, 1.93, .02, .24, BRZ), half("lip_hi", 2.1, 1.93, .21, .27, ABRASS), half("lip_lo", 2.09, 1.93, 0, .05, ABRASS),
           half("mid_ring", 1.34, 1.27, .42, .47, BRZ),
           grp("flutes", [grp("o", [box("f", [0, .125, 0], [.045, .13, .05], ABRASS)], repeat=rad(56, 2.045)), front("f", ABRASS)]),
           grp("boss", [lathed("b", [(.55, .52), (.55, .66), (.42, .7), (.36, .76), (.14, .82), (.04, .9)], BRZ), front("f", BRZ)]),
           slab("wall_band", 4.2, .02, .3, 0, .09, BRZ), slab("wall_plate", 1.3, .28, 1.5, 0, .07, BRZ),
           sunrise("wall_fan", [0, .78, 0], .64, .05, .13, ABRASS),
           grp("ties", [bar("rod", (1.85, .22), (.6, 1.4), .05, .05, BRZ, z=.05), ball("eye", [.6, 1.4, .05], .14, BRZ)], mirror="x")]
    return made("Mass: a half-round fan canopy for over a door: a shallow cone of glass on sixteen bronze ribs, a fluted fascia with bright lips, a half boss at the root, a back band and fanned plate on the wall and two tie rods.",
                "canopy", ["glass awning", "marquise", "door canopy", "awning", "porch roof"], [("Bronze", br), ("Glass", gl)], mount="wall", setting=TOWN)


@design("architecture/street/street_sunburst_gate")
def sun_gate():
    li, gr, br = [], [], []
    px, ys, hw = 2.05, 2.2, 1.6
    gr.append(grp("feet", [slab("g", .95, 0, .85, -.44, .44, GRANITE, x=px), slab("c", 1.0, .83, .9, -.47, .47, GRANITE, x=px)], mirror="x"))
    li.append(grp("pylons", [slab("shaft", .82, .88, 4.95, -.37, .37, LIME, x=px), slab("s1", .92, 4.55, 4.72, -.43, .43, LIME, x=px),
                             slab("s2", .66, 4.94, 5.15, -.31, .31, LIME, x=px), slab("s3", .46, 5.14, 5.32, -.23, .23, LIME, x=px),
                             grp("flutes", [box("g", [px-.17, 2.2, .37], [.07, 2.2, .09], LIME_D, mode="sub", repeat=lin(3, sx=.17), mirror="z")])], mirror="x"))
    li += [grp("span", [slab("b", 3.3, ys-.2, 4.35, -.25, .25, LIME), round_arch("open", 0, 0, ys, hw, -.6, .6, LIME_D, mode="sub"),
                        slab("field", 3.0, 3.9, 4.26, .19, .5, LIME_D, mode="sub"), slab("field_b", 3.0, 3.9, 4.26, -.5, -.19, LIME_D, mode="sub")]),
           slab("coping", 3.3, 4.34, 4.52, -.33, .33, LIME),
           grp("archivolt", [zring("r", [0, ys, .25], hw+.09, .06, LIME), slab("up", 4, ys, 6, 0, .6, LIME, mode="intersect")], mirror="z"),
           grp("imposts", [slab("i", .26, ys-.14, ys+.04, -.31, .31, LIME, x=hw+.05)], mirror="x")]
    for s in (1, -1):
        for d_ in (False, True):
            li.append(chevrons(f"lat{s}{int(d_)}", 3.0, 3.88, .375, .36, .045, *sorted((s*.18, s*.25)), LIME, down=d_, ylim=(0, .4)))
    br.append(grp("spandrels", [sunrise("sb", [1.6, 3.68, 0], .52, .22, .29, ABRASS, (-105, -125, -145, -165)),
                                disc("d", [1.6, 3.68, .27], .12, .06, ABRASS)], mirror="xz"))
    br.append(grp("plaques", [grp("p", [slab("back", .46, 3.75, 4.45, .34, .41, BRZ, x=px), sunrise("s", [px, 3.90, 0], .44, .39, .46, ABRASS, (-24, 0, 24))], mirror="z")], mirror="x"))
    return made("Mass: a garden gate arch: two stepped, fluted limestone pylons on granite feet, a round arch between them with a roll, gilt sunbursts in the spandrels, a crossed lattice frieze on both faces under a coping, a bronze fan plaque on each pylon.",
                "gate_arch", ["garden arch", "archway", "gateway", "entrance arch", "park gate"], [("Limestone", li), ("Granite", gr), ("Bronze", br)], setting=("town", "garden"))


@design("architecture/street/street_station_canopy")
def station():
    li, gr, cu, br = [], [], [], []
    W, ys, hw, zf = 4.0, 2.3, 1.55, 1.3
    gr.append(slab("platform", W, 0, .18, -1.75, 1.75, "#8b8c8a"))
    li.append(grp("arcades", [grp("wall", [slab("w", W, .16, 4.2, zf-.25, zf+.25, LIME), round_arch("open", 0, 0, ys, hw, 0, 2.5, LIME_D, mode="sub")]),
                              grp("piers", [slab("base", .55, .16, .55, zf-.31, zf+.31, LIME, x=W/2-.25), slab("imp", .55, ys-.15, ys+.05, zf-.31, zf+.31, LIME, x=W/2-.25)], mirror="x"),
                              grp("roll", [zring("r", [0, ys, zf+.25], hw+.1, .065, LIME), slab("up", W, ys, 6, zf, zf+.6, LIME, mode="intersect")]),
                              poly("key", [(-.1, ys+hw-.05), (.1, ys+hw-.05), (.16, 4.15), (-.16, 4.15)], zf, zf+.34, LIME),
                              slab("cornice", W, 4.18, 4.34, zf-.3, zf+.42, LIME),
                              box("dentil", [0, 4.07, zf+.27], [.14, .16, .1], LIME, repeat=lin(16, sx=.25))], mirror="z"))
    R, rise = 1.85, .75; yc = 4.32+rise-R
    def barrel(n, g, c, L=W): return grp(n, [cyl("o", [0, yc, 0], R+g, L, c, axis="x"), slab("clip", L+.1, 4.32, 7, -1.62, 1.62, c, mode="intersect")])
    cu += [grp("shell", [barrel("o", 0, COP), cyl("in", [0, yc, 0], R-.09, W+.4, COP_D, axis="x", mode="sub")]),
           grp("seams", [barrel("o", .035, COP_D), box("cuts", [0, 4.9, 0], [.06, 1.4, 3.6], COP_D, repeat=lin(4, sx=1.0), mode="intersect"), cyl("in", [0, yc, 0], R-.02, W+.4, COP_D, axis="x", mode="sub")])]
    br.append(grp("eave", [slab("g", W, 4.32, 4.4, 1.58, 1.68, BRZ)], mirror="z"))
    return made("Mass: one 4 m bay of a platform roof with square cut ends: on each side a round stone arch between half piers, keystone and dentilled cornice; over both a seamed green copper barrel roof; a granite platform slab.",
                "canopy", ["platform roof", "station roof", "railway shelter", "covered platform"], [("Limestone", li), ("Granite", gr), ("Copper", cu), ("Bronze", br)], setting=("town",))


@design("architecture/buildings/portico_deco")
def portico():
    li, br, gl = [], [], []
    y0 = .66
    li += [slab(f"step{i}", 8.4-.5*i, .22*i, .22*(i+1)+.005, -2.3+.14*i, 2.3-.25*i, LIME) for i in range(3)]
    H = 3.9
    def column(x):
        return grp(f"col{x}", [slab("base", .84, 0, .14, -.42, .42, LIME), cyl("torus", [0, .2, 0], .39, .14, LIME, round=1),
                               grp("shaft", [lathe("s", [0, .25+(H-.55)/2, 0], [[.34, -(H-.55)/2], [.325, 0], [.29, (H-.55)/2]], LIME),
                                             grp("fl", [cyl("f", [0, 0, 0], .045, H-.85, LIME_D)], at=[0, .25+(H-.55)/2, 0], repeat=rad(16, .345), mode="sub")]),
                               lathed("echinus", [(.29, H-.32), (.3, H-.27), (.4, H-.14)], LIME), slab("abacus", .86, H-.16, H, -.43, .43, LIME)], at=[x, y0, 1.15])
    li += [column(x) for x in (-3.2, -1.15, 1.15, 3.2)]
    top = y0+H
    li += [slab("arch", 7.4, top-.01, top+.42, -1.7, 1.55, LIME), slab("band", 7.5, top+.4, top+.5, -1.75, 1.6, LIME),
           slab("frieze", 7.4, top+.48, top+.95, -1.7, 1.52, LIME),
           grp("tri", [box("t", [0, top+.72, 1.53], [.07, .36, .09], LIME_D, repeat=lin(3, sx=.12))], mode="sub", repeat=lin(8, sx=.966)),
           slab("cornice", 7.9, top+.93, top+1.15, -1.9, 1.8, LIME), slab("cornice_hi", 8.0, top+1.13, top+1.22, -1.95, 1.85, LIME),
           grp("parapet", [slab("o", 7.4, top+1.2, top+1.5, -1.7, 1.5, LIME), slab("i", 6.8, top+1.26, top+2, -1.4, 1.2, LIME_D, mode="sub")]),
           grp("wall", [slab("w", 7.0, y0-.02, top+.02, -1.65, -1.2, LIME)] + [slab(f"o{i}", 1.16, y0, y0+2.75, -2, 0, LIME_D, x=x, mode="sub") for i, x in enumerate((-2.17, 0, 2.17))]),
           grp("antae", [slab("a", .5, y0, top, -1.25, -1.05, LIME, x=3.25), slab("b", .5, y0, top, -1.25, -1.05, LIME, x=1.15)], mirror="x"),
           slab("course", 7.0, y0+2.95, y0+3.1, -1.25, -1.1, LIME)]
    layers, mats, parts = [], {}, {}
    for i, (nm, x) in enumerate((("left", -2.17), ("mid", 0), ("right", 2.17))):
        br.append(grp(f"frame{i}", [frame("f", x-.64, x+.64, y0-.1, y0+2.81, .09, -1.3, -1.17, BRZ), slab("t", 1.14, y0+2.2, y0+2.29, -1.3, -1.2, BRZ, x=x),
                                    bars("b", 1.1, y0+2.28, y0+2.73, 4, 0, .035, -1.27, -1.22, BRZ, at=[x, 0, 0])]))
        gl.append(slab(f"g{i}", 1.12, y0+2.28, y0+2.74, -1.255, -1.24, GL_D, x=x))
        a, g = leaf_door(x-.55, x+.55, y0, y0+2.2, -1.26, t=.11, rails=(y0+1.0, y0+1.12), upr=(-.15, .15), kick=.42, handle=x+.38)
        layers += [("Bronze_"+nm, a), ("Glass_"+nm, g)]; mats.update({"Bronze_"+nm: BRZM, "Glass_"+nm: CLEAR})
        parts["door_"+nm] = hinge(["Bronze_"+nm, "Glass_"+nm], round(x-.55, 3), -1.26, y0)
    return made("Mass: a limestone portico: three steps, four fluted columns with plain capitals, an architrave, a frieze of triple grooves, a deep cornice and low parapet; behind, a wall with antae and three hinged glazed bronze doors under barred transoms.",
                "portico", ["porch", "temple front", "colonnade", "bank front", "column entrance"],
                [("Limestone", li), ("Bronze", br), ("Glass", gl)] + layers, setting=TOWN, mats=mats, parts=parts)


# ================================================================ bridge, monument, roof, capital
@design("architecture/bridges/pier_viaduct")
def pier():
    li, gr = [], []
    gr.append(slab("footing", 2.55, 0, .25, -1.55, 1.55, GRANITE))
    li += [slab("plinth", 2.3, .23, .8, -1.4, 1.4, LIME), slab("plinth2", 2.1, .78, .98, -1.28, 1.28, LIME),
           slab("shaft", 1.8, .95, 5.2, -1.05, 1.05, LIME),
           grp("haunch", [slab("b", 5.4, 3.1, 5.2, -.9, .9, LIME), grp("cut", [cyl("c", [2.7, 3.1, 0], 1.8, 2.4, LIME_D, axis="z")], mode="sub", mirror="x"),
                          slab("below", 8, 0, 3.1, -2, 2, LIME_D, mode="sub")]),
           grp("lugs", [slab("l", .32, 4.62, 5.2, -1.02, 1.02, LIME, x=2.54)], mirror="x"),
           slab("deck", 6.0, 5.15, 5.6, -1.45, 1.45, LIME), slab("floor", 6.0, 5.58, 5.66, -1.2, 1.2, "#aaa294"),
           grp("parapet", [slab("p", 6.0, 5.58, 6.2, 1.18, 1.42, LIME), slab("cap", 6.0, 6.18, 6.3, 1.13, 1.48, LIME), slab("drip", 6.0, 5.3, 5.4, 1.4, 1.5, LIME)], mirror="z"),
           grp("ribs", [box("r", [0, 3.0, 1.08], [.17, 3.9, .16], LIME, repeat=lin(3, sx=.48))], mirror="z"),
           grp("rib_cap", [slab("a", 1.55, 4.88, 5.02, -1.17, 1.17, LIME), slab("b", 1.8, 5.0, 5.18, -1.24, 1.24, LIME)]),
           box("course", [0, 2.875, 0], [8, .012, 3], LIME_D, mode="seam", blend=.015, repeat=lin(ny=4, sy=.75)),
           box("joint", [0, 5.95, 1.3], [.012, .7, .4], LIME_D, mode="seam", blend=.015, repeat=lin(3, sx=2.0))]
    return made("Mass: a viaduct pier with 6 m of deck, ends cut square: a granite footing and stepped plinth, a shaft with three raised ribs on each face under a stepped head, round haunches sweeping out to the deck, a deck with coped parapets.",
                "pier", ["viaduct", "bridge pier", "bridge support", "overpass", "aqueduct pier"], [("Limestone", li), ("Granite", gr)], setting=("town", "road"))


@design("architecture/monuments/street_statue_plinth")
def plinth():
    li, gr, br = [], [], []
    gr += [slab("b1", 1.2, 0, .14, -.6, .6, GRANITE), slab("b2", 1.04, .12, .28, -.52, .52, GRANITE)]
    def cham(n, a, y0, y1, c): return grp(n, [slab("s", 2*a, y0, y1, -a, a, c), box("x", [0, (y0+y1)/2, 0], [2.6*a, y1-y0+.02, 2.6*a], c, rotate=[0, 45, 0], mode="intersect")])
    li += [cham("foot", .45, .27, .38, LIME), cham("die", .37, .36, 1.14, LIME), cham("neck", .41, 1.1, 1.17, LIME), cham("cap", .5, 1.16, 1.3, LIME), cham("top", .43, 1.29, 1.42, LIME),
           grp("flutes", [four("f", [box("g", [0, .75, .37], [.06, .62, .07], LIME_D, round=.4, repeat=lin(4, sx=.14))])[i] for i in (1, 2, 3)], mode="sub"),
           grp("side_fl", [box("g", [0, .75, .37], [.06, .62, .07], LIME_D, round=.4, repeat=lin(2, sx=.48))], mode="sub")]
    br += [slab("plaque", .34, .46, 1.04, .35, .39, BRZ), slab("top", .26, 1.02, 1.08, .35, .385, BRZ),
           sunrise("fan", [0, .62, 0], .30, .375, .42, ABRASS, (-36, -18, 0, 18, 36)),
           slab("foot", .3, .5, .55, .37, .42, ABRASS)]
    return made("Mass: a statue plinth: two granite steps, a chamfered limestone die fluted on the sides and back with a bronze fan plaque in front, a stepped cap with a flat top for the statue.",
                "plinth", ["pedestal", "statue base", "statue plinth", "monument base"], [("Granite", gr), ("Limestone", li), ("Bronze", br)], mount="ground", setting=("town", "garden"))


@design("architecture/roofs/roof_spire_finial")
def spire():
    cu, br = [], []
    def octo(n, a, y0, y1, c, **k):
        return grp(n, [slab("s", 2*a, y0, y1, -a, a, c), box("x", [0, (y0+y1)/2, 0], [2.6*a, y1-y0+.02, 2.6*a], c, rotate=[0, 45, 0], mode="intersect")], **k)
    tiers = [(1.25, 0, 1.55), (1.0, 1.5, 2.35), (.77, 2.3, 3.05), (.56, 3.0, 3.65), (.38, 3.6, 4.15), (.24, 4.1, 4.55)]
    for i, (a, y0, y1) in enumerate(tiers):
        h = y1-y0
        cu += [octo(f"tier{i}", a, y0, y1, COP), octo(f"ledge{i}", a+.05, y1-.07, y1, COP_D)]
        g = a*.55
        # a gable on each face and two grooves beside the middle
        cu.append(grp(f"gables{i}", [poly(f"g{j}", [(-g*.6, y1-.1), (g*.6, y1-.1), (0, y1+h*.32)], -a-.01, a+.01, COP) for j in (0,)]))
        cu.append(grp(f"gables_s{i}", [poly("g", [(-g*.6, y1-.1), (g*.6, y1-.1), (0, y1+h*.32)], -a-.01, a+.01, COP)], rotate=[0, 90, 0]))
        br.append(grp(f"fins{i}", [four("f", [box("f", [0, y0+h*.45, a], [a*.09, h*.8, a*.13], BRZ, repeat=lin(2, sx=a*.34))])[j] for j in range(4)]))
    br.append(grp("buttresses", four("b", [grp("pair", [slab("a", .17, 0, 1.6, 1.2, 1.38, BRZ, x=.34), slab("t", .11, 1.58, 1.78, 1.2, 1.33, BRZ, x=.34)], mirror="x")])))
    cu += [lathed("base", [(.25, 4.5), (.2, 4.75), (.12, 4.85), (.16, 4.93), (.09, 5.02), (.015, 6.4)], COP_D)]
    br.append(ball("knob", [0, 5.02, 0], .26, BRZ))
    return made("Mass: a setback spire: six weathered copper octagonal tiers, each with a ledge, pointed gables on its four faces and upright bronze fins; tall bronze buttress fins round the foot, a knob and a long copper needle.",
                "spire", ["finial", "tower top", "skyscraper crown", "pinnacle", "roof spire"], [("Copper", cu), ("Bronze", br)], mount="roof", setting=("town",))


@design("architecture/orders/capital_bronze_scroll")
def capital():
    lo, hi, y0, y1 = .25, .36, .17, .72
    th = math.degrees(math.atan((hi-lo)/(y1-y0))); H = math.hypot(hi-lo, y1-y0)
    br = [slab("neck", .48, 0, .13, -.24, .24, BRZ), slab("collar", .58, .1, .15, -.29, .29, ABRASS, round=.5), slab("collar2", .53, .14, .18, -.265, .265, BRZ),
          frustum("bell", 4, lo, hi, y0, y1, BRZ_D),
          slab("abacus_lo", .82, .71, .77, -.41, .41, BRZ), slab("abacus", .9, .76, .86, -.45, .45, BRZ), slab("abacus_lip", .93, .83, .87, -.465, .465, ABRASS)]
    br += [grp(f"tablet{t}", [slab("t", .13, .75, .88, .42, .485, ABRASS)], rotate=[0, t, 0]) for t in (0, 90, 180, 270)]
    def pointed(n, x, w, top, z, c, b, **k):
        return almond(n, [x, top-b, (z-.02)/2], w, b, z+.02, c, **k)
    def arch_leaf(n, x, w, h):
        return grp(n, [pointed("o", x, w, h, .028, ABRASS, h*.65), grp("i", [pointed("i", x, w-.022, h-.045, .2, ABRASS, h*.65)], mode="sub"), pointed("vein", x, .016, h*.6, .02, ABRASS, h*.35)])
    orn = [arch_leaf("a0", 0, .08, .24), grp("a", [arch_leaf("a1", .165, .075, .21)], mirror="x"),
           pointed("tall", 0, .05, .54, .035, ABRASS, .17), pointed("rib", 0, .014, .52, .05, BRZ, .15),
           grp("side", [bar("s", (.06, .22), (.13, .4), .035, .05, ABRASS, z=0, ext=.02), bar("s2", (.13, .4), (.24, .5), .03, .05, ABRASS, z=0, ext=.02),
                        pointed("tip", .095, .024, .53, .025, ABRASS, .12)], mirror="x")]
    face = lambda n: grp(n, [grp("tilt", orn, at=[0, y0, lo], rotate=[round(th, 3), 0, 0])])
    br += [grp("faces_fb", [face("front")], mirror="z"), grp("faces_lr", [grp("turn", [face("side")], rotate=[0, 90, 0])], mirror="x")]
    corner = [grp("volute", [disc("d", [0, 0, 0], .105, .07, BRZ), zring("rim", [0, 0, .035], .088, .017, ABRASS), zring("coil", [-.012, -.008, .035], .05, .014, ABRASS),
                              ball("eye", [-.018, -.012, .035], .045, ABRASS)], at=[.5, .6, 0]),
              bar("stalk", (.33, .3), (.43, .66), .055, .07, ABRASS, ext=.02), bar("top", (.38, .7), (.51, .705), .045, .08, ABRASS)]
    br.append(grp("corners", [grp("corner", corner, rotate=[0, -45, 0])], mirror="xz"))
    return made("Mass: a bronze capital: a square necking with a bright collar, a flaring square bell with pointed-arch leaves, a tall ridged leaf and angular fern fronds on every face, a two-step square abacus with a lip and tablets, a tight volute under every corner.",
                "capital", ["column top", "column capital", "scroll capital", "pillar head"], [("Bronze", br)], mount="surface", setting=("town", "palace"), style=("ornate",))


def write(name):
    path, f = D[name]
    cdir = ROOT / "art_deco" / path / "candidates"; cdir.mkdir(exist_ok=True)
    about, tags, layers = f()
    about = about.replace(" (ad_a3)", "")
    mine = [p for p in sorted(cdir.glob("c*.json")) if MARK in p.read_text(encoding="utf-8")]
    out = mine[0] if mine else cdir / f"c{max([int(p.stem[1:]) for p in cdir.glob('c*.json')], default=0)+1:02d}.json"
    text = json.dumps({"about": about+MARK, "tags": tags, "layers": layers})
    if not out.exists() or out.read_text(encoding="utf-8") != text:
        out.write_text(text, encoding="utf-8")
    print(f"art_deco/{path}:{out.stem}")


if __name__ == "__main__":
    for n in sys.argv[1:] or D:
        write(n)
