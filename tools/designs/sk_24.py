"""Batch 24, scifi_kitbash corners and bumpers. Usage: python tools/designs/sk_24.py [type ...]  (writes the next candidate of each).

CORNER STANDARD: the host box is x<0, y<0, z<0 of the part's local frame (its corner or edge at the local origin); the last shape of
every layer cuts that octant out, so the inner faces are flat and at 90 degrees. Arms end in a plain cut section. The part is then
shifted to stand on y = 0, centred in x and z.
FORM: every one-piece body is one group with blends on its joins and cuts; only bolts, plates, straps and lenses meet hard. No decals."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import S, box, cyl, grp, lin, rad, L
from scifi_kit import *

ROOT = pathlib.Path(__file__).resolve().parents[2] / "scifi_kitbash/parts"
EMIT, HALO = "#fffbe6", "#fff0c0"
AX = {"x": "y", "y": "z", "z": "x"}
P = lambda v: [v[2], v[0], v[1]]                      # cyclic turn about the (1,1,1) diagonal: x->y->z->x


def turn(s, k=1):
    """Copy of a shape turned k thirds about the cube diagonal."""
    for _ in range(k):
        s = dict(s, at=P(s["at"]))
        if "axis" in s: s["axis"] = AX[s["axis"]]
        elif s.get("brush") == "cube": s["size"] = P(s["size"])
        if "rotate" in s: s["rotate"] = P(s["rotate"])
        if "mirror" in s: s["mirror"] = "".join(AX[a] for a in s["mirror"])
        if "repeat" in s:
            r = s["repeat"]
            s["repeat"] = {"linear": P(r["linear"]), "steps": P(r["steps"])} if "linear" in r else dict(r, axis=AX[r["axis"]])
        if "children" in s: s["children"] = [turn(c, 1) for c in s["children"]]
        s["name"] = s["name"] + "_t"
    return s


def three(n, kids): return grp(n, [grp(f"{n}{k}", [turn(s, k) for s in kids]) for k in range(3)])
def span(n, x, y, z, c, **k): return box(n, [sum(x)/2, sum(y)/2, sum(z)/2], [x[1]-x[0], y[1]-y[0], z[1]-z[0]], c, **k)
def cham(n, axis, at, leg, c, long=1.6, **k):
    """45 degree chamfer of leg `leg` on the edge running along `axis` through `at`."""
    i = "xyz".index(axis); s = [leg*2**.5]*3; s[i] = long; r = [0, 0, 0]; r[i] = 45
    return box(n, at, s, c, mode="sub", rotate=r, **k)


def host(layers, off, cut):
    """Cut the host box out of every layer and shift the part into place."""
    return [dict(l, shapes=[grp(l["name"] + "_body", l["shapes"] + [cut], at=off)]) for l in layers]


def octant(): return span("host", (-2, 0), (-2, 0), (-2, 0), HULL_D, mode="sub")


def corner_cut(t, depth, c):
    """Cut the point (t,t,t) off by a plane normal to the diagonal, `depth` in along the diagonal."""
    p = t - depth/3**.5
    return grp("point_cut", [grp("tilt", [box("cut", [0, 0, .5], [1, 1, 1], c)], rotate=[-35.264, 0, 0])], at=[p, p, p], rotate=[0, 45, 0], mode="sub")


def on_point(n, t, depth, kids):
    """Shapes facing +z, stood on the plane that corner_cut leaves."""
    p = t - depth/3**.5
    return grp(n, [grp("tilt", kids, rotate=[-35.264, 0, 0])], at=[p, p, p], rotate=[0, 45, 0])


def soft(s, b):
    """Give a cut (or join) the blend that rounds its edge."""
    s["blend"] = b
    return s


def outline(n, kids):
    """A designed panel line: the outline of the children's union / difference, 8 mm deep."""
    return grp(n, kids, mode="seam", blend=.008)


