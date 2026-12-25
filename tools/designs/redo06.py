"""REDO06: school, office building, rocket, hot air balloon, airplane, oak tree (part 1) and rock, bone, branch, popcorn, cake, cookie.
Usage: python tools/designs/redo06.py type[:cNN] ..."""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L

FUN, DIRS = {}, {}
def design(path, c):
    def f(fn):
        t = path.split("/")[-1]; DIRS[t] = path; FUN.setdefault(t, {})[c] = fn; return fn
    return f
def r4(v): return round(float(v), 4)
def P(*v): return [r4(q) for q in v]
def sn(a): return math.sin(math.radians(a))
def cs(a): return math.cos(math.radians(a))
def up(x, f):
    """The same shapes at f times the size."""
    if isinstance(x, list): return [up(q, f) for q in x]
    y = dict(x); m = lambda v: [round(q*f, 5) for q in v]
    for k in ("at", "from", "to"):
        if k in y: y[k] = m(y[k])
    if isinstance(y.get("size"), list): y["size"] = m(y["size"])
    for k in ("radius", "blend"):
        if k in y: y[k] = round(y[k]*f, 5)
    for k in ("points", "profile"):
        if k in y: y[k] = [m(p) for p in y[k]]
    if "repeat" in y and y["repeat"]:
        r = dict(y["repeat"])
        if "steps" in r: r["steps"] = m(r["steps"])
        if "radius" in r: r["radius"] = round(r["radius"]*f, 5)
        y["repeat"] = r
    if "children" in y: y["children"] = up(y["children"], f)
    return y
def spl(n, pts, c, **k): return {"name": n, "points": [P(*p) for p in pts], "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": k.pop("blend", 0), **k}
def rod(n, a, b, r, c, rd=.3, **k): return {"name": n, "brush": "cylinder", "from": P(*a), "to": P(*b), "radius": r4(r), "color": c, "round": rd, "blend": 0, **k}
def meta_tags(t):
    return json.loads((ROOT / DIRS[t] / "meta.json").read_text(encoding="utf-8"))["tags"]
def plane(n, pt, nrm, c="#888888", big=18, mode="intersect", **k):
    """Half space kept (intersect): everything behind the plane through pt with outward normal nrm (in the x-y or y-z plane)."""
    nx, ny, nz = nrm; ln = math.sqrt(nx*nx+ny*ny+nz*nz); nx, ny, nz = nx/ln, ny/ln, nz/ln
    rot = [r4(math.degrees(math.atan2(nz, ny))), 0, 0] if abs(nx) < 1e-6 else [0, 0, r4(math.degrees(math.atan2(-nx, ny)))]
    return box(n, P(pt[0]-nx*big/2, pt[1]-ny*big/2, pt[2]-nz*big/2), [big, big, big], c, rotate=rot, mode=mode, **k)
def poly(n, pts, x, th, c, rd=0, big=12):
    """Convex outline [(z, y)] counter-clockwise, as a plate th thick in x."""
    zs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    kids = [box("plate", P(x, (min(ys)+max(ys))/2, (min(zs)+max(zs))/2), P(th, max(ys)-min(ys)+.02, max(zs)-min(zs)+.02), c, round=rd)]
    for i, (a, b) in enumerate(zip(pts, pts[1:]+pts[:1])):
        dz, dy = b[0]-a[0], b[1]-a[1]
        kids.append(plane(f"e{i}", (x, a[1]+dy/2, a[0]+dz/2), (0, -dz, dy), c, big=big))
    return grp(n, kids)

# ============================================================ SCHOOL
BR, BR_D = "#ad5640", "#8d4231"
ST, ST_D, ST_L = "#e3d9c4", "#c3b79f", "#f1ebdc"
WH = "#f4f1e8"; SL, SL_D = "#56606d", "#3b434e"; GL = "#5f87a6"; DOOR, DOOR_D = "#8a4a2a", "#6a351d"

