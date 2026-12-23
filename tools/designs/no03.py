"""NO03: Norse mail shirt, knife and sheath, spike lamp, comb and case, oval brooches, hammer pendant, ring brooch, fire steel.
Usage: python tools/designs/no03.py [type ...]   (writes candidates/c01.json)"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools/designs"))
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from no02 import plait

TYPES = {}
def design(path):
    def f(fn): TYPES[path.split("/")[-1]] = (path, fn); return fn
    return f
def tags(is_, mount, layers, **k): return {"schema": 1, "is": is_, "mount": mount, "setting": k.pop("setting", ["home"]), "layers": layers, **k}
def mat(m, **k): return {"material": m, **k}
def M(n, shapes, rough=.4, metal=.85): return L(n, shapes, rough, metal)
R4 = lambda v: [round(x, 4) for x in v]
def tube(n, a, b, r, c, **k): return {"name": n, "brush": "cylinder", "from": R4(a), "to": R4(b), "radius": r, "color": c, "blend": 0, "round": k.pop("round", 1), **k}
def torus(n, at, R, r, c, axis="z", **k): return {"name": n, "preset": "torus", "at": R4(at), "major": R, "minor": r, "axis": axis, "color": c, "blend": 0, **k}
def spline(n, pts, c, **k): return {"name": n, "points": [R4(p) for p in pts], "color": c, "blend": 0, "curvature": 1, **k}
def disc(n, x, y, z, a, b, t, c, **k): return S("cylinder", n, [round(x, 4), round(y, 4), round(z, 4)], [2*a, t, 2*b], c, axis="z", **k)
def bar(n, a, b, w, d, c, z=0, **k):
    dx, dy = b[0]-a[0], b[1]-a[1]
    return box(n, R4([(a[0]+b[0])/2, (a[1]+b[1])/2, z]), [round(math.hypot(dx, dy)+w*.6, 4), w, d], c, rotate=[0, 0, round(math.degrees(math.atan2(dy, dx)), 2)], **k)
def poly(n, pts, d, c, z=0, **k):
    """Convex outline (counter-clockwise, xy) pushed out to depth d: a box clipped by one half space per edge."""
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]; W = 2*max(max(xs)-min(xs), max(ys)-min(ys))
    kids = [box("blank", [(max(xs)+min(xs))/2, (max(ys)+min(ys))/2, 0], [max(xs)-min(xs), max(ys)-min(ys), d], c)]
    for i, (a, b) in enumerate(zip(pts, pts[1:]+pts[:1])):
        dx, dy = b[0]-a[0], b[1]-a[1]; l = math.hypot(dx, dy); nx, ny = dy/l, -dx/l
        kids.append(box(f"edge{i}", R4([(a[0]+b[0])/2-nx*W/2, (a[1]+b[1])/2-ny*W/2, 0]), [round(W, 4), round(2*W, 4), d+.2], c, rotate=[0, 0, round(math.degrees(math.atan2(ny, nx)), 3)], mode="intersect"))
    return grp(n, kids, at=(0, 0, z), **k)


# ---------------------------------------------------------------- folded mail shirt
@design("armour/mail_folded")
def mail_folded():
    MAIL, HOLE, EDGE = "#8b929a", "#40454b", "#666d74"
    LEA, LEA_D = "#8a4f2c", "#5f341d"
    P = .0215
    H, K = .108, .9
    R = H/2*K
    def links(n, W, D, yc, zc):
        """Rows of slanted link holes running along x, laid round the whole fold: up the back roll, over the top, down the front roll."""
        flat = D-2*R; arc = R*math.radians(115); total = flat+2*arc; m = int(total/P)
        out = []
        for i in range(m+1):
            t = (total-m*P)/2+i*P
            if t < arc: th = -115+math.degrees(t/R); base = -flat/2
            elif t <= arc+flat: th = 0; base = -flat/2+(t-arc)
            else: th = math.degrees((t-arc-flat)/R); base = flat/2
            a = math.radians(th); o = i % 2
            nx = int((W-2*R)/P)+1
            hole = S("sphere", "h", [0, 0, 0], [.019, .013, .0105], HOLE, rotate=[0, 36 if o else -36, 0], repeat=lin(nx, 1, 1, P, 0, 0))
            out.append(grp(f"{n}{i}", [hole], at=R4([(o-.5)*P*.5, yc+(R+.001)*math.cos(a), zc+base+(R+.001)*math.sin(a)]), rotate=[round(th, 2), 0, 0], mode="sub"))
        return out
    def ends(n, W, D, yc, zc):
        nz = int((D-2*R)/P)+1
        return [grp(f"{n}{o}", [S("sphere", "h", [0, 0, 0], [.012, .0105, .019], HOLE, rotate=[36 if o else -36, 0, 0], repeat=lin(1, 1, nz, 0, 0, P))],
                    at=R4([W/2+.001, yc+(o-.5)*P, zc+(o-.5)*P*.5]), mode="sub") for o in (0, 1)]
    def fold(n, W, D, yc, zc):
        return ([box(n, [0, yc, zc], [W, H, D], MAIL, round=K)] + links(n+"_row", W, D, yc, zc) + ends(n+"_end", W, D, yc, zc)
                + [box(n+"_sheets_r", [W/2, yc, zc], [.04, .011, D-.07], HOLE, mode="sub", round=.5), box(n+"_sheets_l", [-W/2, yc, zc], [.04, .011, D-.07], HOLE, mode="sub", round=.5)])
    low = fold("lower", .50, .40, H/2, 0)
    y0 = H-.006
    up = fold("upper", .47, .34, y0+H/2, -.025)
    top = y0+H
    zn = -.165
    up += [disc_y("neck_floor", 0, top, zn, .082, .03, HOLE, mode="sub")]
    def front_half(n, ro, ri, y, h, c, **k):
        return grp(n, [cyl("o", [0, y, zn], ro, h, c, round=.45), cyl("i", [0, y, zn], ri, h+.1, c, mode="sub"),
                       box("front", [0, y, zn+.25], [.6, 1, .5], c, mode="intersect")])
    lea = [front_half("collar", .112, .078, top+.004, .028, LEA),
           front_half("stitch", .097, .092, top+.018, .008, LEA_D),
           grp("ends", [cyl("cap", [.095, top+.004, zn], .0168, .028, LEA, round=.45)], mirror="x")]
    t = tags("mail_shirt", "surface", {"Metal": mat("wrought_iron"), "Leather": mat("leather")}, aka=["chainmail", "mail armour", "hauberk", "byrnie"], setting=["battlefield", "home"])
    return ("Mass: two pillowy folded slabs of mail, the upper one set back. Cut: the ring weave as staggered grids of holes on every face (repeats), a sheet gap along the sides, the neck opening. "
            "Added: a half-round leather neckline with a stitch ridge.", t, [M("Metal", low+[grp("top_fold", up, rotate=[0, 4, 0])], .5), L("Leather", lea, .65)])
def disc_y(n, x, y, z, r, h, c, **k): return cyl(n, [x, y, z], r, h, c, **k)


# ---------------------------------------------------------------- knife and sheath
@design("weapons/knife_sheath")
def knife_sheath():
    ST, ST_L, ST_D, IRON = "#a4aab1", "#c3c8ce", "#6d737a", "#7e848b"
    WD, BR = "#7a4a2c", "#c9a75c"
    LEA, LEA_D, LEA_L = "#74432c", "#48281a", "#b0683a"
    K = 1.4
    kx, sx = -.048, .039
    # knife: tip at y 0, guard at y g
    g = .222
    blade = [poly("blade", [(-.001, 0), (.012, .016), (.021, .055), (.021, g+.004), (-.020, g+.004), (-.020, .075), (-.014, .045)], .011, ST_L),
             poly("flat", [(-.008, .060), (.017, .060), (.017, g-.014), (-.008, g-.014)], .0145, ST_D),
             grp("etch", [box("z", [0, 0, .0085], [.0045, .020, .004], ST, rotate=[0, 0, 40]), box("z2", [0, .0165, .0085], [.0045, .020, .004], ST, rotate=[0, 0, -40])], at=[.0045, .13, 0], repeat=lin(1, 4, 1, 0, .033, 0)),
             S("cylinder", "guard", [0, g+.008, 0], [.053, .022, .033], IRON, round=.3),
             S("cylinder", "guard_ring", [0, g+.021, 0], [.049, .008, .032], ST_D, round=.4),
             S("cylinder", "cap", [0, g+.139, 0], [.050, .032, .035], IRON, round=.3),
             S("cylinder", "cap_lip", [0, g+.125, 0], [.054, .008, .038], ST_L, round=.5),
             S("cylinder", "peen", [0, g+.158, 0], [.022, .012, .018], ST_D, round=.6),
             grp("cap_rivet", [ball("r", [0, 0, .017], .012, ST_L, mirror="z")], at=[0, g+.141, 0])]
    grip = [S("cylinder", "grip", [0, g+.074, 0], [.040, .104, .029], WD, round=.15),
            ball("swell", [0, g+.072, 0], [.043, .075, .031], WD, blend=.012)]
    pins = [ball("pin", [0, g+.072, .0152], [.0125, .0125, .007], BR, repeat=lin(1, 3, 1, 0, .029, 0), mirror="z")]
    knife_m = grp("knife_blade", blade, at=[kx, 0, 0]); knife_w = grp("knife_grip", grip, at=[kx, 0, 0]); knife_b = grp("knife_pins", pins, at=[kx, 0, 0])
    # sheath: tip at y 0, mouth at y m
    m = .262
    body = [poly("sheath", [(.004, 0), (.018, .014), (.028, .052), (.031, .13), (.031, m), (-.031, m), (-.029, .11), (-.021, .048), (-.009, .014)], .036, LEA),
            cyl("round_section", [0, .15, 0], .5, .4, LEA, mode="intersect") if False else S("cylinder", "round_section", [0, .15, 0], [.072, .4, .042], LEA, mode="intersect")]
    body = [grp("shell", body), box("welt", [0, .12, .017], [.006, .13, .006], LEA_D, round=1),
            S("cylinder", "mouth_hole", [0, m+.01, 0], [.042, .05, .016], LEA_D, mode="sub")]
    wy0, wy1 = m-.082, m-.022
    wrap = [S("cylinder", "wrap", [0, (wy0+wy1)/2, 0], [.069, wy1-wy0, .042], LEA_L, round=.08),
            grp("braid", [box("g", [0, 0, .02], [.115, .006, .012], LEA_D, rotate=[0, 0, 38])], at=[0, (wy0+wy1)/2, 0], repeat=lin(1, 3, 1, 0, .021, 0), mode="sub"),
            grp("braid2", [box("g", [0, 0, .02], [.115, .006, .012], LEA_D, rotate=[0, 0, -38])], at=[0, (wy0+wy1)/2, 0], repeat=lin(1, 3, 1, 0, .021, 0), mode="sub"),
            S("cylinder", "turn_top", [0, wy1, 0], [.074, .011, .047], LEA_D, round=.5), S("cylinder", "turn_bot", [0, wy0, 0], [.072, .011, .046], LEA_D, round=.5),
            tube("thong_a", [.029, wy0+.012, .016], [.045, wy0-.040, .014], .0055, LEA_L), tube("thong_a2", [.045, wy0-.040, .014], [.046, wy0-.104, .014], .0055, LEA_L),
            tube("thong_b", [.026, wy0+.004, .022], [.034, wy0-.046, .024], .0055, LEA_D), tube("thong_b2", [.034, wy0-.046, .024], [.029, wy0-.084, .024], .0055, LEA_D),
            ball("knot", [.027, wy0+.01, .021], .019, LEA_L)]
    fit = [grp("chape", [grp("cap", [poly("tip", [(.004, -.001), (.020, .013), (.029, .046), (-.022, .046), (-.010, .012)], .040, IRON),
                                      S("cylinder", "round_section", [0, .03, 0], [.072, .2, .043], IRON, mode="intersect")]),
                         S("cylinder", "lip", [.002, .046, 0], [.056, .008, .043], ST_L, rotate=[0, 0, -8], round=.4),
                         disc("eye", .002, .027, .02, .007, .007, .008, ST_D)]),
           grp("mount", [S("cylinder", "band", [0, m-.006, 0], [.070, .030, .043], IRON, round=.12), S("cylinder", "lip", [0, m+.008, 0], [.074, .008, .047], ST_L, round=.4),
                         S("cylinder", "hole", [0, m+.01, 0], [.042, .05, .018], "#33363a", mode="sub"),
                         grp("r", [ball("r", [.016, m-.006, .0205], .012, ST_L)], mirror="x")])]
    lower = .0
    sh = grp("sheath_leather", body+wrap, at=[sx, lower, 0]); sf = grp("sheath_fit", fit, at=[sx, lower, 0])
    bridge = tube("loop", [sx*K-.033, m-.035, 0], [kx*K+.019, g+.025, 0], .008, LEA_D)
    def wide(o):
        o = dict(o)
        if "rotate" in o or "children" not in o and "from" in o: pass
        if "at" in o: o["at"] = [round(o["at"][0]*K, 4), o["at"][1], round(o["at"][2]*K, 4)]
        for k in ("from", "to"):
            if k in o: o[k] = [round(o[k][0]*K, 4), o[k][1], round(o[k][2]*K, 4)]
        if "size" in o:
            a = math.radians(o.get("rotate", [0, 0, 0])[2]); v = o["size"]
            fx, fy = math.hypot(K*math.cos(a), math.sin(a)), math.hypot(K*math.sin(a), math.cos(a))
            o["size"] = [round(v[0]*fx, 4), round(v[1]*fy, 4), round(v[2]*K, 4)] if o.get("brush") != "cylinder" or "axis" not in o else v
        if "rotate" in o:
            a = math.radians(o["rotate"][2]); o["rotate"] = [o["rotate"][0], o["rotate"][1], round(math.degrees(math.atan2(math.sin(a), K*math.cos(a))), 3)]
        if "repeat" in o and "steps" in o["repeat"]:
            st = o["repeat"]["steps"]; o["repeat"] = {**o["repeat"], "steps": [st[0]*K, st[1], st[2]*K]}
        if "children" in o: o["children"] = [wide(c) for c in o["children"]]
        return o
    knife_m, knife_w, knife_b, sh, sf = (wide(o) for o in (knife_m, knife_w, knife_b, sh, sf))
    t = tags("knife", "held", {"Metal": mat("steel"), "Wood": mat("oak"), "Brass": mat("brass"), "Leather": mat("leather")}, aka=["dagger", "seax", "hunting knife", "sheath knife"], setting=["battlefield", "camp", "home"])
    return ("Mass: a clip-point seax standing hilt up beside its pointed leather sheath. Cut: mouth of the sheath, braided wrap, chape line. Added: etched flat on the blade, riveted iron guard and cap, brass grip pins, "
            "iron mouth mount and chape, two thongs; a thong loop ties knife to sheath.", t,
            [M("Metal", [knife_m, sf], .35), L("Wood", [knife_w], .55), M("Brass", [knife_b], .35), L("Leather", [sh, bridge], .65)])


# ---------------------------------------------------------------- spike lamp
@design("lighting/lamp_spike")
def lamp_spike():
    IR, IR_L, IR_D = "#73787f", "#9a9fa6", "#565a60"
    WD, WD_D = "#85573a", "#4a2f20"
    h = .072
    block = [box("block", [0, h/2, 0], [.135, h, .125], WD, round=.14),
             torus("ring1", [0, h, 0], .040, .003, WD_D, axis="y", mode="sub"), torus("ring2", [0, h, 0], .025, .003, WD_D, axis="y", mode="sub"),
             box("check", [.05, h, .02], [.05, .02, .004], WD_D, rotate=[0, -20, 0], mode="sub"),
             box("check2", [0, h*.45, .0625], [.004, .06, .012], WD_D, rotate=[0, 0, 6], mode="sub"),
             box("hole", [0, h, 0], [.024, .04, .024], WD_D, mode="sub")]
    yb = .232
    bowl = [lathe("dish", [0, yb, 0], [[0, 0], [.040, .002], [.075, .016], [.096, .036], [.105, .058], [.106, .064], [.100, .066]], IR),
            torus("lip", [0, yb+.062, 0], .1035, .0065, IR_L, axis="y"),
            lathe("well", [0, yb, 0], [[0, .016], [.042, .018], [.070, .030], [.090, .048], [.098, .070], [.099, .09]], IR_D, mode="sub")]
    spike = [box("spike", [0, .14, 0], [.036, .19, .036], IR, cone=.72, rotate=[180, 0, 0]),
             box("collar", [0, yb-.004, 0], [.046, .022, .046], IR_L, round=.25),
             box("collar2", [0, yb-.022, 0], [.038, .009, .038], IR_D, round=.3),
             S("cylinder", "foot_plate", [0, yb+.004, 0], [.075, .012, .075], IR_D, round=.3)]
    ry = yb+.108
    handle = [box("tang", [.108, yb+.062, 0], [.020, .045, .028], IR, round=.3),
              torus("loop", [.118, ry, 0], .034, .0095, IR),
              box("wrap", [.108, yb+.077, 0], [.028, .012, .034], IR_L, round=.35),
              grp("rivet", [ball("r", [.108, yb+.052, .015], .012, IR_L, mirror="z")])]
    wick = [tube("wick", [-.040, yb+.022, 0], [-.084, yb+.060, 0], .0085, "#cdbf9d"), tube("wick_tip", [-.084, yb+.060, 0], [-.094, yb+.076, 0], .0075, "#3a3128")]
    t = tags("oil_lamp", "surface", {"Wood": mat("oak"), "Metal": mat("wrought_iron"), "Cloth": mat("linen")}, aka=["lamp", "iron lamp", "candle dish", "spike lamp", "light"], setting=["home", "ship"],
             sockets={"flame": {"for": "fire", "at": [-.094, yb+.082, 0], "size": .03}, "oil": {"for": "oil", "at": [0, yb+.042, 0], "size": .16}})
    return ("Mass: a square chopping of wood, a forged tapered spike driven into it, a shallow iron dish on top. Cut: hole for the spike, checks and end rings in the block, the dish hollowed. "
            "Added: collars under the dish, a riveted ring handle, a linen wick leaning on the rim.", t, [L("Wood", block, .75), M("Metal", spike+bowl+handle, .45), L("Cloth", wick, .9)])


# ---------------------------------------------------------------- comb and case
@design("household/comb_case")
def comb_case():
    BONE, BONE_D, BONE_DD = "#f4e6bd", "#cbb07a", "#9b8052"
    WD, WD_L, WD_D = "#8a4f2e", "#b0744a", "#55301c"
    IR = "#6a6e74"
    H = .36
    cx = -.028
    teeth_n, pitch = 18, .0164
    ys = .032
    comb = [poly("plate", [(cx-.072, .020), (cx+.022, .006), (cx+.040, H*.5), (cx+.022, H-.006), (cx-.072, H-.020)], .012, BONE),
            grp("tooth_gaps", [box("gap", [cx-.058, 0, 0], [.072, .0072, .05], BONE_D)], at=[0, H/2, 0], repeat=lin(1, teeth_n, 1, 0, pitch, 0), mode="sub"),
            grp("tooth_tips", [box("chamfer", [cx-.078, 0, 0], [.018, .04, .018], BONE_D, rotate=[0, 45, 0])], at=[0, H/2, 0], mode="sub")]
    back = [disc("hump", cx-.247, H/2, 0, .295, .295, .028, BONE, round=.2),
            box("inner", [cx+.014, H/2, 0], [.056, 1, .2], BONE, mode="intersect"),
            box("ends", [cx, H/2, 0], [.3, H-.008, .2], BONE, mode="intersect")]
    p = .0095
    orn = grp("interlace", [plait("p", 8, p, .0058, .010, BONE)], at=[cx+.012, H/2, .0135], rotate=[0, 0, 90])
    lines = grp("borders", [box("l", [cx-.014, H/2, .014], [.0042, H-.03, .006], BONE_DD, mode="sub")])
    side = grp("side_plate", [grp("plate_body", back), box("groove", [cx-.010, H/2, .0145], [.0045, H-.03, .006], BONE_DD, mode="sub"),
                              box("field", [cx+.012, H/2, .0165], [.046, H-.075, .008], BONE_D, mode="sub")])
    rivets = [grp("rivet", [ball("r", [cx+.012, 0, .0135], [.013, .013, .009], IR)], at=[0, H/2, 0], repeat=lin(1, 2, 1, 0, H-.047, 0))]
    comb_all = comb+[side, orn]
    # case: two carved plates closed round a slot, open and notched at the top
    ax, w, d, h = .055, .086, .046, .335
    case = [box("case", [ax, h/2, 0], [w, h, d], WD, round=.28),
            box("slot", [ax, h, 0], [w-.026, .15, .018], WD_D, mode="sub"),
            disc("notch", ax, h+.012, 0, .025, .034, .2, WD_D, mode="sub"),
            box("parting", [ax+w/2, h/2, 0], [.012, h, .004], WD_D, mode="sub"),
            box("field", [ax, .118, d/2], [w-.018, .178, .014], WD_D, mode="sub")]
    knot = grp("case_interlace", [plait("p", 4, .0165, .0095, .011, WD_L)], at=[ax, .118, d/2-.006], rotate=[0, 0, 90])
    band = [box("band", [ax, .236, 0], [w+.008, .030, d+.008], WD_L, round=.3),
            box("band_line", [ax, .236, d/2+.005], [w+.05, .006, .006], WD_D, mode="sub"),
            box("foot", [ax, .014, 0], [w+.006, .022, d+.006], WD_L, round=.35)]
    caseg = case+[knot]+band
    t = tags("comb", "surface", {"Bone": mat("bone"), "Metal": mat("wrought_iron"), "Wood": mat("oak")}, aka=["hair comb", "bone comb", "comb case", "antler comb"], setting=["home"], scale=2)
    return ("Mass: a riveted composite comb (toothed plate, humped side plate) standing on end beside its case, teeth resting against it. Cut: eighteen teeth (repeat), carved field with a four-strand plait, border groove; "
            "case slot, notched mouth, sunk panel with plait. Added: iron rivets, case band and foot.", t,
            [L("Bone", comb_all, .45), M("Metal", rivets, .45), L("Wood", caseg, .55)])


# ---------------------------------------------------------------- oval brooches
@design("jewellery/brooches_oval")
def brooches_oval():
    BASE, DARK, HI, MID = "#6f5c30", "#4b3f22", "#d2b255", "#a98b42"
    A, B, D = .094, .148, .058
    cx = A-.003; cy = B
    def one(n, x0):
        def S_(u, v): return (x0+u*A, cy+v*B)
        dome = grp("dome", [ball("shell", [x0, cy, 0], [2*A-.012, 2*B-.012, 2*D], BASE),
                            box("front", [x0, cy, .1], [.3, .4, .2], BASE, mode="intersect")])
        rim = grp("rim", [disc("o", x0, cy, .008, A, B, .018, MID, round=.3), disc("i", x0, cy, .008, A-.014, B-.014, .1, DARK, mode="sub")])
        floor = disc("back_plate", x0, cy, .006, A-.008, B-.008, .012, DARK)
        orn = []
        w = .0105
        for i, (a, b) in enumerate((((-.62, -.66), (.62, .66)), ((-.62, .66), (.62, -.66)))):
            orn.append(bar(f"cross{i}", S_(*a), S_(*b), .013, .2, HI, z=.1))
        def ring_(nm, u, v, r, t=.0085):
            p = S_(u, v)
            return grp(nm, [disc("o", p[0], p[1], .1, r, r, .2, HI), disc("i", p[0], p[1], .1, r-t, r-t, .3, HI, mode="sub")])
        for i, (u, v) in enumerate(((0, .53), (0, -.53))):
            orn += [ring_(f"trefoil{i}a", u-.19, v-.02*math.copysign(1, v), .020), ring_(f"trefoil{i}b", u+.19, v-.02*math.copysign(1, v), .020), ring_(f"trefoil{i}c", u, v+.13*math.copysign(1, v), .020)]
        for i, u in enumerate((-.54, .54)):
            orn += [ring_(f"side{i}a", u, .14, .022), ring_(f"side{i}b", u, -.14, .022)]
        orn.append(ring_("inner_oval_c", 0, 0, .034, .010))
        lip = grp("oval_line", [disc("o", x0, cy, .1, A*.83, B*.86, .2, HI), disc("i", x0, cy, .1, A*.83-.009, B*.86-.009, .3, HI, mode="sub")])
        relief = grp("relief", [grp("patterns", orn+[lip]),
                                ball("skin", [x0, cy, 0], [2*A-.012+.012, 2*B-.012+.012, 2*D+.012], HI, mode="intersect"),
                                box("front", [x0, cy, .11], [.3, .4, .2], HI, mode="intersect")])
        bosses = [ball("boss", [x0, cy, D+.001], [.036, .036, .03], HI), torus("boss_ring", [x0, cy, D+.004], .022, .005, MID)]
        for i, (u, v) in enumerate(((0, .93), (0, -.93), (.91, 0), (-.91, 0))):
            p = S_(u, v)
            bosses.append(ball(f"knob{i}", [p[0], p[1], .018], [.024, .024, .022], HI))
        return grp(n, [floor, dome, rim, relief]+bosses)
    t = tags("brooch", "held", {"Bronze": mat("bronze", finish=["gilded"])}, aka=["tortoise brooch", "oval brooches", "clasp", "jewellery"], setting=["home"], scale=3)
    return ("Mass: two domed oval shells with a flat rim, overlapping at the rims. Cut: rim bed. Raised on each dome, clipped by one inflated copy of it: crossing bands, an oval border, rings in the four fields and round the centre. "
            "Added: centre boss and four rim knobs.", t, [M("Bronze", [grp("pair", [one("brooch", cx)], mirror="x")], .35)])


# ---------------------------------------------------------------- hammer pendant
@design("jewellery/pendant_hammer")
def pendant_hammer():
    SIL, SIL_L, DARK = "#a9aeb4", "#d0d4d8", "#4c5056"
    CORD, CORD_D = "#8a5a36", "#6a4128"
    D = .046
    # head and flaring neck: a block with a round bite out of each side, its underside a shallow arc
    body = [box("blank", [0, .11, 0], [.27, .22, D], SIL, round=.06),
            disc("flank", .175, .195, 0, .137, .137, .2, SIL, mode="sub", mirror="x"),
            poly("belly", [(-.135, .022), (0, 0), (.135, .022), (.135, .3), (-.135, .3)], .2, SIL, mode="intersect"),
]
    z = D/2
    def ring_(n, x, y, r, t=.0065, **k):
        return grp(n, [disc("o", x, y, z, r, r, .012, DARK), disc("i", x, y, z, r-t, r-t, .1, DARK, mode="sub")], mode="sub", **k)
    def stroke(n, a, b, w=.009): return bar(n, a, b, w, .012, DARK, z=z)
    def path_(n, pts, **k): return grp(n, [stroke(f"s{i}", a, b) for i, (a, b) in enumerate(zip(pts, pts[1:]))], mode="sub", **k)
    cuts = [ring_("scroll", .074, .043, .023, mirror="x"), ring_("scroll_in", .068, .043, .010, .0055, mirror="x"),
            path_("tail", [(.070, .066), (.040, .064), (.012, .044), (-.014, .026)]), path_("tail2", [(-.070, .066), (-.040, .064), (-.012, .044), (.014, .026)]),
            path_("braid", [(-.016, .074), (.016, .100), (-.016, .128), (0, .150)]), path_("braid2", [(.016, .074), (-.016, .100), (.016, .128), (0, .150)]),
            path_("edge", [(0, .012), (.122, .031), (.122, .056)], mirror="x"),
            ball("tip_dot", [0, .022, z], [.014, .014, .012], DARK, mode="sub")]
    face = body+cuts
    collar = [cyl("bail", [0, .232, 0], .037, .062, SIL, round=.2),
              grp("rims", [cyl("rim", [0, 0, 0], .041, .012, SIL_L, round=.5)], at=[0, .232, 0], repeat=lin(1, 2, 1, 0, .056, 0)),
              ring_front("bail_eye", 0, .232, .036, .014, DARK),
              cyl("neck", [0, .198, 0], .028, .012, SIL_L, round=.4),
              ball("crown", [0, .262, 0], [.05, .03, .05], SIL_L)]
    cord = []
    def chain_(name, pts, step=.0145):
        L_ = [0]
        for a, b in zip(pts, pts[1:]): L_.append(L_[-1]+math.dist(a, b))
        n = int(L_[-1]/step)+1
        for i in range(n+1):
            s = L_[-1]*i/n; j = max(0, min(len(pts)-2, next((k for k in range(len(L_)-1) if L_[k+1] >= s), len(pts)-2)))
            f = (s-L_[j])/(L_[j+1]-L_[j]); a, b = pts[j], pts[j+1]
            x, y = a[0]+(b[0]-a[0])*f, a[1]+(b[1]-a[1])*f
            ang = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0]))
            cord.append(ball(f"{name}{i}", R4([x, y, 0]), [.024, .016, .019], CORD if i % 2 else CORD_D, rotate=[0, 0, round(ang+38, 1)]))
    from no02 import catmull
    half = catmull([(.028, .232), (.062, .262), (.105, .325), (.108, .380), (.070, .420), (0, .436)], 4)
    chain_("r", half)
    cord[:] = [grp("cord", list(cord), mirror="x")]
    t = tags("amulet", "held", {"Metal": mat("silver"), "Leather": mat("leather")}, aka=["hammer pendant", "mjolnir", "thors hammer", "necklace", "talisman"], setting=["home"], scale=5)
    return ("Mass: a flat hammer head with a flaring short haft, hanging head down. Cut: round bites for the haft flanks, curved underside, engraved rings, lozenge and border lines. "
            "Added: a banded suspension collar and a twisted leather cord loop.", t, [M("Metal", face+collar, .35), L("Leather", cord, .7)])
def ring_front(n, x, y, z, r, c):
    return grp(n, [disc("o", x, y, z, r, r, .01, c), disc("i", x, y, z, r-.0055, r-.0055, .1, c, mode="sub")])


# ---------------------------------------------------------------- penannular brooch
@design("jewellery/brooch_penannular")
def brooch_penannular():
    SIL, SIL_L, SIL_D, DARK = "#b0b5bb", "#d2d6da", "#888d94", "#4b4f55"
    R, r = .118, .0145
    ball_r = .031
    cy = R+ball_r
    P = lambda a, rr=R: (rr*math.cos(math.radians(a)), cy+rr*math.sin(math.radians(a)))
    a_plain, a_head = 270, 222
    ring = grp("ring", [torus("band", [0, cy, 0], R, r, SIL),
                        poly("gap", [(0, cy), P(a_head, .22), P(246, .24), P(a_plain, .22)], .2, SIL, mode="sub"),
                        torus("line", [0, cy, r-.001], R, .0028, DARK, mode="sub")])
    px, py = P(a_plain); hx, hy = P(a_head)
    ends = [ball("knob", [px, py, 0], 2*ball_r, SIL),
            torus("knob_neck", [px+.033, py+.004, 0], .0145, .006, SIL_L, axis="x"),
            ball("head", [hx, hy, .012], [.072, .072, .058], SIL_L)]
    hz = .012+.029
    ends += [grp("head_cuts", [bar("a", (hx-.04, hy), (hx+.04, hy), .006, .016, DARK, z=hz-.001), bar("b", (hx, hy-.04), (hx, hy+.04), .006, .016, DARK, z=hz-.001),
                               torus("c", [hx, hy, hz-.008], .026, .0035, DARK)], mode="sub"),
             grp("head_dots", [ball("d", [0, 0, 0], [.012, .012, .010], SIL_D)], at=[hx, hy, .038], repeat=rad(4, .019, "z")) if False else
             grp("head_dots", [ball("d", [hx+dx, hy+dy, .037], [.0125, .0125, .010], SIL) for dx in (-.0125, .0125) for dy in (-.0125, .0125)])]
    ex, ey = P(43, R+.050)
    ln = math.hypot(ex-hx, ey-hy); ang = math.degrees(math.atan2(ey-hy, ex-hx))-90
    pin = grp("pin", [lathe("shaft", [0, ln/2, 0], [[.0115, -ln/2], [.0115, ln*.20], [.009, ln*.36], [.0005, ln/2]], SIL),
                      cyl("collar", [0, .048, 0], .0165, .014, SIL_L, round=.4), cyl("collar2", [0, .065, 0], .0145, .008, SIL_D, round=.4)],
              at=[hx, hy, r+.012], rotate=[0, 0, round(ang, 2)])
    t = tags("brooch", "held", {"Metal": mat("silver")}, aka=["ring brooch", "penannular brooch", "cloak pin", "clasp", "fibula"], setting=["home"], scale=3)
    return ("Mass: an open ring with a ball terminal each side of the gap and a long pin lying across it. Cut: the gap, a line round the ring, crossed grooves on the pin head. "
            "Added: neck collar on the knob, four beads on the head, two collars on the tapered pin.", t, [M("Metal", [ring]+ends+[pin], .35)])


# ---------------------------------------------------------------- fire steel
@design("tools/fire_steel")
def fire_steel():
    IR, IR_L = "#80868d", "#b9bfc5"
    D = .040
    bar_ = grp("striker", [poly("blank", [(-.175, 0), (.175, 0), (.205, .03), (.17, .10), (-.17, .10), (-.205, .03)], D, IR),
                           disc("back", 0, -.29, 0, .375, .375, .2, IR, mode="intersect"),
                           box("strike_face", [0, .0, 0], [.33, .024, D+.008], IR_L, round=.2)])
    pts = [(.165, .040, .034), (.212, .062, .027), (.222, .115, .023), (.200, .168, .0215), (.156, .192, .020), (.108, .180, .019), (.082, .148, .017), (.090, .112, .015),
           (.118, .102, .0135), (.138, .118, .0125), (.136, .136, .012)]
    arm = grp("arm", [spline("rod", [(x, y, 0, r) for x, y, r in pts], IR),
                      box("flat", [.15, .12, 0], [.22, .26, D-.006], IR, mode="intersect")])
    arms = grp("arms", [arm, ball("bead", [.136, .136, 0], [.033, .033, D-.004], IR)], mirror="x")
    t = tags("fire_steel", "held", {"Metal": mat("steel")}, aka=["firesteel", "striker", "flint and steel", "fire lighter"], setting=["camp", "home"], scale=5)
    return ("Mass: a flat forged striking bar, thickest in the middle, its ends drawn out into two arms curling inward. Mirror: one arm. Added: the bright hardened striking edge.", t,
            [M("Metal", [bar_, arms], .4)])


# ---------------------------------------------------------------- round 2 (c02)
def mail2():
    IRON, RING, DARK, LEA, LEA_D = "#4d5156", "#656b72", "#292c30", "#8a4f2c", "#5a321c"
    P, Q = .026, .019
    def ring_(n, at, axis, nx, ny, nz, sx, sy, sz):
        """A repeated row of small rings (a hollowed round bar) standing along `axis`."""
        o = {"y": [.0235, .5, .0235], "z": [.0235, .5, .0235], "x": [.0235, .5, .0235]}[axis]
        h = S("cube", n, [0, 0, 0], o, RING, bevel=1, thickness=.5, repeat=None)
        h.pop("repeat")
        rot = {"y": [0, 0, 0], "z": [90, 0, 0], "x": [0, 0, 90]}[axis]
        return grp(n, [{**h, "rotate": rot} if axis != "y" else h], at=R4(at), repeat=lin(nx, ny, nz, sx, sy, sz))
    def layer(n, W, D, h, at, yaw, sag, extra=()):
        R = h/2; yc = h/2
        def solid(g, c):
            fw = W-.30
            out = [box("middle", [0, yc, -.008], [W-.18, h+g, D-.016+g], c, round=.75)]
            for k, side in ((0, -1), (1, 1)):
                out.append(box(f"end{k}", [side*(W/2-.085), yc-sag[k]*.45, -.008], [.17+g, h*.94+g, D-.03+g], c, round=.8, rotate=[0, 0, -side*math.degrees(math.atan(sag[k]/.11))], blend=.028))
            out.append(S("cylinder", "fold", [0, yc-.002, D/2-.040], [h*1.14+g, W-.075+g, h*1.14+g], c, axis="x", round=.7, blend=.016))
            return out
        T = yc+h/2
        zf = D/2-.040
        nx = int(W/P)+2
        def rows(tag, axis, n1, n2):
            return []
        top = [ring_("a", [0, T, -.02], "y", nx, 1, int((D-.06)/(2*Q))+1, P, 0, 2*Q), ring_("b", [P/2, T, -.02+Q], "y", nx, 1, int((D-.06)/(2*Q))+1, P, 0, 2*Q),
               box("only", [0, yc+.25, (zf-.012-D/2)/2+.005], [1, .5, zf-.012+D/2-.01], RING, mode="intersect")]
        front = [ring_("a", [0, yc-.004, D/2], "z", nx, 4, 1, P, 2*Q, 0), ring_("b", [P/2, yc-.004+Q, D/2], "z", nx, 4, 1, P, 2*Q, 0),
                 box("only", [0, yc, zf-.012+.25], [1, .5, .5], RING, mode="intersect")]
        back = [ring_("a", [0, yc-.004, -D/2], "z", nx, 4, 1, P, 2*Q, 0), ring_("b", [P/2, yc-.004+Q, -D/2], "z", nx, 4, 1, P, 2*Q, 0),
                box("only", [0, yc, -D/2+.02-.25], [1, .5, .5], RING, mode="intersect")]
        nz = int(D/P)+1
        ends_ = [grp(f"ends{k}", [ring_("a", [side*W/2, yc-.014, -.004], "x", 1, 4, nz, 0, 2*Q, P), ring_("b", [side*W/2, yc-.014+Q, -.004+P/2], "x", 1, 4, nz, 0, 2*Q, P),
                                  box("only", [side*(W/2-.028+.25), yc, 0], [.5, .5, 1], RING, mode="intersect")]) for k, side in ((0, -1), (1, 1))]
        rings = grp("rings", [grp("top", top), grp("front", front), grp("back", back), *ends_, grp("shell", solid(.011, RING), mode="intersect")])
        return grp(n, [grp("cloth", solid(0, IRON)), rings, *extra], at=at, rotate=[0, yaw, 0])
    h1, h2, h3 = .082, .072, .064
    y2 = h1-.010; y3 = y2+h2-.010; top = y3+h3
    zn = -.115
    neck = [cyl("neck_hole", [0, h3+.01, zn], .070, .034, DARK, mode="sub", round=.2)]
    corner = [box("slipped_corner", [-.175, h3*.30, .105], [.12, .034, .12], IRON, round=.85, rotate=[14, 0, 24]),
              ]
    low = layer("lower", .52, .41, h1, [0, .008, 0], 0, (.010, .006))
    mid = layer("middle", .49, .385, h2, [.012, y2+.008, -.008], 3.5, (.018, .024))
    up = layer("upper", .45, .345, h3, [-.008, y3+.008, -.022], -5, (.016, .022), corner+neck)
    def band(n, ro, ri, y, h, c):
        return grp(n, [cyl("o", [0, y, zn], ro, h, c, round=.4), cyl("i", [0, y, zn], ri, h+.1, c, mode="sub"), box("front", [0, y, zn+.25], [.6, 1, .5], c, mode="intersect")])
    ty = h3+.006
    lea = grp("neckband", [band("band", .100, .068, ty, .018, LEA), band("stitch", .0865, .0815, ty+.010, .006, LEA_D),
                           grp("ends", [cyl("cap", [.084, ty, zn], .016, .018, LEA, round=.4)], mirror="x")], at=[-.008, y3+.008, -.022], rotate=[0, -5, 0])
    t = tags("mail_shirt", "surface", {"Metal": mat("wrought_iron"), "Leather": mat("leather")}, aka=["chainmail", "mail armour", "hauberk", "byrnie"], setting=["battlefield", "home"])
    return ("Mass: three uneven folded layers, ends sagging, the front fold bulging, one corner slipped. Raised: rows of small rings, every second row shifted, clipped to a shell of each layer on top, front, back and ends. "
            "Cut: the neck opening. Added: a flat leather neck band.", t, [M("Metal", [low, mid, up], .5), L("Leather", [lea], .65)])


def pendant2():
    SIL, SIL_L, DARK = "#a9aeb4", "#d8dbdf", "#44484e"
    CORD, CORD_D = "#8a5a36", "#6a4128"
    D, z = .052, .026
    def head(n, hw, y_tip, y_end, y_top, d, c, **k):
        return poly(n, [(-hw, y_end), (0, y_tip), (hw, y_end), (hw, y_top), (-hw, y_top)], d, c, **k)
    body = [grp("haft", [box("shaft", [0, .170, 0], [.086, .134, D], SIL), disc("waist", .380, .170, 0, .344, .344, .2, SIL, mode="sub", mirror="x")]),
            head("head", .142, 0, .026, .108, D, SIL)]
    field = grp("field", [head("head_field", .127, .016, .037, .093, .03, DARK),
                          grp("shaft_field", [box("s", [0, .153, 0], [.058, .132, .03], DARK), disc("w", .4745, .170, 0, .45, .45, .2, DARK, mode="sub", mirror="x")])],
                at=[0, 0, z], mode="sub")
    back = grp("field_back", field["children"], at=[0, 0, -z], mode="sub")
    def path_(n, pts, w=.0095):
        return grp(n, [bar(f"s{i}", a, b, w, .016, SIL_L) for i, (a, b) in enumerate(zip(pts, pts[1:]))])
    # scroll: a spiral running in from the bottom centre
    cx, cy = .078, .062
    sp = [(0, .030), (.040, .033)]
    for i in range(22):
        a = math.radians(-100+i*25); r = .030-.0009*i
        sp.append((round(cx+r*math.cos(a), 4), round(cy+r*math.sin(a)*.93, 4)))
    def oval(n, x, y, a, b, t=.009):
        return grp(n, [disc("o", x, y, 0, a, b, .016, SIL_L), disc("i", x, y, 0, a-t, b-t, .1, SIL_L, mode="sub")])
    orn = [grp("scrolls", [path_("scroll", sp)], mirror="x"), ball("centre", [0, .060, 0], [.026, .034, .016], SIL_L),
           oval("knot_tall", 0, .155, .0165, .046), oval("knot_wide", 0, .155, .030, .0165), ball("knot_top", [0, .210, 0], [.016, .016, .014], SIL_L)]
    ornf = grp("ornament", orn, at=[0, 0, z-.012], mirror=None); ornf.pop("mirror")
    ornb = grp("ornament_back", orn, at=[0, 0, -z+.012])
    y = .260
    collar = [cyl("sleeve", [0, y, 0], .032, .096, SIL, axis="x", round=.15),
              grp("rims", [cyl("rim", [.046, y, 0], .037, .012, SIL_L, axis="x", round=.5), cyl("rib", [.016, y, 0], .0345, .008, SIL_L, axis="x", round=.5)], mirror="x"),
              grp("cuts", [box("x1", [0, y, .032], [.006, .044, .01], DARK, rotate=[0, 0, 35]), box("x2", [0, y, .032], [.006, .044, .01], DARK, rotate=[0, 0, -35])], mode="sub"),
              box("neck", [0, .232, 0], [.05, .016, .044], SIL_L, round=.3)]
    cord = []
    from no02 import catmull
    half = catmull([(.040, .260), (.066, .278), (.096, .335), (.120, .398), (.103, .440), (.058, .461), (0, .467)], 4)
    Ls = [0]
    for a, b in zip(half, half[1:]): Ls.append(Ls[-1]+math.dist(a, b))
    n = int(Ls[-1]/.0145)+1
    for i in range(n+1):
        t_ = Ls[-1]*i/n; j = next((k for k in range(len(Ls)-1) if Ls[k+1] >= t_), len(Ls)-2)
        f = (t_-Ls[j])/(Ls[j+1]-Ls[j]); a, b = half[j], half[j+1]
        ang = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0]))
        cord.append(ball(f"c{i}", R4([a[0]+(b[0]-a[0])*f, a[1]+(b[1]-a[1])*f, 0]), [.025, .017, .020], CORD if i % 2 else CORD_D, rotate=[0, 0, round(ang+38, 1)]))
    t = tags("amulet", "held", {"Metal": mat("silver"), "Leather": mat("leather")}, aka=["hammer pendant", "mjolnir", "thors hammer", "necklace", "talisman"], setting=["home"], scale=5)
    return ("Mass: Thor's hammer hanging head down: a narrow waisted shaft meeting a wide low head with upright ends and a shallow point. Cut: a deep field inside a raised border, both faces. "
            "Raised in the field: one knot on the shaft, two mirrored scrolls in the head. Added: a ribbed sleeve with the two cord strands rising in a V to a loop.", t,
            [M("Metal", body+[field, back, ornf, ornb]+collar, .35), L("Leather", [grp("cord", cord, mirror="x")], .7)])


ROUND2 = {"mail_folded": ("armour/mail_folded", mail2), "pendant_hammer": ("jewellery/pendant_hammer", pendant2)}


if __name__ == "__main__":
    if sys.argv[1:2] == ["c02"]:
        for k in sys.argv[2:] or ROUND2:
            path, fn = ROUND2[k]; about, t, layers = fn()
            (ROOT / "norse/props" / path / "candidates/c02.json").write_text(json.dumps({"about": about, "tags": t, "layers": layers}, indent=1), encoding="utf-8")
            print(path, "c02 written")
        sys.exit()
    for k in sys.argv[1:] or TYPES:
        path, fn = TYPES[k]; about, t, layers = fn()
        d = ROOT / "norse/props" / path / "candidates"; d.mkdir(exist_ok=True)
        (d / "c01.json").write_text(json.dumps({"about": about, "tags": t, "layers": layers}, indent=1), encoding="utf-8")
        print(path, "written")
