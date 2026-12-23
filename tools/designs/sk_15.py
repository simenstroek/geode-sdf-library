"""scifi_kitbash sensors, batch 15. Run: python tools/designs/sk_15.py [id ...]"""
import json, math, sys
from sk_07 import ROOT, LAYERS, lens, foot, pivot, clip_box   # also puts tools/ on the path
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from scifi_kit import HULL, HULL_L, HULL_D, FRAME, DARK, RUBBER, STEEL, ACCENT, LIGHT, bolt, clip_plate, eye

def recolor(shapes, old, new):
    for s in shapes:
        if s.get("color") == old: s["color"] = new
        recolor(s.get("children", []), old, new)

def cable(pts, r=.022, curv=.7):
    return {"name": "cable", "points": [[*p, r] for p in pts], "color": RUBBER, "blend": 0, "curvature": curv}

def scope_cluster():
    H, F, M, G, Ru, A, Li = [], [], [], [], [], [], []
    # mounting flange on z = 0
    H.append(clip_plate("flange", .6, .56, .05, .14, FRAME))
    M.append(grp("flange_bolts", [bolt("a", [.25, .12, .05], .024), bolt("b", [.11, .23, .05], .024)], mirror="xy"))
    # rotary drive: drum with a tooth ring
    F.append(cyl("drum", [0, 0, .095], .22, .1, FRAME, axis="z", round=.1))
    F.append(grp("teeth", [box("tooth", [0, 0, 0], [.04, .04, .05], FRAME)], at=[0, 0, .095], repeat=rad(24, .225, "z")))
    head = clip_plate("head", .46, .44, .24, .11, HULL, at=[0, 0, .14], bevel=.04)
    head["children"] += [box("belt", [0, 0, .07], [1, 1, .012], DARK, mode="seam", blend=.009),
                         box("lid", [0, .22, .14], [.16, .1, .12], DARK, mode="seam", blend=.009),
                         box("side", [.23, 0, .14], [.1, .16, .14], HULL_D, mode="seam", blend=.009, mirror="x")]
    H.append(head)
    H.append(box("top_pod", [0, .235, .22], [.11, .06, .18], HULL_L, round=.2))
    A.append(box("tag", [.232, 0, .23], [.012, .05, .12], ACCENT, mirror="x"))
    # central scope
    def tube(n, x, y, r, z0, z1, **k):
        R = 1.2*r; l = z1-z0
        H.append(grp(n, [cyl("body", [0, 0, z0+l/2], R, l, HULL_L, axis="z"),
                         cyl("root", [0, 0, z0+.03], 1.42*r, .06, FRAME, axis="z", round=.15),
                         cyl("ring", [0, 0, z1-.02], 1.4*r, .045, HULL, axis="z", round=.15)], at=[x, y, 0], **k))
        F.append(grp(n+"_ribs", [cyl("rib", [0, 0, z0+l*.52], 1.3*r, .022, DARK, axis="z", repeat=lin(nz=3, sz=.05))], at=[x, y, 0], **k))
        lens(n+"_lens", [x, y, z1], r, .08, F, M, G, c=HULL, **k)
    tube("main", 0, 0, .115, .36, .74)
    x, y = .31, .28
    a = math.degrees(math.atan2(y, x)); d = math.hypot(x, y)
    H.append(grp("arms", [box("arm", [math.cos(math.radians(a))*d*.6, math.sin(math.radians(a))*d*.6, .33], [d*.8, .11, .13], HULL, rotate=[0, 0, a], round=.1)], mirror="xy"))
    M.append(grp("arm_bolts", [bolt("b", [x*.66, y*.66, .395], .026)], mirror="xy"))
    tube("upper", x, y, .077, .27, .58, mirror="x")
    tube("lower", x, -y, .077, .27, .58, mirror="x")
    recolor(G, "#3d5566", "#3fae72")
    return H, F, M, G, Ru, A, Li