def corner_block_chamfer():
    Lg, t, c = .46, .14, .10
    a = (Lg+t)/2; m = t-a
    q = (t-Lg)/2                                           # middle of a face's flat
    block = [span("cube", (-Lg, t), (-Lg, t), (-Lg, t), HULL),
             *[turn(soft(box("clip", [m, m, m], [1, (4*a-c*2)/2**.5, (4*a-c*2)/2**.5], HULL, mode="intersect", rotate=[45, 0, 0]), .007), k) for k in range(3)],
             soft(corner_cut(t, .2, HULL), .007)]
    # per face: a soft machined boss with a socket, and a stepped panel line round the four bolts
    face = [cyl("boss", [q, q, t-.005], .072, .04, HULL_L, axis="z", round=.15, blend=.004),
            S("polygon", "socket", [q, q, t+.02], [.08, .07, .08], HULL_D, points=6, axis="z", mode="sub", blend=.002),
            outline("panel", [box("field", [q, q, t], [.23, .23, .1], DARK, round=.3),
                              box("notch", [q+.115, q, t], [.07, .09, .2], DARK, mode="sub", blend=.025),
                              box("tab", [q, q-.115, t], [.09, .06, .1], DARK, blend=.025)])]
    bolts = [bolt("b", [q+sx*.147, q+sy*.147, t], .022) for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1))]
    point = on_point("tiedown", t, .2, [cyl("collar", [0, 0, 0], .058, .03, HULL_L, axis="z", round=.15, blend=.003),
                                        cyl("bore", [0, 0, .015], .028, .06, DARK, axis="z", mode="sub", blend=.002)])
    off = [(Lg-t)/2, Lg, (Lg-t)/2]
    return ("Chamfered corner block: caps a box corner. One cast 0.60 block with every edge broadly chamfered and softened, a machined boss with a hex "
            "socket and a notched panel line with four bolts on each face, a tie-down bore on the cut point. The three inner faces are flat at 90 degrees; 0.46 legs.",
            host([L("Hull", [grp("cast", block + [turn(x, k) for k in range(3) for x in face] + [point])], .5, .65), L("Metal", [three("bolts", bolts)], .35, 1)], off, octant()))


def corner_armoured_three():
    Lg, t = .52, .085
    core = grp("core", [span("cube", (-Lg, t), (-Lg, t), (-Lg, t), FRAME), soft(cham("e", "x", [0, t, t], .08, FRAME), .006),
                        soft(cham("e2", "y", [t, 0, t], .08, FRAME), .006), soft(cham("e3", "z", [t, t, 0], .08, FRAME), .006), soft(corner_cut(t, .16, FRAME), .006)])
    z0, z1, x1 = t-.008, t+.04, t+.04
    y0, y1 = -Lg+.05, t-.035
    # one pressed plate on the +z face, lapping over the edge onto the +x face; turned twice it makes a pinwheel
    plate = grp("plate", [span("main", (-Lg+.05, x1), (y0, y1), (z0, z1), HULL),
                          span("lap", (t-.008, x1), (y0, y1), (-.09, z1), HULL, blend=.012),
                          soft(cham("edge", "y", [x1, 0, z1], .065, HULL), .006),
                          soft(cham("low", "z", [-Lg+.05, y0, z1], .15, HULL), .004), soft(cham("low2", "z", [x1, y0, z1], .11, HULL), .004),
                          soft(cham("top_l", "z", [-Lg+.05, y1, z1], .06, HULL), .004),
                          box("pocket", [-.27, -.22, z1], [.20, .24, .036], HULL_D, mode="sub", round=.1, blend=.003),
                          box("rib", [-.27, -.22, z1-.014], [.05, .17, .026], HULL_L, round=.15, rotate=[0, 0, -45], blend=.006),
                          outline("panel", [box("a", [-.30, -.02, z1], [.5, .09, .1], DARK, round=.3),
                                            box("b", [-.02, -.05, z1], [.16, .15, .1], DARK, round=.2, blend=.04),
                                            box("c", [-.02, -.30, z1], [.085, .40, .1], DARK, blend=.04)])])
    bolts = [bolt("b1", [-.38, -.02, z1], .02), bolt("b2", [-.18, -.40, z1], .02), bolt("b3", [-.05, -.41, z1], .02)]
    boss = on_point("boss", t+.04, .2, [S("polygon", "hex", [0, 0, .025], [.30, .08, .30], HULL_L, points=6, axis="z", round=.15),
                                        S("polygon", "dish", [0, 0, .08], [.21, .06, .21], HULL_D, points=6, axis="z", mode="sub", blend=.002),
                                        S("polygon", "cap", [0, 0, .045], [.13, .045, .13], HULL, points=6, axis="z", round=.1, blend=.002)])
    hb = on_point("boss_bolts", t+.04, .2, [bolt("hb", [0, .118, .063], .012), bolt("hb2", [.102, -.059, .063], .012), bolt("hb3", [-.102, -.059, .063], .012)])
    off = [(Lg-t)/2, Lg, (Lg-t)/2]
    return ("Armoured cube corner: caps a box corner. A cast corner shell with three thick pressed plates lapped like a pinwheel, each over one edge onto "
            "the next face, with a rounded ribbed pocket, a designed panel line and bolts, and a bolted hexagon boss on the point. Inner faces flat at 90 degrees, 0.52 legs.",
            host([L("Hull", [three("armour", [plate]), corner_cut(t+.04, .2, HULL), boss], .5, .65), L("Frame", [core, corner_cut(t+.04, .2, FRAME)], .55, .7), L("Metal", [three("bolts", bolts), hb], .35, 1)], off, octant()))


