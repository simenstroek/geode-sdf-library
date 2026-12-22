"""scifi_kitbash wings and tails, batch 05 (round 2, under 100 primitives each). One wedge per wing or fin, built once
in a local frame (s = span, t = thickness, z = chord, nose +z); gaps are one seam box each, colour zones one thin plate.
Run: python tools/designs/sk_05.py [id ...]"""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from sdfkit import box, cyl, grp, L
from scifi_kit import HULL, HULL_L, HULL_D, FRAME, DARK, STEEL, ACCENT, LIGHT, WHITE, BLUE

ROOT = pathlib.Path(__file__).resolve().parents[2] / "scifi_kitbash/parts/wings"

def add(a, b): return [x+y for x, y in zip(a, b)]
def mul(a, k): return [x*k for x in a]
def sub(a, b): return [x-y for x, y in zip(a, b)]
def dot(a, b): return sum(x*y for x, y in zip(a, b))
def unit(a): return mul(a, 1/dot(a, a)**.5)

class Frame:
    def __init__(s, o=(0, 0, 0), u=(1, 0, 0), v=(0, 1, 0)): s.o, s.u, s.v = list(o), list(u), list(v)
    def dir(f, d): return [f.u[i]*d[0]+f.v[i]*d[1]+(0, 0, 1)[i]*d[2] for i in range(3)]
    def pt(f, p): return add(f.o, f.dir(p))

FLAT = Frame()

def plane(a, b, c, out):
    """(normal, point) of the plane through a, b, c (local s,t,z), normal turned toward `out`."""
    p, q = sub(b, a), sub(c, a)
    n = unit([p[1]*q[2]-p[2]*q[1], p[2]*q[0]-p[0]*q[2], p[0]*q[1]-p[1]*q[0]])
    return (n if dot(n, out) > 0 else mul(n, -1)), list(a)

def cut(name, pl, f, c, blend=0):
    """Sub box whose face is the plane: removes the side the normal points to."""
    n, p = f.dir(pl[0]), f.pt(pl[1])
    rot = [math.degrees(math.asin(max(-1, min(1, n[2])))), 0, math.degrees(math.atan2(-n[0], n[1]))]
    k = {"blend": blend, "chamfer": True} if blend else {}
    return box(name, [round(x, 4) for x in add(p, mul(n, 15))], [30, 30, 30], c, mode="sub", rotate=[round(x, 3) for x in rot], **k)

def euler(ex, ey):
    """Spec rotation (degrees, Rz Ry Rx) that turns local x to ex and local y to ey."""
    ez = [ex[1]*ey[2]-ex[2]*ey[1], ex[2]*ey[0]-ex[0]*ey[2], ex[0]*ey[1]-ex[1]*ey[0]]
    if abs(ex[2]) > .9999: rx, ry, rz = 0, -math.copysign(math.pi/2, ex[2]), math.atan2(-ey[0], ey[1])
    else: rx, ry, rz = math.atan2(ey[2], ez[2]), math.asin(-ex[2]), math.atan2(ex[1], ex[0])
    return [round(math.degrees(a), 3) for a in (rx, ry, rz)]

def pbox(name, f, at, ex, ey, size, c, brush="cube", **k):
    """Box (or cylinder, axis ey) at local point `at`, its x along local ex and y along local ey."""
    return {"name": name, "brush": brush, "at": [round(x, 4) for x in f.pt(at)], "size": [round(x, 4) for x in size],
            "rotate": euler(unit(f.dir(ex)), unit(f.dir(ey))), "color": c, "round": k.pop("round", 0), "blend": k.pop("blend", 0), **k}

