"""ev2 batch b12: twenty redone everyday things. Usage: python tools/designs/ev2_b12.py [name ...]"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, lin, rad, lathe, L

PR, KI, NA = "everyday/props/household/", "everyday/props/kitchen/", "everyday/props/nature/"
def R(v): return [round(float(x), 5) for x in v]
def R4(p): return [R(q) for q in p]
def spl(n, pts, c, blend=0, **k): return {"name": n, "points": [R(p) for p in pts], "color": c, "blend": blend, "curvature": 1, **k}
def rod(n, a, b, r, c, **k): return {"name": n, "brush": "cylinder", "from": R(a), "to": R(b), "radius": round(r, 5), "color": c, "blend": k.pop("blend", 0), "round": k.pop("round", 0), **k}
def T(is_, aka, mats, mount, setting, **k):
    return {"schema": 1, "is": is_, "aka": aka, "mount": mount, "setting": setting, "layers": {n: ({"material": v} if isinstance(v, str) else v) for n, v in mats.items()}, **k}
def save(d, about, tags, layers, cand="c02"):
    p = ROOT / d / "candidates" / f"{cand}.json"
    json.dump({"about": about, "tags": tags, "layers": layers}, open(p, "w"), indent=1, default=float); print(d.split("/")[-1], cand)
def ring(n, at, ro, ri, h, c, axis="y", rnd=0, **k):
    q = {} if axis == "y" else {"axis": axis}
    return grp(n, [cyl("o", [0, 0, 0], ro, h, c, round=rnd, **q), cyl("i", [0, 0, 0], ri, h*3, c, mode="sub", **q)], at=list(at), **k)
def inter(n, kids, **k): return grp(n, kids, mode="intersect", **k)
def tri_flat(n, pts, y, h, c):
    """Flat triangle lying on the table (x, z points)."""
    (x0, z0), (x1, z1), (x2, z2) = pts
    P = pts if (x1-x0)*(z2-z0)-(x2-x0)*(z1-z0) > 0 else pts[::-1]
    kids = [box("base", [(x0+x1+x2)/3, y, (z0+z1+z2)/3], [.04, h, .04], c)]
    for i in range(3):
        (ax, az), (bx, bz) = P[i], P[(i+1) % 3]; a = math.atan2(bz-az, bx-ax); nx, nz = math.sin(a), -math.cos(a)
        kids.append(box(f"cut{i}", [(ax+bx)/2+nx*.03, y, (az+bz)/2+nz*.03], [.12, .03, .06], c, mode="sub", rotate=[0, -math.degrees(a), 0]))
    return grp(n, kids)
OUT = {}
def piece(f): OUT[f.__name__] = f; return f


# ================================================================ hairbrush
@piece
def hairbrush():
    P, P2, RU, BR, W = "#e8589a", "#c93f80", "#4a3f4c", "#5b5560", "#fbf7f2"
    hz = -.052
    body = grp("body", [cyl("head", [0, .012, hz], .5, .024, P, round=.75),
                        ball("throat", [0, .012, .010], [.040, .020, .060], P, blend=.022),
                        ball("neck", [0, .012, .040], [.024, .018, .075], P, blend=.016),
                        ball("grip", [0, .012, .092], [.038, .022, .086], P, blend=.022)])
    body["children"][0]["size"] = [.100, .024, .132]
    pl = [body, cyl("hang_hole", [0, .012, .114], .0065, .08, P2, mode="sub"),
          grp("lip", [S("cylinder", "o", [0, 0, 0], [.086, .006, .116], P2), S("cylinder", "i", [0, 0, 0], [.078, .02, .108], P2, mode="sub")], at=[0, .024, hz])]
    pad = [S("cylinder", "pad", [0, .0255, hz], [.080, .011, .110], RU, round=.8)]
    shafts = grp("pins", [rod("pin", (0, .027, 0), (0, .047, 0), .0023, BR), ball("tip", [0, .0475, 0], .0066, W)], repeat=lin(7, 1, 10, .0110, 0, .0108))
    stag = grp("field", [grp("a", [shafts], at=[0, 0, 0]), inter("clip", [S("cylinder", "e", [0, .04, 0], [.076, .06, .105], W)])], at=[0, 0, hz])
    tags = T("hairbrush", ["hair brush", "brush"], {"Plastic": "plastic", "Rubber": "rubber", "Plastic_bristles": "plastic"}, "surface", ["home", "bath"])
    save(PR+"hairbrush", "Pink paddle hairbrush lying bristles up: an oval head with a raised lip, a dark rubber cushion, rows of bristles with white balls on the tips, a waisted handle with a hanging hole.",
         tags, [L("Plastic", pl, .35), L("Rubber", pad, .7), L("Plastic_bristles", [stag], .4)])


# ================================================================ hanger
@piece
def hanger():
    W, W2, ST = "#d9a566", "#b9824a", "#c5cbd1"
    arm = grp("arm", [grp("curve", [spl("shoulder", [(0, 1.50, 0, .19), (.75, 1.19, 0, .18), (1.45, .82, 0, .18), (2.06, .56, 0, .15)], W)], size=.1),
                      inter("flat", [box("slab", [.10, .11, 0], [.30, .20, .0165], W, round=.3)])], mirror="x")
    wood = [arm, box("neck", [0, .148, 0], [.050, .036, .0165], W, round=.4),
            rod("bar", (-.198, .052, 0), (.198, .052, 0), .0065, W2),
            cyl("notch", [.162, .0915, 0], .0075, .08, W2, axis="z", mode="sub", mirror="x"),
            box("joint_line", [0, .15, 0], [.0022, .08, .08], W2, mode="sub")]
    hook = [cyl("ferrule", [0, .172, 0], .0085, .016, ST, round=.3),
            grp("wire", [spl("hook", [(0, 1.68, 0, .042), (0, 2.02, 0, .042), (.10, 2.22, 0, .042), (.30, 2.36, 0, .042), (.22, 2.56, 0, .042), (-.02, 2.60, 0, .042), (-.22, 2.46, 0, .042), (-.24, 2.34, 0, .048)], ST)], size=.1)]
    tags = T("hanger", ["coat hanger", "clothes hanger"], {"Wood": "wood", "Steel": "steel"}, "wall", ["home"])
    save(PR+"hanger", "Wooden coat hanger: two curved shoulders with skirt notches and rounded ends, a centre joint, a trouser bar, a steel ferrule and a bent wire hook.",
         tags, [L("Wood", wood, .55), L("Steel", hook, .3, .85)])


# ================================================================ lighter
@piece
def lighter():
    C, C2, C3, DK, WK = "#c6cbd0", "#8e949b", "#dde1e5", "#3b3f44", "#e9dcc0"
    case = [box("case", [0, .0195, 0], [.038, .039, .0135], C, round=.22),
            box("lip", [0, .0387, 0], [.0345, .0014, .011], C3, round=.2),
            box("hinge_barrel", [-.0192, .037, 0], [.0028, .011, .006], C2, round=.6),
            # wind guard
            grp("guard", [box("shell", [-.0022, .048, 0], [.023, .019, .0108], C3, round=.25),
                          box("cavity", [-.0022, .055, 0], [.0196, .02, .0076], DK, mode="sub"),
                          cyl("hole", [-.0022, .048, 0], .0019, .03, DK, axis="z", mode="sub", repeat=lin(3, 2, 1, .0068, .0068, 0))]),
            box("post", [.0118, .044, 0], [.0045, .012, .0085], C2, round=.15),
            grp("wheel", [cyl("disc", [0, 0, 0], .0056, .0062, DK, axis="z", round=.1),
                          box("tooth", [0, 0, 0], [.0012, .0022, .0064], C2, repeat=rad(14, .0056, "z")),
                          cyl("axle", [0, 0, 0], .0017, .0096, C3, axis="z", round=.3)], at=[.0122, .0515, 0]),
            cyl("flint_tube", [.0128, .0405, 0], .0028, .006, "#b8933e", round=.2),
            cyl("rivet", [-.0155, .0412, 0], .0026, .009, C2, axis="z", round=.4)]
    lid_in = grp("lid_body", [box("shell", [.019, .0105, 0], [.038, .021, .0135], C, round=.25),
                              box("inside", [.019, .0015, 0], [.0346, .032, .0104], DK, mode="sub", round=.1)])
    lid = [grp("lid", [lid_in], at=[-.019, .0388, 0], rotate=[0, 0, 112]),
           cyl("knuckle", [-.0196, .0392, 0], .0027, .009, C2, axis="z", round=.3),
           box("cam", [-.0165, .0412, 0], [.007, .0028, .004], C2, round=.3)]
    wick = [rod("wick", (-.0022, .044, 0), (-.0014, .0615, 0), .00165, WK, round=.6), ball("char", [-.0014, .0615, 0], .0036, "#5a4a3c")]
    tags = T("lighter", ["cigarette lighter", "pocket lighter", "flip lighter"], {"Steel": {"material": "steel", "hollow": True}, "Lid": {"material": "steel", "hollow": True}, "Wick": "cotton"}, "surface", ["home"],
             parts={"lid": {"layers": ["Lid"], "joint": "hinge", "pivot": [-.019, .0388, 0], "axis": [0, 0, 1]}},
             sockets={"flame": {"for": "fire", "at": [-.0014, .063, 0], "size": .006}})
    save(PR+"lighter", "Brushed metal flip-top lighter standing open: rounded case, the hollow lid swung back on its knuckle hinge, a pierced wind guard with the wick in it, a toothed spark wheel on its axle above the flint tube. No flame: a socket on the wick.",
         tags, [L("Steel", case, .3, .9), L("Lid", lid, .3, .9), L("Wick", wick, .9)])


# ================================================================ perfume bottle
@piece
def perfume_bottle():
    G, G2, GO, GO2, RU, RU2 = "#f2a3c8", "#e98ab8", "#e0b64c", "#b98f34", "#c9568f", "#a94276"
    cy = .040
    glass = [ball("globe", [0, cy, 0], [.074, .074, .074], G), box("flat", [0, -.02, 0], [.2, .05, .2], G, mode="sub"),
             ball("flute", [0, cy, 0], [.0085, .056, .0085], G2, mode="sub", blend=.002, repeat=rad(16, .0388)),
             cyl("foot", [0, .0075, 0], .0235, .007, G, round=.3),
             cyl("shoulder", [0, .0765, 0], .0130, .012, G, round=.3, blend=.006)]
    brass = [cyl("collar", [0, .0885, 0], .0140, .017, GO, round=.12),
             cyl("bead", [0, .0815, 0], .0155, .004, GO2, round=.8), cyl("bead2", [0, .0962, 0], .0155, .004, GO2, round=.8),
             lathe("spray", [0, .1095, 0], [[.0060, -.0125], [.0052, -.007], [.0092, -.001], [.0096, .004], [.0050, .010], [0, .0125]], GO),
             cyl("nozzle", [0, .112, .0115], .0028, .008, GO2, axis="z", round=.3),
             rod("tube", (.006, .1100, 0), (.030, .1100, 0), .0032, GO), cyl("ferrule", [.030, .110, 0], .0075, .008, GO, axis="x", round=.3)]
    bulb = [ball("bulb", [.052, .110, 0], [.042, .030, .030], RU),
            cyl("neck", [.033, .110, 0], .0062, .008, RU2, axis="x", round=.4, blend=.004),
            ball("button", [.0735, .110, 0], [.006, .010, .010], RU2)]
    tags = T("perfume_bottle", ["perfume", "scent bottle"], {"Clear_glass": {"material": "clear_glass", "hollow": True}, "Brass": "brass", "Rubber": "rubber"}, "surface", ["home", "bedroom"])
    save(PR+"perfume_bottle", "Round fluted pink glass scent bottle on a foot ring, a gold collar with two beads, a gold spray head with its nozzle and a side tube to a rose squeeze bulb.",
         tags, [L("Clear_glass", glass, .08, .1), L("Brass", brass, .25, .85), L("Rubber", bulb, .7)])


# ================================================================ photo album
@piece
def photo_album():
    RD, RD2, ST, PA, PA2, GO = "#a92f3c", "#83222e", "#dfa9a0", "#f3ead3", "#d9ccab", "#e0b64c"
    w, d = .232, .286
    le = [box("back", [.004, .007, 0], [w, .014, d], RD, round=.3), box("front", [.004, .060, 0], [w, .014, d], RD, round=.3),
          grp("spine", [S("cylinder", "s", [-w/2+.010, .0335, 0], [.036, d, .067], RD, axis="z", round=.08),
                        box("half", [-w/2+.035, .0335, 0], [.05, .1, d+.02], RD, mode="sub")]),
          box("spine_back", [-w/2+.014, .0335, 0], [.014, .060, d], RD),
          grp("band", [S("cylinder", "b", [-w/2+.010, .0335, 0], [.0415, .009, .0715], RD2, axis="z", round=.3),
                       box("half", [-w/2+.036, .0335, 0], [.05, .1, .03], RD2, mode="sub")], repeat=lin(1, 1, 4, 0, 0, .068)),
          box("joint", [-w/2+.030, .067, 0], [.004, .004, d+.01], RD2, mode="sub"),
          # stitched border on the cover
          box("stitch_x", [.016, .0672, .128], [.180, .0016, .0028], ST, mode="sub", mirror="z"),
          box("stitch_z", [.106, .0672, 0], [.0028, .0016, .256], ST, mode="sub"),
          box("stitch_z2", [-.072, .0672, 0], [.0028, .0016, .256], ST, mode="sub"),
          # strap round the fore edge
          box("strap_top", [.104, .0688, 0], [.050, .006, .034], RD2, round=.45),
          box("strap_side", [.1265, .040, 0], [.008, .060, .034], RD2, round=.45)]
    pa = [box("block", [.000, .0335, 0], [w-.030, .040, d-.014], PA, round=.05),
          box("leaf_cut", [.11, .0240, 0], [.02, .0016, d], PA2, mode="sub", repeat=lin(1, 3, 1, 0, .0095, 0)),
          box("leaf_cut2", [0, .0240, .140], [w, .0016, .012], PA2, mode="sub", repeat=lin(1, 3, 1, 0, .0095, 0))]
    # the snapshot, stuck on the cover: white border, sky, hills, sun
    px, pz, y = .014, -.012, .0668
    photo = [box("print", [0, y, 0], [.118, .0030, .094], "#fbfaf6", round=.1),
             box("sky", [0, y+.0012, -.004], [.102, .0020, .070], "#7cc0ea"),
             cyl("sun", [.028, y+.0019, -.022], .010, .0016, "#f6c530"),
             grp("hills", [cyl("hill", [-.022, y+.0016, .034], .040, .0018, "#4f9a52"), cyl("hill2", [.030, y+.0017, .040], .034, .0018, "#76b44e"),
                           inter("crop", [box("r", [0, y, -.004], [.102, .05, .070], "#4f9a52")])]),
             cyl("cloud", [-.026, y+.0019, -.022], .008, .0016, "#f4f8fc"), cyl("cloud2", [-.015, y+.0019, -.020], .006, .0016, "#f4f8fc")]
    pa.append(grp("snapshot", photo, at=[px, 0, pz], rotate=[0, -5, 0]))
    br = []
    for i, (sx, sz) in enumerate([(1, 1), (1, -1)]):
        cx, cz = .004+w/2, sz*d/2
        for k, yy in enumerate((.0605, .0065)):
            br.append(grp(f"corner{i}{k}", [box("plate", [cx-sx*.016, yy, cz-sz*.016], [.036, .0165, .036], GO, round=.1),
                                             inter("tri", [box("t", [cx, yy, cz], [.052, .03, .052], GO, rotate=[0, 45, 0])])]))
    br += [cyl("snap", [.103, .0725, 0], .0085, .004, GO, round=.6), cyl("snap_pin", [.103, .0745, 0], .0035, .003, "#b98f34", round=.6)]
    tags = T("photo_album", ["album", "scrapbook", "picture book of photos"], {"Leather": "leather", "Paper": "paper", "Brass": "brass"}, "surface", ["home"])
    save(PR+"photo_album", "Thick red leather album lying closed: rounded spine with four raised bands, a hinge groove, stitched border, a strap with a brass snap over the fore edge, brass corners, cream pages and a snapshot of hills and sun stuck on the cover.",
         tags, [L("Leather", le, .6), L("Paper", pa, .85), L("Brass", br, .3, .85)])


# ================================================================ postcard
@piece
def postcard():
    W, H = .170, .118
    card = [box("card", [0, H/2, 0], [W, H, .0044], "#f7f2e4", round=.03)]
    z = .0022
    def flat(n, x, y, w, h, c, dz, **k): return box(n, [x, y, z+dz/2], [w, h, dz], c, **k)
    def disc(n, x, y, rx, ry, c, dz): return S("cylinder", n, [x, y, z+dz/2], [2*rx, dz, 2*ry], c, axis="z")
    def tri(n, pts, c, dz, h=.2):
        (x0, y0), (x1, y1), (x2, y2) = pts
        kids = [box("base", [(x0+x1+x2)/3, (y0+y1+y2)/3, z+dz/2], [.12, .12, dz], c)]
        area = (x1-x0)*(y2-y0)-(x2-x0)*(y1-y0); P = pts if area > 0 else pts[::-1]
        for i in range(3):
            (ax, ay), (bx, by) = P[i], P[(i+1) % 3]; a = math.atan2(by-ay, bx-ax); nx, ny = math.sin(a), -math.cos(a)
            kids.append(box(f"cut{i}", [(ax+bx)/2+nx*.1, (ay+by)/2+ny*.1, z], [.4, .2, .03], c, mode="sub", rotate=[0, 0, math.degrees(a)]))
        return grp(n, kids)
    iw, ih = .154, .102; cy = H/2
    pic = [flat("sky", 0, cy, iw, ih, "#8fd0f0", .0010), flat("sky_top", 0, cy+.036, iw, .030, "#66b6e8", .0013),
           disc("sun", .048, cy+.027, .012, .012, "#ffd23a", .0018),
           disc("c1", -.046, cy+.030, .016, .007, "#ffffff", .0018), disc("c2", -.034, cy+.035, .012, .009, "#ffffff", .0019), disc("c3", -.022, cy+.030, .013, .006, "#ffffff", .00185),
           flat("sea", 0, cy-.026, iw, .050, "#1f7fbe", .0021), flat("sea_far", 0, cy-.006, iw, .010, "#3f9fd2", .0023),
           flat("wave", -.030, cy-.022, .030, .0026, "#bfe6f7", .0028, round=.9), flat("wave2", .048, cy-.040, .034, .0026, "#bfe6f7", .0028, round=.9), flat("wave3", -.050, cy-.040, .022, .0026, "#bfe6f7", .0028, round=.9),
           grp("island", [disc("sand", -.033, cy-.012, .036, .011, "#f2d58a", .0030), disc("green", -.035, cy-.006, .028, .015, "#3f9a4a", .0033),
                          inter("crop", [box("r", [0, cy+.04, z], [.3, .11, .05], "#3f9a4a")])]),
           rod("trunk", (-.040, cy+.000, z+.0020), (-.030, cy+.028, z+.0020), .0024, "#8a5a2e"),
           *[S("cylinder", f"frond{i}", [-.030+dx, cy+.028+dy, z+.0022], [.024, .0036, .0086], "#2f8a3c", rotate=[90, 0, a]) for i, (dx, dy, a) in enumerate([(-.010, .001, -12), (.010, .001, 16), (-.006, .007, 40), (.007, -.006, -40)])],
           tri("sail", [(.032, cy-.014), (.032, cy+.022), (.054, cy-.014)], "#ffffff", .0034), tri("jib", [(.028, cy-.014), (.028, cy+.012), (.014, cy-.014)], "#e8453c", .0036),
           flat("mast", .030, cy+.004, .0024, .040, "#6a4a30", .0032),
           tri("hull", [(.008, cy-.017), (.062, cy-.017), (.035, cy-.040)], "#8a4a2a", .0030)]
    # crop the hull point off
    pic[-1]["children"].append(inter("keel", [box("r", [.035, cy-.022, z], [.08, .012, .05], "#8a4a2a")]))
    # back
    def bk(n, x, y, w, h, c, dz=.0010, **k): return box(n, [x, y, -z-dz/2], [w, h, dz], c, **k)
    ink = "#5a6170"
    back = [bk("divider", -.002, H/2, .0022, .086, ink),
            *[bk(f"addr{i}", -.040, .066-i*.015, .056 if i < 3 else .036, .0022, ink) for i in range(4)],
            *[bk(f"msg{i}", .040, .088-i*.012, .060 if i % 3 != 2 else .040, .0022, "#6d86b8") for i in range(6)],
            grp("stamp", [bk("s", -.059, .091, .030, .034, "#e8706a", .0012), cyl("perf", [-.059, .091+.017, -z], .0022, .02, "#e8706a", axis="z", mode="sub", repeat=lin(5, 1, 1, .0064, 0, 0)),
                          cyl("perf2", [-.059, .091-.017, -z], .0022, .02, "#e8706a", axis="z", mode="sub", repeat=lin(5, 1, 1, .0064, 0, 0)),
                          cyl("perf3", [-.059-.015, .091, -z], .0022, .02, "#e8706a", axis="z", mode="sub", repeat=lin(1, 5, 1, 0, .0068, 0)),
                          cyl("perf4", [-.059+.015, .091, -z], .0022, .02, "#e8706a", axis="z", mode="sub", repeat=lin(1, 5, 1, 0, .0068, 0))]),
            bk("stamp_in", -.059, .091, .020, .024, "#f8efdc", .0016), cyl("stamp_sun", [-.059, .095, -z-.0012], .0058, .0014, "#f2a93b", axis="z"), bk("stamp_sea", -.059, .0845, .020, .008, "#3f8fc4", .0019),
            ring("postmark", [-.032, .094, -z-.0004], .0125, .0103, .0010, ink, axis="z")]
    tags = T("postcard", ["post card", "greeting card"], {"Cardboard": "cardboard", "Paper": "paper"}, "surface", ["home"])
    save(PR+"postcard", "Picture postcard standing: white margin round a sunny sea with clouds, an island with a palm and a sailing boat; on the back a stamp with perforations, a postmark ring, a divider and lines of writing (no letters).",
         tags, [L("Cardboard", card, .85), L("Paper", pic+back, .7)])


# ================================================================ quilt
@piece
def quilt():
    CR, CR2 = "#f3e7cc", "#cdb78e"
    W, D = .54, .40
    def body(d=0, c=CR):
        x = lambda n, at, size, **k: box(n, at, [s+2*d for s in size], c, **k)
        return [x("low", [.030, .042, 0], [W-.06, .082, D], round=.62), x("high", [.022, .126, -.004], [W-.07, .082, D-.016], round=.68),
                x("core", [-.02, .084, -.002], [W-.14, .030, D-.075]),
                S("cylinder", "fold", [-W/2+.086, .084, -.002], [.168+2*d, D-.008+2*d, .168+2*d], c, axis="z", round=.3, blend=.004)]
    cloth = [*body(),
             ring("curl", [-W/2+.092, .084, D/2], .044, .034, .020, CR2, axis="z", rnd=.6, mode="sub"),
             ring("curl_b", [-W/2+.092, .084, -D/2], .044, .034, .020, CR2, axis="z", rnd=.6, mode="sub"),
             box("curl_tail", [-W/2+.16, .0845, D/2], [.11, .0085, .022], CR2, mode="sub", round=.7),
             box("curl_tail_b", [-W/2+.16, .0845, -D/2], [.11, .0085, .022], CR2, mode="sub", round=.7)]
    cols = ["#c96a6c", "#8aa6c2", "#a9b89a", "#dcc08a"]
    nx, nz = 6, 5; px, pz = .090, .0815
    pieces = []
    for k, col in enumerate(cols):
        cells = []
        for i in range(nx):
            for j in range(nz):
                for h, yy in enumerate((.042, .126)):
                    t = (i+j+h) % 2
                    if t == 0 and ((i+2*j+3*h)//2) % 4 == k:
                        cells.append(box(f"sq{i}{j}{h}", [(i-(nx-1)/2)*px, yy, (j-(nz-1)/2)*pz], [px, .084, pz], col))
        pieces.append(grp(f"patch{k}", [grp("squares", cells), grp("skin", body(.0009, col), mode="intersect")]))
    small = [box(f"d{i}{j}", [(i-(nx-1)/2)*px, .17, (j-(nz-1)/2)*pz], [.026, .05, .026], "#b9685f", rotate=[0, 45, 0]) for i in range(nx) for j in range(nz) if (i+j) % 2 == 0]
    pieces.append(grp("sprigs", [grp("s", small), grp("skin", body(.0006, "#b9685f"), mode="intersect")]))
    tags = T("quilt", ["blanket", "patchwork quilt", "comforter"], {"Cotton": "cotton"}, "surface", ["home", "bedroom"])
    save(PR+"quilt", "Patchwork quilt folded double into a soft stack: two puffy layers joined by a round fold with the curl showing at its ends, a patchwork of rose, blue, sage and straw squares between cream ones, small diamonds on the top cream squares.",
         tags, [L("Cotton", [grp("quilt", cloth), *pieces], .92)])


# ================================================================ stickers
@piece
def stickers():
    WH, PA = "#fbfaf6", "#e9e5da"
    paper = [box("sheet", [0, .0022, 0], [.130, .0044, .176], PA, round=.06)]
    y0 = .0046
    def star(r, c, h, y):
        ri = r*.50
        kids = [S("polygon", "core", [0, y, 0], [2*ri*1.02, h, 2*ri*1.02], c, points=5, rotate=[0, 36, 0])]
        for i in range(5):
            pt = lambda rr, deg: (rr*math.sin(math.radians(deg)), -rr*math.cos(math.radians(deg)))
            kids.append(tri_flat(f"pt{i}", [pt(r, i*72), pt(ri*.92, i*72+40), pt(ri*.92, i*72-40)], y, h, c))
        return kids
    def heart(r, c, h, y):
        return [cyl("l", [-r*.45, y, -r*.2], r*.55, h, c), cyl("rr", [r*.45, y, -r*.2], r*.55, h, c), box("v", [0, y, r*.15], [r*.99, h, r*.99], c, rotate=[0, 45, 0])]
    def flower(r, c, h, y): return [cyl("petal", [0, y, 0], r*.42, h, c, repeat=rad(5, r*.58)), cyl("mid", [0, y, 0], r*.5, h, c), cyl("eye", [0, y+.0004, 0], r*.30, h, "#f6c530")]
    def disc(r, c, h, y): return [cyl("d", [0, y, 0], r*.86, h, c), cyl("in", [0, y+.0004, 0], r*.52, h, "#f6a8c4" if c != "#f27fae" else "#fbd3e2")]
    def rainbow(r, c, h, y):
        out = []
        for i, (ro, col) in enumerate([(1.0, "#e8453c"), (.78, "#f6c530"), (.56, "#4ea85a"), (.34, "#3f8fd4")]):
            out.append(grp(f"arc{i}", [cyl("o", [0, y+i*.0001, r*.35], r*ro, h, col), cyl("i", [0, y, r*.35], r*(ro-.23), h*3, col, mode="sub"), inter("half", [box("k", [0, y, r*.35-r], [2.2*r, .01, 2*r], col)])]))
        return out
    def cat(r, c, h, y):
        return [ball("x", [0, y, 0], [.0001]*3, c), S("cylinder", "body", [0, y, r*.34], [r*.95, h, r*1.2], c), cyl("head", [0, y, -r*.34], r*.42, h, c),
                tri_flat("earl", [(-r*.42, -r*.55), (-r*.06, -r*.60), (-r*.34, -r*1.05)], y, h, c), tri_flat("earr", [(r*.42, -r*.55), (r*.06, -r*.60), (r*.34, -r*1.05)], y, h, c),
                box("tail", [r*.55, y, r*.70], [r*.75, h, r*.22], c, round=.9, rotate=[0, 35, 0]),
                cyl("eyel", [-r*.15, y+.0004, -r*.36], r*.07, h, "#2c2430"), cyl("eyer", [r*.15, y+.0004, -r*.36], r*.07, h, "#2c2430")]
    spots = [(-.042, -.064, star, .020, "#3fa9e0"), (.001, -.065, star, .021, "#f6c22c"), (.043, -.063, flower, .019, "#8a5cc4"),
             (-.043, -.023, heart, .017, "#e8453c"), (0, -.022, disc, .019, "#f27fae"), (.043, -.022, star, .019, "#e8453c"),
             (-.041, .019, rainbow, .020, ""), (.003, .020, star, .020, "#67b84c"), (.044, .018, heart, .014, "#f27fae"),
             (-.043, .062, cat, .019, "#9a6cc8"), (.000, .063, flower, .019, "#ee8a2a"), (.043, .060, star, .022, "#f6c22c"),
             (.022, -.043, star, .0085, "#c25bb0"), (-.022, .000, star, .0075, "#ee8a2a"), (.023, .041, heart, .0085, "#3fa9e0"), (-.021, .043, disc, .0085, "#3fb59a")]
    pl = []
    for i, (x, z, f, r, c) in enumerate(spots):
        kids = []
        if f is not rainbow: kids.append(grp("rim", f(r+(.0028 if r > .012 else .0018), WH, .0016, y0)) if f is not flower else grp("rim", [cyl("petal", [0, y0, 0], r*.42+.0025, .0016, WH, repeat=rad(5, r*.58)), cyl("mid", [0, y0, 0], r*.55, .0016, WH)]))
        if f in (star, heart):
            if f is star and c == "#c25bb0": pass
        kids.append(grp("face", [s for s in f(r, c, .0020, y0+.0008) if s["name"] != "x"]))
        if "rim" in kids[0]["name"]:
            kids[0]["children"] = [s for s in kids[0]["children"] if s["name"] not in ("x", "eyel", "eyer", "eye", "in")]
        pl.append(grp(f"sticker{i}", kids, at=[x, 0, z]))
    tags = T("stickers", ["sticker", "sticker sheet"], {"Paper": "paper", "Plastic": "plastic"}, "surface", ["home", "school"])
    save(PR+"stickers", "Sheet of stickers lying flat: stars, hearts, flowers, round badges, a rainbow and a cat, each with a white die-cut edge, among them the yellow star, red heart and purple flower.",
         tags, [L("Paper", paper, .85), L("Plastic", pl, .25)])


# ================================================================ cleaver
@piece
def cleaver():
    C, C2, E, WD, WD2, BR = "#c4cbd2", "#aab2ba", "#eef3f7", "#7a4524", "#5e3319", "#e2b95c"
    blade = grp("blade", [box("plate", [-.105, .056, 0], [.190, .106, .0068], C, round=.02),
                          inter("belly", [cyl("arc", [-.100, .320, 0], .320, .1, C, axis="z")]),
                          box("tip_cut", [-.200, .114, 0], [.040, .040, .05], C, mode="sub", rotate=[0, 0, 45]),
                          cyl("tip_round", [-.184, .093, 0], .016, .0068, C, axis="z"),
                          box("choil", [-.008, .012, 0], [.020, .030, .05], C, mode="sub", rotate=[0, 0, 0]),
                          cyl("hole", [-.176, .085, 0], .0095, .05, C2, axis="z", mode="sub")])
    edge = grp("edge", [cyl("arc", [-.100, .3195, 0], .3196, .0072, E, axis="z"), cyl("in", [-.100, .342, 0], .3235, .03, E, axis="z", mode="sub"),
                        inter("crop", [box("k", [-.105, .02, 0], [.172, .05, .02], E)])])
    steel = [blade, edge, box("bolster", [-.004, .078, 0], [.022, .038, .016], C2, round=.3),
             box("tang", [.062, .078, 0], [.125, .024, .0075], C2, round=.1)]
    def scale_(n, z):
        return grp(n, [box("grip", [.058, .078, z], [.108, .033, .0100], WD, round=.35),
                       ball("butt", [.112, .072, z], [.040, .045, .0105], WD, blend=.012),
                       ball("finger", [.020, .068, z], [.022, .024, .0095], WD, blend=.008)])
    wood = [scale_("left", .0083), scale_("right", -.0083)]
    brass = [cyl("rivet", [x, y, 0], .0055, .029, BR, axis="z", round=.3) for x, y in ((.030, .078), (.068, .078), (.110, .074))]
    for i, b in enumerate(brass): b["name"] = f"rivet{i}"
    tags = T("cleaver", ["meat cleaver", "chopper", "butcher's knife"], {"Steel": "steel", "Wood": "wood", "Brass": "brass"}, "held", ["kitchen"])
    save(KI+"cleaver", "Butcher's cleaver: a broad blade with a curved belly, a bright ground edge, a rounded tip corner and hanging hole, a bolster, a full tang between two shaped wooden scales held by three brass rivets.",
         tags, [L("Steel", steel, .28, .85), L("Wood", wood, .55), L("Brass", brass, .3, .85)])


# ================================================================ funnel
@piece
def funnel():
    O, O2 = "#f28a1e", "#d8700f"
    def cone_(y0, r0, y1, r1, n): return [[r0+(r1-r0)*i/n, y0+(y1-y0)*i/n] for i in range(n+1)]
    outer = lathe("outer", [0, .090, 0], [[.0095, -.090], [.0110, -.045], [.0124, -.008], [.0130, -.0035]]+cone_(.001, .0165, .074, .0715, 8)+[[.0725, .080]], O)
    inner = lathe("inner", [0, .090, 0], [[.0062, -.100], [.0075, -.045], [.0088, -.008], [.0094, -.003]]+cone_(.002, .0128, .074, .0675, 8)+[[.0685, .095]], O)
    inner["mode"] = "sub"
    pl = [outer, ring("lip", [0, .1705, 0], .0775, .0680, .0075, O, rnd=.8),
          grp("tab", [box("plate", [.089, .1700, 0], [.028, .0065, .028], O, round=.3), cyl("end", [.102, .1700, 0], .0140, .0065, O, round=.4),
                      cyl("hole", [.098, .170, 0], .0065, .05, O2, mode="sub")]),
          inner,
          box("slant", [0, -.010, 0], [.05, .030, .05], O2, mode="sub", rotate=[0, 0, 24]),
          box("rib", [0, .040, .0118], [.0036, .056, .0032], O, round=.4)]
    tags = T("funnel", ["pouring funnel", "filler"], {"Plastic": "plastic"}, "surface", ["kitchen"])
    save(KI+"funnel", "Orange plastic kitchen funnel: an open thin-walled cone with a rolled rim, a hanging tab with a hole, a long tapered spout cut at a slant and an air rib down the spout.",
         tags, [L("Plastic", pl, .35)])


# ================================================================ napkin
@piece
def napkin():
    RD, RD2, RD3, WH, GO = "#d8392f", "#b3241e", "#ee5c50", "#f6f1e8", "#e8bc4e"
    # a folded peak: a block sliced by four sloping planes
    y0, apex = .020, (-.012, .165, -.008)
    feet = {"l": (-.112, 0), "r": (.104, 0), "f": (0, .072), "b": (0, -.078)}
    def tent(d=0, c=RD):
        kids = [box("core", [0, y0+.09-.006, 0], [.30, .18, .24], c)]
        for n, (fx, fz) in feet.items():
            if fz == 0:
                dx, dy = apex[0]-fx, apex[1]-y0; a = math.atan2(dy, dx); nx, ny = -math.sin(a), math.cos(a)
                if ny < 0: nx, ny = -nx, -ny
                kids.append(box("cut_"+n, [(apex[0]+fx)/2+nx*(.15+d), (apex[1]+y0)/2+ny*(.15+d), 0], [.7, .30, .5], c, mode="sub", blend=.014, rotate=[0, 0, math.degrees(math.atan2(-nx, ny))]))
            else:
                dz, dy = apex[2]-fz, apex[1]-y0; L_ = math.hypot(dz, dy); ny, nz = abs(dz)/L_, (1 if fz > 0 else -1)*dy/L_
                kids.append(box("cut_"+n, [0, (apex[1]+y0)/2+ny*(.15+d), (apex[2]+fz)/2+nz*(.15+d)], [.6, .30, .5], c, mode="sub", blend=.014, rotate=[math.degrees(math.atan2(nz, ny)), 0, 0]))
        return kids
    def side_of(n, p0, p1, right, c):
        """Half space beside the line p0..p1 (seen from the front), as an intersect box."""
        a = math.atan2(p1[1]-p0[1], p1[0]-p0[0]); nx, ny = math.sin(a), -math.cos(a)
        if (nx > 0) != right: nx, ny = -nx, -ny
        return inter(n, [box("k", [(p0[0]+p1[0])/2+nx*.2, (p0[1]+p1[1])/2+ny*.2, 0], [.8, .4, .4], c, rotate=[0, 0, math.degrees(a)])])
    def curved(n, centre, r, c, outside=False):
        k = cyl("k", [centre[0], centre[1], 0], r, .5, c, axis="z")
        return grp(n, [k], mode="sub") if outside else inter(n, [k])
    def low(c): return inter("low", [box("k", [0, .12, 0], [.5, .200, .5], c)])
    creases = [rod(f"crease{i}", (apex[0]+.001, apex[1]-.030, z0*.20), (x1, .024, z0), .0046, RD2, mode="sub", blend=.010) for i, (x1, z0) in enumerate([(.050, .060), (-.070, -.052), (.040, -.066)])]
    # the two front flaps: each ends in a curved fold
    flap_r = grp("flap_right", [*tent(.0070, RD3), curved("edge", (.150, .010), .178, RD3), low(RD3)])
    flap_l = grp("flap_left", [*tent(.0036, RD2), curved("edge", (-.165, .000), .150, RD2), low(RD2)])
    base = [box("pad1", [0, .0065, 0], [.262, .013, .178], RD2, round=.75), box("pad2", [-.004, .0170, -.002], [.248, .011, .166], RD, round=.8)]
    roll = [rod("roll", (-.112, .030, .050), (-.030, .030, .083), .0115, RD3, round=.9)]
    def stripe(n, y, h, c, d): return grp(n, [box("band", [0, y, 0], [.4, h, .4], c), grp("skin", tent(d, c), mode="intersect")])
    cloth = [*base, grp("tent", [*tent(), *creases]), flap_l, flap_r, *roll, stripe("stripe_lo", .050, .0060, WH, .0080), stripe("stripe_hi", .062, .0060, WH, .0080)]
    gold = [grp("band", [grp("skin", tent(.0090, GO)), curved("out", (.150, .010), .178, GO), curved("in", (.150, .010), .167, GO, outside=True), low(GO)])]
    tags = T("napkin", ["serviette", "cloth napkin"], {"Cloth": "cloth", "Brass": "brass"}, "surface", ["kitchen"])
    save(KI+"napkin", "Red cloth napkin folded into a peak on a folded base: two overlapping front flaps with curved fold edges, a golden band along the outer flap, creases, a rolled corner and two white stripes.",
         tags, [L("Cloth", cloth, .9), L("Brass", gold, .3, .85)])


# ================================================================ nutcracker
@piece
def nutcracker():
    C, C2, C3, RD, RD2 = "#c9d0d7", "#9aa3ab", "#e3e8ec", "#d63a32", "#a82a24"
    y = .0115
    def leg(s):
        g = grp("leg", [spl("bow", [(0, .115, -.80, .075), (s*.20, .115, -.62, .10), (s*.24, .115, -.42, .10), (s*.11, .115, -.19, .085), (s*.14, .115, .02, .075), (s*.25, .115, .40, .068), (s*.34, .115, .78, .062)], C)], size=.1)
        grip = grp("grip", [rod("sleeve", (s*.0200, y, .014), (s*.0345, y, .084), .0105, RD, round=.55),
                            rod("band", (s*.0207, y, .0175), (s*.0222, y, .0245), .0115, RD2, round=.3),
                            ball("cap", [s*.0346, y, .0845], .021, RD)])
        teeth = [rod(f"tooth{i}", (s*(.0165-.001*abs(i-1)), y-.0085, -.0505+i*.0085), (s*(.0165-.001*abs(i-1)), y+.0085, -.0505+i*.0085), .0028, C2, round=.4) for i in range(3)]
        return [g, grip, *teeth]
    a = leg(-1); a += [cyl("eye", [0, .0165, -.079], .0125, .0065, C, round=.3), cyl("rivet", [0, .021, -.079], .0062, .006, C3, round=.6)]
    b = leg(1); b += [cyl("eye", [0, .0065, -.079], .0125, .0065, C, round=.3)]
    tags = T("nutcracker", ["nut cracker", "walnut cracker"], {"Steel": "steel", "Steel_arm": "steel"}, "surface", ["kitchen"],
             parts={"arm": {"layers": ["Steel_arm"], "joint": "hinge", "pivot": [0, y, -.079], "axis": [0, 1, 0]}})
    save(KI+"nutcracker", "Lever nutcracker lying flat: two steel legs bowed into a round toothed jaw for the nut, pinched in below it and spreading to two red grips with collars and rounded ends, joined by a riveted hinge.",
         tags, [L("Steel", a, .28, .85), L("Steel_arm", b, .28, .85)])


# ================================================================ thermos
@piece
def thermos():
    G, G2, SI, SI2, BK = "#2f8f5a", "#256f47", "#cfd6dc", "#a7afb6", "#25282b"
    body = lathe("body", [0, .105, 0], [[.040, -.105], [.0455, -.098], [.0455, .078], [.043, .092], [.036, .103], [.034, .105]], G)
    steel = [body, cyl("base_band", [0, .016, 0], .0475, .026, SI, round=.12), cyl("top_band", [0, .178, 0], .0470, .016, SI, round=.15),
             ring("line", [0, .040, 0], .06, .0442, .0028, G2, mode="sub"), ring("line2", [0, .160, 0], .06, .0442, .0028, G2, mode="sub"),
             cyl("neck", [0, .215, 0], .0335, .016, SI2, round=.1)]
    plastic = [cyl("seal", [0, .2125, 0], .0385, .009, BK, round=.3),
               grp("handle", [rod("upright", (.075, .062, 0), (.075, .160, 0), .0085, BK, round=.9),
                              rod("top", (.040, .176, 0), (.075, .160, 0), .0085, BK, round=.6), rod("bottom", (.040, .046, 0), (.075, .062, 0), .0085, BK, round=.6),
                              ball("k1", [.075, .160, 0], .017, BK), ball("k2", [.075, .062, 0], .017, BK),
                              box("lug", [.047, .176, 0], [.012, .018, .022], BK, round=.3), box("lug2", [.047, .046, 0], [.012, .018, .022], BK, round=.3)])]
    cup = [lathe("cup", [0, .2555, 0], [[.0405, -.0385], [.0415, -.034], [.040, .018], [.0365, .030], [.029, .0368], [.016, .0395], [0, .0405]], SI),
           ring("cup_rim", [0, .2205, 0], .0430, .0380, .006, SI2, rnd=.5), ring("cup_line", [0, .262, 0], .06, .0396, .0022, SI2, mode="sub")]
    tags = T("thermos", ["vacuum flask", "flask", "hot drink bottle"], {"Steel": {"material": "steel", "hollow": True}, "Plastic": "plastic", "Aluminium_cup": "aluminium"}, "surface", ["camp", "kitchen"],
             parts={"cup": {"layers": ["Aluminium_cup"], "joint": "loose"}})
    save(KI+"thermos", "Green vacuum flask with a rounded shoulder, silver base and top bands, grooves, a black seal ring, a black loop handle and a domed silver cup screwed on top.",
         tags, [L("Steel", steel, .3, .6), L("Plastic", plastic, .45), L("Aluminium_cup", cup, .25, .85)])


# ================================================================ toothpicks
@piece
def toothpicks():
    B, B2, B3, W1, W2 = "#2f7fd6", "#1f5fa8", "#6fb0ee", "#f6dcae", "#eac88e"
    pot = [lathe("pot", [0, .022, 0], [[.0220, -.022], [.0245, -.019], [.0245, .019], [.0235, .022]], B),
           cyl("bore", [0, .030, 0], .0205, .050, B2, mode="sub"),
           ring("lip", [0, .0435, 0], .0258, .0205, .0042, B3, rnd=.6), ring("thread", [0, .0375, 0], .0253, .0240, .0022, B3, rnd=.6),
           ring("foot_band", [0, .007, 0], .0253, .0238, .0036, B3, rnd=.5)]
    rnd = random.Random(7); wood = [cyl("bundle", [0, .012, 0], .0207, .014, W2)]
    k = 0
    for i in range(46):
        r = .0178*math.sqrt((i+.5)/46); a = i*2.39996
        x, z = r*math.cos(a), r*math.sin(a)
        lx, lz = x*.42+rnd.uniform(-.0035, .0035), z*.30+rnd.uniform(-.0035, .0035)
        top = .083+rnd.uniform(-.004, .004)-r*.30
        p0 = (x*.85, .010, z*.85); p1 = (x+lx, top, z+lz); c = W1 if i % 3 else W2
        d = [p1[j]-p0[j] for j in range(3)]; h = math.sqrt(sum(v*v for v in d))
        wood.append(lathe(f"pick{i}", [(p0[j]+p1[j])/2 for j in range(3)], R4([[.00080, -h/2], [.00130, -h*.36], [.00130, h*.26], [.00012, h/2]]), c, rotate=euler_to(d)))
    tags = T("toothpicks", ["toothpick", "cocktail sticks"], {"Ceramic": "ceramic", "Lumber": "lumber"}, "surface", ["kitchen"])
    save(KI+"toothpicks", "Small blue holder with a lip, thread ring and foot band, packed with pointed wooden toothpicks that fan out above the rim.",
         tags, [L("Ceramic", pot, .2), L("Lumber", wood, .7)])


# ================================================================ amber
@piece
def amber():
    A, A2, A3, A4 = "#fca414", "#e8890a", "#ffad18", "#ffeab0"
    f = .0235
    def mass(d=0, c=A):
        e = lambda n, at, size, **k: ball(n, at, [s+2*d for s in size], c, **k)
        return [e("belly", [.004, .034, -.002], [.108, .068, .058]), e("crown", [-.012, .056, -.002], [.064, .058, .050], blend=.020),
                e("shoulder", [.030, .042, -.004], [.052, .050, .048], blend=.018), e("toe", [-.032, .026, 0], [.048, .042, .048], blend=.016)]
    lump = grp("lump", [*mass(),
                        box("front_face", [0, .05, f+.05], [.2, .2, .1], A3, mode="sub"),
                        box("floor", [0, -.05, 0], [.3, .104, .3], A2, mode="sub")])
    am = [lump,
          grp("clear_window", [S("cylinder", "w", [.001, .042, f-.0010], [.064, .0026, .044], A3, rotate=[90, 0, 10], round=.8)]),
          grp("glint", [S("cylinder", "g", [-.029, .060, f-.0006], [.007, .0026, .020], A4, rotate=[90, 0, -38], round=.8), cyl("g2", [-.035, .046, f-.0006], .0028, .0026, A4, axis="z", round=.8)])]
    I, I2, WG = "#4a1f08", "#6e3110", "#c9701c"
    z = f+.0008
    bug = [S("cylinder", "wing1", [.008, .055, f+.0003], [.016, .0022, .038], WG, rotate=[90, 0, -38], round=.5),
           S("cylinder", "wing2", [.018, .047, f+.0001], [.014, .0022, .034], WG, rotate=[90, 0, -64], round=.5),
           ball("abdomen", [.011, .035, z], [.022, .010, .0050], I2, rotate=[0, 0, -20]),
           ball("thorax", [-.002, .040, z], [.012, .010, .0055], I), ball("head", [-.0105, .0425, z], [.0082, .0082, .0050], I),
           ball("eye", [-.0125, .0442, z+.0020], .0028, "#20100a")]
    for i, pts in enumerate([[(-.004, .037), (-.016, .032), (-.019, .019)], [(-.001, .036), (-.006, .027), (-.003, .015)], [(.004, .036), (.012, .025), (.022, .019)], [(-.012, .045), (-.020, .052), (-.027, .051)]]):
        for j in range(2): bug.append(rod(f"leg{i}{j}", (*pts[j], z), (*pts[j+1], z), .00105, I, round=.6))
    tags = T("amber", ["amber stone", "fossil", "bug in amber"], {"Amber": "amber", "Shell_insect": "shell"}, "surface", ["home", "forest"])
    save(NA+"amber", "Polished lump of amber standing on a flat base, a flattened clear face with a glint, and a winged insect with legs and feelers showing in it.",
         tags, [L("Amber", [grp("real_size", am, size=.7)], .08, .1), L("Shell_insect", [grp("real_size", bug, size=.7)], .3)])


# ================================================================ anthill
PROF = [(.300, .000), (.262, .022), (.205, .062), (.150, .118), (.100, .180), (.070, .222), (.052, .238)]
def rad_at(y):
    for (r0, y0), (r1, y1) in zip(PROF, PROF[1:]):
        if y0 <= y <= y1: return r0+(r1-r0)*(y-y0)/(y1-y0), math.atan2(y1-y0, r0-r1)
    return PROF[-1][0], 0
@piece
def anthill():
    S1, S2, S3, AN = "#a5713f", "#8d5c30", "#b9854f", "#26160f"
    soil = [grp("mound", [lathe("cone", [0, .119, 0], [[r, y-.119] for r, y in PROF], S1),
                          ball("skirt", [.11, .0, .10], [.34, .07, .30], S1, blend=.04), ball("skirt2", [-.15, .0, -.07], [.30, .06, .34], S1, blend=.04),
                          ball("skirt3", [.10, .0, -.15], [.26, .055, .24], S1, blend=.04), ball("bulge", [-.075, .07, .06], [.16, .10, .15], S1, blend=.05),
                          box("floor", [0, -.1, 0], [1, .2, 1], S2, mode="sub")]),
            ring("rim", [0, .232, 0], .074, .032, .028, S3, rnd=.9, blend=.028),
            lathe("hole", [0, .238, 0], [[.012, -.070], [.024, -.030], [.040, .030]], "#3a2415", mode="sub"),
            ]
    rnd = random.Random(3)
    for i, a in enumerate([10, 55, 100, 150, 205, 250, 300, 338]):
        r = .30+rnd.uniform(-.005, .030); s = rnd.uniform(.022, .040)
        soil.append(ball(f"crumb{i}", [r*math.sin(math.radians(a)), s*.22, r*math.cos(math.radians(a))], [s*1.2, s*.75, s], S3 if i % 2 else S2))
    ants = []
    for i, (az, yy, head) in enumerate([(5, .075, 185), (38, .165, 200), (68, .045, 120), (125, .125, 170), (180, .08, 200), (225, .17, 160), (285, .06, 240), (325, .125, 175)]):
        r, sl = rad_at(yy)
        parts = [ball("abdomen", [0, .010, -.020], [.022, .018, .028], AN), ball("waist", [0, .009, -.001], [.011, .010, .020], AN),
                 ball("head", [0, .011, .017], [.018, .015, .018], AN)]
        for j, (dz, ez) in enumerate([(.006, .024), (-.001, -.002), (-.007, -.028)]):
            parts.append(grp(f"leg{j}", [rod("up", (.003, .010, dz), (.019, .016, (dz+ez)/2), .0030, AN), rod("down", (.019, .016, (dz+ez)/2), (.028, .001, ez), .0028, AN)], mirror="x"))
        parts.append(rod("feeler", (.004, .014, .022), (.016, .012, .042), .0026, AN, mirror="x"))
        a = math.radians(az)
        pos = [r*math.sin(a), yy-.001, r*math.cos(a)]
        ants.append(grp(f"ant{i}", [grp("tilt", [grp("turn", parts, rotate=[0, head, 0])], rotate=[math.degrees(sl), 0, 0])], at=R(pos), rotate=[0, az, 0]))
    tags = T("anthill", ["ant hill", "ant nest", "ants nest"], {"Soil": "soil", "Shell_ants": "shell"}, "ground", ["forest", "garden"])
    save(NA+"anthill", "Cone of brown earth spreading into a low skirt, a crumbled rim round the open nest hole, a few crumbs at the foot and eight black ants with six bent legs and feelers crawling on it.",
         tags, [L("Soil", soil, .95), L("Shell_ants", ants, .4)])


# ================================================================ bamboo
def unit(v):
    n = math.sqrt(sum(x*x for x in v)); return [x/n for x in v]
def euler_to(d, roll=0):
    """Rotation (deg) taking +y to direction d, the flat side (z) kept near +Z."""
    y = unit(d); ref = [0, 0, 1] if abs(y[2]) < .9 else [1, 0, 0]
    dot = sum(a*b for a, b in zip(ref, y)); z = unit([ref[i]-dot*y[i] for i in range(3)])
    x = [y[1]*z[2]-y[2]*z[1], y[2]*z[0]-y[0]*z[2], y[0]*z[1]-y[1]*z[0]]
    M = [[x[i], y[i], z[i]] for i in range(3)]
    return R([math.degrees(math.atan2(M[2][1], M[2][2])), math.degrees(-math.asin(max(-1, min(1, M[2][0])))), math.degrees(math.atan2(M[1][0], M[0][0]))])
def blade(n, at, d, length, width, thick, c, **k):
    """Pointed leaf: two cylinders cut each other into a lens, from `at` towards d."""
    a, b = width/2, length/2; Rr = (a*a+b*b)/(2*a)
    return grp(n, [grp("lens", [cyl("l", [Rr-a, b, 0], Rr, thick, c, axis="z"), inter("r", [cyl("c", [a-Rr, b, 0], Rr, thick*3, c, axis="z")]), inter("tip", [box("k", [0, b*.965, 0], [width*2, b*1.93, thick*3], c)])])], at=R(at), rotate=euler_to(d), **k)
@piece
def bamboo():
    rnd = random.Random(11)
    canes = [(-.02, .02, 3.05, .055, -.02, 0), (-.24, .08, 2.45, .047, -.13, .04), (.22, -.04, 2.70, .050, .10, -.03), (.34, .14, 1.95, .032, .24, .08), (-.16, -.22, 2.20, .035, -.07, -.12), (.10, .24, 1.45, .028, .06, .12), (-.36, -.06, 1.30, .026, -.20, -.02)]
    cane, leaf = [], []
    greens, nodec = ["#86b833", "#74a82c", "#94c23c"], "#d3dd8c"
    for i, (x, z, h, r, lx, lz) in enumerate(canes):
        nseg = max(4, round(h/.36)); col = greens[i % 3]
        P = lambda t, x=x, z=z, h=h, lx=lx, lz=lz: (x+lx*(.6*t+.4*t*t), .02+(h-.02)*t, z+lz*(.6*t+.4*t*t))
        for k in range(nseg):
            t0, t1 = k/nseg, (k+1)/nseg; rr = r*(1-.22*t0)
            cane.append(rod(f"c{i}_{k}", P(t0), P(t1), rr, col))
            p = P(t1); d = [P(min(1, t1))[j]-P(t1-.05)[j] for j in range(3)]
            if k < nseg-1:
                cane.append(grp(f"node{i}_{k}", [cyl("ridge", [0, 0, 0], rr*1.19, .030, nodec, round=.8), cyl("scar", [0, -.022, 0], rr*1.05, .018, "#5e8a24", round=.3)], at=R(p), rotate=euler_to(d)))
            else:
                cane.append(grp(f"cap{i}", [cyl("rim", [0, 0, 0], rr*1.08, .022, nodec, round=.3), cyl("bore", [0, .012, 0], rr*.62, .03, "#6b7a30", mode="sub")], at=R(p), rotate=euler_to(d)))
        # leaf sprays at upper nodes
        sprays = [k for k in range(2, nseg) if (k+i) % 2 == 0 or k >= nseg-2]
        for j, k in enumerate(sprays):
            t = k/nseg; p = P(t)
            az = math.radians(i*83+j*151+rnd.uniform(-20, 20))
            ox, oz = math.sin(az), math.cos(az)*.7
            tip = (p[0]+ox*.17, p[1]+.10, p[2]+oz*.17)
            cane.append(rod(f"twig{i}_{k}", p, tip, .011, "#6f9a2a", cone=.35))
            for q, (side, up, ln) in enumerate([(-.95, .10, .30), (-.35, -.55, .34), (.30, .55, .32), (.90, -.20, .36), (.05, .02, .38)]):
                if q == 4 and j % 2: continue
                d = (ox*.75+(-oz)*side*.75, up*.8+rnd.uniform(-.12, .12), oz*.75+ox*side*.75)
                leaf.append(blade(f"leaf{i}_{k}_{q}", [tip[c_]-unit(d)[c_]*.035 for c_ in range(3)], d, ln*1.5*rnd.uniform(.9, 1.15), .076, .024, ["#4f9a2c", "#64ac33", "#3f8426"][(q+j) % 3]))
    soil = [lathe("mound", [0, .045, 0], [[.55, -.045], [.46, -.010], [.28, .025], [0, .045]], "#8a5a34")]
    for i, (x, z, h) in enumerate([(.02, -.10, .28), (-.30, .20, .18)]):
        cane.append(lathe(f"shoot{i}", [x, .02+h/2, z], [[.038, -h/2], [.040, -h/6], [.024, h/4], [0, h/2]], "#b59a58"))
    tags = T("bamboo", ["bamboo plant", "bamboo stalks"], {"Bamboo": "bamboo", "Leaf": "leaf", "Soil": "soil"}, "ground", ["garden"])
    save(NA+"bamboo", "Clump of seven bamboo canes of different heights leaning a little apart, ringed joints with pale ridges and open cut tops, sprays of long pointed leaves on twigs, two young shoots, a low soil mound.",
         tags, [L("Bamboo", cane, .45), L("Leaf", leaf, .75), L("Soil", soil, .95)])


# ================================================================ buttercup
@piece
def buttercup():
    Y, Y2, Y3, GR, G2, G3 = "#ffd414", "#f2b800", "#e59a00", "#5c9a2e", "#458024", "#6fae38"
    def stem(n, pts): return grp(n, [spl("s", [(x*10, y*10, z*10, r*10) for x, y, z, r in pts], GR)], size=.1)
    stems = [stem("main", [(0, .005, 0, .0052), (.006, .08, 0, .0046), (.012, .15, .004, .0042), (.036, .215, .008, .0038), (.045, .268, .010, .0034)]),
             stem("left", [(.010, .11, .002, .0040), (-.030, .16, .010, .0036), (-.070, .195, .018, .0034), (-.082, .218, .020, .0032)]),
             stem("back", [(.008, .09, 0, .0040), (-.012, .17, -.025, .0036), (-.010, .245, -.040, .0034), (-.012, .285, -.042, .0032)]),
             stem("bud_r", [(.012, .14, .004, .0036), (.058, .165, .012, .0032), (.080, .200, .016, .0030)]),
             stem("bud_m", [(.012, .15, .004, .0034), (.000, .18, .018, .0030), (-.012, .198, .028, .0028)])]
    flowers = []
    def flower(n, at, tilt, turn, s):
        petal = grp("petal", [grp("cup", [S("cylinder", "blade", [0, .004, .022*s], [.034*s, .0065, .036*s], Y, round=.8),
                                          S("cylinder", "heart", [0, .0062, .013*s], [.013*s, .0062, .018*s], Y2, round=.8)], rotate=[-30, 0, 0])], repeat=rad(5, .0001))
        kids = [petal, ball("dome", [0, .007, 0], [.017*s, .012, .017*s], "#a9b92a"),
                ball("stamen", [0, .014, 0], .0065*s, Y3, repeat=rad(9, .0115*s))]
        return grp(n, kids, at=at, rotate=[tilt, turn, 0])
    flowers += [flower("f1", [.046, .272, .012], 52, 14, 1.12), flower("f2", [-.084, .221, .022], 58, -30, 1.05), flower("f3", [-.012, .290, -.042], 28, 170, .92)]
    flowers += [ball("bud", [.081, .210, .017], [.022, .026, .022], Y)]
    green = [*stems,
             ball("sepal", [.081, .202, .017], [.022, .012, .022], G3),
             ball("greenbud", [-.012, .204, .029], [.017, .019, .017], G3),
             *[ball(f"calyx{i}", p, [.016, .012, .016], G3) for i, p in enumerate([(.045, .268, .010), (-.082, .218, .020), (-.012, .285, -.042)])]]
    def cutleaf(n, base, d, s, col):
        d = unit(d); side = unit([d[2], 0, -d[0]]) if abs(d[1]) < .99 else [1, 0, 0]
        end = [base[i]+d[i]*.045*s for i in range(3)]
        kids = [rod("stalk", base, end, .0030, GR)]
        for j, (a, ln, w) in enumerate([(0, .070, .022), (.75, .058, .018), (-.75, .058, .018), (1.7, .040, .015), (-1.7, .040, .015)]):
            dd = [d[i]*math.cos(a)+side[i]*math.sin(a) for i in range(3)]
            a_ = math.atan2(dd[0], dd[2]); el = math.asin(max(-1, min(1, dd[1])))
            Rr = None; aw, b = w*s/2, ln*s/2; Rr = (aw*aw+b*b)/(2*aw)
            lens = grp("lens", [cyl("l", [Rr-aw, 0, b*.92], Rr, .0062, col), inter("r", [cyl("c", [aw-Rr, 0, b*.92], Rr, .02, col)])])
            kids.append(grp(f"lobe{j}", [lens], at=R(end), rotate=[-math.degrees(el), math.degrees(a_), 0]))
            if j < 3:
                for m, sg in enumerate((1, -1)):
                    b2 = ln*s*.24; aw2 = w*s*.22; R2 = (aw2*aw2+b2*b2)/(2*aw2)
                    tooth = grp("t", [cyl("l", [R2-aw2, 0, b2*.9], R2, .0058, col), inter("r", [cyl("c", [aw2-R2, 0, b2*.9], R2, .02, col)])], at=[sg*w*s*.20, 0, ln*s*.36], rotate=[0, sg*34, 0])
                    kids.append(grp(f"tooth{j}{m}", [tooth], at=R(end), rotate=[-math.degrees(el), math.degrees(a_), 0]))
        return grp(n, kids)
    green += [cutleaf("leaf_r", (.004, .055, 0), (1, .45, .25), 1.15, G2), cutleaf("leaf_l", (.003, .040, 0), (-1, .55, .15), 1.15, GR),
              cutleaf("leaf_b", (.004, .045, 0), (.2, .60, -1), .95, G2), cutleaf("leaf_f", (.002, .025, .002), (-.25, .35, 1), .80, GR),
              cutleaf("leaf_up", (.011, .128, .003), (.9, .55, -.2), .62, G2)]
    soil = [lathe("mound", [0, .007, 0], [[.052, -.007], [.042, .000], [.024, .005], [0, .007]], "#8a5a34")]
    tags = T("buttercup", ["buttercups", "yellow flower"], {"Soil": "soil", "Leaf": "leaf", "Flower": "flower"}, "surface", ["garden"])
    save(NA+"buttercup", "Buttercup plant: branching stems with three open cupped five-petal flowers ringed with stamens, a yellow bud and a green bud, deeply cut toothed leaves, a small patch of soil.",
         tags, [L("Soil", soil, .95), L("Leaf", green, .7), L("Flower", flowers, .25)])


# ================================================================ coal
@piece
def coal():
    rnd = random.Random(21)
    def lump(n, at, r, rot, c, sq=(1.15, .9, 1.0)):
        kids = [box("core", [0, 0, 0], [2*r*sq[0], 2*r*sq[1], 2*r*sq[2]], c, round=.06)]
        for i in range(4):
            a = [rnd.uniform(20, 70), rnd.uniform(0, 90), rnd.uniform(20, 70)]
            kids.append(inter(f"cut{i}", [box("k", [0, 0, 0], [2*r*rnd.uniform(1.08, 1.30)*sq[0], 2*r*rnd.uniform(1.08, 1.30)*sq[1], 2*r*rnd.uniform(1.10, 1.32)*sq[2]], c, rotate=R(a))]))
        return grp(n, kids, at=at, rotate=rot)
    C1, C2, C3 = "#3c404a", "#4a4e59", "#32353d"
    co = [lump("big", [-.02, .072, -.012], .068, [8, 24, -6], C1), lump("right", [.098, .042, .020], .045, [0, -30, 12], C2), lump("front", [.026, .036, .082], .039, [-10, 50, 4], C3),
          lump("left", [-.112, .037, .040], .041, [6, -15, -10], C2), lump("back", [.052, .038, -.092], .042, [0, 65, 8], C3), lump("on_top", [.034, .116, .016], .034, [20, 40, 25], C2),
          lump("small", [-.070, .022, .100], .025, [12, 10, 30], C1), lump("small2", [.118, .019, .082], .021, [0, 35, 15], C1)]
    tags = T("coal", ["coal lumps", "lump of coal", "charcoal lumps", "coals"], {"Coal": "coal"}, "surface", ["home", "town"])
    save(NA+"coal", "Small heap of angular black coal lumps with broken flat faces: one big lump, one resting on it and smaller ones round the foot.",
         tags, [L("Coal", co, .2, .35)])


# ================================================================ dirt pile
@piece
def dirt_pile():
    S1, S2, S3 = "#6f4427", "#5c371f", "#835233"
    def cone(n, at, r, h, **k):
        return lathe(n, [at[0], at[1]+h/2, at[2]], [[r, -h/2], [r*.80, -h*.36], [r*.50, -h*.05], [r*.24, h*.30], [r*.09, h*.46], [0, h/2]], S1, **k)
    soil = [grp("heap", [cone("main", [0, 0, 0], .52, .46), cone("side", [.23, 0, .10], .36, .27, blend=.07), cone("side2", [-.25, 0, -.08], .38, .30, blend=.07), cone("back", [.05, 0, -.24], .30, .23, blend=.06),
                         ball("skirt", [.20, 0, .28], [.55, .08, .42], S1, blend=.07), ball("skirt2", [-.36, 0, .18], [.48, .07, .40], S1, blend=.07), ball("skirt3", [.34, 0, -.18], [.46, .07, .40], S1, blend=.07),
                         box("floor", [0, -.2, 0], [3, .4, 3], S2, mode="sub")])]
    rnd = random.Random(5)
    for i, (a, r, y, s) in enumerate([(8, .47, .03, .11), (40, .36, .10, .085), (75, .58, .02, .075), (110, .30, .17, .07), (150, .50, .035, .09), (188, .22, .27, .075), (215, .56, .02, .10), (262, .38, .09, .08),
                                      (295, .57, .02, .065), (330, .26, .22, .09), (355, .53, .016, .055), (130, .55, .016, .05), (245, .57, .014, .045), (20, .13, .355, .07)]):
        t = math.radians(a)
        soil.append(grp(f"clod{i}", [ball("a", [0, 0, 0], [s, s*.72, s*.85], S3 if i % 3 == 0 else S1 if i % 3 == 1 else S2), ball("b", [s*.30, s*.12, s*.12], [s*.62, s*.55, s*.6], S1, blend=s*.08)],
                        at=R([r*math.sin(t), y, r*math.cos(t)]), rotate=[0, rnd.uniform(0, 180), rnd.uniform(-20, 20)]))
    stones = []
    for i, (x, y, z, s) in enumerate([(.30, .09, .30, .085), (-.42, .05, .26, .07), (-.16, .20, .27, .055), (.50, .03, -.10, .075), (-.30, .12, -.31, .065)]):
        stones.append(grp(f"stone{i}", [ball("s", [0, 0, 0], [s*1.2, s*.75, s], "#948878" if i % 2 else "#7f7466"), box("flat", [0, s*.55, 0], [s*2, s*.55, s*2], "#948878", mode="sub", rotate=[0, 0, 14])], at=[x, y, z], rotate=[0, i*50, 0]))
    tags = T("dirt_pile", ["pile of dirt", "soil pile", "heap of earth", "mound"], {"Soil": "soil", "Stone": "stone"}, "ground", ["garden", "farm"])
    save(NA+"dirt_pile", "Heap of dark brown earth with a pointed top and uneven shoulders spreading into a low skirt, clods of different sizes down its sides and a few small stones half bedded in it.",
         tags, [L("Soil", soil, .97), L("Stone", stones, .85)])


if __name__ == "__main__":
    for n in (sys.argv[1:] or OUT): OUT[n]()
