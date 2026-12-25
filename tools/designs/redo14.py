"""REDO14: tractor, bulldozer, castle, trumpet, loudspeaker, park bench, tools and toys.
Usage: python tools/designs/redo14.py type[:cNN] ...   (writes candidates/cNN.json)"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L

FUN, DIRS = {}, {}
def design(path, c):
    def f(fn):
        t = path.split("/")[-1]; DIRS[t] = path; FUN.setdefault(t, {})[c] = fn; return fn
    return f
def r5(v): return round(float(v), 5)
def P(*v): return [r5(q) for q in v]
def sn(a): return math.sin(math.radians(a))
def cs(a): return math.cos(math.radians(a))
def bx(n, x0, x1, y0, y1, z0, z1, c, **k): return box(n, P((x0+x1)/2, (y0+y1)/2, (z0+z1)/2), P(x1-x0, y1-y0, z1-z0), c, **k)
def cylx(n, x0, x1, r, c, y=0, z=0, **k): return cyl(n, P((x0+x1)/2, y, z), r, r5(x1-x0), c, axis="x", **k)
def cyly(n, y0, y1, r, c, x=0, z=0, **k): return cyl(n, P(x, (y0+y1)/2, z), r, r5(y1-y0), c, **k)
def cylz(n, z0, z1, r, c, x=0, y=0, **k): return cyl(n, P(x, y, (z0+z1)/2), r, r5(z1-z0), c, axis="z", **k)
def tube(n, a, ro, ri, h, c, axis="y", **k):
    """Hollow cylinder centred on a."""
    return grp(n, [cyl("o", [0, 0, 0], ro, h, c, axis=axis, round=k.pop("round", 0)), cyl("i", [0, 0, 0], ri, h+max(h, ro), c, axis=axis, mode="sub")], at=P(*a), **k)
def rod(n, a, b, r, c, rd=1, **k): return {"name": n, "brush": "cylinder", "from": P(*a), "to": P(*b), "radius": r5(r), "color": c, "round": rd, "blend": k.pop("blend", 0), **k}
def chain(n, pts, r, c, **k): return grp(n, [rod(f"{n}{i}", a, b, r, c) for i, (a, b) in enumerate(zip(pts, pts[1:]))], **k)
def spl(n, pts, r, c, bl=0, **k):
    return {"name": n, "points": [P(*p, r) if len(p) == 3 else P(*p) for p in pts], "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": bl, **k}
def M(m, *fin, **k):
    d = {"material": m, **k}
    if fin: d["finish"] = list(fin)
    return d
def tags(is_, aka, mount, layers, **k): return {"schema": 1, "is": is_, "aka": aka, "mount": mount, "layers": layers, **k}

# ====================================================================== TRACTOR
RED, RED_D, DK, DK2, CREAM, STL = "#c92b20", "#8e1d17", "#33373d", "#202327", "#ece5cf", "#8d959d"
def farm_wheel(n, x, y, z, R, W, side, lugs, rimr):
    g = lambda nm, kids: grp(nm, kids, at=P(x, y, z), rotate=[0, 0 if side > 0 else 180, 0])
    h = W/2; rc = R-.055
    prof = [P(rimr-.005, -h*.62), P(rimr+.05, -h*.86), P(rc-.16, -h), P(rc-.06, -h*.97), P(rc, -h*.72), P(rc+.008, 0), P(rc, h*.72), P(rc-.06, h*.97), P(rc-.16, h), P(rimr+.05, h*.86), P(rimr-.005, h*.62)]
    ty = [lathe("carcass", [0, 0, 0], prof, "#26282c", rotate=[0, 0, -90]), cylx("bore", -W, W, rimr, DK2, mode="sub")]
    for s in (1, -1):
        kids = [box("lug", [0, 0, 0], P(W*.64, .115, R*.105), "#1b1d20", rotate=[0, 36*s, 0], round=.12)]
        ty.append(grp(f"lugs{s}", [grp("lug_ring", kids, repeat=rad(lugs, r5(R-.06), "x"))], at=P(s*W*.235, 0, 0), rotate=[0 if s > 0 else 180/lugs, 0, 0]))
    ty.append(grp("trim", [cylx("o", -h, h, R, "#1b1d20", round=.09), cylx("i", -W, W, rimr-.004, "#1b1d20", mode="sub")], mode="intersect"))
    ty.append(tube("side_rib", (h*.93, 0, 0), rimr+.12, rimr+.09, .03, "#26282c", axis="x"))
    rm = [tube("barrel", (0, 0, 0), rimr+.012, rimr-.045, W*.72, CREAM, axis="x"),
          tube("lip", (W*.34, 0, 0), rimr+.04, rimr-.035, .035, CREAM, axis="x", round=.4),
          tube("lip_in", (-W*.34, 0, 0), rimr+.04, rimr-.035, .035, CREAM, axis="x", round=.4),
          cylx("dish", W*.02, W*.11, rimr-.03, CREAM),
          grp("holes", [cylx("h", -W, W, rimr*.16, DK2)], mode="sub", repeat=rad(6, r5(rimr*.66), "x")),
          lathe("cone", [0, 0, 0], [P(rimr*.52, W*.10), P(rimr*.42, W*.18), P(rimr*.33, W*.2), P(rimr*.3, W*.21)], CREAM, rotate=[0, 0, -90]),
          cylx("hub", W*.18, W*.34, rimr*.23, RED, round=.15), cylx("hub_cap", W*.32, W*.39, rimr*.12, DK, round=.3),
          grp("nuts", [cylx("nut", W*.18, W*.25, rimr*.05, STL)], repeat=rad(8, r5(rimr*.4), "x")),
          cylx("axle", -W*.45, W*.05, rimr*.3, DK)]
    return L(f"Rubber_wheel_{n}", [g("tyre", ty)], .85), L(f"Steel_wheel_{n}", [g("rim", rm)], .4, .4)

@design("vehicles/props/vehicles/tractor", "c02")
def tractor():
    RR, RF, XR, XF, ZR, ZF = .84, .49, .84, .76, -.72, 1.28
    st = []
    # chassis, engine, gearbox and axles
    st += [bx("gearbox", -.27, .27, .55, 1.08, -1.12, .05, DK, round=.12),
           bx("engine", -.22, .22, .68, 1.08, 0, 1.32, DK, round=.08),
           bx("sump", -.17, .17, .5, .72, .3, 1.0, DK2, round=.2),
           grp("head_ribs", [bx("rib", -.26, .26, .74, .97, -.022, .022, DK2, round=.2)], at=[0, 0, .62], repeat=lin(1, 1, 7, 0, 0, .1)),
           cylx("alternator", .2, .34, .09, STL, y=.82, z=1.12, round=.2), rod("hose", (.19, 1.0, 1.2), (.28, .84, 1.12), .03, DK2),
           cylz("fan", 1.3, 1.38, .2, DK2, y=.85),
           cylx("rear_axle", -.75, .75, .12, DK, y=RR, z=ZR), cylx("axle_bell", -.45, .45, .2, DK, y=RR, z=ZR, round=.3),
           bx("front_beam", -.66, .66, .42, .56, 1.18, 1.38, DK, round=.2), bx("pivot", -.13, .13, .48, .72, 1.14, 1.42, DK, round=.2),
           cylx("kingpin", .55, .7, .11, DK2, y=RF, z=ZF, mirror="x", round=.2),
           rod("tie_rod", (-.6, .42, 1.05), (.6, .42, 1.05), .028, STL)]
    # bonnet: one rounded mass, top falling to the nose, side louvres, sunk grille
    hood = [bx("hood", -.4, .4, 1.02, 1.72, .12, 1.82, RED, round=.22),
            box("fall", [0, .52, .95], [2, 2, 3], RED, rotate=[4.5, 0, 0], mode="intersect"),
            box("crease", [.47, 1.47, .9], [.12, .035, 1.9], RED, rotate=[4.5, 0, 0], mode="sub", mirror="x"),
            bx("side_bay", .365, .5, 1.1, 1.36, .55, 1.45, DK, mode="sub", mirror="x", round=.1),
            bx("mouth", -.29, .29, 1.08, 1.46, 1.72, 1.9, DK2, mode="sub", round=.1),
            bx("lamp_bay", -.3, .3, 1.47, 1.585, 1.77, 1.9, DK2, mode="sub", round=.2),
            box("centre_seam", [0, 1.75, .9], [.012, .3, 1.6], RED_D, rotate=[4.5, 0, 0], mode="seam", blend=.012)]
    st.append(grp("Bonnet", hood))
    st += [grp("slats", [bx("slat", -.3, .3, -.018, .018, -.03, .03, STL, round=.3)], at=[0, 1.265, 1.72], repeat=lin(1, 6, 1, 0, .063, 0)),
           bx("grille_post", -.022, .022, 1.08, 1.46, 1.73, 1.775, RED),
           grp("louvres", [bx("louvre", -.025, .025, -.12, .12, -.022, .022, DK2, round=.3)], at=[.372, 1.23, 1.0], repeat=lin(1, 1, 9, 0, 0, .095), mirror="x"),
           bx("nose_plate", -.34, .34, .98, 1.07, 1.62, 1.82, DK, round=.3)]
    # front weights
    st += [bx("weight_bar", -.33, .33, .76, .86, 1.36, 1.86, DK, round=.2),
           grp("weights", [bx("w", -.045, .045, .56, 1.0, 1.82, 1.99, DK2, round=.25), bx("grip", -.05, .05, .9, .945, 1.9, 2.0, DK, mode="sub")], repeat=lin(6, 1, 1, .103, 0, 0))]
    # cab floor, mudguards
    st += [bx("floor", -.56, .56, .96, 1.07, -1.05, .18, DK, round=.15),
           bx("floor_grip", -.45, .45, 1.04, 1.085, -.45, .1, DK2)]
    guard = [cylx("o", .57, 1.14, RR+.2, RED, y=RR, z=ZR, round=.08), cylx("i", .3, 1.4, RR+.11, DK2, y=RR, z=ZR, mode="sub"),
             bx("above", .4, 1.3, 1.22, 2.3, -1.85, .16, RED, mode="intersect"),
             box("cut_back", [.85, 1.0, -1.85], [1, .9, .7], RED, rotate=[35, 0, 0], mode="sub"),
             cylx("lip_line", 1.1, 1.2, RR+.165, RED_D, y=RR, z=ZR, mode="seam", blend=.018)]
    st += [grp("fender", guard, mirror="x"),
           bx("fender_panel", .53, .6, 1.02, 1.82, -1.1, -.3, RED, round=.2, mirror="x")]
    fguard = [cylx("o", .62, .93, RF+.13, RED, y=RF, z=ZF, round=.15), cylx("i", .4, 1.2, RF+.07, DK2, y=RF, z=ZF, mode="sub"),
              bx("above", .4, 1.2, RF+.24, 1.3, ZF-.5, ZF+.42, RED, mode="intersect")]
    st += [grp("front_fender", fguard, mirror="x"), rod("fender_stay", (.55, .53, ZF), (.66, 1.04, ZF), .025, DK, mirror="x")]
    # cab frame and roof
    for nm, a, b in (("post_f", (.5, 1.05, .14), (.53, 2.56, .0)), ("post_r", (.57, 1.6, -1.08), (.55, 2.56, -1.04))):
        st.append(rod(nm, a, b, .038, DK2, .4, mirror="x"))
    st += [rod("rail_top_f", (-.53, 2.53, .0), (.53, 2.53, .0), .033, DK2), rod("rail_top_r", (-.55, 2.53, -1.04), (.55, 2.53, -1.04), .033, DK2),
           rod("rail_top_s", (.53, 2.53, .0), (.55, 2.53, -1.04), .033, DK2, mirror="x"),
           rod("rail_mid", (.56, 1.8, -1.08), (.515, 1.8, .06), .026, DK2, mirror="x"),
           rod("door_post", (.515, 1.07, -.45), (.545, 2.52, -.5), .026, DK2, mirror="x"),
           rod("rear_bar", (-.57, 1.85, -1.08), (.57, 1.85, -1.08), .028, DK2),
           bx("roof", -.68, .68, 2.54, 2.7, -1.25, .24, RED, round=.45),
           bx("roof_cap", -.55, .55, 2.66, 2.76, -1.12, .08, RED, round=.55),
           bx("roof_seam", -.7, .7, 2.6, 2.612, -1.27, .26, RED_D, mode="seam", blend=.012),
           bx("hatch", -.27, .27, 2.73, 2.8, -.75, -.3, RED_D, mode="seam", blend=.014),
           cyly("beacon_base", 2.7, 2.78, .06, DK2, x=-.38, z=-.95)]
    # dash, steering, levers
    st += [box("dash", [0, 1.52, .03], [.5, .34, .2], DK, rotate=[-12, 0, 0], round=.3), cyly("gauge", 1.66, 1.72, .06, CREAM, x=.13, z=.02),
           rod("column", (0, 1.5, -.02), (0, 1.86, -.24), .032, DK2),
           grp("steering", [tube("rim", (0, 0, 0), .2, .158, .035, DK2, round=.8), box("spoke", [0, 0, 0], [.34, .022, .028], DK2), box("spoke2", [0, 0, .09], [.028, .022, .17], DK2), cyl("boss", [0, .008, 0], .045, .045, STL, round=.3)],
               at=[0, 1.87, -.245], rotate=[-32, 0, 0]),
           rod("lever", (.25, 1.06, -.45), (.33, 1.52, -.38), .022, STL), ball("knob", [.33, 1.54, -.38], .075, RED),
           cyly("seat_post", 1.05, 1.38, .07, DK, z=-.68),
           cyly("filler", 1.6, 1.74, .055, DK2, z=.55)]
    # exhaust stack and air intake
    ex, ez = -.47, .3
    st += [rod("manifold", (-.18, 1.0, .5), (ex, 1.15, ez), .06, DK2),
           cyly("muffler", 1.15, 1.95, .1, DK, x=ex, z=ez, round=.3), cyly("band", 1.3, 1.36, .11, STL, x=ex, z=ez), cyly("band2", 1.76, 1.82, .11, STL, x=ex, z=ez),
           cyly("pipe", 1.9, 2.78, .058, DK2, x=ex, z=ez), rod("tip", (ex, 2.76, ez), (ex, 2.9, ez+.1), .056, DK2, .15),
           cyly("intake", 1.55, 2.02, .045, DK2, x=.3, z=.34), cyly("intake_cap", 2.0, 2.12, .085, DK, x=.3, z=.34, round=.5)]
    # steps, fuel tank, handrail
    st += [bx("tank", .3, .6, .62, .98, -.3, .28, DK, round=.3), cyly("tank_cap", .96, 1.02, .05, STL, x=.5, z=.12),
           bx("step1", .5, .84, .5, .55, -.28, .08, DK2, round=.2), bx("step2", .5, .76, .77, .82, -.28, .08, DK2, round=.2),
           rod("stringer_a", (.72, .52, -.28), (.55, 1.0, -.28), .024, DK2), rod("stringer_b", (.72, .52, .08), (.55, 1.0, .08), .024, DK2),
           rod("toolbox_mount", (-.25, .8, -.15), (-.45, .8, -.15), .04, DK), bx("toolbox", -.66, -.3, .66, .96, -.32, .1, RED, round=.15),
           bx("tool_lid", -.68, -.28, .88, .895, -.34, .12, RED_D, mode="seam", blend=.01)]
    # three point hitch and drawbar
    st += [rod("lower_arm", (.3, .68, -1.05), (.45, .55, -1.82), .045, DK2, .5, mirror="x"),
           tube("eye", (.45, .55, -1.84), .08, .04, .08, DK2, axis="x", mirror="x"),
           rod("lift_arm", (.22, 1.08, -1.05), (.36, 1.14, -1.52), .048, DK, .5, mirror="x"),
           rod("lift_rod", (.36, 1.13, -1.5), (.4, .59, -1.55), .026, STL, mirror="x"),
           rod("top_link", (0, 1.02, -1.08), (0, .93, -1.82), .032, STL), rod("turnbuckle", (0, .992, -1.34), (0, .962, -1.58), .052, DK2, .3),
           tube("top_eye", (0, .93, -1.84), .07, .032, .08, DK2, axis="x"),
           cylz("pto", -1.3, -1.1, .065, STL, y=.72), bx("drawbar", -.07, .07, .5, .58, -1.65, -1.0, DK, round=.2), cyly("hitch_pin", .46, .66, .028, STL, z=-1.58)]
    seat = [box("pan", [0, 1.42, -.66], [.46, .13, .42], DK2, round=.45), box("back", [0, 1.72, -.89], [.46, .54, .12], DK2, rotate=[-9, 0, 0], round=.45),
            box("stitch", [.12, 1.72, -.89], [.012, .7, .5], "#15171a", mode="seam", blend=.012, mirror="x"),
            box("armrest", [.28, 1.6, -.72], [.08, .07, .36], DK2, round=.5, mirror="x")]
    st.append(rod("arm_stay", (.27, 1.42, -.82), (.28, 1.6, -.82), .022, DK, mirror="x"))
    lamps = [grp("head", [bx("lens", .08, .26, 1.488, 1.57, 1.74, 1.8, "#fff6cf", round=.5)], mirror="x"),
             bx("work", .34, .5, 2.565, 2.655, .2, .27, "#fff6cf", round=.5, mirror="x"),
             bx("tail", .9, 1.06, 1.7, 1.77, -1.52, -1.44, "#e0621a", round=.5, mirror="x"),
             cyly("beacon", 2.76, 2.87, .045, "#f2901c", x=-.38, z=-.95, round=.5)]
    st.append(rod("tail_stem", (.95, 1.75, -1.3), (.97, 1.735, -1.47), .025, DK2, mirror="x"))
    wheels, parts = [], {}
    for n, (x, y, z, R, W, side, lugs, rimr) in enumerate(((XR, RR, ZR, RR, .46, 1, 18, .5), (-XR, RR, ZR, RR, .46, -1, 18, .5),
                                                         (XF, RF, ZF, RF, .28, 1, 14, .28), (-XF, RF, ZF, RF, .28, -1, 14, .28)), 1):
        wheels += farm_wheel(n, x, y, z, R, W, side, lugs, rimr)
        parts[f"wheel_{n}"] = {"layers": [f"Rubber_wheel_{n}", f"Steel_wheel_{n}"], "joint": "spin", "pivot": [x, y, z], "axis": [1, 0, 0]}
    lay = {"Steel": M("steel", "painted", hollow=True), "Leather_seat": M("leather"), "Plastic_lamps": M("plastic")}
    for n in range(1, 5):
        lay[f"Rubber_wheel_{n}"] = M("rubber"); lay[f"Steel_wheel_{n}"] = M("steel", "painted")
    about = ("Red farm tractor. Mass: gearbox, engine and axles; a rounded bonnet falling to the nose with sunk grille, louvred side bays and crease. "
             "Cab of posts, rails and roof with seat, steering wheel and levers; rear mudguards concentric with the lugged wheels; exhaust, steps, front weights, three point hitch.")
    return about, tags("tractor", ["farm tractor"], "ground", lay, setting=["farm"], parts=parts), [L("Steel", st, .35, .4), L("Leather_seat", seat, .65), L("Plastic_lamps", lamps, .3)] + wheels

# ====================================================================== BULLDOZER
YEL, YEL_D, TRK, TRK_D, GRY, GRY_L = "#efae14", "#b07c0a", "#3a3c40", "#26282b", "#6c737b", "#b9c0c7"
def loop(zr, yr, rr, zf, yf, rf, pitch):
    """Points and tangent angles along the belt round two wheels (side view z, y), flat bottom."""
    dz, dy = zf-zr, yf-yr; d = math.hypot(dz, dy); base = math.atan2(dy, dz); off = math.asin((rr-rf)/d)
    top = base + math.pi/2 - off      # normal of the top run
    bot = base - math.pi/2 + off
    seg = []
    def line(p, q): seg.append(("l", p, q, math.dist(p, q)))
    def arc(c, r, a0, a1): seg.append(("a", c, r, a0, a1, r*abs(a1-a0)))
    pt = lambda c, r, a: (c[0]+r*math.cos(a), c[1]+r*math.sin(a))
    cr, cf = (zr, yr), (zf, yf)
    line(pt(cr, rr, top), pt(cf, rf, top)); arc(cf, rf, top, bot); line(pt(cf, rf, bot), pt(cr, rr, bot)); arc(cr, rr, bot+2*math.pi, top)
    total = sum(s[-1] for s in seg); n = round(total/pitch); out = []
    for i in range(n):
        u = total*i/n
        for s in seg:
            if u <= s[-1]:
                f = u/s[-1]
                if s[0] == "l":
                    z = s[1][0]+(s[2][0]-s[1][0])*f; y = s[1][1]+(s[2][1]-s[1][1])*f; tz, ty = s[2][0]-s[1][0], s[2][1]-s[1][1]
                else:
                    a = s[3]+(s[4]-s[3])*f; z, y = pt(s[1], s[2], a); tz, ty = math.sin(a), -math.cos(a)
                l = math.hypot(tz, ty); out.append((z, y, tz/l, ty/l)); break
            u -= s[-1]
    return out, total/n

@design("vehicles/props/vehicles/bulldozer", "c02")
def bulldozer():
    X, TW = .95, .48
    zr, yr, rr, zf, yf, rf = -1.3, .56, .47, .92, .5, .41
    pts, pit = loop(zr, yr, rr, zf, yf, rf, .165)
    tr = []
    for i, (z, y, tz, ty) in enumerate(pts):
        nz, ny = -ty, tz                                    # outward normal
        a = math.degrees(math.atan2(-ty, tz))               # rotate about x
        tr.append(grp(f"plate{i}", [box("shoe", [0, 0, 0], P(TW, .065, pit*.9), TRK, round=.12),
                                    box("grouser", [0, .05, -.02], P(TW*.98, .045, pit*.28), TRK_D, round=.15),
                                    box("link", [.085, -.055, 0], P(.05, .06, pit*1.08), TRK_D, round=.3),
                                    box("link_in", [-.085, -.055, 0], P(.05, .06, pit*1.08), TRK_D, round=.3)],
                      at=P(0, y+ny*.035, z+nz*.035), rotate=[r5(a), 0, 0]))
    tracks = [grp("track", tr, at=[X, 0, 0], mirror="x")]
    def wheel(n, z, y, r, w, spokes=0):
        k = [cylx("o", -w/2, w/2, r, GRY, y=y, z=z, round=.06),
             cylx("face", w/2-.03, w/2+.1, r*.72, DK, y=y, z=z, mode="sub"),
             cylx("hub", -w/2, w/2+.025, r*.34, GRY, y=y, z=z, round=.2), cylx("cap", w/2, w/2+.06, r*.17, DK, y=y, z=z, round=.3)]
        if spokes: k.append(grp("holes", [cylx("h", -.5, .5, r*.13, DK)], at=P(0, y, z), mode="sub", repeat=rad(spokes, r5(r*.53), "x")))
        return grp(n, k)
    side = [wheel("sprocket", zr, yr, rr-.085, .24, 6), wheel("idler", zf, yf, rf-.075, .24, 5),
            grp("teeth", [box("tooth", [0, 0, 0], [.11, .08, .07], GRY, round=.3)], at=P(0, yr, zr), repeat=rad(15, r5(rr-.06), "x")),
            wheel("roller_a", -.62, .25, .135, .26), wheel("roller_b", -.18, .25, .135, .26), wheel("roller_c", .29, .25, .135, .26),
            wheel("carrier_a", -.65, .84, .095, .2), wheel("carrier_b", .2, .82, .095, .2),
            bx("frame", -.11, .11, .24, .46, -1.0, .95, DK, round=.2), bx("frame_line", -.13, .13, .35, .365, -1.02, .97, TRK_D, mode="seam", blend=.012),
            bx("post_a", -.06, .06, .4, .82, -.71, -.59, DK), bx("post_b", -.06, .06, .4, .8, .14, .26, DK),
            cylx("cross", -.6, -.05, .11, DK, y=.55, z=-.55), cylx("cross2", -.6, -.05, .11, DK, y=.55, z=.45)]
    rollers = [grp("running", side, at=[X, 0, 0], mirror="x")]
    st = [bx("belly", -.55, .55, .4, .95, -1.55, 1.2, DK, round=.12),
          bx("final_drive", -.75, .75, .42, .78, -1.45, -1.12, DK, round=.3)]
    hood = [bx("hood", -.52, .52, .9, 1.78, -.02, 1.38, YEL, round=.12),
            box("fall", [0, .72, .7], [2, 2, 3], YEL, rotate=[3.5, 0, 0], mode="intersect"),
            bx("mouth", -.4, .4, 1.02, 1.6, 1.3, 1.5, DK, mode="sub", round=.08),
            bx("door_seam", .46, .6, 1.02, 1.56, .12, .66, YEL_D, mode="seam", blend=.015, mirror="x", round=.1),
            bx("bay", .475, .6, 1.08, 1.5, .76, 1.26, DK, mode="sub", mirror="x", round=.08),
            bx("lid_line", -.6, .6, 1.62, 1.632, -.1, 1.45, YEL_D, mode="seam", blend=.012)]
    st.append(grp("Hood", hood))
    st += [grp("slats", [bx("slat", -.41, .41, -.022, .022, -.03, .03, GRY, round=.3)], at=[0, 1.31, 1.31], repeat=lin(1, 7, 1, 0, .082, 0)),
           bx("grille_post", -.028, .028, 1.02, 1.6, 1.31, 1.37, YEL),
           grp("vents", [box("v", [0, 0, 0], [.04, .46, .035], GRY, round=.3, rotate=[18, 0, 0])], at=[.475, 1.29, 1.01], repeat=lin(1, 1, 6, 0, 0, .085), mirror="x"),
           bx("latch", .5, .545, 1.28, 1.33, .18, .26, DK, round=.3, mirror="x"),
           cyly("exhaust_base", 1.7, 1.95, .11, DK, x=.22, z=.65, round=.2), cyly("exhaust", 1.9, 2.55, .06, DK2, x=.22, z=.65),
           rod("exhaust_tip", (.22, 2.53, .65), (.22, 2.66, .57), .058, DK2, .15),
           cyly("aircleaner", 1.7, 1.86, .09, DK, x=-.25, z=.45, round=.3), cyly("aircap", 1.84, 1.94, .12, DK2, x=-.25, z=.45, round=.5),
           bx("rad_cap", -.07, .07, 1.7, 1.78, 1.12, 1.22, DK, round=.4)]
    # deck, fenders, tank, rails
    st += [bx("deck", -1.22, 1.22, 1.12, 1.22, -1.5, -.05, YEL, round=.25),
           bx("deck_under", -.6, .6, .85, 1.14, -1.5, -.05, YEL, round=.08),
           bx("fender_lip", .66, 1.24, 1.04, 1.14, -1.52, -1.4, YEL, round=.3, mirror="x"),
           bx("tank", .76, 1.16, 1.2, 1.52, -1.4, -.55, YEL, round=.2), bx("tank_line", .74, 1.18, 1.43, 1.442, -1.42, -.53, YEL_D, mode="seam", blend=.012),
           cyly("tank_cap", 1.5, 1.57, .06, DK, x=.98, z=-.7),
           bx("toolbox", -1.16, -.76, 1.2, 1.46, -1.4, -.75, YEL, round=.18), bx("box_lid", -1.18, -.74, 1.36, 1.372, -1.42, -.73, YEL_D, mode="seam", blend=.012),
           chain("rail", [(1.12, 1.2, -.45), (1.12, 1.62, -.4), (1.12, 1.62, -.12), (1.12, 1.2, -.08)], .025, DK2, mirror="x")]
    # cab
    z0, z1, W = -1.36, -.08, .58
    st += [bx("cab_base", -.63, .63, 1.2, 1.66, z0-.03, z1+.02, YEL, round=.08),
           bx("door", .6, .7, 1.26, 1.62, -.98, -.48, YEL_D, mode="seam", blend=.014, mirror="x"),
           rod("post_f", (.56, 1.62, z1-.01), (.54, 2.72, z1-.14), .042, YEL, .4, mirror="x"),
           rod("post_r", (.56, 1.62, z0+.02), (.54, 2.72, z0+.08), .042, YEL, .4, mirror="x"),
           rod("post_m", (.575, 1.62, -.76), (.555, 2.72, -.76), .03, YEL, .4, mirror="x"),
           bx("sill_f", -.6, .6, 1.62, 1.72, z1-.08, z1+.03, YEL, round=.3), bx("sill_r", -.6, .6, 1.62, 1.72, z0-.02, z0+.09, YEL, round=.3),
           bx("sill_s", .52, .62, 1.62, 1.72, z0, z1, YEL, round=.3, mirror="x"),
           bx("roof", -.7, .7, 2.68, 2.86, z0-.06, z1-.02, YEL, round=.3), bx("roof_cap", -.56, .56, 2.82, 2.93, z0+.08, z1-.18, YEL, round=.5),
           bx("roof_line", -.75, .75, 2.73, 2.743, z0-.1, z1+.05, YEL_D, mode="seam", blend=.012),
           bx("lamp_house", .36, .54, 2.69, 2.8, z1-.06, z1+.03, DK, round=.3, mirror="x"),
           bx("lamp", .39, .51, 2.715, 2.775, z1+.0, z1+.045, "#fff6cf", round=.4, mirror="x"),
           bx("seat", -.22, .22, 1.66, 1.76, -1.05, -.68, DK2, round=.4), box("seat_back", [0, 1.98, -1.1], [.44, .5, .11], DK2, rotate=[-7, 0, 0], round=.4),
           bx("console", -.3, .3, 1.66, 1.92, -.34, -.14, DK, round=.3),
           rod("lever", (.16, 1.9, -.28), (.19, 2.08, -.36), .022, GRY_L, mirror="x"), ball("lever_knob", [.19, 2.09, -.365], .07, DK2, mirror="x"),
           bx("step", 1.17, 1.3, .9, .96, -.45, -.1, DK2, round=.2, mirror="x")]
    glass = [box("front", [0, 2.19, z1-.09], [1.08, 1.02, .035], "#3d627c", rotate=[-7, 0, 0]),
             box("rear", [0, 2.19, z0+.06], [1.08, 1.02, .035], "#3d627c", rotate=[3, 0, 0]),
             bx("side", .535, .57, 1.7, 2.7, z0+.08, z1-.14, "#3d627c", mirror="x")]
    # ripper at the back
    st += [bx("rip_mount", -.5, .5, .72, 1.02, -1.74, -1.45, DK, round=.2),
           bx("rip_beam", -.95, .95, .62, .84, -2.12, -1.9, YEL, round=.2),
           rod("rip_arm", (.35, .82, -1.68), (.35, .76, -1.98), .065, YEL, .4, mirror="x"),
           rod("rip_top", (.2, 1.12, -1.52), (.2, .84, -1.98), .045, GRY_L, mirror="x"), rod("rip_sleeve", (.2, 1.12, -1.52), (.2, .98, -1.75), .065, DK, .3, mirror="x")]
    for i, x in enumerate((-.66, 0, .66)):
        st.append(chain(f"shank{i}", [(x, .8, -2.1), (x, .42, -2.17), (x, .19, -2.1), (x, .06, -1.95)], .06, GRY))
    # push arms and rams
    st += [rod("push_arm", (1.3, .52, -.25), (1.3, .46, 1.73), .085, YEL, .3, mirror="x"),
           cylx("trunnion", 1.0, 1.33, .11, DK, y=.52, z=-.22, mirror="x"),
           rod("brace", (1.3, .5, 1.2), (.62, .62, 1.76), .045, DK, mirror="x"),
           cylx("ram_boss", .46, .66, .1, DK, y=1.62, z=.72, mirror="x"),
           rod("ram_tube", (.62, 1.62, .72), (.72, 1.27, 1.3), .07, YEL, .2, mirror="x"),
           rod("ram_rod", (.72, 1.27, 1.3), (.82, .92, 1.8), .04, GRY_L, mirror="x"),
           ball("ram_eye", [.82, .92, 1.8], .13, DK, mirror="x"), ball("ram_eye2", [.62, 1.62, .72], .15, DK, mirror="x")]
    # blade: a curved mouldboard with end wings, cutting edge and back ribs
    R, yc, zc = 1.0, .66, 2.72
    def shell(n, x0, x1, ro, ri, c): return grp(n, [cylx("o", x0, x1, ro, c, y=yc, z=zc), cylx("i", x0-.3, x1+.3, ri, c, y=yc, z=zc, mode="sub"),
                                                    bx("clip", x0-.2, x1+.2, .05, 1.3, zc-1.3, zc-.62, c, mode="intersect")])
    blade = [shell("board", -1.53, 1.53, R, R-.07, YEL),
             grp("wing", [cylx("o", 1.49, 1.59, R+.01, YEL, y=yc, z=zc), bx("clip", 1.4, 1.7, .03, 1.33, zc-1.3, zc-.54, YEL, mode="intersect")], mirror="x"),
             bx("top_roll", -1.5, 1.5, 1.245, 1.31, 1.92, 2.02, YEL, round=.6),
             grp("ribs", [shell("rib", -.035, .035, R+.07, R-.03, YEL)], repeat=lin(4, 1, 1, .84, 0, 0)),
             bx("back_beam", -1.35, 1.35, .36, .6, 1.66, 1.82, YEL, round=.2),
             box("edge", [0, .11, zc-.83], [3.1, .2, .06], GRY_L, rotate=[-30, 0, 0], round=.15),
             grp("bolts", [ball("bolt", [0, 0, 0], .055, DK)], at=[0, .14, zc-.772], repeat=lin(11, 1, 1, .28, 0, 0))]
    lay = {"Rubber_tracks": M("rubber"), "Steel_rollers": M("steel"), "Steel": M("steel", "painted", hollow=True), "Clear_glass": M("clear_glass"), "Steel_blade": M("steel", "painted")}
    about = ("Crawler bulldozer: tracks of single linked shoes with grousers running round a toothed sprocket, idler, rollers and carriers on a track frame; "
             "louvred engine cover, glazed cab with frames, curved blade with wings, ribs and bolted cutting edge on push arms and hydraulic rams, three shank ripper.")
    return about, tags("bulldozer", ["dozer", "digger"], "ground", lay, setting=["street"]), [L("Rubber_tracks", tracks, .8), L("Steel_rollers", rollers, .4, .5), L("Steel", st, .4, .35), L("Clear_glass", glass, .08, .1), L("Steel_blade", blade, .4, .4)]

# ====================================================================== CASTLE
STONE, STONE_D, STONE_L, PAVE, SLATE, SLATE_D, WOODG, IRON, HOLE = "#b7ae9b", "#8b8373", "#cfc7b4", "#948d7f", "#48596e", "#333f50", "#70482a", "#3c4046", "#2b2925"
def courses(n, make, y0, y1, step):
    k = int((y1-y0)/step)
    return grp(n, [make(y0+step*(i+1)) for i in range(k) if y0+step*(i+1) < y1-.2], mode="seam", blend=.07)
def tower(n, x, z, R, H, roof, face, win=True):
    """Round tower: battered foot, coursed shaft, corbelled crown with crenels or a slate cone."""
    st = [lathe("foot", [0, 0, 0], [[R+.45, 0], [R+.4, .25], [R+.08, 1.1], [R+.0, 1.5]], STONE_D),
          cyly("shaft", 1.3, H, R, STONE),
          courses("beds", lambda y: tube("bed", (0, y, 0), R+.2, R, .07, STONE_D), 1.3, H-.7, .62),
          cyly("string", H*.55, H*.55+.22, R+.1, STONE_L),
          lathe("corbel_ring", [0, H-.55, 0], [[R, 0], [R+.12, .2], [R+.38, .55]], STONE_L),
          grp("corbels", [box("c", [0, 0, 0], [.28, .55, .34], STONE_D, round=.15)], at=P(0, H-.45, 0), repeat=rad(16, r5(R+.14), "y")),
          cyly("crown", H, H+.55, R+.38, STONE), cyly("crown_band", H+.02, H+.14, R+.45, STONE_L)]
    if not roof:
        st += [tube("parapet", (0, H+.95, 0), R+.38, R+.02, .85, STONE), tube("cope", (0, H+1.4, 0), R+.45, R-.02, .14, STONE_L),
               grp("crenels", [box("gap", [0, 0, 0], [.62, .75, .8], STONE_D)], at=P(0, H+1.38, 0), mode="sub", repeat=rad(10, r5(R+.25), "y"))]
    else:
        st += [tube("eave_wall", (0, H+.8, 0), R+.2, R-.15, .55, STONE)]
    if win:
        for i, (a, y) in enumerate(((face, H*.34), (face+55, H*.68), (face-55, H*.78), (face+180, H*.5))):
            st.append(grp(f"slit{i}", [box("cut", [0, 0, R], [.2, 1.0, .9], HOLE, mode="add")], at=P(0, y, 0), rotate=[0, a, 0], mode="sub"))
            st.append(grp(f"sill{i}", [box("s", [0, -.6, R+.02], [.55, .16, .24], STONE_L), box("lintel", [0, .6, R+.02], [.55, .18, .24], STONE_L)], at=P(0, y, 0), rotate=[0, a, 0]))
    slate = []
    if roof:
        y = H+1.0; rb = R+.62; hh = R*1.9
        slate = [lathe("cone", [0, y, 0], [[rb, 0], [rb*.78, hh*.18], [rb*.5, hh*.46], [rb*.22, hh*.78], [0, hh]], SLATE),
                 grp("rows", [tube(f"r{i}", (0, y+hh*f, 0), 5, rb*g-.07, .07, SLATE_D) for i, (f, g) in enumerate(((.1, .87), (.22, .71), (.34, .6), (.46, .49), (.58, .385), (.7, .28)))], mode="sub"),
                 cyly("knob_neck", y+hh-.3, y+hh+.35, .09, SLATE_D), ball("knob", [0, y+hh+.4, 0], .32, SLATE_D)]
    return grp(n, st, at=P(x, 0, z)), grp(n+"_roof", slate, at=P(x, 0, z)) if slate else None

@design("everyday/architecture/buildings/castle", "c02")
def castle():
    A = 7.3                     # tower centres
    stone, slate, glass = [], [], []
    stone += [bx("yard", -A, A, 0, .22, -A, A, PAVE),
              grp("paving", [bx("x", -A, A, .15, .4, -.035, .035, STONE_D, mode="add")], mode="sub", repeat=lin(1, 1, 9, 0, 0, 1.45))]
    # curtain walls: local frame with the outer face to +z
    def wall(n, rot, gate=False):
        L2 = A-1.0; H = 5.4
        k = [bx("foot", -L2, L2, 0, .8, A-.62, A+.72, STONE_D), box("foot_slope", [0, .8, A+.72], [2*L2+.1, .5, .5], STONE_D, rotate=[45, 0, 0], mode="sub"),
             bx("body", -L2, L2, .6, H, A-.55, A+.55, STONE),
             courses("beds", lambda y: grp("bed", [bx("a", -L2-1, L2+1, y-.035, y+.035, A+.47, A+.8, STONE_D), bx("b", -L2-1, L2+1, y-.035, y+.035, A-.8, A-.47, STONE_D)]), .8, H-.2, .62),
             bx("walk", -L2, L2, H, H+.18, A-.8, A+.62, STONE_L),
             grp("corbels", [bx("c", -.14, .14, H-.42, H, A+.45, A+.8, STONE_D)], repeat=lin(int(2*L2/.75), 1, 1, .75, 0, 0)),
             bx("parapet", -L2, L2, H+.1, H+1.05, A+.38, A+.82, STONE),
             bx("cope", -L2, L2, H+1.0, H+1.12, A+.34, A+.86, STONE_L),
             grp("crenels", [bx("gap", -.33, .33, H+.62, H+1.5, A, A+1.2, STONE_D, mode="add")], mode="sub", repeat=lin(int(2*L2/1.3), 1, 1, 1.3, 0, 0)),
             bx("rail", -L2, L2, H+.1, H+.55, A-.8, A-.62, STONE)]
        if not gate:
            k.append(grp("slit", [bx("cut", -.1, .1, 2.6, 3.7, A+.05, A+.9, HOLE, mode="add")], mode="sub", repeat=lin(3, 1, 1, 3.2, 0, 0)))
            k.append(grp("sills", [bx("s", -.3, .3, 2.45, 2.6, A+.45, A+.64, STONE_L), bx("h", -.3, .3, 3.7, 3.88, A+.45, A+.64, STONE_L)], repeat=lin(3, 1, 1, 3.2, 0, 0)))
        return grp(n, k, rotate=[0, rot, 0])
    stone += [wall("wall_back", 180), wall("wall_right", 90), wall("wall_left", -90), wall("wall_front", 0, gate=True)]
    # gatehouse
    GZ, GW, GH = A+.7, 2.9, 7.4
    def arch(n, w, hs, z0, z1, c, **k): return grp(n, [bx("jambs", -w, w, -.2, hs, z0, z1, c, mode="add"), cylz("head", z0, z1, w, c, y=hs)], **k)
    gate = [bx("block", -GW, GW, 0, GH, A-1.0, GZ+.35, STONE),
            courses("beds", lambda y: grp("bed", [bx("o", -GW-.3, GW+.3, y-.035, y+.035, A-1.3, GZ+.65, STONE_D), bx("i", -GW+.08, GW-.08, y-.5, y+.5, A-.92, GZ+.27, STONE_D, mode="sub")]), .2, GH-.4, .62),
            arch("passage", 1.5, 2.7, A-2.0, GZ+1.0, HOLE, mode="sub"),
            arch("recess", 1.85, 2.7, GZ+.08, GZ+1.0, STONE_D, mode="sub"),
            grp("voussoirs", [tube("ring", (0, 2.7, GZ+.3), 2.3, 1.85, .3, STONE_L, axis="z"), bx("upper", -3, 3, 2.7, 6, GZ, GZ+1, STONE_L, mode="intersect"),
                              grp("joints", [box("j", [0, 0, 0], [.6, .06, .8], STONE_D, mode="add")], at=[0, 2.7, GZ+.45], mode="sub", repeat=rad(16, 2.08, "z"))]),
            bx("key", -.24, .24, 4.5, 5.12, GZ+.2, GZ+.52, STONE_L, round=.12),
            bx("imposts", 1.8, 2.36, 2.5, 2.72, GZ+.2, GZ+.5, STONE_L, mirror="x"),
            bx("quoin_long", GW-.72, GW+.1, .25, .8, GZ-.08, GZ+.44, STONE_L, repeat=lin(1, 5, 1, 0, 1.24, 0), mirror="x", round=.08),
            bx("quoin_short", GW-.44, GW+.09, .87, 1.42, GZ-.32, GZ+.43, STONE_L, repeat=lin(1, 5, 1, 0, 1.24, 0), mirror="x", round=.08),
            bx("string", -GW-.12, GW+.12, 5.55, 5.75, A-1.1, GZ+.47, STONE_L),
            grp("corbels", [bx("c", -.16, .16, GH-.55, GH, GZ+.2, GZ+.66, STONE_D)], repeat=lin(8, 1, 1, .72, 0, 0)),
            bx("top", -GW-.25, GW+.25, GH, GH+.3, A-1.25, GZ+.66, STONE_L),
            grp("parapet", [bx("o", -GW-.2, GW+.2, GH+.2, GH+1.2, A-1.2, GZ+.62, STONE), bx("i", -GW+.2, GW-.2, GH, GH+2, A-.8, GZ+.2, STONE, mode="sub")]),
            grp("crenels_f", [bx("gap", -.33, .33, GH+.75, GH+1.6, A-2.2, GZ+1.2, STONE_D, mode="add")], mode="sub", repeat=lin(4, 1, 1, 1.45, 0, 0)),
            grp("crenels_s", [bx("gap", -GW-1, GW+1, GH+.75, GH+1.6, -.3, .3, STONE_D, mode="add")], at=[0, 0, A-.3+.02], mode="sub", repeat=lin(1, 1, 2, 0, 0, 1.0)),
            bx("slit", .55, .77, 6.0, 7.0, GZ-.1, GZ+.7, HOLE, mode="sub", mirror="x"),
            bx("step", -2.1, 2.1, 0, .12, GZ+.3, GZ+1.7, STONE_D), bx("step2", -1.7, 1.7, 0, .22, GZ+.2, GZ+1.0, STONE_L)]
    stone.append(grp("Gatehouse", gate))
    # keep
    kx, kz, K, KH = 0, -2.1, 3.0, 11.6
    keep = [bx("plinth", -K-.3, K+.3, 0, 1.0, -K-.3, K+.3, STONE_D), box("bev", [0, 1.0, K+.3], [2*K+.8, .5, .5], STONE_D, rotate=[45, 0, 0], mode="sub"),
            bx("block", -K, K, .8, KH, -K, K, STONE),
            courses("beds", lambda y: grp("bed", [bx("o", -K-.3, K+.3, y-.035, y+.035, -K-.3, K+.3, STONE_D), bx("i", -K+.08, K-.08, y-.5, y+.5, -K+.08, K-.08, STONE_D, mode="sub")]), 1.0, KH-.3, .62),
            bx("string", -K-.12, K+.12, 7.3, 7.5, -K-.12, K+.12, STONE_L)]
    for j in range(8):
        keep.append(grp(f"quoin{j}", [bx("a", K-.75, K+.1, 1.15+1.24*j, 1.68+1.24*j, K-.42, K+.1, STONE_L, round=.08), bx("b", K-.42, K+.1, 1.77+1.24*j, 2.3+1.24*j, K-.75, K+.1, STONE_L, round=.08)], mirror="xz"))
    keep += [grp("corbels_x", [bx("c", -.16, .16, KH-.55, KH, K-.1, K+.42, STONE_D, mirror="z")], repeat=lin(8, 1, 1, .78, 0, 0)),
             grp("corbels_z", [bx("c", K-.1, K+.42, KH-.55, KH, -.16, .16, STONE_D, mirror="x")], repeat=lin(1, 1, 8, 0, 0, .78)),
             bx("top", -K-.45, K+.45, KH, KH+.3, -K-.45, K+.45, STONE_L),
             grp("parapet", [bx("o", -K-.42, K+.42, KH+.2, KH+1.2, -K-.42, K+.42, STONE), bx("i", -K, K, KH, KH+2, -K, K, STONE, mode="sub")]),
             grp("crenels_x", [bx("gap", -.35, .35, KH+.75, KH+1.6, -K-1, K+1, STONE_D, mode="add")], mode="sub", repeat=lin(4, 1, 1, 1.55, 0, 0)),
             grp("crenels_z", [bx("gap", -K-1, K+1, KH+.75, KH+1.6, -.35, .35, STONE_D, mode="add")], mode="sub", repeat=lin(1, 1, 4, 0, 0, 1.55))]
    # keep windows: arched, set back, with stone surrounds
    for i, (rot, x, y) in enumerate(((0, -1.35, 9.0), (0, 1.35, 9.0), (90, 0, 9.0), (-90, 0, 9.0), (180, -1.35, 9.0), (180, 1.35, 9.0), (90, 0, 5.0), (-90, 0, 5.0))):
        keep.append(grp(f"win_cut{i}", [bx("r", -.34, .34, -.6, .4, K-.3, K+.5, HOLE, mode="add"), cylz("t", K-.3, K+.5, .34, HOLE, y=.4)], at=P(x, y, 0) if rot == 0 else P(0, y, 0) if rot in (90, -90) else P(-x, y, 0), rotate=[0, rot, 0], mode="sub"))
        w = [grp("frame", [bx("o", -.52, .52, -.62, .4, K-.02, K+.12, STONE_L), cylz("oh", K-.02, K+.12, .52, STONE_L, y=.4),
                           bx("ir", -.34, .34, -.6, .4, K-.5, K+.5, HOLE, mode="sub"), cylz("it", K-.5, K+.5, .34, HOLE, y=.4, mode="sub")]),
             bx("sill", -.6, .6, -.78, -.6, K-.02, K+.24, STONE_L), bx("mullion", -.045, .045, -.62, .76, K-.27, K-.17, STONE_L)]
        at = P(x, y, 0) if rot == 0 else P(0, y, 0) if rot in (90, -90) else P(-x, y, 0)
        keep.append(grp(f"win{i}", w, at=at, rotate=[0, rot, 0]))
        glass.append(grp(f"pane{i}", [bx("p", -.38, .38, -.64, .72, K-.3, K-.22, "#35546e")], at=P(at[0], at[1], at[2]-0), rotate=[0, rot, 0]))
    keep += [grp("door", [bx("r", -.7, .7, .2, 2.2, K-.35, K+.5, HOLE, mode="add"), cylz("t", K-.35, K+.5, .7, HOLE, y=2.2)], mode="sub")]
    stone.append(grp("Keep", keep, at=P(kx, 0, kz)))
    glass = [grp("keep_glass", glass, at=P(kx, 0, kz))]
    # stair turret on the keep and the flag
    stone += [cyly("turret", KH, KH+2.5, .95, STONE, x=-2.2, z=kz-2.2), tube("turret_cope", (-2.2, KH+2.45, kz-2.2), 1.1, .7, .25, STONE_L),
              grp("turret_gaps", [box("g", [0, 0, 0], [.34, .42, .6], STONE_D, mode="add")], at=P(-2.2, KH+2.5, kz-2.2), mode="sub", repeat=rad(7, .95, "y"))]
    pole = [cyly("pole", KH+.2, KH+5.2, .11, "#6a4a30", x=.4, z=kz), ball("finial", [.4, KH+5.3, kz], .3, "#6a4a30")]
    stone.append(cyly("pole_foot", KH+.2, KH+.65, .32, STONE_D, x=.4, z=kz))
    flag = [grp("flag", [bx(f"f{i}", .45+.48*i, .45+.48*(i+1)+.06, KH+3.9-.06*i, KH+5.05-.1*i, kz+.14*sn(70*i)-.06, kz+.14*sn(70*i)+.06, "#c8322c", round=.2) for i in range(4)])]
    # four towers of different heights
    for n, x, z, R, H, roof, face in (("tower_fl", -A, A, 1.75, 7.9, False, -35), ("tower_fr", A, A, 1.75, 9.0, True, 35), ("tower_bl", -A, -A, 1.9, 10.6, True, -145), ("tower_br", A, -A, 1.75, 8.6, False, 145)):
        t, s = tower(n, x, z, R, H, roof, face)
        stone.append(t)
        if s: slate.append(s)
    # well and a lean-to in the yard
    stone += [tube("well", (3.6, .6, 2.6), .85, .55, .9, STONE_D), tube("well_cope", (3.6, 1.05, 2.6), .95, .5, .16, STONE_L),
              bx("shed", -A+.5, -A+2.3, .2, 2.5, .6, 4.2, STONE), bx("shed_door", -A+2.0, -A+2.6, .2, 1.9, 1.9, 2.9, HOLE, mode="sub")]
    slate.append(box("shed_roof", [-A+1.45, 2.85, 2.4], [2.55, .22, 4.0], SLATE, rotate=[0, 0, -20]))
    slate.append(grp("shed_rows", [box("g", [0, 0, 0], [.07, .1, 4.2], SLATE_D, mode="add")], at=[-A+1.45, 2.98, 2.4], rotate=[0, 0, -20], mode="sub", repeat=lin(4, 1, 1, .52, 0, 0)))
    # the gate: one arched leaf of boards with iron straps, hinged at its left edge
    gz = A+.45
    def leaf(n, w, hs, c, **k): return grp(n, [bx("r", -w, w, .22, hs, gz-.13, gz+.13, c), cylz("t", gz-.13, gz+.13, w, c, y=hs)], **k)
    wood = [leaf("boards", 1.56, 2.7, WOODG),
            bx("joint", -.035, .035, 0, 4.6, gz+.06, gz+.4, "#3f2714", mode="sub", repeat=lin(5, 1, 1, .52, 0, 0))]
    iron = [grp("straps", [bx("s", -1.5, 1.25, -.1, .1, gz+.1, gz+.2, IRON)], at=[0, 1.85, 0], repeat=lin(1, 3, 1, 0, 1.15, 0)),
            grp("studs", [ball("s", [0, 0, gz+.2], .13, "#22252a")], at=[-.12, 1.85, 0], repeat=lin(5, 3, 1, .55, 1.15, 0)),
            tube("handle", (.95, 1.9, gz+.24), .24, .15, .08, "#22252a", axis="z"), ball("boss", [.95, 2.12, gz+.2], .18, IRON),
            cyly("hinge_pin", .4, 3.3, .09, IRON, x=-1.54, z=gz)]
    lay = {"Stone": M("stone", hollow=True), "Slate_roofs": M("slate"), "Wood_gate": M("wood"), "Iron_gate": M("iron"), "Wood_flagpole": M("lumber"), "Cloth_flag": M("cloth"), "Clear_glass_windows": M("clear_glass")}
    parts = {"gate": {"layers": ["Wood_gate", "Iron_gate"], "joint": "hinge", "pivot": [-1.54, 0, r5(gz)], "axis": [0, 1, 0]}}
    about = ("Small whole castle: paved yard, coursed curtain walls with corbelled walkway and battlements, four round towers of different heights (two crenellated, two with slate cones), "
             "gatehouse with voussoir arch, quoins and a hinged boarded gate, tall square keep with arched mullion windows, stair turret and flag, well and lean-to.")
    return about, tags("castle", ["fort", "fortress", "palace"], "ground", lay, setting=["castle"], parts=parts), [
        L("Stone", stone), L("Slate_roofs", slate, .7), L("Wood_gate", wood, .6), L("Iron_gate", iron, .5, .5), L("Wood_flagpole", pole, .7), L("Cloth_flag", flag, .8), L("Clear_glass_windows", glass, .08, .1)]

# ====================================================================== TRUMPET  (authored in centimetres)
BR, BR_D, BR_L, PEARL = "#e0ad3c", "#a97d22", "#f4cf6a", "#f4efe2"
def bend(n, cx, cy, r, a0, a1, z0, z1, rt, c=BR, m=11):
    pts = []
    for i in range(m):
        f = i/(m-1); a = a0+(a1-a0)*f
        pts.append((cx+r*cs(a), cy+r*sn(a), z0+(z1-z0)*(3*f*f-2*f*f*f)))
    return spl(n, pts, rt, c)
def pipe(n, a, b, r, c=BR, **k): return rod(n, a, b, r, c, 1, **k)

@design("everyday/props/instruments/trumpet", "c02")
def trumpet():
    T = .62
    k = []
    # leadpipe (front), main tuning slide, return to the third valve
    k += [pipe("leadpipe", (-20, 3.2, 1.7), (9, 3.2, 1.7), T), bend("tuning_bow", 9, .7, 2.5, 90, -90, 1.7, 1.7, T),
          pipe("return", (9, -1.8, 1.7), (6, -1.8, 1.7), T), spl("into_v3", [(6.2, -1.8, 1.7), (5.2, -1.8, 1.5), (4.3, -1.8, .7), (3.6, -1.8, 0)], T, BR)]
    for x in (5.6, 8.6):
        k += [tube("ferrule_t", (x, 3.2, 1.7), T+.22, T*.4, .7, BR_L, axis="x"), tube("ferrule_b", (x, -1.8, 1.7), T+.22, T*.4, .7, BR_L, axis="x")]
    k += [pipe("tuning_brace", (7.4, 3.2, 1.7), (7.4, -1.8, 1.7), .28, BR_D)]
    # valve block
    for i, x in enumerate((-3.6, 0, 3.6)):
        k += [cyly(f"casing{i}", -5.6, 5.6, 1.28, BR, x=x), cyly(f"top_cap{i}", 5.4, 6.4, 1.5, BR_L, x=x, round=.2), cyly(f"top_ring{i}", 6.3, 6.8, 1.2, BR_D, x=x, round=.2),
              cyly(f"low_ring{i}", -5.2, -4.6, 1.45, BR_L, x=x, round=.3), cyly(f"bot_cap{i}", -6.6, -5.4, 1.48, BR_L, x=x, round=.25), cyly(f"bot_nub{i}", -7.1, -6.5, .75, BR_D, x=x, round=.4),
              cyly(f"stem{i}", 6.6, 9.0, .42, "#d9dde2", x=x), cyly(f"button{i}", 8.8, 9.7, 1.15, BR_L, x=x, round=.3), cyly(f"pearl{i}", 9.55, 9.95, .8, PEARL, x=x, round=.35)]
    k += [pipe("port12", (-3.6, 1.0, .2), (0, -.6, .2), T), pipe("port23", (0, 1.0, -.2), (3.6, -.6, -.2), T)]
    # first valve -> back bow -> bell tube (behind the valves)
    k += [spl("out_v1", [(-3.6, -3.6, 0), (-4.8, -3.8, -.4), (-6.2, -4.0, -1.4), (-8, -4.0, -1.8)], T, BR), pipe("low_run", (-7.9, -4.0, -1.8), (-11.5, -4.0, -1.8), T*1.05),
          bend("back_bow", -11.5, -1.3, 2.7, -90, -270, -1.8, -1.8, T*1.1), pipe("bell_tail", (-11.5, 1.4, -1.8), (6, 1.4, -1.8), T*1.18)]
    k += [tube("ferrule_back", (-9.6, -4.0, -1.8), T+.3, T*.4, .8, BR_L, axis="x"), tube("ferrule_back2", (-9.6, 1.4, -1.8), T+.35, T*.4, .8, BR_L, axis="x")]
    # third valve slide, under and forward, with ring
    k += [pipe("slide3_a", (3.6, -3.4, .1), (9.5, -3.4, .1), T*.95), bend("slide3_bow", 9.5, -4.7, 1.3, 90, -90, .1, .1, T*.95), pipe("slide3_b", (9.5, -6.0, .1), (4.4, -6.0, .1), T*.95),
          spl("slide3_in", [(4.6, -6.0, .1), (3.9, -5.8, .1), (3.6, -5.2, .1)], T*.95, BR),
          tube("sl3_fa", (6.8, -3.4, .1), T+.2, T*.4, .6, BR_L, axis="x"), tube("sl3_fb", (6.8, -6.0, .1), T+.2, T*.4, .6, BR_L, axis="x"),
          tube("finger_ring", (8.0, -7.6, .1), 1.35, .8, .5, BR_L, axis="z"), pipe("ring_stem", (8, -6.0, .1), (8, -6.5, .1), .35, BR_D)]
    # first slide (short, towards the player), second slide stub
    k += [pipe("slide1_a", (-3.6, .6, 0), (-7.6, .6, .6), T*.9), bend("slide1_bow", -7.6, -.6, 1.2, 90, 270, .6, .6, T*.9), pipe("slide1_b", (-7.6, -1.8, .6), (-3.6, -1.8, 0), T*.9),
          pipe("slide2_a", (.0, -1.2, 0), (0, -1.2, 2.6), T*.85), pipe("slide2_b", (1.6, -3.4, 0), (1.6, -3.4, 2.6), T*.85),
          spl("slide2_bow", [(0, -1.2, 2.4), (.1, -1.6, 3.2), (.8, -2.3, 3.5), (1.5, -3.0, 3.2), (1.6, -3.4, 2.4)], T*.85, BR)]
    # hooks, saddle, braces, water key
    k += [spl("finger_hook", [(4.6, 3.4, 1.7), (4.8, 5.2, 1.7), (5.9, 5.9, 1.7), (7.0, 5.3, 1.7)], .34, BR_L), ball("hook_tip", [7.0, 5.3, 1.7], .9, BR_L),
          tube("saddle", (-5.6, 3.2, 1.7), T+.3, T*.4, 1.6, BR_D, axis="x"), spl("thumb", [(-5.6, 3.8, 1.7), (-5.5, 4.8, 1.7), (-6.2, 5.3, 1.7)], .32, BR_D)]
    for x in (-10.5, -7.0, 11.0):
        if x < 9: k.append(spl(f"brace{int(-x)}", [(x, 3.2, 1.7), (x, 2.3, 0), (x, 1.4, -1.8)], .3, BR_D))
    k += [pipe("bell_brace", (7.4, 3.0, 1.6), (7.4, 1.5, -1.7), .3, BR_D),
          pipe("water_key", (9.6, -2.55, 1.9), (11.2, -2.0, 2.0), .26, "#d9dde2"), ball("key_pad", [11.3, -2.0, 1.95], .75, BR_D)]
    # bell: hollow flare with rolled rim
    bx0 = 5.5
    prof = [(T*1.18, 0), (.95, 5), (1.35, 9.5), (2.1, 13), (3.3, 15.6), (4.7, 17.2), (6.1, 18.2)]
    bell = grp("bell", [lathe("flare", [0, 0, 0], [[r5(r), h] for r, h in prof], BR),
                        lathe("throat", [0, 0, 0], [[r5(max(.2, r-.32)), h] for r, h in prof[1:]] + [[6.3, 18.9]], BR_D, mode="sub")], at=[bx0, 1.4, -1.8], rotate=[0, 0, -90])
    rim = {"name": "rim", "preset": "torus", "at": [r5(bx0+18.2), 1.4, -1.8], "major": 6.1, "minor": .34, "axis": "x", "color": BR_L}
    k += [bell, tube("rim", (bx0+18.15, 1.4, -1.8), 6.45, 5.82, .55, BR_L, axis="x", round=.9)]
    # mouthpiece
    mp = lathe("mouthpiece", [0, 0, 0], [[.55, 0], [.62, 2.2], [.9, 3.2], [1.45, 3.9], [1.55, 4.3], [1.45, 4.7]], "#d9dde2", rotate=[0, 0, 90])
    k += [grp("mp", [mp, cyl("cup", [-4.7, 0, 0], .95, 1.2, "#8f959d", axis="x", mode="sub")], at=[-19.3, 3.2, 1.7]),
          tube("receiver", (-19.2, 3.2, 1.7), T+.3, T*.4, 2.2, BR_L, axis="x")]
    body = grp("trumpet", k, size=.01)
    low = 7.85
    body["at"] = [0, r5(low*.01), 0]
    about = ("Trumpet authored in centimetres: leadpipe into the tuning slide bow and back to the valves, three valve casings with caps, stems and pearl buttons, "
             "back bow into the bell tube, hollow flared bell with rolled rim, first, second and third slides with finger ring, mouthpiece, braces, hook, water key.")
    return about, tags("trumpet", ["horn", "bugle"], "held", {"Brass": M("brass")}, setting=["home"]), [L("Brass", [body], .28, .8)]

# ====================================================================== LOUDSPEAKER
@design("everyday/props/tech/loudspeaker", "c02")
def loudspeaker():
    W, D, y0, y1 = .26, .235, .018, .43
    WD, WD_L, BK, BK_L, CONE, RUB = "#8a5030", "#a2633c", "#25282d", "#3c4149", "#55595f", "#1b1d20"
    wz, wy, ty = D/2, .158, .333
    wood = [bx("cabinet", -W/2, W/2, y0, y1, -D/2, D/2, WD, round=.07),
            bx("front_recess", -W/2+.017, W/2-.017, y0+.017, y1-.017, wz-.02, wz+.05, WD_L, mode="sub", round=.04),
            bx("cavity", -.1, .1, .05, .39, wz-.075, wz, BK, mode="sub"),
            bx("top_joint", -W, W, y1-.017, y1-.0155, -D, D, "#5c3420", mode="seam", blend=.0022),
            bx("back_panel", -W/2+.02, W/2-.02, y0+.02, y1-.02, -D/2-.05, -D/2+.008, "#5c3420", mode="seam", blend=.0035),
            cylz("port_hole", -D/2-.05, -D/2+.06, .03, BK, y=.32, mode="sub"),
            bx("term_bay", -.05, .05, .085, .155, -D/2-.05, -D/2+.012, BK, mode="sub", round=.1)]
    pl = [bx("baffle", -W/2+.0195, W/2-.0195, y0+.0195, y1-.0195, wz-.032, wz-.008, BK, round=.03),
          cylz("woofer_hole", wz-.1, wz+.05, .082, BK, y=wy, mode="sub"), cylz("tweeter_hole", wz-.1, wz+.05, .034, BK, y=ty, mode="sub"),
          # woofer: basket, cone, dust cap, surround and mounting ring
          grp("woofer", [cyl("basket", [0, -.035, 0], .084, .03, BK, round=.2),
                         lathe("cone", [0, 0, 0], [[.03, -.04], [.05, -.032], [.068, -.018], [.078, -.006], [.084, -.002]], CONE),
                         lathe("dish", [0, 0, 0], [[.012, -.031], [.032, -.026], [.052, -.016], [.07, -.002], [.078, .012]], CONE, mode="sub"),
                         lathe("dome", [0, 0, 0], [[.028, -.036], [.027, -.026], [.022, -.017], [.012, -.011], [0, -.009]], BK_L),
                         {"name": "surround", "preset": "torus", "at": [0, -.004, 0], "major": .074, "minor": .0085, "color": RUB},
                         tube("ring", (0, -.004, 0), .097, .081, .009, BK_L, round=.5)], at=[0, wy, wz], rotate=[90, 0, 0]),
          grp("tweeter", [cyl("cup", [0, -.022, 0], .036, .022, BK),
                          {"name": "surround", "preset": "torus", "at": [0, -.009, 0], "major": .028, "minor": .0065, "color": RUB},
                          ball("dome", [0, -.014, 0], [.042, .026, .042], "#9aa0a8"),
                          tube("ring", (0, -.004, 0), .05, .034, .009, BK_L, round=.5)], at=[0, ty, wz], rotate=[90, 0, 0]),
          tube("port", (0, .32, -D/2+.012), .032, .023, .03, BK_L, axis="z"), cylz("port_floor", -D/2+.025, -D/2+.034, .026, RUB, y=.32),
          bx("term_plate", -.047, .047, .088, .152, -D/2+.008, -D/2+.022, BK_L, round=.1),
          cylx("foot_dummy", 0, 0.0001, .0001, BK, y=.2)]
    pl.pop()
    pl += [grp("feet", [cyly("f", 0, .022, .022, BK, x=.095, z=.082, round=.25, mirror="xz")])]
    steel = []
    for n, cy, r, m, a in (("w", wy, .0895, 6, 0), ("t", ty, .042, 4, 45)):
        for i in range(m):
            q = math.radians(a+360*i/m+(30 if m == 6 else 0))
            steel.append(grp(f"{n}screw{i}", [cylz("head", -.004, .0045, .0062, "#c3c9d0", round=.5), box("slot", [0, 0, .005], [.0095, .0022, .004], BK, mode="sub", rotate=[0, 0, 37*i])], at=P(r*math.cos(q), cy+r*math.sin(q), wz+.0012)))
    steel += [grp("corner_screws", [cylz("head", wz-.012, wz-.002, .0075, "#9aa0a8", x=.099, y=0, round=.5)], at=[0, y0+.036, 0], mirror="x"),
              grp("corner_screws_t", [cylz("head", wz-.012, wz-.002, .0075, "#9aa0a8", x=.099, round=.5)], at=[0, y1-.036, 0], mirror="x"),
              grp("posts", [cylz("post", -D/2-.006, -D/2+.012, .009, "#d8b25a", x=.02, y=.12), cylz("cap", -D/2-.016, -D/2-.004, .012, "#c9342c", x=.02, y=.12, round=.3)]),
              grp("posts2", [cylz("post", -D/2-.006, -D/2+.012, .009, "#d8b25a", x=-.02, y=.12), cylz("cap", -D/2-.016, -D/2-.004, .012, "#d9dde2", x=-.02, y=.12, round=.3)])]
    about = "Wooden cabinet with rounded edges and a recessed black baffle; woofer with basket, hollow cone, dust cap, roll surround and screwed ring, dome tweeter, rear port and binding posts, four feet."
    return about, tags("loudspeaker", ["speaker", "stereo"], "ground", {"Lumber": M("lumber", hollow=True), "Plastic": M("plastic"), "Steel": M("steel")}, setting=["home"]), [L("Lumber", wood, .55), L("Plastic", pl, .45), L("Steel", steel, .3, .7)]

# ====================================================================== PARK BENCH
@design("everyday/props/garden/park_bench", "c02")
def park_bench():
    IR, IR_D, WOOD, WOOD_D = "#2f4a3c", "#213529", "#b9752f", "#8a531c"
    X = .76
    def s(n, pts, r=None, bl=.012):
        return {"name": n, "points": [P(0, y, z, rr) for z, y, rr in pts], "curvature": 1, "spline_behavior": "smooth", "color": IR, "blend": bl}
    end = [s("front_leg", [(.36, .03, .024), (.30, .06, .022), (.245, .16, .022), (.215, .28, .024), (.235, .38, .027), (.265, .42, .024)]),
           s("back_leg", [(-.36, .03, .024), (-.29, .10, .023), (-.225, .24, .025), (-.21, .38, .03), (-.228, .52, .027), (-.262, .70, .024), (-.305, .87, .021), (-.34, .95, .019)]),
           s("back_curl", [(-.34, .95, .019), (-.375, .985, .017), (-.41, .965, .015), (-.405, .928, .014), (-.378, .93, .013)], bl=.004),
           s("seat_bar", [(.265, .415, .022), (.14, .39, .02), (.01, .383, .02), (-.11, .39, .02), (-.22, .41, .026)]),
           s("arm_post", [(.235, .39, .026), (.25, .48, .019), (.215, .555, .018), (.215, .615, .02)]),
           s("arm", [(-.255, .665, .023), (-.14, .645, .023), (.02, .632, .025), (.16, .632, .026), (.255, .645, .026), (.315, .625, .025)]),
           s("arm_curl", [(.315, .625, .025), (.332, .575, .022), (.30, .535, .02), (.262, .552, .018), (.267, .59, .016), (.292, .592, .015)], bl=.004),
           s("brace", [(.225, .24, .016), (.12, .30, .015), (.01, .315, .015), (-.11, .295, .015), (-.225, .22, .017)]),
           s("curl_f", [(.12, .30, .014), (.06, .255, .014), (.075, .195, .013), (.135, .19, .012), (.15, .235, .011), (.118, .252, .01)], bl=.004),
           s("curl_b", [(-.11, .295, .014), (-.05, .255, .014), (-.062, .195, .013), (-.122, .188, .012), (-.14, .233, .011), (-.108, .252, .01)], bl=.004),
           s("curl_tie", [(.075, .19, .012), (.005, .17, .012), (-.065, .19, .012)], bl=.004)]
    iron = [grp("End", end + [ball("foot_f", [0, .02, .36], [.075, .04, .085], IR), ball("foot_b", [0, .02, -.36], [.075, .04, .085], IR),
                               ball("boss_arm", [.012, .562, .288], [.03, .04, .04], IR_D), ball("boss_a", [.008, .222, .115], [.026, .036, .036], IR_D), ball("boss_b", [.008, .222, -.104], [.026, .036, .036], IR_D)],
                at=[X, 0, 0], mirror="x"),
            rod("stretcher", (-X, .295, .0), (X, .295, .0), .016, IR_D)]
    iron[0]["children"].append(rod("stretch_pad", (0, .295, 0), (0, .318, 0), .022, IR))
    wood, bolts = [], []
    def slat(n, z, y, tilt, w, th, ln=1.66):
        k = [box("board", [0, 0, 0], [ln, th, w], WOOD, round=.55),
             box("grain", [0, th/2, w*.12], [ln*.62, .006, .004], WOOD_D, mode="sub")]
        wood.append(grp(n, k, at=P(0, y, z), rotate=[tilt, 0, 0]))
        bolts.append(grp(n+"_bolt", [cyl("washer", [X, th/2, 0], .016, .006, IR_D), ball("head", [X, th/2+.003, 0], [.02, .012, .02], "#9aa0a8")], at=P(0, y, z), rotate=[tilt, 0, 0], mirror="x"))
    slat("seat0", .252, .444, 22, .082, .032)
    for i, (z, y, t) in enumerate(((.162, .432, 4), (.072, .424, 1), (-.018, .424, -1), (-.108, .431, -5))):
        slat(f"seat{i+1}", z, y, t, .08, .03)
    for i, (z, y, t) in enumerate(((-.197, .555, 82), (-.222, .655, 77), (-.247, .755, 75), (-.28, .858, 73))):
        slat(f"back{i}", z, y, t, .084, .028, 1.66 if i < 3 else 1.63)
    iron += bolts
    about = "Two cast iron ends, each one flowing casting of legs, seat bar, arm and scrolls, tied by a stretcher; nine rounded slats along a dished seat and a raked, curved back, bolted through."
    return about, tags("park_bench", ["bench", "seat"], "ground", {"Lumber": M("lumber"), "Cast_iron": M("cast_iron")}, setting=["home"]), [L("Lumber", wood, .7), L("Cast_iron", iron, .55, .4)]

# ======================================================================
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
