"""Form-rule rework of sensors batch 15 (copy of sk_15.py): moulded/cast one-piece bodies, filleted lens barrels, tapered arm and
yoke castings, stepped cover lines, no colour plates. Writes the next candidate. Run: python tools/designs/sk_r15.py [id ...]"""
import json, math, sys
from sk_07 import ROOT, LAYERS, foot, pivot, clip_box   # also puts tools/ on the path
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from scifi_kit import HULL, HULL_L, HULL_D, FRAME, DARK, RUBBER, STEEL, ACCENT, LIGHT, GLASS, bolt, clip_plate

GREEN = "#3fae72"

def cable(pts, r=.022, curv=.7):
    return {"name": "cable", "points": [[*p, r] for p in pts], "color": RUBBER, "blend": 0, "curvature": curv}

def cut(n, y, z, ny, nz, c, blend):
    """Cut away all beyond the line through (y, z) with side-view normal (ny, nz)."""
    d = math.hypot(ny, nz)
    return box(n, [0, y+ny/d, z+nz/d], [4, 4, 2], c, mode="sub", blend=blend, rotate=[-math.degrees(math.atan2(ny, nz)), 0, 0])

def edges(n, x, y, ch, c, blend, d=.8, **k):
    """Chamfer the four long (z) edges of a body with half sizes x, y."""
    s = ch*2**.5
    return grp(n, [box("edge", [x, y, 0], [s, s, d], c, rotate=[0, 0, 45])], mode="sub", blend=blend, mirror="xy", **k)

def stepped(n, size, at, tab, tabat, depth=.007, **k):
    """Panel line round one cover with a tab: two rounded boxes combined into one seam outline."""
    return grp(n, [box("cover", at, size, DARK, round=.2), box("tab", tabat, tab, DARK, round=.2, blend=.012)], mode="seam", blend=depth, **k)

def barrel(n, at, r, d, c, blend, R=1.34):
    return cyl(n, [at[0], at[1], at[2]+(d-.025)/2], R*r, d+.025, c, axis="z", blend=blend, round=.06)

def bores(n, at, r, d):
    """Stepped bore: seat for the glass, wider counterbore at the mouth."""
    x, y, z = at
    return [cyl(n+"_bore", [x, y, z+(d+.06)/2], 1.08*r, d+.06, DARK, axis="z", mode="sub", blend=.003),
            cyl(n+"_step", [x, y, z+d+.01], 1.21*r, .06, DARK, axis="z", mode="sub", blend=.003)]

def optic(n, at, r, M, G, c=GLASS, **k):
    M.append(grp(n+"_ring", [cyl("ring", [0, 0, .034], 1.11*r, .026, STEEL, axis="z"), cyl("hole", [0, 0, .034], .86*r, .1, DARK, axis="z", mode="sub")], at=list(at), **k))
    G.append(grp(n+"_glass", [cyl("disc", [0, 0, .014], 1.11*r, .036, c, axis="z"), ball("dome", [0, 0, .012], [1.35*r, 1.35*r, .08], c),
                              ball("glint", [-.3*r, .3*r, .047], [.22*r, .22*r, .02], "#cfe4ee")], at=list(at), **k))