@design("everyday/architecture/buildings/school", "c02")
def school():
    brick, stone, roof, wood, glass = [], [], [], [], []
    W, D, PZ, PX, E = 7.9, 3.6, 4.2, 2.85, 6.4       # half width, half depth, pavilion front and half width, eave
    cut = []
    def place(n, at, ry, kids, mirror=None, rep=None):
        g = grp(n, kids if not rep else [grp("row", kids, repeat=rep)], at=P(*at), rotate=[0, ry, 0])
        if mirror: g = grp(n+"_m", [g], mirror=mirror)
        return g
    def windows(n, at, ry, w, h, count=1, step=0, mirror=None):
        rep = lin(count, 1, 1, step, 0, 0) if count > 1 else None
        cut.append(place(n+"c", at, ry, [box("hole", [0, h/2, -.05], [w, h, .5], BR_D)], mirror, rep) | {"mode": "sub"})
        wood.append(place(n+"f", at, ry, [grp("frame", [box("o", [0, h/2, -.19], [w+.02, h+.02, .16], WH), box("i", [0, h/2, -.19], [w-.2, h-.2, .5], WH, mode="sub")]),
                                             box("mull", [0, h/2, -.20], [.07, h-.1, .09], WH), box("trans", [0, h*.56, -.19], [w-.1, .09, .11], WH),
                                             box("bar", [0, h*.79, -.21], [w-.1, .05, .07], WH), box("bar2", [0, h*.29, -.21], [w-.1, .05, .07], WH)], mirror, rep))
        glass.append(place(n+"g", at, ry, [box("pane", [0, h/2, -.24], [w-.1, h-.1, .06], GL)], mirror, rep))
        stone.append(place(n+"s", at, ry, [box("sill", [0, -.07, .03], [w+.26, .15, .24], ST_L, round=.08), box("lintel", [0, h+.13, .02], [w+.2, .24, .14], ST),
                                              box("key", [0, h+.15, .06], [.2, .32, .12], ST_L, round=.05)], mirror, rep))
    # wings: front and back
    for n, y in (("g", 1.35), ("u", 4.0)):
        windows(n+"wf", (5.35, y, D), 0, 1.0, 1.65, 3, 1.62, "x")
        windows(n+"wb", (5.35, y, -D), 180, 1.0, 1.65, 3, 1.62, "x")
        windows(n+"cb", (0, y, -D), 180, 1.0, 1.65, 3, 1.62)
        windows(n+"side", (W, y, 0), 90, 1.0, 1.65, 3, 2.1)
        windows(n+"sidel", (-W, y, 0), -90, 1.0, 1.65, 3, 2.1)
    windows("uf", (0, 4.0, PZ), 0, .95, 1.65, 3, 1.55)
    windows("gp", (2.2, 1.5, PZ), 0, .5, 1.4, 1, 0, "x")
    # brick body
    brick += [box("body", [0, 3.3, 0], [2*W, 6.2, 2*D], BR), box("pavilion", [0, 3.3, (PZ+2.0)/2], [2*PX, 6.2, PZ-2.0], BR)]
    pa = math.degrees(math.atan2(1.85, PX+.1))
    gn = lambda s, pitch: (s*sn(pitch), cs(pitch), 0)
    brick.append(grp("gable", [box("g", [0, 7.3, PZ-.3], [2*PX, 1.9, .6], BR), plane("r", (PX, 6.4, 0), gn(1, pa)), plane("l", (-PX, 6.4, 0), gn(-1, pa))]))
    brick += [box("door_hole", [0, 1.85, PZ], [2.0, 2.5, .8], DOOR_D, mode="sub"), *cut]
    for s in (1, -1):
        brick.append(grp(f"chim{s}", [box("stack", [s*5.6, 8.0, -1.2], [.75, 2.2, .75], BR)]))
        stone.append(grp(f"chimcap{s}", [box("cap", [s*5.6, 9.16, -1.2], [.95, .16, .95], ST), cyl("pot", [s*5.6, 9.36, -1.2], .17, .3, ST_D)]))
    # stone: base, string course, cornice, quoins
    def band(n, y, h, out, c):
        return grp(n, [box("main", [0, y, 0], [2*W+2*out, h, 2*D+2*out], c), box("pav", [0, y, (PZ+2)/2+out], [2*PX+2*out, h, PZ-2], c),
                       box("hollow", [0, y, -.3], [2*W-.6, h+.2, 2*D-1.2], c, mode="sub")])
    stone += [grp("base", [band("plinth", .35, .7, .14, ST_D), box("dh", [0, .9, PZ], [2.0, .6, 1.2], ST_D, mode="sub")]),
              band("plinth_cap", .72, .12, .2, ST_L), band("string", 3.5, .24, .12, ST),
              band("cornice_lo", 6.18, .16, .12, ST), band("cornice", 6.36, .22, .26, ST_L)]
    stone.append(grp("dentils", [box("d", [0, 6.04, D+.08], [.14, .14, .14], ST, repeat=lin(17, 1, 1, .30, 0, 0))], at=[5.4, 0, 0]))
    stone[-1] = grp("dentils_m", [stone[-1]], mirror="xz")
    q = [box("long", [0, 0, 0], [.6, .3, .6], ST), ]
    for i, (x, z) in enumerate(((W-.2, D-.2), (PX-.2, PZ-.2))):
        stone.append(grp(f"quoins{i}", [grp("q", [box("long", [0, 0, 0], [.56 if i == 0 else .5, .27, .48], ST)], at=[x, 0, z], repeat=lin(1, 8, 1, 0, .64, 0))], at=[0, 3.3, 0], mirror="x" if i else "xz"))
    # pediment trim and clock
    rl = (PX+.25)/cs(pa)
    rake = lambda nm, lift, th, dep, z, c: grp(nm, [box("r", [(PX+.25)/2, 6.44+(PX+.25)*math.tan(math.radians(pa))/2+lift, z], [rl, th, dep], c, rotate=[0, 0, -r4(pa)]),
                                                   box("half", [5, 8, z], [10, 8, 2], c, mode="intersect")], mirror="x")
    stone += [rake("rake", -.02, .2, .32, PZ+.04, ST_L), box("ped_base", [0, 6.46, PZ+.02], [2*PX+.3, .14, .34], ST_L),
              grp("clock_ring", [cyl("o", [0, 7.22, PZ+.03], .62, .16, ST_L, axis="z", round=.2), cyl("i", [0, 7.22, PZ+.1], .48, .2, ST_L, axis="z", mode="sub")])]
    clock = [cyl("dial", [0, 7.22, PZ+.01], .5, .1, "#fbf9f2", axis="z"),
             grp("ticks", [box("t", [0, 0, 0], [.05, .1, .04], "#2b2c33", repeat=rad(12, .39, "z"))], at=[0, 7.22, PZ+.07]),
             rod("hour", (0, 7.22, PZ+.09), (.19, 7.36, PZ+.09), .035, "#2b2c33"), rod("minute", (0, 7.22, PZ+.11), (-.06, 7.62, PZ+.11), .028, "#2b2c33"),
             ball("pin", [0, 7.22, PZ+.11], [.11, .11, .08], "#2b2c33")]
    # main hipped roof with slate courses
    pr, ex, ez, y0 = 32.0, W+.4, D+.4, 6.46
    hip = [box("block", [0, y0+1.8, 0], [2*ex, 3.6, 2*ez], SL),
           plane("f", (0, y0, ez), (0, cs(pr), sn(pr))), plane("b", (0, y0, -ez), (0, cs(pr), -sn(pr))),
           plane("r", (ex, y0, 0), (sn(36), cs(36), 0), big=40), plane("l", (-ex, y0, 0), (-sn(36), cs(36), 0), big=40)]
    courses = lambda n, y: grp(n, [box("c", [0, y, 0], [18, .19, 10], SL_D, repeat=lin(1, 7, 1, 0, .38, 0))], mode="seam", blend=.05, chamfer=True)
    roof.append(grp("main_roof", [*hip, courses("courses", y0+1.3)]))
    ridge_y = y0+ez*math.tan(math.radians(pr)); rx = ex-(ridge_y-y0)/math.tan(math.radians(36))
    roof.append(cyl("ridge", [0, ridge_y-.04, 0], .17, 2*rx+.1, SL_D, axis="x", round=.3))
    for s in (1, -1):
        for t in (1, -1):
            roof.append(rod(f"hipr{s}{t}", (s*rx, ridge_y-.06, 0), (s*(ex-.05), y0+.05, t*(ez-.05)), .13, SL_D))
    # pavilion gable roof
    y1, gx = 6.5, PX+.42
    pav = [box("block", [0, y1+1.4, (PZ+.42)/2], [2*gx, 2.8, PZ+.42], SL), plane("r", (gx, y1, 0), gn(1, pa)), plane("l", (-gx, y1, 0), gn(-1, pa))]
    hollow = grp("under", [box("u", [0, y1+1.0, PZ+.4], [2*gx+1, 3.4, 1.3], SL_D), plane("r", (PX+.1, 6.45, 0), gn(1, pa)), plane("l", (-PX-.1, 6.45, 0), gn(-1, pa))], mode="sub")
    roof.append(grp("pav_roof", [*pav, courses("courses", y1+1.25), hollow]))
    top = y1+gx*math.tan(math.radians(pa))
    roof.append(cyl("pav_ridge", [0, top-.05, (PZ+.42)/2], .14, PZ+.42, SL_D, axis="z", round=.3))
    # porch: columns, entablature, little gable
    for s in (1, -1):
        stone.append(grp(f"col{s}", [box("foot", [s*1.3, .76, 5.15], [.42, .2, .42], ST_D, round=.05), lathe("shaft", [s*1.3, 2.0, 5.15], [[.16, -1.2], [.17, -.6], [.13, 1.05], [.19, 1.15], [.2, 1.22]], WH),
                                     box("cap", [s*1.3, 3.26, 5.15], [.44, .14, .44], ST_L), box("pilaster", [s*1.3, 1.95, PZ+.05], [.3, 2.6, .14], WH), box("pcap", [s*1.3, 3.26, PZ+.07], [.42, .14, .2], ST_L)]))
    pp = 27.0
    stone += [grp("entab", [box("beam", [0, 3.5, 4.82], [3.1, .36, 1.14], WH), box("panel", [0, 3.5, 5.42], [2.5, .18, .1], WH, mode="sub")]),
              box("entab_cap", [0, 3.73, 4.86], [3.3, .14, 1.26], ST_L),
              grp("porch_ped", [box("g", [0, 4.3, 4.75], [3.1, 1.1, .95], WH), plane("r", (1.55, 3.78, 0), gn(1, pp)), plane("l", (-1.55, 3.78, 0), gn(-1, pp)),
                                cyl("oculus", [0, 4.07, 5.25], .17, .16, ST_D, axis="z", mode="sub")])]
    roof.append(grp("porch_roof", [box("g", [0, 4.6, 4.83], [3.6, 1.8, 1.4], SL), plane("r", (1.78, 3.82, 0), gn(1, pp)), plane("l", (-1.78, 3.82, 0), gn(-1, pp)),
                                   grp("u", [box("b", [0, 4.0, 4.9], [5, 1.5, 2.0], SL_D), plane("r", (1.55, 3.76, 0), gn(1, pp)), plane("l", (-1.55, 3.76, 0), gn(-1, pp))], mode="sub")]))
    stone += [box("landing", [0, .35, 4.95], [3.3, .5, 1.6], ST, round=.01)]
    for i in range(3):
        stone.append(box(f"step{i}", [0, (.45-.15*i)/2, 5.9+.27*i], [3.3+.36*i, .45-.15*i, .34], ST_L if i % 2 == 0 else ST, round=.02))
    stone += [box("cheek", [1.95, .42, 5.7], [.3, .84, 1.3], ST_D, round=.03, mirror="x"), box("cheekcap", [1.95, .88, 5.7], [.4, .1, 1.38], ST_L, round=.2, mirror="x")]
    stone.append(grp("doorcase", [box("o", [0, 1.9, PZ+.03], [2.3, 2.75, .16], ST_L), box("i", [0, 1.85, PZ], [1.96, 2.5, 1], ST_L, mode="sub")]))
    brick.append(box("door_back", [0, 1.85, PZ-.55], [2.1, 2.6, .12], DOOR_D))
    doors = {}
    for s, nm in ((-1, "left"), (1, "right")):
        doors[nm] = [grp("leaf", [box("slab", [s*.49, 1.84, PZ-.12], [.96, 2.46, .14], DOOR, round=.03),
                                  box("p_lo", [s*.49, 1.25, PZ-.04], [.62, .85, .08], DOOR_D, mode="sub"), box("p_hi", [s*.49, 2.4, PZ-.04], [.62, .95, .08], DOOR_D, mode="sub"),
                                  box("f_lo", [s*.49, 1.25, PZ-.08], [.4, .62, .09], DOOR, round=.15), box("f_hi", [s*.49, 2.4, PZ-.08], [.4, .72, .09], DOOR, round=.15)]),
                     ball("knob", [s*.14, 1.75, PZ-.02], .13, "#d9a93a"), box("hinge_a", [s*.95, 1.1, PZ-.06], [.08, .2, .06], "#3c2416"), box("hinge_b", [s*.95, 2.6, PZ-.06], [.08, .2, .06], "#3c2416")]
    # bell tower on the ridge
    ty = 9.25
    stone += [box("t_base", [0, 8.55, 0], [1.9, 1.3, 1.9], WH), grp("t_panels", [box("p", [0, 8.85, .97], [1.2, .46, .1], ST_D)], mode="sub"),
              box("t_sill", [0, ty, 0], [2.2, .18, 2.2], ST_L, round=.05),
              grp("belfry", [box("b", [0, 10.0, 0], [1.66, 1.45, 1.66], WH),
                             box("ax", [0, 9.75, 0], [2.4, .95, .98], ST_D, mode="sub"), cyl("axr", [0, 10.22, 0], .49, 2.4, ST_D, axis="x", mode="sub"),
                             box("az", [0, 9.75, 0], [.98, .95, 2.4], ST_D, mode="sub"), cyl("azr", [0, 10.22, 0], .49, 2.4, ST_D, axis="z", mode="sub")]),
              box("imposts", [.66, 10.2, .66], [.44, .1, .44], ST_L, mirror="xz"),
              box("t_cornice", [0, 10.82, 0], [2.0, .2, 2.0], ST_L, round=.05), box("t_cornice2", [0, 10.97, 0], [2.2, .12, 2.2], ST)]
    roof.append(grp("spire", [box("b", [0, 11.7, 0], [2.14, 1.4, 2.14], SL), plane("f", (0, 11.0, 1.07), (0, cs(54), sn(54))), plane("k", (0, 11.0, -1.07), (0, cs(54), -sn(54))),
                              plane("r", (1.07, 11.0, 0), (sn(54), cs(54), 0)), plane("l", (-1.07, 11.0, 0), (-sn(54), cs(54), 0)),
                              grp("c", [box("c", [0, 11.55, 0], [2.6, .16, 2.6], SL_D, repeat=lin(1, 3, 1, 0, .34, 0))], mode="seam", blend=.04, chamfer=True)]))
    brass = [lathe("bell", [0, 9.9, 0], [[0, -.34], [.40, -.33], [.43, -.28], [.33, -.18], [.25, .08], [.21, .26], [.13, .34], [0, .36]], "#d7a23a"),
             cyl("lip", [0, 9.6, 0], .43, .07, "#e8bd55", round=.5), ball("clapper", [0, 9.52, 0], .18, "#8a6422"), cyl("crown", [0, 10.33, 0], .09, .2, "#a87a28", round=.3)]
    wood.append(box("yoke", [0, 10.45, 0], [1.3, .14, .18], "#6b4a30"))
    steel = [cyl("pole", [0, 12.55, 0], .055, 1.5, "#d5dade"), ball("knob", [0, 13.34, 0], .17, "#e0b545"), ball("collar", [0, 11.95, 0], [.3, .2, .3], "#d5dade")]
    flag = [box("w0", [.24, 12.96, .05], [.46, .52, .07], "#d2412f", rotate=[0, -14, 0]), box("w1", [.66, 12.93, .05], [.46, .48, .07], "#d2412f", rotate=[0, 14, 0]),
            box("w2", [1.06, 12.9, .03], [.42, .44, .07], "#d2412f", rotate=[0, -10, 0])]
    tg = meta_tags("school"); tg["layers"] = {"Brick": {"material": "brick", "hollow": True}, "Stone": {"material": "stone"}, "Roof_tile_roof": {"material": "roof_tile", "hollow": True},
        "Brass_bell": {"material": "brass"}, "Porcelain_clock": {"material": "porcelain"}, "Wood_door_left": {"material": "wood"}, "Wood_door_right": {"material": "wood"},
        "Wood_frames": {"material": "wood"}, "Clear_glass_windows": {"material": "clear_glass"}, "Steel_pole": {"material": "steel"}, "Cloth_flag": {"material": "cloth"}}
    tg["setting"] = ["town"]
    tg["parts"] = {"door_left": {"layers": ["Wood_door_left"], "joint": "hinge", "pivot": [-.97, .6, 4.08], "axis": [0, 1, 0]},
                   "door_right": {"layers": ["Wood_door_right"], "joint": "hinge", "pivot": [.97, .6, 4.08], "axis": [0, 1, 0]}}
    about = ("Mass: a two-storey brick block with a projecting middle bay under a pediment, hipped slate roof, bell tower on the ridge. Cut: every window and the doorway into the brick. "
             "Repeats: window rows, dentils, quoins, slate courses. Added: stone base, string course, cornice, porch with columns and steps, clock, bell, flag.")
    return about, tg, [L("Brick", brick), L("Stone", stone, .75), L("Roof_tile_roof", roof, .7), L("Brass_bell", brass, .3, .8), L("Porcelain_clock", clock, .15),
                       L("Wood_door_left", doors["left"], .6), L("Wood_door_right", doors["right"], .6), L("Wood_frames", wood, .6),
                       L("Clear_glass_windows", glass, .08, .1), L("Steel_pole", steel, .35, .5), L("Cloth_flag", flag)]

# ============================================================ OFFICE BUILDING
CON, CON_D, CON_L = "#d9d8d2", "#b9b9b4", "#ecebe6"; OG, OG2 = "#4a8ab4", "#3b7093"; MU = "#c4cbd0"; DK = "#4a525a"