class Wing:
    """Planform: root at s = 0 (leading z l0, trailing e0), tip at s = S (l1, e1), thickness tr to tt, thin trailing edge.
    sym: both faces shaped (fins), else flat underside."""
    def __init__(w, S, l0, e0, l1, e1, tr, tt, f=FLAT, sym=False, spar=.34):
        w.S, w.l0, w.e0, w.l1, w.e1, w.f, w.sym = S, l0, e0, l1, e1, f, sym
        h, hh = (tr/2, tt/2) if sym else (tr, tt)
        te, le = (.008, .016) if sym else (.016, .04)
        z0, z1 = l0-spar*(l0-e0), l1-spar*(l1-e1)
        up = [0, 1, 0]
        w.tops = [plane([0, h, z0], [S, hh, z1], [0, h, z0-.1], up),
                  plane([0, te, e0], [S, te, e1], [0, h, z0], up),
                  plane([0, le, l0], [S, le, l1], [0, h, z0], up)]
        w.h, w.le = h, le

    def lez(w, s): return w.l0+(w.l1-w.l0)*s/w.S
    def tez(w, s): return w.e0+(w.e1-w.e0)*s/w.S
    def pt(w, s, k): return (s, w.lez(s)+(w.tez(s)-w.lez(s))*k)   # k: chord fraction, 0 = leading edge

    def edge(w, which, grow=0):
        """Vertical plane along the leading or trailing edge."""
        a, b, out = (w.l0, w.l1, 1) if which == "le" else (w.e0, w.e1, -1)
        return plane([0, 0, a+out*grow], [w.S, 0, b+out*grow], [0, 1, a+out*grow], [0, 0, out])

    def body(w, name, c, **k):
        """The wedge: one stock box and its plane cuts (6, or 9 for a fin)."""
        lo = -w.h if w.sym else 0
        z0, z1 = min(w.e0, w.e1), max(w.l0, w.l1)
        kids = [pbox("stock", w.f, [w.S/2, (w.h+lo)/2, (z0+z1)/2], [1, 0, 0], [0, 1, 0], [w.S, w.h-lo, z1-z0+.02], c),
                cut("le", w.edge("le"), w.f, c), cut("te", w.edge("te"), w.f, c)]
        planes = list(w.tops)
        if w.sym: planes += [([n[0], -n[1], n[2]], [p[0], -p[1], p[2]]) for n, p in w.tops]
        else:  # rounded-off lower leading edge
            planes.append(plane([0, 0, w.l0-.07], [w.S, 0, w.l1-.05], [0, w.le*.9, w.l0], [0, -1, 1]))
        return grp(name, kids+[cut(f"face{i}", p, w.f, c) for i, p in enumerate(planes)], **k)

    def surf(w, s, z, side=1):
        """(height, normal) of the upper (side -1: lower) surface at plan point s, z."""
        t, n = min((p[1]-(n[0]*(s-p[0])+n[2]*(z-p[2]))/n[1], n) for n, p in w.tops)
        return side*t, [n[0], side*n[1], n[2]]

    def plate(w, name, mid, d, length, width, c, cuts=(), side=1, proud=.003):
        """8 mm plate lying in the surface at plan point `mid`, its length along plan direction d, `proud` above it."""
        t, n = w.surf(*mid, side)
        ex = [d[0], -(n[0]*d[0]+n[2]*d[1])/n[1], d[1]]
        at = [a+b*(proud-.004) for a, b in zip([mid[0], t, mid[1]], n)]
        b = pbox(name, w.f, at, ex, n, [length, .008, width], c)
        return grp(name, [b, *[cut(f"clip{i}", w.edge(e, .004), w.f, c) for i, e in enumerate(cuts)]]) if cuts else b

    def strip(w, a, b, f, back):
        """Hinge line from span a to b at chord fraction f: (midpoint, direction, length, unit normal toward aft (back 1) or fore)."""
        p, q = w.pt(a, f), w.pt(b, f)
        d = [q[0]-p[0], q[1]-p[1]]; L_ = math.hypot(*d); d = [x/L_ for x in d]
        nrm = [-d[1], d[0]]
        if nrm[1]*back > 0: nrm = [-nrm[0], -nrm[1]]
        return [(p[0]+q[0])/2, (p[1]+q[1])/2], d, L_, nrm

    def seam_box(w, name, mid, d, length, width, depth=.01):
        return pbox(name, w.f, [mid[0], 0, mid[1]], [d[0], 0, d[1]], [0, 1, 0], [length, 1, width], DARK, mode="seam", blend=depth)

    def flap(w, name, a, b, f, c, back=1, depth=.012, plate_w=None):
        """Flap (back 1) or slat (back -1): one seam box past the edge and one plate clipped at that edge."""
        mid, d, ln, n = w.strip(a*w.S, b*w.S, f, back)
        seam = w.seam_box(name+"_gap", [mid[0]+n[0]*.4, mid[1]+n[1]*.4], d, ln, .8, depth)
        pw = plate_w or .4
        m = [mid[0]+n[0]*(pw/2+.016), mid[1]+n[1]*(pw/2+.016)]
        # seat the plate on the plane under the middle of the flap, not under the middle of the oversize plate
        sm = [mid[0]+n[0]*.05, mid[1]+n[1]*.05]
        t, nn = w.surf(*sm)
        t_m = t-(nn[0]*(m[0]-sm[0])+nn[2]*(m[1]-sm[1]))/nn[1]
        ex = [d[0], -(nn[0]*d[0]+nn[2]*d[1])/nn[1], d[1]]
        at = [p+q*-.001 for p, q in zip([m[0], t_m, m[1]], nn)]
        plate = grp(name+"_plate", [pbox("plate", w.f, at, ex, nn, [ln-.03, .008, pw], c), cut("clip", w.edge("te" if back > 0 else "le", .004), w.f, c)])
        return seam, plate

    def hatch(w, name, s, k, a, b, side=1):
        """Hatch at span s, chord fraction k: (seam box, raised plate, four bolts as one repeat)."""
        m = list(w.pt(s, k))
        t, n = w.surf(*m, side)
        ex = [1, -n[0]/n[1], 0]
        bolts = pbox(name+"_bolts", w.f, [p+q*.008 for p, q in zip([m[0], t, m[1]], n)], ex, n, [.044, .02, .044], STEEL, "cylinder",
                     round=.2, repeat={"linear": [2, 1, 2], "steps": [round(2*a-.1, 4), 0, round(2*b-.1, 4)]})
        return w.seam_box(name, m, [1, 0], 2*a+.05, 2*b+.05, .008), w.plate(name+"_plate", m, [1, 0], 2*a, 2*b, HULL_D, side=side), bolts