def arm_camera():
    H, F, M, G, Ru, A, Li = [], [], [], [], [], [], []
    bz = -.22
    H.append(clip_box("base_plate", [0, .035, bz], [.42, .07, .42], .025, HULL))
    M.append(grp("base_bolts", [grp("four", [cyl("nut", [.158, .08, .158], .028, .035, STEEL, round=.3)], mirror="xz")], at=[0, 0, bz]))
    H.append(cyl("turret", [0, .115, bz], .14, .09, HULL_L, round=.15))
    F.append(cyl("turret_ring", [0, .165, bz], .115, .03, FRAME, round=.2))
    p0, p1, p2 = (.29, bz), (.78, bz-.34), (1.04, -.1)          # (y, z) of shoulder, elbow, wrist
    F.append(box("shoulder_lug", [0, .22, bz], [.09, .13, .14], FRAME, round=.15))
    def link(n, a, b, x, c):
        dy, dz = b[0]-a[0], b[1]-a[1]; l = math.hypot(dy, dz); ang = math.degrees(math.atan2(-dy, dz))
        t = {"at": [0, (a[0]+b[0])/2, (a[1]+b[1])/2], "rotate": [ang, 0, 0]}
        H.append(grp(n, [box("bar", [x, 0, 0], [.045, .13, l], c, round=.1),
                         box("slot", [x, 0, 0], [.1, .035, l*.45], DARK, mode="sub")], **t, mirror="x"))
        F.append(grp(n+"_tie", [box("tie", [0, 0, 0], [2*x, .07, .09], FRAME, round=.15)], **t))
    link("lower", p0, p1, .063, HULL_L)
    link("upper", p1, p2, .032, HULL_L)
    for n, (y, z), r, w in (("shoulder", p0, .072, .17), ("elbow", p1, .078, .17), ("wrist", p2, .055, .12)):
        F.append(eye(n, r, w, c=HULL, at=[0, y, z]))
        M.append(grp(n+"_hex", [S("polygon", "cap", [w*.6, 0, 0], [r, .03, r], FRAME, points=6, axis="x")], at=[0, y, z], mirror="x"))
    # ram in front of the lower link, eyes on lugs off the link
    dy, dz = p1[0]-p0[0], p1[1]-p0[1]; l = math.hypot(dy, dz); ny, nz = -dz/l, dy/l
    on = lambda t, off=0, x=0: [x, p0[0]+dy*t+ny*off, p0[1]+dz*t+nz*off]
    ra, rm, rb = on(.2, .125), on(.52, .125), on(.8, .125)
    rod = lambda n, a, b, r, c: {"name": n, "brush": "cylinder", "from": a, "to": b, "radius": r, "color": c, "blend": 0, "round": 0}
    F.append(rod("ram_barrel", ra, rm, .038, FRAME)); M.append(rod("ram_rod", rm, rb, .02, STEEL))
    for n, t, e in (("lo", .2, ra), ("hi", .8, rb)):
        F.append(rod("lug_"+n, on(t), e, .026, FRAME))
        M.append(cyl("pin_"+n, e, .03, .09, STEEL, axis="x", round=.2))
    A.append(cyl("elbow_band", [0, p1[0], p1[1]], .082, .025, ACCENT, axis="x"))
    y = p2[0]
    F.append(box("neck", [0, y, -.04], [.1, .09, .12], FRAME, round=.15))
    body = clip_box("camera", [0, y, .2], [.34, .32, .4], .055, HULL_L, top=.035)
    body["children"] += [box("band", [0, 0, .06], [1, 1, .012], DARK, mode="seam", blend=.008),
                         box("side", [.17, -.02, -.07], [.08, .17, .2], HULL_D, mode="seam", blend=.008, mirror="x")]
    H.append(body)
    F.append(box("face", [0, y, .405], [.26, .25, .03], FRAME, round=.15))
    lens("eye", [0, y, .42], .085, .12, F, M, G, c=HULL_D)
    A.append(box("tag", [.172, y+.04, .12], [.012, .045, .09], ACCENT, mirror="x"))
    F.append(cyl("gland_cam", [.08, y-.17, .07], .035, .05, FRAME, round=.2))
    F.append(cyl("gland_base", [.115, .165, bz], .032, .05, FRAME, round=.2))
    F.append(grp("clips", [box("clip%d" % i, on(t, 0, .1), [.055, .045, .05], FRAME, round=.2) for i, t in enumerate((.35, .68))]))
    Ru.append(cable([(.08, y-.18, .07), (.11, y-.32, .0), (.13, .78, -.3), tuple(on(.95, 0, .12)), tuple(on(.68, 0, .12)), tuple(on(.35, 0, .12)), (.115, .18, bz)], .02, .5))
    return H, F, M, G, Ru, A, Li