@design("everyday/architecture/buildings/office_building", "c02")
def office():
    W, D = 6.0, 5.0; G, F = 3.4, 2.3; top = G+5*F           # ground floor, upper floors
    NX, NZ = 3.0, 2.6                                      # notch at the +x +z corner: from x = NX, z = NZ outward
    def foot(n, y, h, inset, c, **k):
        """The notched footprint, shrunk by inset."""
        return grp(n, [box("a", [0, y, 0], [2*(W-inset), h, 2*(D-inset)], c),
                       box("notch", [NX-inset+2, y, NZ-inset+2], [4, h+.2, 4], c, mode="sub")], **k)
    con, gl, st, door = [], [], [], []
    con.append(grp("pavement", [box("slab", [0, .13, 0], [13.6, .26, 11.6], CON_D, round=.04), grp("joints", [box("jx", [0, .2, 0], [1.7, .4, 11.4], CON, repeat=lin(4, 1, 1, 3.4, 0, 0)), box("jz", [0, .2, 0], [13.4, .4, 1.45], CON, repeat=lin(1, 1, 4, 0, 0, 2.9))], mode="seam", blend=.05, chamfer=True)]))
    # ground floor: glass set far back, square columns, deep transfer band
    gl.append(foot("glass_ground", (.2+G)/2, G-.2, .7, OG2))
    gl.append(foot("glass_upper", (G+top)/2, top-G, .28, OG))
    cols = [(x, D-.3) for x in (-5.7, -2.85, 0, 2.7)] + [(x, -D+.3) for x in (-5.7, -2.85, 0, 2.85, 5.7)] + [(-W+.3, z) for z in (-2.35, 0, 2.35)] + [(W-.3, z) for z in (-2.35, 0, 2.3)] + [(NX-.3, NZ-.3)]
    for i, (x, z) in enumerate(cols):
        con.append(box(f"col{i}", [x, (.2+G)/2, z], [.46, G-.2, .46], CON_L, round=.04))
        con.append(box(f"colbase{i}", [x, .36, z], [.6, .24, .6], CON_D, round=.05))
    for i in range(6):
        y = G+i*F
        con.append(foot(f"band{i}", y, .46 if i else .56, 0, CON_L))
        con.append(foot(f"shadow{i}", y-.27 if i else y-.32, .1, .12, CON_D))
    for i in range(5):
        st.append(foot(f"transom{i}", G+i*F+.95, .09, .2, MU))
    # mullions on every face
    def mull(n, x0, x1, z, ax, step=.82):
        m = max(1, round((x1-x0)/step)); p = (x1-x0)/m
        at = [(x0+x1)/2, (G+top)/2, z] if ax == "x" else [z, (G+top)/2, (x0+x1)/2]
        return grp(n, [box("m", [0, 0, 0], [.09 if ax == "x" else .16, top-G, .16 if ax == "x" else .09], MU, repeat=lin(m-1, 1, 1, p, 0, 0) if ax == "x" else lin(1, 1, m-1, 0, 0, p))], at=P(*at))
    st += [mull("front", -W+.3, NX-.3, D-.24, "x"), mull("back", -W+.3, W-.3, -D+.24, "x"), mull("left", -D+.3, D-.3, -W+.24, "z"), mull("right", -D+.3, NZ-.3, W-.24, "z"),
           mull("notch_a", NZ, D-.3, NX-.24, "z"), mull("notch_b", NX, W-.3, NZ-.24, "x")]
    for i, (x, z) in enumerate(((-W+.25, D-.25), (-W+.25, -D+.25), (W-.25, -D+.25), (W-.25, NZ-.25), (NX-.25, D-.25), (NX-.25, NZ-.25))):
        con.append(box(f"pier{i}", [x, (G+top)/2, z], [.52, top-G, .52], CON_L, round=.05))
    for i, (x, z, ax) in enumerate(((-1.6, D-.2, "x"), (-1.6, -D+.2, "x"), (1.6, -D+.2, "x"), (-W+.2, 0, "z"), (W-.2, -1.2, "z"))):
        con.append(box(f"fin{i}", [x, (G+top)/2, z], [.3, top-G, .36] if ax == "x" else [.36, top-G, .3], CON))
    # ground-floor glazing bars and terrace in the notch
    st += [grp("gbars", [box("v", [0, 1.85, D-.66], [.08, 3.3, .1], MU, repeat=lin(8, 1, 1, .95, 0, 0))], at=[-1.7, 0, 0]),
           grp("gbars_b", [box("v", [0, 1.85, -D+.66], [.08, 3.3, .1], MU, repeat=lin(11, 1, 1, .95, 0, 0))], at=[0, 0, 0]),
           grp("gbars_l", [box("v", [-W+.66, 1.85, 0], [.1, 3.3, .08], MU, repeat=lin(1, 1, 8, 0, 0, .95))]),
           grp("gbars_r", [box("v", [W-.66, 1.85, -1.0], [.1, 3.3, .08], MU, repeat=lin(1, 1, 7, 0, 0, .95))])]
    # entrance: canopy, frame, two sliding leaves, steps
    ex, ez = -1.45, D-.56
    st += [box("portal_l", [ex-1.25, 1.5, ez], [.2, 2.5, .3], DK), box("portal_r", [ex+1.25, 1.5, ez], [.2, 2.5, .3], DK), box("portal_t", [ex, 2.82, ez], [2.7, .2, .3], DK),
           grp("canopy", [box("c", [ex, 3.0, D+.35], [3.6, .18, 2.0], DK, round=.1), box("trim", [ex, 3.0, D+1.33], [3.4, .08, .1], MU)]),
           rod("tie_l", (ex-1.6, 3.05, D+1.15), (ex-1.6, 3.5, D-.1), .04, MU), rod("tie_r", (ex+1.6, 3.05, D+1.15), (ex+1.6, 3.5, D-.1), .04, MU)]
    for s in (-1, 1):
        x = ex+s*.57
        door += [grp(f"leaf{s}", [box("o", [x, 1.47, ez+.08], [1.12, 2.45, .09], MU), box("i", [x, 1.6, ez+.08], [.9, 2.0, .3], MU, mode="sub")]),
                 box(f"handle{s}", [ex+s*.14, 1.45, ez+.17], [.07, .7, .09], DK, round=.4)]
    con += [box("step", [ex, .3, D+.05], [3.4, .12, 1.5], CON, round=.1), box("planter", [-4.6, .55, D+.45], [2.0, .6, .7], CON_D, round=.08),
            box("planter_in", [-4.6, .9, D+.45], [1.75, .25, .48], "#6a5d50", mode="sub")]
    # roof: slab, parapet with coping, penthouse, machines
    con += [foot("roofslab", top+.33, .2, .15, CON_D),
            grp("parapet", [foot("o", top+.62, .75, .02, CON_L), foot("i", top+.82, .9, .36, CON, mode="sub")]),
            grp("coping", [foot("o", top+1.04, .14, -.1, CON), foot("i", top+1.04, .4, .44, CON, mode="sub")]),
            grp("pent", [box("b", [-1.6, top+1.2, -1.0], [4.4, 1.7, 3.6], CON_L), box("door", [-1.6, top+1.05, .85], [.95, 1.35, .2], DK, mode="sub"),
                         grp("louv", [box("l", [.62, top+1.3, -1.0], [.14, .1, 2.4], DK, repeat=lin(1, 5, 1, 0, .2, 0))], mode="sub")]),
            box("pent_cap", [-1.6, top+2.11, -1.0], [4.7, .16, 3.9], CON)]
    for i, (x, z) in enumerate(((2.3, -2.6), (4.2, -2.6))):
        st.append(grp(f"ac{i}", [box("feet", [x, top+.55, z], [1.3, .24, 1.0], DK), grp("b", [box("case", [x, top+1.05, z], [1.45, .8, 1.25], MU, round=.08),
                  cyl("fanwell", [x, top+1.5, z], .48, .4, DK, mode="sub"), grp("slots", [box("s", [x, top+.85, z+.64], [1.0, .07, .14], DK, repeat=lin(1, 3, 1, 0, .17, 0))], mode="sub")]),
                  grp("fan", [box("v", [0, 0, 0], [.42, .06, .14], "#8c959c", rotate=[20, 0, 0], repeat=rad(5, .2))], at=[x, top+1.3, z]), cyl("hub", [x, top+1.32, z], .1, .16, DK)]))
    st += [rod("duct_a", (.5, top+.9, -2.6), (1.7, top+.9, -2.6), .2, MU), rod("vent", (3.6, top+.3, .2), (3.6, top+1.3, .2), .22, MU), cyl("vent_cap", [3.6, top+1.38, .2], .34, .14, DK, round=.3),
           cyl("tank", [-4.7, top+.95, 2.6], .65, 1.0, MU, round=.1), cyl("tank_cap", [-4.7, top+1.48, 2.6], .7, .14, DK, round=.3)]

    tg = meta_tags("office_building")
    tg["parts"] = {"door": {"layers": ["Steel_door"], "joint": "slide", "pivot": [r4(ex), 1.47, r4(ez+.08)], "axis": [1, 0, 0]}}
    about = ("Mass: a six-floor block with one front corner notched. Cut: the notch, the hollow parapet, door openings. Repeats: floor bands, mullions, columns, glazing bars. "
             "Added: canopy entrance with two sliding leaves, corner piers, penthouse, fans, tank and mast on the roof; glass set back behind bands and mullions.")
    return about, tg, [L("Clear_glass", gl, .08, .1), L("Concrete", con), L("Steel", st, .35, .5), L("Steel_door", door, .35, .5)]

# ============================================================ ROCKET
RW, RR, RR_D, RS, RS_D = "#eef0f2", "#e2472f", "#b9331f", "#aab3bc", "#4b535d"
HULL = [(.50, .86), (.60, 1.1), (.70, 1.45), (.78, 1.9), (.835, 2.4), (.86, 2.95), (.86, 3.4), (.845, 3.9), (.81, 4.35), (.74, 4.75)]
NOSE = [(.775, 4.74), (.69, 5.05), (.57, 5.38), (.43, 5.68), (.28, 5.93), (.13, 6.1), (.0, 6.16)]
def hr(y, prof=HULL+NOSE[1:]):
    for (a, b), (c, d) in zip(prof, prof[1:]):
        if b <= y <= d: return a+(c-a)*(y-b)/(d-b)
    return prof[0][0]
def hull_lathe(n, off, c, y0=None, y1=None):
    pts = [(r+off, y) for r, y in HULL if (y0 is None or y > y0+.02) and (y1 is None or y < y1-.02)]
    if y0 is not None: pts = [(hr(y0)+off, y0)]+pts
    if y1 is not None: pts = pts+[(hr(y1)+off, y1)]
    return lathe(n, [0, 0, 0], [[r4(r), r4(y)] for r, y in pts], c)

@design("vehicles/props/vehicles/rocket", "c03")
def rocket():
    steel = [lathe("hull", [0, 0, 0], [[r4(r), r4(y)] for r, y in HULL], RW),
             grp("seams", [cyl("s", [0, y, 0], 1.2, .14, RS, round=0) for y in (2.3, 4.1)], mode="seam", blend=.022, chamfer=True),
             grp("vseams", [box("v", [0, 3.2, 0], [.014, 1.75, 2.4], RS, rotate=[0, a, 0]) for a in (60, 120)], mode="seam", blend=.02, chamfer=True),
             hull_lathe("skirt", .035, RR, .86, 1.5), hull_lathe("skirt_lip", .065, RS, 1.47, 1.6), hull_lathe("skirt_foot", .06, RS, .86, .98),
             hull_lathe("band", .032, RR, 4.38, 4.62), hull_lathe("collar", .06, RS, 4.68, 4.8),
             lathe("nose", [0, 0, 0], [[r4(r), r4(y)] for r, y in NOSE], RR),
             cyl("tip_cup", [0, 6.18, 0], .075, .16, RS, round=.3), cyl("antenna", [0, 6.42, 0], .032, .44, RS_D, round=.4), ball("bead", [0, 6.66, 0], .12, RR)]
    for n, y, k in (("riv_lo", 1.66, 22), ("riv_hi", 4.26, 22), ("riv_nose", 4.92, 18)):
        steel.append(grp(n, [ball("r", [0, 0, 0], .06, RS, repeat=rad(k, r4(hr(y)+.006)))], at=[0, y, 0]))
    for n, y in (("riv_mid", 2.22),):
        steel.append(grp(n, [ball("r", [0, 0, 0], .055, RS, repeat=rad(26, r4(hr(y)+.004)))], at=[0, y, 0]))
    # porthole with a deep frame
    PY = 3.55; z0 = hr(PY)
    steel += [cyl("port_cut", [0, PY, z0], .32, .5, RS_D, axis="z", mode="sub"),
              grp("port_ring", [cyl("o", [0, PY, z0+.01], .47, .22, RS, axis="z", round=.35), cyl("i", [0, PY, z0+.05], .32, .5, RS_D, axis="z", mode="sub"),
                                cyl("step", [0, PY, z0+.125], .38, .06, RS_D, axis="z", mode="sub")]),
              grp("port_bolts", [ball("b", [0, 0, 0], .07, RW, repeat=rad(10, .42, "z"))], at=[0, PY, z0+.11])]
    glass = [cyl("pane", [0, PY, z0-.08], .335, .09, "#4d9fd4", axis="z"), ball("dome", [0, PY, z0-.06], [.62, .62, .16], "#5fb2e2"),
             box("glint", [-.1, PY+.11, z0+.02], [.06, .2, .05], "#d4f0fc", rotate=[0, 0, -40], round=.8)]
    # hatch: a curved plate on the hull, under the porthole
    HY, HH, HW = 2.73, .74, .56
    steel.append(grp("hatch_line", [box("o", [0, HY, .8], [HW+.07, HH+.07, .9], RS_D, round=.25)], mode="seam", blend=.03))
    hatch = [grp("plate", [hull_lathe("shell", .028, "#dde1e6", 2.2, 3.15), box("win", [0, HY, .9], [HW, HH, 1.0], "#dde1e6", round=.25, mode="intersect"),
                           grp("inner", [box("o", [0, HY, .9], [HW-.14, HH-.14, 1.2], RS_D, round=.25)], mode="seam", blend=.022, chamfer=True)]),
             rod("handle", (.07, HY-.1, hr(HY)+.08), (.07, HY+.1, hr(HY)+.08), .03, RS_D),
             cyl("hinge_a", [-.29, HY+.2, hr(HY)-.02], .045, .16, RS_D, round=.3), cyl("hinge_b", [-.29, HY-.2, hr(HY)-.02], .045, .16, RS_D, round=.3)]
    # engine bell with a hollow mouth
    steel.append(grp("nozzle", [lathe("bell", [0, 0, 0], [[.56, .3], [.54, .38], [.46, .52], [.37, .66], [.33, .78], [.40, .9]], RS_D),
                                lathe("mouth", [0, 0, 0], [[.49, .2], [.47, .38], [.38, .52], [.28, .68], [.14, .76], [0, .77]], "#23272d") | {"mode": "sub"}]))
    steel += [ball("injector", [0, .72, 0], [.24, .16, .24], RS), grp("bell_rib", [cyl("o", [0, .52, 0], .495, .05, RS, round=.3), cyl("i", [0, .52, 0], .42, .3, RS, mode="sub")])]
    # three swept fins with pods
    fins = []
    for k, t in enumerate((60, 180, 300)):
        blade = grp("blade", [cyl("lead", [-1.2, .1, 0], 2.75, .17, RR, axis="z", round=.3),
                              cyl("trail", [.36, -.12, 0], 1.0, .6, RR, axis="z", mode="sub"),
                              box("keep", [1.15, 1.62, 0], [1.35, 3.0, .6], RR, mode="intersect")])
        root = spl("fillet", [(hr(y)+.01, y, 0, r) for y, r in ((2.3, .05), (1.9, .12), (1.4, .15), (1.05, .11))], RR, blend=.14)
        pod = lathe("pod", [1.43, 0, 0], [[.0, .0], [.09, .005], [.16, .12], [.17, .38], [.14, .65], [.07, .88], [.0, 1.0]], RW)
        rings = [cyl("pod_band", [1.43, .2, 0], .185, .09, RS, round=.3), cyl("pod_band2", [1.43, .48, 0], .182, .05, RS, round=.3)]
        fins.append(grp(f"fin{k}", [blade, root, pod, *rings], rotate=[0, t-90, 0]))
    tg = meta_tags("rocket")
    tg["layers"] = {"Steel": {"material": "steel", "hollow": True, "finish": ["painted"]}, "Clear_glass_porthole": {"material": "clear_glass"},
                    "Steel_fins": {"material": "steel", "finish": ["painted"]}, "Steel_hatch": {"material": "steel", "finish": ["painted"]}}
    tg["parts"] = {"hatch": {"layers": ["Steel_hatch"], "joint": "hinge", "pivot": [-.3, HY, r4(hr(HY)-.04)], "axis": [0, 1, 0]}}
    tg["sockets"] = {"flame": {"for": "fire", "at": [0, .34, 0], "dir": [0, -1, 0], "size": .9}}
    about = ("Mass: one turned hull with a separate ogive nose. Cut: porthole, engine mouth, panel seams. Repeats: rivet rings, frame bolts, three fins at 120 degrees. "
             "Added: raised colour bands, collar, deep porthole frame, curved hatch, hollow bell, swept fins with fillets and pods.")
    return about, tg, [L("Steel", steel, .32, .25), L("Clear_glass_porthole", glass, .08, .1), L("Steel_fins", fins, .32, .25), L("Steel_hatch", hatch, .32, .25)]