def scope_cluster():
    H, F, M, G, Ru, A, Li = [], [], [], [], [], [], []
    H.append(clip_plate("flange", .6, .56, .05, .14, FRAME, bevel=.01))
    M.append(grp("flange_bolts", [bolt("a", [.25, .12, .05], .024), bolt("b", [.11, .23, .05], .024)], mirror="xy"))
    F.append(cyl("drum", [0, 0, .095], .22, .1, FRAME, axis="z", round=.1))
    F.append(grp("teeth", [box("tooth", [0, 0, 0], [.04, .04, .05], FRAME, round=.1)], at=[0, 0, .095], repeat=rad(24, .225, "z")))
    x, y = .31, .28; r = .077
    a = math.degrees(math.atan2(y, x)); d = math.hypot(x, y)
    at = lambda f, z: [x*f, y*f, z]
    cast = [box("block", [0, 0, .26], [.46, .44, .24], HULL),
            edges("corners", .23, .22, .11, HULL, .022),
            # front facets turning into the barrel face
            box("face_x", [.23, 0, .38], [.1, 1, .1], HULL, rotate=[0, 45, 0], mode="sub", mirror="x", blend=.022),
            box("face_y", [0, .22, .38], [1, .1, .1], HULL, rotate=[45, 0, 0], mode="sub", mirror="y", blend=.022)]
    # tapered arms: a wide web at the head, a slimmer neck into each barrel socket
    cast.append(grp("arms", [box("root", at(.48, .325), [d*.36, .15, .11], HULL, rotate=[0, 0, a], round=.25),
                             box("neck", at(.72, .325), [d*.55, .085, .085], HULL, rotate=[0, 0, a], round=.3, blend=.035),
                             cyl("socket", [x, y, .325], 1.36*r, .12, HULL, axis="z", round=.12, blend=.02)], mirror="xy", blend=.02))
    def tubes(n, px, py, rr, z0, z1, mir):
        k = {"mirror": mir} if mir else {}
        body = grp(n, [cyl("barrel", [0, 0, (z0+z1)/2], 1.2*rr, z1-z0, HULL, axis="z"), barrel("hood", [0, 0, z1], rr, .08, HULL, .004, 1.36),
                       cyl("root", [0, 0, z0+.04], 1.36*rr, .08, HULL, axis="z", round=.1, blend=.014)], at=[px, py, 0], blend=.016, **k)
        cast.append(body)
        Ru.append(grp(n+"_ribs", [cyl("rib", [0, 0, z0+(z1-z0)*.56], 1.3*rr, .024, FRAME, axis="z", round=.3, repeat=lin(nz=3, sz=.05))], at=[px, py, 0], **k))
        cast.append(grp(n+"_optic", [{**b, "mode": "add"} for b in bores("o", [0, 0, z1], rr, .08)], at=[px, py, 0], mode="sub", **k))
        optic(n+"_lens", [px, py, z1], rr, M, G, GREEN, **k)
    tubes("main", 0, 0, .115, .36, .74, None)
    tubes("outer", x, y, r, .27, .58, "xy")
    cast += [stepped("top_cover", [.19, .08, .12], [0, .22, .2], [.08, .08, .06], [0, .22, .28]),
             stepped("side_cover", [.08, .13, .12], [.23, 0, .23], [.08, .06, .06], [.23, 0, .31], mirror="x")]
    H.append(grp("casting", cast))
    M.append(grp("cover_screws", [bolt("s", [0, 0, 0], .012, rotate=[0, 90, 0])], at=[.23, 0, .21], mirror="x"))
    M.append(grp("top_screws", [cyl("s", [.062, .222, .19], .012, .014, STEEL, round=.3, mirror="x")]))
    M.append(grp("arm_bolts", [bolt("b", [x*.62, y*.62, .38], .022)], mirror="xy"))
    return H, F, M, G, Ru, A, Li