def camera_block():
    H, F, M, G, Ru, A, Li = [], [], [], [], [], [], []
    H.append(clip_plate("mount", .65, .61, .05, .15, FRAME))
    M.append(grp("mount_bolts", [bolt("a", [.292, .095, .05], .022), bolt("b", [.095, .272, .05], .022)], mirror="xy"))
    body = clip_plate("housing", .52, .48, .34, .12, HULL, at=[0, 0, .045], bevel=.075)
    body["children"] += [box("split", [0, 0, .11], [1, 1, .012], DARK, mode="seam", blend=.009),
                         box("side_panel", [-.26, 0, .16], [.1, .2, .14], HULL_D, mode="seam", blend=.009),
                         ]
    H.append(body)
    F.append(clip_plate("bezel", .35, .33, .035, .085, HULL_D, at=[0, 0, .375]))
    M.append(grp("bezel_bolts", [bolt("b", [.135, .08, .41], .016), bolt("c", [.07, .135, .41], .016)], mirror="xy"))
    lens("eye", [0, 0, .41], .095, .085, F, M, G, c=FRAME)
    # top service hatch with two latches and a port strip
    H.append(box("hatch", [0, .25, .2], [.2, .05, .2], HULL_L, round=.2))
    F.append(box("latch", [.06, .262, .304], [.022, .055, .016], FRAME, round=.3, mirror="x"))
    M.append(cyl("latch_pin", [.06, .28, .3], .01, .044, STEEL, axis="x", mirror="x"))
    A.append(box("strip", [0, .277, .17], [.11, .012, .035], ACCENT))
    # side handle on +x, both feet in the housing
    F.append(grp("handle_feet", [box("foot", [.29, .11, .22], [.085, .032, .045], FRAME, round=.2), box("foot2", [.29, -.11, .22], [.085, .032, .045], FRAME, round=.2)]))
    M.append(cyl("handle_bar", [.335, 0, .22], .018, .26, STEEL, round=.35))
    Ru.append(cyl("grip", [.335, 0, .22], .027, .11, RUBBER, round=.25))
    # connector box behind the handle, cable down into a gland on the back plate
    F.append(box("connector", [.272, -.03, .115], [.05, .09, .09], FRAME, round=.15))
    M.append(cyl("gland_nut", [.282, -.09, .115], .028, .04, STEEL, round=.2))
    F.append(cyl("gland_plate", [.26, -.18, .06], .034, .05, FRAME, axis="z", round=.2))
    Ru.append(cable([(.282, -.1, .115), (.29, -.17, .118), (.26, -.18, .07)], .018, .8))
    H.append(grp("visor", [cyl("outer", [0, 0, .47], .146, .13, HULL_L, axis="z"), cyl("inner", [0, 0, .47], .124, .2, HULL_L, axis="z", mode="sub"),
                           box("upper", [0, .24, .47], [.4, .4, .3], HULL_L, mode="intersect")]))
    # cooling fins on -x
    F.append(grp("fins", [box("fin", [-.265, 0, .24], [.05, .022, .15], FRAME, repeat=lin(ny=4, sy=.055))]))
    return H, F, M, G, Ru, A, Li