# ============================================================ HOT AIR BALLOON
ENV = [(2.95, .74), (3.4, 1.18), (3.9, 1.72), (4.6, 2.34), (5.4, 2.86), (6.3, 3.2), (7.1, 3.3), (7.9, 3.14), (8.65, 2.66), (9.25, 1.98), (9.65, 1.32), (9.9, .7), (9.98, .2)]
def env(y):
    for (a, r), (b, s) in zip(ENV, ENV[1:]):
        if a <= y <= b: return r+(s-r)*(y-a)/(b-a)
    return ENV[0][1] if y < ENV[0][0] else .2

@design("vehicles/props/vehicles/hot_air_balloon", "c02")
def balloon():
    N = 14; k = math.sin(math.pi/N)*1.1
    syn = [lathe("core", [0, 0, 0], [[r4(r*.86), r4(y-(.06 if y > 9 else 0))] for y, r in ENV], "#c8452f")]
    def gore(n, a, ys, c, extra):
        pts = []
        for y in ys:
            R = env(y)+extra; r = max(.09, R*k); d = max(0, R-r)
            pts.append((d*sn(a), y, d*cs(a), r))
        return spl(n, pts, c)
    TOP = ["#e4453c", "#2f86cf"]; BOT = ["#2f86cf", "#ee6a2c"]
    for i in range(N):
        a = 360*i/N
        syn.append(gore(f"top{i}", a, [7.2, 7.7, 8.2, 8.65, 9.05, 9.4, 9.65, 9.82], TOP[i % 2], 0))
        syn.append(gore(f"low{i}", a, [3.15, 3.45, 3.9, 4.4, 4.95, 5.5, 5.95], BOT[i % 2], 0))
        syn.append(gore(f"mid{i}", a, [6.0, 6.3, 6.6, 6.95], "#ffc425" if i % 2 == 0 else "#ffd04a", .03))
    syn += [ball("valve", [0, 9.9, 0], [1.15, .24, 1.15], "#b93027"), ball("valve_knob", [0, 10.02, 0], [.28, .16, .28], "#2f86cf"),
            grp("mouth", [lathe("skirt", [0, 0, 0], [[.62, 2.5], [.68, 2.62], [.84, 3.0], [1.0, 3.3]], "#b9352a"),
                          lathe("in", [0, 0, 0], [[.55, 2.3], [.61, 2.6], [.76, 3.0], [.9, 3.4]], "#7c241d") | {"mode": "sub"}]),
            grp("mouth_band", [cyl("o", [0, 2.55, 0], .70, .12, "#2a5f96", round=.3), cyl("i", [0, 2.55, 0], .57, .4, "#2a5f96", mode="sub")])]
    WK, WK_D, WK_L, PAD = "#c08a48", "#8a5c2a", "#d8a864", "#6b3f22"
    HB = .68
    wick = [grp("body", [box("tub", [0, .66, 0], [2*HB, 1.08, 2*HB], WK, round=.14),
                         grp("weave", [box("c", [0, .66, 0], [3, .075, 3], WK_D, repeat=lin(1, 7, 1, 0, .15, 0))], mode="seam", blend=.028, chamfer=True),
                         box("well", [0, 1.0, 0], [2*HB-.2, 1.3, 2*HB-.2], WK_D, round=.12, mode="sub")]),
            grp("stakes_f", [box("s", [0, .66, HB+.005], [.055, .98, .05], WK_L, round=.5, repeat=lin(5, 1, 1, .225, 0, 0))], mirror="z"),
            grp("stakes_s", [box("s", [HB+.005, .66, 0], [.05, .98, .055], WK_L, round=.5, repeat=lin(1, 1, 5, 0, 0, .225))], mirror="x"),
            grp("foot", [box("o", [0, .1, 0], [2*HB+.1, .2, 2*HB+.1], PAD, round=.2), box("i", [0, .1, 0], [2*HB-.3, .5, 2*HB-.3], PAD, mode="sub")]),
            grp("rim", [rod("front", (-HB+.05, 1.23, HB-.03), (HB-.05, 1.23, HB-.03), .095, PAD, .9), rod("side", (HB-.03, 1.23, -HB+.05), (HB-.03, 1.23, HB-.05), .095, PAD, .9)], mirror="xz"),
            box("corner_pad", [HB-.05, 1.23, HB-.05], [.19, .19, .19], PAD, round=.9, mirror="xz"),
            box("handhole", [0, .86, HB], [.34, .13, .2], "#4a2f16", round=.5, mode="sub")]
    steel = []
    for s in (1, -1):
        for t in (1, -1):
            steel.append(rod(f"post{s}{t}", (s*(HB-.07), 1.2, t*(HB-.07)), (s*.42, 2.12, t*.42), .035, "#3d434b"))
    steel += [grp("frame", [rod("f", (-.45, 2.12, .42), (.45, 2.12, .42), .045, "#8d959e"), rod("s", (.42, 2.12, -.45), (.42, 2.12, .45), .045, "#8d959e")], mirror="xz"),
              rod("cross", (-.44, 2.1, 0), (.44, 2.1, 0), .04, "#8d959e"),
              grp("burner", [cyl("can", [0, 2.24, 0], .13, .3, "#b9c0c8", round=.15), cyl("bore", [0, 2.42, 0], .09, .2, "#2c3138", mode="sub"),
                             cyl("coil0", [0, 2.18, 0], .155, .045, "#6b737c", round=.5), cyl("coil1", [0, 2.26, 0], .155, .045, "#6b737c", round=.5), cyl("coil2", [0, 2.34, 0], .155, .045, "#6b737c", round=.5)], at=[.17, 0, 0], mirror="x"),
              grp("tanks", [cyl("t", [0, .62, 0], .17, .82, "#c3cad2", round=.35), cyl("valve", [0, 1.1, 0], .06, .14, "#3d434b"), cyl("guard", [0, 1.06, 0], .12, .05, "#3d434b", round=.3)], at=[.38, 0, -.36], mirror="x"),
              spl("hose", [(.38, 1.1, -.36, .026), (.45, 1.5, -.45, .026), (.3, 1.95, -.2, .026), (.17, 2.1, 0, .026)], "#2a2e33")]
    rope = []
    for i in range(12):
        a = 360*i/12+15
        bx_, bz_ = .42*max(-1, min(1, 1.35*sn(a))), .42*max(-1, min(1, 1.35*cs(a)))
        rope.append(rod(f"r{i}", (bx_, 2.12, bz_), (.67*sn(a), 2.6, .67*cs(a)), .022, "#d8c49a"))
    for s in (1, -1):
        for t in (1, -1):
            rope.append(spl(f"lace{s}{t}", [(s*(HB+.02), 1.2, t*(HB-.1), .028), (s*(HB+.08), .86, t*(HB-.3), .028), (s*(HB+.06), .76, t*(HB-.45), .028), (s*(HB+.02), 1.2, t*.02, .028)], "#d8c49a"))
    for s in (1, -1):
        rope.append(grp(f"coil{s}", [cyl("o", [s*.0, 0, 0], .15, .07, "#d8c49a", axis="x", round=.4), cyl("i", [0, 0, 0], .09, .2, "#d8c49a", axis="x", mode="sub")], at=[s*(HB+.06), .55, 0]))
    tg = meta_tags("hot_air_balloon"); tg["sockets"] = {"flame": {"for": "fire", "at": [0, 2.4, 0], "size": .4}}
    about = ("Mass: fourteen bulging gores meeting in real creases round a turned core; a scalloped yellow middle band stands proud. Cut: skirt mouth, basket well, weave grooves, burner bores. "
             "Added: skirt, ropes, burner frame with two coiled burners, two tanks and hose, woven basket with padded rim and skids.")
    return about, tg, [L("Synthetic", syn, .55), L("Wicker", wick), L("Rope", rope), L("Steel", steel, .35, .5)]

# ============================================================ AIRPLANE
AW, AB, AB_L, AD, AG = "#eef1f3", "#2766b8", "#4d8fd8", "#3a424b", "#aab3bb"
BODY = [(1.66, 4.0, .49), (1.68, 3.4, .63), (1.72, 2.5, .73), (1.76, 1.4, .84), (1.76, .2, .81), (1.78, -1.0, .64), (1.86, -2.4, .44), (1.98, -3.8, .27), (2.06, -4.75, .15)]
CAB = [(1.95, 2.3, .38), (2.14, 1.5, .61), (2.18, .5, .63), (2.08, -.6, .5), (1.9, -1.8, .3)]
def fus(n, off, c):
    return grp(n, [spl("body", [(0, y, z, r+off) for y, z, r in BODY], c), spl("cabin", [(0, y, z, r+off) for y, z, r in CAB], c, blend=.22)])