def arm_camera():
    H, F, M, G, Ru, A, Li = [], [], [], [], [], [], []
    bz = -.22
    p0, p1, p2 = (.29, bz), (.78, bz-.34), (1.04, -.1)          # (y, z) of shoulder, elbow, wrist
    plate = clip_box("plate", [0, .035, bz], [.42, .07, .42], .025, HULL)
    H.append(grp("base_casting", [plate, cyl("boss", [0, .085, bz], .14, .07, HULL, round=.1, blend=.018)]))
    M.append(grp("base_bolts", [grp("four", [cyl("nut", [.165, .08, .165], .024, .035, STEEL, round=.3)], mirror="xz")], at=[0, 0, bz]))
    M.append(cyl("bearing", [0, .128, bz], .125, .024, STEEL, round=.15))
    H.append(grp("turret", [cyl("disc", [0, .158, bz], .12, .042, HULL, round=.12),
                            box("lug", [0, .23, bz], [.074, .14, .11], HULL, round=.15, blend=.035),
                            cyl("eye", [0, p0[0], p0[1]], .068, .074, HULL, axis="x", round=.1, blend=.015),
                            cyl("gland_boss", [.085, .165, bz], .034, .06, HULL, axis="x", round=.2, blend=.01)]))
    def on(a, b, t, off=0, x=0):
        dy, dz = b[0]-a[0], b[1]-a[1]; l = math.hypot(dy, dz)
        return [x, a[0]+dy*t-dz/l*off, a[1]+dz*t+dy/l*off]
    def link(n, a, b, x, w, h, re, c, lugs=()):
        dy, dz = b[0]-a[0], b[1]-a[1]; l = math.hypot(dy, dz); ang = math.degrees(math.atan2(-dy, dz))
        t = {"at": [0, (a[0]+b[0])/2, (a[1]+b[1])/2], "rotate": [ang, 0, 0]}
        kids = [grp("side", [box("bar", [x, 0, 0], [w, h, l], c, round=.15),
                             cyl("end_a", [x, 0, -l/2], re, w, c, axis="x", round=.12, blend=.04),
                             cyl("end_b", [x, 0, l/2], re*.9, w, c, axis="x", round=.12, blend=.04),
                             capsule_y("slot", h*.34, l*.46, x, w+.04)], mirror="x")]
        web = box("web", [0, 0, 0], [2*x, h*.55, .09], c, round=.2, blend=.014)
        kids.append(web)
        g = [grp("body", kids, **t)]
        for i, (tt, e) in enumerate(lugs):
            q = on(a, b, tt)
            g.append(box("web%d" % i, q, [2*x, .06, .05], c, rotate=[ang, 0, 0], round=.2, blend=.012))
            g.append({"name": "lug%d" % i, "brush": "cylinder", "from": q, "to": e, "radius": .028, "color": c, "blend": .016, "round": .2})
        H.append(grp(n, g))
    ra, rm, rb = on(p0, p1, .2, .13), on(p0, p1, .52, .13), on(p0, p1, .8, .13)
    link("lower", p0, p1, .062, .044, .074, .076, HULL, ((.2, ra), (.8, rb)))
    link("upper", p1, p2, .023, .03, .066, .066, HULL_L)
    for n, (y, z), hw in (("shoulder", p0, .086), ("elbow", p1, .086), ("wrist", p2, .068)):
        M.append(grp(n+"_pin", [cyl("shaft", [0, y, z], .022, 2*hw+.012, STEEL, axis="x"),
                                cyl("washer", [hw, y, z], .046, .012, FRAME, axis="x", round=.2, mirror="x"),
                                S("polygon", "head", [hw+.014, y, z], [.03, .022, .03], STEEL, points=6, axis="x", mirror="x")]))
    rod = lambda n, a, b, r, c: {"name": n, "brush": "cylinder", "from": a, "to": b, "radius": r, "color": c, "blend": 0, "round": 0}
    F.append(rod("ram_barrel", ra, rm, .036, FRAME)); M.append(rod("ram_rod", rm, rb, .018, STEEL))
    F.append(rod("ram_collar", on(p0, p1, .49, .13), on(p0, p1, .54, .13), .043, FRAME))
    for n, e in (("lo", ra), ("hi", rb)):
        F.append(cyl("eye_"+n, e, .036, .046, FRAME, axis="x", round=.2))
        M.append(cyl("pin_"+n, e, .016, .08, STEEL, axis="x", round=.2))
    y = p2[0]
    cam = [box("shell", [0, y, .2], [.34, .32, .4], HULL_L),
           edges("corners", .17, .16, .058, HULL_L, .017, at=[0, y, .2]),
           cut("brow", y+.16, .33, 1, .8, HULL_L, .017), cut("tail", y+.16, .08, 1, -1, HULL_L, .017),
           cut("chin", y-.16, .34, -1, .9, HULL_L, .017),
           box("face", [0, y, .395], [.26, .24, .04], HULL_L, round=.3, blend=.01),
           barrel("lens_barrel", [0, y, .42], .085, .12, HULL_L, .016),
           box("ear", [.055, y, -.035], [.022, .085, .11], HULL_L, round=.25, blend=.016, mirror="x"),
           cyl("ear_eye", [.055, p2[0], p2[1]], .048, .022, HULL_L, axis="x", round=.2, blend=.012, mirror="x"),
           cyl("gland", [.08, y-.16, .07], .036, .06, HULL_L, round=.2, blend=.012),
           *bores("eye", [0, y, .42], .085, .12),
           stepped("side_cover", [.08, .15, .18], [.17, y, .17], [.08, .07, .08], [.17, y, .06], mirror="x")]
    H.append(grp("camera", cam))
    optic("eye", [0, y, .42], .085, M, G)
    M.append(grp("cover_screws", [cyl("s", [.17, y+.045, z], .012, .012, STEEL, axis="x", round=.3, mirror="x") for z in (.11, .23)]))
    F.append(grp("clips", [box("clip%d" % i, on(p0, p1, t, 0, .092), [.04, .045, .045], FRAME, round=.2) for i, t in enumerate((.35, .68))]))
    M.append(cyl("cam_nut", [.08, y-.195, .07], .028, .022, STEEL, round=.2))
    M.append(cyl("base_nut", [.118, .165, bz], .027, .022, STEEL, axis="x", round=.2))
    Ru.append(cable([(.08, y-.19, .07), (.11, y-.32, .0), (.125, .78, -.3), tuple(on(p0, p1, .93, 0, .11)), tuple(on(p0, p1, .68, 0, .105)), tuple(on(p0, p1, .35, 0, .105)), (.16, .2, bz-.03), (.12, .165, bz)], .02, .5))
    return H, F, M, G, Ru, A, Li