def faces_trim(t, w, b, c):
    """Flatten the two-arm union: nothing past the outer faces (a blended join of flush faces bulges)."""
    return [span("flat_z", (-2, 1), (-2, 1), (t, t+.3), c, mode="sub", blend=b), span("flat_y", (-2, 1), (t, t+.3), (-2, 1), c, mode="sub", blend=b),
            span("flat_x", (t, t+.3), (-2, 1), (-2, 1), c, mode="sub", blend=b), span("flat_back", (-2, 1), (-2, 1), (-w-.3, -w), c, mode="sub", blend=b)]


def stepped_joint(n, x, y_mid, step):
    """A parting line across the top arm that steps along the arm half way; turned onto the side arm by swapping x and y."""
    top = outline(n+"_t", [span("a", (-2, x), (y_mid, 1), (-1, 1), DARK), span("b", (-2, x-step), (-1, y_mid+.02), (-1, 1), DARK, blend=.02)])
    side = outline(n+"_s", [span("a", (y_mid, 1), (-2, x), (-1, 1), DARK), span("b", (-1, y_mid+.02), (-2, x-step), (-1, 1), DARK, blend=.02)])
    return [top, side]


def corner_channel_l():
    Lg, w, t = .58, .15, .09
    q = (t-w)/2
    body = grp("angle", [span("top", (-Lg, t), (-w, t), (-w, t), HULL), span("side", (-w, t), (-Lg, t), (-w, t), HULL, blend=.004),
                         *faces_trim(t, w, .004, HULL),
                         soft(cham("turn", "z", [t, t, 0], .14, HULL), .006),
                         soft(cham("front_top", "x", [0, t, t], .03, HULL), .004), soft(cham("front_side", "y", [t, 0, t], .03, HULL), .004),
                         soft(cham("front_in_t", "x", [0, -w, t], .025, HULL), .004), soft(cham("front_in_s", "y", [-w, 0, t], .025, HULL), .004),
                         span("ch_t", (-2, q+.028), (q-.028, q+.028), (t-.045, t+.1), HULL_D, mode="sub", blend=.003),
                         span("ch_s", (q-.028, q+.028), (-2, q+.028), (t-.045, t+.1), HULL_D, mode="sub", blend=.003),
                         span("ch_top", (-2, q+.025), (t-.03, t+.1), (q-.025, q+.025), HULL_D, mode="sub", blend=.002),
                         span("ch_right", (t-.03, t+.1), (-2, q+.025), (q-.025, q+.025), HULL_D, mode="sub", blend=.002),
                         *stepped_joint("joint", -.19, q, .055)])
    b = [bolt("t1", [-Lg+.07, q+.068, t], .018), bolt("t2", [-Lg+.07, q-.068, t], .018), bolt("s1", [q+.068, -Lg+.07, t], .018), bolt("s2", [q-.068, -Lg+.07, t], .018),
         bolt("c1", [-.12, q+.068, t], .018), bolt("c2", [q+.068, -.12, t], .018)]
    off = [(Lg-t)/2, Lg, (w-t)/2]
    return ("L channel corner: turns a trim 90 degrees on a box corner. One machined angle section wraps the two edges (inner faces flat at 90 degrees on "
            "the box's front, top and side), with an open double-lip channel on the front, top and side, a clipped outer turn, stepped parting lines and "
            "clean cut arm ends. Arms 0.58 from the corner, section 0.24 square.",
            host([L("Hull", [body], .5, .65), L("Metal", [grp("bolts", b)], .35, 1)], off, octant()))