def antenna_mast_panels():
    H, F, M, G, Ru, A, Li = [], [], [], [], [], [], []
    H.append(clip_box("plate", [0, .035, 0], [.64, .08, .64], .03, FRAME))
    M.append(grp("bolts", [cyl("nut", [.24, .095, .24], .038, .045, STEEL, round=.3)], mirror="xz"))
    H.append(grp("pedestal", [box("block", [0, .2, 0], [.42, .28, .42], HULL, round=.05),
                              box("taper_x", [.27, .3, 0], [.16, .6, 1], HULL, rotate=[0, 0, 18], mode="sub", mirror="x"),
                              box("taper_z", [0, .3, .27], [1, .6, .16], HULL, rotate=[-18, 0, 0], mode="sub", mirror="z"),
                              box("door", [0, .18, .21], [.16, .14, .1], DARK, mode="seam", blend=.01)]))
    F.append(cyl("collar", [0, .37, 0], .17, .07, FRAME, round=.15))
    H.append(cyl("post", [0, .8, 0], .12, .85, HULL_L))
    F.append(grp("clamps", [cyl("clamp", [0, 1.06, 0], .15, .08, FRAME, round=.15, repeat=lin(ny=2, sy=.6))]))
    F.append(grp("rungs", [grp("rung", [cyl("bar", [0, 0, .2], .018, .24, FRAME, axis="x", round=.3), box("stub", [.09, 0, .15], [.03, .03, .11], FRAME, mirror="x")], repeat=lin(ny=2, sy=.23))], at=[0, .66, 0]))
    H.append(grp("head", [cyl("can", [0, 1.48, 0], .18, .5, HULL, round=.08),
                          box("h", [0, 1.57, 0], [1, .012, 1], DARK, mode="seam", blend=.009),
                          box("hatch", [0, 1.42, .18], [.12, .18, .08], HULL_D, mode="seam", blend=.009)]))
    A.append(cyl("band", [0, 1.29, 0], .187, .05, ACCENT))
    H.append(lathe("cone", [0, 1.8, 0], [[.15, -.08], [.13, -.02], [.06, .06], [.06, .1]], HULL_D))
    M.append(cyl("whip", [0, 2.22, 0], .032, .8, STEEL))
    M.append(cyl("whip_knuckle", [0, 2.22, 0], .048, .08, FRAME, round=.3))
    M.append(ball("whip_tip", [0, 2.63, 0], .095, STEEL))
    # three panel antennas round the mast: built at +z, repeated, turned so one is at the back
    pz = .42
    def three(n, kids): return grp(n, [grp("three", kids, repeat=rad(3, 0, "y"))], rotate=[0, 60, 0])
    pan = clip_box("panel", [0, 1.44, pz], [.23, 1.08, .12], .042, HULL_L)
    pan["children"] += [box("cap_lo", [0, -.45, 0], [1, .012, 1], DARK, mode="seam", blend=.009),
                        box("cap_hi", [0, .45, 0], [1, .012, 1], DARK, mode="seam", blend=.009),
                        box("face", [0, 0, .06], [.14, .76, .03], DARK, mode="seam", blend=.008)]
    H.append(three("panels", [pan]))
    arm = lambda n, y: grp(n, [box("tube", [0, 0, .23], [.06, .06, .2], FRAME, round=.15), box("clevis", [0, 0, .335], [.1, .1, .07], FRAME, round=.2)], at=[0, y, 0])
    F.append(three("brackets", [arm("lo", 1.06), arm("hi", 1.66),
                                box("rail", [0, 1.36, pz-.075], [.09, .7, .045], FRAME, round=.15),
                                cyl("jack", [0, .89, pz], .045, .08, FRAME, round=.2),
                                cyl("gland", [0, .76, .12], .045, .06, FRAME, axis="z", round=.2)]))
    M.append(three("tilt_bolts", [cyl("lo", [0, 1.06, .335], .026, .15, STEEL, axis="x", round=.25), cyl("hi", [0, 1.66, .335], .026, .15, STEEL, axis="x", round=.25)]))
    Ru.append(three("cables", [cable([(0, .88, pz), (0, .68, .36), (0, .66, .22), (0, .76, .13)], .028)]))
    return H, F, M, G, Ru, A, Li