def capsule_y(n, h, l, x, w):
    """Rounded lightening slot through a link bar (runs along z, cut along x)."""
    return grp(n, [box("mid", [x, 0, 0], [w, h, l-h], DARK), cyl("end", [x, 0, (l-h)/2], h/2, w, DARK, axis="x", mirror="z")], mode="sub", blend=.006)

def camera_block():
    H, F, M, G, Ru, A, Li = [], [], [], [], [], [], []
    y = 0
    cast = [clip_plate("flange", .65, .61, .05, .15, HULL, bevel=.01),
            grp("housing", [box("block", [0, 0, .215], [.52, .48, .35], HULL), edges("corners", .26, .24, .12, HULL, .025, .4, at=[0, 0, .215]),
                            cut("brow", .24, .25, 1, .9, HULL, .025), cut("chin", -.24, .27, -1, .9, HULL, .025),
                            box("plan", [.26, 0, .39], [.15, 1, .15], HULL, rotate=[0, 45, 0], mode="sub", mirror="x", blend=.025),
                            box("plan_back", [.26, 0, .05], [.05, 1, .05], HULL, rotate=[0, 45, 0], mode="sub", mirror="x", blend=.02)], blend=.018),
            box("boss", [0, 0, .385], [.31, .29, .05], HULL, round=.35, blend=.014),
            barrel("lens_barrel", [0, 0, .41], .095, .09, HULL, .018),
            grp("hood", [cyl("outer", [0, 0, .49], .15, .12, HULL, axis="z", round=.08),
                         box("upper", [0, .19, .49], [.4, .42, .3], HULL, mode="intersect", blend=.01)], blend=.006),
            box("handle_boss", [.262, .11, .21], [.09, .05, .07], HULL, round=.3, blend=.016, mirror="y"),
            box("connector", [.26, -.01, .115], [.07, .09, .09], HULL, round=.25, blend=.012),
            box("fin", [-.265, 0, .21], [.075, .022, .2], HULL, round=.3, blend=.009, repeat=lin(ny=4, sy=.055)),
            *bores("eye", [0, 0, .41], .095, .09),
            stepped("hatch_line", [.25, .1, .17], [0, .24, .15], [.11, .1, .06], [0, .24, .25], depth=.008)]
    H.append(grp("casting", cast))
    M.append(grp("mount_bolts", [bolt("a", [.292, .095, .05], .022), bolt("b", [.095, .272, .05], .022)], mirror="xy"))
    M.append(grp("boss_bolts", [bolt("b", [.122, .083, .408], .015)], mirror="xy"))
    optic("eye", [0, 0, .41], .095, M, G)
    # latched service hatch on top
    H.append(box("hatch", [0, .243, .15], [.21, .024, .13], HULL_L, round=.5))
    F.append(box("latch", [.06, .254, .212], [.026, .018, .045], FRAME, round=.3, mirror="x"))
    M.append(cyl("hinge", [0, .25, .087], .011, .17, STEEL, axis="x"))
    A.append(cyl("handle_bar", [.335, 0, .21], .018, .26, ACCENT, round=.35))
    F.append(cyl("handle_stub", [.318, .11, .21], .014, .05, STEEL, axis="x", mirror="y"))
    Ru.append(cyl("grip", [.335, 0, .21], .027, .11, RUBBER, round=.25))
    M.append(cyl("gland_nut", [.282, -.065, .115], .028, .022, STEEL, round=.2))
    F.append(cyl("gland_plate", [.26, -.18, .06], .034, .05, FRAME, axis="z", round=.2))
    Ru.append(cable([(.282, -.07, .115), (.295, -.15, .125), (.26, -.18, .07)], .018, .8))
    return H, F, M, G, Ru, A, Li

