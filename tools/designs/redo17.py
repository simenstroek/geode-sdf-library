"""REDO17: scooter, wheelchair, factory, well, traffic light, violin, chainsaw, trampoline, fence, remote, razor, toothbrush.
Usage: python tools/designs/redo17.py type[:cNN] ...   (writes candidates/cNN.json)"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L

FUN, DIRS = {}, {}
def design(path, c="c02"):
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
def oval(n, a, sx, sy, sz, c, **k): return S("sphere", n, P(*a), P(sx, sy, sz), c, **k)
def ez(n, x, y, a, b, z0, z1, c, **k):
    """Elliptic slab facing +z, half widths a, b."""
    return S("cylinder", n, P(x, y, (z0+z1)/2), P(2*a, z1-z0, 2*b), c, axis="z", **k)
def rod(n, a, b, r, c, rd=1, **k): return {"name": n, "brush": "cylinder", "from": P(*a), "to": P(*b), "radius": r5(r), "color": c, "round": rd, "blend": k.pop("blend", 0), **k}
def bent(n, pts, r, c, f=.05, seg=5, **k):
    """A tube along a polyline, its corners bent on a radius of about f."""
    def toward(a, b, d):
        l = math.dist(a, b); t = min(d, l*.48)/l
        return tuple(a[i]+(b[i]-a[i])*t for i in range(3))
    path = [pts[0]]
    for a, b, c_ in zip(pts, pts[1:], pts[2:]):
        p, q = toward(b, a, f), toward(b, c_, f)
        for i in range(seg+1):
            t = i/seg
            path.append(tuple((1-t)**2*p[j]+2*t*(1-t)*b[j]+t*t*q[j] for j in range(3)))
    path.append(pts[-1])
    return grp(n, [rod(f"{n}{i}", a, b, r, c) for i, (a, b) in enumerate(zip(path, path[1:])) if math.dist(a, b) > 1e-4], **k)
def sweep(n, pts, c, sub=7, blend=0, **k):
    """A smooth tapering rod through (x, y, z, radius) points."""
    q = [pts[0], *pts, pts[-1]]; path = []
    for a, b, c_, d in zip(q, q[1:], q[2:], q[3:]):
        for i in range(sub):
            t = i/sub
            path.append(tuple(.5*(2*b[j]+(c_[j]-a[j])*t+(2*a[j]-5*b[j]+4*c_[j]-d[j])*t*t+(3*b[j]-a[j]-3*c_[j]+d[j])*t**3) for j in range(4)))
    path.append(pts[-1])
    return grp(n, [rod(f"{n}{i}", a[:3], b[:3], (a[3]+b[3])/2, c, blend=blend) for i, (a, b) in enumerate(zip(path, path[1:]))], **k)
def lx(n, at, prof, c, **k): return lathe(n, P(*at), [P(*p) for p in prof], c, rotate=[0, 0, -90], **k)
def torus(n, at, R, t, c, axis="x"):
    """Ring of round-ish section, mean radius R, half thickness t."""
    prof = [P(R-t*.3, -t), P(R+t*.6, -t*.8), P(R+t, 0), P(R+t*.6, t*.8), P(R-t*.3, t)]
    kids = [lathe("out", [0, 0, 0], prof, c), cyl("in", [0, 0, 0], R-t, 4*t, c, mode="sub")]
    return grp(n, kids, at=P(*at), **({"rotate": [0, 0, -90]} if axis == "x" else {"rotate": [90, 0, 0]} if axis == "z" else {}))
def M(m, *fin, **k):
    d = {"material": m, **k}
    if fin: d["finish"] = list(fin)
    return d
def tags(is_, aka, mount, layers, **k): return {"schema": 1, "is": is_, "aka": aka, "mount": mount, "layers": layers, **k}
def out(about, tg, layers): return {"about": about, "tags": tg, "layers": layers}

# ====================================================================== SCOOTER
@design("vehicles/props/vehicles/scooter")
def scooter():
    T, TD, CR, DK, DK2, STL, CHR = "#2fb3b0", "#1d7573", "#efe6cc", "#33373e", "#1d2025", "#8b939b", "#d8dde2"
    RW = .21; ZF, ZR = .66, -.6
    st = []
    # rear body: one rounded cowl over the engine and wheel
    cow = [oval("bulb", (.115, .49, -.64), .36, .46, .74, T, mirror="x"),
           bx("waist", -.13, .13, .34, .73, -.7, -.16, T, round=.55, blend=.08),
           bx("front_wall", -.14, .14, .27, .70, -.36, -.13, T, round=.55, blend=.06),
           bx("under", -.5, .5, -.2, .29, -1.3, .1, DK, mode="sub"),
           cylx("well", -.105, .105, RW+.055, DK2, y=RW, z=ZR, mode="sub"),
           bx("flat_top", -.5, .5, .735, 1.2, -1.2, -.06, TD, mode="sub"),
           oval("panel", (.295, .49, -.66), .06, .31, .52, TD, mode="seam", blend=.012, mirror="x"),
           grp("vents", [box("vent", [0, 0, 0], [.14, .016, .17], DK2, round=.4)], at=[.29, .44, -.76], mode="sub", repeat=lin(1, 4, 1, 0, .042, 0)),
           grp("vents_l", [box("vent", [0, 0, 0], [.14, .016, .17], DK2, round=.4)], at=[-.29, .44, -.76], mode="sub", repeat=lin(1, 4, 1, 0, .042, 0))]
    st.append(grp("Cowls", cow))
    st += [grp("trim_strip", [rod("s", (.291, .54, -.5), (.295, .54, -.72), .011, CHR)], mirror="x"),
           oval("tail_lamp_rim", (0, .56, -.985), .12, .1, .08, CHR), oval("tail_lamp", (0, .56, -1.01), .085, .07, .07, "#d6231c"),
           bx("plate", -.085, .085, .34, .46, -.975, -.945, CR, round=.15), bx("plate_arm", -.03, .03, .42, .54, -.96, -.9, DK)]
    # floor board with rubber strips
    st += [bx("floor", -.2, .2, .215, .285, -.3, .33, T, round=.25),
           bx("sill", .175, .215, .22, .29, -.3, .34, TD, round=.6, mirror="x"),
           rod("sill_bead", (.212, .29, -.22), (.212, .29, .3), .01, CHR), rod("sill_bead2", (-.212, .29, -.22), (-.212, .29, .3), .01, CHR),
           grp("strips", [bx("strip", -.014, .014, .278, .298, -.14, .25, DK2, round=.4)], repeat=lin(5, 1, 1, .065, 0, 0)),
           bx("tunnel", -.05, .05, .23, .33, -.2, .0, T, round=.5, blend=.03)]
    # leg shield: a curved sheet leaning back, flowing into the floor
    R = .42
    shell = lambda nm, ro, ri, col: grp(nm, [cyly("o", -.12, .8, ro, col, z=-R), cyly("i", -.5, 1.2, ri, col, z=-R, mode="sub"),
                                            bx("front", -.6, .6, -.5, 1.2, -.2, .3, col, mode="intersect")])
    shield = [shell("sheet", R+.012, R-.016, T),
              grp("outline", [bx("low", -.19, .19, -.3, .45, -.5, .3, T), ez("top", 0, .5, .24, .24, -.5, .3, T), bx("mid", -.24, .24, .22, .5, -.5, .3, T, round=.2)], mode="intersect"),
              bx("floor_cut", -.6, .6, -.6, -.03, -.5, .5, T, mode="sub")]
    st.append(grp("LegShield", shield, at=[0, .275, .46], rotate=[-17, 0, 0]))
    bead = [bent("edge", [(0, .735, .012), (.135, .69, -.01), (.232, .52, -.055), (.236, .24, -.058), (.188, .02, -.032)], .012, CHR, f=.09)]
    st.append(grp("Bead", [grp("half", bead, mirror="x")], at=[0, .275, .46], rotate=[-17, 0, 0]))
    st += [grp("fillet", [bx("b", -.19, .19, .215, .34, .28, .42, T),
                          cylx("c", -.3, .3, .1, T, y=.385, z=.29, mode="sub")]),
           grp("nose", [oval("spine", (0, .35, .012), .13, .66, .09, T),
                        grp("slot", [bx("s", -.028, .028, -.007, .007, .02, .09, DK2, round=.5)], at=[0, .34, 0], mode="sub", repeat=lin(1, 4, 1, 0, .036, 0))],
               at=[0, .275, .46], rotate=[-17, 0, 0])]
    # front mudguard hugging the wheel, fork, steering column
    guard = [oval("out", (0, .27, ZF), .25, .4, .60, T), cylx("in", -.085, .085, RW+.028, DK2, y=RW, z=ZF, mode="sub"),
             bx("cut", -.3, .3, -.1, .235, .2, 1.2, DK, mode="sub"), box("rear_cut", [0, .16, ZF-.36], [.4, .3, .2], DK, mode="sub")]
    st.append(grp("Guard", guard))
    st += [rod("guard_rib", (0, .462, ZF-.07), (0, .462, ZF+.09), .012, CHR),
           rod("column", (0, .42, .575), (0, 1.0, .385), .036, T), rod("stem", (0, .28, .625), (0, .56, .53), .03, STL),
           rod("fork_arm", (-.098, .36, .6), (-.098, .21, ZF), .022, STL), rod("fork_bridge", (-.098, .36, .6), (0, .44, .57), .024, STL),
           cylx("front_axle", -.12, .055, .022, STL, y=RW, z=ZF)]
    # handlebar cowl with lamp
    HY, HZ = 1.03, .385
    st += [grp("head", [oval("nacelle", (0, HY, HZ), .2, .17, .22, T), bx("wings", -.19, .19, HY-.04, HY+.025, HZ-.05, HZ+.03, T, round=.45, blend=.05),
                        cylz("socket", HZ+.06, HZ+.2, .068, DK2, y=HY, mode="sub"), bx("dial", -.04, .04, HY+.07, HY+.12, HZ-.07, HZ-.005, DK2, mode="sub", round=.4)]),
           torus("lamp_rim", (0, HY, HZ+.103), .066, .012, CHR, axis="z"), cylz("reflector", HZ+.04, HZ+.07, .066, CHR, y=HY),
           cylx("bar", -.3, .3, .017, CHR, y=HY, z=HZ-.02),
           grp("levers", [bent("lever", [(.17, HY, HZ), (.2, HY-.005, HZ+.06), (.31, HY-.012, HZ+.065)], .011, CHR, f=.035),
                          rod("mirror_stalk", (.13, HY+.02, HZ-.03), (.29, HY+.235, HZ-.01), .011, CHR),
                          cylz("mirror_case", HZ-.03, HZ+.012, .058, CHR, x=.3, y=HY+.27, round=.5), cylz("mirror_face", HZ-.042, HZ-.02, .044, "#8fb6d4", x=.3, y=HY+.27),
                          oval("blinker", (.11, HY-.02, HZ+.08), .05, .04, .04, "#f3a11c")], mirror="x")]
    # engine, exhaust, stand, grab rail
    st += [bx("engine", -.12, .12, .17, .34, -.46, -.14, DK, round=.25), cylx("crank", -.17, .17, .08, STL, y=.24, z=-.36, round=.25),
           grp("fins", [bx("fin", -.14, .14, .14, .22, -.008, .008, STL)], at=[0, 0, -.2], repeat=lin(1, 1, 4, 0, 0, .032)),
           cylx("swing", -.13, -.05, .045, DK, y=RW+.01, z=ZR+.13), rod("arm", (-.105, .23, -.4), (-.105, RW, ZR), .035, STL),
           cylx("rear_axle", -.125, .02, .022, STL, y=RW, z=ZR),
           bent("exhaust", [(.09, .2, -.3), (.15, .17, -.45), (.17, .19, -.6)], .028, STL, f=.06),
           rod("muffler", (.18, .17, -.6), (.19, .2, -.84), .042, CHR, rd=.5), rod("tip", (.19, .2, -.83), (.194, .21, -.9), .022, DK2),
           grp("stand", [bent("leg", [(.04, .25, -.13), (.14, .02, -.08)], .018, DK), bx("foot", .11, .18, 0, .028, -.11, -.05, DK, round=.3)], mirror="x"),
           cylx("stand_bar", -.09, .09, .014, DK, y=.13, z=-.103),
           grp("rail", [bent("r", [(.12, .73, -.78), (.135, .84, -.92), (0, .85, -.97)], .015, CHR, f=.1), rod("post", (.13, .7, -.86), (.135, .83, -.9), .012, CHR)], mirror="x")]
    seat = [bx("base", -.15, .15, .725, .765, -.9, -.13, DK2, round=.4),
            grp("Rider", [bx("s", -.155, .155, .75, .84, -.52, -.12, "#3a3330", round=.6), oval("dish", (0, .93, -.3), .5, .2, .34, "#3a3330", mode="sub")]),
            bx("pillion", -.14, .14, .76, .885, -.86, -.47, "#3a3330", round=.6, blend=.025),
            bx("seam", -.3, .3, .76, .95, -.488, -.474, "#15120f", mode="seam", blend=.012),
            bx("pipe", -.146, .146, .775, .783, -1.0, -.1, "#8a7e74", mode="seam", blend=.008)]
    grips = [grp("grips", [cylx("grip", .245, .355, .027, DK2, y=HY, z=HZ-.02, round=.3), grp("rings", [cylx("r", -.004, .004, .031, DK2)], at=[.3, HY, HZ-.02], repeat=lin(4, 1, 1, .024, 0, 0))], mirror="x")]
    lens = [oval("lens", (0, HY, HZ+.082), .125, .125, .06, "#f4f3df")]
    lay = [L("Steel", st, .3, .5), L("Leather_seat", seat, .65), L("Rubber_grips", grips), L("Clear_glass", lens, .08, .1)]
    def wheel(i, z, side):
        prof = [P(.12, -.062), P(.17, -.058), P(.2, -.045), P(RW, -.02), P(RW, .02), P(.2, .045), P(.17, .058), P(.12, .062)]
        ty = [lx("tyre", (0, RW, z), [(a, b) for a, b in prof], DK2), cylx("bore", -.2, .2, .132, DK2, y=RW, z=z, mode="sub"),
              torus("groove", (0, RW, z), RW+.004, .009, "#101216") | {"mode": "sub"}]
        rim = [cylx("barrel", -.044, .044, .137, CHR, y=RW, z=z), torus("lip", (.038, RW, z), .12, .012, CHR),
               torus("lip2", (-.038, RW, z), .12, .012, CHR),
               cylx("hub", -.062, .062, .058, STL, y=RW, z=z, round=.25), cylx("cap", -.074, .074, .028, CHR, y=RW, z=z, round=.5),
               grp("holes", [cylx("h", -.2, .2, .02, DK2)], at=[0, RW, z], mode="sub", repeat=rad(6, .086, "x")),
               grp("nuts", [cylx("n", -.066, .066, .009, CHR)], at=[0, RW, z], repeat=rad(6, .042, "x"))]
        return [L(f"Rubber_wheel_{i}", ty, .85), L(f"Steel_wheel_{i}", rim, .3, .5)]
    lay += wheel(1, ZF, 1) + wheel(2, ZR, 1)
    tg = tags("scooter", ["motor scooter", "moped", "vespa"], "ground",
              {"Steel": M("steel", "painted"), "Leather_seat": M("leather"), "Rubber_grips": M("rubber"), "Clear_glass": M("clear_glass"),
               "Rubber_wheel_1": M("rubber"), "Steel_wheel_1": M("steel"), "Rubber_wheel_2": M("rubber"), "Steel_wheel_2": M("steel")}, setting=["street"],
              parts={f"wheel_{i}": {"layers": [f"Rubber_wheel_{i}", f"Steel_wheel_{i}"], "joint": "spin", "pivot": [0, RW, z], "axis": [1, 0, 0]} for i, z in ((1, ZF), (2, ZR))})
    return out("Motor scooter: rounded rear cowls with vents over the engine, floor board curving into a bent leg shield, hugging front mudguard, handlebar cowl with lamp, stepped saddle.", tg, lay)

# ====================================================================== WHEELCHAIR
@design("vehicles/props/vehicles/wheelchair")
def wheelchair():
    STL, CHR, DK, CL, CLD, PL, TY = "#9aa3ac", "#ccd3da", "#565d66", "#2b3f66", "#18243c", "#23262c", "#17181c"
    RB, ZB, XB = .31, -.14, .325; RC, ZC, XC = .085, .33, .235
    st = []
    side = [bent("seat_rail", [(.215, .48, -.24), (.215, .49, .23), (.215, .43, .31), (.215, .17, .47)], .015, STL, f=.07),
            bent("back_post", [(.215, .28, -.2), (.215, .50, -.2), (.215, .93, -.265), (.215, .945, -.37)], .015, STL, f=.05),
            bent("low_rail", [(.215, .28, -.2), (.215, .24, .14), (.215, .2, .30), (XC, .23, ZC-.005)], .015, STL, f=.07),
            rod("front_post", (.215, .235, .2), (.215, .50, .22), .014, STL),
            bent("arm", [(.245, .46, .21), (.262, .655, .19), (.262, .66, -.19), (.225, .66, -.215)], .013, CHR, f=.07),
            rod("caster_head", (XC, .17, ZC), (XC, .27, ZC), .026, DK, rd=.3), rod("caster_tie", (.215, .25, .2), (XC, .23, ZC), .014, STL),
            rod("fork_top", (XC-.038, .185, ZC), (XC+.038, .185, ZC), .014, DK, rd=.4),
            rod("leg_o", (XC+.033, .185, ZC), (XC+.033, RC, ZC-.01), .011, DK),
            rod("leg_i", (XC-.033, .185, ZC), (XC-.033, RC, ZC-.01), .011, DK),
            cylx("caster_axle", XC-.045, XC+.045, .011, CHR, y=RC, z=ZC-.01),
            cylx("axle", .2, XB-.02, .018, CHR, y=RB, z=ZB),
            bx("axle_plate", .2, .235, .255, .34, ZB-.06, ZB+.06, DK, round=.2),
            rod("hinge_pin", (.215, .15, .465), (.215, .2, .455), .022, DK, rd=.3),
            rod("rest_bar", (.215, .17, .47), (.2, .085, .49), .012, STL),
            # brake
            bx("brake_mount", .215, .27, .44, .49, .115, .155, DK, round=.2), cylx("brake_shoe", .26, .36, .012, DK, y=.465, z=.17),
            bent("brake_lever", [(.262, .47, .135), (.28, .56, .17), (.28, .63, .2)], .010, CHR, f=.04), ball("brake_knob", [.28, .635, .202], .032, PL)]
    st.append(grp("Sides", side, mirror="x"))
    st += [rod("cross_a", (-.215, .235, -.09), (.215, .45, -.09), .013, STL), rod("cross_b", (.215, .235, -.09), (-.215, .45, -.09), .013, STL),
           cylz("cross_bolt", -.115, -.065, .024, DK, y=.343), rod("back_brace", (-.215, .6, -.217), (.215, .6, -.217), .011, STL)]
    cloth = [grp("Seat", [bx("sheet", -.218, .218, .462, .506, -.21, .23, CL, round=.3), oval("sag", (0, .575, 0), .52, .16, 1.1, CL, mode="sub"),
                          bx("hem_f", -.19, .19, .4, .6, .197, .205, CLD, mode="seam", blend=.008), bx("hem_s", -.185, -.177, .4, .6, -.3, .3, CLD, mode="seam", blend=.008),
                          bx("hem_s2", .177, .185, .4, .6, -.3, .3, CLD, mode="seam", blend=.008), bx("mid", -.004, .004, .4, .6, -.3, .3, CLD, mode="seam", blend=.006)]),
             grp("Back", [bx("sheet", -.22, .22, -.19, .19, -.017, .017, CL, round=.3), oval("sag", (0, 0, .075), .5, .9, .13, CL, mode="sub"),
                          grp("stitch", [bx("s", -.003, .003, -.17, .17, -.05, .05, CLD)], mode="seam", blend=.006, repeat=lin(5, 1, 1, .062, 0, 0)),
                          bx("hem_t", -.3, .3, .155, .163, -.1, .1, CLD, mode="seam", blend=.008), bx("hem_b", -.3, .3, -.163, -.155, -.1, .1, CLD, mode="seam", blend=.008)],
                 at=[0, .73, -.228], rotate=[-8.5, 0, 0]),
             bx("calf_strap", -.21, .21, .255, .325, .37, .392, CL, round=.3)]
    pl = [grp("pads", [bx("pad", .228, .296, .665, .702, -.17, .16, PL, round=.55), bx("guard", .236, .25, .49, .64, -.17, .1, PL, round=.2),
                       rod("grip", (.215, .945, -.30), (.215, .945, -.405), .024, PL, rd=.5), grp("rings", [cylz("r", -.004, .004, .027, PL, x=.215, y=.945)], at=[0, 0, -.355], repeat=lin(1, 1, 4, 0, 0, .022)),
                       grp("rest", [bx("plate", .06, .225, .06, .082, .455, .575, PL, round=.25), grp("ribs", [bx("rib", .08, .205, .08, .088, -.006, .006, DK)], at=[0, 0, .515], repeat=lin(1, 1, 4, 0, 0, .027)),
                                    bx("lip", .06, .225, .065, .105, .455, .47, PL, round=.4)])], mirror="x")]
    st_layers = [L("Steel", st, .3, .6), L("Cloth", cloth), L("Plastic", pl, .4)]
    for i, s in ((1, 1), (2, -1)):
        x = XB*s
        ty = [torus("tyre", (x, RB, ZB), RB-.022, .021, TY), torus("tread", (x, RB, ZB), RB+.002, .006, "#0c0d0f") | {"mode": "sub"}]
        rim = [torus("rim", (x, RB, ZB), RB-.052, .012, CHR), torus("push_rim", (x+.052*s, RB, ZB), RB-.062, .011, STL),
               grp("standoffs", [cylx("s", -.03, .03, .007, STL)], at=[x+.026*s, RB, ZB], repeat=rad(6, RB-.06, "x")),
               grp("spokes", [rod(f"sp{k}", (x+(.03 if k%2 else -.03), RB+.05*cs(k*22.5+11), ZB+.05*sn(k*22.5+11)), (x, RB+(RB-.05)*cs(k*22.5), ZB+(RB-.05)*sn(k*22.5)), .0055, CHR) for k in range(16)]),
               cylx("hub", x-.04, x+.04, .045, DK, y=RB, z=ZB, round=.2), cylx("flange", x-.022, x+.022, .06, CHR, y=RB, z=ZB, round=.2),
               cylx("cap", x-.052, x+.052, .02, CHR, y=RB, z=ZB, round=.5)]
        st_layers += [L(f"Rubber_wheel_{i}", ty, .85), L(f"Steel_wheel_{i}", rim, .3, .6)]
    for i, s in ((3, 1), (4, -1)):
        x = XC*s; z = ZC-.01
        ty = [cylx("tyre", x-.022, x+.022, RC, TY, y=RC, z=z, round=.35), cylx("recess", x+.014, x+.05, .05, TY, y=RC, z=z, mode="sub"), cylx("recess2", x-.05, x-.014, .05, TY, y=RC, z=z, mode="sub")]
        hub = [cylx("disc", x-.016, x+.016, .052, CHR, y=RC, z=z), cylx("boss", x-.024, x+.024, .019, DK, y=RC, z=z, round=.4),
               grp("holes", [cylx("h", -.1, .1, .011, DK)], at=[x, RC, z], mode="sub", repeat=rad(5, .033, "x"))]
        st_layers += [L(f"Rubber_wheel_{i}", ty, .85), L(f"Steel_wheel_{i}", hub, .3, .6)]
    names = {l["name"]: M("rubber") if l["name"].startswith("Rubber") else M("steel") for l in st_layers}
    names |= {"Cloth": M("cloth"), "Plastic": M("plastic")}
    parts = {}
    for i, (x, y, z) in enumerate(((XB, RB, ZB), (-XB, RB, ZB), (XC, RC, ZC-.01), (-XC, RC, ZC-.01)), 1):
        parts[f"wheel_{i}"] = {"layers": [f"Rubber_wheel_{i}", f"Steel_wheel_{i}"], "joint": "spin", "pivot": P(x, y, z), "axis": [1, 0, 0]}
    tg = tags("wheelchair", ["wheel chair"], "ground", names, setting=["home"], parts=parts)
    return out("Manual wheelchair: bent tube side frames with a crossed brace, sling seat and back with seams, arm pads, push rims on spoked wheels, casters in forks, swing footrests, brakes.", tg, st_layers)

# ====================================================================== FACTORY
def arch_shape(n, w, h, z0, z1, c, **k):
    """Window or door outline, bottom centre at the origin: straight sides, round top (total height h)."""
    a = w/2
    return grp(n, [bx("r", -a, a, 0, h-a, z0, z1, c), cylz("a", z0, z1, a, c, y=h-a)], **k)
def under(n, x0, x1, y0, y1, z0, z1, c, **k):
    """Right-angled tooth: flat bottom at y0, rising from (x0, y0) to (x1, y1)."""
    an = math.atan2(y1-y0, x1-x0); l = math.hypot(x1-x0, y1-y0); t = 3
    mx, my = (x0+x1)/2 + math.sin(an)*t/2, (y0+y1)/2 - math.cos(an)*t/2
    return grp(n, [bx("r", x0, x1, y0, y1, z0, z1, c), box("slope", P(mx, my, (z0+z1)/2), P(l*1.4, t, z1-z0+.4), c, rotate=[0, 0, r5(math.degrees(an))], mode="intersect")], **k)

@design("everyday/architecture/buildings/factory")
def factory():
    BR, BR2, MORT, CON, CON2, RF, RF2, STL, DK, GL = "#b4553a", "#98422d", "#7d4030", "#b9b4aa", "#8f8a81", "#66727f", "#4a545f", "#3d4650", "#232a33", "#9cc4dc"
    X0, X1, D, H = -4.6, 2.8, 2.8, 3.8; CX = (X0+X1)/2; FL = .5
    TN = 3; TW = (X1-X0)/TN; TH = 1.25
    brick = [bx("hall", X0, X1, 0, H, -D, D, BR)]
    # windows: (position on a face, face) ; face: yaw, distance of the wall plane
    wins = []
    for x in (-3.65, 1.75): wins.append((x, 1.1, D, 0, 1.15, 2.1))
    for x in (-3.6, -1.85, -.1, 1.75): wins.append((-x, 1.0, D, 180, 1.15, 2.0))
    for z in (-1.6, 0, 1.6): wins.append((z, 1.0, -X0, -90, 1.15, 2.0))
    for z in (.7, 2.0): wins.append((-z, .85, X1, 90, 1.15, 2.0))
    def face(u, yaw, dist, y):
        t = math.radians(yaw)
        return P(u*math.cos(t)+dist*math.sin(t), y, -u*math.sin(t)+dist*math.cos(t))
    glass, frame, sills = [], [], []
    for i, (u, w, dist, yaw, y, h) in enumerate(wins):
        a = face(u, yaw, dist, y)
        brick.append(grp(f"reveal{i}", [arch_shape("cut", w, h, -.2, .3, "#5a2e24")], at=a, rotate=[0, yaw, 0], mode="sub"))
        glass.append(grp(f"glass{i}", [arch_shape("g", w-.04, h-.02, -.19, -.15, GL)], at=a, rotate=[0, yaw, 0]))
        frame.append(grp(f"frame{i}", [grp("ring", [arch_shape("o", w+.02, h+.01, -.17, -.09, "#e6e2d6"), grp("i", [arch_shape("i", w-.14, h-.16, -.5, .5, "#e6e2d6")], at=[0, .08, 0], mode="sub")]),
                                       bx("mv", -.028, .028, 0, h-.05, -.165, -.11, "#e6e2d6"), bx("mh", -w/2, w/2, h*.33-.025, h*.33+.025, -.165, -.11, "#e6e2d6"),
                                       bx("mh2", -w/2, w/2, h-w/2-.025, h-w/2+.025, -.165, -.11, "#e6e2d6")], at=a, rotate=[0, yaw, 0]))
        sills.append(grp(f"sill{i}", [bx("sill", -w/2-.09, w/2+.09, -.11, .0, -.19, .1, CON, round=.1),
                                      grp("arch", [cylz("o", -.05, .06, w/2+.17, BR2), cylz("i", -.3, .3, w/2, BR2, mode="sub"), bx("lowcut", -2, 2, -2, 0, -1, 1, BR2, mode="sub")], at=[0, h-w/2, 0]),
                                      bx("key", -.08, .08, h-.03, h+.22, -.05, .09, CON, round=.08)], at=a, rotate=[0, yaw, 0]))
    # brick courses as fine bed joints all round
    brick.append(grp("beds", [grp("ring", [bx("o", X0-.3, X1+.3, -.008, .008, -D-.3, D+.3, MORT), bx("i", X0+.02, X1-.02, -.1, .1, -D+.02, D-.02, MORT, mode="sub")])],
                     at=[0, 1.95, 0], mode="sub", repeat=lin(1, 14, 1, 0, .235, 0)))
    brick.append(grp("door_hole", [bx("h", -2.5, .5, FL, 3.15, D-.45, D+.4, "#3a211b")], mode="sub"))
    # piers, plinth, cornice
    for x in (X0+.1, -2.75, .75, X1-.1):
        brick.append(grp(f"pier{x}", [bx("p", x-.2, x+.2, 0, H-.05, D-.1, D+.14, BR2), bx("cap", x-.25, x+.25, H-.35, H-.2, D-.1, D+.18, BR2)], mirror="z"))
    for z in (-.85, .85):
        brick.append(bx(f"pier_w{z}", X0-.14, X0+.1, 0, H-.05, z-.2, z+.2, BR2))
    teeth, roof = [], []
    for i in range(TN):
        a, b = X0+i*TW, X0+(i+1)*TW
        brick.append(under(f"gable{i}", a, b, H-.01, H+TH, D-.3, D, BR, mirror="z"))
        an = math.degrees(math.atan2(TH, TW)); l = math.hypot(TW, TH); mx, my = (a+b)/2, H+TH/2+.06
        roof.append(grp(f"slope{i}", [bx("plate", -l/2-.06, l/2+.02, -.045, .045, -D-.18, D+.18, RF),
                                      grp("seams", [bx("s", -l/2-.06, l/2+.02, .03, .1, -.03, .03, RF2)], at=[0, 0, 0], repeat=lin(1, 1, 13, 0, 0, .47)),
                                      bx("eave", -l/2-.1, -l/2+.02, -.07, .07, -D-.2, D+.2, RF2), bx("ridge", l/2-.09, l/2+.07, -.02, .12, -D-.2, D+.2, RF2, round=.2)],
                        at=P(mx, my, 0), rotate=[0, 0, r5(an)]))
        # steep glazed side
        glass.append(bx(f"toothglass{i}", b-.09, b-.05, H+.14, H+TH-.06, -D+.3, D-.3, GL))
        frame += [bx(f"tg_sill{i}", b-.14, b+.02, H, H+.16, -D+.28, D-.28, RF2), bx(f"tg_head{i}", b-.13, b-.01, H+TH-.12, H+TH+.02, -D+.28, D-.28, RF2),
                  grp(f"tg_bars{i}", [bx("bar", -.03, .03, H+.12, H+TH-.08, -.03, .03, "#e6e2d6")], at=[b-.05, 0, 0], repeat=lin(1, 1, 9, 0, 0, .575)),
                  bx(f"tg_mid{i}", b-.08, b-.02, H+.62, H+.67, -D+.3, D-.3, "#e6e2d6")]
    brick += [bx("cornice_f", X0-.1, X1+.1, H-.16, H+.04, D-.12, D+.12, CON, mirror="z", round=.1), bx("cornice_w", X0-.12, X0+.12, H-.16, H+.04, -D, D, CON, round=.1)]
    # chimneys
    smoke = {}
    for i, (z, top) in enumerate(((-2.15, 9.0), (-.55, 7.7))):
        x = X1+.6; rr = lambda y: .46-(.46-.3)*(y-1.6)/(top-1.6)
        brick += [bx(f"base{i}", x-.62, x+.62, 0, 1.6, z-.62, z+.62, BR), bx(f"basecap{i}", x-.7, x+.7, 1.55, 1.78, z-.7, z+.7, CON, round=.12),
                  grp(f"stack{i}", [lathe("shaft", [x, (1.6+top)/2, z], [[.47, -(top-1.6)/2], [.3, (top-1.6)/2]], BR),
                                    cyly("flue", top-1.2, top+.5, .19, "#241a18", x=x, z=z, mode="sub")])]
        for k, y in enumerate((3.4, 5.4, top-1.35)):
            brick.append(grp(f"band{i}{k}", [cyly("o", y, y+.17, rr(y)+.055, CON if k < 2 else BR2, x=x, z=z, round=.15), cyly("i", y-1, y+1, rr(y)-.06, CON, x=x, z=z, mode="sub")]))
        brick.append(grp(f"rim{i}", [lathe("lip", [x, top-.12, z], [[.34, -.22], [.43, -.05], [.43, .12], [.36, .2]], BR2), cyly("h", top-1, top+1, .2, "#241a18", x=x, z=z, mode="sub")]))
        smoke[f"smoke_{i+1}"] = {"for": "smoke", "at": P(x, top+.08, z), "size": .4}
    # loading dock and steps, downpipe, roof of the door
    con = sills + [bx("plinth_b", X0-.16, X1+.16, 0, .22, -D-.16, -D+.1, CON2, round=.08), bx("plinth_l", X0-.18, X0+.1, 0, .22, -D-.16, D+.16, CON2, round=.08),
                   bx("plinth_fl", X0-.16, -3.1, 0, .22, D-.1, D+.18, CON2, round=.08), bx("plinth_fr", 1.2, X1+.16, 0, .22, D-.1, D+.18, CON2, round=.08),
                   grp("dock", [bx("slab", -3.1, 1.2, 0, FL, D-.3, D+1.15, CON, round=.04), bx("edge", -3.14, 1.24, FL-.1, FL+.01, D+1.05, D+1.2, "#d7a52c"),
                                bx("joint", -1.02, -.98, 0, FL+.1, D, D+1.3, CON2, mode="seam", blend=.03),
                                grp("bumpers", [bx("b", -.12, .12, .1, .4, D+1.14, D+1.24, "#2b2d31", round=.3)], at=[-1, 0, 0], repeat=lin(3, 1, 1, 1.35, 0, 0))]),
                   grp("steps", [bx("s1", 1.18, 1.5, 0, .34, D+.1, D+1.1, CON), bx("s2", 1.45, 1.8, 0, .17, D+.1, D+1.1, CON)])]
    frame += [bx("guide", -2.6, -2.44, FL, 3.15, D-.12, D+.06, STL), bx("guide_r", .44, .6, FL, 3.15, D-.12, D+.06, STL),
              bx("drum", -2.65, .65, 3.1, 3.55, D-.1, D+.3, STL, round=.2), bx("drum_end", -2.72, -2.6, 3.06, 3.59, D-.1, D+.34, RF2), bx("drum_end2", .6, .72, 3.06, 3.59, D-.1, D+.34, RF2),
              bx("dark", -2.45, .45, FL, 1.7, D-.46, D-.4, "#171a1f"),
              grp("pipe", [bent("p", [(X1+.02, H-.05, D-.05), (X1+.13, H-.4, D-.05), (X1+.13, .3, D-.05), (X1+.13, .1, D+.15)], .07, STL, f=.18),
                           grp("clips", [cyly("c", -.05, .05, .1, RF2, x=X1+.12, z=D-.05)], at=[0, 1.9, 0], repeat=lin(1, 3, 1, 0, 1.1, 0))])]
    door = [bx("curtain", -2.5, .5, 1.62, 3.15, D-.09, D-.02, "#8d98a3"),
            grp("slats", [cylx("s", -2.48, .48, .05, "#a9b3bc", z=D-.03)], at=[0, 2.38, 0], repeat=lin(1, 12, 1, 0, .122, 0)),
            bx("bottom", -2.52, .52, 1.55, 1.69, D-.12, D+.04, "#d7a52c", round=.2), bx("handle", -1.15, -.85, 1.6, 1.65, D+.02, D+.08, DK, round=.3)]
    lay = [L("Brick", brick), L("Steel_roof", roof+frame, .4, .5), L("Clear_glass", glass, .08, .1), L("Concrete", con), L("Steel_door", door, .4, .5)]
    tg = tags("factory", ["works", "workshop building", "manufacturing plant"], "ground",
              {"Brick": M("brick", hollow=True), "Steel_roof": M("steel", "painted"), "Clear_glass": M("clear_glass"), "Concrete": M("concrete"), "Steel_door": M("steel")},
              setting=["town", "factory"], sockets=smoke, parts={"door": {"layers": ["Steel_door"], "joint": "slide", "pivot": [-1, 2.3, D-.05], "axis": [0, 1, 0]}})
    return out("Brick factory: piers, arched windows set in, saw-tooth roof with glazed steep sides, half-open roller door over a loading dock, two tapering banded chimneys.", tg, lay)

# ====================================================================== WELL
@design("everyday/props/garden/well")
def well():
    rng = random.Random(7)
    STN = ["#aaa296", "#9b948a", "#b7ae9f", "#928c82", "#a59c8c"]; MT = "#6d675e"
    WD, WD2, WD3, SH = "#8a5a33", "#6b4426", "#a06c3f", ["#8d5b38", "#7d4e30", "#9a6840", "#86563a"]
    R = .72
    stone = [grp("core", [cyly("o", 0, .76, R+.075, MT), cyly("i", -1, 2, .6, MT, mode="sub")])]
    for row, (y0, y1) in enumerate(((0, .2), (.2, .39), (.39, .59), (.59, .76))):
        n = 13; ws = [rng.uniform(.75, 1.25) for _ in range(n)]; tot = sum(ws); a = row*13.0
        for i, w in enumerate(ws):
            da = 360*w/tot; th = a+da/2; a += da; arc = math.radians(da)*(R+.06)
            rr = R+rng.uniform(-.008, .012)
            stone.append(box(f"st{row}_{i}", P(rr*sn(th), (y0+y1)/2, rr*cs(th)), P(arc-.022, y1-y0-.02, .25), rng.choice(STN), rotate=[0, r5(th), 0], round=.22))
    for i in range(10):
        th = i*36+rng.uniform(-3, 3)+9
        stone.append(box(f"cope{i}", P((R+.02)*sn(th), .815+rng.uniform(-.006, .006), (R+.02)*cs(th)), P(math.radians(36)*(R+.08)-.018, .12, .36), rng.choice(["#c2bbae", "#b5ad9f", "#cac3b5"]), rotate=[0, r5(th), 0], round=.2))
    stone.append(cyly("shaft_hole", -.5, 2, .575, "#3b3833", mode="sub"))
    stone.append(cyly("floor", 0, .08, .6, "#2f2d2a"))
    DY = 1.56
    wood = [grp("posts", [bx("post", .66, .81, .84, 2.27, -.075, .075, WD, round=.12), bx("foot", .63, .84, .84, .96, -.105, .105, WD2, round=.15),
                          rod("brace_a", (.735, 1.88, .05), (.735, 2.21, .42), .042, WD2, rd=.15), rod("brace_b", (.735, 1.88, -.05), (.735, 2.21, -.42), .042, WD2, rd=.15),
                          rod("brace_in", (.69, 1.85, 0), (.4, 2.17, 0), .042, WD2, rd=.15),
                          bx("tie", .66, .81, 2.17, 2.28, -.56, .56, WD2, round=.1),
                          bx("king", .69, .78, 2.27, 2.68, -.045, .045, WD)], mirror="x"),
            bx("beam", -.95, .95, 2.2, 2.31, -.06, .06, WD, round=.12), bx("ridge", -1.08, 1.08, 2.66, 2.74, -.045, .045, WD2, round=.15),
            grp("purlins", [bx("p", -1.06, 1.06, 2.22, 2.29, .48, .56, WD2, round=.1)], mirror="z"),
            grp("bearings", [bx("b", .6, .68, DY-.09, DY+.09, -.1, .1, WD2, round=.3)], mirror="x")]
    # roof: rafters and rows of shingles
    an = 37.0
    rows, raf = [], []
    for s in (1, -1):
        kids = [bx("deck", -1.06, 1.06, -.035, 0, 0, .86, "#5d3b25")]
        for r in range(5):
            z1 = .9-r*.17; n = 11; ws = [rng.uniform(.8, 1.2) for _ in range(n)]; tot = sum(ws); x = -1.1
            for i, w in enumerate(ws):
                wx = 2.2*w/tot
                kids.append(box(f"sh{r}_{i}", P(x+wx/2, .022+rng.uniform(-.004, .004), z1-.11+rng.uniform(-.012, .012)), P(wx-.014, .032, .23), rng.choice(SH), rotate=[-5, 0, 0], round=.1))
                x += wx
        rows.append(grp(f"slope{s}", kids, at=[0, 2.745, 0], rotate=[an, 0 if s > 0 else 180, 0]))
        rows.append(grp(f"rafters{s}", [bx("raf", .97, 1.05, -.09, -.03, 0, .86, WD2), bx("raf_l", -1.05, -.97, -.09, -.03, 0, .86, WD2),
                                        bx("raf_m", .7, .77, -.09, -.03, 0, .8, WD2), bx("raf_m2", -.77, -.7, -.09, -.03, 0, .8, WD2)], at=[0, 2.745, 0], rotate=[an, 0 if s > 0 else 180, 0]))
    cap = [grp("ridge_caps", [bx("cap", -.135, .135, 2.745, 2.815, -.09, .09, "#6d4229", round=.45)], repeat=lin(8, 1, 1, .275, 0, 0))]
    crank = [cylx("drum", -.56, .56, .1, WD3, y=DY, round=.08), grp("drum_ends", [cylx("e", .5, .57, .135, WD2, y=DY, round=.15)], mirror="x"),
             cylx("axle", -.82, .9, .04, WD2, y=DY)]
    iron = [bx("arm", .86, .915, DY-.27, DY+.035, -.028, .028, "#3c4046", round=.3), cylx("handle_pin", .88, 1.04, .022, "#3c4046", y=DY-.245),
            cylx("handle", .94, 1.09, .042, WD3, y=DY-.245, round=.3), cylx("hubcap", .9, .935, .05, "#3c4046", y=DY)]
    ROPE = "#cbb182"
    coil = [grp("coil", [torus("t", (0, 0, 0), .11, .019, ROPE)], at=[0, DY, 0], repeat=lin(9, 1, 1, .037, 0, 0)),
            rod("drop", (.02, DY, .125), (.02, 1.3, .125), .017, ROPE), rod("drop2", (.02, 1.31, .125), (.02, 1.16, .02), .017, ROPE)]
    BY = .875
    bucket = [grp("staves", [lathe("body", [0, BY+.12, .02], [[.125, -.12], [.15, .02], [.158, .12]], WD3),
                             lathe("inner", [0, BY+.14, .02], [[.105, -.11], [.135, .13]], "#4d3020", mode="sub"),
                             grp("joints", [box("j", [0, 0, 0], [.008, .3, .03], "#5a381f")], at=[0, BY+.12, .02], mode="seam", blend=.008, repeat=rad(10, .15, "y"))])]
    bh = [grp("hoops", [torus("h1", (0, BY+.035, .02), .132, .012, "#3c4046", axis="y"), torus("h2", (0, BY+.19, .02), .154, .012, "#3c4046", axis="y")]),
          bent("bail", [(-.15, BY+.22, .02), (-.11, BY+.34, .02), (0, BY+.39, .02), (.11, BY+.34, .02), (.15, BY+.22, .02)], .012, "#3c4046", f=.08)]
    bh.append(torus("loop", (0, BY+.385, .02), .024, .008, "#3c4046", axis="z"))
    coil[2] = rod("drop2", (.02, 1.31, .125), (0, BY+.4, .02), .017, ROPE)
    crank_i = iron
    lay = [L("Stone", stone), L("Lumber", wood, .7), L("Roof_tile", rows+cap, .8), L("Lumber_crank", crank, .7), L("Steel_crank", crank_i, .4, .5), L("Rope", coil), L("Lumber_bucket", bucket, .7), L("Steel_bucket", bh, .4, .5)]
    tg = tags("well", ["water well", "wishing well"], "ground",
              {"Stone": M("stone"), "Lumber": M("lumber"), "Roof_tile": M("lumber"), "Lumber_crank": M("lumber"), "Steel_crank": M("iron"), "Rope": M("rope"), "Lumber_bucket": M("lumber"), "Steel_bucket": M("iron")},
              setting=["farm"], parts={"crank": {"layers": ["Lumber_crank", "Steel_crank"], "joint": "spin", "pivot": [0, DY, 0], "axis": [1, 0, 0]},
                                       "bucket": {"layers": ["Lumber_bucket", "Steel_bucket"], "joint": "loose"}},
              sockets={"water": {"for": "water", "at": [0, .45, 0], "size": 1.14}})
    return out("Stone well: four courses of uneven stones with a coping, two braced posts, shingled gable roof, rope drum with an iron crank, hooped bucket.", tg, lay)

# ====================================================================== TRAFFIC LIGHT
@design("everyday/props/garden/traffic_light")
def traffic_light():
    BK, BK2, PO, PO2, AL = "#2b2f35", "#14161a", "#6f7780", "#545b63", "#aab2ba"
    ys = (3.72, 3.27, 2.82); HZ = .14
    st = [bx("base_plate", -.24, .24, 0, .045, -.24, .24, PO2, round=.1),
          grp("bolts", [cyly("b", .03, .085, .028, AL, x=.18, z=.18), cyly("w", .045, .058, .044, AL, x=.18, z=.18)], mirror="xz"),
          lathe("foot", [0, .2, 0], [[.15, -.17], [.145, -.06], [.105, .08], [.095, .17]], PO),
          lathe("pole", [0, 1.38, 0], [[.1, -1.1], [.072, 1.1]], PO), cyly("collar", .33, .39, .11, PO2, round=.3), cyly("collar2", 2.42, 2.52, .095, PO2, round=.3),
          bx("hatch", -.05, .05, .45, .75, .07, .096, PO2, round=.3), cyly("neck", 2.45, 2.62, .068, PO),
          # control box
          grp("control", [bx("case", -.15, .15, 1.0, 1.5, .03, .24, AL, round=.1), bx("door", -.12, .12, 1.04, 1.46, .2, .28, "#6b737c", mode="seam", blend=.014),
                          bx("hood", -.17, .17, 1.49, 1.53, .02, .27, PO2, round=.2), cylz("lock", .23, .25, .022, BK2, x=.075, y=1.25),
                          bx("strap", -.11, .11, 1.08, 1.14, -.1, .05, PO2, round=.3), bx("strap2", -.11, .11, 1.36, 1.42, -.1, .05, PO2, round=.3)]),
          # back plate, housing in three stacked sections
          grp("backplate", [bx("p", -.34, .34, 2.54, 4.0, -.105, -.075, BK, round=.02), bx("edge", -.3, .3, 2.58, 3.96, -.135, -.09, "#d9a91e", mode="seam", blend=.022)]),
          grp("housing", [bx("body", -.2, .2, 2.59, 3.95, -.09, HZ, "#3b4149", round=.12),
                          grp("joints", [bx("j", -.3, .3, -.009, .009, -.3, .3, BK2)], at=[0, 3.27, 0], mode="seam", blend=.016, repeat=lin(1, 2, 1, 0, .45, 0))]),
          bx("top_cap", -.14, .14, 3.94, 3.99, -.06, .09, BK, round=.3), cyly("top_nut", 3.98, 4.05, .045, BK2, round=.3),
          grp("hinges", [cyly("h", -.045, .045, .022, BK2, x=-.215, z=.085)], at=[0, 3.27, 0], repeat=lin(1, 3, 1, 0, .45, 0)),
          grp("latches", [bx("l", .195, .225, -.035, .035, .04, .11, BK2, round=.3)], at=[0, 3.27, 0], repeat=lin(1, 3, 1, 0, .45, 0))]
    lamp = []
    cols = ("#e3261c", "#f3b014", "#1fb45a")
    for i, (y, c) in enumerate(zip(ys, cols)):
        st.append(grp(f"rim{i}", [cylz("o", HZ-.01, HZ+.035, .19, BK2, y=y, round=.15), cylz("i", 0, 1, .155, BK2, y=y, mode="sub")]))
        hood = [grp("tube", [cylz("o", HZ, HZ+.3, .255, "#4a515a", y=y), cylz("i", -1, 1, .228, BK2, y=y, mode="sub")]),
                box("slant", [0, y-.35, HZ+.33], [.8, .6, .44], "#4a515a", rotate=[-38, 0, 0], mode="sub"),
                bx("bottom", -.4, .4, y-.5, y-.085, 0, .7, "#4a515a", mode="sub")]
        st.append(grp(f"hood{i}", hood))
        lens = [cylz("seat", HZ-.02, HZ+.012, .158, c, y=y), oval("dome", (0, y, HZ+.008), .3, .3, .09, c),
                grp("ribs", [bx("r", -.005, .005, y-.18, y+.18, HZ, HZ+.1, c)], mode="seam", blend=.009, repeat=lin(7, 1, 1, .04, 0, 0))]
        lamp.append(grp(f"lens{i}", lens))
    lay = [L("Steel", st, .4, .5), L("Lamp", lamp, .25)]
    tg = tags("traffic_light", ["stoplight", "traffic lights", "signal"], "ground", {"Steel": M("steel", "painted"), "Lamp": M("lamp")}, setting=["street"])
    return out("Traffic light: three deep hooded lamps with ribbed lenses on a housing with a back plate, tapered pole on a bolted base, control box.", tg, lay)

# ====================================================================== VIOLIN
def vio(n, g, z0, z1, c, y0=.012, **k):
    """Violin body outline, grown by g, extruded from z0 to z1."""
    return grp(n, [ez("lower", 0, y0+.097, .104+g, .097+g, z0, z1, c), ez("upper", 0, y0+.282, .083+g, .074+g, z0, z1, c),
                   bx("mid", -(.078+g), .078+g, y0+.12, y0+.27, z0, z1, c),
                   cylz("cbout", z0-.2, z1+.2, .066-g, c, x=.122, y=y0+.19, mode="sub", mirror="x")], **k)

@design("everyday/props/instruments/violin")
def violin():
    AM, AMD, AM2, EB, EB2, IV, STR = "#b5621f", "#6d3310", "#94481a", "#221b18", "#0f0c0b", "#e8d6ae", "#dfe4ea"
    body = [vio("ribs", -.006, -.02, .02, AM2),
            vio("top_edge", 0, .017, .025, AM), vio("back_edge", 0, -.025, -.017, AM),
            grp("top_arch", [vio("o", -.014, .018, .045, AM), oval("dome", (0, .2, .002), .36, .56, .082, AM, mode="intersect")]),
            grp("back_arch", [vio("o", -.014, -.045, -.018, AM), oval("dome", (0, .2, -.002), .36, .56, .082, AM, mode="intersect")]),
            vio("purfling", -.0085, -.1, .1, AMD, mode="seam", blend=.0055),
            grp("centre_back", [bx("j", -.0015, .0015, 0, .4, -.1, -.01, AMD)], mode="seam", blend=.003)]
    f = [(.052, .217), (.043, .207), (.039, .192), (.041, .178), (.046, .163), (.046, .148), (.037, .138)]
    slot = [box(f"s{i}", P((a[0]+b[0])/2, (a[1]+b[1])/2, .045), P(.0068, math.dist(a, b)+.005, .05), "#1a0c05", rotate=[0, 0, r5(math.degrees(math.atan2(-(b[0]-a[0]), b[1]-a[1])))], round=.3) for i, (a, b) in enumerate(zip(f, f[1:]))]
    holes = slot + [cylz("eye_top", .02, .07, .0068, "#1a0c05", x=.0535, y=.218), cylz("eye_low", .02, .07, .0082, "#1a0c05", x=.0355, y=.135),
                    bx("notch", .03, .054, .1785, .1815, .02, .07, "#1a0c05")]
    body.append(grp("f_holes", holes, mode="sub", mirror="x"))
    neck = [rod("neck", (0, .355, .006), (0, .5, .022), .017, AM2, rd=.2), bx("heel", -.018, .018, .34, .39, -.028, .012, AM2, round=.35, blend=.012),
            grp("pegbox", [bx("b", -.019, .019, .49, .556, -.002, .038, AM2, round=.2), bx("slot", -.008, .008, .497, .548, .012, .1, "#2a1409", mode="sub")]),
            grp("scroll", [cylx("disc", -.015, .015, .027, AM, y=.571, z=.012, round=.3),
                           grp("groove", [torus("g", (.016, .571, .012), .0165, .0042, AMD) | {"mode": "add"}], mode="sub"),
                           grp("groove2", [torus("g", (-.016, .571, .012), .0165, .0042, AMD)], mode="sub"),
                           cylx("eye", -.022, .022, .0085, AM2, y=.571, z=.012, round=.5)])]
    wood = body + neck
    eb = [grp("board", [bx("fb", -.0225, .0225, .235, .496, .046, .058, EB, round=.25), box("taper", [.042, .36, .052], [.04, .34, .05], EB, rotate=[0, 0, 3], mode="sub", mirror="x")]),
          bx("board_foot", -.011, .011, .34, .49, .02, .049, EB2),
          bx("nut", -.015, .015, .494, .503, .036, .064, EB2),
          grp("tail", [bx("t", -.026, .026, .05, .132, .044, .056, EB, round=.35), box("tl", [.038, .08, .05], [.03, .13, .04], EB, rotate=[0, 0, -12], mode="sub", mirror="x")]),
          bx("tail_saddle", -.008, .008, .012, .06, .026, .049, EB2), bx("tail_gut", -.006, .006, .006, .024, -.005, .042, EB2),
          cyly("endpin", 0, .018, .009, EB, round=.4),
          grp("chin", [ez("pad", -.055, .057, .04, .028, .048, .062, EB, round=.4), oval("dish", (-.052, .064, .075), .06, .044, .032, EB2, mode="sub"),
                       bx("clamp", -.078, -.064, .018, .052, -.028, .05, EB2, round=.3)])]
    for y, x in ((.51, .019), (.536, -.019), (.522, -.019), (.546, .019)):
        s = 1 if x > 0 else -1
        eb += [cylx(f"shaft{y}", min(0, s*.038), max(0, s*.038), .0052, EB, y=y, z=.014), grp(f"peg{y}", [S("cylinder", "head", [0, 0, 0], [.028, .0095, .019], EB, axis="x", round=.4), cylx("collar", -.012, -.004, .0075, IV)], at=[s*.043, y, .014], rotate=[0, 0 if s > 0 else 180, 0])]
    bridge = [grp("bridge", [bx("b", -.027, .027, .168, .178, .035, .074, IV), box("sh", [.033, .172, .074], [.028, .03, .024], IV, rotate=[0, 35, 0], mode="sub", mirror="x"), cylz("h", 0, 0.1, .001, IV), cyly("arch", .1, .3, .009, IV, z=.04, mode="sub")])]
    steel = []
    for i, x in enumerate((-.0135, -.0045, .0045, .0135)):
        top = .072 - abs(x)*.25
        steel += [rod(f"a{i}", (x*.9, .118, .057), (x*1.25, .173, top), .00155, STR), rod(f"b{i}", (x*1.25, .173, top), (x*.68, .499, .0635), .00155, STR),
                  rod(f"c{i}", (x*.68, .499, .0635), (x*.4, .51+i*.012, .026), .00155, STR)]
    steel += [grp("tuners", [cyly("t", .12, .134, .0036, "#c9ced6", z=.055)], repeat=lin(4, 1, 1, .009, 0, 0))]
    # the bow, leaning on the body's side
    bow = [bent("stick", [(.142, .012, .014), (.131, .2, .014), (.129, .4, .014), (.134, .54, .014), (.15, .692, .014)], .0068, "#7a2e12", f=.14, seg=6),
           box("tip", [.139, .702, .014], [.036, .026, .014], "#7a2e12", rotate=[0, 0, 24], round=.25),
           bx("button", .136, .148, 0, .02, .008, .02, "#c9ced6", round=.3)]
    frog = [bx("frog", .106, .14, .05, .098, .006, .022, EB, round=.2), cylz("eye", .02, .025, .007, IV, x=.123, y=.072), bx("tipface", .114, .156, .704, .718, .007, .021, IV)]
    hair = [rod("hair", (.109, .068, .014), (.121, .705, .014), .0042, "#f3ecd9")]
    lay = [L("Wood", wood + bridge, .45), L("Ebony", eb, .4), L("Steel", steel, .3, .7), L("Lumber_bow", bow + frog[:1] + frog[1:] + hair, .55)]
    bridge[0]["children"] = [c for c in bridge[0]["children"] if c["name"] != "h"]
    tg = tags("violin", ["fiddle"], "ground", {"Wood": M("wood", "varnished"), "Ebony": M("ebony"), "Steel": M("steel"), "Lumber_bow": M("wood")}, setting=["home"])
    return out("Violin standing on its end pin: waisted body with corners, arched top and back with overhanging inlaid edges, f-holes, bridge, strings, fingerboard, scroll and pegs, chin rest, and its bow beside it.", tg, lay)

# ====================================================================== CHAINSAW
@design("everyday/props/tools/chainsaw")
def chainsaw():
    OR, ORD, DK, DK2, BK, STL, STD, CHR = "#f07a18", "#a84e0c", "#3a3f46", "#1c1f24", "#24272d", "#c3ccd4", "#6b747d", "#dfe4e8"
    pl = [bx("body", -.34, -.04, .065, .255, -.085, .085, OR, round=.3),
          bx("shroud", -.27, -.075, .215, .3, -.07, .07, OR, round=.45, blend=.02),
          bx("shroud_line", -.5, .2, .232, .236, -.3, .3, ORD, mode="seam", blend=.005),
          bx("split", -.195, -.19, -.1, .5, -.3, .3, ORD, mode="seam", blend=.004),
          grp("top_vents", [bx("v", -.008, .008, .27, .34, -.042, .042, DK2, round=.4)], at=[-.175, 0, 0], mode="sub", repeat=lin(4, 1, 1, .033, 0, 0)),
          grp("side_vents", [bx("v", -.006, .006, .1, .2, .065, .12, DK2, round=.4)], at=[-.285, 0, 0], mode="sub", repeat=lin(4, 1, 1, .021, 0, 0)),
          cylz("starter_bay", .075, .2, .082, ORD, x=-.155, y=.16, mode="sub"),
          cylz("back_vents_bay", -.2, -.078, .065, ORD, x=-.17, y=.165, mode="sub"),
          bx("clutch_cover", -.12, -.005, .085, .2, -.108, -.07, OR, round=.35),
          bx("tank", -.335, -.11, .045, .105, -.08, .08, DK, round=.35),
          cylz("fuel_cap", .07, .098, .024, DK2, x=-.295, y=.095, round=.25), cylz("oil_cap", .07, .098, .019, DK2, x=-.075, y=.092, round=.25),
          bx("cap_bar", -.317, -.273, .091, .099, .095, .108, BK, round=.4), bx("cap_bar2", -.09, -.06, .088, .096, .095, .108, BK, round=.4),
          bx("plug_cover", -.11, -.055, .25, .29, -.05, .05, DK2, round=.4)]
    cover = [cylz("starter", .062, .1, .074, DK, x=-.155, y=.16, round=.1), cylz("hub", .09, .112, .03, OR, x=-.155, y=.16, round=.3),
             grp("fins", [box(f"f{k}", P(-.155+.051*cs(k*30), .16+.051*sn(k*30), .105), [.032, .009, .03], DK2, rotate=[0, 0, k*30]) for k in range(12)], mode="sub"),
             cylz("screw", .1, .117, .009, CHR, x=-.155, y=.16)]
    pl += cover
    # handles: front loop with wrap, hand guard, rear handle with trigger
    loop = [(-.075, .09, .115), (-.075, .275, .115), (-.075, .365, .07), (-.075, .365, -.07), (-.075, .275, -.115), (-.075, .09, -.105)]
    rub = [bent("bar", loop, .016, BK, f=.05),
           grp("wrap", [cylz("w", -.004, .004, .0205, DK, y=.365, x=-.075)], at=[0, 0, 0], repeat=lin(1, 1, 7, 0, 0, .017)),
           grp("wrap_side", [cyly("w", -.004, .004, .0205, DK, x=-.075, z=.115)], at=[0, .2, 0], repeat=lin(1, 6, 1, 0, .018, 0)),
           bent("rear_top", [(-.32, .225, 0), (-.38, .245, 0), (-.462, .225, 0), (-.47, .1, 0)], .021, BK, f=.035),
           bent("rear_low", [(-.47, .1, 0), (-.455, .045, 0), (-.29, .06, 0)], .021, BK, f=.035),
           bx("trigger_guard_pad", -.47, -.39, .012, .055, -.055, .055, BK, round=.45), bx("rear_grip", -.435, -.35, .23, .26, -.026, .026, DK, round=.6),
           cylz("trigger_pivot", -.012, .012, .012, DK, x=-.395, y=.225),
           bent("trigger", [(-.4, .22, 0), (-.39, .18, 0), (-.41, .16, 0)], .008, STL, f=.02),
           grp("pull", [bent("cord", [(-.155, .235, .085), (-.165, .29, .093), (-.17, .31, .093)], .005, DK2, f=.02),
                        rod("grip", (-.2, .318, .093), (-.14, .318, .093), .016, BK, rd=.6), bx("cord_boss", -.17, -.14, .22, .25, .07, .095, DK2, round=.4)]),
           bent("guard_loop", [(-.02, .24, .1), (.0, .4, .095), (.012, .43, .05), (.012, .43, -.05), (.0, .4, -.095), (-.02, .24, -.1)], .015, BK, f=.05),
           bx("guard_shield", -.008, .016, .35, .432, -.08, .08, BK, round=.4),
           grp("guard_arms", [rod("a", (-.008, .25, .088), (-.07, .19, .088), .014, BK)], mirror="z")]
    # guide bar and chain
    BY, H, X0, XT = .14, .047, -.06, .41
    bar = [bx("bar", X0, XT, BY-H, BY+H, -.008, .008, STL), cylz("nose", -.008, .008, H, STL, x=XT, y=BY),
           bx("slot", .05, .34, BY-.006, BY+.006, -.1, .1, STD, mode="sub", round=.5),
           bx("rail_t", X0, XT, BY+H-.013, BY+H-.01, -.03, .03, STD, mode="seam", blend=.004), bx("rail_b", X0, XT, BY-H+.01, BY-H+.013, -.03, .03, STD, mode="seam", blend=.004),
           cylz("sprocket", -.014, .014, .018, STD, x=XT, y=BY), cylz("rivet", -.017, .017, .007, CHR, x=XT, y=BY),
           grp("bar_nuts", [cylz("n", .08, .122, .011, CHR, x=-.085, y=.14), cylz("n2", .08, .122, .011, CHR, x=-.04, y=.14)]),
           grp("spikes", [box("s", P(-.03, .1+k*.032, z), [.034, .022, .008], STD, rotate=[0, 0, 35]) for k in range(3) for z in (.055, -.055)]),
           bx("spike_plate", -.055, -.035, .075, .2, -.062, .062, STD),
           rod("muffler", (-.06, .2, -.075), (-.12, .2, -.075), .038, STD, rd=.4)]
    pitch = .032; L1 = XT-X0; arc = math.pi*H
    total = 2*L1+arc; n = int(total/pitch)
    chain_ = []
    for i in range(n):
        d = i*total/n + .01
        if d < L1: x, y, a = X0+d, BY+H, 0
        elif d < L1+arc:
            t = (d-L1)/H; x, y, a = XT+H*math.sin(t), BY+H*math.cos(t), -math.degrees(t)
        else: x, y, a = XT-(d-L1-arc), BY-H, 180
        ox, oy = -sn(a), cs(a); tx, ty = cs(a), sn(a)
        chain_.append(box(f"link{i}", P(x+ox*.004, y+oy*.004, 0), [.026, .012, .02], STD, rotate=[0, 0, r5(a)], round=.3))
        z = .0055 if i % 2 else -.0055
        chain_.append(box(f"cut{i}", P(x+ox*.013-tx*.003, y+oy*.013-ty*.003, z), [.019, .012, .013], CHR if i % 2 == 0 else STL, rotate=[0, 0, r5(a+14)]))
    steel = bar+chain_
    lay = [L("Plastic", pl, .35), L("Rubber_handles", rub), L("Steel", steel, .3, .6)]
    tg = tags("chainsaw", ["chain saw", "saw"], "ground", {"Plastic": M("plastic"), "Rubber_handles": M("rubber"), "Steel": M("steel")}, setting=["garden"])
    return out("Chainsaw: vented engine body, starter cover with pull handle, front hand guard, wrapped loop handle, rear handle with trigger, guide bar with a chain of links and cutters.", tg, lay)

# ====================================================================== TRAMPOLINE
@design("everyday/props/toys/trampoline")
def trampoline():
    ST, STD, CHR, MAT, MAT2, PAD, PADD = "#aab3bc", "#6c757e", "#dfe4e8", "#24272d", "#3d434c", "#2674d9", "#144a94"
    RF, YF = 1.4, .82
    steel = [torus("frame", (0, YF, 0), RF, .034, ST, axis="y")]
    for k in range(4):
        a = k*90+45; half = 17
        pt = lambda t, r, y: (r*sn(a+t), y, r*cs(a+t))
        legs = [bent(f"leg{k}", [pt(-half, RF, YF), pt(-half, RF+.02, .032), pt(-half*.6, RF+.02, .032), pt(0, RF+.02, .032), pt(half*.6, RF+.02, .032), pt(half, RF+.02, .032), pt(half, RF, YF)], .03, ST, f=.09)]
        steel += legs
        for t in (-half, half):
            steel.append(cyly(f"socket{k}{t}", YF-.13, YF+.01, .043, STD, x=r5(RF*sn(a+t)), z=r5(RF*cs(a+t))))
    n = 40
    for i in range(n):
        a = i*360/n+4.5
        p = lambda r, y=YF-.004: (r*sn(a), y, r*cs(a))
        steel += [rod(f"spring{i}", p(1.15, .815), p(RF), .012, CHR), rod(f"coil{i}", p(1.21, .816), p(1.31, .817), .022, CHR, rd=.2)]
    prof = [P(.02, -.085), P(.4, -.074), P(.75, -.048), P(1.0, -.022), P(1.17, 0)]
    mat = [grp("sheet", [lathe("under", [0, .815, 0], prof, MAT), lathe("hollow", [0, .835, 0], prof, MAT, mode="sub")]),
           torus("hem", (0, .822, 0), 1.155, .022, MAT2, axis="y"),
           ]
    padp = [P(1.27, -.025), P(1.49, -.022), P(1.505, .012), P(1.47, .045), P(1.38, .06), P(1.29, .045), P(1.255, .012)]
    padp = sorted(padp, key=lambda q: q[1])
    pad = [grp("ring", [lathe("p", [0, YF+.03, 0], [P(1.47, -.035), P(1.505, -.005), P(1.485, .025), P(1.42, .04)], PAD),
                        cyly("bore", YF-.1, YF+.2, 1.265, PAD, mode="sub")]),
           grp("seams", [box(f"s{k}", P(1.385*sn(k*45), YF+.04, 1.385*cs(k*45)), [.014, .2, .34], PADD, rotate=[0, k*45, 0]) for k in range(8)], mode="seam", blend=.022),
           grp("piping", [torus("in", (0, YF+.052, 0), 1.3, .006, PADD, axis="y")], mode="seam", blend=.012),
           ]
    lay = [L("Steel", steel, .3, .6), L("Synthetic_mat", mat, .9), L("Plastic_pad", pad, .45)]
    tg = tags("trampoline", ["bouncer", "bouncy mat"], "ground", {"Steel": M("steel"), "Synthetic_mat": M("synthetic"), "Plastic_pad": M("plastic")}, setting=["garden"])
    return out("Round trampoline: tube frame on four bent U legs, a ring of springs, a slightly sagging mat with a hem and a padded rim in eight panels.", tg, lay)

# ====================================================================== FENCE
@design("everyday/props/garden/fence")
def fence():
    rng = random.Random(5)
    WH = ["#f4efe2", "#efe9da", "#f7f3e8", "#ebe5d6"]; SH, RL, NL = "#c9c2b0", "#ddd6c4", "#6b7079"
    wood, nails = [], []
    for i in range(9):
        x = -.82+i*.205+rng.uniform(-.006, .006); h = .98+rng.uniform(-.022, .016); tilt = rng.uniform(-.9, .9); c = WH[i % 4]; w = .1
        kids = [bx("board", -w/2, w/2, .035+rng.uniform(0, .02), h, -.014, .014, c, round=.1),
                grp("tip", [bx("top", -w/2, w/2, h-.002, h+.08, -.014, .014, c),
                            box("cr", [w*.62, h+.066, 0], [.085, .2, .1], SH, rotate=[0, 0, 40], mode="sub"),
                            box("cl", [-w*.62, h+.066, 0], [.085, .2, .1], SH, rotate=[0, 0, -40], mode="sub")])]
        if i in (2, 6): kids.append(box("check", [.012, h*.55+i*.02, .015], [.004, .17, .008], SH, mode="seam", blend=.005))
        wood.append(grp(f"picket{i}", kids, at=[r5(x), 0, .032], rotate=[0, 0, r5(tilt)]))
        for y in (.25, .73):
            nails.append(cylz(f"nail{i}_{int(y*100)}", .04, .054, .008, NL, x=r5(x-math.sin(math.radians(tilt))*y+rng.uniform(-.006, .006)), y=y, round=.3))
    for s in (-1, 1):
        x = s*1.01
        wood += [bx(f"post{s}", x-.052, x+.052, 0, 1.07, -.055, .05, "#efe9da", round=.08),
                 bx(f"cap{s}", x-.072, x+.072, 1.055, 1.095, -.074, .072, "#f7f3e8", round=.1),
                 box(f"point{s}", P(x, 1.125, -.001), [.11, .065, .11], "#f4efe2", cone=.9),
                 bx(f"collar{s}", x-.06, x+.06, .99, 1.015, -.062, .06, SH, round=.2)]
    rails = [bx(f"rail{k}", -.985, .985, y-.042, y+.042, -.032, .02, RL, round=.12) for k, y in enumerate((.25, .73))]
    rails += [box("wear", [.45, .77, -.035], [.12, .006, .012], SH, mode="seam", blend=.006), box("wear2", [-.3, .24, -.035], [.18, .006, .012], SH, mode="seam", blend=.006)]
    lay = [L("Lumber", wood, .7), L("Lumber_rails", rails, .75), L("Steel", nails, .4, .6)]
    tg = tags("fence", ["picket fence", "garden fence"], "ground", {"Lumber": M("lumber", "painted"), "Lumber_rails": M("lumber", "painted"), "Steel": M("steel")}, setting=["home"])
    return out("White picket fence section: bevelled pickets, slightly uneven, nailed to two rails between capped posts.", tg, lay)

# ====================================================================== REMOTE CONTROL
@design("everyday/props/tech/remote_control")
def remote_control():
    BODY, FACE, LINE, BT, BT2, RED = "#2c3038", "#3a404a", "#15171b", "#d9dde3", "#8e97a3", "#d8362c"
    H = .2
    pl = [grp("shell", [bx("body", -.033, .033, 0, H, -.013, .012, BODY, round=.55),
                        box("taper", [.064, .07, 0], [.06, .3, .06], BODY, rotate=[0, 0, -3.2], mode="sub", mirror="x"),
                        ]),
          grp("face_plate", [bx("f", -.0265, .0265, .012, H-.012, .0105, .03, FACE, round=.35)], mode="sub"),
          bx("face", -.0262, .0262, .013, H-.013, .004, .0108, FACE, round=.35),
          bx("parting", -.1, .1, -.1, .5, -.0022, -.0008, LINE, mode="seam", blend=.0015),
          grp("cover", [bx("c", -.022, .022, .012, .088, -.04, -.004, LINE)], mode="seam", blend=.0016),
          bx("l", -.01, .01, .077, .0805, -.03, -.0115, LINE, mode="sub"),
          grp("latch", [bx("l2", -.008, .008, .07, .073, -.016, -.0122, "#4a505a", round=.4),
                        ]),
          grp("grooves", [bx("g", -.013, .013, -.0012, .0012, -.02, -.0112, LINE)], at=[0, .04, 0], mode="sub", repeat=lin(1, 5, 1, 0, .0055, 0)),
          bx("ir", -.017, .017, H-.006, H+.004, -.009, .007, "#4a1416", round=.4)]
    bt = []
    Z0 = .0095
    def rnd(n, x, y, r, c, z=.0152): return cylz(n, Z0, z, r, c, x=x, y=y, round=.35)
    def pill(n, x, y, w, h, c, z=.0148): return bx(n, x-w/2, x+w/2, y-h/2, y+h/2, Z0, z, c, round=.6)
    bt += [rnd("power", .015, .179, .0062, RED), rnd("a", -.015, .179, .0048, BT2), pill("b", 0, .179, .008, .006, BT2),
           pill("c1", -.015, .165, .011, .0065, BT2), pill("c2", 0, .165, .011, .0065, BT2), pill("c3", .015, .165, .011, .0065, BT2),
           torus("pad", (0, .135, .0122), .0165, .0034, BT, axis="z"), rnd("ok", 0, .135, .0078, BT, .0165),
           rnd("q1", -.0185, .1535, .0036, BT2), rnd("q2", .0185, .1535, .0036, BT2), rnd("q3", -.0185, .1165, .0036, BT2), rnd("q4", .0185, .1165, .0036, BT2),
           pill("rock_l", -.0155, .092, .0105, .033, BT, .0158), pill("rock_r", .0155, .092, .0105, .033, BT, .0158),
           rnd("m1", 0, .102, .0046, BT2), rnd("m2", 0, .088, .0046, "#e2b12c")]
    for j in range(4):
        for i in range(3):
            bt.append(pill(f"n{i}{j}", (i-1)*.0158, .064-j*.0125, .0115, .0075, BT))
    bt += [pill("z1", -.0148, .0158, .0095, .0048, BT2), pill("z2", 0, .0158, .0095, .0048, "#3f7bd6"), pill("z3", .0148, .0158, .0095, .0048, BT2)]
    pl.append(grp("wells", [cylz("pad_well", .0092, .03, .0222, "#22252b", x=0, y=.135), bx("rock_well", -.0225, -.0085, .073, .111, .0092, .03, "#22252b", round=.5),
                            bx("rock_well2", .0085, .0225, .073, .111, .0092, .03, "#22252b", round=.5), bx("num_well", -.0245, .0245, .0208, .0702, .0098, .03, "#2a2e36", round=.2)], mode="sub"))
    lay = [L("Plastic", pl, .4), L("Rubber_buttons", bt, .7)]
    tg = tags("remote_control", ["remote", "tv remote", "clicker"], "held", {"Plastic": M("plastic"), "Rubber_buttons": M("rubber")}, setting=["home"])
    return out("Remote control: soft tapered body with a parting line, grouped buttons of different shapes round a round pad, infrared window, battery cover with latch on the back.", tg, lay)

# ====================================================================== RAZOR
@design("everyday/props/household/razor")
def razor():
    BL, BLD, WH, STL, STD, GR = "#2f6fd6", "#1b4694", "#e8ecf0", "#c9d2da", "#5b646e", "#58c9a8"
    path = [(0, .0085, .07), (0, .0075, .055), (0, .0085, .035), (0, .0125, .012), (0, .0165, -.01), (0, .019, -.026)]
    rad_ = [.0082, .0085, .0072, .0058, .0056]
    pl = [sweep("handle", [(0, .0085, .069, .0072), (0, .0075, .055, .0086), (0, .0085, .035, .007), (0, .0125, .012, .0058), (0, .0165, -.01, .0056), (0, .019, -.026, .0054)], BL)]
    for i in range(9):
        z = .064-i*.0062; y = .0085 if z > .05 else .0076 if z > .04 else .0082 if z > .034 else .0095
        pl.append(cylz(f"rib{i}", z-.0013, z+.0013, .0092-max(0, i-3)*.00035, BLD, y=y, round=.6))
    pl.append(oval("thumb", (0, .0185, .012), .0085, .004, .02, BLD, blend=.001))
    steel = [bent("neck", [(0, .0188, -.024), (0, .024, -.038), (0, .027, -.052)], .0046, STL, f=.012),
             grp("fork", [rod("f", (.001, .0215, -.033), (.012, .0265, -.056), .0032, STL)], mirror="x"),
             cylx("pivot", -.016, .016, .0035, STD, y=.0265, z=-.056), cyly("button", .022, .028, .006, STD, z=-.034, round=.4)]
    head = [bx("frame", -.023, .023, -.0058, .0036, -.0125, .0125, BL, round=.25),
            bx("window", -.0188, .0188, -.001, .02, -.0068, .0068, "#10141c", mode="sub"),
            bx("guard", -.02, .02, .0022, .0052, .0078, .0118, GR, round=.5),
            grp("guard_ribs", [bx("g", -.0008, .0008, .003, .008, .0075, .012, "#2d8c74")], mode="sub", repeat=lin(9, 1, 1, .0042, 0, 0)),
            bx("lube", -.02, .02, .0022, .0052, -.0118, -.0078, WH, round=.5),
            grp("clips", [bx("c", .0185, .0212, -.001, .0048, -.0078, .0078, STL, round=.2)], mirror="x")]
    pl.append(grp("head", head, at=[0, .031, -.058], rotate=[32, 0, 0]))
    blades = [bx(f"blade{i}", -.0192, .0192, -.002, .0028+i*.0001, z-.001, z+.001, STL) for i, z in enumerate((-.0046, -.0015, .0016, .0047))]
    blades += [bx("bed", -.0195, .0195, -.0035, -.0008, -.007, .007, STD)]
    steel.append(grp("blades", blades, at=[0, .031, -.058], rotate=[32, 0, 0]))
    lay = [L("Plastic", pl, .35), L("Steel", steel, .25, .8)]
    tg = tags("razor", ["shaver", "safety razor"], "surface", {"Plastic": M("plastic"), "Steel": M("steel")}, setting=["home", "bath"])
    return out("Razor: curved ribbed handle, steel neck forking to the pivot, head with four blades set in with gaps between a guard strip and a smooth strip.", tg, lay)

# ====================================================================== TOOTHBRUSH
@design("everyday/props/household/toothbrush")
def toothbrush():
    BL, BL2, WH, BR, BR2 = "#2f8fe0", "#1a5ea8", "#f2f6fa", "#f8fbff", "#5ab4f5"
    pts = [(-.098, .0075, .0064), (-.085, .0063, .007), (-.06, .0057, .0064), (-.035, .0068, .0072), (-.012, .01, .0074), (.008, .0104, .0054), (.028, .0084, .0036), (.048, .0069, .0034), (.064, .0068, .0038)]
    handle = sweep("sw", [(x, y, 0, r) for x, y, r in pts[:6]], BL, sub=12, blend=.0012)["children"] + sweep("swn", [(x, y, 0, r) for x, y, r in pts[5:]], WH, sub=12, blend=.0012)["children"]
    pl = [grp("handle", [*handle, bx("flat", -.2, .2, -.05, .06, -.0062, .0062, BL, mode="intersect", round=0)]),
          bx("head", .059, .101, .0028, .0108, -.0082, .0082, WH, round=.65),
          oval("thumb", (-.012, .0158, 0), .03, .0048, .0095, BL2, blend=.001),
          grp("thumb_ribs", [bx("r", -.0009, .0009, .015, .022, -.008, .008, WH)], at=[-.012, 0, 0], mode="sub", repeat=lin(5, 1, 1, .0047, 0, 0)),
          grp("under_grip", [oval("g", (-.055, .0004, 0), .045, .0045, .009, BL2)]),
          bx("stripe", -.096, -.03, .0062, .0074, -.008, .008, WH, mode="seam", blend=.0012),
          cylz("hang", -.02, .02, .0022, BL2, x=-.09, y=.0068, mode="sub")]
    br = []
    for i in range(8):
        x = .0655+i*.0045
        for k, z in enumerate((-.0047, 0, .0047)):
            h = [.0195, .022, .0205, .0232][(i+2*(k == 1)) % 4] + (.003 if i == 7 else 0)
            br.append(rod(f"t{i}_{k}", (x, .0095, z), (x+(.0012 if i == 7 else 0), h, z), .0019, BR2 if (k != 1 and i % 2 == 0) or i == 7 else BR, rd=.6))
    paste = [(.0665, .0262, 0), (.0715, .0272, .0012), (.077, .026, -.001), (.083, .0272, .0008), (.089, .0262, 0), (.0915, .0285, 0)]
    foam = [bent("paste", paste, .0042, "#e8454a", f=.004, seg=4),
            bent("swirl", [(x, y+.0034, z) for x, y, z in paste[:-1]]+[(.0925, .0325, .001)], .0021, "#f4fbff", f=.004, seg=4)]
    lay = [L("Plastic", pl, .3), L("Rubber_bristles", br, .8), L("Foam", foam, .8)]
    tg = tags("toothbrush", ["tooth brush", "toothpaste"], "held", {"Plastic": M("plastic"), "Rubber_bristles": M("rubber"), "Foam": M("foam")}, setting=["home", "bath"])
    return out("Toothbrush: curved handle with thumb and under grips, slim neck, rows of bristle tufts of different heights and a stripe of paste.", tg, lay)

if __name__ == "__main__":
    for a in sys.argv[1:]:
        t, _, c = a.partition(":"); c = c or "c02"
        p = ROOT / DIRS[t] / "candidates" / f"{c}.json"
        spec = FUN[t][c if c in FUN[t] else "c02"]()
        p.write_text(json.dumps(spec), encoding="utf-8")
        def cnt(s): return sum(cnt(x["children"]) if "children" in x else 1 for x in s)
        print(t, c, "shapes", sum(cnt(l["shapes"]) for l in spec["layers"]))