@design("vehicles/props/vehicles/airplane", "c03")
def airplane():
    al = [fus("fuselage", 0, AW)]
    # window outlines (side view, z-y), windscreen, door
    def win(n, pts, grow=0, th=4, c=AD):
        cz = sum(p[0] for p in pts)/len(pts); cy = sum(p[1] for p in pts)/len(pts)
        q = [(z+grow*(1 if z > cz else -1), y+grow*(1 if y > cy else -1)) for z, y in pts]
        return poly(n, q, 0, th, c)
    SIDE = [[(-.35, 1.98), (.44, 1.98), (.44, 2.46), (-.35, 2.46)], [(-1.2, 1.98), (-.52, 1.98), (-.52, 2.42), (-1.02, 2.36)]]
    DOORW = [(.68, 1.98), (1.32, 1.98), (1.32, 2.45), (.68, 2.45)]
    SCREEN = [(1.55, 2.14), (2.55, 1.98), (2.0, 2.66), (1.45, 2.74)]
    front = [(z, y) for z, y in SCREEN]
    def windows(off, grow, c, n):
        kids = [win("s0", SIDE[0], grow), win("s1", SIDE[1], grow), win("d", DOORW, grow)]
        screen = grp("screen", [box("b", [0, 2.42, 2.05], [1.6+grow*2, .6+grow*2, 1.2+grow*2], c, round=.1), plane("low", (0, 2.16-grow, 2.3), (0, -1, -.25), c, big=8),
                                box("pillar", [0, 2.4, 2.05], [.1-grow*1.2, 1.2, 2.0], c, mode="sub")])
        return grp(n, [fus("shell", off, c), grp("win", kids+[screen], mode="intersect")])
    gl = [windows(.012, 0, "#4b86ae", "glass")]
    al.append(grp("frames", [windows(.026, .055, AG, "o"), grp("holes", [win("s0", SIDE[0], -.005), win("s1", SIDE[1], -.005), win("d", DOORW, -.005),
                  grp("screen", [box("b", [0, 2.42, 2.05], [1.6, .6, 1.2], AG, round=.1), plane("low", (0, 2.165, 2.3), (0, -1, -.25), AG, big=8), box("pillar", [0, 2.4, 2.05], [.095, 1.2, 2.0], AG, mode="sub")])], mode="sub")]))
    # livery: two swept bands standing just proud
    al.append(grp("stripe", [fus("shell", .016, AB), box("cut", [0, 1.68, -.5], [4, .2, 10], AB, rotate=[1.6, 0, 0], mode="intersect")]))
    al.append(grp("stripe2", [fus("shell", .014, AB_L), box("cut", [0, 1.48, -.5], [4, .07, 10], AB_L, rotate=[1.6, 0, 0], mode="intersect")]))
    # belly exhausts, fuel caps, beacon
    al += [rod("exhaust", (.22, 1.3, 3.5), (.26, .98, 3.25), .065, AD), rod("aerial", (0, 2.6, -.8), (0, 3.02, -1.05), .032, AG), ball("beacon", [0, 3.67, -4.82], .16, "#d8382c")]
    # engine cowl
    al.append(grp("cowl", [lathe("c", [0, 0, 0], [[.59, 0], [.63, .08], [.6, .38], [.46, .6], [.31, .66]], AB),
                           cyl("in_a", [.27, .66, -.05], .14, .5, "#15181c", mode="sub"), cyl("in_b", [-.27, .66, -.05], .14, .5, "#15181c", mode="sub"),
                           grp("lip", [cyl("s", [0, .16, 0], 1.0, .02, AD)], mode="seam", blend=.02)], at=[0, 1.66, 3.68], rotate=[90, 0, 0]))
    def wing(n, half, y, z, chord, th, c, tipc, ctrl=True, hinge=0):
        def foil(col, t=0):
            return grp("foil", [S("cylinder", "nose", [0, y, z+chord*.13], [th+t, 2*half, chord*.74+t], col, rotate=[0, 0, 90]),
                                S("cylinder", "tail", [0, y-th*.12, z-chord*.14], [th*.45+t, 2*half, chord*.72+t], col, rotate=[0, 0, 90], blend=th*.5)])
        plan = lambda col: grp("plan", [box("mid", [0, y, z], [2*half-chord*.7, 2, chord*1.5], col),
                                        S("cylinder", "tip", [half-chord*.35, y, z], [chord*.7, 2, chord*1.04], col, mirror="x")], mode="intersect")
        kids = [foil(c), plan(c)]
        if ctrl:
            kids.append(grp("ctrl", [box("line", [half*.55, y, z-chord*.5-.02], [half*.62, 1, chord*.5], AD, mirror="x")], mode="seam", blend=.025))
        kids.append(grp("tipcap", [foil(tipc, .022), plan(tipc), box("outer", [half, y, z], [chord*.95, 2, chord*3], tipc, mode="intersect", mirror="x")]))
        return grp(n, kids)
    WY = 2.84
    al.append(wing("wing", 5.8, WY, .55, 1.6, .27, AW, AB))
    al.append(box("wing_root", [0, WY-.08, .55], [1.05, .16, 1.4], AW, round=.1, blend=.12))
    for s in (1, -1):
        al.append(rod(f"strut{s}", (s*.55, 1.3, .75), (s*3.0, WY-.08, .72), .06, AG))
        al.append(rod(f"strut_b{s}", (s*.55, 1.3, .3), (s*3.0, WY-.08, .35), .045, AG))
    al.append(wing("tailplane", 2.15, 2.02, -4.35, .95, .15, AW, AB))
    al.append(grp("fin", [poly("f", [(-3.05, 2.0), (-4.55, 3.62), (-5.12, 3.62), (-4.92, 1.95)], 0, .15, AB, rd=.3),
                          rod("cap", (0, 3.6, -4.55), (0, 3.6, -5.1), .085, AB_L, .9),
                          grp("rud", [box("r", [0, 2.8, -5.2], [1, 2.0, .9], AD, rotate=[4, 0, 0])], mode="seam", blend=.025)]))
    al.append(rod("fin_fillet", (0, 2.05, -2.5), (0, 2.5, -3.6), .06, AB, .9))
    # undercarriage
    for s in (1, -1):
        al += [spl(f"leg{s}", [(s*.42, 1.25, .2, .09), (s*.9, .9, .15, .07), (s*1.25, .42, .12, .055)], AG), rod(f"axle{s}", (s*1.18, .4, .12), (s*1.42, .4, .12), .05, AD)]
    al += [rod("nose_leg", (0, 1.25, 3.0), (0, .76, 3.05), .07, AG), rod("yoke", (-.18, .74, 3.05), (.18, .74, 3.05), .06, AG),
           box("fork", [.165, .54, 3.05], [.06, .46, .14], AG, round=.4, mirror="x"), rod("nose_axle", (-.19, .34, 3.05), (.19, .34, 3.05), .045, AD)]
    # door: curved skin on the +x side
    DZ, DY = 1.0, 1.92
    al.append(grp("door_line", [box("o", [.7, DY, DZ], [1.4, 1.16, .84], AD, round=.15)], mode="seam", blend=.03))
    door = [grp("skin", [fus("shell", .03, AW), box("area", [.8, DY, DZ], [1.3, 1.12, .8], AW, round=.15, mode="intersect"),
                         grp("hole", [win("d", DOORW, .055)], mode="sub")]),
            grp("door_stripe", [fus("shell", .044, AB), box("cut", [.8, 1.68-(DZ+.5)*.028, DZ], [1.3, .2, .8], AB, rotate=[1.6, 0, 0], mode="intersect")]),
            rod("handle", (.85, 1.86, .66), (.85, 1.86, .84), .03, AD)]
    # propeller
    prop = [lathe("spinner", [0, 0, 0], [[.29, 0], [.28, .08], [.21, .24], [.11, .35], [0, .4]], AB) | {"at": [0, 1.66, 4.33], "rotate": [90, 0, 0]},
            cyl("back", [0, 1.66, 4.32], .3, .07, AG, axis="z", round=.3)]
    for s in (1, -1):
        prop.append(grp(f"blade{s}", [grp("b", [S("cylinder", "pad", [0, .66, 0], [.27, .1, 1.04] if False else [.27, .07, 1.0], AD, rotate=[90, 0, 0])], rotate=[0, 22, 0]),
                                      ], at=[0, 1.66, 4.39], rotate=[0, 0, 0 if s > 0 else 180]))
    prop = prop[:2]
    for s in (1, -1):
        cy = 1.66+s*.66
        prop += [S("sphere", f"blade{s}", [0, cy, 4.39], [.28, 1.12, .09], AD, rotate=[0, 24*s, 0]),
                 S("sphere", f"root{s}", [0, 1.66+s*.25, 4.39], [.14, .42, .12], AD),
                 grp(f"tip{s}", [S("sphere", "t", [0, cy, 4.39], [.3, 1.14, .11], "#f2b824", rotate=[0, 24*s, 0]), box("k", [0, 1.66+s*1.19, 4.39], [.5, .22, .5], "#f2b824", mode="intersect")])]
    layers = [L("Aluminium", al, .3, .25), L("Clear_glass", gl, .08, .1), L("Steel_propeller", prop, .35, .25), L("Aluminium_door", door, .3, .25)]
    wheels = [(0, .34, 3.05, .34), (1.34, .4, .12, .4), (-1.34, .4, .12, .4)]
    for i, (x, y, z, r) in enumerate(wheels, 1):
        tyre = [grp("tyre", [cyl("o", [x, y, z], r, .24, "#26282c", axis="x", round=.6), cyl("bore", [x, y, z], r*.58, .4, "#1b1d20", axis="x", mode="sub"),
                             grp("tread", [cyl("g", [x, y, z], r+.1, .03, "#15161a", axis="x"), cyl("gi", [x, y, z], r-.022, .1, "#15161a", axis="x", mode="sub")], mode="sub")])]
        rim = [grp("rim", [cyl("disc", [x, y, z], r*.62, .17, "#d0d6dc", axis="x", round=.15), cyl("dish_a", [x+.09, y, z], r*.45, .07, AG, axis="x", mode="sub"), cyl("dish_b", [x-.09, y, z], r*.45, .07, AG, axis="x", mode="sub")]),
               cyl("hub", [x, y, z], r*.2, .25, AG, axis="x", round=.3), grp("bolts", [ball("b", [0, 0, 0], .04, AD, repeat=rad(5, r*.31, "x"))], at=[x+(.07 if x >= 0 else -.07), y, z])]
        layers += [L(f"Rubber_wheel_{i}", tyre, .85), L(f"Steel_wheel_{i}", rim, .35, .25)]
    tg = meta_tags("airplane")
    tg["parts"] = {"propeller": {"layers": ["Steel_propeller"], "joint": "spin", "pivot": [0, 1.66, 4.35], "axis": [0, 0, 1]},
                   "door": {"layers": ["Aluminium_door"], "joint": "hinge", "pivot": [.8, DY, 1.4], "axis": [0, 1, 0]},
                   **{f"wheel_{i}": {"layers": [f"Rubber_wheel_{i}", f"Steel_wheel_{i}"], "joint": "spin", "pivot": [x, y, z], "axis": [1, 0, 0]} for i, (x, y, z, r) in enumerate(wheels, 1)}}
    about = ("Mass: one flowing fuselage of two blended swept bodies, high wing with airfoil section and rounded tips. Cut: windows, intakes, control-surface and door lines. "
             "Added: blue cowl and spinner, two-blade propeller, framed windows, struts, swept fin, tailplane, sprung legs and three wheels.")
    return about, tg, layers