def antenna_mast_panels():
    H, F, M, G, Ru, A, Li = [], [], [], [], [], [], []
    H.append(grp("foot_casting", [
        clip_box("plate", [0, .035, 0], [.64, .08, .64], .03, HULL),
        grp("pedestal", [box("block", [0, .2, 0], [.42, .28, .42], HULL),
                         box("taper_x", [.27, .3, 0], [.16, .6, 1], HULL, rotate=[0, 0, 18], mode="sub", mirror="x", blend=.018),
                         box("taper_z", [0, .3, .27], [1, .6, .16], HULL, rotate=[-18, 0, 0], mode="sub", mirror="z", blend=.018)], blend=.025),
        cyl("collar", [0, .36, 0], .165, .07, HULL, round=.1, blend=.02),
        cyl("post", [0, .8, 0], .12, .86, HULL, blend=.018),
        cyl("gland_root", [0, .76, .105], .048, .07, HULL, axis="z", round=.2, blend=.012, repeat=rad(3, 0, "y")),
        stepped("door", [.15, .12, .14], [0, .17, .2], [.07, .05, .14], [0, .25, .2], depth=.008)]))
    M.append(grp("bolts", [cyl("nut", [.24, .09, .24], .034, .045, STEEL, round=.3)], mirror="xz"))
    F.append(grp("clamps", [cyl("clamp", [0, 1.06, 0], .15, .08, FRAME, round=.1),
                            cyl("clamp_lo", [0, .46, 0], .145, .05, FRAME, round=.1)]))
    F.append(grp("rungs", [grp("rung", [cyl("bar", [0, 0, .2], .018, .24, STEEL, axis="x", round=.3), box("stub", [.09, 0, .15], [.03, .03, .11], FRAME, mirror="x")], repeat=lin(ny=2, sy=.23))], at=[0, .66, 0]))
    H.append(grp("head", [cyl("can", [0, 1.48, 0], .18, .5, HULL_L, round=.14),
                          lathe("cap", [0, 1.8, 0], [[.14, -.09], [.125, -.03], [.062, .05], [.055, .1]], HULL_L, blend=.018),
                          cyl("neck", [0, 1.21, 0], .14, .08, HULL_L, round=.1, blend=.022),
                          stepped("hatch", [.14, .2, .1], [0, 1.45, .18], [.08, .06, .1], [0, 1.32, .18], depth=.008)]))
    M.append(cyl("whip", [0, 2.22, 0], .032, .8, STEEL))
    M.append(cyl("whip_socket", [0, 1.91, 0], .048, .07, FRAME, round=.15))
    M.append(cyl("whip_knuckle", [0, 2.22, 0], .048, .08, FRAME, round=.3))
    M.append(ball("whip_tip", [0, 2.63, 0], .095, STEEL))
    pz = .42
    def three(n, kids): return grp(n, [grp("three", kids, repeat=rad(3, 0, "y"))], rotate=[0, 60, 0])
    # moulded radome with soft facets, a spine on its back and a gland boss below; end caps are the only joints
    pan = grp("panel", [box("shell", [0, 1.44, pz], [.23, 1.08, .12], HULL_L),
                        box("face", [.115, 1.44, pz+.06], [.085, 2, .085], HULL_L, rotate=[0, 45, 0], mode="sub", mirror="x", blend=.022),
                        box("back", [.115, 1.44, pz-.06], [.045, 2, .045], HULL_L, rotate=[0, 45, 0], mode="sub", mirror="x", blend=.012),
                        cut("top", 1.98, pz+.02, 1, 1, HULL_L, .022), cut("foot", .90, pz+.02, -1, 1, HULL_L, .022),
                        box("spine", [0, 1.36, pz-.07], [.11, .76, .05], HULL_L, round=.3, blend=.016),
                        cyl("boot", [0, .9, pz], .045, .07, HULL_L, round=.2, blend=.014),
                        grp("caps", [box("lo", [0, .9, pz], [.4, .24, .4], DARK), box("lo_tab", [0, 1.02, pz+.06], [.08, .07, .1], DARK, blend=.012),
                                     box("hi", [0, 1.98, pz], [.4, .24, .4], DARK)], mode="seam", blend=.007)])
    H.append(three("panels", [pan]))
    arm = lambda n, y, z0: grp(n, [box("tube", [0, y, (z0+.32)/2], [.05, .055, .32-z0], HULL, round=.3),
                                   cyl("root", [0, y, z0+.02], .055, .045, HULL, axis="z", round=.2, blend=.024),
                                   box("clevis", [0, y, .325], [.09, .09, .06], HULL, round=.2, blend=.024)])
    H.append(three("brackets", [arm("lo", 1.06, .12), arm("hi", 1.66, .15)]))
    M.append(three("tilt_bolts", [cyl("lo", [0, 1.06, .33], .024, .12, STEEL, axis="x", round=.25), cyl("hi", [0, 1.66, .33], .024, .12, STEEL, axis="x", round=.25)]))
    M.append(three("cable_nuts", [cyl("foot", [0, .862, pz], .034, .025, STEEL, round=.2), cyl("post", [0, .76, .145], .034, .025, STEEL, axis="z", round=.2)]))
    Ru.append(three("cables", [cable([(0, .86, pz), (0, .68, .36), (0, .66, .22), (0, .76, .14)], .025)]))
    return H, F, M, G, Ru, A, Li