def corner_edge_l():
    Lg, w, t, k = .58, .15, .13, .22
    q = -.005; a = .17
    r = 2**.5
    diag = lambda n, wid, d0, d1, c, **kw: box(n, [q-a/2, q-a/2, (d0+d1)/2], [a*r+wid*.41, wid, d1-d0], c, rotate=[0, 0, -45], **kw)
    slot = lambda n, wid, d0, d1, c, s0=-Lg-.1, **kw: [span(n+"_t", (s0, q-a), (q-wid/2, q+wid/2), (d0, d1), c, **kw),
                                            span(n+"_s", (q-wid/2, q+wid/2), (s0, q-a), (d0, d1), c, **kw), diag(n+"_d", wid, d0, d1, c, **kw)]
    body = grp("angle", [span("top", (-Lg, t), (-w, t), (-w, t), HULL), span("side", (-w, t), (-Lg, t), (-w, t), HULL, blend=.012),
                         *faces_trim(t, w, .006, HULL),
                         soft(cham("turn", "z", [t, t, 0], k, HULL), .012),
                         soft(cham("front_top", "x", [0, t, t], .075, HULL), .007), soft(cham("front_side", "y", [t, 0, t], .075, HULL), .007),
                         soft(cham("back_top", "x", [0, t, -w], .05, HULL), .005), soft(cham("back_side", "y", [t, 0, -w], .05, HULL), .005),
                         grp("front_turn", [box("cut", [0, 0, 0], [k*r+.05, .075*r, .075*r], HULL, rotate=[45, 0, 0])], at=[t-k/2, t-k/2, t], rotate=[0, 0, -45], mode="sub", blend=.007),
                         *slot("groove", .062, t-.04, t+.1, HULL_D, mode="sub", blend=.003),
                         box("inner_cut", [-w, -w, 0], [.13, .13, 2], HULL, mode="sub", rotate=[0, 0, 45], blend=.006),
                         *stepped_joint("joint", -.20, q, .06)])
    bed = slot("bed", .036, t-.06, t-.026, FRAME, s0=-Lg+.005)
    lit = [span("lit_t", (-.44, -.27), (q-.014, q+.014), (t-.032, t-.014), EMIT, round=.4), span("lit_s", (q-.014, q+.014), (-.44, -.27), (t-.032, t-.014), EMIT, round=.4),
           span("halo_t", (-.455, -.255), (q-.024, q+.024), (t-.036, t-.022), HALO, round=.3), span("halo_s", (q-.024, q+.024), (-.455, -.255), (t-.036, t-.022), HALO, round=.3)]
    b = [bolt("t1", [-Lg+.055, q+.06, t], .018), bolt("t2", [-Lg+.055, q-.085, t], .018), bolt("s1", [q+.06, -Lg+.055, t], .018), bolt("s2", [q-.085, -Lg+.055, t], .018)]
    off = [(Lg-t)/2, Lg, (w-t)/2]
    return ("L edge corner: a heavy cast edge trim turning 90 degrees on a box corner. Outside it turns by a broad softened 45 degree piece; a light slot "
            "follows the same turn, with a lamp in each arm; stepped parting lines. Inside the faces stay flat at 90 degrees. Clean cut arm ends, arms 0.58.",
            host([L("Hull", [body], .5, .65), L("Frame", bed, .55, .7), L("Metal", [grp("bolts", b)], .35, 1), L("Light", lit, .4, 0)], off, octant()))