# ============================================================ OAK TREE
@design("everyday/props/nature/oak_tree", "c02")
def oak():
    rnd = random.Random(7)
    BK, BK_D, BK_L = "#7a5638", "#543820", "#93704c"
    wood = [spl("trunk", [(0, .42, 0, .42), (.0, .8, .02, .34), (-.05, 1.45, .03, .31), (.02, 2.05, 0, .33), (.05, 2.5, 0, .3)], BK)]
    for i, (a, ln, r) in enumerate(((10, 1.15, .2), (68, .95, .17), (122, 1.2, .19), (178, .9, .16), (232, 1.15, .21), (292, 1.0, .17), (338, .8, .13))):
        w = rnd.uniform(-14, 14)
        wood.append(spl(f"root{i}", [(.14*sn(a), .66, .14*cs(a), r), (.42*sn(a), .22, .42*cs(a), r*.82), (ln*.72*sn(a+w), .09, ln*.72*cs(a+w), r*.52), (ln*sn(a+w*.4), .03, ln*cs(a+w*.4), .035)], BK, blend=.14))
    limbs = [  # start, mid, end points
        [(0, 2.0, 0, .24), (.7, 2.7, .25, .18), (1.45, 3.05, .55, .13), (2.3, 3.4, .75, .06)],
        [(0, 2.1, 0, .23), (-.75, 2.75, .15, .17), (-1.55, 2.95, .35, .12), (-2.35, 3.4, .25, .055)],
        [(0, 2.3, 0, .24), (.15, 3.2, .05, .18), (-.05, 4.1, -.1, .12), (.2, 5.2, -.05, .05)],
        [(0, 2.2, 0, .2), (.45, 3.1, -.6, .15), (.9, 3.8, -1.25, .1), (1.4, 4.5, -1.55, .05)],
        [(0, 2.2, 0, .2), (-.4, 3.0, -.55, .15), (-1.1, 3.7, -1.0, .1), (-1.75, 4.25, -1.25, .05)],
        [(0, 2.4, 0, .19), (-.55, 3.45, .45, .13), (-1.0, 4.25, .9, .09), (-1.35, 5.0, 1.0, .045)],
        [(0, 2.4, 0, .18), (.6, 3.5, .5, .13), (1.15, 4.2, .85, .08), (1.6, 5.0, .9, .045)],
        [(0, 1.9, 0, .2), (.1, 2.6, .8, .13), (.35, 2.95, 1.45, .08), (.3, 3.4, 2.05, .045)],
    ]
    forks = []
    for i, p in enumerate(limbs):
        wood.append(spl(f"limb{i}", p, BK, blend=.1))
        for j in (1, 2):
            x, y, z, r = p[j]
            a = rnd.uniform(0, 360); l = rnd.uniform(.6, 1.0)
            end = (x+l*sn(a)*.8, y+l*rnd.uniform(.35, .85), z+l*cs(a)*.8)
            wood.append(spl(f"fork{i}_{j}", [(x, y, z, r*.65), ((x+end[0])/2+rnd.uniform(-.1, .1), (y+end[1])/2+.02, (z+end[2])/2+rnd.uniform(-.1, .1), r*.45), (*end, .035)], BK, blend=.05))
    for i in range(11):                      # bark furrows up the trunk
        a = 360*i/11+rnd.uniform(-9, 9); y0 = rnd.uniform(.1, .5); y1 = rnd.uniform(1.4, 2.2)
        pts = []
        for j in range(5):
            y = y0+(y1-y0)*j/4; R = .52 if y < .05 else (.40 if y < .4 else .34)
            b = a+rnd.uniform(-8, 8)
            pts.append((R*sn(b), y, R*cs(b), .028 if 0 < j < 4 else .01))
        wood.append(spl(f"furrow{i}", pts, BK_D, mode="sub", blend=.02))
    wood.append(grp("knot", [ball("k", [0, 1.3, .31], [.26, .32, .14], BK_L), ball("h", [0, 1.3, .39], [.13, .18, .1], BK_D, mode="sub")]))
    # crown: clusters of leaves
    G = ["#3f7a2a", "#4f9030", "#63a536", "#79b83e"]
    clusters = [  # x, y, z, radius
        (.2, 5.45, -.05, .72), (-.85, 5.15, .25, .62), (1.05, 5.1, -.35, .64), (-.1, 4.95, 1.05, .6), (.2, 4.95, -1.15, .62),
        (1.75, 4.75, .85, .6), (-1.6, 4.85, .95, .55), (-1.95, 4.4, -.45, .68), (1.95, 4.35, -.9, .62), (-1.05, 4.35, -1.55, .58), (1.0, 4.45, -1.85, .52),
        (2.45, 3.75, .55, .66), (-2.5, 3.65, .2, .66), (.75, 3.95, 1.7, .58), (-.9, 3.8, 1.75, .55), (.3, 3.55, 2.2, .5), (-.3, 4.15, -2.05, .52),
        (1.75, 3.45, 1.45, .46), (-1.8, 3.35, 1.25, .48), (2.35, 3.45, -.55, .48), (-2.15, 3.45, -1.05, .5), (1.25, 3.55, -1.6, .46), (-1.2, 3.25, -1.45, .42),
        (.5, 4.35, .3, .62), (-.65, 4.1, -.4, .6), (-.35, 5.7, -.5, .45), (2.75, 3.25, .9, .34), (-2.8, 3.2, .7, .32)]
    leaf = []
    for i, (x, y, z, r) in enumerate(clusters):
        tone = 3 if y > 5.0 else (2 if y > 4.3 else (1 if y > 3.6 else 0))
        if rnd.random() < .3: tone = max(0, tone-1)
        kids = [ball("core", [x, y, z], [r*1.25, r*.9, r*1.25], G[max(0, tone-1)])]
        m = 5 if r > .55 else 4
        ga = math.pi*(3-5**.5); off = rnd.uniform(0, 6.3)
        for j in range(m):
            h = 1-2*(j+.5)/m; q = math.sqrt(1-h*h); a = ga*j+off
            d = (q*math.sin(a), h*.8+.1, q*math.cos(a))
            rr = r*rnd.uniform(.72, .95); s = r*rnd.uniform(.72, .96)
            p = (x+d[0]*rr, y+d[1]*rr*.82, z+d[2]*rr)
            yaw = math.degrees(math.atan2(d[0], d[2]))
            kids.append(ball(f"tuft{j}", P(*p), P(s*.95, s*.55, s*.95), G[min(3, tone+(1 if d[1] > .45 else 0))], rotate=[r4(rnd.uniform(-10, 35)), r4(yaw), r4(rnd.uniform(-25, 25))]))
            # pointed leaves breaking the outline
            for k_ in range(1):
                e = (d[0]+rnd.uniform(-.45, .45), d[1]+rnd.uniform(-.35, .45), d[2]+rnd.uniform(-.45, .45)); n_ = math.sqrt(sum(v*v for v in e)) or 1
                lr = rr+s*.36
                pp = (x+e[0]/n_*lr, y+e[1]/n_*lr*.82, z+e[2]/n_*lr)
                kids.append(ball(f"leaf{j}{k_}", P(*pp), [.25, .12, .52], G[min(3, tone+1)], rotate=[r4(-math.degrees(math.asin(max(-1, min(1, e[1]/n_))))*.7), r4(math.degrees(math.atan2(e[0], e[2]))+rnd.uniform(-30, 30)), r4(rnd.uniform(-30, 30))]))
        leaf.append(grp(f"cluster{i}", kids))
    tg = meta_tags("oak_tree")
    about = ("Mass: a stout flaring trunk that splits into eight limbs and forks; crown of many leaf masses of different sizes, each a core, tufts and pointed leaves, with gaps between. "
             "Cut: bark furrows and a knot hole. Added: seven crooked roots.")
    return about, tg, [L("Wood", up(wood, .93), .95), L("Leaf", up(leaf, .93), .85)]


# ============================================================ ROCK
def facet(n, c, yaw, pitch, dist, col, blend=.025, size=3.0, mode="sub"):
    """Cuts away everything beyond the plane at `dist` from c towards (yaw, pitch from up)."""
    return grp(n, [grp("t", [box("b", [0, dist+size/2, 0], [size, size, size], col)], rotate=[pitch, 0, 0])], at=P(*c), rotate=[0, yaw, 0], mode=mode, blend=blend)

@design("everyday/props/nature/rock", "c03")
def rock():
    C = (0, .46, 0)
    st = [ball("core", [0, .48, 0], [1.66, 1.12, 1.34], "#b0ab9f"), ball("shoulder", [-.34, .56, -.08], [.96, .98, 1.0], "#b0ab9f", blend=.06),
          ball("nose", [.46, .34, .16], [.90, .72, .96], "#b0ab9f", blend=.06)]
    cols = ["#bdb8aa", "#a6a196", "#c6c1b4", "#9c978c", "#b3aea2", "#aba69a"]
    cuts = [(5, 8, .51), (20, 52, .50), (-32, 68, .60), (68, 60, .66), (98, 88, .72), (142, 55, .58), (180, 82, .57), (222, 58, .60), (268, 90, .73), (300, 48, .56),
            (335, 92, .66), (40, 100, .66), (118, 30, .53), (250, 25, .52), (0, 180, .46), (62, 128, .55), (195, 122, .55), (312, 122, .55), (160, 100, .66), (355, 34, .56)]
    for i, (yaw, pitch, d) in enumerate(cuts):
        st.append(facet(f"face{i}", C, yaw, pitch, d, cols[i % len(cols)], blend=.018 if i % 3 else .035))
    for i, (yaw, pitch, d) in enumerate(((14, 40, .57), (80, 76, .73), (330, 70, .66), (115, 66, .70), (240, 74, .68), (2, 66, .66), (200, 45, .62), (290, 80, .73), (50, 70, .66), (165, 62, .65))):
        st.append(facet(f"small{i}", C, yaw, pitch, d, cols[(i+2) % len(cols)], blend=.012))
    # one deep jagged crack: points found on the surface of the cut boulder, joined by a tapering sharp-cornered groove
    blobs = [((0, .48, 0), (.83, .56, .67)), ((-.34, .56, -.08), (.48, .49, .50)), ((.46, .34, .16), (.45, .36, .48))]
    planes = []
    for g in st:
        if g["name"].startswith(("face", "small")):
            yaw = g["rotate"][1]; t = g["children"][0]; pitch = t["rotate"][0]
            nv = (sn(yaw)*sn(pitch), cs(pitch), cs(yaw)*sn(pitch))
            planes.append((nv, t["children"][0]["at"][1]-t["children"][0]["size"][1]/2))
    def surf(yaw, pitch):
        d = (sn(yaw)*sn(pitch), cs(pitch), cs(yaw)*sn(pitch))
        lim = min([dist/sum(a*b for a, b in zip(nv, d)) for nv, dist in planes if sum(a*b for a, b in zip(nv, d)) > .05] or [2])
        q = min(lim, 1.6)
        while q > .1 and not any(sum(((C[i]+d[i]*q-c[i])/h[i])**2 for i in range(3)) <= 1 for c, h in blobs): q -= .005
        return [C[i]+d[i]*(q+.004) for i in range(3)]
    rnd = random.Random(21)
    for i in range(22):                      # rough breaks: small tilted flats all over, clear of the crack
        yaw = 360*i/22*3.0+rnd.uniform(-8, 8); pitch = 22+88*((i*7) % 22)/21+rnd.uniform(-5, 5)
        if -30 < (yaw+180) % 360-180 < 45 and pitch < 95: continue
        ny_, np_ = yaw+rnd.uniform(-7, 7), pitch+rnd.uniform(-7, 7)
        nv = (sn(ny_)*sn(np_), cs(np_), cs(ny_)*sn(np_))
        far = max(sum(nv[k]*(q_[k]-C[k]) for k in range(3)) for q_ in [surf(yaw+a_, pitch+b_) for a_ in (-20, 0, 20) for b_ in (-20, 0, 20)])
        st.append(facet(f"rough{i}", C, ny_, np_, far-rnd.uniform(.02, .04), cols[i % len(cols)], blend=.008))
    def crack(n, path, r0, r1):
        pts = []
        for i, (yaw, pitch) in enumerate(path):
            r = r0+(r1-r0)*i/(len(path)-1)
            pts.append((*surf(yaw, pitch), r))
        return spl(n, pts, "#57534b", mode="sub", blend=.012) | {"curvature": .15}
    main_ = [(140, 30), (110, 20), (60, 14), (25, 22), (31, 30), (16, 37), (22, 45), (9, 51), (13, 58), (2, 66), (8, 73), (-2, 80), (1, 88), (-6, 96)]
    st.append(crack("crack", main_[:8], .019, .034))
    st.append(crack("crack_low", main_[7:], .034, .0105))
    st.append(crack("fork", [(16, 37), (2, 40), (-4, 47), (-15, 50), (-20, 56)], .022, .0105))
    st.append(crack("fork2", [(9, 51), (22, 57), (24, 65), (32, 69)], .02, .0105))
    tg = meta_tags("rock")
    about = "Mass: a lumpy boulder of three blended masses. Cut: twenty tilted planes give broad worn faces with soft edges, small chips on the edges, one deep V crack down the front and over the top."
    return about, tg, [L("Stone", st, .95)]