def sensor_ball():
    H, F, M, G, Ru, A, Li = [], [], [], [], [], [], []
    foot(.28, H, F, M)
    y = .57
    cheek = grp("cheek", [box("blade", [.29, .42, -.02], [.1, .32, .24], HULL, round=.1),
                          box("taper", [.29, .42, .15], [.3, .5, .12], HULL, rotate=[-14, 0, 0], mode="sub", blend=.016),
                          box("taper_b", [.29, .42, -.19], [.3, .5, .12], HULL, rotate=[14, 0, 0], mode="sub", blend=.016),
                          cyl("boss", [.29, y, -.02], .128, .105, HULL, axis="x", round=.12, blend=.022),
                          stepped("cover", [.06, .13, .09], [.34, .38, -.02], [.06, .06, .05], [.34, .32, -.02])], mirror="x", blend=.035)
    H.append(grp("yoke", [cyl("turn", [0, .2, 0], .2, .1, HULL, round=.1),
                          clip_box("bridge", [0, .27, -.02], [.68, .1, .24], .035, HULL, blend=.035), cheek]))
    pivot("tilt_pin", [.345, y, -.02], .07, .025, F, M)
    F.append(cyl("axle", [0, y, -.02], .09, .52, FRAME, axis="x"))
    H.append(grp("ball", [ball("shell", [0, y, 0], .48, HULL_L),
                          box("flat", [0, y, .185+.3], [.6, .6, .6], HULL_L, mode="sub", blend=.016),
                          grp("window", [box("frame", [0, y, .17], [.235, .365, .07], HULL_L, round=.45)], blend=.014),
                          box("recess", [0, y, .235], [.19, .32, .17], DARK, mode="sub", round=.25, blend=.005),
                          barrel("top_barrel", [0, y+.075, .152], .06, .06, HULL_L, .008, 1.34),
                          barrel("bot_barrel", [0, y-.085, .152], .045, .055, HULL_L, .008, 1.34),
                          *bores("top", [0, y+.075, .152], .06, .06), *bores("bot", [0, y-.085, .152], .045, .055),
                          box("joint", [0, y, -.37], [1, 1, .6], DARK, mode="seam", blend=.009),
                          stepped("rear", [.19, .15, .12], [0, y-.02, -.24], [.08, .06, .12], [0, y+.085, -.24], depth=.008)]))
    optic("top", [0, y+.075, .152], .06, M, G)
    optic("bot", [0, y-.085, .152], .045, M, G)
    M.append(grp("window_screws", [cyl("s", [.088, y+.152, .206], .01, .012, STEEL, axis="z", round=.3, mirror="x"),
                                   cyl("t", [.088, y-.152, .206], .01, .012, STEEL, axis="z", round=.3, mirror="x")]))
    return H, F, M, G, Ru, A, Li