def surfaces(w, flap=(.08, .5), ail=(.54, .92), slat=(.1, .9), flap_c=HULL_D, slat_c=HULL_L, slat_f=.15):
    """Flap, aileron and slat of one wing: (seam boxes, plates)."""
    pairs = [w.flap("flap", *flap, .73, flap_c), w.flap("aileron", *ail, .75, flap_c), w.flap("slat", *slat, slat_f, slat_c, -1, .01)]
    return [s for s, _ in pairs], [p for _, p in pairs]

def panel(w, name, a, b, f0, f1):
    """One inspection panel outline."""
    p, q = w.pt((a+b)/2, f0), w.pt((a+b)/2, f1)
    return w.seam_box(name, [p[0], (p[1]+q[1])/2], [1, 0], b-a, p[1]-q[1], .007)

def stripe(w, name, a, b, f, c=ACCENT, width=.07, side=1):
    mid, d, ln, _ = w.strip(a, b, f, 1)
    return w.plate(name, mid, d, ln, width, c, side=side, proud=.006)

def band(fin, name, s, width, c, k0=.38, k1=.97, cuts=()):
    """Chordwise band on both faces of a fin, on its aft plane."""
    p, q = fin.pt(s, k0), fin.pt(s, k1)
    return [fin.plate(f"{name}{i}", [s, (p[1]+q[1])/2], [0, 1], p[1]-q[1], width, c, cuts, side=side, proud=.005) for i, side in enumerate((1, -1))]