def corner_edge_y():
    Lg, w, t = .60, .14, .085
    q = (t-w)/2
    hw, ht = .23, .13
    arm = grp("arm", [span("bar", (-Lg, -.1), (-w, t), (-w, t), HULL), soft(cham("ft", "x", [0, t, t], .045, HULL), .005),
                      soft(cham("fb", "x", [0, -w, t], .025, HULL), .004), soft(cham("tb", "x", [0, t, -w], .025, HULL), .004),
                      span("groove_f", (-Lg-.1, -.19), (q-.022, q+.022), (t-.03, t+.1), HULL_D, mode="sub", blend=.003),
                      span("groove_t", (-Lg-.1, -.19), (t-.03, t+.1), (q-.022, q+.022), HULL_D, mode="sub", blend=.003),
                      outline("joint", [span("a", (-2, -Lg+.15), (-1, q), (-1, 1), DARK), span("b", (-2, -Lg+.11), (q-.02, 1), (-1, q+.02), DARK, blend=.02),
                                        span("c", (-2, -Lg+.11), (q-.02, 1), (q, 1), DARK, blend=.02)])], blend=.012)
    hub = grp("hub", [span("cube", (-hw, ht), (-hw, ht), (-hw, ht), HULL),
                      *[turn(soft(cham("e", "x", [0, ht, ht], .11, HULL), .01), k) for k in range(3)],
                      *[turn(soft(cham("f", "x", [0, ht, -hw], .05, HULL), .006), k) for k in range(3)],
                      *[turn(soft(cham("g", "x", [0, -hw, ht], .05, HULL), .006), k) for k in range(3)],
                      soft(corner_cut(ht, .17, HULL), .01)])
    cap = on_point("cap", ht, .17, [cyl("seat", [0, 0, .002], .062, .02, HULL_L, axis="z", round=.15, blend=.003), bolt("big", [0, 0, .011], .034)])
    b = [bolt("b1", [-Lg+.06, q+.06, t], .015), bolt("b2", [-Lg+.06, q-.06, t], .015), bolt("h", [-.165, -.045, ht], .019), bolt("h2", [-.045, -.165, ht], .019)]
    off = [(Lg-t)/2, Lg, (Lg-t)/2]
    return ("Three-way edge corner: three edge trims welded into one knuckle at a box corner. Angle-section arms with a rounded groove on each outer face, "
            "a stepped parting line and clean cut ends run into a heavier softened knuckle with a big bolt on its point. Inner faces flat at 90 degrees; arms 0.60.",
            host([L("Hull", [grp("cast", [hub, three("arms", [arm])])], .5, .65), L("Metal", [three("bolts", b), cap], .35, 1)], off, octant()))