# ============================================================ BONE
@design("everyday/props/nature/bone", "c02")
def bone():
    B, BL, BD_ = "#ecddb4", "#ecddb4", "#d2ba86"
    y = .030
    sh = [spl("shaft", [(-.112, y, .000, .027), (-.085, y, .001, .0205), (-.045, y, .007, .0165), (0, y, .010, .0158), (.045, y, .007, .017), (.085, y, .001, .021), (.112, y, 0, .028)], B)]
    for s, k in ((-1, 1.0), (1, 1.04)):
        sh += [ball(f"lobe_a{s}", [s*.128, y, .024*k], [.056*k, .058*k, .056*k], BL, blend=.016),
               ball(f"lobe_b{s}", [s*.124, y, -.021], [.050, .052, .048], BL, blend=.016),
               ball(f"neck{s}", [s*.105, y, .003], [.048, .048, .056], B, blend=.022),
               ball(f"notch{s}", [s*.160, y, .002], [.022, .06, .016], BD_, mode="sub", blend=.012)]
    sh += [spl("line", [(-.06, y+.0215, .012, .01), (-.01, y+.0205, .017, .01), (.04, y+.022, .012, .01)], BD_, mode="sub", blend=.006) | {"points": [[-.06, y+.028, .012, .01], [-.01, y+.0262, .016, .01], [.045, y+.028, .012, .01]]},
           ball("pore", [.06, y+.021, -.004], [.012, .008, .008], BD_, mode="sub", blend=.003)]
    tg = meta_tags("bone")
    about = "Mass: one piece: a slightly bowed shaft, waisted in the middle, flowing into two rounded knobs at each end. Cut: the notch between the knobs, a fine shaft line and a pore."
    return about, tg, [L("Bone", sh, .55)]

# ============================================================ BRANCH
def leaf(n, col, dark, size=1.0):
    """An oak leaf along +Z from its stalk at 0, lying flat, about .27 long."""
    k = [ball("blade", [0, 0, .145], [.085, .024, .21], col)]
    for i, (z, x, ln, w, a) in enumerate(((.085, .045, .085, .042, 52), (.145, .06, .105, .052, 46), (.205, .046, .085, .044, 38))):
        k.append(ball(f"lobe{i}", [x, 0, z], [w, .022, ln], col, rotate=[0, a, 0], mirror="x", blend=.008))
    k += [ball("tip", [0, 0, .255], [.052, .022, .065], col, blend=.01),
          rod("stalk", (0, 0, -.02), (0, .002, .07), .011, "#6e7a2a", .9), rod("mid", (0, .006, .05), (0, .01, .24), .0075, "#9cc05a", .9)]
    for i, z in enumerate((.085, .14, .19)):
        k.append(box(f"vein{i}", [.033, .013, z+.025], [.008, .012, .085], dark, rotate=[0, 52, 0], mirror="x", mode="sub"))
    return k

@design("everyday/props/nature/branch", "c02")
def branch():
    BK, BK_D, BK_L, PALE = "#76533a", "#4c3422", "#8d6a4a", "#e0bd84"
    main = [(-.74, .072, .02, .078), (-.5, .07, -.015, .064), (-.28, .062, .035, .056), (-.05, .056, .01, .05), (.17, .05, -.055, .042), (.40, .04, -.03, .033), (.60, .032, .03, .024), (.74, .028, .04, .018)]
    forks = [
        [(-.30, .062, .03, .045), (-.14, .065, .19, .033), (.04, .09, .25, .025), (.2, .10, .40, .016)],
        [(-.04, .058, .0, .04), (.08, .10, -.19, .03), (.27, .14, -.26, .022), (.43, .15, -.40, .014)],
        [(.20, .05, -.055, .032), (.34, .07, .10, .023), (.50, .09, .18, .015)],
        [(.04, .09, .25, .018), (.02, .11, .38, .012)],
        [(.27, .14, -.26, .016), (.44, .14, -.21, .011)],
        [(-.5, .08, -.015, .035), (-.47, .13, -.07, .024), (-.40, .16, -.09, .018)],
    ]
    w = [grp("limb", [spl("main", main, BK), plane("saw", (-.73, .07, .02), (-1, 0, .06), PALE, big=4)])]
    w += [spl(f"fork{i}", f, BK, blend=.022) for i, f in enumerate(forks)]
    # bark ridges and furrows along the top and sides
    rnd = random.Random(2)
    for i, ang in enumerate((-70, -25, 15, 55, 100, -110)):
        pts = []
        t0 = rnd.randint(0, 1)
        for j in range(t0, t0+5):
            x, y, z, r = main[j]
            a = ang+rnd.uniform(-14, 14)
            q = r+.004
            if j == 0: x += .03
            pts.append((x, y+(q+.003)*cs(a), z+(q+.003)*sn(a), .0102))
        w.append(spl(f"furrow{i}", pts, BK_D, mode="sub", blend=.006))
    for i, (x, y, z) in enumerate(((-.40, .125, .0), (.10, .097, -.03))):
        w.append(grp(f"knot{i}", [ball("k", [x, y, z], [.085, .04, .064], BK_L), ball("h", [x, y+.022, z], [.038, .022, .028], BK_D, mode="sub")]))
    w.append(grp("stub", [rod("s", (-.18, .08, .02), (-.22, .15, .07), .024, BK, .2), rod("face", (-.212, .136, .06), (-.226, .161, .078), .017, PALE, .1)]))
    # the sawn end: pale face with rings
    end = [cyl("face", [-.732, .07, .02], .068, .018, PALE, axis="x", round=.1)]
    for i, r in enumerate((.052, .034, .017)):
        end.append(grp(f"ring{i}", [cyl("o", [-.745, .07, .024], r, .012, "#a97a45", axis="x"), cyl("i", [-.745, .07, .024], r-.007, .04, "#a97a45", axis="x", mode="sub")], mode="sub"))
    end.append(box("split", [-.745, .10, .028], [.016, .06, .007], "#7a5530", rotate=[18, 0, 0], mode="sub"))
    w.append(grp("cut_end", end))
    G = ["#4f8f2e", "#63a238", "#78b443", "#598f2a"]
    spots = [  # stalk point, yaw, pitch, size
        ((.2, .10, .40), 35, -6, 1.1), ((.02, .11, .38), -28, -8, .95), ((.43, .15, -.40), 135, -8, 1.05), ((.44, .14, -.21), 75, -10, .9),
        ((.50, .09, .18), 40, -6, .95), ((.74, .028, .04), 92, 0, 1.15), ((-.40, .16, -.09), 120, -14, .85), ((.2, .10, .40), 100, -8, .8), ((.43, .15, -.40), 75, -10, .8), ((.50, .09, .18), -12, -6, .85), ((.04, .09, .25), -65, -6, .75)]
    leaves = []
    for i, (p, yaw, pitch, s) in enumerate(spots):
        g = grp(f"leaf{i}", up(leaf("l", G[i % 4], "#3f6f20"), s), at=P(*p), rotate=[pitch*-1 if False else r4(-pitch*.0+(8 if p[1] > .08 else -2)), yaw, r4(rnd.uniform(-14, 14))])
        leaves.append(g)
    tg = meta_tags("branch")
    about = ("Mass: a crooked tapering limb lying on the ground with forks and twigs. Cut: sawn end with growth rings and a split, bark furrows, knot holes. "
             "Added: a broken stub and eight lobed oak leaves with raised mid ribs.")
    return about, tg, [L("Wood", [grp("turn", w, rotate=[0, 180, 0])], .9), L("Leaf", [grp("turn", leaves, rotate=[0, 180, 0])], .7)]

# ============================================================ POPCORN
@design("food/props/food/popcorn", "c02")
def popcorn():
    WHITE, RED_, RED_D = "#f6f1e6", "#d8362f", "#b02620"
    H, R0, R1 = .165, .058, .083
    rr = lambda y: R0+(R1-R0)*y/H
    def shell(n, off, col): return lathe(n, [0, 0, 0], [[r4(rr(0)+off-.003), 0], [r4(rr(.006)+off), .006], [r4(rr(H)+off), H]], col)
    bore = lambda col: lathe("bore", [0, 0, 0], [[r4(rr(.012)-.005), .012], [r4(rr(H)-.005), H], [r4(rr(H)-.004), H+.02]], col) | {"mode": "sub"}
    card = [shell("cup", 0, WHITE), bore("#e8e0cc")]
    card.append(grp("stripes", [shell("s", .0014, RED_), bore(RED_),
                                grp("wedges", [box("w", [0, .09, 0], [.0205, .2, .05], RED_, repeat=rad(12, .085))], mode="intersect"),
                                box("top", [0, .074, 0], [.3, .14, .3], RED_, mode="intersect")]))
    card += [grp("rim", [cyl("o", [0, H, 0], R1+.0055, .012, WHITE, round=.9), cyl("i", [0, H, 0], R1-.0055, .05, WHITE, mode="sub")]),
             grp("rim_band", [cyl("o", [0, .146, 0], rr(.146)+.0028, .0075, WHITE, round=.5), cyl("i", [0, .146, 0], rr(.146)-.004, .03, WHITE, mode="sub")]),
             grp("flutes", [box("f", [0, 0, 0], [.0052, .017, .005], WHITE, round=.9, repeat=rad(48, rr(.155)+.001))], at=[0, .154, 0]),
             grp("foot", [cyl("o", [0, .004, 0], R0+.0035, .008, WHITE, round=.6), cyl("i", [0, .004, 0], R0-.008, .02, WHITE, mode="sub")])]
    rnd = random.Random(8)
    CR = ["#fff0c2", "#fbe39a", "#fff6d8", "#f7d678"]
    HULL_ = "#d9982c"
    shapes = [  # lobes (x, y, z, d) in units of one kernel
        [(0, 0, 0, .9), (.42, .16, .05, .66), (-.36, .24, .2, .7), (-.05, .38, -.3, .62), (.14, -.22, .4, .55)],
        [(0, 0, 0, .75), (.46, -.05, -.12, .6), (-.44, .05, -.05, .66), (.05, .42, .12, .72), (-.1, -.1, -.46, .5), (.22, .3, .38, .48)],
        [(0, .05, 0, .95), (.3, .42, .1, .6), (-.4, .1, .32, .55), (.1, -.05, -.45, .65)],
        [(0, 0, 0, .7), (.5, .18, .2, .52), (-.2, .46, .05, .66), (-.46, -.06, -.2, .56), (.2, -.1, -.42, .55), (.06, .2, .46, .6)],
        [(0, 0, 0, .8), (-.3, .4, -.1, .7), (.38, .3, -.22, .55), (.42, -.14, .24, .52), (-.34, -.05, .38, .6)]]
    def kernel(n, p, s, i):
        col = CR[i % 4]
        kids = [ball(f"l{j}", P(x*s, y*s, z*s), [d*s*.88, d*s*.8, d*s*.88], col if j % 4 else CR[(i+2) % 4], blend=s*.1) for j, (x, y, z, d) in enumerate(shapes[i % 5])]
        for j, (x, y, z, d) in enumerate(shapes[i % 5][1:3]):
            kids.append(ball(f"b{j}", P((x*1.25+y*.2)*s, (y*1.25+z*.2)*s, (z*1.25+x*.2)*s), [d*s*.42]*3, col, blend=s*.14))
        kids.append(ball("hull", [.05*s, -.3*s, .12*s], [.6*s, .36*s, .5*s], HULL_, rotate=[20, 0, -25]))
        return grp(n, kids, at=P(*p), rotate=P(rnd.uniform(-70, 70), rnd.uniform(0, 360), rnd.uniform(-70, 70)))
    food = [ball("mound", [0, .156, 0], [.15, .058, .15], "#e8c56c"), cyl("fill", [0, .125, 0], R1-.012, .06, "#e8c56c"),
            grp("bumps_a", [ball("b", [0, 0, 0], [.03, .022, .024], "#f7e2a0", rotate=[20, 30, 15], repeat=rad(13, .052))], at=[0, .177, 0]),
            grp("bumps_b", [ball("b", [0, 0, 0], [.028, .024, .022], "#fbeab4", rotate=[-25, 50, 10], repeat=rad(7, .026))], at=[0, .186, 0])]
    spots = []
    for i in range(14):      # round the rim, a few hanging over
        a = 360*i/14+rnd.uniform(-8, 8); r = .068+rnd.uniform(-.004, .006)+(.014 if i % 5 == 2 else 0)
        spots.append((r*sn(a), .172+rnd.uniform(-.004, .008)-(.004 if i % 5 == 2 else 0), r*cs(a)))
    for i in range(8):
        a = 45*i+rnd.uniform(-10, 10)+14; r = .042+rnd.uniform(-.006, .007)
        spots.append((r*sn(a), .190+rnd.uniform(-.007, .009), r*cs(a)))
    for i in range(4):
        a = 90*i+rnd.uniform(-12, 12); r = .02+rnd.uniform(-.005, .006)
        spots.append((r*sn(a), .204+rnd.uniform(-.006, .008), r*cs(a)))
    spots.append((.002, .217, -.004))
    for i in range(5):
        a = 72*i+40
        spots.append((.047*sn(a), .178+rnd.uniform(-.003, .004), .047*cs(a)))
    for i, p in enumerate(spots):
        food.append(kernel(f"k{i}", p, rnd.uniform(.028, .033), i+rnd.randint(0, 1)))
    food += [kernel("spill_a", (.059, .013, .036), .027, 1), kernel("spill_b", (.078, .011, .048), .022, 3)]
    tg = meta_tags("popcorn")
    about = ("Mass: a flared paper tub, hollow, with proud red stripes, rolled and fluted rim and a foot ring. Added: a heap of burst kernels in five shapes, each lobes plus a hull, "
             "at different turns, some over the rim and two spilled against the foot.")
    return about, tg, [L("Cardboard", card, .7), L("Food_popcorn", food, .65)]