def fairing(name, c, nose, tail, hw, h, ch=.11, nose_w=.14, nose_h=.09):
    """Body on y = 0, one box and six cuts: clipped plan, chamfered shoulders, sloped nose and tail."""
    zs = nose-.75
    cuts = [(plane([hw, 0, zs], [hw, 1, zs], [nose_w, 0, nose], [1, 0, 1]), "x"),
            (plane([hw, h-ch, 0], [hw-ch, h, 0], [hw, h-ch, 1], [1, 1, 0]), "x"),
            (plane([hw, 0, tail+.2], [hw, 1, tail+.2], [hw-.14, 0, tail], [1, 0, -1]), "x"),
            (plane([0, nose_h, nose], [1, nose_h, nose], [0, h, zs-.1], [0, 1, 1]), None),
            (plane([0, 0, nose-.14], [1, 0, nose-.14], [0, nose_h*.8, nose], [0, -1, 1]), None),
            (plane([0, h, tail+.55], [1, h, tail+.55], [0, h*.6, tail], [0, 1, -1]), None)]
    kids = [box("stock", [0, h/2, (nose+tail)/2], [2*hw, h, nose-tail], c)]
    for i, (pl, m) in enumerate(cuts):
        k = cut(f"face{i}", pl, FLAT, c)
        if m: k["mirror"] = m
        kids.append(k)
    return grp(name, kids)

def pod(name, x, w_, h, z0, z1, c, nose=.3, tail=.22):
    """Tip pod: a box with a tapered, clipped nose and tail (one box, four cuts)."""
    a = w_/2
    cuts = [(plane([a, 0, z1-nose], [a, 1, z1-nose], [a*.35, 0, z1], [1, 0, 1]), "x"),
            (plane([a, 0, z0+tail], [a, 1, z0+tail], [a*.45, 0, z0], [1, 0, -1]), "x"),
            (plane([0, h, z1-nose], [1, h, z1-nose], [0, h*.45, z1], [0, 1, 1]), None),
            (plane([0, h, z0+tail], [1, h, z0+tail], [0, h*.55, z0], [0, 1, -1]), None)]
    kids = [box("stock", [0, h/2, (z0+z1)/2], [w_, h, z1-z0], c)]
    for i, (pl, m) in enumerate(cuts):
        k = cut(f"face{i}", pl, FLAT, c)
        if m: k["mirror"] = m
        kids.append(k)
    return grp(name, kids, at=[x, 0, 0])

def layers(**k):
    props = {"Hull": (.55, .45), "Frame": (.55, .45), "Metal": (.4, .8), "Accent": (.6, .2), "Light": (.3, 0)}
    return [L(n, v, *props[n]) for n, v in k.items() if v]

def mir(n, shapes): return grp(n, shapes, mirror="x")

def line(n, z, hw=1.4, y=.2, depth=.008, d=.02): return box(n, [0, y, z], [hw, .8, d], DARK, mode="seam", blend=depth)