def corner_round_cover():
    half, w, t, R = .36, .30, .11, .27
    a = R-t
    def solid(n, x0, x1, grow, c, **k):
        e = t+grow
        return grp(n, [cyl("roll", [(x0+x1)/2, -a, -a], R+grow, x1-x0, c, axis="x"),
                       span("trim_y", (x0-.1, x1+.1), (-1, -a), (-1, 1), c, mode="sub"), span("trim_z", (x0-.1, x1+.1), (-1, 1), (-1, -a), c, mode="sub"),
                       span("front", (x0, x1), (-w-grow, -a), (-a, e), c), span("top", (x0, x1), (-a, e), (-w-grow, -a), c),
                       span("core", (x0, x1), (-w-grow, -a-.005), (-w-grow, -a-.005), c),
                       soft(cham("toe", "x", [0, -w-grow, e], .035, c), .004), soft(cham("toe2", "x", [0, e, -w-grow], .035, c), .004)], **k)
    collar = lambda s: grp(f"collar{s}", [solid("c", *sorted([s*(half-.11), s*half]), .03, HULL_L),
                                          soft(cham("cf", "y", [s*half, 0, t+.03], .05, HULL_L), .007), soft(cham("ct", "z", [s*half, t+.03, 0], .05, HULL_L), .007),
                                          soft(cham("ci", "y", [s*(half-.11), 0, t+.03], .02, HULL_L), .003)], blend=.008)
    cast = grp("cast", [solid("shell", -half+.05, half-.05, 0, HULL), collar(1), collar(-1),
                        # one saddle-shaped service panel over the roll: waisted middle, rounded corners
                        outline("panel", [span("field", (-.17, .17), (-.20, 1), (-.20, 1), DARK, round=.1),
                                          span("waist_t", (-.07, .07), (t-.06, 1), (-.23, -.13), DARK, blend=.035),
                                          span("waist_f", (-.07, .07), (-.23, -.13), (t-.06, 1), DARK, blend=.035)])])
    bx = half-.055
    f = [bolt("f1", [bx, -w+.07, t+.03], .022, mirror="x"), bolt("f2", [bx, -a+.04, t+.03], .022, mirror="x"), bolt("fm", [.12, -.12, t], .019, mirror="x")]
    tp = [bolt("t1", [-w+.07, bx, t+.03], .022), bolt("t2", [-a+.04, bx, t+.03], .022), bolt("tm", [-.12, .12, t], .019),
          bolt("t1m", [-w+.07, -bx, t+.03], .022), bolt("t2m", [-a+.04, -bx, t+.03], .022), bolt("tmm", [-.12, -.12, t], .019)]
    off = [0, w+.03, (w-t)/2]
    return ("Round edge cover: a broad rounded casting that caps a box edge, running along x. A quarter-round roll with flat skirts on the two faces, "
            "raised bolted end collars filleted into it and a waisted service panel line over the roll. Inner faces flat at 90 degrees; clean cut ends, 0.72 long.",
            host([L("Hull", [cast], .5, .65), L("Metal", [grp("bolts", f + [turn(x, 2) for x in tp])], .35, 1)], off,
                 span("host", (-2, 2), (-2, 0), (-2, 0), HULL_D, mode="sub")))


D = .27


def plan(n, y0, y1, inset, c, leg=.11, soften=0, rnd=.14, extra=(), **k):
    """A U bumper seen from above: front bar with softened 45 degree corners and two returns to the wall, between heights y0 and y1."""
    x, z = .5-inset, D-inset
    kids = [span("slab", (-x, x), (y0, y1), (-.05, z), c, round=rnd), soft(cham("corner", "y", [x, 0, z], leg, c, long=.34, mirror="x"), soften),
            span("cavity", (-.34, .34), (-.2, .2), (-.05, .15), c, mode="sub", round=.08), *extra]
    return grp(n, kids, **k)


def back_face(c): return span("trim", (-.492, .492), (-.2, .2), (0, .32), c, mode="intersect")     # flat mounting face, exactly 1.00 wide