def camera_hooded():
    H, F, M, G, Ru, A, Li = [], [], [], [], [], [], []
    F.append(cyl("disc", [0, .03, -.04], .18, .06, FRAME, round=.2))
    M.append(grp("foot_bolts", [cyl("nut", [0, .065, 0], .02, .03, STEEL, round=.3)], at=[0, 0, -.04], repeat=rad(6, .145, "y")))
    H.append(cyl("race", [0, .09, -.04], .12, .06, HULL, round=.15))
    Ru.append(cyl("neck", [0, .14, -.04], .08, .08, RUBBER, round=.2))
    M.append(cyl("bearing", [0, .178, -.04], .105, .022, STEEL, round=.2))
    H.append(grp("saddle", [cyl("swivel", [0, .2, -.04], .095, .034, HULL, round=.15),
                            box("seat", [0, .236, -.04], [.2, .055, .27], HULL, round=.25, blend=.035),
                            cyl("gland", [0, .2, -.14], .036, .07, HULL, axis="z", round=.2, blend=.012)]))
    y = .42
    cam = [box("shell", [0, y, -.06], [.36, .34, .64], HULL),
           edges("corners", .18, .17, .06, HULL, .018, at=[0, y, -.06]),
           cut("tail", y+.17, -.3, 1, -1, HULL, .018), cut("keel", y-.17, -.31, -1, -1, HULL, .018), cut("chin", y-.17, .2, -1, 1, HULL, .018),
           box("face", [0, y-.005, .265], [.3, .28, .045], HULL, round=.3, blend=.01),
           barrel("lens_barrel", [0, y-.005, .28], .1, .1, HULL, .018),
           box("lamp_case", [.175, y-.1, .17], [.11, .08, .12], HULL, round=.3, blend=.014),
           box("back", [0, y, -.4], [.23, .2, .07], HULL, mode="sub", round=.3, blend=.008),
           cyl("gland", [0, y-.03, -.362], .048, .05, HULL, axis="z", round=.2, blend=.01),
           *bores("eye", [0, y-.005, .28], .1, .1),
           stepped("side_cover", [.08, .15, .19], [.18, y-.02, -.17], [.08, .08, .08], [.18, y-.02, -.05], mirror="x")]
    H.append(grp("body", cam))
    hood = grp("shell", [box("outer", [0, 0, 0], [.42, .4, .58], HULL_L),
                         edges("corners", .21, .2, .075, HULL_L, .02),
                         grp("inner", [box("hole", [0, -.04, 0], [.352, .39, 1], HULL_D), edges("in_edge", .176, .155, .055, HULL_D, 0)], mode="sub", blend=.008),
                         box("open_below", [0, -.24, 0], [1, .34, 1], HULL_L, mode="sub", blend=.012),
                         cut("slant", .0, .25, -1, 1, HULL_L, .012),
                         cut("nose", .2, .22, 1, 1.2, HULL_L, .02)])
    H.append(grp("hood", [hood], at=[0, y+.01, .16]))
    M.append(grp("hood_bolts", [cyl("nut", [.21, y+.05, 0], .017, .02, STEEL, axis="x", round=.3, repeat=lin(nz=2, sz=.24))], at=[0, 0, .08], mirror="x"))
    M.append(grp("cover_screws", [cyl("s", [.18, y+.025, z], .012, .012, STEEL, axis="x", round=.3, mirror="x") for z in (-.23, -.11)]))
    optic("eye", [0, y-.005, .28], .1, M, G)
    M.append(cyl("lamp_bezel", [.202, y-.1, .232], .031, .022, STEEL, axis="z", round=.2))
    Li.append(cyl("lamp", [.202, y-.1, .241], .021, .02, LIGHT, axis="z", round=.3))
    M.append(cyl("back_nut", [0, y-.03, -.39], .034, .022, STEEL, axis="z", round=.2))
    M.append(cyl("foot_nut", [0, .2, -.178], .028, .022, STEEL, axis="z", round=.2))
    Ru.append(cable([(0, y-.03, -.39), (0, y-.07, -.45), (0, .2, -.33), (0, .2, -.175)], .022))
    return H, F, M, G, Ru, A, Li