def wing_swept_canted():
    w = Wing(2.05, .55, -.95, -.72, -1.3, .24, .085)
    seams, plates = surfaces(w, slat=(.1, .92), slat_f=.17)
    hs, hp, hb = w.hatch("hatch", .7, .48, .15, .12)
    c = math.radians(70)
    tip = Frame((2.0, .04, 0), (math.cos(c), math.sin(c), 0), (-math.sin(c), math.cos(c), 0))
    fin = Wing(.8, -.5, -1.42, -1.14, -1.54, .11, .05, tip, sym=True)
    rail = pod("rail", 2.03, .18, .16, -1.46, -.48, HULL_L)
    half = [w.body("wedge", HULL), *seams, panel(w, "panel", 1.05, 1.6, .26, .66), hs, rail, fin.body("fin", HULL),
            fin.seam_box("rudder", [.3, fin.pt(.3, .7)[1]-.3], [1, (fin.pt(.6, .7)[1]-fin.pt(0, .7)[1])/.6], .45, .6, .007)]
    core = fairing("core", HULL, 1.35, -1.12, .4, .36, .13)
    spine = grp("spine", [box("block", [0, .33, -.3], [.36, .2, 1.2], HULL_L),
                          cut("ramp", plane([0, .43, .02], [1, .43, .02], [0, .34, .32], [0, 1, 1]), FLAT, HULL_L)])
    body = [core,
            box("intake", [.31, .34, .22], [.13, .16, .56], DARK, mode="sub", mirror="x"),
            line("nose_line", .72), line("aft_line", -.55, d=.3),
            box("nozzle", [.19, .16, -1.12], [.22, .13, .16], DARK, mode="sub", mirror="x"),
            spine,
            box("vent_bay", [0, .44, -.55], [.24, .07, .4], DARK, mode="sub")]
    metal = [mir("bolts", [hb]), cyl("jet", [.19, .16, -1.04], .05, .07, STEEL, axis="z", mirror="x"),
             box("vent_slats", [0, .412, -.55], [.24, .016, .035], STEEL, repeat={"linear": [1, 1, 4], "steps": [0, 0, .095]}),
             box("intake_vane", [.31, .3, .25], [.12, .016, .34], STEEL, mirror="x")]
    accent = [stripe(w, "stripe", 1.2, 1.65, .28), *band(fin, "fin_band", .56, .08, ACCENT)]
    return ("Swept wing pair on a low fairing: the main lifting part of a fighter or shuttle. One wedge aerofoil per side with "
            "flaps, ailerons and a light slat, a panel and a bolted hatch; canted tip fins on stout rails. Centre body with side "
            "intakes, a louvred vent and twin nozzles. Flat underside on y = 0 mounts on a hull; nose +z.",
            layers(Hull=[grp("Body", body), mir("Wings", half)], Frame=[mir("plates", [*plates, hp])], Metal=metal,
                   Accent=[mir("marks", accent)], Light=[box("nav", [2.03, .09, -.475], [.05, .04, .03], LIGHT, mirror="x")]))


def tail_delta_fin():
    w = Wing(1.6, .75, -.95, -.72, -1.15, .2, .055)
    seams, plates = surfaces(w, (.12, .52), (.56, .93), (.16, .9))
    hs, hp, hb = w.hatch("hatch", .6, .5, .15, .12)
    fin = Wing(1.35, .2, -.98, -.72, -1.22, .16, .06, Frame((0, .12, 0), (0, 1, 0), (1, 0, 0)), sym=True)
    rs, rp = fin.flap("rudder", .24, .84, .7, HULL, depth=.011, plate_w=.3)
    fh = [fin.hatch("fin_hatch", .5, .5, .15, .11, side) for side in (1, -1)]
    core = fairing("core", HULL, 1.22, -1.05, .27, .3, .11, .08, .07)
    saddle = grp("saddle", [box("block", [0, .28, -.28], [.28, .26, 1.4], HULL),
                            cut("ramp", plane([0, .41, .1], [1, .41, .1], [0, .29, .42], [0, 1, 1]), FLAT, HULL)])
    body = [core, line("nose_line", .65, 1.0, depth=.007), line("aft_line", -.6, 1.0, depth=.007), saddle,
            box("saddle_line", [0, .4, -.4], [.5, .08, .5], DARK, mode="seam", blend=.007),
            cyl("nozzle_ring", [0, .17, -1.1], .15, .16, FRAME, axis="z", round=.1),
            cyl("nozzle_bore", [0, .17, -1.18], .11, .2, DARK, axis="z", mode="sub")]
    hull = [mir("Planes", [w.body("wedge", HULL), *seams, panel(w, "panel", .9, 1.3, .3, .66), hs]), grp("Body", body),
            grp("Fin", [fin.body("fin", HULL_L), rs, fh[0][0]])]
    frame = [mir("plates", [*plates, hp]), mir("rudder_plates", [rp]), fh[0][1], fh[1][1]]
    metal = [mir("bolts", [hb]), fh[0][2], fh[1][2], cyl("jet", [0, .17, -1.08], .055, .1, STEEL, axis="z")]
    accent = [mir("marks", [stripe(w, "stripe", .95, 1.32, .45)]), *band(fin, "fin_band", 1.08, .11, ACCENT, .36, .98)]
    light = [box("tail_light", [0, .385, -.975], [.09, .06, .04], LIGHT)]
    return ("Delta tail: a clipped delta tailplane with one tall swept centre fin on a low spine, the rear control surface of a ship. "
            "Aerofoil planes and a lighter fin with flap, slat and rudder lines, bolted hatches, a nozzle and tail light. "
            "Flat underside on y = 0; nose +z.", layers(Hull=hull, Frame=frame, Metal=metal, Accent=accent, Light=light))