# ============================================================ CAKE
@design("food/props/food/cake", "c02")
def cake():
    SP, SP_D, ICE, ICE_L, CREAM = "#c98a44", "#a8682e", "#ee86aa", "#f8b4ca", "#fbefd6"
    rnd = random.Random(4)
    tiers = [(0.0, .082, .142), (.090, .066, .095)]  # foot, height, radius
    sponge, ice, fruit, wax = [], [], [], []
    for t, (y0, h, R) in enumerate(tiers):
        sponge.append(lathe(f"tier{t}", [0, 0, 0], [[R-.004, y0], [R, y0+.005], [R, y0+h-.004], [R-.005, y0+h]], SP))
        sponge.append(grp(f"crumb{t}", [box("c", [0, y0+h*.36, 0], [1, .0028, 1], SP_D, repeat=lin(1, 2, 1, 0, h*.36, 0))], mode="seam", blend=.0025))
        for j, f in enumerate((.18, .5)):
            ice.append(grp(f"fill{t}_{j}", [cyl("o", [0, y0+h*f, 0], R+.0028, .0085, CREAM, round=.8), cyl("i", [0, y0+h*f, 0], R-.008, .03, CREAM, mode="sub")]))
        top = y0+h
        ice.append(cyl(f"cap{t}", [0, top+.001, 0], R+.006, .016, ICE, round=.55))
        m = 26 if t == 0 else 18
        for i in range(m):
            a = 360*i/m+rnd.uniform(-3.5, 3.5); ln = rnd.choice((.012, .018, .024, .034, .044))*(1 if t == 0 else .82); r = rnd.uniform(.0062, .0085)
            x, z = (R+.001)*sn(a), (R+.001)*cs(a)
            ice.append(rod(f"drip{t}_{i}", (x, top, z), (x, top-ln, z), r*.8, ICE, 1, blend=.006))
            ice.append(ball(f"drop{t}_{i}", P(x*1.004, top-ln, z*1.004), [2*r, 2.3*r, 2*r], ICE, blend=.005))
    ice.append(cyl("foot_bead_core", [0, .002, 0], .02, .004, CREAM))
    def rosette_(n, R, y, s, count, phase):
        k = [ball("base", [0, .003*s, 0], [.027*s, .011*s, .027*s], CREAM),
             grp("petals", [ball("p", [0, 0, 0], [.012*s, .010*s, .016*s], CREAM, rotate=[-25, 35, 0], repeat=rad(6, .0085*s))], at=[0, .0085*s, 0]),
             ball("mid", [0, .012*s, 0], [.015*s, .013*s, .015*s], "#fff7e6", blend=.004), ball("peak", [.001*s, .020*s, 0], [.008*s, .010*s, .008*s], "#fff7e6", blend=.003)]
        return grp(n, [grp("one", k)], at=[0, y, 0], rotate=[0, phase, 0], repeat=None) if False else grp(n, [grp("r", k, repeat=rad(count, R))], at=[0, y, 0], rotate=[0, phase, 0])
    ice.append(rosette_("ros_low", .120, .0895, 1.0, 14, 0))
    ice.append(rosette_("ros_top", .078, .163, .85, 11, 8))
    # a bead border round the foot
    ice.append(grp("beads", [ball("b", [0, 0, 0], [.018, .013, .016], CREAM, repeat=rad(48, .143))], at=[0, .0065, 0]))
    for i in range(7):
        a = 360*i/7+13; x, z = .120*sn(a), .120*cs(a)
        fruit += [ball(f"cherry{i}", P(x, .116, z), [.025, .023, .025], "#c4142c"), ball(f"dimple{i}", P(x, .1285, z), [.008, .007, .008], "#8d0c1e", mode="sub", blend=.002),
                  rod(f"stem_a{i}", (x, .122, z), (x+.004, .137, z), .0031, "#6c7a24", .9), rod(f"stem_b{i}", (x+.004, .137, z), (x+.011, .143, z+.003), .0031, "#6c7a24", .9, blend=.002)]
    cc = ["#4aa3e0", "#f2c23a", "#63bd62", "#a77bd6", "#f4f1ea"]
    sockets = {}
    for i in range(5):
        a = 72*i; x, z = .046*sn(a), .046*cs(a); y1 = .158
        wax += [cyl(f"candle{i}", [x, y1+.024, z], .0078, .050, cc[i], round=.2),
                grp(f"stripe{i}", [box("s", [0, 0, 0], [.022, .0038, .022], "#ffffff", rotate=[18, 0, 14], repeat=lin(1, 4, 1, 0, .0115, 0))], at=P(x, y1+.026, z), mode="seam", blend=.0022),
                ball(f"drip{i}", P(x+.0072*sn(a), y1+.043, z+.0072*cs(a)), [.006, .012, .006], cc[i], blend=.002),
                cyl(f"wick{i}", [x, y1+.053, z], .0022, .011, "#2c2622", round=.5)]
        sockets[f"flame_{i+1}"] = {"for": "fire", "at": [r4(x), r4(y1+.058), r4(z)], "size": .008}
    tg = meta_tags("cake"); tg["sockets"] = sockets
    about = ("Mass: two turned sponge tiers. Cut: crumb lines. Added: two cream filling bands per tier, an icing cap with drips of uneven length, piped rosettes on both tiers, "
             "a bead border, seven cherries with stems, five striped candles with wicks (flame sockets).")
    for v in sockets.values(): v["at"] = [r4(q*.94) for q in v["at"]]
    return about, tg, [L("Food_sponge", up(sponge, .94), .85), L("Food_icing", up(ice, .94), .45), L("Fruit_cherry", up(fruit, .94), .25), L("Wax_candles", up(wax, .94), .5)]

# ============================================================ COOKIE
@design("food/props/food/cookie", "c02")
def cookie():
    """Designed ten times too large and shrunk."""
    rnd = random.Random(12)
    D, DL, DD, EDGE, CRK = "#d79a50", "#e6b56c", "#bd7c36", "#b06c2c", "#a4642a"
    R = .43
    def top(x, z):  # height of the dome
        q = min(1.0, math.hypot(x, z)/.46)
        return .066+.060*(1-q*q)
    dough = [cyl("base", [0, .032, 0], R-.02, .064, D, round=.45), ball("dome", [0, .054, 0], [.80, .146, .78], D, blend=.04)]
    for i in range(19):       # ragged, thin and darker rim
        a = 360*i/19+rnd.uniform(-7, 7); r = R-.07+rnd.uniform(-.018, .022)
        d = rnd.uniform(.13, .20)
        dough.append(ball(f"edge{i}", P(r*sn(a), .030+rnd.uniform(-.004, .006), r*cs(a)), [d, rnd.uniform(.05, .068), d], EDGE if i % 3 else DD, blend=.025))
    for i in range(26):       # lumpy baked top
        a = rnd.uniform(0, 360); r = math.sqrt(rnd.random())*.33
        d = rnd.uniform(.09, .17); x, z = r*sn(a), r*cs(a)
        dough.append(ball(f"lump{i}", P(x, top(x, z)-.022, z), [d, rnd.uniform(.042, .06), d*rnd.uniform(.7, 1)], DL if i % 3 == 0 else D, rotate=[0, rnd.uniform(0, 180), 0], blend=.022))
    cracks = [[(-.30, -.05), (-.19, .02), (-.11, -.03), (.0, .05), (.07, .02)], [(-.11, -.03), (-.09, -.16), (-.15, -.27)], [(.07, .02), (.14, .13), (.11, .23), (.17, .33)],
              [(.07, .02), (.21, -.04), (.33, -.02)], [(.0, .05), (-.07, .17), (-.19, .22)], [(.10, -.19), (.18, -.27)], [(-.28, .13), (-.33, .22)]]
    for i, c in enumerate(cracks):
        pts = [(x, top(x, z)+.008, z, .020 if 0 < j < len(c)-1 else .011) for j, (x, z) in enumerate(c)]
        dough.append(spl(f"crack{i}", pts, CRK, mode="sub", blend=.014))
    chips = []
    C1, C2 = "#4a2716", "#5d341d"
    spots = [(-.25, .12), (-.09, .08), (.17, .06), (.04, -.13), (-.21, -.14), (.25, -.15), (-.02, .25), (.27, .17), (.02, -.31), (-.31, -.03), (.14, -.02+.33-.08), (-.14, .31), (.34, .03), (-.05, -.02)]
    for i, (x, z) in enumerate(spots):
        s = rnd.uniform(.085, .118); y = top(x, z)-.006
        rot = [r4(rnd.uniform(-28, 28)), r4(rnd.uniform(0, 360)), r4(rnd.uniform(-28, 28))]
        if i % 3 == 0:        # a broken chunk
            chips.append(grp(f"chunk{i}", [box("c", [0, 0, 0], [s, s*.56, s*.82], C1, round=.22), box("k", [s*.55, s*.3, 0], [s*.5, s*.5, s*1.4], C2, rotate=[0, 0, 40], mode="sub")], at=P(x, y, z), rotate=rot))
        else:                 # a baking drop with its little point
            chips.append(grp(f"drop{i}", [ball("c", [0, 0, 0], [s, s*.62, s], C1 if i % 2 else C2), ball("tip", [s*.08, s*.29, 0], [s*.3, s*.24, s*.3], C2, blend=s*.2)], at=P(x, y, z), rotate=rot))
    for i, (a, x_) in enumerate(((55, .405), (190, .41), (300, .40))):
        chips.append(ball(f"side{i}", P(x_*sn(a), .045, x_*cs(a)), [.085, .05, .085], C1))
    tg = meta_tags("cookie")
    about = ("Mass: an uneven, slightly domed round with a ragged thinner browned rim and a lumpy baked top. Cut: branching cracks. Added: chocolate drops and broken chunks half sunk at different turns.")
    return about, tg, [L("Bread", [grp("small", dough, size=.1)], .9), L("Chocolate_chips", [grp("small", chips, size=.1)], .35)]

# ============================================================ write
def main(args):
    for a in args:
        t, _, c = a.partition(":")
        for cc in ([c] if c else FUN[t]):
            about, tg, layers = FUN[t][cc]()
            p = ROOT / DIRS[t] / "candidates" / f"{cc}.json"
            p.write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, separators=(",", ":")), encoding="utf-8")
            def count(x): return sum(count(s["children"]) if "children" in s else 1 for s in x)
            print(t, cc, sum(count(l["shapes"]) for l in layers), "shapes")

if __name__ == "__main__":
    main(sys.argv[1:])