ABOUT = {
    "scope_cluster": "Five-lens scope head: one cast head with filleted barrel sockets on tapered arms, a long central and four shorter ribbed scopes with stepped bezels and green lenses, latched covers, turned by a toothed rotary drum. Mounts by the bolted flange on z = 0.",
    "arm_camera": "Camera on a folding arm: two cast twin links swelling into their pin bearings at shoulder, elbow and wrist, a ram on cast lugs, a moulded camera shell with a filleted lens barrel, cable from gland to gland. Stands on a bolted cast plate with a turret bearing.",
    "camera_block": "Armoured hull camera: one cast housing and flange with soft facets, a deep hooded lens growing out of the front boss, side handle, cast cooling fins, latched top hatch. Back flange bolts to a hull on z = 0.",
    "antenna_mast_panels": "Antenna mast: cast pedestal and post, equipment canister with a moulded cap and hatch, whip, three moulded panel antennas on cast brackets with feed cables into glands on the post. Stands on y = 0.",
    "sensor_ball": "Gimbal sensor ball: moulded ball with a lens window and two stacked stepped lenses, tilting on pins in a one-piece tapered cast yoke. Stands on a bolted swivel ring.",
    "camera_hooded": "Long box camera: moulded shell with a filleted lens barrel and lamp pod under a bolted slant-cut rain hood, side covers, cable from the back into the swivel saddle. Stands on a bolted swivel foot.",
}

if __name__ == "__main__":
    for i in sys.argv[1:] or ABOUT:
        d = ROOT / i / "candidates"
        nums = [int(p.stem[1:]) for p in d.glob("c*.json")]
        out = d / f"c{max(nums, default=0) + 1:02d}.json"
        json.dump({"about": ABOUT[i], "layers": [L(n, v, r, m) for (n, r, m), v in zip(LAYERS, globals()[i]()) if v]}, open(out, "w"), indent=1)
        print(i, out.name)