def wing_tip_pod():
    w = Wing(2.0, .55, -.7, .1, -.8, .22, .1, Frame((.2, 0, 0)))
    seams, plates = surfaces(w, (.1, .5), (.53, .9), (.08, .9))
    hs, hp, hb = w.hatch("hatch", .8, .5, .22, .17)
    seams.append(w.seam_box("root_rib", [1.84, -.3], [1, 0], 3, 3, .009))
    rail = pod("rail", 2.3, .28, .26, -1.08, .46, HULL_L, .5, .34)
    tip = [rail, box("rail_window", [2.44, .12, -.32], [.09, .11, .5], DARK, mode="sub"),
           line("rail_line", -.66, 5, depth=.007), box("muzzle", [2.3, .13, .46], [.09, .09, .2], DARK, mode="sub")]
    root = grp("root", [box("stock", [.19, .18, 0], [.38, .36, 1.92], HULL),
                        cut("shoulder", plane([.38, .24, 0], [.26, .36, 0], [.38, .24, 1], [1, 1, 0]), FLAT, HULL),
                        cut("nose_side", plane([.38, 0, .5], [.38, 1, .5], [.14, 0, .96], [1, 0, 1]), FLAT, HULL),
                        cut("nose", plane([0, .1, .96], [1, .1, .96], [0, .36, .35], [0, 1, 1]), FLAT, HULL),
                        cut("tail", plane([0, .36, -.55], [1, .36, -.55], [0, .24, -.96], [0, 1, -1]), FLAT, HULL)])
    body = [root, box("intake", [.2, .24, .72], [.17, .12, .4], DARK, mode="sub"), line("root_line", -.45, depth=.008),
            box("root_hatch", [.38, .14, .05], [.1, .14, .4], DARK, mode="seam", blend=.008),
            box("nozzle", [.17, .15, -.96], [.2, .14, .16], DARK, mode="sub")]
    fin = Wing(.95, .15, -.8, -.5, -1.0, .14, .06, Frame((.17, .3, 0), (0, 1, 0), (1, 0, 0)), sym=True)
    rs, rp = fin.flap("rudder", .14, .84, .7, HULL_D, depth=.01, plate_w=.24)
    hull = [w.body("wedge", HULL), *seams, hs, grp("Body", body), grp("Fin", [fin.body("fin", HULL), rs]), grp("Tip", tip)]
    frame = [*plates, hp, rp]
    metal = [hb, cyl("jet", [.17, .15, -.88], .05, .07, STEEL, axis="z"), cyl("barrel", [2.3, .13, .42], .028, .2, STEEL, axis="z"),
             box("conduit", [2.41, .12, -.32], [.035, .035, .45], STEEL, round=.6)]
    accent = [stripe(w, "stripe", 1.3, 1.75, .48), *band(fin, "fin_band", .72, .08, ACCENT)]
    light = [box("nav", [2.3, .262, -.6], [.09, .025, .14], LIGHT)]
    return ("Wing with a root fin and a tip pod: a one-sided wing that carries a weapon or sensor pod at its tip. The flat root face "
            "on x = 0 bolts to a hull side (mirror it for the other side). One wedge panel with flap, aileron and slat, a large "
            "bolted hatch bay; the fin stands on the root fairing. Nose +z, underside flat on y = 0.",
            layers(Hull=hull, Frame=frame, Metal=metal, Accent=accent, Light=light))