def sensor_ball():
    H, F, M, G, Ru, A, Li = [], [], [], [], [], [], []
    foot(.28, H, F, M)
    F.append(cyl("turn", [0, .19, 0], .2, .09, FRAME, round=.15))
    y = .57
    H.append(clip_box("yoke_base", [0, .27, -.02], [.68, .1, .26], .03, HULL))
    H.append(grp("yoke", [box("cheek", [.29, .42, -.02], [.1, .3, .22], HULL, round=.08),
                          cyl("boss", [.29, y, -.02], .14, .1, HULL, axis="x", round=.1),
                          box("line", [.34, .39, -.02], [.06, .14, .1], DARK, mode="seam", blend=.008)], mirror="x"))
    pivot("tilt_pin", [.345, y, -.02], .07, .025, F, M)
    F.append(cyl("axle", [0, y, -.02], .09, .52, FRAME, axis="x"))
    H.append(grp("ball", [ball("shell", [0, y, 0], .48, HULL_L),
                          box("flat", [0, y, .185+.3], [.6, .6, .6], HULL_L, mode="sub"),
                          box("recess", [0, y, .235], [.2, .33, .2], DARK, mode="sub"),
                          box("ring", [0, y, -.37], [1, 1, .6], DARK, mode="seam", blend=.01),
                          box("rear", [0, y-.02, -.24], [.2, .18, .12], DARK, mode="seam", blend=.01)]))
    F.append(grp("rim", [ball("shell", [0, y, 0], .496, FRAME), box("flat", [0, y, .192+.3], [.6, .6, .6], FRAME, mode="sub"),
                         box("outer", [0, y, .2], [.236, .366, .2], FRAME, mode="intersect"), box("inner", [0, y, .2], [.2, .33, .3], FRAME, mode="sub")]))
    F.append(box("strip", [0, y, .14], [.205, .335, .03], HULL_D))
    lens("top", [0, y+.07, .155], .068, .045, F, M, G, c=FRAME)
    lens("bot", [0, y-.085, .155], .049, .04, F, M, G, c=FRAME)
    A.append(cyl("boss_mark", [.338, y, -.02], .115, .016, ACCENT, axis="x", mirror="x"))
    return H, F, M, G, Ru, A, Li