def bumper_hazard():
    rails = grp("frame", [plan("rail_top", .07, .14, .014, HULL), plan("rail_low", -.14, -.07, .014, HULL),
                          grp("foot", [span("pad", (.34, .5), (-.14, .14), (-.05, .04), HULL, round=.2)], mirror="x", blend=.003),
                          back_face(HULL)])
    # the moulded rubber: one colour, slanted grooves 3 cm deep across the front
    slant = lambda n, nx, x: grp(n, [box("groove", [0, 0, 0], [.042, .34, .09], RUBBER, rotate=[0, 0, -35])], at=[x, 0, D+.012], repeat=lin(nx=nx, sx=.094))
    rubber = plan("rubber", -.085, .085, 0, RUBBER, soften=0, rnd=.12,
                  extra=[grp("slants", [slant("mid", 4, 0), grp("sides", [slant("side", 1, .34)], mirror="x")], mode="sub", blend=.003), back_face(RUBBER)])
    clamps = grp("clamps", [span("strap", (.205, .265), (-.152, .152), (D-.075, D+.016), HULL_L, round=.15)], mirror="x")
    b = [bolt("t", [.235, .108, D+.016], .019, mirror="xy")]
    return ("Hazard bumper: mounts flat on a wall or hull (back z=0), 1.00 wide. A U-shaped guard with softened 45 degree corners and returning ends on "
            "foot pads; two steel rails hold a moulded rubber buffer with deep slanted grooves, tied by two bolted straps.",
            [L("Hull", [rails, clamps], .5, .65), L("Rubber", [rubber], .9, 0), L("Metal", b, .35, 1)])


def bumper_segmented():
    cast = grp("cast", [plan("rail_top", .08, .14, 0, HULL), plan("rail_low", -.14, -.08, 0, HULL),
                        plan("web", -.09, .09, .04, HULL, rnd=0, blend=.003),
                        grp("pockets", [span("pocket", (.028, .17), (-.058, .058), (D-.075, D+.1), HULL_D, round=.25, mirror="x")], mode="sub", blend=.003),
                        outline("parting", [span("a", (.325, .52), (0, .2), (-.02, .32), DARK), span("b", (.355, .52), (-.2, .02), (-.02, .32), DARK, blend=.025)]) | {"mirror": "x"},
                        grp("foot", [span("pad", (.34, .5), (-.14, .14), (-.05, .04), HULL, round=.2)], mirror="x", blend=.003),
                        back_face(HULL)])
    panels = [span("panel", (.048, .15), (-.036, .036), (D-.09, D-.048), FRAME, round=.4, mirror="x")]
    pads = plan("pads", -.064, .064, .004, HULL_L, soften=0, rnd=.14,
                extra=[span("only", (.35, .5), (-.2, .2), (.05, .32), HULL_L, mode="intersect", mirror="x", round=.15),
                       span("vent", (.36, .40), (-.006, .006), (D-.05, D+.1), DARK, mode="sub", round=.5, mirror="x", blend=.008)])
    bands = grp("bands", [grp("band", [span("strap", (.20, .27), (-.152, .152), (D-.075, D+.016), HULL_L, round=.14),
                                       span("relief", (.222, .248), (-.055, .055), (D-.004, D+.1), HULL_D, mode="sub", round=.4, blend=.003)])], mirror="x")
    b = [bolt("t", [.235, .108, D+.016], .019, mirror="xy")]
    return ("Segmented bumper: mounts flat on a wall or hull (back z=0), 1.00 wide. A U-shaped guard cast in one piece (two rails, a web with two sunk "
            "panels, returning ends on foot pads), two bolted bands over it and a rounded armour pad wrapping each corner.",
            [L("Hull", [cast, pads, bands, back_face(HULL)], .5, .65), L("Frame", panels, .55, .7), L("Metal", b, .35, 1)])


def clean(x):
    if isinstance(x, dict): return {k: clean(v) for k, v in x.items() if v is not None}
    return [clean(v) for v in x] if isinstance(x, list) else x


if __name__ == "__main__":
    types = {f.__name__: f for f in (corner_armoured_three, corner_block_chamfer, corner_channel_l, corner_edge_l, corner_edge_y, corner_round_cover, bumper_hazard, bumper_segmented)}
    for n in sys.argv[1:] or types:
        d = ROOT / ("trims" if n.startswith("bumper") else "corners") / n / "candidates"
        num = max([int(p.stem[1:]) for p in d.glob("c*.json")], default=0) + 1
        about, layers = types[n]()
        json.dump(clean({"about": about, "layers": layers}), open(d / f"c{num:02}.json", "w"), indent=1)
        print(n, f"c{num:02}")