def wing_straight_body():
    w = Wing(2.0, .6, -.5, .05, -.62, .26, .09, Frame((.2, 0, 0)))
    seams, plates = surfaces(w, (.1, .5), (.53, .9), (.1, .88), flap_c=HULL, slat_c=HULL)
    hs, hp, hb = w.hatch("hatch", .75, .5, .16, .13)
    tips = pod("tip_pod", 2.27, .26, .2, -.82, .3, BLUE, .36, .26)
    pfin = Wing(.3, -.3, -.78, -.56, -.8, .07, .035, Frame((2.3, .17, 0), (0, 1, 0), (1, 0, 0)), sym=True)
    half = [w.body("wedge", WHITE), *seams, panel(w, "panel", 1.0, 1.5, .24, .66), hs, tips, pfin.body("pod_fin", BLUE),
            line("tip_line", -.44, 5, depth=.007)]
    core = fairing("core", HULL, 1.25, -1.0, .42, .53, .18, .2, .14)
    spine = grp("spine", [box("block", [0, .53, -.22], [.3, .24, 1.3], HULL_L),
                          cut("ramp", plane([0, .65, .12], [1, .65, .12], [0, .5, .5], [0, 1, 1]), FLAT, HULL_L),
                          cut("shoulder", plane([.15, .59, 0], [.09, .65, 0], [.15, .59, 1], [1, 1, 0]), FLAT, HULL_L) | {"mirror": "x"},
                          cut("aft", plane([0, .65, -.62], [1, .65, -.62], [0, .5, -.87], [0, 1, -1]), FLAT, HULL_L)])
    body = [core,
            box("intake", [.42, .34, .18], [.2, .2, .52], DARK, mode="sub", mirror="x"),
            line("nose_line", .66), line("aft_line", -.52),
            box("nozzle", [.2, .2, -1.0], [.24, .18, .18], DARK, mode="sub", mirror="x"),
            spine,
            box("spine_recess", [0, .66, -.18], [.18, .06, .4], HULL_D, mode="sub")]
    metal = [mir("bolts", [hb]), cyl("jet", [.2, .2, -.91], .065, .08, STEEL, axis="z", mirror="x"),
             box("intake_vanes", [.36, .34, .2], [.07, .018, .48], STEEL, mirror="x", repeat={"linear": [1, 2, 1], "steps": [0, .07, 0]})]
    accent = [mir("marks", [w.plate("tip_panel", list(w.pt(1.82, .48)), [1, 0], .34, .26, BLUE, proud=.004)]),
              box("flash", [0, .632, -.18], [.08, .012, .24], ACCENT)]
    light = [box("nav", [2.27, .09, .3], [.05, .05, .04], LIGHT, mirror="x"),
             box("beacon", [0, .655, -.55], [.08, .03, .1], LIGHT)]
    return ("Straight tapered wing pair on a tall centre body: the wing module of a transport or drone. White wedge wings with flaps, "
            "ailerons, slats and a hatch each side, blue tip pods with small fins and lights; the body has a raised spine, side "
            "intakes and twin nozzles. Flat underside on y = 0 mounts on a hull; nose +z.",
            layers(Hull=[grp("Body", body), mir("Wings", half)], Frame=[mir("plates", [*plates, hp])], Metal=metal,
                   Accent=accent, Light=light))