def camera_hooded():
    H, F, M, G, Ru, A, Li = [], [], [], [], [], [], []
    F.append(cyl("disc", [0, .03, -.04], .18, .06, FRAME, round=.2))
    M.append(grp("foot_bolts", [cyl("nut", [0, .065, 0], .02, .03, STEEL, round=.3)], at=[0, 0, -.04], repeat=rad(6, .145, "y")))
    H.append(cyl("race", [0, .09, -.04], .12, .06, HULL, round=.15))
    Ru.append(cyl("neck", [0, .14, -.04], .08, .08, RUBBER, round=.2))
    F.append(cyl("swivel", [0, .185, -.04], .11, .04, FRAME, round=.2))
    F.append(box("saddle", [0, .22, -.04], [.22, .06, .26], FRAME, round=.1))
    y = .42
    body = clip_box("body", [0, y, -.06], [.36, .34, .64], .06, HULL)
    body["children"] += [box("split", [0, 0, -.04], [1, 1, .012], DARK, mode="seam", blend=.009),
                         box("side", [.18, -.04, -.18], [.08, .16, .18], HULL_D, mode="seam", blend=.009, mirror="x"),
                         box("back", [0, 0, -.33], [.22, .2, .08], HULL_D, mode="sub", round=.1)]
    H.append(body)
    # rain hood: a shell over the top and upper sides, running past the lens, its cheeks cut back on a slant
    hood = clip_box("shell", [0, 0, 0], [.42, .4, .58], .05, HULL_L)
    hood["children"] += [clip_box("inner", [0, -.04, 0], [.35, .39, 1], .06, HULL_D, mode="sub"),
                         box("open_below", [0, -.24, 0], [1, .34, 1], HULL_L, mode="sub"),
                         box("slant", [0, -.14, .34], [1, .3, .42], HULL_L, rotate=[-45, 0, 0], mode="sub"),
                         box("split", [0, 0, -.02], [1, 1, .012], DARK, mode="seam", blend=.009),
                         box("vent", [0, .2, -.16], [.18, .08, .14], DARK, mode="seam", blend=.009)]
    H.append(grp("hood", [hood], at=[0, y+.01, .16]))
    M.append(grp("hood_bolts", [cyl("nut", [.21, y+.07, .0], .017, .02, STEEL, axis="x", repeat=lin(nz=2, sz=.3))], at=[0, 0, .09], mirror="x"))
    F.append(clip_plate("face", .31, .29, .03, .06, FRAME, at=[0, y-.005, .25]))
    lens("eye", [0, y-.005, .28], .1, .1, F, M, G, c=HULL_D)
    F.append(box("lamp_case", [.2, y-.1, .17], [.065, .08, .11], FRAME, round=.2))
    M.append(cyl("lamp_bezel", [.202, y-.1, .228], .03, .02, STEEL, axis="z"))
    Li.append(cyl("lamp", [.202, y-.1, .236], .022, .02, LIGHT, axis="z", round=.3))
    A.append(box("tag", [.181, y-.09, .05], [.012, .035, .12], ACCENT, mirror="x"))
    F.append(cyl("gland_back", [0, y-.03, -.36], .045, .06, FRAME, axis="z", round=.2))
    F.append(cyl("gland_foot", [0, .09, -.21], .035, .07, FRAME, axis="z", round=.2))
    Ru.append(cable([(0, y-.03, -.37), (0, y-.07, -.43), (0, .14, -.34), (0, .09, -.23)], .025))
    return H, F, M, G, Ru, A, Li

ABOUT = {
    "scope_cluster": "Five-lens scope head: a long central scope and four shorter ribbed scopes with green lenses on arms from a clipped head, turned by a toothed rotary drum. Mounts by the bolted flange on z = 0.",
    "arm_camera": "Boxy camera on a folding arm: two slotted twin-bar links with disc joints at shoulder, elbow and wrist, cable from camera to arm. Stands on a bolted plate with a turret.",
    "camera_block": "Armoured hull camera: faceted octagonal housing with a bolted bezel and deep lens, side handle, cooling fins, top service hatch. Back plate bolts to a hull on z = 0.",
    "antenna_mast_panels": "Antenna mast: bolted pedestal, post, equipment canister and whip, two panel antennas on arms with feed cables into the post. Stands on y = 0.",
    "sensor_ball": "Gimbal sensor ball with two stacked lenses on a flat face, tilting on pins in a yoke. Stands on a bolted swivel ring.",
    "camera_hooded": "Long box camera with a slant-cut rain hood over a big lens, cable from the back into the foot. Stands on a bolted swivel foot.",
}

if __name__ == "__main__":
    for i in sys.argv[1:] or ABOUT:
        d = ROOT / i / "candidates"
        nums = [int(p.stem[1:]) for p in d.glob("c*.json")]
        out = d / f"c{max(nums, default=0) + 1:02d}.json"
        json.dump({"about": ABOUT[i], "layers": [L(n, v, r, m) for (n, r, m), v in zip(LAYERS, globals()[i]()) if v]}, open(out, "w"), indent=1)
        print(i, out.name)