def tail_l():
    blue = "#6480a8"  # the kit BLUE one step lighter, asked for on this part
    w = Wing(1.9, .2, -.75, -.22, -.82, .17, .08, Frame((.14, 0, 0)))
    seams, plates = surfaces(w, (.14, .52), (.55, .92), (.14, .9), flap_c=HULL, slat_c=HULL)
    hs, hp, hb = w.hatch("hatch", .7, .5, .14, .11)
    rail = pod("tip_pod", 2.09, .22, .2, -.98, .14, blue, .34, .24)
    root = grp("root", [box("stock", [.04, .15, .035], [.44, .3, 1.97], HULL),
                        cut("side", plane([.26, .2, 0], [.16, .3, 0], [.26, .2, 1], [1, 1, 0]), FLAT, HULL),
                        cut("back_side", plane([-.18, .2, 0], [-.08, .3, 0], [-.18, .2, 1], [-1, 1, 0]), FLAT, HULL),
                        cut("nose_r", plane([.26, 0, .45], [.26, 1, .45], [.06, 0, 1.02], [1, 0, 1]), FLAT, HULL),
                        cut("nose_l", plane([-.18, 0, .5], [-.18, 1, .5], [-.04, 0, 1.02], [-1, 0, 1]), FLAT, HULL),
                        cut("nose", plane([0, .09, 1.02], [1, .09, 1.02], [0, .3, .4], [0, 1, 1]), FLAT, HULL)])
    body = [root, line("root_line", .42), line("root_line_aft", -.62),
            box("side_hatch", [-.18, .16, -.1], [.1, .11, .5], DARK, mode="seam", blend=.008),
            box("nozzle", [.02, .14, -.95], [.22, .13, .16], DARK, mode="sub"),
            box("flange", [.04, .03, -.14], [.62, .06, 1.34], HULL_D),
            box("upper_step", [.02, .31, -.3], [.24, .06, 1.0], HULL_L)]
    fin = Wing(1.4, .3, -.82, -.55, -1.08, .18, .08, Frame((0, .26, 0), (0, 1, 0), (1, 0, 0)), sym=True)
    rs, rp = fin.flap("rudder", .26, .84, .68, HULL_D, depth=.011, plate_w=.3)
    fh = [fin.hatch("fin_hatch", .42, .5, .14, .11, side) for side in (1, -1)]
    hull = [w.body("wedge", WHITE), *seams, panel(w, "panel", 1.0, 1.5, .24, .66), hs, grp("Body", body), rail,
            line("rail_line", -.45, 5, depth=.007), grp("Fin", [fin.body("fin", WHITE), rs, fh[0][0]])]
    frame = [*plates, hp, mir("rudder_plates", [rp]), fh[0][1], fh[1][1]]
    bolts = [cyl("mount_bolts", [s, .07, -.14], .024, .03, STEEL, repeat={"linear": [1, 1, 5], "steps": [0, 0, .3]}) for s in (-.23, .31)]
    metal = [hb, fh[0][2], fh[1][2], *bolts, cyl("jet", [.02, .14, -.87], .048, .07, STEEL, axis="z")]
    accent = [*band(fin, "fin_cap", 1.3, .2, blue, .36, 1.08, ("te",)), *band(fin, "cap_nose", 1.3, .2, blue, -.12, .33, ("le",)),
              stripe(w, "stripe", 1.3, 1.72, .48)]
    light = [box("nav", [2.09, .08, .14], [.05, .05, .04], LIGHT)]
    return ("L tail: one upright swept fin and one tailplane growing from a single root block, the offset tail of a small craft (mirror "
            "for a pair). Aerofoil surfaces with slat, flap and rudder lines, hatches, a blue tip pod and fin cap; the stepped root "
            "has a bolted mounting flange. Flat underside on y = 0 mounts on a hull; nose +z.",
            layers(Hull=hull, Frame=frame, Metal=metal, Accent=accent, Light=light))


def prims(x): return sum(map(prims, x["children"])) if "children" in x else 1

PARTS = [wing_swept_canted, tail_delta_fin, wing_tip_pod, wing_straight_body, tail_l]

if __name__ == "__main__":
    for f in PARTS:
        if sys.argv[1:] and f.__name__ not in sys.argv[1:]: continue
        about, ls = f()
        d = ROOT / f.__name__ / "candidates"
        n = sum(prims(x) for l in ls for x in l["shapes"])
        print(f.__name__, n, "primitives"); assert n <= 100
        (d / "c02.json").write_text(json.dumps({"about": about, "layers": ls}, indent=1))
